"""worklog/cloudready/fix_check.py - the checks of cloudready's amendment for ruling point 1 of Sat 12 Dec 02:20 UTC
(prereg/cloudready.md, "Amendment for ruling point 1", design point 2).

Run by hand, not by the nightly gate. Standard library only; temporary folders only. Git runs with no global or
system config.

    python worklog/cloudready/fix_check.py --before CLAUDE_17605ea.md --cloud-before CLAUDE_f468be8.md [--out DIR]

--before is CLAUDE.md before the amendment (17605ea); --cloud-before is CLAUDE.md before cloudready (f468be8), for
check.py's 8 checks. Writes check.txt and run.txt (tools/provenance.py) to --out (default: fix/ beside this file)
and prints the same. Exit 0 when every check passes, 1 otherwise.
"""
import argparse
import io
import os
import pathlib
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import traceback
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, HERE)
from provenance import Run                                        # noqa: E402

DATA_TESTS = (
    "test_fpl.ProjectionLogKey.test_the_real_log_has_no_row_at_or_after_its_deadline",
    "test_fpl.ProjectionLogKey.test_the_real_log_has_no_duplicate_natural_key",
    "test_fpl.ProjectionLogKey.test_the_real_log_never_goes_back_in_time",
    "test_fpl.ProjectionLogKey.test_the_gameweeks_recorded_before_s2_read_back_unchanged",
    "test_fpl.ExportSchema.test_real_export_if_present",
    "test_fpl.Budget.test_real_export_value_is_prices_plus_bank",
    "test_fpl.DataGate.test_the_real_database_has_only_expected_tables",
)
EXPORT_TESTS = {"test_real_export_if_present", "test_real_export_value_is_prices_plus_bank"}


def rmtree(path):
    """Remove a temporary folder, read-only git objects included (Windows)."""
    def again(fn, p, _exc):
        try:
            os.chmod(p, 0o700)
            fn(p)
        except OSError:
            pass
    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=again)
    else:
        shutil.rmtree(path, onerror=again)


def read(path):
    return open(path, encoding="utf-8").read().replace("\r\n", "\n")


def section_of(text):
    i = text.index("\n## Running in the cloud\n")
    j = text.index("\n## Lessons\n")
    return text[i + 1:j + 1], text[:i + 1] + text[j + 1:]


def bullet(section, name):
    i = section.index(f"- **{name}:**")
    m = re.search(r"\n- \*\*", section[i + 1:])
    return section[i:i + 1 + m.start()] if m else section[i:]


def commands(section):
    """The section's own data-worktree commands: (fetch, worktree add, refresh), as written."""
    spans = re.findall(r"`([^`]+)`", " ".join(bullet(section, "Paths").split()))
    fetch = [s for s in spans if s.startswith("git fetch origin data")]
    add = [s for s in spans if s.startswith("git worktree add")]
    refresh = [s for s in spans if s.startswith("git -C /tmp/data checkout")]
    return fetch, add, refresh


# 1. Text ---------------------------------------------------------------------------------------------------------

def text_check(tmp, a):
    now, before = read(os.path.join(ROOT, "CLAUDE.md")), read(a.before)
    sec, rest = section_of(now)
    _, rest_before = section_of(before)
    sec_before, _ = section_of(before)
    flat = " ".join(sec.split())
    fetch, add, refresh = commands(sec)
    paths = " ".join(bullet(sec, "Paths").split())
    fetch_first = bool(fetch and add) and paths.index(fetch[0]) < paths.index(add[0])
    all_fetches = re.findall(r"git fetch[^`]*", flat)
    suite = " ".join(bullet(sec, "Commands").split())
    suite = suite[suite.index("The suite"):] if "The suite" in suite else ""
    suite = suite[:suite.index("Expected Linux skips")] if "Expected Linux skips" in suite else suite
    heads = [l for l in now.split("\n") if l.startswith("## ")]
    grow = sec.count("\n") - sec_before.count("\n")
    parts = {
        "explicit fetch": fetch == ["git fetch origin data:refs/remotes/origin/data"],
        "fetch before worktree add": fetch_first,
        "one fetch in the section": len(all_fetches) == 1,
        "worktree add unchanged": add == ["git worktree add --detach /tmp/data origin/data"],
        "refresh after that fetch": "after that fetch" in paths and refresh == ["git -C /tmp/data checkout --detach origin/data"],
        "suite names --restore": "--restore" in suite,
        "two skip on a fresh /tmp/data": bool(re.search(r"\btwo\b[^.]*\bskip", suite)) and "fresh `/tmp/data`" in suite,
        "15 and 13": bool(re.search(r"\b15\b", suite)) and bool(re.search(r"\b13\b", suite)),
        "rest of CLAUDE.md unchanged": rest == rest_before,
        "section right before Lessons, Lessons last": heads[-2:] == ["## Running in the cloud", "## Lessons"],
        "grows by at most 2 lines": 0 <= grow <= 2,
    }
    ok = all(parts.values())
    bad = [k for k, v in parts.items() if not v]
    return ok, f"failed parts {bad}; fetch {fetch}; add {add}; refresh {refresh}; section grows {grow}"


def check_py(tmp, a):
    import check as C                                             # worklog/cloudready/check.py
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = C.main(["--before", a.cloud_before, "--out", tmp])
    last = buf.getvalue().strip().splitlines()[-1]
    return rc == 0, f"check.py: {last}"


# 2. Git ----------------------------------------------------------------------------------------------------------

def git_env(tmp):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k not in ("ODDS_API_KEY", "FPL_DATA_DIR")}
    empty = os.path.join(tmp, "empty.gitconfig")
    open(empty, "w").close()
    env.update(GIT_CONFIG_GLOBAL=empty, GIT_CONFIG_NOSYSTEM="1", GIT_TERMINAL_PROMPT="0",
               GIT_AUTHOR_NAME="fix_check", GIT_AUTHOR_EMAIL="fix_check@example.invalid",
               GIT_COMMITTER_NAME="fix_check", GIT_COMMITTER_EMAIL="fix_check@example.invalid")
    return env


def git(env, cwd, *args):
    p = subprocess.run(["git", *args], cwd=cwd, env=env, capture_output=True, text=True)
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def run_cmd(env, cwd, cmd, wt):
    argv = [wt if t == "/tmp/data" else t for t in shlex.split(cmd)]
    if argv[0] != "git":
        return 99, f"not a git command: {cmd}"
    rc, out, err = git(env, cwd, *argv[1:])
    tail = (err.splitlines() or [""])[-1]
    return rc, tail


def build_bare(tmp, env):
    bare = os.path.join(tmp, "bare.git")
    git(env, tmp, "init", "-q", "--bare", bare)
    src = pathlib.Path(ROOT).as_uri()
    rc, _, err = git(env, bare, "fetch", "-q", src,
                     "refs/remotes/origin/master:refs/heads/master", "refs/remotes/origin/data:refs/heads/data")
    if rc:
        raise RuntimeError(f"bare fetch failed: {err}")
    git(env, bare, "symbolic-ref", "HEAD", "refs/heads/master")
    return bare


def head(env, wt):
    rc, out, _ = git(env, wt, "rev-parse", "HEAD")
    return out if rc == 0 else None


def git_check(tmp, a, state):
    sec, _ = section_of(read(os.path.join(ROOT, "CLAUDE.md")))
    fetch, add, refresh = commands(sec)
    if len(fetch) != 1 or len(add) != 1 or len(refresh) != 1:
        return False, f"the section does not give one fetch, one worktree add and one refresh: {fetch} {add} {refresh}"
    env = git_env(tmp)
    bare = build_bare(tmp, env)
    url = pathlib.Path(bare).as_uri()
    tip = git(env, bare, "rev-parse", "refs/heads/data")[1]
    clones = {"normal": ["clone", "-q", url], "single-branch": ["clone", "-q", "--single-branch", "--branch", "master", url]}
    notes, results, wts = [], {}, {}
    for name, args in clones.items():
        repo = os.path.join(tmp, name)
        git(env, tmp, *args, repo)
        wt = os.path.join(tmp, f"data-{name}").replace("\\", "/")
        rc1, t1 = run_cmd(env, repo, fetch[0], wt)
        rc2, t2 = run_cmd(env, repo, add[0], wt)
        at = head(env, wt) if os.path.isdir(wt) else None
        made = rc1 == 0 and rc2 == 0 and at == tip
        wts[name] = (repo, wt, made)
        notes.append(f"{name}: fetch rc {rc1}, worktree add rc {rc2}{(' (' + t2 + ')') if rc2 else ''}, at the data tip {at == tip}")
        results[name] = made
    probe = git(env, bare, "commit-tree", "refs/heads/data^{tree}", "-p", "refs/heads/data", "-m", "probe")[1]
    git(env, bare, "update-ref", "refs/heads/data", probe, tip)
    for name, (repo, wt, made) in wts.items():
        if not made:
            notes.append(f"{name}: no worktree, refresh not tried")
            continue
        before = git(env, repo, "rev-parse", "-q", "--verify", "refs/remotes/origin/data")[1]
        git(env, repo, "fetch", "-q")                        # information: does a plain fetch move origin/data?
        plain = git(env, repo, "rev-parse", "-q", "--verify", "refs/remotes/origin/data")[1]
        rc1, _ = run_cmd(env, repo, fetch[0], wt)
        rc2, t2 = run_cmd(env, repo, refresh[0], wt)
        at = head(env, wt)
        results[name] = results[name] and rc1 == 0 and rc2 == 0 and at == probe
        notes.append(f"{name}: a plain 'git fetch' moves origin/data {plain != before} (information); "
                     f"the section's fetch rc {rc1}, refresh rc {rc2}, at the probe {at == probe}")
    state["wt"] = wts["normal"][1] if wts["normal"][2] else None
    state["tmp_keep"] = tmp
    return all(results.values()), "; ".join(notes)


# 3. Data tests ---------------------------------------------------------------------------------------------------

RUNNER = ("import json, sys, unittest\n"
          "suite = unittest.defaultTestLoader.loadTestsFromNames(sys.argv[1:])\n"
          "r = unittest.TestResult()\n"
          "suite.run(r)\n"
          "print(json.dumps({'ran': r.testsRun, 'skipped': [t.id().rsplit('.', 1)[-1] for t, _ in r.skipped],\n"
          "                  'bad': len(r.failures) + len(r.errors)}))\n")


def run_data_tests(data):
    """Run the 7 by name with FPL_DATA_DIR=data; the skipped names come from unittest's own result, not its text."""
    import json
    env = {k: v for k, v in os.environ.items() if k not in ("ODDS_API_KEY",)}
    env["FPL_DATA_DIR"] = data
    p = subprocess.run([sys.executable, "-c", RUNNER, *DATA_TESTS], cwd=ROOT, env=env, capture_output=True, text=True)
    r = json.loads(p.stdout.strip().splitlines()[-1])
    return (0 if p.returncode == 0 and r["bad"] == 0 else 1), r["ran"], sorted(r["skipped"])


def data_check(tmp, a, state):
    wt = state.get("wt")
    if not wt:
        return False, "no fresh worktree from check 2's normal clone"
    rc1, n1, s1 = run_data_tests(wt)
    env = {k: v for k, v in os.environ.items() if k not in ("ODDS_API_KEY", "FPL_DATA_DIR")}
    r = subprocess.run([sys.executable, os.path.join(ROOT, "fpl_nightly.py"), "--restore"], cwd=wt, env=env,
                       capture_output=True, text=True)
    rc2, n2, s2 = run_data_tests(wt)
    ok = rc1 == 0 and n1 == 7 and set(s1) == EXPORT_TESTS and r.returncode == 0 and rc2 == 0 and n2 == 7 and not s2
    return ok, (f"fresh: rc {rc1}, ran {n1}, skipped {s1}; --restore rc {r.returncode}; "
                f"after it: rc {rc2}, ran {n2}, skipped {s2}")


CHECKS = (("CLAUDE.md: the two bullets say what ruling point 1 asks; nothing else changes", text_check),
          ("check.py's 8 checks still pass", check_py),
          ("git: the section's commands make and refresh /tmp/data on a normal and a single-branch clone", git_check),
          ("data tests: two of the 7 skip on a fresh worktree; none after --restore (measured)", data_check))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True, help="CLAUDE.md before the amendment (17605ea)")
    ap.add_argument("--cloud-before", required=True, help="CLAUDE.md before cloudready (f468be8)")
    ap.add_argument("--out", default=os.path.join(HERE, "fix"))
    a = ap.parse_args(argv)
    lines, passed, state, keep = [], 0, {}, []
    with Run("worklog/cloudready/fix_check.py", a.out, sys.argv[1:] if argv is None else argv, root=ROOT) as run:
        try:
            for n, (title, fn) in enumerate(CHECKS, 1):
                tmp = tempfile.mkdtemp()
                try:
                    ok, detail = fn(tmp, a, state) if fn in (git_check, data_check) else fn(tmp, a)
                except Exception as e:                   # a crash is a failed check, said
                    ok, detail = False, f"crashed: {type(e).__name__}: {e}; {traceback.format_exc(limit=1).splitlines()[-1]}"
                if state.get("tmp_keep") == tmp:
                    keep.append(tmp)                     # check 3 uses check 2's worktree
                else:
                    rmtree(tmp)
                passed += ok
                lines.append(f"{'PASS' if ok else 'FAIL'}  {n} {title}: {detail}")
        finally:
            for t in keep:
                rmtree(t)
        lines.append(f"VERDICT: {'PASS' if passed == len(CHECKS) else 'FAIL'} ({passed} of {len(CHECKS)})")
        os.makedirs(a.out, exist_ok=True)
        path = run.wrote(os.path.join(a.out, "check.txt"))
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
