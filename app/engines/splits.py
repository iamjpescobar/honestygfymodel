"""
Public betting splits (12-12) — DraftKings' own Bets % (tickets) and
Handle % (money) per side, from DraftKings Network's free splits page:
    https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/

Measured first (splits_probe.py, run 2026-12-12): the numbers are in the
page's HTML. Each game is a "tb-se-title" block — the title link reads
"AWAY Team @ HOME Team" (NHL as text; NBA / NFL with a logo image before
each name) and links to sportsbook.draftkings.com/event/<id> — then market
sections ("Moneyline", "Spread" / "Puck Line" / "Run Line", "Total"), each
with two "tb-slipline" rows: selection, odds, handle %, bets %.

WHAT THIS IS NOT. Splits are DraftKings' own customers — the most
recreational book in the US. They are context, not a pick: VSiN's
multi-year study of these same splits finds the betting majority does not
win long-run, with exceptions. The site shows them uncoloured and archives
each game's last pre-game snapshot (splits_log.py) so "fade / follow the
public" can be graded on our own results before it is ever a signal.

Pure — no network, no streamlit. parse() reads a page; match() pairs a
parsed game with one of our games by team nickname.
"""
import json
import re
from html import unescape
from pathlib import Path

URL = "https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/"
# DraftKings event-group ids — read off the page's own links / probe run
EVENT_GROUP = {"nfl": "88808", "nba": "42648", "nhl": "42133"}
# today's games for the nightly leagues; the NFL page lists the week
DATE_WINDOW = {"nba": "today", "nhl": "today", "nfl": "n7days"}
MARKET = {"moneyline": "moneyline", "spread": "spread", "puck line": "spread",
          "run line": "spread", "total": "total"}

_TITLE = re.compile(r'class="tb-se-title flex')
_EVENT = re.compile(r"sportsbook\.draftkings\.com/event/(\d+)")
_LOGO = re.compile(r"/static/logos/teams/[a-z]+/([A-Za-z0-9]+)\.png")
_SECTION = re.compile(r'<div class="py-2\.5[^"]*">')
_ROW = re.compile(r'tb-slipline[^>]*>(.*?)</div>\s*<div>\s*<a[^>]*>(.*?)</a>\s*</div>\s*'
                  r'<div>\s*(\d{1,3})%.*?<div>\s*(\d{1,3})%', re.S)


def _text(s):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _odds(s):
    s = _text(s).replace("−", "-").replace("–", "-").replace("+", "")
    try:
        return int(s)
    except ValueError:
        return None


def parse(html):
    """[{eid, away, home, away_abbr, home_abbr, when, markets: {moneyline|spread|total:
    [{sel, odds, handle, bets}, ...]}}] — handle / bets as shares 0-1. Games
    whose title cannot be read are skipped, never guessed."""
    starts = [m.start() for m in _TITLE.finditer(html or "")]
    out = []
    for i, a in enumerate(starts):
        blk = html[a:starts[i + 1] if i + 1 < len(starts) else len(html)]
        h5 = re.search(r"<h5[^>]*>(.*?)</h5>", blk, re.S)
        if not h5:
            continue
        title = _text(h5.group(1))
        if " @ " not in title:
            continue
        away, home = (x.strip() for x in title.split(" @ ", 1))
        logos = _LOGO.findall(h5.group(1))
        ev = _EVENT.search(h5.group(1))
        when = re.search(r"</h5>\s*<span[^>]*>(.*?)</span>", blk, re.S)
        g = {"eid": ev.group(1) if ev else None, "away": away, "home": home,
             "away_abbr": (logos[0] if len(logos) == 2 else away.split(" ")[0]).upper(),
             "home_abbr": (logos[1] if len(logos) == 2 else home.split(" ")[0]).upper(),
             "when": _text(when.group(1)) if when else "", "markets": {}}
        secs = list(_SECTION.finditer(blk))
        for j, s in enumerate(secs):
            body = blk[s.end():secs[j + 1].start() if j + 1 < len(secs) else len(blk)]
            lab = re.match(r"\s*<div[^>]*>(.*?)</div>", body, re.S)
            key = MARKET.get(_text(lab.group(1)).lower()) if lab else None
            if not key:
                continue
            rows = [{"sel": _text(m.group(1)), "odds": _odds(m.group(2)),
                     "handle": int(m.group(3)) / 100.0, "bets": int(m.group(4)) / 100.0}
                    for m in _ROW.finditer(body)]
            if len(rows) == 2:
                g["markets"][key] = rows
        if g["markets"]:
            out.append(g)
    return out


def pages(html):
    """The page numbers the splits table links to (["1", "2"]), or []."""
    return sorted(set(re.findall(r"tb_page=(\d+)", html or "")), key=int)


def nickname(dk_name):
    """'MIL Bucks' -> 'bucks'; 'VGK Golden Knights' -> 'golden knights'."""
    parts = str(dk_name or "").split(" ", 1)
    return (parts[1] if len(parts) == 2 else parts[0]).strip().lower()


def _same_team(dk_name, dk_abbr, our_name, our_abbr):
    nick = nickname(dk_name)
    on = str(our_name or "").strip().lower()
    if nick and on and (on == nick or on.endswith(" " + nick)):
        return True
    return bool(dk_abbr) and str(dk_abbr).upper() == str(our_abbr or "").upper()


def match(game, split_games):
    """The parsed splits game for one of OUR games (away / home display
    names + abbreviations), or None. Both sides must match, in order."""
    for s in split_games or []:
        if (_same_team(s["away"], s.get("away_abbr"), game.get("away"), game.get("away_abbr"))
                and _same_team(s["home"], s.get("home_abbr"), game.get("home"),
                               game.get("home_abbr"))):
            return s
    return None


def moneyline_pair(s):
    """{'bets': (away, home), 'money': (away, home)} from a matched game's
    moneyline, sides found by name (DraftKings lists the favourite first,
    not the away team), or None."""
    rows = (s or {}).get("markets", {}).get("moneyline") or []
    if len(rows) != 2:
        return None
    by = {}
    for r in rows:
        if r["sel"] == s["away"]:
            by["away"] = r
        elif r["sel"] == s["home"]:
            by["home"] = r
    if set(by) != {"away", "home"}:
        return None
    return {"bets": (by["away"]["bets"], by["home"]["bets"]),
            "money": (by["away"]["handle"], by["home"]["handle"])}


def load(league, roots):
    """The latest snapshot splits_log.py committed: {fetched_at_et, games}
    or None. roots: data directories to try, newest snapshot wins."""
    best = None
    for root in roots:
        try:
            p = json.loads((Path(root) / "splits" / f"{league}.json").read_text())
        except Exception:  # noqa: BLE001
            continue
        if best is None or (p.get("fetched_at_et") or "") > (best.get("fetched_at_et") or ""):
            best = p
    return best
