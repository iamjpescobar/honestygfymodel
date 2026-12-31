"""
NHL skater cards (12-11) — the NBA card layout (engines/nba_cards) for the
NHL Model page: one market at a time (shots 1.5-4.5, points 0.5, goals
0.5), each skater's face and team, his expected number, ice time and
power-play unit, the matchup letter, hit-rate chips from his own games and
the chance pill.

The chance pill is DraftKings' no-vig chance when DK posts that exact line
with both prices tonight (every NHL prop market has trailed DraftKings on
the graded record), our model's in small print; otherwise our model's own
chance, labelled so. Chips: L5 / L10 from his last-10 log (this season),
H2H = his games vs tonight's opponent in that log, Season = the season
rate the nightly ships for 2+ / 3+ shots and 1+ points (other markets:
"—", never a guess). Fewer than 3 games: shown, neutral.

Pure — no streamlit.
"""
from engines import nba_cards as nc

# (key in row["probs"], label, line, stat in the log / DK / dvp, season-rate field)
MARKETS = (("sog2", "Shots on goal", 1.5, "sog", "sog2_rate"),
           ("sog3", "Shots on goal", 2.5, "sog", "sog3_rate"),
           ("sog4", "Shots on goal", 3.5, "sog", None),
           ("pt1", "Points", 0.5, "pts", "pt1_rate"),
           ("g1", "Goals", 0.5, "g", None))
LABELS = [f"{lab} over {ln:g}" for _k, lab, ln, _s, _r in MARKETS]


# 12-30 (filters_probe.py, 1,024 NHL DK legs priced -500..-200): shots
# legs with our projection 1+ over the line hit about at the price
# (1-1.5 over: -1.6 points, 1.5+: +0.2); 0.5-1 over: -4.3. Points legs:
# 0.5+ over: +1.2 (102 legs); under 0.5 over: -10.5 (57 legs, small).
# Goals: not measured (no rule).
CLEAR = {"sog": 1.0, "pts": 0.5}


def clear_of_line(card, stat):
    """True when the projection sits at least CLEAR[stat] over the card's
    line. A stat with no measured rule passes; a missing projection does
    not (missing is not a pass)."""
    need = CLEAR.get(stat)
    if need is None:
        return True
    proj, line = card.get("proj"), card.get("line")
    if proj is None or line is None:
        return False
    return float(proj) - float(line) >= need - 1e-9


# 12-31 (filters_probe.py): a player who cleared the line in 0-2 of his
# last 5 hit 6.8 points under the price (129 NHL legs); 3+ of 5: -1.6 to
# -2.9. Needs all 5 games: fewer is not "cold" (missing is not a miss).
COLD_L5 = 0.5


def is_cold(card):
    """True when the card's L5 chip has 5 games and under half cleared."""
    for lab, r, k in card.get("chips") or []:
        if lab == "L5":
            return r is not None and (k or 0) >= 5 and r < COLD_L5
    return False


def matchup_text(row, stat, side="Over"):
    """12-31: the A-F matchup letter for one skater's stat (what the
    cards show), flipped for an Under — for the simulator. '—' if none."""
    from engines import defense_matchup as dm
    from engines import matchup_grade as mg
    dv = (row.get("dvp") or {}).get(stat) or (row.get("dvp") or {}).get("sog") or {}
    if not dv:
        return "—"
    if dv.get("grade") and dv.get("effect_pct") is not None:
        return mg.with_size(dv["grade"], dv["effect_pct"], side)
    return dm.badge(dv) if side == "Over" else "—"


def market(label):
    return next(m for m in MARKETS if f"{m[1]} over {m[2]:g}" == label)


def chips(log, line, stat, opp_keys, season_rate, gp):
    vals = [g.get(stat) for g in (log or [])]
    out = []
    h2h = [g.get(stat) for g in (log or []) if str(g.get("opp")) in opp_keys]
    r, k = nc.hit_rate(h2h, line)
    out.append(("H2H", r, k))
    for lab, n in (("L5", 5), ("L10", 10)):
        r, k = nc.hit_rate(vals[-n:], line)
        out.append((lab, r, k))
    # the nightly ships the season rate in PERCENT (nhl_precompute._rate:
    # 75.0 = 75%) — the chip wants a share (12-12: chips read "7500%")
    if season_rate is not None:
        season_rate = season_rate / 100.0
    out.append(("Season", season_rate, gp or 0) if season_rate is not None else ("Season", None, 0))
    return out


def _short(name):
    """'Boston Bruins' -> 'Bruins' (the log stores full display names)."""
    return str(name or "").split(" ")[-1]


def chip_games(log, stat, opp_keys, gp):
    """{window: [(label, value)] newest first} — the games behind each chip.
    Season only when the log holds the whole season (older nightlies kept
    the last 10: then the season chip is the rate alone, not clickable)."""
    gs = [g for g in (log or []) if g.get(stat) is not None]
    lab = (lambda g: f"{str(g.get('date') or '')[5:].replace('-', '/')} {_short(g.get('opp'))}".strip())
    out = {"H2H": [(lab(g), g[stat]) for g in gs if str(g.get("opp")) in opp_keys][::-1],
           "L5": [(lab(g), g[stat]) for g in gs[-5:]][::-1],
           "L10": [(lab(g), g[stat]) for g in gs[-10:]][::-1]}
    if gp and len(log or []) >= gp:
        out["Season"] = [(lab(g), g[stat]) for g in gs][::-1]
    return out


def dk_pair(book_line, line):
    """(over, under) when DraftKings' main line IS the card's line, both
    prices posted; else None."""
    if not book_line or book_line.get("line") is None:
        return None
    if abs(float(book_line["line"]) - line) > 1e-9:
        return None
    if book_line.get("over") is None or book_line.get("under") is None:
        return None
    return book_line["over"], book_line["under"]


def card(row, skater, mkt, team, opp, opp_keys, book_line=None):
    """A card dict for nba_cards.html()."""
    key, lab, line, stat, rate_f = mkt
    sk = skater or {}
    model = (row.get("probs") or {}).get(key)
    chance, basis = model, "model"
    pair = dk_pair(book_line, line)
    if pair:
        f = nc.dk_fair({"line_pull": {stat: {"over": pair[0], "under": pair[1]}}}, stat, "Over")
        if f is not None:
            chance, basis = f, "dk"
    dv = (row.get("dvp") or {}).get(stat) or (row.get("dvp") or {}).get("sog") or {}
    from engines import defense_matchup as dm
    gtxt = dm.badge(dv) if dv else "—"
    if dv.get("rank") and dv.get("of") and gtxt != "—":
        gtxt = f"{gtxt} ({_ord(dv['rank'])} of {dv['of']})"
    od = ((row.get("dvp_all") or {}).get(stat) or {}).get("rank")
    ice = row.get("ice") or {}
    pp = row.get("pp") or {}
    unit = pp.get("unit")
    exp = {"sog": row.get("exp_sog"), "pts": row.get("exp_pts")}.get(stat)
    if exp is None:
        exp = (row.get("mu") or {}).get(stat)
    flags = " · ".join(x for x in (row.get("pos"), unit if unit not in (None, "-") else None) if x)
    return {"league": "nhl", "pid": row.get("pid"), "name": row.get("name") or "",
            "team": team or "", "opp": opp or "", "min": None, "status": row.get("status"),
            "tags": flags, "proj": exp, "dk": None, "usual": None, "line": line,
            "line_src": "DK" if pair else None, "side": "Over",
            "chance": chance, "fair": nc.fair_price(chance), "basis": basis, "model": model,
            "grade": gtxt, "overall": _ord(od) if od else "—",
            "sub": f"{team} vs {opp} · TOI {_n(ice.get('recent'))} min",
            "nums": [("Expected", _n(exp, 2)), ("Line", f"{line:g}"),
                     ("PP min", _n(pp.get('l5') if pp.get('l5') is not None else pp.get('season')))],
            "chips": chips(sk.get("log"), line, stat, opp_keys, sk.get(rate_f) if rate_f else None,
                           sk.get("gp")),
            "chip_games": chip_games(sk.get("log"), stat, opp_keys, sk.get("gp"))}


def _n(x, nd=1):
    return "—" if x is None else f"{x:.{nd}f}"


def _ord(n):
    if n is None:
        return "—"
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
