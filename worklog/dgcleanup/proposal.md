# dgcleanup: points 2a-2c of the 13:20 UTC ruling (Sat 12 Dec). Findings and proposals only

**Nothing has been deleted under point 2 and no test has changed.** The ruling is in `prereg/dgcleanup.md`.

## Method

- **`sites.py`** reads the code statically (commit `a27c5b7`, `sites/`).
  - It finds 140 functions in `test_fpl.py` and `tests/` that call `tempfile.mkdtemp` (188 calls).
  - 103 of them clean up with `rmtree(..., ignore_errors=True)`, which silently leaves read-only files on Windows.
  - 4 have no cleanup at all.
- **`attribute.py`** runs the suite on `a27c5b7` in a fresh clone (`attribute/`). Each test class gets its own temp
  folder, so whatever a class leaves behind is known from running the code, not guessed from old folders.
  - 900 ran: 0 failures, 0 errors, 11 skipped.
  - 25 classes left 204 folders in one run, which matches the verifier's "about 200 per suite run".
- **`signatures.py`** compares those leftovers with the 60,458 remaining `%TEMP%` folders (commit `f6d1066`,
  `signatures/`). It is read-only.

## 2a. Which tests make each remaining kind (`%TEMP%` counts after the first cleanup)

| Kind (top-level names) | In `%TEMP%` | Made by (where `mkdtemp` is called) | Why it survives |
|---|---|---|---|
| `.git` | 16,437 | `test_fpl.DataGate` (`test_fpl.py:5040`), `NightlyRunner._data_repo` (`:4185`), `test_S3.ChecksMain` (`tests/test_S3.py:566`), `test_W1.OddsAppendOnly` (`tests/test_W1.py:423`), `test_W1b.Hook` (`tests/test_W1b.py:420`), `test_W3.BundleGrading` (`tests/test_W3.py:729`) | git's read-only objects; `rmtree(ignore_errors=True)` |
| `remote.git,runner,seed` | 11,250 | `test_fpl.Publish` (`test_fpl.py:5595`); `test_W1b.PushRunPublishes` inherits its setUp | the same |
| `other,remote.git,runner,seed` | 3,715 | `test_fpl.Publish` (the tests that clone `other`) | the same |
| `clone,remote.git` | 8,010 | `test_fpl.PrePush` (`test_fpl.py:5809`) | the same |
| `data` | 5,351 | `test_W1b.DueGate` (`tests/test_W1b.py:309`) | the same |
| `remote.git,run,seed` | 4,909 | `test_S3.PublishOnAFail` (`tests/test_S3.py:640`) | the same |
| `data,remote.git,seed` | 1,350 | `test_W1.OddsNeverCostsTheNight` (`tests/test_W1.py:564`) | the same |
| `code`; `code,data` | 667; 438 | `test_FJ.MainEndToEnd` (`tests/test_FJ.py:264`; the names come from line 207) | the same |
| `bare` | 411 | `test_S8c_p5.SigningOffInEveryTestRepo.setUp` (`tests/test_S8c_p5.py:39`) | the same |
| `fpl.sqlite` | 1,047 | `test_S14.LiveAndBundle`, `test_S3.RetryPolicy`, `test_S6d.Bundle`, `test_S6d.Live`, `test_S8c.CapFlag`, `.IfHePlays`, `.Toy`, `.XpV2Csv`, `test_W3.Sections` | **not read-only:** the file is writable, so a SQLite connection still holds it open when `rmtree` runs (a Windows lock) |
| (empty); `odds` | 5,228; 1,455 | `test_W1.OddsCollector`: two tests make a folder with no cleanup at all (`tests/test_W1.py:314`, `:358`) | no cleanup |
| 14 other kinds | 190 | no class in the current code (`seed` 84, `2025-26,2026-27` 31, `exports,odds` 30, `clone` 28, `AppData` 5, `exports` 4, 8 single folders) | unknown: older test versions or another program |

- **Reruns:** `test_S3.Hermetic` and `test_S8c_p5` rerun the git-using tests in subprocesses, so their leftovers
  are the kinds above.
- **Linux is not affected.** There, deleting a file needs write permission on its folder, not on the file, so
  `rmtree` removes git's read-only objects. The nightly runs on Linux; the problem is this PC's.

## 2b. The fix (proposal; a `tests/` change, landing as the ruling says)

1. **One helper in `test_fpl.py`**, which the `tests/` files import as several already import `test_fpl`. It:
   - makes the folder with `tempfile.mkdtemp`;
   - registers a cleanup that first runs `gc.collect()`, to close SQLite connections nothing refers to any more;
   - then runs `shutil.rmtree` with an `onexc` handler that clears the read-only bit and retries.
2. **Use it** in the 25 classes and functions in the table, and add it to the two `OddsCollector` tests that have
   no cleanup. Where a test's own SQLite connection is still open, close it in the test.
3. **Guard:** `tests/test_dgcleanup.py`, a static check like `sites.py`: every `tempfile.mkdtemp` in `test_fpl.py`
   and `tests/` is made through the helper (or is a `TemporaryDirectory`).
4. **Measured by hand, before and after:** `attribute.py`. Today it shows 25 classes and 204 folders; after the
   fix it must show 0.
5. **Open:** when a folder still survives, should the cleanup fail the test (a leak becomes visible) or only warn?

## 2c. A second one-off cleanup (proposal; nothing deleted)

**What would be deleted.** A folder qualifies only if it meets all of the following:
- its name is `tmp` plus 8 characters;
- it was last modified more than 1 hour ago;
- its kind is one the current code leaves;
- it holds one of that kind's signatures, as `signatures.py` takes them from the code's own leftovers:
  - a git blob of at least 100 bytes;
  - a git tree naming a file of the repository's vocabulary (`fpl`, `projection_log`, `watch`);
  - or the same file at the same path with the same SHA-256.

**47,446 folders qualify**, the same in the trial run and the committed run:

| Kind | Identified | Class whose signature matched |
|---|---|---|
| `.git` | 11,076 | `test_S3.ChecksMain` 3,954; `test_W1.OddsAppendOnly` 3,204; `test_fpl.NightlyRunner` 2,911; `test_W1b.Hook` 1,007 |
| `remote.git,runner,seed` | 11,086 | `test_fpl.Publish` 11,062; `test_W1b.PushRunPublishes` 24 |
| `clone,remote.git` | 7,919 | `test_fpl.PrePush` |
| `data` | 5,351 | `test_W1b.DueGate` |
| `remote.git,run,seed` | 4,885 | `test_S3.PublishOnAFail` |
| `other,remote.git,runner,seed` | 3,627 | `test_fpl.Publish` |
| `data,remote.git,seed` | 1,350 | `test_W1.OddsNeverCostsTheNight` |
| `fpl.sqlite` | 1,047 | `test_S14.LiveAndBundle` 1,012; `test_S3.RetryPolicy` 35 |
| `code`; `code,data` | 667; 438 | `test_FJ.MainEndToEnd` |

Where several classes write identical bytes, the class named is the first in order. The identification does not
depend on which class is named.

Examples of signatures:
- PrePush's tree `aabb8c56…` names `fpl_edge.py` and `projection_log.csv`, with their exact blobs.
- Publish's `fpl.sqlite` blob is `11fe1d47…`.

**13,012 folders stay, because none can be positively identified:**

| Folders | Why |
|---|---|
| 5,228 | empty: nothing to identify |
| 1,455 | `odds`: only an empty `odds` folder |
| 5,361 | `.git` holding content the current code does not write (older fixture versions; `BundleGrading`'s content changes per run) |
| 411 | `bare`: `test_S8c_p5`'s objects are all under 100 bytes and name no repository file |
| 367 | of the Publish, PrePush and PublishOnAFail kinds, without a current signature |
| 190 | of kinds no current test makes |

Once the fix has landed, no new folders of these kinds appear. A later ruling could then remove the older empty
and `odds` folders by date.

## Decisions for Boris

1. **Point 2c:** delete the 47,446 identified folders under exactly these conditions, clearing read-only first?
2. **The fix (point 2b):** when a folder survives cleanup, should the test fail, or only warn?
3. **The 13,012** that cannot be identified: leave them?
