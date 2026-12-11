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
