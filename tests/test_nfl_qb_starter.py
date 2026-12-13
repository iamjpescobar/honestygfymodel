"""
NFL quarterbacks (12-13): only the starter gets his team's pass attempts,
and yards per attempt is shrunk toward the league like every other QB rate.

Izzy's screenshot, 12-13: Joe Flacco projected for 839.5 passing yards.
Two bugs together: (1) both of Cincinnati's listed QBs were handed the
team's full attempts — Flacco AND Burrow "starting"; (2) Flacco's one
appearance (23 yards on 1 attempt) was used raw as a 23-yards-per-attempt
rate: 36.5 attempts x 23 = 839.5.

Plain script — exits non-zero on failure. No network.

Negative controls, confirmed red by exit code when written (rule 4):
  - the backup check removed -> "the backup gets no passing projection"
    fails
  - yards per attempt left raw -> "even as the starter, one 23-yard throw
    is not a 23-yards-per-attempt passer" fails
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT))
from engines import nfl_projection as npj  # noqa: E402

fails = []


def check(name, ok):
    print(("ok   " if ok else "FAIL ") + name)
    if not ok:
        fails.append(name)


def qb(name, gp, att_pg, yds_pg, log, status="", tot_att=None):
    return {"name": name, "role": "QB", "gp": gp, "pass_gp": gp, "pass_att": att_pg,
            "pass_yds": yds_pg, "log": log, "status": status,
            "tot": {"pa_att": tot_att if tot_att is not None else att_pg * gp}}


burrow = qb("Joe Burrow", 11, 36.0, 270.0,
            [{"week": w, "pass_att": 36, "pass_yds": 270} for w in range(4, 15)])
# Flacco: one mop-up appearance in week 9 — 23 yards on 1 attempt — with a
# starter's attempts per game carried over from last season
flacco = qb("Joe Flacco", 1, 36.5, 23.0 * 36.5, [{"week": 9, "pass_att": 1, "pass_yds": 23}],
            tot_att=1)
team = {"targets_pg": 36.5, "carries_pg": 25.0}
league = {"ypc": 4.2, "yards_per_target": 7.5, "catch_rate": 0.66}
g = {"away_players": [flacco, burrow], "home_players": []}

npj.mark_qb_starters([g])
check("the QB who threw most in the team's latest game is the starter",
      burrow["qb_starter"] is True and flacco["qb_starter"] is False)
pf = npj.project_player(flacco, team, {}, league, 23.0)
check("the backup gets no passing projection (missing, not guessed)",
      pf.get("pass_yds") is None and pf.get("pass_att") is None and pf.get("qb_backup"))
pb = npj.project_player(burrow, team, {}, league, 23.0)
check("the starter keeps his team's attempts", pb.get("pass_att") == 36.5)
check("a 396-attempt passer is pulled only part-way to the league (7.50 -> ~7.33)",
      7.2 < pb["ypa_adj"] < 7.45 and pb["ypa_raw"] == 7.5)

f2 = dict(flacco, qb_starter=True)
pf2 = npj.project_player(f2, team, {}, league, 23.0)
check("even as the starter, one 23-yard throw is not a 23-yards-per-attempt passer",
      pf2["pass_yds"] < 300 and abs(pf2["ypa_adj"] - 7.09) < 0.05)

# the starter ruled out -> the other QB starts
b_out = dict(burrow, status="Out")
g2 = {"away_players": [dict(flacco), b_out], "home_players": []}
npj.mark_qb_starters([g2])
check("a starter ruled out hands the job to the other QB",
      g2["away_players"][0]["qb_starter"] is True and b_out["qb_starter"] is False)

# an old file without attempts in the log: passing yards decide
o1 = qb("A", 10, 33, 240, [{"week": 14, "pass_yds": 240}])
o2 = qb("B", 2, 30, 40, [{"week": 14, "pass_yds": 12}])
g3 = {"home_players": [o2, o1], "away_players": []}
npj.mark_qb_starters([g3])
check("logs without attempts fall back to passing yards that week",
      o1["qb_starter"] and not o2["qb_starter"])
# a backup who appeared in an OLDER week does not outrank last week's starter
o3 = qb("C", 3, 30, 300, [{"week": 5, "pass_att": 40, "pass_yds": 400}])
g4 = {"home_players": [o3, dict(o1)], "away_players": []}
npj.mark_qb_starters([g4])
check("only the team's most recent game counts", g4["home_players"][1]["qb_starter"])

# a lone QB on a side is the starter even with no log
lone = qb("Solo", 4, 30, 210, [])
g5 = {"home_players": [lone], "away_players": []}
npj.mark_qb_starters([g5])
check("a side's only QB starts", lone["qb_starter"] is True)

# the nightly fit reproduces the measurement on last season
import nfl_precompute as npc  # noqa: E402
fit = npc.qb_ypa_prior(json.loads((ROOT / "data" / "nfl" / "prior_logs.json").read_text())["logs"])
check("the nightly's yards-per-attempt prior, fitted on 2025, is the shipped fallback",
      fit is not None and abs(fit[0] - npj.YPA_PRIOR_2025[0]) < 0.01
      and abs(fit[1] - npj.YPA_PRIOR_2025[1]) < 1)
check("a season too thin to fit ships nothing (never a made-up prior)",
      npc.qb_ypa_prior({}) is None)
src = (ROOT / "nfl_precompute.py").read_text()
check("the nightly logs attempts per game and the evidence behind yards per attempt",
      '"pass_att": (g.get("passing") or {}).get("att")' in src and 'q["ypa_n"]' in src)

if fails:
    print(f"\n{len(fails)} failed")
    sys.exit(1)
print("\nall ok")
