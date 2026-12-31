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

_DATE = re.compile(r"^(\d{2})/(\d{2})/(\d{4})$")
_SUFFIX = {"jr.", "sr.", "ii", "iii", "iv", "v"}
_PARTICLES = {"da", "de", "del", "della", "di", "du", "la", "le", "van", "von", "der", "st."}
_FIRST_MAX = 3            # first names run 1-3 words ("Karl-Anthony", "De'Aaron")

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
    """{ 'YYYY-MM-DD': {name_key: status} } from the report's text.

    Reads it as one stream of words, so it works however the PDF text
    comes out: one row per line, or (12-31 probe, the real report through
    pypdf) ONE WORD PER LINE. A player is the word that ends in a comma
    ("Fox,") — plus the word before it when that one is a suffix ("Smith
    Jr.,") or a particle ("da Silva,") — then 1-3 first-name words, then a
    status. The game date is carried down from the last one written; team
    names, times, matchups and reasons never end in a comma, so they are
    never part of a name."""
    w = str(text or "").split()
    out, day, i = {}, None, 0
    while i < len(w):
        m = _DATE.match(w[i])
        if m:
            day = f"{m.group(3)}-{m.group(1)}-{m.group(2)}"
            i += 1
            continue
        tok = w[i]
        if day and tok.endswith(",") and len(tok) > 1:
            last = [tok[:-1]]
            if tok[:-1].lower() in _SUFFIX and i >= 1:
                last.insert(0, w[i - 1])
                if i >= 2 and w[i - 2].lower() in _PARTICLES:
                    last.insert(0, w[i - 2])
            elif i >= 1 and w[i - 1].lower() in _PARTICLES:
                last.insert(0, w[i - 1])
            for k in range(1, _FIRST_MAX + 1):
                if i + k < len(w) and w[i + k] in STATUSES:
                    first = " ".join(w[i + 1:i + k])
                    if first:
                        out.setdefault(day, {})[av.name_key(full_name(" ".join(last), first))] = \
                            w[i + k]
                    i += k
                    break
        i += 1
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
