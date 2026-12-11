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
