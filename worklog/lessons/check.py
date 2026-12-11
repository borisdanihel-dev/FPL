"""worklog/lessons/check.py - the acceptance of prereg/lessons.md point 1 (pinned before the CLAUDE.md edit).

    python -I worklog/lessons/check.py --before FILE   (run from the repository root)

--before is CLAUDE.md as it was on master before the edit (git show <commit>:CLAUDE.md). Standard library only.
"""
import argparse
import os
import re
import subprocess
import sys


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    a = ap.parse_args(argv)
    raw = open("CLAUDE.md", "rb").read()
    before = open(a.before, "rb").read()
    text = raw.decode("utf-8").replace("\r\n", "\n")
    ok = []

    def check(name, cond, detail=""):
        ok.append(bool(cond))
        print(f"{'PASS' if cond else 'FAIL'}  {name}{(': ' + detail) if detail else ''}")

    heads = [m.start() for m in re.finditer(r"(?m)^## ", text)]
    last = text[heads[-1]:] if heads else ""
    check("1 the last ## section is ## Lessons", last.startswith("## Lessons\n"))
    cut = raw.find(b"## Lessons")
    b0 = before.rstrip(b"\r\n")
    check("2 everything before it is byte-identical to the file before the edit",
          cut > 0 and raw.startswith(b0) and raw[len(b0):cut].strip() == b"")
    lines = [l for l in last.splitlines() if l.startswith("- ")]
    bad = []
    for l in lines:
        shas = re.findall(r"`([0-9a-f]{7,40})`", l)
        paths = re.findall(r"`((?:prereg|worklog)/[^`]+)`", l)
        good = any(subprocess.run(["git", "cat-file", "-e", f"{s}^{{commit}}"], capture_output=True).returncode == 0 for s in shas)
        good = good or any(os.path.exists(p) for p in paths)
        if not good:
            bad.append(l[:80])
    check("3 every lesson line cites a resolvable commit or an existing prereg/worklog path",
          lines and not bad, f"{len(lines)} lines" + (f"; unresolved: {bad}" if bad else ""))
    body = last.lower()
    named = {"time labels from the clock": "date -u" in body,
             "a ruling counts as received only once it is in prereg": "received only once" in body,
             "hard-coded constants such as FREE_TRANSFERS": "free_transfers" in body and "hard-coded" in body,
             "the last-four window counts an unplayed gameweek": "last-four window" in body}
    check("4 the four named lessons", all(named.values()), ", ".join(k for k, v in named.items() if not v))
    check("5 the add-one-line rule", "add one line whenever a mistake is found" in body)
    print(f"VERDICT: {'PASS' if all(ok) else 'FAIL'} ({sum(ok)} of {len(ok)})")
    return 0 if all(ok) else 1


if __name__ == "__main__":
    sys.exit(main())
