# lessons: a "Lessons" section in CLAUDE.md (docs only), and a hooks paragraph (information)

Committed before any edit. Written Fri 4 Dec 2026, 17:01 UTC; the commit time governs. Both points start after
Saturday's landings (Sat 5 Dec), as the ruling says. Name "lessons" proposed by the session for point 1.

## Rulings, Fri 4 Dec 16:55 UTC (Boris's message verbatim)

Rulings (Fri 4 Dec, 16:55 UTC). Record verbatim. Start after Saturday's landings.
1. Add a "Lessons" section at the end of CLAUDE.md: one line per mistake that cost time this season, each pointing to the commit or prereg that records it (time labels from the clock; a ruling counts as received only once it's in prereg; check hard-coded constants such as FREE_TRANSFERS against the live state; the last-four window counts an unplayed gameweek; any others you find). From now on add one line whenever a mistake is found. Docs only.
2. Information, no action: one paragraph on what a Claude Code PreToolUse hook could block before it happens (writes under C:\GIT\FPL-data, force pushes, master pushes during a freeze) versus what the write guard catches after. I'll rule.

## Status

Queued after Saturday's landings (runcommit, then T1/T2). The acceptance tests for point 1 are pinned here before the CLAUDE.md edit.

## Rulings, Fri 11 Dec 10:20 UTC (Boris's message verbatim, received at 22:30 UTC by the clock (the session's first `date -u` after it: 22:30:15), 12 hours after its label: after the 16:00 UTC summary time and the 21:00 UTC S8d merge time; for this item: point 3)

Rulings (Fri 11 Dec, 10:20 UTC). Record verbatim. The GW15 freeze is in force (since 07:30 UTC): tools, worklog and docs only. Nothing the nightly runs changes until after Sat 12 Dec 13:30 UTC.

Today, in this order:
1. Captain check (read-only, in worklog/). For GW8–14:
   - realised captain points under three rules: (a) highest xp_v2 in the XI, any position (current); (b) highest xp_v2 among MID/FWD only; (c) the highest-owned player in the XI;
   - xp_v2 calibration by position for starters: mean forecast v mean actual, with error bands;
   - the weeks where the rule's captain was a defender bought that week (GW14 Hill), with the best MID/FWD option, the xp_v2 gap and the result.
   Also give the three rules' captains for GW15 on the latest data. Post a short summary by 16:00 UTC, because it feeds tomorrow's captain call. No rule change: any change goes through a pre-registered prospective test.
2. S8d, only once (1) is posted (offline tools, allowed in the freeze), as ruled on 4 Dec: planner_live plans with the free-transfer count from the transfer log (cap 5; a missed deadline counts as a roll), prints it with "confirm in the app", accepts an override; gw_pass shows it. Tests: a rolled week, a missed deadline, the cap. Merge only after tests, verifier PASS and a clean write guard, and before 21:00 UTC tonight. Otherwise after the deadline: the scheduled GW15 message works around it.
3. Lessons section at the end of CLAUDE.md (docs only), as ruled on 4 Dec.
4. Information: can W6's last-four window also skip gameweeks a player missed through suspension (Thiago GW11–13)? Say whether the data allows it.

Not today, because they touch the nightly: runcommit, T1/T2, W5, histtests.
Advance approval under the BUILD_PLAN Part B rule, re-dated: runcommit lands Sat 12 Dec 19:30–21:00 UTC, first; T1/T2 after it the same night, else the next free night. W5 and histtests stay on Boris's click.

Standing rule: a WARN or FAIL stops that item only; park it and carry on.

- **Effect here:** point 1 of the 16:55 ruling of 4 Dec is due today, after points 1 and 2.

## Acceptance (point 1), pinned Fri 11 Dec before the CLAUDE.md edit; the commit time governs

Docs only: `CLAUDE.md` alone changes. No test is added to the suite, because the nightly runs the suite and a new
test would change what the gate runs (the 20:15 ruling's reasoning for histtests). The checks run once, from a
one-off script, `worklog/lessons/check.py`:

1. `CLAUDE.md` ends with a section headed `## Lessons`, and no `## ` heading follows it.
2. Everything before that section is byte-identical to `CLAUDE.md` on master before the edit: an append only.
3. Every lesson is one line starting `- `. Each cites at least one pointer: a commit (7-40 hex characters, which
   `git cat-file -e <sha>^{commit}` resolves) or a `prereg/` or `worklog/` path that exists.
4. The four lessons the ruling names are present: time labels from the clock; a ruling counts as received only
   once it is in prereg; hard-coded constants such as `FREE_TRANSFERS` checked against the live state; the
   last-four window counts an unplayed gameweek.
5. The section says that one line is added whenever a mistake is found.
6. The full suite by discovery passes before and after (`test_fpl.py` reads `CLAUDE.md` sentences).

## Rulings, Sat 12 Dec 00:00 UTC (Boris's message verbatim, received at 23:43 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:43:31), 16 minutes before its label; for this item: point 5, the Python alias)

Rulings (Sat 12 Dec, 00:00 UTC). Record verbatim.
S8d:
1. W1: yes. Prereg addendum first, then a test that the named plans follow --free-transfers.
2. W2: yes, regenerate three_moves.txt with its run.txt.
3. The four test_S8c tests passing free_transfers=1 explicitly: accepted. They pin the old ruled behaviour on purpose.
4. Once 1–2 are done and a narrow verifier re-check is PASS, S8d is approved in advance (Part B rule, nine conditions) to land Sun 13 Dec 19:30–21:00 UTC. Not Saturday: Saturday night stays runcommit first, then T1/T2, as approved.
5. Python alias: Boris will turn off the python App execution aliases. Afterwards check `python --version` and `py -0p`, re-run the four tests and report. If python isn't on PATH once the alias is off, say so; don't change PATH yourself.
6. Yes: pre-register from GW16, prereg before any number.
   (i) Decisive test: a position offset for xp_v2 (GK/DEF/MID/FWD), fitted on GW8–15 starters, judged on squared error for starters in GW16–20 against uncorrected xp_v2, with the bar and interval method pinned up front. If it passes, corrected xp_v2 picks the XI and captain under the existing rule (a).
   (ii) Information only: realised captain points under (a), (b) MID/FWD only and (c) highest-owned, tracked GW16–25.
7. GW15 captain is Haaland, vice De Cuyper: a human-layer call on the capcheck calibration (starters' FWD +1.21 [+0.68, +1.77] v DEF +0.09). Record it in worklog/gw_pass/gw15/ for grading as an override of rule (a), with that reason.

- **Effect here:** after Boris turns the alias off, the session checks `python --version` and `py -0p`, reruns
  the four tests and reports. It does not change PATH.

## Rulings, Sat 12 Dec 00:00 UTC, continued (Boris's message verbatim, received at 23:56 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:56:54), 4 minutes before its label; for this item: point 8, the Python aliases: nothing more)

Rulings (Sat 12 Dec, 00:00 UTC, continued). Record verbatim.
8. Python aliases: already checked by you (3.14.7, four tests pass). Nothing more.
9. Item cloudready (tools, docs, setup script only; allowed in the freeze; prereg first). Goal: a Claude Code cloud session on borisdanihel-dev/FPL (Ubuntu 24.04, Python 3.x with uv preinstalled, Limited network) can do everything the PC session does, without the PC. Do it after the S8d re-check and before tonight's 19:30 UTC landings; if it doesn't fit, after the landings.
   a. A cloud setup script (Bash, under 5 minutes) that installs the Python minor version the nightly pins (e.g. with uv) and nothing else. Give it to Boris as text to paste into the environment's Setup script box.
   b. Everything the protocol needs that lives only on the PC goes into the repo or gets a cloud equivalent: the verifier's agent definition (.claude/agents/ if it's user-level now), the write guard's read-only data reference (a detached worktree of the data branch instead of C:\GIT\FPL-data), and any Windows-only paths in tools or tests.
   c. A short "Running in the cloud" section in CLAUDE.md: start from master, read the state file, push only what the protocol already allows, and never run a cloud session and the PC session on the repo at the same time.
   d. The full suite must pass on Linux. Report anything that's skipped there and why.
   e. Boris is running a read-only smoke test in a cloud session tonight and will paste its report. Use it as the list of what to fix; don't re-discover it.

- **Effect here:** none; the check is recorded in `worklog/lessons/notes.md` (`81f71c9`).
