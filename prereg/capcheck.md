# capcheck: the captain check, GW8-14 (read-only analysis in worklog/)

Committed before any computation for this item. Written Fri 11 Dec 2026, 22:33 UTC; the commit time governs.

- **Name:** proposed by the session (Fri 11 Dec). Boris may rename it.
- **Kind:** information only, read-only. Scripts and outputs live under `worklog/capcheck/`. No tool, runner or
  rule changes; any rule change goes through a pre-registered prospective test (the ruling).
- **Timing:** the ruling asked for the summary by 16:00 UTC. It was received at 22:30 UTC, so the summary comes
  tonight, before the scheduled GW15 message (Sat 12 Dec 08:00 UTC) and the deadline (13:30 UTC).
- The method (data, rules, ties, intervals) is pinned below in a second commit, before any number is computed.

## Rulings, Fri 11 Dec 10:20 UTC (Boris's message verbatim, received at 22:30 UTC by the clock (the session's first `date -u` after it: 22:30:15), 12 hours after its label: after the 16:00 UTC summary time and the 21:00 UTC S8d merge time; for this item: point 1, the item)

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
