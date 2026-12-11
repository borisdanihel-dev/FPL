"""S8d - the xp_v2 planner takes its free-transfer count from the transfer log (prereg/S8d.md; Boris's rulings of
Fri 4 Dec 13:45 UTC point 3, 20:45 UTC point 2, and Fri 11 Dec 10:20 UTC point 2): the own planner's estimator
(cap 5; a missed deadline counts as a roll), printed with "confirm in the app", an explicit override; gw_pass
passes the count through and shows it.

Hermetic: toy exports in memory, every heavy input patched; no file, clock, network or git."""
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from datetime import datetime, timezone                           # noqa: E402

import fpl_edge as E                                              # noqa: E402
import gw_pass as GP                                              # noqa: E402
import planner_live as PLV                                        # noqa: E402

ME, OTHER = 3073318, 99


def export(gameweek, made, chips=()):
    """A toy export: `made` = {event: transfers by me}; another entry's transfers must not count."""
    tr = [{"entry_name": "Mine", "event": ev} for ev, n in made.items() for _ in range(n)]
    tr += [{"entry_name": "Theirs", "event": ev} for ev in range(2, gameweek + 1)]
    return {"gameweek": gameweek, "my_entry": ME,
            "squads": [{"entry_id": ME, "entry_name": "Mine"}, {"entry_id": OTHER, "entry_name": "Theirs"}],
            "transfers": tr, "chips_used": [{"entry_name": "Mine", "event": ev, "name": nm} for ev, nm in chips],
            "all_players": [], "standings": []}


def boris_like():
    """This season's shape through GW13: one transfer a week GW2-9, GW10 rolled, 2 used in GW11, GW12 rolled,
    GW13 missed (team carried, no transfers): 3 for GW14."""
    made = {g: 1 for g in range(2, 10)}
    made[11] = 2
    return export(13, made)


NOW = datetime(2026, 12, 11, 22, 0, tzinfo=timezone.utc)


class TheCount(unittest.TestCase):
    """The count is the own planner's estimator, as planner_live.free_transfers returns it."""

    def test_a_rolled_week_adds_one(self):
        d = export(3, {2: 1})                    # 1 FT in GW2, used; none in GW3 (rolled)
        self.assertEqual(PLV.free_transfers(d), (2, "from the transfer log"))
        self.assertEqual(E.estimate_free_transfers(d), 2)

    def test_a_missed_deadline_counts_as_a_roll(self):
        self.assertEqual(PLV.free_transfers(boris_like())[0], 3)
        made = {g: 1 for g in range(2, 10)}
        made[11], made[13] = 2, 1                # the same weeks with GW13 played (1 transfer): 2, not 3
        self.assertEqual(PLV.free_transfers(export(13, made))[0], 2)

    def test_the_cap_is_five(self):
        d = export(8, {2: 1})                    # GW3-8 with no transfers: six rolls
        self.assertEqual(PLV.free_transfers(d)[0], 5)
        self.assertEqual(PLV.free_transfers(export(20, {}))[0], 5)

    def test_the_override(self):
        d = export(8, {2: 1})
        self.assertEqual(PLV.free_transfers(d, 3), (3, "override"))
        self.assertEqual(PLV.free_transfers(d, 1), (1, "override"))
        for bad in (0, 6, -1):
            with self.assertRaises(PLV.MissingInput):
                PLV.free_transfers(d, bad)


def squad_rows():
    rows = []
    for i, pos in enumerate([1, 1] + [2] * 5 + [3] * 5 + [4] * 3, start=1):
        rows.append({"id": i, "name": f"P{i}", "team": "AAA", "pos": pos, "price": 5.0, "selling": 5.0, "status": "a"})
    return rows


class PlannerLive(unittest.TestCase):
    """planner_live plans with the count: rank_plans and baseline_plan receive it; the line says it."""

    def run_plan(self, d, override=None):
        seen = {}

        def rank(squad, bank, market, xp_weeks, k, *a, **kw):
            seen["rank"] = k
            ev = {"score": 1.0, "gain": 1.0, "lost": 0.0, "gains": [0.0] * len(xp_weeks), "outs": (), "ins": (), "used": 0}
            return [ev], {}

        def base(squad, bank, pool, xp_now, k):
            seen["base"] = k
            return (), ()
        lines = []
        with mock.patch.object(PLV, "live_inputs", return_value=(d, "fpl_export_gw14_x.json.gz", 15, [{}] * 6, [], {}, None)), \
                mock.patch.object(PLV.CH, "my_squad", return_value=squad_rows()), \
                mock.patch.object(PLV.E, "selling_budget", return_value=(100.0, None)), \
                mock.patch.object(PLV.PL, "rank_plans", side_effect=rank), \
                mock.patch.object(PLV.PL, "baseline_plan", side_effect=base), \
                mock.patch.object(PLV, "bb_rescore", return_value=[]), \
                mock.patch.object(PLV.CF, "move_flag", return_value=""):
            res = PLV.plan("data", "hist", lines.append, free_transfers=override)
        return seen, lines, res

    def test_the_planner_uses_the_estimate(self):
        d = boris_like()
        k = PLV.free_transfers(d)[0]
        self.assertEqual(k, 3)
        seen, lines, res = self.run_plan(d)
        self.assertEqual((seen["rank"], seen["base"]), (3, 3))
        self.assertEqual((res["k"], res["k_how"]), (3, "from the transfer log"))
        line = [s for s in lines if s.startswith("  free transfers:")]
        self.assertEqual(len(line), 1)
        self.assertIn("3 (from the transfer log", line[0])
        self.assertIn("confirm in the app", line[0])
        self.assertNotIn("1 free transfer,", lines[0])
        self.assertIn("3 free transfers", lines[0])

    def test_the_override_reaches_the_planner(self):
        seen, lines, res = self.run_plan(boris_like(), override=1)
        self.assertEqual((seen["rank"], seen["base"]), (1, 1))
        self.assertEqual(res["k_how"], "override")
        self.assertTrue(any(s.startswith("  free transfers: 1 (override") for s in lines))

    def test_no_fixed_count_is_left(self):
        self.assertFalse(hasattr(PLV, "FREE_TRANSFERS"))

    def test_the_cli_takes_an_override(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(PLV, "Run"), mock.patch.object(PLV, "utf8_console"), \
                mock.patch.object(PLV, "plan", side_effect=PLV.MissingInput("stop")) as p:
            self.assertEqual(PLV.main(["--data", tmp, "--out", tmp, "--free-transfers", "4"]), 2)
        self.assertEqual(p.call_args.kwargs.get("free_transfers"), 4)


class GwPass(unittest.TestCase):
    """gw_pass passes the count through to planner_live and shows it."""

    def run_bundle(self, d, override):
        calls, lines = {}, []

        def plan(data_dir, hist_root, out, free_transfers=None):
            calls["free_transfers"] = free_transfers
            raise PLV.MissingInput("stop here")

        def only_planner(out, title, fn):
            if title == GP.SECTIONS[2]:
                try:
                    fn()
                except Exception:
                    pass
        with mock.patch.object(GP.CH, "newest_export", return_value=(d, "fpl_export_gw14_x.json.gz")), \
                mock.patch.object(GP.E, "read_log", return_value=[]), \
                mock.patch.object(GP, "sqlite_deadline", return_value=None), \
                mock.patch.object(GP, "section", side_effect=only_planner), \
                mock.patch.object(GP.PLV, "plan", side_effect=plan), \
                mock.patch.object(GP.PL, "live", side_effect=GP.MissingInput("stop")):
            GP.bundle("data", lines.append, now=NOW, hist_root="hist", free_transfers=override)
        return calls, lines

    def test_the_count_is_shown_and_passed(self):
        d = boris_like()
        calls, lines = self.run_bundle(d, None)
        self.assertIsNone(calls["free_transfers"])
        shown = [s for s in lines if s.startswith("  free transfers for GW14:")]
        self.assertEqual(len(shown), 1)
        self.assertIn(f": {PLV.free_transfers(d)[0]} (from the transfer log)", shown[0])
        self.assertIn("confirm in the app", shown[0])

    def test_the_override_is_passed_through(self):
        calls, lines = self.run_bundle(boris_like(), 2)
        self.assertEqual(calls["free_transfers"], 2)
        self.assertTrue(any(s.startswith("  free transfers for GW14: 2 (override)") for s in lines))

    def test_the_cli_parses_the_override(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(GP, "Run"), mock.patch.object(GP, "utf8_console"), \
                mock.patch.object(GP, "bundle", side_effect=GP.MissingInput("stop")) as b:
            self.assertEqual(GP.main(["--data", tmp, "--out", tmp, "--free-transfers", "3"]), 2)
        self.assertEqual(b.call_args.kwargs.get("free_transfers"), 3)


class NamedPlans(unittest.TestCase):
    """W1 (Boris's ruling of Sat 12 Dec 00:00 UTC, point 1; prereg addendum 2): gw_pass's named plans follow
    --free-transfers. The planner section runs on the toy with its heavy inputs patched; its errors are not swallowed."""

    def run_named(self, override, confirmed=None):
        lines, inp = [], {"k": 2, "squad": [], "market": [], "xp_weeks": [[]], "bank": 0.0, "weeks": [14]}

        def only_planner(out, title, fn):
            if title == GP.SECTIONS[2]:
                fn()
        with mock.patch.object(GP.CH, "newest_export", return_value=(boris_like(), "fpl_export_gw13_x.json.gz")), \
                mock.patch.object(GP.E, "read_log", return_value=[]), \
                mock.patch.object(GP, "sqlite_deadline", return_value=None), \
                mock.patch.object(GP, "section", side_effect=only_planner), \
                mock.patch.object(GP.PLV, "plan", return_value=None), \
                mock.patch.object(GP.PL, "live", return_value={}), \
                mock.patch.object(GP, "planner_inputs", return_value=inp), \
                mock.patch.object(GP, "baseline_note", return_value=("roll", "none", "none", "DEFAULT = the baseline")), \
                mock.patch.object(GP, "CONFIRMED_FT", confirmed if confirmed is not None else {8: 1}), \
                mock.patch.object(GP, "named_plans", return_value=[]) as named:
            GP.bundle("data", lines.append, now=NOW, hist_root="hist", free_transfers=override)
        self.assertEqual(named.call_count, 1)
        header = [s for s in lines if s.startswith("  NAMED PLANS")]
        self.assertEqual(len(header), 1)
        return named.call_args.args[2], header[0]

    def test_an_override_reaches_the_named_plans(self):
        k, header = self.run_named(4)
        self.assertEqual(k, 4)
        self.assertIn(": free transfers 4 (override), planner estimate 2  [DIFFERS];", header)

    def test_without_an_override_the_estimate(self):
        k, header = self.run_named(None)
        self.assertEqual(k, 2)
        self.assertIn(": free transfers 2 (the planner's estimate), planner estimate 2;", header)
        self.assertNotIn("[DIFFERS]", header)

    def test_an_override_wins_over_a_confirmed_count(self):
        k, header = self.run_named(3, confirmed={14: 1})
        self.assertEqual(k, 3)
        self.assertIn(": free transfers 3 (override), planner estimate 2  [DIFFERS];", header)
        k, header = self.run_named(None, confirmed={14: 1})
        self.assertEqual(k, 1)
        self.assertIn(": free transfers 1 confirmed by Boris, planner estimate 2  [DIFFERS];", header)


if __name__ == "__main__":
    unittest.main()
