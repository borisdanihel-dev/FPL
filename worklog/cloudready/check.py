"""worklog/cloudready/check.py - the acceptance checks of cloudready (prereg/cloudready.md, Design point 4).

Run by hand, not by the nightly gate. Standard library only; temporary folders only.

    python worklog/cloudready/check.py --before CLAUDE_BEFORE.md [--out DIR]

Writes check.txt and run.txt (tools/provenance.py) to --out (default: this folder) and prints the same.
Exit 0 when every check passes, 1 otherwise.
"""
import argparse
import io
import os
import re
import shutil
import sqlite3
import sys
import tempfile
import traceback
from contextlib import redirect_stdout
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import calendar_2627 as K                                         # noqa: E402
import gw_pass as G                                               # noqa: E402
from provenance import Run                                        # noqa: E402


def gw_pass_missing_data(tmp):
    data, out = os.path.join(tmp, "nowhere"), os.path.join(tmp, "out_a")
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = G.main(["--data", data, "--out", out])
    text = buf.getvalue()
    ok = rc == 2 and "--data" in text and data in text and "Traceback" not in text and not os.path.exists(out)
    return ok, f"rc {rc}; names --data: {'--data' in text}; names the path: {data in text}; out made: {os.path.exists(out)}"


def gw_pass_default_sibling_missing(tmp):
    repo, out = os.path.join(tmp, "repo"), os.path.join(tmp, "out_b")
    os.makedirs(repo)
    sibling = os.path.join(tmp, "FPL-data")
    buf = io.StringIO()
    with mock.patch.object(G, "ROOT", repo), redirect_stdout(buf):
        rc = G.main(["--out", out])
    text = buf.getvalue()
    ok = rc == 2 and "--data" in text and sibling in text and "Traceback" not in text and not os.path.exists(out)
    return ok, f"rc {rc}; names --data: {'--data' in text}; names the sibling: {sibling in text}; out made: {os.path.exists(out)}"


def calendar_default_sibling_missing(tmp):
    db = os.path.join(tmp, "FPL-data", "fpl.sqlite")
    said = []
    with mock.patch.object(K, "DB", db):
        rc = K.main([], say=said.append)
    text = "\n".join(said)
    ok = rc == 1 and "--data" in text and db in text
    return ok, f"rc {rc}; names --data: {'--data' in text}; names the path: {db in text}"


def calendar_no_hard_coded_path(tmp):
    src = open(os.path.join(ROOT, "tools", "calendar_2627.py"), encoding="utf-8").read()
    want = os.path.join(os.path.dirname(ROOT), "FPL-data", "fpl.sqlite")
    ok = "C:\\GIT" not in src and "C:\\\\GIT" not in src and os.path.normcase(K.DB) == os.path.normcase(want)
    return ok, f"C:\\GIT in the source: {'C:' + chr(92) + 'GIT' in src or 'C:' + chr(92) * 2 + 'GIT' in src}; DB is the sibling: {os.path.normcase(K.DB) == os.path.normcase(want)}"


def calendar_data_without_db(tmp):
    d = os.path.join(tmp, "empty_data")
    os.makedirs(d)
    said = []
    rc = K.main(["--data", d], say=said.append)
    text = "\n".join(said)
    db = os.path.join(d, "fpl.sqlite")
    ok = rc == 1 and "--data" in text and db in text
    return ok, f"rc {rc}; names --data: {'--data' in text}; names {db}: {db in text}"


def calendar_data_with_db(tmp):
    d = os.path.join(tmp, "toy_data")
    os.makedirs(d)
    db = os.path.join(d, "fpl.sqlite")
    con = sqlite3.connect(db)
    con.executescript("CREATE TABLE events (id INTEGER PRIMARY KEY, deadline_time TEXT);"
                      "CREATE TABLE fixtures (id INTEGER PRIMARY KEY, event INTEGER, kickoff_time TEXT);")
    con.executemany("INSERT INTO events VALUES (?,?)",
                    [(1, "2026-08-21T17:30:00Z"), (2, "2026-08-28T17:30:00Z"), (3, "2026-09-04T17:30:00Z")])
    con.commit()
    con.close()
    said = []
    rc = K.main(["--data", d], say=said.append)
    first = said[0] if said else ""
    ok = rc == 0 and first.startswith("2026/27 calendar mapper: 3 deadlines from ") and db in first
    return ok, f"rc {rc}; first line: {first[:60]}..."


def setup_script(tmp):
    path = os.path.join(ROOT, "tools", "cloud_setup.sh")
    if not os.path.exists(path):
        return False, "tools/cloud_setup.sh missing"
    text = open(path, encoding="utf-8").read()
    nightly = open(os.path.join(ROOT, ".github", "workflows", "nightly.yml"), encoding="utf-8").read()
    pin = re.findall(r'python-version:\s*"([0-9.]+)"', nightly)
    mine = re.findall(r"^PY_MINOR=([0-9.]+)\s*$", text, re.M)
    code = "\n".join(l.split("#", 1)[0] for l in text.splitlines())
    installers = [w for w in ("pip", "apt", "apt-get", "conda", "brew", "curl", "wget", "npm") if re.search(rf"\b{w}\b", code)]
    installs = re.findall(r"\buv\s+(\w+)\s+(\w+)", code)
    ok = (len(set(pin)) == 1 and mine == pin[:1] and text.startswith("#!/bin/bash") and not installers
          and set(installs) <= {("python", "install"), ("python", "find")} and re.search(r"\bexit 0\s*$", code.strip()) is not None)
    return ok, f"nightly pins {sorted(set(pin))}; script PY_MINOR {mine}; other installers {installers}; uv calls {sorted(set(installs))}"


def claude_md(tmp, before_path):
    now = open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8").read().replace("\r\n", "\n")
    before = open(before_path, encoding="utf-8").read().replace("\r\n", "\n")
    heads = [l for l in now.split("\n") if l.startswith("## ")]
    if "## Running in the cloud" not in heads:
        return False, "no '## Running in the cloud' section"
    i = now.index("\n## Running in the cloud\n")
    j = now.index("\n## Lessons\n")
    section = now[i + 1:j + 1]
    rest = now[:i + 1] + now[j + 1:]
    ok = heads[-1] == "## Lessons" and heads[-2] == "## Running in the cloud" and rest == before
    n = section.rstrip("\n").count("\n") + 1
    return ok, f"last section {heads[-1]!r}; before it {heads[-2]!r}; the rest unchanged: {rest == before}; section lines {n}"


CHECKS = (("gw_pass: a missing --data is refused, naming --data", gw_pass_missing_data),
          ("gw_pass: the default sibling missing is refused, naming --data", gw_pass_default_sibling_missing),
          ("calendar_2627: the default sibling missing is refused, naming --data", calendar_default_sibling_missing),
          ("calendar_2627: no hard-coded C:\\GIT path; the default is the sibling", calendar_no_hard_coded_path),
          ("calendar_2627: --data without fpl.sqlite is refused, naming --data", calendar_data_without_db),
          ("calendar_2627: --data DIR reads DIR/fpl.sqlite", calendar_data_with_db),
          ("tools/cloud_setup.sh: the nightly's Python, uv only, exit 0", setup_script),
          ("CLAUDE.md: 'Running in the cloud' right before 'Lessons', the rest unchanged", None))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True, help="CLAUDE.md before the edit")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args(argv)
    lines, passed = [], 0
    with Run("worklog/cloudready/check.py", a.out, sys.argv[1:] if argv is None else argv, root=ROOT) as run:
        for n, (title, fn) in enumerate(CHECKS, 1):
            tmp = tempfile.mkdtemp()
            try:
                ok, detail = fn(tmp) if fn else claude_md(tmp, a.before)
            except Exception as e:                       # a crash is a failed check, said
                ok, detail = False, f"crashed: {type(e).__name__}: {e}; {traceback.format_exc(limit=1).splitlines()[-1]}"
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            passed += ok
            lines.append(f"{'PASS' if ok else 'FAIL'}  {n} {title}: {detail}")
        lines.append(f"VERDICT: {'PASS' if passed == len(CHECKS) else 'FAIL'} ({passed} of {len(CHECKS)})")
        path = run.wrote(os.path.join(a.out, "check.txt"))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
