"""
Tonight's slate on Home (12-12, visual pass #4) — every NBA and NHL game
tonight and this week's NFL games, one tile each: logos, the time, the
model's win chance as a split bar, its projected score, and the market's
chance beside it when the book has posted a moneyline.

WHAT IT DOES NOT SAY. No "pick", no "lean", no edge colour: the game
models for these three leagues have not beaten the market on the graded
record (NHL's market weight is 0, NFL's game model has had no picks since
October), so a tile showing which side "we like" would be a false STRONG.
It shows the numbers every game page already prints, and nothing new.

Reads only what the nightly already published (rule 5 on Home: no
network). Pure — no streamlit; the view passes the games in.
"""
from html import escape

LOGO = "https://a.espncdn.com/i/teamlogos/{league}/500/{abbr}.png"
LIVE = {"in progress", "live", "in", "halftime"}


def _abbr(g, side):
    return str(g.get(f"{side}_abbr") or g.get(side) or "?")


def tile(league, g):
    """One game -> the tile's numbers, or None for a game already final."""
    st = str(g.get("status") or "").lower()
    if st == "final" or g.get("game_type") == "preseason":
        return None
    pj = g.get("model") or {}
    ph = pj.get("p_home")
    mh = pj.get("market_home")
    when = (g.get("time_et") or g.get("kick_time_et") or "")
    if league == "nfl" and g.get("window"):
        when = g["window"]
    return {"league": league, "away": _abbr(g, "away"), "home": _abbr(g, "home"),
            "when": when, "live": st in LIVE, "detail": g.get("detail") if st in LIVE else "",
            "p_home": ph, "p_away": None if ph is None else 1 - ph,
            "score": ((pj.get("away_score"), pj.get("home_score"))
                      if pj.get("home_score") is not None else None),
            "total": pj.get("total"),
            "market_home": mh, "sort": g.get("kickoff_et") or g.get("date") or ""}


def tiles(league, games):
    out = [t for t in (tile(league, g) for g in games or []) if t]
    return out


def _pct(x):
    return "—" if x is None else f"{100 * x:.0f}%"


def tile_html(t):
    e = escape
    lg = e(t["league"])
    logo = (lambda a: f'<img src="{LOGO.format(league=lg, abbr=e(a.lower()))}" alt="" '
                      f'onerror="this.style.visibility=\'hidden\'"/>')
    ph = t["p_home"]
    bar = ""
    if ph is not None:
        a = round(100 * (1 - ph), 1)
        bar = (f'<div class="sh-bar"><div class="sh-a" style="width:{a}%"></div>'
               f'<div class="sh-h" style="width:{100 - a}%"></div></div>')
    proj = ""
    if t["score"]:
        sa, sh = t["score"]
        fmt = (lambda v: f"{v:.1f}") if t["league"] in ("nba", "nfl") else (lambda v: f"{v:.2f}")
        proj = f'Proj {e(fmt(sa))}–{e(fmt(sh))}'
        if t["total"] is not None:
            proj += f' · total {e(fmt(t["total"]))}'
    mkt = ""
    if t["market_home"] is not None:
        mkt = f'Market {_pct(1 - t["market_home"])} / {_pct(t["market_home"])}'
    when = (f'<span class="sh-live">LIVE{(" · " + e(str(t["detail"]))) if t["detail"] else ""}'
            f'</span>' if t["live"] else e(str(t["when"])))
    return (f'<div class="sh-tile"><div class="sh-when">{when}</div>'
            f'<div class="sh-teams"><div class="sh-team">{logo(t["away"])}<b>{e(t["away"])}</b>'
            f'<span>{_pct(t["p_away"])}</span></div><div class="sh-at">@</div>'
            f'<div class="sh-team sh-right"><span>{_pct(ph)}</span><b>{e(t["home"])}</b>'
            f'{logo(t["home"])}</div></div>{bar}'
            + (f'<div class="sh-sub">{proj}</div>' if proj else "")
            + (f'<div class="sh-sub">{mkt}</div>' if mkt else "")
            + "</div>")


def section_html(title, ts, empty_note):
    body = ('<div class="sh-grid">' + "".join(tile_html(t) for t in ts) + "</div>" if ts
            else f'<div class="sh-empty">{escape(empty_note)}</div>')
    n = f' <span class="sh-n">{len(ts)} game{"s" if len(ts) != 1 else ""}</span>' if ts else ""
    return f'<div class="sh-sec"><div class="sh-title">{escape(title)}{n}</div>{body}</div>'


def css(c):
    return f"""<style>
.sh-sec{{margin:4px 0 14px;}}
.sh-title{{font-weight:800;color:{c['text']};font-size:1rem;margin-bottom:8px;letter-spacing:.02em;}}
.sh-n{{color:{c['text_faint']};font-weight:600;font-size:.8rem;margin-left:6px;}}
.sh-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px;}}
.sh-tile{{background:{c['surface']};border:1px solid {c['border']};border-radius:12px;padding:10px 12px;}}
.sh-when{{font-size:.7rem;color:{c['text_faint']};letter-spacing:.05em;text-transform:uppercase;margin-bottom:6px;}}
.sh-live{{color:{c['warn']};font-weight:800;}}
.sh-teams{{display:flex;align-items:center;justify-content:space-between;gap:6px;}}
.sh-team{{display:flex;align-items:center;gap:6px;}}
.sh-team img{{width:26px;height:26px;object-fit:contain;}}
.sh-team b{{color:{c['text']};font-size:.95rem;}}
.sh-team span{{color:{c['text_muted']};font-size:.8rem;font-weight:700;}}
.sh-at{{color:{c['text_faint']};font-size:.75rem;}}
.sh-bar{{display:flex;height:6px;border-radius:3px;overflow:hidden;margin:8px 0 6px;background:{c['surface_raised']};}}
.sh-a{{background:{c['text_faint']};}}
.sh-h{{background:{c['accent']};}}
.sh-sub{{font-size:.72rem;color:{c['text_muted']};}}
.sh-empty{{font-size:.85rem;color:{c['text_faint']};}}
</style>"""
