# datarefusal: the clear --data refusal for the other tools that default to the sibling FPL-data

Recorded Sat 12 Dec 2026 (02:1x UTC by the clock); the commit time governs. Only the ruling is recorded here;
the design is pinned in a later commit, before any code.

- **Name:** proposed by the session. Boris may rename it.
- **Kind:** offline tools, low priority, after S8d and W5 (ruling point 3).
- **Scope known now:** the twelve tools that keep the sibling `FPL-data` default after cloudready, as the
  cloudready verifier counted them (`worklog/verify_cloudready.md`, note 7); the list is fixed in the design.
  The pattern is cloudready's: a missing data folder prints one line naming `--data` and the path, and the tool
  returns non-zero before it writes anything (`prereg/cloudready.md`, design point 2).

## Rulings, Sat 12 Dec 02:20 UTC (Boris's message verbatim, received at 02:15 UTC on Sat 12 Dec by the clock (the session's first `date -u` after it: 02:15:04), 5 minutes before its label; for this item: point 3, the item)

Rulings (Sat 12 Dec, 02:20 UTC). Record verbatim.
1. Yes: fix both lines in CLAUDE.md's "Running in the cloud" section. The 7 data tests need --restore, and two of them skip on a fresh /tmp/data; say that. The fetch is `git fetch origin data:refs/remotes/origin/data` before the worktree add. Narrow re-check, then merge on the same offline path (docs only).
2. Yes: Boris will paste tools/cloud_setup.sh into the fpl environment and run a read-only cloud check after the GW15 deadline. Nothing for you until he pastes its report.
3. Yes, as a later item (offline tools, low priority, after S8d and W5): the clear --data refusal for the twelve other tools that default to the sibling FPL-data.
4. Leave fpl_nightly.py:139 for the next runner landing (histtests or W5, whichever lands first), as a one-line message change listed in that item's prereg.
No runner pushes before the GW15 deadline (Sat 12 Dec 13:30 UTC). Tonight's landings are unchanged: runcommit, then T1/T2, at 19:30–21:00 UTC under the advance approval.
