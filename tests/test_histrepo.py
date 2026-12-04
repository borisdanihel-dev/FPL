"""tests/test_histrepo.py - histrepo (prereg/histrepo.md; Boris's item of Fri 4 Dec, received 16:54 UTC).

Point 1: "Commit the files the offline tools read from historical/ ... Record each file's source, fetch date and
sha256." Point 2: "Point the tools' --hist default at the committed copy."

The committed copy is hist/ (22 files and hist/MANIFEST.tsv). Hermetic: these tests read only files in the checkout
(hist/, .gitattributes, tools/*.py); no git, no clock, no network, no file outside the repository.
"""
import argparse
import ast
import csv
import glob
import hashlib
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

HIST = os.path.join(ROOT, "hist")
COLUMNS = ["path", "bytes", "sha256", "fetched_utc", "source", "record"]
NAMED = ("2025-26/players_raw.csv", "2025-26/merged_gw.csv", "2026-27/elements_positions.csv")   # the item's three
ARGS = ("--hist", "--prior", "--rules")


def manifest():
    with open(os.path.join(HIST, "MANIFEST.tsv"), encoding="utf-8", newline="") as fh:
        rdr = csv.DictReader(fh, delimiter="\t")
        return rdr.fieldnames, list(rdr)


class Manifest(unittest.TestCase):
    """Every committed file is the recorded one, byte for byte, and nothing else is in hist/."""

    def test_columns_rows_and_the_named_files(self):
        cols, rows = manifest()
        self.assertEqual(cols, COLUMNS)
        self.assertEqual(len(rows), 22)
        self.assertEqual(len({r["path"] for r in rows}), 22)
        for n in NAMED:
            self.assertIn(n, [r["path"] for r in rows])
        for r in rows:
            for c in ("fetched_utc", "source", "record"):
                self.assertTrue(r[c].strip(), f"{r['path']}: no {c}")

    def test_every_file_has_its_recorded_bytes_and_sha256(self):
        _, rows = manifest()
        for r in rows:
            with open(os.path.join(HIST, *r["path"].split("/")), "rb") as fh:
                b = fh.read()
            self.assertEqual(len(b), int(r["bytes"]), r["path"])
            self.assertEqual(hashlib.sha256(b).hexdigest(), r["sha256"], r["path"])

    def test_no_file_outside_the_manifest(self):
        _, rows = manifest()
        found = set()
        for d, _, files in os.walk(HIST):
            for f in files:
                found.add(os.path.relpath(os.path.join(d, f), HIST).replace(os.sep, "/"))
        self.assertEqual(found, {r["path"] for r in rows} | {"MANIFEST.tsv"})


class StoredByteForByte(unittest.TestCase):
    """.gitattributes keeps git from converting line endings in hist/ (the players_raw.csv files are CRLF)."""

    def test_hist_is_minus_text_after_text_auto(self):
        with open(os.path.join(ROOT, ".gitattributes"), encoding="utf-8") as fh:
            rules = [s.split() for s in fh.read().splitlines() if s.strip() and not s.lstrip().startswith("#")]
        auto = rules.index(["*", "text=auto"])
        hist = [i for i, r in enumerate(rules) if r[0] == "hist/**"]
        self.assertTrue(hist, "no hist/** rule")
        self.assertEqual(rules[hist[-1]][1:], ["-text"])
        self.assertGreater(hist[-1], auto)
        later = [r for r in rules[hist[-1] + 1:] if any(a.lstrip("-!").startswith(("text", "eol")) for a in r[1:])]
        self.assertEqual(later, [], "a later rule could set text or eol on hist/")

    def test_a_crlf_file_is_still_crlf(self):
        with open(os.path.join(HIST, "2025-26", "players_raw.csv"), "rb") as fh:
            self.assertIn(b"\r\n", fh.read())


def _code_tree(path):
    with open(path, encoding="utf-8") as fh:
        return ast.parse(fh.read(), filename=path)


def _docstrings(tree):
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.body:
            first = n.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                out.add(id(first.value))
    return out


def _is_path_join(call):
    f = call.func
    return (isinstance(call, ast.Call) and isinstance(f, ast.Attribute) and f.attr == "join"
            and isinstance(f.value, ast.Attribute) and f.value.attr == "path")


def _hist_join(node):
    """os.path.join(ROOT or HERE, "hist", ...)"""
    return (isinstance(node, ast.Call) and _is_path_join(node) and len(node.args) >= 2
            and isinstance(node.args[0], ast.Name) and node.args[0].id in ("ROOT", "HERE")
            and isinstance(node.args[1], ast.Constant) and node.args[1].value == "hist")


class DefaultsPointAtTheCommittedCopy(unittest.TestCase):
    """No tool's code path leads to ROOT/historical any more; every --hist, --prior and --rules default is hist/
    (or None, or the module constant HIST, which test_module_constants checks)."""

    def test_no_code_path_to_historical(self):
        bad = []
        for path in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
            tree = _code_tree(path)
            skip = _docstrings(tree)
            if os.path.basename(path) == "make_prior.py":       # its record label "historical/{season}" (prereg 6)
                skip |= {id(v) for n in ast.walk(tree) if isinstance(n, ast.JoinedStr) for v in n.values}
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and _is_path_join(n):
                    bad += [f"{os.path.basename(path)}:{n.lineno} os.path.join(..., 'historical')"
                            for a in n.args if isinstance(a, ast.Constant) and a.value == "historical"]
                if (isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in skip
                        and (n.value == "historical" or n.value.startswith("historical/"))):
                    bad.append(f"{os.path.basename(path)}:{n.lineno} {n.value!r}")
        self.assertEqual(sorted(set(bad)), [])

    def test_every_hist_prior_and_rules_default_is_hist(self):
        seen, bad = 0, []
        for path in sorted(glob.glob(os.path.join(ROOT, "tools", "*.py"))):
            for n in ast.walk(_code_tree(path)):
                if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "add_argument"
                        and n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value in ARGS):
                    continue
                seen += 1
                default = next((k.value for k in n.keywords if k.arg == "default"), None)
                if not (default is None or (isinstance(default, ast.Constant) and default.value is None)
                        or _hist_join(default) or (isinstance(default, ast.Name) and default.id == "HIST")):
                    bad.append(f"{os.path.basename(path)}:{n.lineno} {n.args[0].value}")
        self.assertGreaterEqual(seen, 25)                 # 28 on the item's code: the scan sees the parsers
        self.assertEqual(bad, [])

    def test_module_constants(self):
        import blank_double
        import rules
        self.assertEqual(blank_double.HIST, HIST)
        self.assertEqual(rules.HIST, HIST)


class _Parsed(Exception):
    def __init__(self, ns):
        super().__init__("parsed")
        self.ns = ns


def parsed_defaults(module):
    """The namespace the tool's own main() parses from an empty argv; main stops right there."""
    real = argparse.ArgumentParser.parse_args

    def capture(self, args=None, namespace=None):
        raise _Parsed(real(self, [], namespace))
    with mock.patch.object(argparse.ArgumentParser, "parse_args", capture), \
            mock.patch.object(module, "utf8_console", lambda: None):
        try:
            module.main([])
        except _Parsed as e:
            return e.ns
    raise AssertionError(f"{module.__name__}.main() never parsed its arguments")


class TheGwPassAndThePlannerReadHist(unittest.TestCase):
    """The two tools the item names: gw_pass (the full GW pass) and planner_live (the xp_v2 planner)."""

    def test_gw_pass(self):
        import gw_pass
        self.assertEqual(parsed_defaults(gw_pass).hist, HIST)

    def test_planner_live(self):
        import planner_live
        self.assertEqual(parsed_defaults(planner_live).hist, HIST)


if __name__ == "__main__":
    unittest.main()
