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
