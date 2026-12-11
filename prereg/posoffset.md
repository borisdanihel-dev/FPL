# posoffset: a position offset for xp_v2, judged prospectively on GW16-20 (plus captain rules tracked GW16-25)

Committed before any number for this item. Written Fri 11 Dec 2026, 23:44 UTC by the clock; the commit time
governs.

- **Name:** proposed by the session. Boris may rename it.
- **Kind:** a model test, offline (worklog/ and tools/ only). It records nothing to `projection_log.csv` and
  changes no runner file. The corrected forecast is a fixed function of the recorded xp_v2 and four frozen
  numbers, so it is point-in-time if the numbers are frozen before the GW16 deadline.
- **Order:** the method, the bar and the interval are pinned in a second commit, before any number. The offsets
  are fitted only after GW15 passes the lockdown guard, and frozen in `CHANGELOG.md` before the GW16 deadline.

## Rulings, Sat 12 Dec 00:00 UTC (Boris's message verbatim, received at 23:43 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:43:31), 16 minutes before its label; for this item: point 6, the item)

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

## Method, bar and interval (pinned Fri 11 Dec 23:50 UTC, before any number for this item; the commit time governs)

Data: `C:\GIT\FPL-data` (read only, pulled), entry 3073318. Script: `worklog/posoffset/posoffset.py` (standard
library, `python -I`), outputs with a `run.txt` from `tools/provenance.py`. Its tests go in
`worklog/posoffset/test_posoffset.py` and are run by hand. They are not under `tests/`, so the nightly gate does
not run them, and this item stays offline.

**The inputs, as `capcheck` defines them** (`prereg/capcheck.md`, Method):
- **xp_v2, point in time, one forecast per player-week:**
  - GW11-20: `projection_log.csv`, source `xp_v2`, the last `made_at` before the event's deadline.
  - GW8-10: the GW pass files `worklog/gw_pass/gwN/xp_v2_all.csv`.
- **Actual:** `player_gw.total_points` for the event. A double gameweek sums its rows.
- **Starter:** `starts >= 1` in the event.
- **Position:** `players.element_type` (1 GK, 2 DEF, 3 MID, 4 FWD).
- **Population:** every player-week with an xp_v2 forecast and starts >= 1.

**(i) The decisive test**
1. **Fit (GW8-15), once.**
   - For each position p, the offset o_p = mean(actual - xp_v2) over the population in GW8-15, unweighted, rounded
     to 2 decimals.
   - It is run only after GW15 passes the lockdown guard (`data_checked = 1` and every fixture `finished = 1`).
   - The four offsets, the n behind each, and the data commit are frozen in `CHANGELOG.md`, timestamped before the
     GW16 deadline (Sat 19 Dec 11:00 UTC).
   - If GW15 has not passed the guard by Sat 19 Dec 09:00 UTC, the session stops and asks. No fit on fewer weeks is
     substituted.
   - The offsets are never refitted inside this test. A refit is a new prereg.
2. **Corrected forecast:** xp_v2c = xp_v2 + o_p, for the player's position, with no clipping.
3. **Judged set (GW16-20):** the population in GW16-20, each gameweek only after its lockdown guard.
   - Every one of the five gameweeks must have a pre-deadline `xp_v2` record. If one has none, the test gives no
     verdict and the question goes to Boris. Nothing is substituted.
4. **Statistic:** for each player-week, d = (actual - xp_v2c)^2 - (actual - xp_v2)^2, and D = the mean of d over
   the judged set. D < 0 means the correction cut the squared error.
5. **Interval:** a 90% percentile bootstrap of D, with 4,000 draws and seed 20261219.
   - It resamples clusters, not player-weeks. A cluster is one fixture: all judged player-weeks of both teams in
     that match.
   - In a double gameweek, a team's player-week goes to that team's earlier fixture in the event.
   - Each draw resamples the clusters with replacement, as many as there are, and takes the mean d over the
     player-weeks drawn.
   - The interval is the 5th and 95th percentiles: in the sorted draws, index int(0.05 x 4000) and
     int(0.95 x 4000) - 1.
6. **The bar:** PASS if D < 0 and the upper end of the 90% interval is below 0. Anything else is FAIL. There is no
   middle verdict.
7. **If it passes:** corrected xp_v2 picks the XI and the captain under rule (a), with the frozen offsets. That
   holds from the first deadline after the verdict, once the verifier has passed it and Boris accepts it in chat
   (CLAUDE.md, model-change protocol). Until then, uncorrected xp_v2 and rule (a) stay.
8. **Information, not part of the bar:**
   - D and its interval per position.
   - The mean (actual - xp_v2) per position in GW16-20.
   - D over every forecast > 0, starters or not. That population has no selection on the outcome.
   - Each week, the XI and captain that corrected and uncorrected xp_v2 would pick for Boris's 15, with their points.

**(ii) Information only: captain rules, GW16-25**
- Each week after its lockdown guard, capcheck's rules on Boris's XI (`picks` positions 1-11), with uncorrected
  xp_v2:
  - (a) the highest xp_v2;
  - (b) the highest xp_v2 among MID and FWD;
  - (c) the highest `owned_pct`, from the newest export generated before the deadline.
- Ties, the vice and the 0-minute rule are as in capcheck. Beside them: Boris's actual captain and his points.
- Reported per week and cumulatively. Nothing is decided from it.
- The GW15 override (`worklog/gw_pass/gw15/captain.md`) is graded with GW15, outside this item.

**The record:** the fit, then each judged week, each as a dated commit under `worklog/posoffset/`. The verdict
after GW20 goes through the backtest-verifier before it is reported.
