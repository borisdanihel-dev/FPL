# GW15 captain: an override of rule (a), recorded for grading (Fri 11 Dec 2026, 23:44 UTC, before the deadline)

Boris's ruling of Sat 12 Dec 00:00 UTC, point 7, verbatim (the whole message is in `prereg/capcheck.md`):

7. GW15 captain is Haaland, vice De Cuyper: a human-layer call on the capcheck calibration (starters' FWD +1.21 [+0.68, +1.77] v DEF +0.09). Record it in worklog/gw_pass/gw15/ for grading as an override of rule (a), with that reason.

## As recorded

| Item | Value |
|---|---|
| Deadline | GW15, Sat 12 Dec 2026 13:30 UTC |
| Decision | captain **Haaland** (FWD), vice **De Cuyper** (DEF) |
| Kind | a human-layer override of rule (a) (highest xp_v2 in the XI, any position) |
| Rule (a) on the latest data | captain De Cuyper (DEF, xp_v2 5.68), vice Haaland (FWD, xp_v2 5.57) |
| Rules (b) and (c), information | (b) Haaland, vice Groß (MID 5.20); (c) Haaland (77.1% owned), vice De Cuyper (52.5%) |
| Data | xp_v2 record made 2026-12-11T11:08:47Z (nightly `ff3b212`); XI = GW14's, no GW15 transfers in the data |
| Source | `worklog/capcheck/capcheck.txt`, section 4 (code `90099c1`, `run.txt` beside it) |

## The reason (from the capcheck calibration, GW8-14, mean actual minus mean xp_v2, 90% bootstrap interval)

| Starters | n | actual - forecast | 90% interval |
|---|---|---|---|
| FWD | 128 | +1.21 | [+0.68, +1.77] |
| DEF | 530 | +0.09 | [-0.14, +0.32] |

The xp_v2 gap is 0.11 (5.68 against 5.57). Among starters, xp_v2 under-forecast forwards by more than a point, and
defenders by about nothing. The intervals do not overlap. The pre-registered test of a position offset is the item
`posoffset` (GW16-20). Until it passes, rule (a) stays the rule, and this week is an override of it.

## For grading (after the GW15 lockdown)

- Score both picks the capcheck way: the captain's points, or the vice's if the captain plays 0 minutes. Report
  override minus rule (a).
- Rule (a) is taken from the last xp_v2 record before the deadline, on the XI actually fielded. If that record or a
  transfer changes rule (a)'s captain, grade against that captain.
- This record does not cover transfers, the XI or the bench.
- If Haaland or De Cuyper is not in the fielded XI, the override as worded does not apply. The grade then says so
  and does not substitute a pick.
