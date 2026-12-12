"""
NFL player cards (12-11) — the shared card layout (engines/nba_cards) for
NFL Projections: face and team, the projection for the market picked, his
season average, the matchup multiplier and team implied points, and
hit-rate chips from his own game log.

There is no book price in the free feed for NFL props, so the pill carries
the projection itself (and, for Anytime TD, the chance and its fair
price). Chips count how often he cleared the half-point line nearest his
projection — last 3, last 5, the season, and vs tonight's opponent — from
his game log; markets the log does not carry (carries, attempts,
completions) show "—", never a guess. Fewer than 3 games: neutral.

Pure — no streamlit.
"""
import math

from engines import nba_cards as nc

# market -> how to read one log game (None: the log does not carry it)
LOG = {"Rushing yards": lambda g: g.get("rush_yds"),
       "Receiving yards": lambda g: g.get("rec_yds"),
       "Receptions": lambda g: g.get("rec"),
       "Targets": lambda g: g.get("tgt"),
       "Passing yards": lambda g: g.get("pass_yds"),
       "Rush + rec yards": lambda g: (None if g.get("rush_yds") is None and g.get("rec_yds") is None
                                      else (g.get("rush_yds") or 0) + (g.get("rec_yds") or 0)),
       "Anytime TD": lambda g: g.get("td")}


def line_near(proj):
    """The half-point line nearest the projection (68.3 -> 68.5)."""
    if proj is None:
        return None
    return math.floor(proj) + 0.5


def chips(log, market, line, opp_keys):
    """opp_keys: names tonight's opponent may appear under in the log
    (the log stores the full display name, the row the abbreviation)."""
    read = LOG.get(market)
    if read is None or line is None:
        return [(lab, None, 0) for lab in ("L3", "L5", "Season", "H2H")]
    vals = [read(g) for g in (log or [])]
    vals = [v for v in vals if v is not None]
    h2h = [read(g) for g in (log or []) if str(g.get("opp")) in opp_keys and read(g) is not None]
    out = []
    for lab, n in (("L3", 3), ("L5", 5), ("Season", None)):
        r, k = nc.hit_rate(vals[-n:] if n else vals, line)
        out.append((lab, r, k))
    r, k = nc.hit_rate(h2h, line)
    out.append(("H2H", r, k))
    return out


def chip_games(log, market, opp_keys):
    """{window: [(label, value)] newest first} — the games behind each chip."""
    read = LOG.get(market)
    if read is None:
        return {}
    gs = [(g, read(g)) for g in (log or [])]
    gs = [(g, v) for g, v in gs if v is not None]
    lab = (lambda g: f"Wk {g.get('week')} {str(g.get('opp') or '').split(' ')[-1]}".strip())
    out = {"L3": [(lab(g), v) for g, v in gs[-3:]][::-1],
           "L5": [(lab(g), v) for g, v in gs[-5:]][::-1],
           "Season": [(lab(g), v) for g, v in gs][::-1],
           "H2H": [(lab(g), v) for g, v in gs if str(g.get("opp")) in opp_keys][::-1]}
    return out


def card(row, market, unit=""):
    p = row.get("_p") or {}
    proj = row.get("Proj")
    td = market == "Anytime TD"
    line = 0.5 if td else line_near(proj)
    read = LOG.get(market)
    vals = [v for v in ((read(g) for g in p.get("log") or []) if read else []) if v is not None]
    avg = sum(vals) / len(vals) if vals else None
    chance = (proj / 100.0) if td and proj is not None else None
    mx = row.get("Matchup")
    strip = " · ".join(x for x in (
        f"Matchup ×{mx:.2f} vs {row.get('Opp')}" if mx is not None else None,
        f"team implied {row['Implied pts']:g} pts" if row.get("Implied pts") is not None else None,
        f"TD sample {row['TD sample']}" if td and row.get("TD sample") else None) if x)
    return {"league": "nfl", "pid": p.get("pid"), "name": row.get("Player") or "",
            "team": row.get("Team") or "", "opp": row.get("Opp") or "", "min": None,
            "status": row.get("Status") or None, "tags": row.get("Pos") or "",
            "proj": proj, "dk": None, "usual": None, "line": line, "line_src": None,
            "side": "Over", "chance": chance,
            "bet_text": ("Anytime touchdown" if td else
                         (f"{market} · chips at {line:g}" if line is not None else market)), "fair": nc.fair_price(chance), "basis": "model",
            "model": None,
            "pill_text": (f"{proj:.0f}%" if td and proj is not None else
                          (f"{proj:.1f}" if proj is not None else "—")),
            "pill_label": "Anytime TD" if td else f"Proj {market.lower()}",
            "pill_sub": (f"worth it at {nc.fair_price(chance)}" if chance and 0 < chance < 1
                         else f"{row.get('GP') or 0:.0f} games"),
            "sub": f"{row.get('Team')} vs {row.get('Opp')} · {row.get('_window') or ''}".rstrip(" ·"),
            "nums": [("Proj", "—" if proj is None else (f"{proj:.0f}%" if td else f"{proj:.1f}")),
                     ("Season avg", "—" if avg is None else
                      (f"{100 * sum(1 for v in vals if v >= 1) / len(vals):.0f}% scored" if td
                       else f"{avg:.1f}")),
                     ("GP", f"{row.get('GP') or 0:.0f}")],
            "strip": strip or "No matchup sample yet",
            "chips": chips(p.get("log"), market, line,
                           {x for x in (row.get("_opp_name"), row.get("Opp")) if x}),
            "chip_games": chip_games(p.get("log"), market,
                                     {x for x in (row.get("_opp_name"), row.get("Opp")) if x})}
