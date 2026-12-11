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

## Method (pinned Fri 11 Dec, before any number is computed; the commit time governs)

Data: `C:\GIT\FPL-data` at `ff3b212` (nightly 2026-12-11), read only. GW8-14 all have `finished = 1` and
`data_checked = 1`. Entry 3073318. Script: `worklog/capcheck/capcheck.py` (standard library, `python -I`),
output `worklog/capcheck/capcheck.txt` with a `run.txt` from `tools/provenance.py`.

- **The XI:** `picks` positions 1-11 for the event, as picked before the deadline (no autosubs). GW13 is the team
  carried over from GW12 (missed deadline); the rules still apply to it.
- **xp_v2, point in time, one source per week:**
  - GW11-14: `projection_log.csv`, source `xp_v2`, the last `made_at` before the event's deadline.
  - GW8-10: no `xp_v2` record exists in the log. The GW pass's `worklog/gw_pass/gwN/xp_v2_all.csv` stands in:
    each ran and was committed before its deadline (GW8 run 14:25Z, commit 14:26Z, deadline 17:30Z on 23 Oct;
    GW9 13:14Z / 13:14Z, deadline 11:00Z on 31 Oct; GW10 09:22Z / 09:23Z, deadline 18:30Z on 6 Nov). Labelled
    by source in every table.
  - Information only: for GW11, 12 and 14, where both exist, the captain each source gives under (a) and (b).
- **Ownership (rule c):** `owned_pct` from the newest export (`exports/fpl_export_*.json.gz`) whose `generated`
  time is before the deadline.
- **Rules.** Captain = the top of the ordering; vice = the second.
  - (a) xp_v2 descending over the XI.
  - (b) xp_v2 descending over the XI's MID and FWD only.
  - (c) `owned_pct` descending over the XI.
  - Ties: xp_v2 descending, then `owned_pct` descending, then player id ascending.
- **Realised captain points:** the captain's GW `total_points` (from `player_gw`; a double gameweek sums its
  rows), which is what the armband adds. If the captain played 0 minutes, the vice's points count instead
  (FPL's rule); if both played 0, 0. Per week and summed over GW8-14 and over GW11-14 (the log weeks). Beside
  them, information: Boris's actual captain and his points (GW7's triple captain is outside the window).
- **Calibration of xp_v2 by position (GW8-14, the same source per week):**
  - Primary (the ruling's "starters"): every player with an xp_v2 forecast and `starts >= 1` that GW.
  - Secondary: every player with a forecast > 0, whether or not he started (no selection on the outcome:
    conditioning on starting raises the actual mean for every position).
  - Third: Boris's XI only (small sample).
  - For each: n, mean forecast, mean actual, mean (actual - forecast) with a 90% bootstrap interval (player-weeks
    resampled, 4,000 draws, seed 20261211). Player-weeks within one match are correlated, so the intervals are
    too narrow if anything; stated in the output.
- **Defenders bought that week:** every week where rule (a)'s captain is a DEF whose `transfers` row has that
  event. For each: rule (b)'s captain (the best MID/FWD option), the xp_v2 gap ((a) minus (b)), and both
  players' points.
- **GW15 on the latest data:** xp_v2 from the last GW15 `xp_v2` record (`2026-12-11T11:08:47Z`); ownership
  from the newest export. Applied to the GW14 XI (no GW15 transfer is in `transfers`), plus the 15's top five by
  xp_v2 with position and ownership, for context. Not a captain call: that is the GW15 message's.
- No rule change follows from this; a change needs a pre-registered prospective test (the ruling).

## Rulings, Sat 12 Dec 00:00 UTC (Boris's message verbatim, received at 23:43 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:43:31), 16 minutes before its label; for this item: point 7, the GW15 captain; point 6, the follow-up test, pre-registered as its own item)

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

- **Effect here:** point 7 is recorded in `worklog/gw_pass/gw15/captain.md` before the GW15 deadline. Point 6
  is the item `posoffset` (`prereg/posoffset.md`). capcheck's own outputs do not change.
