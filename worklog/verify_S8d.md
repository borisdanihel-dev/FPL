# verify_S8d: the xp_v2 planner's free-transfer count from the transfer log

**VERDICT: WARN**

Verifier: Fable 5.2 (`claude-fable-5-2`); effort as launched, not confirmable from inside the run.
Run on Fri 11 Dec 2026, 23:03 to 23:26 UTC (`date -u`).
I read `.claude/agents/backtest-verifier.md` from disk first; it is the same text as my loaded instructions. Its
verdict line allows PASS or FAIL; the launch asked for PASS, WARN or FAIL. Under a two-valued reading this is a
FAIL of check 6 for one line only (W1 below); everything else passes.

Verified: branch `S8d` at `bc62969` (= `origin/S8d`), against master `ed435d6` and the branch point `0fd84c8`.
Data: the data worktree at `ff3b212` (read only), and my own copy of its files for the tool runs.
No session transcript or chat log was read. No public GitHub read was made. No key-like string appears below
(file hashes are cut to 4 characters).

The code does what the rulings ask. On the real data the count for GW15 is 2, and I get 2 from my own ledger of
the transfer and chip log. With `--free-transfers 1` both tools print what master prints, plus the new count
lines (and, in `gw_pass`, the named plans, by design). `xp_v2_all.csv` is byte-identical. No runner file changed.
The WARN is for two gaps, neither a wrong number:

- **W1. One line of the new logic has no test.** `gw_pass.py` line 388, "the named plans use the override when
  given" (pinned design, gw_pass bullet 3). My mutant that ignores the override there leaves the whole suite
  green: 911 OK. The label on line 394 (`(override)`) is the same. On the real data the line works
  (`NAMED PLANS ... free transfers 1 (override), planner estimate 2  [DIFFERS]`), so this is a missing test, not
  a bug.
- **W2. `worklog/S8d/three_moves.txt` has no `run.txt`.** Every other script output under `worklog/` carries
  one (`planner3_run.txt`, `plans_run.txt`, `capcheck/run.txt`). I regenerated it on `bc62969` and `ff3b212`:
  every count is identical; the timings are not (mine 89 us a plan under load, the file says 76).

## Decisions for the chat

1. **W1:** add one test for the named plans under an override (an addendum pinned first), or accept the gap.
2. **W2:** regenerate `three_moves.txt` through `tools/provenance.py`, or accept an information file without it.
3. **The addendum (four `test_S8c` tests pass `free_transfers=1`):** I judge it keeps what they tested; detail
   in section 10. It is still Boris's call, as the addendum says.
4. **The prereg's list of older scripts misses one:** `worklog/gw_pass/gw9/named_moves.py` line 45 also reads
   `PLV.FREE_TRANSFERS`. It is a past record and fails loudly like the others. The list wants a correction line.
5. **Information: the estimator's wildcard and free-hit rule has no test anywhere.** It is `fpl_edge.py` code
   from before S8d, unchanged. My mutant (a chip week loses what was banked) leaves the suite green, 911 OK. The
   real log has a wildcard (GW6) and the count is right through it (my ledger, all 12 exports). The count now
   drives the default plan, so a test would be worth having.
6. **Information: `gw_pass` now stops with a traceback on an export with no `transfers` key.** The new count
   line sits outside any section, and `KeyError` is not in `main`'s missing-input list. Before S8d the pass went
   on and only the sections that need the log said so. All 82 real exports have the key.
7. **Information: under an override, S8's own-xP block and the BASELINE in `gw_pass` still use the log
   estimate.** They say so (`free transfers 2 (estimated from the transfer log; confirm in the app)`). This is
   inside the pinned scope; it is worth knowing when reading a pass run with `--free-transfers`.
8. **Information for the merge:** the nightly's test gate runs `tests/` by discovery, so `tests/test_S8d.py`
   and the changed `tests/test_S8c.py` run there (ubuntu-24.04, Python 3.14) from the first night after the
   merge. I could not run on Linux. `test_S8d` has nothing platform-specific in it. My suite counts are for
   `bc62969` as it stands, not for the rebased tree.

## The ten points of the launch

| # | Point | Result |
|---|---|---|
| 1 | Order: rulings in the prereg; design before tests before code | PASS |
| 2 | Scope: no runner file; the nightly imports neither tool | PASS |
| 3 | The count: the estimator unchanged, cap 5, roll, override 1-5, `k` passed, the line, GW15 = 2 | PASS |
| 4 | `gw_pass`: the option parses and reaches the planner and the named plans; the line shows the count | PASS |
| 5 | Tests: hermetic, red first, green after, mutants, full suite twice | PASS, with W1 |
| 6 | The recording path cannot move | PASS |
| 7 | Real runs: master against S8d | PASS |
| 8 | Older scripts that read `FREE_TRANSFERS` | PASS, one missing from the prereg's list |
| 9 | `three_moves.py` changes nothing | PASS, with W2 |
| 10 | The addendum keeps what the four tests tested | PASS (my judgement) |

## The agent file's checks

| Check | Result |
|---|---|
| Prereg committed before the first code commit | PASS |
| 1a Truncation test | PASS: 12 of 12 exports, earliest GW4, middle GW10, latest GW15 |
| 1b Timestamp audit | PASS: no row at or after the target's deadline |
| 1c Shift probe | not applicable: no correlation metric |
| 2 Clean-checkout suite | PASS: 900 OK before, 911 OK after |
| 3, 4 Pre-registered evaluation and metric | not applicable: no pass/fail metric. The implementer's numbers I could check all reproduce (section 9, and the counts in 3 and 5). No re-tuning: the design text is unedited since `ed435d6`. |
| 5 Recording path | PASS: the runner's 20 modules are byte-identical |
| 6 Mutation spot-check | 27 mutants, 24 red. In S8d's own lines: 20 of 22 red, 2 survive (W1). In the estimator: 4 of 5 red, 1 survives (decision 5) |
| 7 Secrets | PASS |

## 1. Order

All times UTC, author and committer dates equal.

| Commit | Time | What |
|---|---|---|
| `d835dba`, `e897623`, `7013691`, `27555f9` | 4 Dec | the four rulings of 4 Dec into `prereg/S8d.md` |
| `c368bca` | 22:31:31 | the ruling of 11 Dec 10:20 |
| `0fd84c8` | 22:36:23 | the captain check posted (point 1 of that ruling comes first) |
| `ed435d6` | 22:38:04 | the design and acceptance tests |
| `b7ff371` | 22:40:09 | `tests/test_S8d.py` |
| `4ff3c4c` | 22:41:30 | the code |
| `909fe31` | 22:56:32 | the addendum |
| `1f37a74` | 22:56:46 | its time label corrected |
| `9c86910` | 22:57:12 | `tests/test_S8c.py`, seven calls |
| `bc62969` | 22:57:18 | `worklog/S8d/three_moves.py` and `.txt` |

- The five rulings named in the launch are in the prereg under "verbatim" headings: 4 Dec 13:45 point 3,
  14:10 point 2, 20:15 point 5, 20:45 point 2, and 11 Dec 10:20 point 2. I cannot compare them with the chat.
- The design section (lines 88-131) is identical at `ed435d6` and at the head. The rulings part is identical to
  `c368bca`. After `ed435d6` the prereg only gained lines.
- The order holds by commit time. The tests follow the design by 2 min 5 s and the code follows the tests by
  1 min 21 s; the commit order is all git can show.
- The code is on `S8d` and `origin/S8d` only. `origin/master` holds `ed435d6` and docs since; nothing was merged.

## 2. Scope

- `git diff --name-only 0fd84c8..S8d`: `prereg/S8d.md`, `tests/test_S8c.py`, `tests/test_S8d.py`,
  `tools/gw_pass.py`, `tools/planner_live.py`, `worklog/S8d/three_moves.py`, `worklog/S8d/three_moves.txt`.
- No `fpl_*.py`, `checks.py`, `test_fpl.py`, `p1_eval.py` or `.github/` file. `tools/planner.py` and
  `fpl_edge.py` (the estimator, `rank_plans`, `baseline_plan`) are unchanged.
- `tests.test_S4.CLI.test_nightly_imports_nothing_under_tools_or_analysis`: ok in the suite on `bc62969`.
- My own import of `fpl_nightly`, `fpl_ship`, `fpl_edge`, `fpl_sync`, `fpl_gate`, `fpl_publish`, `fpl_alert` and
  `fpl_squad` on `bc62969` loads 20 repository modules, all `fpl_*.py`, none of them changed.

## 3. The count

Read in the code at `bc62969`:

- `planner_live.free_transfers(d, override=None)` returns `(E.estimate_free_transfers(d), "from the transfer
  log")`, or `(override, "override")`. An override outside 1 to `FT_CAP` raises `MissingInput`. `FT_CAP` is
  `PL.MAX_FT`, 5.
- `plan()` passes `k` to `PL.rank_plans` (fifth argument, `k_banked`) and to `PL.baseline_plan`. The header says
  `<k> free transfer(s)`. The next line is `  free transfers: <k> (<how>; cap 5, a missed deadline counts as a
  roll) - confirm in the app`. The result carries `k` and `k_how`.
- `FREE_TRANSFERS` is gone from `tools/` and is read by no test.
- `builder.live_matrix` refuses an export whose `gameweek + 1` is not the target, so the count and the plan are
  for the same gameweek.

On the real data (`fpl.sqlite` at `ff3b212`, entry 3073318), my own ledger, not the repository's function:

| GW | Free transfers | Used | Chip |
|---|---|---|---|
| 2 | 1 | 0 | |
| 3 | 2 | 2 | |
| 4 | 1 | 0 | |
| 5 | 2 | 2 | |
| 6 | 1 | 12 | wildcard |
| 7 | 1 | 1 | 3xc |
| 8 | 1 | 1 | |
| 9 | 1 | 0 | |
| 10 | 2 | 1 | |
| 11 | 2 | 2 | |
| 12 | 1 | 0 | |
| 13 | 2 | 0 (missed) | |
| 14 | 3 | 2 | |
| 15 | **2** | | |

- `entry_gw.transfers` agrees with the transfer rows every week (the wildcard week shows 0 there), and
  `transfers_cost` is 0 every week, so no week used more than it had.
- The tool on the newest export (`fpl_export_gw14_2026-12-11.json.gz`) says 2.

Point in time (checks 1a and 1b), for the newest export of each gameweek 3 to 14:

- I rebuilt the count from `fpl.sqlite` rows timed before the target gameweek's deadline only.
- The tool's count equals the ledger in 12 of 12: targets GW4 to GW15 give 1, 2, 1, 1, 1, 1, 2, 2, 1, 2, 3, 2.
- No export holds a transfer row of mine for an event after its own gameweek, and each export is dated on or
  before its target's deadline date.
- The export's transfer rows carry no time; the audit rests on the event number and on the sqlite times.

Real refusals on `bc62969`: `--free-transfers 6` and `0` on `planner_live`, and `6` on `gw_pass`, each exit 2
with `free transfers N: outside 1-5` and "nothing is substituted", and write no output file.

## 4. gw_pass

- `--free-transfers` is `type=int`, default `None`; `main` passes it to `bundle`, which passes it to
  `PLV.plan`.
- After the header it prints `  free transfers for GW<target>: <k> (<how>) - confirm in the app` from
  `PLV.free_transfers(d, free_transfers)` on the same export.
- The named plans take `free_transfers` when given, else `CONFIRMED_FT.get(target, inp["k"])` as before.
- In the real default run, the planner section inside `gw15_pass.txt` equals `planner_live`'s own output file
  line for line.

## 5. Tests

**Hermetic.** I ran `tests.test_S8d` under an audit hook, from an empty working folder, with the timezone set to
`Pacific/Kiritimati`:

- 11 pass.
- No subprocess, no socket.
- Every file or folder event is inside the temporary folder (4 `mkdir`, 2 `rmtree`, 2 `scandir`, 2 `rmdir`).
- No clock read in `gw_pass` or `planner_live`, and none of `time.time`.
- `Run` and `utf8_console` are patched in both tests that call `main()` (lines 131 and 177).

**Red first, green after.**

| Commit | `tests.test_S8d` | `tests.test_S8c` |
|---|---|---|
| `b7ff371` (the code of `0fd84c8`) | 11 of 11 red: 10 errors, 1 failure | |
| `4ff3c4c` | 11 OK | 1 failure, 3 errors: the four of the addendum |
| `bc62969` | 11 OK | 20 OK |

The prereg expected tests 1-3 to pass on master. They are red there too, because they call
`planner_live.free_transfers`, which did not exist. So the item never showed the roll, the miss and the cap red
on their own; my mutants below do.

**Full suite by discovery, fresh clones, the real Python first on PATH, `FPL_DATA_DIR` and `ODDS_API_KEY`
unset unless said.**

| Clone | Result |
|---|---|
| `ed435d6` (before) | 900 tests, OK (skipped 11) |
| `4ff3c4c` | 911 tests, 1 failure, 3 errors, all in `tests/test_S8c.py` |
| `bc62969` (after) | 911 tests, OK (skipped 11) |
| `bc62969` with `FPL_DATA_DIR` = the data worktree | 911 tests, OK (skipped 4) |

The data worktree is unchanged after the suite and at the end: 401 files, same hash, size and modification time.

**Mutants** (scratch clone of `bc62969`, one change each, the file restored after; `tests.test_S8d` unless said).

The five the prereg names:

| Mutant | Result |
|---|---|
| the cap 6 in the estimator (the return; and the accrual with it) | RED `test_the_cap_is_five` |
| the roll removed (no accrual; and: a week with no transfers adds 0) | RED `test_a_missed_deadline_counts_as_a_roll`, `test_the_cap_is_five`, `test_the_planner_uses_the_estimate` (and `test_a_rolled_week_adds_one` for the first) |
| the planner back to a fixed 1 (in `plan`; in `rank_plans` only; in `baseline_plan` only) | RED `test_the_planner_uses_the_estimate`, all three |
| the override ignored (in `free_transfers`; in `plan`; in the planner's CLI) | RED, all three (`test_the_override`, `test_the_override_reaches_the_planner`, `test_the_cli_takes_an_override`) |
| `gw_pass` not passing the count (to `plan`; from the CLI) | RED `test_the_override_is_passed_through`; `test_the_cli_parses_the_override` |

My others:

| Mutant | Result |
|---|---|
| `FT_CAP = 6` | RED `test_the_override` |
| the override's lower bound 0; its upper bound unchecked | RED `test_the_override`, both |
| the `gw_pass` line ignores the override; shows the count + 1 | RED, both |
| "confirm in the app" removed from the planner's line; from the `gw_pass` line | RED, both |
| the header back to "1 free transfer" | RED `test_the_planner_uses_the_estimate` |
| the result carries no `k` | RED |
| `FREE_TRANSFERS = 1` put back | RED `test_no_fixed_count_is_left` |
| the estimate's label swapped; the estimate + 1 in `planner_live` | RED, both |
| **the named plans ignore the override** (`gw_pass.py` line 388) | **green: full suite 911 OK** (W1) |
| **the named plans' label never says "(override)"** (line 394) | **green** in `test_S8d`, `test_S8c`, `test_S8c_p5`, `test_bundle`, `test_S8`, `test_S8b` (54 tests) (W1) |
| a chip week loses what was banked (`fpl_edge.py`, not S8d's code) | green: full suite 911 OK (decision 5) |

## 6. The recording path

- `git diff ed435d6 bc62969` is empty for the 20 modules the runner loads, for `checks.py`, `p1_eval.py`,
  `.github/` and `hist/`. The code that records is the same bytes, so the same inputs give the same rows.
  A regeneration would compare a file with itself, so I did not run one.
- `fpl_squad.py` reads `worklog/gw_pass/gw<g>/xp_v2_all.csv`, the one path from these tools into the runner.
  That file is byte-identical between master and S8d (section 7).

## 7. Real runs

Clones of `ed435d6` and `bc62969`, my copy of the data, `--out` in my scratch folder. Each `run.txt` names its
commit with 0 modified tracked files. The data copy is unchanged after all runs (hash, size, time), so the
tools write nothing into the data folder.

| Run | Result |
|---|---|
| `planner_live`, master against S8d `--free-transfers 1` | one added line, `  free transfers: 1 (override; cap 5, a missed deadline counts as a roll) - confirm in the app`; with it removed the files are equal byte for byte |
| `planner_live`, S8d default | `2 free transfers` in the header; `  free transfers: 2 (from the transfer log; ...) - confirm in the app`; two-move plans now rank (top: Hill -> Murillo; Van Hecke -> Mukiele, score 1.77) |
| `gw_pass`, master against S8d `--free-transfers 1` | the "generated" minute; the two count lines; the named plans' header (`free transfers 1 (override), planner estimate 2  [DIFFERS]`, was `2 (the planner's estimate)`) and its row 3 (lost FT 1.00, was 0.60). Nothing else |
| `gw_pass`, master against S8d default | the "generated" minute; `  free transfers for GW15: 2 (from the transfer log) - confirm in the app`; the xp_v2 planner section (2 free transfers). The named plans are unchanged |
| `xp_v2_all.csv`, all three `gw_pass` runs | byte-identical (SHA-256 `70b0...` each) |

The single move Hill -> Murillo scores 0.99 at 1 free transfer (gain 1.99, lost FT 1.00) and 1.39 at 2 (lost FT
0.60): the same gain, S8's own schedule, nothing new in the scoring.

## 8. Older scripts and `FREE_TRANSFERS`

A search of the whole repository finds the name in:

- **Four readers, all past records under `worklog/gw_pass/`:** `gw8/bb_timing.py`, `gw8/gibbs_white.py`,
  `gw9/bb_timing.py` and `gw9/named_moves.py`. The prereg lists the first three only.
  Each needs `--code DIR` (the commit it ran on, where the name exists). Run against S8d's code in my scratch
  folder, each stops with `AttributeError: module 'planner_live' has no attribute 'FREE_TRANSFERS'` and writes
  nothing.
- **One writer:** `gw14/planner3.py` sets it. The planner no longer reads it, and prints the count it does use.
- **One test:** `tests/test_S8d.py` asserts the name is gone.
- **Text:** prereg and worklog notes, and the outputs of those runs.

Nothing in `tools/`, `tests/`, `analysis/` or the runner reads it. The later scripts (`gw10` to `gw14`:
`bb_moves.py`, `bb_timing.py`, `plans.py`, `plans_noban.py`) use `live_inputs`, `bb_value` and `bb_rescore`,
which S8d did not touch.

## 9. three_moves.py

- It reads the data and prints; it opens no file for writing and changes no module.
- My run on `bc62969` and the data copy gives the same counts as the committed file: 361 single moves; 37,776
  candidates (1 roll, 259 singles, 37,516 legal pairs of 64,980); 7,775,940 triples of singles; about 4,489,415
  legal at the pairs' share 0.577; free transfers 2.
- Timings differ with the machine's load: mine 0.38 s to build and 3.36 s to evaluate (89 us a plan), about
  400 s for the triples; the file says 0.28 s, 2.86 s (76 us) and about 340 s.
- The legal share of triples is assumed equal to the pairs'. The file says it is an extrapolation.
- No `run.txt` (W2).

## 10. The addendum

- The diff of `tests/test_S8c.py` is seven lines, each adding `free_transfers=1` to a `PLV.plan` or `G.bundle`
  call (lines 58, 73, 76, 82, 89, 122, 258). No assertion changed. No other existing test file changed.
- On `4ff3c4c` exactly those four tests fail (1 failure, 3 errors); on `bc62969` they pass.
- What they still test, with the same toy and the same assertions: the plans equal S8's `rank_plans` at 1 free
  transfer with no hits; the simple rule on week t; the bundle's section and its fallback; the unpriced fixture
  line; the cap flag on our 15.
- One assertion changed its meaning: `args[4] == 1` in `test_the_plans_are_s8s_with_no_hits_and_one_ft` used to
  show the planner's fixed 1. It now shows the override arriving. The fixed 1 is what the ruling retires, and
  where the count comes from is tested in `test_S8d`.
- I judge that nothing still required is weakened.

## Commands that changed anything outside my scratch folder

My scratch folder is
`C:\Users\Boris\AppData\Local\Temp\claude\0131a5cb73db9b13\442a647f-7693-4ced-b840-0df7f5bfd943\scratchpad\vfy_s8d`.

1. This file, `C:\GIT\FPL\worklog\verify_S8d.md`.
2. `git merge-tree --write-tree origin/master S8d` in `C:\GIT\FPL` (to see whether the branch merges cleanly: it
   does). It wrote one unreferenced tree object into `.git/objects`. No ref, index or working file moved;
   `git status` was empty before and after. I should have run it in a scratch clone.
3. `git status` in `C:\GIT\FPL` may refresh the index's cached file times; no content changes.

Nothing was written in the data worktree (hashed before and after, 401 files) or in `C:\GIT\FPL-data` (never
opened). Nothing was merged, committed or pushed. No source file was edited.

VERDICT: WARN. The item does what the rulings and the pinned design say: the planner takes its count from the
own planner's estimator, unchanged, prints it with "confirm in the app", accepts an override of 1 to 5 and
refuses anything else, and `gw_pass` shows the count and passes it on. The count for GW15 is 2 on the real log,
and my own ledger agrees with the tool on all 12 exports using only rows from before each deadline. The order
holds, no runner file changed, the suite goes from 900 OK to 911 OK, the new tests are hermetic and were red
first, and every mutant the prereg names turns a test red. It is a WARN and not a PASS because one line of the
new logic, the named plans following the override in `gw_pass`, is protected by no test in the whole suite, and
because `three_moves.txt` carries no provenance file. Neither is a wrong number. Both are for Boris to rule on
before the merge.
