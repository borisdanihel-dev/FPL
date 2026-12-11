# Lessons: records for lines that have no other commit or prereg (Fri 11 Dec)

## `python` on PATH resolved to the Microsoft Store alias (Fri 11 Dec, 22:30-22:56 UTC)

- **The symptom:** `python` in a fresh shell printed "Python was not found; run without arguments to install
  from the Microsoft Store". `which -a python` lists `.../Microsoft/WindowsApps/python` before
  `.../AppData/Local/Python/bin/python` (3.14.7).
- **The cost:** one full-suite run on master `ed435d6` with the alias first gave 900 tests with 4 failures. They
  were `test_fpl.BatchRecordCheck` (2), `test_fpl.NightlyRunner.test_bat_and_nightly_write_the_same_forecasts_and_report`
  and `tests.test_S3.Hermetic.test_the_git_using_tests_pass_with_an_empty_home`. Each starts `python` by name,
  through the retired `fpl_run.bat` or a nested suite.
- **The check:** the same code with `/c/Users/Boris/AppData/Local/Python/bin` first on PATH gave 900 OK
  (11 skipped).
- **From now on:** put the real Python first on PATH before any suite run, and call it by full path in one-off
  commands. The App execution alias is a Windows setting, and only Boris changes it.

## The check after the alias (Boris's ruling of Sat 12 Dec 00:00 UTC, point 5), Fri 11 Dec 23:46-23:49 UTC

- **Resolution, with PATH unchanged:** `python` resolves to `C:\Users\Boris\AppData\Local\Python\bin\python.exe`.
  `python --version` prints Python 3.14.7. `py -0p` lists one interpreter:
  `-V:3.14[-64] *   C:\Users\Boris\AppData\Local\Python\pythoncore-3.14-64\python.exe`.
- **The alias:** `%LOCALAPPDATA%\Microsoft\WindowsApps` holds no `python.exe`, only `pythonw.exe` and the
  PythonManager entry. Whether that is the setting Boris changed, the session cannot tell. It reports what it found.
- **The four tests:** run on master `1a3ee6f` with PATH unchanged: 4 OK in 86 s, only ResourceWarnings, as before.
  - `test_fpl.BatchRecordCheck` (2)
  - `test_fpl.NightlyRunner.test_bat_and_nightly_write_the_same_forecasts_and_report`
  - `tests.test_S3.Hermetic.test_the_git_using_tests_pass_with_an_empty_home`
- The session changed no PATH or setting.
