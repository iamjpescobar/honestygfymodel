"""Parlay of the Day (12-27) — Izzy's ticket: heavy legs (-500 or
shorter), 14 of them, plus a 5-leg version from the same ranking, picked
by what the record says costs least (engines/parlay_day says what was
measured). Logged before the first game by parlay_day_log.py in the
Slate Picks job and graded the next night; this page reads that file
and calls nothing.
"""
import json

import pandas as pd
import streamlit as st

from styles.kc_theme import COLOR, card, footer, how_to_read, page_header
from engines import parlay_day as pdy
from engines import slate_guard as sg
from engines import model_math as mm
from engines.live_sync import sync_latest_button

page_header("Parlay of the Day", "Heavy legs, the cheapest stats first — and its real record",
            eyebrow="NBA · NHL · NFL", align="left")
sync_latest_button(key="sync_parlay_of_the_day", include_data_package=True)


@st.cache_data(ttl=600, show_spinner=False)
def _log():
    """The newest log.json under the published data or the repo's."""
    best = {}
    for root in (sg._PUBLISHED, sg._REPO):
        p = root / "parlay" / "log.json"
        try:
            js = json.loads(p.read_text())
        except Exception:  # noqa: BLE001
            continue
        if max(js or {"": 0}) > max(best or {"": 0}):
            best = js
    return best


how_to_read([
    ("The +2000 ticket", "At least +2000, never more than 16 legs: legs are added by how much "
                         "price each buys for the least measured cost, until the ticket pays "
                         "+2000. No leg is heavier than -500 (your rule); lighter than -200 "
                         "isn't measured, so it's left out. On DK's prices that is usually "
                         "about 8 legs near -200 (2+ threes, 1+ shots) — the legs that have "
                         "cost the least."),
    ("The 5-leg ticket", "The comparison: the 5 cheapest legs, each at the heaviest rung "
                         "allowed (nearest -500). The record shows which does better."),
    ("NFL", "Your markets (passing, rushing, receptions, receiving, RB rush + rec), each at "
            "the 80% safe line, one leg per team. DraftKings' saved NFL ladders have no "
            "prices yet, so those legs say Check FanDuel and are priced at what they're "
            "worth (-400): take a leg only at -400 or better."),
    ("Price says / Honest chance", "Price says is the chance the ticket's price implies; "
                                   "honest chance is after each leg's measured cost. A +2000 "
                                   "ticket wins about 1 night in 25 however it's built — the build only "
                                   "decides how much it costs you over time."),
    ("What it skips", "Tested on 7,402 graded legs (12-30): nothing we look at — the "
                      "projection's cushion, matchups, his last 10 — picked winners against "
                      "the book's price. Three things picked losers in both halves of "
                      "December, so they're left out: NBA D-grade matchups, NBA players who "
                      "cleared the line in 0-4 of their last 10, and NHL legs where our "
                      "projection is at or under the book's own line."),
    ("Price", "FD = FanDuel's price (where you bet), used whenever FanDuel posts that line; "
              "DK = DraftKings' when FanDuel doesn't. The costs were measured on DK's prices."),
    ("When it's picked", "Rebuilt at each run of the day's pick job until the first game "
                         "starts, then frozen — that frozen ticket is what gets graded."),
])

_q = str(st.query_params.get("sport") or "").upper()
lg = st.segmented_control("League", ["NBA", "NHL", "NFL"],
                          default=_q if _q in ("NHL", "NFL") else "NBA",
                          key="pod_league", width="content") or "NBA"
lgk = lg.lower()
log = _log()
# NFL has no slate_guard vocabulary; its ticket day is the ET date (the
# pick job logs on ET too)
today = (sg.today_for(lgk) if lgk != "nfl" else
         __import__("datetime").datetime.now(__import__("zoneinfo").ZoneInfo(
             "America/New_York")).strftime("%Y-%m-%d"))
entry = (log.get(today) or {}).get(lgk)


SIZE_NAMES = {"2000": "+2000 ticket", "5": "5-leg ticket", "14": "14-leg ticket (12-27 only)"}


def _now_out(legs, league):
    """12-30: {pid} of legs whose player ESPN's live list now has OUT — the
    ticket freezes at the first tip, so a later rule-out must be flagged
    here (the same check every NBA page runs; read every 10 minutes)."""
    try:
        from engines import live_injuries as li
        from engines import availability as av
        f, ok, _ = li.feed(league)
        if not ok:
            return set()
        obd = f.get("official_by_day") or {}          # 12-31: the NBA's own report first
        return {x["pid"] for x in legs or []
                if av.is_out(li._status({"pid": x["pid"], "name": x["name"]}, f,
                                        obd.get(str(x.get("start") or "")[:10])))}
    except Exception:  # noqa: BLE001
        return set()


def _legs_df(legs, graded=None, out=()):
    res = {(x["pid"], x["stat"]): x for x in (graded or [])}
    rows = []
    for x in legs:
        g = res.get((x["pid"], x["stat"])) or {}
        row = {"Player": x["name"], "Team": x["team"], "Game": x["game"],
               "Bet": f'{int(float(x["line"]) + 0.5)}+ {pdy.STAT_LABEL.get(x["stat"], x["stat"])}',
               "Price": (f'{x.get("book") or "DK"} {mm.fmt_american(x["price"])}'
                         if x.get("priced", True)
                         else f'check FanDuel (worth {mm.fmt_american(x["price"])})'),
               "Stat's cost": (f'{100 * x["cost"]:+.1f}%' if x.get("priced", True)
                               else "not measured")}
        if x["pid"] in out:
            row["Player"] = f'⚠ OUT — {x["name"]}'
        if graded is not None:
            row["Result"] = {"hit": f'✓ {g.get("actual"):g}' if g.get("actual") is not None else "✓",
                             "miss": f'✗ {g.get("actual"):g}' if g.get("actual") is not None else "✗",
                             "void": "void"}.get(g.get("result"), "")
        rows.append(row)
    return pd.DataFrame(rows)


def _ticket_line(legs):
    t = pdy.ticket(legs)
    if not t["n"]:
        return ""
    unpriced = sum(1 for x in legs if not x.get("priced", True))
    lead = (f'<b>{t["n"]} legs at {mm.fmt_american(t["american"])}</b>'
            + (f' if FanDuel pays the worth-it price on {unpriced} unpriced leg'
               f'{"s" if unpriced > 1 else ""}' if unpriced else ""))
    return (f'{lead} · price says '
            f'{100 * t["dk"]:.1f}% · honest chance <b>{100 * t["est"]:.1f}%</b> · back per \\$1 '
            f'over time <b style="color:{COLOR["error"] if t["ret"] < 1 else COLOR["stat_high"]};">'
            f'\\${t["ret"]:.2f}</b>')


with card("pod_today"):
    st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">Today · {lg}</div>',
                unsafe_allow_html=True)
    if not entry:
        st.info(f"No {lg} ticket logged for today yet. The pick job builds it (five runs a day, "
                "the first around 9:30 AM ET in winter, often later) once today's slate and the "
                "books' prices are in. On an early slate (a 1 PM or 2 PM start) the ticket can "
                "land after the first games: it then uses only the games that haven't started.")
    else:
        _lo = entry.get("live_out")
        if "live_out" not in entry:          # built before 12-30: no live check
            _chk = "using the morning's injury statuses"
        elif _lo is None:
            _chk = "the live injury list could not be read — morning statuses"
        elif _lo:
            _chk = "after the live injury check — ruled out since the morning: " + ", ".join(_lo)
        else:
            _chk = "after the live injury check — no new rule-outs"
        st.caption(f'Built {entry["at"][11:16]} ET from the last saved prices, {_chk} · '
                   f'frozen at the first game ({(entry.get("first_start") or "")[11:16]} ET). '
                   'A player ruled out after that is flagged below. Check each price in the app '
                   'before you bet.')
        _sk = entry.get("skipped_started") or 0
        if _sk:
            st.warning(f"Built after {_sk} of today's game{'s' if _sk != 1 else ''} had already "
                       "started (an early slate), so the ticket uses only the games that hadn't.")
        for size in [k for k in SIZE_NAMES if k in (entry.get("tickets") or {})]:
            legs = (entry.get("tickets") or {}).get(size) or []
            short = ""
            if size == "2000" and legs and (pdy.ticket(legs)["american"] or 0) < 2000:
                short = " — the slate didn't have enough legs to reach +2000 in 16"
            elif size != "2000" and 0 < len(legs) < int(size):
                short = f" — only {len(legs)} legs qualified tonight"
            st.markdown(f"**{SIZE_NAMES[size]}**" + short)
            if not legs:
                st.caption("No legs qualified.")
                continue
            st.markdown(_ticket_line(legs), unsafe_allow_html=True)
            _out = set() if entry.get("graded") else _now_out(legs, lgk)
            if _out:
                st.warning("Ruled out since this ticket was built: "
                           + ", ".join(x["name"] for x in legs if x["pid"] in _out)
                           + ". FanDuel and DraftKings void a leg whose player doesn't play — "
                             "the ticket pays on the rest. Swap it or leave it, but don't count it.")
            st.dataframe(_legs_df(legs, (entry.get("graded") or {}).get(size, {}).get("legs"),
                                  _out),
                         hide_index=True, width="stretch", height=36 * (len(legs) + 1) + 4)

with card("pod_record"):
    st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">The record · '
                f'{lg}</div>', unsafe_allow_html=True)
    lg_log = {d: {lgk: v[lgk]} for d, v in log.items() if lgk in (v or {})}
    for size in SIZE_NAMES:
        r = pdy.record(lg_log, size)
        if not r["n"]:
            if size != "14":
                st.markdown(f"**{SIZE_NAMES[size]}:** no graded tickets yet.")
            continue
        st.markdown(f'**{SIZE_NAMES[size]}:** {r["won"]}-{r["lost"]} · {r["units"]:+.2f} units at 1 unit '
                    f'a ticket · legs hit {r["leg_hits"]}/{r["legs"]} '
                    f'({100 * r["leg_hits"] / max(r["legs"], 1):.1f}%)')
    past = [(d, v[lgk]) for d, v in sorted(lg_log.items(), reverse=True)
            if (v[lgk].get("graded") or {})][:14]
    if past:
        rows = []
        for d, e in past:
            row = {"Day": d}
            for size in SIZE_NAMES:
                g = (e.get("graded") or {}).get(size) or {}
                if not g and size == "14":
                    continue
                live = [x for x in g.get("legs") or [] if x.get("result") in ("hit", "miss")]
                row[SIZE_NAMES[size]] = (f'{g.get("result", "—")} {g.get("units", 0):+.2f}u · '
                                      f'{sum(x["result"] == "hit" for x in live)}/{len(live)}'
                                      if g else "—")
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("A +2000 ticket wins about 1 night in 25, so weeks of losses are normal before "
               "the record says anything; the 14-leg ticket ran 12-27 only (Izzy's first "
               "version). Not in it yet: alt spreads and the NHL +2.5 puck line (no saved "
               "prices), NHL saves (too few priced legs to measure).")

footer()
