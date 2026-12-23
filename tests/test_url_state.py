"""
The research boxes survive a page reload (12-23) — engines/url_state and
its use in app.py (?w=<json>&d=<ET date>).

Izzy: after switching apps the page came back but "resetting" — Safari
reloads the tab, a reload is always a new session, and only ?sport=&page=
were remembered. Now the boxes ride in the URL too, restored the same day.

Runs the REAL app.py in AppTest with the login stubbed (as
test_remember_place). Checked in a real browser too: Passing yards +
Sunday Night chosen, page reloaded -> both still chosen.

Plain script — exits non-zero on failure.

Negative controls, confirmed red by exit code when written (rule 4):
  - the same-day check removed -> "yesterday's boxes are not restored"
    fails
  - PERSIST matching every key -> "never the bet slip, the view or a
    data editor's state" fails
"""
import sys
import textwrap
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
sys.path.insert(0, str(APP))
from engines import url_state as us  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


state = {"nbap_stat": "Rebounds", "nbap_side": "Under", "nbap_grade_f": ("A", "B"),
         "nbs_game": 3, "nbs_p0": 5, "nbs_l0_5_pts": 21.5, "nfl_proj_final": True,
         "parlay": {"legs": [1]}, "lc_view": "sport", "bf_price_editor": {"edited_rows": {}},
         "nhlc_mkt": None, "nbap_x": object()}
got = us.pick(state)
check("the research boxes are picked (incl. the parlay legs), tuples as lists",
      got == {"nbap_stat": "Rebounds", "nbap_side": "Under", "nbap_grade_f": ["A", "B"],
              "nbs_game": 3, "nbs_p0": 5, "nbs_l0_5_pts": 21.5, "nfl_proj_final": True})
check("never the bet slip, the view or a data editor's state",
      not any(k in got for k in ("parlay", "lc_view", "bf_price_editor")))
check("round trip", us.decode(us.encode(got)) == got)
check("a malformed or hand-edited address restores nothing",
      us.decode("{not json") == {} and us.decode('["x"]') == {} and us.decode(None) == {}
      and us.decode('{"lc_view":"home","parlay":1}') == {})
big = {f"nbs_l{i}_x": float(i) for i in range(400)}
check("the address stays short (longest values dropped first)",
      0 < len(us.encode(big)) <= us.MAX_CHARS)

# --- the real app ------------------------------------------------------------
from streamlit.testing.v1 import AppTest  # noqa: E402

stub = Path("/tmp/_lc_urlstate_stub.py")
stub.write_text(textwrap.dedent(f"""
    import sys, runpy
    sys.path.insert(0, {str(APP)!r})
    import auth
    auth.require_login = lambda: None
    runpy.run_path({str(APP / "app.py")!r}, run_name="__main__")
"""))
today = datetime.now(ZoneInfo("America/New_York")).date().isoformat()
w = us.encode({"nbap_stat": "Rebounds", "nbap_side": "Under", "nbs_game": 2})


def run(params, state=None):
    at = AppTest.from_file(str(stub), default_timeout=120)
    for k, v in params.items():
        at.query_params[k] = v
    for k, v in (state or {}).items():
        at.session_state[k] = v
    at.run()
    return at


at = run({"sport": "NBA", "page": "Props", "w": w, "d": today})
ss = at.session_state
check("a new session restores today's boxes with the page",
      ss["lc_sub_NBA"] == "Props" and ss["nbap_stat"] == "Rebounds" and ss["nbap_side"] == "Under"
      and ss["nbs_game"] == 2)
at = run({"sport": "NBA", "page": "Props", "w": w, "d": "2020-01-01"})
check("yesterday's boxes are not restored (the page still is)",
      at.session_state["lc_sub_NBA"] == "Props" and "nbs_game" not in at.session_state)
at = run({"sport": "NBA", "page": "Props", "w": "{garbage", "d": today})
check("a broken address never breaks the page", at.session_state["lc_view"] == "sport")
at = run({}, state={"lc_view": "sport", "lc_sport": "NHL", "lc_sport_seg": "NHL",
                    "lc_sub_NHL": "Model", "nhlc_mkt": "Points over 0.5", "nhlc_count": "Top 48"})
wq = at.query_params.get("w")
wq = wq[0] if isinstance(wq, list) else wq
check("the URL follows the boxes you set, stamped with today",
      us.decode(wq).get("nhlc_mkt") == "Points over 0.5"
      and us.decode(wq).get("nhlc_count") == "Top 48"
      and at.query_params.get("d") in (today, [today]))

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
