"""NFL — Projections.

Every skill player on the slate, projected for every market the box
score supports: anytime touchdown, rushing and receiving yards,
receptions, targets, carries, passing yards and attempts.

A projection here is a volume times a rate, both measured, with a
matchup multiplier that is a ratio of two measured numbers. Nothing on
this page is fitted and nothing is tuned — see engines/nfl_projection.py
for why, and the caption at the bottom for what that costs.
"""
from datetime import datetime

import pandas as pd
import streamlit as st

from styles.kc_theme import (page_header, badge, footer, card, how_to_read,
                             COLOR, SPORT_ACCENTS)
from styles.table_style import style_stat_table
from engines.live_sync import sync_latest_button
from engines import live_injuries as _li
from engines.nfl_week import EASTERN, load_week, staleness_note
from engines.nfl_projection import MARKETS, projection_rows, why
from engines.nfl_prop_odds import p_over
from engines import model_math as _mm
from engines import model_view as _mv
from engines import value as _vl
from engines import nfl_grade as _ng
from engines import fd_props as _fdp

_ACCENT = SPORT_ACCENTS.get("NFL") or COLOR["stat_high"]

page_header("NFL Projections", "Every market, every player, with the "
            "arithmetic behind each number", eyebrow="SLATE DAY", align="left")
sync_latest_button(key="sync_nfl_proj", include_data_package=True)


_FD_STAT = {"Passing yards": "pass_yds", "Rushing yards": "rush_yds", "Receptions": "rec",
            "Receiving yards": "rec_yds", "Rush + rec yards": "scrim_yds"}


@st.cache_data(ttl=600, show_spinner=False)
def _fd_board_nfl():
    """FanDuel's NFL board for the next 7 days (data/props_fd/nfl) or {}."""
    from datetime import datetime as _dt, timedelta as _td
    from engines import slate_guard as _sg
    d0 = _dt.now(EASTERN).date()
    return _fdp.load_days("nfl", [_sg._PUBLISHED, _sg._REPO],
                          [(d0 + _td(days=i)).isoformat() for i in range(7)])[0]


@st.cache_data(ttl=900, show_spinner=False)
def _cushions():
    """data/nfl/cushions.json's markets (nfl_props_grade.py), the newest
    of the published data and the repo's; {} when neither has it."""
    import json as _json
    from engines import slate_guard as _sg
    best = {}
    for root in (_sg._PUBLISHED, _sg._REPO):
        try:
            js = _json.loads((root / "nfl" / "cushions.json").read_text())
        except Exception:  # noqa: BLE001
            continue
        if str(js.get("as_of") or "") > str(best.get("as_of") or ""):
            best = js
    return best.get("markets") or {}


@st.cache_data(ttl=900, show_spinner=False)
def _load_week_for(day):
    return _li.load_week_live()


# Columns worth showing beside the projection, per market. Kept short on
# purpose: the full arithmetic is in the WHY line above the table, and a
# table wide enough to hold all of it is one nobody reads on a phone.
_EXTRA = {
    "Anytime TD": ["TD exp", "TD sample", "TD/touch", "Implied pts"],
    "Rushing yards": ["Carries", "Matchup"],
    "Carries": ["Rush yds", "Matchup"],
    "Receiving yards": ["Targets", "Rec", "Matchup"],
    "Receptions": ["Targets", "Rec yds", "Matchup"],
    "Targets": ["Rec", "Rec yds", "Matchup"],
    "Passing yards": ["Implied pts", "Matchup"],
    "Pass attempts": ["Pass yds", "Implied pts"],
    "Rush + rec yards": ["Rush yds", "Rec yds", "Carries", "Targets"],
    "Completions": ["Pass att", "Comp %", "Pass yds"],
    "Passing TDs": ["Pass att", "TD/att %", "Implied pts"],
    "Interceptions": ["Pass att", "INT/att %"],
    "2+ TDs": ["TD exp", "Anytime %", "TD sample", "Implied pts"],
}

_today = datetime.now(EASTERN).date()
payload, state = _load_week_for(_today.isoformat())
_li.render_note("nfl")

if state != "current":
    st.info(staleness_note(payload or {}, state, _today))
else:
    games = payload.get("games") or []
    league = payload.get("league") or {}

    if not league:
        st.info("The league baselines this page divides by are built by the "
                "nightly and aren't on disk yet. Nothing is projected until "
                "they are \u2014 a projection measured against a made-up league "
                "average is worse than no projection.")
    else:
        how_to_read([
            ("What a projection is here",
             "A volume times a rate. How much of his team's work he gets "
             "(carries or targets), times how many his team runs a game, times "
             "what he does with each one — every figure measured from real "
             "box scores."),
            ("Matchup",
             "What the defence across from him allows per attempt, divided by "
             "the league average. 1.20 means it gives up 20% more per carry "
             "than a typical defence, so his own rate is multiplied by 1.20. "
             "Below 1.00 is a hard matchup."),
            ("Implied pts",
             "What the posted line says that team scores: the total and the "
             "spread solved for each side. Exact arithmetic on the market's "
             "own numbers, not our estimate."),
            ("TD exp and Anytime %",
             "Implied points converted to touchdowns at the measured rate, "
             "then split by his share of his team's scores. The percentage "
             "assumes scores arrive independently — that is the ONE "
             "modelling assumption on this page, and it is the first thing "
             "the probe checks."),
            ("TD sample",
             "The raw fraction the anytime figure rests on \u2014 \u201c2 of "
             "4\u201d means two of his team's four scores this season are his. "
             "Two-of-two and nine-of-eighteen both read as a high share and "
             "are not the same claim, so the counts are shown rather than "
             "shrunk by some factor chosen by eye."),
            ("GP",
             "Games behind his numbers. Early in a season a share rests on two "
             "or three games and can move a lot; the count is on every row for "
             "that reason."),
            ("Measured against outcomes",
             "Every projection is graded against the box score every night "
             "(12-27). The yardage and catch projections miss by about what a "
             "season average does, so the edge is in the cushion, not the "
             "number: Safe alt lines shows how far under to go for 75 / 80 / "
             "85%, from that record."),
            ("What this is not",
             "Not compared against a sportsbook's posted prop — those are "
             "not in the public feed. Use it to find where the volume and the "
             "matchup agree, then check the number against your own book."),
        ])

        c1, c2 = st.columns([3, 2])
        with c1:
            market = st.selectbox("Market", list(MARKETS), key="nfl_proj_market")
        with c2:
            hide_final = st.toggle("Hide games already final", value=True,
                                   key="nfl_proj_final")

        rows = projection_rows(games, league, market)
        if hide_final:
            rows = [r for r in rows if not r["_final"]]

        # 12-13: research the slate by kickoff window (Early 1 PM / Late 4 PM
        # / Night ...) — only windows that still have games are offered
        from engines.nfl_week import WINDOW_LABEL, window_options
        _wins = window_options(r["_window"] for r in rows)
        if st.session_state.get("nfl_proj_window") not in (None, "All", *_wins):
            st.session_state["nfl_proj_window"] = "All"   # its games went final
        if len(_wins) > 1:
            _pick = st.segmented_control(
                "Kickoff", ["All"] + _wins, default="All", key="nfl_proj_window",
                format_func=lambda w: WINDOW_LABEL.get(w, w))
            if _pick and _pick != "All":
                rows = [r for r in rows if r["_window"] == _pick]

        _notes = sorted({r["_note"] for r in rows if r.get("_note")})
        for n in _notes:
            st.caption(f"⚠ {n}")

        if not rows:
            st.info("Nothing to project for that market yet — it fills in once "
                    "the players involved have a game on the books.")
        else:
            st.markdown(
                f'<div style="color:{_ACCENT}; font-weight:800; letter-spacing:0.12em; '
                f'text-transform:uppercase; font-size:var(--lc-text-caption); '
                f'margin:var(--lc-space-lg) 0 var(--lc-space-sm);">'
                f'Top of the board — {market}</div>', unsafe_allow_html=True)
            # 12-11 (engines/nfl_cards): the shared player-card layout —
            # face, projection, season average, matchup, hit-rate chips
            from engines import nba_cards as _nc
            from engines import nfl_cards as _fc
            _ncnt = st.selectbox("Cards to show", ["Top 12", "Top 24", "Everyone"], index=2,
                                 key="nfl_proj_cards")   # 12-30: role players sit at the bottom
            _cap = {"Top 12": 12, "Top 24": 24}.get(_ncnt)
            _crow = rows[:_cap] if _cap else rows
            st.markdown(_nc.css(COLOR) + '<div class="lc-cards">'
                        + "".join(_nc.html(_fc.card(r, market), market) for r in _crow)
                        + "</div>", unsafe_allow_html=True)
            st.caption("Chips = how often he cleared the half-point line nearest his projection "
                       "(last 3, last 5, the season, vs tonight's opponent) from his game log; "
                       "carries / attempts / completions are not in the log and show —. No "
                       "sportsbook price for NFL props in the free feed — check your book's.")

            # ---- SAFE ALT LINES (12-27, engines/nfl_grade) -------------
            # How far under the projection a line has to sit to clear 75 /
            # 80 / 85% — measured on every graded NFL projection this
            # season (nfl_props_grade.py, nightly), not chosen by eye.
            if market in _ng.MEASURED_12_27:
                with card("nfl_safe_alts"):
                    st.markdown(f'<div class="pf-card-title" style="color:{_ACCENT};">'
                                f'Safe alt lines — {market}</div>', unsafe_allow_html=True)
                    _tgt = st.segmented_control(
                        "How safe", [0.75, 0.80, 0.85], default=0.80, key="nfl_safe_tgt",
                        format_func=lambda t: f"{100 * t:.0f}%", width="content") or 0.80
                    _cush, _n, _src = _ng.need(_cushions(), market, _tgt)
                    _pct = (((_cushions() or {}).get(market) or {}).get("need_pct") or {}).get(str(_tgt))
                    _new = st.toggle("Include players with under 3 games", value=False,
                                     key="nfl_safe_new",
                                     help="With fewer than 3 earlier games the safe line cleared "
                                          "only 55-68% of the time (12-31, graded this season).")
                    if _cush is None:
                        st.caption("Not measured yet for this market.")
                    else:
                        _fair = _ng.fair_american(_tgt)
                        _how = (f"**{100 * _pct:.0f}% under** his projection" if _pct is not None
                                and _src == "record" else f"**{_cush:g} under** his projection")
                        st.markdown(
                            f"Lines {_how} cleared "
                            f"**{100 * _tgt:.0f}%** of the time "
                            f"({_n:,} graded games{' this season' if _src == 'record' else ', measured 12-27'}). "
                            f"At that rate a leg breaks even at **{_mm.fmt_american(_fair)}** — "
                            f"take it on FanDuel only at that price **or better** "
                            f"(e.g. {_mm.fmt_american(_fair + 60)} is better, "
                            f"{_mm.fmt_american(_fair - 100)} loses over time).")
                        _alts = []
                        _skipped_new = 0
                        for r in rows[:30]:
                            if (not _new and r.get("GP") is not None
                                    and float(r.get("GP") or 0) < _ng.MIN_GAMES):
                                _skipped_new += 1
                                continue
                            ln = _ng.safe_line(_cushions(), market, _tgt, r.get("Proj"))[0]
                            if ln is None:
                                continue
                            # 12-29: FanDuel's rung at or under the safe line, and
                            # whether its price is at least the worth-it price
                            _fr = _fdp.best_at_or_under(
                                _fdp.lookup(_fd_board_nfl(), r["Player"], _FD_STAT.get(market)), ln)
                            _ok = ("" if not _fr else
                                   " ✓" if _fr[1] >= _fair else " ✗ costs more than it's worth")
                            _alts.append({"Player": r["Player"], "Team": r["Team"], "Opp": r["Opp"],
                                          "Proj": round(float(r["Proj"]), 1),
                                          "Safe line": f"Over {ln:g}",
                                          "Worth it at": _mm.fmt_american(_fair),
                                          "FanDuel": (_fdp.rung_label(*_fr) + _ok) if _fr else "—"})
                        if _alts:
                            st.dataframe(pd.DataFrame(_alts), hide_index=True, width="stretch",
                                         height=36 * (min(len(_alts), 14) + 1) + 4)
                        if _skipped_new:
                            st.caption(f"{_skipped_new} player{'s' if _skipped_new != 1 else ''} "
                                       "with under 3 games left out.")
                        st.caption("A QB's yards and his receivers' yards rise and fall "
                                   "together — two legs from one passing game can miss together. "
                                   "One leg per passing game is safer.")
            cols = ["Player", "Pos", "Team", "Opp", "Status", "GP", "Proj"] + _EXTRA[market]
            df = pd.DataFrame([{c: r.get(c) for c in cols} for r in rows])
            df = df.dropna(axis=1, how="all")
            sty = style_stat_table(
                df, favor_high=[c for c in df.columns
                                if c in ("Proj", "Carries", "Targets", "Rush yds",
                                         "Rec yds", "Rec", "Pass yds", "TD exp",
                                         "TD/touch", "Implied pts", "Matchup")],
                gradient=False)
            _fmt = {"TD/touch": "{:.1f}%", "Proj": "{:.1f}", "Carries": "{:.1f}", "Targets": "{:.1f}",
                    "Rush yds": "{:.1f}", "Rec yds": "{:.1f}", "Rec": "{:.1f}",
                    "Pass yds": "{:.1f}", "TD exp": "{:.2f}", "Matchup": "{:.2f}x",
                    "Implied pts": "{:g}", "GP": "{:.0f}"}
            _fmt.update({"Pass att": "{:.1f}", "Comp %": "{:.1f}%", "TD/att %": "{:.2f}%",
                         "INT/att %": "{:.2f}%", "Anytime %": "{:.0f}%"})
            if MARKETS[market][1] == "%":
                _fmt["Proj"] = "{:.0f}%" if market == "Anytime TD" else "{:.1f}%"
            sty = sty.format({k: v for k, v in _fmt.items() if k in df.columns},
                             na_rep="—")
            st.dataframe(sty, hide_index=True, width="stretch")
            st.caption("Brighter = more. Sorted by the projection for the market "
                       "selected above. Research, not a pick.")

            # ---- CHECK A PROP AT YOUR PRICE ---------------------------
            # The projection is a mean; a bet is a line and a price. The
            # chance of clearing the line uses the game-to-game scatter
            # MEASURED for this market (engines/nfl_prop_odds).
            with card("nfl_prop_check"):
                st.markdown(f'<div class="pf-card-title" style="color:{_ACCENT};">'
                            f'Check a prop at your price</div>', unsafe_allow_html=True)
                _stk = _mv.staking_controls("nfl_props")
                _names = [f'{r["Player"]} ({r["Team"]})' for r in rows]
                _pick = st.selectbox("Player", range(len(rows)),
                                     format_func=lambda i: _names[i], key="nfl_pc_player")
                _r = rows[_pick]
                _spreads = league.get("prop_spreads") or {}
                if MARKETS[market][1] == "%":
                    _p_yes = (_r["Proj"] / 100.0) if _r.get("Proj") is not None else None
                    _px = st.number_input("Price (yes)", value=150, step=5, key="nfl_pc_yes")
                    _sides = [("Scores (yes)", _p_yes, _px)]
                else:
                    c1, c2, c3 = st.columns(3)
                    _default = max(0.5, round(float(_r["Proj"]) - 0.5) + 0.5)
                    _line = c1.number_input("Line", value=_default, step=0.5, key="nfl_pc_line")
                    _po_px = c2.number_input("Over price", value=-110, step=5, key="nfl_pc_over")
                    _pu_px = c3.number_input("Under price", value=-110, step=5, key="nfl_pc_under")
                    _po = p_over(market, _r["Proj"], _line, _spreads)
                    _sides = [(f"Over {_line:g}", _po, _po_px),
                              (f"Under {_line:g}", None if _po is None else 1 - _po, _pu_px)]
                _out, _tiers = [], []
                for _si, (_lab, _p, _price) in enumerate(_sides):
                    _a = _vl.assess(_p, _price, _stk[0] or None, _stk[1], _stk[2]) if _p is not None else None
                    # The guard (10-11): with both prices the book's own
                    # chance is known — a 10+ point gap is CHECK.
                    _other = (_sides[1 - _si][2] if len(_sides) == 2 else None)
                    _tiers.append(_mv.guarded_tier(_a, _price, _other, None)[0] if _a
                                  else "none")
                    _out.append({
                        "Tier": _mv.TIER_STYLE[_tiers[-1]][0],
                        "Bet": _lab,
                        "Model": "\u2014" if _p is None else f"{100 * _p:.1f}%",
                        "Fair": _mm.fmt_american(_mm.fair_american(_p)) if _p is not None else "\u2014",
                        "Price": _mm.fmt_american(int(_price)),
                        "Edge": f"{100 * _a['edge']:+.1f}" if _a else "\u2014",
                        "EV / $100": f"{_a['ev_per_100']:+.2f}" if _a else "\u2014",
                        "Stake": (f"${_a['stake']:.2f}" if _a and _a.get("stake")
                                  and _tiers[-1] in ("strong", "value", "thin") else "\u2014"),
                        "Value": "\u2705" if _a and _a["value"] else "",
                    })
                # NFL prop chances have NOT been graded against outcomes,
                # so the badge is UNTESTED until they are — whatever the
                # edge colour says.
                _mv.render_trust_row([(f"{market} chances", None)])
                st.dataframe(_mv._tier_styler(pd.DataFrame(_out), _tiers), hide_index=True,
                             width="stretch", key="nfl_pc_table")
                _sp = _spreads.get(market)
                if MARKETS[market][1] != "%":
                    st.caption(
                        (f"Projection {_r['Proj']:g}. Game-to-game scatter for {market.lower()} "
                         + (f"measured at {100 * _sp['cv']:.0f}% of the mean" if _sp and _sp["kind"] == "yards"
                            else f"measured as a negative binomial (size {_sp.get('size')})" if _sp
                            else "NOT measured yet \u2014 no chance shown")
                         + (f" over {_sp['games']} player-games." if _sp else ".")
                         + " These chances are not yet graded against outcomes, and the "
                           "yardage projections test within noise of a season average \u2014 "
                           "price them accordingly."))

        st.caption(
            f'League baselines measured from {league.get("team_games", 0)} team-games '
            f'this season: {league.get("points_pg")} points and {league.get("td_pg")} '
            f'offensive touchdowns a game, {league.get("ypc")} yards a carry, '
            f'{league.get("yards_per_target")} a target, '
            f'{(league.get("catch_rate") or 0) * 100:.0f}% catch rate. '
            f'Rebuilt every night from real box scores — nothing here is a '
            f'constant somebody typed in. Built {payload.get("generated_at_et")} ET.')

footer()
