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
