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

## PICK UP HERE — Alt-line helper no longer says "Worth it": a price CHEAPER than the record's fair price is now a warning ("check the news first"), because on DraftKings' own saved alt prices those legs lost on unseen nights. 2026-12-26 (2)

- MEASURED on data/props/nba (DK's full ladders, 12-13..12-25) + graded actuals, one price per
  player-game-stat at the default cushion and one rung further (6,769 legs): every stat loses
  at DK's price — threes 1 under -1.0%, assists 1.5 -2.0%, points 3.5 -4.7%, R+A 2 -4.4%, P+A
  3.5 -9.2%, rebounds 1.5 -11.1% (PRA 3.5 +1.3% on 194). Walk-forward selection "DK price beats
  the record's fair price" (record = earlier nights, by stat x projection band): 2,102 legs hit
  63.7% vs 75.0% expected, -5.2%; 6+ pts cheaper: 1,004 legs, 55.8%, -7.4%. Cheap = news.
- engines/nba_alt_lines.read(record_hit, price) -> "cheap" (more than CHEAP_BY 0.02 under the
  record's hit rate: a WARNING) | "usual" (DK's price, its cut in it). verdict() is kept for
  nothing on the page; don't wire it back.
- NBA Props alt helper: the table is Player / Proj / Alt line / Your price (the model-chance and
  "Worth it at" columns are gone — the model's alt chances were overconfident too); the record
  line says these legs steady a ticket, they are not an edge.
- Not built (Izzy chose the fix only): a DK price column from the board's ladder, and a nightly
  per-stat cushion scoreboard. Re-run the measurement by hand in a few weeks.
- tests/test_line_pull.py (controls: cheap/usual swapped -> red; page back on _al.verdict -> red).

---

## PICK UP HERE — NBA cards: the "TEAM vs OPP · ~min" line is back (the pill's model note had overwritten it and showed as raw "<i>model 44%</i>"), and the cards filter by a hit-rate chip (window L5 / L10 / L20 / Season / H2H, at least 50-100%). 2026-12-26

- Izzy, 12-26 screenshot: no minutes on the cards and "<i>model x%</i>" under each bet. Cause:
  nba_cards.html() reused the name `sub` for the pill's small-print note (since 57e766e5, the
  DK fair pill), so every card with a chance lost its sub line — NHL cards too (they share
  html()). Now `model_note`.
- nba_cards.passes_hit_filter(chips, window, at_least): the SAME chip the card shows (tonight's
  card line, side picked); fewer than MIN_CHIP_GAMES or no games is NOT a pass. NBA Props
  (Cards view): "Hit rate window" (Any default) + "At least" (60% default), keys nbap_hr_win /
  nbap_hr_min, so the URL keeps them (url_state's nbap_ prefix).
- MEASURED before shipping (graded NBA main lines, 10+ earlier graded games): L5 4-5 & L10 8-10
  went over 52.4% vs DK's 52.4%; the 3.5-under cushion hit 72.6% hot vs 72.4% in between, 77.0%
  cold. The filter narrows the list; it is not an edge — say so if asked.
- tests/test_nba_cards.py (controls: model note back in `sub` -> red; too-few-games passing ->
  red). AppTest of the real page with fake rows: 12 -> 2 (L10 60%+) -> 0 (80%+).

---

## PICK UP HERE — The research boxes survive a page reload: game / stat / side / market / kickoff / the parlay legs ride in the URL (?w=<json>&d=<ET date>) and a new session restores them the same day. 2026-12-23 (3)

- Izzy, 12-23: after switching apps the page came back (12-12's ?sport=&page=) "but it's like
  resetting". Cause: iPadOS / Safari RELOADS a backgrounded tab to save memory; a reload is
  always a new session (the one-hour disconnectedSessionTTL only covers a dropped connection),
  and only the page was in the URL.
- app/engines/url_state.py (pure): pick (PERSIST prefixes — nbap_ nbs_ nhlc_ nhs_ ge_
  nfl_proj_ nfl_pc_player nfs_ td_ bf_sport / game / grp / stat / side / line; scalars and
  lists of scalars only — never the slip, the view, a data editor), encode (compact JSON, longest
  dropped first to MAX_CHARS 1500), decode (malformed -> {}).
- app.py: the first run of a session restores ?w= when ?d= is TODAY (ET) — yesterday's game
  index would point at another game; _remember_place writes ?w= + ?d= before each page draws
  (beside sport / page; Home keeps them).
- MEASURED on Streamlit 1.59 first: a restored value no longer among a widget's options falls
  back to its default (no error); the "default value + Session State" notice is a server LOG
  line only. Browser check: NFL Projections, Passing yards + Sunday Night, reload -> both kept.
- tests/test_url_state.py on the real app.py (controls: same-day check removed -> red; PERSIST
  matching everything -> red).
- New widget on a research page? Give it a key with that page's prefix and it is remembered.

---

## PICK UP HERE — Relying on the numbers: the chance the page SHOWS (NBA, after the line pull) is now captured + graded, a correction is fitted on it nightly (recal_shown, used by the Bet Finder for pulled projections once it beats on unseen nights), and a "How reliable are these chances?" panel sits on NBA Props and NHL Model. 2026-12-23 (2)

- MEASURED on the graded record (main lines, 10-24 -> 12-22): NHL chances HONEST (said 24 / 35
  / 45 / 55 / 63% -> hit 26 / 38 / 46 / 53 / 63%, n 21,848). NBA pre-pull chances
  OVERCONFIDENT (said 25 / 36 / 63% -> hit 43 / 46 / 54%, n 33,787); DK's fair chance
  calibrated. Projection miss ~= DK's line miss everywhere (NBA pts +-5.1 vs 5.0; NHL sog
  +-1.2 vs 1.2). Rest / back-to-backs TESTED on 2025 (walk, 18,882 player-games): B2B
  actual/projected 1.03, 2+ days 0.98 — ~1 point on 25, NOT worth adding (selection: stars sit,
  teammates soak minutes, which the out-bump already carries).
- THE GAP: graded rows held the PRE-pull chance; the NBA pages show the pulled one (12-11), so
  what Izzy sees was never graded. book_grade.capture now adds the shown chance (8th field;
  _shown_row = the page's own line_pull.apply_rows on the nightly board); grade_event appends
  it LAST -> graded rows index 13 (readers all use len >= 13: safe). NHL / NFL: shown = delivered.
- record_calibration.fit(col=SHOWN) -> scorecard "recal_shown"; weights(..., shown=True);
  Bet Finder _rc_side(pulled=...) uses it for pulled rows (never the raw fit — no double
  correction), only when its walk-forward test beats (z >= 2, 300+ lines).
- app/engines/reliability.py: summary (bands, DK beside, Brier, typical miss, verdict honest /
  overconfident / underconfident / mixed), html, load. Basis switches to the SHOWN chance at
  MIN_SHOWN = 2,000 main lines (~4 NBA nights), saying which it uses. book_props_grade writes
  data/props/reliability.json nightly; today's ships with the batch.
- tests/test_reliability.py (controls: _shown_row never pulling -> red; basis never switching
  -> red). test_book_grade / test_matchup_grade shape checks updated (8 captured fields; graded
  row [.., letter, mu, actual, shown]).

---

## PICK UP HERE — Public splits are GRADED now: the daytime job attaches ESPN finals to the archive and scores four fixed systems at DraftKings' own pre-game odds (data/splits/grade.json), shown on Home with an honest verdict ("too few" until 300 bets). 2026-12-23

- CHECKED FIRST (12-13 -> 12-23 unattended): every job ran (51 slate-picks, 33 NFL logs, 33
  prop snapshots, 10 calibration grades). NFL fixes held: one QB per team on every board; the
  nightly now fits this season's priors (ypa [7.188, 304.4], ypc [4.183, 100.6], ypt [7.527,
  67.6]). Splits archive: 82 NBA / 81 NHL / 46 NFL games, ALL snapshots pre-game (DK drops a
  game once it starts).
- app/engines/splits_grade.py (pure): start_time / pre_game (DK's "Sat 12/12 · 7:00 PM ET",
  year rollover), final_from (ESPN events matched by splits.match), outcome (ML / spread incl.
  push / total), profit (units at the snapshot's odds), picks, report. SYSTEMS FIXED IN
  ADVANCE (never tuned on results): money_dog (ML underdog, money - bets >= 10 pts; favourites
  draw money by price alone), money_lead (spread / total side, money - bets >= 10), fade_public
  (ML side with <= 25% of bets), every_dog (baseline the dog systems must beat). Verdict:
  "too few" under MIN_N = 300; "edge" / "loses" only when ROI is 2 SE clear of zero.
- splits_grade.py: in slate-picks.yml BEFORE splits_log (morning run grades last night);
  one ESPN scoreboard per league-date (espn_feed.fetch_scoreboard), graded games never
  re-fetched, always exits 0. Writes data/splits/grade.json.
- splits_log.merge_archive: an at/after-start snapshot never replaces a pre-game one; a
  result already attached is kept.
- Home: one caption line under the splits ("Graded so far ... Needs 300+ bets").
- Pace (from the archive): money_lead has 300 bets already (verdict on the first run),
  every_dog ~5 days, fade_public ~2 weeks, money_dog ~1 month.
- tests/test_splits_grade.py (controls: money_dog taking favourites -> red; profit at
  negative odds as odds/100 -> red). ESPN faked; the first real run is the live check —
  read its "splits: N games graded" log line.
- Only a system whose verdict reads "edge" may ever colour the Home bars.

---

## PICK UP HERE — Yards per carry and per target now shrunk toward the league like yards per attempt — shipped only after a 2025 walk-forward showed it predicts better (rushing RMSE 19.27 -> 17.26, receiving 20.50 -> 19.09). Closes the 12-13 open item. 2026-12-13 (2)

- WALK-FORWARD (2025 logs in the repo): each week 4-18 predicted from earlier weeks only, the
  prior refitted on those weeks, ACTUAL volume (so only the rate is judged). Raw vs shrunk vs
  league: rushing 19.27 / 17.26 / 17.28; receiving 20.50 / 19.09 / 19.44; passing (the 12-13
  ypa fix) 56.85 / 50.12 / 51.12. Shrunk wins in every evidence band incl. 100+ carries /
  targets. ypc is nearly pure noise (shrunk ~= league) — a known NFL result.
- nfl_precompute: rate_prior(logs, sec, nk, yk, min_n) (the normal-normal fit, generalised;
  qb_ypa_prior unchanged), skill_rate_priors -> league["rate_priors"] {"ypc", "ypt"} nightly;
  merge_prior ships ypc_n / yards_per_target_n (evidence at each rate's own fitted weight).
- app/engines/nfl_projection: shrink_rate (shared with ypa), _evidence (x_n, else this
  season's tot.car / tot.tgt), RATE_PRIOR_2025 = {"ypc": (4.357, 277.7), "ypt": (7.369, 74.1)}
  = skill_rate_priors on 2025 (fallback until a file carries the fit). Applied BEFORE the
  matchup multiplier; rows carry ypc_raw / ypc_n / ypt_raw / ypt_n; why() says it.
- EFFECT: top backs' rushing projections come down a few yards (a 5+ ypc back is pulled
  toward 4.36), small samples stop producing outliers; receivers move less (k = 74 targets).
- tests/test_nfl_rate_shrink.py re-runs the walk-forward as a guard (controls: raw ypc in the
  projection -> red; shrink_rate returning raw -> red). test_nfl_projection's rushing
  mechanics checks start from the shrunk rate (fixture carries ypc_n); so does
  test_defense_matchup's "failed multiplier" check (its own control still red).

---

## PICK UP HERE — NFL QB projections fixed: only the STARTER gets his team's pass attempts, and yards per attempt is shrunk toward the league (Flacco was projected for 839.5 passing yards). 2026-12-13

- Izzy's screenshot: Flacco 839.5, Rudolph 284.9 (season avg 107.5), Sanders 282.1 (101.6).
  TWO BUGS: (1) the nightly lists up to 2 QBs per side (SIDE_ROLE_CAP) and project_player
  handed EVERY one the team's full attempts — today's log had two "starters" on most teams
  (Flacco + Burrow, Keenum + Williams, Milton + McKee...). (2) yards per attempt was RAW while
  cmp / td / int were shrunk; merge_prior fits separate last-season weights for qb_rate and
  ypa, so Flacco got a starter's attempts from 2025 but a ypa from 1 throw (23 yds / 1 att):
  36.5 x 23 = 839.5.
- FIX app/engines/nfl_projection: mark_qb_starters (called from attach_td_shares, so every
  caller — Projections, Sim, model_view, TD Edge, nfl_prop_check — gets it): starter = most
  attempts (else passing yards) in the team's most recent game, skipping anyone ruled out;
  a side's only QB starts; no log -> most attempts per game. The backup gets NO passing
  projection (qb_backup flag; missing, not guessed). ypa shrunk normal-normal EB:
  (ypa*n + mu*k)/(n + k), n = p["ypa_n"] (new) else this season's attempts (tot.pa_att) else
  pass_att*pass_gp. why() says how much it was pulled.
- MEASURED (rule 1), 2025's 96 passers: league 7.02 ypa, per-attempt sd 9.2, true QB-to-QB sd
  0.63 -> prior worth k = 216 attempts. nfl_precompute.qb_ypa_prior fits it NIGHTLY into
  league.qb_priors.ypa (None if the season cannot support a fit); YPA_PRIOR_2025 =
  (7.019, 216.2) is that same function on 2025 — the fallback until a file carries the fit.
- nfl_precompute also logs pass_att per game (starter by attempts, not yards) and ships
  ypa_n (attempts ypa rests on, at ITS fitted weight).
- tests/test_nfl_qb_starter.py (controls: backup check removed -> red; ypa raw -> red).
  test_nfl_two_seasons' strength checks start from the shrunk rate now (its own control still red).
- Takes effect on the next deploy for today's games (view-time); the nightly fit + logged
  attempts from the next nightly.
- ALSO IN THIS BATCH — kickoff-window filter on NFL Projections ("Kickoff": All / Early · 1 PM
  / Late · 4 PM / Sunday Night / Monday Night ...; nfl_week.window_options + WINDOW_LABEL;
  only windows with games left; a picked window gone final resets to All).
  tests/test_nfl_window_filter.py (control: alphabetical order -> red). Checked in AppTest on
  the real page: Flacco off the board, Burrow 267.5, "Sunday Night" leaves only that game.
- AUDIT of the other markets on the 12-13 board: sane (Gibbs 100.7 rush, JSN 114.7 rec,
  Chase 7.6 rec); every QB market had the two-starter bug (fixed above). OPEN, NOT SHIPPED:
  ypc / ypt are not shrunk either. Measured on 2025: ypc league 4.36, per-carry sd 6.6, true
  RB sd 0.40 -> k = 278 carries; ypt 7.37, sd 9.5, true sd 1.1 -> k = 74 targets. k = 278
  would pull even a full-season back noticeably -> changes EVERY rushing / receiving number,
  so it must pass a walk-forward test (nfl_prop_check) before it ships.

---
