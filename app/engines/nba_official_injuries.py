"""
The NBA's own injury report (12-31) — a second, faster source for the
live injury check.

Izzy (12-31): "can we get injury reports from realsports.io?" Real has no
public feed; the league's filing is where that news starts. Teams must
file it (the game-day report between 11 a.m. and 1 p.m. local, 8-10 a.m.
for tips at 5 p.m. or earlier), and the league republishes the whole list
every 15 minutes, all day, as a PDF at a fixed address:

  https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-01-27_10_45PM.pdf

One row per listed player:
  Game Date | Game Time | Matchup | Team | Player Name | Current Status | Reason
with the date / time / matchup / team written once and carried down, and
"Last, First" names ("Smith Jr., Jabari"). Statuses: Available, Probable,
Questionable, Doubtful, Out. A team that hasn't filed yet reads "NOT YET
SUBMITTED".

This module only READS the report: fetch() finds the newest one (it tries
the current 15-minute slot, then earlier ones), parse() turns its text
into {game date: {name_key: status}}. engines/live_injuries lays it over
ESPN's list for the NBA: the league's word wins for tonight's game,
ESPN's list covers everyone the report doesn't (long-term injuries).

A status never changes a chance (rule 1): it decides who is on the board.
Anything unreadable -> {} and the check falls back to ESPN alone. A row
whose name matches no player on the slate does nothing.
"""
import re
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from engines import availability as av

ET = ZoneInfo("America/New_York")
URL = "https://ak-static.cms.nba.com/referee/injury/Injury-Report_{d}_{hh}_{mm}{ap}.pdf"
SLOT_MIN = 15             # the league posts every 15 minutes
MAX_SLOTS = 8             # look back at most 2 hours for the newest report
TIMEOUT = 5               # per try
BUDGET = 9.0              # seconds, all tries together: a page never waits long
MIN_ROWS = 3              # fewer readable rows than this = treat as unreadable

STATUSES = ("Available", "Probable", "Questionable", "Doubtful", "Out")

TEAMS = ("Atlanta Hawks", "Boston Celtics", "Brooklyn Nets", "Charlotte Hornets",
         "Chicago Bulls", "Cleveland Cavaliers", "Dallas Mavericks", "Denver Nuggets",
         "Detroit Pistons", "Golden State Warriors", "Houston Rockets", "Indiana Pacers",
         "LA Clippers", "Los Angeles Clippers", "Los Angeles Lakers", "Memphis Grizzlies",
         "Miami Heat", "Milwaukee Bucks", "Minnesota Timberwolves", "New Orleans Pelicans",
         "New York Knicks", "Oklahoma City Thunder", "Orlando Magic", "Philadelphia 76ers",
         "Phoenix Suns", "Portland Trail Blazers", "Sacramento Kings", "San Antonio Spurs",
         "Toronto Raptors", "Utah Jazz", "Washington Wizards")

_DATE = re.compile(r"\b(\d{2})/(\d{2})/(\d{4})\b")
_TIME = re.compile(r"\b\d{2}:\d{2}\s*\(ET\)\s*")
_MATCHUP = re.compile(r"\b[A-Z]{2,3}@[A-Z]{2,3}\b\s*")
_TEAM = re.compile("|".join(re.escape(t) for t in sorted(TEAMS, key=len, reverse=True)))
# letters in any alphabet ("Dončić"), apostrophes, dots, hyphens, spaces
_ROW = re.compile(r"^\s*(?P<last>[^\W\d_][\w'.\- ]*?), (?P<first>[^\W\d_][\w'.\- ]*?) "
                  r"(?P<st>" + "|".join(STATUSES) + r")\b")
_HEADER = re.compile(r"Injury Report:|Page \d+ of \d+|Game Date|Player Name")


def slot_urls(now=None, n=MAX_SLOTS):
    """The report addresses to try, newest first: the current 15-minute
    slot, then each one before it."""
    now = (now or datetime.now(ET)).astimezone(ET)
    t = now.replace(minute=now.minute - now.minute % SLOT_MIN, second=0, microsecond=0)
    out = []
    for _ in range(n):
        h12 = t.hour % 12 or 12
        out.append(URL.format(d=t.strftime("%Y-%m-%d"), hh=f"{h12:02d}", mm=f"{t.minute:02d}",
                              ap="AM" if t.hour < 12 else "PM"))
        t -= timedelta(minutes=SLOT_MIN)
    return out


def full_name(last, first):
    """'Smith Jr., Jabari' -> 'Jabari Smith Jr.'"""
    return f"{first.strip()} {last.strip()}".strip()


def parse(text):
    """{ 'YYYY-MM-DD': {name_key: status} } from the report's text. The
    game date is carried down from the last row that wrote one."""
    out, day = {}, None
    for raw in str(text or "").splitlines():
        line = raw.strip()
        if not line or _HEADER.search(line):
            continue
        m = _DATE.search(line)
        if m:
            day = f"{m.group(3)}-{m.group(1)}-{m.group(2)}"
            line = line[m.end():]
        line = _TIME.sub("", line)
        line = _MATCHUP.sub("", line)
        line = _TEAM.sub("", line).strip()
        if not day or "NOT YET SUBMITTED" in line:
            continue
        r = _ROW.match(line)
        if r:
            out.setdefault(day, {})[av.name_key(full_name(r.group("last"), r.group("first")))] = \
                r.group("st")
    return out


def pdf_text(data):
    import io
    from pypdf import PdfReader
    return "\n".join((pg.extract_text() or "") for pg in PdfReader(io.BytesIO(data)).pages)


def fetch(now=None, _get=None, _clock=time.monotonic):
    """(report, url) for the newest report that reads, or ({}, None).
    _get(url) -> bytes or None (tests)."""
    t0 = _clock()
    for url in slot_urls(now):
        if _clock() - t0 > BUDGET:
            break
        try:
            if _get:
                data = _get(url)
            else:
                import requests
                r = requests.get(url, timeout=TIMEOUT, headers={"User-Agent": "Mozilla/5.0"})
                data = r.content if r.status_code == 200 else None
            if not data:
                continue
            rep = parse(pdf_text(data) if isinstance(data, bytes) else data)
            if sum(len(v) for v in rep.values()) >= MIN_ROWS:
                return rep, url
        except Exception:  # noqa: BLE001 — the next older slot, then nothing
            continue
    return {}, None


def slot_label(url):
    """'4:45 PM' from a report address, '' when there is none."""
    m = re.search(r"_(\d{2})_(\d{2})(AM|PM)\.pdf$", url or "")
    return f"{int(m.group(1))}:{m.group(2)} {m.group(3)}" if m else ""
