"""worklog/gw_pass/gw14/plans_noban.py - the GW14 quick re-run (Boris, rulings of Fri 4 Dec 13:45 UTC, point 1,
verbatim in prereg/bundle.md): the xp_v2 no-hit planner with 3 free transfers, gated and lifted, with purchases
excluded for anyone one booking from a ban (S12's rule, as the flags: fpl_squad.one_from_ban). This week's human-layer
call, not a rule change. Information only, read-only; no tool change. The matrix is plans.py's, copied.

    python -I plans_noban.py --code DIR --data DIR --hist DIR --out DIR

reports  the top 3 plans of the filtered pool, gated and lifted, with roll's rank; A = Mbeumo -> Barnes + Calafiori ->
         Hill and A' = Mbeumo -> Gibbs-White + Calafiori -> Hill beside it; for the top filtered plan the GW14 xp_v2
         XI, captain, vice, bench order and bank after.
"""
import argparse
import os
import sys
from datetime import datetime, timezone

ap = argparse.ArgumentParser()
for _a in ("--code", "--data", "--hist", "--out"):
    ap.add_argument(_a, required=True)
A = ap.parse_args()
CODE = os.path.abspath(A.code)
sys.path.insert(0, CODE)
sys.path.insert(0, os.path.join(CODE, "tools"))
import builder as B                                               # noqa: E402
import chips as CH                                                # noqa: E402
import fpl_edge as E                                              # noqa: E402
import fpl_mv2 as MV                                              # noqa: E402
import fpl_squad as SQ                                            # noqa: E402
import gw_pass as GP                                              # noqa: E402
import planner as PL                                              # noqa: E402
import planner_live as PLV                                        # noqa: E402
import subprocess                                                 # noqa: E402
from console_utf8 import utf8_console                             # noqa: E402
from provenance import Run, sha256_of                             # noqa: E402

FTS = 3
DECAY = PLV.DECAY
SCHED = PL.SCHEDULES[PLV.SCHEDULE]
XL = B.XL


class MissingInput(Exception):
    pass


def matrix(data_dir, hist_root, weeks_n, lifts):
    """plans.py's matrix without the clean-sheet switch: lifts {pid: P(start)} lift the status and 45-minute gates."""
    now = datetime.now(timezone.utc)
    OL, SH, XV = B.OL, B.SH, B.XV
    _, deadlines, fixtures, _, _ = OL.sqlite_tables(data_dir)
    dl, target = sorted((dl, ev) for ev, dl in deadlines.items() if dl > now)[0]
    d, path = CH.newest_export(data_dir)
    snap = OL.newest_snapshot(data_dir, dl)
    book = OL.snapshot_book(snap[1])[0] if snap else None
    model = XL._model(fixtures, dl)
    prior = XL.load_prior(hist_root)
    names, _ = XL.prior_names(os.path.join(data_dir, "fpl.sqlite"), os.path.join(hist_root, "2026-27", "elements_positions.csv"),
                              os.path.join(hist_root, XL.PRIOR_SEASON))
    c = E.canonical_through(E.canonical_from_export(d), d["gameweek"])
    inp = E.reliability_inputs(c, gws_played=d["gameweek"])
    by_round, rows = XL.export_rows(d)
    tot = SH.team_totals(rows, {})
    gate0 = {int(p["id"]): p["status"] == "a" for p in d["all_players"]}
    chance0 = XV.chance_scale(d)
    weeks = []
    for u in range(target, target + weeks_n):
        fx = XL.target_fixtures(d, u)
        lam = {fid: OL.fixture_lambdas(book, model, f["kickoff"], f["home"], f["away"]) for fid, f in fx.items()}

        def fixtures_of(team, fx=fx):
            return [(fid, f) for fid, f in fx.items() if team in (f["home"], f["away"])]

        def lam_team(fid, team, fx=fx, lam=lam):
            return lam[fid][0]["lambda_home"] if team == fx[fid]["home"] else lam[fid][0]["lambda_away"]

        def lam_opp(fid, team, fx=fx, lam=lam):
            return lam[fid][0]["lambda_away"] if team == fx[fid]["home"] else lam[fid][0]["lambda_home"]
        gate, chance, players = dict(gate0), dict(chance0), dict(inp["players"])
        for pid, ps in lifts.items():
            gate[pid] = True
            chance[pid] = 1.0
            players[pid] = dict(players[pid], p_start=ps, mins_last4=max(players[pid]["mins_last4"], 90))
        xp, _ = XL.core(dict(inp, players=players), names, by_round, target, rows, {}, tot, prior, fixtures_of,
                        lam_team, lam_opp, ict=XL.ict_live(d), chance=chance, gate=gate)
        weeks.append(xp)
    return weeks


def main():
    utf8_console()
    os.makedirs(A.out, exist_ok=True)
    lines = []

    def out(s=""):
        print(s, flush=True)
        lines.append(s)

    with Run("worklog/gw_pass/gw14/plans_noban.py", A.out, sys.argv[1:], root=CODE) as run_:
        d, path, target, XP, srcs, p_start, snap = PLV.live_inputs(A.data, A.hist)
        n = len(XP)
        weeks = list(range(target, target + n))
        squad = CH.my_squad(d)
        budget, why = E.selling_budget(d)
        if budget is None:
            raise MissingInput(f"no budget: {why}")
        bank = budget - sum(r["selling"] for r in squad)
        market = [{"id": p["id"], "name": p["web_name"], "team": p["team"], "pos": p["pos"], "price": p["price"],
                   "status": p["status"]} for p in d["all_players"] if p["status"] == "a" and (p.get("mins_last4") or 0) >= 45]
        _, dl = SQ.next_target(d)
        rows, prov = SQ.ban_rows(A.data, d)
        flagged = {}
        for m in market:
            club = rows.club_of.get(m["id"])
            if club is None:
                raise MissingInput(f"{m['name']} ({m['team']}) has no club in fpl.sqlite players")
            if SQ.one_from_ban(rows, m["id"], club, dl) is not None:
                flagged[m["id"]] = (m, MV.cautions_before(rows, m["id"], dl))
        market_f = [m for m in market if m["id"] not in flagged]
        data_commit = subprocess.run(["git", "-C", A.data, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
        out(f"GW{target} RE-RUN WITHOUT PURCHASES ONE BOOKING FROM A BAN (Boris, rulings of Fri 4 Dec 13:45 UTC, point 1; this "
            f"week's human-layer call, not a rule change); information, read-only, no tool change")
        out(f"  data {data_commit}, export {os.path.basename(path)}; code {run_.commit[:7]} (modified tracked files {run_.dirty}); "
            f"script sha256 {sha256_of(os.path.abspath(__file__))[:12]}; generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
        out(f"  score: S8's rank_plans and evaluate, {FTS} free transfers, no hits, decay {DECAY}, Boris's schedule {SCHED}; "
            f"bank {bank:.1f}")
        out(f"  market (status a, 45+ minutes in the last four): {len(market)}; one booking from a ban by S12's rule "
            f"(fpl_squad.one_from_ban, deadline {dl:%Y-%m-%d %H:%M} UTC): {len(flagged)} excluded; filtered pool {len(market_f)}")
        top_x = sorted(flagged.values(), key=lambda v: -XP[0].get(v[0]["id"], 0.0))
        out("  excluded, by xp_v2 GW14: " + ", ".join(f"{m['name']} ({m['team']} {['', 'GK', 'DEF', 'MID', 'FWD'][m['pos']]}, "
                                                      f"{c} cautions, {XP[0].get(m['id'], 0.0):.2f})" for m, c in top_x))
        for nm, tm in (("Silva", "BOU"), ("Tavernier", "BOU")):
            hit = [m for m, _ in flagged.values() if GP.norm_name(m["name"]) == GP.norm_name(nm) and m["team"] == tm]
            out(f"  check: {nm} ({tm}) excluded: {bool(hit)}")
        thiago = next(r for r in squad if r["name"] == "Thiago")
        G = matrix(A.data, A.hist, n, {})
        out(f"  check: the gated matrix equals the planner's: {all(G[t] == XP[t] for t in range(n))}")
        L = matrix(A.data, A.hist, n, {thiago["id"]: 1.0})

        def ours(name):
            m = [r for r in squad if GP.norm_name(r["name"]) == GP.norm_name(name)]
            if len(m) != 1:
                raise MissingInput(f"{name} is not one player of our 15")
            return m[0]

        def buy(name, team):
            m = [r for r in market if GP.norm_name(r["name"]) == GP.norm_name(name) and r["team"] == team]
            if len(m) != 1:
                raise MissingInput(f"{name} ({team}) is not one player of the market")
            return m[0]
        named = [("A", [("Mbeumo", "Barnes", "NEW"), ("Calafiori", "Hill", "BOU")]),
                 ("A'", [("Mbeumo", "Gibbs-White", "NFO"), ("Calafiori", "Hill", "BOU")])]
        best = {}
        for key, label, M in (("G", "GATED (Thiago 0)", G), ("L", "LIFTED (Thiago if he plays, P(start) 1.0)", L)):
            scored, _ = PL.rank_plans(squad, bank, market_f, M, FTS, p_start, DECAY, SCHED, hits_allowed=False)
            best[key] = scored
            out()
            out(f"  {label}, filtered pool: {len(scored)} plans")
            out(f"    {'#':>5} {'score':>6} {'gain':>6} {'lostFT':>6}   weekly dxP GW{weeks[0]}-{weeks[-1]}            plan")
            roll_i = next(i for i, e in enumerate(scored, 1) if not e["outs"])
            for i, e in enumerate(scored, 1):
                if i <= 3 or i == roll_i:
                    out(f"    {i:>5} {e['score']:6.2f} {e['gain']:6.2f} {e['lost']:6.2f}   "
                        + " ".join(f"{g:+5.1f}" for g in e["gains"]) + f"   {PLV.plan_text(e)}")
            for lab, moves in named:
                outs = [ours(o) for o, _, _ in moves]
                ins = [buy(i, t) for _, i, t in moves]
                ev = PL.evaluate((outs, ins), squad, M, DECAY, SCHED, FTS, p_start, hits_allowed=False)
                rank = next((i for i, e in enumerate(scored, 1) if PL.plan_key(e) == PL.plan_key({"outs": outs, "ins": ins})), None)
                bank_after = bank + sum(o["selling"] for o in outs) - sum(i["price"] for i in ins)
                out(f"    {lab:>5} {ev['score']:6.2f} {ev['gain']:6.2f} {ev['lost']:6.2f}   "
                    + " ".join(f"{g:+5.1f}" for g in ev["gains"]) + f"   {PLV.plan_text(ev | {'outs': outs, 'ins': ins})}"
                    f"   (rank {rank if rank else '-'} in the filtered pool; bank after {bank_after:.1f})")
        out()
        top = best["G"][0]
        new15 = [r for r in squad if r["id"] not in {o["id"] for o in top["outs"]}] + [dict(i, selling=i["price"]) for i in top["ins"]]
        bank_after = bank + sum(o["selling"] for o in top["outs"]) - sum(i["price"] for i in top["ins"])
        out(f"  TOP FILTERED PLAN (gated): {PLV.plan_text(top)}; bank after {bank_after:.1f}"
            + (f"; NOT LEGAL: {GP.why_illegal(new15, bank_after)}" if GP.why_illegal(new15, bank_after) else ""))
        for key, M in (("gated", G), ("lifted", L)):
            xi, bench, gk = CH.xi_and_bench([dict(r) for r in new15], M[0])
            cap = max(xi, key=lambda r: (r["proj"], -r["id"]))
            vice = max((r for r in xi if r["id"] != cap["id"]), key=lambda r: (r["proj"], -r["id"]))
            xi_s = sorted(xi, key=lambda r: (r["pos"], -r["proj"]))
            form = "-".join(str(sum(1 for r in xi if r["pos"] == p)) for p in (2, 3, 4))
            out(f"    GW{target} XI {key} ({form}, XI + captain {sum(r['proj'] for r in xi) + cap['proj']:.2f}): "
                + ", ".join(f"{r['name']} {r['proj']:.2f}" for r in xi_s))
            out(f"      captain {cap['name']} {cap['proj']:.2f}, vice {vice['name']} {vice['proj']:.2f}; bench: "
                f"{gk['name']} (GK) {gk['proj']:.2f}, " + ", ".join(f"{i}. {r['name']} {r['proj']:.2f}" for i, r in enumerate(bench, 1)))
        path_out = os.path.join(A.out, "plans_noban.txt")
        with open(path_out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines).rstrip("\n") + "\n")
        run_.wrote(path_out)


main()
