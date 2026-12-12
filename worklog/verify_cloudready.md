# verify_cloudready: independent verification of item cloudready

- **Verdict: PASS**, with 9 notes for the chat (none blocking) and a list of what this PC could not verify (Linux).
- Verifier: the `backtest-verifier` agent, model Fable 5.2 (`claude-fable-5-2`), effort as launched (agent file:
  high). The agent file on disk (`.claude/agents/backtest-verifier.md`) was read first; it equals the loaded
  instructions.
- Run: Sat 12 Dec 2026, 00:41 to 00:55 UTC by the clock (`date -u` at the start 00:41:25, at the end 00:55:24).
- Verified: branch `cloudready`, head `56de99f`, on master `f468be8`. Python 3.14.7, Windows 11, Git Bash.
- Everything ran in scratch clones under `<scratch>/vcr` (`<scratch>` = the session's scratchpad folder). No
  session transcript or draft report was read.
- Data: the detached worktree `<scratch>/s8d_data` at `ff3b212`, read only. All 402 files had the same size,
  modification time and SHA-256 before and after my runs. Nothing was run in `C:\GIT\FPL-data`.

## Public GitHub reads (no token, no gh)

| Time (UTC) | URL | Result |
|---|---|---|
| 00:47:09 | `https://api.github.com/repos/borisdanihel-dev/FPL/branches/cloudready` | head `56de99f` |
| 00:47:10 | `https://api.github.com/repos/borisdanihel-dev/FPL/branches/S8d` | head `3b1afe8` |
| 00:47:11 | `https://api.github.com/repos/borisdanihel-dev/FPL/branches/master` | head `f468be8` |

All three equal the local remote-tracking refs. `cloudready` is pushed and is not on master.

## The ten checks asked for

### 1. Order, and the design is what was built: PASS

| Commit | Commit time (UTC) | Content |
|---|---|---|
| `9bc5a53` | Fri 11 Dec 23:57:09 | prereg: ruling 9 verbatim |
| `2c1dc47` | Sat 12 Dec 00:30:27 | prereg: the smoke-test report and priorities verbatim |
| `f468be8` | 00:32:05 | prereg: the design |
| `e9ddc8a` | 00:34:18 | `worklog/cloudready/check.py` and the red run |
| `f6c16e6` | 00:34:18 | the change (4 files) |
| `56de99f` | 00:34:28 | the green run's `check.txt` and `run.txt` |

- The history is linear; each commit's parent is the row above it (two state commits sit between `9bc5a53` and
  `2c1dc47`). The three prereg commits touch only `prereg/`.
- The working files in `C:\GIT\FPL` were last written after the design commit: `check.py` 00:32:54, the two
  tools 00:33:14, `cloud_setup.sh` and `CLAUDE.md` 00:34:00. The red run is stamped 00:32:55 on `f468be8`.
- The design's seven points match what was built (point by point in the sections below).
- Information: a scratch draft of the setup script is dated 23:57:25 UTC on 11 Dec, 16 s after the first prereg
  commit and before the design pin. It differs from the committed script and is not a repository change.

### 2. Scope: PASS

`git diff --name-only f468be8..56de99f` lists nine files, all named by the design:

- `CLAUDE.md`, `tools/calendar_2627.py`, `tools/gw_pass.py`, `tools/cloud_setup.sh` (new);
- `worklog/cloudready/`: `check.py`, `check.txt`, `run.txt`, `red/check.txt`, `red/run.txt`.

No `fpl_*.py`, `checks.py`, `test_fpl.py`, `.github/` file and nothing under `tests/`.

### 3. gw_pass: PASS

- **Missing `--data` (command line, `f6c16e6`):** exit 2, one line `MISSING INPUT: no data folder at <path> - pass
  --data DIR, ...`, nothing on stderr, no output folder made.
- **Default sibling missing (command line, in a clone with no `FPL-data` beside it, default `--out`):** exit 2,
  the line names `--data` and the sibling path, `tools/out` was not made.
- **`--data` pointing at a file:** exit 2, same line, no output folder.
- **`bundle()` unchanged:** comparing the syntax tree of every top-level function and class of `f468be8` and
  `f6c16e6`, only `main` differs (4 lines added).
- **Real data, before against after:** both runs exit 0 (45 s and 42 s) and write `gw15_pass.txt`,
  `xp_v2_all.csv`, `run.txt`.
  - `gw15_pass.txt` (243 lines): one line differs, the "generated" minute (00:52 against 00:53 UTC).
  - `xp_v2_all.csv`: byte-identical (SHA-256 `70b0...` on both).
- **`tests/test_bundle.py`:** passes; its "nowhere" case returns 2, now from the new check.

### 4. calendar_2627: PASS

- `--data DIR` on the real folder: exit 0, "38 deadlines from DIR\fpl.sqlite (read-only)".
- The positional DB still works. On the real `fpl.sqlite`, `f468be8` (positional) and `56de99f` (positional)
  give byte-identical output. The `--data` output differs from it only in how the path is spelled on line 1.
- Default: with a byte-identical copy of the database in a sibling `FPL-data`, no argument reads it (exit 0;
  lines 2 on equal master's). With no sibling: exit 1, the line names `--data` and the path.
- Refusals, all exit 1 and naming `--data`: `--data` on a missing folder, `--data` on a folder without
  `fpl.sqlite`, a missing positional path, `--data` with no value. Nothing was created.
- Read-only: `connect()` is unchanged (`?mode=ro`); a write through it fails with "attempt to write a readonly
  database".
- `tests/test_S16.py`: 5 tests, OK.

### 5. tools/cloud_setup.sh: PASS by reading; not run on Linux

`bash -n` passes. The file is 25 lines, ASCII, LF in the repository.

- **Only the pinned version, through uv:** `PY_MINOR=3.14` equals `python-version: "3.14"` in `nightly.yml`.
  The only installer call is `uv python install "$PY_MINOR"`. There is no pip, apt, curl or wget.
- **Time:** the download is under `timeout 240`; the rest is local. That is within 5 minutes, unless uv ignores
  the TERM signal (there is no `-k`).
- **Exit code:** I ran a scratch copy with a stub `uv` (only the link folder changed, and the timeout in the
  hang case):

| Case | Exit | What the session is left with |
|---|---|---|
| uv not found | 0 | the image's Python; the line says so |
| the download fails | 0 | the image's Python; "could not be installed" |
| the download hangs | 0 | the image's Python after the timeout |
| installed, link folder writable | 0 | `python` and `python3` linked there |
| installed, `uv python find` fails | 0 | no link made, an existing `python3` kept; but the line still says "linked" |
| link folder not writable | 0 | links in `$HOME/.local/bin`, which take effect only if that folder is ahead on PATH |
| link folder not writable and HOME unset | 1 | `set -u` stops the script ("HOME: unbound variable") |

- In every case the last line prints the real `python3 --version`, so a session can tell what it got.
- The exit-1 case was seen in Git Bash only. Linux bash may set HOME itself, and a root setup run writes
  `/usr/local/bin`, so this path is unlikely there. Unverified.
- **Risks:**
  - `ln -sf` replaces an existing `/usr/local/bin/python3` with no backup. Every tool in the session that calls
    `python3` then gets uv's 3.14 without the image's installed packages, and `pip` still belongs to the old
    interpreter. The repository is standard library only, so the protocol itself is not affected.
  - If the Setup script runs as root and the session as another user, the link points into root's uv folder and
    `python3` may fail for the session, while the setup line reports success.
  - Whether uv can download 3.14 under Limited network is not known (prereg priority 3 leaves it to the next
    cloud session).

### 6. CLAUDE.md: PASS

- **Placement:** one hunk, 22 lines added, 0 removed. `## Running in the cloud` sits right before `## Lessons`,
  which is still last. With the new section removed, the file is byte-identical to `f468be8`'s.
- **Statements checked against the repository:**
  - `fpl_prepush.py --install` exists; it wrote a working hook in a scratch clone.
  - The 7 data tests are 4 on the real log, 2 on the real export and 1 on the real database. On Windows the
    suite skips 11 plain and 4 with `FPL_DATA_DIR`: the 7 run.
  - The 11 Windows-only tests: 8 "reproduces a Windows file lock" and 3 "runs fpl_run.bat under cmd.exe", all
    under `os.name == "nt"`.
  - The 2 historical skips: `tests/test_S4.py` (needs `historical/2025-26`) and `tests/test_W3.py` (needs
    `FPL_DATA_DIR` and `historical/2025-26`). `historical/` is ignored by git.
  - So the expected Linux skips with `FPL_DATA_DIR` are 13, and 20 without, as the smoke test found.
  - The worktree commands, `--restore` and the refresh command worked in a scratch clone (with a scratch path
    for `/tmp/data`).
- **Permissions:** none added. Every bullet restates an existing rule or narrows it (detached data worktree,
  never `data`, never a force-push, the state file with every push).

### 7. The item's checks and my mutants: PASS

- `check.py` on fresh clones: FAIL 0 of 8 on `f468be8` (check.py copied in, untracked) and on `e9ddc8a`; PASS 8
  of 8 on `f6c16e6` and `56de99f`.
- `run.txt` names `f6c16e6`, 0 modified tracked files. Its SHA-256 for `check.txt` (`40c5...`) equals the
  committed blob's. `red/run.txt` names `f468be8`; its hash (`0a34...`) equals `red/check.txt`'s.
- `f6c16e6` is the item's final code; `56de99f` adds only the two output files.

| Mutant | Red checks |
|---|---|
| gw_pass: the isdir check removed | 1, 2 |
| calendar: the hard-coded `C:\GIT` path restored | 4 |
| calendar: `--data DIR` ignored (two variants) | 5, 6 |
| setup script: `PY_MINOR=3.13` | 7 |
| CLAUDE.md: a Standing rules line changed | 8 |
| CLAUDE.md: a Lessons line changed; a section added after Lessons; the new section moved after Lessons | 8 each |
| gw_pass: output folder made before the check; message without `--data`; return 1 | 1, 2 each |
| calendar: message without `--data` | 3, 5 |
| calendar: the refusal names the default path, not the one given | 5 |
| setup script: a `pip install` added; the final `exit 1` | 7 each |
| setup script: `set -eu` | none (survived) |
| setup script: installs a hard-coded 3.13 while `PY_MINOR` stays 3.14 | none (survived) |
| setup script: the uv-missing branch exits 1 | none (survived) |
| calendar: a bare `--data` falls back to the default | none (survived) |

The five mutants asked for all turn a check red. The four survivors are in note 2.

### 8. The full suite by discovery, fresh clones: PASS

| Commit | Plain | With `FPL_DATA_DIR` |
|---|---|---|
| `f468be8` | 900 ran, OK, 11 skipped | 900 ran, OK, 4 skipped |
| `56de99f` | 900 ran, OK, 11 skipped | 900 ran, OK, 4 skipped |

- These equal the session's numbers. The clones were clean afterwards.
- The 4 skips with data: 2 for the time-zone database (Windows without tzdata) and the 2 historical ones.

### 9. Merge with S8d: PASS

`origin/S8d` (`3b1afe8`) merged into `56de99f` in a scratch clone, then aborted.

- `tools/gw_pass.py` merges without conflict and keeps both changes: `--free-transfers` and its pass-through to
  `bundle()`, and the data-folder check.
- The only conflict is `CHANGELOG.md` (one hunk: the lessons and capcheck entries against the S8d entry), as
  expected; keep both.
- On the merged tree: `check.py` PASS 8 of 8; `test_bundle`, `test_S8d`, `test_S8c`, `test_S16` 54 tests, OK.

### 10. worklog/lessons/check.py: confirmed

On an LF checkout, the lessons check gives 5 of 5 at `a0e8e8e` and at `f468be8`, and 4 of 5 at `56de99f`. Only
check 2 fails. The bytes between the pre-Lessons file and `## Lessons` are exactly the new section; with it
removed, check 2 holds. That is the only reason.

## The agent file's checks

1. Point-in-time leak: not applicable. The item produces no forecast, feature or metric.
2. Clean-checkout test run: PASS (section 8).
3. Evaluation re-run and 4. metric and threshold: not applicable (no pass/fail metric in the prereg). The
   rulings are verbatim in `prereg/cloudready.md`.
5. Recording path: PASS. No file the nightly runs or imports changed. Recording all seven sources on two scratch
   copies of the data, with `f468be8`'s and `56de99f`'s code: the existing 124,390 rows are unchanged in both,
   and the 2,395 new GW15 rows are identical apart from `made_at`.
6. Mutation spot-check: PASS (section 7).
7. Secrets: PASS. The nine files hold no API key, no `apiKey=` URL and no Authorization value. The keyword hits
   are five unchanged prose lines of `CLAUDE.md`.

## Notes for the chat

1. **"The 7 data tests run" needs `--restore` first.** With `FPL_DATA_DIR` on a fresh data worktree, 5 run and
   the 2 real-export tests skip; after `--restore` all 7 run. The section gives `--restore` in the bullet above
   but does not tie it to the suite line. A cloud session that skips it will see 15 skips, not 13.
2. **Check 7 reads the setup script's text only.** It catches a wrong `PY_MINOR`, another installer and a wrong
   final line. It does not catch `set -e`, an early non-zero exit, or an install of another version. The bare
   `--data` branch of calendar_2627 has no check either.
3. **`git worktree add --detach /tmp/data origin/data` fails on a single-branch clone** ("invalid reference:
   origin/data"): `git fetch origin data` then sets only FETCH_HEAD. It works on a normal clone. How the cloud
   clones is not known here.
4. **The setup script replaces `python3` for the whole session** (section 5, risks).
5. **A fresh Windows checkout of `tools/cloud_setup.sh` has CRLF line ends** (`* text=auto`, no rule for
   `*.sh`). Pasted with CRLF, Bash would fail on Linux. Copy the text from GitHub or from `git show`.
6. **The nightly gate imports both changed tools.** Six files under `tests/` import `gw_pass` and `test_S16`
   imports `calendar_2627`, so the merge changes code the gate runs, though no runner or `tests/` file changed.
   The changed lines use only `os.path` and the suite is green here; the first Linux run is the first nightly
   after the merge. A push to `dry/cloudready` would show it earlier.
7. **Twelve other tools have the sibling default, not ten** as the design says: backtest, builder, chips, league,
   minutes_v2, odds_lambda, planner, planner_live, points_pmf, xp_v2, xp_v2_live, xp_v2_replay.
8. **An existing but empty data folder** still makes the output folder before `MISSING INPUT` (exit 2). That is
   the behaviour before the item and outside its pin.
9. **The lessons check depends on line ends.** On a CRLF checkout with an LF `--before` file its check 2 fails
   at `f468be8` too. This predates the item.

## Not verified (this PC cannot run Linux)

- The setup script on Ubuntu 24.04: the download under Limited network, which `python3` wins on PATH, the user
  it runs as, the HOME-unset path.
- The suite on Linux at `56de99f`, plain and with `FPL_DATA_DIR=/tmp/data`. The only Linux run is the smoke
  test's, on the code before the item.
- The section's commands in a real cloud clone, and which pushes the cloud environment lets through.

## What I changed outside my scratch folder

- Written: `worklog/verify_cloudready.md`, this file. Nothing else.
- In `C:\GIT\FPL` I ran only reading git commands (log, show, diff, rev-parse, ls-tree, ls-files, grep, status,
  worktree list) and file reads. `git status` may refresh the index's stat cache. At the end: status clean, head
  `56de99f`, worktree list unchanged, no stash.
- Clones, fetches, the merge, worktrees, the hook install, `--restore` and `--record` all ran in my own clones
  and copies under `<scratch>/vcr`.

VERDICT: PASS

The prereg (ruling, report, design) was committed before the checks and the change, and the nine files changed
are exactly those the design names, with no runner or `tests/` file. gw_pass and calendar_2627 refuse a missing
data folder as pinned, leave `bundle()` and the read-only open untouched, and reproduce master's output on the
real data apart from the "generated" minute. The CLAUDE.md section is one inserted block before Lessons, true of
the repository and adding no permission. The item's checks go 0 of 8 to 8 of 8 on my clones, the five named
mutants each turn one red, the suite is 900 OK before and after (11 skipped plain, 4 with data), the recording
path is unmoved, and the merge with S8d conflicts only in CHANGELOG.md. The notes are small and none changes a
result; the setup script and the Linux suite stay unverified until the next cloud session, as the prereg plans.
