# Bundle — the Thursday deadline pass (GW8), information only

The chat's ruling of the morning of 2026-10-19, item 6, pasted verbatim
below with the whole ruling. The template rows are filled in when the
bundle tool starts, before any of its code. Offline under `tools/`
(`tools/gw_pass.py` → `tools/out/gw8_pass.txt`); information only, no
bar, no adoption; it composes the live outputs of S5, S7, S8, S9, S6 and
S12 from the newest snapshot in `C:\GIT\FPL-data`.

Template rows, filled on 2026-10-19 before any bundle code (the rulings
below govern where they differ):

- **Item:** bundle (RULING morning 19 Oct item 6; RULING S8 verifier FAIL
  item (d); RULING morning 19 Oct item 3 for the keeper line). Offline,
  information only.
- **Hypothesis:** none. The bundle composes existing live outputs into one
  file for the Thursday deadline pass; it forecasts nothing of its own.
- **Data:** the newest export and the odds snapshots in `C:\GIT\FPL-data`
  (read-only), the projection log's recorded rows (`own`, `minutes`); run
  first on Thursday from Wednesday night's snapshot, refreshed after
  Thursday's nightly. Its output is `tools/out/gw_pass/gw8_pass.txt` with
  `run.txt`.
- **Definitions pinned (the sections, in order):**
  1. S5 `--live` (`odds_lambda.live`): the fixtures' λ and odds-implied
     clean-sheet probabilities, and our GK/DEF lines.
  2. S7 chip table (`chips.live`): the Bench Boost / Free Hit values per
     gameweek and the next-gameweek call.
  3. S8 (`planner.live`): the top 5 plans on Boris's schedule and the two
     exploratory lines (no hits; buffer 3.0), beside the baseline's choice
     (the best one-week move with a free transfer when its gain > 0, else
     roll, never a hit: `planner.baseline_plan` on the same squad, bank,
     pool and xP). Where the planner's top plan differs from the baseline,
     the baseline is the default and the planner is the note (ruling (d)).
  4. S9 (`league.report`): the league report with its captain and
     effective-ownership tables.
  5. own v xp_v2: our XI, bench order and captain chosen by `own` (the
     recorded row for the next gameweek) and by `xp_v2` (`xp_v2.forecast`,
     not recorded), side by side via `chips.xi_and_bench` (captain = the
     highest projection in the XI, ties by the lower id).
  6. The keeper line (ruling item 3): for our keepers, own's P(start) (the
     recorded `minutes` row) beside S12's keeper lock (`minutes_v2.live`,
     not adopted, information).
  A section whose input is missing prints "missing input: ..." and the
  bundle continues; nothing is substituted.
- **Comparison / metrics / bootstrap / pass threshold:** none; information
  only, no bar, no adoption.
- **Acceptance tests:** each section's header present on a toy; the
  side-by-side XI on a hand case (two projections, two XIs, two captains);
  the keeper line on a hand case; a missing section reported, not
  substituted; `run.txt` written; CLI `python tools/gw_pass.py`; nightly
  isolation; tests in `tests/test_bundle.py`; `test_fpl.py` untouched.

## Ruling morning 19 Oct (verbatim)

RULING morning 19 Oct (lane B); chat review of S9, S8, S12, S13, so the item count restarts at 0:
1. Landing today, after Boris tells you W1's real dispatch is green: the landing branch as your state file describes (revert of 32bf218, S4, S7, S5, S6, S9, the Part C line, plus a header-only overrides.csv), full suite, push, ask Boris for the dry-run click.
2. S8: kept as a screen, information only. Add exploratory lines on the same replay (no bar, no adoption): the planner with no hits, and with the hit buffer at 3.0 instead of 1.5.
3. S12: not adopted. The keeper lock is printed beside own's P(start) in the deadline pass's keeper line, as information.
4. S13: shelved; the hit-rate rule stays; revisit at the GW19 checkpoint.
5. S11 download approved: vaastav data/2024-25 merged_gw.csv, fixtures.csv, teams.csv into historical/2024-25/ (gitignored); record URL, fetch time, SHA-256. Then run S11 as ruled.
6. Thursday bundle, information only: tools/out/gw8_pass.txt with S5 --live (odds clean sheets), the S7 chip table, the S8 top 5 (with no-hit and buffer-3.0 lines), the S9 captain and EO table, own v xp_v2 XI, bench and captain side by side, and the keeper-lock line. A first version Thursday from Wednesday night's snapshot, refreshed after Thursday's nightly.
After S11 and the bundle, stop; Steps 14, 15 and 19 get rulings later.
END RULING

## RULING S8 verifier FAIL (verbatim; this item: item (d): the planner's top plan beside the baseline's choice and the no-hit line; the baseline is the default, the planner the note)

RULING S8 verifier FAIL:
(a) The verifier's final-code replay is the S8 result: rerun it yourself on the final code as s8_run3, record it in a new CHANGELOG entry beside the first run's (both kept, the first marked as the buggy generator's), and re-verify. The bar fails either way; nothing is adopted.
(b) Lost-FT charge: the code's reading stands. Using an FT when k are banked forgoes the (k+1)-th banked FT, so the charge is the schedule's (k+1)-th value. Record it as the prereg's reading; no number changes.
(c) Close the five test gaps before the re-verify.
(d) Disposition: the planner stays a screen. In the Thursday bundle, its top plan prints beside the baseline's choice (best one-week move or roll, never a hit) and the no-hit planner line; where they differ, the baseline is the default and the planner is the note.
(e) Provenance, from now on, both lanes: every output folder holds a run.txt with the commit hash it ran on and its start and end times (UTC), written by the tool itself. A report may cite a run only when that commit equals the item's final code. Before the landing, check every recorded number in S4, S5, S6, S7, S9, S12 and S13 against this; rerun only where it does not hold, and list the result in the landing report. Propose the matching CLAUDE.md line in the landing.
Then continue the morning ruling: the landing after W1's green dispatch, S11 after its download, the Thursday bundle.
END RULING

## Amendment 1 (Boris, 2026-10-19 morning, verbatim; named plans beside the top 5)

Boris confirms 1 free transfer for GW8 (the planner's estimate is right). In the Thursday bundle, score these explicitly beside the top 5, same columns: (1) Thiago -> Joao Pedro, (2) roll the transfer, (3) the best single bench upgrade if Bench Boost is played in GW8.
END

Pinned before any code for it (2026-10-19): the three rows are printed in the S8 section under the top-5 table with the same columns
(score, gain, hits, lost FT, weekly dxP, plan), scored by `planner.evaluate` on Boris's schedule, decay 0.85, the planner's squad,
bank, xP weeks, P(start) and the confirmed 1 free transfer (the planner's own estimate; the bundle prints both and flags a
difference). (1) Thiago -> Joao Pedro: the single swap of our player whose web_name normalises to "thiago" for the market player
whose web_name normalises to "joao pedro" (accents and case stripped; a missing or ambiguous name is reported as missing input;
an illegal swap - budget, club cap, GK+DEF cap - is reported with its reason, never scored). (2) Roll: the empty plan, scored as
the planner scores it (gain 0, no hit, the lost-FT value of rolling with 1 banked = 0). (3) The best single bench upgrade under
Bench Boost in GW8: over the four bench slots of our GW8 XI by own (`chips.xi_and_bench` on the GW8 xP: the sub keeper and the
three outfield bench players) as the outgoing player and every affordable same-position market player (status available,
45+ minutes in the last four) as the incoming one, the legal swap with the highest score when GW8 is valued with all 15
counting (the sum of the 15 projections plus the captain's, the captain = the highest projection) and GW9-13 as the planner
values them (the best XI with the captain); the GW8 term of the weekly dxP is that Bench-Boost gain, labelled. Information only.

## RULING landing + S11 (verbatim; this item: item 3: the header's deadline from fpl.sqlite events.deadline_time)

RULING landing + S11:
1. Boris is clicking the dry run of landing-2026-10-19 now. Land on green, after the chips replay closes the provenance table; put the landing report with that table on the branch before pushing to master. Nothing on master after 21:00 UTC.
2. S11: if the re-verify passes, it is adopted as the share input to the xg half of xp_v2, as S5 was for the bottomup half. Not a decision input on its own; it enters the past-season test of xp_v2, which I rule on once Step 10 lands. Close the verifier's test gap and the two bundle mutation gaps first.
3. Bundle header: read the deadline from fpl.sqlite events.deadline_time, as the runner does.
END

## Answers, Thu 19 Nov night (Boris's message verbatim; for this item: the GW11 deadline pass, points a-e (the GW11 bundle, transfers, chips, the post by Fri 20 Nov 09:00 UTC, Friday's refresh))

Answers, Thu 19 Nov night. Standing rule from now on: a WARN or FAIL stops that item only. Park its questions in the state file and carry on with the next independent item; never sit idle waiting for the chat.

W3fix (lands after the GW11 deadline, on the first free night from Sat 21 Nov):
1. (i) CHIPS's Free Hit screen reads tonight's export, so its flag always matches the base screen.
2. No: the "3+ of our XI not 'a'" trigger counts our best XI before the zero (it exists to catch an injury crisis; zeroing first would hide it).
3. (a) Keep tools/chips.py matched to fpl_chips: one rule everywhere, and the GW pass and planner take the zero too.
4. Yes: add tests for the five surviving mutants before the merge.
5. Yes: print the export's own generated time beside its name in the CAPTAIN and BAN RISK headers.
FM (xp_v2_g2):
6. (A) P(start) uses the last four gameweeks in which the player was not suspended.
7. (A) Score all seven origins, GW4-10.
FJ:
8. Yes: regenerate checkpoint.txt with the landing.
After the GW11 deadline: Sat 21 W3fix (with fj-wip's tests), Sun 22 runcommit plus the price-moves name fix, Mon 23 xp_v2_g2 recorded if its check passed and Boris accepts.

GW11 deadline pass, now (deadline Sat 21 Nov 11:00 UTC; freeze from Fri 20 Nov 05:00 UTC: tools and worklog only):
a. Tonight: git pull --ff-only in C:\GIT\FPL-data; run the GW11 bundle from master (the S8c tools are now on master; clean worktree) on the newest export. Commit gw11_pass.txt, xp_v2_all.csv and run.txt to master under worklog/gw_pass/gw11/.
b. Transfers (2 FTs, bank 0.9, no hits). Thiago is banned GW11-13 (back GW14); Thomas is d 50% (calf). Post the best pairs with and without a Bench Boost in GW11, run twice: under the gate, and with Thiago lifted from GW14 and Thomas at his chance (information, as in GW10). Also the named options: Thiago + Thomas out; Thiago out only (roll one).
c. Chips (the GW11-19 chip plan, information for the chat): S7 on the current 15 and on the two best candidate squads (with and without a Bench Boost), with the GW11-19 lines; bb_timing for a Bench Boost in GW11 against later first-half weeks, on the post-transfer squads.
d. Post, no decisions: the planner, own and xp_v2 side by side, the captain table, the flagged-player block, ban risk, the S7 lines, the transfer tables and bb_timing. By Fri 20 Nov 09:00 UTC.
e. Friday, after Boris's real run (about 15:00 UTC, after the press conferences): refresh the bundle and re-run b and c; commit before 18:00 UTC.
Then, still offline: the FM code and its retrospective check (answers 6-7), then W3fix's tests (answer 4), ready for after the deadline.

## Answers on FM, Thu 19 Nov late (Boris's message verbatim; for this item: its last paragraph, Thomas in the GW11 tables)

Answers on FM, Thu 19 Nov late.
1. Yes: accept the six-origin result (GW5-10); note in the report that GW4's only pre-deadline export predates the player ids and could not change the verdict.
2. Confirmed: the bar is not passed (mean -0.158, 90% [-0.310, -0.016]); xp_v2_g2 is not recorded on Mon 23 Nov. The result stays on record as run.
3. Yes: before the GW15 re-run, print the two information lines (the suspension-window-only player-weeks; our own flagged players) and add an end-to-end test of the check's main().
4. (a) Keep the code's reading: with no archived export a gameweek counts as unsuspended, but a known suspension is still skipped. Record it as an amendment to prereg/FM.md, with the literal reading's figures ([-0.301, -0.009]; same verdict).
5. No: pre-register a new prospective test now, before any GW11 result exists. Data: flagged player-weeks from GW11 onward (deadlines GW11-15) from the archived nightly exports. Primary metric: the paired squared-error difference (v1 - realised)^2 - (v2 - realised)^2, which is the right scoring for expected-points forecasts. Same bootstrap (unit = deadline gameweek, B 10,000, seed 20261018). Bar: 90% lower bound above 0. Absolute error is printed as secondary information. Judge it at GW15 with F-L. Record in prereg/FM.md that the earlier absolute-error bar favoured predicting 0 (462 of 830 scored 0) and that the squared-error figure on GW5-10 (+1.93, 90% [+0.75, +3.12]) was seen before this test was set: that is why the new test uses GW11 onward only.
Thomas in the GW11 tables: his 50% applies in GW11 only, then as normal (the FM 'd' rule Boris approved). Also print the every-week version beside it as information.

## Point e, Fri 20 Nov (Boris's message verbatim; for this item: the GW11 refresh, points 1-6; the last paragraph is item F-N's, drafted after the deadline)

Point e, the GW11 refresh (Boris's real run on master is green). Commit before 21:00 UTC tonight.
1. git pull --ff-only in C:\GIT\FPL-data; re-run the GW11 bundle from clean master on the newest export; commit gw11_pass.txt, xp_v2_all.csv and run.txt under worklog/gw_pass/gw11/ as a new commit.
2. Re-run the transfer tables, S7 and bb_timing on the new export (Thomas 75% in GW11, then normal).
3. Calafiori: his P(start) 0.75 comes from the GW8 22-minute cameo (hip); he started GW7, GW9 and GW10. Re-run the no-BB tables with his P(start) at 1.0 (information). Post the best pair, plus the named options: Calafiori -> De Cuyper + Thomas -> Van Hecke; Calafiori -> De Cuyper alone + roll one; Thomas -> Van Hecke alone + roll one.
4. Clean-sheet sensitivity (information): recompute each of those moves' six-week gain with every team's clean-sheet probability in GW11-16 flattened to its season-average rate (attack, DEFCON and minutes unchanged). Post the gain as is and flattened, and the share that comes from the clean-sheet term.
5. Captain tie (own: Gabriel 3.32 v Haaland 3.03, within 0.3): print xg and bottomup for both, and the opponents' goals scored and conceded (Newcastle at home to Arsenal; Fulham away at City).
6. Post everything here, no decisions.
After the deadline: draft prereg F-N (does flattening fixture-specific clean-sheet probabilities toward the team average improve the no-hit planner on 2024/25?), for Boris's ruling.

### Reading before code (session, Fri 20 Nov 19:50 UTC; information items 3-5, no tool change)
- The newest export: the data branch is still `0a54132` (the 02:35 UTC nightly); no later commit was found at 19:42 UTC, so points 1-2 re-run on the same export as the morning pass, from clean master.
- Point 3: on the lifted matrix of point 2 (Thiago from GW14, Thomas at his chance in GW11, then normal) and, beside it, the gated one; Calafiori's P(start) set to 1.0 in every week GW11-16, nothing else changed; no-BB score as the tables (2 free transfers, bank 0.9, no hits).
- Point 4: only the clean-sheet probability is flattened (the goals-conceded deduction, attack, DEFCON and minutes keep their fixture values), in both xp_v2 blends, every team, GW11-16. Two readings of "its season-average rate", both printed: (A, the literal one) the team's realised clean-sheet rate in its finished 2026/27 league matches before the deadline; (B, information) the mean of the model's own P(cs) over the team's GW11-16 fixtures (the level kept, only the fixture variation removed). "The share from the clean-sheet term" = (gain - gain with every P(cs) set to 0) / gain, XIs re-chosen in each (not additive). The six-week gain = the planner's decayed gain over GW11-16 (no BB).
- Point 5: xg and bottomup = the recorded GW11 rows in projection_log.csv; goals scored and conceded = finished 2026/27 league fixtures in fpl.sqlite, all and by venue.

## GW12 deadline pass, Thu 26 / Fri 27 Nov (Boris's message verbatim; for this item: points 1-5, the GW12 pass; the last paragraph is the schedule of W3fix, runcommit and F-N)

GW12 deadline pass (deadline today Fri 27 Nov 18:30 UTC; GW12 freeze: tools and worklog only). 1 free transfer, bank 0.5; Thiago banned until GW14.
1. git pull --ff-only in C:\GIT\FPL-data; run the GW12 bundle from clean master on the newest export; commit gw12_pass.txt, xp_v2_all.csv and run.txt to master under worklog/gw_pass/gw12/.
2. Transfer tables (1 FT, no hits): the best single moves and roll, under the gate and with Thiago lifted from GW14, and with Calafiori at P(start) 1.0 (his GW8 cameo is still in the window). Also the clean-sheet-flattened gain for the top three moves (information, as in GW11).
3. Captain: Arsenal v City is in our XI both ways. Print the captain table, xg, bottomup and bottomup_lambda for the top four, and the GW12 odds for ARS-MCI (each side's lambda and P(cs)).
4. Chips: S7 GW12-19 lines on the current 15 and on the best post-transfer squad, and bb_timing for GW14 v GW15 (the Bench Boost plan is GW14).
5. Post, no decisions, by 10:00 UTC. After Boris's real run (about 14:00 UTC, after the press conferences): refresh 1-4 and commit before 16:30 UTC.
After the GW12 deadline, runner changes resume (one per night, Boris clicks each real run): Fri 27 W3fix (with fj-wip's tests); Sat 28 runcommit plus the price-moves name fix plus the RMSE column; Sun 29 free. Then the GW13 freeze from Mon 30 Nov 12:30 UTC. Also draft F-N's prereg and post the parked questions in one batch.

### Reading before code (session, Thu 26 Nov 23:45 UTC; no tool change)
- "The newest export": tonight's nightly (Fri 27 Nov, usually committed 02:30-04:00 UTC) is awaited, as for GW11 point a; if it has not committed by 08:30 UTC the pass runs on the newest export then. Mode (d): nothing is pushed to master before it ends.
- Point 2: four matrices, each the planner's xp_v2 GW12-17: gated; Thiago lifted from GW14 (taken as available, P(start) from his starts in the last four); and each of them with Calafiori's P(start) at 1.0 in every week. 1 free transfer, no hits, bank as the export (0.5), Boris's schedule, decay 0.85; the top five single moves and roll, with ranks. The clean-sheet-flattened gain for the top three single moves of the lifted matrix and of the lifted + Calafiori matrix, both readings as in GW11 (A the realised 2026/27 rate, B the model's own mean over GW12-17; the reading is still open), and the clean-sheet share.
- Point 3: the bundle's captain tables (own and S14 on xp_v2); the top four by xp_v2 in our XI, with own, xg, bottomup, bottomup_lambda and xp_v2 as recorded for GW12; the odds row for ARS-MCI from the bundle's S5 section.
- Point 4: S7 (tools/chips.py live, own) on the current 15 and on the post-transfer squad of the best single move of the lifted matrix; bb_timing (bench value on xp_v2, squad held) GW12-17, gated and lifted, GW14 v GW15 read off it.

### Boris's answer on the captain block, Thu 26 Nov night (verbatim)

Captain block scope: list both top fours (by xp_v2 and by own) plus Gabriel, Calafiori and Haaland, as you proposed. Carry on as planned: the real pass after tonight's nightly, the post with the parked questions in one batch by 10:00 UTC.

## Rulings, Fri 27 Nov (Boris's message verbatim; for this item: GW12 refresh, points 1-4, and Weekend (the GW13-19 S7 and bb_timing re-run; F-N's draft goes to prereg/FN.md))

Rulings — Fri 27 Nov (GW12 deadline 18:30 UTC). Standing rule holds: a WARN/FAIL stops that item only; park it and carry on.

GW12 refresh
1. Boris dispatches a real run on master, nothing ticked, ~14:00–15:00 UTC. When green, refresh gw12_post points 1–4 on the new data (XI; captain table with xg/bottomup/P10+; transfers gated + Calafiori-lifted + CS-flat; flags) and commit to worklog by 16:30 UTC. Post a short delta vs data 2efc924: anything that moved >0.3 or changed rank.
2. Flags must include: status/news for all 15, yellow-card counts for our players (Groß), and status of the planner's top targets (Silva BOU, Justin, Tavernier).
3. Current lean: roll (2 FT for GW13), no chip, captain by the frozen rule. Give the numbers; don't re-argue the lean.
4. Freeze applies: tools and worklog only until after the deadline.

W3fix answers
1. Float-sum xi_lex test: yes.
2. Four minor mutant tests: yes, all four.
3. Push dry/W3fix at or after 19:30 UTC tonight. The merge needs Boris's click and must finish before 21:00 UTC. If dry run or verifier isn't green by 20:45 UTC, or Boris isn't available, land it Sat 28 in the same 19:30–21:00 UTC window and move runcommit to Sun 29.
4. CHIPS label shows the generated time: yes.
5. Changelog wording: accepted.

runcommit answers
1. Namesake test against the previous export: yes.
2. FORM MOVERS and GITHUB_SHA tests: yes, both.
3. Option (b): route all three records through checks.code_commit. No decoy.
4. Calibration value checks: yes. RMSE and rconst as drafted, computed on exactly the same rows as MAE, with rconst using the same constant as the existing MAE baseline. Write both formulas into the prereg.
5. "After the GW11 deadline" governs the merge only: confirmed.
6. Order: W3fix first; runcommit (with the Thomas/Thomas price-moves fix and the RMSE column) the next night. Sun 29 is the buffer. Nothing lands after Mon 30 Nov 12:30 UTC (GW13 freeze).

Weekend (after the deadline, tools only)
- Re-run S7 and bb_timing for GW13–19 assuming 2 FT in GW13, Thiago back GW14, and Groß's ban risk. Report BB and FH week candidates with and without the Calafiori lift.
- Draft the F-N prereg (CS shrinkage in the planner) for my review.

## The GW12 refresh, pinned before its code (Fri 27 Nov 12:45 UTC)

- **Data:** Boris's real run of today, accepted when its workflow is green and
  its STATUS warns of nothing new.
- **Code:** clean master at the time, worktree `gw12_code`.
- **Outputs:** everything of the morning (the bundle, `bb_moves.py`,
  `s7_post_transfer.py`, `bb_timing.py`; point 4's chips included, for the
  "no chip" numbers) is rerun into `worklog/gw_pass/gw12/refresh/`, each with
  its run file. The morning's files stay as they are.
- **The flags (point 2), `flags.py`:**
  - for all 15: status, chance, news and news time from the export;
  - for our 15: yellow cards from the export, and S12's caution count with
    "one booking from a ban" and P(ban) (the BAN RISK rule);
  - the same status block for Silva (BOU), Justin (LEE) and Tavernier (BOU),
    and for the top incoming player of each refreshed table if it is not one
    of them.
- **The lean's numbers (point 3), no argument:**
  - roll's score and rank against the best move in each of the four tables;
  - S7's GW12 values of HOLD, PLAY BB and PLAY FH, its margin and its
    same-action share;
  - the frozen captain rule's pick (highest xp_v2 in xp_v2's XI) and the next
    two.
- **The delta against data `2efc924`, `delta.py`:** it reads the morning's
  committed outputs and the refresh's.
  - A number is listed when it moved by more than 0.3. That covers xp_v2 and
    own of our 15 for GW12; the captain block's columns; the plan scores and
    gains in the four tables and the clean-sheet columns; S7's values; and
    bb_timing's weeks.
  - A rank is listed when it changed. That covers XI membership and the
    captains (xp_v2 and own); the order of each table's top five and roll's
    rank; the captain block's order; S7's actions; and bb_timing's best week.
  - Probabilities (P(10+), P(cs)) cannot move by 0.3. They are printed side by
    side and listed on a rank change only.
- **Deadline:** committed to master (worklog only; the freeze holds) by 16:30
  UTC, then a short post.

## Rulings, Fri 27 Nov 15:30 UTC (Boris's message verbatim; for this item: point 3, GW12 locked; points 1 and 2 are W3fix's, in prereg/W3fix.md)

Rulings (Fri 27 Nov, 15:30 UTC):
1. Changelog wording "starts with GW13": accepted — correct.
2. Decimal-tie test (0.1+0.2 v 0.3, decided by the id list): yes. Test-only, in the offline checkpoint tool. It must turn both surviving mutants (xi_key result ignored; Fraction(float(v))) red and pass on real code. Not in tonight's W3fix landing. Land it on any non-freeze day before the GW15 freeze; Sun 29 is fine.
3. GW12 is locked from the refresh: roll, no chip, captain Muharemović, vice De Cuyper, XI and bench as in gw12_post_refresh.md. Nothing more needed for GW12.

## Rulings, Sat 28 Nov 10:25 UTC (Boris's message verbatim; for this item: point 4 a, the GW13–19 S7 and bb_timing re-plan runs on Sunday night's data, committed Monday, not before; report Calafiori's P(start) on that data)

Rulings (Sat 28 Nov, 10:25 UTC). Record verbatim.

1. Boris approves runcommit in advance under the 16:25 UTC rule. It lands tonight, 19:30–21:00 UTC, first. T1/T2 follow if there's time, as already approved.

2. W3fix decision 1: yes, your reading is right. Add to BUILD_PLAN.md Part B under point 1, and as a ninth pre-merge check:
"'Never covers changes to the decision rules, chips or transfers' means:
(a) no chip is played and no transfer is made by anyone but Boris, in the FPL app;
(b) advance approval cannot introduce or change a decision rule (Part C, the frozen chip rule, the three-layer rule) that hasn't already been ruled.
An item that implements a change already ruled and recorded verbatim in its prereg may be approved in advance even if it touches chip, captain or transfer code, but only when Boris names that item explicitly."

3. W3fix decision 2: yes. The verifier may read public GitHub pages and the public API (run list, run metadata, commits) without logging in. Never through gh or any token. Log each read in its report with the URL and time. Add this to the agent file.

4. W3fix point 3 (the window counts an unplayed gameweek as zero minutes):
a. The weekend S7 and bb_timing re-plan for GW13–19 runs on the first nightly after GW12's last match (Sun 29, 16:30 UTC), so Sunday night's data, committed Monday. Not before. The freeze allows tools, so Monday is fine. Report Calafiori's P(start) on that data.
b. Queue a small item after W5: a gameweek enters a player's last-four window only once his team's fixture in it is finished.
   Pre-registered replay test: nights with no unfinished gameweek in the window stay byte-identical; only nights between a deadline and that gameweek's last match change.
   Prereg first. It changes forecast inputs, so it isn't advance-approved: Boris names it when the prereg is ready. Earliest landing is the first free night after the GW13 deadline.

Standing rule holds: a WARN or FAIL stops that item only; park it and carry on.

## Rulings, Fri 4 Dec 12:35 UTC (Boris's message verbatim; for this item: point 1, the GW14 pass, and point 2, Saturday's nightly)

Rulings (Fri 4 Dec, 12:35 UTC). Record verbatim.

Context: the last session stopped Sat 28 Nov ~11:50 UTC while Boris was away. Nothing landed after that (runcommit, T1/T2 and W5 are all still pending). Boris missed the GW13 deadline: his team carried over with 0 transfers, so he has 3 free transfers for GW14 (bank 0.5). GW14 deadline: Sat 5 Dec 11:00 UTC. The freeze is in force (tools and worklog only; no runner pushes).

1. GW14 pass (information only), on data 9a8984d (Fri 04:17 UTC) or newer, from clean master. Run the full bundle with the historical files so the xp_v2 no-hit planner (the transfer default) runs with 3 FT. Report:
a. The xp_v2 planner's top plans and roll, gated and lifted (Thiago back from suspension: he has no forecast because of the 45-minute gate; give an if-he-plays line for him).
b. Named plans, each with its six-week decayed score, GW14 xp_v2 XI, captain and bench order:
   A = Mbeumo→Barnes (NEW) + Calafiori→Hill (BOU), roll 1;
   B = A + Rogers→Wirtz (LIV);
   C = Mbeumo→Wirtz + Calafiori→Hill, roll 1;
   D = roll all.
c. Clean-sheet flattening for Hill and for any DEF the planner buys.
d. S7 on the current 15 and after plan A, plus bb_timing after plan A (is GW15 still the BB week?).
e. Flags: status and news for our 15 and for Barnes, Hill and Wirtz; caution counts (De Cuyper, Groß and Thiago are on 4).
f. Mbeumo's P(start) of 0.50 is real (Pochettino has benched him), not an artefact. Don't lift it.
Commit to worklog/gw_pass/gw14/ and post a short summary within about 30 minutes.

2. Saturday's nightly is the last data before the deadline. If it hasn't committed by 08:00 UTC Sat and you're still running, use the recovery-dispatch rules (in force since 27 Nov) to dispatch one run, no later than 09:00 UTC.

3. Landings resume after the GW14 deadline. The earlier advance approvals named dates that have passed, so Boris re-approves:
- runcommit in advance for Sat 5 Dec, 19:30–21:00 UTC, first;
- T1/T2 after it the same night, else the next free night.
Same nine conditions. W5 next free night after that, on Boris's click. Report where runcommit, T1/T2 and W5 actually stand (built? tested? dry run?) in your summary.

Standing rule holds: a WARN or FAIL stops that item only; park it and carry on.

## Rulings, Fri 4 Dec 13:45 UTC (Boris's message verbatim; for this item: point 1, the GW14 re-run with purchases one booking from a ban excluded)

Rulings (Fri 4 Dec, 13:45 UTC). Record verbatim.

1. GW14 quick re-run (information only, same data a426aa7, same scripts): xp_v2 no-hit planner, 3 FT, gated and lifted, with purchases excluded for anyone one booking from a ban (Silva, Tavernier and any other player S12 flags at 4 cautions). Reason: both current top plans buy Silva (P(ban) ~0.32 a match); a ban inside the horizon is likely and the planner doesn't price it. This is this week's human-layer call, not a rule change.
Report the top 3 plans from the filtered pool, gated and lifted, plus A' = Mbeumo→Gibbs-White + Calafiori→Hill, beside A (8.39 / 6.30). For the top filtered plan: GW14 xp_v2 XI, captain, vice, bench order, bank after. Post it as a short table.

2. W6: name accepted.

3. Planner free transfers: yes, queued after GW14. The xp_v2 planner takes the FT count from the transfer log the way the own planner does (cap 5; a missed deadline counts as a roll), prints the count with "confirm in the app", and accepts an explicit override. Tests: a rolled week, a missed deadline, the cap. Prereg first; offline tool, so no runner landing. As information, also report the cost of adding three-move plans to the search when FT >= 3.

4. Candidate for later, no action now: pricing ban risk into the planner (expected missed matches from S12's rate x P(start)). Draft a one-paragraph prereg sketch when there's time.

## Rulings, Fri 4 Dec 14:10 UTC (Boris's message verbatim; for this item: point 1, the GW14 decision, recorded in worklog/gw_pass/gw14/gw14_decision.md)

Rulings (Fri 4 Dec, 14:10 UTC). Record verbatim.
1. GW14 decision: plan A' — Mbeumo→Gibbs-White, Calafiori→Hill, roll 1, no chip. XI 4-4-2: Verbruggen; Hill, Muharemović, Gabriel, De Cuyper; Gibbs-White, Groß, Rogers, Rudoni; Haaland, Barry. Bench: Kelleher; Van Hecke, Slater, Thiago. Captain Hill, vice Muharemović. Record it in worklog/gw_pass/gw14/ for grading.
2. S8d name accepted.
