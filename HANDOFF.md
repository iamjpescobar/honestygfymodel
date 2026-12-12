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

## PICK UP HERE — Visual plan finished: Bet Finder verdict cards, a "Tonight's slate" hero on Home (NBA / NHL / NFL), plus three fixes from Izzy's live screenshots (NHL season chip read 7500%, "O2.5" read as "02.5", NFL "Active" tagged yellow) and actions/cache v5. 2026-12-12

- FIX engines/nhl_cards: the nightly ships season rates in PERCENT (nhl_precompute._rate,
  75.0 = 75%); the chip divided by nothing -> "7500%". Now /100. The test fixture had used
  0.55 (a share), which is how it slipped — fixture now 55.0, plus a check that the precompute
  really ships percent. Market labels "Shots on goal over 2.5" (an O in the mono font read 0).
- FIX engines/nba_cards: QUIET_STATUS (active / healthy / available / probable) is not a flag.
- engines/verdict_cards.py (pure): every typed price on Bet Finder as a card — the call (SKIP
  for no value), your price / worth it at / edge, and a bar of our chance against what your
  price needs, tinted in the call's colour only when our chance clears it (a CHECK never wears a
  bet colour). Footer: Def vs pos, book, our model, stake, DK-fair / anchored basis; the guard
  note. Players AND game lines; "Full numbers table" expander keeps every column. Adds no number.
- engines/slate_home.py (pure) + Home._render_slate (first on Home): every NBA / NHL game
  tonight and the NFL week as tiles — logos, time (LIVE + clock in progress), split win-chance
  bar, projected score + total, market's chance when a moneyline is posted. NO pick / lean /
  edge colour: these game models have not beaten the market (no false STRONG). Disk only
  (slate_guard / nfl_week; rule 5). Jump links to NBA Props / NHL Model / NFL Projections. The
  MLB best-games card stays quiet when MLB has no slate and the slate hero drew games.
- Tests: test_verdict_cards (controls: bar always "ahead"; SKIP shown as a dash),
  test_slate_home (controls: finals kept; missing chance shown as 50%), test_nhl_cards /
  test_nfl_cards additions (controls: no /100; empty QUIET_STATUS). test_best_games: the hero
  may be the slate or MLB's (both forward-looking), still above last night (control: last night
  moved first -> red). test_live_injuries exempts Home (team numbers only; no network on Home).
- .github/workflows/nightly-data.yml: actions/cache@v4 -> v5 (Node 24; same inputs).
- The visual plan (cards on NBA / NHL / NFL / Bet Finder, compact tops, slate home) is DONE.

---

## PICK UP HERE — NFL Projections gets PLAYER CARDS (visual pass #3, NFL): the shared card layout for football in place of the plain top-5 boxes — projection on the pill (no book price in the free feed), season average, matchup multiplier + implied points, hit-rate chips at the half-point nearest his projection. 2026-12-11 (8)

- engines/nfl_cards.py (pure): line_near (74.2 -> 74.5), chips L3/L5/Season/H2H from
  the player's game log (H2H matched on the log's FULL team name — nfl_projection rows now
  carry "_opp_name"), card(). Markets the log does not carry (carries, attempts,
  completions, QB rate markets) show "—" chips, never a guess. Anytime TD: chance + fair
  price on the pill, chips = games he scored.
- engines/nba_cards.html: optional c["pill_text"/"pill_label"/"pill_sub"] (projection pill),
  c["bet_text"], c["strip"] (a sport's own matchup line). NBA/NHL cards unchanged.
- NFL_Projections: "Cards to show" Top 12 / Top 24 / Everyone, sorted as the board; the
  table and "check a prop at your price" are below as before.
- tests/test_nfl_cards.py (controls: H2H on abbreviation only -> red; chip guessed for a
  market not in the log -> red). test_nfl_projection's name-key check now guards the new path.
- HOTFIX in this batch: NBA Props and NHL Model crashed on Render with "SyntaxError: f-string:
  unterminated string" in nba_cards.py — a quote nested inside an f-string is Python 3.12+
  only and Render runs 3.11 (the sandbox runs 3.13, so every test passed). The card's sub line
  is now built outside the f-string. NEW tests/test_py311_syntax.py compiles every .py with
  python3.11 when present, else a token check for that construct (control: the 12-11 line in a
  temp file -> red on both paths). Write f-strings 3.11-safe.
- Next on the visual plan: Bet Finder results as cards, then the slate home screen.

---

## PICK UP HERE — NHL Model gets SKATER CARDS (visual pass #3, NHL): the NBA card layout for hockey — one market at a time, DK's fair chance when DK posts that exact line, chips from his own games, the matchup letter; filters for game / market / grade / count. 2026-12-11 (7)

engines/nhl_cards (pure) builds card dicts for engines/nba_cards.html,
which now takes any league (ESPN headshot / logo URLs by league, optional
"nums" and "sub" per card; chips grid auto-fits 4 or 5 windows).
- MARKETS: shots O1.5 / O2.5 / O3.5, points O0.5, goals O0.5 (keys of
  row["probs"]). Chance = DK's no-vig chance only when DK's main line IS
  the card's line with both prices (dk_pair) — every NHL prop market has
  trailed DK — else our model's ("OUR MODEL").
- Chips: H2H = his log games vs tonight's opponent (log "opp" is the team
  display name; matched on name / abbr / id), L5 / L10 from the last-10 log
  (this season), Season = sog2_rate / sog3_rate / pt1_rate from the
  nightly's skater summaries, "—" for markets without one.
- Card numbers: Expected (exp_sog / exp_pts / mu), Line, PP min; flags =
  position · PP unit; letter = defense_matchup.badge + rank, Overall D.
NHL_Model: a "Skater cards" card above the game cards (Game, Market,
Matchup grade, Show 24 / 48 / everyone), sorted by chance. Visual list
left: NFL props cards, Bet Finder results as cards, slate home screen.

Tests: test_nhl_cards. Controls red: DK fair used off DK's line; a season
chip guessed.

---

## PICK UP HERE — Compact page top on every page (visual pass #2): bankroll & staking is a small button (it opened itself on every betting page while the bankroll was 0), "How to read" is an ⓘ button, Sync is a quiet link, the late-scratch banner is one line that opens to the names, the header leaves less space; NBA Props puts View / Grade / Show on one line. 2026-12-11 (6)

All in the SHARED pieces, so every page that calls them changes:
- model_view.staking_controls: st.popover labelled with the settings
  ("Bankroll & staking · $500 · 1/4 Kelly · max 2%", or "· not set (value
  only, no stakes)"), width="content"; was an expander with
  expanded=not bankroll.
- kc_theme.how_to_read: st.popover("ⓘ How to read this page").
- live_sync.sync_latest_button: type="tertiary".
- live_injuries.render_note: when someone was ruled out, an HTML <details>
  ("⚠ N ruled out since this morning — removed from every board", the
  names inside, escaped); otherwise the same quiet caption.
- page_header CSS: subtitle margin 1.6rem -> 0.6rem, rule 14px/1.6rem ->
  8px/0.9rem.
Checked in a real browser (streamlit run + playwright, sample data): the
first NBA cards show on the first screen at iPad width. Visual list left:
#3 the same cards on NHL / NFL props and Bet Finder results, #4 a slate
home screen.

Tests: test_compact_top. Controls red: the injury banner back; the staking
panel opening itself.

---

## PICK UP HERE — NBA cards: at DraftKings' line the pill now shows DK's no-vig chance ("DK fair", our model's in small print); hit-rate chips on fewer than 3 games are neutral. From Izzy's first live screenshot. 2026-12-11 (5)

Live cards (12-11 7:47 AM) worked — photos, logos, the pull (Tatum proj
25.3 vs DK 25.5) — but every over read 43-44%, worth it ~+130: with the
projection pulled to DK's line, nv.chance's over sits a few points under
50% for everyone, while overs at DK main lines hit ~48.5%. The book's
chance has beaten ours there (scorecard), so the card's pill at DK's line
= nba_cards.dk_fair (both DK prices, kept now in r["line_pull"][stat]
"over"/"under" by line_pull.apply_rows), labelled "DK fair", with "model
x%" under it; at his usual line (no DK line) it stays our model's. A
1-game H2H lit 100% bright: tone(p, games) is "na" under MIN_CHIP_GAMES 3.

Nightly 12-11 (logs_131824364426): PULL USED for pts 0.911 z 5.87, reb
0.831 z 4.28, ast 0.622 z 2.89, tpm 0.381 z 2.14; recal NBA used (only
as the fallback on unpulled rows); run clean, deploy hook ok. Housekeeping
noted: actions/cache@v4 on Node 20 (deprecation warning) — bump later.

ALSO (same batch, Izzy 7:55 AM): the card shows the matchup — the
Def-vs-pos letter for the side picked (nv.grade), its size / rank text and
Overall D (nv.overall) in a strip above the chips; the Cards view filters
by grade (multiselect A-F on nba_cards.grade_letter) and count (Top 30 /
Top 60 / Everyone), on top of the page's Game box; caption says "N of M
players, highest projection first (ruled-out players left out)".

Tests: test_nba_cards (+8), test_line_pull (+1). Controls red: the pill
keeping our model's chance at DK's line; a 1-game chip colored; any text
read as a grade letter.

---

## PICK UP HERE — NBA Props opens on PLAYER CARDS (face + team logo, Proj / DK line / his usual line, colored hit-rate chips H2H-L5-L10-L20-Season, chance + worth-it pill); the table is one tap away. First piece of the site-wide visual pass. 2026-12-11 (4)

Izzy (12-11, comparing with the HOF app): the site reads like a
spreadsheet — no faces, wide tables, long text first. Plan agreed, in
order: (1) NBA Props cards [DONE], (2) a compact page top on every page
(Sync + one-line injury note + "How to read" as a small info toggle, long
captions inside it), (3) the same cards on NHL / NFL props and Bet Finder
results, (4) a slate home screen (tonight's games as cards, top plays).

**engines/nba_cards (pure):** card_line = DK's two-sided main line when
the projection was pulled to it (r["line_pull"]), else his usual line;
hit_rate side-aware, a window with no games -> None ("—", never 0%);
chips over REGULAR games (H2H vs tonight's opponent via nv.h2h_values);
tones 60%+ good / 40-60 mid / under 40 bad (site blue scale, bad = outline
+ faint text so it reads apart from mid); html() escapes every string;
headshot https://a.espncdn.com/i/headshots/nba/players/full/{pid}.png and
logo .../teamlogos/nba/500/{abbr}.png, hidden on error (blocked in the
sandbox — look checked with blanks there; confirm on the live site).
**NBA Props:** "View" Cards | Table (Cards default, first 30 players by
projection); in Cards the table (prices typed there) sits in an expander.

Tests: test_nba_cards. Controls red: an empty window read as 0%; unders
counted like overs.

---

## PICK UP HERE — Matchup-letter lead TESTED and DEAD: letters add nothing to DraftKings' price walk-forward and betting them loses 5.6-8.9%. NBA Props gets a "DK line" column. 2026-12-11 (3)

Walk-forward (each night: per-letter shift = sum(hit - DK fair) / (n +
300) from the nights before; DK's chance + shift, scored on that night):
- NBA n 17,948: Brier DK 0.24826, DK + letter 0.24838 -> fails z -0.75.
  Betting the letter's side (shift 2+ pts) at DK's own price: 9,349 bets
  roi -5.6% (z -5.81), both halves negative. The 12-11 "A overs -2.7"
  read was NBA unders beating DK fair at EVERY letter (A -2.2 ... D -1.3,
  F +0.1), not the letter.
- NHL n 12,497: 0.23287 vs 0.23295 -> fails z -0.59; 2,790 bets roi -8.9%.
Letters stay context only, every sport. Don't revisit without new data.

**NBA Props:** a "DK line" column (nba_view.dk_line: the two-sided main
line from r["line_pull"], else "—") beside Proj and his usual line.

Tests: test_line_pull (+1). Control red: dk_line falling back to his line.

---

## PICK UP HERE — recal.zip AND accuracy.zip were both pushed (12-11): the Bet Finder's "Our model" recalibration now skips rows whose projection was pulled toward DK's line, so the two never correct the same thing twice. 2026-12-11 (2)

recal (engines/record_calibration, commit 6b3054c2) was meant to be
dropped once line_pull existed, but it was installed first. Its fit is
made on UNPULLED captured chances; applied to a chance from a pulled
projection it would pull toward the book a second time. Now: Bet Finder
rows carry "_pulled" (bool(r["line_pull"])), and _rc_side is used only
when the row was NOT pulled — i.e. as a fallback when line_pull is not
used for that stat or DK had no two-sided line. The nightly keeps fitting
and printing both ("RECALIBRATED CHANCES", "PULL TO DRAFTKINGS LINE").

Tests: test_record_calibration (+2). Control red: recal applied on a pulled
projection.

---

## PICK UP HERE — NBA projections pulled toward DraftKings' line (fixes stars under-projected: x1.083 at 25+ point lines) on every NBA page, and an alt-line helper on NBA Props for the "3-4 under the projection" way Izzy bets. Six-week audit inside. 2026-12-11

Izzy (12-11): "check for improvements ... accuracy and legitimacy"; "a
player of elite caliber can be overpriced on our end ... matchup and
performance should influence that"; he researches NBA by going 3-4 under
our projection. Read from the graded record (from 10-27):
- Every NBA / NHL main prop market still loses to DraftKings (NBA z -2.7
  to -4.7 on 2,900-3,900 lines; NHL z -2.2 to -3.4). DK-fair pricing on
  the Bet Finder (11-03) stays. No side / threshold / half-season of
  disagreement holds a profit. Our delivered NBA over chance at DK main
  lines: 43.8% vs 48.5% hit, logistic slope 0.31 (a recalibration was
  built and DROPPED unshipped — the pull below fixes the cause).
- STARS: grouped by DK's line, actual / ours x0.956 (pts < 10) ... x1.067
  (20-25) ... x1.083 (25+); reb 10+ x1.079; PRA 35+ x1.091. Scaling by OUR
  projection's size does not fix it (power ~1.0, test not better): the
  book's line carries the information.

**Now (engines/line_pull):** mu' = mu + s (DK line - mu), s per stat by
least squares, walk-forward by night (MIN_TEST 300, z >= 2). 12-11: pts s
0.91 z 5.87, reb 0.83 z 4.28, ast 0.62 z 2.89, tpm 0.38 z 2.14 -> all
USED; chances at the line from the pulled mean: points Brier 0.2556
served -> 0.2514 (DK 0.2497). nba_precompute fits model["line_pull"]
(verify "PULL TO DRAFTKINGS LINE NBA"); nba_view.load -> pull_rows()
applies it at tonight's TWO-SIDED DK main lines (book_props board),
before the late-news bump; combos re-summed; r["line_pull"] + a why
note. The shipped rows and book_grade.capture stay UNPULLED so the record
keeps grading the model and s stays learnable. NHL not pulled (lines at
0.5 / 1.5 are not means; our NHL means beat them z 6-8).

**engines/nba_alt_lines + NBA Props "Alt-line helper":** line = floor(mu -
under) + 0.5; defaults 3.5 under for pts / pra / pr / pa, 1.5 reb / ast /
ra, 1.0 tpm (3.5 under clears 91-94% for reb / ast: fair -1,000+). Per
player: the model's chance at that line (nv.chance on the pulled mu),
worth it at, "Your price" -> Worth it / Too expensive; the record line
(3.5 under our projection: pts 70.9% fair -244, pa 70.1%, pra 68.0%, pr
67.8%). NOTE engines/alt_lines is the GAME-line module — different file.

LEADS (not built): matchup letter vs DK's own chance — NBA overs vs A
defenses hit 46.9% vs DK fair 49.6% (-2.7, n 5,076); NHL A +1.7, F -2.0.
Neither clears the vig at DK prices; test walk-forward before use.

Tests: test_line_pull. Controls red: a one-sided line pulled; s fitted on
the night it scores; the alt line rounded up.

---

## PICK UP HERE — NFL Projections and NFL Simulator crashed on a quarterback with pass attempts but no passing yards (TypeError None / float); fixed: no yards-per-attempt when either piece is missing. 2026-11-22

Izzy (11-22, Sunday): NFL Projections (Rushing yards) and the NFL
Simulator (MIN @ SF) showed "TypeError: unsupported operand type(s) for /:
'NoneType' and 'float'" at nfl_projection.project_player line 226,
ypa = p.get("pass_yds") / p.get("pass_att"). One QB in the feed carried
attempts with no yards; every page projecting a whole roster
(projection_rows, nfl_sim, model_view, edge_boards) died on him.

**Now:** ypa only when pass_att is truthy AND pass_yds is not None — no
passing-yards projection for that QB (missing is not zero), the rest of
his line and every other player unchanged.

Tests: test_nfl_qb_missing_yards. Control red: the old division.

---

## PICK UP HERE — Bet Finder: markets that have not beaten DraftKings are priced at DK's own no-vig chance (bets = a better price than DK's fair one); NHL audit — every NHL prop market behind or even with DK, letters don't sort results on DK lines, game picks not logged since 10-04. 2026-11-03

Izzy (11-03, NHL-only night): "check Bet Finder, models and all of the NHL
things". Read from data/props/scorecard.json (as of 11-03):
- NHL vs DraftKings, Brier site vs book: a 1,296 lines z -1.8; pts 1,289
  z -2.04 (BEHIND); sog 1,067 z -0.66; g* 1,212 z -1.57; sv 90 z -1.28;
  ladders sog* (93, z +2.18) and sv* (5) the only "beats" (too few).
- The FLAGGED plays (site 3+ pts off DK, book_grade.EDGE_FLAG) at DK's
  prices: a 770 plays -46.4 u, pts 731 -46.5, sog 643 -23.4, g* 139 -33.6,
  sv 62 -6.8 (roi -4% to -24%). NBA the same (pts 777 -38.9, pr 730 -45.1,
  reb 739 -30.7, tpm 591 -23.9, roi 0 to -6%). Those were THIN BETs with a
  stake on the Bet Finder.
- Izzy chose (AskUserQuestion): price at DK's fair.

**Now (bet_finder.dk_fair / DK_FAIR_SUPPORT, views/Bet_Finder.py):** a
market whose status is "no_edge" / "behind" (book_grade.market_status) and
not an anchored-beats call takes DraftKings' de-vigged chance from DK's
two prices AT THAT LINE (book_props.price_at; not the reader's typed
prices) as the chance; our model's chance rides along ("Our model" column,
row["ours"]); support in_range False -> VALUE at most, never STRONG. DK's
own price -> SKIP (the vig); a better price at the reader's book -> BET.
No DK pair at the line -> the old THIN cap. "beats" / "grading" markets
unchanged. Market banner text says so.

NHL findings NOT changed (report only):
- MATCHUP GRADE nhl on DK lines (hit rate by letter): A 42.2% (n 685), B
  46.0%, C 37.8%, D 37.1%, F 42.9% — the letter does not sort results at
  the book's lines. Context only; don't lean on it for NHL props.
- Projection level: assists x1.093 / points x1.070 under the box (n ~990),
  but the level test does not beat (a z 0.46, pts z -1.17) -> stays off.
  Saves over-projected ~5% (24.4 vs 23.3, n 66).
- data/model_picks/nhl.json: 23 picks, all 10-03 / 10-04, none since —
  either no market-anchored value or the logging broke; read "[verify] NHL
  value picks logged this run" in the next nightly log.

ALSO (11-04, same batch — dk_fair was not pushed yet): NBA shot profile,
last season re-read by the prior workflow: 1,230 of 1,235 games by
coordinates, 160,748 / 161,281 within 3 ft of the written distance — the
coordinate reading is VERIFIED. League FG% by zone came out rim 65.2%,
paint 44.3%, mid 41.2%, corner 3 38.5%, above-break 3 35.0% (NBA-like).
But only 1,506 / 2,470 team-games had EVERY player's shots match the box
(usually one shot off for one player — 771 teams +1 FGA), so
nba_research.defense_zones now counts each opponent whose own shots check
out (shots_ok) instead of whole teams: every team-game counts, unchecked
players left out. Paint points (team_ranks) still need the whole team.

Tests: test_bet_finder_dk_fair; test_nba_research (+1). Controls red:
dk_fair from one price; the support allowing the full range (STRONG); the
defense counting an unchecked player's shots.

---

## PICK UP HERE — Double-double chance TESTED and fixed: the simulator alone ran low and was no better than his record; a measured blend of the two beats both on last season's unseen 45 days. Triple-double stays the simulator's, THIN (it predicted half). 2026-11-02 (3)

Measured 11-02 (scratch scripts, local): nm.fit on data/nba/prior_season.json
(38 s), nba_sim.build links / sds, nc.context_rows walk-forward rows, the
test window's 6,652 player-games; nba_sim.simulate per player (n 4,000).
- double-double happened 7.95%; simulator 6.9% (its <2% games: 0.5% said,
  1.8% happened); simulator = independent marginals (Brier 0.05890 vs
  0.05886) — it adds no within-player link beyond minutes / pace.
- his record (last 30 regular games, shrunk 10 games to 7.95%) Brier 0.05889.
- BLEND logit p = 0.3 + 0.3 logit(sim) + 0.8 logit(record), fitted on the
  first 23 days (grid, log loss), scored on the last 22: log loss 0.2194 vs
  sim 0.2325 / record 0.2242; paired by date (Brier) z 2.94 vs sim, 3.01 vs
  record. Calibration on the unseen half 0.009/0.018 at the bottom, then
  0.142/0.142, 0.259/0.264, 0.617/0.635.
- triple-double: 45 happened, simulator 23. Not corrected (45 events).

**Now:** nba_doubles.dd_chance(sim_dd, history) — the page's double-double
chance, labelled "tested"; triple-double = the simulator's, "THIN · runs
low". Constants DD_A/B/C, DD_K, DD_LEAGUE, DD_RECORD_N with the numbers
beside them. Not on Bet Finder / Props (no DraftKings double-double lines
checked in the feed). Next: a nightly re-check on this season's games as
they grade; a triple-double correction once there are enough of them.

Tests: test_nba_doubles (+6). Control red: the blend without the record.

---

## PICK UP HERE — Double-doubles / triple-doubles on NBA Trends: his record game by game (chips per window, how he got them) and the simulator's chance tonight, read THIN (untested). 2026-11-02 (2)

Izzy (11-02, needed before 7 PM): "how can I research double doubles and
triple doubles?" Nothing on the site covered them.

**engines/nba_doubles:** game_cats = how many of pts / reb / ast reached 10
in a game (a missing stat drops the game — never 0); history from the
shipped trend rows; how_he_got_them ("PTS+REB 5"); sim_chance = share of
SIMULATED games with 2+ (3+) at 10+ — the same simulated game, never
marginals multiplied (his stats rise together on big-minute nights).

**Page (NBA_Trends card "Double-double / Triple-double"):** tonight's
chance from nba_sim.simulate run for that one player in his game (game
model mu / sds, sim links, model sizes; cached 15 min), labelled "· THIN"
with "worth it at" (shown 1-99% only); chips Season / L20 / L10 / L5 / H2H on
the games he HAD it (window_hit_chips with line 1.5 / 2.5 on the count of
categories); a bar chart of categories at 10+ with the double-double mark.

UNTESTED: the sim's links were tested on parlays of DIFFERENT players, not
one player's stats together (they move together only through minutes /
blowout / pace in the sim, so it may run LOW on doubles). Next: a
walk-forward check of sim double-double chances vs last season's results
(prior_season games) before the THIN label can lift; DraftKings
double-double lines are not in our prop feed (not checked yet). Steals /
blocks not projected or counted.

Tests: test_nba_doubles. Controls red: a missing stat read as 0; the
chance as marginals multiplied.

---

## PICK UP HERE — NBA Trends gets a research section: a shot-profile court (his zones vs tonight's defense by zone, ranked), team ranks (pace, rating, paint / 3PT / FT points, rebounds), L20 / H2H windows and a minutes line. Display only. 2026-11-02

Izzy (11-02, a competitor screenshot): "make our NBA research page similar
to this — I love that shot profile thing". Play types (spot up, PnR) were
NOT built: Synergy tracking is a paid feed and the NBA stats site blocks
servers — anything made up would be a guess dressed as data.

**Data (nightly, no new fetch):** nba_box.parse now also reads FG / FT /
3PT made-att and OREB (fgm, fga, ftm, fta, tpa, oreb; the model's game
tuple is unchanged). nba_pbp.parse adds shots(): each field goal's zone —
rim (<= 4 ft), paint, mid, corner3 (within 9 ft of the basket along the
floor = below the break), above3 — from ESPN's shot coordinates, with the
basket FOUND from where layups / dunks sit (either axis, either end), used
only when 70%+ of a game's shots land within 3 ft of the distance written
in the play; otherwise zones from that written distance ("three" / "two"
when the side / distance is unknown). A blocked shot is the shooter's
(named after "blocks" in the text). shots_ok = players whose shots equal
their box FGA / FGM; teams_shots_ok = teams where everyone does — only
those games count (missing is not zero). team_box = team box totals.
**ESPN's coordinate format is NOT verified** (blocked in the sandbox): read
the "[verify] NBA SHOTS this season" line — games by coordinates vs by
written distance, coordinate agreement, players / teams matching the box.
If "by coordinates" is 0, the feed's shape differs: everything falls back to
the written distance (no corner / above-break split) until fixed.

**Research (engines/nba_research, built by nba_precompute.build_research
into games.json "research"):** per season (cur; last once the
"NBA prior play-by-play" workflow is RE-RUN, it re-reads 2025-26 with
shots): the slate players' zones, each defense's opponents' FG% by zone
ranked 1st = lowest (toughest, like Overall D), league FG% by zone, and
team ranks — possessions = FGA - OREB + TO + 0.44 FTA; pace per 48;
rating per 100; paint points = 2 x made rim + paint shots (checked games);
offense 1st = most, defense 1st = least allowed, pace 1st = fastest.

**Page (NBA_Trends, engines/nba_research_view):** season radio, the court
(base64 SVG <img>: tint = his share, white box = share, #rank badge red top
third / green bottom third), the zone table, the team-ranks table with an
offense-vs-defense flip; chart windows L5 / L10 / L20 / Season / H2H (his
regular games vs tonight's opponent, both seasons) and a "Minutes line"
toggle (trend_chart: WINDOW_N L20, chips extra=, bars second=).

NOT in any projection, chance or letter. Next: after a few weeks of shots,
walk-forward test whether a zone matchup (his rim share x their rim FG%
rank) predicts points vs the projection; in the letter only if it beats.

Tests: test_nba_research. Controls red: axes assumed fixed; a blocked shot
credited to the blocker; a defense counting its own shots; zone ranks
reversed.

---

