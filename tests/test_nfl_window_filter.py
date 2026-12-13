"""
NFL Projections: research the slate by kickoff window (12-13) — Early 1 PM
/ Late 4 PM / Sunday Night / Monday Night ... (nfl_week.window_options,
WINDOW_LABEL; the filter on NFL_Projections).

Plain script — exits non-zero on failure. No network.

Negative control, confirmed red by exit code when written (rule 4):
window_options sorted alphabetically -> "windows come in the order the
week plays them" fails ("Monday Night" would lead).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
from engines import nfl_week as nw  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


opts = nw.window_options(["Monday Night", "Sunday Late", "Sunday Early", "Sunday Early",
                          "Sunday Night", ""])
check("windows come in the order the week plays them, each once, blanks dropped",
      opts == ["Sunday Early", "Sunday Late", "Sunday Night", "Monday Night"])
check("labels say the kickoff time", nw.WINDOW_LABEL["Sunday Early"] == "Early · 1 PM"
      and nw.WINDOW_LABEL["Sunday Late"] == "Late · 4 PM")
check("an unknown window still appears (last), never dropped",
      nw.window_options(["Sunday Early", "Christmas"]) == ["Sunday Early", "Christmas"])
src = (ROOT / "app" / "views" / "NFL_Projections.py").read_text()
check("the page filters every row by the chosen window, 'All' by default",
      'st.segmented_control(\n                "Kickoff", ["All"] + _wins, default="All"' in src
      and 'rows = [r for r in rows if r["_window"] == _pick]' in src)
check("a chosen window whose games went final falls back to All (no stale value)",
      'st.session_state["nfl_proj_window"] = "All"' in src)
check("the filter sits after 'hide final' and before the cards and table",
      src.index("hide_final = st.toggle") < src.index('"Kickoff"') < src.index("_fc.card(r, market)"))

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
