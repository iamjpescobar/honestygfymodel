"""
NFL projections graded against the box score (12-27), and the cushions
that come out of it — how far under the site's projection a line has to
sit to clear 70 / 75 / 80 / 85% of the time.

Izzy (12-27) bets NFL alt lines on FanDuel: passing yards "at -400 and at
least 40 under", rushing "15-20 under", receptions, RB rush + rec "20
under". Nothing graded the NFL projections until now. MEASURED 12-27 on
the projection log (data/nfl/projections, the last projection before
each game) against this season's game logs, weeks 3-16, 2,317 rows:
  - the site misses by about what a season average does (pass yds 65.0
    vs 66.4, rush 27.1 vs 25.4, rec 1.9 vs 1.9, rec yds 29.0 vs 29.6,
    rush+rec 32.9 vs 32.5) — a fine base, not a sharper one
  - his cushions are thin for the price: pass yds 40 under 70.7%, rush
    15-20 under 66.8-72.4%, R+R 20 under 64.6%, rec 1.5 under 69.0%
  - for 80% (what -400 needs to break even): pass 68 under, rush 28,
    rec 2.1, rec yds 32, R+R 36
The 2025 season (data/nfl/prior_logs, a season average as the base) said
the same within a point or two.

Pure — no streamlit, no requests. Rows: [market, week, player, team,
proj, actual, avg_before (None under 3 earlier games)].
"""
import math

# market (as the projection log names it) -> how to read the game log
MARKETS = {
    "Passing yards": ("pass_yds",),
    "Rushing yards": ("rush_yds",),
    "Receptions": ("rec",),
    "Receiving yards": ("rec_yds",),
    "Rush + rec yards": ("rush_yds", "rec_yds"),
    "Pass attempts": ("pass_att",),
}
TARGETS = (0.70, 0.75, 0.80, 0.85)
MIN_N = 150          # rows a market needs before its own cushions are shown
# What the 12-27 measurement gave (2,317 rows, weeks 3-16): shown, and
# labelled as such, until the nightly's own record passes MIN_N.
MEASURED_12_27 = {
    "Passing yards": {"n": 259, "need": {"0.75": 56.3, "0.8": 68.2, "0.85": 90.0}},
    "Rushing yards": {"n": 416, "need": {"0.75": 23.3, "0.8": 28.2, "0.85": 31.6}},
    "Receptions": {"n": 541, "need": {"0.75": 1.8, "0.8": 2.1, "0.85": 2.4}},
    "Receiving yards": {"n": 558, "need": {"0.75": 26.6, "0.8": 31.8, "0.85": 37.9}},
    "Rush + rec yards": {"n": 543, "need": {"0.75": 28.3, "0.8": 35.9, "0.85": 41.6}},
}


def actual(game, market):
    keys = MARKETS.get(market)
    if not keys or not game:
        return None
    vals = [game.get(k) for k in keys]
    if all(v is None for v in vals):
        return None
    return float(sum(v or 0 for v in vals))


def logs_by_player(games):
    """{(name, team abbr): {week: game-log entry}} from games.json."""
    out = {}
    for g in games or []:
        for side in ("away", "home"):
            ab = g.get(f"{side}_abbr") or ""
            for p in g.get(f"{side}_players") or []:
                out[(p.get("name"), ab)] = {x.get("week"): x for x in p.get("log") or []
                                            if x.get("week") is not None}
    return out


def latest_projections(files):
    """{(market, week, player, team): proj} — the LAST projection logged
    before the game (each day's file lists only unplayed games, so the
    latest one is the closest to kickoff). files: [(date, json)] in date
    order."""
    out = {}
    for _day, js in files:
        wk = js.get("week")
        for m in MARKETS:
            for r in (js.get("markets") or {}).get(m) or []:
                if r.get("proj") is None:
                    continue
                out[(m, wk, r.get("player"), r.get("team"))] = float(r["proj"])
    return out


def grade(files, games):
    """New graded rows from the projection log and the game logs."""
    logs = logs_by_player(games)
    rows = []
    for (m, wk, name, team), pj in latest_projections(files).items():
        lg = logs.get((name, team))
        if not lg or wk not in lg:
            continue
        a = actual(lg[wk], m)
        if a is None:
            continue
        prev = [actual(lg[w], m) for w in sorted(lg) if w < wk]
        prev = [v for v in prev if v is not None]
        avg = round(sum(prev) / len(prev), 2) if len(prev) >= 3 else None
        rows.append([m, wk, name, team, round(pj, 2), a, avg])
    return rows


def merge(old, new):
    """Keyed on market / week / player / team; the newer row wins."""
    out = {(r[0], r[1], r[2], r[3]): r for r in old or []}
    out.update({(r[0], r[1], r[2], r[3]): r for r in new or []})
    return sorted(out.values(), key=lambda r: (r[1], r[0], r[2]))


def _q(sorted_vals, p):
    return sorted_vals[min(len(sorted_vals) - 1, int(p * len(sorted_vals)))]


def cushions(rows):
    """{market: {"n", "mae_proj", "mae_avg", "need": {"0.75": yards under the
    projection for 75%}, "at": {"40": hit rate 40 under}}}."""
    out = {}
    for m in MARKETS:
        R = [r for r in rows or [] if r[0] == m]
        if not R:
            continue
        d = sorted(r[4] - r[5] for r in R)           # proj - actual
        Ra = [r for r in R if r[6] is not None]
        step = {"Receptions": (1, 1.5, 2, 2.5), "Pass attempts": (3, 5, 7)}.get(
            m, (10, 15, 20, 25, 30, 40, 60))
        out[m] = {
            "n": len(R),
            "mae_proj": round(sum(abs(r[5] - r[4]) for r in Ra) / len(Ra), 2) if Ra else None,
            "mae_avg": round(sum(abs(r[5] - r[6]) for r in Ra) / len(Ra), 2) if Ra else None,
            "need": {str(t): round(_q(d, t), 1) for t in TARGETS},
            # 12-31: the same cushion as a SHARE of the projection. A fixed
            # number of yards is small next to a star's projection: walk-
            # forward (fit on earlier weeks, tested on the next), the fixed
            # 80% line cleared 72-78% for the bigger half of projections and
            # 87-93% for the smaller half; the share version 77-87% for both.
            "need_pct": {str(t): round(_q(sorted((r[4] - r[5]) / r[4] for r in R if r[4] > 0), t), 3)
                         for t in TARGETS},
            "at": {f"{c:g}": round(sum(r[5] > r[4] - c for r in R) / len(R), 3) for c in step},
            "weeks": [min(r[1] for r in R), max(r[1] for r in R)],
        }
    return out


def need(table, market, target):
    """(cushion, n, source) for a market and a target hit rate: the
    nightly's own record once it has MIN_N rows, else the 12-27
    measurement (source "12-27"), else (None, 0, None)."""
    t = (table or {}).get(market) or {}
    key = str(target)
    if t.get("n", 0) >= MIN_N and key in (t.get("need") or {}):
        return t["need"][key], t["n"], "record"
    m = MEASURED_12_27.get(market)
    if m and key in m["need"]:
        return m["need"][key], m["n"], "12-27"
    return None, 0, None


MIN_GAMES = 3        # 12-31: under 3 earlier games (no season average)
                     # the 80% line cleared only 55-68% in 5 of 6 markets


def safe_line(table, market, target, proj):
    """(line, n, source, how) — the half-point line for `target` under this
    projection. The nightly's own record (n >= MIN_N) with a share cushion
    when it has one (how "pct": proj x (1 - share)); else the fixed yards
    (how "fixed", from the record or the 12-27 measurement)."""
    t = (table or {}).get(market) or {}
    key = str(target)
    pct = (t.get("need_pct") or {}).get(key)
    if t.get("n", 0) >= MIN_N and pct is not None and proj is not None:
        return alt_line(proj, float(proj) * pct), t["n"], "record", "pct"
    c, n, src = need(table, market, target)
    return alt_line(proj, c), n, src, "fixed"


def alt_line(proj, cushion):
    """The half-point line at least `cushion` under the projection, e.g.
    proj 251.3, cushion 56.3 -> Over 194.5. None when it would be under
    0.5."""
    if proj is None or cushion is None:
        return None
    ln = math.floor(float(proj) - float(cushion)) + 0.5
    if ln > float(proj) - float(cushion):
        ln -= 1.0
    return ln if ln >= 0.5 else None


def fair_american(p):
    """The price a leg that clears p of the time breaks even at."""
    if p is None or not 0 < p < 1:
        return None
    return round(-100 * p / (1 - p)) if p >= 0.5 else round(100 * (1 - p) / p)
