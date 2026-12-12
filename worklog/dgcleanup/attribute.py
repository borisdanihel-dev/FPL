"""worklog/dgcleanup/attribute.py - run the suite with each test class's temporary folders in a folder of its own,
so that what a class leaves behind is known from running the code (prereg/dgcleanup.md, ruling of Sat 12 Dec 13:20
UTC, points 2a and 2c). Standard library only. Run by hand from the repository root:

    python worklog/dgcleanup/attribute.py SCRATCH [--pattern test*.py] [--out DIR]

For each test class, in discovery order, tempfile.tempdir and the TEMP and TMP variables point at SCRATCH/<module.Class>
while that class runs (setUpClass and tearDownClass included), then go back. Afterwards it lists, per class, the
folders left in its own folder and what they hold, and writes attribute.txt and run.txt (tools/provenance.py) to
--out (default: attribute/ beside this file). It deletes nothing it did not make: SCRATCH must not exist beforehand.
"""
import argparse
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from provenance import Run                                        # noqa: E402


def classes(suite):
    """Flatten a discovered suite into (class id, [tests]) in order."""
    out, order = {}, []
    stack = [suite]
    while stack:
        s = stack.pop(0)
        if isinstance(s, unittest.TestSuite):
            stack[0:0] = list(s)
        else:
            cid = f"{type(s).__module__}.{type(s).__qualname__}"
            if cid not in out:
                out[cid] = []
                order.append(cid)
            out[cid].append(s)
    return [(c, out[c]) for c in order]


def contents(path):
    names = sorted(os.listdir(path))
    return ",".join(names) if names else "(empty)"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("scratch")
    ap.add_argument("--pattern", default="test*.py")
    ap.add_argument("--out", default=os.path.join(HERE, "attribute"))
    a = ap.parse_args(argv)
    run = Run("worklog/dgcleanup/attribute.py", a.out, sys.argv[1:] if argv is None else argv, root=ROOT)
    scratch = os.path.abspath(a.scratch)
    os.makedirs(scratch)                               # must not exist
    root = os.getcwd()
    loader = unittest.TestLoader()
    suite = loader.discover(root, pattern=a.pattern, top_level_dir=root)
    saved = (tempfile.tempdir, os.environ.get("TEMP"), os.environ.get("TMP"))
    result = unittest.TextTestResult(sys.stderr, True, 1)
    report = []
    for cid, tests in classes(suite):
        own = os.path.join(scratch, cid)
        os.makedirs(own)
        tempfile.tempdir = own
        os.environ["TEMP"] = os.environ["TMP"] = own
        try:
            unittest.TestSuite(tests).run(result)      # a top-level run: it ends with the class's tearDownClass
            result._previousTestClass = None           # so the next run does not tear this class down again
        finally:
            tempfile.tempdir = saved[0]
            for k, v in (("TEMP", saved[1]), ("TMP", saved[2])):
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
        left = sorted(os.listdir(own))
        if left:
            kinds = {}
            for n in left:
                p = os.path.join(own, n)
                k = contents(p) if os.path.isdir(p) else "(file)"
                kinds[k] = kinds.get(k, 0) + 1
            report.append(f"{cid}: {len(left)} left; " + "; ".join(f"{v} x [{k}]" for k, v in sorted(kinds.items())))
        else:
            os.rmdir(own)
    lines = [f"ran {result.testsRun}; failures {len(result.failures)}; errors {len(result.errors)}; "
             f"skipped {len(result.skipped)}", f"classes that left folders: {len(report)}"] + report
    os.makedirs(a.out, exist_ok=True)
    path = run.wrote(os.path.join(a.out, "attribute.txt"))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    run.close()
    print("\n".join(lines))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
