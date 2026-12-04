# histrepo: the historical inputs in the repo, so the full GW pass runs without Boris's PC

Committed before any file, code or test for this item. Written Fri 4 Dec 2026, 17:01 UTC; the commit time
governs. Name "histrepo" proposed by the session (the item says "name it").

## Item, Fri 4 Dec (Boris's message verbatim, received 16:54 UTC)

Item (name it) — historical inputs in the repo, so the full GW pass runs without Boris's PC.
1. Prereg first. Commit the files the offline tools read from historical/ (2025-26 players_raw.csv and merged_gw.csv, 2026-27 elements_positions.csv, and anything else tools/ opens there) to the repo, in the folder you judge best (master or a dedicated branch). Record each file's source, fetch date and sha256.
2. Point the tools' --hist default at the committed copy. The PC copy stays read-only as the reference.
3. Test: gw_pass and the xp_v2 planner on the same data must give byte-identical output from the committed copy and from the PC copy.
4. Offline tools only: no runner change, no landing night needed. Report the repo size before and after.

## Kind of work

- **Offline work** (FAST.md item 1). Only `tools/` code changes, plus the new files and one `.gitattributes` line.
- No runner file is touched: no `fpl_*.py`, `checks.py`, `test_fpl.py` or workflow.
- The existing test still proves the nightly imports nothing under `tools/`.
- The new test goes in `tests/test_histrepo.py` (FAST.md item 5).
- No dry run, no dispatch, no landing night. The merge to master follows tests, verifier PASS and a clean write guard.

## Design (session's reading, pinned before code)

### 1. Folder: `hist/` on master

- **Why master, not a dedicated branch.** A clone of master (a cloud session, a second PC) then holds the inputs
  beside the code. Each tool's default resolves from its own location (`ROOT/hist`). No second worktree or branch
  is needed.
- **Why not `historical/`.** The PC copy lives at `C:\GIT\FPL\historical\`, which is gitignored (`.gitignore`:
  `historical/`, a pattern that matches any folder of that name). Committing there would make the PC copy the
  tracked copy, so the comparison in 3 would compare a folder with itself. The PC copy stays where it is, ignored
  and read-only.
- **Layout.** `hist/` mirrors `historical/`'s layout: `hist/<season>/<file>`. Every tool's default only swaps
  the folder name.

### 2. Files: 22, every file under `historical/` that a tool in `tools/` can open

- `2018-19`, `2019-20`, `2020-21`, `2021-22`: `fixtures.csv`. Read by `tools/blank_double.py` history, for all
  seasons in `SEASONS`.
- `2022-23`, `2023-24`, `2024-25`, `2025-26`: `fixtures.csv`, `merged_gw.csv`, `players_raw.csv`, `teams.csv`.
  - Read by `blank_double`, `backtest`, `shares`, `rules`, `xp_v2_*`, `make_prior`, `builder`, `planner*`,
    `odds_lambda`, `minutes_v2`, `hist_pit` and `defcon`.
  - `blank_double.team_names` reads `teams.csv` for every season where it exists, `2022-23` included. A missing
    file would change its output silently.
  - `hist_pit.py` and `backtest.py` take any season folder.
  - So all four files of each of these seasons go in.
- `2026-27`: `elements_positions.csv`, `game_config.json`. Read by `rules`, `xp_v2_replay`, `xp_v2_live` and
  `builder`.
- **Not committed**, because no file in `tools/` opens them:
  - `2025-26/cleaned_players.csv`;
  - `football-data/` (20 files): the tools read the committed copies under `tools/odds/` instead;
  - `DOWNLOADS_2026-10-19.txt`: a manifest. Its content is already in `worklog/downloads_2026-10-19.md` and in
    the new manifest.

### 3. Bytes stored exactly

- The PC has `core.autocrlf=true`, and the four `players_raw.csv` files are CRLF while the rest are LF.
- So `.gitattributes` gains `hist/** -text`, after `* text=auto`. Git stores and checks out every byte as is, on
  Windows and on the Linux runner alike.

### 4. Record: `hist/MANIFEST.tsv`

- One row per file: path, bytes, sha256, fetched (UTC), source URL, and the record it comes from.
- **Sources** come from the existing records, never inferred:
  - `worklog/downloads_2026-10-19.md` (`historical/DOWNLOADS_2026-10-19.txt`);
  - `worklog/downloads_2026-10-19b.md`;
  - `prereg/S11.md` (2024-25 `merged_gw.csv` and `teams.csv`: fetched from vaastav `master` at
    2026-10-19T06:02:17Z/06:02:18Z; the 19b re-fetch at the pinned commit gave the same bytes).
- **The three 2025-26 files on disk since 17 Oct** (`merged_gw.csv`, `fixtures.csv`, `teams.csv`) have no
  download record. `HISTORICAL_VALIDATION.md` names vaastav as the source, but no URL, commit or fetch time is
  recorded.
  - Their fetch date is written as "not recorded", beside the file modification time 2026-10-17T15:05:49Z, which
    is labelled as such.
  - Their source is checked once. The git blob SHA-1 of each file (`git hash-object --no-filters`) is compared
    with the blob SHA-1 that vaastav's repository holds at the pinned commit `9779cdbc…`.
  - The comparison uses the public GitHub contents API, which returns directory listings and blob hashes, not
    file content. The response is saved as data in a scratch folder and read with `python -I`.
  - If the hashes match, the manifest says "bytes identical to vaastav at 9779cdbc (blob SHA-1 checked <time>)".
    If they do not, it says "source not recorded". Either way the fetch date stays "not recorded".

### 5. PC copy

- Not edited, moved or deleted.
- Six of the 22 files there are writable, not read-only:
  - 2024-25 `merged_gw.csv` and `teams.csv`;
  - 2025-26 `merged_gw.csv` and `teams.csv`;
  - 2026-27 `elements_positions.csv` and `game_config.json`.
- The session sets the read-only attribute on those six, as "stays read-only" says. Each file's sha256 is checked
  before and after, and the attributes change only.

### 6. Defaults

- Every default in `tools/*.py` that points at `ROOT/historical` (or `HERE/historical`) points at `ROOT/hist`
  instead. That covers:
  - the `--hist`, `--prior` and `--rules` argparse defaults;
  - the `HIST` constants in `blank_double.py` and `rules.py`;
  - the fallbacks in `gw_pass.bundle` and in `points_pmf`;
  - `hist_pit.py`'s default folder.
- Help and doc strings that state the default path are updated to match.
- **Not changed:** `make_prior.py`'s record label `"historical/{season}"`. It is part of the bytes of the committed
  `priors/s11_prior_2025-26.json`, and `--check` must still find that file identical.
- An explicit `--hist C:/GIT/FPL/historical` still works as before.

## Acceptance tests (`tests/test_histrepo.py`, hermetic; they read only files in the checkout)

1. **Manifest.**
   - Every row's file exists under `hist/` with exactly the recorded byte count and sha256.
   - `hist/` holds no file outside the manifest, except `MANIFEST.tsv` itself.
   - There are 22 rows, including the three files the item names.
2. **Stored byte for byte.** `.gitattributes` has `hist/** -text` after `* text=auto`. Test 1's sha256 check also
   fails if a checkout converts line endings, because the `players_raw.csv` files are CRLF.
3. **Defaults.**
   - **Static (AST):** no `os.path.join(...)` in `tools/*.py` code has the component `"historical"`, and no code
     string starts with `"historical/"`. Docstrings and `make_prior`'s f-string label are exempt. Each `--hist`,
     `--prior` and `--rules` default in `tools/` is `os.path.join(ROOT|HERE, "hist", ...)` or `None`.
   - **Behaviour:** the parsed `--hist` default of `gw_pass` and `planner_live` is `ROOT/hist`, read through their
     own parsers with `parse_args` intercepted. `blank_double.HIST` and `rules.HIST` equal `ROOT/hist`.
4. **Red first.** On master as it is (`93d83a0`), tests 1-3 fail. This is shown before the files and the code
   land.
5. **Mutants** (scratch copy). Each must turn the suite red:
   - a default put back to `historical` (gw_pass, planner_live, blank_double `HIST`, `hist_pit`);
   - one byte flipped in a committed file;
   - an extra file added under `hist/`;
   - a manifest hash changed;
   - the `-text` line removed.

## The comparison (item point 3; a one-off script, `worklog/histrepo/compare.py`)

This is not part of the suite: the PC copy exists only on this PC, and the tests are hermetic.

- **Code:** a clean clone of the item's final code commit, so each `run.txt` shows 0 modified tracked files.
- **Data:** a detached worktree of the `data` branch at a pinned commit (its SHA goes in the report), used by both
  runs.
- **Runs:** each tool runs twice, in its own subprocess with `python -I`. Run A takes `--hist
  C:/GIT/FPL/historical` (the PC copy). Run B takes no `--hist` (the default, the committed copy). Each run has its
  own `--out`. The tools are:
  - `tools/gw_pass.py` (the full GW pass);
  - `tools/planner_live.py` (the xp_v2 planner).
- **Clock:** `gw_pass` prints its generation time to the minute. A small driver fixes `datetime.now` to one
  instant for both runs of a pair, in every loaded module of the clone, then calls the tool's own `main(argv)`.
  The time is then the only other input to hold equal.
- **Pass criteria:**
  - every output file of run A is byte-identical to run B's, for both tools;
  - in `run.txt` only the argv line may differ (`--hist`); its output SHA-256 lines must match;
  - before and after the runs, the 22 PC files match the manifest's sha256, so committed and PC bytes are equal
    file by file.
- Anything else is a FAIL. The item stops.

## Repo size, before and after (item point 4)

- **Before** (measured 16:58 UTC, master `93d83a0`):
  - a fresh single-branch clone of master: pack 4.85 MiB; `.git` 5,163,320 bytes; checkout 6,566,626 bytes;
  - the local repository (all branches, `data` included): pack 28.48 MiB.
- **After:** the same measures on the merged master.

No re-tuning after viewing results.

## Rulings, Fri 4 Dec 20:15 UTC (Boris's message verbatim, received at 20:14 UTC by the clock (the session's first `date -u` after it: 20:14:38); for this item: points 1-3 and 6; point 4 is the new item `prereg/histtests.md`, point 5 is in `prereg/S8d.md`)

Rulings (Fri 4 Dec, 20:15 UTC). Record verbatim.
1. Name histrepo: accepted.
2. The six PC files stay read-only: yes. historical/ on the PC is the reference copy.
3. hist/ stays on master: yes. A 10.8 MiB clone is fine, and one checkout everywhere is the point.
4. Point test_S4, test_S5 and test_W3 at hist/: yes. Because they then run in the nightly's test gate, treat this as a runner change: prereg, dry run, a landing night after runcommit and T1/T2, Boris's click. Confirm the tests are offline and deterministic, and report how long they add to the gate.
5. S8d priority: start after Saturday's landings and land it before Fri 11 Dec 07:30 UTC. That's an offline tool change, same path as histrepo. The scheduled GW15 deadline message runs Sat 12 Dec 08:00 UTC and should get the right free-transfer count from the tool itself. Tests as ruled: a rolled week, a missed deadline, the cap of 5.
6. The block about PRs #37–#40 / decisions #41–#42 belongs to another project (pasted by mistake). Right call to apply nothing; nothing to record beyond that.

- **Effect here:** the name histrepo, the six read-only PC files and `hist/` on master are accepted as they
  landed (`f1d834a..1108e1c`). Nothing changes.
