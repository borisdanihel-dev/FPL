# Session state — the one session (C:\GIT\FPL)

The lanes merged on 19 Oct (RULING S6b acceptance + lanes merge, verbatim in
`prereg/S6b.md` on `lane-b`): one session in `C:\GIT\FPL` does runner and
offline work, and this is the one state file. Lane B's handover is the top
of `worklog/SESSION_STATE_B.md` on `origin/lane-b`. Updated at the end of
every item, before the push. A fresh session reads `CLAUDE.md`,
`BUILD_PLAN.md` and this file, then waits for the next instruction.

- **NOW (Sat 12 Dec, 13:37 UTC): dgcleanup. Tonight is unchanged: runcommit, then T1/T2, 19:30-21:00 UTC.**
  Rulings of 12:30 (cloudready points accepted; keyword checks stay) and 13:20 UTC are verbatim in `prereg/dgcleanup.md`
  (and `cloudready.md`, `runcommit.md`, `W3fix.md`).
  - **Point 1 DONE:** 36,528 of 36,528 DataGate folders removed, 0 failures. `%TEMP%` went from 97,809 to 61,280
    top-level entries (`worklog/dgcleanup/cleanup.md`, `d7f21ad`).
  - **Points 2a-2c: proposal only** (`worklog/dgcleanup/proposal.md`; nothing more deleted, no test changed).
    - 25 test classes leave 204 folders per suite run. The causes are git's read-only objects under
      `rmtree(ignore_errors=True)`, open SQLite files, and two tests with no cleanup.
    - Proposed fix: one helper in `test_fpl.py` (`gc.collect`, then `rmtree` that clears read-only), plus a static
      guard test. It is a `tests/` change, landing after histtests and W5 on Boris's click.
    - Proposed second cleanup: 47,446 folders identified by the code's own signatures; 13,012 stay.
    - Open for Boris: the second cleanup; fail or warn when a folder survives; leave the 13,012.
- **NOW (Sat 12 Dec, 12:26 UTC): ruling ftbar recorded (`prereg/ftbar.md`, received 12:25 UTC); work starts after
  tonight's landings (runcommit, then T1/T2, 19:30-21:00 UTC).** Offline tools and worklog only.
  - First the read-only backtest in `worklog/ftbar/` (GW3-14 transfers; report only).
  - Then the prereg design for rules (a) and (b), pinned before the GW16 deadline (Sat 19 Dec 11:00 UTC); GW25
    checkpoint.
  - Until the judgement, the deadline messages apply (a) and (b) as a human-layer call, labelled as such. Open for
    Boris: whether GW15's messages carry it; the session reads it as from GW16.
- **NOW (Sat 12 Dec, 02:57 UTC): GW15 deadline 13:30 UTC today; no runner push before it; tonight 19:30-21:00 UTC
  runcommit, then T1/T2, under the advance approval (unchanged).** Boris's rulings of 02:20 UTC (received 02:15 UTC)
  are verbatim in `prereg/cloudready.md`, `datarefusal.md` (new), `histtests.md`, `W5.md`, `runcommit.md` and
  `W3fix.md` (`c8df2ca`).
  - **cloudready amendment DONE** (point 1; verifier re-check PASS, Fable 5.2 high, 02:36-02:55 UTC; write guard
    clean). On master.
    - The section's fetch is `git fetch origin data:refs/remotes/origin/data`, and the refresh runs "after that
      fetch".
    - The suite line says `--restore` first; two of the 7 data tests skip on a fresh `/tmp/data`.
    - Checks 2 of 4 before, 4 of 4 after; suite 900 OK before and after.
    - Report: `worklog/cc_2026-12-12_cloudready.md`, last section.
    - Open for Boris:
      - keep "after that fetch" and the two added clauses, or keep to the letter of point 1;
      - the keyword checks pass negations;
      - the read-only temp folders that `DataGate.setUp` leaves behind (about 98k entries in `%TEMP%`).
  - **Point 2:** Boris pastes `tools/cloud_setup.sh` and runs a read-only cloud check after the GW15 deadline.
    Nothing to do until he pastes its report.
  - **Point 3:** `datarefusal`, a later item: offline tools, low priority, after S8d and W5. The ruling is recorded;
    the design is not pinned yet.
  - **Point 4:** `fpl_nightly.py:139`'s hint changes in whichever of histtests and W5 lands first, listed in that
    item's prereg before any code.
- **NOW (Sat 12 Dec, 00:57 UTC): GW15 deadline 13:30 UTC today; tonight 19:30-21:00 UTC runcommit, then T1/T2.**
  Boris's rulings of Sat 12 Dec 00:00 UTC (received 23:43 UTC Fri) and its continuation (23:56 UTC) are verbatim in:
  - `prereg/S8d.md` (on the branch), `runcommit.md`, `W3fix.md`, `capcheck.md` and `lessons.md` (`e31bf7b`, `9bc5a53`);
  - `prereg/posoffset.md` and `prereg/cloudready.md` (new).
  - **S8d: re-check PASS** (Fable 5.2 high, 00:16 UTC; write guard clean). Branch `S8d` head `3b1afe8` (pushed): W1
    test `1b216e7`, W2 `0efd5ac`, report and CHANGELOG `3b1afe8`. Suite 914 OK on a fresh clone, plain and with data.
    - **Approved in advance to land Sun 13 Dec 19:30-21:00 UTC** (Part B, nine conditions). Not on Saturday.
    - Before 19:30 Sunday: rebase onto master, push `dry/S8d` for a green dry run, fresh-clone suite. Then merge;
      afterwards delete `dry/S8d` and `data-dryrun-S8d`.
    - Open for Boris: gap (1), no test of an override below the estimate; gap (2), the scoring in `named_plans`
      under k is untested (older code); and which goes first if T1/T2 slip to Sunday.
  - **GW15 captain: Haaland, vice De Cuyper**, an override of rule (a), recorded for grading in
    `worklog/gw_pass/gw15/captain.md` (`1a3ee6f`).
  - **Python alias:** checked (`81f71c9`). `python` is 3.14.7 with PATH unchanged, and the four tests pass. Nothing more
    (point 8).
  - **posoffset:** method, bar and interval pinned (`ba3ae5a`).
    - Fit the four offsets on GW8-15 starters after GW15's lockdown. Freeze them in CHANGELOG before the GW16
      deadline (Sat 19 Dec 11:00 UTC); stop and ask if GW15 has not passed the guard by 09:00 UTC that day.
    - Judge on GW16-20.
    - Captain rules (a), (b) and (c) tracked GW16-25, information only.
  - **cloudready DONE** (Sat 12 Dec 00:57 UTC; verifier PASS, write guard clean). On master. Report
    `worklog/cc_2026-12-12_cloudready.md`.
    - CLAUDE.md "Running in the cloud".
    - gw_pass and calendar_2627 refuse a missing data folder.
    - `tools/cloud_setup.sh` (3.14 via uv), to be tested in the next cloud session.
    - Open for Boris: amend the section's test line ("after `--restore`") and its fetch
      (`git fetch origin data:refs/remotes/origin/data`, for a single-branch clone); twelve other tools keep the
      sibling default; `fpl_nightly.py:139`'s Windows hint (runner).
    - The S8d rebase on Sunday conflicts only in CHANGELOG.md: keep both entries.
- **NOW (Fri 11 Dec, 23:04 UTC): the GW15 freeze; Boris's rulings of Fri 11 Dec 10:20 UTC.** They reached the
  session at 22:30 UTC, after their 16:00 (summary) and 21:00 (S8d merge) times. Verbatim in `prereg/capcheck.md`
  (new), `S8d.md`, `lessons.md`, `W6.md`, `runcommit.md`, `W3fix.md`, `W5.md` and `histtests.md` (`c368bca`).
  Nothing landed between Sat 5 Dec and today: runcommit and T1/T2 did not land on Sat 5. GW15 deadline Sat 12 Dec
  13:30 UTC; freeze since Fri 11 Dec 07:30 UTC (tools, worklog and docs only).
  - **Python on this PC:** `python` on PATH resolves to the Microsoft Store alias. Put
    `/c/Users/Boris/AppData/Local/Python/bin` first before any suite (`worklog/lessons/notes.md`).
  - **1. capcheck DONE** (information): method pinned `9acb617`; results `0fd84c8` (`worklog/capcheck/`:
    `capcheck.txt`, `run.txt`, `summary.md`), posted 22:36 UTC.
    - Captain points GW8-14: (a) 28, (b) 30, (c) 37, actual 30.
    - xp_v2 runs high on DEF (-0.41 [-0.59, -0.23]) and low on FWD (+0.40 [+0.03, +0.80]).
    - GW15: (a) De Cuyper; (b) and (c) Haaland.
    - Candidate for later: a pre-registered prospective test of (a) against (b).
  - **2. S8d built, not merged:** branch `S8d` (origin), code `4ff3c4c`, `test_S8c` adaptation `9c86910` (prereg
    addendum `909fe31`), head `bc62969`.
    - The count on the real data is 2 FT for GW15.
    - Suites on a fresh clone: 911 OK plain (11 skipped) and with data (4 skipped).
    - 5 of 5 mutants red.
    - **Verifier WARN** (23:27 UTC, Fable 5.2 high; write guard clean). The item is parked; nothing changes until
      Boris rules. Report `worklog/cc_2026-12-11_S8d.md`, verifier `worklog/verify_S8d.md` (both on the branch,
      `eef27da`).
      - W1: the named plans under `--free-transfers` in gw_pass are covered by no test.
      - W2: `worklog/S8d/three_moves.txt` has no `run.txt`.
      - Open decisions: W1, W2; the four `test_S8c` calls (addendum `909fe31`); the merge after the GW15 deadline
        (rebase, fresh-clone suite, fast-forward).
  - **3. lessons DONE** (docs only): acceptance pinned `fc0f80d`; the section `a0e8e8e` (nine lines; check PASS
    5 of 5; suite 900 OK before and after).
  - **4. W6 suspensions (information):** `worklog/W6_suspensions.md`. Yes, the data allows it: the pre-deadline
    export's status `s` marks suspension weeks (47 of 47 played 0 minutes, GW4-14). It needs a runner change.
  - **Not today:** runcommit, T1/T2, W5, histtests. runcommit is re-approved in advance for Sat 12 Dec 19:30-21:00
    UTC, first; T1/T2 after it, else the next free night. W5 and histtests stay on Boris's click.
- **NOW (Fri 4 Dec, 12:49 UTC): the GW14 pass, and landings from Sat 5 Dec.** The session stopped Sat 28 Nov ~11:50
  UTC while Boris was away; nothing landed after that. Boris's rulings of Fri 4 Dec 12:35 UTC are verbatim in
  `prereg/bundle.md`, `runcommit.md`, `W3fix.md` and `W5.md` (`debd503`). Boris has 3 FT for GW14 (bank 0.5). GW14
  deadline Sat 5 Dec 11:00 UTC; GW15 Sat 12 Dec 13:30 UTC (its freeze from Fri 11 Dec 07:30 UTC).
  - **GW14 pass DONE** (`cf06cdf`, `worklog/gw_pass/gw14/`, summary `gw14_post.md`), on data `a426aa7` from clean
    master `debd503`. The bundle's xp_v2 planner hard-codes 1 FT (`planner_live.FREE_TRANSFERS`); `planner3.py` and
    `plans.py` set 3 at run time.
  - **Saturday's nightly:** a one-shot session check is armed for Sat 08:03 UTC (point 2). It fires only if this
    session is still open.
    - **Done Sat 5 Dec 09:03 UTC** (the check fired then, not at 08:03): the data commit "nightly 2026-12-05" is `2d019b8`,
      committed 2026-12-05T03:03:51Z. STATUS WARN, checks 29/30: the one WARN is check 17, price-date gaps (no
      snapshot on 2026-11-05); check 27 is the manual SKIP. No dispatch; nothing logged.
  - **runcommit** (re-approved in advance for Sat 5 Dec 19:30-21:00 UTC, first):
    - branch `runcommit-v2`, local only, worktree `scratchpad/rc2`;
    - commits: `3cbd04f` (`7f44c65` cherry-picked), `ca22021` (answers 1-4), `a484400` (`test_fpl`'s minutes-note
      test follows answer 4);
    - `tests/test_runcommit.py` 24 OK; all 10 new tests red on master's code; 15 of 15 mutants red on `ca22021`;
    - recording path unmoved on `a484400` (0 of 466,365 cells);
    - not done: the full suite on `a484400` (on `ca22021` it was 913/914, the one test fixed in `a484400`), the
      mutant rerun on `a484400`, the rebase onto master, committing the report draft, the re-check verifier and the
      dry run.
  - **T1/T2** (after runcommit the same night, else the next free night):
    - branch `w3tie-v2` `b81310e`, local only;
    - 892 OK on Sat 28; m03 and m04 red (Fri 27);
    - not done: the report draft committed, the verifier, the dry run, and the rebase onto the merged master.
  - **W5** (the next free night after, on Boris's click, not before Mon 7 Dec; 20:45 ruling): rulings only; no design pin, no code.
  - **Rulings of 13:45 UTC** (verbatim in `bundle.md`, `W6.md` and the new `S8d.md`; `d835dba`):
    - the GW14 re-run without purchases one booking from a ban is DONE (`7f03c71`): A' = Mbeumo -> Gibbs-White +
      Calafiori -> Hill is top, 9.18 gated / 6.81 lifted;
    - W6 name accepted;
    - S8d (the name is the session's proposal) is queued after GW14: the xp_v2 planner's FT count from the
      transfer log, an override, tests, and the cost of three-move plans as information;
    - ban risk in the planner is a later candidate: a one-paragraph prereg sketch when there is time.
  - **GW14 decision** (Boris, 14:10 UTC; `e897623`, `worklog/gw_pass/gw14/gw14_decision.md`, for grading):
    - plan A', Mbeumo -> Gibbs-White and Calafiori -> Hill, roll 1, no chip;
    - XI and bench as the gated xp_v2 pick; captain Hill, vice Muharemović;
    - S8d name accepted.
  - **histrepo DONE (Fri 4 Dec, 17:37 UTC; offline):**
    - Boris's item, received 16:54 UTC, is verbatim in `prereg/histrepo.md` (`f1d834a`). The name is the
      session's proposal.
    - `hist/` on master holds the 22 historical files byte for byte, plus `hist/MANIFEST.tsv`. `.gitattributes`
      has `hist/** -text`.
    - The `tools/` defaults point at `ROOT/hist`. The PC copy `historical/` stays read-only as the reference;
      six of its files were set read-only.
    - Commits: `c3c450d` files, `52c7ffb` tests, `51f5bbe` code, `7ccf4be` comparison, then the report commit.
    - Suites 890 -> 900 OK, both plain and with data. 14 of 14 mutants red.
    - The comparison: gw_pass and planner_live are byte-identical from both copies (PASS, 77 of 77).
    - Verifier PASS (`worklog/verify_histrepo.md`); write guard clean. Report:
      `worklog/cc_2026-12-04_histrepo.md`.
    - **Merged** to master by fast-forward at 17:46 UTC (`f1d834a..b88a289`), after 900 OK on a fresh clone of
      `b88a289`. The secret-scan run on the push succeeded (17:47 UTC).
    - Repo size, fresh single-branch clone of the merged master `b88a289`: pack 10.80 MiB, `.git` 11,411,813
      bytes, checkout 33,994,744 bytes. Before (`93d83a0`): 4.85 MiB, 5,163,320 and 6,566,626.
    - Branch `histrepo` deleted (merged); the scratch data worktree removed.
    - Decisions (the report's list), ruled at 20:15 UTC (below): the name; the six read-only PC files; `hist/` on master (+5.9 MiB per
      clone); the three older tests that look for `ROOT/historical`.
  - **Rulings of 16:55 UTC** (verbatim in the new `prereg/lessons.md`, `f1d834a`): both start after Saturday's
    landings.
    - Point 1: a "Lessons" section at the end of CLAUDE.md, docs only. From then on, add one line whenever a
      mistake is found.
    - Point 2: one paragraph, information only, on a PreToolUse hook against the write guard.
  - **Rulings of 20:15 UTC** (verbatim in `prereg/histrepo.md`, `prereg/S8d.md` and the new `prereg/histtests.md`):
    - histrepo: the name, the six read-only PC files and `hist/` on master are accepted; nothing changes.
    - histtests (the name is the session's proposal): `test_S4`, `test_S5` and `test_W3` read `hist/`. It is a
      runner change: prereg, dry run, a landing night after runcommit and T1/T2, Boris's click. Report that the
      tests are offline and deterministic, and the time they add to the gate. W5 holds the next free night after
      runcommit and T1/T2 (12:35 ruling); the 20:45 ruling puts histtests after W5.
    - S8d: starts after Saturday's landings and lands before Fri 11 Dec 07:30 UTC; offline, the histrepo path.
      Tests: a rolled week, a missed deadline, the cap of 5. The GW15 deadline message (Sat 12 Dec 08:00 UTC)
      should take the FT count from the tool itself.
    - The block about PRs #37-#40 belongs to another project: nothing applied, nothing further recorded.
  - **Rulings of 20:45 UTC** (verbatim in `prereg/runcommit.md`, `W3fix.md`, `W5.md`, `histtests.md` and `S8d.md`):
    - Order: runcommit and T1/T2 (Sat 5 Dec, advance-approved), then W5, then histtests. W5 and histtests land on
      Boris's click, not before he is back (Mon 7 Dec). Neither blocks S8d.
    - S8d stays offline with no nightly change: the scheduled deadline message runs `gw_pass` itself.
      `planner_live` takes the FT count from the transfer log (cap 5, a missed deadline counts as a roll),
      prints it with "confirm in the app" and accepts an override; `gw_pass` passes it through and shows it.
      Tests: a rolled week, a missed deadline, the cap.
  - **Weekend tools task from 28 Nov** (S7 and bb_timing GW13-19 on Monday's data): overtaken by GW13 passing; the
    GW14 pass covers S7 and bb_timing.
- (Earlier) **NOW (Fri 27 Nov, ~04:00 UTC; latest update Sat 28 Nov 10:49 UTC): the GW12 deadline pass** (deadline today
  18:30 UTC; GW12 freeze: tools and worklog only). Boris's message and his
  captain-scope answer are verbatim in `prereg/bundle.md` (reading pinned
  before code), the schedule part in `prereg/W3fix.md` and `runcommit.md`
  (`2d0650c`, `f587bce`, pushed after tonight's nightly).
  - **Points 1-5 DONE** on tonight's nightly (data `2efc924`, 03:47 UTC,
    STATUS WARN = the standing 5 Nov gap only; odds
    `odds_2026-11-27T0347Z`, 20 of 20 events) from clean master `f587bce`
    (worktree `gw12_code`):
    - The bundle is `71fb2ba`.
    - The tables, captain block, S7, bb_timing and the post
      `gw12_post.md` are in `worklog/gw_pass/gw12/`.
  - **Results:**
    - Best single move gated and lifted: Calafiori -> Silva (BOU), 3.44;
      roll is rank 18.
    - With Calafiori at 1.0: Mbeumo -> Tavernier 0.16; roll is rank 3.
    - xp_v2 captain: Muharemović 5.66, De Cuyper 5.57.
    - ARS-MCI: λ 1.71 / 1.20; P(cs) 0.301 / 0.181.
    - S7: HOLD +0.10 (74%) on both squads.
    - bb_timing GW14 - GW15: gated -0.58, lifted +0.04.
  - **The parked questions** were posted in one batch: W3fix 1-5 (Q3
    updated for today's window), runcommit 1-6, and F-N's "season-average"
    reading (A, B or both).
  - **Boris's rulings of Fri 27 Nov** are verbatim in bundle.md, W3fix.md and
    runcommit.md (`2831a63`). The pins are in `2831a63` (refresh, W3fix) and
    `69b612d` (runcommit: the RMSE and rconst formulas). The refresh scripts
    `flags.py` and `delta.py` are `cf5b429`.
  - **W3fix: STOPPED, re-check WARN** of `3847ebd` (answers 1, 2, 4:
    `w3fix-wip` `3847ebd`, the verifier's report `e41cdaf`).
    - Every claim reproduces: 890 OK four ways; 0 recorded cells move; the
      label is the only report change.
    - The gap: the frozen-value test's toy player is a defender
      (`ALL_TERMS`), so the `three_layer_terms(pos)` spelling stays green.
    - Parked for Boris in `prereg/W3fix.md` (`8314ed7`): a midfielder or
      forward toy plus a short re-check, or accept.
    - The checkpoint was regenerated on `3847ebd` against data `6f9ecb8`
      (worktrees `ckpt_code3`, `ckpt_data3`; out in `ckpt_out3`). Only the
      header lines differ. If the commit changes, regenerate it.
    - Tonight's landing needs the answer in time for 19:30 UTC. Otherwise
      it lands Sat 28 19:30-21:00 and runcommit moves to Sun 29.
  - **Update 14:20 UTC.**
    - **GW12 refresh DONE** (`617e040`) on Boris's run: data `0768766`, 14:00
      UTC. The delta against `2efc924` lists 0 items.
    - **W3fix:** Boris's WARN ruling is verbatim (`1b3b52b`). The midfielder
      toy is `f1c3704`. The narrow re-check is **PASS** (`a552b15`), write
      guard clean.
    - **W3fix landing commits on `w3fix-wip`:**
      - the master merge `1855108`;
      - `d701c7f`: the checkpoint regenerated, the report
        `worklog/cc_2026-11-27_W3fix.md` and the CHANGELOG entry (the amended
        screen starts with GW13).
    - **New question parked** (`8480eda`): a decimal-tie test for `xi_lex`
      before GW15.
    - **Next:**
      1. `dry/W3fix` at or after 19:30 UTC (`git push origin
         w3fix-wip:refs/heads/dry/W3fix`), and read back
         `data-dryrun-W3fix`.
      2. Tag `pre-W3fix` = master, then merge on Boris's click before
         21:00 UTC.
      3. Boris's real run, then the final verifier.
      4. The "W3fix done" entry; delete the dry branches.
  - **Update 15:53 UTC.**
    - **Boris's rulings of 15:30 UTC** are verbatim in W3fix.md and
      bundle.md (`b3fba57`):
      - the GW13 wording is accepted;
      - the decimal-tie test: yes, test-only, not in tonight's landing,
        Sun 29 is fine;
      - GW12 is locked (roll, no chip, captain Muharemović, vice De Cuyper).
    - **The decimal-tie test cannot be built as ruled.** My 14:20 claim was
      wrong: no decimal-but-not-binary tie can sit at the top of `xi_lex`.
      - Evidence: legal XIs are a matroid's bases; 3,000 squads with 1,798
        top ties showed 0 exceptions (`worklog/w3fix_tie/`, `89e3987`).
      - The question is parked in W3fix.md (`89e3987`). The candidates are
        T1 (the 0.1+0.2 v 0.3 tie on `xi_lex`'s own values, decided by the
        ids) and T2 (`xi_lex` follows its key). Together they turn both
        mutants red and pass on the code.
    - **The landing report and CHANGELOG entry are corrected** on
      `w3fix-wip`, docs only (`05825ec`, `3fe7500`). Head `3fe7500`: the code
      is `f1c3704`'s, so the dry run pushes `3fe7500`.
  - **Update 16:11 UTC: W3fix_tie (T1 + T2) ready for Sun 29.**
    - Boris's ruling of 16:00 UTC (yes) is verbatim, with the matroid and
      Gale reason (`b08aab0`). T1 and T2 were pinned before code (`1ba55c2`),
      with point 3's answer: no caller of `xi_key` or `xi_lex` outside the
      checkpoint script, its tests and `worklog/w3fix_tie/`, on any branch.
    - The code is `w3tie-wip` `82977fe` (from `w3fix-wip` `3fe7500`; pushed;
      `tests/test_FJ.py` only).
    - Suites: before 890 OK (11 skipped); after 892 OK plain (11 skipped)
      and with `FPL_DATA_DIR` (4 skipped).
    - Full suite on each mutant: m03 (key ignored) fails only T2; m04
      (`Fraction(float(v))`) fails only T1.
    - Logs are in the scratchpad's `w3tie_logs`.
    - **Sun 29:**
      1. Rebase onto master after the W3fix merge and run the suite again.
      2. A narrow verifier re-check (fable, high), then the write guard.
      3. The report `worklog/cc_2026-11-29_W3fix_tie.md` (with point 3) and
         the verify file `worklog/verify_W3fix_tie.md`.
      4. `dry/W3fix_tie` between 19:30 and 21:00 UTC, the merge on Boris's
         click, his real run, and the CHANGELOG entry.
      5. If runcommit falls to Sun 29, T1 and T2 take the next non-freeze
         evening before the GW15 freeze.
  - **Update 16:18 UTC: Boris's ruling of 16:20 UTC** (verbatim in
    W3fix.md, `f1a4b54`) replaces the Sun 29 plan above.
    - T1/T2 and point 3 are accepted.
    - **Sun 29 goes to W4** (the scheduled pre-deadline run, live for
      GW13). W4 has no prereg or ruling text yet.
    - **T1/T2 land Sat 28** in the 19:30-21:00 UTC window alongside
      runcommit. They are test-only and are not the night's runner change.
      Otherwise they land Tue 1 Dec after the GW13 deadline. The steps
      are as listed above, with the report dated on the landing day.
    - **Advance approval:** the "16:10 UTC rulings" never reached this
      session and no such rule is recorded, so T1/T2 wait for Boris's click.
    - **Open if tonight fails:** the W3fix fallback (W3fix Sat 28, runcommit
      Sun 29) now collides with W4's Sun 29 slot.
  - **Update 16:24 UTC: Boris's rulings of 16:25 UTC** are verbatim (`86e50b3`):
    point 1 in BUILD_PLAN.md Part B, and the whole block in W3fix.md,
    runcommit.md and the new W5.md. They supersede the 16:25 block above where
    the two differ.
    - **Advance approval for merges** is a protocol rule from tonight. I merge
      myself only if ALL hold: verifier PASS, dry run green, the suite passes
      on a fresh clone, write guard clean, inside 19:30-21:00 UTC, no deadline
      freeze, no other runner change that night, and not revoked. It never
      covers decision rules, chips or transfers.
    - **W3fix is advance-approved for tonight.** The checklist and how each
      condition is checked are in W3fix.md:
      - the merge commit is made and tested in a fresh clone of origin, and
        that same commit is pushed;
      - tag `pre-W3fix` first;
      - after the merge, post the merge commit and the report in the worklog;
      - the 21:40 UTC nightly is the first run, and the final verifier reads it.
    - **T1/T2 are advance-approved for Sat 28.** One question is parked in
      W3fix.md: whether runcommit counts as "another runner change that
      night".
    - **The scheduled pre-deadline run is W5**, not W4: the queue's W4 is a
      later wiring item. Its prereg (`prereg/W5.md`) holds the ruling, with
      the design pin still to write before code. It lands Sun 29 19:30-21:00
      UTC on Boris's click, not advance-approved.
    - **Fallback** (point 3): if W3fix misses tonight, it lands Sat 28, still
      advance-approved. W5 keeps Sun 29. runcommit moves to Tue 1 Dec
      19:30-21:00 UTC. T1/T2 ride with the next landing.
    - **gh** (point 4): installed and logged in, with the `workflow` scope.
      The rules proposal is `worklog/proposal_recovery_dispatch.md`. It is not
      in use until Boris rules.
  - **Update 16:30 UTC: Boris's rulings of 16:30 UTC** are verbatim: point 1
    and point 3 in BUILD_PLAN.md Part B, and the whole block in W3fix.md,
    runcommit.md and W5.md.
    - **T1/T2 merge Sat 28 under the advance approval, after runcommit.**
      They rebase on the merged master and run the full suite on a fresh
      clone. A test-only item may merge on a runner-change night. Test-only
      means it touches only tests/, worklog/, prereg/ or docs, and the
      verifier confirms that. If 21:00 UTC comes first, they take the next
      free night, still approved.
    - **W5's name is accepted.**
    - **Recovery dispatch is IN FORCE** (`worklog/proposal_recovery_dispatch.md`,
      amended):
      - Boris's explicit chat request lifts 2a and rule 5's W5 item, never
        2b-2f;
      - the rules are reviewed after W5 has run live for two deadlines;
      - every dispatch is reported in the next status message;
      - the log is `worklog/dispatch_log.md`, committed before each
        dispatch;
      - `gh` is called by its full path, `C:\Program Files\GitHub CLI\gh.exe`.
      - No dispatch has been made.
    - **Tonight is unchanged:** the W3fix dry run is at 19:31 UTC (waiter
      `b7ma2s4n4`), then the self-merge if every condition holds.
  - **Update 18:30 UTC: Boris's ruling of 18:30 UTC** (the CLAUDE.md pointer)
    is verbatim in the new `prereg/claudemd.md`, with its acceptance tests.
    - The one sentence "Boris clicks only real runs." in CLAUDE.md's "Dry
      runs by push" bullet is replaced by the ruled text. Nothing else in
      CLAUDE.md changes.
    - It is committed after tonight's W3fix merge, with the post-merge
      worklog post before 21:00 UTC or after the nightly has committed.
      If the merge runs late or misses, it goes Sat 28 morning.
    - No code or workflow reads CLAUDE.md (grep: comments only).
  - **Update 19:39 UTC: W3fix MERGED under the advance approval** (master
    `7c1cb85`, pushed 19:38 UTC; tag `pre-W3fix` -> `05761f1`). All eight
    conditions held; they are listed in the report's new "Landing" section
    (`worklog/cc_2026-11-27_W3fix.md`).
    - Dry run `data-dryrun-W3fix` `136a7a0`: 28/30 checks, the two expected
      WARNs (5 Nov gap; odds skipped); test gate 890.
    - Fresh-clone suite on `7c1cb85`: Ran 890, OK (skipped=11).
    - **Next tonight:**
      - DONE: the CLAUDE.md sentence `f0f2f7b` (suite after: 890 OK) and its
        CHANGELOG line, pushed with this post before 21:00 UTC;
      - the 21:40 UTC nightly is W3fix's first run; then the final verifier
        (Fable, high) and the write guard;
      - then the "W3fix done" CHANGELOG entry, and deleting `dry/W3fix` and
        `data-dryrun-W3fix`.
    - Sat 28: runcommit on Boris's click, then T1/T2 under the advance
      approval.
  - **Update Sat 28 Nov 03:54 UTC: W3fix DONE.** The first live run was the
    scheduled nightly on master `99af3cc` (docs only ahead of `7c1cb85`),
    started 03:29 UTC, and committed data `e67fbb4` at 03:31:59 UTC:
    29/30 (the standing 5 Nov gap), gate 890.
    - Final verifier **PASS** (`worklog/verify_W3fix_final.md`; Fable 5.2,
      high). The write guard was clean: only that file.
    - The verifier ran read-only commands in `C:\GIT\FPL-data` (log, show,
      status, grep), with no pull and no write, then worked on copies. It
      made one unauthenticated GET of the public Actions run list.
    - The "W3fix done" CHANGELOG entry is in; `dry/W3fix` and
      `data-dryrun-W3fix` are deleted.
    - **Parked for Boris** (`prereg/W3fix.md`, exact wording; none blocks):
      1. The approval rule's scope line ("never covers changes to the
         decision rules, chips or transfers") against the naming of W3fix.
         My eight-point check did not test it. From now on the pre-merge
         list checks it. T1/T2 are tests only.
      2. Whether the verifier may read the public Actions API.
      3. Information: the night after a deadline counts the unplayed
         gameweek in the last-four window (gate 289 where 304; levels about
         a fifth lower; the same under the old code).
    - **Next, Sat 28:** runcommit on Boris's click (19:30-21:00 UTC), then
      T1/T2 under the advance approval if time allows. Also the weekend
      tools tasks: S7 and bb_timing for GW13-19, and the F-N prereg draft.
  - **Update Sat 28 Nov 10:49 UTC: Boris's rulings of 10:25 UTC** (verbatim in `prereg/runcommit.md`,
    `W3fix.md`, `bundle.md` and the new `W6.md`; BUILD_PLAN.md Part B and the agent file; docs only).
    1. **runcommit is approved in advance** under the 16:25 UTC rule. It lands tonight 19:30-21:00 UTC, first,
       only if all nine checks hold. T1/T2 follow if there's time, as already approved. This replaces "runcommit
       on Boris's click" above.
    2. **The scope line is defined** (BUILD_PLAN.md Part B, verbatim) and is the ninth pre-merge check.
    3. **The verifier may read public GitHub** without logging in, never through gh or a token, logging each
       read (agent file and the plan block, verbatim).
    4. **The window finding:**
       a. The GW13-19 S7 and bb_timing re-plan runs on Sunday night's nightly, committed Monday, not before.
          Report Calafiori's P(start) on that data.
       b. **W6** (the name is the session's proposal): a gameweek enters a player's last-four window only once
          his team's fixture in it is finished. Queued after W5. Prereg first; Boris names it; the earliest
          landing is the first free night after the GW13 deadline.
    - **runcommit in progress:** branch `runcommit-v2` (worktree `scratchpad/rc2`). `7f44c65` cherry-picked
      onto master cleanly; answers 1-4 built and committed locally; 24 tests green. Next: rebase onto this docs
      commit, full suite, mutants, recording path, report, re-check, `dry/runcommit`, the nine checks, merge.
    - **T1/T2:** branch `w3tie-v2` (worktree `scratchpad/w3tie2`), `82977fe` cherry-picked onto master; the test
      file is byte-identical (blob `4ac7c0a`).
  - **Temp cleanup (~06:00 UTC):** it deleted tracked files in the scratch
    worktrees. `w3fix` and `rc` are restored with `git checkout -- .`;
    `fm` and `fj` are not yet.
  - **Next:**
    - After Boris's real run (~14:00 UTC), refresh points 1-4 and commit
      before 16:30 UTC.
    - After the deadline, the W3fix landing per his answers. Dry runs skip
      17:30-19:30 and from 21:30 UTC; master takes no push from 21:00 UTC.
    - Sat 28: runcommit, plus the price-moves fix and the RMSE column.
    - The F-N prereg draft.
    - The GW13 freeze starts Mon 30 Nov 12:30 UTC.

- (Earlier) **NOW (Fri 20 Nov, 02:45 UTC): Boris's answers of Thu 19 Nov night and late**
  (verbatim in `prereg/W3fix.md`, `FM.md`, `FJ.md`, `runcommit.md`, `FJ6.md`,
  `bundle.md`; all pushed after tonight's nightly, master `cc51a47`).
  **Standing rule:** a WARN or FAIL stops that item only; its questions are
  parked here; carry on with the next independent item.
  - **GW11 deadline pass (Sat 21 Nov 11:00 UTC; freeze from Fri 05:00, tools
    and worklog only): points a-c DONE** on tonight's nightly (data
    `0a54132`, committed 02:35 UTC, STATUS WARN = the standing 5 Nov price
    gap only): the bundle from clean master `352dd36` (worktree
    `gw11_code`), the transfer tables, S7, bb_timing and ban risk in
    `worklog/gw_pass/gw11/`, master `cc51a47`. Thomas is now 75% (50% on 19
    Nov); the plans are unchanged from the 19 Nov test. Point d posted.
    **Point e DONE (Fri 20 Nov, ~19:57 UTC)**, Boris's message verbatim in
    `prereg/bundle.md` with the reading of items 3-5 pinned before code
    (`64b8df8`): on Boris's real run (data `fc543da`, 19:47 UTC) from clean
    master `64b8df8`: the bundle `676dd33` (xp_v2 captain now Haaland 5.69 v
    Gabriel 5.66; BHA-NEW GW12 now on odds); the tables, S7, bb_timing, ban
    risk and `refresh_extra.py` (Calafiori P(start) 1.0, the clean-sheet
    flattening A/B, the captain tie), post `gw11_post_refresh.md`. Thomas ->
    Van Hecke alone is not affordable (4.9 < 5.1). **After the deadline:
    draft prereg F-N** (flattening fixture-specific P(cs) toward the team
    average, the no-hit planner on 2024/25) for Boris's ruling.
  - **FM (xp_v2_g2): STOPPED, verifier WARN** (`worklog/verify_FM.md`). Result
    GW5-10, 830 flagged player-weeks, mean e -0.158, 90% [-0.310, -0.016],
    bar NOT passed, unchanged on `fm-wip` `dfb4691` (modified 0); not
    recorded Mon 23 Nov (Boris confirmed). Boris's answers of Thu 19 late
    recorded: six origins accepted, amendment 1, the prospective
    squared-error test GW11-15 pre-registered. Answer 3 DONE on `dfb4691`:
    the two information prints (point 5 alone n=72, -0.315; ours n=38,
    -0.253) and main()'s end-to-end test (7 of 7 check mutants red; found and
    fixed the n=0 crash). Open before GW15: a verifier re-check of the new
    code; the item report with the GW4 note; the prospective test's code;
    rebase `fm-wip`.
  - **W3fix: STOPPED, re-check WARN** of `5385c57` (`worklog/verify_W3fix.md`).
    Parked (exact wording in `prereg/W3fix.md`): (1) the float-sum mutant's
    test; (2) four minor green mutants; (3) may `dry/W3fix` be pushed in the
    freeze or after the deadline; (4) CHIPS's screen label's generated time;
    (5) the changelog says the amended screen starts with GW12 (information).
    Landing steps left: regenerate checkpoint.txt, CHANGELOG, report, merge
    master, dry run, tag, merge, Boris's run, final check.
  - **runcommit: STOPPED, pre-check WARN** of `runcommit-wip` `7f44c65`
    (`worklog/verify_runcommit.md`): the three records, the price-moves fix
    by id and the calibration RMSE columns built and reproduced; 869 OK
    four ways; recording path unchanged. Parked (exact wording in
    `prereg/runcommit.md`): (1) the namesake-after test; (2) FORM MOVERS and
    checks.main tests; (3) no substitute everywhere, a or b; (4) calibration
    value checks and wording; (5) the merge date; (6) order with W3fix.

- (Earlier) **NOW (Mon 16 Nov, 19:25 UTC): Boris's answers of Mon 16 Nov** (verbatim in
  `prereg/S8c.md`, `W3fix.md`, `FJ.md`, `FM.md`, `FJ6.md`, `runcommit.md`,
  `dbc6ad0`; the item count stays). Pins before code: `4274955` (W3fix
  Ruling 3, FJ tie rule and main() test, FM design), `2af773c` (W3fix
  addendum: `tools/chips.py` mirrors `fpl_chips` for W2's byte-identity).
  - **S8c DONE:** master `3d5975c` (merge of `4bbb43c`), tag `pre-S8c` =
    `dbc6ad0`, pushed 17:44 UTC. Boris's real run 43926712904 (18:14 UTC,
    master `fc36850`, "Dispatched now" in the chat): success, 855 green,
    data `352228e`. Final verifier PASS (`worklog/verify_S8c_final.md`),
    write guard clean; "S8c done" entry in CHANGELOG; `dry/S8c` and
    `data-dryrun-S8c` deleted.
  - **W3fix (Tue 17):** `w3fix-wip` = Ruling 2 (`14523e2`) + Ruling 3
    option (a) (`96a7c5f`) + the `tools/chips.py` mirror (`3e4bbd5`) +
    `fj-wip` merged (`7c40c6a`). Ruling 3: 4 tests red 4 of 4 on the old
    code, 3 of 3 mutations red; 862 OK bare and with the data (858 before).
    The 12 Nov case: CHIPS's screen 30.8 +8.5 flagged before, 28.7 +6.5
    after = the base screen; tonight's numbers unchanged. Two parked
    questions (CHIPS's export; `tools/chips.py`). **Pre-check of `7c40c6a`:
    WARN** (`worklog/verify_W3fix.md`; every claim reproduces, 876 OK three
    ways; Ruling 3's last clause met for the scale cause only; 5 of 35
    mutants survive). Stopped there (mode e): the dry-run waiter cancelled;
    five questions on file in `prereg/W3fix.md` (`85f3a69`). After the
    answers: any change, a re-check, `dry/W3fix`, the merge. Was: the combined suite,
    the verifier pre-check (after S8c's final verifier), `dry/W3fix` after
    tonight's nightly, the merge on Boris's click.
  - **FJ (lands with W3fix):** `fj-wip` `4455cbd`: `--tie id` = the complete
    GW15 rule (xi_lex, realised_lex); GW8-10 id run = the recorded
    lowest-id figures exactly; slot run unchanged. `tests/test_FJ.py` 14
    tests incl. `main()` end to end; the verifier's 8 `main()` mutants red 8
    of 8; the rule's 4 mutants red 3 of 4 (float sums green: no realistic
    toy).
  - **FM (xp_v2_g2), offline:** `fm-wip` `b04c3f8`: `tools/gate_v2.py` (the
    rule, point 5, the matrix; v1 = `builder.live_matrix` exactly at GW11),
    `tests/test_FM.py` 12 tests; `tools/gate_v2_check.py` drafted, not run
    (two parked questions decide what it computes). Tue 17: tests for the
    matrix and the check, the run, the verifier.
  - **Schedule (revised Mon 16):** Mon 16 S8c; Tue 17 W3fix + fj-wip tests;
    Wed 18 runcommit + price-moves name fix, chip plan (offline); Thu 19 no
    runner change, GW11 bundle with xp_v2_g2 as information; after the GW11
    deadline xp_v2_g2 recorded if it passes and Boris accepts.
  - **Parked questions (exact wording):** in the chat reply of Mon 16 Nov;
    four (W3fix CHIPS export; W3fix `tools/chips.py`; FM point 5 window;
    FM GW1-3).

- (Earlier) **NOW (Thu 12 Nov, 23:40 UTC): after Boris's rulings of Thu 12 Nov night**
  (chat review: the item count reset to 0 of 6; verbatim in `prereg/FJ.md`,
  `FM.md`, `S8c.md`, `runcommit.md`, `W3fix.md`, new `FJ6.md`; master
  `88c77df`). Items since the reset: S8c landing prep (1), FJ fixes (2).
  - **S8c:** `s8c-wip` `4bbb43c` (local branch `s8c-land` in the scratch
    worktree `s8c_wt`; local `s8c-wip` is held by an old worktree). Pre-check
    FAIL then re-check of `4bbb43c` PASS (`worklog/verify_S8c_landing.md`),
    write guard clean. 855 OK plain, signing on, with the data.
    - **Dry run read back (Fri 13 Nov, 02:20 UTC): green.** The scheduled
      nightly (run 43349602604, master `702b834`) started 02:05 UTC and
      committed data `5de86ab` at 02:07 (late starts are routine: 00:52 to
      03:46 UTC over the six nights before). `dry/S8c` `4bbb43c` pushed
      02:10; dry run 43350236630 success; `data-dryrun-S8c` `a3d4363` on
      `5de86ab`. Test gate on Linux: 855 tests green (the real run: 787).
      All seven sources' GW11 rows equal the real run's, key and value
      (bottomup, bottomup_lambda, minutes, xg 277; own, xp_v2 299; fpl_ep
      672); the 55,421 earlier rows identical. Report and watch file differ
      only in the timestamps and the export's date (`gw10_2026-11-13`, the
      second run of the day). Checks 28/30 against 29/30: the odds snapshot
      WARN (dry run, no Odds API call); check 17 (price-date gap 5 Nov) WARN
      in both.
    - **Fri 13 Nov:** tag `pre-S8c`; merge before 21:00 UTC on Boris's click;
      his real run; final verifier; the "S8c done" entry records the
      re-check PASS; delete `dry/S8c` and `data-dryrun-S8c`.
  - **FJ (GW10 checkpoint):** xp_v2 stays (Boris). Report fixed, run
    regenerated on `b7e4716`; `tests/test_FJ.py` on `fj-wip` `44dcaeb` (not
    on master: `tests/` is the nightly's gate). Rerun of the two failed
    checks: **WARN** (`worklog/verify_FJ.md`) - open for Boris: the night
    the test lands; a `main()` test before GW15; the cross-position tie rule
    for GW15; the script hash form; a drift sentence ("every week" is five
    of six).
  - **W3fix:** Ruling 2 built on `w3fix-wip` `14523e2` (790 OK plain and
    with the data). Ruling 3 waits for Boris's answer to the Free Hit
    question (a)/(b) in `prereg/W3fix.md`. Sun 15 Nov.
  - **FM (xp_v2_g2):** Boris's five answers on file; code, check and
    verifier on a branch by Tue 17 Nov; recorded from Tue 17 Nov.
  - **FJ6 (chip plan GW11-19):** prereg design and run by Wed 18 Nov.
  - **runcommit plus the price-moves name fix:** Sat 14 Nov.
  - **Step 16:** code verified (5 Nov), rulings recorded (6 Nov); the
    European and 2026/27 CSVs, row checks, the one run and the report remain.
  - **Schedule:** Fri 13 S8c; Sat 14 runcommit; Sun 15 W3fix; Tue 17
    xp_v2_g2; Wed 18 chip plan; Thu 19 GW11 bundle on Boris's paste. GW11
    freeze Fri 20 Nov 05:00 UTC.
  - **Mode (d), Boris:** the 21:00 window covers master and `dry/*`; other
    work branches may be pushed any time.

- (Earlier) **NOW (Thu 12 Nov, 21:00 UTC on): Boris's rulings and plan of Thu 12 Nov**
  (verbatim in `prereg/W3.md` amendment 4, `S8c.md` amendment 5,
  `runcommit.md` amendment 1, `FJ.md`, `FM.md`, `W3fix.md`; master `a4cb2df`).
  Break-plan items since the reset (0 of 6 on Sun 8 Nov): W3 (1).
  - **W3 DONE:** live on master `47ac1ea`; final verifier PASS after the
    record fix (first run FAIL on the record only); report
    `worklog/cc_2026-11-12_W3_landing.md`; `dry/W3`, `data-dryrun-W3` deleted.
  - **Tonight, in order:** A W3 record fix (done); B the GW10 checkpoint
    (`prereg/FJ.md`; metric computed: mean d +2.67, 90% [-2.67, +8.00], xp_v2
    stays; posted); C status gate v2 draft (`prereg/FM.md`) for Boris's
    ruling; D(a) `s8c-wip` ready, `dry/S8c` after tonight's nightly; D(b) the
    W3fix branch (Rulings 2-3) with tests and the verifier; E Step 16.
  - **Schedule (runner, one a night, Boris clicks each real run):** S8c Fri 13
    Nov; runcommit plus the price-moves name fix Sat 14 Nov; W3fix Sun 15 Nov.
    GW11 freeze Fri 20 Nov 05:00 UTC (deadline Sat 21 Nov 11:00 UTC).
  - **Rule kept:** each plan item's text goes into its prereg before acting.
    The verifier never reads transcripts (S0c).

- (Earlier) **NOW (Fri 6 Nov, 09:20 UTC on): the GW10 deadline pass** (Boris; deadline
  18:30 UTC; freeze: tools and worklog only).
  - **Bundle** `c0c6c3f` (committed 09:23:26 UTC): `worklog/gw_pass/gw10/`,
    from a fresh clean worktree of `d9071b8` on data `fa31a48`, export
    `fpl_export_gw9_2026-11-06`. `run.txt` ends 09:23:17 UTC with 0 modified
    files.
  - **Step 4** `8022fb4`: `bb_moves.py/.txt/bb_run.txt` (Bench Boost pairs,
    2 FTs, gated and with Branthwaite lifted) and `ban_risk_w3.txt` (w3-wip
    `62bda73`: Groß 0.377, Thiago 0.365).
  - **Rulings of Fri 6 Nov morning, recorded verbatim:**
    - `prereg/S16.md` on `s16b-wip` `fa451fa`: points 1–4. Europe typed from
      Wikipedia after the deadline; Elo, 0.5 and the FA Cup rule kept.
    - `prereg/S8c.md` (point 5: the 68 tests, with the S8c landing).
    - `prereg/runcommit.md` (point 6), master `d2f6822`.
  - **Next:** after 18:30 UTC, Step 16 resumes. The European calendars, the
    2026/27 CSVs, then the one run. W3 Sat 7 Nov; S8c, with point 5, Sun 8 Nov.

- (Earlier) **NOW (Thu 5 Nov, 02:10 UTC on): Step 16 parts 3–4, code only; GW10 next.**
  - **Lost time, 3–5 Nov:** a `browser_batch` call ending on BBC Sport's
    league-cup page hung 100000 s (about 28 hours, to 02:08 UTC Thu). Wednesday's
    Step 16 work did not happen. Nothing was lost; the nightlies of 3 and 4 Nov
    are OK.
    - **No browser in this session until the GW10 deadline has passed**; BBC
      Sport never in the pane, WebFetch instead.
  - **On `s16b-wip`, not merged:** amendments `f3b6b54`, `53ba782` and `cbde15d`
    (`prereg/S16.md`), code `faf0d73` and `7d600de` (`tools/cup_mc.py`,
    `tools/cup_backtest.py`, `tools/cups/names.csv`, `round_dates.csv`,
    `tests/test_S16_part3.py`).
    - Suite 755 → 819, OK bare and with the data; mutations 66 of 66 red.
    - Verifier on the code, before the run: PASS twice (Fable 5.1,
      `worklog/verify_S16_part34_code.md`), write guard clean. Truncation
      bit-identical at all 10 origins; the log byte-identical; no score computed.
    - The order changed, flagged in the prereg: the code before the 2026/27 CSVs,
      which need the browser.
    - **The real backtest has NOT run.** It gets one run, and waits for Boris's
      rulings on four questions, in `prereg/S16.md`: the 2024/25–2025/26 European
      calendars; Elo or Dixon–Coles; European elimination 0.5; the FA Cup third
      round before its draw. `--run-once` is required.
    - A non-default ruling on any question needs an amendment and new work
      before the run (question 1: the typed calendars and a reader).
  - **Still to do:** the rulings, then the one run; `cups_2026-27.csv` and
    `europe_2026-27.csv` after the GW10 deadline; the final verifier, including
    every CSV row against its source; report and CHANGELOG; then Step 18.
  - **Thursday:** the GW10 bundle on Boris's paste, which takes priority.

- (Earlier) **NOW (3 Nov, 21:40 UTC on): Boris's rulings of Tue 3 Nov night** (verbatim
  in `prereg/W3.md` amendment 3 and `prereg/runcommit.md`). Items since the
  reset: W2fix (1), W3 amendment 3 (2).
  - **W3 amendment 3 DONE on the branch, not merged.** `w3-wip` takes master
    `16aa4ed`; code `43a174f` and `aa07818`, report and CHANGELOG on top.
    - The no-row captain test; the +02:00 test; the CHIPS line held by a test
      (it already named the export's date, so no code); the `fetch-depth`
      comment; `git_commit` with `commit.gpgsign=false`.
    - Suite 784 → 787, OK bare and with the data; mutations 8 of 8 red;
      verifier PASS twice (Fable 5.1), write guard clean.
    - The +02:00 test and the comment were W3's two open items: nothing is
      left before the merge but `dry/W3`.
  - **`prereg/runcommit.md` committed; no code.** Real runs record their code
    commit. Starts on Boris's word, Mon 9 Nov or later, after W3 and the S8c
    landing, before the GW11 freeze (Thu 19 Nov 05:00 UTC). Dry runs record it
    only in the commit message, so the log line and the status header are new
    for both kinds of run.
  - **Parked for Boris, exact wording:** "68 older tests (test_fpl.py 47,
    test_W1b 13, test_W1 4, test_S3 4) stop under a global commit.gpgsign =
    true, against the hermetic rule; nothing is red today because neither this
    machine nor the runner sets it. Fix their git helpers in the international
    break, with runcommit, or leave it?"
  - **Next:** Wednesday, no runner change, Step 16 parts 3–4 on `s16b-wip`
    (offline). Thursday, the GW10 bundle on Boris's paste. W3 Sat 7 Nov via
    `dry/W3`; S8c Sun 8 Nov.

- (Earlier) **NOW (3 Nov, 16:00 UTC on): Tue 3 Nov** (Boris; the item count resets
  to 0 of 6; GW10 deadline Fri 6 Nov 18:30 UTC; freeze from Thu 5 Nov 12:30
  UTC).
  - **1. W2fix DONE and merged.** Prereg `d2e1b43` (verbatim).
    - Code `8c7a34a` on `w2fix-wip`: the vice takes the captain's rule when
      the captain played 0 minutes, in both modules.
    - Suite 752 → 755, OK bare and with the data; mutations 4 of 4 red;
      verifier PASS (Fable 5.1); write guard clean.
    - `dry/W2fix` → `data-dryrun-W2fix` `13ed5ad`: check 31 OK.
    - Master fast-forwarded to `271eecc` at 16:16:38 UTC; tag `pre-W2fix` =
      `d2e1b43`.
    - **Boris's real run: green.** 20:14–20:17 UTC, data `39578fe`, STATUS
      OK 30/30, 755 tests, check 31 OK (CHIPS 35, LEAGUE 58 lines).
    - Coverage note: "no player_gw row = 0 minutes" has no test (the
      verifier's own mutation survives); for a later item.
  - **2. W2 DONE.** Final verifier PASS on that live run (Fable 5.1,
    `worklog/verify_W2_final.md`), write guard clean, CHANGELOG "W2 done".
    `dry/W2`, `data-dryrun-W2`, `dry/W2fix` and `data-dryrun-W2fix` deleted.
    - Its two notes: a real run does not record its code commit in the log,
      status or commit message; CHIPS reads the previous night's archived
      export by design.
  - **3. Prep, no merge:** master `271eecc` merged into `w3-wip` and
    `s8c-wip` in fresh worktrees (`prep_w3`, `prep_s8c`; CHANGELOG
    conflicts kept both sides, 0 lines removed).
    - `w3-wip` `5a6b0ec`: 784 OK bare (11 skipped), 784 OK with the data
      (4 skipped).
    - `s8c-wip` `3a72ddb`: 820 OK bare (10 skipped), 820 OK with the data
      (3 skipped).
    - Both pushed as fast-forwards.
    - Still to do before W3's merge: the +02:00 committer test and the
      nightly.yml fetch-depth comment. At the S8c landing: its landing
      tests.
  - Merges planned: W3 Sat 7 Nov after the GW10 deadline (via `dry/W3`);
    the S8c landing Sun 8 Nov.

- (Earlier) **NOW (30 Oct, 13:10 UTC on): the GW9 deadline pass** (Boris; deadline Sat
  31 Oct 11:00 UTC; the GW9 freeze since 05:00 UTC: tools and worklog only,
  no runner pushes).
  - **W2 merged Sat 24 Oct.** `w2-wip` took master (`5c3e3bf`; the
    CHANGELOG conflict kept both entries). Suite 752 OK, bare and with the
    data. Master `979f307` was pushed at 19:57 UTC; tag `pre-W2` =
    `5c3e3bf`.
    - No manual real run was clicked. The nightlies from 24 Oct on ran W2:
      752 tests green and check 31 present.
    - **Still open:** the final verifier on a live run, CHANGELOG "W2 done",
      and deleting `dry/W2` and `data-dryrun-W2`.
  - **Lost time, 23–24 Oct:** a browser call (javascript_tool on BBC Sport)
    hung about 27 hours. Step 16 is no further than `s16b-wip` `f23dc3f`
    (the 2024/25 and 2025/26 cup CSVs); the FA and EFL round-dates pages
    were read, and nothing is typed for 2026/27.
  - **Temp cleanup:** the scratchpad sits under `%TEMP%`, and its old
    worktrees lost about 200 tracked files each by 30 Oct. Every branch
    head is on origin, so no commit was lost. The GW9 runs use fresh
    worktrees (`gw9_code` = `d9071b8`, `gw9_w3` = `16e154d`). Check
    `modified tracked files at the run: 0` in every run.txt.
  - **GW9 bundle:** `worklog/gw_pass/gw9/` `e708c91`, data `e535487`.
    Committed 13:14:32 UTC; run.txt end 13:14:19 UTC; the CSV blob =
    run.txt's.
  - **Check 31 (record now, no code; after the deadline):** the nightly
    has warned since 26 Oct: "entry 18931 GW8 player 411: multiplier 2 but
    the rule says 1 (chip None)". It looks like a vice-captain promoted
    when the captain did not play, which W2's multiplier rule does not
    handle. Fix it with a test after the GW9 deadline.
  - **Rescheduled after the GW9 deadline (Boris):** the slipped `s8c-wip`
    landing (with its landing tests) and the W3 merge (via `dry/W3`).

- **GW8 DECISIONS (Boris, before the deadline, Fri 23 Oct 17:30 UTC; for grading):**
  - **Transfer:** Saka → Rogers (CHE, 8.0); 1 FT, no hit.
  - **Chip:** none. The S7 calculator says HOLD for GW8, so Part C's chip
    rule applies.
  - **XI 3-4-3:** Kelleher; Calafiori, Muharemović, Thomas; Mbeumo,
    Rogers, Rudoni, Groß; Haaland, Thiago, Barry.
  - **Captain** Haaland, **vice** Calafiori.
  - **Bench:** Verbruggen, then Tarkowski, Branthwaite, Slater.
  - **Vetoes:** none (Saka out on his FPL status, i 0%).
  - Checked against xp_v2 as tested on the squad after the transfer (the
    CSV of `6034baa`, Rogers 5.29): the same XI, captain, vice and bench
    order, so it is the xp_v2 default.
  - **Bench Boost working plan:** GW10, the last week before the
    international break, unless next week's S7 calculator clearly says
    PLAY for GW9. GW9's free transfer goes towards the bench.
  - **Tonight:** Step 16 on its branch only; no runner pushes until the
    end of tonight's nightly.
  - **Saturday, after tonight's nightly:** W2 (tag `pre-W2`, merge
    `w2-wip` `23959bc`, push); then tell Boris when his real run on master
    is needed.

- **NOW (23 Oct, 14:25 UTC on): Friday, the GW8 refresh** (Boris).
  - Data `a88168a` (Boris's real run, 14:22 UTC, STATUS OK 29/29); Saka is
    status 'i', 0%, "Unknown return date".
  - **The bundle:** committed to master `worklog/gw_pass/gw8/` as `6034baa`.
    - Committed 14:26:29 UTC; run.txt end 14:26:18 UTC, before the 17:30
      UTC deadline.
    - The CSV blob = run.txt's.
  - W3's ban-risk line: Thiago P(ban) 0.444, unchanged.
  - **Re-runs** (`e05636a`, then the saka commit):
    - `bb_timing` (script unchanged);
    - `saka_cases` (the label of its lift-only line fixed to print the
      export's chance: "chance 50" was hard-coded on Thursday; the
      numbers are unchanged);
    - the named move Saka → Gibbs-White beside Saka → Rogers
      (`gibbs_white.py`, `.txt`, `_run.txt`).
  - **Next:** after the deadline, W2 on Sat 24 Oct (Boris's click); then
    `s8c-wip` on Sun 25 Oct; then W3 on Mon 26 Oct.

- (Earlier) **NOW (22 Oct, 18:00 UTC on): Thursday, the GW8 bundle plus Saka** (Boris).
  - Data `fb40c00` (the 21 Oct 22:07 UTC nightly, STATUS OK 29/29); Saka is
    status 'd', 50%.
  - **The bundle:** from the clean `d9071b8` worktree, committed to master
    `worklog/gw_pass/gw8/` as `c43c925`.
    - Committed 18:04:39 UTC; run.txt end 18:04:27 UTC, both before the
      Fri 17:30 UTC deadline.
    - The CSV's blob SHA-256 = run.txt's. gw8_pass.txt is written with CRLF
      and stored as LF, so only its blob hash differs (the same on
      Wednesday).
    - Its S9 section stops on the old chip lookup; the fix lands with W2.
  - **Saka's cases:** `saka_cases.py`, `saka_cases.txt` and
    `saka_run.txt`, committed as `9abc3aa`.
  - **Friday:** re-run `bb_timing.py` (and the Saka cases if asked) on
    Friday's refresh.

- (Earlier) **NOW (21 Oct, 10:00 UTC on): "Wednesday 21 Oct"** (verbatim in
  `prereg/W1b.md`, `W2.md`, `W3.md`, `S16.md`, master `87485f3`; the
  scratchpad `ruling_21oct.txt`). Item count 0 of 6.
  - Last night's nightly (22:06 UTC): STATUS OK 29/29, check 22 equal for 49
    entries in GW1–7, odds credits 476.
  - **W1b merged:** `w1b-wip` `dd10f24` took master (docs only), suite 739
    OK bare and with the data. Tag `pre-W1b` = `87485f3`. Master
    `f367cbd`, the tree identical to the tested branch, pushed 10:21
    UTC. The untracked `verify_W1b_pre.md` (identical to the branch's) was
    moved to the scratchpad `aside/`.
    - **W1b DONE:** Boris's real run (14:18 UTC, data `7dbc319`) green:
      STATUS OK 29/29, 739 tests. Final verifier PASS
      (`worklog/verify_W1b_final.md`); CHANGELOG "W1b done" (`6220e85`).
  - **dry/W2 pushed** (`f6fb2fa` = `w2-wip` with master and W1b; suite 751 OK,
    bare and with the data). The automatic dry run worked (W1b's first live
    exercise): `data-dryrun-W2` `1f66d69`, STATUS WARN 28/30.
    - check 30: odds skipped (expected);
    - **check 31: LEAGUE SKIPPED, "entry 4866471 GW7 player 411:
      multiplier 3 but the rule says 2 (chip None)"**, a rival's Triple
      Captain not in the chips record. Open for W2 before Saturday.
    - **Corrected and fixed: W2 amendment 3 DONE** (Boris's message
      verbatim, `prereg/W2.md`, master `5d4ad2b`).
      - The chip record was complete. The lookup read the chip from the
        totals chain, which cannot settle the newest gameweek (GW7), so
        every GW7 chip read None. Ours fails the same way; it was not
        reached.
      - The fix: the stored `entry_gw` chip, one line in `tools/league.py`
        and one in `fpl_league.py` (`ba138c7`). The test: chips in two
        consecutive gameweeks, both row orders. Mutations 3 of 3 red;
        suite 752 OK bare and with the data.
      - Fresh dry run `dry/W2` `ba138c7` → `data-dryrun-W2` `62ce283`:
        29/30, check 31 OK (CHIPS 37 lines, LEAGUE 58 lines); the one WARN
        is check 30, odds skipped by design.
      - Verifier PASS (Fable 5.1, `worklog/verify_W2_a3.md`), write guard
        clean. Report and CHANGELOG on `w2-wip` `23959bc`, pushed.
      - The merge stays Sat 24 Oct.
  - **Bench Boost timing (Boris, Wed, information; s8c-wip `d9071b8` stays
    the bundle commit):** `worklog/gw_pass/gw8/bb_timing.py`, its output
    `bb_timing.txt` and `bb_run.txt`.
    - It runs on the planner's xp_v2 matrix from a clean `d9071b8`
      worktree (`bundle8`) on data `7dbc319`, with W3's ban-risk line from
      `w3-wip` `16e154d`.
    - Plans: A = BB GW8, B = BB GW9, C = BB GW10 (beam widths 50 and 100
      agree).
    - **Re-run it on Friday's refresh** (Boris): first regenerate W3's
      ban-risk line on the new data (`fpl_squad.ban_risk`, into the
      scratchpad `gw8_bb/ban_risk_w3.txt` with its `#` source line); pass
      `--csv` with the newest bundle's `xp_v2_all.csv`; commit as a newer
      commit.
  - **The early GW8 look (Boris, Wed):** the bundle and `builder --freehit`
    from a clean `d9071b8` worktree on data `7dbc319`, committed to master
    `worklog/gw_pass/gw8/` (`f59c7ec`, 15:10 UTC; the CSV's blob
    SHA-256 = `run.txt`'s). Haaland is status 'a' again, so no flagged
    block.
  - **W2 prep:** `w2-wip` `84c9725` takes master (S2b; MIGRATIONS and
    CHANGELOG both kept), 492 sync tests OK, pushed. After the real W1b
    run: merge master (W1b) in, full suite, push `dry/W2`.
  - **W3 prep:** `w3-wip` `16e154d` takes master (docs only), pushed.
  - **Schedule:**
    - W2 Sat 24 Oct after the GW8 deadline (Boris's click);
    - `s8c-wip` Sun 25 Oct, with the landing tests;
    - W3 Mon 26 Oct via `dry/W3`.
  - **Step 16 parts 3–4:** the prereg is done (`df287ca`). On `s16b-wip`
    (the scratchpad `s16b`, off `df287ca`), `tools/cups/cups_2024-25.csv`
    and `cups_2025-26.csv` are built from Wikipedia's permanent revisions
    (the brackets are consistent) and are **not yet committed**. Next: the
    2026/27 cup and European CSVs, then the Monte Carlo and the backtest.
  - **Thursday:** no runner pushes from 11:30 UTC; Boris pastes the
    bundle run about 16:00 UTC (from `s8c-wip` `d9071b8`).

- (Earlier) **NOW (20 Oct, 19:00 UTC on): "Ruling, Tue 20 Oct, 21:00 Prague"** (verbatim
  in `prereg/S8c.md` amendment 4, `prereg/W1b.md`, BUILD_PLAN Part F F-M,
  master `6a46a79`; the scratchpad `ruling_20oct_2100.txt`).
  - **Point 1:** W1b merges Wednesday before 21:00 UTC (S2b was today's
    runner change). `w1b-wip` `5979985` is ready: verifiers PASS, Boris's
    dry run #40 green.
  - **Point 2:** the "if he plays" block for our flagged players, on
    `s8c-wip` `4d4bfa9`, pushed.
    - The gate is lifted only for that player: `xp_v2_live` gains
      `lift`; own is the record branch.
    - Mutations 8 of 9 (own's horizon equivalent).
    - GW8: Haaland if he plays 4.25 xp_v2, 4.44 own, captain 9 of 15. The
      CSV and the rest of the print are unchanged.
    - Suite 768 → 773, bare and with the data. **Verifier PASS**
      (`worklog/verify_S8c_a4.md`; its independent `core` recompute
      differs by 0).
    - **Thursday's bundle commit = `s8c-wip` `d9071b8`** (tools as at
      `4d4bfa9`).
    - Landing tests (Sun 25 Oct): sorted clubs, the two CSV toy gaps,
      own's minutes gate, the lifted value against `core`.
  - **Point 3:** F-M is recorded (no code). From GW8, each week, record
    what our flagged players actually score; revisit at GW15.
  - Then Step 16's prereg.

- (Earlier) **NOW (20 Oct, 14:45 UTC on): "Ruling, Tue 20 Oct night"** (verbatim in
  `prereg/S8c.md` amendment 3, `prereg/W3.md` amendment 2, `prereg/S2b.md`,
  master `6e7c918`, and the scratchpad `ruling_20oct_night.txt`). The
  item count reset to 0 of 6.
  - **Point 1 done:** S2b's after-report is corrected, with an amending
    CHANGELOG entry (master `8df892a`).
  - **Point 2:** "appended last in the table" is confirmed.
  - **Point 3, s8c-wip** (`ea95cf6`, pushed):
    - the bundle also writes `xp_v2_all.csv`: every export player, those
      not forecast at 0 with "not forecast" (the design choice, open for
      Boris);
    - the print is byte-identical with and without the CSV;
    - mutations 8 of 8; suite 764 → 767 bare;
    - GW8 run: 668 rows, Haaland "not forecast".
    - **Verifier PASS** (`worklog/verify_S8c_a3.md`). Report and
      CHANGELOG are on `s8c-wip` `93579dc`.
    - The clarified point 3 (prereg `65d6797`): a test that every CSV
      value is the picker's (`2ff26dd`, tests only). Verifier PASS
      (`worklog/verify_S8c_a3b.md`): all 668 real rows equal the
      picker's values.
    - **Thursday's bundle commit = `s8c-wip` `3750334`** (tools as at
      `ea95cf6`).
    - Open: the CSV's "every export player at 0" choice; two toy-gap tests
      for the landing.
  - **Points 3–4, w3-wip** (`bbe770a`, pushed):
    - REALISED reads the CSV at the newest commit whose committer time and
      `run.txt` end are both before the deadline, with the SHA-256 as
      `run.txt` records it;
    - our actual GW8 15; `realised_on` for both models; one of the 15
      missing gives "not recorded";
    - mutations 8 of 8; the real CSV reads end to end.
    - Suite 748 → 749. **Verifier PASS** (`worklog/verify_W3_a2.md`).
      Report and CHANGELOG are on `w3-wip` `6aca78b`.
    - Open: a +02:00 test and the `nightly.yml` comment, before the
      merge.
  - **W1b (started early):** `w1b-wip` takes master (`cd6d039`, the
    BUILD_PLAN conflict resolved keeping both). Then `09fcff4`: CAP 6 → 12
    (F-A), tests at 7, 12 and 13, the docs say 12, red at 6 and at 13.
    Pushed.
    - Suites and the delta verifier are running.
    - **The delta verifier passed** (`worklog/verify_W1b.md`, `a81e2b1`).
      Its two slips (comments still saying 6; no manual-dispatch test) are
      fixed in `596de21`; a re-check is running.
    - **Boris's dry run #40** on `596de21` (17:22–17:24 UTC) was green:
      `data-dryrun` `516326d`, STATUS WARN 28/29 (only check 30, odds
      skipped in a dry run), 739 tests. 25 sync calls: GW1–6 final, not
      re-fetched (S2b in a live run). Check 22: 49 entry-gameweeks GW1–7
      equal.
    - Re-check of the fix: PASS (`worklog/verify_W1b_fix.md`, `5979985`).
      Suite 739 OK, bare and with the data.
    - **Open:** merge tonight (before 21:00 UTC; the 21:40 nightly is the
      first real run) or Wednesday?
    - Then: tag `pre-W1b`, merge, real dispatch, final verifier.
  - **Then:** Step 16's prereg.
  - **Thursday's bundle (procedure):** in the s8c worktree at `d9071b8`:
    1. `git -C C:\GIT\FPL-data pull --ff-only`;
    2. `--restore`;
    3. `python tools/gw_pass.py --out <dir>`;
    4. copy `gw8_pass.txt`, `xp_v2_all.csv` and `run.txt` to master
       `worklog/gw_pass/gw8/`, and commit (worklog only) well before Fri
       17:30 UTC. Both the commit time and `run.txt`'s end must be before
       it.
    5. Friday's refresh: the same, a new commit.

- (Earlier) **NOW (20 Oct, 13:45 UTC on): "Ruling, Tue 20 Oct evening"** (verbatim
  in `prereg/S8c.md` amendment 2, `prereg/S2b.md`, `prereg/W3.md`
  amendment 1, and the scratchpad `ruling_20oct_evening.txt`).
  - **Point 1:** `s8c-wip` `71c9d17` stays the bundle commit; the
    sorted-clubs test is added at the Sun 25 Oct landing.
  - **Point 2:** the S2b after-measurement verifier: **WARN**
    (`worklog/verify_S2b_after.md`, master `f9dc78c`). Its four report
    defects are not corrected yet: they wait for Boris (an amending
    CHANGELOG line, report corrections):
    - the P(above) range −0.069, not −0.067;
    - the fetch-time end 13:01:33;
    - the xG/xA/ruleset cells not listed;
    - S6d's live forecast missing from the list (20 of the top 25 move,
      max 0.03).
  - **W3 amendment 1** (prereg master `0596125`; `w3-wip` `d3ea9c6` takes
    master, then `aea1f42`, pushed):
    - `fixtures.finished_provisional` is appended last;
    - BAN RISK counts provisional results, labelled;
    - REALISED grades GW8's xp_v2 from the bundle's pre-deadline commit
      (git history; the nightly checkout gains `fetch-depth: 0`), only if
      the bundle's 15 is our GW8 15.
    - Mutations 14 of 15 red; the survivor is equivalent.
    - Suite 737 → 748 bare.
    - On the real data copy: BAN RISK lists Thiago (4 cautions, P(ban)
      0.444).
    - **Verifier PASS** (`worklog/verify_W3_a1.md`): the frozen-clock log
      is byte-identical, and 10 of its 10 mutations went red.
    - Report and CHANGELOG are on `w3-wip` `191b0b0`. The merge is by Thu
      29 Oct via `dry/W3`.
    - Open: the "CSV" reading; the 15-equality guard (Friday's refresh
      after Boris's transfer); committer time as "timestamped".
  - **F-I (1) done:** the disclaimer was read (a liability text, no
    restriction). The 20 files are fetched, read with `python -I`, and
    placed read-only under `historical/football-data/`. The record is
    `worklog/downloads_2026-10-20.md` on `fi-wip` `aab64bf`; verifier PASS
    (`worklog/verify_F-I_downloads.md`, `fi-wip` `eceae17`).
  - **Item count: 6 of 6** since "Ruling, Tue 20 Oct": S2b, S8b, S8c, S8c
    amendment 1, W3 amendment 1, F-I downloads.
    - Step 16's prereg (parts 3–4) and W1b (Wednesday) wait for a chat
      review.
    - Step 16 needs decisions the plan leaves open: the bracket model,
      the blank and double rules, and the 2024/25–2025/26 European
      calendars for the backtest.

- (Earlier) **NOW (20 Oct, 13:00 UTC on): "Ruling, Tue 20 Oct afternoon"**
  (verbatim in `prereg/S8c.md` amendment 1, master `9ed7919`, and the
  scratchpad `ruling_20oct_afternoon.txt`).
  - **Points:**
    1. Thursday's bundle and Friday's refresh run from `s8c-wip`'s final
       commit. The output goes to master under `worklog/gw_pass/gw8/`
       before the deadline, with that commit in `run.txt`. `s8c-wip` lands
       Sun 25 Oct, dry run first.
    2. Tests for the two verifier gaps;
    3. the cap flag on every printed squad or move. Points 2 and 3 are due
       Wed 21 Oct 20:00 UTC.
    4. The S8b and S15 CHANGELOG entries go on master (done, `684cd3f`).
  - **Then:** W1b Wednesday, W3 (points 2, 3, 5), then F-I.
  - **Done:**
    - the real nightly dispatch (Boris, 12:59 UTC): data `63e6a44`, STATUS
      OK 29/29, 73 calls. S2b's after-measurement is in
      `worklog/cc_2026-10-20_S2b_after.md`, and the "S2b done" CHANGELOG
      entry is on master `f61d267`.
    - S8c amendment 1 code `52b2a65` on `s8c-wip` (pushed): new
      `tools/capflag.py`; flags in planner_live, S8's planner, the bundle
      and builder; the two gap tests; mutations 19 of 19. GW8 read-only:
      only the rule's line is flagged (ARS 3).
    - **S8c amendment 1 done:** suite 756 → 764, bare and with the data.
      Verifier PASS (`worklog/verify_S8c_a1.md`, Fable 5.1); 15 of its 16
      mutations went red, and the survivor is a sort-order coverage note.
      Report and CHANGELOG are on `s8c-wip` **`71c9d17`, the final commit
      for Thursday's bundle**.
  - **Item count since "Ruling, Tue 20 Oct":** 4 of 6 (S2b, S8b, S8c with
    S15 amendment 2, S8c amendment 1).
  - **Open for Boris:**
    - a post-dispatch verifier for S2b?
    - a sort-order test for the cap flag?
  - **Next:** W1b on Wednesday 21 Oct, on Boris's word.
  - **Thursday (bundle):** from the s8c worktree at the final commit:
    `git -C C:\GIT\FPL-data pull --ff-only`, `--restore`, then
    `python tools/gw_pass.py --out <dir>`. Copy the output and `run.txt` to
    master `worklog/gw_pass/gw8/` and commit (worklog only) before Fri
    17:30 UTC.

- (Earlier) **NOW (20 Oct, 11:00 UTC on): "Ruling, Tue 20 Oct"** (verbatim in
  `prereg/S8c.md` and the scratchpad `ruling_20oct.txt`). The item count
  reset to 0 of 6.
  - **Order:**
    - a. the landing and S2b today, the real run before 21:00 UTC;
    - b. report S8b's and S15's verifiers at once;
    - c. push `s17-wip`;
    - d. the live planner for the bundle by Thu 14:00 UTC;
    - e. W1b Wednesday;
    - f. W3 points 2, 3 and 5;
    - g. the F-I downloads, then Step 16 parts 3–4 and Step 18.
  - **Rules:** no runner pushes from Thu 22 Oct 11:30 UTC to the GW8
    deadline; no merges without Boris; stop at 6.
  - **Done:**
    - Boris's dry runs were green at 10:52 and 10:56 UTC: landing at
      `4f1c240`, s2b-wip at `a00ccc7`. The S2b dry run: WARN 28/29 (only
      ODDS SKIPPED in the dry run); check 22 equal for 42 entry-gameweeks.
    - **Landed:** master fast-forwarded to `8d0a50b` (the landing branch
      + master's docs); tag `pre-landing2` at `ce51207`; suite 687 OK,
      bare and runner-like.
    - `s17-wip` pushed (`90b62d4`; the earlier push had failed).
    - **S15 verifier PASS** → accepted (point 2); `s15-wip` `b22ee1c` with
      report and CHANGELOG.
    - **S15 amendment 2** (prereg master `5c90e08`): the rule's squad
      beside the builder's in live, on `s8c-wip` `615b35b`; mutations 6
      of 6. The header now names the acceptance (`--bb` stays
      information), which is a decision for the chat. Live GW8 `--freehit`:
      builder 65.93, rule 61.98 (spent 87.2), +3.95.
    - **S8c (point 1, the live planner)** built on `s8c-wip` (`7773a58`,
      `50e89dd`; prereg master `de8ca68`). It has the GW8 bundle section;
      mutations 11 of 11. Read-only live run on GW8: default Branthwaite →
      De Cuyper; simple rule Tarkowski → Gabriel. `s8c-wip` `518f69e`
      takes master `ce357fb`.
    - **S2b verifier PASS** on the dry run and the delta
      (`worklog/verify_S2b.md`, `s2b-wip` `434df0b`). Tag `pre-S2b` =
      `5c90e08`. **Merged:** master `ce357fb`; suite 708 OK, bare and with
      the data. Pushed 11:45 UTC. The untracked `verify_S2b_pre.md` (an
      older draft) was moved to the scratchpad `aside/`.
    - **S8b verifier PASS** → accepted (point 1): `s8b-wip` `cfa7a36` with
      report, verifier file and CHANGELOG. +19.58 [+1.28, +38.70].
      Reported to Boris 11:50 UTC. Open: land the S8b and S15 CHANGELOG
      entries on master before Thu 11:30 UTC?
    - **S8c done** (with S15 amendment 2): verifier PASS
      (`worklog/verify_S8c.md`, Fable 5.1); `s8c-wip` `ca96b6a` with report
      and CHANGELOG; suite 727 → 756, bare and with the data. Ready for
      Thursday's bundle. Open: run the bundle from `s8c-wip`, or land it
      before Thu 11:30 UTC (a dry run, because the nightly runs `tests/`)?
      Also open: tests for the verifier's two survivors, and whether to
      print when the rule's squad is not cap-legal.
  - **In progress:**
    - **waiting on Boris:** the real nightly dispatch of master `ce357fb`
      before 21:00 UTC. It is the first real re-fetch of GW1-6 (expect 73
      calls). After it: `s2b_measure.py` (copied to the scratchpad) on
      `e1154dd` against the new data commit, then the CHANGELOG entry
      "S2b done".

- (Earlier) **NOW (20 Oct morning on): the night ruling ("Ruling, Mon 19 Oct",
  verbatim in `prereg/S6e2.md` amendment 1, `prereg/S8b.md`,
  `prereg/S15.md`, `prereg/S17.md`, and the scratchpad
  `ruling_19oct_night.txt`).** The item count reset to 0 of 6.
  - Order: the S6e2 fix → F-F → F-G → F-H → F-I (a proposal doc only).
  - Branches only. On master only preregs and this file, plus F-L in
    BUILD_PLAN, as ruled. No merges, landings or dispatch requests.
  - Points 1–3 (W3) are recorded, but their code has not started:
    - point 2: GW8 graded from the bundle file if its commit is before the
      deadline;
    - point 3: ban risk counts `finished_provisional` fixtures, labelled.
    W3 needs both before its merge (by Thu 29 Oct), and Thursday's bundle
    must carry own + xp_v2 for all 15 plus the captain table.
  - **Items:**
    1. **S6e2 DONE** (`s6e2-wip` `d87f8aa`): fix re-verified PASS; the FAIL
       stands; the keeper-saves line closed.
    2. **S8b (F-F)** (`s8b-wip` `7580cf2`): **PASS**. Planner (no hits)
       − baseline +19.58 per squad-season [+1.28, +38.70]; 2024/25, a 4 h
       10 min run. Mutations 13 of 14 (b2 equivalent). Verifier running.
    3. **S15 (F-G)** (`s15-wip` `91f401d`): **PASS**. Builder − rule
       +33.31 window points per date [+25.29, +41.54]; ≥ the rule on
       0.78 of dates; projected ≥ on every date; 68 dates. The first run
       crashed on 2024/25's AM rows (fixed before any result). Mutations
       18 of 18. Verifier running.
    4. **S17 (F-H) DONE** (`s17-wip` `90b62d4`): Brier skill +0.084
       [−0.022, +0.169] → PASS on the point estimate (bar ≥ 0.05). GW20
       −0.075, GW26 +0.241, GW32 +0.209; overconfident deciles. Verifier
       PASS (Fable 5.1); its 3 survivors closed. Information only;
       adoption needs Boris.
    - W3 point 3 needs `finished_provisional`, which the sync does not
      store: a fixtures migration in W3.
    5. **F-I proposal** on `fi-wip` (`worklog/proposal_F-I_sources.md`):
       nothing downloaded; three questions for Boris in it.
  - F-L is recorded in BUILD_PLAN Part F (`6ae5923`).
  - Nightly 21:40 UTC 19 Oct: STATUS OK 28/28; 614 tests; own 281,
    xg/minutes/bottomup 261, fpl_ep 668; odds 20 events, 484 credits.
  - Tuesday dry runs: not clicked as of 07:10 UTC; the last data-dryrun
    commit is 19 Oct 10:58.

- (Earlier) **NOW (19 Oct evening on): RULING 19 Oct evening.** It is verbatim in
  `prereg/W2.md` (amendment 2), `prereg/W3.md` and `prereg/S6f.md`, and in
  the scratchpad `ruling_19oct_evening.txt`. The item count restarted at 0.
  - Tonight, in order: F-B (W3) off `w2-wip`, then F-D (S6f), then S6e2,
    then F-F and F-G as far as the harness allows. No merges or landings.
    Park anything that needs Boris here, with the exact question.
  - Tuesday after 00:00 UTC Boris clicks the dry runs of
    `landing-2026-10-19b` and `s2b-wip`.
  - Items since the review: W2a2 (1), W3 (2), S6f (3). Stop after 6.
  - **W2 amendment 2 DONE** on `w2-wip` `eb9a143`: any exception inside a
    section ends SKIPPED with check 31's WARN; verifier PASS (Fable 5.1).
    The flag rule stays event 2.
  - **W3 (F-B) DONE** on `w3-wip` `5e8105d` (verifier PASS, Fable 5.1;
    its surviving mutation closed in `3fe1076`). The parked questions
    below hold, plus: "BAN RISK follows S12's rule (cautions in fixtures
    FPL has marked finished); tonight GW7 is still finished = 0, so
    Thiago's 4th caution is not counted. Count kicked-off fixtures
    (provisional) instead, or keep S12's rule?" Thiago IS on 4 cautions
    (GW4-7): a GW8 booking bans him for GW9.
    (Built on `w3-wip` `09b3a50`, off `w2-wip` + the landing; prereg
    master `ccb5882`.)
    - xp_v2 is the seventh source, from an AST port of xp_v2_live's
      closure, with the S11 prior in the committed
      `priors/s11_prior_2025-26.json` (`tools/make_prior.py`) and the
      export carrying code, first_name and second_name.
    - New sections: CAPTAIN, BAN RISK and REALISED.
    - Real GW8: identical to the tool (285 players); the six other sources
      are unchanged.
    - Suite 699 → 716; mutations 19 of 19.
    - **Parked for Boris (W3, before its merge):** "The runner has no
      historical/ folder and its record never opens the database, so last
      season's S11 prior travels as priors/s11_prior_2025-26.json (109 KB,
      derived from vaastav 2025/26, SHA-256s recorded), and the export
      gains code, first_name and second_name. OK to merge it this way?"
      Also: "GW8's xp_v2 is not in the log (W3 merges after GW8): grade
      GW8's xp_v2 from the bundle file worklog/gw_pass/gw8/ (labelled), or
      leave it 'not recorded'?"
  - **S6f (F-D) BUILT, the test FAILS its bar** on `s6f-wip` `483a8a6`
    (prereg master `3c955b5`); verifier running.
    - 2024/25 GW5-38, DEFCON removed on both sides: xp_v2 − own_rebuilt
      −0.396 per squad per gameweek [−0.864, +0.045] (season −13.5).
    - S6b's xp_v2 − own_proxy +0.357 [+0.177, +0.548]; own_rebuilt −
      own_proxy +0.754.
    - Per F-D, this does not revert GW8+ by itself; it goes to the chat,
      and the GW10 revert rule governs.
    - **Parked for Boris:** "S6f fails on 2024/25 (xp_v2 below own_rebuilt
      by 0.40 a squad-gameweek, CI [−0.86, +0.05]) while S6c passed the
      switch on 2025/26. GW8 stays on xp_v2 as ruled unless you say
      otherwise; the GW10 revert rule decides."
  - **S6f DONE** on `s6f-wip` `0b16969`: verifier PASS (Fable 5.1); its
    own loop reproduced the primary within 1e-6. Correction in the report:
    own_proxy (secondary only) keeps a logistic DEFCON floor with count 0
    (secondary +0.357 with, +0.373 without); the primary's sides are
    exactly 0.
  - **STOPPED: S6e2's verifier WARNs** (`s6e2-wip` `7f0b148`, verify file
    committed, nothing else changed). Every reported number stands (the
    run's mu ≤ 8.43; FAIL reproduced independently), but
    `floor_points` can loop forever for some mu ≥ 12.765. **Parked for
    Boris:** "Fix floor_points (stop when the pmf has underflowed or bound
    j; tests at mu 120 and 12.765), re-verify, and then file S6e2's report
    and CHANGELOG? The recorded FAIL does not change." The report draft is
    the scratchpad `cc_2026-10-19_S6e2.md`.
  - **S6e2 BUILT, the test FAILS its bar** on `s6e2-wip` `d80644c`
    (prereg master `f485223`; off `s6f-wip` + `s6e-wip`).
    - 2024/25 keeper points (xp_v2 + Σ E[floor(S/3)] − xp_v2): +0.024
      [−0.016, +0.066]; MAE +0.305 (worse).
    - Choice differs 0.05; E[floor(S/3)] 0.767 v E[S]/3 1.100.
    - Not adopted.
  - **F-F (S8b) and F-G (Step 15) PARKED for Boris, the exact question:**
    "Both need xp_v2 for gameweeks t+1..t+5 at origin t; S6b's replay and
    the live forecast define only the next gameweek. Everything carries
    over except the fixture lambda: football-data's prices are pre-closing,
    so for weeks after t they were not known at the origin. Proposed: the
    odds-implied lambda for week t (as S6b), and the fallback fitted on
    results before the origin for t+1..t+5. Live, that is the Odds API
    snapshot where it prices the fixture, else the fallback. OK, or the
    fallback for all six weeks?" Neither is started.
  - Items since the review: W2a2, W3, S6f, S6e2 = 4 of 6.

- (Earlier) **NOW (19 Oct, 16:00 UTC on): W2, then Part F, overnight** (Boris, verbatim):

  > 2. Start W2 now on its own branch off master, as prereg/W2.md lays out; it merges Saturday 24 Oct after the GW8 deadline, outside 9d. Stop W2 at a clean point when Tuesday's S2b and landing work is due (after 00:00 UTC, once Boris has clicked the dry runs).
  > 3. If W2 is done before then: continue with Part F in order (F-C and F-D are offline, so they may run before F-B; F-B builds on W2 and must merge by Thu 29 Oct). Overnight, park anything that needs Boris in the state file with the exact question and move to the next item; no merges or landings without him.

  Verifier rule until the Fable reset, Tue 20 Oct 08:00 Prague (Boris,
  verbatim): "keep running the verifier on Fable past 80%, up to its limit;
  if a Fable run is refused for the usage limit, fall back to Opus at xhigh
  and say so in the report. After the reset, the normal rule returns (Fable
  unless the weekly bar is above 80%)."

  Point 1 of the same message ("your reading stands, every other XI player
  within 0.3 xP of the captain") is in `prereg/S14.md`.

  **W2 progress** (`w2-wip` off master `6a94467`, worked in the scratch
  worktree `<session scratchpad>/w2`; scripts in the scratchpad:
  `patch_w2a.py`, `make_fpl_lambda.py`, `patch_w2b*.py`, `check_w2a.py`,
  `check_w2b.py`):
  - **(a) done** `4d48697`: `fetched_at_utc` on transfers, chips,
    standings and player_history; `players.code`; `standings.label_error`
    flags the seven event-2 rows (total off the GW2 `entry_gw` chain), kept
    byte for byte; the export skips `label_error = 1`. On a copy of the
    real database: 7 flagged, 42 kept, the export identical to master's.
    The positional inserts became named-column inserts.
  - **(b) done** `aa5352a`: `fpl_lambda.py` (S5's live functions copied by
    AST from `tools/odds_lambda.py`; the fallback's results come from the
    export, so the record never opens the database); `record_status`
    source `bottomup_lambda`; no snapshot → RECORD SKIP (WARN in check 29).
    `SOURCES` gain it in `fpl_nightly.py` and `checks.py`; test_W1, test_S3
    and test_fpl learn the sixth source. Real data: identical to the tool for
    264 players; the five other sources identical to master.
  - **(c) done** `451ade6` (+ test `109e58a`): `fpl_chips.py`,
    `fpl_league.py`, `fpl_bt.py` and `fpl_pit.py` (the AST closure of the
    tools, verbatim, aliases kept; scratchpad `make_sections.py`);
    `fpl_sections.py` appends CHIPS and LEAGUE to the night's report;
    `<SECTION> SKIPPED:` and `SECTIONS FAILED` are WARNs in the new check
    31, never a red night. Real data: identical to the tools (37 and 69
    lines).
  - Suite 614 → 625 bare. A runner-like run (`FPL_DATA_DIR`) was in
    progress; stand-in zones not run (no zone data on this PC; the dry
    run's Linux image covers it). Mutations 17 of 17. Verifier on Fable
    running at about 17:00 UTC; then the report
    `worklog/cc_2026-10-19_W2.md` and CHANGELOG (with the label_error note)
    on `w2-wip`.
  - **Dry run:** after W1b is live, push `dry/W2` (allowed in the GW8
    freeze, RULING 19 Oct afternoon point 3); else Boris's manual dispatch.
  - **W2 DONE on `w2-wip` `d0ac3f5`** (about 17:30 UTC): verifier PASS
    (Fable 5.1, `worklog/verify_W2.md` on the branch); suite 625 bare and
    625 runner-like; report `worklog/cc_2026-10-19_W2.md` and CHANGELOG on
    the branch. Its notes: the standings flag rule must stay limited to
    event 2 (other events' snapshots differ by 2–11 points too, worth an S9
    look). Not merged: Saturday after the GW8 deadline, after a dry run.
    Before merging, `w2-wip` takes master (S2b, W1b, the landing; expect
    conflicts in `fpl_sync.py`, `checks.py`, `test_fpl.py`, `tests/`). Tag
    `pre-W2`, merge, Boris's real dispatch.
  - **Items since the last chat review** (Boris's W2 + Part F message):
    W2 = 1 of 6.
  - **S10b DONE** on `s10b-wip` `a454e09` (verifier PASS, Fable 5.1;
    report `worklog/cc_2026-10-19_S10b.md` and CHANGELOG on the branch;
    suite 692). Not landed: it rides with a later landing (offline; tests/
    changes need a green dry run). Items since the last chat review: W2,
    S10b = 2 of 6.
  - **F-D (S6f) PARKED for Boris, the exact question:** "2023/24 and
    2024/25 have no defensive-action counts, so DEFCON is missing both in
    the models' inputs (bottomup's defcon90 and xp_v2's DEFCON hit rate read
    0) and in the outcomes (the 2026/27 re-score's DEFCON points are 0,
    flagged). F-D compares xp_v2 with own_rebuilt on those outcomes. Run it
    with DEFCON missing on both sides (stated as a limitation), or score the
    outcomes without the DEFCON category at all, or wait for a source of the
    counts?" Without an answer, F-D is not started; F-E goes first.
  - **F-E (S6e) built** on `s6e-wip` (off the landing branch + master;
    prereg master `16f6605`; code `87f6282`; scratch worktree `s6e`).
    2025/26 test **FAIL** on its bar: keeper points xp_v2 + saves − xp_v2
    −0.101 [−0.197, −0.007] per squad per gameweek (season −3.4); keeper
    MAE +0.393 [+0.340, +0.444] (worse); the choice differs in 0.13 of
    squad-gameweeks; k from 2024/25 split-half. For the chat (not tuned):
    the ruled E[saves]/3 overstates E[floor(saves/3)], which may explain
    part of the MAE rise. Not adopted. 2024/25 run not done (needs the
    harness generalised; shared with the parked F-D).
  - **S6e DONE** on `s6e-wip` `85f288b` (about 18:10 UTC): verifier PASS
    (Fable 5.1, `worklog/verify_S6e.md`): the item is done correctly and
    the model's FAIL is recorded. 12 of the verifier's 19 mutations went
    red; the 7 survivors were test gaps, and three are closed in `e08660e`
    (tests only; my mutations 6 of 6). Suite 692. Report
    `worklog/cc_2026-10-19_S6e.md` and CHANGELOG on the branch. Not
    landed: offline, with s10b-wip in a later landing (tests/ changes need
    a green dry run). Items since the last chat review: W2, S10b, S6e = 3
    of 6.
  - **STOPPED after S6e** (Part F: "Stop on a FAIL"). Open for Boris:
    (1) the F-D question above; (2) S6e: should a discretised term,
    E[floor(saves/3)] from a Poisson on E[saves], get its own
    pre-registered test at the GW10 checkpoint? (3) Next if he says go:
    F-F (S8b) and F-G (Step 15) both test 2024/25, so they need the same
    harness generalisation as F-D and F-E's 2024/25 run; F-B (W3) can be
    built on `w2-wip` now and merged by Thu 29 Oct.
  - **F-C / S10b built** on `s10b-wip` (scratch worktree `s10b`; prereg
    master `c0116fe`; downloads `5918f02` with the record
    `worklog/downloads_2026-10-19b.md`; landing merged `4ddea35`; code
    `a2902f9`). Reproduction PASS: 2023-24 11,086 of 11,086, 2024-25
    11,431 of 11,431 (exact). Neither season had a goalkeeper goal, so the GK
    goal value is untested. Re-scores in `tools/out/rules_<season>/` (28,742
    and 26,919 rows; DEFCON missing, flagged). 2025/26 path byte-identical to
    Step 10. Mutations 8 of 8. Still to do: the full suite, the verifier
    (Fable), the report `cc_2026-10-19_S10b.md`, CHANGELOG, push. Then
    F-D (S6f).
  - (Earlier plan) **Part F, F-C first** (Step 10b, offline): prereg
    `prereg/S10b.md` with F-C's text verbatim. The downloads are approved
    in F-C (record the URL, fetch time and SHA-256; data only; read with
    `python -I`): vaastav `data/2022-23`, `2023-24`, `2024-25`
    (`merged_gw.csv`, `fixtures.csv`, `teams.csv`, `players_raw.csv`) and
    football-data E0 2023-24 and 2024-25. Then F-D (S6f), F-E (S6e), then
    F-B (W3, merge by Thu 29 Oct).
  - Then: mutations for all three pieces, the full suite four ways (bare,
    runner-like, stand-in zones, hermetic), a frozen-clock regeneration,
    the verifier, the report, CHANGELOG (with the label_error note). No
    merge: Saturday after the deadline, after `w2-wip` takes master with
    S2b and W1b (expect conflicts in `fpl_sync.py`, `checks.py`,
    `test_fpl.py` and tests with S2b's changes).
  Before the landing: merge master into `landing-2026-10-19b` (docs only
  since its verification) so master can fast-forward.

- **CURRENT (19 Oct, about 16:00 UTC), after RULING S14 (Boris accepts) + Part F:**
  - S14 accepted as information (`prereg/S14.md`, master `677f34e`): the
    captain table prints in the GW8 bundle; the captain rule is unchanged;
    the table is shown beside any options within 0.3 xP, with no
    tie-break. GW10 items: the thin 15+ tail and keepers near zero
    (saves).
  - **S14 amendment 1** (prereg `3de32ff`, code `282f7e4` on the landing
    branch): section 7 lists the options within 0.3 xP of xp_v2's captain
    (today Saka 6.00, option Calafiori 5.83). Mutations 6 of 6; verifier
    PASS (Fable 5.1); suite 687; records `354cfe0`. Landing branch tip
    after this file: lane B's items, S6c, S6d, S14 and amendment 1, for
    Tuesday's dry run.
  - **RULINGS PART F** are verbatim in BUILD_PLAN.md "Part F - queued
    rulings". Each item's text goes verbatim into its prereg before its
    code. Order after the GW8 queue: F-B (W3, merge by Thu 29 Oct), F-C,
    F-D, F-E, F-F, F-G, F-H, F-I; F-J at the GW10 checkpoint (about 9 Nov);
    F-K parked.
  - **F-A, effective now:** 12 dry runs per UTC day, manual and
    push-triggered together. The text is in `prereg/W1b.md`; W1b's cap
    constant goes to 12 when W1b is worked on Wednesday.
- **Earlier (19 Oct, about 15:30 UTC), after RULING 19 Oct afternoon:**
  - The ruling is verbatim in `prereg/S14.md`, `W2.md`, `S16.md`, `S2.md`,
    `S2b.md` (master `fc56fd5`) and `S6c.md` and `S6d.md` (landing branch
    `5fda195`). BUILD_PLAN Step 20 holds the GW10 item "xp_v2 + saves". The
    lane-B handover note now says 2025/26 priors.
  - Point 6, done (landing branch `aac4b66`, reports and CHANGELOG): the
    GW5–7 retro uses the actual post-wildcard 15, official points (sums
    equal `entry_gw`: GW5 60, GW6 49) and no autosubs, by FPL or the rule.
    The gap is selection: GW6 own 59 (Verbruggen +7, Thomas +2, Tarkowski
    captain +1), xp_v2 61 (+ Rudoni +3); GW5 both 54. GW6
    `points_on_bench` 11 v 22 flagged for S2b.
  - **S14 done** on `s14-wip` (prereg rows master `15e18fa`, code
    `0def550`, report `4aab84d`): `tools/points_pmf.py`, bundle section 7
    (captain table). Test PASS on both conditions: Brier +0.00118 [+0.00070,
    +0.00178]; 10+ hauls 403.6 predicted v 449 (−10.1%). Thin tails: 15+
    predicted 47 v 75. Verifier PASS (Fable 5.1); suite 676 → 686;
    mutations 18 of 18. Information only until Boris accepts.
  - **Landing 2** (`landing-2026-10-19b`, tip `3ea0459` plus this file):
    lane B's items, S6c, S6d, S14, the provenance line, the
    reconciliation; 686 tests. **Tuesday after 00:00 UTC:** Boris's
    dry-run click on it and on `s2b-wip`; on green and outside 9d,
    fast-forward master to the landing branch, then merge master into
    `s2b-wip` and `w1b-wip`.
  - **Items since the last chat review** (RULING 19 Oct afternoon): S14 =
    1 of 6.
  - **Scratch worktrees left:** `landing` and `s2b` in the session
    scratchpad (the branches are pushed).
  - **Next by queue:** S2b Tuesday (dry run, merge before 21:00 UTC,
    Boris's real dispatch, after-measurement incl. GW6
    `points_on_bench`); W1b Wednesday; the GW8 bundle Thursday about 18:00
    Prague and Friday morning (`worklog/gw_pass/gw8/`); W2 in the gaps
    (dry/W2 pushes allowed in the freeze, point 3).
  - Dry runs move to Tuesday after 00:00 UTC (point 5): the landing branch
    and `s2b-wip`.
- **Earlier (19 Oct, about 13:30 UTC):**
  - **S6c done** on `s6c-wip` (`d662656` prereg, `11c262c` + `28d0578`
    code, `247edb9` report): xp_v2 − own_rebuilt +0.515 [+0.213, +0.816]
    per squad per gameweek → **GW8 SWITCH STANDS**; verifier PASS (Fable
    5.1); suite 652 → 660. Report `worklog/cc_2026-10-19_S6c.md`.
  - **S6d (queue item 2) done** on `s6d-wip` (prereg `9fa7ab1`, code
    `4d2d1c7` + `a1595e4`, test gap `822d324`, report `6c0feef`; S6c
    merged in `c98487b`): `tools/xp_v2_live.py` (xp_v2 as tested live; its
    core equals S6b's `Replay.xp_v2` exactly on 2025/26), the bundle's
    section 5 (own v xp_v2 as tested, the default from GW8; own picks GW8
    when it is missing) and the keepers' xp_v2, the GW5–7 live column (GW5
    +0, GW6 +2). Verifier PASS (Fable 5.1); suite 660 → 667; mutations 15
    of 16 red, 1 equivalent. Report `worklog/cc_2026-10-19_S6d.md` (on the
    branch until the landing).
  - **S2b step 1 done early:** master merged into `s2b-wip` (`0d94be9`,
    clean, 635 tests OK). Tuesday: the dry run (Boris), then the rest.
  - **Items since the last chat review:** S6c, S6d = 2 of 6.
  - **Landing 2 ready:** `landing-2026-10-19b` = master + `s6d-wip` (lane
    B's S8, S11, S12, S13, S6b, the bundle, provenance; S6c; S6d) + the
    CLAUDE.md provenance line + SESSION_STATE_B.md marked closed; 676 tests
    OK; provenance check in `worklog/cc_2026-10-19_landing2.md` (on the
    branch). Needs Boris's dry-run click; on green and outside 9d (never
    21:00 UTC to the end of the nightly; the GW8 window opens Thu 22 Oct
    11:30 UTC) fast-forward master to it. Until then master takes only
    this file, merged into the landing branch at once (docs only).
  - **Scratch worktrees (superseded, see CURRENT)** (session scratchpad, registered in this repo):
    `s6d` (s6d-wip), `s2b` (s2b-wip at `0d94be9`), `landing`
    (landing-2026-10-19b). A fresh session can remove them with `git
    worktree remove`; the branches are pushed.
  - **Waiting on the chat:** Step 14's mean-match question
    (`prereg/S14.md`); the live prior season (S6d report, decision 1).
  - **Open for the chat:** (1) S6d's prior season: 2025/26 for the live
    forecast (BUILD_PLAN Step 11, "priors come from last season"); lane
    B's handover named 2024/25. (2) Step 14: xp_v2 has no saves term and
    no goals-conceded term in its xg half, so a PMF with saves at their
    measured rate cannot match xp_v2's mean within 0.05 for keepers;
    question in the S6d report.
  - **Next:** the landing branch (lane-b items + `s6c-wip` + `s6d-wip` +
    the CLAUDE.md provenance line) needs one dry run (it changes `tests/`):
    Boris's click, Tuesday with S2b's or Wednesday's; land before Thursday
    11:30 UTC.
- **Merged session, 19 Oct 12:50 UTC (Boris's queue, in order):**
  1. S6c today, on `s6c-wip` off `origin/lane-b`, as ruled in
     `prereg/S6b.md`.
  2. The live "xp_v2 as tested" forecast (S11 shares in the xg half,
     bottomup_lambda, current minutes model) in `tools/gw_pass.py`, beside
     own: XI, bench and captain. Required for the GW8 switch.
  3. S2b Tuesday: dry run, merge before 21:00 UTC, Boris's real dispatch.
  4. The landing of lane B's items (S8, S11, S12, S13, S6b, S6c, the
     bundle, the CLAUDE.md provenance line): Tuesday or Wednesday, one dry
     run, before Thursday 11:30 UTC.
  5. W1b Wednesday.
  6. Step 14 (RULING Step 14, Boris 19 Oct; prereg first), by Thursday
     afternoon so the bundle can print it.
  7. The GW8 bundle: Thursday about 18:00 Prague and Friday morning after
     the nightly; files under `worklog/gw_pass/gw8/`.
  8. W2 in the gaps (merge Saturday after the deadline, `prereg/W2.md`).
  Verifier: Fable unless its weekly bar is above 80% (then Opus xhigh);
  Fable resets Tuesday 08:00. Stop after 6 items without a chat review.

- **CURRENT, for a fresh lane A session (19 Oct; the old session ended here by
  RULING W2 standings + lanes merge).** Read
  `CLAUDE.md`, `BUILD_PLAN.md` and this file, then wait for Boris.
  - **Master:** the commit carrying this file (`git log -1 --
    worklog/SESSION_STATE_A.md`), 614 tests green. No W2 code exists yet;
    `w2-wip` is not created. Landed 19 Oct: W1, S16 part 2,
    S10, S16 part 1 and its void-round amendment; lane B's S4, S5, S6, S7
    and S9.
  - **Untracked here on purpose:** `worklog/verify_S2b_pre.md` (on
    `s2b-wip`) and `worklog/verify_W1b_pre.md` (on `w1b-wip`). Move each
    aside before merging its branch.
  - **Tuesday 20 Oct, S2b** (`s2b-wip` `de65e1b`, verifier PASS on
    `19b303c`):
    1. merge master into `s2b-wip` (master moved a lot), full suite;
    2. Boris dispatches the dry run (manual; W1b is not live), then read back;
    3. the Fable verifier on the dry run and the delta;
    4. tag `pre-S2b`; merge before 21:00 UTC; Boris's real dispatch. That is
       the first real re-fetch of GW1-6: expect 48 extra calls;
    5. the after-measurement with `s2b_measure.py`, including lane B's S4,
       S5, S6 and S9 numbers on the after-database (they are on master now).
  - **Wednesday 21 Oct, W1b** (`w1b-wip` `1118948`, verifier PASS on
    `a9248d1`; the 04:00 close and the missing-deadline WARN since):
    1. merge master into `w1b-wip`. `BUILD_PLAN.md` changed on master in lane
       B's landing; check Part E merges cleanly;
    2. the verifier on the delta `28092d8..`;
    3. the last manual dry run (Boris);
    4. tag `pre-W1b`, merge, real dispatch, final verifier.
    Then lanes ask for dry runs by pushing `dry/<item>`.
  - **W2** (RULING W2 build; prereg `prereg/W2.md`, master `08d6a95`, with
    acceptance tests per piece). Build on `w2-wip` off master; merge Saturday
    24 Oct after the GW8 deadline, outside 9d. Suggested order, small to
    large:
    - **(a) `fpl_sync.py`:**
      - `fetched_at_utc` on `transfers`, `chips`, `standings`,
        `player_history` (`picks` comes from S2b);
      - `players.code`;
      - **the standings, per RULING W2 standings (19 Oct, prereg/W2.md,
        replacing acceptance test 4):** do not rewrite the seven mislabelled
        event-2 rows; keep them byte for byte.
        - Add `standings.label_error` (0/1) by migration, and set it to 1 on
          those seven rows, with a CHANGELOG note.
        - Make every reader skip `label_error = 1`. Find them first: the
          export, checks, `fpl_edge` and lane B's tools.
        - GW2 league rank stays "not recorded".
        - No row is removed, so the gate's grow-only holds.
    - **(b) `bottomup_lambda` as a sixth source:** port the forecast from
      `tools/odds_lambda.py`. Find the function S5 adopted: its live mode
      takes W1's newest odds snapshot before the next deadline, the mean
      price across bookmakers, h2h without h2h_lay and totals at 2.5.
      - Prove byte-identical numbers against the tool on the same snapshot.
      - RECORD SKIP, a WARN, without an odds file.
    - **(c) Report sections CHIPS and LEAGUE:** port `tools/chips.py` `live()`
      with the part of `tools/backtest.py` Harness that `residual_pools`
      uses, and `tools/league.py` `report()`. Byte-identical against the
      tools on the same data folder, seeds and resamples. A missing input
      gives `<SECTION> SKIPPED:` and a new check 31 WARN.
    - Never import `tools/` from the runner (the existing test).
    - Lane B owns `tools/`: copy, do not edit their files.
    - Open question: the runner freeze for the GW8 deadline runs from 22 Oct
      11:30Z to the deadline, 23 Oct 17:30Z. Do pushes to `dry/W2` count?
      Ask before pushing one inside it.
- **Monday 19 Oct, end of day (11:05 UTC):** RULING lane A open points, 19
  Oct, is verbatim in `prereg/S16.md`, `S10.md` and `W1.md`.
  - **S16 part 1 landed** (`53b5246`, CHANGELOG `4d3e9b5`).
  - **The void-round amendment landed** (`dc4bc28`): 2022-23 GW7 is labelled
    "void round" and kept outside the base rates, with both counts printed.
  - **CHANGELOG** records the goalkeeper-goal discrepancy (`game_config` 10,
    frozen `bottomup` 6) and check 30 strict.
  - **Landed today:** W1, S16 part 2, S10, S16 part 1 and its amendment.
    Master `dc4bc28`, 614 tests.
  - **Next:**
    - Tuesday S2b: merge master into `s2b-wip` (it has moved: W1, lane B's
      landing, S10, S16), then the dry run, the verifier on the dry run and
      the delta, tag `pre-S2b`, merge before 21:00 UTC, real dispatch,
      after-measurement.
    - Wednesday W1b: merge master into `w1b-wip` first (`BUILD_PLAN.md`
      changed on master), then the delta verifier, the last manual dry run,
      tag, merge, real dispatch, final verifier.
  - **Parked:** Step 16 parts 3-4 (missing inputs).
- **Monday 19 Oct, later (RULING lane A 19 Oct midday, verbatim in prereg/S16.md):**
  - **S10 landed** on master `349e1a7`, merge `63906e6`.
    - Measurement PASS: 11,361 of 11,361; verifier PASS; landing dry run
      `415c9a9`.
    - It had merged lane B's landing of S4, S5, S6, S7 and S9 (`6bd378b`)
      first.
  - **Downloads are data, never code:** now a rule in `CLAUDE.md` (both lanes).
    The 06:45 UTC incident is in CHANGELOG (`47142a3`).
  - **S16 part 1** (blank and double history, 2018/19 on, from the `event`
    field): built on `s16-wip` (`2ed24d6` code, `0bec736` report).
    - Reproduction PASS, 2024-25 and 2025-26; verifier PASS.
    - Waits for one green dry run of `s16-wip`, then the CHANGELOG entry and
      the merge.
  - **Open for the chat:**
    - 2022-23 GW7: the whole-round blank reads as an unused number, so
      2022-23 counts 22 blanks against 42 doubles;
    - the goalkeeper goal: 6 in the frozen `bottomup` model, 10 in
      `game_config`;
    - check 30's "any of three" reading.
  - **Next, by plan:**
    - S2b on Tuesday: the dry run of `s2b-wip`, the verifier on the dry run
      and the delta, tag `pre-S2b`, merge before 21:00 UTC, real dispatch,
      after-measurement;
    - W1b on Wednesday: merge master into `w1b-wip` first. `BUILD_PLAN.md`
      changed on master in lane B's landing; W1b's Part E text must merge
      cleanly.
- **Monday 19 Oct (RULING morning 19 Oct, verbatim in the W1, S2b, W1b, S16
  and S10 preregs):**
  - **W1 done.**
    - Merged `20309df` (tag `pre-W1` = `5b38b41`).
    - Real dispatch, run 39208578261: data `bd724ca`, STATUS OK 28/28, first
      real odds file, `fpl_ep` 668, credits 488 left.
    - Final verifier PASS (`worklog/verify_W1.md`); report and CHANGELOG
      `9f03bcf`.
  - **S16 part 2 landed.** Merge `f2820e3`, after its green dry run
    (`data-dryrun` `24881f1`); CHANGELOG `086a237`.
  - **W1b updated** on `w1b-wip` `1118948`:
    - the 21:30 window closes at 04:00;
    - a missing deadline row is a WARN, and the run goes on;
    - 541 tests; mutations 29 of 29 red.
    Still to do: the delta verifier, then the last manual dry run after S2b
    lands, then the merge Wednesday.
  - **Downloads done** (`worklog/downloads_2026-10-19.md`):
    `players_raw.csv` for 2025-26, and `fixtures.csv` for 2018-19 to 2024-25.
    - There is an incident record in that file: a shell heredoc ran the
      downloaded CSVs as commands. Checked: no effect, hashes intact.
  - **Step 10:** prereg `55f3476`; built next on `s10-wip`.
  - **Step 16 part 1: parked.** Vaastav has no `fixtures.csv` for 2016-17 or
    2017-18, and no deadlines file for any season. Question:
    - Without deadlines, the history can only take each fixture's FPL
      `event` field.
    - What is the reference for "reproduce the 2024/25 and 2025/26 events
      exactly"? If it is kickoff mapped to gameweek by deadline, the
      deadlines need a source: vaastav's `2018-19/raw.json` covers one season
      only, so another archive would need your approval.
  - **Findings for the chat:**
    - The live `game_config` gives a goalkeeper goal 10 points. The frozen
      `bottomup` model's `GOAL_VALUE` uses 6; not changed (model-change
      protocol).
    - Check 30's "any of three headers" reading is still not ruled.
- **Night of 18/19 Oct: RULING lane A night work** (verbatim, recorded once):

  > Keep working until morning without Boris, on branches only:
  > 1. W1b (automatic dry runs, as already ruled) on w1b-wip off w1-wip: prereg on master first (docs only), then code, tests, mutations, push w1b-wip. No dry run until Boris is up; W1b merges the day after W1 (one wiring merge a day).
  > 2. Step 10, the rule normaliser, on s10-wip off master: everything except the hist_pit re-measure (that waits for S4 on master). Prereg first. Offline under tools/, reading C:\GIT\FPL-data read-only. Its tests live in tests/, which the nightly now runs, so it lands only after a green dry run of its landing branch, same rule as lane B.
  > 3. If time remains: Step 16 part 1 (blank/double history 2016/17-2025/26, offline) on s16-wip, prereg first.
  > Never tonight: anything on master except preregs and SESSION_STATE_A.md; dispatch requests; touching lane-b. A download or decision that needs Boris: park it in SESSION_STATE_A.md and move to the next item. Stop after 6 items without a chat review. Morning: one report block per item, then the Monday W1 order: confirm the 03:17 run, tag pre-W1, merge, Boris's real dispatch, final verifier. Lane B lands S4+S7+S5+S6 after W1's real dispatch is green.

  Addition (Boris, same night, verbatim): "after Step 16 part 1, do part 2
  (the 2026/27 calendar mapper: cup dates to gameweeks by deadline). Parts 3-4
  only if every input already exists locally (Elo may be built from archived
  results); a missing input (e.g. the European fixture calendar) is parked with
  the list of what is needed, no downloads without Boris. Order tonight: S2b,
  W1b, Step 10, Step 16 parts 1-2."

  RULING S2b (same night) has priority over this queue: verbatim in
  `prereg/S2b.md`, on `s2b-wip` off `w1-wip`. It lands Tuesday before 21:00 UTC,
  after W1 (Monday); W1b moves to Wednesday.
- **Night work, done** (19 Oct, 01:00 UTC). Three items were built and
  verified, all on branches; master got preregs and this file only. All
  write guards were clean.
  - **S2b:** on `s2b-wip` at `de65e1b`.
    - `19b303c` is the code. `316652a` closes gh.log (test only), and
      `de65e1b` adds the report (`worklog/cc_2026-10-19_S2b.md`) and the
      verifier copy.
    - Code-level verifier on `19b303c`: **PASS**.
    - Rehearsal on a scratch copy against the live API: 73 calls, then 25.
      entry_gw points move in GW3 (7 of 7 managers), GW4 (6 of 7) and GW6
      (5 of 7); player_gw points don't move.
    - Check 22 after: 42 of 42 equal. The calibration is identical before and after.
    - Tuesday:
      - the dry run of `s2b-wip`, read back;
      - the verifier on the dry run and on the delta `19b303c..de65e1b`;
      - tag `pre-S2b`, merge before 21:00 UTC;
      - Boris's real dispatch, the first real run, which re-fetches GW1-6;
      - the after-measurement, including lane B's S4, S5, S6 and S9 numbers.
  - **S16 part 2 (calendar mapper):** on `s16-wip` at `4acdb0f`.
    - `5dcead7` is the code; `4acdb0f` adds the report and the verifier copy.
    - Verifier **PASS**; 471 tests green; mutations 9 of 9 red.
    - The mapping:
      - Carabao Cup final -> GW30;
      - FA Cup QF -> GW30 (in the international gap);
      - FA Cup SF -> GW32 or GW33 (GW33's deadline is that day);
      - FA Cup final -> GW36.
    - Lands only after a green dry run of its landing branch: a manual dry run
      of `s16-wip`, or `dry/S16` once W1b is live. Then the CHANGELOG entry and
      the merge.
  - **W1b:** on `w1b-wip` at `28092d8`.
    - `a9248d1` is the code; `28092d8` adds the report and the verifier copy.
    - Code-level verifier: **PASS**. 527 tests; mutations 25 of 25 red, and the
      verifier's own 29 red.
    - Merges Wednesday after one last manual dry run (Boris), the verifier on
      it, tag `pre-W1b`, Boris's real dispatch and the final verifier.
    - No `dry/` branch exists, and none was pushed.
- **Parked for Boris:**
  - **W1b (answered).** The four questions were answered by RULING W1b.
  - **S3 report (Boris, 19 Oct, verbatim lines):** record in
    `worklog/cc_2026-10-18_S3.md` on Monday, since master takes only preregs
    and this file tonight. The 18:45 UTC dispatch was nightly #21,
    workflow_dispatch on master `1af9644`, Success, 58 s:
    - `Is this run due:  DUE          not the backup cron`
    - `Weekly backup:    BACKUP skipped: a manual dispatch backs up only with force_backup ticked`
    - `Failure issue:    ALERT none: the run is green and no issue is open`

    The same log shows GATE OK (integrity ok, 14 tables, price_history 25882
    rows, frozen forecasts unchanged) and SECRETS OK. That outstanding item
    is closed.
  - **Low priority, whenever lane A next touches test_fpl.py:** the
    BackupStep tests left gh.log open (ResourceWarning: unclosed file,
    test_fpl.py:5419). Done on `s2b-wip` (`316652a`): 5 warnings before, 0
    after, no behaviour change. It lands with S2b.
  - **Step 10 (rule normaliser): not started. Four inputs or decisions are
    missing, and no code was written:**
    1. The 2025/26 scoring table, which the reproduction test needs ("re-scoring
       2025/26 under the 2025/26 rules reproduces official points within ±1 for
       ≥ 99%"). No official 2025/26 table is in the repository or the local
       data. Which source should it be?
       - (a) The live API's `bootstrap-static` `game_config` (2026/27), taken
         as the 2025/26 points table on the claim that points rules did not
         change. HISTORICAL_VALIDATION.md says goals, assists and appearance
         points are unchanged and names only BPS changes. The reproduction
         test then checks that claim.
       - (b) A 2025/26 table Boris supplies, for example an archived copy of
         the rules page.
    2. The cross-season key `code`, needed for position reclassifications:
       - `fpl.sqlite` `players` has no `code` column; the sync checks the field
         but does not store it.
       - `historical/2025-26` carries only the 2025/26 element id (`merged_gw.csv`)
         and names (`cleaned_players.csv`).
       Which source?
       - (a) Download vaastav `data/2025-26/players_raw.csv` (has `id` and
         `code`). A download, so it needs your approval.
       - (b) Store `code` in the sync. That is a runner change, its own item.
    3. BPS under 2026/27: two of the three changed components are not in
       `merged_gw.csv`: times tackled (the removed −1) and big-chance saves (the
       GK rework). Only CBI (1 per 2 → 1 per 3) can be recomputed, so 2026/27
       bonus cannot be re-derived. Choose one:
       - (a) a partial BPS with the CBI term, the rest reported missing;
       - (b) no BPS re-score until the data exists.
    4. "Rescale assists": which rule?
       - (a) a 2026/27 change in assist points (the 2026/27 `game_config` would
         show it);
       - (b) the wider 2025/26 assist definitions applied to older seasons,
         which is a Step 16 or older-season matter.
    Older seasons than 2025/26 are not local either (vaastav download).
  - **Step 16 parts 1, 3 and 4: missing inputs, parked** (part 2 is built on
    `s16-wip`):
    - Part 1, the history 2016/17-2025/26: archived fixtures with FPL's gameweek
      per fixture exist locally only for 2025/26 (`historical/2025-26/fixtures.csv`).
      Needed: vaastav `data/<season>/fixtures.csv` for 2016-17 to 2024-25
      (9 files), plus each season's deadlines (vaastav `gws/` or the events).
      Its unit test needs 2024/25 as well as 2025/26.
    - Part 3, the cup Monte Carlo needs three inputs:
      - "to qualify" odds history, or results to build Elo from. Neither is
        local; FA Cup Elo needs lower-league clubs too.
      - the 2026/27 European fixture calendar (UEFA dates), not local;
      - a table of free midweeks, to build from that calendar.
    - Part 4, the backtest on 2024/25 and 2025/26: needs part 3 and both
      seasons' cup draws and dates.
- **Monday 19 Oct, first task: done at 03:50 UTC** (RULING S3 dispatch result),
  read from git and the public Actions API (no token):
  - **Tonight's scheduled nightly**, run 39170094238, started 21:57:24Z (cron
    21:40): every step success, including Weekly backup and Failure issue.
    - Data commit `9da6ff1` (21:58:09Z).
    - `status.txt`: STATUS OK 27/27. Checks 9 (element key set, 109 keys
      unchanged) and 26 (heartbeat, 3.2 h) are now active and OK. 22 and 27
      SKIP as designed. 28: 459 tests; 29: four sources.
  - **Release `backup-2026-10-18`:** at `9da6ff1`, with `fpl.sqlite` 1,896,448
    bytes and `fpl.sql` 2,543,677 (the tip's sizes). Releases kept: 2 of 8.
  - **The 03:17 backup run**, run 39196048636, started 03:43:37Z on master
    `cd3087e`, green in 14 s. Only "Is this run due" ran; Install, Nightly
    run, Commit, Weekly backup and Failure issue were all skipped. That is
    the designed not-due path: the nightly had written `status.txt`. No
    commit (data still `9da6ff1`), no release. Its log line itself needs a
    token (HTTP 403 without one).
  - The cancelled dispatch 39166214887 (18 Oct 21:04:45Z) stopped at "Set up
    job", so no dry run was used by it.
- **Rehearsal of the week's landings** (scratch only, nothing pushed): master
  `cd3087e`, then `w1-wip`, `s2b-wip`, `w1b-wip` and `s16-wip`, merged in
  that order, gives no conflict (git auto-merged test_fpl.py and
  tests/test_S3.py). 560 tests are green bare, runner-like, with stand-in
  zones and hermetically.
- **Current item:** W1 (wiring: fpl_ep and the Odds API collector), on
  `w1-wip` (`ab047c3`); prereg `prereg/W1.md` (`7efc2b2`, decisions `91b10c7`,
  odds storage `249be76`; on w1-wip: master merged in `021656c`, pre-check
  decisions `23c1e1e`). Odds are raw gzip files in `odds/` on data, append-only;
  no odds table; check 24 names files over 50 MB. Suite 499, green normally and
  hermetically.
  - RULING W1 pre-check decisions applied on w1-wip `ab047c3` (18 Oct, after the pre-check):
    - the API only when `GITHUB_ACTIONS` is "true", else
      `ODDS SKIPPED (not in GitHub Actions)` and exit 0;
    - check 30 WARNs `credits unknown` when any of x-requests-used,
      -remaining or -last is missing;
    - no action on bookmakers outside uk/eu.
    Four new tests, red on `d928ebe` (14 failures), green on `ab047c3`. Suite
    495 -> 499 bare, runner-like, with stand-in zones and hermetically. Mutations
    P1, P1b, P2 and P2b are red, and W15 was re-pointed and is red. A frozen-clock regeneration is
    byte-identical between `d928ebe` and `ab047c3`.
  - RULING W1 decisions applied:
    - 4 credits a night, about 124 a month;
    - `odds_live` dispatch input, so a dry run skips the API unless it is ticked;
    - every odds problem is a WARN only;
    - check 30 WARNs below 60 credits;
    - no `ep_next` is `RECORD SKIP fpl_ep` (a WARN), and missing players are counted.
    `ODDS_API_KEY` is confirmed by Boris, re-entered 20:15 UTC on 18 Oct.
  - Tests 459 -> 495, green normally and hermetically. Mutations: 15 of 18
    (3 obsolete after the storage change) + 10 + 11, all red.
  - Second dry run `bf91cf5` (`d928ebe`, `odds_live` ticked) ruled green
    (RULING W1 dry run 2, 18 Oct): STATUS OK 28/28, odds file 10,472 bytes,
    fpl.sqlite unchanged at 1,896,448 bytes, 492 credits left.
  - Verifier pre-check: **PASS** (Fable 5.1, effort high), in
    `worklog/verify_W1_pre.md`. That file stays untracked until Monday. The write guard
    is clean: only that file changed; lane-b moved by lane B's own pushes.
    Its four observations went to the chat, and the first three were ruled in
    RULING W1 pre-check decisions:
    - a local `python fpl_odds.py` with the key set was a real run;
    - missing credits headers gave `remaining None` and an OK check 30;
    - non-uk/eu bookmaker keys appear in the answer;
    - w1-wip's own `prereg/W1.md` predated the two rulings. Master was merged
      into w1-wip in `021656c`, so it now carries all three.
  - Dry run 3 of `ab047c3` (`odds_live` unticked), moved to the night of 18 Oct by
    Boris: data-dryrun `f7c5706` on `9da6ff1`. Green:
    - 499 tests; `+ players.ep_next`; `ODDS SKIPPED (dry run)`, no `odds/`;
      five RECORD OK (fpl_ep 668);
    - STATUS WARN 27/28, the only WARN being check 30's dry-run skip;
    - the 1077 same-day GW8 rows of the four frozen sources changed `made_at` only,
      with 0 predicted values changed against master's code;
    - GATE OK, with an identical fpl.sql.
  - Verifier re-check on the delta: **PASS** (Fable 5.1, effort high), in
    `worklog/verify_W1_recheck.md`, untracked until Monday. The write guard
    (git status, git diff) is clean. One ref move, not attributed: `C:\GIT\FPL-data` was
    pulled (fast-forward e8629f0 -> 9da6ff1) at 22:37:57 UTC, 33 s after the
    guard snapshot. The verifier says it did not touch it; lane B pulls FPL-data
    by its protocol and was active then.
  - Next, Monday morning, in order:
    - confirm tonight's nightly and the 03:17 run (the first task above);
    - commit `verify_W1_pre.md`, `verify_W1_recheck.md` and this file;
    - tag `pre-W1`, then merge (at most one wiring merge a day, never in a freeze window);
    - Boris's real dispatch;
    - the final verifier, the report and CHANGELOG.
    It lands by Wed 21 Oct 20:00 UTC.
- **S3: done** (18 Oct). Merged `1af9644` (tag `pre-S3` = `3ce5a08`); real
  dispatch `e8629f0` STATUS WARN 24/25, ruled green (the WARN is check 3, a
  new FPL player); final verifier PASS (`worklog/verify_S3.md`). Report
  `worklog/cc_2026-10-18_S3.md`. Open S3 decisions are listed there.
- **S2: closed** (RULING FAST-TRACK: "S2 is closed"). On master since `9b4a462`
  and `50abf60`; final verifier PASS (`worklog/verify_S2.md`); report
  `worklog/cc_2026-10-18_S2.md`. Revert tags `pre-S2` (`1cddca9`) and
  `pre-S2-backup` (`2bee604`). Two S2 checks still fall to lane A:
  1. Tonight's scheduled nightly (18 Oct, 21:40 UTC). It confirms S1 and S2
     together and should make `backup-2026-10-18`. If it fails, revert to
     `pre-S2` first, then investigate.
  2. After GW7 locks down (Tue 20 Oct or later): the GW7 before/after
     calibration comparison, reported with the GW7 grading (S2 amendment 2,
     point 1). If it differs, revert to `pre-S2` first.
- **Open for the chat:**
  - reverting to `pre-S2` after the GW8 deadline would grade GW8's several
    snapshots together (S2 final decision 1);
  - `CLAUDE.md` items b and g still name `worklog/SESSION_STATE.md`, which is
    now an index pointing to the two lane files.
- **Queue (FAST-TRACK item 8, as amended on 18/19 Oct):**
  - W1: merge Monday.
  - S2b: lands Tuesday.
  - W1b: ruled 19 Oct, built on `w1b-wip`, merges Wednesday.
  - Step 10.
  - W2: after the GW8 deadline.
  - Step 16.
  - W3, Steps 17-18, W4.
  - **Step 10 addition** (RULING Step 10 addition, 18 Oct, verbatim; also in
    BUILD_PLAN.md Step 10): once lane B has merged tools/hist_pit.py, re-measure the earlier 2025/26 findings that used fpl_hist.canonical_from_vaastav (the horizon test H=6, the F test, backtest_2025-26 and concentration_2025-26) with the point-in-time club map. Descriptive only: report old against new side by side; no rule changes unless a pre-registered test calls for one.
  - **W2 addition** (RULING W1 dry run 2 + W2 addition, 18 Oct, verbatim; goes
    into `prereg/W2.md` before any W2 code): Add to W2 (after the GW8 deadline): record bottomup_lambda nightly as a sixth source from the night's odds file (S5 adopted it as an input). The runner never imports tools/, so the formula moves into the runner path, tested to give byte-identical numbers to lane B's tools/odds_lambda.py on the same snapshot.
- **Models (FAST-TRACK amendment 1):** lane A's main session stays on Opus
  5.5; the verifier runs on Fable for every item, falling back to Opus at
  xhigh only if the Fable weekly bar is above 80% before its reset. Each
  report names the models used.
- **Dry runs used:** 18 Oct: 6 of 6.
- **Untracked in C:\GIT\FPL on purpose:**
  - `worklog/verify_W1_pre.md` and `worklog/verify_W1_recheck.md`: committed
    on master Monday, with W1;
  - `worklog/verify_S2b_pre.md`, `verify_S16.md` and `verify_W1b_pre.md`: also
    committed on `s2b-wip`, `s16-wip` and `w1b-wip`. Remove each untracked
    copy before merging its branch (the merge brings it).
- **What needs Boris, in order:**
  1. **Monday morning:**
     - lane A confirms the 03:17 run;
     - commit the W1 verifier files and the S3 log lines;
     - tag `pre-W1`, merge W1;
     - **Boris's real dispatch of master**, then the final W1 verifier.
  2. **Dry-run clicks:**
     - a manual dry run of `s16-wip`, any day, to land S16;
     - **Tuesday:** the dry run of `s2b-wip`, then after the merge the real
       dispatch;
     - **Wednesday:** the last manual dry run of `w1b-wip`, then after the
       merge the real dispatch.
  3. **Readings to confirm:**
     - W1b (a), the cap and windows on manual dry runs too;
     - W1b (b), the 21:30 window closing at 03:17; the verifier suggests about
       04:00 to cover the backup run;
     - check 30 "any of three headers", which the verifier agreed with;
     - S2b's three report decisions.
  4. **Step 10:** the four questions above, among them the source of the
     2025/26 scoring table and the `code` key (a download).
  5. **Step 16 parts 1, 3 and 4:** approval for the downloads listed above.
  6. **Who pulled `C:\GIT\FPL-data` at 22:37:57 UTC on 18 Oct** (lane B?).
  7. **Earlier open decisions:** the S3 report list; `pre-S2` after GW8; and
     CLAUDE.md b and g, which still name SESSION_STATE.md.
- **Last pushed commit:** the commit carrying this version of the file (`git
  log -1 -- worklog/SESSION_STATE_A.md`).
- **Runner freeze window (9d):** not active. Runner-path changes are never
  pushed between 21:00 UTC and the end of that night's nightly run, nor within
  30 hours of a deadline. Next deadline GW8 2026-10-23T17:30Z; the window
  opens 2026-10-22T11:30Z. Source: `fpl.sqlite` `events.deadline_time`.
