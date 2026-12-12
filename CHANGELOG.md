# Changelog

Every entry records what was **measured**, not just what was done.

---

## 2026-09-07 — GW4 projection_log audit (no code change)

**Why:** `projection_log.csv` was written 12:30:13; `fpl_edge.py` was modified
12:36:35 and `fpl_edge_xg_fixes.patch` created 12:33:40 — both *after* the GW4
forecasts were recorded. Point-in-time rows cannot be regenerated after a
deadline, so a pre-patch row would be a permanently lost graded gameweek.

**Method:** regenerated GW4 forecasts from the frozen `fpl_export_gw3.json`
(unchanged since 11:34) into a scratch log with current code, and separately
reimplemented the pre-patch `project_xg` + `xg` record loop from the `-` side
of the patch. Compared all three sets by `player_id`.

**Measured:**

| comparison | n | value diffs |
|---|---|---|
| logged `own` vs current code | 276 vs 276 | 0 |
| logged `xg` vs current code | 259 vs 259 | 0 |
| pre-patch `xg` vs current code | 259 vs 259 | 0 |

**Control** (guards against a dead reconstruction silently "agreeing"): nailed
midfielder, season xG accruing, `starts_last4 = 4`, `mins_last4 = 360`:

| GW | pre-patch | current | delta |
|---|---|---|---|
| 4 | 4.790 | 4.790 | +0.000 |
| 10 | 3.176 | 4.790 | +1.614 |
| 20 | 2.638 | 4.790 | +2.152 |
| 38 | 2.383 | 4.790 | +2.407 |

**Conclusion:** the three xG fixes are a mathematical no-op at GW3→GW4
(season minutes == last-4 minutes through GW4; `min(4, 3)` == `gws_played` == 3;
all 20 teams have exactly one GW4 fixture, so no blank and no double). The 259
logged `xg` rows and 276 `own` rows are **valid and gradeable**. The patch is
load-bearing from GW5 onward — by GW10 the pre-patch code understates a nailed
starter by 34%.

**Verified separately:** `next_deadline(d, 4)` = `2026-09-12 12:30:00+00:00`
= 14:30 CEST, which matches `FPL_PLAN.md`. `CLAUDE_fable chat.md` states
15:30 CEST — that document is wrong by one hour.

---

## 2026-09-07 — mutation audit of the `project_xg` regression tests

**Why:** 67 green says nothing about whether a fix is *protected*. This project
has already shipped two tests that passed with the bug present.

**Method:** copied `fpl_edge.py` / `fpl_sync.py` / `test_fpl.py` / the real
export into a scratch dir (sandbox verified green, 67 tests, 0 skips — note
`test_matches_the_real_export` self-skips when no export sits alongside it),
then reintroduced each fixed bug one at a time and ran the full suite. Each
mutation asserts its target string exists before replacing, so a silent
no-op patch fails loudly.

**Measured — before:**

| mutation | tests red | caught by |
|---|---|---|
| M1 season xG over last-4 minutes | 1 | `test_xg_rate_uses_season_minutes_not_last_four` |
| M2 `p_start` denominator decays | 2 | `test_start_probability_does_not_decay_over_the_season` (+M1's) |
| M3 `or` hides a genuine zero | 1 | `test_zero_recent_starts_is_not_treated_as_missing` |
| M4 blank GW gets default FDR | 1 | `test_blank_gameweek_gets_no_forecast` |
| M5 double GW not summed | **0** | **nothing** |

**Gap found:** `test_double_gameweek_sums_both_fixtures` called `project_xg`
twice itself and asserted `one + other > one` — arithmetic on its own two
locals, true for any positive projection. The summing lives in the `xg` branch
of `record_projections`, which the test never called, so removing the sum could
not fail it.

**Fixed:** added `double_team=` to `make_export` (mirrors the existing
`blank_team=`), and rewrote the test to drive `record_projections` end-to-end
on two otherwise-identical exports — one with a single fixture, one with a
double — asserting the *logged* value for every player on that team is more
than 1.5x the single-fixture value.

**Measured — after: 5/5 mutations caught, M5 now red via
`test_double_gameweek_sums_both_fixtures`.** Suite still 67 green (the test was
replaced, not added). The file proven red under M5 in the sandbox is
byte-identical to the one now in the repo.

---

## 2026-09-07 — gate `--record` on a green test suite (`fpl_run.bat`)

**Why:** the batch aborted on the step whose output is regenerable (`EDGE FAILED`
-> `exit /b 1`; the report is just a re-render of the export) and ran straight
through the only step whose output is permanent (both `--record` calls, no
`errorlevel` check at all). A red suite means the projection code is suspect,
and the response was to write point-in-time forecasts from it. Those rows freeze
at the deadline and cannot be regenerated, so one bad set silently contaminates
the calibration table the wildcard decision rests on.

**Change:** `set TESTS_OK=0` inside the existing `if errorlevel 1` block; the
record step is wrapped in `if "%TESTS_OK%"=="1" (...) else (echo SKIPPED ...)`.
Set inside the block, read outside it, so no delayed-expansion trap. Sync and
the report still run unconditionally — their output is regenerable.

**Measured:** exercised offline in a scratch dir with stub `test_fpl.py` /
`fpl_sync.py` / `fpl_edge.py`, driving both branches:

| suite | `--record` | sync | report |
|---|---|---|---|
| green | both calls ran | ran | built |
| red | **skipped**, `SKIPPED --record` logged | ran | built |

The file applied to the repo is byte-identical to the copy that passed both.
Backup of the previous version in the session scratchpad.

**Trade accepted:** a red suite now costs that day's recording. Correct
direction — a missing forecast is a visible gap, a wrong one is permanent and
invisible — but a test failure during a deadline week must be fixed same-day.

---

## 2026-09-07 — first automated run of the record step

`\FPL_SYnc` fired 23:55:06, completed 23:55:22 (16s). `Ran 67 tests / OK`, then
`recorded 276 forecasts for GW4 as 'own'` and `259 as 'xg'`, 4d 14h before the
deadline. This was the **first time `--record` ran under the scheduler** — the
only prior automated run (06/09 23:24) predates the rewrite of `fpl_run.bat`
and did tests-less sync + report only.

**Measured — daily re-recording is a no-op between gameweeks.** Tonight's rows
are numerically identical to the 12:30 manual run: 276/276 and 259/259 matched,
**0 values moved**, despite a fresh sync writing a new export (+168 bytes of
price/transfer churn). No matches are played between a gameweek settling and the
next deadline, so every projection input is static. Forecasts should only move
when results land or when injury news shifts `status` / `chance_next_round` —
i.e. late in the week, not mid-week.

**Amendment — why the daily cadence is still required.** The entry above is
about *re-recording forecasts*, which is genuinely idempotent between
gameweeks. It is not an argument that the daily sync is redundant. The sync
exists to accumulate `price_history`, and that is the one thing in the pipeline
that **cannot be backfilled**: `bootstrap-static` serves only `now_cost`, there
is no historical price endpoint, and `cost_change_start` gives the cumulative
net move but not when it happened. A skipped day is a permanent hole. So a
missed run does cost something after all — just not a forecast.

State: 2 samples (2026-09-06, 2026-09-07), 0 gaps. The single overnight window
captured **25 price changes**, 22 down and 3 up, including Shaw £4.5 -> £4.4
(owned). The mechanism works.

**Timing is well chosen.** FPL reprices at ~01:30 UK (00:30 UTC while BST).
The 23:55 CEST run is 21:55 UTC — about 21 hours after that day's change and
before the next — so each run is exactly one clean sample per price cycle.
Note the recovery boundary: `price_history.date` is the **UTC** date, so a
catch-up run must fire before 02:00 CEST (00:00 UTC) to land on the missed
day's row. Later than that it stamps the following day and the hole is
permanent.

**Wart found: `price_changes_7d` mislabels its window.** The query takes
`b.date = (SELECT MIN(date) FROM price_history WHERE date >= date('now','-7 day'))`
— the *oldest sample within* seven days, not the sample seven days ago. With
fewer than 7 days of history, or after any gap, the column `price_7d_ago` is
not 7 days ago and nothing says so. Live right now: tonight's export carries 25
rows under `price_7d_ago` that are a **1-day** change. Not urgent — it becomes
correct once 7 unbroken days accumulate — but it will silently under-report the
window after any missed run.

---

## 2026-09-11 — the rank-correlation ruler is broken (measurement only, no code change)

**Why:** `BACKLOG.md` P1 and P5 both say to run on "the existing backtest
harness". Before relying on it for a decision that sets the wildcard basis, I
checked whether the harness can measure what they ask.

**Method:** read-only against `fpl.sqlite`, which — unlike the export — keeps
zero-minute rows. GW1-2 → GW3, players with 90+ minutes in GW1-2. Compared
`E._spearman` against a tie-corrected (average-rank) Spearman; re-ran
`E._spearman` under 300 random input orderings; replicated `gw_index()`'s exact
row order; and captured the live `sec_backtest` inputs by wrapping
`E._spearman`.

**Measured — three defects:**

1. `_spearman` breaks ties by input order. 16% of player pairs are tied on
   actual points.
2. The input order is correlated with the prediction: the export's
   `ORDER BY g.event, g.total_points DESC` ranks high-scorers-from-week-one
   lowest among tied actuals, pushing form-based rho negative.
3. Grading only ever sees players who played in the target week
   (`fpl_sync.py:415`, `fpl_edge.py:1554`). 18 of 225 (8%) got no minutes in GW3.

| quantity | as computed | tie-corrected |
|---|---|---|
| form GW1-2 → GW3, export row order | −0.112 | −0.009 (CI −0.146 .. +0.127) |
| same, reversed row order | +0.097 | −0.009 |
| `sec_backtest` on tonight's export | −0.026 | +0.059 (random orders: +0.018 .. +0.090) |
| minutes share → GW3, played only | — | +0.061 (CI −0.076 .. +0.197) |
| minutes share → GW3, benched = 0 | — | **+0.194 (CI +0.063 .. +0.325)** |
| starts per GW → GW3, benched = 0 | — | +0.142 (CI +0.011 .. +0.273) |

**Conclusions:** the headline "form is anti-predictive (−0.202)" does not
survive — form is non-predictive, not anti-predictive. `project()`'s failure
stands on MAE but "rates backwards" was an artifact. Minutes share is the
strongest single signal measured so far, and the current harness would have
reported it as noise. `sec_backtest` reporting −0.026 outside all 300 random
orderings shows the bias is systematic, not variance.

Also measured for P2: 64 of 740 consecutive-PL-match gaps this season are
under 4 days, 81 are 4–5.

Full write-up and the resulting reprioritisation: `BACKLOG.md` Part 2. Nothing
changed in code; suite still 67 green.

---

## 2026-09-11 21:15 CEST — P1 predictor definition FROZEN (BACKLOG Part 3, G2)

Frozen before GW4 kicks off (Sat 12 Sep 16:00 CEST). **Do not edit this entry.**
The git commit that adds it is the timestamp. GW3 was already inspected for two
candidate predictors and is exploratory; GW4 and GW5 are clean tests only
because the definition below was fixed before they were played.

> Minutes share over the last `min(4, gws_played)` gameweeks.
> Population: the recorded `xg` forecast set.
> Benched but team played = 0. True blank gameweek = excluded.

Use, per BACKLOG Part 3 D1: floor protection (exclude players likely to blank),
**not** ranking the players who start.

---

## 2026-09-11 — G1: the ruler fixed and every rho on record re-derived

**R1 — tie-corrected Spearman.** Tied values now share their average rank.
Test: shuffling the input rows must not change rho; known value
`rho([1,2,2,3],[1,2,3,4]) = 3/sqrt(10)`. Mutation (old ranker): both red.

**R2 — grade the whole population.** `grade_forecasts()` and
`backtest_population()` grade a benched player (team played, no row) as 0 and
leave a true blank ungraded; they join on element id when the export carries
it. Tests: benched graded as 0, blank not graded, shared web_name graded
separately, backtest keeps benched and drops blanks. Mutations: 5 of 5 red.
Recording path untouched: GW4 regenerated with the patched code, 529/529
identical to the log.

**Found while building R2 — two more grading defects, not yet fixed** (both
need `fpl_sync.py`, deferred until after the 11 Sep 23:55 run so nothing on
tonight's path changed):
- 17 web_names are shared by 2+ players; 13 of them (Palmer, Johnson, James,
  King, Martinez, ...) are in the GW4 log. `player_gw_recent` has no player id,
  so name-keyed grading summed both players' points. The grader now uses ids;
  the export must start carrying them.
- A double gameweek exports **two** rows per player, each carrying the full
  gameweek total (the fixtures join fans out). Synthetic check: 12 real points
  graded as 24. Latent until the first DGW.

**R3 — every rho on record, re-derived.** The old ruler reproduces all three
failed-attempt rows exactly (MAE 2.51/2.47/2.55, const 2.38, rho
−0.073/−0.025/−0.026), so the reconstruction is faithful.

| `project()` attempt | MAE | const | old rho | fixed rho (95% CI) |
|---|---|---|---|---|
| 1 shrink to positional median | 2.49 | 2.36 | −0.073 | +0.152 (+0.020..+0.283) |
| 2 + fixture term | 2.45 | 2.36 | −0.025 | **+0.182** (+0.050..+0.313) |
| 3 + personal priors | 2.55 | 2.36 | −0.026 | +0.151 (+0.019..+0.282) |

Still fails: MAE loses to a constant in every row, no rho reaches +0.20. But
every interval clears zero — weak, not absent. Played-only, attempt 3 is
+0.059, so most of it is spotting who gets benched (BACKLOG Part 3 D1).

Quintile pattern: mean actual points **rise** with the projection (Q1 2.93 →
Q5 3.83). "The lowest-rated outscore the highest-rated" was a per-quintile
bias misread as a cross-quintile comparison — it is overconfidence (spread too
wide: bias Q1 −1.04, Q5 +1.70), not inversion.

Form, GW1-2 per 90 → GW3, fixed ruler: points +0.061 (CI −0.070..+0.193), xG
+0.133 (+0.002..+0.265), goals +0.135 (+0.004..+0.267). The recorded
−0.202 / −0.077 / −0.092 do not reproduce under either ruler with this
population.

**Verdicts.** `_rho_verdict` ignored sample size and called +0.151 on 224
players "no signal - this is noise". It now reads the 95% interval: +0.151/224
→ "real but weak - below the +0.20 bar"; +0.30/20 → "indistinguishable from
zero". Mutation (interval ignored): red. Printed claims in `sec_wildcard` and
`sec_compare` ("no better than shuffling", "rho near zero") and the two
findings in `CLAUDE_opusChat.md` corrected, with the old claim kept visible.

Suite: 67 → 75 tests, all green.

---

## 2026-09-11 — A2 measured (not applied), A1 built

**A2 — starts floor on `--section wildcard`: counted, not applied** (per Part 3,
the floor waits for P1). Window = last 3 GWs, status `a`:

| filter | GK | DEF | MID | FWD | all |
|---|---|---|---|---|---|
| current `mins_last4 >= 45` | 21 | 104 | 122 | 26 | 273 |
| strict: started all 3 | 18 | 63 | 64 | 14 | 159 |
| loose: started 2+ of 3 | 20 | 81 | 92 | 19 | 212 |

No position thins below a squad's needs (2/5/5/3) under either. All 15 of the
current squad pass strict. **Khalaili — the best arbitrage candidate found —
fails strict** (2/3 starts, 199 min) and survives only the loose floor. That is
the concrete cost of "started every available gameweek", and it should be
weighed when P1 reports.

**A1 — rest days in `--brief`.** `days_since_last_PL_match()` gives days from a
team's previous PL kickoff to its first kickoff in the target GW; the XI block
shows it as `rest Nd` with a printed caveat that it is a calendar fact, its
effect on points is untested, and cup/European minutes are invisible to the
API. No marker for short rest — it must not read as a reason to bench someone.
GW4 XI: 5–9 days everywhere. Tests: 22-day and 3-day turnarounds computed
exactly; brief prints the caveat. Mutations (earliest instead of previous
kickoff; caveat dropped): both red.

Suite: 75 → 78, all green.

---

## 2026-09-11 — G4 version control, G5 hygiene (logged late: first recorded only in commit messages)

**G4 — `git init`.** Baseline commit `8f705cb` (67 green). Tracked: code,
tests, `fpl_run.bat`, docs, and `projection_log.csv` — the point-in-time log is
the one data file that cannot be regenerated, and its history now shows what
was forecast and when. Ignored: `fpl_export_gw*.json` and `reports/`
(regenerated every run), `__pycache__/`. **`fpl.sqlite` is ignored and has no
backup** — it is binary, rewritten nightly, and holds the only copy of
`price_history` (5 daily samples, 6–10 Sep, no gaps), which cannot be
backfilled from the API. Back it up separately. `fpl_edge_xg_fixes.patch`
removed in `03b91a9`; applied and mutation-verified 2026-09-07, content kept in
the baseline.

**G5 — hygiene.**
- `sec_eo` divided by `n_rivals` unguarded; a one-entry league crashed with
  ZeroDivisionError. Now prints "no rivals to compare against" and returns.
  Test `test_one_entry_league_does_not_crash_ownership`; mutation (guard
  disabled): red.
- `sec_backtest` built a ticker it overwrote inside its loop; `sec_wildcard`
  assigned a `quota` it never read. Both removed — dead code, no behaviour
  change (the ticker removal landed in the same commit as R2, whose effect on
  backtest output is recorded in the G1 entry).
- `CLAUDE_fable chat.md`: GW4 deadline 15:30 → **14:30 CEST** (per
  `next_deadline()`: 12:30 UTC); line/test counts updated to 1816 / 1031 / 75;
  `fpl_xg.py` marked gone (not in the folder); known-bugs section marked fixed;
  backlog section pointed at `BACKLOG.md`. Six edits, each matched exactly once.

**Not yet logged, by design:** G3, the export-grain fix and A3 are built and
verified but held until after the 11 Sep 23:55 run; their entry is written and
lands with them.

---

## 2026-09-11 22:04 CEST — P1 evaluation FROZEN (supplements the G2 entry; do not edit)

Written before GW4 kicks off. Player-level outcome, inclusive boundary and
cost reporting are Boris's changes; the predictor-timing, population and
exclusion rules are what the player-level outcome needs to be unambiguous. Any
amendment goes in a new, timestamped entry committed before **Sat 12 Sep 16:00
CEST**. After kickoff nothing here changes.

**Predictor value — one per player, fixed before GW4.** Minutes share over
GW1–3 = `mins_last4` in the GW3 export ÷ (90 × fixtures the player's team played
in GW1–3). All 20 teams played exactly 3, so the denominator is 270 for
everyone. The GW5-time value is **not** used: its window (GW1–4) contains GW4's
outcome.

**Population.** The `xg` rows for event 4 in `projection_log.csv` as they stand
at the GW4 deadline (Sat 12 Sep 14:30 CEST), one row per `player_id`. A player
is dropped if his team did not play in both GW4 and GW5 (blank or postponement)
— he did not have two chances to blank. Currently 256; final after the last
pre-deadline recording.

**Flag.** Minutes share **≤ 0.667, inclusive** — with a 270-minute
denominator, **≤ 180 minutes**. 180 is the most common total after 270 (started
two of three, or 60 minutes in all three); the inclusive boundary puts 9
players in the flagged group. Currently 84 flagged, 172 not.

**Primary outcome.** Blanked in at least one of GW4 or GW5: 0 minutes in a
gameweek his team played. One row per player.

**Pass criterion.** Blank rate (flagged) − blank rate (unflagged), 95% interval
from `_gap_ci()`. Passes only if the lower bound is above zero. Anything else
is *unproven*, not *disproven*.

**Reported alongside — not part of the pass criterion:**
1. The full 2×2 table (flagged / unflagged × blanked / not), so every rate can
   be recovered from it.
2. The cost of excluding on the flag (BACKLOG Part 3 D1). Of the flagged players:
   - the share who did **not** blank — featured in both GW4 and GW5;
   - the share who played **every available minute** — 90 in every fixture of
     GW4 and GW5.
3. Of all players who did not blank, the share who were flagged — the good
   players the screen throws away, as a fraction of all good players.
4. Secondary, labelled **optimistic**: the pooled player-gameweek version (two
   rows per player). Each player counts twice and blanking is correlated
   within a player, so its interval is too narrow.

**Known residual optimism.** Players on the same team share rotation shocks
(a manager rotating after a European week), so even one row per player is not
fully independent. Noted, not corrected.

**Power at the current group sizes (84 / 172).** Blank rates 35% vs 7% → gap
+0.28 ± 0.11, clears. 25% vs 10% → +0.15 ± 0.10, clears. 20% vs 12% → +0.08 ±
0.10, **spans zero**. The test can detect a large separation, not a modest one.

---

## 2026-09-11 22:30 CEST — P1 evaluation code FROZEN: `p1_eval.py` (amends the 22:04 entry; do not edit)

The 22:04 entry fixed the rules in prose. This fixes how they are read, in code,
before GW4 kicks off, so no edge case is decided after its effect on the answer
is visible. Run once, on the first export after GW5 has finished:
`python p1_eval.py fpl_export_gw3.json fpl_export_gw5.json`.

**Pinned readings — each one a place where a plausible choice changes the number:**

- **A missing row is never read on its own.** Whether a player's team played is
  read from finished fixtures. No row + team played = blank. Team had no
  finished fixture = player dropped, with the reason. The same missing row means
  opposite things in the two cases.
- **An undefined predictor is dropped, never read as zero.** No GW1–3 minutes,
  or absent from the GW3 export → dropped and counted. (Cannot occur for this
  population: `xg` recording already requires 45+ GW1–3 minutes. Real run: 256
  players, 0 undefined, 84 flagged, 172 not.)
- **The predictor comes from the GW3 export only.** Handing it any other export
  raises.
- **The team is the one at forecast time.** A player whose club differs between
  the two exports is dropped.
- **The post export must be GW5–GW9 and carry `player_id`.** GW4 falls out of the
  six-week window after GW9, and web_names are not unique; both are refused
  rather than guessed.
- **Interval: Newcombe's hybrid score (1998, method 10), not the normal
  approximation.** `_gap_ci` was written for mean points; on proportions it
  collapses to 0 ± 0 when a cell is empty. Newcombe reproduces the published
  example (56/70 vs 48/80 → 0.0524 .. 0.3339) and stays wide on empty cells. The
  raw 2×2 counts are always printed, with a warning when any cell is under 5.
- **Three verdicts, not two.** Lower bound above zero → **PASS**. Upper bound
  below zero → **FAIL — inverted**: the screen points the wrong way.
  Otherwise → **UNPROVEN, not disproven.**

**Power caveat, written into the verdict** — corrected from the "roughly 20
points" proposed in review. At 84 flagged / 172 unflagged, 80% power needs a gap
of **13–16 points** (unflagged blank rate 5–15%), and a **10-point gap is about a
coin flip** (50% power at 8–11 points). A failure is consistent with a real
effect of moderate size.

**Cost reported alongside, both readings:** flagged players who did not blank,
and flagged players who played every available minute. The first counts the
nailed 60-minute substitute; the second hides him.

**Verified:** 10 tests (`P1Evaluation`); 10 mutations — Wald interval, a
missing fixture read as a blank, no minutes read as zero, an exclusive boundary,
predictor read from the post export, id-less export accepted, cost counting
only full-minute players, thin-cell warning suppressed, caveat dropped, inverted
result reported as unproven — each red. Suite 78 → 88.

---

## 2026-09-12 — after the last GW4 recording: G3, export grain, A3

Held back until the 11 Sep 23:55 run had recorded GW4, so nothing on the
recording or sync path changed before it. Built and verified in a sandbox
beforehand; the files applied are byte-identical to the verified copies.

**G3 — `own` branch skips blanks and sums doubles**, matching `xg`. Tests at a
simulated GW18 (the fixture's date helper now builds real dates for any
gameweek — at GW18 it used to emit the 33rd of September). Mutation (old code
restored): both tests red. Single-fixture output unchanged: GW4 regenerated
with the patched code, 527/527 rows identical to what the 23:55 run recorded,
so the frozen GW4 forecasts are untouched.

The run that this waited for: 11 Sep 23:55:11–23:55:21, gate open (88 tests),
**272 `own` and 255 `xg` forecasts, 14h34m before the deadline** — the last
automated recording before it, since Saturday's 23:55 run falls after the 14:30
deadline and the guard will refuse. Frozen P1 population: 255 players, 84
flagged, 171 unflagged, 0 undefined.

**Export grain — one `player_gw_recent` row per player per gameweek, carrying
`player_id`.** `player_gw` holds a gameweek *total*; the fixtures join fanned a
double out into two copies of it (12 points graded as 24), and names are not
unique (17 shared). Now `GROUP BY g.player_id, g.event`, plus `n_fixtures`;
per-match columns are NULL when there is more than one match, because a
gameweek total cannot be attributed to one of two fixtures. Test: synthetic
double → one row, 12 points, `fdr` NULL. Mutation (GROUP BY removed): red.
Checked against a copy of the real `fpl.sqlite`: 929 rows before and after,
identical apart from the two new columns, no other export section changed.
Grading switches to ids automatically; on GW3 the backtest population goes
224 → 225 (one same-name pair had been merged).

**A3 — log naming.** `fpl_run.bat` stamps by the **UTC** date — the date
`price_history` uses — so a catch-up after local midnight is filed under the
day whose price sample it wrote; and the header appends instead of truncating.
Verified: two runs on one date leave two headers in one log; the stamp
expression yields UTC (hour 19 at 21:xx CEST); a simulated 01:56 CEST run on
11 Sep stamps 2026-09-10. The 01:56 catch-up log was copied to
`reports/run_2026-09-10.log` before the 23:55 run overwrote it under the old
scheme.

---

## 2026-09-14 — HISTORICAL_VALIDATION Step 1: dataset verified (no model code written)

Source: `github.com/vaastav/Fantasy-Premier-League`, season 2025/26. Downloaded
to `historical/2025-26/` — kept out of `fpl.sqlite` and out of git (regenerable,
~6.5 MB): `merged_gw.csv` (5.4 MB), `fixtures.csv`, `teams.csv`,
`cleaned_players.csv`. 29,757 rows, GW1–38, 841 players.

**Required fields — all present and populated** (share of player-gameweeks with
minutes that are non-zero, by position):

| field | GK | DEF | MID | FWD |
|---|---|---|---|---|
| `expected_goals` | 0% | 35% | 56% | 68% |
| `expected_assists` | 11% | 69% | 80% | 58% |
| `defensive_contribution` | 0% | 93% | 92% | 82% |
| `starts` | 99% | 81% | 67% | 58% |

Zero blanks or unparsable values in any of them. The position pattern is what it
should be: no xG for keepers, no DEFCON for keepers. The file also carries
`tackles`, `recoveries` and `clearances_blocks_interceptions` — the DEFCON
components — which would allow recomputing it under 2026/27 rules later.

Opponent and venue are per player-gameweek (`opponent_team`, `was_home`).
Fixture difficulty is not in `merged_gw.csv` but joins from `fixtures.csv`
(`team_h_difficulty` / `team_a_difficulty`, 380 fixtures): **0 of 11,498
player-gameweeks fail to resolve their fixture id.**

**Reconciliation against an independent source.** Per-gameweek CSV totals summed
per player and compared with the FPL API's own 2025/26 season totals, held in
`player_history` in `fpl.sqlite` — data that never passed through this repo.
432 of 841 CSV players appear there (the rest have left the game; that limits the
cross-check sample, not the study, which uses CSV ids throughout).

- five highest-minute players (Petrović, Virgil, Leno, Pickford, Verbruggen):
  exact on minutes, points, goals, assists, starts
- five highest-scoring attackers (Haaland 239, B.Fernandes 235, Semenyo 202,
  Gibbs-White 188, Rice 184): exact on all five fields
- whole overlap: **431 of 432 exact**

**One defect found, quantified, and fixed by rule — not by substitution.**
`merged_gw.csv` contains **10 surplus rows**: byte-identical duplicates of the
same (element, fixture), affecting **2 players** across GW1–9 (nine of them
Junior Kroupi, element 100). They inflated his totals to 1826 min / 140 pts
against the API's 1663 / 113. De-duplicating on (element, fixture) removes
exactly those 10 rows and takes reconciliation to **432 of 432 (100%)**.

The de-duplication rule keeps genuine double gameweeks: same round with a
*different* fixture id is a real second match. The file contains **409 genuine
multi-fixture player-gameweeks** against those 10 duplicates, so the adapter
must distinguish them — the same distinction the live export needed when the
fixtures join fanned one gameweek total into two rows.

**Verdict: the dataset supports the study.** Both halves are possible — the
attacking half transfers to 2026/27 rules, the DEF half is measurable here but
validated against superseded BPS rules, exactly as the plan states.

---

## 2026-09-14 — canonical slice, both adapters, and `measure_reliability()`

One implementation, two callers. `fpl_hist.py` adapts the vaastav CSVs into the
same canonical slice `fpl_edge.py` builds from the live export, then calls the
same measurement functions — so a historical result is a statement about our
code, not about a copy of it. (BUILD_SPEC names these as functions to refactor;
they did not exist, so they were built against the neutral format from the
start rather than retrofitted.)

**Contract.** `CANONICAL_FIELDS` / `CANONICAL_ROW_FIELDS` / player / fixture /
team-match field sets, asserted by `check_canonical()` on every adapter output.
Field sets are compared, not duck-typed: if one adapter emitted
`expected_goals` where the other emits `xg`, the model would read zeros from
that source and report a finding instead of failing.

**Historical adapter owns two source properties**, because they are not
properties of the model: de-duplication on (element, fixture), and collapsing
per-match rows into one row per player-gameweek with `n_fixtures`. The de-dup
is **loud** — it names the count and the players — because a silent de-dup that
began dropping real rows after an upstream change would be invisible. On the
real season it reports: *removed 10 repeated row(s) from 2 player(s) - Junior
Kroupi (element 100) x9, Ben Gannon-Doak (element 391) x1*, and keeps all 409
genuine multi-fixture gameweeks.

**`measure_reliability()`** — odd vs even gameweeks (not first/second, which
would measure trend), per-90 rates, tie-corrected Spearman, Spearman–Brown to
full-sample reliability, interval on every figure. A metric with no variance in
a half is reported **undefined**, never as a correlation of zero.

**Measured — 2025/26, full season** (`python fpl_hist.py historical/2025-26`,
0.75s over 29,338 player-gameweeks):

| metric | n | r_half | r_full | weight |
|---|---|---|---|---|
| minutes | 841 | 0.978 | 0.989 | 99% |
| xgi | 454 | 0.795 | 0.886 | 89% |
| defcon | 454 | 0.787 | 0.881 | 88% |
| xg | 454 | 0.737 | 0.848 | 85% |
| xa | 454 | 0.679 | 0.809 | 81% |
| bps | 454 | 0.319 | 0.484 | 48% |
| **pts** | 454 | **0.312** | 0.475 | 48% |

Same ordering as BUILD_SPEC §1.2's GW1–4 figures, every value far higher with
38 gameweeks instead of 4 — as expected, and the reason the reliability-by-
window curve (Step 2) is worth having. Points remains the least reliable input
in the game.

**Regression against BUILD_SPEC §1.2**, live GW1–4 export: defcon 0.564 vs
0.569, xgi 0.503 vs 0.479, xa 0.444 vs 0.435, xg 0.479 vs 0.433, bps 0.198 vs
0.227, pts 0.165 vs 0.153 (n 250 vs 242). Within the noise of a re-synced
export and a GW4 that is still partly unplayed.

**One definition is not cosmetic and needs freezing before Friday.** For
`minutes`, "the whole population" is ambiguous, and the two readings differ:

| population | n | r_half | r_full | weight |
|---|---|---|---|---|
| appeared at least once (default) | 405 | 0.777 | 0.874 | 87% |
| every player in the game | 658 | 0.873 | 0.932 | 93% |
| BUILD_SPEC §1.2 quoted | 399 | 0.784 | 0.879 | 88% |

The quoted baseline is reproduced by "appeared at least once", so that is the
default; `population="all"` is available and explicit. Including the ~253
players who never feature adds a block of identical zeros that agrees perfectly
with itself. Either way, a player who featured in one half and not the other is
counted as zero in the half he missed — that part is not in question.

**Noted, not done — recomputing DEFCON under 2026/27 rules.** `merged_gw.csv`
carries `tackles`, `recoveries` and `clearances_blocks_interceptions`
separately, so DEFCON could be rebuilt under current rules instead of taken
from the 2025/26 column. Worth doing *if* the historical run shows DEF failing:
as it stands we could not tell whether that was the rule change or the model,
and recomputing would separate them — and might partly rescue the defensive
half that HISTORICAL_VALIDATION writes off as untransferable.

**Also noted:** the interval `± 1.96 / sqrt(n-1)` is unbounded, so a very high
correlation prints an upper bound above 1 (minutes, full season: 0.910 .. 1.045).
The formula is as specified; the artifact is cosmetic.

**Verified:** 12 new tests; 11 mutations — de-dup on the wrong key, silent
de-dup, an adapter renaming a field, a double gameweek collapsed, the contract
not checking rows, an export without ids accepted, a first/second-half split,
minutes measured per 90, no constant guard, the population silently widened, no
Spearman–Brown step — each red. Suite 91 → 103. The GW5 forecast log is
untouched: regenerated 541/541 identical.

---

## 2026-09-14 — the `minutes` baseline (BUILD_SPEC step 4): P(start) alone, the bar

`--record --source minutes` logs P(start) and nothing else, alongside `own` and
`xg`. `fpl_run.bat` records all three, so GW5 will carry the baseline the model
has to beat.

**P(start) extracted, not duplicated.** `start_probability(p, gws_played)` now
holds the rule that was inline in `project_xg`: `starts_last4` over a window
capped at 4, `is None` rather than `or`, scaled by `chance_next_round`. Both the
model and the baseline call it, so the bar cannot drift from the model's own
notion of starting. The mutation that uncaps the denominator turns the existing
`project_xg` tests red, which is the evidence that it is genuinely shared rather
than copied.

Blank gameweek → no row, double gameweek → counted twice, exactly like the other
sources, so the four columns stay comparable.

**Behaviour on the recording path is unchanged**, which is the thing that
mattered here: `own` and `xg` regenerated from the GW4 export with the extracted
function give **541 of 541 rows identical** to what the 13 Sep run logged.

**The baseline on real GW5 data:** 259 players, values 0.25 to 1.0 (a
four-gameweek window gives quarters), 126 of them nailed at 1.0. That flat top
is exactly why it is a hard bar to beat on rank correlation and why BUILD_SPEC
§3.2's second verdict — 60+ minute players only — is reported separately.

**Verified:** 6 new tests; 6 mutations — a baseline carrying more than P(start),
ignoring a blank, ignoring a double, an uncapped denominator, `or` instead of
`is None`, and injury doubt dropped — each red. Suite 103 → 108, and the gate
passes under the batch environment.

---

## 2026-09-14 — Step 2: reliability as a function of training window (2025/26)

`python fpl_hist.py historical/2025-26 --windows 4,8,12,20,38`. Odd vs even
gameweeks within each window, tie-corrected Spearman, `population="appeared"`
for minutes. r_half, with n in brackets:

| metric | GW4 | GW8 | GW12 | GW20 | GW38 |
|---|---|---|---|---|---|
| minutes | 0.760 (402) | 0.895 (436) | 0.938 (452) | 0.961 (485) | 0.970 (537) |
| xgi | 0.536 (250) | 0.621 (335) | 0.662 (365) | 0.722 (409) | 0.795 (454) |
| defcon | 0.511 (250) | 0.582 (335) | 0.622 (365) | 0.739 (409) | 0.787 (454) |
| xg | 0.393 | 0.539 | 0.627 | 0.703 | 0.737 |
| xa | 0.451 | 0.533 | 0.560 | 0.616 | 0.679 |
| bps | 0.033 | 0.081 | 0.203 | 0.269 | 0.319 |
| pts | 0.041 | 0.120 | 0.184 | 0.238 | 0.312 |

**What it says.** `minutes` is usable from the first window (0.76 at GW4) and
near its ceiling by GW8 (0.895). The attacking inputs and DEFCON sit at 0.51–0.54
on four gameweeks — this season's GW1–4 figures of 0.50–0.56 are right on that
curve — and reach ~0.62 by GW8 and ~0.66–0.72 by GW12–20. **Points and BPS are
indistinguishable from zero on four gameweeks** (GW4 intervals −0.08..0.17 and
−0.09..0.16); points does not clear zero until GW8 and never passes 0.32. This
is the reliability side only; when the *model* becomes usable is Step 3's
question, since a reliable input still has to beat `minutes` on outcomes.

**Correction to the entry above ("canonical slice…"):** its full-season table
gives minutes 0.978 on n=841. That was computed before `population` became a
parameter, i.e. over every player in the game. Under the default that
reproduces the BUILD_SPEC baseline — appeared at least once — the full-season
figure is **0.970 on n=537**. The other six rows are unaffected (they are per-90
and already gated on minutes in both halves). Both readings are now recorded;
neither changes the ordering or any conclusion.

---

## 2026-09-14 — `project_reliability()` built (BUILD_SPEC §2); `bottomup` FROZEN for GW5

**Frozen definition — do not edit; amendments go in a new timestamped entry
committed before Fri 18 Sep 19:30 CEST.** `bottomup` is `project_reliability()`
as committed in this change, on the canonical slice built from the live export:

- `xP = 2·P(start) + xGI·0.62·GOAL_VALUE[pos]·P(start) + xGI·0.38·3·P(start)
  + P(cs)·CS_VALUE[pos]·P(start) + 2·P(DEFCON≥thr)·P(start)`
- P(start): `start_probability()` — the same function `project_xg` and the
  `minutes` baseline use.
- xGI and DEFCON per-90 rates from the canonical rows, **shrunk toward the
  positional median (180+ min) by the measured `r_full`** from
  `measure_reliability()` on the same slice — computed at recording time, never
  hardcoded. The GW1–4 export gives weights xgi 0.67, defcon 0.72.
- Clean sheet: Poisson, `λ = team GC/match × (opponent xG/match ÷ league mean)`,
  `P = e^−λ`, from measured team rates only. DEFCON: logistic on the threshold
  (10 DEF, 12 MID; none for GK/FWD), scale 2.
- No fixture → no row. Double → summed. Population: status `a`, 45+ minutes in
  the last four, as for every other source.
- Known limitation, stated up front: the live export carries the last six
  gameweeks of rows, so live weights and rates come from that window. Harmless
  through GW6; the export window should widen before GW7.

Verified: 16 tests; 14 behavioural mutations each red (blank forecast, double
not summed, flat goal value, clean sheet ignoring the opponent, no shrinkage,
DEFCON threshold ignored, DEFCON for GK/FWD, points leaking into xGI, ablation
stage 0 carrying xGI, backtest training on the target week, benched players
dropped, source logging `project_xg`, interval uncapped) plus one two-site
mutation (position guard *and* `CS_VALUE` removed together → forwards get a
clean sheet → red; each site alone is a no-op by defence in depth). Recording
path unchanged: `own`/`xg` regenerated 541/541 identical. Live GW5 forecast:
259 players, xP 0.63–7.60, mean 3.00. Suite 108 → 122. **Green on 14 Sep, four
days before Thursday's run; `fpl_run.bat` records all four sources from tonight.**

## 2026-09-14 — HISTORICAL_VALIDATION Steps 3–5 on 2025/26

`python fpl_hist.py historical/2025-26 --backtest`, 3 seconds. Rolling origin
GW5–38, train on everything before; 11,039 player-gameweeks graded, benched as
0. Same functions as the live pipeline (`backtest_week` → `reliability_inputs`
→ `project_reliability`). Full tables in `reports/backtest_2025-26.txt`.

**Verdict 1 — whole population, "who blanks and who scores" — bottomup NEVER
separably beats minutes, at any window, for any position.** Rho with interval,
20–37 GWs of training:

| position | n | minutes | bottomup | points | xgi |
|---|---|---|---|---|---|
| ALL | 5755 | +0.318 (0.293..0.344) | +0.318 (0.293..0.344) | +0.087 | +0.080 |
| GK | 425 | +0.416 | +0.393 | +0.164 | +0.155 |
| DEF | 2137 | +0.312 | +0.334 | +0.094 | +0.086 |
| MID | 2530 | +0.319 | +0.334 | +0.071 | +0.085 |
| FWD | 663 | +0.346 | +0.347 | −0.012 | −0.004 |

The pattern holds at 4–7, 8–11 and 12–19 GWs. **There is no crossover** in the
sense the plan asked for: bottomup's lower bound never clears minutes' point
estimate. DEF and MID sit ~0.02 above, GK ~0.02 below, FWD level — all inside
the intervals. On this question the model adds nothing over "will he play?",
exactly as BUILD_SPEC §3.1 found on one gameweek.

**Verdict 2 — players who featured (60+ min), "how well do the starters do" —
bottomup beats minutes, modestly, and the effect is real.** 20–37 GWs:

| position | n | minutes | bottomup | xgi |
|---|---|---|---|---|
| ALL | 3410 | +0.049 (0.016..0.083) | **+0.106 (0.073..0.140)** | +0.111 |
| GK | 326 | +0.046 | +0.099 | +0.036 |
| DEF | 1311 | +0.074 (0.020..0.128) | **+0.154 (0.100..0.209)** | +0.029 |
| MID | 1414 | +0.051 | +0.095 | +0.097 |
| FWD | 359 | +0.074 | +0.110 | +0.119 |

Here `minutes` is near zero by construction (everyone featured) and the model
carries real signal: DEF +0.154 with an interval clear of zero from **8–11 GWs
onward** (+0.174 there), ALL +0.106 clear of minutes' point from 8–11 on. But
rho ≈ 0.10–0.15 is far below +0.20. For MID and FWD, bare `xgi` does as well as
the whole model.

**MAE, 20–37 GWs** (constant predictor in brackets): ALL bottomup 2.16 =
minutes 2.16 (2.25); GK 2.01 < 2.16; MID 2.03 < 2.13; FWD 2.16 < 2.40; **DEF
2.34 ≈ constant 2.35, worse than minutes 2.12.** The DEF rank is fine and its
level is wrong: the projections are too spread — most likely the clean-sheet
term (up to 4 × P(cs)) over-contributing. Under 2025/26 rules, so this is the
model's calibration, not the rule change.

**Ablation** — `p_start` alone reproduces the `minutes` column exactly at every
window and position (an internal consistency check that passed). Whole
population: no term moves rho beyond ±0.02 — decoration for that question.
Featured players, 20–37 GWs: the **clean-sheet term** lifts DEF +0.079 →
+0.136 and GK +0.027 → +0.099 and moves FWD by exactly 0.000; the **xGI term**
lifts FWD +0.074 → +0.110 and MID +0.051 → +0.081 and *hurts* GK (+0.046 →
+0.027, keeper xGI is noise); **DEFCON** adds DEF +0.136 → +0.154 and MID
+0.087 → +0.095. Every term behaves as the theory says it should, and every one
earns its place on the starters question only.

**Two seasons agree.** 2025/26 GW4–7 whole-population: minutes +0.332,
bottomup +0.335. This season GW1-3 → GW4 (BUILD_SPEC §3.1): minutes +0.359,
prototype +0.338. The harness reproduces this season's headline on last
season's data.

**Reading, per §6:** on the blank question, "never beats minutes at any
window" — use `minutes` for exclusion and stop expecting a model to do better.
On the starters question, "mixed by position": a real but small edge, largest
for DEF via the clean-sheet term, matched by bare xGI for MID/FWD. That is what
BUILD_SPEC §3.2 anticipated when it asked for the two verdicts separately, and
they diverge. Whether +0.10–0.15 among starters is worth acting on — for
captaincy and transfers, where the blank question is already settled — is a
decision, and it is recorded here before GW5 is graded.

**Interval cap.** `reliability_table` now prints intervals clipped to ±1.0; the
normal approximation is unbounded, a correlation is not.

**Harness validated on a second season — six of seven, not seven.** This
season's GW1–4 r_half against 2025/26's GW4 intervals: minutes 0.777 in
0.663..0.858 ✓, xgi 0.503 in 0.412..0.660 ✓, defcon 0.564 in 0.387..0.635 ✓,
xg 0.479 in 0.269..0.517 ✓, xa 0.444 in 0.327..0.575 ✓, pts 0.165 in
−0.083..0.165 ✓ (on the boundary). **bps 0.198 is outside −0.091..0.157.** Six
inside is what independent seasons should give at 95%; the BPS miss is the one
to watch, given the 2026/27 BPS rule changes are exactly the thing
HISTORICAL_VALIDATION says will not transfer.

---

## 2026-09-14 — the ceiling on the starters question, measured (before GW5 is graded)

The "+0.20 may be the wrong bar for the starters question" idea can be a
number. How well does one week's points predict the next week's, among players
who featured (60+ min) in both? That is the test-retest reliability of the
outcome itself, and no predictor can correlate with an outcome better than the
square root of its reliability.

- **Direct:** adjacent-week Spearman of points among starters, 2025/26, pooled
  over 37 week-pairs, n=5,839: **+0.023** (95% CI ±0.026 — spans zero).
  Weekly values −0.19 .. +0.26, median +0.02. **Ceiling ≈ √0.023 = 0.15.**
- **Independent cross-check:** the recorded full-season `r_half(pts)` = 0.312 is
  the reliability of a ~19-gameweek aggregate; Spearman–Brown reversed to one
  gameweek gives **0.023 — ceiling 0.153.** Two methods, same answer.
- For contrast, whole population (blanks as 0): adjacent-week rho +0.206,
  ceiling ≈ 0.45. `minutes` reaches +0.33 of that.

**Reading.** Among starters, bottomup at +0.106 (ALL) and +0.154 (DEF) is at
the ceiling, not short of it. +0.20 was unattainable for single-week points
from stable player quality, and was set with the whole-population test in
mind, where P(start) supplies most of the correlation for free. Caveat: the
adjacent-week ceiling bounds predictors of *stable* quality; week-specific
information (fixture, team news) could in principle exceed it. bottomup is
fixture-aware and still lands at the ceiling, and the ablation shows the
fixture-dependent term adds ~0.02–0.06 — so whatever headroom exists above
0.15 is small and lives in information the export does not carry.

This is recorded as a measured bound, not as a revision of the bar after
seeing the result. Whether it becomes the bar is a decision for after GW5.

**Verified today, for the record:** the hindsight-optimisation figures quoted
in the strategy chat (2019/20: ghost ship 2,446, lineup-only 3,236, free
transfers 3,945, unlimited 4,984 with 145 hits; ghost ship rank 386; De Bruyne
captained every week 502; Bull 2,557) all match the source,
alpscode.com/blog/hindsight-optimization.

---

## 2026-09-14 16:10 CEST — wildcard decision rule FROZEN (as amended), before GW5 is graded

Approved by Boris with one amendment (the last clause). Do not edit; changes go
in a new timestamped entry.

**Three layers, in order. A later layer never overrides an earlier one.**

1. **Exclude on P(start).** The frozen threshold: minutes share ≤ 0.667 over the
   last `min(4, gws_played)` gameweeks is out. Fully validated — 0.76–0.86
   reliability at four gameweeks, and no model beats it on the blank question at
   any window. The hard filter; nobody below it is considered.
2. **Shortlist by role.** Set-piece order (`pens_order`, `corners_order`,
   `fk_order`), position arbitrage, DEFCON hit rate. Rules-level edges that need
   no model. Where Groß and De Cuyper come from.
3. **Order within position** — `bottomup` for DEF (the clean-sheet term is what
   carries it, +0.154 among starters), **bare xGI for MID and FWD** (the
   ablation shows the rest of the model adds nothing there). A +0.10–0.15 edge,
   at the measured ceiling of ~0.15, is a tiebreaker between players who pass
   layers 1 and 2. It is not a reason to override a role-based one.

**Amendment — cross-position budget by quota, not by global value-per-million,
until DEF calibration is fixed.** `_build_squad` today ranks by `proj / price`
and hill-climbs on `proj` across the whole squad, trading a defender against a
midfielder for the same money. DEF projections are correctly ordered but
over-spread (MAE 2.34 vs `minutes` 2.12, ≈ the constant predictor), so a
global comparison would over-buy defenders. Until P(clean sheet) is shrunk
toward the league base rate — not before GW5, and not tuned on 2025/26 —
allocate the 2-5-5-3 quota per position and fill each position from its own
ordered shortlist.

**GW6 work, in this order. None of it before Friday 18 Sep 19:30 CEST.**

1. Rewire `sec_wildcard` to the three layers as above.
2. Horizon projection over GW7–12: `project_reliability()` already takes a
   fixture list, so the six-week sum with per-opponent clean sheets is a call
   with the right list — no model change.
3. Bench Boost screen for GW8: nailed starters with high floors, P(start)-driven.
4. Widen the export's per-gameweek window past six gameweeks (one SQL line in
   `fpl_sync.py`) so live weights and rates use the whole season by GW7+.
5. Effective ownership with captaincy in the mini-league layer — the part that
   decides a seven-man league and the part no public tool does.

GW5 freezes tonight with four sources (`own`, `xg`, `minutes`, `bottomup`). The
two live rows after GW5 settles are the check on whether the 2025/26 result
transfers under this season's rules; given BPS did not, that is not a formality.

---

## 2026-09-14 18:20 CEST — schedule decisions to 23 Oct, and the horizon test PRE-REGISTERED

Accepted by Boris; docs only, the GW5 freeze holds.

- **MILP / PuLP removed** from the international-break work. Optimal XI and
  captain from a fixed 15 is already solved exactly by `_best_xi` (every legal
  formation enumerated; additive objective). For squad selection, an MILP
  objective maximises projected points *across* positions — the comparison the
  16:10 amendment forbids until DEF calibration is fixed — and it breaks the
  standard-library rule. If an exact 15-picker is ever wanted, calibration
  comes first and the rule change is recorded deliberately.
- **GW5 grading and the P1 evaluation run Tuesday 22 Sep**, after Monday's
  23:55 sync, not Monday morning: last kickoff is Sun 20 Sep 17:30 and this
  API's `finished` flag lags. `p1_eval`'s dropped count is the tell if it has
  not flipped.
- **Log checks Tue 15 Sep morning** (first four-source run) **and Fri 18 Sep
  morning** (Thursday's 23:55 is the last automated recording before the
  19:30 deadline; Friday morning is the last chance to record by hand).
- **`fpl.sqlite` backup** — one copy line in `fpl_run.bat` on Mon 21 Sep.
- **DEF calibration has no date by design.** The wildcard is built on the quota
  rule. Revisit around GW10 on 2026/27 data; not tuned on 2025/26.

**Horizon test — definition frozen before it is run** (scheduled Tue 22–Fri
25 Sep; fallback hard deadline Thu 8 Oct, after which the GW6 draft uses
single-week projections and the test is logged pending).

For H in {1, 2, 4, 6, 8, 12}, on 2025/26 with the rolling-origin harness:
train on GW1..t−1; predict the **sum of points over GW t..t+H−1** with the
**sum of per-fixture `bottomup` projections** over the same gameweeks, fixture
pairings taken as known in advance and results not; `minutes-H` = P(start)
times the number of fixtures in the horizon. Whole population with blanks as
0, per position, tie-corrected Spearman with intervals, pooled by training
window as in Steps 3–5. A player is in the population if he passes the usual
gate at t and his team has at least one fixture in the horizon. No fitted
parameters, so a retrospective run is legitimate given this definition was
fixed first. The question it answers: whether the wildcard should be drafted on
a multi-week sum or on single-week projections — and whether that changes the
answer to "bottomup vs minutes".

---

## 2026-09-16 — GW4 graded on the SETTLED export: the first live calibration row

Graded from `fpl_export_gw4.json` as written by the 15 Sep 23:55 CEST sync
(21:55 UTC), after GW4 lockdown — the DB shows the event `finished = 1` and
10/10 fixtures finished. Against the frozen GW4 rows of `projection_log.csv`
(272 `own`, 255 `xg`, recorded 11 Sep 23:55). Benched-but-team-played graded
as 0; no GW4 blanks. Starters = 60+ minutes in GW4. Reproducible with the
repo's own `grade_forecasts` / `_spearman`.

| source | n | whole rho (95%) | starters rho (n) | MAE vs const | bias |
|---|---|---|---|---|---|
| own | 272 | **+0.342** (+0.223..+0.461) | +0.219 (187) | 2.40 vs 2.54 **PASS** | +0.07 |
| xg | 255 | +0.254 (+0.131..+0.377) | +0.108 (185) | 2.74 vs 2.62 **FAIL** | +0.57 |
| minutes* | 272 | +0.282 (+0.163..+0.401) | +0.016 (187) | 2.51 vs 2.54 PASS | −2.20 |

\* retrospective — P(start) from the GW3 export, as `--source minutes` would
have written it. Not in the point-in-time log (the source did not exist on 11
Sep); its bias is meaningless because it is a probability, not points.

**Reading.** One week; the 2025/26 backtest shows single-week rho swinging
±0.1 around its mean, so nothing here is a verdict. `own` passes the constant
bar this week and out-ranks `xg` on both questions; `xg` fails, over-forecasting
by half a point per player. The retrospective `minutes` reproduces last
season's pattern exactly — +0.28 on the whole population, nothing among
starters — and `own` sits above it this week, inside the interval.

**Figures supplied from the strategy chat differ and are not recorded.** They
gave own +0.341 / +0.206, MAE 2.39 vs 2.53, bias +0.03; xg +0.265 / +0.099,
2.72 vs 2.62, +0.52; minutes +0.295 — same n, same verdicts, every value off at
the second decimal. That computation ran outside this repo on an uploaded file
and cannot be reproduced here; a different snapshot of GW4 actuals or a
different starters/blank rule would do it. The claim that the provisional
(14 Sep) and settled grades were identical to three decimals **cannot be
checked**: the 14 Sep export was overwritten by the nightly sync. Exports are
regenerated in place and gitignored — from Mon 21 Sep, keep a dated copy of
each night's export alongside the `fpl.sqlite` backup (≈1.3 MB/day).

**Rule, as stated and now applied:** provisional grades are never recorded.
This entry exists because lockdown had passed.

## 2026-09-16 — the `finished` flag: measured bracket, stated rule, grading rule

**Stated (Boris):** a 2026/27 rule change — `finished` flips at gameweek
lockdown, 09:00 UK the day after the last kickoff.

**Measured on GW4:** last final whistle ≈ Mon 14 Sep 21:00 UTC. `finished = 0`
on all 10 fixtures and the event at the Mon 21:55 UTC sync. `finished = 1`,
`data_checked = 1`, 10/10 fixtures at a direct API read Tue 15 Sep 18:40 UTC.
So the flip is bracketed **Mon 21:55 – Tue 18:40 UTC** — consistent with 09:00
UK, not pinned to it. Pin it on GW5 with two API reads on Mon 21 Sep, before
and after 09:00 UK.

**Grading rule:** grade after the sync that follows lockdown, never before.
GW5: last kickoff Sun 20 Sep 17:30 CEST → lockdown Mon 21 Sep 09:00 UK →
Monday's 23:55 sync carries it → **grade Tuesday 22 Sep.**

**Guard — scheduled Mon 21 Sep, with the post-freeze grading changes.** The
export gains an `events` section (id, finished, data_checked); `sec_calibration`
and `p1_eval` refuse to grade an event that is not `data_checked` and say why.
`data_checked` rather than `finished`: it is the API's "points and bonus are
final" flag. Not before Friday: `fpl_edge.py` is imported by the recording path,
and a broken edit trips the test gate and skips Thursday's last pre-deadline
recording. Turning the timing rule into code has to wait for the freeze to
lift; it must be in place before Tuesday's grading, and Monday is in time.

---

## 2026-09-16 — Monday 21 Sep work, pre-specified (nothing touches `fpl_edge.py` or `fpl_run.bat` before Fri 18 Sep 19:30)

Order: 1–4 (grading correctness), then 5, 6. All before the Tuesday 22 Sep grading.

1. **Calibration guard.** `fpl_sync.py`: migrate `events` to carry
   `data_checked` (from bootstrap `events[].data_checked`), and export an
   `events` section — `id`, `finished`, `data_checked` per gameweek.
   `sec_calibration` and `p1_eval` refuse to grade any gameweek whose events
   row lacks `data_checked = 1`, and print why. Keyed on `data_checked`, not
   `finished`: the first means points and bonus are final, the second only
   that the match ended. Tests: a gameweek with `data_checked = 0` is refused
   with the reason printed; mutation (guard keyed on `finished`) red.
2. **Print the definitions.** Calibration output states on the page: starters
   threshold (60+ minutes); blank rule (logged player whose team played and has
   no row = 0; team did not play = excluded); population count per source.
   Two computations disagreed on GW4 and neither had its rules written down.
3. **Dated exports.** The nightly run keeps each export as
   `archive/fpl_export_gwN_YYYY-MM-DD.json` (UTC date, same `%STAMP%` as the
   log) instead of only overwriting in place. Point-in-time inputs, same reason
   as point-in-time forecasts. `archive/` gitignored. The working-folder
   `fpl_export_gwN.json` stays as is, so `newest_export()` / `previous_export()`
   are unaffected — they glob the working folder only.
4. **Backup.** `copy fpl.sqlite archive\fpl_YYYY-MM-DD.sqlite` each night, after
   the sync. Price history cannot be regenerated; three unattended weeks follow.
5. **Drive sync.** After the report step, copy the current export,
   `projection_log.csv` and the night's run log to `<Drive>\FPL\`. Log the copy
   result; a failed copy is not fatal but must be visible. Never sync
   `fpl.sqlite`. Copying keeps the working files out of the sync client's
   reach — `record_projections` rewrites `projection_log.csv` whole, and a
   client touching the working file mid-write is the risk being avoided.
   **Blocker found 16 Sep: Google Drive for desktop is not installed on this
   machine** — no `%LOCALAPPDATA%\Google\DriveFS`, no `Google Drive` / `My
   Drive` folder on any letter, no `GoogleDriveFS.exe`. Install it (or name
   another sync folder) before Monday, or item 5 slips.
6. **Pin the lockdown.** Two direct API reads Mon 21 Sep, before and after
   09:00 UK; record `finished` and `data_checked` from each. Turns the stated
   rule into a measured one.
7. **GW4 discrepancy** — once Drive sync is live, Boris diffs his GW4
   computation against `sec_calibration` player by player on the same export.
   Until then the repo's row stands. Likely cause: actuals snapshot or a
   boundary player, not the ranker — bias moved, n did not.

**Addendum to item 5 (Boris, 16 Sep):** the same reasoning as item 3 applies
to the Drive sync — the synced folder must be **outside the working
directory**, or `newest_export()` / `previous_export()` glob
`fpl_export_gw*.json` and pick up the synced copy. Copy *to* the Drive folder;
never point the sync client at `Documents\FPL`. Google Drive for desktop was
installed on 16 Sep but had not mounted yet at 14:20 (no process, no DriveFS
config, no `My Drive` on any letter) — it needs sign-in; the mounted path is
recorded here once it appears, and item 5 uses `<that path>\FPL\`.

**Item 5 target, recorded 16 Sep 14:10:** Google Drive for desktop 130.0.2.0,
signed in, streaming mount **`G:\My Drive`**, no folders synced *from* the
machine (setup step skipped, per the addendum). Target folder created and
proven writable: **`G:\My Drive\FPL\`**. The batch copies the current export,
`projection_log.csv` and the night's run log there after the report step;
`fpl.sqlite` never.

---

## 2026-09-21 — run audit 17–20 Sep; the Excel lock; there was no copy step

Quoted from `reports\run_2026-09-1[7-9].log` and `run_2026-09-20.log`:

| run (23:55 CEST) | tests | record step | export |
|---|---|---|---|
| Thu 17 Sep | `Ran 122 tests` / `OK` | `recorded 278 … 'own'`, `256 … 'xg'`, `256 … 'minutes'`, `256 … 'bottomup'` for **GW5**, `19:34:41 before deadline` | gw4 |
| Fri 18 Sep | 122 / OK | 264 / 246 / 246 / 246 for GW6, `21 days, 12:04` before | gw5 |
| Sat 19 Sep | 122 / OK | **4 × `PermissionError: [Errno 13] Permission denied: 'projection_log.csv'`** — then `Done`, task `Last Result: 0` | gw5 |
| Sun 20 Sep | 122 / OK | 282 / 264 / 264 / 264 for GW6, `19 days, 12:04` before | gw5 |

All four ran; GW5 was frozen correctly on Thursday with four sources.

**The Drive folder was never stale because nothing had ever copied to it.**
`fpl_run.bat` contained no copy line on any of those nights (`grep -i copy`:
none; its git history has four commits, none adding one). The four files dated
17 Sep 00:09 in `G:\My Drive\FPL` were a one-off manual copy. The copy step
was item 5 of the Monday plan and is built today.

**Saturday's failure:** Excel (PID 37028) had `projection_log.csv` open from
19 Sep 13:39, which takes an exclusive lock. `open(path, "w")` failed before
truncation, so the log was untouched: 1,573 GW4+GW5 rows byte-identical to the
commit made while the lock was held (`3249c65`). Closed without saving; Sunday's
run was normal. The failure was silent — four tracebacks, exit code 0 — because
the batch does not check `errorlevel` after `--record`. Still open.

## 2026-09-21 — settled-gameweek guard, definitions, archive, backup, shipping (`d5a5edb`)

**Guard.** `gameweek_settled(d, ev)`: gradable only when the event has
`data_checked = 1` **and** every one of its fixtures has `finished = 1`;
`sec_calibration` refuses otherwise and names each blocker. The instruction
asked for per-fixture `data_checked`; the API has no such field — a fixture
carries `finished` / `finished_provisional`, `data_checked` exists on events
only (verified on a live read) — so the rule is event-level points-final plus
fixture-level finished, and nothing was substituted. An export with no flag
sections is refused, not trusted. Live, 09:41 UTC:

    REFUSED GW5 - not settled; grading it now would record provisional points:
      - event data_checked = 0 (points and bonus not final; event finished = 0)

while GW4 grades and reproduces the 16 Sep row exactly (own n=272, 2.40 vs
2.54, +0.342, starters +0.219 n_st 187, bias +0.07; xg n=255, 2.74 vs 2.62,
+0.254, starters +0.108 n_st 185, bias +0.57).

**Definitions printed in the output itself:** n and population, tie-corrected
Spearman, whole vs starters (60+ minutes, with `n_st`), MAE, const, bias, the
blank rule, the settled rule. Calibration gains the starters column, so the
second verdict is no longer computed ad hoc.

**Sync:** `events.data_checked` (migration + bootstrap), export sections
`events` and `fixtures_status` (unfinished fixtures included).

**`fpl_ship.py`**, called by `fpl_run.bat` after the report:
`archive\fpl_export_gwN_<UTC date>.json`, never overwritten by a later day;
`backup\fpl_<date>.sqlite` via the sqlite backup API, last 7 kept; then the
dated export, `projection_log.csv`, the run log and the report to
`G:\My Drive\FPL`. Every copy prints a result line (`SHIP OK` / `HELD` /
`FAILED` / `REFUSED`). Drive unmounted → `outbox\`, delivered at the start of
the next run. The database is refused. A ship failure is logged and non-fatal;
a report failure no longer skips shipping. All three folders sit outside the
`newest_export()` glob.

**Verified:** 16 new tests, suite **122 → 138**; 16 mutations each red (guard
always-true, keyed on `finished`, ignoring fixtures, trusting a flagless
export, definitions removed, starters threshold; sync exporting `finished` as
`data_checked`, hiding unfinished fixtures, bootstrap storing the wrong flag,
missing migration; ship without fallback, without flush, shipping the
database, silent missing file, no pruning, undated archive). Batch wiring run
with stubs in three scenarios. Then the real batch end to end, 09:40:52–
09:41:07 UTC, exit 0: `ARCHIVE OK`, `BACKUP OK`, four `SHIP OK`; files
confirmed in `G:\My Drive\FPL`. Sunday's untouched export and database were
filed first as `archive\fpl_export_gw5_2026-09-20.json` and
`backup\fpl_2026-09-20.sqlite`.

## 2026-09-21 — lockdown: three observations of GW5's flags (no flip time stated)

GW5's last kickoff: Sun 20 Sep 15:30 UTC (FUL v MUN). 09:00 UK = 08:00 UTC.

| | when (UTC) | source | fixtures `finished` | event `finished` | event `data_checked` |
|---|---|---|---|---|---|
| A | Sun 20 Sep 21:55:09 | nightly sync (DB + export, archived) | **0 / 10** — including BRE v CHE, 50 h after full time | 0 | not stored then — **not observed** |
| B | Mon 21 Sep 09:34:22 | direct API read | **10 / 10** (`finished_provisional` 10/10) | False | **False** |
| C | Mon 21 Sep 09:40:54 | fresh sync, new code | 10 / 10 | 0 | **0** |

**What this bounds.** Fixture-level `finished` flipped for all ten matches
somewhere in the 11 h 39 min between A and B. That window contains 09:00 UK
and is consistent with a lockdown then; it does not pin it, and no read was
taken before 09:00 UK today (the session began at 10:32 UK). Event-level
`finished` and `data_checked` had **not** flipped by 09:41 UTC, 1 h 41 min
after 09:00 UK — so they are a later, separate step. For GW4 the event-level
flip lies between Mon 14 Sep 21:55 UTC (0) and Tue 15 Sep 18:40 UTC (1).

**Correction to the 16 Sep entry:** "the `finished` flag flips at lockdown" is
true of fixtures only. The flag that matters for grading is the event's
`data_checked`, and it is not tied to 09:00 UK by anything observed. Tuesday's
grading goes ahead only if Monday's 23:55 sync carries `data_checked = 1` for
GW5; the guard decides, not the calendar.

---

## 2026-09-21 — item 7: the forecast-log write is atomic and retried; a failed record is visible (`4ac8af3`)

**The incident.** Sat 19 Sep 23:55: Excel held `projection_log.csv`; all four
`--record` calls died with `PermissionError`; the batch printed `Done`, exit 0.

**Write.** `write_log_atomic()` writes `projection_log.csv.tmp`, then
`os.replace()`s it over the log. The log is never opened for writing, so it is
always either the old file or the new one. A locked target is retried 3 times,
5 s apart (4 attempts, 15 s). On final failure the `.tmp` is kept — it holds
that run's forecasts with their pre-deadline timestamps — and is gitignored.

**Status.** `record_status()` returns `(ok, n, reason)`. FAIL only when a
forecast should have been written and was not: the deadline is open and no rows
were produced, the projections file is unreadable, or the log stayed locked. A
passed deadline (and an export with no fixtures for the target) is **OK with
n = 0** — it happens after every deadline, and a line that cries wolf nightly
gets ignored. The CLI prints `RECORD OK <source> <n>` / `RECORD FAIL <source>
<reason>`, appends it to `--status`, and exits 1 on failure; an unexpected
exception is caught, its traceback printed, and reported the same way.

**Batch.** Each source goes through `:record`; `errorlevel` is checked after
every call, and a crash that wrote no status line gets one from the batch.
One line per source is summarised after the report and **before shipping**, so
the Drive copy of the run log carries it. A failed record never stops the
report or the shipping. The run then ends `FINISHED WITH ERRORS`, exit 1 —
Task Scheduler's `Last Result` is now a real signal — instead of `Done`, exit 0.
A red test suite writes `RECORD FAIL <source> skipped - test suite is red` for
all four.

**Verified.** 9 new tests, suite **138 → 147**, two of which run the real
`fpl_run.bat` under `cmd.exe` with stub scripts (they add ~3–5 s). The lock
tests hold the file open with a plain handle: on Windows `os.replace()` then
fails with `PermissionError` (winerror 5), which is what Excel produced. 10
mutations, each red — **retry removed** (2 tests), **errorlevel check removed**
(1), non-atomic write, failure exiting 0, no status line, zero rows counted as
OK, passed deadline reported as FAIL, a failed record stopping the run, run
exiting 0 after a failed record, no end-of-run summary. Recording output
unchanged: GW6 regenerated with the new code, 1,074 of 1,074 rows identical.
Saturday reproduced through the real CLI with real waits: three `retry n/3`
lines, 15.1 s, `RECORD FAIL minutes … still locked after 4 attempts`, exit 1,
log hash unchanged, 264 forecasts kept in the `.tmp`. Then the real batch end
to end (12:08 CEST): four `RECORD OK`, `ARCHIVE OK`, `BACKUP OK`, four
`SHIP OK`, `Done`, exit 0.

One environment note: `cmd /c fpl_run.bat` with only a working directory fails
here ("not recognized") — this machine's `cmd` does not search the current
directory — so the batch tests call it by absolute path. Task Scheduler already
does.

## 2026-09-21 — item 8: `CLAUDE.md` (`ff85bc3`); item 9: `p1_eval.py` stays frozen

`CLAUDE.md` is a 38-line index: what the project is, the standing rules
(stdlib only, never fabricate, point-in-time, lockdown guard, model-change
protocol, change protocol) and one line per context file. The other files are
unchanged. `p1_eval.py` is untouched — no settled guard added; it is run only
after `--section calibration` accepts GW5, and `CLAUDE.md` says so.

---

## 2026-09-23 — GW5 graded on the settled export; P1 evaluation run (recorded as printed, no interpretation)

GW5 settled: `data_checked = 1` since the night of Mon 21 Sep. Both commands run by Boris (20:01 / 20:04 CEST) and re-run here (20:15 / 20:16); outputs identical. Export as written by the 22 Sep 23:55 sync.

`python fpl_edge.py --section calibration`:

```
  source      GW     n    MAE  const     rho  starters  n_st   bias   verdict
  bottomup     5   256   2.38   2.49   0.260     0.001   190  -0.22   beats const
  minutes      5   256   2.72   2.49   0.265     0.030   190  -2.50   loses
  own          4   272   2.40   2.54   0.342     0.219   187  +0.07   beats const
  own          5   278   2.22   2.42   0.383     0.101   194  -0.27   beats const
  xg           4   255   2.74   2.62   0.254     0.108   185  +0.57   loses
  xg           5   256   2.45   2.49   0.305     0.086   190  +0.24   beats const

  BOTTOMUP over 1 gameweek(s), 256 forecasts
    MAE 2.377 vs constant 2.492   rho +0.260 +-0.123
    real signal
    2 more gameweek(s) before this is worth acting on.

  MINUTES over 1 gameweek(s), 256 forecasts
    MAE 2.725 vs constant 2.492   rho +0.265 +-0.123
    real signal
    2 more gameweek(s) before this is worth acting on.

  OWN over 2 gameweek(s), 550 forecasts
    MAE 2.308 vs constant 2.483   rho +0.358 +-0.084
    real signal
    1 more gameweek(s) before this is worth acting on.

  XG over 2 gameweek(s), 511 forecasts
    MAE 2.598 vs constant 2.562   rho +0.277 +-0.087
    real signal
    1 more gameweek(s) before this is worth acting on.

  257 forecasts pending for bottomup GW6
  257 forecasts pending for minutes GW6
  275 forecasts pending for own GW6
  257 forecasts pending for xg GW6
```

`python p1_eval.py fpl_export_gw3.json fpl_export_gw5.json` (predictor export generated 2026-09-11T21:55:16Z, the GW3 export the GW4 forecasts were made from):

```
  graded 255 players, dropped 0

  PRIMARY: blanked in at least one of GW4, GW5 - one row per player
                  blanked  did not  total    rate
    flagged            24       60     84     29%
    unflagged          30      141    171     18%
    gap +0.110   95% interval +0.003 .. +0.226  (Newcombe)

  SECONDARY, OPTIMISTIC - pooled player-gameweeks, each player twice:
    gap +0.106   95% interval +0.040 .. +0.179  (too narrow: blanking is correlated within a player)

  COST OF EXCLUDING ON THE FLAG
    flagged who did not blank (featured both weeks)    71%
    flagged who played every available minute           20%
    of all players who did not blank, share flagged     30%

  VERDICT: PASS
```

---

## 2026-09-23 — item 1: a stranded `projection_log.csv.tmp` is promoted before recording (`44c7e6f`)

If a pre-deadline write fails (log locked), the `.tmp` holds the only copy of
that week's frozen forecasts, and the next run — after the deadline,
`RECORD OK 0` — must not overwrite it. `recover_stranded_log()` runs at the
start of every `--record`, **before the deadline check**: a `.tmp` newer than
the log is `os.replace()`d into place with the same 3 × 5 s retry as the write,
`RECOVERED <n> rows from projection_log.csv.tmp` is printed, then recording
proceeds. A clean log prints nothing.

Three cases a literal implementation gets wrong, each pinned by a test and a
mutation:

- **`.tmp` older than the log** → left alone (a later successful write
  superseded it).
- **Unreadable or truncated** — a crash while the `.tmp` was being written
  leaves a half-file that is *newer* than the log → never promoted and never
  deleted: moved aside as `projection_log.csv.tmp.refused-<UTC stamp>`;
  recording continues.
- **Log still locked** → `RECORD FAIL <source> projection_log.csv.tmp holds
  <n> unpromoted rows and the log is locked - close it and re-run`. Writing
  would rebuild the log from the stale copy and overwrite the `.tmp` that
  holds the rows.

**Verified:** 5 tests, suite **147 → 152**; 6 mutations each red — promotion
removed, promoted regardless of age, no validation, locked promotion falling
through to a write (clobbers the `.tmp`), `RECOVERED` not printed, refused
`.tmp` deleted. Recording output unchanged: GW6 regenerated 1,046 of 1,046
identical, no recovery chatter on a clean log.

---

## 2026-09-23 — item 2: the horizon test run as pre-registered (`5a9ec05`)

`fpl_hist.py --horizon` implements the definition frozen in `9b43a78` without
change and calls the same `reliability_inputs()` / `project_reliability()` as
the single-week backtest; H = 1 reproduces `backtest_week` exactly (tested).
One implementation detail, not a redefinition: an origin t is used for a given
H only when t+H−1 ≤ GW38, so every graded horizon is complete.

The result table — per H and position, bottomup-H vs minutes-H with 95%
intervals, pooled by training window — is appended to
`HISTORICAL_VALIDATION.md` with the UTC timestamp and this commit hash, and
kept as `reports/horizon_2025-26.txt`. No pass criterion was pre-registered, so
none is applied here and nothing is concluded from it.

**Verified:** 6 tests, suite 152 → 158; 8 mutations each red — training on
the target weeks (leak), minutes-H not scaled by fixtures, benched players
dropped instead of scored 0, teams with no fixture kept, an incomplete horizon
graded, per-fixture projections not summed, either rho column dropped from the
report.

---

## 2026-09-23 — item 3: `--section bench_boost` (`3806daf`)

**Input:** a 15 — my current squad by default (`web_name` + team → id), or
`--squad id,id,…`. **Weeks:** the export's next six gameweeks (GW6–11 from
the GW5 export). **Per week:** each of the fifteen with fixture and FDR,
projection, P(start), minutes share and FLAG; the fifteen's total; GK/DEF slots
at FDR 4+; blanks; then **two labelled numbers** — the best XI from this 15,
and the best XI the same money buys around a fodder bench (the cheapest legal
fillers for the bench slots), same formation.

**Projection = the frozen three-layer rule**, through `project_reliability`
with the week's fixture list. GK/DEF: all terms (bottomup). MID/FWD: the xGI
term only — P(start) + xGI-per-90 × P(start), expressed in points. The
instruction wrote "xGI-per-90 × P(start)"; carrying it through the model's
scoring value keeps the fifteen in one unit so they can be summed and an XI
compared. Ordering within position is unchanged by that, and no fixture term
reaches a MID or FWD (tested, mutation-verified). Blank → no forecast; double
→ summed. FLAG is the frozen P1 predictor, minutes share ≤ 0.667 inclusive;
the constant is tested equal to `p1_eval.FLAG_MAX`.

**No new model code.** `_build_squad` gained a `quota` argument (default
unchanged) so the fodder-bench XI keeps the current XI's formation — the
16:10 amendment's per-position quota, not a cross-position optimiser; no
MILP. The 3-per-club limit is applied within the XI; the fodder are the
cheapest available and are not counted against it. Excluded from the nightly
"all" report.

**Not a projection change:** GW6 regenerated identical for all four sources;
`--section wildcard` output byte-identical before and after.

**Live, GW5 export, my current 15, budget £102.9m** (`reports/bench_boost_gw5.txt`):

```
  GW6
    all 15 projected: 57.8 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.0 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   56.2 pts
  GW7
    all 15 projected: 58.3 pts   GK/DEF at FDR 4+: 1   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.0 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   55.0 pts
  GW8
    all 15 projected: 58.2 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.3 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   54.9 pts
  GW9
    all 15 projected: 57.9 pts   GK/DEF at FDR 4+: 4   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               46.8 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   56.8 pts
  GW10
    all 15 projected: 58.6 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.3 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   58.0 pts
  GW11
    all 15 projected: 59.4 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               48.8 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   56.2 pts
```

**Verified:** 10 tests, suite **158 → 168**; 9 mutations each red — a blank
given a phantom fixture, a double counted once, the fixture term reaching
MID/FWD, the flag exclusive at 2/3 (unflags 180 of 270), the total counting
GK/DEF only, the FDR 4+ count including every position, the fodder XI built as
a full 15, the fodder cost not deducted from the XI budget (this one needed a
budget-bound fixture — at £100m the synthetic pool never touches the
ceiling; at £77m it does), the second labelled number dropped. One equivalent
mutant recorded rather than "caught": `<` vs `<=` at 0.667 is unobservable,
because no minutes total over 270 or 360 lands on 0.667 exactly; the boundary
that matters is 2/3, and that mutation is red.

---

## 2026-09-23 — review of items 1–3: A. budget = team value alone; B. `minutes` shows rho only (`448fec4`)

**A — the API's `value` already includes the bank.** Measured from the DB
rather than assumed: on the deadline days, `entry_gw.value` equals my fifteen's
`price_history` prices on that day plus the bank **to the tenth** — GW4:
value 100.4, bank 0.2, prices 100.2 (gap +0.0); GW5: value 100.3, bank 2.6,
prices 97.7 (gap +0.0). Today's export shows prices 97.5 against value 100.3
and bank 2.6 — a +0.2 gap that is five days of price drift since the GW5
deadline, not the bank. `bench_boost` and the wildcard builder used
`(value + bank) / 10` and so counted the bank twice (£102.9m instead of
£100.3m). Both now use `value / 10`; the printed line says "team value (bank
included)". Tests: the synthetic export pins budget = value/10 (100.3, not
100.5); on the real export, |value − (sum of my 15's prices + bank)| must be
within a tick per player and, when the bank is £0.5m or more, smaller than
the bank — the reading that would double-count it fails that. Mutations
(value + bank restored, in each builder): red.

**The item 3 table above was computed at £102.9m and is superseded.**
Re-run at £100.3m (`reports/bench_boost_gw5.txt`, and the corrected live
output in the item 3 report on Drive):

```
  squad: 15 players (my current 15)   budget £100.3m = team value (bank included)
  GW6
    all 15 projected: 57.8 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.0 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   56.0 pts
  GW7
    all 15 projected: 58.3 pts   GK/DEF at FDR 4+: 1   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.0 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   54.8 pts
  GW8
    all 15 projected: 58.2 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.3 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   54.7 pts
  GW9
    all 15 projected: 57.9 pts   GK/DEF at FDR 4+: 4   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               46.8 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   56.6 pts
  GW10
    all 15 projected: 58.6 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               47.3 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   57.7 pts
  GW11
    all 15 projected: 59.4 pts   GK/DEF at FDR 4+: 2   blanks: 0   flagged: 0
    XI from this 15 (4-3-3):                               48.8 pts
    best XI, same budget, fodder bench (4-3-3, fodder £16.7m):   56.0 pts
```

**B — `minutes` is a start probability, not a points forecast.** Its MAE,
const and bias are undefined; `sec_calibration` now prints only its rho columns
(whole, starters, n_st), the verdict reads `rho only`, and one note says why.
Other sources are unchanged. Tests: the minutes row carries `-` in the three
columns and the note; `xg` still prints MAE; the per-source summary prints rho
only for minutes. Mutations (MAE printed for minutes, note dropped, summary
prints MAE): red.

Suite 168 → 172; 5 mutations each red.

---

## 2026-09-23 — item 4 (break-list 3): `sec_wildcard` rewired to the frozen three-layer rule, scored on the six-week sum (`1c71235`)

The old section — shortlists and a squad from `project()`, the points model
that failed three times — is gone. The new one applies the rule frozen at
16:10 on 14 Sep, as amended, scored on H = 6 per the horizon test:

- **Layer 1, exclude:** status not `a`; under 45 minutes in the last four;
  **minutes share ≤ 0.667** (the frozen P1 flag); no fixture in the horizon.
  Counts printed per reason.
- **Layer 2, shortlist by role** (rules only, no model): `pens`, `corners`,
  `fk` = first choice; `defcon` = hit rate ≥ 50% over 2+ starts of 60 minutes;
  `arb` = a DEF whose xGI/90 reaches the MID median. A player's tier is his
  number of edges, and **a role edge outranks the model** — the ordering key
  is (tier, model), so layer 3 is a tiebreaker among equals, never an override.
- **Layer 3, order within position:** GK/DEF by the six-week bottomup sum;
  MID/FWD by P(start) × fixtures, then xGI/90 — the minutes baseline with bare
  xGI as the tiebreak, which is what the horizon test and ablation support.
- **Money: per-position quota, never global value-per-million.** The budget
  (team value alone, after review item A) is split across positions in the
  **current squad's shape** (each position's share of my fifteen's prices,
  scaled to the budget; quota-proportional if no squad is known). Each
  position is filled from its own ordered list — take the next candidate when
  he fits the position's share with enough left for the cheapest fill of the
  remaining slots — then leftover money upgrades the lowest-ranked pick of a
  position to a higher-ranked affordable one, position by position, until
  nothing moves. 3-per-club throughout. No MILP.
- **Output:** the per-position shortlists (top 8, with roles, six-week points,
  P(start) × fixtures, xGI/90); the squad's cost; the XI with the six-week sum
  per player and the captain (top six-week sum in the XI) marked `(C)`; the
  four bench players with their six-week sums and their fixtures for the
  horizon's weeks 3–6 (GW8–11 from a GW5 export); the XI and bench six-week
  totals; keeps from the current 15.

**Judgment calls, stated:** the six-week points sum used for XI selection,
captain and the printed `6wk` is the item 3 projection (bottomup for GK/DEF,
the xGI term for MID/FWD), so the XI is chosen in one unit; the MID/FWD
*ordering* is exactly as specified (P(start) × fixtures, then xGI/90) and is
separate from that sum. The split rule (current squad shape) is my choice
where the instruction only said "per-position quota"; it is printed so it can
be argued with.

**Live, GW5 export, budget £100.3m** (`reports/wildcard_gw5.txt`):

```
  budget £100.3m = team value (bank £2.6m included)
  split by position, current squad shape: GK £9.3m  DEF £26.8m  MID £36.0m  FWD £28.2m
  SQUAD  £100.2m of £100.3m   keeps from your current 15 (6): B.Fernandes, Barry, Groß, Haaland, Szoboszlai, Verbruggen
    XI (5-2-3)
      GK  Tzolakis       HUL    4.6  6wk  21.7  
      DEF Muharemović    LEE    5.0  6wk  34.8  defcon  (C)
      DEF Bogle          LEE    4.6  6wk  34.2  arb
      DEF Mukiele        SUN    5.4  6wk  29.8  arb,defcon
      DEF Khalaili       CRY    5.0  6wk  28.6  arb,defcon
      DEF Hall           NEW    5.3  6wk  26.9  corners,defcon,fk
      MID B.Fernandes    MUN   11.9  6wk  28.3  corners,fk,pens
      MID Tavernier      BOU    6.1  6wk  24.2  corners,fk
      FWD Haaland        MCI   15.6  6wk  30.7  pens
      FWD Barry          EVE    5.6  6wk  27.4  pens
      FWD Thiago         BRE    7.8  6wk  25.5  pens
    BENCH                            6wk   fixtures GW8-11
      GK  Verbruggen     BHA    4.5   21.1   LIV (A) 4 | MCI (A) 5 | BRE (H) 3 | HUL (A) 2
      MID Groß           BHA    5.8   23.6   LIV (A) 4 | MCI (A) 5 | BRE (H) 3 | HUL (A) 2
      MID Szoboszlai     LIV    7.0   22.3   BHA (H) 2 | ARS (H) 4 | CRY (A) 3 | MUN (H) 4
      MID Stach          LEE    6.0   18.6   SUN (A) 3 | BOU (A) 3 | TOT (H) 3 | CHE (A) 4
    XI six-week sum 312.1   bench six-week sum 85.6
```

**Verified:** 7 tests, suite **172 → 179**; 9 mutations each red — layer 1 no
longer excluding the flag, role edges dropped from the ordering, MID/FWD
ordered by points, the xGI/90 tiebreak dropped, the club limit removed (with
one club rigged to top every list), the split made quota-proportional, the
captain not marked, bench fixtures dropped, and the per-position fill
replaced by the global value-per-million builder. Nothing here changes a
projection: `bench_boost` and the four recorded sources are untouched.

---

## 2026-09-23 — item 4b (review D): no cross-position choice in `sec_wildcard` on the mixed-unit sums (`cc50441`)

The item 4 draft chose its XI and captain by comparing GK/DEF bottomup sums
with MID/FWD xGI-term points — two units — and came out 5-2-3 with a DEF
captain. Until the DEF calibration is addressed (~GW10), nothing across
positions is decided on the sums:

1. **Formation is a parameter.** `--formation DEF-MID-FWD`, default 4-3-3
   (legal: DEF 3–5, MID 2–5, FWD 1–3, ten outfield). The XI is the top of
   each position's ordered list up to that shape, taken within the position's
   money; `_best_xi` is no longer called here.
2. **Captain and vice** are the highest and next six-week full sums **among
   the MID/FWD in the XI**, marked `(C)` and `(V)`, with the reason line
   `captain restricted to MID/FWD: DEF over-spread` printed under the XI.
3. **One unit.** Every printed six-week sum — shortlists, XI, bench, totals —
   is `project_reliability` with **all terms**, for every position, so the
   fifteen add up (`fifteen` total printed). It sits next to the ordering
   metric (`by bottomup …` for GK/DEF, `by P(st)xfix … xGI/90 …` for MID/FWD).
   The ordering within position is exactly as frozen: for GK/DEF the full
   sum *is* the bottomup sum, so their order is unchanged; MID/FWD are still
   ordered by P(start) × fixtures then xGI/90, never by the sum.
   `project_week` gained a `terms` parameter (default: the frozen three-layer
   terms), so `bench_boost` is untouched.
4. **`--split GK,DEF,MID,FWD`** — any four positive numbers, scaled to the
   budget; default the current squad's shape. If a share cannot buy its
   position's cheapest legal fill it is raised to that fill and the others
   give up the difference in proportion to their slack (`repair_split`, the
   repaired split printed). A budget below the cheapest legal 15 is refused
   (`Could not assemble a legal 15 within £…`), never printed as a draft.
5. **Bench** = the cheapest candidates who pass layer 1 in each remaining
   slot (1 GK, and the outfield slots the formation leaves: 1 DEF + 2 MID for
   4-3-3). GK/DEF ties are broken by the fixture count in the horizon's later
   weeks (GW8–11 from a GW5 export — the Bench Boost window), then the
   frozen order. The bench is re-drawn after every upgrade round, so an
   upgrade that frees a cheaper body is used; it is never the leftovers of
   the XI walk.

**Live, GW5 export, budget £100.3m, 4-3-3, squad-shape split**
(`reports/wildcard_gw5.txt`):

```
  SQUAD  £97.8m of £100.3m   keeps from your current 15 (7): B.Fernandes, Barry, Groß, Haaland, Slater, Szoboszlai, Verbruggen
    XI (4-3-3, --formation)   sums = full model, all terms   by = the frozen ordering metric
      GK  Pickford       EVE    5.5  6wk  26.2  by bottomup 26.2                  
      DEF Hall           NEW    5.3  6wk  26.9  by bottomup 26.9                  corners,defcon,fk
      DEF Mukiele        SUN    5.4  6wk  29.8  by bottomup 29.8                  arb,defcon
      DEF Khalaili       CRY    5.0  6wk  28.6  by bottomup 28.6                  arb,defcon
      DEF Muharemović    LEE    5.0  6wk  34.8  by bottomup 34.8                  defcon
      MID B.Fernandes    MUN   11.9  6wk  30.5  by P(st)xfix 6.00 xGI/90 0.78     corners,fk,pens  (V)
      MID Groß           BHA    5.8  6wk  26.2  by P(st)xfix 6.00 xGI/90 0.53     corners,fk,pens
      MID Szoboszlai     LIV    7.0  6wk  26.1  by P(st)xfix 6.00 xGI/90 0.46     corners,fk,pens
      FWD Haaland        MCI   15.6  6wk  30.7  by P(st)xfix 6.00 xGI/90 0.99     pens  (C)
      FWD Barry          EVE    5.6  6wk  27.4  by P(st)xfix 6.00 xGI/90 0.79     pens
      FWD Thiago         BRE    7.8  6wk  25.5  by P(st)xfix 6.00 xGI/90 0.67     pens
    captain restricted to MID/FWD: DEF over-spread
    BENCH  cheapest who pass layer 1 per remaining slot (GK/DEF ties: GW8-11 fixture count)      fixtures GW8-11
      GK  Verbruggen     BHA    4.5  6wk  21.1   LIV (A) 4 | MCI (A) 5 | BRE (H) 3 | HUL (A) 2
      DEF Thomas         COV    4.0  6wk  26.4   FUL (H) 2 | SUN (H) 2 | EVE (A) 3 | CRY (H) 3
      MID Slater         HUL    4.5  6wk  20.1   BRE (H) 3 | IPS (H) 2 | ARS (A) 5 | BHA (H) 2
      MID Rudoni         COV    4.9  6wk  29.2   FUL (H) 2 | SUN (H) 2 | EVE (A) 3 | CRY (H) 3
    XI six-week sum 312.7   bench six-week sum 96.8   fifteen 409.5   (one unit: full model, all terms)
```

Read against item 4: the same top of every list; Haaland captain, Fernandes
vice; GK Pickford replaces Tzolakis (the top of the GK list is now
affordable once the bench is fodder); Groß enters the XI, Bogle and
Tavernier drop to make the 4-3-3; £2.5m unspent
because nothing higher-ranked is left to buy in any position. One thing the
one-unit column makes visible: bench MID Rudoni's full sum (29.2) exceeds
two XI midfielders' (26.2, 26.1) — the frozen ordering puts three role edges
above the model, as decided at 16:10 on 14 Sep. Observation, not a change.

**Verified:** 6 tests, suite **180 → 186**; 14 mutations each red — the section ignoring `--formation`, the builder ignoring the formation, captain from the whole XI, vice from the whole XI, the reason line dropped, the sums in the mixed units, the bench as the leftovers of the XI list, the bench tie-break dropped, the tie-break counting every week, `--split` ignored, the split repair dropped, the over-budget guard dropped, the bench not re-drawn after upgrades, the CLI parameters never reaching the section. `bench_boost`
output and the four recorded GW6 sources regenerate identically
(GW6 regenerated from the same export under both codes: 1,046 of 1,046 rows identical on source, event, player and predicted). Nothing here changes a projection.

---

## 2026-09-24 — item 5 (task-list 4): bench-vs-XI check in the squad section (`b10f5ae`)

`--section squad` now ends with a **BENCH vs XI** block for the next gameweek.
No detailed specification reached me beyond the title, so the definition is
stated here and can be argued with:

- **Population:** my current 15 as picked at the last deadline — slots 1–11
  are the XI, 12–15 the bench (`squads` rows; GW+1 picks are not visible
  before the deadline).
- **Unit:** every projection is `project_reliability` with **all terms**, for
  every position — the same one unit as the wildcard draft after review D —
  for the first gameweek in `fixtures_next6`. P(start) and the frozen
  minutes-share flag (≤ 0.667) are printed beside each player.
- **Comparison:** each bench player against the **lowest-projecting XI player
  of his own position**. Same-position swaps only: the formation is not chosen
  on the sums (review D). A second swap in the same position is not chained.
- **Verdict:** `SWAP` when the bench projection exceeds that XI player's
  (delta printed), `hold` otherwise; a blank XI player is the lowest by
  construction and reads `SWAP (XI blank)`; a blank bench player is
  `hold (bench blank)`.
- **Flag line:** XI players under the frozen flag, with their share, or `none`.
- Nothing here changes a projection or a recording: `bench_boost`,
  `wildcard` and the four recorded sources are byte-identical before and after.

**Live, GW5 export, GW6** (`reports/squad_gw5.txt`):

```
  BENCH vs XI  GW6   proj = full model, all terms (one unit); each bench player
  against the lowest-projecting XI player of his own position. Same-position swaps
  only - the formation is not chosen on the sums. Picks as of the last deadline.
    bench                proj P(st) share   lowest XI            proj P(st) share  delta  verdict
    GK  Kinsky           2.47  1.00  1.00   GK  Verbruggen       3.25  1.00  1.00  -0.78  hold
    MID Ndiaye           2.84  0.75  0.82   MID Groß             4.29  1.00  1.00  -1.45  hold
    MID Slater           3.42  1.00  0.96   MID Groß             4.29  1.00  1.00  -0.87  hold
    DEF Shaw             3.29  0.75  0.68   DEF Mitchell         3.59  1.00  0.91  -0.30  hold
    XI under the frozen flag (minutes share <= 0.667): none
```

**Verified:** 5 tests, suite **186 → 191**; 8 mutations each red — compared against the highest XI player, compared across positions, mixed units, a blank XI player not the lowest, swap verdict reversed, flag line dropped, flag reversed, bench including slot 11. GW6 regenerated from the same export under both codes: 1,046 of 1,046 rows identical on source, event, player and predicted.

---

## 2026-09-24 — item 6 (task-list 5): the export window is the whole season (`624241a`)

`fpl_sync.py` exported `player_gw_recent` and `fixtures_status` for the last
six gameweeks (`event BETWEEN gw-5 AND gw`). From GW7 that would have dropped
GW1 from the canonical slice, so the live weights, priors and team rates
(`reliability_inputs`) would have come from a sliding window while the
historical run uses full seasons — the limitation stated up front on
2026-09-14. Both queries now take every gameweek through the export's
(`event <= gw`); `fixtures_played` already did. The last-4 form columns
(`pts_last4`, `mins_last4`, `defcon_last4`, `starts_last4`, and
`top_players_recent`) keep their four-gameweek window: they are definitions,
not a slice, and the frozen P1 predictor reads them.

- **Changes nothing before GW7.** At GW5 the old window (`0..5`) already held
  the whole season: the export regenerated from a read-only connection to the
  real database with the new query is identical to today's export: 1,538 player_gw_recent rows (GW1–5), 50 fixture flags, 667 all_players rows.
- **From GW7** the export grows by one gameweek of rows per week (~275 × N
  rows; ~10k by GW38) and `--section backtest`, `consistency` and the
  calibration guard see every gameweek instead of six.
- No projection changes today; the recording path is untouched
  (`fpl_edge.py` only gains a corrected comment in the `bottomup` source).

**Verified:** 2 tests, suite **191 → 193** — the export at simulated GW8, 10,
20 and 38 carries per-gameweek rows and fixture flags for every gameweek and
the canonical slice sees them all; the last-4 columns at GW10 still sum four
gameweeks. 3 mutations each red — the player_gw_recent window restored to six gameweeks, the fixtures_status window restored, the last-4 columns widened to the season.

---

## 2026-09-24 — item 7 (task-list 6): the mini-league layer — effective ownership with captaincy (`d939845`)

`--section eo` keeps its two ownership-gap blocks and the historical captaincy
block, and gains three forward-looking ones. No detailed specification reached
me beyond "effective ownership with captaincy", so the definitions are stated
here and can be argued with:

- **Effective ownership with captaincy.** From the latest picks (GW gw — the
  next gameweek's picks are not visible before the deadline): a captain counts
  2, a starter 1, a bench player 0, a Triple Captain 2 (spent, cannot recur).
  For every player in any squad: my multiplier, the rivals' EO (mean
  multiplier over the N rivals), how many rivals start and captain him, and
  **net/pt = mine − EO**, the points gained on the average rival per point he
  scores. Two lists: their stakes I don't match (net < 0) and mine they don't
  (net > 0).
- **Per rival, next gameweek (projected).** For each rival, with the full
  model, all terms, one unit, for the first upcoming gameweek: **swing** =
  Σ (my multiplier − theirs) × projection; **shared** = Σ min(mine, theirs)
  × projection; **yours / theirs** = what only one side holds. Blanks and
  unmapped names count 0. Their captain named. This is the model's number
  under the current picks, with the DEF calibration still pending.
- **Captain cover.** My candidates are the MID/FWD in my XI, by projection —
  never a DEF (review D). Each with the rivals' EO of him, how many captain
  him, and the net stake per point if I captain him (2 − EO). Printed with the
  reason it is not a recommendation: the expected value of a captaincy is its
  projection alone; EO changes the variance of my rank, not the expectation —
  the field's captain covers, a differential swings.
- Nothing here changes a projection or a recording.

**Live, GW5 export** (`reports/eo_gw5.txt`), the three new blocks:

```
  EFFECTIVE OWNERSHIP WITH CAPTAINCY   (rival picks as of GW5; captain = 2, bench = 0, TC = 2)
  THEIR STAKES YOU DON'T MATCH   (net/pt < 0: every point he scores costs you)
  player         team pos  mine    EO  start  capt  net/pt
  Gvardiol       MCI  DEF     0  0.67   4/6    0/6    -0.67
  Rogers         CHE  MID     0  0.67   4/6    0/6    -0.67
  Gibbs-White    NFO  MID     0  0.50   2/6    1/6    -0.50
  Calvert-Lewin  LEE  FWD     0  0.50   3/6    0/6    -0.50
  Kinsky         TOT  GK      0  0.33   2/6    0/6    -0.33
  Muharemović    LEE  DEF     0  0.33   2/6    0/6    -0.33
  Saka           ARS  MID     0  0.33   2/6    0/6    -0.33
  Raya           ARS  GK      0  0.33   2/6    0/6    -0.33
  Ndiaye         MCI  MID     0  0.17   1/6    0/6    -0.17
  Van Hecke      TOT  DEF     0  0.17   1/6    0/6    -0.17
  M.Sangaré      BRE  MID     0  0.17   1/6    0/6    -0.17
  Palmer         CHE  MID     0  0.17   1/6    0/6    -0.17
  YOUR STAKES THEY DON'T MATCH   (net/pt > 0: every point gains on the average rival)
  player         team pos  mine    EO  start  capt  net/pt
  Verbruggen     BHA  GK      1  0.00   0/6    0/6    +1.00
  Virgil         LIV  DEF     1  0.00   0/6    0/6    +1.00
  Mitchell       CRY  DEF     1  0.00   0/6    0/6    +1.00
  Barry          EVE  FWD     1  0.00   0/6    0/6    +1.00
  Groß           BHA  MID     1  0.17   1/6    0/6    +0.83
  Wissa          NEW  FWD     1  0.17   1/6    0/6    +0.83
  N.Williams     NFO  DEF     1  0.33   2/6    0/6    +0.67
  Szoboszlai     LIV  MID     1  0.33   2/6    0/6    +0.67
  Haaland        MCI  FWD     2  1.50   5/6    4/6    +0.50
  B.Fernandes    MUN  MID     1  0.50   2/6    1/6    +0.50

  PER RIVAL, GW6   (projected: full model, all terms, one unit; picks as of GW5; blanks 0)
  rival                 their captain    swing  shared  yours  theirs
  ReturnOfTheDjedi FC   Gibbs-White       -2.0    18.8   34.7    36.7
  Revelstoke FC         Haaland           +1.0    24.5   29.1    28.1
  No More Mr. Rice Guy  Haaland           +1.8    29.0   24.5    22.7
  Skori FC              B.Fernandes       +1.9    10.2   43.3    41.4
  Bruno Dos Tres        Haaland           +4.2    15.2   38.3    34.1
  PyroNeniZlocin        Haaland           +7.3    15.2   38.3    31.0

  CAPTAIN COVER, GW6   (MID/FWD in your XI by projection; stake/pt = 2 - EO if captained)
  candidate      team   proj    EO  capt  stake/pt
  B.Fernandes    MUN    5.17  0.50   1/6      +1.50
  Haaland        MCI    5.11  1.50   4/6      +0.50
  Barry          EVE    4.57  0.00   0/6      +2.00
  Szoboszlai     LIV    4.30  0.33   0/6      +1.67
  Groß           BHA    4.29  0.17   0/6      +1.83
  Wissa          NEW    3.76  0.17   0/6      +1.83
  the expected value of a captaincy is its projection alone; EO changes the variance
  of your rank, not the expectation: the field's captain covers, a differential swings.
```

Read: six rivals; Haaland is captained by four of them (EO 1.50), so my
armband on him is a +0.50 stake per point — cover, not a swing. Fernandes
projects marginally higher (5.17 v 5.11) at EO 0.50; Barry at EO 0.00 is the
pure differential. The per-rival swings are within ±8 points of projection —
the league is decided by variance on shared assets, which is the point of the
layer.

**Verified:** 4 tests, suite **193 → 197**; 12 mutations each red — Triple Captain as 3, bench as 1, captain not doubled, net sign flipped, cover counting starters, swing ignoring multipliers, projections in the mixed units, candidates including DEF, candidates including the bench, stake = 1 − EO, candidates unordered, expectation note dropped. `bench_boost`,
`wildcard` and `squad` byte-identical; GW6 regenerated from the same export under both codes: 1,046 of 1,046 rows identical on source, event, player and predicted.

---

## 2026-09-24 — item 4c (review E): layer 2 admits, layer 3 ranks — the role tier leaves the ordering key (`c97ae18`)

Item C read "shortlist by role" as a rank: the ordering key was (number of
role edges, metric), so a three-role player sat above any higher metric in
his position. That was my reading, not the rule. As specified now: **layer 2
admits a player to the shortlist and never ranks him**; **layer 3 orders the
whole shortlist by its metric alone** — GK/DEF by the summed per-fixture
bottomup (the six-week sum, all terms), MID/FWD by P(start) × fixtures, then
xGI/90. The role flags (pens, corners, fk, defcon, arb) are still computed
and printed beside every player — shortlists, XI and bench — for a human
override at draft time. The header says so. Nothing else in the section
moves: budget, split, formation, bench, captain rule as in review D.

**Live, GW5 export, budget £100.3m, 4-3-3, squad-shape split**
(`reports/wildcard_gw5.txt`), the top eight of each ordered shortlist with
price, then the squad:

```
  SHORTLISTS  (top 8 per position; 6wk = full model, all terms, GW6-11:
               one unit for every position, next to the ordering metric)
    GK   player         team     £  roles              6wk P(st)xfix  xGI/90
         Pickford       EVE    5.5                    26.2      6.00    0.00
         Trafford       LEE    5.0                    25.0      6.00    0.00
         Raya           ARS    6.1                    23.8      6.00    0.00
         Kelleher       BRE    5.0                    23.4      6.00    0.00
         Tzolakis       HUL    4.6                    21.7      6.00    0.00
         Verbruggen     BHA    4.5                    21.1      6.00    0.04
         A.Becker       LIV    5.5                    21.0      6.00    0.00
         Donnarumma     MCI    5.5                    20.8      6.00    0.00
    DEF   player         team     £  roles              6wk P(st)xfix  xGI/90
         Muharemović    LEE    5.0  defcon            34.8      6.00    0.11
         Bogle          LEE    4.6  arb               34.2      6.00    0.36
         Branthwaite    EVE    5.5  defcon            33.5      6.00    0.04
         Tarkowski      EVE    6.1  defcon            33.0      6.00    0.04
         Justin         LEE    4.5                    32.2      6.00    0.13
         De Cuyper      BHA    4.9  arb               31.8      6.00    0.47
         Calafiori      ARS    5.8  arb               31.3      6.00    0.28
         Gabriel        ARS    8.0                    30.7      6.00    0.14
    MID   player         team     £  roles              6wk P(st)xfix  xGI/90
         Saka           ARS    9.5  pens              34.6      6.00    0.91
         B.Fernandes    MUN   11.9  corners,fk,pens   30.5      6.00    0.78
         Mbeumo         MUN    7.9                    30.3      6.00    0.77
         E.Le Fée       SUN    5.7  corners           28.3      6.00    0.70
         Cherki         MCI    7.8  corners,fk        28.8      6.00    0.67
         Ndoye          NFO    5.5                    28.0      6.00    0.62
         Rudoni         COV    4.9  fk                29.2      6.00    0.62
         Rogers         CHE    7.7                    26.5      6.00    0.61
    FWD   player         team     £  roles              6wk P(st)xfix  xGI/90
         Haaland        MCI   15.6  pens              30.7      6.00    0.99
         Isak           LIV    9.1                    27.4      6.00    0.79
         Barry          EVE    5.6  pens              27.4      6.00    0.79
         Brobbey        SUN    5.7                    25.8      6.00    0.69
         Thiago         BRE    7.8  pens              25.5      6.00    0.67
         Calvert-Lewin  LEE    6.0  pens              25.0      6.00    0.64
         Gonzalo        FUL    6.0  pens              24.6      6.00    0.62
         Emersonn       IPS    5.5                    22.6      6.00    0.49

  SQUAD  £100.3m of £100.3m   keeps from your current 15 (5): B.Fernandes, Barry, Haaland, Slater, Verbruggen
    XI (4-3-3, --formation)   sums = full model, all terms   by = the frozen ordering metric
      GK  Tzolakis       HUL    4.6  6wk  21.7  by bottomup 21.7                  
      DEF Muharemović    LEE    5.0  6wk  34.8  by bottomup 34.8                  defcon
      DEF Bogle          LEE    4.6  6wk  34.2  by bottomup 34.2                  arb
      DEF Branthwaite    EVE    5.5  6wk  33.5  by bottomup 33.5                  defcon
      DEF Tarkowski      EVE    6.1  6wk  33.0  by bottomup 33.0                  defcon
      MID Saka           ARS    9.5  6wk  34.6  by P(st)xfix 6.00 xGI/90 0.91     pens  (C)
      MID B.Fernandes    MUN   11.9  6wk  30.5  by P(st)xfix 6.00 xGI/90 0.78     corners,fk,pens
      MID Rudoni         COV    4.9  6wk  29.2  by P(st)xfix 6.00 xGI/90 0.62     fk
      FWD Haaland        MCI   15.6  6wk  30.7  by P(st)xfix 6.00 xGI/90 0.99     pens  (V)
      FWD Isak           LIV    9.1  6wk  27.4  by P(st)xfix 6.00 xGI/90 0.79     
      FWD Barry          EVE    5.6  6wk  27.4  by P(st)xfix 6.00 xGI/90 0.79     pens
    captain restricted to MID/FWD: DEF over-spread
    BENCH  cheapest who pass layer 1 per remaining slot (GK/DEF ties: GW8-11 fixture count)      fixtures GW8-11
      GK  Verbruggen     BHA    4.5  6wk  21.1   LIV (A) 4 | MCI (A) 5 | BRE (H) 3 | HUL (A) 2
      DEF Thomas         COV    4.0  6wk  26.4   FUL (H) 2 | SUN (H) 2 | EVE (A) 3 | CRY (H) 3
      MID Slater         HUL    4.5  6wk  20.1   BRE (H) 3 | IPS (H) 2 | ARS (A) 5 | BHA (H) 2
      MID Sadiki         SUN    4.9  6wk  18.3   LEE (H) 2 | COV (A) 2 | CHE (H) 4 | AVL (A) 4
    XI six-week sum 337.0   bench six-week sum 85.9   fifteen 423.0   (one unit: full model, all terms)
```

Against item 4b (tier ordering): the XI six-week sum rises 312.7 → 337.0 and
the money is fully spent. The MID list is now Saka, Fernandes, Mbeumo,
Le Fée, Cherki, Ndoye, Rudoni, Rogers — Groß (three roles, xGI/90 0.53) and
Szoboszlai (0.46) leave the top eight; Rudoni is the third XI midfielder
because £4.9m is what the MID share leaves after Saka and Fernandes, and
Tzolakis replaces Pickford in goal for the same reason (nothing is left over
to upgrade). Five keeps from the current 15 (was seven). The shortlists are
the argument: the flags say who has a role, the order says who the model
prefers, and the draft is the human's.

**Verified:** three item-C tests rewritten (roles admit but never rank — a
three-role midfielder with the lower metric sits below a no-role midfielder
with the higher one, the same for defenders, the roles still printed in the
shortlist and beside him in the XI; the legal-squad rig now tops the lists by
metric; the build takes the top of the list, not the value-per-million pick);
the split test's binding budget moved to £80.0m. Suite stays at **197**.
5 mutations each red — the role tier restored to the ordering key, the tier as a tiebreak after the metric, roles dropped from the shortlist print, roles dropped from the XI lines, the old global value-per-million build in place of the per-position fill. `bench_boost`, `squad` and `eo` byte-identical; GW6 regenerated from the same export under both codes: 1,046 of 1,046 rows identical on source, event, player and predicted.

---

## 2026-09-24 — item 8 (F 1): one-match concentration in xGI rates — three columns, information only (`389495a`)

Wherever an xGI-per-90 rate is printed — the wildcard shortlists, the
wildcard XI lines (MID/FWD), and the squad section, which now prints the rate
for my 15 — three columns sit beside it, computed by one function
(`xgi_rate_variants`) from the canonical per-gameweek rows:

- **conc** = best single gameweek's xGI / season xGI, flagged `!` at 0.50 and
  above; blank when season xGI is 0.
- **trim90** = xGI/90 with that best gameweek removed, when the player has 4+
  gameweeks with minutes; else blank.
- **med90** = median per-gameweek xGI per 90 over gameweeks of 60+ minutes;
  else blank.

A double gameweek is one row in the canonical slice, so it counts as one
"game" here. **Nothing orders or projects on these:** the ordering rate and
the rate the model consumes are the raw season xGI/90 as before (tested), and
the recording path is untouched. Two things the live columns show at once:
goalkeepers read `1.00!` because their season xGI is one tiny event, so the
flag is noise for GK by construction; and among the draft's midfielders
Fernandes (0.64), Mbeumo (0.51) and Rudoni (0.52) carry the flag while Saka
(0.35) does not — which is exactly what F (2) tests before anything acts on it.

**Verified:** 4 tests, suite **197 → 201** — the arithmetic on five games with
one spike (conc 0.60, trim90 0.10, med90 0.10) and an even count (median of
the middle two); the blanks (three games → no trim90; no 60-minute game → no
med90; zero xGI → no conc; a 45-minute game out of med90 and in raw90; no
minutes → no rate); a spike-vs-steady pair where raw prefers the spike and
trim90/med90 the steady one — the ordering follows raw and the rate the
projection consumes is raw; the columns present in the shortlists, the XI
line and the squad section with the flag on the spike. 11 mutations each red — conc over minutes, trim90 keeping the best game, trim90 on three games, med90 over every game, the flag threshold moved, MID/FWD ordered on trim90, ordered on med90, the columns dropped from the shortlist, from the XI line, from the squad section, and the squad section printing trim90 as the rate.
`bench_boost` and `eo` byte-identical; the wildcard squad unchanged in
names, prices and sums; GW6 regenerated from the same export under both codes: 1,046 of 1,046 rows identical on source, event, player and predicted.

---

## 2026-09-24 07:39:51 UTC — item 8 (F 2): one-match concentration test PRE-REGISTERED before the run (`f96643c`)

Frozen here before any run on 2025/26. The harness (`fpl_hist.py
--concentration`) is committed with this entry and tested on synthetic data
only; nothing below is tuned after the run.

- **Data and harness:** 2025/26 (vaastav), the rolling-origin harness of the
  horizon test: train on GW1..t−1 with the same `reliability_inputs()`,
  origins GW5..38, fixture pairings known in advance, results not.
- **Population:** MID and FWD only. A player is in at origin t if he passes
  the usual gate (45+ minutes over the last four training gameweeks) and his
  team has at least one fixture in the horizon. Whole population, blanks as 0.
- **Horizons:** H = 1 and H = 6; target = the sum of points over GW
  t..t+H−1; an origin is used for a given H only when t+H−1 ≤ 38.
- **Metrics compared** — the wildcard's MID/FWD ordering metric as a
  product, P(start) × fixtures in the horizon × rate, with the rate
  (a) **raw**: training-slice xGI / minutes × 90, the rate the live ordering
  uses; (b) **trim90**: xGI/90 with the best training gameweek removed, when
  the player has 4+ training gameweeks with minutes; (c) **med90**: the
  median per-gameweek xGI per 90 over training gameweeks of 60+ minutes.
  Where trim90 or med90 is undefined for a player, that variant uses his raw
  rate, so the three metrics differ only where the variant is defined. Rates
  unshrunk, as the live ordering uses them; P(start) and the fixture count
  identical across the three; everything else identical.
- **Statistic:** tie-corrected Spearman (`_spearman`) of metric against the
  actual sum, per position, pooled by training window (GW4–7, 8–11, 12–19,
  20–37 and all GW4–37; the window is that of t−1, as in Steps 3–5), with
  the 1.96/√(n−1) interval per cell as in the horizon table.
- **Paired difference:** at each H on the all-window pooled rows, per
  position, Δ = rho(variant) − rho(raw) on the same rows; its 95% interval
  is the 2.5th–97.5th percentile of Δ over B = 2000 bootstrap resamples of
  the rows with replacement, each row's three metrics and actual kept
  together, seed 20260924. H = 1 is reported; only H = 6 decides.
- **Decision rule:** a variant replaces raw for MID/FWD ordering only if, at
  H = 6 on the all-window pooled rows, its rho exceeds raw's for MID and for
  FWD **and** its paired-difference interval excludes zero for MID and for
  FWD. If both variants qualify, the one with the larger MID + FWD rho gain.
  Otherwise raw stays and conc remains a printed flag. The verdict is applied
  as written, once, and logged with the table.

---

## 2026-09-24 — item 8 (F 3): the one-match concentration test run as pre-registered — raw stays - conc remains a printed flag (`32fac1a`)

Run once at 2026-09-24 07:40:00 UTC, 105 s, `python fpl_hist.py historical/2025-26
--season 2025/26 --concentration`, code `32fac1a` — the harness committed
with the pre-registration, unchanged. The full table (H = 1 and H = 6, per
training window and position, raw v trim90 v med90 with intervals, the paired
bootstrap differences and the verdict) is appended to
`HISTORICAL_VALIDATION.md` with the timestamp and hash, and kept as
`reports/concentration_2025-26.txt`.

**Rule applied as written:** raw stays - conc remains a printed flag.

**What the table says, and no more.** At H = 6 on the all-window rows
(MID n = 4,332; FWD n = 1,035) trim90 sits +0.004 (MID) and +0.003 (FWD)
above raw with both paired intervals including zero (−0.001..+0.009 and
−0.011..+0.016); med90 sits −0.008 (MID) and −0.012 (FWD) below raw, both
intervals including zero. Neither variant meets the rule. At H = 1 (reported
only) trim90 is indistinguishable from raw (+0.001 / −0.006) and med90 is
worse for MID (−0.013, interval −0.023..−0.003, excluding zero) and −0.015
for FWD (including zero). Per training window at H = 6, trim90 is above raw
in seven of ten cells by 0.005–0.021 and below in the two small early FWD
cells (GW4–7 −0.073 on n = 127, GW8–11 −0.021 on n = 141); med90 is mixed,
with one large positive cell (GW12–19 FWD +0.094, n = 283) and negatives
elsewhere. The pooled paired difference was the pre-registered statistic; the
cells are context.

**What acts:** nothing. MID/FWD ordering stays P(start) × fixtures, then raw
xGI/90; `conc`, `trim90` and `med90` stay printed beside it for a human eye.
A flagged `conc` is not a discount the data supports: removing a player's
best game neither helps nor hurts the ordering at H = 6 at this sample size,
and taking his median hurts it slightly. As pre-registered, a double
gameweek is one row and so one "game"; the harness is `f96643c`, unchanged
by the run.

---

## 2026-09-24 — item G: every wildcard draft carries its boost-week verdict (`fa4b0a4`)

When `--section wildcard` prints a squad it now appends the existing
`bench_boost` screen for that fifteen — `sec_bench_boost(d, horizon, ids)`
on the drafted ids, unchanged: the same six weeks (GW6–11 from a GW5
export), the same two labelled numbers per week (XI from this 15 v the best
XI the same budget buys around a fodder bench) and the GK/DEF at FDR 4+
count. No new logic; a `--section bench_boost --squad <ids>` call on the
drafted ids prints the same block byte for byte (tested). One line leads it
in so the reader knows whose fifteen it is. Note the screen's own "XI from
this 15" line still picks its XI with `_best_xi` — the existing screen's
logic, left as it is; review D restricted the wildcard's XI, not this screen.

**Live, GW5 export, the draft of item 4c:** all fifteen project in every
week (blanks 0, flagged 0); GK/DEF at FDR 4+ run 2, 4, 3, 1, 1, 2 for
GW6–11; the fifteen's XI against the fodder-bench alternative runs
55.6/57.1, 54.4/55.5, 53.2/54.7, 55.7/56.6, 56.4/58.8, 54.4/57.0 — the
bench spend costs 0.9–2.6 points a week against the boost week's gain of the
four bench projections (roughly 13–14 points), as the item 3 screen was built
to show.

**Verified:** 1 test, suite **207 → 208** — the appended block equals a
direct `sec_bench_boost` call on the drafted ids (which differ from my
current 15 in the fixture), carries all six weeks, the FDR 4+ count and both
labelled numbers, and follows the squad. Two test helpers now stop at the
appended block. 4 mutations each red — the call dropped, the screen called on my current 15 instead of the draft, called on the XI only, called for one week. `bench_boost`, `squad` and `eo`
byte-identical; the draft byte-identical up to the appended block;
GW6 regenerated from the same export under both codes: 1,046 of 1,046 rows identical on source, event, player and predicted.

---

## 2026-10-05 — item J: the nightly run moves to GitHub Actions (`a7bead8`, data `09f6af6`)

The local scheduled run left no log for 28 Sep or 2–4 Oct. The nightly path
is now a workflow; `fpl_run.bat` stays as the manual local path, unchanged.

**New pieces.**

- **`.github/workflows/nightly.yml`** — `cron: "40 21 * * *"` (21:40 UTC =
  23:40 Prague in CEST, 22:40 in CET) plus `workflow_dispatch`;
  `ubuntu-latest`, `setup-python` 3.14 (the local version),
  `pip install -r requirements.txt`, then `python fpl_nightly.py`; a final
  step with `if: always()` commits `projection_log.csv`, `fpl.sqlite`,
  `exports/`, `logs/`, `reports/` as `nightly <date> [skip ci]` and pushes.
  `permissions: contents: write`; one run at a time. No secrets.
- **`fpl_nightly.py`** — the steps of `fpl_run.bat` in the same order, on any
  platform: tests → sync → record own/xg/minutes/bottomup → report, the same
  status-line rules, the red-suite gate on `--record` kept. Differences, all
  deliberate: no Windows paths; no Drive ship, no outbox, no database backup
  (git history is the archive); the dated export goes to `exports/` and the
  run log to `logs/`; **any** failure — tests, sync, a record, the report, the
  archive — exits 1 so the run goes red and GitHub sends mail (the batch file
  exits 1 only for a failed record or report). A runner starts from a fresh
  checkout, so step 0 restores the working `fpl_export_gwN.json` from the
  newest dated copy per gameweek in `exports/`: `--diff` finds the previous
  gameweek and a failed sync falls back to yesterday's data, as the local
  folder does for the batch file.
- **`fpl_sync.py`** — every request carries a browser-style User-Agent and
  gets **three retries with doubling backoff** (2, 4, 8 s; it was two retries
  at a flat 2 s). A request that never succeeds is counted, the sync saves
  what it fetched, and `main()` then exits non-zero (`SYNC INCOMPLETE: n
  request(s) …`); before, a partial sync exited 0. No local log since
  6 Sep contains a failed request, so this changes no past run.
- **`requirements.txt`** — comments only: standard library only, and a test
  fails if a package line appears. `pip install -r` on it exits 0.
- **`.gitattributes`, `.gitignore`** — two writers on two platforms:
  `projection_log.csv text eol=crlf` (the csv module writes CRLF everywhere;
  LF in the repository, CRLF in every checkout, so neither writer rewrites
  every line), `fpl.sqlite binary`; the root export pattern is anchored
  (`/fpl_export_gw*.json` — unanchored it would have ignored `exports/` too);
  `fpl.sqlite` and `reports/` are no longer ignored; the batch file's own run
  logs (`reports/run_*.log`) stay local.

**Endpoints and secrets.** `fpl_sync.py` calls eight paths, all public, none
needing a login cookie: `bootstrap-static/`, `fixtures/`, `event/{gw}/live/`,
`element-summary/{id}/` (only with `--history`),
`leagues-classic/{league}/standings/`, `entry/{id}/history/`,
`entry/{id}/transfers/`, `entry/{id}/event/{gw}/picks/`. `my-team` and `me`
are not used. A test pins the set, so a new endpoint has to be looked at
before it reaches the runner.

**The database.** `fpl.sqlite` is 1.32 MB (1,323,008 bytes; 0.43 MB
gzipped) — under the 20 MB line, so it is **committed**, by the runner each
night. It holds the only copy of `price_history` (16,543 rows, ~662 a day,
~29 KB a day), which the API cannot give back, so neither a rebuild per run
nor `actions/cache` (evicted after 7 unused days, not durable) may hold it.
At that rate it reaches ~8 MB by GW38; git keeps a version per night, at
worst ~350 MB of history over the season before GitHub's delta packing.
`projection_log.csv` never depends on it: `fpl_edge.py` does not import
sqlite and records from the export alone (tested with no database present).

**Seeded so the first runner night is not a cold start:** `fpl.sqlite` and
`projection_log.csv` as written by tonight's 19:18 local run; `exports/` with
the fourteen dated exports that exist (GW3 of 11 Sep, GW4 of 17 Sep, the
twelve GW5 copies of 20 Sep–5 Oct from `archive/`); the existing report
texts in `reports/` (they would otherwise collide with the runner's files of
the same name).

**Both paths write identical files — proved on one run.** Tonight's real
export, the same starting log, each path in its own folder: the batch file
and `fpl_nightly.py` wrote the same 2,555 log rows on every column but
`made_at` (982 for GW6: 259/241/241/241), a byte-identical report (28,896
bytes) and the same dated export — and all three equal tonight's real 19:18
run. A Windows-only test repeats this on a synthetic export. Separately, a
folder holding exactly what the repository holds (no working export, no
ignored file) ran `fpl_nightly.py` end to end with the real suite and a real
sync: 3 exports restored, 228 tests, 0 retries, 4 × RECORD OK, exit 0, 28 s.

**Not verified, and it cannot be from here:** the repository has no GitHub
remote and this machine has no Linux, so the suite has not run on
`ubuntu-latest` and nobody yet knows whether the FPL API answers a GitHub
runner. The three Windows-only test classes were already guarded; the rest
was audited, not executed. The first manual dispatch after the push answers
both. Until it is green the local scheduled task should stay on.

**Verified:** 20 tests, suite **208 → 228** — the User-Agent is a browser's;
two failures then success back off 2 s then 4 s; a dead request gets three
retries (2, 4, 8 s) and is counted; a partial sync still exports and exits
non-zero, a clean one exits 0; the endpoint set is the public eight; the
driver's clean run, a silent record crash, red tests blocking the record but
not the report, a failed sync, a failed report, the restore of the newest
dated export per gameweek without overwriting, no export anywhere, the log
appended on a second run, the real record and report with no database in the
folder, the batch-file parity; the workflow's schedule, steps, commit-back and
the ignore/attribute/requirements rules as text. 29 mutations each red — five in fpl_sync.py (script User-Agent, two retries, flat wait, a failed request not counted, a partial sync exiting 0), thirteen in fpl_nightly.py (the gate removed, red tests not a failure, a failed sync, record or report not red, a silent crash unreported, exports not restored, restore overwriting, restore taking the oldest copy, the export not archived, a missing export not red, the log replaced, the Drive ship step back), seven in the workflow (cron moved, no manual dispatch, [skip ci] dropped, commit only on success, the database not committed, requirements not installed, the batch file run instead), four in the repository rules (database ignored again, export pattern unanchored, log line endings unpinned, a package in requirements.txt). One survived the first round: the ship step called with an empty list is invisible on a machine with Drive mounted, so the test now asserts the ship and backup functions are never called.

---

## 2026-10-05 21:50 UTC — item J: the first runner run; the two unverified points are answered (`a6e425a`)

- **Remote.** Pushed to the private repository `borisdanihel-dev/FPL` at
  17:55 UTC, at Boris's request, with a deploy key that can write to that
  repository only (`core.sshCommand` is set in this checkout alone). The
  repository returns 404 without credentials.
- **Registration.** The Actions tab listed no workflow after the first push.
  It was listed by 19:11 UTC, after an empty commit (`5b4800c`, 19:05) and a
  one-comment change to the workflow file (`a4fd003`, 19:09); which of the two
  did it is not known. GitHub had an Actions incident from 14:47 to 17:56 UTC
  and another from 19:11.
- **Manual run #1 (19:11 UTC) failed on GitHub's side** after fifteen minutes
  in the queue — "The job was not acquired by Runner of type hosted", "Internal
  server error". No step ran; it says nothing about this project.
- **The scheduled run was green.** Cron 21:40 UTC, started 21:49:59 UTC.
  Python 3.14.7 on `ubuntu-latest`; three working exports restored; **228
  tests, OK, 11 skipped** — the eight that reproduce a Windows file lock and
  the three that run the batch file, none failed; **the FPL API answered every
  request first time** (no retry, no failure); RECORD OK 259 / 241 / 241 / 241;
  report; dated export; committed back as `a6e425a` `nightly 2026-10-05
  [skip ci]` by `github-actions[bot]`.
- **Identical across platforms.** The runner's 982 GW6 forecasts equal the
  local 19:18 run's on every prediction (982 of 982), and the commit's diff of
  `projection_log.csv` is exactly those 982 rows — no line-ending churn under
  `.gitattributes`.
- **Still open:** the local scheduled task is enabled, so there are two
  nightly writers until Boris disables it. Its runs leave uncommitted changes
  to `projection_log.csv`, `fpl.sqlite` and the day's report in this checkout,
  which have to be discarded before the runner's next commit can be pulled.

---

## 2026-10-07 — item L: `watchlist.txt` and the nightly watch file (`7dfd4d7`)

A chat-sized digest of a few players, written every night by the runner.

- **`watchlist.txt`** in the repository: one FPL player id per line, `#`
  comments; seeded with 109 82 334 8 230 229 173 12 427 542 183 290 411 249
  106 124 4 379 — the item 4c draft's fifteen plus Mbeumo, Groß, Gabriel and
  Isak, named in comments. A line that is not an id is an error, not a
  silent skip.
- **`fpl_nightly.py`** writes `reports/watch_<UTC date>.txt` after the record
  step and before the report (`python fpl_edge.py --watch watchlist.txt
  --out …`); the workflow commits it with the rest. No `watchlist.txt` →
  "WATCH skipped", not red; a failed watch step → red, the report still
  built. `fpl_run.bat` is untouched.
- **The file:** one line per watched id — id, name, team, position, price,
  status, chance, the four forecasts recorded in `projection_log.csv` for the
  next event (own / xg / bottomup / minutes — the point-in-time rows, never
  recomputed), that event's fixture (opponent, H/A, FDR; a double shows both,
  a blank says BLANK), the news (first 60 characters) — then the top 12 per
  position by the recorded own forecast, same columns. A player with no
  recorded forecast reads `-`; an unknown id reads `(not in export)`.
- **Under 15 KB:** the news column shrinks to 24 characters and then to
  nothing if the file would exceed 15,000 bytes; if it still would, lines are
  dropped and the last line says how many. Tonight's file is 5,644 bytes.

**Live, GW6 (6 Oct export and forecasts):** 17 of the 18 carry all four
forecasts; Isak (379) reads status `d`, chance 75, "Thigh injury - 75% chance
of playing" and no forecast — he is outside the recording gate — which is why
he left the FWD shortlist on 6 Oct. Rudoni reads chance 100: the API's
"confirmed fit" note, printed as the data gives it.

**Verified:** 9 tests, suite **228 → 237** — the watchlist parses ids and
refuses junk, the repository's seed is pinned; the rows carry the recorded
forecasts, the fixture (single, double, blank), status, chance and the news
whitespace-normalised, with the line cut at 60 and `-` where nothing was
recorded; the top twelve per position equal an independent sort of the log;
the file stays under 15 KB when flooded with 360 lines and says how many it
dropped; the CLI writes the file from the log, refuses a bad watchlist and
`--watch` without `--out`; the runner writes it after the record and before
the report, skips it without a watchlist, and goes red on a failure.
16 mutations each red — news not cut at 60, the top list ranked by xg, top fifteen, the size guard off, forecasts read for the played gameweek, own and xg swapped, the fixture dropped, comments not stripped, a junk line silently skipped, a missing forecast printed as 0, --watch ignoring projection_log.csv, the watch step before the record, after the report, its failure not red, never running, a missing watchlist red. One mutant survived the first round: the CLI test had not checked that the file carries the recorded values, and now does. Recording path unchanged: GW6 regenerated from the same export under both codes: 978 of 978 rows identical on source, event, player and predicted.

---

## 2026-10-15 — item N: the Free Hit screen (`2552b4b`)

`--section free_hit`, in the nightly report by default and as a block in the
watch file. For each upcoming gameweek (six): the best legal one-week XI the
team value buys, our own best XI, the gap, and the FH-candidate flag.

**Definitions, as frozen by the item text** (the phrase "the frozen one-week
metric" is not defined anywhere earlier in the repository, so the item's own
parenthesis is the definition):

- **Metric:** `own` as recorded in `projection_log.csv` for that gameweek
  where it exists, else bottomup — the full model, all terms
  (`project_reliability`, the recorded `bottomup` definition, tested equal to
  the recorded rows) — summed over the week's fixtures; a blank scores 0. The
  log records one week ahead, so in practice **the first week is `own` and
  the other five are bottomup**: the gap is in one unit within a week, in two
  different units across weeks.
- **FH XI:** the best legal fifteen within the team value (the API's value,
  bank included — item A): an XI of any legal formation (DEF 3–5, MID 2–5,
  FWD 1–3) from the usual gate (status `a`, 45+ minutes in the last four),
  plus a bench of the cheapest status-`a` players (lowest metric first,
  distinct clubs), set aside before the XI is chosen; at most 3 per club
  across the fifteen. Only the XI scores.
- **Ours:** the best XI from our current fifteen by the same metric, any
  formation (`_best_xi`), no gate.
- **Flag:** `FH candidate` when the gap exceeds 8.0, or when 3 or more of our
  best XI for that week are not status `a` (today's status, applied to every
  week).

**Solver — exact for the XI given that bench.** The repository's builder
(`_build_squad`, greedy by value per million plus single swaps) is a
heuristic and ignores the bench's clubs, which an 8-point threshold cannot
sit on. New: per position a 0/1 knapsack over cost in tenths gives the
Pareto frontier of choosing exactly k players; the frontiers combine per
formation into the club-free optimum; branch and bound on the club limit
(a node whose optimum puts too many of one club in the fifteen branches on
which of them to drop) gives the legal optimum. Players are pruned only when
dominated (cheaper or equal, metric higher or equal) by players from enough
distinct clubs that a free swap always exists — exact under the limit. A
node limit (3,000) is a safety valve; hitting it is printed. Live, every
week is proven optimal, the largest search 342 nodes; the whole screen takes
0.2 s.

**Live, GW6 export (14 Oct), GW7–12, budget £100.0m** (`reports/free_hit_gw6.txt`):

```
  GW   metric      FH XI   ours    gap  not a   shape FH / ours   flag
  GW7  own          47.3   35.5  +11.8      0   5-4-1 / 5-3-2     FH candidate (gap > 8)
  GW8  bottomup     55.9   53.5   +2.4      0   5-4-1 / 4-4-2
  GW9  bottomup     56.0   54.5   +1.5      0   5-4-1 / 4-4-2
  GW10 bottomup     57.9   55.9   +2.0      0   5-4-1 / 5-3-2
  GW11 bottomup     57.8   54.5   +3.3      0   5-4-1 / 5-3-2
  GW12 bottomup     57.8   54.4   +3.4      0   5-4-1 / 5-3-2

  GW7 FH XI (5-4-1, £91.8m, flagged):
    A.Becker; De Cuyper, Vuskovic, Guéhi, Van Hecke, Dasilva; Groß, Semenyo, Barnes, Cunha; Haaland
    bench Forster, Burrowes, Kusi-Asare, Mheuka
```

**Reading GW7, the only flag.** By the rule GW7 is a Free Hit candidate:
own says the best one-week XI scores 47.3 to our 35.5. Three facts sit beside
it. Live, `own` is the best-calibrated source (GW4–6: rho +0.343 ± 0.069,
MAE 2.20 against the constant's 2.39, beating it every week), so the metric
is the right one to trust for a week. But our fifteen was drafted on the
frozen three-layer ordering, not on `own`: our fifteen sums 44.2 under `own`
and 69.6 under bottomup, and `own` ranks the recorded 285 only +0.81 with
bottomup — so part of the gap is the two models disagreeing about who is
good, which a Free Hit on `own` would exploit for one week. And `own`'s
projections are nearly flat in price: the FH XI leaves £8.2m unspent. The
five bottomup weeks run +1.5 to +3.4, each with a 5-4-1 FH XI — the DEF
over-spread choosing the formation, as the section's own note warns. No
decision here: the flag is the frozen rule's output, and GW7 is planned as
the Triple Captain week.

**Verified:** 9 tests, suite **237 → 246** — the metric is `own` where
recorded and bottomup elsewhere (a doubtful player without `own`, the later
weeks, a blank at 0), and the computed bottomup equals the recorded rows;
the solver equals brute force in all sixteen random worlds, feasible and
not, with at least four where the club limit binds; pruning never changes
the answer in four larger twenty-club worlds; every week's fifteen is legal
(2/5/5/3, within budget, at most 3 per club counting the bench, XI from the
gate, the cheapest bench); a doubtful player and one under 45 minutes, each
given a recorded own of 30, stay out of the XI though the solver would take
both with the gate open; one club rigged to top every list gets exactly
3, one of them the bench keeper; the gap is FH minus ours by the same
metric; the flags at 8.0 and 8.01, at 2 and 3 not `a`, a fifteen that blanks
and three doubtful starters counted exactly; the table in the section, in the watch file and
in the nightly report written by `main`. 21 mutations each red — own ignored, no bottomup fallback, five weeks instead of six, the club limit ignored, the bench's clubs not counted, the bench's cost not deducted, club-free pruning, one formation only, branching on one member of the club, the dearest bench, injured players admitted, the minutes gate dropped, the gap's sign flipped, a gap of exactly 8 flagged, threshold 9, counting players who are status a, needing four not three, our XI from our worst players, the section left out of the nightly report, the watch block dropped. Three survived the first round - nothing put an attractive player outside the gate in front of the solver, and nothing pinned the exact count - and the gate test and an exact count were added. GW7 regenerated from the same export under both codes: 1,071 of 1,071 rows identical on source, event, player and predicted; the
nightly report is byte-identical apart from the new 1,808-byte section.

---

## 2026-10-17 — Step 0 (item S0): work-item protocol, verifier, small fixes (`037b7dd`, `5828d1e`)

Before Step 0, one docs-only commit (`07d10a1`, "docs: repo moved to
C:\GIT\FPL; branch is master"): the repo's path in `BUILD_PLAN.md` (A1),
`FPL_PLAN.md` and `CLAUDE_fable chat.md`; `main` → `master` in Step 1 and the
worktree at `C:\GIT\FPL-data`; `CLAUDE.md` names GitHub Actions `nightly`
(21:40 UTC) as the only nightly writer, `fpl_run.bat` and the `FPL_SYnc` task
as retired, `git pull` before any local session, and "read it on GitHub, or
copy it first" for `projection_log.csv`. `fpl_ship.py` and `fpl_run.bat` are
unchanged: their `G:\My Drive` path matters only for the retired local batch.
246 tests before and after.

**Protocol (`037b7dd`).** `.claude/agents/backtest-verifier.md`, byte-identical
to the plan's block; `prereg/README.md` and `prereg/TEMPLATE.md` (the fields
Step 0 lists, plus acceptance tests for descriptive and data-pipeline items);
`worklog/`; a "Work-item protocol" section in `CLAUDE.md` with the plan's
standing rules. `prereg/S0.md` was committed with them, before any S0 code.

**(a) watchlist (`5828d1e`).** E.Le Fée (542) out; João Pedro in — id **165**
(CHE, FWD, £7.8m), looked up by web_name and team in the 16 Oct export — in
the same place; De Cuyper (115, BHA, DEF) added at the end. The test that pins
the repository's watchlist pins the new list.

**(b) bench audit (`5828d1e`).** The "perfect-XI gain" counted only the best
bench outfielder for the worst XI outfielder; it now adds the keeper swap —
the bench keeper for the starting keeper, when he scored more — and prints it
(`keeper <name> +n`; `-` when a squad has no bench keeper). GW6, 16 Oct
export, our line was `perfect-XI gain +5` and is now:

```
>> 1. FC Kiripolcz        bench= 13  best benched Rudoni      ( 7)  worst XI E.Le Fée    ( 2)  keeper Verbruggen  +7   perfect-XI gain +12
```

Verified: 4 tests, suite **246 → 250**, all four red before the fix and
green after; 6 mutations each red — the keeper swap left out of the total, a
worse bench keeper subtracting, the starting keeper named, the keeper taken
off the bench, E.Le Fée back in the watchlist, De Cuyper dropped. Recording
path unchanged: 1,050 of 1,050 GW7 rows identical under both codes (my run, deadline guard moved for both); the verifier, with the clock frozen at the 16 Oct nightly's own made_at, regenerated a log byte-identical to the committed projection_log.csv under both codes — GW7's deadline (10:00 UTC today) had passed, so
the deadline guard was moved identically for both codes to compare the
computation.

**Verifier smoke test (Step 0.6).** On a scratch branch, `prereg/SMOKE.md`
then `toy_eval.py`, which ranks gameweek g by gameweek g's own points (mean
per-gameweek Spearman 1.000000 over GW2–38). The verifier (run as a general-purpose agent following `.claude/agents/backtest-verifier.md`; the named agent loads only in a session started in `C:\GIT\FPL`) gave **FAIL, check 1 failing**, as Step 0.6 requires — feature and target the same object, all 29,065 feature rows after deadline(g) — and also failed checks 4 and 6 (no bootstrap, no tests). Its leak probe fell only to 0.708, not toward zero: whole-population points are autocorrelated, so the probe as worded cannot confirm itself on that filter. `worklog/verify_SMOKE.md`. The branch was
deleted unmerged. The verifier on S0 itself: **PASS** — prereg order, checks 1, 2, 5, 6, 7 and the six acceptance tests (`worklog/verify_S0.md`); it notes that the bench audit ignores automatic substitutions (pre-existing, not hit in GW6). Report: `worklog/cc_2026-10-17_S0.md`.

---

## 2026-10-17 — S0b: rulings on the S0 report (`7e695c1` prereg, `01b67a3`)

**Verifier check 1 amended**, identically in `.claude/agents/backtest-verifier.md`
and the "Verifier agent" block of `BUILD_PLAN.md` (still byte-identical: 2,640
bytes, sha256 `e4cfc97d…`). The old check (shift the target one gameweek and
expect the metric to collapse toward zero) could not confirm itself. On the S0
smoke test the shifted score fell from 1.000 only to 0.708, because across the
whole population non-playing players score 0 week after week. Check 1 is now a
point-in-time leak check for any item that produces a forecast, feature or
evaluation metric:

- **1a (decides):** a truncation test at the earliest, middle and latest
  gameweeks evaluated.
- **1b (decides):** a timestamp audit of every input row.
- **1c (warns only):** a shift probe among players with 60+ minutes in both g
  and g+1. Only 1a and 1b clear a 1c WARN.

1c's thresholds come from the measured bound in "2026-09-14 — the ceiling on
the starters question, measured":

- adjacent-week Spearman among starters +0.023, ceiling ≈ 0.15;
- the fixture-dependent term adds ~0.02–0.06.

So 1c warns above 0.25 unshifted, or when unshifted minus shifted exceeds 0.10.
This is a rule for the verifier, not a change to any frozen model definition.

**Smoke test rerun (SMOKE2), with the native `backtest-verifier` agent** (S0b
ruling 1: the native agent for every verifier run from now on).

- **Setup.** Scratch branch `scratch/verifier-smoke2`: `prereg/SMOKE2.md`
  (`4a7c469`), then the same toy as S0, `feature = pts[g]` (`f66ba8c`). Never
  pushed; deleted.
- **Verdict FAIL**, as required:
  - **1a FAIL:** at GW2, GW20 and GW38, none of the 705, 790 and 841 feature
    values can be rebuilt from rows with round < g.
  - **1b FAIL:** 29,057 of 29,057 source rows are dated after deadline(g).
  - **1c WARN**, not cleared.
- **Measured on 1c's filter** (60+ minutes in both g and g+1, g = 2..37, 5,669
  pooled pairs): unshifted 1.000000, shifted 0.024165 (90% CI
  −0.002788..0.050639). The probe now collapses. The shifted value is
  consistent with the 2026-09-14 adjacent-week figure (+0.023, n = 5,839 over
  37 week-pairs), here from an independent computation over 36 pairs.
- **Also failed** checks 4 (no bootstrap; the threshold is never applied) and
  6 (no test covers the toy), as in S0.
- **The agent's definition.** This session loaded it before `01b67a3`, so the
  launch prompt pointed the agent to the file on disk. It reports applying the
  amended check 1 from there. Sessions started from now on load it directly.

`worklog/verify_SMOKE2.md`.

**Verifier write guard** added to the work-item protocol in `CLAUDE.md` and to
Part B of `BUILD_PLAN.md`. After the SMOKE2 run:

- `git status` showed only `?? worklog/verify_SMOKE2.md`;
- `git diff` was empty;
- HEAD, the worktree list, branches, stash and local config were unchanged.

**`CLAUDE.md`:** the line "Standard library only. No pip, no third-party
dependencies." is deleted. The runner-stdlib / `tools/` rule in the
work-item protocol is the only stdlib rule. `requirements.txt`'s comment still
quotes the old wording; it is left as is, because the rule it enforces (the
runner installs nothing) still holds.

**`FPL_PLAN.md`:** one line added at the top ("Historical (written after GW3).
Superseded by BUILD_PLAN.md. …"). Nothing else changed.

**`BUILD_PLAN.md` Step 2:** new item 10, "Bench audit respects automatic
substitutions". The verifier step is now 11. Measured for it: the 16 Oct GW6
export has no `automatic_subs` field (0 occurrences), and `fpl_sync.py` does not
fetch one. Step 2 must therefore add it to the sync or apply FPL's auto-sub
rules itself.

**Push setup (this clone's `.git/config` only; not in the repository):**

- origin `git@github.com:borisdanihel-dev/FPL.git`;
- `core.sshCommand` `ssh -i C:/Users/Boris/.ssh/fpl_deploy_ed25519 -o
  IdentitiesOnly=yes`, as in the old folder.

The global config checksum is the same before and after. `git ls-remote
origin` and a dry-run push both succeeded.

**Tests:** 250 before and after, green. No `.py` file changed on `master`.

**Verifier on S0b: PASS** (`worklog/verify_S0b.md`): prereg order, checks 1, 2,
5, 6 and 7, and all eight acceptance tests. It reproduced every SMOKE2 figure
independently. Its one gap: no test pins the agent file to the BUILD_PLAN
block (a one-word mutant of the agent file leaves the suite green). Write guard
after the run: `git status` showed only `?? worklog/verify_S0b.md`; `git diff`
empty; the state snapshot was identical. Report: `worklog/cc_2026-10-17_S0b.md`.

---

## 2026-10-17 — S0c: the chat's ruling S0c (`4dca2b5` prereg, `76d939b`)

Protocol, docs and tests only. The ruling is pasted verbatim into
`prereg/S0c.md` — the first prereg made that way.

- **Verifier independence.** "Never read session transcripts or chat logs.
  The rulings you check are the verbatim text in prereg/<item>.md; …" added,
  identically, to `.claude/agents/backtest-verifier.md` and the `BUILD_PLAN.md`
  block. Still byte-identical as git stores them: 2,811 bytes, sha256
  `1742bb23…`.
- **New test** `VerifierAgent.test_the_plan_block_is_the_agent_file` closes
  the gap the S0b verifier found (a one-word mutant of the agent file left the
  suite green). Measured in a scratch copy: one word changed in the agent file
  → red; restored → green; one word in the plan block → red; a CRLF-only
  rewrite → green (it compares LF bytes, as git stores them). Two more tests
  pin the independence sentence and the `requirements.txt` quote; both were red
  before the doc edits.
- **`requirements.txt`** quotes the current rule ("Runner code is Python
  standard library only; optional local tools under tools/ have their own
  requirements"), replacing the stale `"stdlib only, no pip"` noted in S0b.
- **Work-item protocol** (`CLAUDE.md`, `BUILD_PLAN.md` Part B): rulings go
  verbatim into the prereg before any code; every verifier launch starts with
  the read-from-disk sentence. Part B step 1: use the current session; resume
  a fresh one from `worklog/SESSION_STATE.md` (new).
- **`CLAUDE.md`:** new section "Session operating mode", a–g word for word.
- **`BUILD_PLAN.md` Step 2 item 10:** data source = `automatic_subs` from the
  picks response the sync already fetches. **Correction to the S0b entry**
  ("`fpl_sync.py` does not fetch one"): it does fetch it —
  `fpl_sync.py:321` requests `entry/{eid}/event/{gw}/picks/`, and a read-only
  GET of entry 3073318 GW6 returned the keys `active_chip`, `automatic_subs`,
  `entry_history`, `picks` — but it stores everything except
  `automatic_subs`. The 16 Oct export still has 0 occurrences.
- **Runner freeze (9d):** not active; next deadline GW8 2026-10-23T17:30Z
  (from `fpl.sqlite` `events`; the export has no `deadline_time` field).

**Tests:** 250 → 253, green. Recording path unchanged: the verifier
regenerated all four sources at `01d6d0f` and `76d939b` with the clock frozen
(2026-10-17T09:00Z) and got byte-identical logs (sha256 `e88a5e5e…`), GW7
within 1e-9 of the nightly's committed rows.

**Verifier on S0c: PASS** (`worklog/verify_S0c.md`), launched natively with
the read-from-disk sentence; no WARN. Write guard: `git status` showed only
`?? worklog/verify_S0c.md`, `git diff` empty, state snapshot identical.
Report: `worklog/cc_2026-10-17_S0c.md`.

---

## 2026-10-17 — S1: Part 0 done; D1 built and rehearsed, stopped before the migration (ruling point 8)

`3318b08` prereg (ruling verbatim, every template row filled), `53383fd` Part 0.

**Part 0 (docs):**
- 9d's deadline source is now `events.deadline_time` in `fpl.sqlite`.
- "One step per session" is replaced in `CLAUDE.md` and in the `BUILD_PLAN.md`
  standing rules by "One item at a time: stop after each item is pushed and
  wait for Boris (Session operating mode a)." The whole rule is replaced,
  including its old second sentence.
- `prereg/README.md` gains the ruling-only prereg rule.

**D1, not pushed.** It sits on the local branch `scratch/s1-wip` (`ca8821c`).
`master`, the workflow and the nightly are unchanged. Why it stopped: the proof
dispatch needs Boris (no `gh` here), gitleaks needs a download permission, and
two decisions were not covered by the plan, all before 23:00 Prague.

**Built:**
- `fpl_gate.py`: the integrity gate, the `prices.sql` dump and the
  staged-secret scan.
- `fpl_publish.py`: commits to `data`, with fetch + rebase + push and 3
  retries with jitter, never forced.
- `fpl_prepush.py`: the hook.
- `fpl_nightly.py`: code and data apart (`FPL_DATA_DIR`) and `.json.gz`
  exports.
- `fpl_sync.py`: logs the API path, never the full request URL.
- The workflow: the `data` checkout, the publish step, the Sunday backup to
  releases with the last 8 kept, `permissions: {}` with `contents: write` on
  the one job, and concurrency group `nightly-data`.
- `master`'s `.gitignore`.
- `tools/migrate_data_branch.py`.

**Measured:**
- **Tests:** 253 → 281 on the branch, green.
- **Mutations:** each one red, then green when restored. Gate 9/9 (one
  needed a new test: a database that reads fine but fails `integrity_check`,
  made by pointing an index at the wrong column). Pre-push 6/6, publish 7/7,
  sync URL logging 1/1.
- **Rehearsal migration from `53383fd`:** 99 files moved with identical git
  blobs, identical sha256 of the stored bytes and identical sha256 of the
  checked-out bytes. 13 tables with identical row counts (`price_history`
  24,547). `projection_log.csv` 3,624 rows. `integrity_check` ok before and
  after.
- **Rehearsal nightly:** code and data apart, live sync, exit 0 in 47 s, 280
  tests with 0 skips.
- **Rehearsal publish:** `price_history` 24,547 → 25,214 rows (+667, one
  night). A single commit of 7 files went to a scratch remote. Nothing outside
  the data folder changed.
- **Full dump:** 2.0 MB, about 34,000 lines, 0.08 s.

**Ruling point 5:** `--record` replaces by (source, gameweek)
(`test_rerun_replaces_rather_than_duplicates`), so a same-day dispatch adds no
rows.

**Ruling point 7:** the raw URL on today's path (`master`) returned HTTP 200
without sign-in. The `data` path is confirmed after the migration.

Report: `worklog/cc_2026-10-17_S1.md`. Verifier: not yet run; it runs after the
migration.

---

## 2026-10-17/18 — S1 done: data safety (D1); generated data moves to the `data` branch

**Rulings.** `prereg/S1.md` holds them verbatim, each appended before the
changes it governs:
- the original (`3318b08`);
- Amendment 1 (`a2bd8ef`): key patterns, gate tables, `fpl.sql`, the hook,
  `FPL_DATA_DIR`, `secret-scan.yml`;
- Amendment 2 (`12fa064`): the pre-check findings, `--restore`, the
  projection-log gate, runtime fakes, the 9d wording and timing, the migration
  order, `force_backup`;
- Amendment 3 (`6fc54b8`): the gitleaks finding, masking, the weekly scan, the
  runner pin.

**What changed.**
- `fpl_gate.py`:
  - integrity check;
  - missing tables;
  - new tables only from `EXPECTED_TABLES`;
  - all 13 sync tables grow-only;
  - past-deadline forecasts frozen;
  - the full `fpl.sql` dump;
  - the staged-secret scan, `.gz`-aware and loud.
- `fpl_publish.py`: gate, add, scan, commit, then push to `data` with fetch +
  rebase + push and 3 retries with jitter, never forced.
- `fpl_prepush.py`: the hook. It allows deletions on master and runs by its
  full path, because worktrees share hooks.
- `fpl_nightly.py`:
  - code and data apart via `FPL_DATA_DIR`;
  - `.json.gz` exports, byte-stable;
  - `--restore`;
  - on one date the `.gz` beats the `.json`.
- `fpl_sync.py`: logs the API path only.
- `nightly.yml`:
  - the `data` checkout;
  - publish;
  - the Sunday or forced release backup (keeps 8);
  - least privilege;
  - concurrency `nightly-data`;
  - `runs-on: ubuntu-24.04`.
- `secret-scan.yml`: gitleaks-action pinned to a full SHA; push, a Sunday
  04:23 UTC full scan of all branches, and dispatch.
- `.gitleaksignore`: one exact fingerprint.
- `tools/migrate_data_branch.py`.
- `CLAUDE.md`: the data-branch section, the local commands, the 9d timing, the
  masking rule.

**Measured.**
- **Tests:** 253 → 308, green in CRLF, LF and against real data (0 skips).
- **Mutations:** every one red, then green when restored: gate 13, publish 7,
  pre-push 7, Amendment 2 10; the final verifier's 24.
- **Rehearsals:** four migration rehearsals against bare origins.
- **A bug found in rehearsal:** worktrees share the hook, so the
  toplevel-relative hook path broke every push from the data worktree. Fixed
  and test-pinned.
- **Recording path unchanged:** frozen-time logs are byte-identical between
  the old and new layouts, and match the dispatch's rows (|Δ| = 0).

**Migration, 17 Oct 21:58–21:59 UTC,** after "nightly 2026-10-17" (`26f543a`)
landed:
- tag `pre-data-branch` on `26f543a`;
- code commit `dddcb92`, blob-identical to the pre-checked branch, not a
  merge;
- orphan `data` `eeeede6`: 103 files with the same blobs and sha256; all 13
  table counts identical (`price_history` 25,214); 4,679 log rows;
  `integrity_check` ok before and after;
- migration commit `57abbf1`, 103 deletions only.

**Proof dispatch** (run 39073502058, `force_backup` ticked): green.
- One `data` commit (`e84bee6`), with `fpl.sql` (rebuilds row for row) and the
  `.json.gz`.
- Master untouched.
- 0 duplicate forecast keys, and every past-deadline row identical.
- Release `backup-2026-10-17` with both files, digests equal to the commit.
- The `data` raw URLs return HTTP 200 with no sign-in.

**gitleaks.**
- Push runs green.
- The full-history scans found one item: `generic-api-key` at
  `ea7acaa:worklog/verify_S1_pre.md:281`, value `f00d...`. It is the old test's
  hand-written dummy, quoted by the first pre-check; allowlisted by exact
  fingerprint (A3).
- The re-scan was green.

**Verifier:** pre-check 1 FAIL (F1–F3), pre-check 2 PASS, final **PASS**
(`worklog/verify_S1.md`). Write guard after each: only the verifier's file
changed. Report: `worklog/cc_2026-10-18_S1.md`.

---

## 2026-10-18 — S1-closing: verifier on Fable, model and effort rules, docs (`44358a0` prereg, `69b360d`)

**Verifier.** The agent file and the `BUILD_PLAN.md` block now say
`model: fable` and `effort: high`, plus the masking sentence. They are still
byte-identical (2,897 bytes). The fallback (decline credits; opus at effort
xhigh; the report names the model) is in `CLAUDE.md`. First run on Fable 5.1:
**PASS**, with no credit prompt (`worklog/verify_S1-closing.md`).

**`CLAUDE.md`:**
- Session operating mode item h: Opus 5.5; effort xhigh, high or medium by
  step type; Fable allowed for Steps 4, 7, 15, 16 and 17 if Boris switches.
- No manual nightly dispatch within 1 hour either side of a deadline.
- Line 9 now says the nightly output goes to `data`.

**Elsewhere:** `BUILD_PLAN.md` 1.6 says gitleaks runs in `secret-scan.yml`;
`secret-scan.yml` has `runs-on: ubuntu-24.04`. The local `scratch/s1-wip` is
deleted. `dddcb92` carries it 12/12 blob for blob, re-checked after the delete,
because the pre-delete check was broken by Git Bash path conversion.

**Measured:**
- Tests 308 → 309, identity test green.
- New tests red against the old files; one-word agent mutation red; the
  verifier's 7 mutations red.
- Frozen-time recording logs byte-identical (`69d3...`).
- The first scheduled secret scan (Sun 18 Oct, run 39098380500) succeeded,
  starting 04:48Z for the 04:23Z cron.

**Pending before Step 2:** the first scheduled nightly on the new layout
("nightly 2026-10-18", 21:40 UTC). Report: `worklog/cc_2026-10-18_S1-closing.md`.

---

## 2026-10-18 — S2 (Step 2, D2): built on `s2-wip`, pre-check PASS, merge pending (`9694334` prereg, `s2-wip` `04acd7d`)

**State.** All of Step 2 (points 1-10) is built on `s2-wip`, not on master.
Ruling S2 point 1 gates the merge on tonight's scheduled nightly on the S1
layout. Planned merge Mon 19 Oct as one byte-identical commit, then a proof
dispatch and the final verifier. Verifier pre-check: **PASS** on Fable 5.1,
effort high (`worklog/verify_S2_pre.md`).

**Measured:**
- Tests 309 → 355, green. The new tests against master's code give 16
  failures and 62 errors; the verifier's 31 one-line mutations are all red.
- Recording path, same inputs and frozen clock: `forecasts()` of the s2 log
  equals the master-code log row for row (4679 rows, `69d3...`). The s2 log
  begins with the committed blob byte for byte. `p1_eval.py` output is
  identical. The rehearsal data commit is `projection_log.csv` +1055 / −0.
- Rehearsal nightly and publish against a copy of `data`: exit 0, seven ALTER
  TABLE columns, `GATE OK ... 14 tables, frozen forecasts unchanged`.
  `PRICE DATES MISSING` found 4 real gaps (2026-09-28, 2026-10-02..04).
- **Rows that could not be backfilled (ruling 3):** `fetched_at_utc` stays
  NULL on 25,214 `price_history`, 3,883 `player_gw` and 42 `entry_gw` rows
  (29,139 in all); their fetch time was never recorded. `fixtures` is
  re-fetched nightly: 380/380 filled.
- **A9:** 15 of 15 selling prices match the Transfers page. The budget is
  £99.7m (bank + selling prices). The old `value` budget was £100.2m, £0.5m
  too high, in the wildcard, bench boost, Free Hit and upgrade screens.
- Step 2.6: doubles were already one row per (player, gameweek); per-fixture
  scoring needed no code. No fix, so not counted as one.

**Open for the chat:** four decisions in `worklog/cc_2026-10-18_S2.md`:
`made_at` as record time; `fetched_at_utc` coverage; the nightly missing-dates
warning; log growth (~15 MB a season).

---

## 2026-10-18 — S2 amendment 1: known price gaps, readers take the last snapshot before the deadline (`b1d691e` prereg, `9266f23` BUILD_PLAN, `s2-wip` `32d623c`)

**Done on `s2-wip`, still not on master.** Verifier: **PASS** on Fable 5.1,
effort high (`worklog/verify_S2_a1.md`).
- Point 1: `made_at` stays the record time; no change.
- Point 2: `BUILD_PLAN.md` Step 9 gives `fetched_at_utc` to `picks`,
  `transfers`, `chips`, `standings` and `player_history`. The new S2 table
  `automatic_subs` already has it: open for the chat.
- Point 3: `price_gaps_known.txt` lists 2026-09-28 and 2026-10-02..04. Reason:
  no sync ran; there is no log, export, report or price snapshot for those days.
  `PRICE DATES MISSING` warns only on an unlisted gap. An unreadable list
  warns every gap.
- Point 5: `forecasts(rows, d)` returns, per (event, player_id, source), the
  row with the latest `made_at` before `events.deadline_time`. Calibration,
  the Free Hit screen and the watch file use it, and a static test guards it.
  The frozen `p1_eval.py` reads the last line per player; the log is
  append-only in time order, checked nightly.

**Measured:**
- Tests 355 → 366, green; 0 skips with the data and a time zone.
- Of the new tests, 9 of 12 are red on `04acd7d`. My 12 mutations are all red;
  the verifier's are 11 of 12 red (the untested tie rule survived).
- Recording path: with a frozen clock, `04acd7d` and `32d623c` write
  byte-identical log, watch file, report, status and export. The new reader
  returns the master baseline log exactly: 4679 rows, same order.
- Calibration on the same data, master code against S2 code: the GW4–GW6
  numbers are identical to the last digit. The only difference is the list of
  unfinished GW7 fixtures (the Step 2.1 three-hour rule).
- GW7 is not settled; its last kickoff is 19 Oct 19:00Z. It has one snapshot
  per source, so its numbers cannot differ. The comparison itself runs once it
  settles.
- On the real price history, `PRICE DATES MISSING` now prints nothing.

---

## 2026-10-18 — S2 amendment 2: whole-snapshot reader, tie rule, dry-run dispatch (`adf3d32` prereg, `s2-wip` `08f29fb`, `data-dryrun` `705ac42`)

**Built on `s2-wip`; the merge to master follows in the next commits.**
Verifier pre-check: **PASS** on Fable 5.1, effort high (`worklog/verify_S2_a2.md`).
- Reader (points 3-4): `forecasts(rows, d)` returns, per (event, source),
  the whole last snapshot (one `made_at`) before `events.deadline_time`;
  the later row wins on a tie. `dropped_players()` counts players found only
  in an earlier snapshot, and `--section calibration` prints that count.
- Dry run (point 5):
  - dispatch input `dry_run`, default true;
  - one condition picks both the concurrency group (`nightly-dryrun`) and
    `FPL_DRY_RUN`, and the weekly backup is skipped on a dry run;
  - `fpl_publish.run_mode()`: any ref but master is dry; a scheduled run never is;
  - `push_dry()` force-pushes to `data-dryrun` only.

**Measured:**
- Tests 366 → 378, green bare, with the data and a time zone (0 skips), and
  under a dry-run environment.
- The 13 new tests are red on `32d623c`. Mutations: mine 15 of 15 red, the
  verifier's 16 of 16.
- Recording path: with a frozen clock, `32d623c` and `08f29fb` write
  byte-identical log, watch file, report, status and export.
- Calibration on the same data, master against `08f29fb`: GW4–GW6 identical
  to the last digit. The only additions are the Step 2.1 refusal wording and
  the count line ("none").
- **First dry run on GitHub** (`s2-wip`, 11:30 UTC, dry run 1 of 6 today):
  - 378 tests OK; the 11 skips are Windows-only;
  - the seven migrations; no `PRICE DATES MISSING`; four RECORD OK;
    `STUCK CHECK OK`.
- **Read back from `data-dryrun`:**
  - the log blob begins with `data`'s byte for byte (+1055 rows, 0 CR), and
    GW8 is read from the 18 Oct snapshot with the same 1055 keys;
  - the export has 38 deadlines and 105 selling prices; the budget is £99.7m;
  - the database only grew: the NULL counts are 25,214 / 3,883 / 42, and
    `automatic_subs` is new with 0 rows;
  - the gate, re-run on the dry content against `data`: `GATE OK`, identical
    `fpl.sql`;
  - no release was made, and `data` is unchanged at `e84bee6`.

**Pending:**
- the GW7 before/after comparison, after lockdown (point 1);
- the scheduled-only behaviour (point 8);
- the real dispatch after the merge.

---

## 2026-10-18 — S2 decisions: the force-push exception, the weekly backup (`d2cf781` prereg + CLAUDE.md, `s2-backup` `3ae739b`, `data-dryrun` `b4efd66`)

**Point 1:** `CLAUDE.md` item e names the one force-push exception, word for
word: the dry-run workflow force-pushes to `data-dryrun` only.

**Point 2:** the Weekly backup step now matches the ruling.
- A scheduled run backs up on Sundays only.
- A manual dispatch backs up only with `force_backup` ticked, on any day.
- The day's release is checked before the create and again after a failed
  one: "exists" is a skip line and exit 0; any other create failure is red.

The step merged in `9b4a462` backed up on a Sunday dispatch without
`force_backup`, and went red on a release made between the check and the create.

**Verifier pre-check:** **PASS** on Fable 5.1, effort high
(`worklog/verify_S2_backup.md`).

**Measured:**
- Tests 378 → 386: `BackupStep` runs the step's own script under bash with
  stand-ins for `gh` and `date`.
- On the merged step, 3 of those tests are red, plus the YAML pin.
- Mutations: mine 8 of 8 red; the verifier's 8 of 8 red.
- No Python runner file changed.
- **Dry run 2 of 6 today**, `s2-backup` on GitHub:
  - 386 tests OK, with all 8 `BackupStep` tests ok on Linux;
  - the log blob begins with `data`'s byte for byte (+1055 rows); the gate,
    re-run here, gives `GATE OK` and an identical `fpl.sql`;
  - no release was made, and `data` is still `e84bee6`.

---

## 2026-10-18 — S2 done: merged, proof dispatch, final verifier (`9b4a462`, `50abf60`; data `4af6abe`)

**Merges:**
- `9b4a462`: S2 with amendments 1 and 2, ten files blob-identical to `08f29fb`;
- `50abf60`: the backup fix, two files blob-identical to `3ae739b`.

The tags `pre-S2` (`1cddca9`) and `pre-S2-backup` (`2bee604`) mark master
before each merge. Both merges were before 21:00 UTC and outside the 9d windows.

**Final verifier:** **PASS** on Fable 5.1, effort high (`worklog/verify_S2.md`).

**Proof dispatch** (Boris, master, dry_run unticked) → `data` `4af6abe`. Measured:
- 386 tests OK, with 11 Windows-only skips.
- The seven ALTER TABLE columns, once.
- No price-date warning.
- Four RECORD OK and `STUCK CHECK OK`.
- `projection_log.csv`: +1055 / −0, beginning with `e84bee6`'s blob byte for
  byte.
- The export carries 38 deadlines and 105 selling prices (A9 15/15 on the real
  export; budget £99.7m).
- The database only grew; the NULL counts are 25,214 / 3,883 / 42.
- The gate, re-run here: `GATE OK` and an identical `fpl.sql`.
- Calibration GW4–GW6: identical to the pre-S2 code to the last digit.
- No backup release (a dispatch without `force_backup`).
- Tests 309 → 386.

**Pending:**
- tonight's scheduled nightly: it confirms S1 and S2 and should make
  `backup-2026-10-18`;
- the GW7 before/after comparison after lockdown;
- the scheduled-only behaviour.

Report: `worklog/cc_2026-10-18_S2.md`.

---

## 2026-10-18 — S3 (Step 3, D3): checks, status line, failure issue, backup run; pre-check PASS (`s3-wip` `8149abd`, `data-dryrun` `f23d74a`)

**Built** (lane A; main session Opus 5.5, verifier Fable 5.1 high):
- `checks.py`: the 27 checks of the Step 3 table, plus 28 test gate and 29
  record (S3 amendment 1).
- The status line in `reports/status.txt` (`status_dryrun.txt` on a dry run)
  and at the top of the report.
- A FAIL commits nothing (`fpl_publish.py`).
- The one issue "Nightly run failed" (`fpl_alert.py`), never touched by a dry
  run.
- The 03:17 backup cron behind `fpl_nightly.py --due`.
- The sync's retry policy and `SYNC STATS` line.
- Actions `checkout` v7.0.1 and `setup-python` v7.0.0, pinned to SHAs.
- The suite by discovery (`test_fpl.py` plus `tests/`).
- Hermetic git-using tests.

**Measured:**
- Tests 386 → 459, green bare, with the data and zones (0 skips), under a
  dry-run environment, and with an empty home.
- Mutations: mine 27 + 8, all red; the verifier's 29 of 30 red (check 11's
  test precision).
- Recording path byte-identical with a frozen clock.
- Dry run of `c1d130a` (`03c1b34`): red (no git identity on the runner), and
  the status still read OK. That led to amendment 1.
- Dry run of `8149abd` (`f23d74a`): green.
  - 459 OK and `TESTS OK`; `STATUS OK` 25/25; repo 4 MB;
  - only `status_dryrun.txt` written;
  - `GATE OK` and the same `fpl.sql` on a re-run here.
- A local rehearsal with a planted failing test: `STATUS FAIL` (28, 29) and
  nothing committed.

**Found, not fixed:** `entry_gw.points` for GW3, GW4 and GW6 are stale. The
sync stops refetching picks at `events.finished`, not `data_checked`.

Report: `worklog/cc_2026-10-18_S3.md`. Merge, real dispatch and final
verifier follow.

**Also on 18 Oct:** RULING Step 10 addition (BUILD_PLAN.md Step 10, lane A
queue) and RULING Part E note (BUILD_PLAN.md Part E item 4), both recorded
verbatim.

---

## 2026-10-18 — S3 done: merged, real dispatch green, final verifier PASS (`1af9644`; data `e8629f0`)

**Merged** as `1af9644`: twelve files, blob-identical to `s3-wip` `8149abd`.
Tag `pre-S3` = `3ce5a08`.

**Real dispatch** (`e8629f0`, 18:45 UTC):
- `STATUS WARN` 24/25. The only WARN is check 3, a new FPL player id 668;
  ruled information.
- 459 tests green; check 28 test gate and check 29 record OK.
- `reports/status.txt` committed, and the report starts with the status line.
- `GATE OK` on a re-run here.
- No backup release, as a dispatch without `force_backup` should make none.

**Final verifier:** PASS on Fable 5.1, effort high (`worklog/verify_S3.md`).

**Pending:**
- tonight's scheduled run: `backup-2026-10-18`, checks 9 and 26 active;
- the 03:17 cron;
- check 22 after the GW7 lockdown;
- the failure issue's first live red path;
- three Actions-log lines for Boris to read.

---

## 2026-10-19 — S16 part 2: the 2026/27 calendar mapper, landed (`d813953` prereg, `5dcead7` code, merge `f2820e3`)

`tools/calendar_2627.py` maps each cup date of Step 16.2 to the gameweek
whose window [deadline g, deadline g+1) holds the whole UK day. A day that
holds a deadline is named both ways: the plan gives no kickoff times.
Offline, read-only, stdlib; BST by rule.

**Measured on the 18 Oct data:**

| Cup date | Gameweek |
|---|---|
| Carabao Cup final, 21 Mar 2027 | GW30 |
| FA Cup QF, 3 Apr | GW30 (in the 20 Mar - 10 Apr gap) |
| FA Cup SF, 24 Apr | GW32 or GW33 (GW33's deadline 12:30 UTC that day; 10 GW33 league fixtures that day) |
| FA Cup final, 22 May | GW36 |

The verifier recomputed all four with zoneinfo.

**Tests and checks:**
- tests 459 -> 471 (511 on master with W1); mutations K1-K9 red;
- verifier PASS (Fable 5.1, high);
- landing dry run `24881f1` green.

**Parked for missing inputs:** parts 1, 3 and 4. Part 1's download was
approved on 19 Oct.

---

## 2026-10-19 — W1 done: fpl_ep and the Odds API collector, merged, real dispatch green, final verifier PASS (`20309df`; data `bd724ca`)

**Merged** `20309df` (w1-wip `ab047c3`, blob-identical). Tag `pre-W1` =
`5b38b41`.

**Built:**
- `fpl_ep` (FPL's `ep_next`) is recorded nightly as a fifth source; with no
  `ep_next` it is a RECORD SKIP, a WARN.
- `fpl_odds.py` writes one Odds API answer a night as append-only gzip under
  `odds/` on data. It calls only inside Actions, and on a dry run only with
  `odds_live`.
- Check 30, odds: every problem is a WARN, and so are fewer than 60 credits
  and a missing credit header.
- Check 24 also WARNs on any data file over 50 MB.

**Measured:**
- tests 459 -> 499;
- the frozen-clock regeneration is byte-identical;
- dry runs `bf91cf5` and `f7c5706` green.
- **The real dispatch,** `bd724ca` (06:13 UTC):
  - STATUS OK 28/28; `+ players.ep_next`; `fpl_ep` 668.
  - The first real odds file is 10,383 bytes: 21 events, all with totals;
    2776 prices. Credits: 12 used, 488 left.
  - `fpl.sqlite` 1,896,448 -> 1,945,600 bytes.
  - The projection log grew append-only, +1745 rows.
  - GATE OK on a re-run.

**Verifiers** (Fable 5.1, high), all PASS:
- the pre-check (`verify_W1_pre.md`);
- the re-check on the delta (`verify_W1_recheck.md`);
- the final (`verify_W1.md`).

Report: `worklog/cc_2026-10-19_W1.md`.
## 2026-10-18 — S4: the backtest harness, offline part (`f9ca3d0` prereg, `94fbc36` amendment 1, `4eab638` code; lane B)

Lane B's first item (RULING FAST-TRACK items 1, 4, 6; RULING S4 and RULING
lane B go, verbatim in `prereg/S4.md`). `tools/backtest.py` (standard library
only; a test proves the nightly imports nothing under `tools/` or
`analysis/`) and `tests/test_S4.py`; `tests/__init__.py` makes `tests/`
discoverable; `tools/out/` is gitignored and is the only place the tool writes.
**Verifier: FAIL** (Fable 5.1, effort high, `worklog/verify_S4.md`): the
truncation test. **Not merged; the item is not done.** Rebuilding 2025/26
GW5 and GW20 from rows with round < g moves bottomup by up to 2.149 points
for about half the players, because the frozen `fpl_hist.canonical_from_vaastav`
gives every player his end-of-season club and `canonical_through` does not
slice `players` — so the 2025/26 bottomup figures below, **and every 2025/26
bottomup figure recorded on 2026-09-14 (Steps 3–5, the horizon test, the
concentration test), carry post-deadline club changes**. `minutes`, P(start),
the self-test and the 2026/27 figures are unaffected. Fix and re-run await a
ruling (report, "Decisions").

**Definitions, as pre-registered.** 2026/27 forecasts through
`fpl_edge.forecasts()` (the S2 reader rule), actuals from `player_gw`,
settled gameweeks only (`data_checked = 1`, every fixture `finished = 1`).
2025/26: only `bottomup` and `minutes` can be rebuilt from rounds < g
(`fpl_edge.backtest_week`); `own` and `xg` need the pre-deadline FDR and
`chance_next_round`, `fpl_ep` was never recorded — all three refused, never
approximated. Decision squads: our `picks` (2026/27); for 2025/26 the exact
legal 15 maximising `selected` of gameweek g-1 at gameweek g's `value`
within £100.0m (amendment 1). Metrics per gameweek: tie-corrected Spearman,
Kendall tau-b, top-k regret (1/3/11), MAE, Brier and log loss on the
components a source exposes, XI + captain points from the fixed 15 (no
autosubs, missing forecast = 0). Paired percentile bootstrap over gameweeks
(B = 10,000, 90%, seed 20261018), Holm and BH (q = 0.10), power
G = ((1.645 + 0.842) s_d / Δ)².

**Measured.**
- Self-test, 400 replications, seed 4 (s = 0.10, Δ = 0.03, n = 69), judged
  by the harness's own "90% CI lower bound > 0" rule: true effect detected
  **0.777** (bar 0.80 ± 0.05), false positives **0.068** (bar 0.05 ± 0.02).
  Both bars hold; the percentile bootstrap is slightly liberal at n = 69.
- Power on 2025/26 (bottomup − minutes, GW5–38): starters Spearman
  s_d = 0.1032 → G = 658 / 165 / 73 gameweeks for Δ = 0.01 / 0.02 / 0.03;
  whole-population Spearman s_d = 0.0213 → 28 / 7 / 3; decision metric
  s_d = 6.32 points → 247 / 62 / 28 gameweeks for Δ = 1 / 2 / 3 points.
  **A Δ = 0.02 starters effect is not detectable within a season.**
- 2025/26, bottomup − minutes, 34 gameweeks: starters Spearman +0.095
  [+0.066, +0.124] (levels +0.123 vs +0.028); whole population +0.000
  [−0.006, +0.006] (both +0.313) — the 2026-09-14 findings reproduced through
  the new harness; Kendall tau-b whole population −0.021 [−0.026, −0.016]
  (ties); XI + captain on the most-selected 15 **+2.03 points a gameweek
  [+0.29, +3.79]**; regret1 −1.65 [−2.88, −0.53], regret11 −6.4 [−11.3,
  −1.6]. Components: P(cs) Brier 0.199 (n = 5,969), P(DEFCON) 0.132
  (n = 7,078), P(start) 0.204 (n = 11,039). 2025/26 rules.
- 2026/27: GW4–6 settled, 2–3 gameweeks per source — printed with the note
  that the intervals are not meaningful; `fpl_ep` not yet recorded (W1).
- Tests: `test_fpl.py` 386 → 386 (untouched), `tests/test_S4.py` 24 new;
  mutations 20 of 20 red (three first-round survivors were test weaknesses,
  fixed in the tests).

Report: `worklog/cc_2026-10-18_S4.md`; verifier `worklog/verify_S4.md`.

## 2026-10-18 — S4 amendment 2: the point-in-time club map (`79d14ee` prereg, `973b3f8` code; lane B)

RULING S4 amendment 2 (verbatim in `prereg/S4.md`) after the verifier's
FAIL above. `tools/hist_pit.py` (offline): a player's club in gameweek g is
the home team of his row's fixture if `was_home`, else the away team,
cross-checked against the row's `team` column (a mismatch stops the run;
the real file has none); a blank carries the last known club forward; before
his first row a player does not exist. 2025/26 has 29 mid-season club
changes, five of them from GW2. `tools/backtest.py` rebuilds gameweek g on
the adapter's slice with players replaced by `hist_pit.players_at(c, cm, g)`
and reads the decision squad's clubs from the same map; the frozen
`fpl_hist.py` and `fpl_edge.py` are untouched. S7, S5 and S6 replays use it.

**Measured, recomputed (the pre-fix numbers are marked invalid in the report):**
- Truncation check, GW5 / GW20 / GW38 rebuilt from copies cut to rounds
  ≤ g: max |difference| 0.0 on every player, same most-selected 15.
- Power on 2025/26 (bottomup − minutes, GW5–38): starters Spearman
  s_d = 0.1028 → G = 654 / 163 / 73 for Δ = 0.01 / 0.02 / 0.03; whole
  population s_d = 0.0215 → 29 / 7 / 3; decision metric s_d = 5.68 points
  → 200 / 50 / 22 for Δ = 1 / 2 / 3 points.
- 2025/26, bottomup − minutes, 34 gameweeks: starters Spearman +0.095
  [+0.067, +0.123] (levels +0.123 vs +0.028); whole population +0.000
  [−0.006, +0.006] (both +0.313); Kendall whole population −0.021 [−0.026,
  −0.016]; XI + captain on the most-selected 15 **+2.12 points a gameweek
  [+0.56, +3.71]**; regret1 −1.74 [−2.94, −0.65], regret11 −7.1 [−12.1,
  −2.1]. P(cs) Brier 0.1977 (n = 5,969), P(DEFCON) 0.1317, P(start) 0.2035.
  The leak moved the headline rank metrics by < 0.001 and the decision
  metric by +0.09 a gameweek; individual players moved by up to 2.1 points.
- Self-test and the 2026/27 figures: unchanged (0.777 / 0.068; the 2026/27
  report section is byte-identical).
- Tests: `test_fpl.py` 386 → 386; `tests/test_S4.py` 24 → 32 (the club
  map, a planted transfer, the look-ahead probe, the team-column leak test,
  the component leak tests); mutations 26 of 26 red.
- Verifier, second run: **PASS** (Fable 5.1, effort high, `worklog/verify_S4.md`); write guard clean. **Not yet on master: RULING pause** (lane B paused at this checkpoint; S4 lands by the branch-handling ruling on resume, observing the `tests/` runner-path rule).

The 2026-09-14 entries (Steps 3–5, the horizon test, the concentration
test) were computed through the frozen adapter with end-of-season clubs;
they are frozen and not re-run here (report, Decisions 0).

## 2026-10-18 — S7: the first-half chip calculator and Free Hit screen (`f9ca3d0` prereg, `94fbc36` amendment 1, `d0fc715` code; lane B)

Lane B's second item, started under auto-continue after S4's PASS (RULING S7
and RULING lane B go point 4, verbatim in `prereg/S7.md`). `tools/chips.py`
(standard library only; the nightly never imports it — wiring is lane A's
W2) and `tests/test_S7.py`; builds on S4's harness and `hist_pit`, and on
the frozen `fpl_edge` pieces (`project()`, `_best_xi`, the item N Free Hit
solver and screen, `rule_autosubs`, `selling_budget`). Verifier: **PASS** (Fable 5.1, effort
high, `worklog/verify_S7.md`: no leak, no moved bar; four readings flagged
for the chat, three test gaps noted — report).
Not on master (RULING lane B landing: lands with S4 after a green dry run).

**Definitions, as pre-registered.** xP source `own`: the recorded row for
the next gameweek, `project()` on each later fixture-known week, proxies
beyond the export's six weeks. V_BB = Σ bench xP × (1 − w), w = 0.30 / 0.10
/ 0.03 outfield in forecast order and 0.03 sub keeper. V_FH = the item N
Free Hit XI under the selling budget minus our best XI, "no transfers
assumed". Backward induction over (gameweek, chips left) to GW19, one chip a
week, FH never in GW19, worth 0 after; a tie goes to playing. Uncertainty:
residuals by position (2026/27 `own`, GW4–6), 1,000 resamples, XIs held
fixed. Replay: 2025/26 GW5–19, 50 squads sampled from GW1 ownership (seed
7), squads fixed, point-in-time `bottomup` (the S4 harness, clubs of the
origin), realised chip points, paired bootstrap over squads (B = 10,000,
90%, seed 20261018) against the heuristic; bar: mean ≥ 0 and lower bound
> −3.

**Measured.**
- **Replay: FAIL on the pre-registered bar.** Realised chip points per
  squad: calculator 16.56, heuristic 16.74, both-early 10.80. Calculator −
  heuristic **−0.18, 90% CI [−1.26, +0.72]**: the lower bound clears −3, the
  mean does not reach 0. Calculator − both-early +5.76 [+1.00, +10.60]
  (information). The two planned policies chose the same BB week for 45 of
  50 squads and the same FH week for 47; BB gains identical (+3.20), the
  whole difference is Free Hit timing (+13.36 vs +13.54). Not adopted; the chat rules
  (report, Decisions).
- Live (export 2026-10-18, next GW8, chips BB and FH, budget £99.7m): V_BB
  5.6–6.7 and V_FH 3.5–5.8 across GW8–13; **GW8: PLAY BB by +0.07 xP**,
  residual resamples agree in 18% (margin 90% [−22.5, +7.0]) — a coin
  flip, information only. Free Hit screen: no candidate week (gaps +2.7 to
  +5.8). Bench prep for GW8: four single transfers worth +0.9 to +1.35 each.
- Tests: `test_fpl.py` 386 → 386; `tests/test_S7.py` 13 new; mutations
  18 of 18 red.

Report: `worklog/cc_2026-10-18_S7.md`; verifier `worklog/verify_S7.md`.

## 2026-10-18 — S7 amendment: real fixtures to GW19, two comparators (RULING S7 result; `d9c36e4` ruling, `41ff6b4` code; lane B)

RULING S7 result (verbatim in `prereg/S7.md`): the failed test is accepted
as reported, the calculator is not a decision input, the numbers stand.
Points 2–3 built here: `fixtures_ticker` reads GW8–19 from `fpl.sqlite`'s
fixtures table (all 380) and the `own` formula projects every week on its
real fixtures — no proxy weeks; the database agrees with the export for
GW8–13 and every value there is unchanged. Replay comparators both-late
(FH GW18, BB GW19) and BB GW5 + FH by the heuristic, information only,
same squads and seed; the pre-registered lines are byte-identical to the
first run. Three test gaps the verifier noted are closed (selling budget,
the heuristic's input, the bootstrap seed); mutations 23 of 23 red;
`test_fpl.py` 386 → 386; `tests/test_S7.py` 13.

**Measured.**
- Live GW8–19 on real fixtures: V_BB 5.6–6.7, V_FH 3.5–5.8 every week;
  GW8 PLAY BB by +0.07 xP, 10% resample agreement (90% margin [−22.8,
  +3.3]). The chip call for GW8 is the chat's at Thursday's deadline pass.
- Replay comparators (information only; pre-registered lines byte-identical
  to the first run): both-late (FH GW18, BB GW19) −7.90 per squad (BB +2.40,
  FH −10.30), calculator − it +24.46 [+18.96, +30.06]; BB GW5 + FH by the
  heuristic 16.64 (BB +2.60, FH +14.04), calculator − it −0.08 [−1.26,
  +0.96]. Free Hit timing carries the whole spread; Bench Boost gains sit at
  +2.4 to +3.2 for every planned policy.
- Verifier: **PASS** (Fable 5.1, effort high, `worklog/verify_S7.md`): the
  pre-registered lines byte-identical to the first run, the live GW8–13
  values unchanged at full precision, the GW8–19 fixtures equal its own
  query of `fpl.sqlite`; one test gap noted (an unsorted ticker is a no-op
  on the toy). Write guard clean.

Report: `worklog/cc_2026-10-18_S7.md` (amendment section).

## 2026-10-18 — S5: odds-implied fixture λ, `bottomup_lambda`, backtest (`f9ca3d0` prereg, `94fbc36` amendment 1, `df5d5fa` odds, `01be62b` code; lane B)

Lane B's third item, under auto-continue after S7's amendment (RULING S5 and
RULING lane B go points 2–3, verbatim in `prereg/S5.md`). `tools/odds_lambda.py`
(standard library only; the nightly never imports it; `ODDS_API_KEY` never
appears — the live collector is lane A's W1), `tests/test_S5.py`, and the
football-data.co.uk E0 CSVs for 2025/26 (380 rows) and 2026/27 (60 rows to
12 Oct), fetched 2026-10-18 with Boris's approval. Verifier: **PASS** (Fable 5.1,
effort high, `worklog/verify_S5.md`; a check-1c shift-probe WARN on the
pooled DEF/GK starters, drop +0.113 against the 0.10 line, cleared by 1a and
1b — stated to the chat; two test gaps in the 2026/27 condition path noted).
Not on master (lands with S4 and S7 after a green dry run).

**Definitions, as pre-registered.** Pre-closing `Avg*` odds (B365 as the
row fallback; closing and Pinnacle columns never read); power de-margin;
λ_total by bisection on the Poisson CDF at 2 from P(under 2.5); home/away
split by bisection on P(home win); P(cs) = exp(−λ_opp); fallback = a
time-decayed Poisson team model (ξ = 0.0065 per day) on results before the
deadline. `bottomup_lambda` = bottomup with the GK/DEF clean-sheet λ from
the odds and a goals-conceded term −P(start) × E[floor(GC/2)]; MID/FWD
unchanged. 2025/26 through the S4 harness (clubs of the origin, rounds
< g); the 2026/27 condition from the newest export before each deadline.

**Measured.**
- **Primary (a) PASS.** 2025/26 GW5–38, GK/DEF with 60+ minutes (3,193
  player-fixtures): Brier improvement **+0.0153, 90% CI [+0.0098, +0.0214]**
  (bar ≥ 0.005, lower bound > 0); levels model 0.1910, λ 0.1757. Without
  the 10 Friday-kickoff gameweeks +0.0162 [+0.0091, +0.0242]. Log loss
  +0.0368 [+0.0238, +0.0506]. Fallback fired 0 times.
- DEF starters' realised points, easiest minus hardest quintile: **+2.30
  by λ_opp** (4.74 → 2.44) against −1.92 by the file's undated FDR.
- 2025/26 DEF/GK starters Spearman: model +0.126, λ +0.180, **λ − model
  +0.054 [+0.028, +0.080]**; s_d 0.096 → 143 gameweeks for Δ = 0.02.
- **Condition (b) PASS in form, without power.** 2026/27: GW5 (export of
  17 Sep) and GW6 (export of 9 Oct) only — GW1–3 have no pre-deadline
  export, GW4's export predates the grain change (no `player_id`) and is
  refused by the frozen adapter, printed as excluded. λ − model +0.1375
  [+0.1282, +0.1469], n = 2; CI upper bound ≥ 0; 143 gameweeks would be
  needed to detect a fall of 0.02. The rebuilt `bottomup` equals the
  recorded log rows (max difference 0.000, 256 and 246 rows).
- Tests: `test_fpl.py` 386 → 386; `tests/test_S5.py` 10 new; mutations 15
  of 16 red (the survivor a defence-in-depth no-op, the two-site mutation
  red).
- **Adoption of `bottomup_lambda` needs Boris's acceptance in chat**
  (ruling 3); nothing records it yet.

Report: `worklog/cc_2026-10-18_S5.md`; verifier `worklog/verify_S5.md`.

## 2026-10-18 — RULING S5 result: `bottomup_lambda` adopted as an S6 input; Part C tie-break change (`prereg/S5.md`, verbatim)

The chat accepted S5's two passed parts (the 1c WARN cleared by 1a/1b: a
fixture-specific term loses more when shifted, truncation shows nothing
after the deadline reaches it, the Friday sensitivity shows no timing
effect). **Decisions in force:** `bottomup_lambda` is an input to S6 (the
bottomup half of `xp_v2`); XI, keeper and captain stay on `own` until
`xp_v2` passes Step 6. **Part C tie-break (chat's decision):** for GK/DEF
ties within 0.3 on `own`, `bottomup_lambda` replaces `bottomup` in the
tie-break, and the keeper line shows each keeper's odds-implied P(clean
sheet); the Part C line in BUILD_PLAN.md is edited at lane B's landing.
Amendment to build before landing: a toy-level test of `condition_2627`
(post-deadline export refused; starters threshold) and an information-only
live mode reading W1's odds snapshots for the deadline pass (next entry).

## 2026-10-18 — S5 amendment: `condition_2627` toy test and the live mode (RULING S5 result points 3–4; `4abc716` ruling, `fa05534` code; lane B)

`tools/odds_lambda.py --live` (information only): the newest `odds/*.json.gz`
under the data worktree taken before the next deadline (W1's Odds API
snapshots; fetch time from the payload or the file name, a date-only name
counting as the end of that UTC day), aggregated as the mean decimal price
across bookmakers for h2h (`h2h_lay` excluded) and totals at 2.5, then the
S5 λ pipeline; per fixture λ_home, λ_away, P(cs) per side, bookmaker counts
and source; our GK/DEF's `bottomup` and `bottomup_lambda`; no snapshot →
the fallback, labelled. Toy-level test of `condition_2627` (post-deadline
export refused; starters threshold). Tests 10 → 14; mutations 21 of 22 red
(the survivor the documented round-guard no-op). First live run: no
snapshot yet, every GW8 fixture on the fallback. **Verifier: FAIL** (Fable 5.1,
`worklog/verify_S5.md`): `--live` as a plain command crashes on a cp1252
stdout (UnicodeEncodeError on "Muharemović") and writes no file; the numbers
reproduce byte for byte under UTF-8; every other check passed. Fix (one line
per tool's `main`, also `chips.py` and `backtest.py`) awaits the ruling.

## 2026-10-18 — S5 amendment fix: the shared UTF-8 console helper (RULING S5 amendment fix; `9ea56c4` ruling, `313bcb0` code; lane B)

`tools/console_utf8.py`: `utf8_console()` reconfigures stdout and stderr to
UTF-8 at the start of each tool's `main` (`backtest.py`, `chips.py`,
`odds_lambda.py`); output files were already UTF-8. Tests run each CLI in a
subprocess on a cp1252 console with a toy holding "Ćaleta-Car": exit 0 and
the name byte-exact in the output file (`backtest --report` prints no
names: exit 0 and valid UTF-8 only, stated). The reconfigure mutation goes
red. No number changed. Verifier: **PASS** (Fable 5.1, `worklog/verify_S5.md`);
write guard clean. S5 complete on `lane-b`; S6 continues.

## 2026-10-18 — S6: xP rebuild and blend, `xp_v2` (`f9ca3d0` prereg, `94fbc36` amendment 1, `8bb22a8` code; lane B)

Lane B's fourth item, under auto-continue after S5 (RULING S6 and RULING
lane B go points 3 and 5, verbatim in `prereg/S6.md`; `bottomup_lambda` as
the bottomup half by RULING S5 result). `tools/xp_v2.py` (standard library
only; the nightly never imports it; it never writes the projection log),
`tests/test_S6.py`. Verifier: **PASS** (Fable 5.1, `worklog/verify_S6.md`;
two write-up corrections and one wording reading noted in the report). Not
on master (lands with S4,
S7, S5 after a green dry run).

**Definitions, as pre-registered and amended.** `xp_v2 = P(start) × mean(
E_xg[pts | start], E_bl[pts | start]) + P(sub) × E[pts | sub]`: P(start) the
recorded `minutes` row (never averaged in as points); E_xg = the recorded
`xg` row / P(start); E_bl = `bottomup_lambda` / P(start), rebuilt from the
newest export before the deadline (its P(start) equals the minutes row to
0.000); P(sub) over the same four-gameweek window from `player_gw` before
the deadline, scaled by `chance_next_round`; E[pts | sub] the measured mean
points of sub appearances by position before the deadline. No penalty
term (5a); candidates the equal-weight blend (primary) and the best single
model chosen on the development set (5b); the blend replaced only by a
validation win of ≥ 0.02 on starters Spearman and on decision points.
**Development cut GW6**, the last settled gameweek on the day of the first
code commit, written before any number.

**Measured (development GW5–6, in-sample, 2 gameweeks — no conclusion):**
starters Spearman own +0.187, blend +0.094 (own − 0.093), xg_only +0.075,
bl_only +0.107 (the best single model, frozen); XI + captain − own: blend
+0.0, xg_only −1.0, bl_only −2.5; E[pts | sub] GK 0.00 (no observation),
DEF 1.1, MID 1.2, FWD 1.5; s_d 0.030 over two gameweeks → G 13.6 at
Δ = 0.02 (not a measurement). **Validation: INCONCLUSIVE** — no gameweek
settled after the cut; nothing adopted; the same evaluation is re-run at
the GW10 and GW19 checkpoints (amendment 1 point 5c). `fpl_ep` not yet
recorded. GW8 forecast (fallback odds, information only) printed.
Tests: `test_fpl.py` 386 → 386; `tests/test_S6.py` 8 new; mutations 13 of
13 red.

Report: `worklog/cc_2026-10-18_S6.md`; verifier `worklog/verify_S6.md`.

## 2026-10-18 — S9: league variance, relative xP, captain table — offline part (`98ebddd` prereg, `1dc2263` code; lane B)

RULING Step 9 (verbatim in `prereg/S9.md`): `tools/league.py` (standard
library only; the nightly never imports it; the LEAGUE ODDS section and
`fetched_at` on the league tables are lane A's W2), `tests/test_S9.py`.
Descriptive: no adoption bar. **Verifier: FAIL** (Fable 5.1, `worklog/verify_S9.md`):
the tool's mechanics pass every check, but `entry_gw.points` is **provisional
on some settled gameweeks** — the sync stops re-fetching entry history at
`finished = 1`, before `data_checked` (GW3–4 short 12–29 points for every
manager, GW6 short 1–6 for five rivals; the totals chain holds the final
scores). Numbers below are as measured on the stored rows (P within 0.02 of
the reconstruction). **RULING S9 decisions** (`1f0d881`, verbatim in the
prereg): the tool reads settled scores from the totals chain (`629da70`,
`5aceef2`; 18 provisional rows printed, 0 excluded; pooled σ_d 18.03 [10.45,
20.31], our σ 13.76, line 102.0; every rival inside), intervals on every σ
and P, the flags as ruled; tests 8, mutations 21 of 21 red. **Verifier,
second run: PASS** (Fable 5.1): its own chain reconstruction equals the
tool's, the `standings` totals and Σ multiplier × points on every row. Lane
A: S2b (Tuesday) and the `standings` "event 2" mislabelling. Not on master.

**Definitions, as pre-registered.** Net points = `entry_gw.points −
transfers_cost`, settled gameweeks only; σ_i, σ_d,j, ρ_ij per rival; pooled
σ_d = root mean square of σ_d,j (primary), without chip weeks as
information; bootstrap over gameweeks (B = 10,000, 90%, seed 20261018);
P(we finish above j) = Φ(−gap_j / (σ_d √n)), n = 38 − last settled, zero
drift; the variance line gap_j > σ_d √n; the drift version over six
gameweeks as information; threat set = rivals ahead (or, leading, P ≥
0.05), weights P(j above us) normalised; league EO from the threat set's
last settled picks (starter 1, captain 2, TC 3, bench 0, BB bench 1, the
multiplier field cross-checked); relative xP = (our multiplier − EO) × own;
free variance under 0.3 xP; the captain table with the allowance (0.5
before GW25, 1.0 from GW25) and the DEF/GK count. The "next gameweek" is
the coming deadline (GW8), gaps and n rest on settled gameweeks (GW6).

**Measured (settled through GW6, 32 left).** Pooled **σ_d 18.6 [10.5, 20.6]**
points a gameweek; our σ 14.3; without chip weeks 18.8; the variance line
105 points. Every rival inside the line (gaps +1 to +56 ahead of us, −50
behind); P(we finish above): 0.30 against the leader (56 ahead) to 0.50
against the nearest (1 ahead), 0.68 against the one behind. Threat set:
the five managers ahead, weights 0.17–0.23. Our GW8 table (GW6 picks):
Haaland own 5.43, EO 1.22, relative xP 4.22 as captain; no allowed
differential within 0.5; a DEF or GK topped our XI's own in 1 of 3 graded
gameweeks. Part C rule 1 (maximise xP) holds by this measurement.
Tests: `test_fpl.py` 386 → 386; `tests/test_S9.py` 5 new; mutations 16 of
16 red.

Report: `worklog/cc_2026-10-18_S9.md`; verifier `worklog/verify_S9.md`.

---

## 2026-10-19 — S10: the rule normaliser for 2025/26, landed (`55f3476` prereg, `2ac6f08` code, merge `63906e6`)

`tools/rules.py` scores 2025/26 player-gameweeks with the live 2026/27 points
table (`game_config`, fetched 2026-10-19T06:17:43Z), using the prereg's
thresholds. It also re-scores them under the 2026/27 rules:
- positions by `code`;
- DEFCON rebuilt from its parts;
- official bonus, flagged "2025/26 BPS";
- assists: no change, so no rescale.

**Measured (pre-registered):** 11,361 of 11,361 player-gameweeks with minutes
> 0 are within ±1, a share of 1.0000 (90% gameweek-bootstrap CI
1.0000-1.0000). PASS against the 0.99 bar.
- All 29,338 player-gameweeks are exact.
- DEFCON rebuilt = the official column on every row.
- The "no points change" claim holds for every category that occurs.

**Untested by 2025/26 data:**
- the GKP goal value (10): no goalkeeper scored;
- the 60-minute clean-sheet gate: FPL's column is itself gated;
- GKP DEFCON.

**The verifier:**
- found the 100% real: the season sums match FPL's own totals for 841 of 841
  players, and bonus follows the top-3 BPS rule in 380 of 380 fixtures;
- 14 of 16 single-rule perturbations break the match.

**Normaliser:** 11 players change position for 2026/27; their season point
effects run from -21 to +23 by group. 360 of 841 players are gone in 2026/27
and keep their 2025/26 position, flagged.

**Tests:** 511 -> 526 on `s10-wip`, 605 with lane B's landing; mutations
R1-R16 red. Verifier PASS (Fable 5.1, high). Landing dry run `415c9a9` green.

**For the chat:** the frozen `bottomup` model's `GOAL_VALUE` gives a
goalkeeper goal 6; `game_config` gives 10. The model is not changed.

---

## 2026-10-19 — Incident: downloaded CSVs run as shell commands; checked harmless; rule added (RULING lane A, 19 Oct midday, point 1)

**What happened.** At about 06:45 UTC a lane A command used an unquoted
shell heredoc. Bash took backtick-quoted names in it as command
substitutions. It ran the local download manifest as a script, and through
it ran `historical/2025-26/players_raw.csv` and the seven
`historical/<season>/fixtures.csv` files (2018-19 to 2024-25) line by line
as shell commands. It also ran `worklog/SESSION_STATE_A.md`.

**Measured:**
- 3,423 lines ended "command not found";
- `players_raw.csv` stopped at line 749 on an unbalanced quote;
- the manifest stopped at line 13, and `SESSION_STATE_A.md` at line 3, on
  syntax errors.

The only shell metacharacters in the executed lines are `&` inside URL query
strings. What followed each was a variable assignment (`utm_medium=...`), in
7 cases then a bare surname, never a command. There is no `>` or `<` anywhere.

**Checked:**
- no file was created or changed in the repository or the home folder;
- all ten downloaded files match their SHA-256
  (`worklog/downloads_2026-10-19.md`);
- the S10 verifier re-checked the times, hashes and the 3,423 count on its
  own.

**Rule added to CLAUDE.md (both lanes):** downloaded files are only ever
opened by a Python reader run with `-I`. They are never sourced, executed,
piped into a shell or put inside an unquoted heredoc; quoted heredocs or the
file-writing tool only.

---

## 2026-10-19 — Known discrepancy and two rulings recorded (RULING lane A open points, 19 Oct)

- **Known discrepancy: the goalkeeper goal.** The live 2026/27 `game_config`
  scores a goalkeeper goal 10. The frozen `bottomup` model's
  `fpl_edge.GOAL_VALUE` scores it 6 (`fpl_edge.py`, also `BUILD_SPEC.md`).
  - Step 10 (`tools/rules.py`) uses `game_config`, so 10.
  - `bottomup` keeps 6 until it is next re-registered.
  - The effect is negligible: no goalkeeper scored in 2025/26.
- **Check 30 is strict,** as built in W1: any of `x-requests-used`,
  `-remaining` or `-last` missing gives a WARN ("credits unknown"). This
  was ruled 19 Oct 00:00; the ruling is now in `prereg/W1.md`.
- **2022-23 GW7, the round postponed after the Queen's death:** it stays in
  the blank/double history labelled "void round". It is excluded from the
  base rates and counts, with both counts printed. This is built as the S16
  part 1 amendment.

---

## 2026-10-19 — S16 part 1: blank and double gameweek history, landed (`47142a3` prereg, `2ed24d6` code, merge on master)

`tools/blank_double.py` counts each team's fixtures in each FPL `event` for
2018/19 to 2025/26 (RULING lane A 19 Oct midday, point 2). A blank is 0
fixtures, a double 2 or more. It is offline and run only as `python -I`.

**Reproduction PASS:**
- 2024-25 and 2025-26, 760 team-events each, every count equal to a straight
  count of the official files;
- 2025-26 also equal against `merged_gw.csv` (750 team-events);
- the verifier's own reader agrees on all 6,080 team-events.

**History** (team blanks / doubles):

| Season | Blanks / doubles | Note |
|---|---|---|
| 2018-19 | 22 / 22 | |
| 2019-20 | 6 / 6 | restart numbered GW39-47 |
| 2020-21 | 44 / 43 | |
| 2021-22 | 61 / 61 | |
| 2022-23 | 22 / 42 | GW7 has no fixtures: the void round, labelled by the amendment |
| 2023-24 | 23 / 23 | |
| 2024-25 | 10 / 10 | |
| 2025-26 | 10 / 10 | |

**Tests and checks:**
- tests 605 -> 613; mutations P1-P10 red;
- verifier PASS (Fable 5.1, high);
- landing dry run `43fea40` green.

---

## 2026-10-19 — S16 part 1 amendment: the 2022-23 GW7 void round, landed (`5e81c36` acceptance tests, `14a8da5` code)

`tools/blank_double.py` labels 2022-23 GW7, the round postponed after the
Queen's death, as a "void round". It keeps it outside the blank/double base
rates and counts, and prints the count with it alongside.

**2022-23 now reads:** 22 team blanks, 42 team doubles; with the void round,
42 / 42.

**The cross-season table** excludes it and lists it apart: "2022-23 GW7 (20
team blanks)". Nothing guesses other void rounds: 2019-20's 30-38 stay
unused numbers.

**On the real files** the history changes by exactly those lines.

**Tests and checks:**
- tests 613 -> 614; mutations P1-P15 red;
- verifier PASS (Fable 5.1, high);
- landing dry run `7171924` green.

## 2026-10-19 — W2 built: sync columns, bottomup_lambda as the sixth source, the CHIPS and LEAGUE report sections (`4d48697`, `aa5352a`, `451ade6`, `109e58a` on `w2-wip`; not merged)

- **Sync:** `fetched_at_utc` on `transfers`, `chips`, `standings` and
  `player_history`; `players.code`; named-column inserts.
- **Standings label note (RULING W2 standings):** the seven `standings`
  rows labelled event 2 hold GW3 snapshots (S9 verifier). They are kept
  byte for byte and flagged `label_error = 1` when the column is added:
  entries 18931, 881799, 2322726, 3073318, 4866471, 5826302, 8690100, each
  total off its GW2 `entry_gw` total. Every reader (the export) skips them;
  GW2's league rank stays "not recorded".
- **Sixth source:** `fpl_lambda.py` (S5's live functions verbatim, the
  fallback on the export's results); `bottomup_lambda` recorded nightly,
  RECORD SKIP (a WARN) without an odds snapshot before the deadline.
- **Report sections:** `fpl_sections.py` with verbatim copies of the chips
  and league tools appends CHIPS and LEAGUE to the report; check 31 "report
  sections" WARNs on a skip or a crash, never FAILs.
- **Measured on real data:** 7 flags, 42 rows kept, the export identical;
  264 bottomup_lambda rows equal to the tool; five sources identical;
  CHIPS and LEAGUE identical to the tools.
- **Checks:** suite 614 → 625 (`tests/test_W2.py` 11); mutations 17 of 17
  red; verifier PASS (`worklog/verify_W2.md`).
- **Next:** merge Saturday 24 Oct after the GW8 deadline, outside 9d, after
  a dry run and with tag `pre-W2`.

Report: `worklog/cc_2026-10-19_W2.md`.

## 2026-10-19 — W2 amendment 2: any exception inside a section ends SKIPPED (`a78e2e7` prereg, `c21e0e0` code; on `w2-wip`)

- RULING 19 Oct evening, point 3. `fpl_sections.py` catches any exception
  per section: `<SECTION> SKIPPED: <type>: <message>`; the other section
  still runs; the CLI exits 0; check 31 WARNs; never a red night. A missing
  input's line is unchanged.
- Flag rule unchanged (event 2 only); the stand-in time-zone variant is left
  to the Linux dry run.
- Measured: suite 625 → 626; the new test red on the old code; mutations
  3 of 3; verifier PASS (Fable 5.1, `worklog/verify_W2a2.md`) with a
  six-source record on real data identical apart from the clock.
## 2026-10-19 — S8: rolling-horizon transfer planner (`de7e1b3` prereg, `51520ef` / `7f8ba52` / `22a179c` code; lane B, overnight)

RULING Step 8 (verbatim in `prereg/S8.md`): `tools/planner.py` (standard
library only; the nightly never imports it), `tests/test_S8.py`. Verifier:
**FAIL** (see the amendment of 2026-10-19 below). Not on master. **Pre-registered replay: FAIL on its bar.**

**Definitions, as pre-registered.** xP = own (recorded next gameweek,
`project()` on later fixture-known gameweeks); pool = top 25 per position
by decayed six-week xP; candidates 0/1/2 transfers exhaustive over the
pool within the selling budget, club cap 3 and 2 GK+DEF per club, the XI
and captain re-optimised per gameweek; score = Σ 0.85^t ΔxP_t − 4 × hits −
lost banked-FT value (Boris's and the solver's schedules; a fifth FT worth
0; rolling at 5 not allowed); a hit only if the decayed gain ≥ 5.5, not
resting on one fixture, every incoming P(start) ≥ 0.8; decay 0.80/0.90
re-run with a flag; "price predictor: no source". Replay 2025/26 GW2–38 on
S7's 50 squads (seed 7), 1 FT a week, no chips, point-in-time
`project_reliability` with clubs of the origin, autosubs by rule; baseline
= the best one-week move or roll, never a hit; bootstrap over squads.

**Measured.** Planner 1919.5 season points per squad net of hits (11.5
hits, 48.5 transfers), baseline 1911.8 (37.0 transfers): **paired gain
+7.68, 90% CI [−6.58, +22.06]** — bar (≥ +10, lower bound > 0) **FAIL** on
both halves; decay flags in 4–8 of 37 weeks on five squads. Live (GW8,
£1.9m bank, 1 FT): Thomas → De Cuyper tops both schedules (score 6.09),
no decay flag. Nothing adopted; the decision is parked for Boris (report,
Decisions). Tests: `test_fpl.py` 386 → 386; `tests/test_S8.py` 7; mutations
19 of 19 red (one real defect found by the candidate-set oracle: a
duplicate pair of swaps, score-neutral, fixed).

Report: `worklog/cc_2026-10-19_S8.md`; verifier `worklog/verify_S8.md`.

## 2026-10-19 — S12: minutes model v2, overrides and suspensions (`7111240` ruling, `3b94269` prereg rows, `005531a` / `d8a2ee5` / `e68bf70` code; lane B, overnight)

RULING Step 12 (verbatim in `prereg/S12.md`): `tools/minutes_v2.py`
(standard library only; the nightly never imports it), `tests/test_S12.py`.
Verifier: Claude Fable 5.1, **PASS** on every check (`worklog/verify_S12.md`). Not on master. **Pre-registered test: FAIL on
(a).**

**Definitions, as pre-registered.** States start / sub / none over the
club's last min(4, t−1) matches (live × `chance_next_round`); GK lock 0.95 /
0.05 / 0 by starts in the club's last 3 (tie: the latest starter; flagged
keepers skipped); cover: a regular (≥ 3 of the last 4) out (live: status not
`a`; replay: 0 minutes after starting the 4 before) hands his P(start) to the
same-position teammate who started most in the matches he missed (ties:
total starts, lower id), max with the teammate's own; congestion c = start
rate on ≤ 3 days' rest / > 3, fitted on training rounds per origin, dropped
when its 90% interval includes 1; suspensions: a 5th caution before the
club's 19th match or a 10th before its 32nd, in the previous match, → 0
(served bans not reapplied), and at t+1 × (1 − min(1, rate90 × P(start)))
with rate90 shrunk by m/(m + 4); `overrides.csv` live only, logged to
`tools/out/minutes_overrides_log.csv`, scored on settled gameweeks. Test:
2025/26 GW5–38, the recording gate, paired per gameweek against
`fpl_edge.start_probability` on the S4 harness's rebuilt inputs, clubs of the
origin (`hist_pit`), bootstrap over gameweeks B = 10,000, 90%, seed
20261018.

**Measured.** (a) Brier current − v2 **+0.0017 [−0.0001, +0.0033]**
(0.2035 → 0.2018; bar ≥ 0.01 with a positive lower bound: **FAIL** on both
halves; better in 22 of 34 gameweeks); (b) bottomup MAE v2 − current
−0.0042 [−0.0132, +0.0052] (bar ≤ 0.02: PASS); (c) keeper-starter
mismatches 76 → 56 (PASS). The congestion factor was applied at GW15 only
(c = 0.907); elsewhere its interval included 1. Live GW8: c = 1 (no
interval), lock 54, cover 1, 0 overrides; the 40 largest changes are ±0.25
from the states' denominator. Nothing adopted; the decision is parked for
Boris (report, Decisions). Tests: `test_fpl.py` 386 → 386;
`tests/test_S12.py` 7; mutations 20 of 20 red (five survivors over two
rounds were test gaps, closed; defects found by the tests before the
verifier: unplayed live fixtures counted as missed, an int-keyed `dict(**)`,
a connection left open on error).

Report: `worklog/cc_2026-10-19_S12.md`; verifier `worklog/verify_S12.md`.

## 2026-10-19 — S13: DEFCON probability v2 (`7111240` ruling, `b456909` prereg rows, `385bd90` code; lane B, overnight)

RULING Step 13 (verbatim in `prereg/S13.md`): `tools/defcon.py` (standard
library only; the nightly never imports it), `tests/test_S13.py`.
Verifier: Claude Fable 5.1, **PASS** on every check (`worklog/verify_S13.md`). Not on master. **Pre-registered test: FAIL on
both bars; v2 is worse than the comparator.**

**Definitions, as pre-registered.** Thresholds DEF 10 CBIT, MID 12 CBIRT,
FWD 12 CBIRT (GK none; the comparator keeps DEF 10 / MID 12 and 0 for
forwards). Per player-match with 60+ minutes: μ = shrunk per-90 rate × 90
× (λ_opp / the round's mean λ, S5's odds-implied λ with the labelled
fallback), the rate shrunk toward the positional median by the training
slice's DEFCON reliability weight; r per position by the method of
moments on the model's own means over the training player-matches
(clipped [0.5, 1000]; Poisson when the variance ≤ the mean); P(DEFCON) =
P(X ≥ threshold) under NB(μ, r). Comparator = the player's hit rate over
his 60+-minute training matches (`defcon_expectation`'s rule). Test:
2025/26 GW5–38 point-in-time (`canonical_at`, rounds < t, clubs of the
origin), DEF and MID paired per gameweek, bootstrap over gameweeks B =
10,000, 90%, seed 20261018; (a) Brier comparator − v2 ≥ 0.005 with a
positive lower bound; (b) ≥ 8 of 10 deciles of predicted P within 5
points.

**Measured.** (a) Brier comparator − v2 **−0.0188 [−0.0248, −0.0128]**
(0.1651 → 0.1839; worse in 26 of 34 gameweeks): **FAIL**. (b) **1 of 10**
deciles within 5 points: **FAIL** (mean predicted 0.271 against an
observed 0.229; top decile 0.754 against 0.427; the comparator's deciles
5 of 10). Log loss favours v2 (0.571 against 0.890, the comparator's 0s
clipped); fitted r 7–18, never at a clip; fallback share 0; forwards (694
matches, hit rate 0.013) Brier 0.0130 comparator against 0.0202 v2.
Candidate causes stated as pinned definitions, not changed: μ at 90
minutes for every 60+-minute match; the in-sample means in the moments
fit. Nothing adopted; the decision is parked for Boris (report,
Decisions). Tests: `test_fpl.py` 386 → 386; `tests/test_S13.py` 7;
mutations 22 of 22 red (two first-round survivors were test gaps,
closed).

Report: `worklog/cc_2026-10-19_S13.md`; verifier `worklog/verify_S13.md`.

## 2026-10-19 — S8 amendment: verifier FAIL, the recorded replay is the first commit's (`worklog/verify_S8.md`; lane B, overnight)

The S8 entry above recorded the 2025/26 replay as planner 1919.5 points
per squad against baseline 1911.8, paired gain +7.68 [−6.58, +22.06], and
called `7f8ba52` score-neutral. The verifier (Claude Fable 5.1) showed
both to be wrong: the first commit's `plan_candidates` skipped pairs of
singles by outgoing-id order, which `itertools.combinations` already
yields once, so 30–45% of the distinct two-transfer plans were never
evaluated; the fix `7f8ba52` restores them and changes the replay. The
verifier's own replay of the final code `22a179c` (14,116 s): planner
1914.7 (12.58 hits, 49.5 transfers) against the same baseline 1911.8,
**paired gain +2.90, 90% CI [−12.74, +18.40]**, robustness [9, 4, 7, 3,
11]. The "second run on the final code, byte-identical" claim was false:
the file was written 32 seconds after the first. The bar is failed under
both sets of numbers; nothing moves live. The entry above is not edited;
its replay numbers are superseded and not to be cited. Open for the
ruling: recording the final-code replay (a rerun was started into the
session scratchpad after the verdict) and re-verifying; the lost-FT
charge (the prereg's k-th value or the code's (k + 1)-th against
rolling); the five test gaps the verifier found. Report:
`worklog/cc_2026-10-19_S8.md` (correction section).

## 2026-10-19 — S11: share-of-team allocation with 2024/25 priors (`7111240` ruling, `47eed25` prereg rows and download record, `5c258e3` code; lane B)

RULING Step 11 (verbatim in `prereg/S11.md`) and RULING morning 19 Oct
item 5 (the 2024/25 download approved: vaastav `data/2024-25`
`merged_gw.csv`, `fixtures.csv`, `teams.csv` into `historical/2024-25/`,
gitignored; URL, fetch time and SHA-256 recorded in the prereg).
`tools/shares.py` (standard library only; the nightly never imports it),
`tests/test_S11.py`. Verifier: Claude Fable 5.1: first run **FAIL on check 6 only** (one surviving mutation, a test gap), re-verification **PASS** on every check (`worklog/verify_S11.md`). Not on master.
**Pre-registered test: PASS on both metrics; adopted by RULING landing + S11 item 2 as the share input to the xg half of `xp_v2` (not a decision input on its own; enters the past-season test of `xp_v2`, ruled once Step 10 lands).**

**Definitions, as pre-registered.** Player xG(t) = Σ over the club's
round-t fixtures of λ_team (S5's odds-implied λ, the fallback labelled) ×
shrunk share × expected minutes share; xA the same. Share s = own / team
xG over the fixtures the player appeared in (training rounds < t); prior
s0 = his 2024/25 share at the same club (exact vaastav name), else the
2024/25 club-position mean (180+ minutes), else the league-position mean;
shrunk share = Z s + (1 − Z) s0, Z = m / (m + k), m = minutes / 90 this
season, k = n (1 − r) / r from the split-half reliability of the share on
2024/25 (odd v even rounds, 45+ minutes in each half, n = mean minutes /
90 per half). Expected minutes share = P(start) × mean minutes per start
/ 90. Goals forecast = xG, assists = xA (finishing shrunk to 0); manager
changes "not modelled". Comparator = the same with Z = 1. Test: 2025/26
GW5–38 point-in-time (`canonical_at`, rounds < t), predicted starters
(P(start) ≥ 0.8) with a fixture, per-gameweek tie-corrected Spearman of
forecast v realised goals and assists, v2 − comparator, bootstrap over
gameweeks B = 10,000 seed 20261018, Holm across the two at 90% (the
smaller p at 95%, then the other at 90%, stop at the first failure); each
metric adopted separately only with its Holm-adjusted lower bound > 0.

**Measured.** k: xG share r = 0.734 ± 0.090, n = 8.77, k = 3.18; xA share
r = 0.715 ± 0.090, k = 3.49 (471 players). Goals: Spearman v2 − comparator
**+0.0061**, 90% [+0.0027, +0.0096], p = 0.0004, Holm 95% [+0.0021,
+0.0104] → **PASS** (0.268 → 0.274; better in 21 of 34 gameweeks).
Assists: **+0.0043**, 90% [+0.0004, +0.0083], p = 0.0698, Holm 90%
[+0.0004, +0.0083] → **PASS** (0.190 → 0.195; better in 20 of 34). Log
loss of P(goal) comparator − v2 +0.0066 [+0.0018, +0.0123]. Mean Z 0.55 at
GW5 → 0.89 at GW38; the prior is the player's own 2024/25 share for 58%
of the sampled player-weeks. Output `tools/out/shares/shares_test_2025-26.txt`
with `run.txt` (commit `7f72141`), three runs byte-identical. Nothing
adopted; the lane stops for Boris's acceptance (report, Decisions).
Tests: `test_fpl.py` 386 → 386; `tests/test_S11.py` 8; mutations 20 of
20 red (two first-round survivors were test gaps, closed).

Report: `worklog/cc_2026-10-19_S11.md`; verifier `worklog/verify_S11.md`.

## 2026-10-19 — bundle: the Thursday deadline-pass file, `tools/gw_pass.py` (`0df1443` / `a01c862` rulings, `ed1bbb6` prereg rows, `3029867` code; lane B)

RULING morning 19 Oct items 3 and 6 and RULING S8 verifier FAIL item (d)
(verbatim in `prereg/bundle.md`). `tools/gw_pass.py` (standard library
only; the nightly never imports it) composes, from the newest snapshot in
the data folder, one file `tools/out/gw_pass/gw<N>_pass.txt` with
`run.txt`: S5 `--live` (odds-implied λ and clean sheets, our GK/DEF), the
S7 chip table, the S8 top plans with the no-hit and buffer-3.0 lines
beside the baseline's choice (best one-week move or roll, never a hit;
where they differ the baseline is the default and the planner the note),
the S9 league report with the captain and effective-ownership tables,
own v xp_v2 XI, bench and captain side by side (`chips.xi_and_bench`,
captain = the highest projection in the XI), and the keeper line (own's
recorded P(start) beside S12's keeper lock, not adopted). A section with
a missing input or a failing tool says so and the pass continues;
nothing is substituted. Verifier: Claude Fable 5.1, three runs: FAIL on check 6 (the captain tie rule untested), FAIL on check 6 (three pinned terms untested), then **PASS** on every check (`worklog/verify_bundle.md`). Not on master;
information only, no bar, no adoption. First run on the 2026-10-18
export: the baseline Branthwaite → De Cuyper is the default, the planner's
Thomas → De Cuyper the note; own and xp_v2 share the captain (Haaland)
and differ in 8 of 15 slots; keeper lock 0.95 for both our keepers. The
record is Thursday's file (from Wednesday night's snapshot, refreshed
after Thursday's nightly). **Amendment 1** (Boris, 19 Oct morning,
verbatim in the prereg; `500dae7`): 1 free transfer confirmed for GW8,
printed beside the planner's estimate; three named rows under the top 5
with the same columns — Thiago → João Pedro by `planner.evaluate`
(accent-insensitive names; an illegal swap reported with its reason),
the roll, and the best single bench upgrade with GW8 valued under Bench
Boost (all 15 count; the outgoing player one of the four bench slots of
the GW8 XI by own) — on the 2026-10-18 export 1.55, 0.00 and 2.90
(Slater → Ayari). RULING landing + S11 item 3: the header's deadline from
`fpl.sqlite` `events.deadline_time`. Tests: `test_fpl.py` 386 → 386;
`tests/test_bundle.py` 6; mutations 18 of 18 red (the verifier's two rounds of
survivors - the captain tie rule, the Bench-Boost captain term, the
lost-FT term, the sqlite deadline - tested in `f6e4757` and `96b9dfd`).

Report: `worklog/cc_2026-10-19_bundle.md`; verifier `worklog/verify_bundle.md`.

## 2026-10-19 — S8 record (RULING S8 verifier FAIL items (a)–(d), RULING morning 19 Oct item 2): the final-code replay `s8_run3` and the two exploratory lines (`7f72141` code; lane B)

RULING S8 verifier FAIL (verbatim in `prereg/S8.md`): the first replay
recorded on 19 Oct (planner 1919.5, +7.68 [−6.58, +22.06]) came from the
first commit's candidate generator, which dropped 30–45% of the distinct
two-transfer plans; that entry stays above, marked as the buggy generator's.
The replay was rerun on the final code (`tools/planner.py` at `7f72141`,
unchanged since; `tools/out/planner/s8_run3/run.txt`: commit `7f72141`, 0
modified tracked files, 06:39–10:58 UTC) with the five verifier test gaps
closed first (item (c), `5423434`, `7f72141`) and the lost-FT reading
recorded in the prereg (item (b): the schedule's (k + 1)-th value when k are
banked; no number changes).

**The S8 result (item (a)), 2025/26 GW2–38, 50 squads (seed 7):** planner
**1914.7** points per squad net of hits (12.6 hits, 49.5 transfers),
baseline 1911.8 (37.0 transfers, never a hit); **paired gain +2.90, 90% CI
[−12.74, +18.40]** (bootstrap over squads, B = 10,000, seed 20261018);
pre-registered bar (mean ≥ +10 and lower bound > 0): **FAIL**; robustness
(first five squads) [9, 4, 7, 3, 11] of 37 weeks. Identical to the
verifier's own in-process replay of the same code. Nothing is adopted; the
planner stays a screen (item (d)): in the Thursday bundle its top plan
prints beside the baseline's choice and the no-hit line, the baseline the
default where they differ.

**Exploratory lines (RULING morning 19 Oct item 2; no bar, no adoption),
the same replay, squads and seed:**

| variant | planner points per squad | hits | transfers | paired gain v baseline, 90% CI | robustness |
|---|---|---|---|---|---|
| pre-registered (hit buffer 1.5) | 1914.7 | 12.6 | 49.5 | +2.90 [−12.74, +18.40] | [9, 4, 7, 3, 11] |
| hit buffer 3.0 | 1912.3 | 12.7 | 49.6 | +0.48 [−14.26, +15.36] | [11, 10, 6, 3, 11] |
| no hits | 1920.8 | 0 | 36.9 | +9.00 [−4.74, +22.56] | [2, 3, 2, 2, 3] |

Reading, stated without inference: raising the buffer to 3.0 changes
almost nothing (the hits the rule refuses are replaced by other hits); the
no-hit planner makes as many transfers as the baseline (36.9 against 37.0) and
scores 9.0 points per squad more, an interval still through zero, with the
decay flags down to 2–3 weeks of 37 (the hits, not the look-ahead, were the
unstable part). Provenance: `tools/out/planner/s8_nohits/`
and `s8_buffer3/` with `run.txt` at `7f72141`. Live (export of
2026-10-18, 1 free transfer, confirmed by Boris): the top plan Thomas → De
Cuyper, unchanged. Report: `worklog/cc_2026-10-19_S8.md` (the record
section); verifier `worklog/verify_S8.md` (the re-verification).

## 2026-10-19 — S6b: the xp_v2 past-season test, 2025/26 re-scored under the 2026/27 rules (`84a2c9f` ruling, `841c4bc` prereg rows, `37c6493` code; lane B)

RULING S6b (verbatim in `prereg/S6b.md`): `tools/xp_v2_replay.py` (standard
library only; the nightly never imports it), `tests/test_S6b.py`. Verifier:
Claude Fable 5.1, **PASS** on every check. Not on master. **Pre-registered test: PASS; adoption needs
Boris's acceptance in chat (ruling 5).**

**Definitions, as pre-registered.** Outcomes = Step 10's re-scoring
(`tools/rules.py normalise`, lane A's downloads with their recorded hashes),
points and minutes per player-gameweek. own_proxy = `project_reliability`
on the harness's training inputs (the rebuildable `bottomup` S7 and S8
replayed); it lacks live own's form term, minutes-reliability scaling,
pre-deadline FDR adjustment, and `chance_next_round` and `status`. xp_v2 =
P(start) × (E_xg + E_bl) / 2 + P(sub) × E[pts | sub] (S6's equal blend):
P(start) the current minutes model; E_bl | start = S5's `bottomup_lambda`
/ P(start); E_xg | start = `project_xg`'s terms with S11's allocation for
goals and assists, S5's odds-implied clean sheet, appearance 2, DEFCON by
the hit-rate rule, bonus by the ICT percentile; P(sub) and E[pts | sub] as
S6's `sub_inputs` on the raw rows; the recording gate on both. Test: S7's
50 squads (seed 7), fixed, no transfers or chips; each gameweek each model
picks the XI and captain (`chips.xi_and_bench`, the captain the highest in
the XI), realised points with `rule_autosubs` on the re-scored minutes and
the captain doubled; per gameweek the mean over squads of (xp_v2 −
own_proxy); bootstrap over gameweeks B = 10,000, 90%, seed 20261018; pass
= lower bound > 0. Secondary: Spearman and MAE among predicted starters.

**Measured (GW5–38).** Realised points per squad per gameweek: own_proxy
40.22, xp_v2 40.57, **+0.358, 90% CI [+0.126, +0.592]** (p 0.012; better
in 27 of 34 gameweeks) → **PASS**; season 1367.4 → 1379.5, **+12.2 per
squad**. Same XI in 71% and same captain in 62% of squad-gameweeks.
Spearman among starters 0.124 → 0.189, +0.065 [+0.049, +0.080]; MAE
−0.008 [−0.023, +0.006]. Output `tools/out/xp_v2_replay/` with `run.txt`
(commit `37c6493`), two runs byte-identical, 13 s. Nothing changes live
until Boris accepts (report, Decisions). Tests: `test_fpl.py` 386 → 386;
`tests/test_S6b.py` 6; mutations 18 of 18 red (seven first-round
survivors were test gaps, closed).

Report: `worklog/cc_2026-10-19_S6b.md`; verifier `worklog/verify_S6b.md`.

## 2026-10-19 — RULING S6b acceptance + lanes merge: xp_v2 as tested accepted for XI and captain from GW8; S6c and the revert rule; lane B closes (verbatim in `prereg/S6b.md`; lane B)

1. **Accepted:** xp_v2 as tested in S6b (S11's shares in the xg half, S5's
   bottomup_lambda in the bottomup half, P(start) from the current minutes
   model) picks the XI and captain from GW8; own keeps being recorded
   nightly and is printed beside xp_v2 at every deadline, both compared
   weekly in grading; vetoes on hard facts as before. If the live forecast
   cannot use S11's shares by the GW8 pass, own picks GW8 (today the live
   xp_v2 reads the recorded xg rows; the S6b allocation exists only in the
   replay — an open item in the handover).
2. **S6c, a safety check (queued):** own_rebuilt = live own's formula with
   every rebuildable input (the form term, the minutes-reliability scaling,
   the FDR adjustment from the file's end-of-season FDR), status and chance
   as available for both sides; the same squads, metric and bootstrap as
   S6b; the switch is suspended for GW8 only if the 90% upper bound of
   (xp_v2 − own_rebuilt) is below 0; 2026/27 GW5–7 recorded own against
   xp_v2 as tested printed as information.
3. **Revert rule, fixed now:** at the GW10 checkpoint, if the live paired
   decision metric over GW8–10 has its 90% upper bound below 0, own
   returns.
4. **Lanes merge:** lane B's last task; the handover is in
   `worklog/SESSION_STATE_B.md` (open items: S6c; the live "xp_v2 as
   tested" forecast in the bundle; the bundle runs Thursday about 18:00
   and Friday morning with the files committed under `worklog/gw_pass/gw8/`;
   the next landing of S8, S11, S12, S13, S6b, S6c, the bundle and the
   CLAUDE.md provenance line; Step 14). `lane-b` pushed; `C:\GIT\FPL-b`
   and its `tools/out` left untouched.

## 2026-10-19 — S6c: the safety check, xp_v2 as tested against own_rebuilt (`d662656` prereg, `11c262c` / `28d0578` code; the merged session)

**What.** `tools/xp_v2_replay.py --s6c`: S6b's 50 squads (seed 7), metric
and bootstrap (B 10,000, seed 20261018, 90%) on 2025/26 GW5–38 re-scored
under the 2026/27 rules, with own_rebuilt in own_proxy's place.
own_rebuilt = live own's `project()` as `record_status` calls it: the form
term over rounds t−4..t−1 shrunk to the 2024/25 personal prior (full name,
one element, 450+ minutes, keyed by the 2025/26 `web_name`), else the
positional prior; the minutes-reliability scaling; the FDR adjustment from
`fixtures.csv`'s end-of-season FDR; status and chance taken as available.
It lacks the pre-deadline FDR, status and `chance_next_round`, personal
priors before 2024/25, and FPL-id identity for the personal prior.

**Measured.** xp_v2 − own_rebuilt **+0.515 per squad per gameweek, 90% CI
[+0.213, +0.816]** (p 0.0068, n 34); season +17.5 per squad (own_rebuilt
1362.0, xp_v2 1379.5, own_proxy 1367.4). The ruling's line: upper bound
+0.816 ≥ 0 → **GW8 SWITCH STANDS**. Information: own_rebuilt − own_proxy
−0.158 [−0.455, +0.141]; Spearman among starters +0.0154 [−0.0120,
+0.0421]; MAE −0.141 [−0.256, −0.036]; same XI 0.64, same captain 0.42.
2026/27 on our squad (information): GW5 own 54, GW6 own 59, GW7 not locked
down; xp_v2 as tested printed "not available" until S6d. Output
`tools/out/s6c/` with `run.txt` (commit `28d0578`, 0 modified files, 14 s).
S6b reproduces on this checkout byte for byte.

**Tests.** 652 → 660 by discovery (`tests/test_S6c.py`, 8 tests);
`test_fpl.py` untouched. The first code commit failed `test_fpl`'s
ProjectionLogKey guard (the GW5–7 print read the log directly); fixed in
`28d0578` through `fpl_edge.forecasts(read_log(...), d)`. Mutations 16 of
18 red; 2 equivalent (`personal_priors` and `project` repeat the 450- and
45-minute guards).

Report: `worklog/cc_2026-10-19_S6c.md`; verifier `worklog/verify_S6c.md`.

## 2026-10-19 — S6d: the live "xp_v2 as tested" forecast in the bundle (`9fa7ab1` prereg, `4d2d1c7` / `a1595e4` code, `822d324` tests; the merged session)

**What.** `tools/xp_v2_live.py`: `core()` is S6b's `Replay.xp_v2` term by
term (on S6b's 2025/26 inputs it returns S6b's numbers exactly at GW5, 21
and 38, max |difference| 0); `forecast()` feeds it one 2026/27 export: the
training slice truncated to the export's gameweek, S11's shares from the
export's rows and S11's `Prior` on 2025/26 (last season, keyed by `code`,
else the full name), S5's lambdas from the newest Odds API snapshot before
the deadline (else the fallback), the current minutes model, the status
gate, P(sub) × chance. `tools/gw_pass.py` section 5 prints our XI, bench
order and captain by own and by xp_v2 as tested, xp_v2 as tested the
default from GW8 (RULING S6b acceptance point 1), and "own picks GW8" when
an input is missing; the keeper line adds xp_v2. `--s6c`'s GW5–7 print
gains the live column (football-data 2026/27 book, fetched 18 Oct).

**Measured (information).** GW8 from `fpl_export_gw7_2026-10-19` and
`odds_2026-10-19T0613Z` (10 of 10 fixtures from odds): 285 players; our
squad: own Haaland captain (4.44) in a 5-3-2, xp_v2 as tested Saka (6.00)
in a 3-4-3 with Kelleher in goal. 2026/27 on our squad: GW5 own 54, xp_v2
54; GW6 own 59, xp_v2 61; GW7 not locked down.

**Tests.** 660 → 667 by discovery (`tests/test_S6d.py`, 7 tests;
`tests/test_S6c.py` asserts captain names); `test_fpl.py` untouched.
Mutations 15 of 16 red, 1 equivalent (the verifier's test gap, the 45-minute gate in `core()`, closed in `822d324`) (target rows in `export_rows` cannot
reach `core()`, which reads rounds below the target).

**For the chat.** The live prior season is 2025/26 by BUILD_PLAN.md Step
11; lane B's handover named 2024/25.

Report: `worklog/cc_2026-10-19_S6d.md`; verifier `worklog/verify_S6d.md`.

## 2026-10-19 — GW5–7 retro reconciled with the official scores (RULING 19 Oct afternoon, point 6; no code change)

The S6c/S6d print takes each gameweek's 15 from `picks` (GW6 = the
post-wildcard squad), the official `player_gw` points (Σ multiplier × points
= `entry_gw.points`: GW5 60, GW6 49) and `rule_autosubs` on minutes (FPL
made no autosubs for us in GW5 or GW6, and all 15 played both weeks). The
gap is selection on the same 15 only: GW6 own 59 (Verbruggen for Kelleher
+7, Thomas for Muharemović +2, Tarkowski captain +1), xp_v2 61 (the same
two plus Rudoni for Thiago +3, Saka captain); GW5 both 54 (Kinsky for
Verbruggen −4, Ndiaye for Mitchell −2). Found on the way:
`entry_gw.points_on_bench` for GW6 reads 11 against a 22-point bench, a
provisional row (`fetched_at_utc` NULL) that S2b re-fetches. Detail in
`worklog/cc_2026-10-19_S6c.md` and `cc_2026-10-19_S6d.md`.

## 2026-10-19 — S14: points distributions, the PMF of xp_v2 as tested (`c896f99` ruling, `fc56fd5` option (a), `15e18fa` prereg rows, `0def550` code; the merged session)

**What.** `tools/points_pmf.py`: per player-gameweek, P(start) × (½ X + ½ L)
+ P(sub) × U + the rest at 0.
- X, the xg half: Poisson goals and assists at S11's per-fixture rates; a
  Bernoulli clean sheet at S5's λ; DEFCON at the hit rate; the bonus
  empirical by returns cell, tilted to 0.8 × the ICT percentile.
- L, the bottomup half: `project_reliability`'s xGI; the GK/DEF clean sheet
  and goals conceded from one Poisson count; logistic DEFCON.
- U: the empirical sub points.
- No saves term: "xp_v2 + saves" is a GW10-checkpoint item, BUILD_PLAN
  Step 20.

The mean is xp_v2 by construction. `xp_v2_live.core`'s detail now carries
each fixture's terms (numbers unchanged). The bundle gains section 7, the
captain table (mean, P(≥10), P(≥15), p90), information only.

**Measured (2025/26 GW5–38 re-scored).**
- Brier(per-position haul rate) − Brier(PMF) for P(≥10): **+0.00118 per
  gameweek, 90% CI [+0.00070, +0.00178]** (p 0.0001; better in 27 of 34
  gameweeks).
- 10+ hauls predicted 403.6 against 449 actual (−10.1%, within ±15%).
- **Both conditions met: PASS**, information only until Boris accepts.
- Mean check: max |E[PMF] − xp_v2| 9.85e-12.
- 15+ (information): +0.00006 [+0.00002, +0.00010], predicted 47.0 against
  75: thin tails.
- 49 player-gameweeks with P(start) + P(sub) > 1 took independent parts.
- Output `tools/out/points_pmf/` with `run.txt` at `0def550`.
- Live GW8 (data `bd724ca`): Saka mean 6.00, P(≥10) 0.186, P(≥15) 0.052,
  p90 12 at the top of our 15.

**Tests.** 676 → 686 by discovery (`tests/test_S14.py`, 10 tests);
`test_fpl.py` untouched; mutations 18 of 18 red.

Report: `worklog/cc_2026-10-19_S14.md`; verifier `worklog/verify_S14.md`.

## 2026-10-19 — RULING S14 (Boris accepts) + Part F; S14 amendment 1, the options within 0.3 xP (`677f34e` ruling, `3de32ff` amendment, `282f7e4` code)

S14 accepted as information: the captain table prints in the GW8 bundle;
the captain rule is unchanged (highest xp_v2 in the XI). Amendment 1:
section 7 lists every other XI player whose xp_v2 is within 0.3 of xp_v2's
captain, beside him (xp_v2, mean, P(≥10), P(≥15), p90). There is no
tie-break, and no S14 or S6d number moved. Live GW8: Saka 6.00, option
Calafiori 5.83; Haaland 5.68 and Mbeumo 5.67 just outside. Suite 686 →
687; mutations 6 of 6 red; verifier PASS (`worklog/verify_S14_amend1.md`).
RULINGS PART F are verbatim in BUILD_PLAN.md "Part F - queued rulings",
queued after the GW8 queue. F-A (12 dry runs per UTC day) applies now, and
W1b's cap moves to 12 when W1b is worked.

## 2026-10-19 — W2 amendment 2: any exception inside a section ends SKIPPED (`a78e2e7` prereg, `c21e0e0` code; on `w2-wip`)

- RULING 19 Oct evening, point 3. `fpl_sections.py` catches any exception
  per section: `<SECTION> SKIPPED: <type>: <message>`; the other section
  still runs; the CLI exits 0; check 31 WARNs; never a red night. A missing
  input's line is unchanged.
- Flag rule unchanged (event 2 only); the stand-in time-zone variant is left
  to the Linux dry run.
- Measured: suite 625 → 626; the new test red on the old code; mutations
  3 of 3; verifier PASS (Fable 5.1, `worklog/verify_W2a2.md`) with a
  six-source record on real data identical apart from the clock.

## 2026-10-19 — W3 (F-B): xp_v2 recorded nightly; CAPTAIN, BAN RISK and REALISED sections (`ccb5882` prereg; `66ae89a`, `09b3a50` code; on `w3-wip`, not merged)

- **Source `xp_v2`** (the seventh): xp_v2 as tested for the next gameweek.
  - It comes from runner copies by syntax tree of `tools/xp_v2_live.py`'s
    closure (`fpl_xpv2`, `fpl_xpr`, `fpl_shares`, `fpl_xpv`; odds from W2's
    `fpl_lambda`).
  - The record never opens the database.
  - Last season's S11 prior is the committed `priors/s11_prior_2025-26.json`
    (`tools/make_prior.py`, input SHA-256s recorded).
  - The export's `all_players` gains `code`, `first_name` and
    `second_name`.
  - A missing prior file or key is a RECORD SKIP (WARN).
- **Sections** (`fpl_squad.py`, after CHIPS and LEAGUE):
  - CAPTAIN: Step 14's table and the options within 0.3 xP.
  - BAN RISK: S12's rule, one booking from a ban; the position mean is the
    pooled rate.
  - REALISED: from GW8, own v xp_v2 on our squad from the recorded rows.
- **Measured:**
  - Real GW8: identical to the tool (285 players, max |diff| 0.0).
  - The six existing sources are unchanged on real data and at simulated
    GW10, 20 and 38.
  - CAPTAIN equals gw_pass section 7.
  - Suite 699 → 716; mutations 19 of 19, plus the verifier's survivor
    closed.
  - Verifier PASS (Fable 5.1, `worklog/verify_W3.md`).
- **Open for Boris before the merge (by Thu 29 Oct):**
  - the prior file on master and the export keys;
  - GW8's xp_v2 in REALISED;
  - the ban line's finished-fixture rule.

---

## 2026-10-19 — S10b (F-C): 2023/24 and 2024/25 re-scored under the 2026/27 rules (`c0116fe` prereg, `5918f02` downloads, `a2902f9` code; on `s10b-wip`)

- **Downloads (approved in F-C):** 11 files, recorded in
  `worklog/downloads_2026-10-19b.md`: vaastav 2022-23 to 2024-25 and
  football-data E0 2023-24 and 2024-25.
- **Method:** `tools/rules.py --season`. The claim under test, that each
  season's own table is the 2026/27 table without the DEFCON category,
  holds exactly:
  - 2023-24: 11,086 of 11,086 player-gameweeks within ±1, all exact;
  - 2024-25: 11,431 of 11,431, all exact; 322 manager rows out.
  - Bar ≥ 0.99: PASS for both.
  - Neither season has a goalkeeper goal, so that value is untested.
- **Re-scores** under the 2026/27 table and positions (by code; DEFCON
  missing and flagged; bonus official): 28,742 and 26,919 rows in
  `tools/out/rules_<season>/`.
- **Checks:** the 2025/26 path byte-identical to Step 10; suite 692;
  mutations 8 of 8; verifier PASS (`worklog/verify_S10b.md`).

## 2026-10-19 — S6e (F-E): xp_v2 + saves, the 2025/26 test FAILS (`16f6605` prereg, `87f6282` code; on `s6e-wip`)

- **Model:** for goalkeepers, xp_v2 + P(start) × E[saves | start] / 3, with
  S11's shrink (k from 2024/25 split-half, 33.3) and the λ_opp ratio.
- **Primary** (keeper points on S7's 50 squads, + saves − xp_v2):
  −0.101 per squad per gameweek, 90% CI [−0.197, −0.007] → **FAIL**; season
  −3.4.
- **Information:** keeper MAE +0.393 [+0.340, +0.444] (worse); the choice
  differs in 13% of squad-gameweeks.
- **Not adopted.** The ruled E[saves]/3 overstates E[floor(saves/3)]; a
  discretised variant would need its own test. The 2024/25 run waits on
  the harness (shared with the parked F-D).
- **Checks:** suite 692; mutations 6 of 6 after the test-gap fix; verifier
  PASS (`worklog/verify_S6e.md`).
## 2026-10-20 — S15 (F-G): the unified squad builder passes its A/B and is accepted (`ae1d368`, `3b31599` prereg; `6f362a8`, `91f401d` code; on `s15-wip`)

- **A/B:** 68 hypothetical wildcards (2025/26 and 2024/25 GW5–38), the
  same xp_v2 horizon matrix for both sides. Builder − frozen three-layer
  rule: +33.31 window points per date, 90% CI [+25.29, +41.54].
  - The builder is ≥ the rule on 0.78 of dates, and its projected value is
    ≥ the rule's on every date → **PASS**.
  - Per season +23.94 / +42.68; non-overlapping dates +44.75 [+24.08,
    +66.00].
  - The builder never picks 4-3-3 in week t (cost 1.66); the GK+DEF cap
    costs 0.49 projected.
  - The frozen rule leaves budget unspent: part of the edge.
- **Fix before any result:** 2024/25's assistant-manager rows (AM, from
  GW23) leave the market.
- **Checks:** verifier PASS (Fable 5.1; full regeneration byte-identical);
  mutations 18 of 18.
- **Accepted** (Ruling, Tue 20 Oct, point 2): `tools/builder.py` is the
  default for Free Hit and Wildcard builds, the GK+DEF cap on live with its
  cost printed and the three-layer rule's squad beside it. Not used for
  GW8.

## 2026-10-20 — S8c: the live no-hit planner on xp_v2 for the GW8 bundle; S15 amendment 2, the rule's squad beside the builder's (`de8ca68`, `5c90e08` preregs; `7773a58`, `50e89dd`, `615b35b` code; on `s8c-wip`)

- **Built (tools only):**
  - `tools/planner_live.py`: S8's `rank_plans` unchanged on S15's live
    xp_v2 horizon matrix, with each fixture's source printed. 1 FT, no
    hits, decay 0.85, Boris's schedule. The simple rule is printed
    beside it, and the GW8 Bench Boost re-score (top 3) as information.
  - `tools/gw_pass.py` section 3: the planner is the default. The ruling's
    fallback (S8's planner and the simple rule) is printed when an input
    is missing.
  - `tools/builder.py` live: prints the frozen three-layer rule's squad,
    its spend, its objective and builder − rule. The rule's squad is a
    start when it is cap-legal.
- **Measured (read-only, GW8):**
  - planner default Branthwaite → De Cuyper, 4.17;
  - simple rule Tarkowski → Gabriel, +2.18 in week t;
  - lambdas: week t 10 odds; later weeks 10 odds + 40 fallback;
  - `--freehit`: builder 65.93 v rule 61.98 (spent 87.2), +3.95; the cap
    costs 0.00.
- **Checks:** suite 727 → 756; mutations 11 of 11 and 6 of 6; verifier
  PASS (`worklog/verify_S8c.md`, Fable 5.1). Its recomputation matches
  326 plans to 1e-13; 9 of its 11 mutations went red, and the 2
  survivors are toy-coverage gaps.

## 2026-10-20 — S8c amendment 1: two test gaps and the GK+DEF cap flag (Ruling, Tue 20 Oct afternoon; `9ed7919` prereg; `52b2a65` code; on `s8c-wip`)

- **Point 2 (tests only):**
  - a toy fixture with no odds price prints "fallback";
  - under `--bb` the rule is scored with the bench at full weight.
  - Together they close the S8c verifier's two surviving mutations.
- **Point 3 (print only):** `tools/capflag.py`. Every printed squad or
  suggested move over the 2-per-club GK+DEF cap ends with "breaks the
  cap: ARS 3". It covers the live planner, S8's planner, the bundle
  (planner section and our 15) and the builder. No rule, ranking or plan
  changed.
- **Measured (GW8, data `63e6a44`):**
  - nothing the planner or the bundle suggests breaks the cap (default
    Branthwaite → De Cuyper; simple rule Tarkowski → Gabriel);
  - only the three-layer rule's squad does (ARS 3);
  - the outputs are byte-identical to `ca96b6a` apart from that flag.
- **Checks:** suite 756 → 764; mutations 19 of 19; verifier PASS
  (`worklog/verify_S8c_a1.md`, Fable 5.1; 15 of its 16 mutations red, one
  sort-order coverage note).

## 2026-10-20 — S8c amendment 3: the bundle writes xp_v2_all.csv (Ruling, Tue 20 Oct night, point 3; `6e7c918` prereg; `ea95cf6` code; on `s8c-wip`)

- **Built:** `tools/gw_pass.py` also writes `xp_v2_all.csv` in the same
  run: one row per export player, with id, name, team, position, xp_v2,
  P(start) and the lambda source. Floats are exact. Players not forecast
  are at 0 and marked "not forecast". It is recorded in `run.txt`. The
  print is unchanged.
- **Measured (GW8, data `63e6a44`):** 668 rows, of which 277 are forecast
  (all from odds). Haaland is "not forecast". The print is byte-identical
  to before, apart from the stamp.
- **Checks:** suite 764 → 767; mutations 8 of 8; verifier PASS
  (`worklog/verify_S8c_a3.md`, Fable 5.1; 7 of its 9 mutations red, two
  toy gaps). This commit is Thursday's bundle commit.

## 2026-10-20 — S8c amendment 3, point 3 clarified: every CSV value is the picker's (`65d6797` prereg; `2ff26dd` tests; on `s8c-wip`)

- **The value:** the bundle's xp_v2 XI picker (`chips.xi_and_bench`) uses
  `pts.get(id, 0.0)`. A player xp_v2 does not forecast is therefore used
  at 0.0, which is the CSV's value with the flag "not forecast". No tool
  changed.
- **The test:** it captures the picker's values in the bundle's own run,
  for our 15 including one not-forecast player. It puts every other
  export player through the same picker. Red with a not-forecast value
  of 0.5, and with a rounded xp_v2.
- **Checks:** suite 767 → 768. Verifier PASS (`worklog/verify_S8c_a3b.md`,
  Fable 5.1). On the real data, all 668 rows equal the picker's values,
  Haaland (411, in our 15) at 0.0. 4 of its 4 mutations red. This commit
  is Thursday's bundle commit.

## 2026-10-20 — S8c amendment 4: "if he plays" for our flagged players (Ruling, Tue 20 Oct, 21:00 Prague, point 2; `6a46a79` prereg; `4d4bfa9` code; on `s8c-wip`)

- **Built:** the bundle's section 5 ends with an information block for
  every player in our 15 whose status is not 'a': status, chance and
  news, then xp_v2 and own as if available, and his captain-table place.
  - Only the status gate is lifted: `xp_v2_live` gains `lift`; own is the
    record branch.
  - The picks, the CSV and the grading keep the gate.
- **Measured (GW8):** Haaland (d, 75%) if he plays: xp_v2 4.25, own 4.44,
  captain table 9 of 15. The CSV and the rest of the print are unchanged.
- **Checks:** suite 768 → 773; mutations 8 of 9; verifier PASS
  (`worklog/verify_S8c_a4.md`, Fable 5.1; its independent `core` recompute
  differs by 0). This commit is Thursday's bundle commit.

## 2026-10-20 — S8b (F-F): the no-hit planner on xp_v2 passes on 2024/25 and is accepted (`bd4d044` prereg; `401fb20` code, `7580cf2` tests; on `s8b-wip`)

- **Test:** S8's replay loop unchanged, hits forbidden, decay 0.85,
  Boris's schedule; 2024/25 GW2–38, S7's 50 squads, 1 FT, no chips;
  xp_v2 as tested over six weeks (week t S5's odds lambdas, else the
  fallback; weeks t+1..t+5 the origin's fallback); outcomes S10b's
  re-score under the 2026/27 table (no DEFCON in 2024/25).
- **Measured:** planner 2074.9 v baseline 2055.3 points per squad-season;
  paired gain **+19.58, 90% CI [+1.28, +38.70]** → **PASS** (bar: mean
  ≥ +5 and lower bound > 0). Transfers 37 on both sides, hits 0.
  - Decay 0.80 or 0.90 chose a different plan in 7, 3, 5, 8, 6 of 37
    weeks (first 5 squads).
- **Checks:** suite 709 → 715; mutations 13 of 14 (one equivalent);
  verifier PASS (`worklog/verify_S8b.md`, Fable 5.1), its 5-squad rerun
  reproducing the run.
- **Accepted** (Ruling, Tue 20 Oct, point 1): from GW8 the no-hit planner
  on xp_v2 is the default transfer suggestion, the simple rule printed
  beside it; hits stay a manual call. The live tool is S8c.

## 2026-10-20 — S2b done: the final re-fetch until data_checked, merged, real dispatch green (`ce357fb`; data `63e6a44`)

**Merged** `ce357fb` (`s2b-wip` `434df0b`); tag `pre-S2b` = `5c90e08`.

**Built:**
- `events.data_checked_seen_utc` is set the first time the sync sees
  data_checked = 1, and never changed after.
- A stored `player_gw`, `entry_gw` or `picks` row is final only if it was
  fetched after that time; otherwise the sync re-fetches it.
- `picks.fetched_at_utc` was added.
- Check 22 now reconciles every locked-down gameweek.

**Measured:**
- tests 687 → 708;
- the dry run (`data-dryrun` `4b199eb`) and the verifier PASS
  (`worklog/verify_S2b.md`, Fable 5.1).
- **The real dispatch,** `63e6a44` (13:01 UTC):
  - STATUS OK 29/29; 73 calls, all HTTP 200 (25 + 48).
  - GW1–6 first sight 13:00:50, every row fetched after it; GW7 still
    open.
- **Stored v final, entry_gw points:**
  - GW3: 7 of 7 managers moved, +6 to +21;
  - GW4: 6 of 7, +2 to +11;
  - GW6: 5 of 7, +1 to +6;
  - GW1, 2, 5: none.
  - Our GW3 is 53 → 59, GW4 58 → 64, and GW6 bench 11 → 22.
- player_gw total_points unchanged GW1–7; `automatic_subs` 0 → 18 rows.
- **Earlier results re-run** on the before and after databases (same
  exports and log):
  - S4's 2026/27 backtest, S5's 2026/27 condition, S6's xp_v2
    development and validation, and the S6c GW5–7 print are identical.
  - S9's league report loses its 18 provisional warnings. Its sigma_d
    18.03, our sigma 13.76 and line 102.0 stand. Three rivals' GW6 XIs now
    count FPL's autosubs, and P(above) moves by −0.067 to −0.018.

Report: `worklog/cc_2026-10-19_S2b.md`; after: `worklog/cc_2026-10-20_S2b_after.md`.

## 2026-10-20 — W3 amendment 1: fixtures.finished_provisional, ban risk on provisional results, GW8 graded from the bundle (`0596125` prereg; `aea1f42` code; on `w3-wip`, not merged)

- **Built:**
  - `fixtures.finished_provisional` is appended last (1/0/NULL from the
    API).
  - BAN RISK counts results FPL has ended but not yet marked finished,
    labelled "provisional"; matches in progress do not count.
  - REALISED grades GW8's xp_v2 from `worklog/gw_pass/gw8/` at its newest
    commit before the deadline, labelled "source: GW8 bundle <commit>".
    It grades only when the bundle's 15 is our GW8 15.
  - The nightly's master checkout fetches the full history.
- **Measured:**
  - suite 737 → 748; mutations 14 of 15 (one equivalent);
  - the projection log is byte-identical under a frozen clock (verifier).
  - On the real data, BAN RISK lists Thiago: 4 cautions, P(ban) 0.444
    for a GW9 ban.
- **Verifier:** PASS (`worklog/verify_W3_a1.md`, Fable 5.1). Merge by Thu
  29 Oct via `dry/W3`.

## 2026-10-20 — W3 amendment 2: GW8 graded from the bundle's xp_v2_all.csv (Ruling, Tue 20 Oct night; `6e7c918` prereg; `bbe770a` code; on `w3-wip`, not merged)

- **Built:** REALISED reads `worklog/gw_pass/gw8/xp_v2_all.csv` at the
  newest commit where both the committer time and `run.txt`'s end are
  before the deadline, and `run.txt` records the CSV's SHA-256.
  - Our actual GW8 15; own from the log, xp_v2 from the CSV;
    `realised_on` for both.
  - Any of the 15 missing from the CSV gives "not recorded".
  - Amendment 1's text parser is removed.
- **Measured:**
  - suite 748 → 749; mutations 8 of 8;
  - the real GW8 CSV (668 players, from `s8c-wip` `ea95cf6`) reads end to
    end;
  - the projection log is byte-identical under a frozen clock
    (verifier).
- **Verifier:** PASS (`worklog/verify_W3_a2.md`, Fable 5.1).
## 2026-10-20 — S2b after-measurement: corrections (amends the entry "S2b done" above; Ruling, Tue 20 Oct night, point 1)

The verifier on the after-measurement (`worklog/verify_S2b_after.md`, Fable
5.1) gave WARN for four slips. Every number in the entry above reproduces,
except one:
- **Corrected:** P(above) moves by **−0.069 to −0.018**, not −0.067 to
  −0.018. The largest move is Revelstoke FC, 0.500 → 0.431.
- **Not in the entry or the report, now added to the report:**
  - expected_goals (8 / 8 / 7 cells) and expected_assists (5 / 4 / 2) also
    moved, in GW4 / GW6 / GW7;
  - `ruleset` NULL → '2026-27' on every re-fetched GW1–6 row;
  - the fetch times run to 13:01:33.
- **Also re-run (the verifier's runs):**
  - S6d's GW8 forecast moves by at most 0.03 xP (Saka 6.02 → 6.04), and
    two adjacent pairs swap rank; information only.
  - S7 is identical, and so are the calibration lines.

The report `worklog/cc_2026-10-20_S2b_after.md` is corrected in place.

## 2026-10-21 — W1b done: automatic dry runs by push, merged, real run green, final verifier PASS (`f367cbd`; data `7dbc319`)

**Merged** `f367cbd` (`w1b-wip` `dd10f24`, tree identical). Tag `pre-W1b` = `87485f3`.

**Built:**
- A push to `dry/<item>` runs the nightly as a dry run. Its result goes to
  `data-dryrun-<item>`, and the Odds API key is not passed.
- The `--due` gate (`fpl_dryrun.py`) skips a dry run, green, in the quiet
  windows: 21:30 UTC until the night's commit (04:00 at the latest), and
  within 1 hour of a deadline. It also skips once 12 dry runs, push and
  manual together, have run that UTC day (RULINGS PART F, F-A; it was 6).
- A real run never reaches the gate.

**Measured:**
- tests 708 → 739; Boris's dry run #40 green (`data-dryrun` `516326d`).
- **The real run** (Boris's dispatch, 14:18 UTC, data `7dbc319`):
  - STATUS OK 29/29; 739 tests;
  - RECORD own 276, xg/minutes/bottomup 256, fpl_ep 668;
  - odds 20 events, 472 credits left;
  - 3 core calls: GW1–7 are all final now.
- The projection log is last night's byte for byte, plus 1,712 GW8 rows,
  all made before the deadline.

**Verifiers** (Fable 5.1), all PASS:
- the pre-check (`verify_W1b_pre.md`);
- the delta (`verify_W1b.md`);
- the fix of its two slips (`verify_W1b_fix.md`);
- the final on the real run (`verify_W1b_final.md`).

Report: `worklog/cc_2026-10-19_W1b.md`.

## 2026-10-21 — W2 amendment 3: the multiplier check reads the chip as entry_gw stores it (`5d4ad2b` prereg on master, `ba138c7` code; on `w2-wip`)

- Boris's message on dry/W2's check 31, verbatim in `prereg/W2.md`.
- The cause: `check_multipliers` took the chip from the totals chain, which
  cannot settle the newest gameweek (GW7, no GW8 row yet), so every GW7
  chip read None. It was not one chip per entry: `entry_gw` holds both of
  4866471's chips.
- Our own GW7 Triple Captain fails the old lookup the same way; it was not
  reached. The offline `tools/league.py` on master carries the same
  lookup.
- The fix: `load` passes the stored `entry_gw` rows to the check, one line
  in `tools/league.py` and one in `fpl_league.py`. Nothing else changes.
- Measured:
  - suite 751 → 752, OK bare and with the data;
  - the new test (chips in two consecutive gameweeks, both row orders,
    both modules) red on the old lookup;
  - mutations 3 of 3 red;
  - real data `7dbc319`: CHIPS OK 37 lines, LEAGUE OK 58 lines;
  - dry/W2 at `ba138c7` → data-dryrun-W2 `62ce283`: checks 29/30, check 31
    OK; the one WARN is check 30, odds skipped by design in a push dry run.
- Verifier: PASS (Fable 5.1, `worklog/verify_W2_a3.md`). The merge stays
  Saturday 24 Oct after the GW8 deadline.

Report: `worklog/cc_2026-10-21_W2a3.md`.

## 2026-11-03 — W2fix: check 31 promotes the vice-captain when the captain played 0 minutes (`d2e1b43` prereg, `8c7a34a` code)

- Boris's message of Tue 3 Nov, verbatim in `prereg/W2fix.md`.
- The cause: the LEAGUE section had skipped since 26 Oct. In entry 18931's
  GW8, the captain (João Pedro) played 0 minutes and the vice (Haaland) was
  ×2, FPL's rule, which the multiplier check did not know. It is the only
  captain on 0 minutes in 63 entry-gameweeks.
- The fix, one change in `tools/league.py` and its runner copy
  `fpl_league.py`: the vice takes the captain's rule (×2, ×3 under a
  Triple Captain) when the captain's minutes in the gameweek are 0 (a
  double summed).
- Measured:
  - suite 752 → 755, OK bare and with the data;
  - the new tests red on the old code; mutations 4 of 4 red;
  - real data `0c61ea1`: LEAGUE SKIPPED → LEAGUE OK 51 lines;
  - `dry/W2fix` → `data-dryrun-W2fix` `13ed5ad`: 29/30, check 31 OK
    (CHIPS 35, LEAGUE 58 lines); the one WARN is check 30, odds skipped
    in a push dry run.
- Verifier: PASS (Fable 5.1, `worklog/verify_W2fix.md`). The "no
  player_gw row = 0 minutes" clause has no test (the verifier's own
  mutation survives); a coverage note for a later item.

Report: `worklog/cc_2026-11-03_W2fix.md`.

## 2026-11-03 — W2 done: live, final verifier PASS on Boris's real run (`979f307` W2, `271eecc` W2fix; data `39578fe`)

**The live run:** Boris's real run on master, 20:14–20:17 UTC, data `39578fe`:
STATUS OK, checks 30/30, 755 tests green. Check 31: "report sections: CHIPS 35
lines, LEAGUE 58 lines".

Measured by the final verifier (Fable 5.1, `worklog/verify_W2_final.md`):

- **Check 31 over the live nights:** OK on 24 and 25 Oct; WARN on the 8 nights
  26 Oct–2 Nov with the entry 18931 message; OK from this run on.
- **The sections:** recomputed on a copy of the data and of master's code,
  byte-identical with the live report (101 lines).
- **The multiplier check:** 63 entry-gameweeks and 945 picks pass; the vice is
  promoted once, entry 18931 in GW8.
- **`bottomup_lambda`, the sixth source:**
  - 2,979 rows over 11 nights (24 Oct–3 Nov);
  - 0 rows at or after their deadline, 0 duplicate keys;
  - truncation checks on 24 Oct, 29 Oct and 3 Nov reproduce every row (largest
    difference 0.0).
- **The log:** nothing recorded was disturbed. The projection log before the
  merge is a byte prefix of the log after it, and the five older sources'
  nightly pattern is unchanged.
- **The sync columns:** present and filled as `prereg/W2.md` says. Stored rows
  stay NULL, including all 1,927 `player_history` rows, since the nightly
  makes no element-summary calls.
- **The suite:** 739 before W2 and W2fix (`5c3e3bf`), 755 after (`ea0957c`),
  by discovery on clean archives.

Two notes, neither a defect:

- A real run does not record its code commit in the log, the status or the
  commit message (`GITHUB_SHA` appears only in dry-run messages). The commit
  was established from the push history and the test count.
- CHIPS reads the previous night's archived export by design, so it is one
  night stale within a gameweek.

`dry/W2`, `data-dryrun-W2`, `dry/W2fix` and `data-dryrun-W2fix` are deleted.

---

## 2026-11-03 — W3 amendment 3: tests and a comment before W3's merge (`0be8309`, `16aa4ed` prereg on master; `43a174f`, `aa07818` on `w3-wip`, not merged)

**Why:** Boris's rulings of Tue 3 Nov night, verbatim in `prereg/W3.md`; and the
two items open since amendment 2, due before the merge.

**Changed, no executable line:**

- `tests/test_W2fix.py`: a captain with no `player_gw` row counts as 0 minutes.
- `tests/test_W2.py`: the CHIPS section's first line names the dated export.
  It already did (`CHIP CALCULATOR  export fpl_export_gw9_2026-11-02.json.gz`,
  report of 3 Nov, data `39578fe`), so no code; no test held it.
- `tests/test_W3.py`: a +02:00 committer date is read as its instant; and
  `git_commit` passes `commit.gpgsign=false`.
- `nightly.yml`: the `fetch-depth` comment cites amendment 2.

**Measured:**

- Suite 784 → 787, OK bare (11 skipped) and with the data (4 skipped).
- Mutations 8 of 8 red; the verifier's own 11 + 5: one survivor on its first
  pass, a well-formed wrong export name, now red.
- Under a global `commit.gpgsign = true`, `BundleGrading` errored 8 of 9 before
  and passes 9 of 9 now.
- **Outside this delta:** under the same config, 68 older tests do not pass
  (`test_fpl.py` 47, `test_W1b` 13, `test_W1` 4, `test_S3` 4), against the
  hermetic rule. Nothing is red today: neither this machine nor the runner sets
  it. Parked for Boris.

**Verifier:** PASS twice (Fable 5.1, `worklog/verify_W3_a3.md`), write guard
clean. Report `worklog/cc_2026-11-03_W3_a3.md`.

**Also from the rulings:** real runs recording their code commit is its own
item, `prereg/runcommit.md`, Mon 9 Nov or later, before the GW11 freeze (Thu 19
Nov 05:00 UTC). Dry runs record it only in the commit message, so its log line
and status header are new for both kinds of run.

---

## 2026-11-12 — W3 done: live on master, final verifier PASS after the record fix (`47ac1ea` merge, `a4cb2df` record; data `2e0b948`, `6f9ecb8`)

**The landing:** master `47ac1ea`, the merge of master `b44e796` into `w3-wip`
`62bda73` (W3 amendment 3, verifier PASS); `git diff 62bda73 47ac1ea` outside
`prereg/`, `worklog/` and `CHANGELOG.md` is empty. Tag `pre-W3` → `b44e796`.
Pushed Wed 11 Nov 11:41:58 UTC. Suite 755 → 787, OK bare (11 skipped) and
with the data (4 skipped), on `git archive` copies.

**Measured on the real runs** (both on `47ac1ea`):

- The scheduled nightly (02:29–02:32 UTC Thu 12 Nov, data `2e0b948`): STATUS
  WARN 28/30, check 17 (the 2026-11-05 price-date gap, every night since) and
  check 31 "CAPTAIN SKIPPED: the export's all_players has no code".
- Boris's dispatch (17:42:58 UTC, data `6f9ecb8`): STATUS WARN 29/30, check 17
  only; check 31 "CHIPS 34 lines, LEAGUE 58 lines, CAPTAIN 20 lines, BAN RISK 3
  lines, REALISED 5 lines". xp_v2 299 rows for GW11, 482 prior players keyed
  by code.
- Check 31's first-night skip: the report sections read the previous night's
  archive; `code` is in 0 of 672 players in the 11-11 archive (pre-W3 code)
  and 672 of 672 in the 11-12 archives.
- GW11 information: CAPTAIN Gabriel xp_v2 5.62, Haaland 5.59; BAN RISK Groß
  P(ban) 0.350, Thiago 0.000 (status `s`); REALISED GW8 own 41 v xp_v2 41.

**Final verifier** (Fable 5.2, launched at high, not confirmable;
`worklog/verify_W3_final.md`): first run FAIL on check 4 only (the plan of
Sun 8 Nov that moved the landing was in no prereg); every code and data check
passed, including the xp_v2 rows and the six older sources rebuilt row for
row, and 10 of 10 mutations red. After Ruling 1 of Thu 12 Nov (`a4cb2df`,
`prereg/W3.md` amendment 4, recorded after the fact), the rerun of check 4
PASSes. Write guard clean after both runs. Report
`worklog/cc_2026-11-12_W3_landing.md`.

**Rulings of Thu 12 Nov on the verifier's notes:** the export lag in CAPTAIN
and BAN RISK and the false Free Hit flag in CHIPS go to W3fix (Sun 15 Nov);
two runs in one day keep the S2 rule: the scheduled run's xp_v2 rows survive
at data `2e0b948`.

`dry/W3` and `data-dryrun-W3` are deleted.

---

## 2026-10-19 — S6f (F-D): S6b and S6c repeated on 2024/25, the test FAILS (`3c955b5` prereg, `161cd69` code; on `s6f-wip`)

- 2024/25 GW5–38: priors 2023/24, football-data 2024/25, S10b's re-score,
  50 squads (seed 7, 2024/25 GW1 ownership). S6b's and S6c's drivers ran
  unchanged.
- **DEFCON removed on both sides** (RULING 19 Oct evening point 1). The
  outcomes have none. The primary's xp_v2 and own_rebuilt DEFCON terms are
  exactly 0. own_proxy (secondary) keeps a logistic floor (≤ 0.027 a
  fixture); without it, the secondary is +0.373 [+0.187, +0.568].
- **Primary,** xp_v2 − own_rebuilt: −0.396 per squad per gameweek, 90% CI
  [−0.864, +0.045] → **FAIL**; season −13.5.
- **Secondary:** S6b's xp_v2 − own_proxy +0.357 [+0.177, +0.548];
  own_rebuilt − own_proxy +0.754 [+0.269, +1.271].
- Per F-D this reverts nothing by itself; it goes to the chat, and the GW10
  revert rule governs.
- Verifier PASS (Fable 5.1, `worklog/verify_S6f.md`), its own loop within
  1e-6; mutations 12 of 12.

---

## 2026-10-20 — S6e2: xp_v2 + discretised save points on 2024/25, the test FAILS; the line closes (`f485223` and `3b74e0c` prereg; `639a11a`, `21d1c3a` code; on `s6e2-wip`)

- **Model:** for goalkeepers, xp_v2 + P(start) × Σ over fixtures of
  E[floor(S/3)], S ~ Poisson(S6e's E[saves] for the fixture); k from
  2023/24 split-half (17.40).
- **Run:** S6e's loop unchanged on S6f's 2024/25 harness.
- **Primary,** keeper points: +0.024 per squad per gameweek, 90% CI
  [−0.016, +0.066] → **FAIL**.
- **Information:** MAE +0.305 (worse); the choice differs 0.05; mean
  E[floor(S/3)] 0.767 v E[S]/3 1.100.
- **Amendment 1:** `floor_points` is bounded (pmf underflow, J_CAP), after
  the verifier's WARN (it could hang for μ ≥ 12.765). The real output is
  byte-identical; re-verification PASS (Fable 5.1).
- **Not adopted.** The keeper-saves line closes (no S6e3); keepers stay on
  xp_v2, with bottomup_lambda as the tie-break.

---

## 2026-11-12 — S8c landing, ready on `s8c-wip`: point 5 (the tests' repos disable signing), the copy fix, the three items' final commits, the status-gate test (`97ded86`, `88c77df` prereg; `f5cc8b3`, `f1f5df2`, `4245b80` on `s8c-wip`; the merge Fri 13 Nov)

**Why:** Boris's rulings of Fri 6 Nov (point 5), Thu 12 Nov (the date) and
Thu 12 Nov night (S8c points 1–6), verbatim in `prereg/S8c.md`.

**Changed:**

- Tests only: twelve per-repo `commit.gpgsign false` lines where the suite
  creates its repositories; the guard `tests/test_S8c_p5.py`;
  `ChecksMain.setUp` checks its commit; `tests/test_W3.py`
  `StatusGateInTheRecord` (a status `d` player gets no xp_v2 row).
- `fpl_xpv2.forecast` takes `tools/xp_v2_live.forecast`'s text again (the
  merge with S8c amendment 4's `lift=()` broke `test_W3.Copies`); the runner
  never passes `lift`.
- Merged: master, and the final commits of S6f, S6e2 and S8b (their reports
  and verifier files, two CHANGELOG entries, two S6f test lines).

**Measured:**

- With `commit.gpgsign = true` globally: 852 run, 69 not passing before
  (68 signing, 1 the merge break); after, 855 OK (11 skipped).
- Each of the twelve lines left out turns the guard red (11 of 12 on
  `f5cc8b3`; the twelfth once ChecksMain checks its commit).
- The copy fix: xp_v2 recorded with master's code and the branch's on the
  same data gives the same 299 GW11 rows.
- The status-gate test is red with the gate lifted.
- Suite: master 787 OK; the branch 855 OK (11 skipped) bare, 855 OK (4 skipped) with the
  data.

**Verifier:** pre-check FAIL on two items (the missing final commits; no
ruling for the copy fix), every claim reproducing; re-check to follow.
Report `worklog/cc_2026-11-13_S8c_landing.md`. The duplicate "W2 amendment 2"
entry is left as recorded (S8c point 6).

---

## 2026-11-16 — S8c done: merged, Boris's real run, final verifier PASS (`3d5975c` merge, tag `pre-S8c` = `dbc6ad0`; run 43926712904, data `352228e`)

Boris's answers of Mon 16 Nov, point 1, verbatim in `prereg/S8c.md`.

**Changed:** master `3d5975c` merges `s8c-wip` `4bbb43c` (the head the
verifier's re-check passed): S10b, S6e, S6f, S6e2, S8b, S15 and S8c with its
amendments and point 5, the copy fix in `fpl_xpv2.py`, the status-gate record
test, `ChecksMain`'s commit check. The runner path changes only in
`fpl_xpv2.py` (the copy fix) and the tests.

**Measured:**

- Dry run 43350236630 (13 Nov) on `4bbb43c`: 855 tests green on Linux; all
  seven sources' GW11 rows equal the night's real run, key and value.
- Master gained only `13b07b2` and `dbc6ad0` (docs) between the dry run and
  the merge.
- Suites: master before 787 OK; the merge 855 OK bare, with the data and
  with signing on.
- Boris's real run 43926712904 (master `fc36850`, docs only after the
  merge): success, 855 green, status 29/30 (the 5 Nov price gap, as before).
  Its 2,360 GW11 rows reproduce on copies of its inputs; all seven sources,
  the watch file and the report equal what pre-S8c code gives on the same
  inputs (the verifier).

**Verifier:** re-check of `4bbb43c` PASS; final check on the real run PASS
(`worklog/verify_S8c_final.md`, Fable 5.2, launched at high, not
confirmable); write guard clean. `dry/S8c` and `data-dryrun-S8c` deleted.
Report `worklog/cc_2026-11-13_S8c_landing.md`.

## 2026-11-27 — W3fix ready on `w3fix-wip`: Rulings 2 and 3, the answers of Thu 19 and Fri 27 Nov, `fj-wip`'s tests (`w3fix-wip` `1855108` code; prereg `prereg/W3fix.md`; the merge tonight on Boris's click)

**Changed:**
- **Ruling 2.** CAPTAIN and BAN RISK read tonight's working export, never
  last night's archive. Their headers print the export's own generated time.
- **Ruling 3 (a), amending item N's frozen metric.** In a week with own rows,
  a player with no own row counts 0, never bottomup. This applies on the base
  screen, the watch file and CHIPS.
- **The answers of Thu 19 Nov.**
  - CHIPS's Free Hit screen is built from tonight's working export, as the
    base screen's own table.
  - The "not a" count is taken on our best XI before the zero.
- **The answers of Fri 27 Nov.**
  - CHIPS's FREE HIT SCREEN label prints the working export's generated
    time.
  - The `xi_lex` spy test and the four minor-mutant tests (mutant 2's toy is
    a midfielder).
- `tools/chips.py` mirrors `fpl_chips` byte for byte. `fj-wip`'s `--tie id`
  and its tests land with it.
- The amended screen starts with **GW13**: the first nightly after the merge.
  Answer 5's "GW12" assumed a landing before the GW12 deadline.

**Measured:**
- Suites: 890 OK plain and with the data (master 855).
- 2,400 GW12 rows re-recorded with the old and the new code: 0 cells differ
  outside `made_at`.
- On 2efc924 the CHIPS label is the only changed report line of 654.
- The screens agree on 47 of 47 replayed data commits.
- The 12 Nov case: 30.8 at +8.5, flagged, becomes 28.7 at +6.5, equal to the
  base screen.
- The GW10 checkpoint, regenerated on `1855108`, is unchanged except its
  header lines.
- Mutants: 39 of 42 red on `3847ebd`, and mutant 2's second form red on
  `f1c3704`.
  - The two survivors (the `xi_lex` key ignored; `Fraction(float(v))`) change
    no XI. Every XI tied at the top of `xi_lex` holds the same values (legal
    XIs are the bases of a matroid), so no decimal-but-not-binary tie can sit
    there. `Fraction(float(v))` therefore never changes the output. The
    ignored key changes it only through float rounding no forecast reaches
    (Python 3.14's `sum()` is compensated).
  - 0 XIs changed in the verifier's 9,000 random squads, and in my 3,000 (1,798
    with a tie at the top, every one with a single multiset of values).
  - Corrected Fri 27 Nov 15:45 UTC: the first version of this entry said both
    can change the XI. Boris's decimal-tie test (ruling of 15:30 UTC) is parked
    with this correction in `prereg/W3fix.md`; it is not part of this landing.

**Verifier:**
- Re-checks WARN, WARN, WARN.
- Narrow re-check of `f1c3704` PASS (`worklog/verify_W3fix.md`; Fable 5.2,
  launched at high, not confirmable).
- Write guard clean each time.

Report `worklog/cc_2026-11-27_W3fix.md`.

## 2026-11-27 — CLAUDE.md points to BUILD_PLAN.md Part B (docs only; `f0f2f7b`; prereg `prereg/claudemd.md`)

- Boris's ruling of Fri 27 Nov 18:30 UTC (verbatim in `prereg/claudemd.md`) changes one sentence. In the "Dry
  runs by push" bullet, "Boris clicks only real runs." now reads "Boris clicks real runs and merges unless a rule
  in BUILD_PLAN.md Part B covers them: advance-approved merges, recovery dispatches
  (worklog/proposal_recovery_dispatch.md) and, once live, W5's scheduled pre-deadline run. Read Part B before
  asking him to click." Nothing else in CLAUDE.md changed.

**Measured:**
- With whitespace collapsed, the new CLAUDE.md equals the old one with only that sentence replaced.
- The commit's diff is CLAUDE.md alone: 4 lines in, 1 out.
- The suite by discovery runs 890 tests, OK, before and after:
  - before: on `7c1cb85` in a fresh clone (skipped=11);
  - after: on `f0f2f7b` in `C:\GIT\FPL` (skipped=8). The skips depend on the folder; the count does not.
- No code or workflow reads CLAUDE.md (grep: comments only).

No verifier: Boris's answer, received 18:36 UTC. Committed after the W3fix merge (`7c1cb85`) and pushed before
21:00 UTC with the post-merge worklog post.

## 2026-11-28 — W3fix done: merged under the advance approval, first live run, final verifier PASS (`7c1cb85` merge, tag `pre-W3fix` = `05761f1`; run on `99af3cc`, data `e67fbb4`)

- **The merge.** The session merged W3fix on Fri 27 Nov under Boris's advance approval (rulings of Fri 27 Nov
  16:25 UTC, point 1; BUILD_PLAN.md Part B). The "W3fix ready" entry's heading says "on Boris's click"; this
  replaces that.
  - Pushed 19:38 UTC; GitHub's secret-scan run for the push was created 19:38:46 UTC.
  - Each condition as checked is in the report's "Landing" section.
- **The dry run.** `dry/W3fix` from `3fe7500` gave `data-dryrun-W3fix` `136a7a0`: 28/30 (WARNs 17 and 30), gate
  890, 2,306 GW13 rows.
- **The first live run.** The scheduled nightly ran on master `99af3cc`: three docs commits ahead of `7c1cb85`,
  same runner. The 21:40 UTC cron started 5 h 49 min late, at 03:29 UTC Sat 28 Nov. It committed data `e67fbb4`
  at 03:31:59 UTC, to `data` only.

**Measured:**
- STATUS WARN 29/30. The one WARN is the standing 5 Nov gap (check 17). Test gate 890 OK.
- The CHIPS screen label reads `fpl_export_gw12.json (generated 2026-11-28 03:31 UTC)`, the export's own time
  (answer 4). Thiago is the one of our 15 without a GW13 own row, and counts 0 in the gate (Ruling 3).
- The recording path did not move. The final verifier replayed the night with the merged code: 93,273 rows, 0 of
  466,365 cells differ outside `made_at`. The pre-W3fix code (`05761f1`) records the same rows. 0 rows at or
  after their deadline; 0 duplicate keys.
- The runner and tests at `7c1cb85` are byte for byte those of `f1c3704` (the narrow re-check's PASS) and of
  `3fe7500` (the dry run).
- Final verifier PASS (`worklog/verify_W3fix_final.md`; Fable 5.2, launched at high). Write guard clean.

**Open for Boris** (parked in `prereg/W3fix.md`; none blocks):
1. The approval rule's scope line (chips) against the naming of W3fix.
2. Whether the verifier may read the public Actions API.
3. Information: the night after a deadline counts the unplayed gameweek in the last-four window.

The dry branches `dry/W3fix` and `data-dryrun-W3fix` are deleted after this entry.

## 2026-11-28 — Boris's rulings of Sat 28 Nov 10:25 UTC recorded: the scope line defined as the ninth pre-merge check, the verifier's public GitHub reads, W6 queued (docs only)

- **Recorded verbatim:**
  - `prereg/runcommit.md`: point 1, runcommit approved in advance, landing tonight 19:30–21:00 UTC, first;
  - `prereg/W3fix.md`: points 2-4 answer the three questions parked at 03:54 UTC;
  - `prereg/bundle.md`: point 4 a, the GW13-19 S7 and bb_timing re-plan runs on Sunday night's data, committed
    Monday, not before;
  - the new `prereg/W6.md`: point 4 b. The name W6 is the session's proposal, the next free W id after W5.
- **BUILD_PLAN.md Part B:** point 2's meaning of "never covers changes to the decision rules, chips or
  transfers", verbatim, under the advance-approval rule. The nine pre-merge checks are listed below it (the
  session's list; the rulings govern).
- **The verifier's agent file and BUILD_PLAN.md's "Verifier agent" block:** point 3's sentence, verbatim. The
  verifier may read public GitHub pages and the public API without logging in, never through gh or a token, and
  logs each read with its URL and time. The agent loads at session start; every launch already says the file on
  disk governs.

**Measured:**
- Suite by discovery: 890 OK (skipped 8) before and after.
- `test_fpl.VerifierAgent` ties the agent file to the plan block byte for byte. On a copy of HEAD with only
  BUILD_PLAN.md changed it is red ("the verifier block in BUILD_PLAN.md and the agent file differ"); with both
  changed, green.
- Each ruling block in the four preregs equals Boris's text exactly. Point 2 in BUILD_PLAN.md and point 3's
  sentence in both files equal it after collapsing whitespace.
- No runner or test file changed: the diff is BUILD_PLAN.md, the agent file, four preregs, this file and the
  state file. It is not a runner change, so it does not count against tonight's runcommit landing.

## 2026-12-04 — histrepo: the historical inputs committed under `hist/`, the tools' defaults point at them (offline; prereg `prereg/histrepo.md` `f1d834a`; code `51f5bbe`; fast-forwarded onto master)

- **Why:** so the full GW pass runs without Boris's PC (Boris's item of Fri 4 Dec, received 16:54 UTC, verbatim
  in the prereg).
- **The files:**
  - `hist/<season>/` holds the 22 files from `C:\GIT\FPL\historical\` that a module in `tools/` can open,
    copied byte for byte.
    - 2018-19 to 2021-22: `fixtures.csv`.
    - 2022-23 to 2025-26: `fixtures.csv`, `merged_gw.csv`, `players_raw.csv` and `teams.csv`.
    - 2026-27: `elements_positions.csv` and `game_config.json`.
  - Not committed, because no tool opens them: `cleaned_players.csv`, `football-data/` and the downloads
    manifest.
  - `hist/MANIFEST.tsv` records each file's bytes, sha256, fetch time, source and the record it comes from.
    - Three 2025-26 files have no download record, so their fetch date stays "not recorded".
    - Their bytes equal vaastav's at `9779cdbc` (git blob SHA-1, public contents API, 2026-12-04T17:02:25Z).
  - `.gitattributes`: `hist/** -text`. The `players_raw.csv` files are CRLF and this PC has `core.autocrlf=true`.
- **The defaults:** in 21 files under `tools/`, 30 defaults and fallbacks move from `ROOT/historical` to
  `ROOT/hist`.
  - `make_prior`'s record label `historical/{season}` stays, so the committed prior is unchanged.
  - The PC copy stays where it is, read-only: six files that were writable are now read-only, with each sha256
    unchanged.
  - An explicit `--hist` to the PC copy works as before.
- **No runner file changes.**

**Measured:**
- **Suites by discovery, fresh clones:**
  - plain: 890 OK (skipped 11) on master, then 900 OK (skipped 11);
  - with `FPL_DATA_DIR`: 890 OK, then 900 OK (skipped 4).
- **`tests/test_histrepo.py` (10 tests, hermetic):** 10 of 10 red on master; 14 of 14 mutants red.
- **The comparison** (`worklog/histrepo/compare.txt`, code `51f5bbe`, data `a426aa7`, frozen clock): gw_pass and
  planner_live give byte-identical output from the PC copy and from the committed copy.
  - The files compared are `gw14_pass.txt`, `xp_v2_all.csv` and `planner_live_gw14.txt`.
  - `run.txt` differs in its args line only.
  - VERDICT PASS, 77 of 77 checks.
  - The real-clock control run differs only in gw_pass's "generated" minute.
- **Repo size, fresh single-branch clone of master:**
  - pack 4.85 MiB before, 10.76 MiB after;
  - checkout 6.6 MB before, 33.9 MB after (`hist/` is 27.4 MB).
- **Verifier:** PASS, with 6 notes, none blocking (`worklog/verify_histrepo.md`).

## 2026-12-11 — lessons: a "Lessons" section at the end of CLAUDE.md (docs only; prereg `prereg/lessons.md`, rulings of 4 Dec 16:55 UTC point 1 and 11 Dec 10:20 UTC point 3)

- **What:** nine lines, one per mistake that cost time this season, each citing the commit or prereg that records
  it. They include the four the ruling named: time labels from the clock; a ruling counts only once it is in
  prereg; hard-coded constants such as `FREE_TRANSFERS`; the last-four window counting an unplayed gameweek.
  The section asks for one line whenever a mistake is found. Today's line: `python` on PATH resolved to the
  Microsoft Store alias (`worklog/lessons/notes.md`).
- **No test added.** The nightly runs the suite, so a new test would change what the gate runs.

**Measured:**
- `worklog/lessons/check.py` (the acceptance pinned in `fc0f80d`): FAIL before the edit (1 of 5), PASS after
  (5 of 5; `worklog/lessons/check.txt`).
- Suite by discovery, real Python first on PATH: master `ed435d6` 900 OK (11 skipped) before; 900 OK (11 skipped)
  after.
- Only `CLAUDE.md` changes among the docs, and the edit is an append: the bytes before the section are unchanged.

## 2026-12-11 — capcheck: the captain check GW8-14 (information only; prereg `prereg/capcheck.md`, method pinned `9acb617`)

- **Rules compared:** (a) highest xp_v2 in the XI, (b) highest xp_v2 among MID/FWD, (c) highest-owned in the XI.
  - xp_v2 is the point-in-time record: the log for GW11-14, the pre-deadline GW pass files for GW8-10.
  - Ownership comes from the last export before each deadline.
- **No rule change.** A change needs a pre-registered prospective test.

**Measured** (code `90099c1`, data `ff3b212`; `worklog/capcheck/capcheck.txt`):
- Captain points GW8-14: (a) 28, (b) 30, (c) 37, actual 30. GW11-14: 10, 18, 25 and 12. Seven weeks are too few to
  separate the rules.
- Mean actual minus forecast, every player with a forecast:
  - DEF -0.41 [-0.59, -0.23]
  - MID -0.12 [-0.27, +0.03]
  - FWD +0.40 [+0.03, +0.80]
  - GK +0.63 [+0.25, +1.02]
- Starters only: DEF +0.09, MID +0.43, FWD +1.21.
- Defenders bought that week as (a)'s captain: GW10 Gabriel +6, GW11 De Cuyper -1, GW14 Hill -5 against (b).
- GW15 on the 11 Dec data: (a) De Cuyper 5.68; (b) and (c) Haaland 5.57.

## 2026-12-12 — cloudready: the protocol runs in a Claude Code cloud session (offline: tools, docs, setup script; prereg `prereg/cloudready.md`)

- **What changed:**
  - `CLAUDE.md` gains "Running in the cloud", before `## Lessons`: the path mapping (`/tmp/data` as a detached
    worktree of `data`), `FPL_DATA_DIR`, the pre-push hook at start, Python, the expected Linux skips, and the
    rule that a cloud session and the PC session never run at the same time.
  - `tools/gw_pass.py` and `tools/calendar_2627.py` refuse a missing data folder, naming `--data`.
    `calendar_2627` takes `--data` and drops the hard-coded `C:\GIT` path.
  - New: `tools/cloud_setup.sh`, the environment's Setup script (uv, Python 3.14, always exit 0).
- Input: Boris's cloud smoke-test report (Sat 12 Dec; 900 OK on Linux, 20 skipped).

**Measured:**
- Checks (`worklog/cloudready/check.py`): FAIL 0 of 8 before, PASS 8 of 8 after.
- Suite, fresh clones on the PC: 900 OK before and after, plain (11 skipped) and with data (4 skipped).
- Real runs equal master's: the gw_pass print except its generated minute, `xp_v2_all.csv` byte-identical, and
  the calendar output.
- Verifier: PASS.
- Not yet run on Linux: the setup script and the changed suite. That is the next cloud session and the first
  nightly after the merge.

## 2026-12-12 — cloudready amendment: two lines of "Running in the cloud" (ruling point 1 of 02:20 UTC; docs only)

- **What changed (`CLAUDE.md`, two bullets of the section):**
  - The data worktree's fetch is now `git fetch origin data:refs/remotes/origin/data`, before the unchanged
    worktree add. The refresh runs "after that fetch".
  - The suite line says the 7 data tests need `--restore` first, and that two of them skip on a fresh `/tmp/data`
    (15 skips on Linux, not 13).
- The ruling is verbatim in the six prereg files. `prereg/datarefusal.md` is new: point 3, a later item.

**Measured** (`worklog/cloudready/fix_check.py`):
- Checks: FAIL 2 of 4 before, PASS 4 of 4 after. All 7 mutants are red.
- On a single-branch clone, the old worktree add fails with `invalid reference: origin/data`. The new commands make
  the worktree and refresh it.
- A plain `git fetch` does not move `origin/data` on a single-branch clone.
- On a fresh worktree, 2 of the 7 data tests skip: `ExportSchema.test_real_export_if_present` and
  `Budget.test_real_export_value_is_prices_plus_bank`. After `--restore`, none skips.
- Suite, fresh clones on the PC: 900 OK before and after, plain (11 skipped) and with data (4 skipped).
- Verifier re-check: PASS.
- Not run on Linux.
