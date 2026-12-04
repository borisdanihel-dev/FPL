# histrepo — the historical inputs in the repo (Fri 4 Dec)

Offline work (FAST.md item 1): no runner file changes, no dry run, no landing night. Prereg: `prereg/histrepo.md`
(`f1d834a`). It holds Boris's item verbatim (received 16:54 UTC), and the design was pinned before any file or code.
Main session: Opus 5.5. Verifier: Fable, effort high.

## What changed (`histrepo` over master `f1d834a`)

| commit | what |
|---|---|
| `c3c450d` | **The 22 files**, copied byte for byte from `C:\GIT\FPL\historical\` into `hist/<season>/`. **`hist/MANIFEST.tsv`**: one row per file, with path, bytes, sha256, fetch time (UTC), source URL and the record it comes from. **`.gitattributes`**: `hist/** -text`. |
| `52c7ffb` | **`tests/test_histrepo.py`**, 10 hermetic tests. Red on master. |
| `51f5bbe` | **The defaults.** 30 defaults and fallbacks in 21 files under `tools/` now point at `ROOT/hist`. That covers every `--hist`, `--prior` and `--rules` default, `blank_double.HIST`, `rules.HIST`, the `gw_pass.bundle` fallback, `points_pmf`'s two fallbacks and `hist_pit`'s default folder. Three doc and help strings that named the default changed with them. **The final code.** |
| `7ccf4be` | **The comparison** (item point 3): `worklog/histrepo/compare.py`, `frozen_run.py`, `compare.txt` and `run.txt`. |
| this commit | This report, the verifier's report, the CHANGELOG and the state file. |

### Where the files went, and why

- **`hist/` on master.** A clone of master (a cloud session, another PC) holds the inputs beside the code. Each tool
  finds them from its own location, with no second branch or worktree.
- **Not `historical/`.** That name is the PC copy's folder and is gitignored. Committing there would have made the
  PC copy the tracked copy, so the comparison would have compared a folder with itself.
- **`-text` is needed.** This PC has `core.autocrlf=true`, and the four `players_raw.csv` files are CRLF while the
  rest are LF. Without the attribute, git would rewrite their line endings and change their sha256.
- **Proof the bytes survive.** `git ls-files --eol` shows `i/crlf w/crlf attr/-text` for the four `players_raw.csv`
  files. A fresh clone on this PC matches all 22 sha256.

### The 22 files: every file under `historical/` that a module in `tools/` can open

- **2018-19 to 2021-22:** `fixtures.csv`, read by `blank_double`'s season table.
- **2022-23 to 2025-26:** `fixtures.csv`, `merged_gw.csv`, `players_raw.csv` and `teams.csv`.
  - `blank_double.team_names` reads `teams.csv` wherever it exists, `2022-23` included, so a missing file would
    change its output silently.
  - `hist_pit.py` and `backtest.py` take any season folder.
- **2026-27:** `elements_positions.csv` and `game_config.json`.
- **Not committed**, because no module in `tools/` opens them:
  - `2025-26/cleaned_players.csv`;
  - `football-data/` (20 files): the tools read the committed copies in `tools/odds/` instead;
  - `DOWNLOADS_2026-10-19.txt`: a manifest, already copied into `worklog/downloads_2026-10-19.md`.

### Source, fetch date and sha256 (item point 1)

- **Every recorded sha256 matches the file.** The script that copied the files stopped on any mismatch, and there
  were none.
- **19 files** have a URL and fetch time on record:
  - `worklog/downloads_2026-10-19.md` and `downloads_2026-10-19b.md` (vaastav pinned at `9779cdbc`, and the FPL
    API);
  - `prereg/S11.md` for 2024-25 `merged_gw.csv` and `teams.csv`. Those two were fetched from vaastav `master` at
    06:02 UTC on 19 Oct; the re-fetch at `9779cdbc` gave the same bytes.
- **Three 2025-26 files** have been on disk since 17 Oct with no download record: `merged_gw.csv`, `fixtures.csv`
  and `teams.csv`.
  - Their fetch date stays "not recorded". The manifest gives the file modification time (2026-10-17T15:05:49Z),
    labelled as such.
  - Their source is now established. Each file's git blob SHA-1 equals vaastav's at the pinned commit `9779cdbc`.
    This was checked at 17:02:25 UTC through the public GitHub contents API, which returns hashes and no file
    content; the response was read with `python -I`.

### The PC copy (item point 2)

- Not edited, moved or deleted. All 22 files match the manifest before and after every run.
- Six of the 22 were writable. They are now read-only, attributes only, each sha256 unchanged:
  - 2024-25 `merged_gw.csv` and `teams.csv`;
  - 2025-26 `merged_gw.csv` and `teams.csv`;
  - 2026-27 `elements_positions.csv` and `game_config.json`.
- An explicit `--hist C:/GIT/FPL/historical` works as before. `make_prior --check` reports the committed prior
  identical from both copies.

## Measured

- **Suites, by discovery on fresh clones:**
  - master `f1d834a`: 890 OK plain (11 skipped); 890 OK with `FPL_DATA_DIR` (4 skipped).
  - `51f5bbe`: 900 OK plain (11 skipped); 900 OK with `FPL_DATA_DIR` (4 skipped).
- **Red first.** `tests/test_histrepo.py` on master `f1d834a`: 10 of 10 red (6 failures, 4 errors). On `c3c450d`
  (files, no tool change), the 5 defaults tests were red.
- **Mutants: 14 of 14 red.**
  - Defaults: gw_pass `--hist`, the `gw_pass.bundle` fallback, planner_live `--hist`, `blank_double.HIST`,
    `rules.HIST`, `hist_pit`'s folder, points_pmf `--prior`, and xp_v2_replay `--rules` set to a literal path.
  - Files: a byte flipped in a hist file, an extra file, a manifest hash changed, a manifest row dropped, the
    `-text` line removed, and a `players_raw.csv` converted from CRLF to LF.
- **The comparison (item point 3), code `51f5bbe`, data `a426aa7`: VERDICT PASS, 77 of 77 checks.**

  | tool | output | PC copy (A) vs committed copy (B) |
  |---|---|---|
  | gw_pass | `gw14_pass.txt` (19,695 bytes) | byte-identical, `4085d15b…` |
  | gw_pass | `xp_v2_all.csv` (28,656 bytes) | byte-identical, `d59e6383…` (the same hash as this morning's GW14 pass, `worklog/gw_pass/gw14/run.txt`) |
  | planner_live | `planner_live_gw14.txt` (2,430 bytes) | byte-identical, `5b4d40e4…` |
  | both | `run.txt` | only the `args:` line differs (`--hist`, `--out`) |

  - **Why the clock was fixed.** Each run is a subprocess with `python -I`, with `datetime.now` fixed to
    2026-12-04T17:00:00Z, because gw_pass prints its generation minute.
  - **The real-clock control run (C) against B:** in `gw14_pass.txt` only the "generated" minute differs;
    `xp_v2_all.csv` and the planner output are identical. Fixing the clock hides nothing else.
- **Repo size (item point 4):**

  | measure | before: master `93d83a0` | after: `histrepo` `51f5bbe` (the verifier's on `7ccf4be`: 10.77 MiB, 11,374,251, 33,959,812) |
  |---|---|---|
  | fresh single-branch clone, pack | 4.85 MiB | 10.76 MiB (+5.91 MiB) |
  | fresh single-branch clone, `.git` | 5,163,320 bytes | 11,371,041 bytes |
  | checkout (without `.git`) | 6,566,626 bytes | 33,946,054 bytes (`hist/` 27,359,699) |
  | local repository, all branches, pack | 28.48 MiB (+ 0.32 MiB loose) | 28.48 MiB + 8.03 MiB loose (not repacked) |

  The nightly checks out master, so each run fetches about 6 MiB more and writes about 27 MB more to disk.
- **No runner change.** `git diff --name-only master...histrepo` lists `.gitattributes`, `hist/`, `tests/` and
  `tools/` only. `tests/test_S4`'s "the nightly imports nothing under tools/ or analysis/" passes.
- **Secret check before the commit:** no `apikey=` or `api_key=` in any hist file. No local `ODDS_API_KEY` is set,
  so the key's value could not be searched for. gitleaks itself runs only in Actions, on the push to master.

## Verifier

**PASS** (`worklog/verify_histrepo.md`). backtest-verifier, Fable 5.2, effort high, 17:12-17:35 UTC. It read the
agent file from disk first. The write guard afterwards was clean: `git status` showed only
`worklog/verify_histrepo.md`, and `git diff` was empty.

- **Its own checks:**
  - The suites on fresh clones: 890 OK before and 900 OK after, both plain (11 skipped) and with `FPL_DATA_DIR`
    (4 skipped).
  - 26 of its own mutants were all red.
  - It reran the comparison with a different fixed clock: PASS, 77 of 77, with the same hashes.
  - An audit hook showed run A opening files only under the PC copy and run B only under `hist/`.
  - `blank_double`, `rules` and `hist_pit` print the same output from both copies.
  - The recording path, `--record` with the old and the new code, differs only in `made_at`.
  - The vaastav blob SHA-1 of the three 2025-26 files, rechecked through the public API at 17:16:07Z.
  - The repo sizes, reproduced.
- **Its notes (none stops the PASS):**
  1. `51f5bbe` also loosened the defaults test. It accepts `default=HIST`, which `test_module_constants` checks, and
     needs at least 25 parsers where 28 exist. As first written in `52c7ffb`, it could not go green on correct
     code. The prereg's wording names only the `os.path.join` form or `None`. The commit message discloses the
     change.
  2. The files were committed 88 seconds before the tests. Red was shown on master `f1d834a` with the final test
     file, and nothing has landed before it.
  3. Three older tests still look for `ROOT/historical`: `tests/test_S4.py:450`, `tests/test_S5.py:314` and
     `tests/test_W3.py:254`. On a clone without the PC copy they skip, though `hist/` now holds the files. That is
     out of scope here; see decision 4.
  4. Two of its probes survive the new tests, both outside what the prereg pins: a default pointing at the wrong
     season inside `hist/`, and a non-argparse fallback set to an absolute PC path.
  5. The modification time of 2024-25 `merged_gw.csv` and `teams.csv` is 2026-10-19T12:55:16Z. Their recorded fetch
     is 06:02 UTC, and no record explains 12:55. Their bytes match both records.
  6. 2022-23 `merged_gw.csv` and `players_raw.csv` (4.9 MB) are reached only through an explicit folder argument.
     The prereg pins "can open", so they are in.

## Decisions for the chat

1. The name histrepo: accept?
2. Six PC files are now read-only, attributes only (Boris's "stays read-only"). Keep that?
3. `hist/` adds about 6 MiB to every clone of master, the nightly's checkout included. The alternative, a dedicated
   branch, would need a second worktree wherever a tool runs. Keep master?
4. Follow-up: point the three older tests that look for `ROOT/historical` at `hist/` (verifier note 3)? They would
   then run in the nightly's test gate instead of skipping, which makes it a change to what the gate runs. Not done
   here.
