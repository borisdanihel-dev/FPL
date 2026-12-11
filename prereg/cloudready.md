# cloudready: the protocol runs in a Claude Code cloud session, without the PC

Committed before any work on this item. Written Fri 11 Dec 2026, 23:57 UTC by the clock; the commit time governs.

- **Name:** Boris's (point 9).
- **Kind:** tools, docs and a setup script only. It is allowed in the freeze. No runner file changes. If one turns
  out to be needed, the item stops and asks.
- **Order:** after the S8d re-check. Before the Sat 12 Dec 19:30 UTC landings if it fits, else after them. The
  fix list is Boris's cloud smoke-test report (point 9e), pasted verbatim below when it arrives. The design is
  pinned in a later commit, before any change.
- **Known before the report:**
  - The verifier's agent definition is already in the repository (`.claude/agents/backtest-verifier.md`,
    tracked). No user-level agent exists on the PC.
  - The nightly pins Python "3.14" (`actions/setup-python`, `.github/workflows/nightly.yml`).

## Rulings, Sat 12 Dec 00:00 UTC, continued (Boris's message verbatim, received at 23:56 UTC on Fri 11 Dec by the clock (the session's first `date -u` after it: 23:56:54), 4 minutes before its label; for this item: point 9, the item)

Rulings (Sat 12 Dec, 00:00 UTC, continued). Record verbatim.
8. Python aliases: already checked by you (3.14.7, four tests pass). Nothing more.
9. Item cloudready (tools, docs, setup script only; allowed in the freeze; prereg first). Goal: a Claude Code cloud session on borisdanihel-dev/FPL (Ubuntu 24.04, Python 3.x with uv preinstalled, Limited network) can do everything the PC session does, without the PC. Do it after the S8d re-check and before tonight's 19:30 UTC landings; if it doesn't fit, after the landings.
   a. A cloud setup script (Bash, under 5 minutes) that installs the Python minor version the nightly pins (e.g. with uv) and nothing else. Give it to Boris as text to paste into the environment's Setup script box.
   b. Everything the protocol needs that lives only on the PC goes into the repo or gets a cloud equivalent: the verifier's agent definition (.claude/agents/ if it's user-level now), the write guard's read-only data reference (a detached worktree of the data branch instead of C:\GIT\FPL-data), and any Windows-only paths in tools or tests.
   c. A short "Running in the cloud" section in CLAUDE.md: start from master, read the state file, push only what the protocol already allows, and never run a cloud session and the PC session on the repo at the same time.
   d. The full suite must pass on Linux. Report anything that's skipped there and why.
   e. Boris is running a read-only smoke test in a cloud session tonight and will paste its report. Use it as the list of what to fix; don't re-discover it.
