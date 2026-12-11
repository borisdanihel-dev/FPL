# W6: can the last-four window skip gameweeks missed through suspension? (information, Fri 11 Dec)

Boris's ruling of Fri 11 Dec 10:20 UTC, point 4 (verbatim in `prereg/W6.md`). Information only: W6's design and
code are unchanged. Read on data `ff3b212` (nightly 2026-12-11), read only.

**Answer: yes, the data allows it, point in time.**

- **The signal.** Every nightly export (`exports/fpl_export_*.json.gz` on `data`, 82 of them since 11 Sep) holds each
  player's FPL `status` and `news` as of that night. Status `s` means suspended, and `news` gives the end date
  ("Suspended until 5 Dec").
  - Rule that would follow: a gameweek counts as missed through suspension when the last export generated before
    its deadline has the player at status `s`.
  - That export is available before every deadline. Since GW4 it was generated 3.1 to 19.6 hours before.
- **Thiago, as an example:**
  - GW10: a red card at 22 minutes (`player_gw`: red 1, 22 min).
  - From the export of 9 Nov: status `s`, "Suspended until 5 Dec", chance 0.
  - GW11, 12 and 13: 0 minutes.
  - Export of 3 Dec: status `a` again. GW14: 90 minutes.
  - The rule would mark GW11-13 as suspension weeks, so his window at GW15 would be GW8, 9, 10 and 14 instead of
    GW11-14.
- **How reliable it is, GW4-14:**
  - 47 player-weeks were at status `s` in the last pre-deadline export.
  - All 47 played 0 minutes. None played anyway.
- **Gaps:**
  - A ban that starts between that export and the deadline is missed. That needs a match in the 3-20 hours before
    a deadline, which is rare; such a week would count as an ordinary blank, as now.
  - Card counts in `player_gw` (yellow, red) cannot replace the status. A straight red can carry one match or
    three, so the length of the ban is not in the cards.
- **What it would take** (a runner change, so W6's path: prereg, dry run, landing night): the window builder needs
  each gameweek's pre-deadline status. That means either reading the dated exports on `data`, or the nightly
  storing the status per gameweek. Neither exists in the runner today.
