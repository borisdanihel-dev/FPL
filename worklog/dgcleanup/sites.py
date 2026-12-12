"""worklog/dgcleanup/sites.py - which tests make temporary folders, and how they clean them up, read from the code
(prereg/dgcleanup.md, ruling of Sat 12 Dec 13:20 UTC, point 2a). Read-only; standard library only.

    python -I worklog/dgcleanup/sites.py [--out DIR]

For every call to tempfile.mkdtemp in test_fpl.py and tests/*.py, the scope is its class when the call is in
setUp, else its function. In that scope it lists:
  - the string literals passed to os.path.join (the names the test makes inside its folder);
  - whether git runs there (a call whose first argument is a list starting with "git", or a call to a function
    whose name contains "git");
  - the cleanup: addCleanup(shutil.rmtree, ...) with or without ignore_errors, a try/finally rmtree, or none.
Writes sites.txt and run.txt (tools/provenance.py) to --out (default: sites/ beside this file).
"""
import argparse
import ast
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from provenance import Run                                        # noqa: E402


def name_of(func):
    if isinstance(func, ast.Attribute):
        return func.attr
    if isinstance(func, ast.Name):
        return func.id
    return ""


def is_mkdtemp(call):
    return isinstance(call, ast.Call) and name_of(call.func) == "mkdtemp"


def join_literals(scope):
    out = set()
    for n in ast.walk(scope):
        if isinstance(n, ast.Call) and name_of(n.func) == "join":
            for a in n.args[1:]:
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    out.add(a.value)
        if isinstance(n, ast.Call) and name_of(n.func) == "join" and n.args and isinstance(n.args[0], ast.Constant):
            pass
        if isinstance(n, ast.GeneratorExp) or isinstance(n, ast.ListComp):     # (os.path.join(tmp, n) for n in (...))
            for g in n.generators:
                if isinstance(g.iter, (ast.Tuple, ast.List)):
                    for e in g.iter.elts:
                        if isinstance(e, ast.Constant) and isinstance(e.value, str):
                            out.add(e.value)
    return out


def runs_git(scope):
    for n in ast.walk(scope):
        if not isinstance(n, ast.Call):
            continue
        if "git" in name_of(n.func).lower():
            return True
        if n.args and isinstance(n.args[0], (ast.List, ast.Tuple)) and n.args[0].elts:
            first = n.args[0].elts[0]
            if isinstance(first, ast.Constant) and first.value == "git":
                return True
    return False


def cleanup_of(scope):
    kinds = set()
    for n in ast.walk(scope):
        if isinstance(n, ast.Call) and name_of(n.func) == "addCleanup" and n.args and name_of(n.args[0]) == "rmtree":
            ignore = any(k.arg == "ignore_errors" and getattr(k.value, "value", None) is True for k in n.keywords) or \
                any(isinstance(a, ast.Constant) and a.value is True for a in n.args[2:])
            handler = any(k.arg in ("onexc", "onerror") for k in n.keywords)
            kinds.add("addCleanup rmtree" + (" ignore_errors" if ignore else "") + (" +handler" if handler else ""))
        if isinstance(n, ast.Try):
            for f in n.finalbody:
                for m in ast.walk(f):
                    if isinstance(m, ast.Call) and name_of(m.func) == "rmtree":
                        ignore = any(k.arg == "ignore_errors" and getattr(k.value, "value", None) is True for k in m.keywords) or \
                            any(isinstance(a, ast.Constant) and a.value is True for a in m.args[1:])
                        kinds.add("finally rmtree" + (" ignore_errors" if ignore else ""))
        if isinstance(n, ast.Call) and name_of(n.func) in ("tearDown", "tearDownClass"):
            kinds.add("tearDown")
    for n in ast.walk(scope):
        if isinstance(n, ast.FunctionDef) and n.name in ("tearDown", "tearDownClass"):
            for m in ast.walk(n):
                if isinstance(m, ast.Call) and name_of(m.func) == "rmtree":
                    kinds.add(n.name + " rmtree")
    return sorted(kinds) or ["none"]


def sites(path):
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    found = []

    def visit(node, cls=None):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, child)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                calls = [n for n in ast.walk(child) if is_mkdtemp(n)]
                if calls:
                    scope = cls if (cls is not None and child.name in ("setUp", "setUpClass")) else child
                    if cls is not None and scope is child:
                        # a test method using the class's own cleanup helpers: add the class's setUp names too
                        pass
                    label = f"{cls.name}.{child.name}" if cls is not None else child.name
                    found.append((rel, calls[0].lineno, label, len(calls), sorted(join_literals(scope)),
                                  runs_git(scope), cleanup_of(scope if scope is child else cls)))
                visit(child, cls)

    visit(tree)
    return found


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(HERE, "sites"))
    a = ap.parse_args(argv)
    files = [os.path.join(ROOT, "test_fpl.py")] + sorted(glob.glob(os.path.join(ROOT, "tests", "test*.py")))
    with Run("worklog/dgcleanup/sites.py", a.out, sys.argv[1:] if argv is None else argv, root=ROOT) as run:
        rows = [s for f in files for s in sites(f)]
        lines = [f"{len(rows)} functions call tempfile.mkdtemp ({sum(r[3] for r in rows)} calls)",
                 "file:line | scope | calls | git | cleanup | names joined in the scope"]
        for rel, line, label, n, names, git, clean in rows:
            lines.append(f"{rel}:{line} | {label} | {n} | {'git' if git else '-'} | {', '.join(clean)} | "
                         f"{', '.join(names) if names else '-'}")
        os.makedirs(a.out, exist_ok=True)
        path = run.wrote(os.path.join(a.out, "sites.txt"))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
