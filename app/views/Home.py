"""
Home — what the site published today, how last night went, and where to
look next.

WHY THIS PAGE MAKES NO NETWORK CALLS

The landing page is the one screen where a slow first paint costs the
most: it is what a subscriber sees before they have chosen to wait for
anything. Building a board live means confirmed-lineup lookups and a
per-player Statcast pass, measured in tens of seconds — a fair price on
the Daily 13 page, where the wait is what you came for, and an unfair
one on a page whose only job is to orient you.

It does not have to pay that price, because the work is already done.
calibration_picks.py computes the same boards from the same engines in
CI five times across the day and commits them to data/calibration.json, and
the nightly writes each league's slate to data/<league>/games.json. So
every number on this page comes off disk, and the ONLY thing it cannot
show is a board CI has not built yet — a real fact about the time of
day, stated plainly, rather than a minute of silent spinner.

Nothing here is computed for this page. The picks come from
engines.calibration._load(), the rates from summary(). That is also why
it cannot disagree with the Results page or with the boards themselves.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import streamlit as st

from styles.kc_theme import (page_header, card, footer, data_timestamp, COLOR,
                             card_open, card_close)
from engines.calibration import BOARDS, _load, summary
from engines.slate_guard import load_slate, staleness_note
from engines.best_games import (rank_games, why_first, park_swing,
                                has_any_signal, edge_reasons)

# Same separator KBO and NPB use. Defined here rather than imported from
# a view: views do not import each other, and one character is not worth
# a shared module.
DOT = " \u00b7 "

EASTERN = ZoneInfo("America/New_York")

# Home is a top-level view, not a page inside one sport, so it reports
# every board on the site. The jump buttons are what have to be careful.
#
# The sport switcher is instantiated by app.py ABOVE the main column, so
# its key (lc_sport_seg) cannot be written from here — Streamlit raises
# StreamlitAPIException for any widget key set after the widget exists.
# A jump therefore cannot change sport, only page WITHIN the sport that
# is currently selected. The per-sport nav radios ARE safe to write,
# because app.py renders neither of them on a Home run.
BOARD_PAGE = {
    "daily13": "Daily 13",
    "potd": "Player of the Day",
    "hr_edge": "HR Edge",
    "k_board": "Strikeout Board",
}

# The WNBA boards live under that sport's own subpage nav (lc_sub_WNBA).
WNBA_PAGE = {
    "wnba_props": "Props Board",
    "wnba_defense": "Defense Matchup",
}

# WHICH BOARDS BELONG TO WHICH SPORT — stated once, explicitly.
#
# Every consumer of this used to re-derive it inline as
# `BOARD_PAGE if CURRENT_SPORT == "MLB" else WNBA_PAGE`, which has no
# third branch. So on KBO, NPB, NBA, NFL and NHL — five of the seven
# sports in the switcher — the "else" fired and Home presented WNBA
# Props and WNBA Defense Matchup as that sport's OWN board cards: full
# size, same weight as a live card, no jump button (correctly, since
# they aren't reachable from there) and no explanation of why. On a
# quiet night it went further and told a KBO subscriber "Not published
# yet: WNBA Props, WNBA Defense Matchup", which is a sentence about a
# league they aren't looking at.
#
# A sport that publishes no boards maps to {} and gets the honest empty
# state, which is a real answer rather than another sport's inventory.
SPORT_BOARDS = {
    "MLB": BOARD_PAGE,
    "WNBA": WNBA_PAGE,
}


# Every board the site publishes, in a stable order: each sport's own
# boards, sports in SPORT_BOARDS order.
ALL_BOARDS = [b for pages in SPORT_BOARDS.values() for b in pages]


def _boards_for(sport):
    """The boards `sport` publishes, as {board_key: page_title}."""
    return SPORT_BOARDS.get(sport, {})


def _boards_elsewhere(sport):
    """Every board the site publishes that `sport` does not, keyed by the
    sport that owns it — so the 'also published' section can name the
    right destination instead of assuming there are only two sports."""
    return {sp: pages for sp, pages in SPORT_BOARDS.items() if sp != sport}

CURRENT_SPORT = (st.session_state.get("lc_sport_seg")
                 or st.session_state.get("lc_sport", "MLB"))

# Leagues whose slate the nightly writes to disk. MLB is absent on
# purpose: its schedule is a live API call, and this page does not make
# them.
# Leagues to report, not paths to read: slate_guard owns where the file
# lives and what its date key is called. Holding a second copy of those
# paths here is how this reader drifted out from under the guard in the
# first place.
SLATE_LEAGUES = ("WNBA", "KBO", "NPB")

# What each part of the site actually answers. One honest sentence each —
# a nav label tells you a page exists; this tells you why you would open
# it, which is the only reason anyone opens a second page.
EXPLORE = [
    ("Game Card", "MLB",
     "One matchup end to end: both starters' arsenals, the lineup they "
     "face, park and weather, and a graded read on the moneyline and total."),
    ("Model", "MLB",
     "Projected score, win probability and the fair line for every game, "
     "team totals and alt lines, and batter and starter props at any line "
     "\u2014 shown beside its record on games it had not seen."),
    ("Simulator", "MLB",
     "Today's game played 25,000 times, plate appearance by plate appearance "
     "\u2014 every batter's and both starters' lines together, the first five "
     "innings, and a same-game parlay priced on how its legs really move."),
    ("Bet Finder", "MLB",
     "Type your book's prices next to any game's players and get BET or "
     "SKIP back, with the edge and the stake — every sport, every model, "
     "no column-reading."),
    ("Bet Log", "MLB",
     "Every bet you actually placed, at the price you got, graded when it "
     "settles — your record, and whether the model beats YOUR book."),
    ("Long Shots", "MLB",
     "Every well-measured long shot tonight, +300 to +2000, with the price it is "
     "worth \u2014 find a name your book pays more for and the page says BET."),
    ("Milestone Watch", "MLB",
     "Who is one game from a big number tonight \u2014 a 300th goal, 10,000 "
     "passing yards, 3,000 hits \u2014 with the chance he gets it tonight."),
    ("Top Plays", "MLB",
     "The most likely outcomes tonight that have proven themselves, each at "
     "the chance it has actually delivered — with the graded record of "
     "every play the page has ever shown."),
    ("Bullpen Board", "MLB",
     "What happens after the starter leaves \u2014 roughly a third of a "
     "hitter's plate appearances, and the part most models ignore."),
    ("Weather Board", "MLB",
     "Wind, temperature and park orientation across the whole slate, "
     "because a ball carries differently in Wrigley with a north wind."),
    ("Pitchers to Target", "MLB",
     "Which starters are giving up the kind of contact you want to be "
     "betting on tonight."),
    ("Props Board", "WNBA",
     "Every qualifying player ranked against the line the board derives "
     "from their own last fifteen games."),
    ("Defense Matchup", "WNBA",
     "Which defences are soft to a position, and who draws them tonight."),
    ("UFC", "UFC",
     "The next UFC card, every fight, and DraftKings' chances with the cut removed: who "
     "wins, by KO, submission or decision, total rounds and going the distance."),
    ("Site vs DraftKings", "MLB",
     "The site's player-prop chances graded against DraftKings' own, every night, market by "
     "market: which markets the site beats the book on, and which have no edge proven."),
]

STAT_LABEL = {"strikeOuts": "K", "pts": "PTS", "reb": "REB", "ast": "AST",
              "pra": "PRA", "tpm": "3PM"}

RESULT_COLOR = {"hit": COLOR["stat_high"], "miss": COLOR["error"]}

# The loaded record, set once by render(). _load() is cheap and cached,
# but reading it in a helper called inside a column loop would mean one
# call per card for a value that cannot change within a run.
_RECORD = {}


def _today():
    return datetime.now(EASTERN).strftime("%Y-%m-%d")


def _yesterday():
    return (datetime.now(EASTERN) - timedelta(days=1)).strftime("%Y-%m-%d")


def _greeting():
    hour = datetime.now(EASTERN).hour
    if hour < 12:
        part = "Good morning"
    elif hour < 18:
        part = "Good afternoon"
    else:
        part = "Good evening"
    name = (st.session_state.get("name") or "").strip()
    return f"{part}, {name}" if name else part


def _slate_counts():
    """{league: n games} for every league whose slate is on disk.

    Silently omits a league rather than showing a zero: a missing file
    means the nightly hasn't shipped that slate, which is NOT the same
    fact as "no games tonight" and must not be displayed as if it were.

    ROUTED THROUGH slate_guard. This read the file directly and reported
    whatever count it found, so a nightly that stopped publishing left
    the landing page — the first screen a subscriber sees — advertising
    "WNBA - 6 games" off a slate for a night already played. That is the
    exact failure slate_guard was written for, and this was the most
    prominent reader still outside it.

    Returns {league: (n_games, slate_date_or_None)}: the date rides
    along so a lookahead slate can be labelled rather than passed off as
    tonight's. KBO and NPB publish one on purpose when Seoul or Tokyo
    has no games today.
    """
    out = {}
    for league in SLATE_LEAGUES:
        games, slate_date, is_current = load_slate(league.lower())
        if games:
            out[league] = (len(games), None if is_current else slate_date)
    return out


def _chip(text, color, live=False):
    """A small monospace status pill. live=True prefixes the breathing
    dot defined in _inject_card_css — used only on the pulse rail, where
    the statement really is about right now."""
    dot = (f'<span class="lc-live-dot" style="background:{color};"></span>'
           if live else "")
    return (f'<span style="display:inline-flex; align-items:center; '
            f'padding:var(--lc-space-hair) var(--lc-space-md); '
            f'border-radius:var(--lc-radius-sm); background:{color}22; color:{color}; '
            f'border:1px solid {color}33; '
            f'font-size:var(--lc-text-tiny); font-weight:700; letter-spacing:0.04em; '
            f'font-family:\'JetBrains Mono\',monospace;">{dot}{text}</span>')


def _section_tag(text):
    # Inline-flex with a short accent rule leading into the label. The
    # four sections on this page were previously distinguished only by
    # vertical gap, which on a phone (where the gap collapses) meant they
    # were not distinguished at all.
    return (f'<div style="display:inline-flex; align-items:center; '
            f'gap:var(--lc-space-sm); margin:var(--lc-space-xl) var(--lc-space-none) '
            f'var(--lc-space-md) var(--lc-space-none); padding:var(--lc-space-hair) var(--lc-space-md); '
            f'border-radius:var(--lc-radius-sm); background:{COLOR["accent_dim"]}; '
            f'border:1px solid {COLOR["accent_border"]}; color:{COLOR["accent"]}; '
            f'font-size:var(--lc-text-tiny); font-weight:700; text-transform:uppercase; '
            f'letter-spacing:0.08em;">{text}</div>')


def _tile(label, value, sub="", color=None):
    color = color or COLOR["text"]
    sub_html = ""
    if sub:
        sub_html = (f'<div style="font-size:var(--lc-text-tiny); color:{COLOR["text_faint"]}; '
                    f'margin-top:var(--lc-space-hair);">{sub}</div>')
    # The figure's own colour carries down into a hairline under it, so
    # a red "0/4" and a green "3/4" read differently at a glance instead
    # of being four identically-weighted grey boxes.
    return (f'<div style="background:{COLOR["surface"]}; '
            f'border:1px solid {COLOR["border"]}; '
            f'border-top:2px solid {color}; '
            f'border-radius:var(--lc-radius-lg); height:100%; '
            f'padding:var(--lc-space-lg) var(--lc-space-xl);">'
            f'<div style="font-size:var(--lc-text-tiny); color:{COLOR["text_muted"]}; '
            f'letter-spacing:0.06em; text-transform:uppercase;">{label}</div>'
            f'<div style="font-family:\'JetBrains Mono\',monospace; font-size:var(--lc-text-stat); '
            f'font-weight:700; color:{color}; margin-top:var(--lc-space-xs);">{value}</div>'
            f'{sub_html}</div>')


def _line_text(pick):
    """'6.4 K' / '11.5 PTS', or '' for a board with no published number.

    daily13, potd and hr_edge grade against a fixed threshold rather than
    a per-pick line, so they carry no number and must not be given a
    fabricated one.
    """
    line = pick.get("line")
    if line is None:
        return ""
    label = STAT_LABEL.get(pick.get("stat"), str(pick.get("stat") or ""))
    try:
        return f"{float(line):g} {label}".strip()
    except (TypeError, ValueError):
        return f"{line} {label}".strip()


def _pick_row(pick, show_result=False):
    """One pick as a single line: name, team, published line, result."""
    name = pick.get("name") or "\u2014"
    team = pick.get("team") or ""
    line = _line_text(pick)

    right = ""
    if show_result:
        res = pick.get("result")
        if res in RESULT_COLOR:
            right = _chip(res.upper(), RESULT_COLOR[res])
        elif res == "dnp":
            right = _chip("DNP", COLOR["text_faint"])
        else:
            right = _chip("PENDING", COLOR["text_faint"])
    elif line:
        right = (f'<span style="font-family:\'JetBrains Mono\',monospace; '
                 f'font-size:var(--lc-text-tiny); color:{COLOR["accent"]};">{line}</span>')

    return (f'<div style="display:flex; align-items:center; justify-content:space-between; '
            f'gap:var(--lc-space-md); padding:var(--lc-space-sm) var(--lc-space-none); '
            f'border-bottom:1px solid {COLOR["border_soft"]};">'
            f'<div style="min-width:0; overflow:hidden; text-overflow:ellipsis; '
            f'white-space:nowrap; color:{COLOR["player_name"]}; font-weight:600; '
            f'font-size:var(--lc-text-body);">{name}'
            f'<span style="color:{COLOR["text_faint"]}; font-weight:400; '
            f'margin-left:var(--lc-space-sm);">{team}</span></div>'
            f'<div style="flex:none;">{right}</div>'
            f'</div>')


def _result_dots(picks, limit=None):
    """The night at a glance, in pick order — filled for a hit, hollow for
    a miss, faint for one that never got a result.

    Order is preserved on purpose. "Lost the first four, won the last
    seven" is a different night from "alternated all evening", and a bare
    7/11 hides which one it was.
    """
    # limit: a three-up card is far too narrow for thirteen dots. Above
    # the limit the strip is dropped entirely rather than truncated — a
    # cut-off strip would misreport the night, which is the one thing
    # this element must never do.
    if limit is not None and len(picks) > limit:
        return ""
    out = []
    for p in picks:
        res = p.get("result")
        if res == "hit":
            out.append(f'<span style="color:{COLOR["stat_high"]};">\u25cf</span>')
        elif res == "miss":
            out.append(f'<span style="color:{COLOR["error"]};">\u25cb</span>')
        else:
            out.append(f'<span style="color:{COLOR["text_faint"]};">\u00b7</span>')
    return (f'<span style="font-size:var(--lc-text-body); letter-spacing:0.16em; '
            f'font-family:\'JetBrains Mono\',monospace;">{"".join(out)}</span>')


# How many picks a today-card previews. Three fits a three-up column
# without the card becoming a second copy of the board's own page.
_PREVIEW_ROWS = 3


def _last_night_score(board):
    """'●○●●● 3/5' for this board's previous night, or ''.

    Read straight off the same record every other number here comes
    from, so a today-card and the Last night section can never disagree.
    Silent when the board did not publish yesterday or nothing was
    graded: an empty result is not a zero, and must not look like one.
    """
    picks = (_RECORD.get(board, {}).get(_yesterday()) or {}).get("picks", [])
    hits = sum(1 for p in picks if p.get("result") == "hit")
    total = hits + sum(1 for p in picks if p.get("result") == "miss")
    if not total:
        return ""
    color = COLOR["stat_high"] if hits * 2 >= total else COLOR["error"]
    dots = _result_dots(picks, limit=8)
    return (f'<span style="color:{COLOR["text_faint"]};">last night</span> '
            f'{dots} <span style="color:{color}; font-weight:700;">'
            f'{hits}/{total}</span>')


def _spacer_row():
    """A row that takes up exactly the height of a real pick row and
    shows nothing.

    WHY THIS IS MARKUP AND NOT CSS. One board publishes thirteen picks
    and another publishes one, so three cards in a row ended at three
    different heights and the row read as a pile. The first fix was a
    stylesheet rule stretching [data-testid='stColumn'] so every card
    filled the tallest column. It did nothing at all: Streamlit had
    renamed that element in the version requirements.txt pins, so the
    selector matched no element and failed silently — the worst kind of
    failure, because the page still rendered. Reserving the space in the
    content cannot be broken by a vendor rename.

    visibility:hidden, not display:none — the row must still occupy its
    space. The padding, weight, size and 1px border are copied from
    _pick_row so the reserved height is the real one and not an
    estimate. If _pick_row's box changes, change this with it.
    """
    return ('<div aria-hidden="true" style="display:flex; '
            'align-items:center; '
            'padding:var(--lc-space-sm) var(--lc-space-none); '
            'border-bottom:1px solid transparent; visibility:hidden;">'
            '<div style="font-weight:600; font-size:var(--lc-text-body);">'
            '&nbsp;</div></div>')


def _card_rows(picks, board):
    """A board card's whole body: always _PREVIEW_ROWS rows and always
    one footer line, however many picks the board published.

    Every card in a row therefore emits the same number of boxes and they
    end level. Returned as ONE string rather than drawn per row, because
    Streamlit ships each st.markdown as its own entry in the delta and a
    three-up grid was sending a dozen fragments to draw what the browser
    lays out as a single list.
    """
    rows = [_pick_row(p) for p in picks[:_PREVIEW_ROWS]]
    rows += [_spacer_row()] * (_PREVIEW_ROWS - len(rows))

    extra = ""
    if len(picks) > _PREVIEW_ROWS:
        extra = (f'<span style="color:{COLOR["text_faint"]};">'
                 f'+{len(picks) - _PREVIEW_ROWS} more</span>')

    # HOW THIS BOARD DID LAST NIGHT, right beside what it likes tonight.
    # This is the one thing the site has that nobody else does, and it
    # was buried three sections down the page where it read as a
    # separate report rather than as context for the picks above it.
    last = _last_night_score(board)

    # ALWAYS emitted, even when both halves are empty — a board with no
    # graded yesterday and no overflow used to drop this line entirely
    # and come up one line short of its neighbours. The &nbsp; is what
    # holds the line open.
    #
    # white-space:nowrap because "last night (dots) 3/5" next to
    # "+10 more" is wider than a three-up column: the Strikeout Board's
    # footer wrapped onto a second line, which is the same ragged row by
    # another route. Overflow is clipped rather than wrapped; the dots
    # already drop out above eight picks (see _result_dots).
    rows.append(
        f'<div style="display:flex; align-items:center; '
        f'justify-content:space-between; gap:var(--lc-space-md); '
        f'padding-top:var(--lc-space-sm); '
        f'font-size:var(--lc-text-tiny); '
        f'white-space:nowrap; overflow:hidden; '
        f'font-family:\'JetBrains Mono\',monospace;">'
        f'{extra or "&nbsp;"}{last}</div>')
    return "".join(rows)


def _jump_target(board):
    """The page a board's button should open, or None if it isn't
    reachable from the sport currently selected. See BOARD_PAGE."""
    return _boards_for(CURRENT_SPORT).get(board)


def _goto(page_title, key, label=None, compact=False):
    """Jump button out of Home and into a page of the current sport.

    Leaves the Home view and writes that sport's nav key, which app.py
    reads at the top of the next run — the same one-click path a click on
    the radio itself takes.
    """
    # compact=True renders a tertiary (link-style) button instead of a
    # full-width bordered one. Home used to end EVERY card with a
    # full-width button repeating the card's own title — eight of them
    # down the page, each as visually heavy as the content above it.
    # That flattened the hierarchy (nothing could lead, because every
    # card weighed the same) and cost roughly a screen of height on its
    # own. The card header carries the link now; the box is gone.
    if st.button(label or f"Open {page_title}", key=key,
                 type="tertiary" if compact else "secondary",
                 width=("content" if compact else "stretch")):
        st.session_state["lc_view"] = "sport"
        if CURRENT_SPORT == "WNBA":
            st.session_state["lc_sub_WNBA"] = page_title
        else:
            st.session_state["lc_nav_radio"] = page_title
            st.session_state["lc_active_page"] = page_title
        st.rerun()


def _goto_sport(sport, page_title, key, label):
    """Jump into a board that belongs to a DIFFERENT sport.

    Home cannot change sport directly — see the lc_pending_sport comment
    in app.py. It records the intent and reruns; app.py applies it at the
    top of the next pass, before the switcher widget is instantiated.

    The nav key is written here rather than there because it is
    per-sport, and this is the only place that knows which page was
    asked for.
    """
    if st.button(label, key=key, type="tertiary"):
        st.session_state["lc_pending_sport"] = sport
        if sport == "WNBA":
            st.session_state["lc_sub_WNBA"] = page_title
        else:
            st.session_state["lc_nav_radio"] = page_title
            st.session_state["lc_active_page"] = page_title
        st.rerun()


# ----------------------------------------------------------------------
# Sections
# ----------------------------------------------------------------------
def _today_et_iso():
    return datetime.now(EASTERN).date().isoformat()


def _render_slate():
    """TONIGHT'S SLATE (12-12, engines/slate_home) — every NBA and NHL game
    tonight and this week's NFL games as tiles: logos, time, the model's
    win chance and projected score, the market's chance when posted.

    No pick and no edge colour: these game models have not beaten the
    market on the graded record, so the tile shows the numbers the game
    pages already print and nothing that reads as a call. Off disk only
    (rule 5): slate_guard for NBA / NHL, nfl_week for the NFL week.
    Returns how many games it drew, so the MLB hero below can stay quiet
    out of season.
    """
    from engines import slate_home as sh
    from engines import slate_guard as _sg
    from engines import splits as _sp
    from engines.nfl_week import load_week
    secs, n = [], 0
    _today = _today_et_iso()

    def _splits(lg):
        """Today's DraftKings splits snapshot (splits_log.py) — off disk,
        and only if it was taken today: an old snapshot is not shown."""
        snap = _sp.load(lg, [_sg._PUBLISHED, _sg._REPO]) or {}
        if str(snap.get("fetched_at_et") or "")[:10] != _today:
            return None, None
        return snap.get("games"), snap.get("fetched_at_et")
    _asof = []
    for lg, sport, page, label in (("nba", "NBA", "Props", "Open NBA Props"),
                                   ("nhl", "NHL", "Model", "Open NHL Model")):
        try:
            games, _d, _cur = load_slate(lg)
        except Exception:  # noqa: BLE001
            games = []
        _sg_games, _at = _splits(lg)
        ts = sh.tiles(lg, games, _sg_games)
        if _at and any(t.get("split") for t in ts):
            _asof.append(_at)
        if ts:
            secs.append((sport, ts, page, label))
    try:
        payload, state = load_week()
    except Exception:  # noqa: BLE001
        payload, state = None, "missing"
    _nfl_sp, _nat = _splits("nfl")
    nfl = sorted(sh.tiles("nfl", (payload or {}).get("games") if state == "current" else [],
                          _nfl_sp), key=lambda t: t["sort"])
    if _nat and any(t.get("split") for t in nfl):
        _asof.append(_nat)
    if nfl:
        secs.append(("NFL", nfl, "Projections", "Open NFL Projections"))
    if not secs:
        return 0
    st.markdown(_section_tag("Tonight's slate"), unsafe_allow_html=True)
    st.markdown(sh.css(COLOR), unsafe_allow_html=True)
    for sport, ts, page, label in secs:
        title = "NFL — this week" if sport == "NFL" else f"{sport} — tonight"
        st.markdown(sh.section_html(title, ts, ""), unsafe_allow_html=True)
        _goto_sport(sport, page, f"home_slate_{sport}", f"{label} →")
        n += len(ts)
    st.caption("Win chance and projected score are the game model's own, as on each sport's "
               "game page; the market's chance shows beside it once a moneyline is posted. "
               "Not picks — these game models have not beaten the market on the graded record, "
               "so the bets worth looking at are on the props pages.")
    _grade_line = _splits_grade_line()
    if _asof:
        _t = max(_asof)[11:16]
        try:
            _t = datetime.strptime(_t, "%H:%M").strftime("%-I:%M %p")
        except ValueError:
            pass
        st.caption(f"**Public at DraftKings** = DraftKings customers' share of the BETS (tickets) "
                   f"and of the MONEY on each side of the moneyline, as of {_t} ET (refreshed "
                   "with the site through the day). When money and bets disagree, bigger bettors "
                   "are on the other side from the crowd. Context, not a pick: the betting public "
                   "at the most recreational US book has not won long-run — the site archives "
                   "these to grade it before it ever counts as a signal.")
        if _grade_line:
            st.caption(_grade_line)
    return n


def _splits_grade_line():
    """One line from data/splits/grade.json (splits_grade.py): how the fixed
    'follow the money' / 'fade the public' systems have done at DraftKings'
    own pre-game prices, with the honest verdict ('too few' until 300 bets).
    Off disk (rule 5); None when nothing is graded yet."""
    import json
    from engines import slate_guard as _sg
    for root in (_sg._PUBLISHED, _sg._REPO):
        try:
            g = json.loads((root / "splits" / "grade.json").read_text())
            break
        except Exception:  # noqa: BLE001
            g = None
    rep = ((g or {}).get("report") or {}).get("all") or {}
    if not rep:
        return None
    word = {"too few": "too few to tell yet", "edge": "an edge so far",
            "no edge": "no edge", "loses": "losing"}
    bits = []
    for s, short in (("money_dog", "Money on the underdog"), ("fade_public", "Fade the public"),
                     ("every_dog", "Every underdog (baseline)")):
        v = rep.get(s)
        if v:
            bits.append(f"{short}: {v['w']}-{v['l']}, {v['units']:+.1f} units on {v['n']} bets "
                        f"({word.get(v['verdict'], v['verdict'])})")
    if not bits:
        return None
    return ("**Graded so far** (DraftKings' own pre-game prices, NBA + NHL + NFL) — "
            + " · ".join(bits) + f". Needs {g.get('min_n', 300)}+ bets before any of it means "
            "anything; luck alone swings these by ±25% early on.")


def _render_best_games(quiet_if_empty=False):
    """ITEM C — the slate's best games, at the very top of the page.

    RULE 10, WHICH IS WHY THIS IS THE HERO AND LAST NIGHT'S RESULTS ARE
    NOT. Above the "Today" tag everything must be about today. A large
    headline naming a player and an outcome reads as a recommendation no
    matter what label sits above it, so the top of a betting site's
    landing page has to be FORWARD-looking. This card is: three games
    that have not been played yet, ranked by what the model says about
    them.

    RULE 5 HOLDS. Zero network calls. calibration_picks writes the MLB
    slate in CI five times across the day with every ranking input already
    computed; this reads it through slate_guard.load_slate and sorts.
    Nothing here fetches, and nothing here computes baseball.

    The path is deliberately NOT written down anywhere in this file.
    slate_guard owns where a slate lives and what its date key is called,
    and holding a second copy of either here is precisely how four
    readers drifted out from under the guard — including this page, which
    was advertising game counts off whatever happened to be on disk.
    tests/test_slate_guard.py fails on any view that names the file.

    DEGRADES IN THREE DISTINCT WAYS, because they are three different
    facts and a subscriber can act on them differently:

      no slate file          CI has not built one yet, or it is stale.
                             slate_guard's own sentence says which.
      slate, no signals      games are on, starters are not posted.
                             Ranking them anyway would be alphabetical
                             order wearing the costume of a ranking.
      slate with signals     the card proper.

    The middle case is the one worth the extra branch. It is what every
    morning looks like, and "4 games tonight, starters not posted yet" is
    a true and useful answer where an empty space is not.
    """
    games, slate_date, is_current = load_slate("mlb")

    if not games and quiet_if_empty:
        # 12-12: out of season the slate hero above carries the page; an
        # "MLB board not built yet" card on top of it reads as a fault
        return
    if not games:
        # A CARD, NOT A BARE CAPTION.
        #
        # This branch used to be st.caption(note) and return, which
        # renders as loose grey text floating above the chip rail with no
        # frame around it. Honest words in a presentation that reads as
        # "something failed to load" — and this is the state a reader
        # sees for most of the day, because MLB's slate does not exist
        # until the afternoon.
        #
        # The model is "Today's board isn't published yet" further down
        # this same page: a proper card that explains the timing and the
        # reason. The top of the page should not carry less weight than
        # the middle of it.
        #
        # No "build it live" button here, unlike that card. Rule 5: Home
        # makes zero network calls. The boards below already offer that
        # path, and offering it twice from a page that cannot perform it
        # is how rule 5 gets broken by a later edit.
        note = staleness_note("mlb")
        if not note:
            return
        st.markdown(card_open("Tonight's best games"), unsafe_allow_html=True)
        st.markdown(
            f'<div style="color:{COLOR["text_muted"]}; '
            f'font-size:var(--lc-text-body);">{note}</div>',
            unsafe_allow_html=True)
        st.markdown(card_close(), unsafe_allow_html=True)
        return

    ranked = rank_games(games, limit=3)
    lead = ranked[0] if ranked else None

    if not has_any_signal(games):
        # NO RANKING CLAIMED. Deliberately does not list the games in any
        # order that could read as one — it states the count and the
        # reason, and stops.
        st.markdown(card_open(
            "Tonight's slate",
            f"{len(games)} MLB game{'s' if len(games) != 1 else ''}"
            + ("" if is_current else f" \u2014 for {slate_date}")),
            unsafe_allow_html=True)
        st.markdown(
            f'<div style="color:{COLOR["text_muted"]}; font-size:var(--lc-text-body);">'
            f'Starters are not posted yet, so there is nothing to rank on. '
            f'The board fills in through the afternoon as MLB publishes '
            f'probables \u2014 usually one to three hours before first pitch.'
            f'</div>', unsafe_allow_html=True)
        st.markdown(card_close(), unsafe_allow_html=True)
        return

    st.markdown(card_open(
        "Tonight's best games",
        "Ranked by this app's own modeled edge \u2014 not a prediction, "
        "and not a betting line"), unsafe_allow_html=True)

    if not is_current and slate_date:
        st.caption(f"Showing the slate for {slate_date}.")

    reason = why_first(lead) if lead else None
    if reason:
        # The lead game's reason is stated ONCE, in words, above the row.
        # The swing score behind tier 3 is never printed: it is an
        # ordering quantity built from weighted constants, not a
        # measurement, and a number on screen invites being read as one.
        st.markdown(
            f'<div style="color:{COLOR["accent"]}; font-size:var(--lc-text-small); '
            f'font-weight:700; margin-bottom:var(--lc-space-sm);">{reason}</div>',
            unsafe_allow_html=True)

    # THE REASONING, not just the conclusion.
    #
    # calibration_picks publishes the actual comparisons behind the grade
    # ("WHIP: edge Boston Red Sox (1.28 vs 1.55)") and nothing read them,
    # while the card showed a bare letter. On a page whose entire claim is
    # "here is where the model has an opinion", the opinion's basis is the
    # product — a B with no reasons is asking to be trusted, and this site
    # exists not to do that.
    _why = edge_reasons(lead) if lead else []
    if _why:
        st.markdown(
            f'<div style="color:{COLOR["text_muted"]}; '
            f'font-size:var(--lc-text-tiny); line-height:1.5; '
            f'margin-bottom:var(--lc-space-sm);">'
            + "<br>".join(f"\u00b7 {w}" for w in _why) +
            f'</div>', unsafe_allow_html=True)

    for i, g in enumerate(ranked):
        away, home = g.get("away") or "TBD", g.get("home") or "TBD"
        bits = []
        if g.get("edge_lean") and g.get("edge_grade"):
            bits.append(f'Edge {g["edge_grade"]} \u2014 {g["edge_lean"]}')
        if g.get("ou_lean") and g.get("ou_grade"):
            bits.append(f'{g["ou_lean"]} {g["ou_grade"]}')
        _swing, _reasons = park_swing(g)
        bits.extend(_reasons[:2])
        # An unscored game says so rather than showing an empty right
        # column, which reads as "nothing notable here" — a claim the
        # data does not support.
        meta = DOT.join(bits) if bits else "Starters not posted"

        st.markdown(
            f'<div style="display:flex; justify-content:space-between; '
            f'align-items:baseline; gap:12px; flex-wrap:wrap; '
            f'padding:var(--lc-space-sm) var(--lc-space-none); '
            f'border-top:1px solid {COLOR["border"]};">'
            f'<span style="font-weight:700; color:{COLOR["text"]}; '
            f'white-space:nowrap;">{away} @ {home}</span>'
            f'<span style="font-size:var(--lc-text-small); '
            f'color:{COLOR["text_muted"]}; text-align:right;">{meta}</span>'
            f'</div>', unsafe_allow_html=True)

    # THE JUMP IS SPORT-AWARE. Home cannot write lc_sport_seg (rule 4),
    # so opening an MLB page from a page currently showing KBO has to go
    # through _goto_sport, which records the intent for app.py to apply
    # on the next run. _goto would silently write the MLB nav key while
    # leaving the switcher on KBO.
    if CURRENT_SPORT == "MLB":
        _goto("Game Card", "home_best_games_jump",
              label="Open the Game Card \u2192", compact=True)
    else:
        _goto_sport("MLB", "Game Card", "home_best_games_jump",
                    "Open the MLB Game Card \u2192")

    st.markdown(card_close(), unsafe_allow_html=True)


def _render_pulse(record, today):
    """One line of true things about right now: which leagues are on, and
    how much has actually been published."""
    slates = _slate_counts()
    published = sum(len((record.get(b, {}).get(today) or {}).get("picks", []))
                    for b in BOARDS)

    chips = []
    # PER SPORT, derived. This was hardcoded to daily13 and to the word
    # "MLB", so a WNBA session with both its boards published was told
    # "MLB - board published", and an MLB night where HR Edge landed but
    # Daily 13 hadn't yet showed no chip at all.
    for _sp, _pages in SPORT_BOARDS.items():
        _n = sum(1 for _b in _pages if record.get(_b, {}).get(today))
        if _n:
            chips.append((f"{_sp} \u00b7 {_n} board{'s' if _n != 1 else ''} "
                          f"published", COLOR["accent"]))
    for league, (n, ahead) in slates.items():
        # `ahead` is set only when the slate is for a later date than
        # today in that league's own timezone. Naming the date is the
        # whole point: an unlabelled count is indistinguishable from
        # tonight's, which is how the stale-slate bug stayed invisible.
        _when = f" \u00b7 {ahead}" if ahead else ""
        chips.append((f"{league} \u00b7 {n} game{'s' if n != 1 else ''}{_when}",
                      COLOR["cold"]))
    if not chips and not published:
        return

    tail = ""
    if published:
        tail = (f'<span style="color:{COLOR["text_muted"]}; '
                f'font-size:var(--lc-text-caption);">'
                f'{published} picks published today</span>')
    # A wrapping flex rail rather than inline spans separated by spaces:
    # on a phone the chips used to break mid-pill and the trailing count
    # landed on its own orphan line.
    st.markdown(
        f'<div style="display:flex; flex-wrap:wrap; align-items:center; '
        f'gap:var(--lc-space-sm) var(--lc-space-md); '
        f'padding:var(--lc-space-sm) var(--lc-space-none);">'
        + "".join(_chip(t, c, live=True) for t, c in chips)
        + tail + '</div>',
        unsafe_allow_html=True)


def _render_today(record, today):
    """Today's published board, or an honest account of why there isn't one."""
    # SPLIT BY SPORT, don't interleave.
    #
    # This used to be one flat list — every MLB board followed by every
    # WNBA board — poured into cols[i % 3]. On an MLB session that put
    # two WNBA cards in the same grid as the baseball ones, at identical
    # weight, with no way to open either (they aren't reachable from
    # here). Whatever the day's mix happened to be decided the layout.
    _mine_boards = list(_boards_for(CURRENT_SPORT))
    # Grouped BY OWNING SPORT rather than flattened into one "the other
    # sport" bucket, because there is no such thing as one other sport —
    # see SPORT_BOARDS.
    _elsewhere = _boards_elsewhere(CURRENT_SPORT)

    mine = [(b, record[b][today]) for b in _mine_boards
            if record.get(b, {}).get(today)]
    # Boards this sport publishes that have NOT been recorded yet. They
    # used to vanish silently, so an absent HR Edge looked identical to
    # an HR Edge that doesn't exist. Named below instead.
    pending = [b for b in _mine_boards if not record.get(b, {}).get(today)]
    others = [(sp, b, record[b][today])
              for sp, pages in _elsewhere.items() for b in pages
              if record.get(b, {}).get(today)]
    live = mine + others

    if not live:
        with card("home_no_board"):
            st.markdown(
                f'<div style="padding:var(--lc-space-xl); background:{COLOR["surface"]}; '
                f'border:1px solid {COLOR["border"]}; border-radius:var(--lc-radius-lg);">'
                f'<div style="color:{COLOR["text"]}; font-weight:700; '
                f'margin-bottom:var(--lc-space-sm);">Today\'s board isn\'t published yet</div>'
                f'<div style="color:{COLOR["text_muted"]}; font-size:var(--lc-text-caption); '
                f'line-height:1.7;">Picks are locked in once lineups are confirmed \u2014 '
                f'MLB posts those one to three hours before first pitch, so the board is '
                f'recorded at 10:35 and 11:35 AM and 1:05, 5:05 and 7:05 PM ET. The two '
                f'morning runs are there for getaway days \u2014 a 12:35 first pitch has had '
                f'its lineups since about 9:35, and the board used to wait until 1 PM to '
                f'notice. Nothing is shown here before the first run, because '
                f'a pick built off a projected lineup isn\'t the pick this site would have '
                f'made.<br><br>Any board below will build live right now if you don\'t want '
                f'to wait \u2014 it takes a moment, and it\'s the same computation.</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            _mine = _boards_for(CURRENT_SPORT)
            if _mine:
                cols = st.columns(len(_mine))
                for col, (board, page) in zip(cols, _mine.items()):
                    with col:
                        _goto(page, key=f"home_build_{board}")
            else:
                # Named, not assumed. This said "Switch to MLB above"
                # verbatim on every sport that isn't MLB — including
                # WNBA, which publishes two boards of its own.
                _elsewhere = " or ".join(sorted(_boards_elsewhere(CURRENT_SPORT)))
                st.caption(f"{CURRENT_SPORT} doesn't publish a graded board "
                           f"yet \u2014 switch to {_elsewhere} above to build "
                           f"one live.")
        return

    # Column count follows the card count so the last row is never a
    # single card with two empty slots beside it — same rule as the
    # Explore grid below.
    _ncols = 2 if len(mine) == 4 else max(1, min(len(mine), 3))
    cols = st.columns(_ncols)
    for i, (board, entry) in enumerate(mine):
        cfg = BOARDS.get(board, {})
        picks = entry.get("picks", [])
        with cols[i % _ncols]:
            with card(f"home_today_{board}"):
                page = _jump_target(board)
                if page:
                    _goto(page, key=f"home_open_{board}",
                          label=f"{cfg.get('label', board)}  \u2192",
                          compact=True)
                else:
                    st.markdown(
                        f'<div style="font-weight:700; color:{COLOR["text"]}; '
                        f'font-size:var(--lc-text-body);">'
                        f'{cfg.get("label", board)}</div>',
                        unsafe_allow_html=True,
                    )
                # min-height reserves TWO lines. The question text
                # varies by board, so this sentence wraps on some cards
                # and not others — a one-line difference at the top of
                # the card that no amount of padding below it can undo.
                st.markdown(
                    f'<div style="font-size:var(--lc-text-tiny); '
                    f'color:{COLOR["text_muted"]}; line-height:1.5; '
                    f'min-height:3em; margin-bottom:var(--lc-space-sm);">'
                    f'{len(picks)} picks \u00b7 graded on whether the player '
                    f'{cfg.get("question", "hit")}.</div>',
                    unsafe_allow_html=True,
                )
                # Three rows, not six. The full board is one click away
                # on its own page; a home screen that reprints six of
                # every board's rows is not orienting anyone, it is
                # making them read the whole site twice before they have
                # chosen anything. Three is enough to recognise a board
                # and see whether tonight looks interesting.
                #
                # _card_rows pads to that fixed three so this row of
                # cards ends level, and carries the last-night score.
                st.markdown(_card_rows(picks, board), unsafe_allow_html=True)

    # ---- boards this sport publishes that aren't recorded yet ----
    #
    # One line, not a card. A board with no picks used to disappear
    # entirely, so an HR Edge still waiting on lineups looked exactly
    # like an HR Edge that doesn't exist — and the grid quietly changed
    # shape depending on how far into the afternoon it was.
    if pending:
        _names = ", ".join(BOARDS.get(b, {}).get("label", b) for b in pending)
        st.markdown(
            f'<div style="color:{COLOR["text_faint"]}; '
            f'font-size:var(--lc-text-caption); '
            f'padding-top:var(--lc-space-lg);">'
            f'Not published yet: {_names} \u2014 recorded once lineups are '
            f'confirmed.</div>',
            unsafe_allow_html=True,
        )

    # ---- what the OTHER sports published, as cards you can open ----
    #
    # These were rows, not cards, for a good reason: they could not be
    # opened from here, and giving an unopenable board the same card as a
    # live one is the mistake the Explore grid used to make with its
    # "Select WNBA above" tiles. The fix was NOT to promote a dead end
    # back to a card — it was to stop it being a dead end. _goto_sport
    # carries the sport change through app.py, so one click now lands on
    # the board itself.
    #
    # They stay visually distinct all the same. A cross-sport card is
    # keyed card_home_other_* and edged in `cold` rather than `accent`,
    # so "published, elsewhere" reads differently from "published, here"
    # at a glance instead of on inspection. The colour is carrying the
    # fact, which is the same job the demotion to rows used to do.
    if others:
        _sports = sorted({sp for sp, _b, _e in others})
        _where = " and ".join(_sports)
        st.markdown(
            f'<div style="color:{COLOR["text_muted"]}; '
            f'font-size:var(--lc-text-caption); font-weight:600; '
            f'padding:var(--lc-space-2xl) var(--lc-space-none) '
            f'var(--lc-space-sm);">Also published today \u00b7 '
            f'<span style="color:{COLOR["text_faint"]}; font-weight:400;">'
            f'{_where} \u2014 opening one switches sport</span></div>',
            unsafe_allow_html=True,
        )
        _ocols = 2 if len(others) == 4 else max(1, min(len(others), 3))
        cols = st.columns(_ocols)
        for i, (sport, board, entry) in enumerate(others):
            cfg = BOARDS.get(board, {})
            picks = entry.get("picks", [])
            page = SPORT_BOARDS.get(sport, {}).get(board)
            with cols[i % _ocols]:
                with card(f"home_other_{board}"):
                    st.markdown(
                        f'<div class="lc-elsewhere">{sport}</div>',
                        unsafe_allow_html=True,
                    )
                    if page:
                        _goto_sport(sport, page, key=f"home_jump_{board}",
                                    label=f"{cfg.get('label', board)}  \u2192")
                    else:
                        st.markdown(
                            f'<div style="font-weight:700; '
                            f'color:{COLOR["text"]};">'
                            f'{cfg.get("label", board)}</div>',
                            unsafe_allow_html=True,
                        )
                    st.markdown(_card_rows(picks, board),
                                unsafe_allow_html=True)


def _best_call(rows, sums):
    """Last night's most improbable hit — the one on the board with the
    LOWEST league baseline, since clearing a 14% bar is a different
    achievement from clearing a 65% one.

    Returns None when nothing hit, or when no board involved carries a
    measured baseline. Deliberately silent rather than falling back to
    "any hit at all": calling an ordinary result the night's best is the
    small dishonesty that turns a record into marketing.
    """
    best = None
    for board, entry in rows:
        base = (sums.get(board) or {}).get("baseline")
        if base is None:
            continue
        for p in (entry or {}).get("picks", []):
            if p.get("result") != "hit":
                continue
            if best is None or base < best[0]:
                best = (base, board, p)
    return best


def _render_last_night(record, yesterday):
    """The night as a scoreboard: one row per board, in pick order, with
    the detail folded away rather than stacked six cards deep."""
    # ALL_BOARDS, not BOARD_PAGE + WNBA_PAGE. Adding a sport to
    # SPORT_BOARDS now shows up here automatically; the old form silently
    # omitted any board that wasn't baseball's or basketball's.
    rows = [(b, record.get(b, {}).get(yesterday))
            for b in ALL_BOARDS
            if record.get(b, {}).get(yesterday)]

    if not rows:
        st.caption("No board was published yesterday, so there's nothing to "
                   "grade.")
        return

    sums = summary()

    best = _best_call(rows, sums)
    if best:
        base, board, pick = best
        cfg = BOARDS.get(board, {})
        st.markdown(
            f'<div style="background:{COLOR["accent_dim"]}; border:1px solid '
            f'{COLOR["accent_border"]}; border-radius:var(--lc-radius-lg); '
            f'padding:var(--lc-space-lg) var(--lc-space-xl); '
            f'margin-bottom:var(--lc-space-lg);">'
            f'<div style="font-size:var(--lc-text-tiny); color:{COLOR["accent"]}; '
            f'text-transform:uppercase; letter-spacing:0.08em; font-weight:700;">'
            f'Call of the night</div>'
            f'<div style="color:{COLOR["text"]}; font-size:var(--lc-text-body_lg); '
            f'font-weight:700; margin-top:var(--lc-space-hair);">'
            f'{pick.get("name", "")} \u2014 {cfg.get("question", "hit")}</div>'
            f'<div style="color:{COLOR["text_muted"]}; font-size:var(--lc-text-caption); '
            f'margin-top:var(--lc-space-hair);">{cfg.get("label", board)} \u00b7 '
            f'the league average for that outcome is {base:.0f}%</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    _board_rows = []
    for board, entry in rows:
        cfg = BOARDS.get(board, {})
        picks = (entry or {}).get("picks", [])
        hits = sum(1 for p in picks if p.get("result") == "hit")
        total = hits + sum(1 for p in picks if p.get("result") == "miss")

        # "NOT GRADED", never a bare em dash. An em dash reads as "no
        # data" when what it means is "we published these and scored none
        # of them" — the measurement gap this record exists to expose.
        if total:
            score = f"{hits}/{total}"
            score_color = (COLOR["stat_high"] if hits * 2 >= total
                           else COLOR["error"])
        else:
            score = "NOT GRADED"
            score_color = COLOR["warn"]

        base = (sums.get(board) or {}).get("baseline")
        rate = round(hits / total * 100) if total else None
        if rate is not None and base is not None:
            note = (f"{rate}% against a {base:.0f}% league average "
                    f"\u00b7 one night, not a trend")
        elif total:
            note = "graded against this board's own published number"
        else:
            note = "published, not yet scored"

        _board_rows.append(
            f'<div style="display:flex; align-items:center; gap:var(--lc-space-lg); '
            f'padding:var(--lc-space-md) var(--lc-space-none); '
            f'border-bottom:1px solid {COLOR["border_soft"]};">'
            f'<div style="flex:1 1 auto; min-width:0;">'
            f'<div style="color:{COLOR["text"]}; font-weight:700; '
            f'font-size:var(--lc-text-body);">{cfg.get("label", board)}</div>'
            f'<div style="color:{COLOR["text_faint"]}; '
            f'font-size:var(--lc-text-tiny);">{note}</div></div>'
            f'<div style="flex:none;">{_result_dots(picks)}</div>'
            f'<div style="flex:none; min-width:5.5rem; text-align:right; '
            f'font-family:\'JetBrains Mono\',monospace; font-weight:700; '
            f'color:{score_color};">{score}</div>'
            f'</div>')

    st.markdown("".join(_board_rows), unsafe_allow_html=True)

    # ONE expander for the whole night, not one per board.
    #
    # Six collapsed expanders each labelled "<board> - every pick", every
    # one sitting directly under a heading that already said the board's
    # name, read as six grey bars stacked down the page. The label was
    # pure repetition and the chrome outweighed what it hid.
    with st.expander("Every pick from last night"):
        # The whole night in ONE element. This was two st.markdown calls
        # per board plus one per pick — on a six-board night with
        # thirteen Daily 13 picks that is over fifty separate fragments,
        # all of them inside a collapsed expander the reader may never
        # open.
        _detail = []
        for board, entry in rows:
            cfg = BOARDS.get(board, {})
            _detail.append(
                f'<div style="color:{COLOR["gold"]}; font-weight:700; '
                f'font-size:var(--lc-text-caption); text-transform:uppercase; '
                f'letter-spacing:0.06em; padding:var(--lc-space-lg) '
                f'var(--lc-space-none) var(--lc-space-xs);">'
                f'{cfg.get("label", board)}</div>')
            _detail.extend(_pick_row(pick, show_result=True)
                           for pick in (entry or {}).get("picks", []))
        st.markdown("".join(_detail), unsafe_allow_html=True)



def _render_explore():
    """The hook. A nav label says a page exists; this says what question it
    answers, which is the only reason anyone opens a second page."""
    # Only pages reachable from the sport currently selected get a card.
    #
    # A page from another sport used to occupy a full tile identical in
    # size and weight to a live one, its only content the sentence
    # "Select WNBA above to open this." Two dead tiles sat in the grid
    # looking exactly as important as the four working ones. They are
    # one line of text below the grid now, which is what they are worth.
    here = [(p, sp, b) for p, sp, b in EXPLORE if sp == CURRENT_SPORT]
    elsewhere = [(p, sp, b) for p, sp, b in EXPLORE if sp != CURRENT_SPORT]

    st.caption("What each place actually answers.")

    # Column count picked so the last row is never a single card with
    # two empty slots beside it. Four MLB pages in a three-up grid gave
    # 3 + 1, which reads as a layout bug rather than a list that ended.
    _n = len(here) or 1
    _ncols = 2 if _n == 4 else min(_n, 3)
    cols = st.columns(_ncols)
    for i, (page, sport, blurb) in enumerate(here):
        with cols[i % _ncols]:
            with card(f"home_explore_{i}"):
                _goto(page, key=f"home_ex_{i}", label=f"{page}  \u2192",
                      compact=True)
                st.markdown(
                    f'<div style="color:{COLOR["text_muted"]}; '
                    f'font-size:var(--lc-text-caption); line-height:1.6; '
                    f'margin-top:var(--lc-space-xs);">{blurb}</div>',
                    unsafe_allow_html=True,
                )

    if elsewhere:
        # These used to be one dead sentence: "Props Board, Defense
        # Matchup \u2014 switch to WNBA above". _render_today had exactly
        # that dead end for exactly the same two boards, and it was fixed
        # by making them openable rather than by rewording them. Leaving
        # this one behind meant the same page behaved two different ways
        # for the same pair of boards depending on which section you
        # were reading.
        #
        # _goto_sport records the sport change as an intent and lets
        # app.py apply it before the switcher exists \u2014 see the
        # lc_pending_sport comment there. One click lands on the board.
        #
        # Deliberately lighter than the cards above: a link and its
        # blurb, no surface. "Published here" and "published elsewhere"
        # should still read differently at a glance; that difference is
        # just no longer the difference between working and not.
        by_sport = {}
        for page, sport, blurb in elsewhere:
            by_sport.setdefault(sport, []).append((page, blurb))
        for sport, pages in sorted(by_sport.items()):
            st.markdown(
                f'<div style="color:{COLOR["text_muted"]}; '
                f'font-size:var(--lc-text-caption); font-weight:600; '
                f'padding:var(--lc-space-xl) var(--lc-space-none) '
                f'var(--lc-space-sm);">{sport} \u00b7 '
                f'<span style="color:{COLOR["text_faint"]}; '
                f'font-weight:400;">opening one switches sport</span></div>',
                unsafe_allow_html=True,
            )
            _ocols = st.columns(max(1, min(len(pages), 3)))
            for j, (page, blurb) in enumerate(pages):
                with _ocols[j % len(_ocols)]:
                    _goto_sport(sport, page,
                                key=f"home_ex_other_{sport}_{j}",
                                label=f"{page}  \u2192")
                    st.markdown(
                        f'<div style="color:{COLOR["text_muted"]}; '
                        f'font-size:var(--lc-text-caption); '
                        f'line-height:1.6; '
                        f'margin-top:var(--lc-space-xs);">{blurb}</div>',
                        unsafe_allow_html=True,
                    )


def _render_track_record(record):
    """The three numbers that decide whether any of the above is worth
    anything. Deliberately the same figures the Results page opens with —
    summary() is the only place they are computed."""
    sums = summary()
    graded = sum(s.get("total", 0) for s in sums.values())
    if not graded:
        st.caption(
            "No graded picks yet. Tonight's board is graded once the slate "
            "is final, so this fills in from tomorrow."
        )
        return

    days_tracked = len({d for board in record.values() for d in board})
    tracked = [s for s in sums.values() if s.get("total")]

    # _edge_verdict answers one of five ways, and two of them mean "we
    # cannot tell yet" rather than any result. Splitting them here is
    # what lets the tile below say something true.
    def _verdict(s):
        return s.get("verdict") or ""

    measurable = [s for s in tracked
                  if "beating the league baseline" in _verdict(s)
                  or "below the league baseline" in _verdict(s)
                  or "no measurable edge" in _verdict(s)]
    beating = sum(1 for s in measurable if "beating" in _verdict(s))
    below = sum(1 for s in measurable if "below" in _verdict(s))

    cols = st.columns(4)
    with cols[0]:
        st.markdown(_tile("Graded picks", f"{graded:,}"), unsafe_allow_html=True)
    with cols[1]:
        st.markdown(_tile("Days tracked", str(days_tracked)), unsafe_allow_html=True)
    with cols[2]:
        # RED MUST MEAN LOSING, NOT "TOO EARLY".
        #
        # Colouring by verdict was the right instinct and the wrong
        # denominator. `beating / len(tracked)` counted every board that
        # had graded a single pick, so a board _edge_verdict had already
        # refused to judge — "only 22 graded picks, far too few" — landed
        # in the same bucket as one measurably below the baseline, and
        # both painted red. With 227 picks spread over six boards that
        # produced a red 0/6 on the landing page, which is the site
        # calling itself a loser on evidence it had itself decided was
        # insufficient. That is the exact failure this whole engine was
        # written to avoid, reintroduced one layer up.
        #
        # Now the denominator is the boards that CAN be judged, and the
        # colour follows the verdicts rather than their absence: green
        # when every measurable board clears the bar, red only when one
        # is genuinely below it, amber for a real mixed picture, and
        # muted when nothing has enough data yet.
        if not measurable:
            _bl_color = COLOR["text_muted"]
            _bl_value = "\u2014"
            _bl_sub = "no board has enough graded picks to judge yet"
        else:
            _bl_value = f"{beating}/{len(measurable)}"
            _plural = "" if len(measurable) == 1 else "s"
            _bl_sub = f"of {len(measurable)} board{_plural} with enough data"
            if beating == len(measurable):
                _bl_color = COLOR["accent"]
            elif below:
                _bl_color = COLOR["error"]
            elif beating:
                _bl_color = COLOR["stat_high"]
            else:
                _bl_color = COLOR["warn"]
        st.markdown(_tile("Beating baseline", _bl_value, sub=_bl_sub,
                          color=_bl_color),
                    unsafe_allow_html=True)
    with cols[3]:
        # Results is in the MLB nav and in the WNBA subpage nav. The
        # other sports have no page to open, so they get the sentence
        # without a dead button.
        if CURRENT_SPORT in ("MLB", "WNBA"):
            _goto("Results", key="home_open_results",
                  label="Open Results  \u2192", compact=True)
        st.caption("Every pick, graded, with the league rate beside it.")


def _inject_card_css():
    """Flatten the link-style buttons that act as card titles.

    kc_theme sets `.stButton > button { background-color: surface_raised;
    border: 1px solid border }` for every button on the site. That is
    right for an action and wrong for a title that happens to be
    clickable — it drew a bordered box at the top of each of the nine
    cards on this page, which is the same visual weight the full-width
    "Open X" buttons had before they were replaced.

    Scoped to this page's own container keys (home_today_*, home_explore_*)
    rather than to a Streamlit internal, and more specific than the
    global rule, so it wins without touching buttons anywhere else.
    """
    st.markdown(
        "<style>"
        "[class*='st-key-home_'] .stButton > button {"
        "  background: transparent !important; border: none !important;"
        "  padding: 0 !important; min-height: 0 !important;"
        "  text-align: left !important; justify-content: flex-start !important; }"
        "[class*='st-key-home_'] .stButton > button p {"
        f"  color: {COLOR['text']} !important; font-weight: 700 !important;"
        "  text-align: left !important; margin: 0 !important; }"
        "[class*='st-key-home_'] .stButton > button:hover p {"
        f"  color: {COLOR['accent']} !important; }}"
        # Same 1rem-gap problem as the nav: the theme's tightening rule
        # only matches DIRECT children of a vertical block, and a keyed
        # container adds a wrapper — so a card's title sat a full line
        # away from its own first row.
        "[class*='st-key-home_'] div[data-testid='stVerticalBlock'] {"
        "  gap: var(--lc-space-sm) !important; }"

        # ------------------------------------------------------------------
        # The cards are real surfaces now.
        #
        # `card()` returns a container with border=False, so every Today
        # and Explore card was an invisible box: the grid read as loose
        # text in columns, and the three-up layout was carried entirely by
        # whitespace. These give each one a surface, a border and a radius
        # — the same tokens every other panel on the site already uses, so
        # nothing new is invented, it is just applied where it was missing.
        # ------------------------------------------------------------------
        # THE EDGE CARRIES THE FACT.
        #
        # Every card declares its own --lc-edge, and that one variable
        # drives the top rule, the glow behind it and the hover border.
        # Cyan means "this sport, published today"; steel blue means
        # "published, but it lives under another sport". So the colour is
        # doing the work the old row-vs-card demotion did, without
        # stripping the content back to a line of text.
        #
        # The edge is now always visible rather than hover-only. A rule
        # that appears when you are already pointing at the card tells you
        # something you have found out; a rule that is there tells you
        # which cards are worth pointing at.
        # FLAT, like every other card on the site.
        #
        # This block is a LOCAL OVERRIDE of the global card rule, so when
        # the rest of the app went flat the home page did not — it kept
        # its gradient, its border and its shadow, and was the only page
        # still drawing panels. An override that outlives the thing it
        # was overriding is worse than no override.
        #
        # What survives is the part that carries INFORMATION: the
        # coloured top rule, which says whether a card is a live board or
        # a secondary one, and the hover lift, which says a card is
        # clickable. The fill and the shadow said nothing and are gone.
        "[class*='st-key-card_home_'] {"
        f"  --lc-edge: {COLOR['accent']};"
        f"  --lc-edge-dim: {COLOR['accent_dim']};"
        f"  --lc-edge-border: {COLOR['accent_border']};"
        "  background: transparent;"
        "  border: none;"
        "  border-radius: 0;"
        "  padding: var(--lc-space-lg) var(--lc-space-none);"
        "  position: relative; overflow: hidden;"
        "  box-shadow: none;"
        "  transition: transform .18s ease; }"

        "[class*='st-key-card_home_other_'] {"
        f"  --lc-edge: {COLOR['cold']};"
        f"  --lc-edge-dim: {COLOR['cold_dim']};"
        f"  --lc-edge-border: {COLOR['cold_border']}; }}"

        # The rule itself, plus a short wash of the same colour bleeding
        # down from it. The wash is what stops the gradient reading as a
        # flat panel with a stripe glued on top.
        "[class*='st-key-card_home_']::before {"
        "  content: ''; position: absolute; top: 0; left: 0; right: 0;"
        "  height: 2px; background: var(--lc-edge);"
        "  opacity: .55; transition: opacity .18s ease; }"
        # The wash existed to stop the gradient reading as a flat panel
        # with a stripe glued on top. There is no gradient any more, so
        # the wash has nothing to soften — and against a transparent
        # card it IS the panel it was invented to hide. Kept at a
        # fraction of its old strength purely so the rule has something
        # to sit on rather than floating over the page background.
        "[class*='st-key-card_home_']::after {"
        "  content: ''; position: absolute; top: 0; left: 0; right: 0;"
        "  height: 48px; pointer-events: none;"
        "  background: linear-gradient(180deg, var(--lc-edge-dim),"
        "    transparent 90%);"
        "  opacity: .25; transition: opacity .18s ease; }"
        "[class*='st-key-card_home_']:hover::before { opacity: 1; }"
        "[class*='st-key-card_home_']:hover::after { opacity: 1; }"
        "[class*='st-key-card_home_']:hover {"
        "  transform: translateY(-2px); }"

        # Keyboard users get the same signal mouse users do.
        # Keyboard users get the same signal mouse users do. With no
        # border left to colour, the rule above the card brightens
        # instead — same cue, one that still exists.
        "[class*='st-key-card_home_']:focus-within::before {"
        "  opacity: 1; }"
        "[class*='st-key-card_home_']:focus-within::before { opacity: 1; }"

        # The sport badge on a cross-sport card. Small, uppercase, tracked
        # out — it names the destination the card will take you to, which
        # is the one thing a reader needs before clicking something that
        # changes sport underneath them.
        ".lc-elsewhere {"
        "  display: inline-block; font-size: var(--lc-text-micro);"
        "  font-weight: 700; letter-spacing: .14em; text-transform: uppercase;"
        f"  color: {COLOR['cold']}; background: {COLOR['cold_dim']};"
        f"  border: 1px solid {COLOR['cold_border']};"
        "  border-radius: 999px; padding: .1rem .5rem;"
        "  margin-bottom: var(--lc-space-hair); }"

        # The last row of a card (the +N more / last-night strip) sits
        # against the card's own bottom padding rather than a border.
        "[class*='st-key-card_home_'] > div > div > div:last-child > div"
        " > div:last-child { border-bottom: none; }"

        # ------------------------------------------------------------------
        # The live dot on the pulse rail. Two-second breath, and it is
        # switched off entirely under prefers-reduced-motion — an
        # animation nobody asked for is a bug for the readers who cannot
        # tolerate one.
        # ------------------------------------------------------------------
        ".lc-live-dot {"
        "  display: inline-block; width: .45rem; height: .45rem;"
        "  border-radius: 50%; margin-right: .4rem;"
        "  vertical-align: middle; animation: lc-breathe 2s ease-in-out infinite; }"
        "@keyframes lc-breathe { 0%,100% { opacity: 1; } 50% { opacity: .35; } }"
        # RAGGED ROWS are fixed in the MARKUP, not here.
        #
        # This block used to stretch [data-testid='stColumn'] so each
        # card filled the tallest column in its row. It never worked:
        # Streamlit renamed that element in the version requirements.txt
        # pins, the selector matched nothing, and the failure was silent
        # because the page still rendered. _card_rows reserves the space
        # in the content instead. Do not reintroduce a selector-based
        # version of this - guessing at a vendor's internal class names
        # is what cost the last attempt.

        "@media (prefers-reduced-motion: reduce) {"
        "  .lc-live-dot { animation: none; }"
        "  [class*='st-key-card_home_'] { transition: none; }"
        "  [class*='st-key-card_home_']:hover { transform: none; } }"

        # The lift and the shadow are the two things that cost paint on a
        # phone, and a stacked column of cards is where that is felt.
        "@media (hover: none) {"
        "  [class*='st-key-card_home_']:hover { transform: none;"
        "    box-shadow: 0 1px 2px rgba(0,0,0,.35); } }"

        # On a phone the three-up grid is already stacked by Streamlit;
        # tighten the card padding so a stack of six doesn't become six
        # screens of scrolling.
        "@media (max-width: 640px) {"
        "  [class*='st-key-card_home_'] {"
        "    padding: var(--lc-space-md) var(--lc-space-lg); } }"
        "</style>",
        unsafe_allow_html=True,
    )


def render():
    global _RECORD
    today = _today()
    _inject_card_css()
    page_header(
        _greeting(),
        subtitle=("Everything this site published today, how last night's "
                  "picks actually did, and where to look next."),
        eyebrow="LOS CAPPERS",
        accent=COLOR["accent"],
        align="left",
    )
    data_timestamp("Data refreshed", align="left")

    record = _load()
    _RECORD = record

    # THE HERO IS FIRST, AND IT IS FORWARD-LOOKING.
    #
    # This is the position the design rule reserves: above the "Today"
    # tag, everything must be about today, and the top of the page is the
    # strongest claim the site makes. It was previously the pulse rail —
    # true, but a status line, not an argument. Last night's results are
    # deliberately still four sections down, because a headline naming a
    # player and an outcome reads as a suggestion for tonight no matter
    # what label sits above it.
    _n_slate = _render_slate()
    _render_best_games(quiet_if_empty=bool(_n_slate))

    _render_pulse(record, today)

    st.markdown(_section_tag(f"Today \u00b7 {today}"), unsafe_allow_html=True)
    _render_today(record, today)

    st.markdown(_section_tag("Last night"), unsafe_allow_html=True)
    _render_last_night(record, _yesterday())

    # Track record before Explore, on purpose. Explore is a menu; the
    # graded record is the argument. A first-time reader was scrolling
    # past four navigation cards to reach the only thing on this page
    # that distinguishes the site from every other picks account.
    st.markdown(_section_tag("Track record"), unsafe_allow_html=True)
    _render_track_record(record)

    st.markdown(_section_tag("Explore"), unsafe_allow_html=True)
    _render_explore()

    footer()


render()
