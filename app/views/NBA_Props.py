"""NBA Props (10-20) — every player on the slate for one stat: projected
minutes and mean, his usual line, the chance over it (delivered on last
season's unseen games), what it's worth, your book's price -> BET /
CHECK / SKIP through the site's one guard, and his trend chart.
Reads engines/nba_view; fits nothing.
"""
import pandas as pd
import streamlit as st

from styles.kc_theme import COLOR, card, footer, page_header
from engines import availability as av
from engines import bet_finder as bf
from engines import live_injuries as _li
from engines import model_math as mm
from engines import model_view as mv
from engines import nba_model as nm
from engines import nba_view as nv
from engines.live_sync import sync_latest_button

page_header("NBA Props", "Projections, his line, the chance — type your price",
            eyebrow="NBA", align="left")
sync_latest_button(key="sync_nba_props", include_data_package=True)
games, model, _pget = nv.load()
_li.render_note("nba")
if not games or not model:
    st.info("No NBA projections yet — they appear after the nightly build, once the "
            "NBA prior season workflow has run.")
    footer()
    st.stop()

_stk = mv.staking_controls("nba_props")
ss = st.session_state
ver = nv.verdicts(model)

c1, c2, c3 = st.columns(3)
from engines import game_times as _gt          # 01-01: start times in the picker
labels = _gt.by_start(sorted({f"{g.get('away_abbr')} @ {g.get('home_abbr')}" for g in games}), games)
_tm = _gt.times(games)
from engines import nba_blowout as _nb          # 01-01: blowout risk on P+R / PRA overs
_spreads = _nb.team_spreads(games)
gsel = c1.selectbox("Game", ["All games"] + labels, key="nbap_game",
                    format_func=lambda x: _gt.show(x, _tm))
_stats = [(s_, l_) for s_, l_ in nm.PAGE_STATS if s_ in nm.LABEL and (
    s_ != "q1pts" or ((model or {}).get("test") or {}).get("q1pts"))]
slab = c2.selectbox("Stat", [lab for _s, lab in _stats], key="nbap_stat")
stat = next(s for s, lab in _stats if lab == slab)
side = c3.segmented_control("Side", ["Over", "Under"], default="Over", key="nbap_side") or "Over"

rows = [r for r in nv.all_props(games) if gsel == "All games" or r["game"] == gsel]
rows = [r for r in rows if not av.is_out(r.get("status"))]
rows.sort(key=lambda r: -((r.get("mu") or {}).get(stat) or 0))
rows = rows[:60]

# 12-11: player cards (engines/nba_cards) — faces, the projection beside
# DraftKings' line and his usual line, colored hit-rate chips, the chance
# pill. The table (where prices are typed) is one tap away.
from engines import nba_cards as _cards  # noqa: E402

v1, v2, v3 = st.columns([1, 2, 1])
view = v1.segmented_control("View", ["Cards", "Table"], default="Cards",
                            key="nbap_view") or "Cards"
if view == "Cards":
    # 12-11: filter the cards by the matchup letter (for the side picked)
    # and choose how many to show — the Game box above filters by game;
    # all three on one line so the first cards show without scrolling
    _gsel = v2.multiselect("Matchup grade", ["A", "B", "C", "D", "F"],
                           default=list(_cards.TESTED_GRADES),
                           placeholder="All grades", key="nbap_grade_f")
    _howmany = v3.selectbox("Show", ["Top 30", "Top 60", "Everyone"], index=2,
                            key="nbap_count")
    _crows = [r for r in nv.all_props(games) if gsel == "All games" or r["game"] == gsel]
    _crows = [r for r in _crows if not av.is_out(r.get("status"))]
    _crows.sort(key=lambda r: -((r.get("mu") or {}).get(stat) or 0))
    if _gsel:
        _crows = [r for r in _crows
                  if _cards.grade_keep(_cards.grade_letter(nv.grade(r, stat, side)), _gsel)]
    # 12-26: filter by a hit-rate chip (how often he cleared tonight's
    # card line in that window, the same number the chip shows)
    h1, h2, _h3 = st.columns([1, 1, 2])
    # 12-30: the cards' line — the alt line (his projection minus the
    # alt-line helper's cushion, 3.5 for points) is how Izzy bets and where
    # the tested setup was measured; DK's line is one tap away. Overs only.
    from engines import nba_alt_lines as _al0
    _can_alt = side == "Over" and stat in _al0.DEFAULT_UNDER
    _cl = _h3.segmented_control("Card line", ["Alt line", "DK line"], default="Alt line",
                                key="nbap_card_line", disabled=not _can_alt) or "Alt line"
    _alt_u = (float(ss.get(f"nbap_alt_u_{stat}", _al0.DEFAULT_UNDER[stat]))
              if _can_alt and _cl == "Alt line" else None)
    _hopts = ("Any",) + _cards.HIT_WINDOWS
    _hwin = h1.selectbox("Hit rate window", _hopts, index=_hopts.index(_cards.TESTED_HIT[0]),
                         key="nbap_hr_win")
    _hmin = h2.selectbox("At least", _cards.HIT_MINS,
                         index=_cards.HIT_MINS.index(_cards.TESTED_HIT[1]), key="nbap_hr_min",
                         format_func=lambda x: f"{100 * x:.0f}%", disabled=_hwin == "Any")
    if _hwin != "Any":
        def _hit_ok(r):
            _ln0 = _cards.card_line(r, stat, nv.his_line(r, stat), _alt_u)[0]
            if _ln0 is None:
                return False
            return _cards.passes_hit_filter(
                _cards.chips(nv.trend_values(r, stat), nv.h2h_values(r, stat), _ln0, side),
                _hwin, _hmin)
        _crows = [r for r in _crows if _hit_ok(r)]
    _cap = {"Top 30": 30, "Top 60": 60}.get(_howmany)
    _shown_rows = _crows[:_cap] if _cap else _crows
    _tested = (set(_gsel or ()) == set(_cards.TESTED_GRADES)
               and (_hwin, _hmin) == _cards.TESTED_HIT)
    if not _shown_rows:
        st.info("No players match these filters."
                + (" On a small slate, try Hit rate window L10 at 70%." if _tested else ""))
    elif _tested and _alt_u is not None:
        st.caption(f"Tested setup: no D matchups, cleared the alt line ({_alt_u:g} under his "
                   "projection) in 80%+ of his last 20 — the closest to the price on 6,378 "
                   "graded legs.")
    _html = []
    for r in _shown_rows:
        _hl = nv.his_line(r, stat)
        _ln, _src = _cards.card_line(r, stat, _hl, _alt_u)
        _ch = nv.chance(r, stat, _ln, model, side)[0] if (model and _ln is not None) else None
        _fair = (mm.fmt_american(mm.fair_american(_ch)) if _ch is not None and 0 < _ch < 1
                 else None)
        _html.append(_cards.html(_cards.card_data(
            r, stat, side, _hl, _ch, _fair, nv.trend_values(r, stat), nv.h2h_values(r, stat),
            nv.tags(r) + _nb.tag(r, stat, side, _spreads), nv.grade(r, stat, side),
            nv.overall(r, stat), alt_under=_alt_u), slab))
    st.markdown(_cards.css(COLOR) + f'<div class="lc-cards">{"".join(_html)}</div>',
                unsafe_allow_html=True)
    st.caption(f"{len(_shown_rows)} of {len(_crows)} players, highest projection first (ruled-out "
               f"players left out). "
               + (f"Line = the alt line, {_alt_u:g} under his projection (tagged alt line; change "
                  f"the cushion with the alt-line helper's slider below) — the pill is our model's "
                  f"chance there. "
                  if _alt_u is not None else "")
               + f"Otherwise line = DraftKings' when posted (tagged DK line), else his usual line. At DK's "
               f"line the pill is DraftKings' fair chance (the vig taken out) — the book has beaten "
               f"our model there — with our model's in small print; beat its worth-it price at "
               f"your book. Chips = "
               f"how often he went {side.lower()} it: vs tonight's opponent, last 5 / 10 / 20 and "
               f"all season (regular games). Switch to Table to type your book's prices.")
    if any(_nb.at_risk(r, stat, side, _spreads) for r in _shown_rows):
        st.warning("⚠ " + _nb.NOTE)

def _reliability_panel(league):
    """12-23 (engines/reliability): how the site's chances have come out on
    the graded record — built nightly into data/props/reliability.json."""
    from engines import reliability as _rl
    from engines import slate_guard as _sgd
    _rel = ((_rl.load([_sgd._PUBLISHED, _sgd._REPO]) or {}).get("leagues") or {}).get(league)
    if _rel:
        with st.expander("How reliable are these chances?", expanded=False):
            st.markdown(_rl.css(COLOR) + _rl.html(_rel, league), unsafe_allow_html=True)


_reliability_panel("nba")

with (card("nbap_board") if view == "Table" else
      st.expander("Full table — type your book's prices here", expanded=False)):
    st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">{slab} — '
                f'{len(rows)} players · tested: {mv.trust_label(ver.get(stat))}</div>',
                unsafe_allow_html=True)
    base = pd.DataFrame([{
        "Player": r["name"] + (f" ⚠ {r['status']}" if av.maybe_label(r.get("status")) else "")
        + nv.tags(r) + _nb.tag(r, stat, side, _spreads),
        "Team": r["team"], "Def vs pos": nv.grade(r, stat, side),
        "Overall D": nv.overall(r, stat), "Min": round(r["min"]),
        "Proj": round(r["mu"][stat], 1),
        # 12-11: DraftKings' main line where it has one (the line the
        # projection was pulled toward, engines/line_pull), else "—"
        "DK line": nv.dk_line(r, stat),
        "Line": nv.his_line(r, stat), "Your price": None} for r in rows])
    ed = st.data_editor(base, key=f"nbap_ed_{gsel}_{stat}", hide_index=True, width="stretch",
                        disabled=["Player", "Team", "Def vs pos", "Overall D", "Min", "Proj",
                                  "DK line"],
                        column_config={
                            "Line": st.column_config.NumberColumn(
                                help="Starts at his last-10 average set at the half point (how "
                                     "books hang a line). Change it to your book's line.",
                                step=0.5, format="%.1f"),
                            "Your price": st.column_config.NumberColumn(
                                help="Your book's price for this side, e.g. -115.", step=5,
                                format="%d")})
    out, res = [], []
    for i, r in enumerate(rows):
        line = ed.at[i, "Line"]
        if line is None or pd.isna(line):
            continue
        ch, raw, sup = nv.chance(r, stat, float(line), model, side)
        if ch is None:
            continue
        out.append(dict(r, line=float(line), chance=ch, raw=raw, support=sup))
        j = bf.judge(ch, ed.at[i, "Your price"], _stk, None, sup)
        if j:
            res.append(dict(out[-1], price=bf.valid_price(ed.at[i, "Your price"]), **j))
    if out:
        show = pd.DataFrame([{
            "Player": x["name"], "Bet": f"{side} {x['line']:g}",
            "Chance": f"{100 * x['chance']:.0f}%", "Def vs pos": nv.grade(x, stat, side), "Overall D": nv.overall(x, stat),
            "Worth it at": mm.fmt_american(mm.fair_american(x["chance"]))
            if 0 < x["chance"] < 1 else "—",
            "Proj": round(x["mu"][stat], 1), "Min": round(x["min"]), "Game": x["game"]}
            for x in out])

        def _paint(frame):
            o = pd.DataFrame("", index=frame.index, columns=frame.columns)
            for k in frame.index:
                o.at[k, "Chance"] = mv.chance_css(out[k]["chance"])
                o.at[k, "Def vs pos"] = mv.matchup_css(frame.at[k, "Def vs pos"])
            return o
        st.dataframe(mv.painted(show, _paint), hide_index=True, width="stretch",
                     key=f"nbap_ch_{gsel}_{stat}")
        mv.render_chance_legend()
    if res:
        res.sort(key=lambda x: (bf.CALL_ORDER[x["tier"]], -x["edge"]))
        n_bet = sum(1 for x in res if x["call"] == "BET")
        st.markdown(f"**{n_bet} BET{'s' if n_bet != 1 else ''}** out of {len(res)} priced")
        rdf = pd.DataFrame([{
            "Call": bf.TIER_LABEL[x["tier"]], "Player": x["name"],
            "Bet": f"{side} {x['line']:g} {slab}", "Your price": mm.fmt_american(x["price"]),
            "Chance": f"{100 * x['chance']:.1f}%", "Edge": f"{100 * x['edge']:+.1f} pts",
            "Stake": f"${x['stake']:.2f}" if x.get("stake") else "—"} for x in res])

        def _paint_r(frame):
            o = pd.DataFrame("", index=frame.index, columns=frame.columns)
            for k in frame.index:
                lab, fg, bg = mv.TIER_STYLE[res[k]["tier"]]
                o.at[k, "Call"] = (f"color: {COLOR['error']}; font-weight: 700;"
                                   if res[k]["tier"] == "none" else
                                   f"color: {fg}; font-weight: 800;"
                                   + (f" background-color: {bg};" if bg else ""))
            return o
        st.dataframe(mv.painted(rdf, _paint_r), hide_index=True, width="stretch",
                     key=f"nbap_res_{gsel}_{stat}")
        notes = [f"<b>{x['name']}</b> — {x['guard']}" for x in res if x.get("guard")]
        if notes:
            st.markdown(f'<div style="font-size:var(--lc-text-small); color:{COLOR["warn"]};">'
                        + "<br>".join(notes) + "</div>", unsafe_allow_html=True)
        if n_bet and st.button("Add these BETs to tonight's card", key=f"nbap_add_{stat}"):
            for x in res:
                if x["call"] == "BET":
                    ss.setdefault("bf_card", {})[bf.card_key("NBA", x["game"], x["name"], slab,
                                                             x["line"], side)] = dict(
                        x, sport="NBA", what=slab, line_label=f"{side[0]}{x['line']:g}")
            st.success("Added to tonight's card — it lives on the Bet Finder page.")
        mv.parlay_add_ui([{"player": x["name"], "game": x["game"],
                           "what": f"{slab} {side} {x['line']:g}", "chance": x["chance"],
                           "price": x["price"], "support": x.get("support"),
                           "tier": x["tier"]} for x in res], "NBA", f"nbap_{gsel}_{stat}")
    st.caption("Chance = what calls like it delivered on the last 45 days of 2025-26, games the "
               "model had not seen. " + nv.in_the_number(model) + " An early-season player is "
               "mostly last season's numbers until his own games pile up.")

# ---------------- alt-line helper (12-11) ----------------
# Izzy goes 3-4 under the projection: price that way of betting
from engines import nba_alt_lines as _al  # noqa: E402
from engines import fd_props as _fdp  # noqa: E402


@st.cache_data(ttl=600, show_spinner=False)
def _fd_board_nba():
    """Tonight's FanDuel board (data/props_fd/nba/<today>.json) or {}."""
    from engines import slate_guard as _sg
    return _fdp.load("nba", [_sg._PUBLISHED, _sg._REPO], _sg.today_for("nba"))[0]


@st.cache_data(ttl=3600, show_spinner=False)
def _graded_nba():
    import json as _json
    from pathlib import Path as _P
    from engines import slate_guard as _sg
    for root in (_sg._PUBLISHED, _sg._REPO):
        p = _P(root) / "props" / "graded" / "nba.json"
        if p.exists():
            try:
                return _json.loads(p.read_text())
            except Exception:  # noqa: BLE001
                continue
    return []


if stat in _al.DEFAULT_UNDER:
    with card("nbap_alt"):
        st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">Alt-line '
                    f'helper — {slab} under the projection</div>', unsafe_allow_html=True)
        under = st.slider("How far under his projection", 0.5, 6.0,
                          float(_al.DEFAULT_UNDER[stat]), 0.5, key=f"nbap_alt_u_{stat}")
        hit, n_rec = _al.record(_graded_nba(), stat, under)
        if hit is not None and n_rec:
            st.caption(f"On the graded record, a line {under:g} under our projection cleared "
                       f"**{100 * hit:.0f}%** of the time for {slab.lower()} ({n_rec:,} games) "
                       f"— a fair price of "
                       f"{mm.fmt_american(mm.fair_american(hit)) if 0 < hit < 1 else '—'}. "
                       "DraftKings usually charges that or more (its cut), so these legs steady "
                       "a ticket; they are not an edge.")
        # 12-29: FanDuel's price (data/props_fd, fd_props_snapshot.py) — the
        # rung at or just under the alt line; "Your price" is filled in when
        # FanDuel posts that exact line.
        _fdb = _fd_board_nba()
        alt = []
        for r in rows[:25]:
            ln = _al.alt_line((r.get("mu") or {}).get(stat), under)
            if ln is None:
                continue
            _fbk = _fdp.lookup(_fdb, r["name"], stat)
            _fr = _fdp.best_at_or_under(_fbk, ln)
            _fx = _fdp.price_at(_fbk, ln)
            alt.append({"Player": r["name"], "Proj": round(r["mu"][stat], 1),
                        "Alt line": f"Over {ln:g}",
                        "FanDuel": _fdp.rung_label(*_fr) if _fr else "—",
                        "Your price": _fx})
        if alt:
            adf = pd.DataFrame(alt)
            aed = st.data_editor(adf, key=f"nbap_alt_ed_{gsel}_{stat}_{under}", hide_index=True,
                                 width="stretch",
                                 disabled=["Player", "Proj", "Alt line", "FanDuel"],
                                 column_config={
                                     "Your price": st.column_config.NumberColumn(
                                         help="Your book's price for this alt line (FanDuel or DraftKings), e.g. -280.",
                                         step=5, format="%d")})
            # 12-26: no "Worth it" — taking the prices that beat the
            # record's fair price LOST on unseen nights (engines/nba_alt_lines.read)
            calls = []
            for i, x in enumerate(alt):
                _p = aed.at[i, "Your price"]
                v, _gap = _al.read(hit, None if pd.isna(_p) else _p)
                if v == "cheap":
                    calls.append(f"<b>{x['Player']}</b> {x['Alt line']} at {mm.fmt_american(_p)}: "
                                 f"<b style='color:{COLOR['gold']};'>Cheaper than usual — check "
                                 f"the news first</b> (minutes, rest, injuries). Cheap alt prices "
                                 f"have hit LESS than usual: the book often knows something.")
                elif v == "usual":
                    calls.append(f"<b>{x['Player']}</b> {x['Alt line']} at {mm.fmt_american(_p)}: "
                                 f"DraftKings' usual price — no edge, its cut is in it.")
            if calls:
                st.markdown("<br>".join(calls), unsafe_allow_html=True)
            st.caption("Measured Dec 13–25 on DraftKings' own alt prices: every stat lost a little "
                       "at DK's price (threes, assists and PRA the least; rebounds 1.5 under the "
                       "most, -11%). Fewer legs = less of DK's cut. Rebounds, assists and threes "
                       "start 1-1.5 under: 3-4 under clears 90%+ and books price it at -1,000 "
                       "or shorter, which adds almost nothing to a parlay.")

# ---------------- his trend ----------------
with card("nbap_trend"):
    st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">His trend</div>',
                unsafe_allow_html=True)
    if rows:
        k1, k2, k3 = st.columns([2, 1, 1])
        pi = k1.selectbox("Player", range(len(rows)),
                          format_func=lambda i: f"{rows[i]['name']} ({rows[i]['team']})",
                          key=f"nbap_tp_{gsel}_{stat}")
        win = k2.selectbox("Window", ["L5", "L10", "L25", "Season"], index=1, key="nbap_win")
        pre = k3.toggle("Show preseason", value=False, key="nbap_pre")
        r = rows[pi]
        line = nv.his_line(r, stat) or 0.5
        try:
            line = float(ed.at[pi, "Line"])
        except Exception:  # noqa: BLE001 — the editor row can be blank
            pass
        nv.render_trend(r, stat, line, win, pre, key=f"nbap_tr_{pi}")
        st.caption(r.get("why") or "")

footer()
