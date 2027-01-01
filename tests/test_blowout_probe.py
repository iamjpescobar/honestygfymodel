"""
01-01: the NBA joins the market-history job (ESPN's recorded line for every
2025-26 final -> data/market_lines/nba_2025-26.json) so blowout_probe.py
can measure what a big pre-game spread does to starters' minutes and alt
lines (Izzy: "blowouts was the main reason why i lost today").

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the away team given the home spread (sign not flipped) -> "the away
    team's spread is the home spread flipped" fails
  - games counted before 10 earlier games -> "a player's average needs 10
    earlier games" fails
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import blowout_probe as bp  # noqa: E402
import market_history as mh  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


check("the NBA 2025-26 season is in the market-history job",
      mh.SEASONS.get("nba", (None,))[0] == "nba_2025-26")
wf = (ROOT / ".github" / "workflows" / "market-history.yml").read_text()
check("the workflow's sports box lists nba", "nfl nhl mlb nba" in wf)

finals = [{"date": "2025-11-01", "home": "1", "away": "2", "hs": 130, "as": 100}]
lines = {"lines": {"2025-11-01|1|2": {"odds": {"spread": -12.5}}}}
sp = bp.team_spreads(lines, finals)
check("the home spread is the recorded spread; margin from the home side",
      sp[("2025-11-01", "1")] == (-12.5, 30))
check("the away team's spread is the home spread flipped", sp[("2025-11-01", "2")] == (12.5, -30))
check("a game with no recorded line is left out",
      bp.team_spreads({"lines": {}}, finals) == {})


def g(d, m, pts):
    return [d, "1", "2", m, pts, 5.0, 5.0, 1.0, 0.0, 0.0, 1.0]


games = [g(f"2025-10-{d:02d}", 34.0, 20.0) for d in range(1, 11)] + [g("2025-11-01", 24.0, 12.0)]
# game 5 has a spread too: only 4 earlier games, so it must not count
finals2 = finals + [{"date": "2025-10-05", "home": "1", "away": "2", "hs": 100, "as": 99}]
lines2 = {"lines": dict(lines["lines"], **{"2025-10-05|1|2": {"odds": {"spread": -3.0}}})}
prior = {"players": {"p": {"name": "P", "games": games}}, "finals": finals2}
R = bp.rows(prior, bp.team_spreads(lines2, finals2))
check("a player's average needs 10 earlier games", len(R) == 1 and R[0]["date"] == "2025-11-01")
check("his average is from the games BEFORE that night",
      R and R[0]["avg"]["min"] == 34.0 and R[0]["avg"]["pra"] == 30.0 and R[0]["now"]["pts"] == 12.0)
check("buckets by the size of the spread", bp._bucket(-12.5) == "12+" and bp._bucket(3) == "close <5")

print(f"\n{len(fails)} failed" if fails else "\nall passed")
sys.exit(1 if fails else 0)
