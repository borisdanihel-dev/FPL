# dgcleanup point 3a: the one-off cleanup of DataGate's temp folders (Sat 12 Dec)

Rulings: `prereg/dgcleanup.md` (12:30 UTC, received 12:26 UTC; 13:20 UTC, received 13:14 UTC). At 12:30 the session
stopped before deleting, because the ruling's means, "match its exact prefix", does not single out DataGate's
folders. Boris ruled the signature criterion at 13:20; the deletion is reported at the end.

## What the code does

`test_fpl.DataGate.setUp` calls `tempfile.mkdtemp()` with **no prefix**. Its folders are named `tmp` plus 8
characters, the same as every other `tempfile.mkdtemp()` call on this PC. A prefix match would therefore hit every
Python temp folder, not only DataGate's.

## Survey, read-only (12:27 UTC, `worklog/dgcleanup/survey.py`; `C:\Users\Boris\AppData\Local\Temp`, top level)

- **Top-level entries:** 97,808.
- **Folders named `tmp` plus 8 characters:** 96,986, all older than 1 hour. The newest is from 02:52 UTC.
- **Folders holding DataGate's setUp blob:** 36,528, all older than 1 hour.
  - setUp always commits the same `projection_log.csv`, so its git blob `bd68a23b6afda4d8c6e811e0cbafdc4cab947aa0`
    is exact. It sits at `.git/objects/bd/68a2...` in each of these folders.
  - Only DataGate writes that content. In the code, the rows `...Saka,5.1` appear only inside `DataGate`, and no
    class inherits from it.
- **The other 60,458 `tmp` folders are not DataGate's.** By their contents (the first two names in each):

| Folders | Contents |
|---|---|
| 16,437 | only `.git` |
| 11,250 | `remote.git`, `runner` |
| 8,010 | `clone`, `remote.git` |
| 5,351 | `data` |
| 5,228 | empty |
| 4,909 | `remote.git`, `run` |
| 3,715 | `other`, `remote.git` |
| 1,455 | `odds` |
| 1,350 | `data`, `remote.git` |
| 1,047 | `fpl.sqlite` |
| 667 | `code` |
| 438 | `code`, `data` |

  Most look like other tests' git repositories, left behind for the same reason (read-only objects). The ruling
  leaves them untouched.

## Open for Boris

Delete the 36,528 folders that match all three:
- the `tmp`-plus-8 name;
- older than 1 hour;
- holding DataGate's blob.

The read-only attribute is cleared first. Nothing else is touched. Or delete nothing.

## The deletion (ruling of 13:20 UTC, point 1), 13:15-13:17 UTC

`worklog/dgcleanup/delete.py` ran on commit `c4f8e3a` with 0 modified tracked files (`delete.txt`, `run.txt`).

- **Conditions:** a folder was deleted only if it met all four when checked:
  - its name is `tmp` plus 8 characters;
  - it was last modified more than 1 hour earlier;
  - it holds `.git/objects/bd/68a23b6afda4d8c6e811e0cbafdc4cab947aa0`;
  - its name is in the 12:27 survey's list.
- Read-only files were made writable, then removed.

| | Count |
|---|---|
| Surveyed names | 36,528 |
| Qualifying when checked | 36,528 |
| **Removed** | **36,528** |
| Not fully removed | 0 |
| File-level failures | 0 |
| `%TEMP%` top-level entries before | 97,809 |
| `%TEMP%` top-level entries after | **61,280** |

- The count after is one lower than 97,809 minus 36,528 (61,281). Another program removed an entry of its own
  during the run. The script removes only folders that meet all four conditions.
- The count before is one higher than the survey's 97,808, for the same kind of reason.
