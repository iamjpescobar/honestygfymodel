"""
NFL projections graded nightly (12-27) — engines/nfl_grade.

Reads the projection log (data/nfl/projections/<date>.json, written by
nfl_precompute.py) and this season's game logs in tonight's
build_data/data/nfl/games.json (every player on this week's slate, his
whole season), grades every projection whose game is in a log, MERGES
into data/nfl/graded_props.json (a player on bye this week keeps his
earlier rows), and writes the cushions to data/nfl/cushions.json — what
NFL Projections' "Safe alt lines" reads.

Prints [verify] lines. Exit code is always 0: one bad night costs the
night, never the nightly.
"""
import json
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "app"))
from engines import nfl_grade as ng  # noqa: E402

LOG_DIR = ROOT / "data" / "nfl" / "projections"
GAMES = ROOT / "build_data" / "data" / "nfl" / "games.json"
GRADED = ROOT / "data" / "nfl" / "graded_props.json"
CUSHIONS = ROOT / "data" / "nfl" / "cushions.json"


def main(games_path=GAMES, log_dir=LOG_DIR, graded=GRADED, cush=CUSHIONS):
    try:
        games = (json.loads(Path(games_path).read_text()) or {}).get("games") or []
    except Exception as exc:  # noqa: BLE001
        print(f"  [verify] NFL GRADE: no games.json ({type(exc).__name__}) — nothing graded")
        return 0
    files = []
    for f in sorted(Path(log_dir).glob("*.json")):
        try:
            files.append((f.stem, json.loads(f.read_text())))
        except Exception:  # noqa: BLE001
            continue
    try:
        old = json.loads(Path(graded).read_text()) if Path(graded).exists() else []
    except Exception:  # noqa: BLE001
        old = []
    new = ng.grade(files, games)
    rows = ng.merge(old, new)
    table = ng.cushions(rows)
    Path(graded).parent.mkdir(parents=True, exist_ok=True)
    Path(graded).write_text(json.dumps(rows, separators=(",", ":")))
    Path(cush).write_text(json.dumps({
        "as_of": datetime.now(ZoneInfo("America/New_York")).strftime("%Y-%m-%d %H:%M"),
        "markets": table}, indent=1))
    print(f"  [verify] NFL GRADE: {len(new)} graded tonight, {len(rows)} on record "
          f"(was {len(old)})")
    for m, t in table.items():
        print(f"  [verify] NFL GRADE {m}: n={t['n']} miss site {t['mae_proj']} vs avg "
              f"{t['mae_avg']}; 75% needs {t['need'].get('0.75')} under, 80% "
              f"{t['need'].get('0.8')}")
    return 0


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"::warning::NFL grade failed: {type(exc).__name__}: {exc}")
    sys.exit(0)
