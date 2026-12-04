# verify_histrepo — the historical inputs in the repo (`prereg/histrepo.md`)

Verifier: backtest-verifier, model Fable 5.2 (`claude-fable-5-2`), effort as launched (the agent file says high; I cannot confirm it).
Run: Fri 4 Dec 2026, 17:12 to 17:35 UTC.
I read `.claude/agents/backtest-verifier.md` from disk first. It equals my loaded instructions.

- Under test: branch `histrepo` at `7ccf4be`. The item's final code is `51f5bbe`; `7ccf4be` adds only `worklog/histrepo/`.
- Before: `master` = `origin/master` = `f1d834a` (the prereg commit, on `93d83a0`).
- Data: my own clone of the `data` branch at `a426aa7` (nightly 2026-12-04), in my scratch. I added no worktree.
- Scratch: `C:\Users\Boris\AppData\Local\Temp\claude\0131a5cb73db9b13\442a647f-7693-4ced-b840-0df7f5bfd943\scratchpad\v` ("V" below). Every clone, run and script of mine is there.
- No session transcript or chat log was read.

## Verdict in short

**PASS.** Every claim I was asked to check reproduces. The 22 committed files are byte-identical to the PC copy and to every earlier record. `gw_pass` and `planner_live` give byte-identical output from either copy, in the item's script and in my own audited runs. No runner file is touched. 26 of my 26 mutants turn `tests/test_histrepo.py` red. Nothing fails; seven notes for the chat are at the end.

| # | Check | Result |
|---|---|---|
| 1 | Prereg before any file, test or code | PASS |
| 2 | File selection: the 22 files | PASS |
| 3 | Manifest: bytes, sha256, sources, fetch times | PASS |
| 4 | Bytes stored exactly (`-text`, fresh clones) | PASS |
| 5 | Defaults point at `hist/`; `make_prior --check` | PASS |
| 6 | Runner untouched | PASS |
| 7 | Tests: hermetic, red then green, mutants, full suite | PASS |
| 8 | The comparison (item point 3) | PASS |
| 9 | PC copy unchanged; six files read-only | PASS |
| 10 | Repo size before and after | PASS (reproduced) |
| A1 | Point-in-time leak check (agent file 1) | not applicable: no forecast, feature or metric |
| A5 | Recording path (agent file 5) | PASS, apart from `made_at` (see below) |
| A7 | Secrets (agent file 7) | PASS |

## 1. Order — PASS

| Commit | Committer time (UTC) | What |
|---|---|---|
| `f1d834a` | 17:02:12 | `prereg/histrepo.md` (and `prereg/lessons.md`); parent `93d83a0`; on `master` and `origin/master` |
| `c3c450d` | 17:03:52 | `hist/` (22 files, `MANIFEST.tsv`), `.gitattributes` |
| `52c7ffb` | 17:05:20 | `tests/test_histrepo.py` |
| `51f5bbe` | 17:06:01 | `tools/` defaults (21 files) and a test fix |
| `7ccf4be` | 17:12:06 | `worklog/histrepo/` (comparison scripts and results) |

- `f1d834a` is an ancestor of all four. No other commit on any branch touches `hist/`, `tests/test_histrepo.py` or `worklog/histrepo/`.
- Boris's item text is in the prereg, lines 8-12, marked verbatim. I cannot compare it with the chat (transcripts are off limits), so "verbatim" rests on the prereg's own statement.
- "Pushed" rests on the local ref `origin/master` = `f1d834a`. I made no request about this repository to GitHub.

## 2. File selection — PASS

I read every `tools/*.py` at `51f5bbe` (28 modules), by grep and by an AST scan of every `os.path.join` component.

- The only file names a tool joins to a hist folder are `merged_gw.csv`, `fixtures.csv`, `teams.csv`, `players_raw.csv`, `elements_positions.csv` and `game_config.json`.
- Seasons: `blank_double.SEASONS` is 2018-19 to 2025-26 (`fixtures.csv`; `teams.csv` where it exists, by `team_names`' exists-check). The other tools use 2023-24 to 2026-27, or any folder given on the command line.
- No tool lists a hist folder (`glob`, `listdir`, `walk`): the four `glob` calls read `exports/`, `odds/` and `tools/odds/`.
- `hist_pit` and `fpl_hist` probe `gws/merged_gw.csv` first. Neither copy has a `gws/` folder, so both fall back to `merged_gw.csv`.
- The root modules the tools import (`fpl_hist`, `fpl_pit`, `fpl_bt`) open the same three CSVs and nothing else.
- `cleaned_players.csv`: 0 mentions in `tools/`. `football-data`: comments and help text only; the tools read `tools/odds/`. Neither is opened by any module.
- The PC copy holds 44 files: the 22, `cleaned_players.csv`, `DOWNLOADS_2026-10-19.txt` and 20 under `football-data/`. No file a tool opens is missing from `hist/`.

My audited runs (an audit hook on `open`, an `os.path.exists` wrapper):

- `gw_pass` and `planner_live` each open exactly four hist files: 2025-26 `merged_gw.csv`, `players_raw.csv`, `teams.csv` and 2026-27 `elements_positions.csv`.
- With `--hist` they open them under the PC copy only. Without it they open them under the clone's `hist/` only, and never probe the PC copy.
- The comparison clone has no `historical/` folder at all.

## 3. Manifest — PASS

- 22 rows, 6 columns, LF, 7,033 bytes. The 22 files total 27,352,666 bytes.
- Every row's byte count and sha256 equals the file in a fresh clone's `hist/`, the file in the PC copy, and every earlier record that names the file. I parsed `worklog/downloads_2026-10-19.md`, `worklog/downloads_2026-10-19b.md`, `prereg/S11.md` lines 26-28 and `historical/DOWNLOADS_2026-10-19.txt`.
- Every `fetched_utc` and source URL equals the cited record's. The two 2026-27 rows reword the record's source cell; the bootstrap's byte count (1783844) and sha256 match it.
- The three 2025-26 files with no record (`fixtures.csv`, `merged_gw.csv`, `teams.csv`) say "not recorded (file modified 2026-10-17T15:05:49Z)". That is their modification time on disk. Nothing is invented.
- Their blob SHA-1 claim holds. Public reads, no login, no `gh`, no token (`curl -q`, generic User-Agent), saved to the new empty folder `V\dl_api`, read with `python -I`:

| URL | Time (UTC) | Result |
|---|---|---|
| `https://api.github.com/repos/vaastav/Fantasy-Premier-League/contents/data/2025-26?ref=9779cdbc0c07f6c900c2d0c181ddf6bb9c800f88` | 2026-12-04T17:16:07Z | 200, 7,435 bytes |
| `https://api.github.com/repos/vaastav/Fantasy-Premier-League/contents/data/2025-26/gws?ref=9779cdbc0c07f6c900c2d0c181ddf6bb9c800f88` | 2026-12-04T17:16:07Z | 200, 54,746 bytes |

| File | vaastav blob at `9779cdbc` | `git hash-object --no-filters`, PC copy and clone |
|---|---|---|
| `fixtures.csv` | `2d69be73aa81092d6d8c1dfcb2254674735e959d`, 1,014,129 bytes | equal |
| `gws/merged_gw.csv` | `b2a5ec06d398224e325991016dff5770b249c881`, 5,445,456 bytes | equal |
| `teams.csv` | `0b73c63064030d944b54fba35971652cd82f2c41`, 1,744 bytes | equal |
| `players_raw.csv` (has a record) | `2d371209cd75751a04df888521946756507fce33`, 380,363 bytes | equal |

The session's own listings are dated 17:02:25-26 UTC, after the prereg commit, as the manifest says.

## 4. Bytes — PASS

- `.gitattributes` gains `hist/** -text` as its last rule, after `* text=auto`. `git check-attr`: `text: unset` for hist files.
- `git ls-files --eol hist`: 4 files `i/crlf w/crlf attr/-text` (the four `players_raw.csv`), 19 `i/lf w/lf attr/-text`.
- Fresh clone with this PC's `core.autocrlf=true`: all 22 match the manifest.
- Fresh clone with `core.autocrlf=false` and `core.eol=lf` (the Linux runner's checkout): all 22 match, and the ten new tests are green there.
- The eol attributes of all 413 pre-existing tracked files are unchanged by the new line.

## 5. Defaults — PASS

- At `f1d834a`, 36 lines in `tools/` name `historical`. At `51f5bbe`, 3 remain, all in `make_prior.py`: two docstring lines and the record label `f"historical/{season}"`.
- Changed: 30 defaults and fallbacks in 21 files, and 3 doc or help strings. Each one only swaps the folder name.
- 28 `--hist`, `--prior` and `--rules` arguments: 24 are `os.path.join(ROOT, "hist", ...)`, 3 are `default=HIST` (`blank_double`, `rules`), 1 is `None` (`points_pmf`, with its two fallbacks changed).
- `python -I tools/make_prior.py --check` in a fresh clone: "identical to a regeneration from ...\hist\2025-26", exit 0. With `--hist C:/GIT/FPL/historical`: identical, exit 0.
- An explicit `--hist` to the PC copy works in `gw_pass`, `planner_live`, `blank_double` and `rules`.

## 6. Runner untouched — PASS

- `git diff --name-only master...histrepo`: 50 files. `.gitattributes`, 23 under `hist/`, `tests/test_histrepo.py`, 21 under `tools/`, 4 under `worklog/histrepo/`.
- None is `fpl_*.py`, `checks.py`, `p1_eval.py`, `test_fpl.py`, `.github/`, `requirements.txt` or `priors/`. The diff of those paths between `f1d834a` and `7ccf4be` is 0 lines.
- `tests.test_S4.CLI.test_nightly_imports_nothing_under_tools_or_analysis` and `tests.test_S3.FastTrack.test_the_nightly_imports_nothing_under_tools_or_analysis` pass on the branch.
- No runner module names `hist/`. `fpl_prepush.is_data` does not treat `hist/` as a data path, so the hook will not reject the merge.
- Check 24 (repo size) warns at 500 MB and fails at 900 MB. The largest new file is 5,445,456 bytes, under the 50 MB file limit.

## 7. Tests — PASS

**Hermetic.** Run under an audit hook: 129 opens, all inside the checkout; no socket, subprocess, registry or sqlite event. The file uses no clock, no environment variable and no git.

**Red then green** (`tests/test_histrepo.py`, 10 tests):

| Tree | Result |
|---|---|
| `f1d834a` plus the test file (either version) | 10 of 10 red (6 failures, 4 errors) |
| `52c7ffb` (files in, defaults not yet changed) | 5 red: the three defaults tests, `test_gw_pass`, `test_planner_live` |
| `51f5bbe` | 10 of 10 green |

**Mutants** (scratch copy of `51f5bbe`, one at a time, restored after each): 26 of 26 red.

- A default put back: `gw_pass --hist`, `planner_live --hist`, `blank_double.HIST`, `rules.HIST`, `hist_pit`'s default folder, `gw_pass.bundle`'s fallback, `points_pmf`'s fallback, `points_pmf --prior`, `xp_v2_replay --rules`, `make_prior --hist`.
- A default made an absolute PC path or the bare string `"historical"`; a code string `"historical/2025-26"` added.
- One bit flipped in `hist/2024-25/merged_gw.csv`; CRLF turned to LF in `hist/2025-26/players_raw.csv`.
- An extra file; a file deleted; a file and its manifest row both deleted.
- A manifest sha256 changed; a byte count changed; a fetch time emptied; a named file's path renamed.
- The `-text` line removed; moved before `* text=auto`; narrowed to `hist/*`; a later `*.csv text` rule appended.

Two probes of mine stay green. Both are outside what the prereg pins (note 4).

**Full suite by discovery** (`python -m unittest discover -v -p "test*.py"`, fresh clones):

| Clone | Plain | With `FPL_DATA_DIR=C:\GIT\FPL-data` |
|---|---|---|
| `master` `f1d834a` | Ran 890, OK (skipped=11) | Ran 890, OK (skipped=4) |
| `histrepo` `7ccf4be` | Ran 900, OK (skipped=11) | Ran 900, OK (skipped=4) |

- The only difference in test ids is the ten new tests. The plain counts equal the session's.
- `C:\GIT\FPL-data` was only read: 365 files identical before and after (names, sizes, modification times, sha256); `git status` clean at `a426aa7`.

## 8. The comparison — PASS

I read `compare.py` and `frozen_run.py`. Their sha256 equal the ones printed in `compare.txt`. `run.txt` names commit `51f5bbe`, 0 modified tracked files, and the sha256 of the committed `compare.txt`.

**My re-run of the item's script** (byte-identical copies in `V\cmp_scripts`; `--code` a fresh clone of `51f5bbe`; `--data` my clone at `a426aa7`; `--pc C:/GIT/FPL/historical`; `--now 2026-12-04T09:41:00Z`; `--runs V\runs`; `--out V\cmp_out`): **VERDICT: PASS (77 of 77 checks)**.

| Output | A (PC copy) vs B (committed copy) | sha256, first 16 |
|---|---|---|
| `gw14_pass.txt`, 19,695 bytes | byte-identical | `999c00b917e967bb` |
| `xp_v2_all.csv`, 28,656 bytes | byte-identical | `d59e6383cab03852` (the session's too) |
| `planner_live_gw14.txt`, 2,430 bytes | byte-identical | `5b4d40e47708b62b` (the session's too) |
| both `run.txt` | only the `args:` line differs | |

- Manifest against the PC copy: 22 of 22 before the runs and after. I also compared A and B with `cmp` directly.
- **My own driver** (`V\scripts\audit_run.py`, clock fixed at 17:30:00Z, audit hook): the same result, and the proof in check 2 that A read only the PC copy and B only `hist/`.

**Could the frozen clock hide a difference? No.**

- A and B share the instant, so the clock cannot separate them. It could only hide a hist difference if the tools' use of the files depended on the time.
- B against C (real clock) differs in one line, "generated ... UTC", in the session's run and in mine. `xp_v2_all.csv` and `planner_live_gw14.txt` do not differ at all.
- Three fixed clocks (17:00Z the session's, 17:30Z and 09:41Z mine) and two real-clock runs give the same bytes below line 1 of `gw14_pass.txt`. 09:41Z is before the data's last odds snapshot (10:49Z).

**Beyond the two tools.** The comparison opens 4 of the 22 files. I also ran, from the PC copy and from the committed copy: `blank_double history`, `blank_double test`, `rules test` for 2025-26, 2023-24 and 2024-25, and `hist_pit` on 2022-23 to 2025-26. Every printed output is equal once the folder path is normalised. Together these runs open 19 of the 22. The other three (`players_raw.csv` of 2022-23, 2023-24 and 2024-25) rest on their sha256.

## 9. The PC copy — PASS

- All 22 files match the manifest's sha256, at the start and at the end of my run. All 44 files under `historical/` are identical before and after (names, sizes, modification times, sha256).
- All 22 carry the read-only attribute, the six the prereg names included (2024-25 and 2025-26 `merged_gw.csv` and `teams.csv`; 2026-27 `elements_positions.csv` and `game_config.json`). Their modification times are still October's.

## 10. Repo size — reproduced

| Single-branch clone | size-pack | pack file | `.git` | checkout | objects |
|---|---|---|---|---|---|
| `master` `93d83a0`, the session's clone, measured by me | 4.85 MiB | 4,979,378 | 5,163,320 | 6,566,626 (411 files) | 3,635 |
| `master` `93d83a0`, my rebuild | 4.85 MiB | 4,980,169 | (repacked) | 6,566,626 (411 files) | 3,635 |
| `master` `f1d834a`, my clone | 4.85 MiB | 4,985,744 | 5,170,014 | 6,577,894 (413 files) | 3,640 |
| `histrepo` `51f5bbe`, the session's clone, measured by me | 10.76 MiB | 11,182,137 | 11,371,041 | 33,946,054 (437 files) | 3,706 |
| `histrepo` `7ccf4be`, my clone | 10.77 MiB | 11,184,682 | 11,374,251 | 33,959,812 (441 files) | 3,714 |

- The prereg's "before" numbers (4.85 MiB; 5,163,320; 6,566,626) reproduce exactly.
- Growth: about +5.9 MiB packed, +27.4 MB checked out.
- The local repository, all branches: size-pack 28.48 MiB, plus 143 loose objects (8.03 MiB) today.

## Agent-file checks

- **A1, point-in-time.** Not applicable. The item produces no forecast, feature or metric; it moves 22 static files, and their bytes are unchanged.
- **A5, recording path.** Two scratch copies of `data` at `a426aa7`; `--restore`, then `fpl_edge.py --record` for all seven sources, with `f1d834a`'s code and with `51f5bbe`'s.
  - Both exit 0 with the same counts (own 305, xg 285, minutes 285, bottomup 285, fpl_ep 677, bottomup_lambda 285, xp_v2 305).
  - The two logs have 107,521 rows each. They differ only in `made_at` of the 2,427 re-recorded GW14 rows. Every other column equals the other log and the committed log.
  - So the logs are not byte-identical: `made_at` is the real clock of each run. No model's forecast moved.
- **A7, secrets.** I scanned all 50 added or changed files for `apiKey=`, Authorization and Bearer values, `ODDS_API_KEY` values, GitHub tokens, private keys, AWS keys, 32-hex strings, `password/secret/token=` and URLs with credentials: 0 matches. The only query strings in `hist/` are 54 `utm_` links.

## Notes for the chat (none stops the PASS)

1. **The test changed in the code commit.** `51f5bbe` edits `test_every_hist_prior_and_rules_default_is_hist`: it now also accepts `default=HIST`, and needs 25 parsers, not 30 (28 exist). As first written it could not go green. The prereg's wording is "`os.path.join(ROOT|HERE, "hist", ...)` or `None`"; `HIST` is a third form. `test_module_constants` covers it for both modules that use it, and my mutants of both go red. The commit message says so.
2. **The files were committed before the tests** (`c3c450d`, then `52c7ffb`, 88 seconds apart). The prereg says red "is shown before the files and the code land". Nothing has landed on master, and I reproduced red on `f1d834a` (10 of 10) and on `52c7ffb` (5 of 10).
3. **Three older tests still look for `ROOT/historical`**: `tests/test_S4.py:450`, `tests/test_S5.py:314`, `tests/test_W3.py:254`. On a clone without the PC copy two of them skip ("no 2025/26 copy"; "the real 2025/26 files: FPL_DATA_DIR and historical/2025-26"), though `hist/` now holds the files. Out of this item's scope; a follow-up could point them at `hist/`.
4. **Two probes survive the new tests**, both outside what the prereg pins:
   - `xp_v2_replay --prior` defaulting to the wrong season, `hist/2023-24`;
   - `gw_pass.bundle`'s fallback set to the absolute string `"C:/GIT/FPL/historical"` (a fallback, not an argparse default, and not starting with `historical/`).
5. **Fetch dates.** Three 2025-26 files have none, and the manifest says so. Also, 2024-25 `merged_gw.csv` and `teams.csv` were last modified 2026-10-19T12:55:16Z, while their recorded fetch (`prereg/S11.md`) is 06:02:17Z and 06:02:18Z. No record explains 12:55. Their bytes match both records, 06:02 and 17:05.
6. **"After" on the merged master is still to be measured.** The prereg asks for it. My branch numbers are in check 10.
7. **2022-23 `merged_gw.csv` and `players_raw.csv` (4.9 MB) are opened by no default path.** They are reachable only through an explicit folder (`hist_pit`, `backtest --hist`, `--prior`). The prereg pins "can open", so they are in.

Smaller points:

- `worklog/histrepo/run.txt` records `compare.txt`'s sha256 as written (LF). A Windows checkout with `core.autocrlf=true` turns the file to CRLF, so the hash matches the repository's bytes, not that checkout's. The same holds for every text file under `worklog/`.
- The suite opens `hist/` files without `-I` (it hashes them as bytes), as the tools and tests already do for `tools/odds/`. `test_no_file_outside_the_manifest` stops a stray file from sitting in `hist/`.
- No key-like string appears in this report.

## What I ran outside my scratch folder

Nothing that changes anything, except writing this file.

- `C:\GIT\FPL`: `git log`, `show`, `diff`, `grep`, `status`, `ls-files`, `ls-tree`, `check-ignore`, `count-objects`, `for-each-ref`, `rev-parse`, `merge-base`, `worktree list`, `config --show-origin`, and `git clone --no-local` reading from it. No worktree, branch, stash or commit. `git status --porcelain` was empty before I wrote this file.
- `C:\GIT\FPL\historical`: read and hashed; `attrib` to list attributes. No attribute or byte changed.
- `C:\GIT\FPL-data`: `git status`, `git rev-parse`, a file listing with hashes, and the suite reading it through `FPL_DATA_DIR`.
- Network: the two GETs in check 3.
- `C:\GIT\FPL-b`: not touched.

VERDICT: PASS

The prereg was committed and pushed before any file, test or code of the item. The 22 files under `hist/` are every file under `historical/` that a tools module can open, and each is byte-identical to the PC copy, to every earlier download record and, for the 2025-26 files, to vaastav's blobs at the pinned commit; where no fetch time was recorded the manifest says so. Git stores and checks them out byte for byte under both line-ending settings. Every tools default and fallback now resolves to `ROOT/hist`, with `make_prior`'s label and its committed prior file unchanged. No runner file differs, and the regenerated forecasts are equal in every column but the recording time. The new tests are hermetic, red before and green after, and red under all 26 of my mutants; the full suite goes from 890 to 900 tests, OK, with and without the real data. The comparison passes 77 of 77 on my re-run, my own audited runs show run A reading only the PC copy and run B only the committed copy, and the frozen clock changes nothing but the "generated" line. The notes above are for the chat and stop nothing.
