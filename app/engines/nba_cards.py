"""
NBA player cards (12-11) — NBA Props' "Cards" view: one card per player
with his face and team, the projection beside DraftKings' line and his
usual line, colored hit-rate chips (H2H / L5 / L10 / L20 / season) against
the card's line, and the chance + "worth it at" as one pill.

Izzy (12-11, after comparing with the HOF app): the site reads like a
spreadsheet — no faces, wide tables, everything the same weight. The data
is the site's own (nba_view rows); this module only lays it out.

The card's line is DraftKings' main line when the projection was pulled to
one (engines/line_pull), else his usual line (nba_view.his_line). Hit
rates count REGULAR games only, side-aware (an under "hits" below the
line); a window with no games shows "—", never 0%.

Pure — no streamlit: card_data() builds the numbers, html() the markup,
CSS the shared style (injected once by the page).
"""
from html import escape

WINDOWS = (("H2H", None), ("L5", 5), ("L10", 10), ("L20", 20), ("Season", None))
HEADSHOT = "https://a.espncdn.com/i/headshots/nba/players/full/{pid}.png"
LOGO = "https://a.espncdn.com/i/teamlogos/nba/500/{abbr}.png"
GOOD, MID = 0.60, 0.40          # chip / pill colors: 60%+ green, 40-60 amber, under 40 red


def hit_rate(values, line, side="Over"):
    """(share of games that cleared, games) or (None, 0) with no games."""
    vals = [v for v in values if v is not None]
    if not vals or line is None:
        return None, 0
    hits = sum(1 for v in vals if (v > line if side == "Over" else v < line))
    return hits / len(vals), len(vals)


def card_line(row, stat, his_line):
    """(line, source): DraftKings' when the projection was pulled to it."""
    dk = ((row.get("line_pull") or {}).get(stat) or {}).get("line")
    if dk is not None:
        return float(dk), "DK"
    return (None, None) if his_line is None else (float(his_line), "usual")


def chips(trend_vals, h2h_vals, line, side="Over"):
    """[(label, rate or None, games)] for the five windows."""
    reg = [v for _l, v, t in trend_vals if t != "PRE"]
    out = []
    for lab, n in WINDOWS:
        if lab == "H2H":
            r, k = hit_rate([v for _l, v, _t in h2h_vals], line, side)
        else:
            r, k = hit_rate(reg[-n:] if n else reg, line, side)
        out.append((lab, r, k))
    return out


def tone(p):
    if p is None:
        return "na"
    return "good" if p >= GOOD else ("mid" if p >= MID else "bad")


def card_data(row, stat, side, his_line, chance, fair, trend_vals, h2h_vals, tags=""):
    line, src = card_line(row, stat, his_line)
    dk = ((row.get("line_pull") or {}).get(stat) or {}).get("line")
    return {"pid": row.get("pid"), "name": row.get("name") or "", "team": row.get("team") or "",
            "opp": row.get("opp") or "", "min": row.get("min"), "status": row.get("status"),
            "tags": tags.strip(" ·"), "proj": (row.get("mu") or {}).get(stat),
            "dk": dk, "usual": his_line, "line": line, "line_src": src, "side": side,
            "chance": chance, "fair": fair,
            "chips": chips(trend_vals, h2h_vals, line, side) if line is not None else []}


def _num(x, nd=1):
    return "—" if x is None else (f"{x:.{nd}f}".rstrip("0").rstrip(".") if nd else f"{x:.0f}")


def html(c, stat_label):
    """One card's markup (all text escaped)."""
    e = escape
    face = HEADSHOT.format(pid=e(str(c["pid"] or "")))
    logo = LOGO.format(abbr=e(str(c["team"]).lower()))
    status = (f'<span class="lc-c-status">{e(str(c["status"]))}</span>' if c.get("status")
              else "")
    tags = f'<span class="lc-c-tags">{e(c["tags"])}</span>' if c.get("tags") else ""
    side_word = "Over" if c["side"] == "Over" else "Under"
    bet = (f'{side_word} {_num(c["line"])} {e(stat_label)}' if c["line"] is not None
           else "No line")
    src = ' <span class="lc-c-src">DK line</span>' if c["line_src"] == "DK" else ""
    ch = c["chance"]
    pill = (f'<div class="lc-c-pill lc-{tone(ch)}"><b>{100 * ch:.0f}%</b>'
            f'<span>worth it at {e(c["fair"] or "—")}</span></div>' if ch is not None
            else '<div class="lc-c-pill lc-na"><b>—</b><span>no chance</span></div>')
    chip_html = "".join(
        f'<div class="lc-c-chip lc-{tone(r)}"><span>{e(lab)}</span>'
        f'<b>{"—" if r is None else f"{100 * r:.0f}%"}</b>'
        f'<i>{k} g</i></div>' for lab, r, k in c["chips"])
    return (
        f'<div class="lc-card">'
        f'<div class="lc-c-top">'
        f'<div class="lc-c-face"><img src="{face}" alt="" loading="lazy" '
        f'onerror="this.style.visibility=\'hidden\'"/>'
        f'<img class="lc-c-logo" src="{logo}" alt="" loading="lazy" '
        f'onerror="this.style.display=\'none\'"/></div>'
        f'<div class="lc-c-who"><div class="lc-c-name">{e(c["name"])}</div>'
        f'<div class="lc-c-bet">{bet}{src}</div>'
        f'<div class="lc-c-sub">{e(c["team"])} vs {e(c["opp"])} · ~{_num(c["min"], 0)} min</div>'
        + (f'<div class="lc-c-flags">{status}{tags}</div>' if (status or tags) else "")
        + f'</div>{pill}</div>'
        f'<div class="lc-c-nums"><div><span>Proj</span><b>{_num(c["proj"])}</b></div>'
        f'<div><span>DK line</span><b>{_num(c["dk"])}</b></div>'
        f'<div><span>His usual</span><b>{_num(c["usual"])}</b></div></div>'
        f'<div class="lc-c-chips">{chip_html}</div>'
        f'</div>')


def css(color):
    """The cards' style from the site palette (styles.kc_theme.COLOR)."""
    c = color
    return f"""<style>
.lc-cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px;}}
.lc-card{{background:{c['surface']};border:1px solid {c['border']};border-radius:14px;
  padding:14px;display:grid;gap:12px;min-width:0;}}
.lc-c-top{{display:grid;grid-template-columns:56px minmax(0,1fr) auto;gap:12px;align-items:center;}}
.lc-c-face{{position:relative;width:56px;height:56px;border-radius:50%;
  background:{c['surface_raised']};overflow:visible;}}
.lc-c-face img:first-child{{width:56px;height:56px;border-radius:50%;object-fit:cover;}}
.lc-c-logo{{position:absolute;right:-4px;bottom:-4px;width:24px;height:24px;
  background:{c['bg']};border-radius:50%;padding:2px;border:1px solid {c['border']};}}
.lc-c-who{{min-width:0;}}
.lc-c-name{{font-weight:700;font-size:1.02rem;color:{c['text']};white-space:nowrap;
  overflow:hidden;text-overflow:ellipsis;}}
.lc-c-flags{{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px;}}
.lc-c-tags{{color:{c['accent']};font-size:.68rem;font-weight:700;border:1px solid {c['accent_border']};
  border-radius:4px;padding:0 5px;}}
.lc-c-status{{color:{c['warn']};font-size:.68rem;font-weight:700;border:1px solid {c['warn_border']};
  border-radius:4px;padding:0 5px;}}
.lc-c-bet{{color:{c['text']};font-size:.9rem;margin-top:2px;}}
.lc-c-src{{font-size:.66rem;color:{c['text_muted']};border:1px solid {c['border']};
  border-radius:4px;padding:0 4px;margin-left:4px;white-space:nowrap;}}
.lc-c-sub{{color:{c['text_muted']};font-size:.78rem;margin-top:2px;}}
.lc-c-pill{{display:grid;justify-items:center;padding:6px 10px;border-radius:10px;min-width:84px;}}
.lc-c-pill b{{font-size:1.25rem;line-height:1.1;}}
.lc-c-pill span{{font-size:.68rem;opacity:.9;white-space:nowrap;}}
.lc-c-nums{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;background:{c['bg']};
  border-radius:10px;padding:8px 10px;}}
.lc-c-nums div{{display:grid;justify-items:center;}}
.lc-c-nums span{{font-size:.68rem;color:{c['text_muted']};text-transform:uppercase;letter-spacing:.06em;}}
.lc-c-nums b{{font-size:1.05rem;color:{c['text']};font-variant-numeric:tabular-nums;}}
.lc-c-chips{{display:grid;grid-template-columns:repeat(5,1fr);gap:6px;}}
.lc-c-chip{{display:grid;justify-items:center;border-radius:8px;padding:5px 2px;}}
.lc-c-chip span{{font-size:.66rem;opacity:.85;}}
.lc-c-chip b{{font-size:.95rem;font-variant-numeric:tabular-nums;}}
.lc-c-chip i{{font-size:.6rem;font-style:normal;opacity:.7;}}
.lc-good{{background:{c['stat_high_dim']};color:{c['stat_high']};
  box-shadow:inset 0 0 0 1px {c['stat_high']}55;}}
.lc-mid{{background:{c['stat_mid_dim']};color:{c['stat_mid_text']};}}
.lc-bad{{background:transparent;border:1px solid {c['border']};color:{c['text_faint']};}}
.lc-na{{background:{c['surface_raised']};color:{c['text_muted']};}}
</style>"""
