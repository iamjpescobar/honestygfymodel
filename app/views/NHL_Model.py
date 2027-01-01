"""
NHL Model — projected goals, win % (OT/SO included), fair line against
the market, and skater props (shots, points, goals, assists) for every
game on the slate.

Everything is built by nhl_precompute in CI (engines/nhl_model) and read
off data/nhl/games.json through slate_guard — this page makes no network
calls and fits nothing.
"""
import streamlit as st

from styles.kc_theme import COLOR, SPORT_ACCENTS, card, footer, page_header
from engines.slate_guard import load_slate, payload_field, today_for, generated_at, staleness_note
from engines import live_injuries as _li
from engines import model_view as mv
from engines import nhl_model as nm
from engines.live_sync import sync_latest_button

_ACCENT = SPORT_ACCENTS.get("NHL") or COLOR["stat_high"]

page_header("NHL Model", "Projected goals · win % · fair line · skater props",
            eyebrow="MODEL", align="left")
sync_latest_button(key="sync_nhl_model", include_data_package=True)


@st.cache_data(ttl=900, show_spinner=False)
def _load(day):
    games, slate_date, current = _li.load_slate_live("nhl")
    return games, slate_date, payload_field("nhl", "model"), generated_at("nhl")


_today = today_for("nhl")
games, slate_date, model, built = _load(_today)
_li.render_note("nhl")

if not model:
    _note = staleness_note("nhl", _today)
    if _note:
        st.info(_note)
    st.info("The NHL model is built by the nightly run. If it has not appeared after "
            "one, run the **NHL prior season** workflow once — the model stands on "
            "last season's finals until this one has enough games of its own.")
    footer()
    st.stop()

_p, _lg = model.get("params") or {}, model.get("league") or {}
_fit = ("last season (" + str(model.get("prior_season")) + ")"
        if _p.get("fit_on") == "prior" else "this season")
st.caption(
    f"Fitted on {_fit}; this season's {model.get('current_finals', 0)} finals move each team "
    f"off its carried-over rating. Built {built or '—'} ET.")
_tie = _lg.get("tie_home_win")
mv.render_validation(
    model.get("validation"), key="nhl_model", total_unit="goals",
    extra=[f"Fitted, not chosen: each team starts from last season regressed by a measured "
           f"carryover of {_p.get('carryover')}, then its own games pull it by "
           f"{_p.get('shrink_k')} games of evidence; home teams score "
           f"{((_lg.get('home_mult') or 1) - 1) * 100:+.1f}% vs league; the home side wins "
           f"{'an unmeasured share' if _tie is None else f'{_tie * 100:.0f}%'} of games that "
           f"reach OT/shootout. The test above is on the season the fit came from."])

_stk = mv.staking_controls("nhl")
pv = model.get("props_validation") or {}
verdicts = {k: mv.prop_trust(pv, k) for k, *_ in nm.MARKETS}
_sv_verdicts = {k: mv.prop_trust(model.get("saves_validation") or {}, k)
                for k, *_ in nm.SAVE_MARKETS}
_sog_disp = (model.get("skater_priors") or {}).get("sog_dispersion")
_shot_disp = (model.get("shots") or {}).get("dispersion")
_cols = tuple((k, label) for k, label, *_ in nm.MARKETS)
# DELIVERED chances (10-06): every prop cell and the price checker read
# the model's number through what calls like it did on unseen games.
_cal = mv.calibration_map(pv, nm.MARKETS)
_sv_cal = mv.calibration_map(model.get("saves_validation") or {}, nm.SAVE_MARKETS)
_toi = model.get("toi") or {}
_dvv = model.get("dvp_validation") or {}


def _skater_notices(p, opp):
    """{stat: one-sentence matchup notice} for a skater's row."""
    from engines import defense_matchup as dm
    out = {}
    for stat, c in (p.get("dvp") or {}).items():
        out[stat] = dm.notice(c, nm.DVP_STAT_LABELS.get(stat, stat),
                              nm.DVP_GROUP_LABELS.get(c.get("group"), "skaters"), opp)
    return out


def _toi_window():
    """The window the TOI columns use — the fitted one, never a typed 5."""
    for g in games or []:
        for side in ("away", "home"):
            for p in g.get(f"{side}_props") or []:
                w = (p.get("ice") or {}).get("window")
                if w:
                    return w
    return "N"


def _in_number_note():
    """Which of tonight's extra inputs are IN the chance, from their tests."""
    bits = []
    for fam, lab in (("sog", "shots"), ("pts", "goals/assists/points")):
        x = _toi.get(fam) or {}
        if x:
            bits.append(f"ice time on {lab}: " + (
                f"IN the number (last {x.get('window')} games' minutes vs his norm, "
                f"strength {x.get('alpha')}; beat the model without it on unseen games, "
                f"z={(x.get('verdict') or {}).get('z')})" if x.get("adopted") else
                "context only (did not beat the model without it)"))
    for fam, lab in (("sog", "shots"), ("pts", "points")):
        x = _dvv.get(fam) or {}
        if x:
            bits.append(f"defense-vs-position on {lab}: " + (
                "IN the number" if x.get("in_number") else
                "context only \u2014 once the team's total shots and goals allowed are in, "
                "which position gets them did not predict better on unseen games"))
    return "; ".join(bits)
def _f1(x, nd=1):
    """A per-game number for the board; "—" when he has no attempt data
    (missing, never zero)."""
    return "—" if x is None else f"{x:.{nd}f}"


# ---------------- skater cards (12-11, engines/nhl_cards) ----------------
# The NBA card layout for tonight's skaters: one market at a time, filtered
# by game / matchup letter / how many. Chance = DraftKings' fair one when DK
# posts that exact line (NHL props have trailed DK), else our model's.
from engines import nba_cards as _nc  # noqa: E402
from engines import nhl_cards as _hc  # noqa: E402


def _nhl_board():
    try:
        from datetime import datetime as _dt
        from zoneinfo import ZoneInfo as _Z
        from engines import book_props as _bp
        from engines import slate_guard as _sg
        bd, _ = _bp.load_board("nhl", [_sg._PUBLISHED, _sg._REPO],
                               _dt.now(_Z("America/New_York")).date().isoformat())
        return bd
    except Exception:  # noqa: BLE001
        return None


def _reliability_panel(league):
    """12-23 (engines/reliability): how the site's chances have come out on
    the graded record — built nightly into data/props/reliability.json."""
    from engines import reliability as _rl
    from engines import slate_guard as _sgd
    _rel = ((_rl.load([_sgd._PUBLISHED, _sgd._REPO]) or {}).get("leagues") or {}).get(league)
    if _rel:
        with st.expander("How reliable are these chances?", expanded=False):
            st.markdown(_rl.css(COLOR) + _rl.html(_rel, league), unsafe_allow_html=True)


_live = [g for g in (games or []) if g.get("game_type") != "preseason"]
if _live:
    _reliability_panel("nhl")
    with card("nhl_cards"):
        st.markdown(f'<div class="pf-card-title" style="color:{_ACCENT};">Skater cards</div>',
                    unsafe_allow_html=True)
        _labels = ["All games"] + [f"{g.get('away_abbr') or g.get('away')} @ "
                                   f"{g.get('home_abbr') or g.get('home')}" for g in _live]
        c1, c2, c3, c4 = st.columns([2, 2, 2, 1])
        from engines import game_times as _gt  # 01-01: start times in the picker
        _tm = _gt.times(_live)
        _gl = c1.selectbox("Game", _labels, key="nhlc_game", format_func=lambda x: _gt.show(x, _tm))
        _ml = c2.selectbox("Market", _hc.LABELS, index=1, key="nhlc_mkt")
        _gr = c3.multiselect("Matchup grade", ["A", "B", "C", "D", "F"],
                             placeholder="All grades", key="nhlc_grade")
        _cnt = c4.selectbox("Show", ["Top 24", "Top 48", "Everyone"], key="nhlc_count")
        _mk = _hc.market(_ml)
        _clear = st.toggle(
            "Projection clear of the line", value=True, key="nhlc_clear",
            disabled=_mk[3] not in _hc.CLEAR,
            help="Shots: projection 1+ over the line. Points: 0.5+ over. Legs closer than that "
                 "hit well under their price on the graded record (12-30); legs clear of it hit "
                 "about at the price.")
        _skip_cold = st.toggle(
            "Skip cold players (0-2 of his last 5)", value=True, key="nhlc_cold",
            help="Players who cleared the line in 0-2 of their last 5 hit 6.8 points under "
                 "their price on the graded record (12-31). Shots legs: B and F grades ran "
                 "weakest too, but on too few legs to hide them — use them as a tiebreaker.")
        _bd = _nhl_board()
        _cards = []
        for i, g in enumerate(_live):
            lab = _labels[i + 1]
            if _gl != "All games" and _gl != lab:
                continue
            for side, other in (("away", "home"), ("home", "away")):
                _team = g.get(f"{side}_abbr") or g.get(side)
                _opp = g.get(f"{other}_abbr") or g.get(other)
                _keys = {str(x) for x in (g.get(other), g.get(f"{other}_abbr"),
                                          g.get(f"{other}_id")) if x}
                _logs = {str(x.get("pid")): x for x in g.get(f"{side}_skaters") or []}
                for p in g.get(f"{side}_props") or []:
                    if (p.get("probs") or {}).get(_mk[0]) is None:
                        continue
                    _bl = None
                    if _bd:
                        try:
                            from engines import book_props as _bp
                            _bl = _bp.lookup(_bd, "nhl", p.get("pid"), _mk[3])
                        except Exception:  # noqa: BLE001
                            _bl = None
                    _cards.append(_hc.card(p, _logs.get(str(p.get("pid"))), _mk, _team, _opp,
                                           _keys, _bl))
        if _gr:
            _cards = [c for c in _cards if _nc.grade_letter(c["grade"]) in _gr]
        _n_cold = 0
        if _skip_cold:
            _keep = [c for c in _cards if not _hc.is_cold(c)]
            _n_cold = len(_cards) - len(_keep)
            _cards = _keep
        _n_close = 0
        if _clear and _mk[3] in _hc.CLEAR:
            _keep = [c for c in _cards if _hc.clear_of_line(c, _mk[3])]
            _n_close = len(_cards) - len(_keep)
            _cards = _keep
        _cards.sort(key=lambda c: -(c["chance"] or 0))
        _n_all = len(_cards)
        _cap = {"Top 24": 24, "Top 48": 48}.get(_cnt)
        _cards = _cards[:_cap] if _cap else _cards
        if not _cards:
            st.info("No skaters match these filters.")
        else:
            st.markdown(_nc.css(COLOR) + '<div class="lc-cards">'
                        + "".join(_nc.html(c, _mk[1]) for c in _cards) + "</div>",
                        unsafe_allow_html=True)
        if _n_cold:
            st.caption(f"{_n_cold} cold skater{'s' if _n_cold != 1 else ''} hidden (0-2 of his "
                       "last 5 at this line).")
        if _n_close:
            st.caption(f"{_n_close} skater{'s' if _n_close != 1 else ''} hidden: projection too "
                       "close to the line (turn off \"Projection clear of the line\" to see them).")
        st.caption(f"{len(_cards)} of {_n_all} skaters, highest chance first. DK FAIR = "
                   "DraftKings' chance with the vig taken out when DK posts this exact line "
                   "(every NHL prop market has trailed DK on the graded record) — our model's "
                   "in small print; otherwise our model's own. Chips = how often he cleared the "
                   "line: vs tonight's opponent and his last 5 / 10 games (this season), and his "
                   "season rate where the nightly keeps one. The letter is context only — it "
                   "did not beat DraftKings' price night by night.")

_val = model.get("validation")
_blend = model.get("blend")

if not games:
    st.info("No NHL games on the current slate.")
else:
    mv.render_trust_row([("Moneyline", mv.market_trust(_blend, "moneyline")),
                         ("Puck line", mv.market_trust(_blend, "spread")),
                         ("Total", mv.market_trust(_blend, "total"))], market=True)
    mv.render_best_value(
        [{"label": f"{g.get('away_abbr') or g.get('away')} @ {g.get('home_abbr') or g.get('home')}",
          "away": g.get("away_abbr") or g.get("away"), "home": g.get("home_abbr") or g.get("home"),
          "proj": g.get("model"), "odds": g.get("odds")}
         for g in games if g.get("game_type") != "preseason"], _blend, _stk, key="nhl")
    with st.expander("Colour key", expanded=False):
        mv.render_model_legend()

for i, g in enumerate(games or []):
    if g.get("game_type") == "preseason":
        continue
    a, h = g.get("away_abbr") or g.get("away"), g.get("home_abbr") or g.get("home")
    with card(f"nhlm_{i}"):
        st.markdown(
            f'<div class="pf-card-title" style="color:{_ACCENT};">{a} @ {h}</div>'
            f'<div class="pf-card-subtitle">{g.get("time_et") or ""} · '
            f'{g.get("venue") or ""}</div>', unsafe_allow_html=True)
        mv.render_game_projection(g.get("model"), a, h, key=f"nhlm_{i}")
        mv.render_value_panel(g.get("model"), g.get("odds"), a, h, key=f"nhlm_{i}",
                              staking=_stk, validation=_val, blend=_blend)
        mv.render_alt_lines(g.get("model"), a, h, key=f"nhlm_{i}", sport="nhl")
        with st.expander("Skater & goalie props \u2014 any line", expanded=False):
            for side, lab in (("away", a), ("home", h)):
                env = g.get(f"{side}_env") or {}
                st.markdown(f"**{lab}** · shot environment "
                            f"{(env.get('shot_ratio') or 1) * 100 - 100:+.0f}% · goal environment "
                            f"{(env.get('goal_ratio') or 1) * 100 - 100:+.0f}% vs their norm")
                rows = []
                _opp = h if side == "away" else a
                for p in g.get(f"{side}_props") or []:
                    ice = p.get("ice") or {}
                    _pp = p.get("pp") or {}
                    _ppm = _pp.get("l5") if _pp.get("l5") is not None else _pp.get("season")
                    row = {"Skater": p.get("name"), "Pos": p.get("pos"), "GP": p.get("gp"),
                           "TOI recent": ice.get("recent"), "TOI norm": ice.get("base"),
                           # PP unit by minutes · PP min a game (context, 10-09)
                           "PP": ("—" if _ppm is None else
                                  f"{_pp.get('unit')} · {_ppm:.1f}"
                                  if _pp.get("unit") not in (None, "-") else f"{_ppm:.1f}"),
                           # shot attempts / chances a game (10-22, nhl_shots):
                           # Att = every attempt (iCF), HD = high-danger
                           # chances (iHDCF), xG = goals his chances are
                           # worth at the league's rate per spot
                           "Att/G": _f1((p.get("shots") or {}).get("att_pg")),
                           "HD/G": _f1((p.get("shots") or {}).get("hd_pg")),
                           "xG/G": _f1((p.get("shots") or {}).get("xg_pg"), 2),
                           "Exp SOG": p.get("exp_sog"), "Exp Pts": p.get("exp_pts"),
                           "_name": p.get("name"), "_probs": p.get("probs") or {},
                           "_pmfs": nm.skater_pmfs(p.get("mu"), _sog_disp),
                           "_dvp": p.get("dvp") or {}, "_why": p.get("why"),
                           "_notice": _skater_notices(p, _opp)}
                    for k, *_ in nm.MARKETS:
                        row[k] = mv.prob_cell((p.get("probs") or {}).get(k))
                    rows.append(row)
                if any(r["_pmfs"] for r in rows):
                    mv.render_prop_board(rows, nm.STATS, nm.MARKETS, verdicts,
                                         key=f"nhlm_{i}_{side}", staking=_stk,
                                         info_cols=("Skater", "Pos", "GP", "TOI recent", "TOI norm",
                                                    "PP", "Att/G", "HD/G", "xG/G"),
                                         calibration=_cal)
                else:
                    # a games.json from before the any-line build: the
                    # fixed lines it carries, until the next nightly
                    mv.render_prop_table(rows, _cols, verdicts, key=f"nhlm_{i}_{side}")
                    mv.render_prop_value_tool(rows, _cols, key=f"nhlm_{i}_{side}", staking=_stk)
                grows = []
                for gp in g.get(f"{side}_goalie_props") or []:
                    grows.append({"Goalie": gp.get("name"), "Starts": gp.get("starts"),
                                  "Last 10": gp.get("crease"),
                                  "SV% (model)": f"{100 * gp['sv_pct']:.1f}%",
                                  "Exp SA": gp.get("exp_sa"), "_name": gp.get("name"),
                                  "_pmfs": {"sv": nm.saves_pmf(gp.get("exp_sa"), _shot_disp,
                                                               gp.get("sv_pct"))}})
                if grows:
                    st.markdown(f"**{lab} goalies** \u2014 saves")
                    mv.render_prop_board(grows, nm.SAVE_STATS, nm.SAVE_MARKETS, _sv_verdicts,
                                         key=f"nhlm_{i}_{side}_g", staking=_stk,
                                         calibration=_sv_cal,
                                         info_cols=("Goalie", "Starts", "Last 10", "SV% (model)",
                                                    "Exp SA"),
                                         footnote="Who starts is not known until the morning "
                                                  "skate \u2014 both of the team's goalies are "
                                                  "priced (Last 10 = starts in the team's last "
                                                  "10 games). Shots against: the shots model's "
                                                  "expectation for the opponent tonight; save rate: "
                                                  "his last season + this one, shrunk toward the "
                                                  "league by a fitted prior. Tested at TEAM level "
                                                  "(team saves) on last season.")
            st.caption(
                "Each cell: chance he clears the line, and the fair price at that chance. "
                "His shots, goals and assists per game (last season + this one, shrunk toward "
                "his position by a fitted prior), scaled by how many shots and goals the model "
                "expects his team to get tonight. TOI recent / TOI norm = his average minutes over "
                f"his last {_toi_window()} games vs over the games his rate is built on. "
                + (_in_number_note() + ". " if _in_number_note() else "") +
                "PP = power-play unit by minutes (PP1 = his team's top 5 in PP time over the "
                "last 5) and PP minutes a game. " + nm.pp_note(model.get("toi")) + " "
                "Att/G = every shot attempt a game, blocked ones included (iCF); HD/G = "
                "high-danger chances a game (unblocked attempts from the inner slot, read from "
                "where the shot was taken — close to Natural Stat Trick's, not identical); xG/G = "
                "the goals his attempts are worth at the league's rate from each spot. "
                + nm.shots_note(model.get("toi")) + " "
                "NOT in the number: tonight's lines and PP units, late scratches, the opposing "
                "goalie. GP counts both seasons.")

footer()
