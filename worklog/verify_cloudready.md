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

## Re-check (Sat 12 Dec, the amendment for ruling point 1)

- **Verdict: PASS**, with 8 notes for the chat. Note 1 is a decision for Boris; none blocks the merge.
- Verifier: the `backtest-verifier` agent, model Fable 5.2 (`claude-fable-5-2`), effort as launched (agent file:
  high; I cannot read the effort from inside the run). The agent file on disk was read first; it equals the
  loaded instructions.
- Run: Sat 12 Dec 2026, 02:36 to 02:55 UTC by the clock (`date -u` at the start 02:36:03, when this section was written 02:55:26).
- Verified: local branch `cloudready-fix`, head `5c27da9`, the five commits after `17605ea`. Python 3.14.7,
  Windows 11, Git Bash, git 2.55.0.
- Scope: only what changed since `17605ea`. The report above stands for the rest.
- Everything ran in my own clones under `<scratch>/vcr2`. No session transcript or draft report was read.
- Data: the worktree `<scratch>/s8d_data` at `ff3b212`, read only: 402 files, none modified since my start, git
  status clean, 12 ignored working exports. Nothing was run in `C:\GIT\FPL-data`.

### Public GitHub reads (no token, no gh, no credential helper)

| Time (UTC) | URL | Result |
|---|---|---|
| 02:48:34 | `https://api.github.com/repos/borisdanihel-dev/FPL/branches/master` | head `077f20f`, committed 02:17:14Z |
| 02:48:35 | `https://api.github.com/repos/borisdanihel-dev/FPL/branches/data` | head `ff3b212` |
| 02:48:36 | `https://api.github.com/repos/borisdanihel-dev/FPL/branches/cloudready-fix` | 404, not pushed |
| 02:49:00 | `https://github.com/borisdanihel-dev/FPL.git`, clone `--single-branch --branch master --filter=blob:none --no-checkout` | `origin/master` `077f20f`, no `origin/data` |
| 02:49:02 | the same remote, `git fetch origin data` (the old fetch) | rc 0, `FETCH_HEAD` `ff3b212`, still no `origin/data` |
| 02:49:03 | the same remote, `git fetch origin data:refs/remotes/origin/data` (the new fetch) | rc 0, `origin/data` `ff3b212` |
| 02:49:04 | the same remote, `git fetch` | rc 0, `origin/data` unchanged |

The prereg commits are on the public master; the check, the edit and the green run are not pushed.

### 1. Order and verbatim: PASS

| Commit | Commit time (UTC) | Files |
|---|---|---|
| `c8df2ca` | 02:15:50 | the six prereg files (`datarefusal.md` new) |
| `077f20f` | 02:17:14 | `prereg/cloudready.md` (the amendment's design) |
| `29ee866` | 02:21:01 | `worklog/cloudready/fix_check.py`, `fix/red/check.txt`, `fix/red/run.txt` |
| `3e7adb9` | 02:21:24 | `CLAUDE.md` |
| `5c27da9` | 02:22:10 | `fix/check.txt`, `fix/run.txt` |

- The history is linear: each commit has one parent, the row above it; `c8df2ca`'s parent is `17605ea`.
- The working files in `C:\GIT\FPL` agree: `fix_check.py` last written 02:20:26, the red run 02:20:31 to
  02:20:54 on `077f20f`, `CLAUDE.md` last written 02:21:19, the green run 02:21:25 to 02:21:52 on `3e7adb9`.
- Verbatim: I typed Boris's message from the launch prompt into a file (1022 bytes, 6 lines, the en dash in
  "19:30–21:00" as UTF-8). Each of the six prereg files at `5c27da9` holds exactly one copy, byte for byte, as
  whole lines, first present at `c8df2ca`. No file holds a second or partial copy.
- Append only: for the five older prereg files, the file at `17605ea` is a byte prefix of the file at
  `5c27da9`. No CR byte in any of the six.
- Each heading gives the receipt time from the clock (02:15 UTC, `date -u` 02:15:04), five minutes before the
  message's own label, and says so. `c8df2ca` was committed at 02:15:50.

### 2. The edit: PASS (one wording decision for Boris, note 1)

- `git diff 17605ea 3e7adb9 -- CLAUDE.md` has one hunk with two replacements, both inside "Running in the
  cloud": the Paths bullet (old lines 208-210, new 208-211) and the suite sentence (old 213-214, new 214-215).
- With those two texts put back, the file is byte-identical to `17605ea`'s. `CLAUDE.md` is the same at
  `3e7adb9` and `5c27da9`.
- The section grows by 1 line (22 to 23), stays right before `## Lessons`, longest line 114 as before.
- The fetch is `git fetch origin data:refs/remotes/origin/data`, written before
  `git worktree add --detach /tmp/data origin/data`. It is the only `git fetch` in the file.
- The suite sentence: "The 7 data tests need `--restore` first: on a fresh `/tmp/data` two of them skip (15
  skips on Linux, not 13)." It says what point 1 asks.
- **"after that fetch" is true.** Measured on my clones (check 3): on a single-branch clone and on a
  `--depth 1` clone, after `data` moved on the remote,
  - a plain `git fetch` returns 0 and leaves `origin/data` at the old commit;
  - the old `git fetch origin data` also returns 0 and moves only `FETCH_HEAD`;
  - the refresh command then returns 0 and leaves the worktree on the old commit, with no message.
  Only the explicit fetch moves `origin/data`. With "after a fetch" the bullet would be wrong on the clone that
  point 1's fetch is for, and wrong silently.
- **Is it inside point 1?** Inside its purpose, outside its letter. Point 1 names two lines and gives the fetch;
  it does not mention the refresh sentence. The change is two words in the same bullet, pinned in the prereg
  before the edit and listed there for the chat. I pass it and list it as note 1.
- Two more clauses are the session's words, not the ruling's: "that fetch also works on a single-branch clone"
  (true, measured) and "(15 skips on Linux, not 13)" (arithmetic, check 3; not measured on Linux).

### 3. The claims, in my own clones: PASS

A bare repository in my scratch folder (master `5c27da9`, data `ff3b212`), cloned through `file://`. Git ran
with an empty global config and no system config. Script: `<scratch>/vcr2/chk3.sh`, output `chk3.out`.

| Clone | New commands (fetch, worktree add) | Old commands |
|---|---|---|
| normal | rc 0, rc 0, worktree detached at `ff3b212`, clean | rc 0, rc 0 |
| `--single-branch --branch master` | rc 0, rc 0, worktree detached at `ff3b212`, clean | fetch rc 0, worktree add rc 128 `fatal: invalid reference: origin/data` |
| `--depth 1` (my addition; implies single-branch) | rc 0, rc 0, worktree detached at `ff3b212`, clean | the same failure |

- Refresh after `data` moves (a probe commit on the bare `data`): the section's fetch, then its refresh, put
  the worktree on the probe in all three clones.
- A plain `git fetch` moves `origin/data` on the normal clone only (the bullets of check 2).
- The same against the public repository: the table above (a blobless clone without a checkout, so no
  worktree was made there).
- The 7 data tests, by name, on a fresh worktree of `ff3b212` (no working export, 82 dated ones), with
  `FPL_DATA_DIR` set: 5 ok, 2 skipped. The two are `test_fpl.ExportSchema.test_real_export_if_present` and
  `test_fpl.Budget.test_real_export_value_is_prices_plus_bank`, both "no real export in this folder".
- After `python <clone>/fpl_nightly.py --restore` run in that worktree (12 working exports written, git status
  still clean, the 12 ignored): 7 ok, 0 skipped. Without `FPL_DATA_DIR`: 7 skipped.
- The whole suite by discovery on a second fresh worktree: 900 OK, 6 skipped. With the restored data it is 4
  (check 6). The difference is those two tests and nothing else.
- Linux arithmetic: 11 Windows-only plus 2 that need `historical/2025-26` is 13 (the report above, check 6);
  plus the 2 export tests on a fresh `/tmp/data` is 15. This PC cannot run Linux; see "Not verified".

### 4. fix_check.py: PASS (notes 3 to 7)

- Reading: every folder it makes comes from `tempfile.mkdtemp()`; its own git calls all go through `git_env`
  (every `GIT_*` variable dropped, an empty file as the global config, `GIT_CONFIG_NOSYSTEM=1`, no prompt). It
  reads the repository it sits in through a `file://` fetch. It writes `check.txt` and `run.txt` to `--out`.
- Measured in a fresh clone of `5c27da9` (every file hashed before and after): 0 files added, 2 changed, both
  in `fix/`. With a hostile global git config in the caller's environment (`clone.defaultRemoteName`,
  `init.defaultBranch`, `fetch.prune`) it still gives PASS 4 of 4 and the same bytes.
- The committed records:
  - `fix/red/check.txt` is FAIL 2 of 4 (checks 1 and 3 red, 2 and 4 green); `fix/red/run.txt` names `077f20f`,
    0 modified tracked files. I reproduced it on `077f20f` with the script untracked: the same bytes, sha256
    `6d497f006274...`.
  - `fix/check.txt` is PASS 4 of 4; `fix/run.txt` names `3e7adb9`, 0 modified tracked files, sha256
    `e909c4026478...`. `git show 5c27da9:worklog/cloudready/fix/check.txt` hashes to the same value, and so
    do my four runs on `5c27da9`.
- The data check has teeth: with `--restore` made a no-op in a scratch copy of `fpl_nightly.py`, check 4 goes
  red (FAIL 3 of 4; the two export tests still skip).
- My mutants of `CLAUDE.md` in a scratch clone (`<scratch>/vcr2/mutants.py`, output `mutants.out`): 40 mutants,
  17 red, 23 missed. For mutants that leave the three commands unchanged, checks 3 and 4 cannot differ from the
  baseline (the git check reads `CLAUDE.md` only through the commands; the data check does not read it).

| Group | Red | Missed |
|---|---|---|
| Paths bullet (17) | fetch reverted; worktree add written first; "after a fetch"; refspec misspelt; refspec into a local branch; `+data:`; no `--detach`; refresh to `origin/master`; a second plain fetch; another remote name (10) | "does not work on a single-branch clone"; "Never refresh it with"; the fetch "after" the worktree add with the order of the text kept; `/tmp/dat` in the prose; "writable data reference"; "after that fetch or a plain `git pull`"; "only" dropped (7) |
| Suite sentence (13) | `--restore` not named; "three"; 14; "restored `/tmp/data`"; the old sentence (5) | 15 and 13 swapped; "do not need `--restore`"; "two of them do not skip"; "two of them fail"; "The 9 data tests"; `--restore` "last"; "on Windows"; `FPL_DATA_DIR=/tmp/other` (8) |
| Other bullets of the section (8) | none | "Never `data`" dropped from Pushes; 11 to 12 Windows-only; 2 to 3 historical; "May run at the same time"; 3.13 to 3.12; `git pull` without `--ff-only`; `--restore` dropped from the Commands bullet; a bullet added at the section's end (8) |
| Outside the section (2) | a Lessons line; a standing rule (2) | none |

- The committed text has none of these faults: the byte comparison of check 2 covers the other bullets, and I
  read the two changed bullets word by word.

### 5. Scope: PASS

- `git diff --name-only 17605ea..5c27da9`: `CLAUDE.md`, the six prereg files (`W3fix`, `W5`, `cloudready`,
  `datarefusal`, `histtests`, `runcommit`), `worklog/cloudready/fix_check.py` and the four files under
  `worklog/cloudready/fix/`. Twelve files.
- No runner file, nothing under `tests/` or `tools/`, no workflow. Everything outside `CLAUDE.md`, `prereg/`
  and `worklog/cloudready/` is identical at the two commits (`git diff --quiet`, rc 0).
- No code, workflow or batch file outside `worklog/` names `fix_check` or `worklog/cloudready`.

### 6. The full suite by discovery, fresh clone of 5c27da9: PASS

| Run | Result | Skipped |
|---|---|---|
| plain | 900 tests OK, 271.5 s | 11: the 7 data tests, 2 time-zone database, 2 historical |
| `FPL_DATA_DIR` = `<scratch>/s8d_data` (restored) | 900 tests OK, 273.8 s | 4: 2 time-zone database, 2 historical |
| `FPL_DATA_DIR` = a fresh worktree of mine (my addition) | 900 tests OK, 268.0 s | 6: those 4 and the 2 export tests |

The first two match the session's 900 OK, 11 and 4.

### The agent file's checks

- 1 (point-in-time leak): does not apply; the delta makes no forecast, feature or metric.
- 2 (suite before and after): after, the table above. Before: not rerun; the report above has 900 OK, 11 and 4
  at `56de99f`, and no file the suite reads as code differs since (check 5).
- 5 (recording path): not rerun, for the same reason: no code differs.
- 6 (mutation): check 4.
- 7 (secrets): the 436 added lines hold no key, no `apiKey=`, no Authorization value. `ODDS_API_KEY` appears
  as a name only, where `fix_check.py` removes it from the environment it passes on. The long strings are
  commit ids, SHA-256 values, test names and the scratch path.

### Notes for the chat

1. **Decision: "after that fetch".** Point 1 does not name the refresh sentence. The change is true and needed
   (check 2). Keep it, or say if it should go back to "after a fetch"; that costs two words. The same applies
   to the two added clauses ("that fetch also works on a single-branch clone", "(15 skips on Linux, not 13)").
2. **The refspec has no leading `+`.** If `data` were ever rewritten, the section's fetch would refuse with
   rc 1 and "non-fast-forward" (measured), on a normal clone too. That fits "nothing ever force-pushes to
   data". Information only.
3. **fix_check.py does not prove "nothing else in CLAUDE.md" inside the section.** It compares the text outside
   the section with `17605ea`; inside it, only the Paths bullet and the suite sentence are examined, by
   keyword. All 8 of my mutants of the other bullets pass, `check.py`'s 8 checks included. The design's check
   list says the same ("Outside the section ... unchanged"), so the script does what was pinned; the design's
   point 1 claims more than its checks test.
4. **Keyword checks pass negations.** 15 of my 30 mutants of the two bullets pass (the table). The parts that
   matter most are caught: the fetch, its order, "that fetch", `--restore`, "two", 15.
5. **Temp folders are left behind on Windows.** Each fix_check.py run leaves 2 small folders in the temp
   directory. They come from `test_fpl.DataGate.setUp`, whose cleanup is `shutil.rmtree(...,
   ignore_errors=True)` and cannot delete git's read-only objects; fix_check.py's own folders are removed. A
   full suite run leaves about 200. The PC's temp directory holds 97,798 entries. Older than this item;
   `test_fpl.py` is not in the delta.
6. **With bytecode caching on, fix_check.py writes `__pycache__` folders** in the repository it runs in (the
   root, `tools/`, `worklog/cloudready/`; all git-ignored). In my environment and the session's
   `PYTHONDONTWRITEBYTECODE=1` is set and none is written; `C:\GIT\FPL` has no
   `worklog/cloudready/__pycache__`.
7. **Two small things in older files.** `tools/provenance.py` runs its two git commands (`rev-parse`, `status`)
   with the machine's git config, so "no global or system config" holds for the checks' git, not for the
   `run.txt` lines. `worklog/cloudready/check.py` crashes after its 8 checks when `--out` names a folder that
   does not exist. Neither changes a result here.
8. **The public `data` head is `ff3b212`**, the worktree I was given. Both measurements used it.

### Not verified (this PC cannot run Linux)

- The 15 and the 13 on Linux. The 15 rests on arithmetic and on the Windows runs (4 restored, 6 fresh).
- Whether a Claude Code cloud clone is single-branch, shallow or neither. The section's commands work on all
  three here.
- A worktree made from the public repository: my probe there was a blobless clone without a checkout.

### What I changed outside my scratch folder

- Written: this section, appended to `worklog/verify_cloudready.md`. The file's earlier bytes are unchanged.
- In `C:\GIT\FPL`: only reading git commands (status, log, show, diff, rev-parse, branch, config --get,
  ls-files) and file reads, and it served as the source of my `file://` clones. Its index file was not
  rewritten (last written 02:22:56 UTC, before my start). At the end: head `5c27da9`, status shows this file
  only.
- In `<scratch>/s8d_data`: reads only (the suite with `FPL_DATA_DIR`, `ls`, git status and log).
- **In the PC's temp directory (`C:\Users\Boris\AppData\Local\Temp`): 625 `tmp*` folders, 5,941 files,
  3.8 MB, left by my three suite runs and my first fix_check.py and data-test runs** (note 5). I did not delete them. The
  list is `<scratch>/vcr2/tmp_new_all.txt` (every top-level entry changed since 02:36 UTC). My later
  fix_check.py runs used a temp folder inside my scratch folder.
- Network: the seven public reads in the table. Nothing was pushed, merged or fetched into `C:\GIT\FPL`.

VERDICT: PASS

The ruling is verbatim in all six prereg files, appended and committed before the design, which was committed
before the check, the red run, the edit and the green run. The edit changes two bullets of "Running in the
cloud" and nothing else in `CLAUDE.md`: with them put back the file equals `17605ea`'s byte for byte. Both new
statements hold on my own clones: the explicit fetch makes and refreshes the worktree on a normal, a
single-branch and a shallow clone where the old fetch fails with "invalid reference: origin/data", and exactly
two of the 7 data tests skip on a fresh worktree and none after `--restore`. "After that fetch" is true and
needed, because a plain fetch leaves the worktree silently stale on a single-branch clone; it goes one sentence
beyond the letter of point 1 and is listed for Boris. The item's check reproduces byte for byte, red on
`077f20f` and green on the edit, the scope is twelve docs and worklog files with no runner, test or tool file,
and the suite is 900 OK with 11 skipped plain and 4 with data. The check's gaps (other bullets of the section,
negations) and the temp folders left on Windows are notes; none changes a result.
