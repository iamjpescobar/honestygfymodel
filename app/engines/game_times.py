"""Start times beside every game picker (01-01, Izzy: "add the start times
in the games picker for all leagues just like it shows on the simulator").

The simulators show "AWAY @ HOME  7:30 PM". The other pages keep their game
VALUE as "AWAY @ HOME" (it filters the board and is what a reload restores),
and show the time through the picker's format_func, so nothing that reads
the choice changes. Times are ET, as the payload writes them.
"""
from datetime import datetime


def time_of(g):
    """'7:30 PM' (NBA / NHL time_et), 'Sun 1:00 PM' style for the NFL
    (kick date + time, or its kickoff label), else from start_et; '' when
    the game has none (missing is not midnight)."""
    g = g or {}
    t = g.get("time_et") or ""
    if not t and g.get("kick_time_et"):
        d = str(g.get("kick_date_et") or "")
        try:                                   # '2027-01-02' -> 'Sat 1/2'
            d = datetime.strptime(d, "%Y-%m-%d").strftime("%a %-m/%-d")
        except ValueError:
            pass
        t = f"{d} {g['kick_time_et']}".strip()
    if not t:
        t = g.get("kickoff_label") or ""
    if not t and g.get("start_et"):
        try:
            t = datetime.fromisoformat(str(g["start_et"])).strftime("%-I:%M %p")
        except ValueError:
            t = ""
    return t


def matchup(g):
    return f"{g.get('away_abbr') or g.get('away')} @ {g.get('home_abbr') or g.get('home')}"


def times(games):
    """{'AWAY @ HOME': '7:30 PM'} for the slate."""
    return {matchup(g): time_of(g) for g in games or []}


def show(label, tmap):
    """The picker's display: 'AWAY @ HOME  7:30 PM' (label alone when the
    time is unknown, or for 'All games')."""
    t = (tmap or {}).get(label)
    return f"{label}  {t}" if t else label


def by_start(labels, games):
    """The labels in start order (the simulators' order), unknown times last."""
    start = {matchup(g): str(g.get("start_et") or g.get("kickoff_et") or "9999")
             for g in games or []}
    return sorted(labels, key=lambda lab: (start.get(lab, "9999"), lab))


def by_time_in_label(labels):
    """Labels that carry their time ('BOS @ CHI  3:00 PM') in start order —
    for pages whose game names already include it (Long Shots). Labels
    without a readable time go last."""
    def key(lab):
        try:
            return (0, datetime.strptime(lab.rsplit("  ", 1)[1], "%I:%M %p").strftime("%H:%M"), lab)
        except (IndexError, ValueError):
            return (1, "", lab)
    return sorted(labels, key=key)
