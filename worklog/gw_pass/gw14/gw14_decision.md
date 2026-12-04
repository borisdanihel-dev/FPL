# GW14 decision — for grading (recorded Fri 4 Dec 2026, 14:09 UTC)

Boris's ruling of Fri 4 Dec 14:10 UTC, point 1, verbatim (also in `prereg/bundle.md`):

1. GW14 decision: plan A' — Mbeumo→Gibbs-White, Calafiori→Hill, roll 1, no chip. XI 4-4-2: Verbruggen; Hill, Muharemović, Gabriel, De Cuyper; Gibbs-White, Groß, Rogers, Rudoni; Haaland, Barry. Bench: Kelleher; Van Hecke, Slater, Thiago. Captain Hill, vice Muharemović. Record it in worklog/gw_pass/gw14/ for grading.

## As recorded

| Item | Decision |
|---|---|
| Deadline | GW14, Sat 5 Dec 2026 11:00 UTC |
| Transfers | Mbeumo (MUN) -> Gibbs-White (NFO, £7.9m); Calafiori (ARS) -> Hill (BOU, £5.8m) |
| Free transfers | 3 available, 2 used, 1 rolled; no hit |
| Chip | none |
| XI (4-4-2) | GK Verbruggen; DEF Hill, Muharemović, Gabriel, De Cuyper; MID Gibbs-White, Groß, Rogers, Rudoni; FWD Haaland, Barry |
| Bench | Kelleher (GK); 1. Van Hecke, 2. Slater, 3. Thiago |
| Captain / vice | Hill / Muharemović |
| Bank after (the export's prices) | £0.2m |

## The numbers behind it (data `a426aa7`; `plans_noban.txt`, `plans.txt`)

- **Plan A'.** Score 9.18 gated and 6.81 lifted, rank 1 of the filtered pool in both. The filter drops purchases one
  booking from a ban, Boris's ruling of 13:45 UTC.
  - Weekly gain GW14-19, gated: +3.6, +1.7, +2.5, +2.1, +2.0, +2.1.
- **The XI and bench** are exactly the gated xp_v2 pick for A'. XI + captain = 59.78 xp_v2.
- **GW14 xp_v2:**

  | Player | xp_v2 | Player | xp_v2 |
  |---|---|---|---|
  | Hill (C) | 6.03 | Muharemović (VC) | 5.70 |
  | Haaland | 5.26 | Gabriel | 5.16 |
  | De Cuyper | 4.98 | Gibbs-White | 4.92 |
  | Groß | 4.86 | Barry | 4.85 |
  | Rogers | 4.45 | Rudoni | 4.32 |
  | Verbruggen | 3.21 | Kelleher (bench) | 2.51 |
  | Van Hecke (bench) | 4.28 | Slater (bench) | 3.18 |

  Thiago has no xp_v2 (the 45-minute gate); if he plays it would be 4.32.
- **Captain:** by the frozen rule, the highest xp_v2 in the XI.
- **Known risks at the deadline (`flags.txt`):**
  - De Cuyper and Groß, both in the XI, and Thiago on the bench are each one booking from a ban in GW14 (P(ban)
    0.300, 0.288, 0.089).
  - Mbeumo's P(start) was 0.50 (point 1f).
  - Hill's GW14 value is 6.03 with the model's P(cs); flattened, 5.78 (realised rate) or 5.66 (model mean).
- **Grading inputs:** the GW14 rows recorded before the deadline in `projection_log.csv`. The re-run and the pass are
  information only and record nothing.
