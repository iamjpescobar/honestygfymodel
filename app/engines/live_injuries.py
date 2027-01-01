"""
The live injury check (10-14) — what the boards learn AFTER the nightly.

The nightly reads every injury tag once, in the morning (engines/
availability). A skater ruled out at morning skate, a receiver downgraded
Saturday, an NFL inactive posted 90 minutes before kickoff — all of that
lands after the build, and until today the boards kept showing them.

Every NHL and NFL page now loads its slate through load_slate_live /
load_week_live: the nightly's slate, with ESPN's league injury list read
again (at most every LIVE_TTL seconds) laid over it.

  - Out / IR / Suspended NOW -> the player leaves the props, the
    goalies and the card, and is listed as "out since this morning".
  - Questionable / Day-to-day NOW -> his row keeps its number and
    carries the tag (the flag every board already prints).

A tag never changes a chance. It decides who is on the board — rule 1
still governs the numbers. A failed fetch changes nothing and says so.
"""
import copy
import time

from engines import availability as av

LIVE_TTL = 600            # seconds between reads of ESPN's list
FAIL_TTL = 120            # a failed read is retried sooner
TIMEOUT = 6               # per host; a page never waits long on ESPN
_CACHE = {}               # league -> (read_at, feed, ok)

_HOSTS = ("https://site.web.api.espn.com/apis/site/v2/sports/{sp}/{lg}/injuries",
          "https://site.api.espn.com/apis/site/v2/sports/{sp}/{lg}/injuries")
_PATHS = {"nhl": ("hockey", "nhl"), "nfl": ("football", "nfl"),
          "nba": ("basketball", "nba")}


def _fetch(league, _get=None):
    import requests
    sp, lg = _PATHS[league]
    for url in _HOSTS:
        try:
            if _get:
                data = _get(url.format(sp=sp, lg=lg))
            else:
                r = requests.get(url.format(sp=sp, lg=lg), timeout=TIMEOUT,
                                 headers={"User-Agent": "Mozilla/5.0"})
                r.raise_for_status()
                data = r.json()
            feed = av.parse_injury_feed(data)
            if feed["by_id"] or feed["by_name"]:
                return feed, True
        except Exception:  # noqa: BLE001 — next host, then nothing
            continue
    return {"by_id": {}, "by_name": {}}, False


def _official(_oget=None):
    """12-31: the NBA's own report (engines/nba_official_injuries) —
    ({game date: {name_key: status}}, '4:45 PM' or '')."""
    try:
        from engines import nba_official_injuries as noi
        rep, url = noi.fetch(_get=_oget)
        return rep, noi.slot_label(url)
    except Exception:  # noqa: BLE001 — ESPN alone, as before
        return {}, ""


def feed(league, now=None, _get=None, _oget=None):
    """(feed, ok, read_at) — cached LIVE_TTL seconds (FAIL_TTL on failure).
    NBA: the league's own report rides along as feed["official_by_day"]
    (read for real only when _get is not a test stub, or _oget is given)."""
    now = now if now is not None else time.time()
    hit = _CACHE.get(league)
    if hit and now - hit[0] < (LIVE_TTL if hit[2] else FAIL_TTL):
        return hit[1], hit[2], hit[0]
    want_off = league == "nba" and (_get is None or _oget is not None)
    box = {}
    th = None
    if want_off:
        # 01-01: read the NBA's report WHILE ESPN is read, not after it —
        # the worst-case wait on a page was ESPN's (2 x 6 s) PLUS the
        # report's (up to ~14 s); now it is the longer of the two.
        import threading
        th = threading.Thread(target=lambda: box.update(r=_official(_oget)), daemon=True)
        th.start()
    f, ok = _fetch(league, _get)
    if th is not None:
        th.join(timeout=16)
        rep, at = box.get("r") or ({}, "")
        if rep:
            f = dict(f, official_by_day=rep, official_at=at)
            ok = True
    _CACHE[league] = (now, f, ok)
    return f, ok, now


def _status(p, f, off=None):
    """The league's report first (that day's game), then ESPN's list."""
    nk = av.name_key(p.get("name"))
    return ((off or {}).get(nk)
            or (f.get("by_id") or {}).get(str(p.get("pid") or p.get("id") or ""))
            or (f.get("by_name") or {}).get(nk))


def _apply(rows, f, newly_out, label, removed=None, off=None):
    keep = []
    for p in rows or []:
        st = _status(p, f, off)
        if st and av.is_out(st):
            if not av.is_out(p.get("status")):
                newly_out.append(f"{p.get('name')} ({st})")
                if removed is not None:
                    removed.append(p)
            continue
        if st and st != p.get("status"):
            p = dict(p, status=st, status_live=True)
        keep.append(p)
    return keep


def overlay(games, f, league):
    """A copy of the slate with the live tags laid over it, and the names
    ruled out since the nightly (each game gets "{side}_out_live")."""
    games = copy.deepcopy(games or [])
    lists = {"nhl": ("props", "goalie_props", "skaters", "goalies"),
             "nba": ("props",)}.get(league, ("players",))
    total = []
    for g in games:
        off = ((f.get("official_by_day") or {})
               .get(str(g.get("start_et") or g.get("kickoff_et") or "")[:10]))
        for side in ("away", "home"):
            newly = []
            removed = []
            for k in lists:
                key = f"{side}_{k}"
                if key in g:
                    g[key] = _apply(g[key], f, newly, k, removed if k == "props" else None, off)
            if removed and league == "nba":
                # the rows themselves (minutes, projection) — what the NBA
                # teammate-out bump needs (engines/nba_view.load, 10-30)
                g[f"{side}_out_live_rows"] = [
                    {"pid": r.get("pid"), "name": r.get("name"), "min": r.get("min"),
                     "mu": dict(r.get("mu") or {})} for r in removed]
            if newly:
                g[f"{side}_out_live"] = sorted(set(newly))
                g[f"{side}_held_out"] = sorted(set((g.get(f"{side}_held_out") or [])
                                                   + [f"{n} — since this morning" for n in newly]))
                total += newly
    return games, sorted(set(total))


# ----------------------------------------------------------------------
# What the pages call
# ----------------------------------------------------------------------
LAST = {}                 # league -> {"ok", "read_at", "out": [...]} for the note


def load_slate_live(league="nhl"):
    from engines.slate_guard import load_slate
    games, d, cur = load_slate(league)
    if not games:
        return games, d, cur
    f, ok, at = feed(league)
    games, out = overlay(games, f, league) if ok else (games, [])
    LAST[league] = {"ok": ok, "read_at": at, "out": out, "official_at": f.get("official_at")}
    return games, d, cur


def load_week_live():
    from engines.nfl_week import load_week
    wk, state = load_week()
    if not wk or not wk.get("games"):
        return wk, state
    f, ok, at = feed("nfl")
    games, out = overlay(wk["games"], f, "nfl") if ok else (wk["games"], [])
    LAST["nfl"] = {"ok": ok, "read_at": at, "out": out}
    return dict(wk, games=games), state


def note(league):
    """The one line a page prints about the live check, or ''."""
    from datetime import datetime
    from zoneinfo import ZoneInfo
    x = LAST.get(league)
    if not x:
        return ""
    t = datetime.fromtimestamp(x["read_at"], ZoneInfo("America/New_York")).strftime("%-I:%M %p")
    if not x["ok"]:
        return f"Live injury check unavailable right now ({t}) — showing this morning's report."
    if x.get("official_at"):
        t = f"{t} ET (ESPN + the NBA's {x['official_at']} report)"
    else:
        t = f"{t} ET"
    if not x["out"]:
        return f"Live injury check {t}: nobody ruled out since this morning's build."
    return (f"Live injury check {t}: ruled out since this morning — "
            + ", ".join(x["out"]) + ". Removed from every board.")


def render_note(league):
    """Print the live-check line on a page (warning colour when someone was
    ruled out since the nightly)."""
    import streamlit as st
    txt = note(league)
    if not txt:
        return
    x = LAST.get(league) or {}
    if x.get("out"):
        # 12-11: one compact line that opens to the names, instead of a
        # banner as tall as three cards
        from html import escape
        from styles.kc_theme import COLOR
        n = len(x["out"]) if hasattr(x["out"], "__len__") else None
        # 01-01: "since this morning" read as new news; it is anyone OUT now
        # whom the morning build still had on the board (12-31: Fox, out for
        # weeks, was listed because the build had no status for him).
        head = (f"\u26a0 {n} out that the morning numbers still had \u2014 removed from every board"
                if n else "\u26a0 Out, but still in the morning numbers \u2014 removed from every board")
        st.markdown(
            f'<details style="border:1px solid {COLOR["warn_border"]};border-radius:8px;'
            f'padding:6px 12px;margin:2px 0 10px;background:{COLOR["warn_dim"]};">'
            f'<summary style="cursor:pointer;color:{COLOR["warn"]};font-weight:600;'
            f'font-size:.9rem;">{escape(head)}</summary>'
            f'<div style="color:{COLOR["text"]};font-size:.88rem;margin-top:6px;">'
            f'{escape(txt)}</div></details>', unsafe_allow_html=True)
    else:
        st.caption(txt)
