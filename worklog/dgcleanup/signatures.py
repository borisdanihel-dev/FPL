"""worklog/dgcleanup/signatures.py - which of the remaining temp folders can be positively identified as this
repository's test fixtures (prereg/dgcleanup.md, ruling of Sat 12 Dec 13:20 UTC, point 2c). Read-only: it deletes
nothing anywhere.

    python -I worklog/dgcleanup/signatures.py ATTR_DIR TEMP_DIR [--out DIR]

ATTR_DIR is attribute.py's folder: one folder per test class, holding what that class left behind when the suite ran
on this repository's code. A folder's kind is its sorted top-level names.

The signatures come from the code's own leftovers, the way bd68a23b came from DataGate's setUp:
  - git kinds: a loose git blob of at least 100 bytes, or a loose git tree that names a file of this repository's
    own vocabulary (a name containing fpl, projection_log or watch), that every leftover folder of that kind from
    one class holds (an object's id is the SHA-1 of its content, and a tree's content is its names and their
    blob ids, so the id is the same in every run that writes the same files);
  - other kinds: the SHA-256 of a file that every leftover folder of that kind from one class holds at the same
    relative path.
A temp folder of the same kind is identified when it holds at least one of its kind's signatures, and is counted
for the class whose signature it holds. Folders the run never produced (kinds no class left) are not identified.
Writes signatures.txt and run.txt (tools/provenance.py) to --out (default: signatures/ beside this file).
"""
import argparse
import hashlib
import os
import re
import sys
import zlib
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from provenance import Run                                        # noqa: E402

NAME = re.compile(r"^tmp[a-z0-9_]{8}$")
OBJ = re.compile(r"[\\/]objects[\\/]([0-9a-f]{2})[\\/]([0-9a-f]{38})$")
MIXED = {"tests.test_S3.Hermetic", "tests.test_S8c_p5.SigningOffInEveryTestRepo"}   # they rerun other classes' tests;
#   they give signatures only for kinds no other class leaves (S8c_p5's own [bare])
MIN_BLOB = 100


def kind_of(path):
    names = sorted(os.listdir(path))
    return ",".join(names) if names else "(empty)"


def loose_objects(path):
    out = {}
    for d, _, files in os.walk(path):
        for f in files:
            m = OBJ.search(os.path.join(d, f))
            if m:
                out[m.group(1) + m.group(2)] = os.path.join(d, f)
    return out


REPO_NAME = re.compile(r"fpl|projection_log|watch", re.I)


def tree_names(body):
    names, i = [], 0
    while i < len(body):
        sp = body.index(b" ", i)
        nul = body.index(b"\0", sp)
        names.append(body[sp + 1:nul].decode("utf-8", "replace"))
        i = nul + 21
    return names


def blob_info(objpath):
    """(a signature: a blob of at least MIN_BLOB bytes or a tree naming a repository file, its description)."""
    try:
        raw = zlib.decompress(open(objpath, "rb").read())
    except (OSError, zlib.error):
        return False, ""
    head, _, body = raw.partition(b"\0")
    if head.startswith(b"blob ") and len(body) >= MIN_BLOB:
        return True, "blob: " + body.split(b"\n", 1)[0][:60].decode("utf-8", "replace")
    if head.startswith(b"tree "):
        try:
            names = tree_names(body)
        except ValueError:
            return False, ""
        if any(REPO_NAME.search(n) for n in names):
            return True, "tree: " + ", ".join(names)[:80]
    return False, ""


def file_hashes(path):
    out = {}
    for d, _, files in os.walk(path):
        for f in files:
            p = os.path.join(d, f)
            if OBJ.search(p):
                continue
            try:
                out[os.path.relpath(p, path).replace("\\", "/")] = hashlib.sha256(open(p, "rb").read()).hexdigest()
            except OSError:
                pass
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("attr")
    ap.add_argument("temp")
    ap.add_argument("--out", default=os.path.join(HERE, "signatures"))
    a = ap.parse_args(argv)
    with Run("worklog/dgcleanup/signatures.py", a.out, sys.argv[1:] if argv is None else argv, root=ROOT) as run:
        # 1. Signatures from the code's own leftovers.
        sig_blob = defaultdict(dict)        # kind -> {blob id: (class, first line)}
        sig_file = defaultdict(dict)        # kind -> {(relpath, sha256): class}
        produced = defaultdict(set)         # kind -> classes that left it
        order = sorted(c for c in os.listdir(a.attr) if os.path.isdir(os.path.join(a.attr, c)))
        order = [c for c in order if c not in MIXED] + [c for c in order if c in MIXED]
        for cls in order:
            cdir = os.path.join(a.attr, cls)
            by_kind = defaultdict(list)
            for n in os.listdir(cdir):
                p = os.path.join(cdir, n)
                if os.path.isdir(p):
                    by_kind[kind_of(p)].append(p)
            for kind, folders in by_kind.items():
                if cls in MIXED and produced[kind]:
                    continue                # a kind another class makes: the mixed class only reran that class
                produced[kind].add(cls)
                objs = [loose_objects(p) for p in folders]
                common = set(objs[0]).intersection(*objs[1:]) if objs else set()
                for oid in sorted(common):
                    ok, first = blob_info(objs[0][oid])
                    if ok:
                        sig_blob[kind].setdefault(oid, (cls, first))
                files = [file_hashes(p) for p in folders]
                commonf = set(files[0].items()).intersection(*[set(f.items()) for f in files[1:]]) if files else set()
                for rel_sha in sorted(commonf):
                    sig_file[kind].setdefault(rel_sha, cls)
        # 2. Count the temp folders each signature identifies (read-only).
        total = Counter()
        hit = defaultdict(Counter)          # kind -> class -> folders identified
        unknown = Counter()
        for e in os.scandir(a.temp):
            if not (e.is_dir(follow_symlinks=False) and NAME.match(e.name)):
                continue
            try:
                kind = kind_of(e.path)
            except OSError:
                continue
            total[kind] += 1
            cls = None
            if sig_blob.get(kind):
                for oid in loose_objects(e.path):
                    if oid in sig_blob[kind]:
                        cls = sig_blob[kind][oid][0]
                        break
            if cls is None and sig_file.get(kind):
                for rel, sha in file_hashes(e.path).items():
                    if (rel, sha) in sig_file[kind]:
                        cls = sig_file[kind][(rel, sha)]
                        break
            if cls is None:
                unknown[kind] += 1
            else:
                hit[kind][cls] += 1
        # 3. Report.
        lines = [f"temp folders (tmp plus 8): {sum(total.values())}; identified: "
                 f"{sum(sum(c.values()) for c in hit.values())}; not identified: {sum(unknown.values())}", ""]
        for kind, n in total.most_common():
            ident = sum(hit[kind].values())
            lines.append(f"[{kind}] {n} folders: identified {ident}, not {unknown[kind]}; "
                         f"left by {sorted(produced[kind]) or 'no class in this run'}")
            for cls, c in hit[kind].most_common():
                lines.append(f"    {c} by {cls}")
            shown = [(oid, v) for oid, v in sig_blob.get(kind, {}).items()][:3]
            for oid, (cls, first) in shown:
                lines.append(f"    {oid} ({cls}) {first!r}")
            for (rel, sha), cls in list(sig_file.get(kind, {}).items())[:2]:
                lines.append(f"    file {rel} sha256 {sha[:16]}... ({cls})")
        os.makedirs(a.out, exist_ok=True)
        path = run.wrote(os.path.join(a.out, "signatures.txt"))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
