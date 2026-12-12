"""
Bet Finder verdict cards (12-12, visual pass #3) — every price you typed,
judged, as a card instead of a table row: the call in big letters, your
price against the worth-it price, the edge, and a bar showing our chance
against the chance your price needs. The full table stays below for every
column.

The card adds no number: each value is the judged row's own (bet_finder
.judge + the page's row), so the card and the table always agree.

Pure — no streamlit. html() escapes everything it prints.
"""
from html import escape


def _pct(x):
    return "—" if x is None else f"{100 * x:.1f}%"


def _amer(x):
    if x is None:
        return "—"
    x = int(round(x))
    return f"+{x}" if x > 0 else str(x)


def bar(chance, needs):
    """(fill %, marker %) for the chance bar, both clamped to 0-100, or None
    when either number is missing."""
    if chance is None or needs is None:
        return None
    c = max(0.0, min(1.0, chance))
    n = max(0.0, min(1.0, needs))
    return round(100 * c, 1), round(100 * n, 1)


BASIS_NOTE = {"dk_fair": "priced at DraftKings' fair chance",
              "anchored": "anchored to DraftKings"}


def card_html(r, what, tier_style):
    """One judged row -> a card. what = the market label ("Points")."""
    e = escape
    lab, fg, bg = tier_style.get(r["tier"], tier_style["none"])
    lab = "SKIP" if r["tier"] == "none" else lab
    side = r.get("side") or ""
    line = r.get("line")
    bet = f"{side} {line:g} {what}" if line is not None and side else (r.get("line_label") or what)
    b = bar(r.get("chance"), r.get("break_even"))
    ahead = b is not None and b[0] >= b[1]
    bar_html = ""
    if b:
        # ahead = our chance clears what the price needs; painted in the
        # CALL's colour, so a CHECK never wears a bet colour
        tint = f"background:{fg};" if ahead else ""
        bar_html = (f'<div class="vc-bar"><div class="vc-fill{" vc-ahead" if ahead else ""}" '
                    f'style="width:{b[0]}%;{tint}"></div><div class="vc-need" style="left:{b[1]}%"></div>'
                    f'</div><div class="vc-barlab"><span>Our chance <b>{e(_pct(r.get("chance")))}'
                    f'</b></span><span>Your price needs <b>{e(_pct(r.get("break_even")))}</b>'
                    f'</span></div>')
    edge = r.get("edge")
    foot = []
    if r.get("grade") and r["grade"] != "—":
        foot.append(f"Def vs pos {r['grade']}")
    if r.get("book") is not None:
        foot.append(f"Book says {_pct(r['book'])}")
    if r.get("ours") is not None:
        foot.append(f"Our model {_pct(r['ours'])}")
    if r.get("stake"):
        foot.append(f"Stake ${r['stake']:.2f}")
    if BASIS_NOTE.get(r.get("basis")):
        foot.append(BASIS_NOTE[r["basis"]])
    guard = (f'<div class="vc-guard">{e(r["guard"])}</div>' if r.get("guard") else "")
    return (f'<div class="vc-card" style="border-left-color:{fg};">'
            f'<div class="vc-top"><span class="vc-call" style="color:{fg};'
            f'background:{bg or "transparent"};border-color:{fg};">{e(lab)}</span>'
            f'<div class="vc-who"><div class="vc-name">{e(r.get("name") or "")}</div>'
            f'<div class="vc-bet">{e(bet)}</div></div></div>'
            f'<div class="vc-nums"><div><span>Your price</span><b>{e(_amer(r.get("price")))}</b></div>'
            f'<div><span>Worth it at</span><b>{e(_amer(r.get("worth")))}</b></div>'
            f'<div><span>Edge</span><b style="color:{fg};">'
            f'{"—" if edge is None else e(f"{100 * edge:+.1f} pts")}</b></div></div>'
            f'{bar_html}'
            + (f'<div class="vc-foot">{e(" · ".join(foot))}</div>' if foot else "")
            + f'{guard}</div>')


def html(res, what, tier_style):
    return '<div class="vc-grid">' + "".join(card_html(r, what, tier_style) for r in res) + "</div>"


def css(c):
    return f"""<style>
.vc-grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px;margin:6px 0 10px;}}
.vc-card{{background:{c['surface']};border:1px solid {c['border']};border-left:5px solid;border-radius:12px;padding:12px 14px;}}
.vc-top{{display:flex;align-items:center;gap:12px;}}
.vc-call{{font-weight:900;font-size:.95rem;letter-spacing:.06em;padding:6px 10px;border:1px solid;border-radius:8px;min-width:64px;text-align:center;}}
.vc-name{{font-weight:800;color:{c['text']};font-size:1rem;line-height:1.2;}}
.vc-bet{{color:{c['text_muted']};font-size:.85rem;}}
.vc-nums{{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin:10px 0 8px;background:{c['bg']};border-radius:8px;padding:8px;text-align:center;}}
.vc-nums span{{display:block;font-size:.66rem;letter-spacing:.06em;text-transform:uppercase;color:{c['text_faint']};}}
.vc-nums b{{font-size:1.05rem;color:{c['text']};}}
.vc-bar{{position:relative;height:8px;background:{c['surface_raised']};border-radius:4px;overflow:visible;}}
.vc-fill{{height:8px;border-radius:4px;background:{c['text_faint']};}}
.vc-fill.vc-ahead{{background:{c['stat_high']};}}
.vc-need{{position:absolute;top:-4px;width:2px;height:16px;background:{c['text']};}}
.vc-barlab{{display:flex;justify-content:space-between;font-size:.72rem;color:{c['text_muted']};margin-top:5px;}}
.vc-barlab b{{color:{c['text']};}}
.vc-foot{{font-size:.72rem;color:{c['text_faint']};margin-top:8px;}}
.vc-guard{{font-size:.72rem;color:{c['warn']};margin-top:6px;}}
</style>"""
