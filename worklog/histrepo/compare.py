"""worklog/histrepo/compare.py - histrepo's comparison (prereg/histrepo.md, "The comparison"; item point 3:
"gw_pass and the xp_v2 planner on the same data must give byte-identical output from the committed copy and from
the PC copy").

    python -I compare.py --code CLONE --data DATA --pc C:/GIT/FPL/historical --runs DIR --out DIR --now ISO

  --code  a clean clone of the item's final code commit (its hist/ is the committed copy; its tools run)
  --data  a detached worktree of the data branch at a pinned commit, the same for every run
  --pc    the PC copy (read-only reference)
  --runs  where the tool runs write (scratch)
  --out   where compare.txt and this script's run.txt go

For gw_pass and planner_live:
  A  frozen clock, --hist PC copy
  B  frozen clock, no --hist (the default: the committed copy)
  C  real clock, no --hist (control: what the frozen clock changes)
PASS when every output file of A equals B's byte for byte; in run.txt only the "args:" line differs; and the 22 PC
files match the manifest before and after the runs. B against C is information: the lines the clock changes.
Standard library only.
"""
import argparse
import csv
import difflib
import hashlib
import os
import subprocess
import sys
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))


def sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def manifest_check(code, folder):
    """[(path, ok)] for the 22 rows of the clone's hist/MANIFEST.tsv against the files under `folder`."""
    with open(os.path.join(code, "hist", "MANIFEST.tsv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    out = []
    for r in rows:
        p = os.path.join(folder, *r["path"].split("/"))
        out.append((r["path"], os.path.isfile(p) and os.path.getsize(p) == int(r["bytes"]) and sha(p) == r["sha256"]))
    return out


def files_of(d):
    return sorted(os.path.relpath(os.path.join(a, f), d).replace(os.sep, "/") for a, _, fs in os.walk(d) for f in fs)


def main(argv=None):
    ap = argparse.ArgumentParser()
    for name in ("--code", "--data", "--pc", "--runs", "--out", "--now"):
        ap.add_argument(name, required=True)
    a = ap.parse_args(argv)
    code, data, pc = (os.path.abspath(x) for x in (a.code, a.data, a.pc))
    sys.path.insert(0, os.path.join(code, "tools"))
    from provenance import Run                                            # the clone's provenance writer
    os.makedirs(a.out, exist_ok=True)
    run_ = Run("worklog/histrepo/compare.py", a.out, argv if argv is not None else sys.argv[1:], root=code)
    lines, verdict = [], []

    def out(s=""):
        print(s, flush=True)
        lines.append(s)

    def git(*args, repo):
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout.strip()

    out("HISTREPO COMPARISON  (prereg/histrepo.md; item point 3)")
    out(f"  code {git('rev-parse', 'HEAD', repo=code)} (modified tracked files {run_.dirty}); "
        f"data {git('rev-parse', 'HEAD', repo=data)}; PC copy {pc}")
    out(f"  frozen clock for runs A and B: {a.now}; generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
    out(f"  compare.py sha256 {sha(os.path.abspath(__file__))}; frozen_run.py sha256 {sha(os.path.join(HERE, 'frozen_run.py'))}")
    before = manifest_check(code, pc)
    committed = manifest_check(code, os.path.join(code, "hist"))
    out(f"  manifest vs PC copy before the runs: {sum(ok for _, ok in before)} of {len(before)} files match")
    out(f"  manifest vs the clone's hist/ (committed copy): {sum(ok for _, ok in committed)} of {len(committed)} files match")
    verdict += [ok for _, ok in before] + [ok for _, ok in committed]
    for p, ok in before + committed:
        if not ok:
            out(f"    MISMATCH {p}")

    driver = os.path.join(HERE, "frozen_run.py")
    for tool in ("gw_pass", "planner_live"):
        dirs = {k: os.path.join(a.runs, tool, k) for k in "ABC"}
        specs = {"A": (a.now, ["--hist", pc]), "B": (a.now, []), "C": ("none", [])}
        for k, (now, extra) in specs.items():
            cmd = [sys.executable, "-I", driver, "--code", code, "--now", now, "--tool", tool, "--",
                   "--data", data, *extra, "--out", dirs[k]]
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            with open(os.path.join(a.runs, f"{tool}_{k}_stdout.txt"), "w", encoding="utf-8") as fh:
                fh.write(r.stdout + "\n--- stderr ---\n" + r.stderr)
            out(f"  {tool} {k}: exit {r.returncode}; {', '.join(files_of(dirs[k])) if os.path.isdir(dirs[k]) else 'no output'}")
            verdict.append(r.returncode == 0)
        fa, fb = files_of(dirs["A"]), files_of(dirs["B"])
        out(f"  {tool} A vs B (PC copy vs committed copy):")
        if fa != fb:
            out(f"    FILE SETS DIFFER: A {fa}, B {fb}")
            verdict.append(False)
        for f in fa:
            if f not in fb:
                continue
            pa, pb = os.path.join(dirs["A"], f), os.path.join(dirs["B"], f)
            if f == "run.txt":
                with open(pa, encoding="utf-8") as fh:
                    la = fh.read().splitlines()
                with open(pb, encoding="utf-8") as fh:
                    lb = fh.read().splitlines()
                diff = [i for i in range(max(len(la), len(lb))) if (la[i:i + 1] != lb[i:i + 1])]
                only_args = len(la) == len(lb) and all(la[i].startswith("args: ") for i in diff)
                out(f"    run.txt: {len(diff)} line(s) differ, {'only the args: line' if only_args else 'NOT only the args: line'}")
                for i in diff:
                    out(f"      A: {la[i] if i < len(la) else '(none)'}")
                    out(f"      B: {lb[i] if i < len(lb) else '(none)'}")
                verdict.append(only_args)
            else:
                same = sha(pa) == sha(pb)
                out(f"    {f}: {'byte-identical' if same else 'DIFFERS'} (A {sha(pa)[:16]}, B {sha(pb)[:16]}; {os.path.getsize(pa)} bytes)")
                verdict.append(same)
        out(f"  {tool} B vs C (frozen clock vs real clock, information):")
        for f in fb:
            pc_ = os.path.join(dirs["C"], f)
            if f == "run.txt" or not os.path.isfile(pc_):
                continue
            with open(os.path.join(dirs["B"], f), encoding="utf-8") as fh:
                lb = fh.read().splitlines()
            with open(pc_, encoding="utf-8") as fh:
                lc = fh.read().splitlines()
            changed = [d for d in difflib.unified_diff(lb, lc, lineterm="", n=0) if d[:1] in "+-" and d[:3] not in ("+++", "---")]
            out(f"    {f}: {len(changed) // 2 if len(changed) % 2 == 0 else len(changed)} line(s) differ")
            for d in changed[:6]:
                out(f"      {d[:200]}")
    after = manifest_check(code, pc)
    out(f"  manifest vs PC copy after the runs: {sum(ok for _, ok in after)} of {len(after)} files match")
    verdict += [ok for _, ok in after]
    out(f"VERDICT: {'PASS' if all(verdict) else 'FAIL'} ({sum(verdict)} of {len(verdict)} checks)")
    path = os.path.join(a.out, "compare.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    run_.wrote(path)
    run_.close()
    return 0 if all(verdict) else 1


if __name__ == "__main__":
    sys.exit(main())
