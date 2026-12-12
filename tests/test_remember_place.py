"""
Where you were survives a dropped connection (12-12).

Izzy, mid-research on NBA Props, kept getting sent to Home: Safari drops
the connection while the iPad sleeps or the tab is in the background, and
past Streamlit's disconnectedSessionTTL (default 120 s) the next tap starts
a NEW session, which landed on Home. Two fixes, both checked here:
  1. app/.streamlit/config.toml holds a dropped session for an hour.
  2. app.py writes ?sport=&page= to the URL and a new session reads it back.

Runs the real app.py through Streamlit's AppTest with the login gate
stubbed (a stand-in script; no network for the routing itself).

Plain script — exits non-zero on failure.

Negative controls, confirmed red by exit code when written (rule 4):
  - the restore block removed -> "a new session with ?sport=NBA&page=Props
    lands on NBA Props, not Home" fails
  - the per-page _remember_place(...) calls removed -> "the URL follows the
    page you are on" fails

"""
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
sys.path.insert(0, str(APP))

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


# --- 1. the hour-long hold ----------------------------------------------------
from streamlit import config  # noqa: E402

config._main_script_path = str(APP / "app.py")
config.get_config_options(force_reparse=True)
check("a dropped session is held for an hour (Streamlit default: 120 s)",
      config.get_option("server.disconnectedSessionTTL") >= 3600)

# --- 2. the URL memory, on the real app.py -----------------------------------
from streamlit.testing.v1 import AppTest  # noqa: E402

STUB = textwrap.dedent(f"""
    import sys, runpy
    sys.path.insert(0, {str(APP)!r})
    import auth
    auth.require_login = lambda: None          # the login gate is not under test
    runpy.run_path({str(APP / "app.py")!r}, run_name="__main__")
""")
stub = Path("/tmp/_lc_place_stub.py")
stub.write_text(STUB)


def run(params=None, state=None):
    at = AppTest.from_file(str(stub), default_timeout=120)
    for k, v in (params or {}).items():
        at.query_params[k] = v
    for k, v in (state or {}).items():
        at.session_state[k] = v
    at.run()
    return at


at = run({"sport": "NBA", "page": "Props"})
ss = at.session_state
check("a new session with ?sport=NBA&page=Props lands on NBA Props, not Home",
      ss["lc_view"] == "sport" and ss["lc_sport"] == "NBA" and ss["lc_sub_NBA"] == "Props")
check("...and the URL keeps saying so", at.query_params.get("sport") in ("NBA", ["NBA"])
      and at.query_params.get("page") in ("Props", ["Props"]))

at = run({"sport": "MLB", "page": "Model"})
check("MLB's rail page comes back too",
      at.session_state["lc_view"] == "sport" and at.session_state["lc_active_page"] == "Model")

at = run()
check("no address: a new session still opens on Home, and Home leaves the URL bare",
      at.session_state["lc_view"] == "home" and not at.query_params.get("sport"))

at = run({"sport": "CURLING", "page": "x"})
check("an unknown sport in the URL falls through to Home", at.session_state["lc_view"] == "home")

at = run(state={"lc_view": "sport", "lc_sport": "NHL", "lc_sport_seg": "NHL",
                "lc_sub_NHL": "Model"})
check("the URL follows the page you are on",
      at.query_params.get("sport") in ("NHL", ["NHL"])
      and at.query_params.get("page") in ("Model", ["Model"]))

at = run({"sport": "NHL", "page": "Model"}, state={"lc_view": "home"})
check("only a NEW session reads the URL — going Home mid-session is not undone",
      at.session_state["lc_view"] == "home" and not at.query_params.get("sport"))

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
