# Captain check GW8-14: summary (Fri 11 Dec, 22:37 UTC)

Read-only information (`prereg/capcheck.md`, method pinned in `9acb617` before any number). Run on code `90099c1`
and data `ff3b212` (`capcheck.txt`, `run.txt`). No rule change follows.

**Sources:** xp_v2 as recorded before each deadline. For GW11-14 that is the projection log. GW8-10 have no log
record, so the GW pass files stand in; each was committed before its deadline. Ownership comes from the last export
before each deadline.

**1. Realised captain points** (the captain's points; the vice's if the captain played 0 minutes)

| rule | GW8-14 | GW11-14 |
|---|---|---|
| (a) highest xp_v2 in the XI | 28 | 10 |
| (b) highest xp_v2, MID/FWD only | 30 | 18 |
| (c) highest-owned in the XI (Haaland every week) | 37 | 25 |
| actual | 30 | 12 |

Seven weeks are too few to separate the rules. One haul either way would reorder them.

**2. xp_v2 calibration by position** (mean actual minus mean forecast, 90% bootstrap interval)
- **Every forecast player, started or not** (no selection on the outcome):
  - DEF −0.41 [−0.59, −0.23], n 735
  - MID −0.12 [−0.27, +0.03]
  - FWD +0.40 [+0.03, +0.80]
  - GK +0.63 [+0.25, +1.02]
- **Starters only** (the ruling's measure). Starting lifts every position, DEF least: DEF +0.09 [−0.14, +0.32],
  MID +0.43, FWD +1.21 [+0.68, +1.77].
- **Boris's XI** (n 7-28 a position): DEF −0.86 [−1.97, +0.23], MID −1.01 [−1.98, −0.01], FWD +0.90 [−0.62, +2.54].
- **Reading:** xp_v2 runs high on defenders and low on forwards. In the whole pool the DEF and FWD intervals do not
  overlap.

**3. Rule (a) picked a defender bought that week**

| GW | (a), DEF | (b), best MID/FWD | xp gap | result for (a) |
|---|---|---|---|---|
| 10 | Gabriel 6.81, scored 8 | Haaland 5.34, scored 2 | +1.46 | +6 |
| 11 | De Cuyper 5.88, scored 1 | Haaland 5.73, scored 2 | +0.15 | −1 |
| 14 | Hill 6.08, scored 1 | Haaland 5.23, scored 6 | +0.86 | −5 |

- **Every week (a) picked a defender**, bought or not (GW10-14): (a) 18 points, (b) 20.
- The two weeks not in the table: GW12 Muharemović 8 against Groß 2; GW13 Van Hecke 0 against Haaland 8.

**4. GW15 on the latest data** (xp_v2 recorded 11 Dec 11:08Z; the GW14 XI, with no GW15 transfers in the data)

| rule | captain | vice |
|---|---|---|
| (a) | De Cuyper (DEF, xp 5.68) | Haaland (FWD, xp 5.57) |
| (b) | Haaland | Groß (MID, xp 5.20) |
| (c) | Haaland (own 77.1%) | De Cuyper (own 52.5%) |

The gap between (a) and (b) is 0.11 xp, smaller than the DEF−FWD bias in point 2.

**Candidate for later** (not a rule change): a pre-registered prospective test of (a) against (b) from GW16, with
a pass bar fixed in advance.
