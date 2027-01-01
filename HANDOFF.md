# Los Cappers — session handoff

**START WITH "PICK UP HERE" BELOW.** Standing rules first — every one was
learned by breaking something.

---

## HOW THIS FILE IS KEPT

**The most recent 12 entries live here. Everything older moves to
`HANDOFF_ARCHIVE.md`.**

It reached 4,317 lines and 40 entries before this rotation, and 64% of
that was superseded: entries describing defects that had since been
re-fixed, thresholds that had since been re-measured, and designs that
had since been replaced. A handoff that long stops being read, and an
unread handoff is worse than a short one — it looks like the context is
there.

Git has the full history. This file's job is **what is true now** plus
**the lessons that outlive their own entry**, which is what the rules
below are.

`tests/test_handoff_size.py` fails when this file passes its cap. When
it does, move the oldest entries to the archive — do not trim the rules.

---

## HOW WE WORK

Not preferences — these shape what a useful answer looks like here.

**The owner is on an iPad, in Codespaces.** Deliver COMPLETE FILES to
upload through GitHub's web editor, never terminal edit instructions,
never patches. One tap beats three commands. Say which folder each file
goes in — `GameCard.py` and `hr_edge_board.py` differ from
`HR_Edge_Board.py` and `hr_edge_board.py` only by case and folder, and
that has already cost a cycle.

**Every change ships with a test AND a negative control that is
confirmed red.** Break the thing on purpose, watch the test fail, put it
back. A control that stays green proves nothing, and several have —
because the fixture could not tell the two behaviours apart, or because
the edit never applied at all.

**The suite is 122 files and stays green.** Five fail in a bare
container for want of streamlit and pass in Codespaces:
test_data_paths, test_home, test_pen_roster_drift,
test_wnba_grading_honesty, test_wnba_injury_gate. Run it with:

    find . -name __pycache__ -type d -prune -exec rm -rf {} + 2>/dev/null
    for f in tests/*.py; do python "$f" >/dev/null 2>&1 || echo "FAIL $f"; done

Silence is a pass.

**`git stash` before every `git pull`,** and `git checkout --
data/mlb/games.json` after. CI rewrites that file constantly; never
commit it.

**Every batch ships a HANDOFF.md entry in the same commit.**

## WHAT THE SITE IS FOR RIGHT NOW

Not published. The owner uses it himself and records slate-breakdown
videos from it (YouTube: Slate Signals), which changes what "good"
means in two concrete ways:

- **Speed is a feature.** A page that degrades as you open more games is
  fine while browsing and painful on camera. That is why the cache
  sizing entry below exists.
- **Mornings matter.** Recording happens before first pitch, so anything
  that only works once MLB posts official data is broken for the actual
  use. That is why the wind forecast entry below exists.

## STANDING RULES

These are not history. They cost real time to learn and every one of
them has bitten more than once.

**1. MEASURE BEFORE YOU SET ANY NUMBER.** Everything on this site chosen
by eye turned out wrong, and every one was caught by writing a probe
first:

| chosen by eye | what measurement found |
|---|---|
| `Clears%` scale (10,20,30,40) | league max ~1.1 — every cell rendered bottom-tier |
| `FB95%` scale (15,25,35,45) | top two tiers unreachable; 3/4 of the league in the bottom |
| `HRWindow%` scale (15,25,35,45) | league max 41.9 never reaches the 4th cut |
| "91 EV minimum" floor | applied to EV90 (median 104.2) it cleared 373 of 373 |
| WNBA form band +/-25% | 3PM 90th percentile was exactly 100 — a quarter pinned |
| MLB form on 5 inputs | 25% of hitters at exactly -100% on Brl/PA — a wall, not a measurement |
| `XSLG_HOT` 0.550 | flagged 40.2% of buckets as "real damage" |

The probes are in the repo: `hr_floors_probe`, `wnba_props_probe`,
`mlb_form_probe`, `mlb_platoon_probe`, `mlb_weakspot_probe`. Re-run every
few weeks; distributions drift.

**2. A FIXTURE CANNOT TEST A CONSTANT IT REPLACES.** Nine tests
monkeypatched `BATTER_DIRS`, so a wrong hardcoded path was invisible to
all of them. Cross-module agreement needs a test that compares the two
modules' own literals.

**3. A TEST THAT DERIVES ITS EXPECTATION FROM THE CODE UNDER TEST
MEASURES NOTHING.** A bound asserted against its own constant stayed
green through a control that tripled it.

**4. CONFIRM EVERY NEGATIVE CONTROL GOES RED.** Several have passed
against deliberately broken code — because the fixture could not tell
the two behaviours apart (every game had the same PA count), or because
the edit never applied (a shell heredoc turned `\n` into a literal
backslash-n and "no match" scrolled past above a green line). **A
control that did not modify anything is not a passing control.**

**5. A FIXTURE THAT DOES NOT REPRODUCE PRODUCTION'S SHAPE IS NOT A TEST
OF PRODUCTION.** A probe passed its pre-ship run against a list and died
in the field against a dict.

**6. MISSING IS NOT ZERO.** A rest day is not an 0-for. An unmeasured
distance is not 0 feet. An ungradeable night is not a night of misses.
This rule has been relearned in the xHR path, the game logs, the
distance columns and the research grader.

**7. NEVER RUN `git clean` IN THIS REPO.** `-X` removes ignored files,
and `-e` makes a path MORE ignored, not less — it deleted `app/data/`
and `auth_config.yaml` while claiming to protect them. The
`find … __pycache__ … -exec rm -rf` line does the whole job and cannot
touch anything else.

**8. CLEAR `__pycache__` BEFORE BELIEVING A SURPRISING TEST FAILURE.**
Stale bytecode has produced a phantom red more than once.

**9. A RIGHT NUMBER UNDER A WRONG LABEL IS THE ONE ERROR NOBODY
DOWNSTREAM CAN CATCH.** The board capped per TEAM while its caption said
"per game, not per team". Labels get generated from the constant now.

**10. DO NOT TUNE AFTER A BAD NIGHT.** At a 12% base rate a bad week and
a broken model are indistinguishable, and every change resets the
measurement clock.

**11. A MODEL'S PROBABILITY IS NOT A BET'S PROBABILITY.** The market is
the prior; a model moves it only by the weight it earned on games it had
not seen (engines/market_blend). Pricing the model as the truth flagged
44 NFL bets in 16 games on 10-03.

**12. "BETTER ON AVERAGE, INSIDE THE NOISE" IS NOT PROOF.** A thin
verdict gets no weight and no stake.

**13. A DEFAULT IN AN INPUT IS A CLAIM.** A price box that starts at -110
printed "STRONG +23" on a line nobody posts. Start at the neutral value.

**14. LAST SEASON IS EVIDENCE AT A FITTED WEIGHT.** Never 0 by habit,
never 1 by hope: fit it on the players/teams in both seasons, and check a
shuffled last season earns nothing.

---

## PICK UP HERE — Blowouts: the NBA joins the market-history job (2025-26 spreads) and blowout_probe.py measures what a big spread does to starters' minutes and alt lines. NOTHING in the numbers changes until that runs and the result beats on unseen games. 2027-01-01 (2)

- Izzy (01-01, 1 AM): "blowouts was the main reason why i lost today ... the simulators are
  missing something, the numbers feel too default". The NBA model names rest / back-to-backs /
  the coach's rotation as NOT in a projection, and the spread is not in it either. Points are
  pulled most of the way to DK's line (which prices some of it); alt lines 3-4 under are the
  exposed part: a starter sitting the 4th fattens the low tail.
- No NBA spreads were saved anywhere (market_lines had NFL / NHL / MLB only; the payload's
  vs_book keeps only the verdicts). market_history.SEASONS["nba"] = ("nba_2025-26", 2025-10-21,
  2026-04-12); keys match data/nba/prior_season.json finals (date | home id | away id). The
  workflow's sports box now lists nba. RUN: Actions -> Market history -> sports: nba.
- blowout_probe.py (prints only): every 2025-26 player-game with 10+ earlier games, his average
  so far, his team's pre-game spread (home spread flipped for the away team) and the final
  margin; starters (28+ min) and rotation (18-28) by |spread| 0-5 / 5-9 / 9-12 / 12+, favored /
  underdog: minutes vs average, each stat vs average, and the alt-line hit rate (average minus
  3.5 for pts / PRA / P+R, 1.5 for reb / ast / R+A) vs close games; both halves of the season.
  Dry-run on stand-in spreads only (made from the finals — numbers meaningless).
- NEXT, in order: read the real run; if big spreads move starters' minutes / alt hits steadily
  in both halves, fit a spread term into the NBA minutes (or the alt cushion) on 2025-26 and
  test it on 2026-27's graded props (needs this season's spreads too: add "nba_2026-27" to
  SEASONS with an end date, or ride the nightly's own finals). Then the simulator (it draws from
  the same minutes) and a "blowout risk" note on cards.
- Freshness (not code): scheduled runs land hours late. Suggested to Izzy: cron-job.org POSTing
  /repos/iamjpescobar/honestygfymodel/actions/workflows/nightly-data.yml/dispatches {"ref":
  "main"} with a fine-grained token (this repo only, Actions: read and write) at 1:30 AM,
  9:00 AM and 4:30 PM ET.
- tests/test_blowout_probe.py (controls: away spread not flipped -> red; games counted before
  10 earlier games -> red).

---

## PICK UP HERE — New-year audit: Parlay of the Day NBA costs re-measured (assists were mispriced, so every NBA leg had been a three) + 4-legs-a-stat cap; NFL legs FanDuel prices past -500 are dropped, not "unpriced -400"; ESPN + the NBA report read at the same time; clearer "out" banner. 2027-01-01

- Izzy (01-01, 12:40 AM): "look in depth at the site ... numbers ... data as updated as possible
  ... hangs". Checked: published data (release Last-Modified 01-01 02:41 UTC = 12-31 slate, as
  it should be before the 1:23 AM run), every research page rendered with AppTest on it with the
  clock frozen at 12-31 5:30 PM ET (freezegun; all 0.3-4 s, no exceptions), NBA numbers (no
  duplicates, no OUT on boards, no bad projections; raw team minutes 192-285 are PRE-scale —
  vol scaling is on, vol_test z 12.5), NHL numbers (probabilities in range, ordered), the parlay
  log 12-29..12-31.
- FOUND 1: every NBA leg on the +2000 ticket 12-29, 12-30 and 12-31 was a 3-pointers-made
  leg. LIGHT_COST had ast -2.4%; re-measured on 12-18..12-31 (-200..-449): ast -0.3% (512),
  tpm -0.8% (595), pa -3.4, pts -5.3, pr -5.8, ra -6.1, pra -7.2, reb -8.4 (1,301 pts legs).
  Table updated (NBA only; NHL pts -3.3% to 12-27 / +8.4% after: not steady, not changed).
  Rebuilt 12-31 with the new costs: still 8 of 9 threes (assists and threes both sit at the
  -1% floor; threes come lighter) -> MAX_PER_STAT 4 (_caps_ok / _take count ("stat", s) in
  per_team): NOT an edge — it limits how much of a ticket rides on one stat's cost estimate
  (threes -2.9% on the newest nights alone). Rebuilt: 4 ast + 4 tpm + 2 R+A, +2323, est
  return 0.904/$.
- FOUND 2: 12-31 NFL "5" ticket had Burrow pass yds "unpriced at -400" while FanDuel priced
  him (only heavier than -500 at or under the safe line). nfl_candidates: FanDuel lists the
  player-stat but no rung -500..-200 at or under the safe line -> no leg. Unpriced -400 stays
  only when no book prices the player-stat. (FanDuel DOES offer 1+ rec / 4.5+ rec yds rungs —
  Cuevas / Iosivas were real, priced legs.)
- FOUND 3: worst-case page wait on the live injury check was ESPN (2 hosts x 6 s) + the NBA
  report (~14 s) in a row. feed("nba") now reads the report in a thread while ESPN is read
  (join 16 s).
- FOUND 4: the banner "N ruled out since this morning" read as new news (12-31: Fox, out for
  weeks, was in it because the build had no status for him) -> "N out that the morning numbers
  still had — removed from every board".
- NOT FIXED, needs Izzy: scheduled runs on this repo land hours late (12-31: the 10:17 UTC
  nightly committed props at 18:28; the 21:35 one at 02:33; slate-picks crons 5-6 h late).
  Actions API needs the repo attached with credentials; not done. The reliable fix is an
  external trigger (cron-job.org POSTing workflow_dispatch with a fine-grained token, actions:
  write on this repo only) at 1:30 AM / 9:30 AM / 4:30 PM ET.
- NOT FIXED: "Terrence Jr." name read from the report (1 of 72): needs the raw PDF text.
- tests: test_parlay_day (fixtures mix 5 stats for the cap; controls: cap removed -> red; a
  FanDuel-priced-past--500 player back as unpriced -> red), test_nba_official_injuries (both
  read at once <1.5 s with 0.8 s each; control: join before ESPN -> red), test_compact_top
  reads the new banner.

---

## PICK UP HERE — Matchup letters on the NBA and NHL simulators (every-player table + each same-game-parlay leg). 2026-12-31 (5)

- Izzy (12-31): "is there a way to show matchup grades on the simulators?"
- NBA_Sim: every-player table gets "Matchup" = nv.grade(row, stat, side he leans; Over on a
  toss-up), a D painted warn; each parlay leg gets a caption "Matchup: X" for the side picked,
  "⚠ a D — the grade that loses on the record" on a D. NHL_Sim: same column and leg caption via
  nhl_cards.matchup_text(row, stat, side) (the cards' dvp letter, flipped for an Under through
  matchup_grade.with_size; points fall back to the shots matchup like the cards; no dvp -> "—");
  the caption says NHL letters are a tiebreaker only. The leg labels (`show`) are unchanged, so
  the Bet Log / slip text is unchanged.
- NFL_Sim unchanged: the NFL has no A-F letters anywhere (a matchup multiplier instead).
- Rendered with AppTest on 12-31's published payload (copied into the git-ignored app/data and
  put back): both pages, no exceptions, columns + captions present.
- tests/test_sim_matchup.py (controls: matchup_text ignoring the side -> red; the NBA leg caption
  removed -> red).

---

## PICK UP HERE — NHL Model skips cold players (0-2 of last 5) by default; the NFL safe line is now a SHARE of the projection (stars no longer under-covered) and players with under 3 games are left out of the safe lines and the Parlay of the Day. 2026-12-31 (4)

- Izzy (12-31): "set those settings up for me please and also do the same for nfl as well".
- NHL (filters_probe.py legs): L5 0-2 of 5 -> -6.8 points vs price (129 legs); 3+ of 5 -1.6..-2.9.
  nhl_cards.COLD_L5 0.5 / is_cold(card) (needs all 5 games; fewer is not cold). NHL Model toggle
  "Skip cold players (0-2 of his last 5)" (nhlc_cold, on) + "N cold skaters hidden" caption.
  Letters NOT filtered: shots B -5.2 / F -7.1 vs A -0.7 / C -0.5 / D +0.9, but 120-170 legs
  each (+-3.7 points of noise) and the opposite of the NBA's D -> tiebreaker only (toggle help).
  NHL hit-rate windows don't help (L20 80%+ still -2.8). NOT DONE: the parlay picker's NHL
  legs can't use the cold rule — NHL props in the payload carry no game log (the cards get
  logs from the skater table); wire that through if it matters.
- NFL (data/nfl/graded_props.json, 2,979 rows; walk-forward fit-before / test-next, 80%):
  FIXED cushion: big half of projections 72-78%, small half 87-93%. SHARE cushion: 77-87%
  for both (rush+rec 80/81, passing 77/78, rushing 84/77, rec yds 87/81, receptions 84/89,
  pass att 74/87). nfl_grade.cushions() adds need_pct (quantile of (proj-actual)/proj, proj >
  0); safe_line(table, market, target, proj) -> (line, n, source, "pct"|"fixed") uses the share
  once the record has MIN_N rows, else the fixed 12-27 cushion. 80% shares today: pass yds
  0.314, rush 0.558, rec 0.500, rec yds 0.637, R+R 0.503, pass att 0.245. data/nfl/
  cushions.json regenerated in this batch (need unchanged, need_pct added); the nightly writes
  it the same way from now on. Receptions / rec yds overshoot (84-87%): safe direction, costs
  price — worth a look if the alt prices get too heavy.
- Under 3 earlier games (no season average): 80% line cleared 55-68% in 5 of 6 markets
  (receptions 85%, 26 rows). ng.MIN_GAMES 3. NFL Projections safe-lines table leaves them out
  ("Include players with under 3 games" toggle, nfl_safe_new, off) + count caption; parlay_day
  NFL legs skip GP < 3; both use ng.safe_line.
- tests/test_nhl_nfl_defaults.py (controls: is_cold without the 5-game rule -> red; safe_line
  ignoring the share -> red; the page's under-3 skip removed -> red). NHL Model rendered with
  AppTest, no exceptions.

---

## PICK UP HERE — NBA official injury report, fixed after the real-PDF probe: pypdf returns the report ONE WORD PER LINE, so the row parser read 0 players (the site stayed on ESPN, as designed). parse() now reads a word stream. Run the probe once more to confirm. 2026-12-31 (3)

- PROBE (Actions, 12-31 8 AM, nba-injury-report-probe.yml): 200 on Injury-Report_2026-12-31_
  04_15AM.pdf (the 15-minute address scheme is right), but the extracted text is one word per
  line ("Fox," / "De'Aaron" / "Out") -> "parsed: 0", fetch() -> None (MIN_ROWS), ESPN alone.
- engines/nba_official_injuries.parse: splits the whole text into words. A player = the word
  ending in "," (+ the word before when it is a suffix Jr./Sr./II/III/IV/V, or a particle
  da/de/van/von/...), then 1-3 first-name words, then a status word. Game date = the last
  MM/DD/YYYY word (the header's 12/31/26 never matches). Team names, times, matchups and reasons
  never end in a comma, so the TEAMS list / line regexes are gone. Works for row-per-line text
  too (the old fixtures still pass).
- tests: REAL_WORDS = the probe's output verbatim (+ three rows in the same shape for Ball /
  "da Silva," / "Walker IV,"). Controls: suffix not joined -> red; splitlines instead of words ->
  red; date not carried -> red.
- nba_injury_report_probe.py counts "status words with a 'Last,' name just before them" vs parsed
  (the old line count meant nothing on word-per-line text). Re-run it: parsed should be about
  that count, and the DIFFER lines show where the NBA and ESPN disagree on OUT.

---

## PICK UP HERE — The NBA's OFFICIAL injury report (the league's PDF, reposted every 15 minutes) is now a second source for the live injury check: it wins for that day's game, ESPN covers everyone it doesn't list. NOT YET PROVEN ON A REAL PDF — run "NBA injury report probe" once. 2026-12-31 (2)

- Izzy (12-31): "can we get injury reports from realsports.io?" realsports.io is only a pointer to
  realapp.com (Real Vault LLC's social sports app): no public feed, so no. The league's own report
  is where that news starts: https://ak-static.cms.nba.com/referee/injury/Injury-Report_
  YYYY-MM-DD_HH_MM{AM|PM}.pdf, every 15 minutes all day (official.nba.com lists 12:00, 12:15 ...).
  Rows: Game Date | Game Time | Matchup | Team | "Last, First" | Available / Probable /
  Questionable / Doubtful / Out | Reason; date/time/matchup/team written once and carried down;
  "NOT YET SUBMITTED" for teams that haven't filed.
- engines/nba_official_injuries.py: slot_urls (newest 15-minute slot first, 8 back = 2 h), fetch
  (first report with >= MIN_ROWS 3 readable rows; BUDGET 9 s for all tries so a page never hangs),
  parse -> {game date: {name_key: status}} (team names / times / matchups stripped from the line;
  "Smith Jr., Jabari" -> Jabari Smith Jr.; any alphabet), pdf_text (pypdf==5.4.0, pure Python,
  pinned in requirements.txt), slot_label.
- engines/live_injuries: feed("nba") adds official_by_day + official_at (only when _get is not a
  test stub, or _oget is given — tests never reach the network); ok when EITHER source read.
  _status(p, f, off) = the report for that game's date first, then ESPN by id, then by name.
  overlay picks off by each game's start_et date, so a back-to-back's tomorrow row never touches
  tonight. "Available" replaces an ESPN Out (he plays; no tag). note(): "(ESPN + the NBA's 4:45 PM
  report)". Parlay page's OUT flag reads the report by the leg's start date. NBA pages, the parlay
  log's live check and the late-out bump all get it through the same feed.
- MEASURED: only on report text copied from real 01/27/26 + 02/27/26 reports and a reportlab PDF
  of it — my workspace can't reach nba.com. nba_injury_report_probe.py + workflow
  nba-injury-report-probe.yml (manual, touches nothing) print the address that answered, the
  first 40 extracted lines, every parsed row, "lines that look like player rows" vs parsed, and
  where the NBA and ESPN disagree on OUT. If parsed << row-like lines, pypdf is splitting cells:
  fix parse() before trusting it.
- tests/test_nba_official_injuries.py (controls: ESPN read before the report -> red; the game
  date not carried -> red; team names left in -> red).

---

## PICK UP HERE — Early slates: the Parlay of the Day never uses a game that already started (a late build covers only the games still to come and says so on the page), and the nightly runs moved off the top of the hour + a new 1:23 AM ET run for the day's first look at its slate. 2026-12-31

- Izzy (12-31, 3:31 AM): "how do we handle the slates that start earlier than usual?" (NYE: NBA
  1 PM, NHL 2 PM). FOUND from data/parlay/log.json + commit times (no Actions access this
  session): 12-28 the NHL ticket was BUILT 6:56 PM for a 2 PM first puck — log_today only froze an
  EXISTING entry, so the day's first build after the first game held legs from games underway
  (not bettable; graded with the score partly known). Builds land 3-6 PM ET most days (12-27
  2:57, 12-29 5:40, 12-30 3:52 / 5:44 PM): the slate-picks crons run, but today's payload only
  exists once the morning nightly lands, and its commits land 10 AM-1 PM ET (12-26..12-30) —
  hours after the 08:00 / 10:00 UTC crons, both on the top of the hour.
- parlay_day_log.log_today: builds only from games whose start is after now; first_start = the
  first of those; entry["skipped_started"] = how many were left out; "every game already started
  — no ticket today" when none are left. Page: st.warning when skipped_started; the "no ticket
  yet" text no longer lists EDT times.
- nightly-data.yml crons: 23 6 (1:23 AM ET, NEW — the first run whose ET date is the new day, so
  an early slate has its board + DK/FD snapshots by morning even when later runs queue), 47 7,
  17 10, 35 21 (was 0 8 / 0 10 / 0 22). Same concurrency group, so runs still queue behind each
  other, never race. NFL week roll now happens on the 1:23 AM Tuesday run (MNF is final by then).
- tests/test_parlay_day.py (controls: the started-games filter removed -> red; a nightly cron back
  on :00 -> red).
- NOT DONE (needs Actions access to measure): how late each nightly actually starts and how long
  it runs. If the 1:23 AM run still lands after noon, the fix is a light "props + NBA/NHL slate
  only" workflow before the early tips, not more nightly runs.

---

## PICK UP HERE — The research pages open on the TESTED filter setup: NBA Props cards on the ALT line (projection minus the helper's cushion) with no D matchups + L20 80%+ + Show Everyone; NHL Model cards hide projections too close to the line; NHL Shots / Crease / NFL Projections / Long Shots / NBA Trends defaults set. 2026-12-30 (2)

- Izzy (12-30): "add the filters I should be using" (guide doc), then "do that for every
  league". filters_probe.py (new, repo root) MEASURED on the DK legs priced -500..-200 saved
  since mid-Nov (6,378 NBA, 1,024 NHL): no bucket beats the price; NBA no filter -3.9 points,
  D -8.8, L10 <50% -6.0, projection under the line -7.9, 4+ over a still-cheap rung -7.0;
  best = not D + projection over the line + L10 50%+ + L20 80%+ -> -1.5 (1,471 legs). Grades
  are no ladder (A -1.5, C -1.6, B -4.4, F -4.2): only D is dropped. NHL by stat: shots 1-1.5
  over the line -1.6 / 0.5-1 over -4.3; points 0.5+ over +1.2 (102) / under 0.5 over -10.5 (57,
  small). Hit rates in the probe come from the nights the site saved (close to the chips).
- CAUGHT BEFORE SHIPPING: the cards' hit chips counted DK's MAIN line, the probe the priced alt
  rungs. At the main line L20 80%+ leaves ~1-2 players a stat a night and barely moves the gap
  (-2.7 vs -4.9 on 36,931 graded main-line overs). So engines/nba_cards.card_line(alt_under=)
  -> the half-point line that far under the projection, source "ALT" (tag "alt line"); NBA
  Props "Card line: Alt line | DK line" (key nbap_card_line, default Alt, overs + stats in
  nba_alt_lines.DEFAULT_UNDER only; cushion = the helper slider's nbap_alt_u_<stat>, else the
  default). There ~3 in 10 players pass L20 80%. R+A at 1.5 under is the weak one (passers hit
  65% vs 71-81% for the rest) — a bigger R+A cushion is worth measuring.
- nba_cards.TESTED_GRADES ("A","B","C","F") / TESTED_HIT ("L20", 0.8) / grade_keep (the tested
  set drops D only, so an ungraded player stays; a hand-picked set keeps just those letters).
  NBA Props defaults: grades = tested, L20, 80%, Show Everyone; "Tested setup" caption; an empty
  board suggests L10 70%.
- nhl_cards.CLEAR {"sog": 1.0, "pts": 0.5} / clear_of_line (missing projection = not clear;
  goals: no rule). NHL Model toggle "Projection clear of the line" (nhlc_clear, on; disabled
  for goals) + a "N hidden" caption. Strict on purpose: on a full slate ~1 in 5 skaters clear
  1.5 SOG by 1.
- MY CALL, not measured (said so in the guide): NHL Shots Window Last 10 + Minimum GP 10;
  Crease Minimum starts 5; NFL Projections Cards Everyone; Long Shots +300 to +599; NBA Trends
  preseason off + minutes line on.
- tests/test_tested_defaults.py (controls: grade_keep dropping ungraded -> red; clear_of_line
  passing a missing projection -> red; grade box without its default -> red; card_line
  ignoring the cushion -> red). test_nba_cards' grade-filter check reads grade_keep now.
  Rendered with AppTest: NBA Props (alt tag, tested caption, DK switch, Under -> DK line) and
  NHL Model (toggle hides / shows, disabled on goals), no exceptions.
- NEXT: grade the alt-line card pill (our model's chance at the alt line) on the record; measure
  the R+A cushion.

---

## PICK UP HERE — Parlay of the Day skips three measured losers (NBA D matchups, NBA cold at the line, NHL projection at/under the book's line) and now runs the LIVE injury check before picking + flags later rule-outs; nothing else beat the price. FanDuel alias Mitch Marner. 2026-12-30

- Izzy (12-30): "check if anything else works aside from just aiming for the price". MEASURED on
  7,402 graded DK overs -200..-500 (12-13..12-26 snapshots x box scores, one per player-game-stat-
  line), each split in both halves of the month. NBA all -5.2%. Nothing picked WINNERS: projection
  cushion quartiles -5.8 / -2.2 / -5.0 / -7.8% (the biggest cushion worst — DK prices it), above vs
  below DK's main line -5.7 vs -5.2, his full research check -6.9%. Losers, steady both halves:
  grade D -11.5% (-5.3 | -16.3) on 1,204; 0-4 of last 10 at the line -8.4% (-3.4 | -12.1) on 471.
  NHL all -3.1%: projection at/under DK's main line -5.0% (-0.7 | -8.5) vs above -1.6% (-1.4 |
  -1.8). Kept after the skips: NBA 4,799 legs -3.5%, NHL 581 legs -1.6% (in-sample).
- parlay_day.candidates: SKIP_GRADES {"nba": ("D",)} on the row's grade letter; _cold() from the
  row's trend (this season only, tag != "LAST"; 5+ games or no skip); NHL skips when mu <= the
  book's main line (the book used, FD or DK). Page "What it skips" note; the stale "FanDuel
  (coming)" caption removed.
- fd_props.ALIASES {"mitchell marner": "mitch marner"} in norm_name.
- LIVE NEWS (Izzy 12-30: KD + VanVleet ruled out 4:19 PM, Curry out, AD-Draymond trade). The
  pages already ran li.load_slate_live + late_out_bump; the pick job did not (it read the nightly's
  statuses). parlay_day_log._live: li.feed + li.overlay (+ nba_context.late_out_bump for NBA)
  before build; entry["live_out"] = names ruled out since the nightly (None = list unreadable,
  key absent = built before 12-30). Page: _now_out() flags a leg ESPN now lists OUT ("⚠ OUT",
  warning: books void it) because the ticket freezes at the first tip.
- Checked, not changed: a TRADED player's minutes reach his old team through the nightly's
  team-minutes scaling (rotation scaled to 240, e.g. GS 210 -> +2%); the trade is not an "out"
  for the bump (nba_context: "traded: the gap is not out"). AD (trade pending) had no GS row.
- tests: test_parlay_day (controls: each skip removed; the live check skipped; the page flag
  removed — each red); test_fd_props (alias).

---

## PICK UP HERE — FanDuel prices: saved nightly (fd_props_snapshot.py -> data/props_fd/<lg>/<date>.json), used first by the Parlay of the Day, shown in NBA Props' alt helper and NFL's Safe alt lines. 2026-12-29

- fd_probe (12-28 23:34): sbapi.ny event pages answer with every player market: NBA "Rudy Gobert -
  Points" O/U 9.5 + ladders "20+ Points" (runners = players), combos; NFL "AJ Barner - Alt
  Receiving Yds" runners "AJ Barner 10+ Yards" -440, "... - Total Receptions" O/U; NHL tab
  "shots" held only game markets — snapshot tries shots-on-goal / player-shots / player-points /
  points / goalscorer / player-props / shots; the [verify] line names the tabs that had players.
- engines/fd_props: parse_market (O/U "over"/"under" at the handicap; rungs "lad" at N-0.5, kept
  apart from the O/U because FD prices them differently at one line), SKIP_WORDS (quarters,
  specials, season futures — the league page's "X+ Regular Season Points" read as points before),
  board()/lookup() in book_props.lookup's shape, by norm_name (no ESPN id on FD), price_at,
  best_at_or_under, load / load_days.
- fd_props_snapshot.py in nightly-data after fd_probe: league page -> " @ " games not started ->
  TABS per league, PAUSE 0.6 s, MAX_EVENTS 16; merge keeps latest rows + the first price per
  line; KEEP_DAYS 45; committed with data/props. A blocked night keeps the files; always exit 0.
- parlay_day: candidates / nfl_candidates take fd_bd and use FanDuel's ladder when FD has the
  player-stat (book "FD"), else DK's; costs are the DK-measured ones for both. parlay_day_log
  loads it (fdp.load). Page column "Price" = "FD -230" / "DK -230" / "check FanDuel".
- NBA Props alt helper: "FanDuel" column (best rung at or under the alt line) and "Your price"
  filled when FD posts the exact line. NFL Safe alt lines: "FanDuel" = the rung at or under the
  safe line, ✓ when its price is at least the worth-it price.
- NOT done: FanDuel on the NBA/NHL cards' pills; grading FD's prices (needs a week of files).
- tests/test_fd_props.py (controls: 20+ read as 20; quarter/half skip removed; merge overwriting
  the first price; the picker ignoring FD — each red). Also carries the 12-29 nightly hotfix.

---

## PICK UP HERE — Parlay of the Day: a +2000 ticket (16 legs max, no leg heavier than -500 — Izzy 12-28) replaces the 14-leg; NFL added (his markets at the 80% safe line, one leg per team, "check FanDuel" — DK's saved NFL ladders have no prices); page under NFL too. 2026-12-28 (2)

- Izzy's rule is "-500 is the WORST odds a leg can have" (the 12-27 tickets ran -630..-800: a
  misread). PRICE_SHORT -500, PRICE_LONG -200 (lighter is unmeasured). DK overs
  -200..-449 (same snapshots, one per player-game-stat-line): NBA 5,754 legs 70.5% vs 74.4%
  (-5.2%; tpm +0.6% kept at 0, pa -1.7, ast -2.4, pts -4.9, pr -5.2, pra -7.1, ra -7.4, reb
  -9.6); NHL sog -1.3%, pts -7.8% (saves 62 legs: out) -> parlay_day.LIGHT_COST.
- pick_target: legs by log(price) / -log(1+cost) (cost floored at MIN_COST 1%) until +2000,
  never past MAX_LEGS 16. On DK boards ~8 legs near -200 (2+ threes, 1+ shots). Replay 12-15..
  12-27 (in-sample, old window): NBA 0-12, legs 68/99; NHL 0-10, legs 53/81 — ~1-in-25 tickets;
  the build sets only the long-run cost. "5" = 5 cheapest at each player-stat's heaviest allowed
  rung; "14" stays in the log. ticket() floors each leg's cost at MIN_COST like the ranking.
- NFL: nfl_candidates (projection_rows -> pid by name+team; DK rung <= the 80% safe line with
  cost min(0, p x dec - 1) from graded_props, or, with no priced rung, the safe line at -400
  priced=False). Every DK NFL ladder saved so far has no_price=True -> all NFL legs unpriced
  until FanDuel. Order: biggest projection per market, markets in turn; NFL_PER_TEAM 1.
  parlay_day_log grades NFL off tonight's NFL slate logs by leg["week"] (_nfl_graded).
- Page: NBA/NHL/NFL control (NFL today = ET date: slate_guard has no NFL vocabulary),
  SIZE_NAMES, unpriced legs say "check FanDuel (worth -400)", "price says" label.
- tests/test_parlay_day.py (controls: window past -500; no 16 cap; cost out of the ranking; no
  NFL team cap; an unpriced NFL leg marked priced — each red).
- 12-29 hotfix: the nightly went red — tests/test_reliability.py's 12-27 verdict list missed
  "mixed" (NBA's first mixed night). VERDICTS now has every word reliability.verdict() returns,
  and a check reads them from the engine (control: drop "mixed" -> red).

---

## PICK UP HERE — FanDuel answers GitHub's runners (200, events listed, nba/nhl/nfl); the probe now skips Futures/Specials and samples the league page's player ladders. Parlay log fine — a late nightly, not a bug. 2026-12-28

- First probe (12-28 12:21): sbapi.ny league pages 200 with events; every event tab 0 markets
  because events[0] was "NBA Futures". The NBA league page itself had 255 markets incl. player
  ladders ("10+ Points", "2+ Threes", "4+ Assists", "6+ Rebounds") x 4 games. fd_probe now opens
  the first event whose name has " @ " and writes league_page_ladders (6 markets, every runner:
  runnerName, selectionId, handicap, american). NEXT: read data/fd_probe/latest.json, map
  runnerName -> our pid (by name + team), build engines/fd_props in book_props' board shape.
- Parlay: 12-27 tickets weren't graded at the 11:51 run and no 12-28 ticket was built — the
  "6 AM" nightly ran 12:21 PM ET (GitHub cron delay), so the pick job still had 12-27's slate
  and partial grades. Waiting is the designed behaviour; replayed locally both leagues grade.
  12-27: NBA 14 and 5 lost, NHL 14 and 5 lost.
- parlay_day_log's [verify] record line now counts its own league only (was all leagues).
- tests/test_nfl_grade.py (control: first event opened again -> red).

---

## PICK UP HERE — NFL projections graded nightly + "Safe alt lines" on NFL Projections (cushions for 75/80/85% from the record, worth-it price beside them); FanDuel probe rides the nightly (Izzy bets FanDuel only). 2026-12-27 (2)

- MEASURED (data/nfl/projections, last projection before each game, vs this season's game logs
  in the nightly archive's nfl/games.json, weeks 3-16, 2,576 rows): the site misses by about a
  season average (pass yds 65.0 vs 66.4, rush 27.1 vs 25.4, rec 1.9 vs 1.9, rec yds 29.0 vs
  29.6, R+R 32.9 vs 32.5). Cushion for 80% (what -400 needs): pass 68.2, rush 28.2, rec 2.1, rec
  yds 31.8, R+R 35.9; 75%: 56.3 / 23.3 / 1.8 / 26.6 / 28.3. His rules were thin (pass 40 under
  70.7%, rush 15-20 under 67-72%, R+R 20 under 65%). 2025 logs (season avg as base) agreed.
- engines/nfl_grade (grade / merge / cushions / need / alt_line / fair_american; MIN_N 150, else
  MEASURED_12_27). nfl_props_grade.py in nightly-data after nfl_precompute: merges into
  data/nfl/graded_props.json (seeded with the 2,576 rows), writes data/nfl/cushions.json; both
  committed with the NFL projection log. NFL_Projections: "Safe alt lines" card (75/80/85%,
  rows[:30], one-leg-per-passing-game note); the "Measured against outcomes" help text updated.
- fd_probe.py in nightly-data after book_props_grade: FanDuel's public sbapi (ny, then nj; the
  web page's _ak), league page per nba/nhl/nfl, then one event's tabs; SUMMARY only (market
  names, 4 sample markets x 4 runners) -> data/fd_probe/latest.json + dated (14 kept), committed
  with data/props. NEXT: read latest.json — if a tab returns player markets, build
  engines/fd_props (parse -> board in book_props' shape), save like data/props/<lg>, show FD
  next to DK, grade it. If every try is 403/geo-blocked, say so; no paid API (rule).
- NBA alt helper "Your price" help now says FanDuel or DraftKings (read() is book-neutral).
- tests/test_nfl_grade.py (controls: first projection kept -> red; safe line rounded past the
  cushion -> red; need() ignoring MIN_N -> red; probe raising on a failed request -> red).

---

## PICK UP HERE — Parlay of the Day (NBA + NHL pages): Izzy's 14-leg ticket of DK overs priced -500..-800 plus a 5-leg one from the same ranking, picked by MEASURED stat cost (not our projection), logged by the pick job until the first game and graded next night. 2026-12-27

- MEASURED (data/props/<lg>/ ladders 12-13..12-26 x graded actuals, overs -450..-800, one per
  player-game-stat-line): NBA 3,149 legs hit 81.3% vs DK 85.4% (-4.8%/leg), NHL sog 537 83.1% vs
  85.5% (-2.9%). Projection quartiles (mu-line)/sqrt(mu) do NOT sort them (NBA 80.5/81.9/81.8/
  81.1%). Stat does, both halves: R+A -1.9|+0.1%, ast -3.1|+1.8%, reb -2.6|-3.6%, pts combos
  -3..-9%. Heavier is cheaper (-450..-550 -5.7%, -651..-800 -3.6%).
- Walk-forward replay (stat costs from earlier nights only, Dec 16-26): NBA 14-leg 3-7 +5.73u,
  legs 110/124 = 88.7% vs DK 87.2%; 5-leg 6-4 +1.07u; a no-ranking control did about the same
  (14-leg 3-7 -0.64u). No edge shown — 10 tickets says nothing. NHL 14-leg 1-6, 5-leg 3-4.
- engines/parlay_day: LEG_COST (measured; unmeasured stats never used), candidates (rung
  nearest -500 inside -800..-500, Active/Probable only, needs our mu so it gets graded, skips
  started games), pick (cost, then heavier; 1 per player, MAX_PER_GAME 3), ticket (dk vs est =
  prod((1+cost) x implied)), grade (DNP = void), record.
- parlay_day_log.py in slate-picks.yml after splits_log (commits data/parlay): grades days whose
  events are all in data/props/graded (or after GIVE_UP_DAYS 3), logs today from
  app/data/<lg>/games.json + data/props/<lg>/, rebuilt each run until the first start_et, then
  frozen. views/Parlay_Of_The_Day.py reads data/parlay/log.json only.
- NOT in it (said on the page): alt spreads / NHL +2.5 puck line (no saved DK prices), NFL props
  (DK saved since 12-26, not graded), NHL points (too few heavy legs). Re-measure LEG_COST in a
  few weeks with the same script approach (one price per player-game-stat-line).
- Also: tests/test_reliability.py no longer pins one night's verdict (NBA went "honest" on the
  shown basis 12-26 and the test went red on main) — checks verdict + basis are valid words.
- tests/test_parlay_day.py (controls: no one-per-player -> red; window to -450 -> red; no freeze ->
  red; grading before the games are graded -> red). Reliability: verdict "bogus" -> red.

---
