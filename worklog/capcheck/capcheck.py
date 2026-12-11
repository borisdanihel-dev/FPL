"""worklog/capcheck/capcheck.py - the captain check, GW8-14 (prereg/capcheck.md; Boris's ruling of Fri 11 Dec
10:20 UTC, point 1). Read-only information; standard library only.

    python -I worklog/capcheck/capcheck.py --data C:/GIT/FPL-data --out worklog/capcheck

The method is the prereg's "Method" section, pinned before this script ran.
"""
import argparse
import csv
import glob
import gzip
import json
import os
import random
import sqlite3
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENTRY = 3073318
WEEKS = range(8, 15)
LOG_WEEKS = (11, 12, 13, 14)
PASS_WEEKS = (8, 9, 10, 11, 12, 14)
POS = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}
SEED, DRAWS = 20261211, 4000


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_log(data):
    """{event: [(made_at, {player_id: predicted})]} for source xp_v2."""
    by = {}
    with open(os.path.join(data, "projection_log.csv"), encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["source"] != "xp_v2":
                continue
            by.setdefault(int(r["event"]), {}).setdefault(r["made_at"], {})[int(r["player_id"])] = float(r["predicted"])
    return by


def log_xp(log, event, deadline):
    """The last xp_v2 record made before the deadline: (made_at, {pid: xp})."""
    runs = sorted((m, d) for m, d in log.get(event, {}).items() if ts(m) < deadline)
    if not runs:
        sys.exit(f"MISSING: no xp_v2 record before the GW{event} deadline")
    return runs[-1]


def pass_xp(event):
    """{pid: xp} from the GW pass's xp_v2_all.csv (players with a forecast only)."""
    path = os.path.join(ROOT, "worklog", "gw_pass", f"gw{event}", "xp_v2_all.csv")
    if not os.path.isfile(path):
        sys.exit(f"MISSING: {path}")
    out = {}
    with open(path, encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["lambda_source"] != "not forecast":
                out[int(r["id"])] = float(r["xp_v2"])
    return out


def ownership(data, deadline):
    """(generated, {pid: owned_pct}) from the newest export generated before the deadline."""
    best = None
    for f in glob.glob(os.path.join(data, "exports", "fpl_export_*.json*")):
        opener = gzip.open if f.endswith(".gz") else open
        with opener(f, "rt", encoding="utf-8") as fh:
            d = json.load(fh)
        g = ts(d["generated"])
        if g < deadline and (best is None or g > best[0]):
            best = (g, {p["id"]: float(p["owned_pct"]) for p in d["all_players"]}, os.path.basename(f))
    if best is None:
        sys.exit("MISSING: no export before the deadline")
    return best


def order(xi, key):
    return sorted(xi, key=key)


def boot(diffs, rng):
    n = len(diffs)
    means = sorted(sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(DRAWS))
    return means[int(0.05 * DRAWS)], means[int(0.95 * DRAWS) - 1]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    from provenance import Run
    os.makedirs(a.out, exist_ok=True)
    run = Run("worklog/capcheck/capcheck.py", a.out, argv if argv is not None else sys.argv[1:], root=ROOT)
    lines = []

    def out(s=""):
        print(s)
        lines.append(s)

    con = sqlite3.connect("file:" + os.path.join(a.data, "fpl.sqlite").replace("\\", "/") + "?mode=ro", uri=True)
    name = dict(con.execute("select id, web_name from players"))
    pos = {i: POS[p] for i, p in con.execute("select id, position from players")}
    deadline = {e: ts(d) for e, d in con.execute("select id, deadline_time from events")}
    for e in WEEKS:
        f, c = con.execute("select finished, data_checked from events where id = ?", (e,)).fetchone()
        if not (f and c):
            sys.exit(f"GW{e} not locked down (finished {f}, data_checked {c})")
    pts, mins, starts = {}, {}, {}
    for pid, e, m, tp, st in con.execute("select player_id, event, minutes, total_points, starts from player_gw"):
        pts[pid, e], mins[pid, e], starts[pid, e] = tp, m, st
    log = load_log(a.data)
    data_head = os.popen(f'git -C "{a.data}" rev-parse --short HEAD').read().strip()

    out("CAPTAIN CHECK GW8-14  (prereg/capcheck.md; Boris's ruling of Fri 11 Dec 10:20 UTC, point 1)")
    out(f"  data {data_head}; entry {ENTRY}; information only, no rule change")
    out()

    xp_by, src_by, own_by = {}, {}, {}
    for e in WEEKS:
        if e in LOG_WEEKS:
            made, xp = log_xp(log, e, deadline[e])
            xp_by[e], src_by[e] = xp, f"log xp_v2 {made}"
        else:
            xp_by[e], src_by[e] = pass_xp(e), f"gw_pass/gw{e}/xp_v2_all.csv"
        g, own, f = ownership(a.data, deadline[e])
        own_by[e] = own
        out(f"  GW{e}: deadline {deadline[e]:%Y-%m-%d %H:%M}Z; xp_v2 from {src_by[e]}; ownership from {f} "
            f"(generated {g:%Y-%m-%d %H:%M}Z)")
    out()

    def tie(e):
        xp, own = xp_by[e], own_by[e]
        return lambda p: (-xp.get(p, float("-inf")), -own.get(p, 0.0), p)

    def capt_pts(c, v, e):
        if mins.get((c, e), 0) > 0:
            return pts.get((c, e), 0), name[c]
        if mins.get((v, e), 0) > 0:
            return pts.get((v, e), 0), f"{name[v]} (vice; {name[c]} 0 min)"
        return 0, f"{name[c]} and {name[v]} 0 min"

    rules = {
        "a": ("highest xp_v2 in the XI", lambda xi, e: order(xi, tie(e))),
        "b": ("highest xp_v2, MID/FWD only", lambda xi, e: order([p for p in xi if pos[p] in ("MID", "FWD")], tie(e))),
        "c": ("highest-owned in the XI", lambda xi, e: order(xi, lambda p, e=e: (-own_by[e].get(p, 0.0),) + tie(e)(p))),
    }
    bought = {(e, pin) for e, pin in con.execute("select event, player_in from transfers where entry_id = ?", (ENTRY,))}
    out("1. REALISED CAPTAIN POINTS (the captain's GW points = what the armband adds; vice if the captain played 0 min)")
    out(f"  {'GW':<4} {'rule a':<32} {'rule b':<32} {'rule c':<32} {'actual (Boris)':<26}")
    tot = {k: 0 for k in "abc"}
    tot_log = {k: 0 for k in "abc"}
    act_tot = act_log = 0
    caps = {}
    for e in WEEKS:
        xi = [p for p, in con.execute("select player_id from picks where entry_id = ? and event = ? and position <= 11",
                                       (ENTRY, e))]
        cells = []
        for k, (_, f) in rules.items():
            o = f(xi, e)
            c, v = o[0], o[1]
            p, who = capt_pts(c, v, e)
            caps[k, e] = (c, v, p)
            tot[k] += p
            if e in LOG_WEEKS:
                tot_log[k] += p
            metric = f"xp {xp_by[e].get(c, float('nan')):.2f}" if k != "c" else f"own {own_by[e].get(c, 0):.1f}%"
            cells.append(f"{who} {p} ({metric})")
        ac = con.execute("select player_id, multiplier from picks where entry_id = ? and event = ? and is_captain = 1",
                         (ENTRY, e)).fetchone()
        ap_ = pts.get((ac[0], e), 0) if mins.get((ac[0], e), 0) > 0 else None
        if ap_ is None:
            vc = con.execute("select player_id from picks where entry_id = ? and event = ? and is_vice = 1", (ENTRY, e)).fetchone()[0]
            ap_, aw = (pts.get((vc, e), 0), f"{name[vc]} (vice)") if mins.get((vc, e), 0) > 0 else (0, name[ac[0]])
        else:
            aw = name[ac[0]]
        act_tot += ap_
        if e in LOG_WEEKS:
            act_log += ap_
        out(f"  {e:<4} {cells[0]:<32} {cells[1]:<32} {cells[2]:<32} {aw} {ap_}")
    out(f"  sum GW8-14:  a {tot['a']}, b {tot['b']}, c {tot['c']}; actual {act_tot}")
    out(f"  sum GW11-14 (log weeks): a {tot_log['a']}, b {tot_log['b']}, c {tot_log['c']}; actual {act_log}")
    out()

    out("  Information: the captain under (a) and (b) from each source where both exist")
    for e in (11, 12, 14):
        xi = [p for p, in con.execute("select player_id from picks where entry_id = ? and event = ? and position <= 11",
                                       (ENTRY, e))]
        px = pass_xp(e)
        for k in "ab":
            pool = xi if k == "a" else [p for p in xi if pos[p] in ("MID", "FWD")]
            cp = sorted(pool, key=lambda p: (-px.get(p, float("-inf")), p))[0]
            out(f"    GW{e} ({k}): log {name[caps[k, e][0]]} {xp_by[e].get(caps[k, e][0], float('nan')):.2f}; "
                f"gw_pass {name[cp]} {px.get(cp, float('nan')):.2f}")
    out()

    out("2. xp_v2 CALIBRATION BY POSITION, GW8-14 (mean actual - mean forecast; 90% bootstrap interval, player-weeks"
        " resampled; correlated within a match, so if anything too narrow)")
    rng = random.Random(SEED)
    xis = {e: {p for p, in con.execute("select player_id from picks where entry_id = ? and event = ? and position <= 11",
                                         (ENTRY, e))} for e in WEEKS}
    for label, keep in (("primary: players who started (starts >= 1)", lambda p, e, x: starts.get((p, e), 0) >= 1),
                        ("secondary: every forecast > 0, started or not", lambda p, e, x: x > 0),
                        ("third: Boris's XI only", lambda p, e, x: p in xis[e])):
        out(f"  {label}")
        out(f"    {'pos':<4} {'n':>5} {'forecast':>9} {'actual':>8} {'actual-forecast':>16} {'90% interval':>18}")
        for ps in ("GK", "DEF", "MID", "FWD", "MID+FWD"):
            fs, ac_ = [], []
            for e in WEEKS:
                for p, x in xp_by[e].items():
                    if p not in pos or (pos[p] != ps and not (ps == "MID+FWD" and pos[p] in ("MID", "FWD"))):
                        continue
                    if (p, e) not in pts or not keep(p, e, x):
                        continue
                    fs.append(x)
                    ac_.append(pts[p, e])
            if not fs:
                out(f"    {ps:<4} {0:>5}")
                continue
            d = [y - x for x, y in zip(fs, ac_)]
            lo, hi = boot(d, rng)
            out(f"    {ps:<4} {len(fs):>5} {sum(fs) / len(fs):>9.2f} {sum(ac_) / len(ac_):>8.2f} "
                f"{sum(d) / len(d):>+16.2f} {f'[{lo:+.2f}, {hi:+.2f}]':>18}")
    out()

    out("3. WEEKS WHERE RULE (a)'s CAPTAIN WAS A DEFENDER BOUGHT THAT WEEK")
    n = 0
    for e in WEEKS:
        c = caps["a", e][0]
        if pos[c] == "DEF" and (e, c) in bought:
            n += 1
            b = caps["b", e][0]
            out(f"  GW{e}: (a) {name[c]} DEF xp {xp_by[e][c]:.2f}, scored {pts.get((c, e), 0)} ({mins.get((c, e), 0)} min); "
                f"best MID/FWD (b) {name[b]} xp {xp_by[e][b]:.2f}, scored {pts.get((b, e), 0)} ({mins.get((b, e), 0)} min); "
                f"xp gap {xp_by[e][c] - xp_by[e][b]:+.2f}; result {pts.get((c, e), 0) - pts.get((b, e), 0):+d} for (a)")
    if not n:
        out("  none")
    out("  Also: every week where (a)'s captain was a DEF (bought or not):")
    for e in WEEKS:
        c = caps["a", e][0]
        if pos[c] == "DEF":
            b = caps["b", e][0]
            out(f"    GW{e}: {name[c]} xp {xp_by[e][c]:.2f} scored {pts.get((c, e), 0)}; {name[b]} xp {xp_by[e][b]:.2f} "
                f"scored {pts.get((b, e), 0)}; bought that week: {'yes' if (e, c) in bought else 'no'}")
    out()

    out("4. GW15 ON THE LATEST DATA (not a captain call; the GW15 message makes it)")
    made, xp15 = sorted(log.get(15, {}).items())[-1]
    g, own15, f = ownership(a.data, datetime.max.replace(tzinfo=deadline[15].tzinfo))
    out(f"  xp_v2 from the log, made {made}; ownership from {f} (generated {g:%Y-%m-%d %H:%M}Z)")
    tr15 = con.execute("select count(*) from transfers where entry_id = ? and event = 15", (ENTRY,)).fetchone()[0]
    out(f"  GW15 transfers in the data: {tr15}; the XI is GW14's")
    xi14 = [p for p, in con.execute("select player_id from picks where entry_id = ? and event = 14 and position <= 11", (ENTRY,))]
    sq14 = [p for p, in con.execute("select player_id from picks where entry_id = ? and event = 14", (ENTRY,))]
    xp_by[15], own_by[15] = xp15, own15
    for k, (lab, f_) in rules.items():
        o = f_(xi14, 15)
        out(f"  ({k}) {lab}: captain {name[o[0]]} ({pos[o[0]]}, xp {xp15.get(o[0], float('nan')):.2f}, own "
            f"{own15.get(o[0], 0):.1f}%), vice {name[o[1]]} ({pos[o[1]]}, xp {xp15.get(o[1], float('nan')):.2f}, own "
            f"{own15.get(o[1], 0):.1f}%)")
    out("  the 15's top five by xp_v2:")
    for p in sorted(sq14, key=lambda p: (-xp15.get(p, float("-inf")), p))[:5]:
        out(f"    {name[p]:<16} {pos[p]:<4} xp {xp15.get(p, float('nan')):.2f}  own {own15.get(p, 0):.1f}%  "
            f"{'XI' if p in xi14 else 'bench'}")
    path = os.path.join(a.out, "capcheck.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    run.wrote(path)
    run.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
