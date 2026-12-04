# GW14 pass — summary (Fri 4 Dec 2026, written 12:49 UTC)

**Scope.** Boris's rulings of Fri 4 Dec 12:35 UTC, point 1 (verbatim in `prereg/bundle.md`, `debd503`). Information
only.

**Inputs.**
- Data `a426aa7` (Fri 10:50 UTC, newer than `9a8984d`); export `fpl_export_gw13_2026-12-04.json.gz`; odds
  `odds_2026-12-04T1049Z`.
- Clean master `debd503`; every `run.txt` shows 0 modified tracked files.

**Files.**
- `gw14_pass.txt`: the bundle (`tools/gw_pass.py`).
- `planner3.txt`: the xp_v2 planner with 3 FT.
- `plans.txt`: gated and lifted, A-D, CS flattening, BB timing.
- `s7_post_transfer.txt`, `flags.txt`.

**Note: the bundle's xp_v2 planner runs with 1 FT.** `tools/planner_live.py` has `FREE_TRANSFERS = 1` (S8c ruling).
`planner3.py` and `plans.py` set 3 at run time; no tool is changed. The bundle's own-xP planner already estimates 3
from the transfer log. The planner searches single moves and pairs only (`tools/planner.py:172`), so plan B
(three moves) is scored but never ranked.

## a. The xp_v2 planner, 3 FT, no hits

- **Gated** (Thiago 0), 38,498 plans:
  - #1 Mbeumo -> Gibbs-White (NFO, 7.9) + Calafiori -> Silva (BOU, 5.2), score 10.39;
  - #2 Van Hecke -> Silva + Calafiori -> Hill, 10.27;
  - #3 Mbeumo -> Ødegaard + Calafiori -> Silva, 9.94;
  - roll: rank 6,363, score 0.00.
- **Lifted** (Thiago if he plays):
  - #1 Van Hecke -> Silva + Calafiori -> Hill, 8.55;
  - #2 Mbeumo -> Gibbs-White + Calafiori -> Silva, 8.02;
  - roll: rank 3,428.
- **Thiago** (BRE; 22 minutes in the last four, status a, chance 100). If he plays (P(start) 1.0): GW14 4.32, then
  4.38, 5.14, 5.32, 5.28, 6.42 for GW15-19.
- **Mbeumo:** P(start) 0.50 as the model has it (point 1f, not lifted); xp_v2 GW14 3.44.

## b. Named plans (score = six-week decayed gain - lost FT value; 3 FT, no hits)

| Plan | Gated score | Lifted score | Planner rank (gated / lifted) | Bank after | GW14 captain / vice |
|---|---|---|---|---|---|
| A: Mbeumo -> Barnes + Calafiori -> Hill | 8.39 | 6.30 | 20 / 31 | 1.9 | Hill 6.03 / Muharemović 5.70 |
| B: A + Rogers -> Wirtz | 6.99 | 4.89 | not ranked (3 moves) | 2.1 | Hill / Muharemović |
| C: Mbeumo -> Wirtz + Calafiori -> Hill | 8.11 | 5.95 | 27 / 41 | 0.3 | Hill / Muharemović |
| D: roll all | 0.00 | 0.00 | 6,363 / 3,428 | 0.5 | Muharemović 5.70 / Haaland 5.26 |

- **Plan A's GW14 XI** (4-4-2, gated):
  - Verbruggen; Hill, Muharemović, Gabriel, De Cuyper; Barnes, Groß, Rogers, Rudoni; Haaland, Barry.
  - Bench: Kelleher, then Van Hecke, Slater, Thiago (0).
  - Lifted: 4-3-3, with Thiago (4.32) in for Rudoni, and Rudoni first on the bench.
- **B and C** have the same back line and captain as A. Each plan's full XI and bench are in `plans.txt`.
- **D's XI:** Mbeumo (3.44) starts. The bench is Kelleher, then Calafiori (3.42), Slater, Thiago.

## c. Clean-sheet flattening (P(cs) alone, GW14-19; (A) the realised 2026/27 rate, (B) the model's mean)

- **Hill** (BOU; realised 5 of 13 = 0.38, model mean 0.36):
  - GW14: 6.03 as is, 5.78 under (A), 5.66 under (B);
  - six-week sum: 33.27 as is, 33.95 under (A), 33.27 under (B).
- **Silva** (BOU) behaves the same: GW14 6.29, six-week sum 34.66.
- **Murillo** (NFO) is the fragile one: realised 1 of 13, so the six-week sum falls from 32.08 to 25.70 under (A).
- **Gain, as is / (A) / (B), and the CS share:**
  - plan A 9.29 / 8.25 / 8.51, CS share 12%;
  - plan C 9.01 / 8.03 / 8.31, 16%;
  - plan B 8.89 / 7.69 / 8.02, 20%;
  - planner #2 (Van Hecke -> Silva + Calafiori -> Hill) 11.17 / 8.02 / 10.38, 42%;
  - planner #1 11.29 / 9.50 / 10.40, 14%.

## d. S7 and bb_timing

- **S7 (own xP).**
  - Current 15: GW14 HOLD (margin +0.15, 90% [-15.8, +15.5]); with both chips held, the GW15 row says PLAY BB.
  - After plan A: GW14 HOLD (+0.36). The rows read HOLD for GW15 and GW16, PLAY FH for GW17 and GW18, PLAY BB for
    GW19.
- **bb_timing after plan A** (xp_v2 Bench Boost value, squad held from GW14):

  | Case | GW14 | GW15 | GW16 | GW17 | GW18 | GW19 | Best week |
  |---|---|---|---|---|---|---|---|
  | Gated | 9.97 | 10.35 | 11.37 | 11.64 | 11.28 | 11.78 | GW19 |
  | Lifted | 14.29 | 14.59 | 15.48 | 16.33 | 15.83 | 15.84 | GW17 |

  GW15 beats GW14 by only +0.38 gated and +0.31 lifted.
- **Answer: after plan A, GW15 is no longer the BB week on either measure.** On the current 15, S7 still has BB in
  GW15. All the margins are small against the intervals.

## e. Flags

- **Our 15:** all status a, no news. Calafiori, Van Hecke, Rudoni and Haaland have chance 100.
- **Cautions:**
  - De Cuyper 4, Groß 4 and Thiago 4: each is one booking from a ban in club match 14 (GW14). P(ban): De Cuyper
    0.300, Groß 0.288, Thiago 0.089.
  - Van Hecke 3, Rogers 3.
- **Targets** (all status a, 1 caution, no news):

  | Player | Price | Starts in last 4 | Minutes in last 4 | xp_v2 GW14 | P(start) |
  |---|---|---|---|---|---|
  | Barnes (NEW) | 6.2 | 4 | 360 | 5.03 | 1.00 |
  | Hill (BOU) | 5.8 | 4 | 360 | 6.03 | 1.00 |
  | Wirtz (LIV) | 7.8 | 4 | 358 | 4.67 | 1.00 (chance 100) |

## Re-run without purchases one booking from a ban (Boris, rulings of Fri 4 Dec 13:45 UTC, point 1; written 13:44 UTC)

**Setup** (`plans_noban.txt`):
- the same data `a426aa7`; code `d835dba`, whose tools are unchanged from `debd503`;
- 20 of the 305 market players are one booking from a ban by S12's rule and are excluded. These include Silva and
  Tavernier (BOU), Murillo, Truffert, Smith, Mykolenko and Mac Allister. The filtered pool is 285.

**Top 3, filtered pool, 3 FT, no hits:**

| Case | # | Plan | Score |
|---|---|---|---|
| Gated | 1 | Mbeumo -> Gibbs-White + Calafiori -> Hill (A') | 9.18 |
| Gated | 2 | Mbeumo -> Ødegaard + Calafiori -> Hill | 8.73 |
| Gated | 3 | Mbeumo -> Barnes + Calafiori -> Hill (A) | 8.39 |
| Lifted | 1 | A' | 6.81 |
| Lifted | 2 | Van Hecke -> Hill + Calafiori -> Elvedi | 6.53 |
| Lifted | 3 | Van Hecke -> Hill + Calafiori -> Justin | 6.48 |

- A: 8.39 gated / 6.30 lifted, ranks 3 and 5. A': 9.18 / 6.81, rank 1 in both.
- Roll: rank 5,261 gated, 2,571 lifted.

**Top filtered plan, A'** (bank after 0.2):
- GW14 xp_v2 XI (4-4-2): Verbruggen; Hill, Muharemović, Gabriel, De Cuyper; Gibbs-White, Groß, Rogers, Rudoni;
  Haaland, Barry.
- Captain Hill 6.03, vice Muharemović 5.70.
- Bench: Kelleher, then Van Hecke 4.28, Slater 3.18, Thiago 0.
- Lifted: 4-3-3, with Thiago 4.32 in for Rudoni, and Rudoni first on the bench.
