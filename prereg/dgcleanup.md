# dgcleanup: test_fpl.DataGate cleans up its temporary git repository, read-only files included

Recorded Sat 12 Dec 2026, 12:26 UTC by the clock; the commit time governs. Only the ruling is recorded here; the
design is pinned in a later commit, before any code.

- **Name:** given by the session, as point 3b asks. Boris may rename it.
- **Kind:** a `tests/`-side change (`test_fpl.py`): it goes through the nightly gate on a landing night, after
  histtests and W5, on Boris's click (point 3b).
- **Point 3a**, the one-off cleanup, is reported in `worklog/dgcleanup/cleanup.md`.
- **Known now:** `DataGate.setUp` calls `tempfile.mkdtemp()` with no prefix and registers
  `shutil.rmtree(self.tmp, ignore_errors=True)`, which cannot delete git's read-only object files on Windows.

## Rulings, Sat 12 Dec 12:30 UTC (Boris's message verbatim, received at 12:26 UTC on Sat 12 Dec by the clock (the session's first `date -u` after it: 12:26:27), 4 minutes before its label; for this item: point 3; points 1-2 are recorded in prereg/cloudready.md)

Rulings (Sat 12 Dec, 12:30 UTC). Record verbatim.
1. Keep "after that fetch" and both added clauses ("that fetch also works on a single-branch clone", "15 skips on Linux, not 13"): accepted as part of point 1.
2. The keyword checks: leave them. If the "Running in the cloud" section changes again, compare it line by line then. No new item.
3. DataGate temp folders:
   a. One-off cleanup now, approved by Boris: delete only the temp folders that test_fpl.DataGate.setUp created (match its exact prefix; older than 1 hour so a running suite isn't hit). Clear the read-only attribute first where needed. Touch nothing else in %TEMP%. Report how many folders were removed and the %TEMP% entry count before and after.
   b. Later item (name it): DataGate cleans up after itself (tearDown or addCleanup that handles git's read-only files). It's a tests/ change, so it goes through the nightly gate on a landing night, after histtests and W5, on Boris's click.
No runner pushes before the GW15 deadline (13:30 UTC). Tonight is unchanged: runcommit, then T1/T2, 19:30–21:00 UTC under the advance approval.
