# cloudready: the protocol runs in a Claude Code cloud session, without the PC (Sat 12 Dec)

Offline item: tools, docs and a setup script; no runner file, nothing under `tests/`. Prereg
`prereg/cloudready.md`: ruling 9 (`9bc5a53`), Boris's smoke-test report and priorities verbatim (`2c1dc47`), the
design (`f468be8`), all before any change. Main session: Opus 5.5. Verifier: Fable 5.2, effort high: **PASS** (00:41-00:56 UTC; 9 notes, none blocking).

## What changed (branch `cloudready` over master `f468be8`)

| Commit | What |
|---|---|
| `e9ddc8a` | `worklog/cloudready/check.py`, the eight acceptance checks, and their red run (`red/`, FAIL 0 of 8) |
| `f6c16e6` | `CLAUDE.md` "Running in the cloud" (21 lines, before `## Lessons`); `tools/gw_pass.py` and `tools/calendar_2627.py` refuse a missing data folder, naming `--data`; `tools/cloud_setup.sh` |
| `56de99f` | the checks' green run on `f6c16e6` (PASS 8 of 8; `run.txt`: 0 modified tracked files) |
| this commit | this report, the verifier's report, CHANGELOG, state |

- **Priority 1, CLAUDE.md:**
  - Never at the same time as the PC session.
  - At start: master, the state file, `python3 fpl_prepush.py --install`, `python3 --version`.
  - The path mapping: the clone; `/tmp/data` as a detached worktree of `data`, refreshed only by a detached
    checkout, which is also the write guard's data reference; no FPL-b.
  - `FPL_DATA_DIR=/tmp/data`, so the 7 data tests run.
  - The expected Linux skips (11 Windows-only, 2 historical).
  - Pushes: only what the file already allows.
- **Priority 2:**
  - `gw_pass` returns 2 with `MISSING INPUT: no data folder at <path> - pass --data DIR ...`, before it makes the
    output folder.
  - `calendar_2627` takes `--data DIR`. Its default is the sibling `FPL-data/fpl.sqlite`; the hard-coded
    `C:\GIT\FPL-data` is gone. A missing database returns 1, naming `--data`. The positional DB still works.
- **Priority 3, `tools/cloud_setup.sh`:**
  - `uv python install 3.14` under a 240 s timeout.
  - It links the result as `python` and `python3` in `/usr/local/bin`, or `~/.local/bin` if that is not
    writable.
  - It always exits 0 and says what it did. If the download fails, the cloud stays on 3.13.
  - It is untested on Linux: the next cloud session tests it.
- **Priorities 4-5:** nothing changed. **Priority 6:** the state file is updated with this push.

## Measured

- **Checks** (`worklog/cloudready/check.py`): FAIL 0 of 8 on `f468be8`; PASS 8 of 8 on `f6c16e6`.
  - Check 7 went red once during the build. The script's own message "no uv on PATH" read as a uv command, so
    the text was reworded and the check left as it was.
- **Full suite** by discovery, fresh clones on the PC: `f468be8` 900 OK plain (11 skipped) and 900 OK with data
  (4 skipped); `56de99f` the same.
- **Linux:**
  - Before: the cloud smoke test on `ba3ae5a`: 900 OK, 20 skipped (11 Windows-only, 7 data, 2 historical).
  - After: not run on Linux by this session. Tonight's nightly gate (ubuntu-24.04, 3.14) runs the suite once
    this is on master. The next cloud session runs it with `FPL_DATA_DIR`, where the 7 data tests should run.
- **Merge with S8d**, tried in a scratch clone: `tools/gw_pass.py` merges cleanly and keeps both changes. Only
  `CHANGELOG.md` conflicts (both append); the rule is to keep both.

## Verifier

**PASS** (`worklog/verify_cloudready.md`): backtest-verifier, Fable 5.2, effort high, read from disk first.
The write guard was clean: only `worklog/verify_cloudready.md` was new, and the data worktree had no tracked change.

- **All ten points pass.**
  - Order and scope.
  - gw_pass and calendar_2627 refuse as pinned and reproduce master's output on real data: `gw15_pass.txt`
    differs only in the generated minute; `xp_v2_all.csv` and the calendar output are byte-identical.
  - The CLAUDE.md section is one inserted block that adds no permission.
  - The checks go from 0 of 8 to 8 of 8. The five named mutants and 11 more of its own are red; 4 survive.
  - Suite 900 OK before and after.
  - The recording path is unmoved: 2,395 GW15 rows, identical apart from `made_at`.
  - The S8d merge conflicts only in `CHANGELOG.md`.
- **Its notes for the chat:**
  1. "The 7 data tests run" holds only after `--restore`. On a fresh `/tmp/data`, 5 run and 2 skip: 15 skips on
     Linux, not 13.
  2. Check 7 reads the script's text only. Surviving mutants: `set -eu`, the no-uv branch exiting 1, an install
     of a hard-coded 3.13. Also, a bare `--data` in calendar_2627 falls back to the default.
  3. `git worktree add --detach /tmp/data origin/data` fails on a single-branch clone ("invalid reference"). It
     works on a normal clone. How the cloud clones is not known here.
  4. The setup script replaces `python3` for the whole session: uv's 3.14, without the image's packages; `pip`
     stays with the old interpreter. If `uv python find` fails, it still prints "linked".
  5. A fresh Windows checkout of `tools/cloud_setup.sh` is CRLF: there is no `*.sh` rule. Paste the text from
     GitHub or `git show`.
  6. The nightly gate imports both changed tools through `tests/`. The first Linux run of the changed code is the
     first nightly after the merge.
  7. Twelve other tools, not ten, keep the sibling default.
  8. An existing but empty data folder still makes the output folder before `MISSING INPUT`. This predates the
     item.
  9. The lessons check's check 2 now fails by design, because of the inserted section.
- **Not verified, with no Linux here:**
  - the setup script on Ubuntu 24.04: the download, which `python3` wins, and the user it runs as;
  - the suite on Linux at `56de99f`;
  - the section's commands in a real cloud clone.
- **Its own reads and writes:** it read three branch heads from public GitHub, with no token. It wrote nothing
  outside its scratch folder except its report.

## The setup script, for the environment's Setup script box

Copy from GitHub or `git show` (a Windows checkout is CRLF):

```bash
#!/bin/bash
# FPL Edge - the cloud environment's Setup script (prereg/cloudready.md, ruling 9a).
# Paste this file's text into the environment's "Setup script" box. It installs the Python minor version the
# nightly pins and nothing else, and links it as python and python3. Keep PY_MINOR equal to python-version in
# .github/workflows/nightly.yml; worklog/cloudready/check.py checks that they agree.
# It always exits 0. If Python cannot be downloaded (Limited network), the session keeps the image's Python and
# says so; the nightly stays the reference for the pinned version.
set -u
PY_MINOR=3.14
say() { echo "cloud setup: $*"; }
if ! command -v uv >/dev/null 2>&1; then
  say "uv: not found; Python $PY_MINOR not installed; python3 is $(python3 --version 2>&1)"
  exit 0
fi
if timeout 240 uv python install "$PY_MINOR"; then
  PY="$(uv python find "$PY_MINOR")"
  BIN=/usr/local/bin
  if [ ! -w "$BIN" ]; then BIN="$HOME/.local/bin"; mkdir -p "$BIN"; fi
  ln -sf "$PY" "$BIN/python"
  ln -sf "$PY" "$BIN/python3"
  say "Python $PY_MINOR at $PY, linked as $BIN/python and $BIN/python3; python3 is now $(python3 --version 2>&1)"
else
  say "Python $PY_MINOR could not be installed (network or timeout); python3 stays $(python3 --version 2>&1); the nightly is the $PY_MINOR reference"
fi
exit 0
```

## Decisions for the chat

1. Notes 1 and 3: amend the new section in two places, with a narrow re-check? The test line would say "after
   `--restore`". The fetch would be `git fetch origin data:refs/remotes/origin/data`, which also works on a
   single-branch clone.
2. The setup script: test it in the next cloud session (priority 3). It shadows `python3` with uv's 3.14 for the
   session, which is the point. If the download fails, the cloud stays on 3.13.
3. Twelve other tools keep the sibling `FPL-data` default without a clear refusal. Extend the refusal in a later
   item?
4. `fpl_nightly.py:139`'s `cd C:\GIT\FPL-data` hint is a runner file. Leave it to a runner landing?
