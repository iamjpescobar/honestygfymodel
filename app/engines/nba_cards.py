"""
NBA player cards (12-11) — NBA Props' "Cards" view: one card per player
with his face and team, the projection beside DraftKings' line and his
usual line, colored hit-rate chips (H2H / L5 / L10 / L20 / season) against
the card's line, and the chance + "worth it at" as one pill.

Izzy (12-11, after comparing with the HOF app): the site reads like a
spreadsheet — no faces, wide tables, everything the same weight. The data
is the site's own (nba_view rows); this module only lays it out.

The card's line is DraftKings' main line when the projection was pulled to
one (engines/line_pull), else his usual line (nba_view.his_line). At DK's
line the pill shows DraftKings' no-vig chance ("DK fair", our model's in
small print) — the book's chance beat ours there on the graded record; at
his usual line it shows our model's. A chip on fewer than 3 games is shown
but neutral. Hit
rates count REGULAR games only, side-aware (an under "hits" below the
line); a window with no games shows "—", never 0%.

Pure — no streamlit: card_data() builds the numbers, html() the markup,
CSS the shared style (injected once by the page).
"""
import math
from html import escape

WINDOWS = (("H2H", None), ("L5", 5), ("L10", 10), ("L20", 20), ("Season", None))
HEADSHOT = "https://a.espncdn.com/i/headshots/{league}/players/full/{pid}.png"
LOGO = "https://a.espncdn.com/i/teamlogos/{league}/500/{abbr}.png"
GOOD, MID = 0.60, 0.40          # chip / pill colors: 60%+ green, 40-60 amber, under 40 red
MIN_CHIP_GAMES = 3              # fewer games: shown, but neutral (one game proves nothing)


QUIET_STATUS = {"active", "healthy", "available", "probable", "-", "—"}


def hit_rate(values, line, side="Over"):
    """(share of games that cleared, games) or (None, 0) with no games."""
    vals = [v for v in values if v is not None]
    if not vals or line is None:
        return None, 0
    hits = sum(1 for v in vals if (v > line if side == "Over" else v < line))
    return hits / len(vals), len(vals)


def card_line(row, stat, his_line, alt_under=None):
    """(line, source): DraftKings' when the projection was pulled to it.
    12-30: with alt_under (overs only), the half-point line that far under
    his projection instead, source "ALT" — the line Izzy bets, and the one
    the tested hit-rate setup was measured at (filters_probe.py)."""
    if alt_under is not None:
        mu = (row.get("mu") or {}).get(stat)
        if mu is not None:
            return max(0.5, math.floor(float(mu) - float(alt_under)) + 0.5), "ALT"
        return None, None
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


HIT_WINDOWS = ("L5", "L10", "L20", "Season", "H2H")
HIT_MINS = (0.5, 0.6, 0.7, 0.8, 1.0)


# 12-30 (Izzy: "do that for every league"): the cards open on the setup
# that came closest to the price on 6,378 DK legs priced -200..-500
# (Nov-Dec, filters_probe.py):
# everything but a D matchup, L20 at 80%+. No filter: -3.9 points against
# the price; this setup: -1.5. D alone: -8.8. A and C hit alike, so the
# letter is not a ladder: only D is dropped.
TESTED_GRADES = ("A", "B", "C", "F")
TESTED_HIT = ("L20", 0.8)


def grade_keep(letter, chosen):
    """The grade filter. Nothing chosen keeps everyone. The tested setup
    (every letter but D) drops D only, so a player with no grade yet stays
    (missing is not a D). Any other choice keeps just those letters."""
    if not chosen:
        return True
    if set(chosen) == set(TESTED_GRADES):
        return letter != "D"
    return letter in chosen


def passes_hit_filter(chip_list, window, at_least):
    """12-26: the cards' hit-rate filter. True when the chip for `window`
    has at least MIN_CHIP_GAMES games and a rate >= at_least. No window
    (or "Any") keeps everyone; a missing chip or too few games is not a
    pass (missing is not zero, and it isn't a hit either)."""
    if not window or window == "Any":
        return True
    for lab, r, k in chip_list or []:
        if lab == window:
            return r is not None and k >= MIN_CHIP_GAMES and r >= at_least - 1e-9
    return False


def window_games(trend_vals, h2h_vals):
    """{window: [(game label, value), ...] newest first} — the games behind
    each chip (12-12: tap a chip to see them). Same games chips() counts."""
    reg = [(lb, v) for lb, v, t in trend_vals if t != "PRE" and v is not None]
    out = {"H2H": [(lb, v) for lb, v, _t in h2h_vals if v is not None][::-1]}
    for lab, n in WINDOWS:
        if lab != "H2H":
            out[lab] = (reg[-n:] if n else reg)[::-1]
    return out


def _cleared(v, line, side):
    return v > line if side == "Over" else v < line


def games_html(games, line, side, label):
    """The panel a chip opens: one row per game, newest first — his number
    as a bar against a mark at the line, and whether it cleared."""
    e = escape
    if not games or line is None:
        return ""
    top = max([abs(v) for _l, v in games] + [line]) * 1.15 or 1.0
    hits = sum(1 for _l, v in games if _cleared(v, line, side))
    rows = "".join(
        f'<div class="lc-g{" lc-g-hit" if _cleared(v, line, side) else ""}">'
        f'<span class="lc-g-l">{e(str(lb))}</span>'
        f'<span class="lc-g-bar"><i style="width:{max(0.0, min(100.0, 100 * v / top)):.1f}%"></i>'
        f'<u style="left:{100 * line / top:.1f}%"></u></span>'
        f'<b>{e(_num(v))}</b><em>{"✓" if _cleared(v, line, side) else "✗"}</em></div>'
        for lb, v in games)
    return (f'<div class="lc-g-panel"><div class="lc-g-head">{e(label)}: {side.lower()} '
            f'{line:g} in <b>{hits} of {len(games)}</b> · newest first · tap again to close</div>'
            f'{rows}</div>')


def fair_price(p):
    """American odds for a chance (the site's worth-it convention)."""
    if p is None or not 0 < p < 1:
        return None
    a = -100.0 * p / (1 - p) if p >= 0.5 else 100.0 * (1 - p) / p
    return f"{a:+.0f}"


def tone(p, games=None):
    if p is None or (games is not None and games < MIN_CHIP_GAMES):
        return "na"
    return "good" if p >= GOOD else ("mid" if p >= MID else "bad")


def dk_fair(row, stat, side):
    """DraftKings' no-vig chance for this side at its main line (12-11):
    on the graded record the book's chance beat ours at its own line, and
    with the projection pulled to that line our model's over sat a few
    points under 50% for everyone (overs there hit ~48.5%). None without
    both of DK's prices."""
    lp = (row.get("line_pull") or {}).get(stat) or {}
    o, u = lp.get("over"), lp.get("under")
    try:
        o, u = float(o), float(u)
    except (TypeError, ValueError):
        return None
    if -100 < o < 100 or -100 < u < 100:
        return None
    po = 100.0 / (o + 100.0) if o > 0 else -o / (-o + 100.0)
    pu = 100.0 / (u + 100.0) if u > 0 else -u / (-u + 100.0)
    p_over = po / (po + pu)
    return p_over if side == "Over" else 1.0 - p_over


def grade_letter(grade_text):
    """The base letter (A-F) of a "Def vs pos" text like "A- · +17% (...)",
    or None for "—"."""
    g = (grade_text or "").strip()
    return g[0] if g[:1] in ("A", "B", "C", "D", "F") else None


def grade_tone(letter):
    """Soft matchup for the side picked = good; the letter is already
    flipped for unders by nba_view.grade."""
    return {"A": "good", "B": "good", "C": "mid", "D": "bad", "F": "bad"}.get(letter, "na")


def card_data(row, stat, side, his_line, chance, fair, trend_vals, h2h_vals, tags="",
              grade_text="—", overall="—", alt_under=None):
    line, src = card_line(row, stat, his_line, alt_under if side == "Over" else None)
    dk = ((row.get("line_pull") or {}).get(stat) or {}).get("line")
    model = chance
    basis = "model"
    if src == "DK":
        f = dk_fair(row, stat, side)
        if f is not None:
            chance, fair, basis = f, fair_price(f), "dk"
    return {"pid": row.get("pid"), "name": row.get("name") or "", "team": row.get("team") or "",
            "opp": row.get("opp") or "", "min": row.get("min"), "status": row.get("status"),
            "tags": tags.strip(" ·"), "proj": (row.get("mu") or {}).get(stat),
            "dk": dk, "usual": his_line, "line": line, "line_src": src, "side": side,
            "chance": chance, "fair": fair, "basis": basis, "model": model,
            "grade": grade_text or "—", "overall": overall or "—",
            "chips": chips(trend_vals, h2h_vals, line, side) if line is not None else [],
            "chip_games": window_games(trend_vals, h2h_vals) if line is not None else {}}


def _num(x, nd=1):
    return "—" if x is None else (f"{x:.{nd}f}".rstrip("0").rstrip(".") if nd else f"{x:.0f}")


def html(c, stat_label):
    """One card's markup (all text escaped)."""
    e = escape
    lg = c.get("league") or "nba"      # 12-11: the NHL / NFL cards reuse this layout
    face = HEADSHOT.format(league=lg, pid=e(str(c["pid"] or "")))
    logo = LOGO.format(league=lg, abbr=e(str(c["team"]).lower()))
    nums = c.get("nums") or [("Proj", _num(c["proj"])), ("DK line", _num(c["dk"])),
                             ("His usual", _num(c["usual"]))]
    nums_html = "".join(f'<div><span>{e(k)}</span><b>{e(str(v))}</b></div>' for k, v in nums)
    # "Active" / "Healthy" is the normal case, not a flag (12-12: NFL cards
    # showed a yellow "Active" tag)
    status = (f'<span class="lc-c-status">{e(str(c["status"]))}</span>'
              if c.get("status") and str(c["status"]).strip().lower() not in QUIET_STATUS
              else "")
    tags = f'<span class="lc-c-tags">{e(c["tags"])}</span>' if c.get("tags") else ""
    # built outside the f-string: quotes nested inside an f-string are
    # Python 3.12+ only, and Render runs 3.11 (12-11 crash on NBA Props)
    sub = c.get("sub") or f'{c["team"]} vs {c["opp"]} · ~{_num(c["min"], 0)} min'
    side_word = "Over" if c["side"] == "Over" else "Under"
    bet = (f'{side_word} {_num(c["line"])} {e(stat_label)}' if c["line"] is not None
           else "No line")
    if c.get("bet_text"):
        bet = e(c["bet_text"])
    src = {"DK": ' <span class="lc-c-src">DK line</span>',
           "ALT": ' <span class="lc-c-src">alt line</span>'}.get(c["line_src"], "")
    ch = c["chance"]
    if c.get("pill_text"):
        # 12-11 (NFL): no book price to price against — the pill carries
        # the projection itself
        pill = (f'<div class="lc-c-pill lc-na"><em>{e(c.get("pill_label") or "Proj")}</em>'
                f'<b>{e(c["pill_text"])}</b><span>{e(c.get("pill_sub") or "")}</span></div>')
    elif ch is None:
        pill = '<div class="lc-c-pill lc-na"><b>—</b><span>no chance</span></div>'
    else:
        basis = ("DK fair" if c.get("basis") == "dk" else "our model")
        # 12-26: its own name — it used to reuse `sub` and overwrite the
        # "TEAM vs OPP · ~min" line, which then showed as escaped "<i>model x%</i>"
        model_note = (f'<i>model {100 * c["model"]:.0f}%</i>' if c.get("basis") == "dk"
                      and c.get("model") is not None else "")
        pill = (f'<div class="lc-c-pill lc-{tone(ch)}"><em>{basis}</em><b>{100 * ch:.0f}%</b>'
                f'<span>worth it at {e(c["fair"] or "—")}</span>{model_note}</div>')
    # 12-12: a chip with games behind it opens (a native <details>, no page
    # reload) into those games — date / opponent, his number against the
    # line, cleared or not
    chip_html = ""
    for lab, r, k in c["chips"]:
        val = "—" if r is None else f"{100 * r:.0f}%"
        gl = (c.get("chip_games") or {}).get(lab) or []
        panel = games_html(gl, c.get("line"), c.get("side") or "Over", lab) if k else ""
        if panel:
            chip_html += (f'<details class="lc-c-chipd"><summary class="lc-c-chip lc-{tone(r, k)}">'
                          f'<span>{e(lab)}</span><b>{val}</b><i>{k} g ▾</i></summary>'
                          f'{panel}</details>')
        else:
            chip_html += (f'<div class="lc-c-chip lc-{tone(r, k)}"><span>{e(lab)}</span>'
                          f'<b>{val}</b><i>{k} g</i></div>')
    return (
        f'<div class="lc-card">'
        f'<div class="lc-c-top">'
        f'<div class="lc-c-face"><img src="{face}" alt="" loading="lazy" '
        f'onerror="this.style.visibility=\'hidden\'"/>'
        f'<img class="lc-c-logo" src="{logo}" alt="" loading="lazy" '
        f'onerror="this.style.display=\'none\'"/></div>'
        f'<div class="lc-c-who"><div class="lc-c-name">{e(c["name"])}</div>'
        f'<div class="lc-c-bet">{bet}{src}</div>'
        f'<div class="lc-c-sub">{e(sub)}</div>'
        + (f'<div class="lc-c-flags">{status}{tags}</div>' if (status or tags) else "")
        + f'</div>{pill}</div>'
        f'<div class="lc-c-nums">{nums_html}</div>'
        + _grade_html(c)
        +
        f'<div class="lc-c-chips">{chip_html}</div>'
        f'</div>')


def _grade_html(c):
    """The matchup strip: the Def-vs-pos letter (colored for the side
    picked), its size / rank text, and the defense's overall rank — or a
    sport's own matchup line (c["strip"], NFL)."""
    if c.get("strip"):
        return f'<div class="lc-c-grade"><span>{escape(c["strip"])}</span></div>'
    g = c.get("grade") or "—"
    letter = grade_letter(g)
    if not letter:
        return ('<div class="lc-c-grade"><span class="lc-c-gl lc-na">—</span>'
                '<span>No matchup grade</span></div>')
    head, _sep, rest = g.partition(" · ")
    od = c.get("overall")
    return (f'<div class="lc-c-grade"><span class="lc-c-gl lc-{grade_tone(letter)}">'
            f'{escape(head)}</span><span>Def vs pos {escape(rest)}</span>'
            + (f'<span class="lc-c-od">Overall D {escape(str(od))}</span>' if od and od != "—"
               else "") + '</div>')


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
.lc-c-pill em{{font-size:.6rem;font-style:normal;text-transform:uppercase;letter-spacing:.06em;opacity:.75;}}
.lc-c-pill i{{font-size:.62rem;font-style:normal;opacity:.65;white-space:nowrap;}}
.lc-c-nums{{display:grid;grid-template-columns:repeat(auto-fit,minmax(70px,1fr));gap:8px;background:{c['bg']};
  border-radius:10px;padding:8px 10px;}}
.lc-c-nums div{{display:grid;justify-items:center;}}
.lc-c-nums span{{font-size:.68rem;color:{c['text_muted']};text-transform:uppercase;letter-spacing:.06em;}}
.lc-c-nums b{{font-size:1.05rem;color:{c['text']};font-variant-numeric:tabular-nums;}}
.lc-c-grade{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;font-size:.8rem;color:{c['text_muted']};}}
.lc-c-gl{{font-weight:800;font-size:.95rem;border-radius:6px;padding:1px 8px;min-width:30px;text-align:center;}}
.lc-c-od{{margin-left:auto;font-size:.74rem;}}
.lc-c-chips{{display:grid;grid-template-columns:repeat(auto-fit,minmax(54px,1fr));gap:6px;}}
.lc-c-chip{{display:grid;justify-items:center;border-radius:8px;padding:5px 2px;}}
.lc-c-chip span{{font-size:.66rem;opacity:.85;}}
.lc-c-chip b{{font-size:.95rem;font-variant-numeric:tabular-nums;}}
.lc-c-chip i{{font-size:.6rem;font-style:normal;opacity:.7;}}
.lc-c-chipd{{display:block;min-width:0;}}
.lc-c-chipd[open]{{grid-column:1/-1;order:99;}}
.lc-c-chipd summary{{cursor:pointer;list-style:none;}}
.lc-c-chipd summary::-webkit-details-marker{{display:none;}}
.lc-c-chipd[open] summary{{outline:2px solid {c['accent']};outline-offset:-2px;}}
.lc-g-panel{{margin-top:6px;background:{c['bg']};border:1px solid {c['border']};border-radius:10px;
  padding:8px 10px;max-height:300px;overflow-y:auto;}}
.lc-g-head{{font-size:.74rem;color:{c['text_muted']};margin-bottom:6px;}}
.lc-g-head b{{color:{c['text']};}}
.lc-g{{display:grid;grid-template-columns:92px 1fr 38px 16px;align-items:center;gap:8px;
  font-size:.78rem;color:{c['text_muted']};padding:2px 0;}}
.lc-g-l{{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}}
.lc-g b{{text-align:right;color:{c['text']};font-variant-numeric:tabular-nums;}}
.lc-g em{{font-style:normal;color:{c['text_faint']};}}
.lc-g-hit em{{color:{c['stat_high']};}}
.lc-g-bar{{position:relative;height:8px;background:{c['surface_raised']};border-radius:4px;}}
.lc-g-bar i{{position:absolute;left:0;top:0;bottom:0;border-radius:4px;background:{c['text_faint']};}}
.lc-g-hit .lc-g-bar i{{background:{c['stat_high']};}}
.lc-g-bar u{{position:absolute;top:-3px;width:2px;height:14px;background:{c['text']};}}
.lc-good{{background:{c['stat_high_dim']};color:{c['stat_high']};
  box-shadow:inset 0 0 0 1px {c['stat_high']}55;}}
.lc-mid{{background:{c['stat_mid_dim']};color:{c['stat_mid_text']};}}
.lc-bad{{background:transparent;border:1px solid {c['border']};color:{c['text_faint']};}}
.lc-na{{background:{c['surface_raised']};color:{c['text_muted']};}}
</style>"""
