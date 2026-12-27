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
            eyebrow="NBA · NHL", align="left")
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
    ("The legs", "Every leg is an over DraftKings prices between -500 and -800, one per "
                 "player, at most 3 from one game. Shown as DK shows them: 5+ means over 4.5."),
    ("How they're picked", "By the stat that has cost the least at these prices on DK's own "
                           "saved lines (assists and R+A first, anything with points last). Our "
                           "projection gets no say: on these legs it didn't pick winners."),
    ("DK says / Honest chance", "DK says is the chance the ticket's price implies. Honest "
                                "chance takes off each leg's measured cost: it's lower on "
                                "purpose."),
    ("Back per $1", "What the ticket returns per $1 over time at the honest chance. Under $1 "
                    "means it loses over time; the record below says whether that's right."),
    ("When it's picked", "Rebuilt at each run of the day's pick job until the first game "
                         "starts, then frozen — that frozen ticket is what gets graded."),
])

_q = str(st.query_params.get("sport") or "").upper()
lg = st.segmented_control("League", ["NBA", "NHL"], default="NHL" if _q == "NHL" else "NBA",
                          key="pod_league", width="content") or "NBA"
lgk = lg.lower()
log = _log()
today = sg.today_for(lgk)
entry = (log.get(today) or {}).get(lgk)


def _legs_df(legs, graded=None):
    res = {(x["pid"], x["stat"]): x for x in (graded or [])}
    rows = []
    for x in legs:
        g = res.get((x["pid"], x["stat"])) or {}
        row = {"Player": x["name"], "Team": x["team"], "Game": x["game"],
               "Bet": f'{int(float(x["line"]) + 0.5)}+ {pdy.STAT_LABEL.get(x["stat"], x["stat"])}',
               "DK price": mm.fmt_american(x["price"]),
               "Stat's cost": f'{100 * x["cost"]:+.1f}%'}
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
    return (f'<b>{t["n"]} legs at {mm.fmt_american(t["american"])}</b> · DK says '
            f'{100 * t["dk"]:.1f}% · honest chance <b>{100 * t["est"]:.1f}%</b> · back per \\$1 '
            f'over time <b style="color:{COLOR["error"] if t["ret"] < 1 else COLOR["stat_high"]};">'
            f'\\${t["ret"]:.2f}</b>')


with card("pod_today"):
    st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">Today · {lg}</div>',
                unsafe_allow_html=True)
    if not entry:
        st.info(f"No {lg} ticket logged for today yet. It's built by the pick job "
                "(10:35 AM, 11:35 AM, 1:05, 5:05 and 7:05 PM ET) once tonight's slate and "
                "DraftKings' prices are in.")
    else:
        st.caption(f'Built {entry["at"][11:16]} ET from DraftKings\' last saved prices · frozen '
                   f'at the first game ({(entry.get("first_start") or "")[11:16]} ET). Check each '
                   'price in the DK app and the injury news before you bet: prices and '
                   'statuses move after this was built.')
        for size in ("14", "5"):
            legs = (entry.get("tickets") or {}).get(size) or []
            st.markdown(f"**{size}-leg ticket**" + (
                f" — only {len(legs)} legs qualified tonight (-500 to -800, one per player, "
                "3 per game)" if 0 < len(legs) < int(size) else ""))
            if not legs:
                st.caption("No legs qualified.")
                continue
            st.markdown(_ticket_line(legs), unsafe_allow_html=True)
            st.dataframe(_legs_df(legs, (entry.get("graded") or {}).get(size, {}).get("legs")),
                         hide_index=True, width="stretch", height=36 * (len(legs) + 1) + 4)

with card("pod_record"):
    st.markdown(f'<div class="pf-card-title" style="color:{COLOR["gold"]};">The record · '
                f'{lg}</div>', unsafe_allow_html=True)
    lg_log = {d: {lgk: v[lgk]} for d, v in log.items() if lgk in (v or {})}
    for size in ("14", "5"):
        r = pdy.record(lg_log, size)
        if not r["n"]:
            st.markdown(f"**{size}-leg:** no graded tickets yet.")
            continue
        st.markdown(f'**{size}-leg:** {r["won"]}-{r["lost"]} · {r["units"]:+.2f} units at 1 unit '
                    f'a ticket · legs hit {r["leg_hits"]}/{r["legs"]} '
                    f'({100 * r["leg_hits"] / max(r["legs"], 1):.1f}%)')
    past = [(d, v[lgk]) for d, v in sorted(lg_log.items(), reverse=True)
            if (v[lgk].get("graded") or {})][:14]
    if past:
        rows = []
        for d, e in past:
            row = {"Day": d}
            for size in ("14", "5"):
                g = (e.get("graded") or {}).get(size) or {}
                live = [x for x in g.get("legs") or [] if x.get("result") in ("hit", "miss")]
                row[f"{size}-leg"] = (f'{g.get("result", "—")} {g.get("units", 0):+.2f}u · '
                                      f'{sum(x["result"] == "hit" for x in live)}/{len(live)}'
                                      if g else "—")
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption("Before this page existed, a fair replay (each night ranked on earlier nights "
               "only, Dec 16–26, NBA) had the legs hitting 88.7% where DK priced 87.2% — about "
               "what the price says. Ten nights says nothing about a 14-leg ticket; give it "
               "weeks. Not in it yet: alt spreads and the NHL +2.5 puck line (no saved DK "
               "prices), NFL props (DK saved since 12-26, not graded yet), NHL points (too few "
               "heavy-priced legs to measure).")

footer()
