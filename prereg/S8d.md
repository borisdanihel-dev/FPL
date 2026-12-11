# S8d — the xp_v2 planner takes its free-transfer count from the transfer log (offline tool)

- **Name:** proposed by the session (Fri 4 Dec). S8 is the planner and S8b and S8c exist, so this is the next S8
  letter. Boris may rename it.
- **Status:** queued after GW14. This file holds the ruling only. The design and the tests are pinned here before
  any code.
- **Kind:** offline tool (`tools/planner_live.py`, `tools/gw_pass.py`). The nightly imports neither, so there is no
  runner landing.
- **Where it came from:** the GW14 pass (`worklog/gw_pass/gw14/gw14_post.md`). `planner_live.FREE_TRANSFERS` is
  fixed at 1 (the S8c ruling), while the own-xP planner estimates 3 from the transfer log (`E.estimate_free_transfers`).
- **Point 4** below is a separate candidate (ban risk priced into the planner), recorded here because it is the
  same planner; no action now.

## Rulings, Fri 4 Dec 13:45 UTC (Boris's message verbatim; for this item: point 3, and point 4 as a later candidate)

Rulings (Fri 4 Dec, 13:45 UTC). Record verbatim.

1. GW14 quick re-run (information only, same data a426aa7, same scripts): xp_v2 no-hit planner, 3 FT, gated and lifted, with purchases excluded for anyone one booking from a ban (Silva, Tavernier and any other player S12 flags at 4 cautions). Reason: both current top plans buy Silva (P(ban) ~0.32 a match); a ban inside the horizon is likely and the planner doesn't price it. This is this week's human-layer call, not a rule change.
Report the top 3 plans from the filtered pool, gated and lifted, plus A' = Mbeumo→Gibbs-White + Calafiori→Hill, beside A (8.39 / 6.30). For the top filtered plan: GW14 xp_v2 XI, captain, vice, bench order, bank after. Post it as a short table.

2. W6: name accepted.

3. Planner free transfers: yes, queued after GW14. The xp_v2 planner takes the FT count from the transfer log the way the own planner does (cap 5; a missed deadline counts as a roll), prints the count with "confirm in the app", and accepts an explicit override. Tests: a rolled week, a missed deadline, the cap. Prereg first; offline tool, so no runner landing. As information, also report the cost of adding three-move plans to the search when FT >= 3.

4. Candidate for later, no action now: pricing ban risk into the planner (expected missed matches from S12's rate x P(start)). Draft a one-paragraph prereg sketch when there's time.

## Rulings, Fri 4 Dec 14:10 UTC (Boris's message verbatim; for this item: point 2, the name S8d accepted)

Rulings (Fri 4 Dec, 14:10 UTC). Record verbatim.
1. GW14 decision: plan A' — Mbeumo→Gibbs-White, Calafiori→Hill, roll 1, no chip. XI 4-4-2: Verbruggen; Hill, Muharemović, Gabriel, De Cuyper; Gibbs-White, Groß, Rogers, Rudoni; Haaland, Barry. Bench: Kelleher; Van Hecke, Slater, Thiago. Captain Hill, vice Muharemović. Record it in worklog/gw_pass/gw14/ for grading.
2. S8d name accepted.

## Rulings, Fri 4 Dec 20:15 UTC (Boris's message verbatim, received at 20:14 UTC by the clock (the session's first `date -u` after it: 20:14:38); for this item: point 5)

Rulings (Fri 4 Dec, 20:15 UTC). Record verbatim.
1. Name histrepo: accepted.
2. The six PC files stay read-only: yes. historical/ on the PC is the reference copy.
3. hist/ stays on master: yes. A 10.8 MiB clone is fine, and one checkout everywhere is the point.
4. Point test_S4, test_S5 and test_W3 at hist/: yes. Because they then run in the nightly's test gate, treat this as a runner change: prereg, dry run, a landing night after runcommit and T1/T2, Boris's click. Confirm the tests are offline and deterministic, and report how long they add to the gate.
5. S8d priority: start after Saturday's landings and land it before Fri 11 Dec 07:30 UTC. That's an offline tool change, same path as histrepo. The scheduled GW15 deadline message runs Sat 12 Dec 08:00 UTC and should get the right free-transfer count from the tool itself. Tests as ruled: a rolled week, a missed deadline, the cap of 5.
6. The block about PRs #37–#40 / decisions #41–#42 belongs to another project (pasted by mistake). Right call to apply nothing; nothing to record beyond that.

- **Status from this ruling:**
  - Starts after Saturday's landings (Sat 5 Dec: runcommit, then T1/T2).
  - Lands before Fri 11 Dec 07:30 UTC, the start of GW15's freeze (GW15 deadline Sat 12 Dec 13:30 UTC).
  - Offline tool change, the same path as histrepo: the design and tests pinned here first, then code, tests,
    the verifier, the write guard and a merge to master. No dry run, no landing night.
  - Tests as ruled (13:45 UTC, point 3): a rolled week, a missed deadline, the cap of 5.
- **How the session reads "from the tool itself":** `planner_live` (and `gw_pass`, which runs it) works out
  the count from the transfer log and prints it with "confirm in the app". The nightly imports neither tool, so
  no runner file will carry the count. If the 08:00 UTC message is meant to come from a runner run, that is a
  question for the chat before the design is pinned.

## Rulings, Fri 4 Dec 20:45 UTC (Boris's message verbatim, received at 20:47 UTC by the clock (the session's first `date -u` after it: 20:47:15); for this item: point 2, the scope; point 1, S8d is blocked by neither W5 nor histtests)

Rulings (Fri 4 Dec, 20:45 UTC). Record verbatim.
1. Order confirmed: runcommit and T1/T2 (Sat 5 Dec, advance-approved), then W5, then histtests. W5 and histtests each land on Boris's click, so not before he's back (Mon 7 Dec). Neither blocks S8d.
2. S8d stays in the offline tools, with no nightly change: the scheduled deadline message runs gw_pass itself. Scope: planner_live plans with the free-transfer count taken from the transfer log (cap 5; a missed deadline counts as a roll), not a fixed 1. It prints the count with "confirm in the app" and accepts an explicit override. gw_pass passes the count through and shows it. Tests as ruled: a rolled week, a missed deadline, the cap.

- **Effect here:** this answers the question under the 20:15 ruling. The deadline message runs `gw_pass`
  itself, so the count comes from the offline tools and the nightly does not change. The scope is the one
  above: `planner_live` takes the count from the transfer log (cap 5, a missed deadline counts as a roll),
  prints it with "confirm in the app" and accepts an explicit override; `gw_pass` passes the count through
  and shows it. The design and the tests are pinned here before any code.

## Rulings, Fri 11 Dec 10:20 UTC (Boris's message verbatim, received at 22:30 UTC by the clock (the session's first `date -u` after it: 22:30:15), 12 hours after its label: after the 16:00 UTC summary time and the 21:00 UTC S8d merge time; for this item: point 2; the 21:00 UTC merge time had passed on receipt, so the merge comes after the GW15 deadline (Sat 12 Dec 13:30 UTC), as the point says)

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

- **Effect here:** S8d starts once the captain check (point 1) is posted. It is built and verified on a branch;
  the merge waits until after Sat 12 Dec 13:30 UTC. The scheduled GW15 message works around it.

## Design and acceptance tests (pinned Fri 11 Dec, before any code; the commit time governs)

Branch `S8d` from master `0fd84c8`. Offline: `tools/planner_live.py` and `tools/gw_pass.py` only; the nightly
imports neither (`tests/test_S4`'s import test). Merge after the GW15 deadline (Sat 12 Dec 13:30 UTC), after tests,
verifier PASS and a clean write guard.

- **The count:** the own planner's estimator, `fpl_edge.estimate_free_transfers(d)`, unchanged, on the same
  export the planner reads. 1 FT a gameweek, banked to a cap of 5; a gameweek with no transfers, a missed deadline
  included, rolls one; a wildcard or free hit keeps what was banked. On the latest export (gameweek 14, 11 Dec) it
  gives 2 for GW15 (3 for GW14, 2 used).
- **planner_live:**
  - `FREE_TRANSFERS = 1` is removed. A new `free_transfers(d, override=None)` returns `(k, how)`: the estimate
    with `how = "from the transfer log"`, or the override with `how = "override"`. An override outside 1-5 raises
    `MissingInput`. Nothing is substituted.
  - `plan(data_dir, hist_root, out=print, free_transfers=None)` passes `k` to `PL.rank_plans` and
    `PL.baseline_plan` and prints the line `  free transfers: <k> (<how>; cap 5, a missed deadline counts as a
    roll) - confirm in the app`. The header shows `<k> free transfer(s)`. The result carries `"k"` and `"k_how"`.
  - CLI: `--free-transfers N` (the override).
- **gw_pass:**
  - CLI: `--free-transfers N`, passed to `planner_live.plan`.
  - After the header line, it prints `  free transfers for GW<target>: <k> (<how>) - confirm in the app`, from
    `planner_live.free_transfers` on the same export.
  - The named plans use the override when given; otherwise they are unchanged (`CONFIRMED_FT`, else the estimate).
- **Older worklog scripts** that read `PLV.FREE_TRANSFERS` (`worklog/gw_pass/gw8/bb_timing.py`, `gibbs_white.py`,
  `gw9/bb_timing.py`) now fail loudly if rerun. `gw14/planner3.py` sets the attribute, which the planner no longer
  reads. They are records of past runs and are not edited.
- **Acceptance tests** (`tests/test_S8d.py`, hermetic, toy exports in memory):
  1. **A rolled week:** 1 transfer in GW2, none in GW3 → 2 for GW4.
  2. **A missed deadline:** Boris's shape this season: a 2-transfer week, then a week with no transfers and the
     team carried over (the GW13 miss) → the miss counts as a roll (3 for GW14 from the real counts).
  3. **The cap:** six weeks with no transfers → 5, never 6.
  4. **The override:** `free_transfers(d, 3)` gives `(3, "override")`; 0 and 6 raise.
  5. **planner_live:** with toy inputs (live inputs, squad, budget, `rank_plans` and `baseline_plan` patched to
     record their `k`), both receive the estimate, or the override when given. The printed line holds the count
     and "confirm in the app". The header no longer says "1 free transfer" when the count is 3.
  6. **gw_pass:** `--free-transfers` parses to an int and reaches `planner_live.plan`. The line it prints holds the
     same count as `planner_live.free_transfers` on the same export.
  - **Red first:** on master, tests 1-3 pass (the estimator exists) and 4-6 are red. The planner never reads the
    estimator there; that gap is the bug.
  - **Mutants:** the cap set to 6; the roll removed (a missed week adds 0); `planner_live` back to a fixed 1; the
    override ignored; gw_pass not passing the count. Each must turn a test red.
- **Information** (13:45 ruling, point 3): the cost of adding three-move plans when FT >= 3. On the GW15 data:
  the counts of single and pair candidates evaluated now, the triple count extrapolated, and the time per
  evaluation.
- No re-tuning after viewing results.

## Addendum (pinned Fri 11 Dec 22:56 UTC, before the change it describes; the commit time governs; the label first read 22:57, ahead of the clock, corrected from `date -u`)

The full suite on `4ff3c4c` (fresh clone, real Python first on PATH) ran 911 tests: 1 failure and 3 errors, all
in `tests/test_S8c.py`. The design above did not foresee them. Four S8c tests run `planner_live.plan` or
`gw_pass.bundle` on S8c's toy export, which has no transfer log, so the estimate is now 5 where S8c fixed 1. At 5
the roll is forbidden and the toy's 15 breaks the club cap, so no plan scores.

- **The fix:** those four tests pass `free_transfers=1` to `planner_live.plan` and `gw_pass.bundle`, seven calls
  in all (lines 58, 73, 76, 82, 89, 122 and 258 on `4ff3c4c`). Their toy scenario was built for 1 FT, and their
  assertions are unchanged, `test_the_plans_are_s8s_with_no_hits_and_one_ft`'s k = 1 included. Where the count
  comes from is S8d's own tests' job.
- No other test changes. Acceptance: the full suite passes on the fresh clone, plain and with `FPL_DATA_DIR`.
- A decision for the chat, since the ruling did not name these tests.

## Rulings, Sat 12 Dec 00:00 UTC (Boris's message verbatim, received at 23:43 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:43:31), 16 minutes before its label; for this item: points 1-4; point 5 is recorded in prereg/lessons.md)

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

- **Effect here:** W1: an addendum, then one test that the named plans follow `--free-transfers`. W2:
  `three_moves.txt` regenerated through `tools/provenance.py`, on a commit with nothing modified.
  Then a narrow verifier re-check. The `test_S8c` change stands as accepted. On PASS, S8d is approved in
  advance to land Sun 13 Dec 19:30-21:00 UTC under BUILD_PLAN Part B's nine conditions; not on Saturday.

## Addendum 2 (pinned Fri 11 Dec 23:45 UTC, before the test it describes; the commit time governs): W1 and W2

Ruled Sat 12 Dec 00:00 UTC, points 1 and 2 (verbatim above).

- **W1, the test:** a new class `NamedPlans` in `tests/test_S8d.py`.
  - It runs `gw_pass.bundle`'s planner section on the `boris_like()` toy (target GW14, the estimate 3). The
    expensive inputs are patched: `planner_live.plan` and `planner.live` return nothing to show,
    `planner_inputs` returns a fixed estimate of 2, and `baseline_note` is fixed. `named_plans` is wrapped so the
    test sees the count it receives.
  - Unlike the existing `run_bundle`, the planner section's exceptions are not swallowed.
  - The cases:
    1. Override 4: `named_plans` gets k = 4. The NAMED PLANS line reads
       `free transfers 4 (override), planner estimate 2  [DIFFERS]`.
    2. No override: k = 2. The line reads `free transfers 2 (the planner's estimate), planner estimate 2`, without
       `[DIFFERS]`.
    3. A target in `CONFIRMED_FT` (patched to {14: 1}): an override of 3 wins, with k = 3 and `(override)`. Without
       the override, k = 1 and `confirmed by Boris`.
  - Red first: on `eef27da`'s code with line 388 reduced to `k = CONFIRMED_FT.get(target, inp["k"])` (the
    verifier's W1 mutant), and with the `(override)` label removed. Green on the unchanged code, which is not
    edited.
- **W2:** `worklog/S8d/three_moves.py` writes its output through `tools/provenance.Run`, which writes `run.txt`
  beside it. It is run once on the commit that holds the final code and tests, with no tracked file modified, and
  the output and `run.txt` are committed after. Its counts must equal the earlier run's; its timings are
  information.
- Then the narrow verifier re-check (point 4): W1, W2 and the write guard. The rest stands from `worklog/verify_S8d.md`.
