"""worklog/S8d/three_moves.py - information for the 13:45 ruling of Fri 4 Dec, point 3: the cost of adding
three-move plans to the xp_v2 planner's search when FT >= 3. Counts the candidates the planner builds now (0, 1
and 2 moves) on the live data, times their evaluation, and extrapolates the three-move count and time. Nothing is
changed in the planner. Standard library only.

    python -I worklog/S8d/three_moves.py --data DIR
"""
import argparse
import itertools
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import fpl_edge as E                                              # noqa: E402
import chips as CH                                                # noqa: E402
import planner as PL                                              # noqa: E402
import planner_live as PLV                                        # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--hist", default=os.path.join(ROOT, "hist"))
    a = ap.parse_args(argv)
    d, path, target, weeks_xp, srcs, p_start, snap = PLV.live_inputs(a.data, a.hist)
    squad = CH.my_squad(d)
    budget, _ = E.selling_budget(d)
    bank = budget - sum(r["selling"] for r in squad)
    market = [{"id": p["id"], "name": p["web_name"], "team": p["team"], "pos": p["pos"], "price": p["price"],
               "status": p["status"]} for p in d["all_players"] if p["status"] == "a" and (p.get("mins_last4") or 0) >= 45]
    pool = PL.build_pool(market, {r["id"] for r in squad}, weeks_xp, PL.DECAY)
    singles = [(o, i) for o in squad for i in pool.get(o["pos"], [])]
    t0 = time.perf_counter()
    plans = PL.plan_candidates(squad, bank, pool)
    t1 = time.perf_counter()
    k = PLV.free_transfers(d)[0]
    n_eval = 0
    for p in plans:
        PL.evaluate(p, squad, weeks_xp, PL.DECAY, PL.SCHEDULES["boris"], k, p_start, hits_allowed=False)
        n_eval += 1
    t2 = time.perf_counter()
    by = {0: 0, 1: 0, 2: 0}
    for o, _ in plans:
        by[len(o)] += 1
    s = len(singles)
    pairs_raw = s * (s - 1) // 2
    triples_raw = s * (s - 1) * (s - 2) // 6
    per_eval = (t2 - t1) / n_eval
    legal_share = by[2] / pairs_raw if pairs_raw else 0.0
    print(f"THREE-MOVE COST  GW{target} from {os.path.basename(path)}; free transfers {k}")
    print(f"  pool per position: " + ", ".join(f"{p}: {len(pool.get(p, []))}" for p in (1, 2, 3, 4)))
    print(f"  single moves (out x in, same position): {s}")
    print(f"  candidates built now: {len(plans)} (roll 1, singles {by[1]}, pairs {by[2]} legal of {pairs_raw} pairings)")
    print(f"  build {t1 - t0:.2f} s; evaluation {t2 - t1:.2f} s ({per_eval * 1e6:.0f} us a plan)")
    print(f"  triples: {triples_raw} pairings of three singles; at the pairs' legal share ({legal_share:.3f}) about "
          f"{triples_raw * legal_share:,.0f} legal plans")
    print(f"  extrapolated: building ~{(t1 - t0) * triples_raw / max(pairs_raw, 1):,.0f} s, evaluating ~"
          f"{per_eval * triples_raw * legal_share:,.0f} s on this PC (information only; nothing is changed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
