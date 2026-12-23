"""
Grading the public betting splits (12-23) — do "follow the money" / "fade
the public" actually win, at the prices DraftKings had?

The archive (splits_log.py) keeps each game's last PRE-GAME snapshot:
bets % and handle % per side for moneyline / spread / total, WITH the
DraftKings odds of that moment. splits_grade.py (daytime job) attaches the
final score from ESPN; this module scores fixed betting systems on it, in
units at those odds — profit, not just win rate, because a system that
backs underdogs can win 40% and still make money (or 55% of favourites and
lose).

THE SYSTEMS (fixed in advance, never tuned on the results):
  money_dog    moneyline UNDERDOG whose money share beats its bet share by
               10+ points (favourites draw money by price alone — a -400
               bet risks 4x — so only the dog side means anything)
  money_lead   spread / total side whose money share beats its bet share by
               10+ points
  fade_public  moneyline side with 25% of the bets or fewer
  every_dog    every moneyline underdog — the BASELINE the dog systems must
               beat (a system is only interesting if it beats this)

WHAT COUNTS AS AN EDGE. Nothing until there are enough games: with ~50
bets, ROI swings +-25% on luck alone. "edge" needs n >= MIN_N AND the ROI
two standard errors clear of zero. Until then the honest word is "too few".

Pure — no network.
"""
import math
import re
from datetime import datetime

from engines import splits as sp

GAP = 0.10
FADE = 0.25
MIN_N = 300
SYSTEMS = ("money_dog", "money_lead", "fade_public", "every_dog")
LABEL = {"money_dog": "Money beats bets by 10+ on the underdog (moneyline)",
         "money_lead": "Money beats bets by 10+ (spread / total)",
         "fade_public": "Fade the public: side with 25% of bets or fewer (moneyline)",
         "every_dog": "Every moneyline underdog (baseline)"}

_WHEN = re.compile(r"(\d{1,2})/(\d{1,2}) · (\d{1,2}):(\d\d) (AM|PM)")


def start_time(entry):
    """The game's ET start from DK's 'Sat 12/12 · 5:10 PM ET', with the year
    from the snapshot (a January game snapped in December rolls over)."""
    m = _WHEN.search(entry.get("when") or "")
    if not m or not entry.get("date_et"):
        return None
    mo, dd, hh, mi, ap = m.groups()
    h = int(hh) % 12 + (12 if ap == "PM" else 0)
    y = int(entry["date_et"][:4])
    if int(mo) < int(entry["date_et"][5:7]) - 6:
        y += 1
    try:
        return datetime(y, int(mo), int(dd), h, int(mi))
    except ValueError:
        return None


def pre_game(entry):
    """True only when the snapshot was taken before the start (in-game odds
    would make any system look better or worse than it is)."""
    st = start_time(entry)
    try:
        f = datetime.fromisoformat(entry.get("fetched_at_et") or "")
    except ValueError:
        return False
    return st is not None and f < st


def final_from(entry, events):
    """(away_score, home_score) for this game from ESPN scoreboard events
    (each: {'away': name, 'home': name, 'away_abbr', 'home_abbr',
    'away_score', 'home_score', 'final': bool}), or None if not found or
    not final."""
    for ev in events or []:
        if not ev.get("final"):
            continue
        mine = {"away": ev.get("away"), "home": ev.get("home"),
                "away_abbr": ev.get("away_abbr"), "home_abbr": ev.get("home_abbr")}
        if sp.match(mine, [entry]) is entry:
            try:
                return float(ev["away_score"]), float(ev["home_score"])
            except (KeyError, TypeError, ValueError):
                return None
    return None


def profit(odds, outcome):
    """Units won on a 1-unit bet: outcome 1 win, 0 push, -1 loss."""
    if outcome == 0:
        return 0.0
    if outcome < 0:
        return -1.0
    return odds / 100.0 if odds > 0 else 100.0 / abs(odds)


def _num(sel):
    m = re.search(r"([+-]?\d+(?:\.\d+)?)\s*$", sel or "")
    return float(m.group(1)) if m else None


def outcome(entry, market, row):
    """1 / 0 / -1 for one side of one market, or None if it cannot be read."""
    res = entry.get("result")
    if not res:
        return None
    a, h = res["away"], res["home"]
    if market == "moneyline":
        if row["sel"] == entry["away"]:
            return 1 if a > h else (-1 if a < h else 0)
        if row["sel"] == entry["home"]:
            return 1 if h > a else (-1 if h < a else 0)
        return None
    if market == "spread":
        line = _num(row["sel"])
        name = re.sub(r"\s*[+-]?\d+(?:\.\d+)?\s*$", "", row["sel"]).strip()
        if line is None:
            return None
        if name == entry["away"]:
            m = a + line - h
        elif name == entry["home"]:
            m = h + line - a
        else:
            return None
        return 1 if m > 0 else (-1 if m < 0 else 0)
    if market == "total":
        line = _num(row["sel"])
        if line is None:
            return None
        tot = a + h
        s = row["sel"].strip().lower()
        if s.startswith("over"):
            return 1 if tot > line else (-1 if tot < line else 0)
        if s.startswith("under"):
            return 1 if tot < line else (-1 if tot > line else 0)
    return None


def picks(entry):
    """[(system, market, row)] — every bet each system makes on this game."""
    out = []
    mk = entry.get("markets") or {}
    ml = mk.get("moneyline") or []
    if len(ml) == 2 and all(r.get("odds") is not None for r in ml):
        dog = max(ml, key=lambda r: r["odds"])
        fav = min(ml, key=lambda r: r["odds"])
        if dog is not fav:
            out.append(("every_dog", "moneyline", dog))
            if dog["handle"] - dog["bets"] >= GAP:
                out.append(("money_dog", "moneyline", dog))
        for r in ml:
            if r["bets"] <= FADE:
                out.append(("fade_public", "moneyline", r))
    for m in ("spread", "total"):
        for r in mk.get(m) or []:
            if r.get("odds") is not None and r["handle"] - r["bets"] >= GAP:
                out.append(("money_lead", m, r))
    return out


def report(archives):
    """{league or 'all': {system: {n, w, l, p, units, roi, se, verdict}}}
    over every graded, pre-game entry. archives: {league: {eid: entry}}."""
    acc = {}
    for lg, arc in (archives or {}).items():
        for e in (arc or {}).values():
            if not e.get("result") or not pre_game(e):
                continue
            for sysname, market, row in picks(e):
                o = outcome(e, market, row)
                if o is None:
                    continue
                pr = profit(row["odds"], o)
                for key in (lg, "all"):
                    acc.setdefault(key, {}).setdefault(sysname, []).append((o, pr))
    out = {}
    for key, by in acc.items():
        out[key] = {}
        for s, rs in by.items():
            n = len(rs)
            units = sum(p for _o, p in rs)
            roi = units / n if n else 0.0
            sd = math.sqrt(sum((p - roi) ** 2 for _o, p in rs) / (n - 1)) if n > 1 else None
            se = sd / math.sqrt(n) if sd is not None else None
            if n < MIN_N or se is None:
                verdict = "too few"
            elif roi - 2 * se > 0:
                verdict = "edge"
            elif roi + 2 * se < 0:
                verdict = "loses"
            else:
                verdict = "no edge"
            out[key][s] = {"n": n, "w": sum(1 for o, _p in rs if o > 0),
                           "l": sum(1 for o, _p in rs if o < 0),
                           "p": sum(1 for o, _p in rs if o == 0),
                           "units": round(units, 2), "roi": round(roi, 4),
                           "se": None if se is None else round(se, 4), "verdict": verdict}
    return out
