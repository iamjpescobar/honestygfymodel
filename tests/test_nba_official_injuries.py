"""
The NBA's official injury report as a second live-injury source (12-31).

Izzy: "can we get injury reports from realsports.io?" -> no public feed;
the league's own report (posted every 15 minutes as a PDF) is where that
news starts. engines/nba_official_injuries reads it; engines/live_injuries
lays it over ESPN's list: the league's word wins for that day's game,
ESPN covers everyone the report doesn't list.

The report text below is copied from real reports (01/27/26, 02/27/26)
as their text extracts: date / time / matchup / team written once and
carried down, "Last, First" names, NOT YET SUBMITTED rows.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - _status reading ESPN before the league's report -> "the league's
    report beats ESPN for tonight" fails
  - the game date not carried (every row on one day) -> "a row for
    tomorrow's game doesn't touch tonight's" fails
  - team names left in the line -> "a team name before the player is not
    part of his name" fails (12-30 version; the 12-31 word-stream parser
    never takes a word without a comma into a last name, so that control
    is now: a suffix not joined -> "'Smith Jr., Jabari' is Jabari Smith Jr."
    fails)
  - (01-01) the report read after ESPN instead of alongside -> "ESPN and
    the league's report are read at the same time" fails
  - (12-31) reading line by line again -> every check on row-per-line text
    fails ("rows read: name -> status, on the right day" first)

12-31 PROBE (Actions, the 04:15 AM report): pypdf hands the real report
back ONE WORD PER LINE ("Fox," / "De'Aaron" / "Out"), so the line parser
read 0 rows (the site stayed on ESPN, as designed). REAL_WORDS below is
the start of that output, verbatim.
"""
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nba_official_injuries as noi  # noqa: E402
from engines import live_injuries as li  # noqa: E402
from engines import availability as av  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


ET = ZoneInfo("America/New_York")
u = noi.slot_urls(datetime(2026, 12, 31, 15, 52, tzinfo=ET), 3)
check("newest slot first: 3:52 PM -> the 3:45 PM report, then 3:30",
      u[0].endswith("Injury-Report_2026-12-31_03_45PM.pdf")
      and u[1].endswith("_03_30PM.pdf") and u[0].startswith("https://ak-static.cms.nba.com/"))
check("midnight and noon are 12 AM / 12 PM",
      noi.slot_urls(datetime(2026, 12, 31, 0, 7, tzinfo=ET), 1)[0].endswith("2026-12-31_12_00AM.pdf")
      and noi.slot_urls(datetime(2026, 12, 31, 12, 10, tzinfo=ET), 1)[0].endswith("_12_00PM.pdf"))
check("stepping back past midnight changes the date",
      noi.slot_urls(datetime(2026, 12, 31, 0, 7, tzinfo=ET), 2)[1].endswith("2026-12-30_11_45PM.pdf"))
check("the label for the page", noi.slot_label(u[0]) == "3:45 PM" and noi.slot_label(None) == "")

TEXT = """Injury Report: 01/27/26 10:45 PM
Page 1 of 10
Game Date Game Time Matchup Team Player Name Current Status Reason
01/27/2026 07:00 (ET) POR@WAS Portland Trail Blazers Avdija, Deni Available Injury/Illness - Low Back; Strain
Vukcevic, Tristan Out Injury/Illness - Left Hamstring; Strain
Whitmore, Cam Out
Injury/Illness - Right Shoulder; Deep
Vein Thrombosis
Young, Trae Out
Injury/Illness - Right Knee; MCL
Strain; Quad Contusion
Injury Report: 01/27/26 10:45 PM
Oubre Jr., Kelly Available
Gibson, Taj Out Coach's Decision
10:00 (ET) LAC@UTA LA Clippers Beal, Bradley Out Injury/Illness - Left Hip; Fracture
Washington Wizards Black, Leaky Questionable G League - Two-Way
Smith Jr., Jabari Doubtful Injury/Illness - Right Ankle; Sprain
Dončić, Luka Probable Injury/Illness - Left Ankle; Sprain
Dallas Mavericks NOT YET SUBMITTED
01/28/2026 07:00 (ET) CHI@IND Chicago Bulls NOT YET SUBMITTED
Indiana Pacers Haliburton, Tyrese Out Injury/Illness - Right Achilles; Tear
"""
REAL_WORDS = """Injury
Report:
12/31/26
04:15
AM
Page
1
of
6
Game
Date
Game
Time
Matchup
Team
Player
Name
Current
Status
Reason
12/31/2026
01:00
(ET)
SAS@CHA
San
Antonio
Spurs
Fox,
De'Aaron
Out
Injury/Illness
-
Right
Hamstring
Strain
Johnson,
Keldon
Out
Injury/Illness
-
Left
Ankle;
Sprain
Charlotte
Hornets
Ball,
LaMelo
Questionable
Injury/Illness
-
Right
Ankle;
Sprain
da
Silva,
Tristan
Probable
Rest
Walker
IV,
Lonnie
Doubtful
Injury/Illness
-
Back;
Spasms
"""
rw = noi.parse(REAL_WORDS).get("2026-12-31", {})
check("the REAL report's text, one word per line (12-31 probe), reads",
      rw.get("deaaronfox") == "Out" and rw.get("keldonjohnson") == "Out"
      and rw.get("lameloball") == "Questionable" and len(rw) == 5)
check("particles and suffixes stay in the last name ('da Silva,' 'Walker IV,')",
      rw.get(av.name_key("Tristan da Silva")) == "Probable"
      and rw.get(av.name_key("Lonnie Walker IV")) == "Doubtful")
check("the header's two-digit date is not a game date", set(noi.parse(REAL_WORDS)) == {"2026-12-31"})

rep = noi.parse(TEXT)
d27, d28 = rep.get("2026-01-27", {}), rep.get("2026-01-28", {})
check("rows read: name -> status, on the right day",
      d27.get("deniavdija") == "Available" and d27.get("tristanvukcevic") == "Out"
      and d27.get("camwhitmore") == "Out" and d27.get("traeyoung") == "Out"
      and d27.get("tajgibson") == "Out")
check("a team name before the player is not part of his name",
      d27.get("bradleybeal") == "Out" and d27.get("leakyblack") == "Questionable"
      and not any("clippers" in k or "wizards" in k for k in d27))
check("'Smith Jr., Jabari' is Jabari Smith Jr.; accents fold like ESPN's names",
      d27.get(av.name_key("Jabari Smith Jr.")) == "Doubtful"
      and d27.get(av.name_key("Kelly Oubre Jr.")) == "Available"
      and d27.get(av.name_key("Luka Doncic")) == "Probable")
check("a row for tomorrow's game sits on tomorrow, and NOT YET SUBMITTED adds nobody",
      d28 == {"tyresehaliburton": "Out"} and "tyresehaliburton" not in d27)
check("headers and wrapped reasons add nobody", len(d27) == 10)

# fetch: the newest slot that reads; an unreadable one is skipped
calls = []


def oget(url):
    calls.append(url)
    return TEXT if len(calls) == 2 else None     # current slot not posted yet


r2, url = noi.fetch(datetime(2026, 1, 27, 22, 50, tzinfo=ET), _get=oget)
check("fetch tries the current slot, then the one before",
      url and url.endswith("_10_30PM.pdf") and calls[0].endswith("_10_45PM.pdf") and r2 == rep)
check("too few readable rows counts as unreadable",
      noi.fetch(datetime(2026, 1, 27, 22, 50, tzinfo=ET),
                _get=lambda u: "01/27/2026 x Young, Trae Out") == ({}, None))
_t = iter([0, 0, 20, 20, 20, 20, 20, 20, 20, 20])
n_calls = []
noi.fetch(datetime(2026, 1, 27, 22, 50, tzinfo=ET),
          _get=lambda u: n_calls.append(u) or None, _clock=lambda: next(_t))
check("a page never waits past the time budget", len(n_calls) == 1)

# the PDF route: a real PDF written with reportlab reads back to the same rows
try:
    import io
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=letter)
    y = 750
    for ln in TEXT.replace("Dončić", "Doncic").splitlines():
        c.drawString(30, y, ln)
        y -= 14
    c.save()
    rp = noi.parse(noi.pdf_text(buf.getvalue()))
    check("a PDF reads back to the same rows", rp.get("2026-01-27", {}).get("bradleybeal") == "Out"
          and rp.get("2026-01-28") == {"tyresehaliburton": "Out"})
except ImportError:
    print("skip reportlab not installed")

# live_injuries: the league's word first, for that day's game
espn = {"injuries": [{"injuries": [
    {"athlete": {"id": "1", "displayName": "Deni Avdija"}, "status": "Out"},
    {"athlete": {"id": "2", "displayName": "Scoot Henderson"}, "status": "Out"}]}]}
li._CACHE.clear()
f, ok, _ = li.feed("nba", now=1000.0, _get=lambda u: espn,
                   _oget=lambda u: TEXT if u.endswith(noi.slot_urls()[0][-12:]) else TEXT)
games = [{"start_et": "2026-01-27T19:00:00-05:00",
          "away_props": [{"pid": "1", "name": "Deni Avdija", "status": "Out"},
                         {"pid": "3", "name": "Trae Young", "status": ""},
                         {"pid": "2", "name": "Scoot Henderson", "status": ""}],
          "home_props": [{"pid": "9", "name": "Tyrese Haliburton", "status": ""}]}]
g2, out = li.overlay(games, f, "nba")
names = [p["name"] for p in g2[0]["away_props"]]
check("the league's report beats ESPN for tonight",
      "Deni Avdija" in names and "Trae Young" not in names
      and next(p for p in g2[0]["away_props"] if p["name"] == "Deni Avdija")["status"] == "Available")
check("ESPN still covers players the report doesn't list", "Scoot Henderson" not in names)
check("a row for tomorrow's game doesn't touch tonight's",
      [p["name"] for p in g2[0]["home_props"]] == ["Tyrese Haliburton"])
check("ruled out since the morning lists the report's rule-outs",
      any(x.startswith("Trae Young") for x in out))
li._CACHE.clear()
f3, ok3, _ = li.feed("nba", now=2000.0, _get=lambda u: (_ for _ in ()).throw(OSError()),
                     _oget=lambda u: TEXT)
check("ESPN down, the league's report up: the check still runs", ok3 and f3.get("official_by_day"))
li._CACHE.clear()
f4, _, _ = li.feed("nba", now=3000.0, _get=lambda u: espn)
check("a test stub for ESPN never reaches for the real report", "official_by_day" not in f4)
li.LAST["nba"] = {"ok": True, "read_at": 0, "out": [], "official_at": "3:45 PM"}
check("the page's line says the report was read", "the NBA's 3:45 PM report" in li.note("nba"))
li._CACHE.clear()
li.LAST.clear()

# 01-01: both sources at once — a page waits for the slower, not the sum
import time as _time  # noqa: E402
li._CACHE.clear()
_t0 = _time.time()
f5, ok5, _ = li.feed("nba", now=5000.0,
                     _get=lambda u: (_time.sleep(0.8), espn)[1],
                     _oget=lambda u: (_time.sleep(0.8), TEXT)[1])
_dt = _time.time() - _t0
check("ESPN and the league's report are read at the same time (01-01)",
      ok5 and f5.get("official_by_day") and _dt < 1.5)
li._CACHE.clear()

req = (ROOT / "requirements.txt").read_text()
check("pypdf is pinned", "\npypdf==" in req)
page = (ROOT / "app" / "views" / "Parlay_Of_The_Day.py").read_text()
check("the parlay page's OUT flag reads the league's report too", 'f.get("official_by_day")' in page)

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
