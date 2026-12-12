"""worklog/dgcleanup/delete.py - the one-off deletion of test_fpl.DataGate.setUp's leftover temp folders
(prereg/dgcleanup.md, ruling of Sat 12 Dec 13:20 UTC, point 1). Run by hand, once.

    python -I worklog/dgcleanup/delete.py TEMP_DIR SURVEY_LIST [--out DIR]

A folder is deleted only if all hold at the moment it is checked:
  - it is a top-level folder of TEMP_DIR (not a link) named tmp plus 8 characters (tempfile.mkdtemp's names);
  - it was last modified more than 1 hour ago;
  - it holds DataGate's setUp blob, .git/objects/bd/68a23b6afda4d8c6e811e0cbafdc4cab947aa0;
  - its name is in SURVEY_LIST, the survey's list of 12:27 UTC (36,528 names).
Read-only files are made writable before removal. Nothing else is touched. Writes delete.txt and run.txt
(tools/provenance.py) to --out (default: this folder).
"""
import argparse
import os
import re
import shutil
import stat
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from provenance import Run                                        # noqa: E402

BLOB = "bd68a23b6afda4d8c6e811e0cbafdc4cab947aa0"
NAME = re.compile(r"^tmp[a-z0-9_]{8}$")


def top_level_count(temp):
    return sum(1 for _ in os.scandir(temp))


def qualifies(entry, now):
    if entry.is_symlink() or not entry.is_dir(follow_symlinks=False) or not NAME.match(entry.name):
        return False
    if entry.stat(follow_symlinks=False).st_mtime >= now - 3600:
        return False
    return os.path.isfile(os.path.join(entry.path, ".git", "objects", BLOB[:2], BLOB[2:]))


def remove(path, failures):
    def writable_then_retry(fn, p, _exc):
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
            fn(p)
        except OSError as e:
            failures.append(f"{p}: {type(e).__name__}: {e}")
    shutil.rmtree(path, onexc=writable_then_retry)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("temp")
    ap.add_argument("survey")
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args(argv)
    surveyed = {l.strip() for l in open(a.survey, encoding="utf-8") if l.strip()}
    with Run("worklog/dgcleanup/delete.py", a.out, sys.argv[1:] if argv is None else argv, root=ROOT) as run:
        before = top_level_count(a.temp)
        now = time.time()
        targets = [e.path for e in os.scandir(a.temp) if e.name in surveyed and qualifies(e, now)]
        failures, left = [], []
        for path in targets:
            remove(path, failures)
            if os.path.exists(path):
                left.append(path)
        after = top_level_count(a.temp)
        lines = [f"TEMP: {a.temp}",
                 f"surveyed names: {len(surveyed)}",
                 f"qualifying at deletion time (all four conditions): {len(targets)}",
                 f"removed: {len(targets) - len(left)}",
                 f"not fully removed: {len(left)}",
                 f"file-level failures: {len(failures)}",
                 f"top-level entries before: {before}",
                 f"top-level entries after: {after}"]
        lines += [f"  left: {p}" for p in left[:50]]
        lines += [f"  failure: {f}" for f in failures[:50]]
        os.makedirs(a.out, exist_ok=True)
        path = run.wrote(os.path.join(a.out, "delete.txt"))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if not left else 1


if __name__ == "__main__":
    sys.exit(main())
