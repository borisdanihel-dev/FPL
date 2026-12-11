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
