# histtests: test_S4, test_S5 and test_W3 read `hist/` instead of `historical/` (runner change, by ruling)

Committed before any code for this item. Written Fri 4 Dec 2026, 20:17 UTC; the commit time governs.

- **Name:** proposed by the session (Fri 4 Dec). Boris may rename it.
- **Kind:** runner change, by the ruling (point 4): once they read `hist/`, the three tests run in the nightly's
  test gate. The path is prereg, tests, the verifier, the write guard, a dry run through W1b (`dry/histtests`),
  a landing night after runcommit and T1/T2, and Boris's click.
- **Status:** queued. Nothing starts before runcommit and T1/T2 have landed. The ruling of Fri 4 Dec 12:35 UTC
  (point 3) gives W5 the next free night after those, so the night this item takes is a question for the chat.
- **Where it came from:** histrepo's verifier note 3 (`worklog/verify_histrepo.md`) and the report's decision 4
  (`worklog/cc_2026-12-04_histrepo.md`). On master `1108e1c`, the places that look for `ROOT/historical` are:
  - `tests/test_S4.py:450-452`: skipped unless `historical/2025-26` exists;
  - `tests/test_S5.py:314`: falls back to `None` without `historical/2025-26`;
  - `tests/test_W3.py:254-257`: skipped unless `FPL_DATA_DIR` is set and `historical/2025-26` exists; it runs
    `make_prior --hist <ROOT>/historical --check`. Its module docstring (line 5) names `historical/2025-26`.
  - The nightly sets `FPL_DATA_DIR: data` for `fpl_nightly.py` (`.github/workflows/nightly.yml:124`). Its test
    step keeps that variable (`fpl_nightly.py:212-213` drops only `ODDS_API_KEY`, `GH_TOKEN` and
    `GITHUB_TOKEN`), so the `test_W3` check would run in the gate too.
- **The ruling asks for a report of:** that the three tests are offline and deterministic, and how long they add
  to the gate.
- The design and the acceptance tests are pinned here before any code.

## Rulings, Fri 4 Dec 20:15 UTC (Boris's message verbatim, received at 20:14 UTC by the clock (the session's first `date -u` after it: 20:14:38); for this item: point 4)

Rulings (Fri 4 Dec, 20:15 UTC). Record verbatim.
1. Name histrepo: accepted.
2. The six PC files stay read-only: yes. historical/ on the PC is the reference copy.
3. hist/ stays on master: yes. A 10.8 MiB clone is fine, and one checkout everywhere is the point.
4. Point test_S4, test_S5 and test_W3 at hist/: yes. Because they then run in the nightly's test gate, treat this as a runner change: prereg, dry run, a landing night after runcommit and T1/T2, Boris's click. Confirm the tests are offline and deterministic, and report how long they add to the gate.
5. S8d priority: start after Saturday's landings and land it before Fri 11 Dec 07:30 UTC. That's an offline tool change, same path as histrepo. The scheduled GW15 deadline message runs Sat 12 Dec 08:00 UTC and should get the right free-transfer count from the tool itself. Tests as ruled: a rolled week, a missed deadline, the cap of 5.
6. The block about PRs #37–#40 / decisions #41–#42 belongs to another project (pasted by mistake). Right call to apply nothing; nothing to record beyond that.

No re-tuning after viewing results.

## Rulings, Fri 4 Dec 20:45 UTC (Boris's message verbatim, received at 20:47 UTC by the clock (the session's first `date -u` after it: 20:47:15); for this item: point 1: histtests after W5, on Boris's click, not before Mon 7 Dec)

Rulings (Fri 4 Dec, 20:45 UTC). Record verbatim.
1. Order confirmed: runcommit and T1/T2 (Sat 5 Dec, advance-approved), then W5, then histtests. W5 and histtests each land on Boris's click, so not before he's back (Mon 7 Dec). Neither blocks S8d.
2. S8d stays in the offline tools, with no nightly change: the scheduled deadline message runs gw_pass itself. Scope: planner_live plans with the free-transfer count taken from the transfer log (cap 5; a missed deadline counts as a roll), not a fixed 1. It prints the count with "confirm in the app" and accepts an explicit override. gw_pass passes the count through and shows it. Tests as ruled: a rolled week, a missed deadline, the cap.

- **Effect here:** the order is runcommit and T1/T2, then W5, then histtests. histtests lands on Boris's
  click, not before Mon 7 Dec, and does not block S8d. This settles the open night under Status above.
