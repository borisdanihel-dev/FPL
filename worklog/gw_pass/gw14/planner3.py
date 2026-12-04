"""worklog/gw_pass/gw14/planner3.py - the xp_v2 no-hit planner (tools/planner_live.py, the transfer default) run with
3 free transfers for GW14 (Boris, rulings of Fri 4 Dec 12:35 UTC, point 1: "so the xp_v2 no-hit planner ... runs with
3 FT"; verbatim in prereg/bundle.md). planner_live.FREE_TRANSFERS is 1 by the S8c ruling; this script sets it to 3 at
run time and changes no tool. Information only, read-only.

    python -I planner3.py --code DIR --data DIR --hist DIR --out DIR
"""
import argparse
import os
import sys

ap = argparse.ArgumentParser()
for a in ("--code", "--data", "--hist", "--out"):
    ap.add_argument(a, required=True)
A = ap.parse_args()
sys.path.insert(0, A.code)
sys.path.insert(0, os.path.join(A.code, "tools"))
import planner_live as PLV                                        # noqa: E402
from console_utf8 import utf8_console                             # noqa: E402
from provenance import Run                                        # noqa: E402

utf8_console()
os.makedirs(A.out, exist_ok=True)
PLV.FREE_TRANSFERS = 3
PLV.TOP = 10
lines = []


def out(s=""):
    print(s)
    lines.append(s)


with Run("worklog/gw_pass/gw14/planner3.py", A.out, sys.argv[1:], root=A.code) as run:
    res = PLV.plan(A.data, A.hist, out)
    roll = next(((i, ev) for i, ev in enumerate(res["scored"], 1) if not ev["outs"]), None)
    out(f"  roll: rank {roll[0]} of {len(res['scored'])}, score {roll[1]['score']:.2f}" if roll else "  roll: not scored")
    path = os.path.join(A.out, "planner3.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    run.wrote(path)
