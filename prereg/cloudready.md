# cloudready: the protocol runs in a Claude Code cloud session, without the PC

Committed before any work on this item. Written Fri 11 Dec 2026, 23:57 UTC by the clock; the commit time governs.

- **Name:** Boris's (point 9).
- **Kind:** tools, docs and a setup script only. It is allowed in the freeze. No runner file changes. If one turns
  out to be needed, the item stops and asks.
- **Order:** after the S8d re-check. Before the Sat 12 Dec 19:30 UTC landings if it fits, else after them. The
  fix list is Boris's cloud smoke-test report (point 9e), pasted verbatim below when it arrives. The design is
  pinned in a later commit, before any change.
- **Known before the report:**
  - The verifier's agent definition is already in the repository (`.claude/agents/backtest-verifier.md`,
    tracked). No user-level agent exists on the PC.
  - The nightly pins Python "3.14" (`actions/setup-python`, `.github/workflows/nightly.yml`).

## Rulings, Sat 12 Dec 00:00 UTC, continued (Boris's message verbatim, received at 23:56 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:56:54), 4 minutes before its label; for this item: point 9, the item)

Rulings (Sat 12 Dec, 00:00 UTC, continued). Record verbatim.
8. Python aliases: already checked by you (3.14.7, four tests pass). Nothing more.
9. Item cloudready (tools, docs, setup script only; allowed in the freeze; prereg first). Goal: a Claude Code cloud session on borisdanihel-dev/FPL (Ubuntu 24.04, Python 3.x with uv preinstalled, Limited network) can do everything the PC session does, without the PC. Do it after the S8d re-check and before tonight's 19:30 UTC landings; if it doesn't fit, after the landings.
   a. A cloud setup script (Bash, under 5 minutes) that installs the Python minor version the nightly pins (e.g. with uv) and nothing else. Give it to Boris as text to paste into the environment's Setup script box.
   b. Everything the protocol needs that lives only on the PC goes into the repo or gets a cloud equivalent: the verifier's agent definition (.claude/agents/ if it's user-level now), the write guard's read-only data reference (a detached worktree of the data branch instead of C:\GIT\FPL-data), and any Windows-only paths in tools or tests.
   c. A short "Running in the cloud" section in CLAUDE.md: start from master, read the state file, push only what the protocol already allows, and never run a cloud session and the PC session on the repo at the same time.
   d. The full suite must pass on Linux. Report anything that's skipped there and why.
   e. Boris is running a read-only smoke test in a cloud session tonight and will paste its report. Use it as the list of what to fix; don't re-discover it.

## Boris's message of Sat 12 Dec, the cloud smoke-test report and his priorities (verbatim, received at 00:30 UTC by the clock: the session's first `date -u` after it, 00:30:01; point 9e's input and the fix list)

(A first paste of the priorities, with `[report]` in place of the report, was interrupted and resent; this is the message as resent.)

Cloud smoke-test report from Boris's first cloud session (fpl environment, read-only), pasted below verbatim. It's the input for cloudready (ruling 9e). Priorities:
1. "Running in the cloud" section in CLAUDE.md: the path mapping (C:\GIT\FPL -> the clone; C:\GIT\FPL-data -> a detached worktree of data, e.g. /tmp/data), FPL_DATA_DIR set to it so the 7 data tests run, and installing the fpl_prepush.py hook at session start.
2. gw_pass and tools/calendar_2627.py: when the sibling FPL-data folder is missing, fail with a clear message naming --data, never guess.
3. The setup script for Python 3.14 (the VM has 3.11–3.13). Test it in the next cloud session; if it can't download 3.14 under Limited network, say so and we stay on 3.13 for the cloud, with the nightly still the 3.14 reference.
4. The 2 historical/2025-26 skips belong to histtests; nothing new.
5. Windows-only skips (11) and the retired fpl_run.bat / fpl_ship.py: leave as they are.
6. Keep SESSION_STATE_A.md current: the cloud session found it four commits behind master.
---
Suite is running in the background; meanwhile I'm fetching the `data` branch into `/tmp/data` for step 4.
Suite still running (~1,160 lines of output so far); gw_pass reads the dated `.json.gz` exports directly, so no `--restore` is needed. I'll run it once the suite finishes so its timing isn't skewed.
Waiting on the suite (≈590 of ~900+ tests done); I'll run gw_pass as soon as it finishes.
Suite done: 900 ran, OK, 20 skipped, 97 s. Now step 4.
Smoke test finished. I committed and pushed nothing, and no tracked file changed (`git status --ignored` is empty). I deleted the `__pycache__` folders the runs created. `/tmp/data` (a detached worktree) and `/tmp/out` are still there.
1. Master and state

* Master's latest commit is `ba3ae5a` (11 Dec, 23:50 UTC): the posoffset prereg, which pins the method and pass bar before any result. My branch is at the same commit.
* GW15 freeze since Fri 11 Dec 07:30 UTC; deadline Sat 12 Dec 13:30 UTC. capcheck and lessons are done. GW15 captain recorded as Haaland, vice De Cuyper (`1a3ee6f`).
* S8d (the planner's free-transfer count) is built on branch `S8d` but parked: the verifier returned WARN (W1: no test for the named plans; W2: a missing `run.txt`). It merges after the deadline, on Boris's ruling. Queued: runcommit (Sat 12 Dec, 19:30–21:00 UTC), then T1/T2; W5 and histtests wait for Boris's click.
* `SESSION_STATE_A.md` is four commits behind master. Its "NOW" entry is from 23:04 UTC and doesn't mention the 23:43 UTC rulings, the captain record or posoffset.

2. Python: `python3 --version` gives 3.13.18. There is no `python3.14`; 3.11, 3.12 and 3.13 are installed. I installed nothing.
3. Test suite (`python3 -m unittest discover -v -p "test*.py"`, no `FPL_DATA_DIR`): 900 ran in 97 s. Result OK: 880 passed, 0 failed, 0 errors, 20 skipped.

* 11 skips only run on Windows: 3 run `fpl_run.bat` under `cmd.exe`, and 8 reproduce a Windows file lock.
* 7 skips need the real data in `FPL_DATA_DIR`.
* 2 skips need `historical/2025-26`, which exists only on the PC.

4. gw_pass: it completed (exit 0) in 34 s; the PC's GW14 run took 101 s. It wrote `gw15_pass.txt`, `xp_v2_all.csv` and `run.txt`. It used data commit `ff3b212` ("nightly 2026-12-11", committed 11:09 UTC). Tonight's nightly had not committed yet. Two planner lines give different free-transfer counts:

* The xp_v2 planner, which is the default from GW8, says "1 free transfer, no hits". The 1 is hard-coded at `tools/planner_live.py:39`, the bug S8d fixes.
* The S8 planner says "free transfers 2 (estimated from the transfer log; confirm in the app)".

So on master, the default plan for tomorrow's deadline assumes 1 free transfer while the transfer log estimates 2. Confirm the count in the app.
The only missing input was a named plan, "Thiago -> Joao Pedro: … no player named Joao Pedro". The PC runs for GW9–14 show the same line, so it isn't caused by Linux.
5. Windows-specific things I hit

* CLAUDE.md: every path is `C:\GIT\FPL`, `C:\GIT\FPL-data` or `C:\GIT\FPL-b`. It uses PowerShell's `$env:FPL_DATA_DIR` and says Python 3.14.
* State file: Python's install path `/c/Users/Boris/AppData/Local/Python/bin`, and the Microsoft Store alias problem.
* gw_pass's default data folder: `--data` defaults to the repo's sibling `FPL-data` (`C:\GIT\FPL-data` on the PC), which doesn't exist here, so I passed it explicitly. The GW14 PC run also used `--hist C:/GIT/FPL/historical`; this run used the default `hist/`.
* Test skips: the 11 Windows-only skips from step 3. The `historical/` folder behind 2 more skips exists only on the PC.
* Retired files still in the repo: `fpl_run.bat`, which uses PowerShell for the date stamp, and `fpl_ship.py`, which refers to it.
* Found by search, not run:
   * `tools/calendar_2627.py` defaults its database to `C:\GIT\FPL-data\fpl.sqlite`.
   * `fpl_nightly.py:139` tells the user to `cd C:\GIT\FPL-data`.
   * There is cp1252 console handling (`console_utf8`, `fpl_edge.py:3971`), and Windows notes about missing time-zone data in `fpl_sync.py` and `checks.py`. The time-zone tests ran here and passed.
* Not set up in this clone: the `fpl_prepush.py` pre-push hook. That's a once-per-clone step, not a Windows one.

## Design (pinned Sat 12 Dec 00:32 UTC, before any change; the commit time governs)

Scope, from Boris's priorities above. Only these files change: `CLAUDE.md`, `tools/gw_pass.py`,
`tools/calendar_2627.py`, and new `tools/cloud_setup.sh` and `worklog/cloudready/`. No runner file changes and no
file under `tests/`: the nightly gate runs `tests/`, so a test there would change what the nightly runs.
Priorities 4 and 5 change nothing. Priority 6 is the session's duty: the state file is updated with every push.

1. **CLAUDE.md, a section "## Running in the cloud"**, placed before `## Lessons`, which stays the last section.
   At most about 20 lines:
   - never at the same time as the PC session;
   - start from master, read the state file;
   - `python3 fpl_prepush.py --install` at session start;
   - the path mapping: `C:\GIT\FPL` -> the clone; `C:\GIT\FPL-data` -> a detached worktree of `data` at
     `/tmp/data`, refreshed only by a detached checkout of `origin/data`; `C:\GIT\FPL-b` -> none;
   - `FPL_DATA_DIR=/tmp/data` for the suite, so the 7 data tests run;
   - `--restore` and the tools run from `/tmp/data` as on the PC;
   - the Python line (3.14 from the setup script when it can be downloaded, else 3.13, with the nightly as the
     3.14 reference);
   - the expected Linux skips;
   - push only what the protocol already allows.
   No other line of `CLAUDE.md` changes.
2. **The data folder is never guessed.**
   - `tools/gw_pass.py`: if `--data` (default: the repo's sibling `FPL-data`) is not a folder, `main` prints
     `MISSING INPUT: no data folder at <path> - pass --data DIR, ...` and returns 2, before it creates the output
     folder. `bundle()` is unchanged.
   - `tools/calendar_2627.py`:
     - The hard-coded `C:\GIT\FPL-data\fpl.sqlite` becomes the sibling `FPL-data/fpl.sqlite`, found from the
       repository.
     - It takes `--data DIR`, meaning `DIR/fpl.sqlite`.
     - The positional DB argument still works.
     - A missing sibling folder or database prints a line naming `--data` and returns 1, as a missing database
       does today.
   - The ten other tools with the same sibling default are out of scope; they are listed for the chat.
3. **`tools/cloud_setup.sh`, the text for the environment's Setup script box.**
   - It uses Bash. It installs only the Python minor version the nightly pins (3.14), with `uv python install`,
     under a 240 s timeout, and links it as `python` and `python3` in `/usr/local/bin` (or `~/.local/bin` if
     that is not writable).
   - It always exits 0, so a failed download cannot block the environment. It prints what it did, or that the
     cloud stays on its own 3.13.
   - Whether 3.14 downloads under Limited network is tested in the next cloud session (priority 3).
4. **Checks:** `worklog/cloudready/check.py`, standard library, run by hand, with temporary folders only. It
   writes `check.txt` with a `run.txt`.
   - gw_pass with a missing `--data`, and with the default when the sibling is missing: return 2; one line
     naming `--data` and the path; no traceback; no output folder made.
   - calendar_2627 with the default when the sibling is missing, and with `--data` on a folder without
     `fpl.sqlite`: return 1 and a line naming `--data`.
   - calendar_2627 with `--data` on a folder holding a toy `fpl.sqlite`: it reads it.
   - The setup script's version equals `nightly.yml`'s `python-version`. Its text has no `pip`, `apt` or other
     install beyond `uv python install`.
   - `CLAUDE.md`: `## Lessons` is still last, the new section sits right before it, and every other line is
     unchanged.
   - Red first on the current code, then green.
5. **Suite:** before and after, by discovery, on fresh clones on the PC, plain and with `FPL_DATA_DIR`. Linux:
   the smoke test's run (900 OK, 20 skipped) is the before. The after is tonight's nightly gate, and the next cloud
   session with `FPL_DATA_DIR`, where the 7 data tests should run.
6. **Rebase check:** `S8d` also changes `tools/gw_pass.py`'s `main`. A merge of this item and `S8d` is tried in a
   scratch clone; it must apply without conflict.
7. Then the verifier, the write guard, the report, the CHANGELOG and the state file. The item merges to master
   (offline) before the 19:30 UTC landings.

## Rulings, Sat 12 Dec 02:20 UTC (Boris's message verbatim, received at 02:15 UTC on Sat 12 Dec by the clock (the session's first `date -u` after it: 02:15:04), 5 minutes before its label; for this item: points 1-2; point 3 is the item `datarefusal` (prereg/datarefusal.md); point 4 is recorded in prereg/histtests.md and prereg/W5.md; the last two sentences in prereg/runcommit.md and prereg/W3fix.md)

Rulings (Sat 12 Dec, 02:20 UTC). Record verbatim.
1. Yes: fix both lines in CLAUDE.md's "Running in the cloud" section. The 7 data tests need --restore, and two of them skip on a fresh /tmp/data; say that. The fetch is `git fetch origin data:refs/remotes/origin/data` before the worktree add. Narrow re-check, then merge on the same offline path (docs only).
2. Yes: Boris will paste tools/cloud_setup.sh into the fpl environment and run a read-only cloud check after the GW15 deadline. Nothing for you until he pastes its report.
3. Yes, as a later item (offline tools, low priority, after S8d and W5): the clear --data refusal for the twelve other tools that default to the sibling FPL-data.
4. Leave fpl_nightly.py:139 for the next runner landing (histtests or W5, whichever lands first), as a one-line message change listed in that item's prereg.
No runner pushes before the GW15 deadline (Sat 12 Dec 13:30 UTC). Tonight's landings are unchanged: runcommit, then T1/T2, at 19:30–21:00 UTC under the advance approval.

- **Effect here:** point 1: an amendment to the section's suite line (the 7 data tests need `--restore`; two
  of them skip on a fresh `/tmp/data`) and its fetch (`git fetch origin data:refs/remotes/origin/data` before
  the worktree add), pinned below before the edit; a narrow verifier re-check; then the merge to master on the
  offline path (docs only). Point 2: nothing until Boris pastes the cloud check's report.

## Amendment for ruling point 1 of Sat 12 Dec 02:20 UTC (design pinned 02:17 UTC by the clock, before the edit; the commit time governs)

1. **Two bullets of the section change; nothing else in `CLAUDE.md`.**
   - **Paths:** the fetch becomes `git fetch origin data:refs/remotes/origin/data`, before the unchanged
     `git worktree add --detach /tmp/data origin/data`, with a clause that it works on a single-branch clone too.
     The refresh line's "after a fetch" becomes "after that fetch": on a single-branch clone a plain `git fetch`
     does not move `origin/data`, so the refresh is right only after the same fetch. This reading of point 1 is
     listed for the chat.
   - **The suite:** the 7 data tests need `--restore` first. On a fresh `/tmp/data` two of them skip, the two
     that read the working export (`ExportSchema.test_real_export_if_present` and
     `Budget.test_real_export_value_is_prices_plus_bank`), so Linux shows 15 skips, not 13.
   - The section stays right before `## Lessons` and grows by at most 2 lines.
2. **Checks:** `worklog/cloudready/fix_check.py`, standard library, run by hand, temporary folders only. It
   writes `worklog/cloudready/fix/check.txt` with a `run.txt` (`tools/provenance.py`); the red run goes to
   `fix/red/`.
   1. **Text.** In the section: the fetch is the explicit refspec and comes before the worktree add; no other
      fetch of `data`; the refresh says "after that fetch"; the suite bullet names `--restore`, says two of the
      7 skip on a fresh `/tmp/data`, and gives 15 and 13. Outside the section `CLAUDE.md` is unchanged from
      `17605ea`. `check.py`'s 8 checks still pass.
   2. **Git.** A bare repository in a temporary folder holds this repository's `origin/master` and `origin/data`.
      A normal clone and a single-branch clone (`--single-branch --branch master`) are made of it through
      `file://`, so the pack protocol runs as over the network. In each clone the section's own commands, taken
      from `CLAUDE.md` with `/tmp/data` replaced by a temporary path and run without a shell, must make a
      worktree at the bare `data` tip. Then a probe commit (the same tree) is added to the bare `data`; the
      section's fetch and refresh commands must move the worktree to it. Git runs with no global or system
      config. Expected red on the old text (the single-branch clone's worktree add fails), green on the new.
   3. **Data tests (the measurement behind the sentence; the same on both texts).** With `FPL_DATA_DIR` on the
      normal clone's fresh worktree, the 7 data tests, run by name, skip exactly the two export tests; after
      `fpl_nightly.py --restore` in that worktree, none skips.
3. **Suite:** before and after, by discovery, plain and with `FPL_DATA_DIR`. A docs-only change: the results
   must be identical.
4. **Then:** a narrow verifier re-check of this amendment, appended to `worklog/verify_cloudready.md`; the write
   guard; a section in `worklog/cc_2026-12-12_cloudready.md`; a new CHANGELOG entry; the state file; the merge
   to master on the offline path.

## Rulings, Sat 12 Dec 12:30 UTC (Boris's message verbatim, received at 12:26 UTC on Sat 12 Dec by the clock (the session's first `date -u` after it: 12:26:27), 4 minutes before its label; for this item: points 1-2; point 3 is recorded in prereg/dgcleanup.md; the last two sentences in prereg/runcommit.md and prereg/W3fix.md)

Rulings (Sat 12 Dec, 12:30 UTC). Record verbatim.
1. Keep "after that fetch" and both added clauses ("that fetch also works on a single-branch clone", "15 skips on Linux, not 13"): accepted as part of point 1.
2. The keyword checks: leave them. If the "Running in the cloud" section changes again, compare it line by line then. No new item.
3. DataGate temp folders:
   a. One-off cleanup now, approved by Boris: delete only the temp folders that test_fpl.DataGate.setUp created (match its exact prefix; older than 1 hour so a running suite isn't hit). Clear the read-only attribute first where needed. Touch nothing else in %TEMP%. Report how many folders were removed and the %TEMP% entry count before and after.
   b. Later item (name it): DataGate cleans up after itself (tearDown or addCleanup that handles git's read-only files). It's a tests/ change, so it goes through the nightly gate on a landing night, after histtests and W5, on Boris's click.
No runner pushes before the GW15 deadline (13:30 UTC). Tonight is unchanged: runcommit, then T1/T2, 19:30–21:00 UTC under the advance approval.

- **Effect here:** none. The amendment stands as merged (`1acce8f`); the hand-run checks stay keyword-based; a
  later change to the section gets a line-by-line comparison then.
