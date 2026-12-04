"""worklog/gw_pass/gw14/plans.py - the GW14 pass, points 1a-1c (Boris, rulings of Fri 4 Dec 12:35 UTC, verbatim in
prereg/bundle.md): the xp_v2 no-hit planner with 3 free transfers, gated and lifted (Thiago); the named plans A-D with
their six-week decayed scores, GW14 xp_v2 XI, captain and bench order; the clean-sheet flattening for Hill and the
planner's defenders. Information only, read-only; no tool change. Standard library only. Built from
worklog/gw_pass/gw12/bb_moves.py (matrix, realised_cs).

    python -I plans.py --code DIR --data DIR --hist DIR --out DIR

matrix   the planner's xp_v2 horizon matrix GW14-19 (builder.live_matrix, as planner_live runs it):
           gated    as the bundle (Thiago has no value: under 45 minutes in the last four, after his ban)
           lifted   Thiago's status and 45-minute gates lifted in every week, P(start) 1.0, chance 1.0 ("if he plays")
         Mbeumo's P(start) is the model's (Boris, point 1f: real, not lifted).
score    S8's rank_plans and evaluate as planner_live runs them, with 3 free transfers, no hits, decay 0.85, Boris's
         schedule, bank as the export.
cs       P(cs) alone flattened GW14-19, every team: (A) the team's realised 2026/27 clean-sheet rate before the
         deadline; (B) the mean of the model's own P(cs) over the team's GW14-19 fixtures.
"""
import argparse
import os
import sqlite3
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone

ap = argparse.ArgumentParser()
for _a in ("--code", "--data", "--hist", "--out"):
    ap.add_argument(_a, required=True)
A = ap.parse_args()
CODE = os.path.abspath(A.code)
sys.path.insert(0, CODE)
sys.path.insert(0, os.path.join(CODE, "tools"))
import builder as B                                               # noqa: E402
import capflag as CF                                              # noqa: E402
import chips as CH                                                # noqa: E402
import fpl_edge as E                                              # noqa: E402
import gw_pass as GP                                              # noqa: E402
import planner as PL                                              # noqa: E402
import planner_live as PLV                                        # noqa: E402
from console_utf8 import utf8_console                             # noqa: E402
from provenance import Run, sha256_of                             # noqa: E402

FTS = 3                                   # Boris: 3 free transfers for GW14 (GW13 missed, 0 transfers)
DECAY = PLV.DECAY
SCHED = PL.SCHEDULES[PLV.SCHEDULE]
TOPN = 10
OL_MOD = sys.modules[B.OL.__name__]
XL = B.XL
EXP_CS = OL_MOD.p_clean_sheet
POS = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}


class MissingInput(Exception):
    pass


class TLam(float):
    def __new__(cls, v, team):
        o = float.__new__(cls, v)
        o.team = team
        return o


def matrix(data_dir, hist_root, weeks_n, lifts, cs=None):
    """gw12/bb_moves.matrix with lifts {pid: P(start)}: the status gate and the 45-minute gate lifted in every week,
    chance 1.0, P(start) as given. cs None, ("flat", {team: P(cs)}) or ("zero", None). (weeks, pcs, d)."""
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
    weeks, pcs = [], []

    def patched(lam):
        if isinstance(lam, TLam) and cs is not None:
            return 0.0 if cs[0] == "zero" else cs[1][lam.team]
        return EXP_CS(lam)
    OL_MOD.p_clean_sheet = patched
    try:
        for u in range(target, target + weeks_n):
            fx = XL.target_fixtures(d, u)
            lam = {fid: OL.fixture_lambdas(book, model, f["kickoff"], f["home"], f["away"]) for fid, f in fx.items()}
            wk = {}
            for fid, f in fx.items():
                wk.setdefault(f["home"], []).append(EXP_CS(lam[fid][0]["lambda_away"]))
                wk.setdefault(f["away"], []).append(EXP_CS(lam[fid][0]["lambda_home"]))
            pcs.append(wk)

            def fixtures_of(team, fx=fx):
                return [(fid, f) for fid, f in fx.items() if team in (f["home"], f["away"])]

            def lam_team(fid, team, fx=fx, lam=lam):
                return lam[fid][0]["lambda_home"] if team == fx[fid]["home"] else lam[fid][0]["lambda_away"]

            def lam_opp(fid, team, fx=fx, lam=lam):
                return TLam(lam[fid][0]["lambda_away"] if team == fx[fid]["home"] else lam[fid][0]["lambda_home"], team)
            gate, chance, players = dict(gate0), dict(chance0), dict(inp["players"])
            for pid, ps in lifts.items():
                if pid not in players:
                    raise MissingInput(f"player {pid} has no reliability inputs")
                gate[pid] = True
                chance[pid] = 1.0
                players[pid] = dict(players[pid], p_start=ps, mins_last4=max(players[pid]["mins_last4"], 90))
            xp, _ = XL.core(dict(inp, players=players), names, by_round, target, rows, {}, tot, prior, fixtures_of,
                            lam_team, lam_opp, ict=XL.ict_live(d), chance=chance, gate=gate)
            weeks.append(xp)
    finally:
        OL_MOD.p_clean_sheet = EXP_CS
    return weeks, pcs, d


def realised_cs(data_dir, before):
    con = sqlite3.connect(os.path.join(data_dir, "fpl.sqlite"))
    short = dict(con.execute("select id, short_name from teams"))
    out = {}
    for h, a, hs, as_, ko in con.execute("select team_h, team_a, team_h_score, team_a_score, kickoff_time from fixtures "
                                         "where finished = 1"):
        if datetime.fromisoformat(ko.replace("Z", "+00:00")) >= before:
            continue
        for team, ga in ((short[h], as_), (short[a], hs)):
            r = out.setdefault(team, {"cs": 0, "n": 0})
            r["cs"] += ga == 0
            r["n"] += 1
    con.close()
    return out


def main():
    utf8_console()
    os.makedirs(A.out, exist_ok=True)
    lines = []

    def out(s=""):
        print(s, flush=True)
        lines.append(s)

    with Run("worklog/gw_pass/gw14/plans.py", A.out, sys.argv[1:], root=CODE) as run_:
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
        by_id = {p["id"]: p for p in d["all_players"]}

        def ours(name):
            m = [r for r in squad if GP.norm_name(r["name"]) == GP.norm_name(name)]
            if len(m) != 1:
                raise MissingInput(f"{name} is not one player of our 15")
            return m[0]

        def buy(name, team):
            m = [r for r in market if GP.norm_name(r["name"]) == GP.norm_name(name) and r["team"] == team]
            if len(m) != 1:
                raise MissingInput(f"{name} ({team}) is not one player of the market (status a, 45+ minutes)")
            return m[0]
        data_commit = subprocess.run(["git", "-C", A.data, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        out(f"GW{target} PLANS (Boris, rulings of Fri 4 Dec 12:35 UTC, points 1a-1c); information, read-only, no tool change")
        out(f"  data {data_commit[:7] or 'a copy (no git)'}, export {os.path.basename(path)} (generated {d.get('generated', '?')}); "
            f"code {run_.commit[:7]} (modified tracked files {run_.dirty}); script sha256 {sha256_of(os.path.abspath(__file__))[:12]}; "
            f"generated {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC")
        out(f"  matrix: xp_v2 horizon GW{weeks[0]}-{weeks[-1]} (builder.live_matrix; odds {snap or 'none'} where they price "
            f"the fixture, else the fallback); score: S8's evaluate, {FTS} free transfers, no hits, decay {DECAY}, Boris's "
            f"schedule {SCHED}; bank {bank:.1f}")
        thiago = ours("Thiago")
        G, pcs, _ = matrix(A.data, A.hist, n, {})
        out(f"  check: this script's gated matrix equals the planner's: {all(G[t] == XP[t] for t in range(n))}")
        L, _, _ = matrix(A.data, A.hist, n, {thiago["id"]: 1.0})
        moved = [pid for t in range(n) for pid in set(L[t]) | set(G[t]) if pid != thiago["id"] and L[t].get(pid) != G[t].get(pid)]
        out(f"  check: the Thiago lift moves no other player's value: {not moved}")
        tp = by_id[thiago["id"]]
        out(f"  THIAGO ({thiago['team']} FWD, selling {thiago['selling']:.1f}): status {tp['status']}, chance "
            f"{tp.get('chance_next_round')}, minutes in the last four {tp.get('mins_last4')}, news \"{tp.get('news', '')}\"")
        out(f"    gated: no xp_v2 (the 45-minute gate). IF HE PLAYS (P(start) 1.0, chance 1.0): "
            + ", ".join(f"GW{u} {L[t].get(thiago['id'], 0.0):.2f}" for t, u in enumerate(weeks)))
        mb = ours("Mbeumo")
        out(f"  MBEUMO ({mb['team']}): model P(start) {p_start.get(mb['id'], 0.0):.2f} (point 1f: real, not lifted); xp_v2 "
            + ", ".join(f"GW{u} {G[t].get(mb['id'], 0.0):.2f}" for t, u in enumerate(weeks)))

        best = {}
        for key, label, M in (("G", "GATED (Thiago 0)", G), ("L", "LIFTED (Thiago if he plays, P(start) 1.0)", L)):
            scored, _ = PL.rank_plans(squad, bank, market, M, FTS, p_start, DECAY, SCHED, hits_allowed=False)
            if not scored:
                raise MissingInput("no plan scored")
            best[key] = scored
            out()
            out(f"  PLANNER, {label}: {len(scored)} plans")
            out(f"    {'#':>5} {'score':>6} {'gain':>6} {'lostFT':>6}   weekly dxP GW{weeks[0]}-{weeks[-1]}            plan")
            roll_i = next(i for i, e in enumerate(scored, 1) if not e["outs"])
            for i, e in enumerate(scored, 1):
                if i <= TOPN or i == roll_i:
                    out(f"    {i:>5} {e['score']:6.2f} {e['gain']:6.2f} {e['lost']:6.2f}   "
                        + " ".join(f"{g:+5.1f}" for g in e["gains"]) + f"   {PLV.plan_text(e)}" + CF.move_flag(squad, e["outs"], e["ins"]))

        named = [("A", [("Mbeumo", "Barnes", "NEW"), ("Calafiori", "Hill", "BOU")]),
                 ("B", [("Mbeumo", "Barnes", "NEW"), ("Calafiori", "Hill", "BOU"), ("Rogers", "Wirtz", "LIV")]),
                 ("C", [("Mbeumo", "Wirtz", "LIV"), ("Calafiori", "Hill", "BOU")]),
                 ("D", [])]
        out()
        out(f"  NAMED PLANS (point 1b), {FTS} free transfers, no hits")
        plan_rows = {}
        for label, moves in named:
            outs = [ours(o) for o, _, _ in moves]
            ins = [buy(i, t) for _, i, t in moves]
            new15 = [r for r in squad if r["id"] not in {o["id"] for o in outs}] + [dict(i, selling=i["price"]) for i in ins]
            bank_after = bank + sum(o["selling"] for o in outs) - sum(i["price"] for i in ins)
            illegal = GP.why_illegal(new15, bank_after)
            text = "; ".join(f"{o['name']} -> {i['name']} ({i['team']}, {i['price']:.1f})" for o, i in zip(outs, ins)) or "roll all"
            out(f"  {label} = {text}; bank after {bank_after:.1f}" + (f"; NOT LEGAL: {illegal}" if illegal else ""))
            if illegal:
                continue
            plan_rows[label] = new15
            for key, M in (("gated", G), ("lifted", L)):
                ev = PL.evaluate((outs, ins), squad, M, DECAY, SCHED, FTS, p_start, hits_allowed=False)
                if ev is None:
                    out(f"    {key}: not allowed")
                    continue
                rank = next((i for i, e in enumerate(best["G" if key == "gated" else "L"], 1)
                             if PL.plan_key(e) == PL.plan_key({"outs": outs, "ins": ins})), None)
                out(f"    {key:<6} score {ev['score']:6.2f}  gain {ev['gain']:6.2f}  lostFT {ev['lost']:4.2f}  weekly "
                    + " ".join(f"{g:+5.1f}" for g in ev["gains"]) + f"   planner rank {rank if rank else '-'}")
            for key, M in (("gated", G), ("lifted", L)):
                xi, bench, gk = CH.xi_and_bench([dict(r) for r in new15], M[0])
                cap = max(xi, key=lambda r: (r["proj"], -r["id"]))
                vice = max((r for r in xi if r["id"] != cap["id"]), key=lambda r: (r["proj"], -r["id"]))
                xi_s = sorted(xi, key=lambda r: (r["pos"], -r["proj"]))
                form = "-".join(str(sum(1 for r in xi if r["pos"] == p)) for p in (2, 3, 4))
                val = sum(r["proj"] for r in xi) + cap["proj"]
                out(f"    GW{target} XI {key} ({form}, XI + captain {val:.2f}): "
                    + ", ".join(f"{r['name']} {r['proj']:.2f}" for r in xi_s))
                out(f"      captain {cap['name']} {cap['proj']:.2f}, vice {vice['name']} {vice['proj']:.2f}; bench: "
                    f"{gk['name']} (GK) {gk['proj']:.2f}, " + ", ".join(f"{i}. {r['name']} {r['proj']:.2f}" for i, r in enumerate(bench, 1)))

        out()
        out(f"BB TIMING (point 1d): the Bench Boost value each week with the squad held from GW{target} (the four outside "
            f"xp_v2's best XI: planner_live.bb_value minus S8's xi_value; no later transfers, an upper bound on doing nothing)")
        for label, rows in (("current 15", squad), ("after plan A", plan_rows.get("A"))):
            if rows is None:
                out(f"  {label}: not built")
                continue
            for key, M in (("gated", G), ("lifted", L)):
                vals = [PLV.bb_value(rows, M[t]) - PL.xi_value(PL.squad_by_pos(rows, M[t])) for t in range(n)]
                best_w = weeks[max(range(n), key=lambda t: vals[t])]
                out(f"  {label:<13} {key:<6} " + "  ".join(f"GW{u} {v:5.2f}" for u, v in zip(weeks, vals))
                    + f"   best GW{best_w}; GW15 - GW14 {vals[1] - vals[0]:+.2f}")

        out()
        dl = B.OL.sqlite_tables(A.data)[1].get(target)
        rc = realised_cs(A.data, dl)
        teams = sorted({t for wk in pcs for t in wk})
        flat_a = {t: rc[t]["cs"] / rc[t]["n"] for t in teams}
        flat_b = {t: sum(v for wk in pcs for v in wk.get(t, [])) / sum(len(wk.get(t, [])) for wk in pcs) for t in teams}
        out(f"CLEAN-SHEET FLATTENING (point 1c; only P(cs) flattened GW{weeks[0]}-{weeks[-1]}, every team): (A) realised 2026/27 "
            f"clean-sheet rate before the deadline; (B) the mean of the model's own P(cs) over GW{weeks[0]}-{weeks[-1]}")
        for key, lifts, M0 in (("gated", {}, G), ("lifted", {thiago["id"]: 1.0}, L)):
            MA, _, _ = matrix(A.data, A.hist, n, lifts, cs=("flat", flat_a))
            MB, _, _ = matrix(A.data, A.hist, n, lifts, cs=("flat", flat_b))
            MZ, _, _ = matrix(A.data, A.hist, n, lifts, cs=("zero", None))
            defs = {}
            for e in best["G" if key == "gated" else "L"][:TOPN]:
                for i in e["ins"]:
                    if i["pos"] == 2:
                        defs[i["id"]] = i
            hill = buy("Hill", "BOU")
            defs[hill["id"]] = hill
            out(f"  {key.upper()}: defenders = Hill and every DEF bought by the planner's top {TOPN}")
            out(f"    {'player':<14} {'club':<4}  {'GW' + str(target) + ' as is':>10} {'flat A':>7} {'flat B':>7}   "
                f"{'6-wk sum':>8} {'flat A':>7} {'flat B':>7}   model P(cs) GW{weeks[0]}-{weeks[-1]}; (A); (B)")
            for pid, r in sorted(defs.items(), key=lambda kv: -sum(M0[t].get(kv[0], 0.0) for t in range(n))):
                s = [sum(M[t].get(pid, 0.0) for t in range(n)) for M in (M0, MA, MB)]
                out(f"    {r['name']:<14} {r['team']:<4}  {M0[0].get(pid, 0.0):10.2f} {MA[0].get(pid, 0.0):7.2f} {MB[0].get(pid, 0.0):7.2f}   "
                    f"{s[0]:8.2f} {s[1]:7.2f} {s[2]:7.2f}   "
                    + " ".join("+".join(f"{v:.2f}" for v in pcs[k].get(r['team'], [])) or "-" for k in range(n))
                    + f"; {flat_a[r['team']]:.2f} ({rc[r['team']]['cs']} of {rc[r['team']]['n']}); {flat_b[r['team']]:.2f}")
            out(f"    {'plan':<62} {'gain':>6} {'flat A':>7} {'flat B':>7} {'no CS':>7}  CS share")
            cands = [(f"#{i} " + PLV.plan_text(e), (e["outs"], e["ins"])) for i, e in enumerate(best["G" if key == "gated" else "L"][:3], 1)]
            for label, moves in named[:3]:
                cands.append((f"{label} " + "; ".join(f"{o} -> {i}" for o, i, _ in moves),
                              ([ours(o) for o, _, _ in moves], [buy(i, t) for _, i, t in moves])))
            for label, plan in cands:
                g = [PL.evaluate(plan, squad, M, DECAY, SCHED, FTS, p_start, hits_allowed=False) for M in (M0, MA, MB, MZ)]
                if any(x is None for x in g):
                    out(f"    {label:<62} not scored")
                    continue
                g0, ga, gb, gz = (x["gain"] for x in g)
                share = f"{(g0 - gz) / g0:7.0%}" if abs(g0) > 1e-9 else "      -"
                out(f"    {label[:62]:<62} {g0:6.2f} {ga:7.2f} {gb:7.2f} {gz:7.2f}  {share}")
        path_out = os.path.join(A.out, "plans.txt")
        with open(path_out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(lines).rstrip("\n") + "\n")
        run_.wrote(path_out)


main()
