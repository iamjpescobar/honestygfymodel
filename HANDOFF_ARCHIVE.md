# Los Cappers — handoff archive

Entries rotated out of `HANDOFF.md` to keep the working document
readable. **Nothing here is current.** Every entry describes a defect
that has since been fixed, a threshold since re-measured, or a design
since replaced — several of them more than once.

Kept because the REASONING is occasionally worth re-reading, not because
the state is accurate. For what is true now, read `HANDOFF.md`.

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

## PICK UP HERE — Public betting splits ON the Home slate tiles: DraftKings' bets % and money % on each moneyline side, refreshed 5x a day with the daytime pick job, archived per game for grading. Step 2 of 2. 2026-12-12 (5)

- MEASURED (splits_probe run 2026-12-12): the splits are in the page HTML. Game block =
  'class="tb-se-title flex'; title <h5> "AWAY Team @ HOME Team" (NHL text; NBA / NFL with a
  logo <img> before each name — abbreviation in the file name) linking
  sportsbook.draftkings.com/event/<id>; start "Sat 12/12 · 5:10 PM ET"; market sections
  (div.py-2.5) labelled Moneyline / Spread | Puck Line / Total; two tb-slipline rows each:
  selection, odds (unicode minus), handle %, bets %. Event groups: NBA 42648, NHL 42133 (both
  tb_edate=today), NFL 88808 (n7days); 10 games per page, tb_page=N. Parsed 8 NBA / 10 NHL /
  10 NFL (page 1) games, all with 3 markets; all 56 DK team names matched exactly one ESPN
  team by nickname.
- app/engines/splits.py (pure): parse, pages, nickname, match (both sides, in order; nickname
  or abbreviation), moneyline_pair (sides BY NAME — DK lists the favourite first), load.
- splits_log.py: runs in slate-picks.yml BEFORE its commit (that job already commits + deploys
  10:35 / 11:35 / 1:05 / 5:05 / 7:05 ET -> no extra deploys, Home stays network-free, rule 5).
  Writes data/splits/<league>.json (latest) + data/splits/archive/<league>.json (each game's
  latest snapshot, with fetch + start time, 180 days). Drops a market whose sides do not sum to
  ~100%; a failed / empty read keeps the previous file; always exits 0 (never costs the picks).
- engines/slate_home + Home: two thin grey bars per tile (Bets, Money; away | home, same order
  as the win bar), only from a snapshot taken TODAY (ET), only for a matched game — missing
  shows nothing, never 0%. No pick colour. Caption says what it is and that it is context.
- tests/test_splits.py on REAL markup (tests/fixtures/dk_splits_sample.html: one NHL text-title
  game, one NBA logo-title game). Controls: sides by position -> red; empty read overwriting
  the file -> red.
- NEXT (needs weeks of archive): grade "fade / follow the public" and "money vs bets gap" on our
  graded game results (moneyline first). Only a tested edge may ever colour these bars.

---

## PICK UP HERE — Public betting splits, step 1 of 2: a MANUAL probe of DraftKings Network's free splits page (bets % / handle % per side) so the reader for the Home slate tiles is written against the real markup. Nothing on the site changes. 2026-12-12 (4)

- Izzy wants the public's bets % / money % on each side of the Home game tiles. Free source:
  dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/ — DraftKings' own Bets % and
  Handle % for moneyline / spread / total; a text fetch showed the numbers are in the page
  (URL params tb_eg league, tb_edate window, tb_emt market, tb_page). The dev sandbox cannot
  reach the host, so the markup is unseen — hence the probe (rule 1).
- splits_probe.py + .github/workflows/splits-probe.yml (workflow_dispatch only; commits
  nothing; raw HTML kept 7 days as artifact 'splits-probe', upload-artifact@v6 = Node 24).
  Prints: league ids from the page's own selector (fallbacks NFL 88808 / NBA 42648 /
  NHL 42133), tb_edate / tb_emt values, per league the raw HTML around the first game and the
  first NN% cell, classes on % cells, embedded JSON / API URLs, pagination.
- tests/test_splits_probe.py: the helpers on a hand-made page (control: selector reader keeps
  one link -> red). The probe itself needs the network.
- STEP 2 (after the run log): the reader, a daytime splits job (thin at 3 AM — needs its own
  schedule, noon to first game), two small bars per Home tile (bets / money, moneyline first),
  NO side colouring, and a nightly archive so "fade / follow the public" can be GRADED on our
  game results before it is ever shown as a signal (VSiN's long-run DK-splits study: the
  recreational majority does not win long-run, with exceptions — measure ours).

---


## PICK UP HERE — No more getting sent Home mid-research: a dropped connection is held for an hour, and the URL remembers sport + page (?sport=NBA&page=Props) so even a brand-new session lands back where you were. 2026-12-12 (3)

- THE BUG (Izzy, for weeks): researching on Props / Sim / Model, then changing the stat, sent
  him to Home. Cause: Safari drops the websocket while the iPad sleeps or the tab is in the
  background; Streamlit keeps a disconnected session only 120 s (server.disconnectedSessionTTL
  default), so the next tap started a NEW session — and a new session lands on Home with every
  widget reset. Not a page bug; it hit every page.
- FIX 1 app/.streamlit/config.toml [server] disconnectedSessionTTL = 3600: back within an hour,
  the same session reattaches (page, stat, typed prices intact). Streamlit 1.59 reads the
  script-level app/.streamlit/config.toml (that is how the dark theme reaches Render); one
  instance, no load balancer, so no stickiness needed. Memory: a held session is small.
- FIX 2 app.py: _remember_place(sport, page) writes ?sport=&page= BEFORE each page draws (a page
  may st.stop() part-way, so an end-of-file write would be skipped — the first version did
  that and the test caught it). A session's FIRST run reads them back (MLB -> lc_nav_radio,
  others -> lc_sub_<SPORT>); unknown sport -> Home; Home clears them. Only the first run reads,
  so going Home mid-session is never undone. Touches no other query parameter.
- tests/test_remember_place.py runs the REAL app.py in AppTest with the login stubbed
  (controls: restore block removed; per-page writes removed; TTL line removed -> all red).
  Also checked in a real browser: tap a page pill -> URL follows; reload (new session) ->
  same page, not Home.
- Not remembered past the hour: the stat / side / game boxes (they reset to defaults on a new
  session). If that bites, the same URL mechanism can carry them.

---


## PICK UP HERE — Tap a chip to see its games: on every NBA / NHL / NFL card the H2H / L5 / L10 / L20 / Season chips open into the games behind them (date or week, opponent, his number as a bar against the line, ✓ / ✗). NHL nightly now keeps each skater's WHOLE season log. 2026-12-12 (2)

- engines/nba_cards: window_games (the same games chips() counts, newest first), games_html
  (panel; "cleared" is strictly past the line, as in hit_rate), card_data["chip_games"]; html()
  draws a chip with games as a native <details>/<summary> (no page reload, no JS). An opened chip
  moves below the row at full width (CSS order:99 — the row stays intact; Safari-safe, no
  display:contents). A chip with no games stays a plain chip.
- engines/nhl_cards.chip_games: H2H / L5 / L10 from the log; Season only when the log holds the
  whole season (older 10-game logs: the season chip stays the rate, not tappable).
- nhl_precompute: skater "log" = the whole regular season (was the last 10) — so the NHL H2H
  chip now counts every game vs tonight's opponent, not just ones in his last 10. NHL Shots'
  "Last 10 games" table takes log[-10:]. Takes effect after the next nightly.
- engines/nfl_cards.chip_games: "Wk N Team", L3 / L5 / Season / H2H; markets not in the log
  open nothing.
- tests/test_chip_games.py (controls: panel oldest-first -> red; ">=" on the line -> red).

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

---


## PICK UP HERE — NBA late scratches now move their teammates: a player ruled Out after the nightly is dropped AND his teammates get the tested teammate-out bump, on every NBA page. 2026-10-30 (3)

Izzy (10-30): "feed the NBA the news DraftKings has". Before this, the live
injury overlay (engines/live_injuries, LIVE_TTL 600 s) took a late scratch
off the board, but his teammates kept their morning numbers while the book
moved their lines.

**Now:** live_injuries.overlay keeps each removed NBA row as
g["{side}_out_live_rows"] = [{pid, name, min, mu}]. nba_view.load() calls
nba_context.late_out_bump(rows, outs, model["context"]) per side: the SAME
bump() the nightly uses for players already out (ctx["out"], fitted and
tested), with the scratch's projected minutes / stats as the absence. A
scratch under ROT_MIN moves nobody; a stat with no fitted bump stays put;
combos are re-summed from their parts; each moved row gets late_news and a
why note "<name> ruled out since this morning: pts +x%". Pages through
nv.load(): Live, NBA, Next Man Up, First Basket, Milestones, Bet Finder,
Long Shots, NBA Sim, NBA Trends, NBA Props. Chances are recomputed from mu
at view time, so they follow.

NOT measured separately: the bump's size is the nightly's tested one; the
late-news path just applies it at the right time. Confirmed starters /
minutes from the book are NOT fed yet — measure value first.

Tests: test_nba_late_news. Controls red: bump not applied; a deep-bench
scratch counted.

---

---


## PICK UP HERE — The matchup letter follows THIS SEASON'S rank vs his position (HOF's way), with the games behind it: "A+ · +17% (30th vs PF · 5 g)"; positions from ESPN depth charts. 2026-10-30 (2)

Izzy (10-30, CHA @ WSH): "On HOF Naz has A+ but ours is a C+ — why can't we
get them like that?" Two causes, measured on the 01:48 build:
1. Naz Reid: ESPN's ROSTER lists him C, so he was graded vs C (WAS 9th-most
   allowed to C); HOF lists him PF (WAS 30th vs PF = softest). FIXED (same
   batch): nba_precompute.fetch_depth_slots reads all 30 ESPN team DEPTH
   CHARTS ({base}/teams/{id}/depthcharts) and nba_context.depth_slots maps
   pid -> PG/SG/SF/PF/C (a player at two slots keeps the higher; athletes
   by id or by $ref link); positions5(slots) puts the depth slot FIRST, then
   an ESPN five-position label, then the play-style rule. Log: "... N from
   ESPN depth charts (M listed)". FORMAT NOT VERIFIED from here (ESPN is
   blocked in the sandbox): if M is 0 on the next nightly, the depth-chart
   JSON differs — read the probe, fix depth_slots; until then everything
   falls back to the play-style positions (no broken letters).
2. THE REAL BUG: the letter was reliability_grade's (shrunk for thin
   samples). Anthony Davis read "C · +0% (30th vs PF)" — CHA allowed PFs
   34.2 pts/g this season, +16.7% vs league, rank softest — because PF
   split-half reliability is 0.00 and last season's weight 0.0, so the
   letter AND the size collapsed to C / 0% while the printed rank said
   softest. A letter contradicting its own rank.

**Now (defense_matchup.card):** basis = this season ("cur") once a game is
played, else last season, else the blend; letter = grade_pm(rank, of) on
that basis (fifteen steps); size "effect_pct" = vs_league_pct on that basis;
"games" = games it rests on. The shrunk letter / reliability stay on the
card as "blend_grade" / "grade_reliability" / "blend" / "blend_rank".
Every league's position cards (NBA five positions, NHL C/W/D, NFL) follow.
Labels: "A+ · +17% (30th vs PF · 5 g)" (nba_context grade_rank, Bet
Finder); "±0%" instead of "-0%". The by-letter check in the nightly
(MATCHUP GRADE) keeps measuring whether these letters separate.

Tests: test_defense_matchup / test_grade_reliability / test_overall_rank
rewritten to the rule; test_nba_depth_positions. Controls red: letter taken
from the shrunk grade; games count dropped from the label; depth slots
ignored; a twice-listed player keeping the lower slot.

---


## PICK UP HERE — Matchup letters are what the defense allows to the player's POSITION in every league (Izzy's call), shown HOF-style: "Def vs pos  D · -4% (9th vs PG)" + "Overall D  1st" (1st = toughest); NBA on FIVE positions. 2026-10-30

Izzy (after MEM @ POR, 10-29: every Memphis player read C- on points and
he skipped Boozer, who went 15/9/8): "I need that to be vs the defense ...
players to have their own grade ... make sure it's what the defense allows
to the position."

**Now:**
- NBA (nba_context.apply_tonight): LETTER = defense_matchup card for his
  G / F / C group (this season + last, reliability-adjusted, A+..F-); the
  opponent-factor rank (10-29) is context in ctx["grade"][st]["factor_grade"]
  and fills a stat with no card. r["grade_size"][st] = the card's
  effect_pct.
- NHL (nhl_model.letter_cards): LETTER = the C / W / D card's; tonight's
  matchup letter / ratio ride on the card as "matchup_grade" /
  "matchup_ratio"; a stat with no card takes the matchup letter
  (letter_basis "matchup").
- NFL unchanged (QB / RB / WR / TE cards).
- defense_matchup.card adds "effect_pct" = reliability_at_n x vs_league_pct
  (a few games read small); badge() = "B+ · +4%"; matchup_grade.with_size
  (Under flips letter AND sign), base() reads "B+ · +4%".
- Column "Matchup" -> "Def vs pos" (Bet Finder, NBA Props, NBA Trends);
  caption says it is a matchup read, not a pick.

**Measured and on record (so the next session does not re-litigate it):**
walk-forward on last season, points vs the projection by letter — raw
"allowed to his position" A +0.4 B +1.6 C -1.4 D -0.9 F -3.3%; the team
opponent factor A +4.7 B +1.8 C -1.3 D -4.3 F -5.1%. NHL: the team matchup
(SOG A +6.0 .. F -9.4) vs raw C/W/D (A +5.0 .. F -9.3, goals out of order).
Izzy chose position letters knowing this; the MATCHUP GRADE line in the
nightly (Site vs DraftKings, per letter: site / book / hit) is the live
check. If A / F stop separating there, show him the numbers.
Note: within a team, the same position still shares a letter on a stat
(it grades the DEFENSE vs that position). A per-player matchup (style /
role) was offered and declined for now.

HOF (screenshot 10-30, Trae Young Reb+Ast vs CHA): shows the defense's rank
vs his position AND overall, 1st = toughest (vs PG reb 7th / ast 9th; overall
reb 1st) and graded it "D"; reading those ranks on fifteen steps gave D- / D
before Izzy said D. So every row now carries matchup_grade.tough_rank of its
position card ("grade_rank") and of the "ALL" card ("overall_rank",
nba_context.dvp_overall; NHL rows "dvp_all"): "Def vs pos" reads
"D · -4% (9th)", and an "Overall D" column sits beside it (Bet Finder, NBA
Props, NBA Trends).

FIVE NBA POSITIONS (same batch; Izzy: "a team might be tough against a PG on
one thing but weak against a SG"). ESPN gives G / F / C (last season 274 G,
218 F, 87 C, 3 others), so nba_context.positions5 assigns from how he plays:
guards at/above the guards' median assists per 36 (regulars, 300+ min) are
PG, below SG; forwards at/above the forwards' median rebounds per 36 are PF,
below SF; C stays; an ESPN five-position label is kept. Last season: PG at
4.41 ast/36, PF at 7.04 reb/36; 131 PG / 145 SG / 118 SF / 101 PF / 87 C
(Trae, Curry, Booker PG; Klay SG; LeBron SF; Giannis, Tatum, Draymond PF).
dvp_table(five=True) default; the table carries pos_of / pos_cuts; row_pos
grades tonight's row at the SAME position. Split-half reliability of points
allowed: PG 0.54, SG 0.40, SF 0.00, PF 0.00, C 0.40 (3-pos: G 0.57, F 0.003)
— the guard split is real; forwards stay noise and read near C. Rank text
says the position: "9th vs PG". dvp_table(five=False) keeps G / F / C.

Tests: test_nba_letters, test_nhl_letters, test_matchup_grade (rewritten).
Controls red: factor letter first; NHL card letter overwritten; Under not
flipping the size's sign; tough_rank counted from the softest; overall read
from the position group (test_overall_rank); guard split on rebounds; tonight's
row graded at its ESPN group (test_nba_positions5).

---

## PICK UP HERE — Live tested for every NBA stat (play-by-play rebounds / assists / threes), anchored calls that beat DraftKings get past THIN, NHL goal ratings' search un-pinned with a nightly form check. 2026-10-29 (2)

Izzy: "simulators as close as possible to the outcome ... some projections
seemed a bit low ... Bet Finder and Live — running fully or capped?"

**Measured:** NBA offered projection vs box since 10-27 (2 nights): pts
x1.025, reb x1.030, ast x1.035, 3PM x1.086 (DK lines sat on the actuals).
A POOLED level factor (all stats, walk-forward) did NOT help on 10-28
(z -0.20; 10-28 came in x1.02) — not proven, not forced; offered_level keeps
testing nightly. NHL runs slightly high (SOG x0.956). The simulators' player
means ARE the projections, so they follow these numbers.
Sim inputs (published 10-29): team ratings start from last season x
carryover and move with this season's games by shrink k — NBA carry 0.956
k 3.2, NFL 0.404 / 3.7, NHL shots 0.879 / 7.1, NHL goals 1.0 / 400 (ON the
old search edge).

**Changes:**
- game_model.K_MAX 400 -> 5000 (a fit pinned to its edge); form_check:
  fitted k vs k = 20 walk-forward on this season, shipped as model
  "form_check", printed `NHL goal ratings vs this-season form ...`.
- nba_pbp: "qstats" {pid: {reb|ast|tpm: [q1..q4, ot]}} — rebound plays
  (participant 0), assists (made FG, participant 1, text says assist), made
  threes (scoreValue 3); "qstats_ok" = stats whose per-player sums equal the
  box score for EVERY player (a misread format is left out, never guessed).
  nba_quarters.live_check now per stat (pts, reb, ast, tpm, combos from
  parts); Live lists the tested stats. LAST SEASON'S prior_pbp.json has no
  qstats until the "NBA prior play-by-play" workflow is re-run; this
  season's games get them nightly. Log: `NBA play-by-play stat counts that
  match the box score: reb in N ...`.
- Bet Finder: a no_edge / behind market's THIN cap is lifted for a call
  that is ANCHORED and whose market's anchored chances beat DK's own on the
  walk-forward (market_anchor.beats_book). None qualify yet.
- NHL Live has never been tested: the one-time "NHL live test" workflow
  (data/nhl/live_check.json) has not been run — run it.

Tests: test_nba_live_stats, test_form_check, test_market_anchor (+beats_book),
test_book_grade (cap wiring). Controls red: qstats_ok not checking the box;
assists to the shooter; live_check ignoring qstats_ok; K_MAX at 400;
form_check with one k; beats_book ignoring "used".

---

## PICK UP HERE — Matchup letters rebuilt on what predicts (NBA: beat-their-projection vs the defense; NHL: the matchup in the number), and chances anchored to DraftKings where it has proven to beat them. 2026-10-29

Izzy: "how do we improve the grading ... and matchup grades as well".

**Measured first (10-29, graded record after 10-28's nightly):**
- NBA main lines: our over chance averaged 0.397, overs hit 0.503, DK 0.495;
  calibration slope of our chance 0.31; where our projection disagreed with
  DK's line the box score followed at 0.08 per unit (3PM 0.91, ast 0.40,
  pts 0.10, reb 0.02, combos ~0). Widening the NB size did not fix it
  (Brier 0.2569 -> 0.2554 best). NHL slope 0.92, close to DK.
- Projection level after the team-minutes fix: 10-28 ours 12.41 vs actual
  12.64 (x1.02) — near level; OFFERED LEVEL not used (thin).

**1. NBA letters (nba_context.apply_tonight, matchup_grade.nba_grades).**
Walk-forward on last season (20,333 player-games, residual = actual /
projection - 1, by letter): ranking the projection's own opponent factor
(how players did vs their projections against this defense) across the 30
teams -> pts A +4.7 B +1.8 C -1.3 D -4.3 F -5.1%; reb A +4.8 .. F -8.9; ast
A +7.4 .. F -7.7; 3PM A +7.3 .. F -9.1. The 10-28 raw "allowed to his
position a game" letter: pts A +0.4 B +1.6 C -1.4 D -0.9 F -3.3 (weaker, out
of order). Position split on top of the factor: R2 0.44% -> 0.47% (nothing).
So the letter is the opponent factor again (as 10-26) but ranked over the
30 NBA teams (letter_teams: the DvP table's, else ESPN ids 1-30 — 10-26's
had 33 with exhibition clubs) and A+ .. F-. The G/F/C card stays on the row
("dvp", context); a stat the factor is not in takes the card's letter.
NOTE: the 10-28 switch to raw DvP was a step backwards — this undoes it.

**2. NHL letters (nhl_model.letter_cuts / matchup_letter / letter_cards).**
Walk-forward last season (36,887 skater-games from mid-Nov, vs his baseline
rate): the team matchup ratio already in the chance (shot ratio for SOG,
goal ratio for G / A / PTS) sorted best — SOG A +6.0 .. F -9.4, G A +7.5 ..
F -7.3, A A +8.7 .. F -8.5, PTS A +8.3 .. F -8.1; raw allowed to C/W/D (the
old letter) SOG A +5.0 .. F -9.3, G out of order (B -5.1); beat-baseline vs
the defense (team or C/W/D) no better. Letter = tonight's ratio against the
season's ratios in fifteen equal steps (model["letter_cuts"]); the C/W/D card
keeps its rank and "position_grade"; badge reads "B+ · x1.04".

**3. DraftKings anchor (engines/market_anchor; fit in book_props_grade ->
scorecard "anchor"; Bet Finder via bet_finder.anchor_chance).**
p = logistic(logit(book) + b (logit(ours) - logit(book))), b on 0..1 per
league / market ("stat" main, "stat*" alternates), walk-forward by date vs
the SERVED chance, used on "beats" with 150+ test lines; NBA learns from
10-27 on (SINCE). Applied only with BOTH of DK's prices in (de-vigged). The
record still stores the model's own chance (never learned from its output);
THIN caps (market_status) unchanged. 10-29 run: nothing used yet for NBA
since 10-27 (one night tested); all-history fit had pr / ra used, most
markets thin (z 1-1.9) — expect them to switch on over the coming week.
Nightly prints `[verify] DRAFTKINGS ANCHOR <lg>: ... -> USED / not used`.

Tests: test_nba_letters, test_nhl_letters, test_market_anchor (+ updated
test_matchup_grade). Controls (all red): card letter first again; exhibition
clubs kept; NHL cuts read upside down; position letter left in place; SOG on
the goal ratio; anchor b peeking at the scored night; gate without MIN_TEST;
anchoring with one price.

---

## PICK UP HERE — A-F letters adjusted for how much of a defense's standing is real (no A or F from a ranking that does not repeat), and split into A+ .. F- so a C still shows its lean. 2026-10-28 (2)

Izzy compared with HOF after the defense-vs-position letters went live
(14:04 nightly). PHI @ IND points: Siakam / Toppin (F) read "F" here,
"B-" on HOF. Cause: last season's fitted weight for forwards is 0.0026
(centres 0.007 — rosters change), so the blend WAS this season's 4 games
(PHI 25.8 pts/g to forwards, 29th; last season 18th), and a rank cut in
fifths spreads A-F however noisy the gaps are (points allowed to forwards:
split-half reliability 0.003 — none).

Now defense_matchup.reliability_grade (used by card(), so NBA, NHL, NFL):
  p1 = R / (n - (n-1) R)            R split-half, n games a team last season
  r  = m p1 / (1 + (m-1) p1)        m = n_cur + weight x n_prior
  z  = sqrt(r) (value - mean) / sd  across defenses on that basis
  cut at +-0.253 / +-0.842 (normal fifths) = the old rank cut when r = 1.
_summarise ships "spread" (mean, sd per basis) and "games_full"; the card
ships "grade_reliability" and "n_eff"; rank stays on the card. MLB starter
cards (no reliability) keep the rank letter.
Last season's NBA table: forwards' points / centres' points all C; guards'
assists (R 0.81) still spread A-F. Early in a season most C / F letters
read C and spread as this season's games build — by design.
Expect FEWER A/F than HOF; the by_grade check (Site vs DraftKings) is the
test of whether letters carry information.
tests/test_grade_reliability.py (controls: no sqrt(r); n_eff without last
season; card keeping the rank letter — all red).

PLUS / MINUS (same batch). Izzy: "don't ignore C grades — I don't use
anything else than our site ... make sure ours is super sharp". Every letter
is now one of fifteen (A+ A A- B+ ... F-): matchup_grade.label_from_q /
grade_pm (rank cards: MLB starter / lineup, rank fallback) and the
reliability z through the normal (q = 1 - Phi(z)). A C+ leans soft without
the evidence for a B; C- leans tough. matchup_grade.base() gives the A-F
letter for colours (model_view.matchup_css), the per-letter check
(by_grade) and the Under flip; flip() mirrors the sign too (A+ <-> F-,
C+ <-> C-). Graded rows saved before 10-28 carry plain letters — base()
reads both. Controls (red): flip keeping the sign; by_grade without base();
five steps instead of fifteen.

---

## PICK UP HERE — Matchup letters checked league by league: NBA letters now defense vs position (were a rank of near-ties over 33 teams); MLB batter letters by the hitter's hand where that tested better. 2026-10-28

Izzy: "are players getting their grades from what the team allows in
general or by the position ... I see players with the same exact grades".

**What each league's letter is (and the same position + same opponent =
the same letter everywhere: it grades the DEFENSE vs that kind of player):**
- NHL: by position already — centres / wingers / defencemen
  (nhl_model.dvp_group). LW and RW are one group (W). Correct; no change.
- NFL: by position already (QB / RB / WR / TE). No change.
- NBA: WAS WRONG. The letter ranked the projection's opponent factor —
  team-wide on pts / reb / ast (by position predicted WORSE: z -0.92 pts,
  -1.63 reb, -0.64 ast, -0.13 3s on last season's final 45 days), and
  within a percent or two of 1.0 for nearly every team, so a letter was a
  rank of near-ties (Dean Wade @ IND: x0.999 -> "B"; HOF showed "A") — and
  it ranked 33 "teams" (ESPN ids 111386 / 132374 / 132375, exhibition
  clubs). Now nba_context.dvp_table: what each defense ALLOWED to G / F / C
  a game, this season + last (defense_matchup, same engine as NHL / NFL),
  preseason left out, a defense needs 20+ games (drops exhibition clubs).
  The projection's factor is unchanged (tested); the nightly prints both
  `NBA opponent factor in the projection: ...` and `NBA matchup letters:
  defense vs position over 30 teams; ... reliability`.
  Last season: IND allowed forwards 41.16 pts/g vs 41.14 league (11th, B);
  split-half reliability of pts allowed: G 0.57, C 0.40, F 0.003 — a
  forward's points letter does not repeat (in any app). ESPN gives only
  G / F / C. tests/test_nba_dvp.py (controls: no 20-game filter;
  preseason kept; one group for all — all red).
- MLB: WAS WRONG for the ask — every hitter facing a starter got that
  starter's overall letter. Now defense_matchup.fit_platoon tests, per stat,
  the starter's rate against the hitter's side (same / opposite arm; switch
  hitters = opposite) vs his overall rate: season in thirds, select on the
  middle, test on the last, squared error per PA, adopted at z >= 2.
  On the 2026 season (tested 08-12..10-27): tb own split z 2.38, bb own
  z 2.90, hr league gap z 2.46, singles league gap z 2.71 -> adopted;
  hits (z 1.42), strikeouts (z 1.65), doubles (fails) -> overall.
  The letter ranks the starter among EVERY starter against hitters of that
  hand (a RHP vs lefties is compared with LHPs vs lefties — ranking by
  "same side" across both arms would mix lefty and righty hitters).
  On 2026 data ~2/3 of starters now give lefties and righties different
  letters on tb / hr / bb / singles. The card says "left-handed batters" /
  "right-handed batters" / "switch hitters" and basis "platoon".
  Batter hands ship in prop_model.json "batter_hand" (S = 10%+ from each
  side). Pitcher-prop letters (tonight's lineup) unchanged.
  The props' CHANCES do not use the hand split (only the letter); whether
  they should is a separate test (rule 1).
tests/test_mlb_platoon.py (controls: rank by side not hand; switch hitter
as same-side; gate ignoring the test — all red), test_matchup_grade.py.

---

## PICK UP HERE — Four follow-ups: the projection level learns from the graded DraftKings lines (gated); NHL saves checked; the MLB runs check made same-sample; NHL fitting 2.2x faster with identical output. 2026-10-27 (2)

Izzy, after the team-minutes fix: "Let's finish all of them".

**1. Offered projection level (engines/offered_level).** Graded rows carry
our offered projection and what the player did (since 10-26). Per base stat:
factor = 1 + (sum actual / sum ours - 1) x n/(n+150), clipped 0.85-1.20;
tested walk-forward by night (each night scaled by the factor from the
nights BEFORE it, squared error vs unscaled, paired verdict); USED only on
"beats" with 150+ test lines. NBA (pts reb ast tpm; combos re-summed) learns
only from 2026-10-27 on (`LEVEL_SINCE`): the team-minutes fix already moved
every NBA projection ~6%, and learning from the earlier nights would
correct it twice. NHL (sog, a; points follow) re-prices each skater's
stored chances and expected shots / points from the scaled means
(`nhl_refresh`, same distributions as nhl_model.probs). Nightly prints
`[verify] OFFERED LEVEL NBA/NHL ... -> USED / not used`. On the record as
of 10-27 nothing is used (one night graded; NBA none since the fix). Until it
switches on, NBA rebounds / assists still lean a little low vs DraftKings.
tests/test_offered_level.py.

**2. NHL saves:** graded record site Brier 0.2247 vs book 0.2441 (n=26). No
change.

**3. MLB "simulator 6% high" (4.43 vs 4.17) was the check, not the
simulator:** it set the first 40 games' simulation beside EVERY game's runs
(two samples) with no error bar; 40 games carry about +-0.35 runs.
`runs_check` now compares the same games and prints se, z, verdict ("in
line" under 2 se). On the test season: 4.5 vs 5.05 +- 0.31 -> in line. The
simulator is unchanged. Season over; read the line in spring before
touching run levels. tests/test_mlb_sim.py.

**4. NHL nightly speed:** ~8 of the NHL step's ~9 minutes were the fits
(ice time, PP weight, shot factors) calling nhl_model.probs millions of
times. model_math.nb_pmf now keeps the lgamma table per (size, length), and
probs(only=...) builds only the family a fit reads. Build on last season's
file: 228 s -> 103 s, output byte-identical (compared JSON).
tests/test_nhl_fit_speed.py checks equality float for float.

Negative controls (all red by exit code): factor reading the same night;
gate ignoring MIN_TEST; combos not re-summed; runs check reading every
game's actual; nb table keyed on size alone; only= building points from
goals alone.

---

## PICK UP HERE — Found why the offered NBA projections ran low: the team-minutes scale counted the whole roster tonight but only who played when it was tested. Fixed to the tested definition. 2026-10-27

**Suite 174, FAILING: none.** tests/test_nba_context.py +2 checks
(control red: rotation_total summing the whole roster).

READ 10-27 nightly (13:43 UTC):
  OFFERED PROJECTION vs BOX (10-26 games, first night with the projection
  captured), actual / ours: NBA pts x1.063 (DK line 14.54 vs ours 13.3),
  reb x1.172, ast x1.108, pr x1.116, pa x1.099, pra x1.093, ra x1.086
  (n 71-110); NHL a x1.234, pts x1.132 (n 65), sog x0.966, sv x1.023.
  MATCHUP GRADE nba (n ~140 a letter): over hit A 0.43, B 0.49, C 0.49,
  D 0.49, F 0.53 vs site ~0.38 each — no letter effect yet; nhl too small.
  Timing: 35.0 -> 30.5 min. NPB ~0 (fail-fast works). Summary cache:
  restored 19 MB, saved. NHL still 8.9 min: the season fetch is ~1 min
  now; the rest is FITTING (5 min in the game model + props validation
  after the environment line, 3 min in periods) — CPU, not network.
CAUSE (measured on the published 10-27 games.json): every NBA row's
ctx.vol was 0.83-0.97 (mean 0.887). nba_context.vol_factor scales by
(220 / team total)^0.5, the total TESTED as the projected minutes of the
players who PLAYED (2025-26: median 10 players, 235 min) but SERVED as
every roster player projected 10+ (10-27: 11-15 players, 234-321 min).
Doncic 27.3 projected vs 34.3 season. FIX: ctx.rot_n = rotation_size()
(median count projected 10+ who played, measured on the fit; 10), and
apply_tonight's total = rotation_total(rows, rot_n) = the rot_n biggest
projected minutes. On 10-27 that moves the scale from ~0.89 to ~0.94
(about +6% on every NBA projection, the size of the pts gap). Printed:
"[verify] NBA team minutes counted over the top N projected players".
NEXT: the OFFERED PROJECTION line over the next nights — NBA pts should
sit near x1.00; reb ran x1.17, more than this explains (look at the reb
rate / opponent factor next if it stays high). NHL assists / points
x1.13-1.23 on one night: watch before touching.

FILES: app/engines/nba_context.py, nba_precompute.py,
tests/test_nba_context.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Speed and space audit: finished games fetched once, NPB fails fast, prop day files kept 14 days, First Basket / UFC stop waiting on the network one call at a time. 2026-10-26 (4)

**Suite 174, FAILING: none.** New tests/test_summary_cache.py (controls
red: a final served 2 h after it started; a game in progress kept; a
20-day file still waiting to be graded dropped). tests/test_ufc.py +1
(control red: one worker). tests/test_nba_first_confirmed.py +2 (control
red: lineup window always open).

MEASURED 10-26:
  Repo: 40 MB tracked, .git pack 10 MB. Biggest: hr_research ndjson
  (13 MB, ~6 MB a month while MLB plays), prior-season files (1-2 MB each,
  fixed), data/props day files 3.5 MB and ~1.5 MB more a day (each run
  rewrites today's). Two stale uploads tracked at the root:
  loscappers-full-batch.zip, loscappers-prop-colours.zip (*.zip is in
  .gitignore; they came in through "Add files via upload").
  Published archive: 45 MB gz / 104 MB (95 MB = 2,603 Statcast parquet
  files; payload JSONs 1-2 MB each). Left alone (MLB pages read it).
  Nightly 10 AM: 35 min. NHL 9.1 (every final of the season re-fetched
  every run), NPB 5.1 (npb.jp ConnectTimeout x ~14 at 25 s), tests 7.7,
  MLB statcast 4.3, NBA 3.1.
  Every page rendered on the real archive (AppTest, 41 views), no
  exception. Slow only where the page calls the network as you wait:
  First Basket 33.8 s (one ESPN summary per slate game, every game), UFC
  7.7 s (~26 calls one after another); NHL / NFL Tonight ~5 s (live
  injury feed; this sandbox has no network, so those are upper bounds).

CHANGES:
  espn_feed.fetch_summary: with ESPN_SUMMARY_CACHE set (nightly only), a
  FINAL fetched 36+ h after its start is kept gzipped and reused; anything
  else fetched live; only for the real fetcher (a test's fake never
  writes it). nightly-data.yml: env PYTHONUNBUFFERED=1 +
  ESPN_SUMMARY_CACHE, an actions/cache@v4 step (continue-on-error) for
  .cache/espn-summaries; .gitignore .cache/.
  npb_precompute._npb_get: connect timeout 8 s; the first connection
  failure marks npb.jp down for the run.
  book_props_snapshot.prune: day files dropped at 14 days when nothing
  in them waits to be graded, at 30 days regardless (graded rows stay in
  data/props/graded); prints "[verify] BOOK PROPS: N day files ... removed".
  First Basket: ESPN asked only for games within 2.5 h of tip
  (nba_first.lineup_window), all at once (8 threads, 6 s timeout, one try).
  ufc.build: fight odds fetched side by side (8 threads).
NEXT: read the first nightly after this: the NHL / NBA / NFL steps should
drop to minutes once the cache is warm (the first run after it still
fetches everything); NPB ~10 s. With PYTHONUNBUFFERED, the NHL step's
own slow parts become visible if it is still long.

FILES: app/engines/espn_feed.py, npb_precompute.py, book_props_snapshot.py,
.github/workflows/nightly-data.yml, .gitignore, app/engines/nba_first.py,
app/views/NBA_First_Basket.py, app/engines/ufc.py,
tests/test_summary_cache.py (NEW), tests/test_ufc.py,
tests/test_nba_first_confirmed.py, HANDOFF.md, HANDOFF_ARCHIVE.md;
removed: loscappers-full-batch.zip, loscappers-prop-colours.zip

---

## PICK UP HERE — Each simulator has its own settings (engines/sim_settings); runs are made in pieces and kept once, so the NHL simulator stops eating the server's memory. 2026-10-26 (3)

**Suite 173, FAILING: none.** New tests/test_sim_settings.py (controls
red: merge keeping the first piece; run ignoring the chunk; every piece
on the same seed); tests/test_sim_counts.py reads the per-sport settings.

Izzy: "NHL simulator be crashing on me ... maybe all of them need their
own settings, I think all of them are sharing settings and logic". They
were: every *_Sim page copied one block (st.cache_data, 4 runs kept, the
whole game in one numpy pass).

MEASURED 10-26 (the sims' own test games, one run): NHL 50,000 +147 MB
while running, 31 MB kept; MLB 50,000 +81 MB / 25 MB; NBA +14 / 4; NFL
+26 / 5. st.cache_data pickles: every click unpickled a fresh 31 MB copy,
and 4 runs were kept per page; the NHL parlay ran 50,000-game chunks
on top. That is the crash.

CHANGE: engines/sim_settings.SIMS, one entry per sport — games (as
before: NHL / NBA / NFL 50,000, MLB 25,000), chunk (NHL 10,000, NBA /
NFL 25,000, MLB 5,000), keep 2, sgp + sgp_chunk (NHL 200,000 / 10,000,
NBA 500,000 / 100,000, NFL 200,000 / 50,000, MLB 50,000 / 5,000).
sim_settings.run plays the run in pieces (seed + 7919 k each) and joins
them (merge: arrays along axis 0, dicts key by key). Each page: SIM =
_ss.settings("<sport>"), N_SIMS = SIM["games"], _run under
st.cache_resource(ttl=900, max_entries=SIM["keep"]) (one shared copy,
the pages never write into a sim), joint_precise(n=SIM["sgp"],
chunk=SIM["sgp_chunk"]). NHL 50,000: peak 141 MB -> 62 MB (tracemalloc);
means and a skater's point chance match one big run within noise; every
sim's joined output has the same keys, shapes and dtypes as one run.
NEXT if it still drops: lower NHL keep to 1 or its chunk to 5,000 —
both are one number in SIMS.

FILES: app/engines/sim_settings.py (NEW), app/views/NHL_Sim.py,
app/views/NBA_Sim.py, app/views/NFL_Sim.py, app/views/MLB_Sim.py,
tests/test_sim_settings.py (NEW), tests/test_sim_counts.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Markets clearly BEHIND DraftKings are capped at THIN now (not after 300 lines); every captured line keeps the projection we offered, so the next grade measures our projections against the box score. 2026-10-26 (2)

**Suite 172, FAILING: none.** tests/test_book_grade.py +5 checks
(controls red: "behind" on any fails without the z; ladder rungs counted
twice in the projection check); test_matchup_grade.py follows the new
graded-row shape.

READ 10-26 10 AM nightly:
  First 3 minutes on real projections: any point beats the league rate
  (z 6.18) and his own record (z 2.74); a made FG beats both too (z 5.33
  / 2.72). Not capped.
  First Basket confirmed five: beats (z 2.84).
  NBA projection bias (walk-forward test rows): last season x1.00 on
  every stat (control clean); THIS season actual / projected x0.87 pts,
  x0.93 reb, x0.86 ast (all rows), x0.88 pts (20+ min) — the walk-forward
  OVER-projects returning players this season (~43 games in).
  Site vs DraftKings, two NBA nights (10-24, 10-25): site mean over
  chance 0.38 both nights vs DK 0.49 / 0.50, overs hit 0.58 / 0.51.
  Implied from the captured chances at DK's main points line: our mean
  ~0.9-1.1 points under DK's line (13.95 vs 14.83; 13.5 vs 14.63), plus
  the negative-binomial skew (an even mean prices the over ~0.45). NBA
  pts / pr / pa / pra / tpm fail at z -2.2 to -3.1 on 130-180 lines.
  NHL: pts fails (z -2.96, n 304), g* fails (z -2.33), a / sog thin-ish;
  site 0.40 vs DK 0.42 vs hit 0.43-0.44.
  THE TWO NBA READS DISAGREE (walk-forward says too HIGH, tonight's
  offered chances sit LOW vs DK and the box): the offered pipeline
  (project_now, minutes, team-minutes 220 / beta 0.5, injuries) is not
  the walk-forward pipeline. Not guessed at: measured next.

CHANGES. book_grade.market_status: "behind" when n >= 100 and z <= -2
(BEHIND_MIN / BEHIND_Z) — the Bet Finder caps it at THIN and labels it
"BEHIND DraftKings so far"; Site vs DraftKings shows BEHIND DRAFTKINGS.
Only ever a cap ("beats" still needs 300). capture saves our offered
projection (the pmf mean) as element 7; grade_event appends [letter,
our projection, what he did]; projection_bias -> nightly "[verify]
OFFERED PROJECTION vs BOX <lg>: <stat> ours vs actual (x ratio, DK line,
n)" and scorecard "bias". NEXT: two nights of that line; if NBA ours /
actual sits clearly under 1 while DK's line ~ actual, fix the offered
pipeline at the source (minutes first), test, adopt only if it beats.

FILES: app/engines/book_grade.py, book_props_grade.py,
app/views/Bet_Finder.py, app/views/Site_vs_Book.py,
tests/test_book_grade.py, tests/test_matchup_grade.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Matchup grade A-F on every prop (Bet Finder, NBA Props / Trends, every "Defense vs pos" board), and a check of whether the letter knows more than the chance. 2026-10-26

**Suite 172, FAILING: none.** New tests/test_matchup_grade.py (controls
red: the letter upside down; grade_event dropping the letter; the NBA
opponent ranked against itself only). Ships in the same zip as the
first-3-minutes batch (not pushed before this one was built).

Izzy: "DeBrincat anytime goal prop would be graded a B ... I want that to
be a factor on the whole site and anything prop related".

THE LETTER (engines/matchup_grade): tonight's opponent RANKED on what it
gives up on this stat to his kind of player, cut in fifths (32 teams:
7 A / 6 B / 6 C / 6 D / 7 F; 30: 6 each). Nothing new measured — each
sport's own matchup number: NHL / NFL defense vs position cards, MLB
starter (batters) and lineup (pitchers) cards — all now carry "grade" —
and the NBA opponent factor the props model already uses, ranked over
every team for his position group (nba_context.apply_tonight sets
row["grade"] and ctx.grade; combos rank the league-mean-weighted factor).
The letter is about the OVER; the Bet Finder and NBA Props flip it for
an Under (an F defense is an A spot for the under).

IN THE CHANCE? NOT ADDED AGAIN. NBA / NFL / MLB matchups are already in
the projection; the NHL position split is context (validate_dvp did not
beat). Stacking the letter on top would count the matchup twice. Instead
every captured line now carries its letter (book_grade.capture 6th
element; graded rows get it as element 10; old 5-element captures still
grade), and the nightly prints "[verify] MATCHUP GRADE <lg>: A n= site
book hit ..." with scorecard.json "grades"; Site vs DraftKings shows
"Matchup grade check" (per letter: our chance, DK's, went over, over vs
us). NEXT: once each letter has ~300 lines, if A rows go over clearly
more than the site said and F rows less, fit a letter adjustment and
test it walk-forward (adopt only if it beats); if flat, the matchup is
priced in and the letter stays a read.

WHERE IT SHOWS: dm.badge -> "A · 3rd-most" (every Defense vs pos column:
NHL / NFL / MLB boards, NHL Goal Edge, NFL TD Edge), colours by letter
(model_view.GRADE_STYLE); dm.notice -> "Matchup grade A — ..."; Bet
Finder: a Matchup column in the editor and the judged table, with a
caption saying per sport whether the matchup is in the chance; NBA Props
(editor + chances), NBA Trends (per stat).

FILES: app/engines/matchup_grade.py (NEW), app/engines/defense_matchup.py,
app/engines/model_view.py, app/engines/nba_context.py,
app/engines/nba_view.py, app/engines/book_grade.py, book_props_grade.py,
app/views/Bet_Finder.py, app/views/NBA_Props.py, app/views/NBA_Trends.py,
app/views/Site_vs_Book.py, app/views/NHL_Goal_Edge.py,
app/views/NFL_TD_Edge.py, tests/test_matchup_grade.py (NEW), HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NBA "scores in the first 3 minutes": fitted, tested, priced on the First Basket page; confirmed-five First Basket now BEATS. 2026-10-25 (5)

**Suite 171, FAILING: none.** New tests/test_nba_early.py (controls red:
_walk adding the game before pricing; an unprojected starter at 0.1
points; "beats" on the league rate alone). test_nba_first_confirmed.py:
the page render now includes the first-3-minutes card (control red: the
card's data withheld).

READ 10-25 3 PM nightly (included first_basket_fix): CONFIRMED five
log loss 2.2915 vs projected 2.3411 -> BEATS (z 2.92), real starters
with no projection 1.7%. Confirmed First Basket calls are no longer
capped. The projection-bias line (pushed 5 PM) is not in that run.
"NBA prior play-by-play" re-run: 1,235 / 1,235 games with first-3-minute
scoring and each team's first FG; a starter scored in the first 3
minutes 46.6% of the time.

FIRST 3 MINUTES — engines/nba_early. MEASURED offline on that file
(proxy projections, test from 2026-01-20, 5,920 starter-games): any
point: Brier 0.2419 vs league rate 0.2487 (z 7.7) vs his own shrunk
record 0.2435 (z 2.7) -> beats both, calibrated 30-65%. A made FG: beats
the league rate, thin vs his own record. Team / opponent early pace:
fitted weight 0 -> not in the number. The number: share of his five's
projected points -> 1 - exp(-C (5 share)^G), blended LAM with his own
record shrunk K starts to the league rate. Nightly: ne.fit on the same
rows / windows as First Basket, "[verify] NBA first 3 minutes (pts|fg)",
payload "first3", per game first_basket.early = game_block (starts, pts
hits, fg hits per pool player). Page: card under the players, market
"Any point" / "A made field goal", the five in use (ESPN / yours /
projected), delivered through the curve, judged by bf.judge; THIN cap
unless its verdict beats both baselines. DraftKings' feed has no such
market — price typed.

FILES: app/engines/nba_early.py (NEW), nba_precompute.py,
app/views/NBA_First_Basket.py, tests/test_nba_early.py (NEW),
tests/test_nba_first_confirmed.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — First Site-vs-DraftKings read: the NBA model's over chances run ~11 points under the book's; a nightly bias line now measures whether the model under-projects this season. 2026-10-25 (4)

**Suite 170, FAILING: none.** tests/test_nba_context.py +2 checks
(control red: the ratio inverted); tests/test_nba_pbp.py +6 (control red:
9:00 exactly left out).

READ (scorecard 10-25 4 PM; graded nights: NBA 10-24 only, 7 games, 637
main lines). Brier site vs book: every NBA market worse (0.27-0.30 vs
0.24-0.25; pa / pr / pra fail at z -2.5 to -2.9); flagged plays -6% to
-30% ROI. Direction, measured from data/props/graded/nba.json: site mean
P(over) 0.38, book 0.49, actual 0.58. The site leaned UNDER by 5+ points
on 448 of 637 lines and those went over 58%. Not the calibration curve
(raw 0.36, delivered 0.34 on all captured rows incl. ladders), not the
league environment (115.08 vs 115.36). So the projections themselves sat
below DraftKings' lines. One night of correlated games — not a verdict
yet — but too one-sided to wait on blind.
NHL: site ~= book on every market (Brier within 0.01), still grading.

NEW DIAGNOSTIC: nba_context.fit returns "bias" — mean projected vs
actual per stat on unseen player-games, this season vs last season's
test window, all and 20+ projected minutes; nightly prints "[verify] NBA
projection bias ...". NEXT: if this season's ratio sits clearly above 1
(e.g. 1.05+) while last season's is ~1.00, the fix is a this-season
level correction fitted walk-forward and tested (adopt only if it
beats); if both ~1.00, look at minutes (team minutes target 220,
beta 0.5) and at capture time (12:39Z, before lineup news).

FIRST 3 MINUTES (Izzy: "I need players to score in the first 3 minutes
... a market I like to bet on"). Step 1, the data: nba_pbp.parse now
records "early" {pid: [points, made FGs]} for period 1 with 9:00 or
more left (exactly 9:00 counts), "early_team" {team: points}, and
"team_first_fg" {team: first FG record} (team first basket market).
This season's games get it from the nightly's play-by-play; last
season's needs ONE re-run of "NBA prior play-by-play" (nba-pbp-prior.yml,
30-60 min), which now prints "[verify] first 3 minutes: ... a starter
scored in the first 3 minutes X%". DraftKings' feed has no such market
(10-24 type list) — price typed in. NEXT: the model, fitted and tested
on that data (his early points rate per start, shrunk toward his share
of team scoring x the team's early points), then a section on First
Basket.

FILES: app/engines/nba_context.py, nba_precompute.py,
tests/test_nba_context.py, app/engines/nba_pbp.py, nba_pbp_prior.py,
.github/workflows/nba-pbp-prior.yml, tests/test_nba_pbp.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — First Basket: a real starter with no projection is priced, not zeroed (the 10-25 nightly's confirmed test was thin because of it). 2026-10-25 (3)

**Suite 170, FAILING: none.** tests/test_nba_first_confirmed.py +4 checks
(control red: shares pricing an unprojected starter at 0.1 points).

READ 10-25 11 AM nightly: the confirmed-five test came out THIN (2.321
vs 2.341, z 0.63, n 384) where the offline measurement said z ~17.
Cause, reproduced offline: a real starter missing from the props rows
(call-up, no context rows) got share from 0.1 projected points, so when
he scored first the price was ~0 and the log loss exploded. Dropping 8%
of rows offline: fails z -1.71 before, beats z 5.43 after. Fix: he gets
the lowest projection among his four teammates (shares). ESPN-posted
starters outside the pool now come in by name (pregame_names; reprice
names=) instead of knocking the team back to "projected". The fit
reports confirmed.unprojected (share of real starters with no
projection); the verify line prints it. Until the confirmed test beats,
confirmed calls are capped at THIN on the page (as designed).

ENVIRONMENT, first real read (11 AM): NBA 36 games, last-season gate
thin (z 1.8) -> kept 115.36; NHL 179 games kept 3.15; NFL 93 games kept
22.95; MLB kept. No sport switched — none showed a drift worth following.

FILES: app/engines/nba_first.py, app/views/NBA_First_Basket.py,
nba_precompute.py, tests/test_nba_first_confirmed.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — First Basket rebuilt on the CONFIRMED starting five; NBA Trends picks a team first; every game model follows today's scoring when it is measured to help. 2026-10-25 (2)

**Suite 170, FAILING: none.** New: tests/test_nba_first_confirmed.py,
tests/test_nba_trends_picker.py, tests/test_environment.py;
test_nba_first.py and test_bet_finder_why.py updated. Controls red
(exit 1): reprice ignoring `sure`; rho_confirmed counted over the test
window; four starters taken as a lineup; team_players keeping Out rows;
slate_teams listing a team twice; environment applied on the prior test
alone; _ewma_errors scoring a game after adding it; build() ignoring an
applied environment; the NFL no-price note removed.

FIRST BASKET (Izzy: "not set up the right way ... Surprise me").
MEASURED on last season's play-by-play (offline proxy reproduced the
nightly's 2.35 vs 2.40): every first field goal, 1,235 of 1,235, came
from one of the ten STARTERS, but the projected five missed a starter
in ~9% of games, so the model kept ~10% for "someone else". Priced on
the REAL five: 2.27 vs 2.35 log loss per game (paired z 16.9, 592
games), calibrated 4%-19%. Team scoring strength for the first-team call:
nothing (z 0.07) — not built; first team stays THIN.
  engine: price_game(five=, sure=), _walk(confirmed=), fit() returns
  "confirmed" {n, loss, rho, verdict, calibration} and
  params.rho_confirmed (fit side only); pool_row, reprice (the page's
  re-price, identical to the nightly's price when nothing is confirmed),
  pregame_starters (ESPN box / rosters, exactly five).
  nightly: first_basket_game ships "pool", "five", "home", "away"; the
  verify line adds "CONFIRMED five ... vs projected five".
  page: tonight's board on top (best 3 per game, Confirmed / Projected);
  per game, ESPN's posted five auto-confirms (cached 5 min), otherwise
  pick the five and flip "Lineup is out"; confirmed calls go through
  the confirmed curve. Until the next nightly ships "pool" the page says
  lineup confirming is coming and shows the projected prices.
UNKNOWN: whether ESPN's summary marks starters BEFORE tip (pregame shape
never probed). If it never does, the manual switch is the path.

NBA TRENDS: Team first (tonight's teams, game-time order), then
"Player (available tonight)" — ruled-out players dropped and named
under the picker, most projected minutes first, doubt tags shown.

ADAPTIVE ("today's game style", all four sports). Player form is
already recency-weighted where it was measured to help (NBA half-lives,
NHL TOI windows). The gap: every game model's league scoring rate was
LAST season's average until 150 games this season. MEASURED on last
season's finals: the NBA drifted ~10 points in-season (Oct 235, Feb 225,
Apr 236) and a recency-weighted rate beat flat (hl 100, z 2.04); NHL,
MLB, NFL no (z <= 0.9). game_model.environment tests it per sport every
night, twice (half-life vs flat on last season; then on this season's
games, each priced before it, vs the rate in use) and uses it only when
both beat; game_model.build and nfl_game_model.build apply it
(league "from" ends "+environment"). The sims ride the game models.
NEXT: read "[verify] <SPORT> scoring environment" in the nightly.

Bet Finder NFL rows now say DraftKings' free feed posts the line but no
price (probe 10-25: 0 of 744 / 664 items priced in every variant).

FILES: app/engines/nba_first.py, app/views/NBA_First_Basket.py,
nba_precompute.py, app/engines/nba_view.py, app/views/NBA_Trends.py,
app/engines/game_model.py, app/engines/nfl_game_model.py,
app/engines/nhl_model.py, nfl_precompute.py, mlb_model_precompute.py,
app/views/Bet_Finder.py, tests (above), HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NFL props carry NO prices in the saved record; the probe now looks for where they are. 2026-10-25

**Suite 167, FAILING: none.** tests/test_prop_lines_probe.py +1 check
(control red: the probe no longer counting priced items).

MEASURED 10-25 5 AM (data/props/nfl/2026-10-25.json, 12 games, "ours"
captured on all 12): 0 of 16,883 NFL items carry a price — totals,
"N+" ladders, anytime TD, 1Q / 1H, all lines only. (NHL / NBA / MLB
items carry odds.american.) So the NFL Bet Finder opens on DraftKings'
LINE with the price to type, and NFL cannot be graded against the book
until prices are found. The ladder never sits at the total's own line
(0 of 400 NFL players), so it cannot stand in for the main price.

prop_lines_probe.py now prints, per provider, how many items carry an
odds block, ONE FULL ITEM of each of the first 6 types, and four query
variants (none, region=us, region=nj, page 2) with their priced counts.
NEXT: run "Prop lines probe"; if a variant or another field carries NFL
prices, parse it in book_props.parse; if none, say so on the NFL rows.

FILES: prop_lines_probe.py, tests/test_prop_lines_probe.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — Bet Finder says WHY under every row; NHL goals open on ANYTIME goalscorer (was 2+ goals). 2026-10-24 (5)

**Suite 167, FAILING: none.** New tests/test_bet_finder_why.py (2
controls red: the stat's matchup note dropped; the NHL why no longer
marking the position split as context); tests/test_book_props.py +1
(control red: board() dropping a yes market with no target).

WHY (Izzy 4:33 PM: "the bet finder doesn't attack defense or nothing"):
it did — the Bet Finder prices the model's whole projection — but never
said so. _why_lines(): under the table, "Why these numbers (n players)"
(open when prices are typed), each player: line, call, our chance, the
board's own "why" (NHL: rate, ice time, the opponent's team-level shot /
goal environment, DvP; NBA: minutes, season / last season, team minutes,
opponent; NFL / MLB: theirs) + this stat's matchup note. The 1st-period
and 1Q / 1H rows carry the why too. nhl_model.why_line now marks the
team-level matchup "(in the number)" and defence-vs-position "context,
not in the number — the position split did not beat the team-level
matchup on unseen games" (its docstring always claimed this marking).

ANYTIME GOAL (Izzy 4:42 PM, screenshot: Goals rows opened at 1.5 at
+1100 / +2000 — "i am researching for anytime goal scorer"): MEASURED in
the 10-24 record — all 431 NHL "Anytime Goalscorer" items (and 2+ / 3+,
and NFL anytime TD) carry NO target, so board() dropped them and lookup
fell back to the ladder ("Goals Milestones" starts at 2+). Now a yes
market with no target sits at its own line (YES_LINE: anytime 0.5, 2+
1.5, 3+ 2.5) and, with no total, IS the main line. Real board: 399 NHL
players open on anytime at 0.5. NFL anytime TD items carry no price in
this feed — none shown (honest blank). The grader captures anytime goal
from tonight (one-sided -> graded as "g*").

FILES: app/engines/book_props.py, app/engines/nhl_model.py,
app/views/Bet_Finder.py, tests/test_bet_finder_why.py (NEW),
tests/test_book_props.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — UFC is its own sport in the switcher; a sport's page nav is one wrapped bar of pills. 2026-10-24 (4)

**Suite 166, FAILING: none.** New tests/test_sport_nav.py (2 controls
red: the nav back to a column per page; the wrap rule on the outer
group). tests/test_ufc.py's wiring check now wants UFC in the switcher
and SPORT_PAGES, not in the four navs.

Izzy 12:46 PM: "UFC is not showing on its own instead it's implemented
as an option on all of the league pages", and a screenshot of NHL's page
nav: 16 st.columns, each label wrapped a letter per line into tall
slivers — "this format here bother me make it beautiful".

UFC: removed from the four navs; SPORT_PAGES["UFC"] = views/UFC.py (a
one-page sport loads straight through); kc_theme.sport_switcher lists
"UFC" and its caption says so; Home's Explore card is ("UFC", "UFC",
...) so it shows as a jump to the UFC sport.

PAGE NAV (app.py, sports with SPORT_SUBPAGES): st.pills(selection_mode
"single", default = the active page, key lc_sub_<sport>_pills_<active>
so a jump from Home that writes lc_sub_<sport> shows selected); a pick
writes lc_sub_<sport> and reruns. Theme: MEASURED in headless Chromium —
the pills sit in an INNER flex row Streamlit makes a one-line scroller
(display flex, nowrap, overflow-x auto; the page scrolled to the
selected pill and hid the first ones). The theme wraps THAT row
(div[class*="st-key-lc_sub_"] [data-testid="stButtonGroup"] div:has(>
button)): centred, wrapped, one soft rounded panel, labels nowrap, 40px
targets (test_control_language's floor). Screens checked at 1180 and
820 px: 2 and 3 tidy rows.

FILES: app/app.py, app/styles/kc_theme.py, app/views/Home.py,
tests/test_ufc.py, tests/test_sport_nav.py (NEW), HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — UFC page: the next card with DraftKings' chances (cut removed) for every fight — the BOOK's numbers, the site's model not yet built. 2026-10-24 (3)

**Suite 165, FAILING: none.** New tests/test_ufc.py (3 controls red:
no_vig leaving the cut in; pair() never swapping sides; the distance
prices read in feed order without the check). UFC page headless on a
fake feed in the probe's shapes.

Izzy 10-24: "make ufc work if possible" (not live betting). THE UFC
PROBE (10-24, UFC 333 Volkanovski vs Evloev, 14 fights): ESPN MMA
scoreboard via site.web.api; core odds per fight: DraftKings (100) +
"DraftKings - Live Odds" (200); each fighter's moneyLine, overUnder 2.5
with overOdds / underOdds, the round spread, victoryMethod (koTkoDq /
submission / points) under open / close per fighter; propBets ONLY
"Fight To Go The Distance" (two prices, no side field). ufcstats.com:
HTTP 200 but a 2,994-byte stub, 0 event links — blocked from Actions.
Core season event list returned count 0; the scoreboard by date
(?dates=20251018) returns finished cards — the backfill's route.

BUILT (engines/ufc, views/UFC.py — "UFC" in all four navs after Site vs
DraftKings, a Home Explore card, a refresh button): read LIVE at page
time (cache 10 min — fight night needs no nightly). Per fight: win %
(moneylines de-vigged), the six method outcomes de-vigged together,
over / under rounds, goes the distance, "ends inside the distance" from
the method market. Sides: away = first competitor on the 10-24 card;
pair() reads "details" ("D. Santos -115") to confirm the favourite and
swaps when it disagrees. Distance order: the YES is the one agreeing
with the method market's decision share, else P(distance) <= P(over the
round line). The page says in words these are DraftKings' numbers and
the site's model is not here yet.

NEXT: ufc backfill from the scoreboard by date (cards, winners, method,
round, closing odds if the core feed keeps them for finished fights) ->
fighter ratings tested against the de-vigged moneylines -> method /
rounds; and a nightly snapshot of the UFC odds into data/props/ufc for
the Site vs DraftKings grading.

FILES: app/engines/ufc.py (NEW), app/views/UFC.py (NEW),
tests/test_ufc.py (NEW), app/app.py, app/views/Home.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — "Site vs DraftKings" page; Bet Finder labels each market and caps no-edge markets at THIN; UFC probe. 2026-10-24 (2)

**Suite 164, FAILING: none.** tests/test_book_grade.py +3 checks (2 new
controls red: a verdict under MIN_GRADED; the Bet Finder not capping a
no-edge market); new tests/test_ufc_probe.py (control red: card_info
reading the last event). Site_vs_Book headless (scorecard, empty state);
Bet Finder headless with a no-edge NHL SOG scorecard: label shown, every
call THIN.

THE BAR, set BEFORE any grade existed (book_grade.MIN_GRADED = 300): a
market gets no verdict until 300 graded lines; then "beats" = the paired
verdict says the site's chances beat DraftKings' de-vigged ones; else
"no edge proven". market_status(card, league, stat) falls back to the
one-sided "stat*" grade (NFL). load_scorecard reads data/props/
scorecard.json from the published data or the repo.

PAGE views/Site_vs_Book.py ("Site vs DraftKings", after Bet Log in all
four navs — test_bet_log wants Bet Log right after Bet Finder; a Home
Explore card): per league, per market: graded, the site's Brier vs the
book's, verdict (BEATS DRAFTKINGS / NO EDGE PROVEN / BEING GRADED n of
300), flagged plays, hit %, units, ROI at DK's prices; the * caption.

BET FINDER: above each stat a line "<stat>: BEATS DRAFTKINGS (z, n)" /
"NO EDGE PROVEN vs DraftKings — calls capped at THIN" / "BEING GRADED
vs DraftKings (n of 300) — not proven yet"; a no-edge market's support
is marked untested, so guarded_tier caps every call at THIN.

UFC PROBE (ufc_probe.py, manual workflow ufc-probe.yml, print only):
next card on ESPN's MMA scoreboard (site.web.api then site.api), fights
= competitions, each fight's core odds providers + DraftKings propBets
types / samples (first 3 fights), the core 2025 event list size, a
finished card's fight keys + one fighter's statistics record, and
whether ufcstats.com answers from Actions. NEXT: read it, then the
backfill + fighter ratings (tested vs DK's moneylines), method / rounds.

FILES: app/views/Site_vs_Book.py (NEW), ufc_probe.py (NEW),
.github/workflows/ufc-probe.yml (NEW), tests/test_ufc_probe.py (NEW),
app/engines/book_grade.py, app/views/Bet_Finder.py, app/app.py,
app/views/Home.py, tests/test_book_grade.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — Step 3: the site graded against DraftKings every run (capture the site's chance beside the book's, grade on the box score, scorecard). 2026-10-24

**Suite 163, FAILING: none.** New tests/test_book_grade.py (4 controls,
red by exit code: devig leaving the cut in; a DNP graded as a zero; an
event graded twice; a ladder price graded with the cut left in).

10-24 morning run read: MLB names for 20 players (WS game) and 72 / 72
over-first; NHL 548 / 564, NBA 257 / 265; NFL Sunday's 13 games saved.

WHY THE CAPTURE: grading "who was right" needs the SITE's chance at the
book's line as of the same moment; the pages compute chances on the fly
and never kept them. Every un-captured night is lost for good.

1. CAPTURE (book_props_snapshot, after the league steps): book_grade.
   capture(league, build_data/data/<lg>/games.json, the board just saved)
   -> for every player / stat the book lines (main + up to 6 ladder
   rungs nearest it): [pid, stat, line, raw over, DELIVERED over] —
   bet_finder.chance_at on the Bet Finder's own pmfs and curves (NHL
   skaters + goalie saves, NBA, NFL + its 1Q / 1H keys) — stored as
   entry["ours"] / "ours_at" in the day file; merge_snapshot keeps them.
   Measured on archived payloads + the real 10-24 board: NHL 1,624 lines
   in 6 s, NBA 807, NFL 821. MLB not captured (its props are built at
   page time from lineups) — later.
2. GRADE (book_props_grade.py, a nightly step before the props commit):
   every day file <= today with "ours" and no "graded" -> ESPN summary;
   when final: actuals (NHL nhl_precompute.parse_summary; NBA nba_box
   + combos; NFL parse_summary_final + game_values, quarter keys only
   where his quarters add up) -> grade_event: y = actual > line; book =
   de-vigged from both prices at that line. ONE-SIDED (ladder only, i.e.
   NFL, whose totals carry no price): implied / LADDER_OVERROUND 1.07 —
   MEASURED 10-23/24: a rung at a total's line carries exactly the
   total's overround, NHL 1.072 (IQR 1.067-1.077, n 1,281), NBA 1.068
   (1.063-1.072, n 1,756) — only rungs priced 15-85%, graded under
   "<stat>*", never mixed with the clean grade. Rows appended to
   data/props/graded/<league>.json; the event marked graded.
3. SCORECARD (data/props/scorecard.json + [verify] "SITE vs DRAFTKINGS
   <lg> <stat>" lines): n, the site's Brier vs the book's, paired verdict,
   flagged plays (site 3+ points from the book: the side it liked) with
   hits and units at the book's own price.

FIRST GRADES: tonight's games (captured by the 6 PM run) are graded by
the 4 AM / 6 AM runs. NEXT: (a) a "Site vs DraftKings" page reading
scorecard.json; (b) the Bet Finder labels each row's market "beats
DraftKings" / "no edge proven" once n is large enough (decide the bar
before looking: n >= 300 and the paired verdict); (c) MLB capture; (d)
the UFC probe (Izzy asked 10-24: "What can we do with ufc?").

FILES: app/engines/book_grade.py (NEW), book_props_grade.py (NEW),
tests/test_book_grade.py (NEW), app/engines/book_props.py,
book_props_snapshot.py, .github/workflows/nightly-data.yml, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — MLB on the Bet Finder opens on DraftKings' line too (players matched by name). 2026-10-23 (5)

**Suite 162, FAILING: none.** tests/test_book_props.py +4 checks (2
controls red: name_key keeping "Jr."; walks mapped for MLB).

Izzy 6:28 PM (screenshot, TB @ MIL, Batters / Hits): "The lines aren't
showing for mlb". Cause: ESPN's MLB athlete ids are not MLBAM's (the
MLB pages' ids), so (4) left MLB out. Now: book_props_snapshot keeps
each MLB player's NAME in the day file (bp.athlete_names: one call to
the athlete $ref per new player, names already saved are reused;
merge_snapshot carries "names"); board() builds "_names" {name_key:
ESPN id}; the Bet Finder matches MLB rows by "Batter" / "Pitcher" name.
Starters use MARKETS["mlb_p"] (k: Total Strikeouts / Strikeouts Thrown
Milestones; h: Total Hits Allowed / Hits Allowed Milestones); batters
MARKETS["mlb"] (h, tb, hr ladder, k ladder, singles, doubles, rbi).
WALKS DELIBERATELY UNMAPPED: the site's walks include HBP, DK's do not —
not the same bet. The record saved before this push has no names: MLB
lines appear after the next nightly run (a manual run before first pitch
covers tonight's game).

FILES: app/engines/book_props.py, book_props_snapshot.py,
app/views/Bet_Finder.py, tests/test_book_props.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Step 2: the Bet Finder opens every player on DraftKings' own line and price (NHL, NBA, NFL). 2026-10-23 (4)

**Suite 162, FAILING: none.** tests/test_book_props.py +6 checks (2 new
controls red: board() taking the second of a pair as the over;
price_at giving the main line's price at a moved line). Bet Finder
headless (NHL, a real 10-23 DK board mapped onto an archived slate's
players): every row opened on DK's line, both prices filled, Book says
(de-vigged) and CHECK flags computed with no typing. This zip also
carries (3), the simulator counts (simcount.zip), so either install
order ends the same.

THE FIRST REAL RUN (10-23 2 PM nightly): side_check — the FIRST of a
pair is the over: NHL 100 / 103, NBA 604 / 615, MLB 83 / 83 (the rest
are ladder prices a few cents off the total's). NFL: 0 pairs — DK's NFL
totals carry a line and NO price; prices are on the "N+" ladders.
Saved: 14 NHL, 12 NBA, 13 NFL, 1 MLB game. MLB simulator on real data:
196,192 PAs, runs per team simulated 4.43 vs actual 4.17 (6% high —
look at it); SGP kinds all thin / fail.

READING THE RECORD (engines/book_props): FIRST_IS_OVER (measured, the
note beside it); MARKETS maps our stat keys to DK's total and its ladder
per league (NHL sog / pts / a / g / sv; NBA pts / reb / ast / tpm / pra /
pr / pa / ra / q1pts; NFL pass / rush / rec yards, receptions, carries,
attempts, completions, TDs, ints, rush+rec, 1Q / 1H rec / rush / pass
yards); YES = one-sided markets (anytime goal / TD, 2+). board() reads
the day files (latest + first prices), lookup() gives {line, over, under,
ladder}: the total's line, else the ladder rung nearest even money;
price_at() gives the price at a line — the main line's two sides, a
ladder rung's over, else None. load_board() reads data/props/<league>/
today (+1; NFL +2) from the published data or the repo, with the as-of.
Unmapped and not priced by the site: NHL PP points; NBA steals / blocks /
1Q assists; NFL kicking.

BET FINDER: _attach_book puts "_bk" on each row by ESPN id (rows now
carry "_pid"; the NFL 1Q / 1H group too); a stat with any book line goes
per-player; each row opens on DK's line with "Your price" and "Other
side" prefilled; a "DraftKings" column shows "2.5: O +115 · U -155"; a
moved line gets DK's ladder price there or none — never the main line's
price at the wrong line; the caption says the as-of. MLB not yet (ESPN
athlete ids vs MLBAM — needs a name map).

NEXT (step 3): the grader — after the games, every saved DK price vs the
site's chance at that line: per market, does the site beat DK's de-vigged
chance (Brier, paired)? Markets that don't -> "no edge proven", their
VALUE / BET calls capped. Then the same DK line on the Model pages and
Simulators (they still open on the model's line).

FILES: app/engines/book_props.py, app/views/Bet_Finder.py,
tests/test_book_props.py; + (3)'s files; HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Simulator game views: 10,000 -> 50,000 games (MLB 25,000). 2026-10-23 (3)

**Suite 162, FAILING: none.** New tests/test_sim_counts.py (control red:
a page header put back to a literal "10,000 times").

Izzy: "We need to change that 10000 isn't it common". Measured before
changing (single game, this container): NHL 10k 0.23 s / 50k 0.97 s /
100k 1.9 s; NFL 50k 0.2 s; NBA 50k 0.1 s; MLB 10k 0.9 s / 50k 3.7 s.
Result memory ~0.6 MB per 1,000 games for a full NHL / NBA / NFL roster
(int16 arrays). So: NHL / NBA / NFL 50,000, MLB 25,000 — the
simulator's own noise on a 50% chance ±0.5 -> ±0.22 points (MLB ±0.32);
the game-run cache max_entries 8 -> 4 (a run is ~5x the memory; a
re-simulated game costs ~1 s). Headers, spinners, docstrings read
N_SIMS; Home's MLB card says 25,000. Parlay runs unchanged (NBA 500k,
NHL / NFL 200k, MLB 50k). NHL_Sim headless 4.6 s whole page, NFL 2.6 s.
Told Izzy plainly: this tightens the simulator's own noise, it is NOT
what makes numbers feel off — that is the book comparison (steps 2-3 of
the prop-lines work).

FILES: app/views/{NHL,NBA,NFL,MLB}_Sim.py, app/views/Home.py,
tests/test_sim_counts.py (NEW), HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — The book's prop lines exist (DraftKings via ESPN's free core feed); every nightly run now saves them. Step 1 of 3 toward "does the site beat the book?". 2026-10-23 (2)

**Suite 161, FAILING: none.** New tests/test_book_props.py (4 controls,
red by exit code: the over taken as the member FARTHER from the
milestone, keep() keeping everything, merge overwriting the first price,
page 1 only). NOTE when writing controls: edit + re-run within the same
second can load a STALE .pyc (the first side-check control ran green that
way); a manual re-run showed it red.

IZZY 10-23: "worth it at" for MacKinnon's goal +100, book -135, skipped,
he scored; "the whole site feels off". MEASURED (last season's final 60
days, 17,102 NHL skater-games): projections by band match outcomes —
goals 0.087/0.085, 0.279/0.283, 0.475/0.480; top 1% 0.544 projected vs
0.477 actual (slightly HIGH, not low); shots and points the same. Stars
are not under-rated. The real gap: every props test compares the model
with HIS OWN RATE, never with the BOOK. Calibrated is not sharper than
the book; the props have no record against the people he bets against.

THE PROBE (10-23, prop-lines-probe log): ESPN's core API carries
DraftKings (provider 100) player props for NFL (1,460 items an event),
NHL (522), NBA (1,221), MLB (1,046): totals with line + both prices +
the open, and "Milestones" (N or more). Items have NO side field — a
total is two items (same player / type / line); a milestone is one-
sided. NFL samples sometimes carry no "odds" (line only).

BUILT: engines/book_props (fetch all pages, parse, side_check — the
member of a pair priced like the milestone at line + 0.5 is the over —
sides(), compact record, merge keeping the FIRST price beside the
latest); book_props_snapshot.py run every nightly (6 AM / 4 AM / 6 PM ET
— the 6 PM one is closest to puck drop) for games in the next 2 days
(NFL: 7), into data/props/<league>/<date>.json, committed by its own
step ("Commit the book's prop lines"). Not kept: first / last scorer,
team totals, exact, longest, period / game lines, double / triple
double. VERIFY LINES: "BOOK PROPS <lg>: events, items", "which of a pair
is the over ... {pairs, first_is_over, second_is_over}", types.
MLB: ESPN athlete ids, not MLBAM — a name map is needed before MLB props
can be matched.

NEXT, step 2: once a run shows which member is the over (the side check
must be one-sided — if it splits, stop and read samples), put the book's
line and price on every board row (Bet Finder, Model pages, Simulators,
1Q / 1H, 1st period): open on the BOOK's line, price filled, the model's
own line beside it. Step 3: the grader — after the games, every row the
site and the book disagreed on: who was right, per market; a market that
does not beat the book's de-vigged chance is labelled "no edge proven"
and its "worth it at" stops calling skips / bets on its own.

FILES: app/engines/book_props.py (NEW), book_props_snapshot.py (NEW),
tests/test_book_props.py (NEW), .github/workflows/nightly-data.yml,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Prop lines probe: does ESPN's free core feed carry the books' player-prop lines and prices? 2026-10-23

**Suite 160, FAILING: none.** New tests/test_prop_lines_probe.py
(control red: upcoming_event taking a final game).

WHY: Izzy, 10-23: "a lot of times i have to manually insert the line
and the price and most of the time it be off by 2 and up i want it to
make sense". Every board opens a player on a line the MODEL picks (NHL
SOG: the half-line under his projection; NFL / NBA / 1Q-1H: the line
nearest a coin flip; points / goals 0.5) and leaves the price blank,
because no prop lines were ever loaded — the public scoreboard and
summary carry GAME odds only (archive, NFL step 6: "Do not invent lines
to fill that column"). So the default line is a model number, often a
line or two from the book's, and the price is always typed.

THE PROBE (prop_lines_probe.py, manual workflow prop-lines-probe.yml,
print only, no commit): one upcoming event per league (NFL, NHL, NBA,
MLB) on ESPN's core API (sports.core.api.espn.com/v2/sports/{sport}/
leagues/{lg}/events/{id}/competitions/{id}/odds -> providers; .../odds/
{provider}/propBets?limit=1000 -> props): providers, item counts, prop
types, two raw samples (5 levels deep). Free; the same company's feed
the site already reads; rule "no paid odds API" holds.

NEXT: read its log. If props are there -> a parser to the real shape,
a nightly step that saves tonight's lines + prices per player, and every
board (Bet Finder, Model pages, Simulators, 1Q / 1H, 1st period) opens
on the BOOK's line with the book's price filled in, the edge computed
against it, the model's own line shown beside it. If not -> say so, and
look at other free sources before anything else.

FILES: prop_lines_probe.py (NEW), .github/workflows/prop-lines-probe.yml
(NEW), tests/test_prop_lines_probe.py (NEW), HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — MLB simulator survives Statcast's NA; the 10-22 4 PM nightly read (NHL periods / shots / SGP, NFL 1Q / 1H). 2026-10-22 (11)

**Suite 159, FAILING: none.** tests/test_mlb_sim.py +1 check (control
red: _na() that only knows float NaN -> "Statcast's nullable columns ...
read exactly like plain ones" fails).

THE BUG: the real nightly's MLB simulator died — "TypeError: boolean
value of NA is ambiguous". Statcast's frame carries on_1b / on_2b /
on_3b (and friends) as pandas nullable integers; an empty base is pd.NA
and `x == x` / `x != x` on it raises inside `if`. The synthetic season
used float NaN, so the test never saw it. Fix: mlb_sim.state_rows turns
every missing value (None, NaN, pd.NA — mlb_sim._na) into None before
any comparison; mlb_prop_precompute._final_scores uses pd.notna. The
test now runs state_rows and _final_scores on the synthetic PAs recast
to Int64 with NA. The MLB simulator's real verdicts arrive with the
next nightly.

THE 4 PM NIGHTLY (read 10-22):
NHL — this season's shots from the NHL feed: 153 games, 100% matched,
SOG == ESPN 99.9%. Attempts -> SOG thin z 0.1, chances -> goals thin
z 1.7: context only (as measured in (10)). Ice time SOG z 7.9, pts 6.3.
1st period (now with this season): point z 14.1, 1+ SOG 15.7, 2+ SOG
13.6, goal 13.9 — all beat, calibrated; team lines thin (O1.5 z 0.3,
home leads z 0.9). SGP: PP 4.2, PPP 4.6, PW 3.6 beat; GG 2.0, GW 1.9,
PPPP 1.6, SS 0.5 thin; PPopp fails. Multi-goal watch: 19 of 61 two-goal
scorers in its top 25 (random 25 -> 5.3).
NFL — 1Q / 1H on 11,490 clean player-game stats: receptions 1Q z 6.2 /
1H 7.3, receiving yds 5.5 / 5.6, rushing yds 3.2 / 3.0, carries 2.2 /
2.8, 1Q completions 3.0 — beat. QB 1H (yds, completions, attempts)
fail; 1Q yds / attempts thin. QB props OVER-predict throughout
(predicted 0.48-0.54 vs actual 0.37-0.45, n ~150-170) — the next NFL
quarters item: the QB clean set is small and biased (games whose
quarters add up skew to simpler games?) or the QB ratio bands need
their own split. Not offered on the Bet Finder (offered() = beats only),
so no false bet meanwhile. SGP: UW beats z 2.7, TW thin 1.6; rest fail.

FILES: app/engines/mlb_sim.py, mlb_prop_precompute.py,
tests/test_mlb_sim.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NHL shots measured (context only, both thin); every workflow push retries; NFL spikes are incompletions. 2026-10-22 (10)

**Suite 159, FAILING: none.** New tests/test_push_retry.py (control red:
one workflow put back to a single pull + push); tests/test_period_backfills
.py +1 (control red: a spike read as a completion).

WHY THE RETRIES: 10-22 the nightly and "NFL prior quarters" both died at
their commit step — "[remote rejected] ... cannot lock ref" — main moved
under them (Izzy's push + another run in the same minute). The nightly
stopped at its FIRST commit step, so nothing after it published. All 16
pull + push pairs across 11 workflows are now a 5-try loop (pull
--rebase, push, sleep 15 / 30 / 45 / 60 s), then ::error:: and exit 1.

NHL PRIOR SHOTS (the (9) backfill, committed e83b99f): 1,312 games, 0
failed, skater-games matched to ESPN 100.0%, iSF == ESPN SOG 99.9% of
43,037. Spot on the ice for 73.3% of attempts = exactly the unblocked
ones (blocked attempts carry no spot — they count in iCF only anyway).
Per skater-game iCF 3.55, iFF 2.60, iSF 1.70, iSCF 1.21, iHDCF 0.72.
Goals per attempt: high-danger 0.130, other chances 0.092, the rest
0.034 (the slot box is generous; NOT re-tuned after seeing the test).

THE TEST (run locally on that file through fit_toi, the nightly's path —
the nightly prints the same): coverage 97.5% of fit rows.
  attempts -> SOG:  fitted strength 0.36; props window n 69,372, Brier
                    0.1173 vs 0.1172 -> THIN (z 0.2) -> context only
  chances -> goals: fitted strength 0.61; n 34,686, Brier 0.0694 vs
                    0.0695, log loss 0.2380 vs 0.2384 -> THIN (z 1.7)
                    -> context only
So neither beats the current number by enough: the shrunk SOG and goal
rates x ice time already carry what attempts and chances add. Att/G,
HD/G, xG/G stay on the NHL Model page as information with the note
saying so. Ice time itself re-confirmed: SOG z 7.9, points z 6.3. NEXT
for chances: they may still help where the current model is weakest —
2+ goals (Multi-Goal Watch) or a regression flag (goals far above xG) —
each needs its own test before it moves a number.

NFL QUARTERS RERUN (after (8)): pass_yds 78.8% (was 72.9), rush 90.1,
rec 94.2. 324 completions with no catcher found; the samples showed
SPIKES ("D.Prescott spiked the ball to stop the clock") read as
completions — the box counts a spike as an incomplete attempt. Fixed
(nfl_quarters: "spiked" -> not caught). A rerun of "NFL prior quarters"
picks it up; the nightly refits on the file itself.

FILES: .github/workflows/{market-history, nba-pbp-prior, nba-prior-season,
nfl-quarters-prior, nhl-live-check, nhl-periods-prior, nhl-prior-pp,
nhl-prior-season, nhl-shots-prior, nightly-data, slate-picks}.yml,
app/engines/nfl_quarters.py, tests/test_period_backfills.py,
tests/test_push_retry.py (NEW), HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NHL shot attempts (iCF / iFF) and scoring chances (iSCF / iHDCF) from the NHL feed: on the Model page, tested as factors on SOG and goals. 2026-10-22 (9)

**Suite 158, FAILING: none.** New tests/test_nhl_shots.py (5 controls,
red by exit code: blocked counted as unblocked, shootout read, the net
always at +89, last-name match without the first initial, shot_scales
applying a fit that was not adopted). NHL_Model headless on the archived
slate (columns "—" until the backfill). Izzy sent Natural Stat Trick's
definitions list: "implement the missing stats ... to take the positive
effect in the nhl page". TOI, G, iSF were already in; iCF, iFF, iSCF,
iHDCF were missing.

STEP 1 OF 2 — NEEDS THE BACKFILL: Izzy runs "NHL prior shots" once
(nhl-shots-prior.yml -> nhl_shots_prior.py -> data/nhl/prior_shots.json).
Until then the factors print "too few games carry shot attempts" and the
page says context only. Then the nightly fits and tests them by itself.

DATA (engines/nhl_shots): ESPN's plays don't reliably carry the spot, so
the NHL's own play-by-play (api-web.nhle.com/v1/gamecenter/{id}/play-by-
play — the same host the goalie probe already reaches): typeDescKey goal
/ shot-on-goal / missed-shot / blocked-shot, details.shootingPlayerId
(scoringPlayerId on goals), xCoord / yCoord, zoneCode; shootout dropped.
The attacked net from homeTeamDefendingSide (else the zone code). Chances
by SPOT only (NOT Natural Stat Trick's exact polygons, no rebounds /
rush): high danger = inner slot (goal line to 25 ft, |y| <= 9); chance =
that + home plate (to 35 ft, inside posts->dots, |y| <= 22). Blocked
attempts count in iCF only (their spot is the block's). Row per skater-
game [icf, iff, isf, g, iscf, ihdcf, g_sc, g_hd]. NHL ids -> ESPN ids by
name inside the game (full name; else last name + first initial, unique);
the ESPN game = most names in common (no abbreviation tables). Backfill
refuses under 85% of skater-games matched or 90% of iSF == ESPN SOG.
UNVERIFIED until the first run: the feed's field names above (from the
public API as known in 2025) — the log prints kinds seen and % with a
spot; if it refuses, read those lines.

MODEL (nhl_model "SHOT ATTEMPTS AND SCORING CHANCES", fitted inside
fit_toi on its train / test split, after ice time):
  sog: mu x (iFF/game x his on-net share shrunk 150 attempts to the
       league's  /  his SOG rate) ^ a
  g:   mu x (chance-implied goals/game — HD, other chances, the rest at
       the league's goals per attempt from each, measured before the test
       — / his goal rate) ^ b     (assists untouched; points via goals)
Ratios clipped [0.5, 2]; < 5 games of attempt data -> 1.0. Strength
fitted (golden search, log loss) on train, TESTED on the props window vs
strength 0; adopted only on "beats" (rule 1). shot_scales() applies the
adopted ones in validate_props (so the props verdicts test the page's
model), tonight's slate, and nhl_sim.test_rows (simulator / 1st-period
tests). Synthetic check: where chances decide goals it fits 1.0 and
beats z 3.7.

NIGHTLY: load_prior_shots (prior skaters' "shots"); current_shots: this
season's finals from the NHL feed every night (one schedule call a week
+ one play-by-play per game — ~1,300 calls by April; a cache file is the
fix if it gets slow) laid on the lines as line["shots"]; pool_skaters
merges both. VERIFY LINES: "NHL last-season shot attempts / chances: N
skaters", "NHL shots this season: ...matched ...% ; shots on goal equal
to ESPN's box ...%", "NHL shot attempts / chances: coverage, league",
"NHL attempts -> SOG: ... IN THE NUMBER / context only", "NHL chances ->
goals: ...".

PAGE (NHL_Model, skater props): Att/G (iCF), HD/G (iHDCF), xG/G (goals
his attempts are worth) + nm.shots_note(): what is in the number.

APPLIES TO (if adopted): every SOG prop (incl. 1st-period SOG, the
Simulator's shots), goal / point props, Player of the Day, Multi-Goal
Watch (they read the props' mu). NEXT: after the backfill + a nightly,
read the two verdict lines; if goals adopt, consider HD/G on the Goal
Edge board.

FILES: app/engines/nhl_shots.py (NEW), nhl_shots_prior.py (NEW),
.github/workflows/nhl-shots-prior.yml (NEW), tests/test_nhl_shots.py
(NEW), app/engines/nhl_model.py, app/engines/nhl_sim.py,
app/views/NHL_Model.py, nhl_precompute.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NFL 1st quarter / 1st half: player props on the Simulator and Bet Finder, half / quarter leader; quarters parser fixed again. 2026-10-22 (8)

**Suite 157, FAILING: none.** New tests/test_nfl_quarter_props.py (5
controls, red by exit code: quarters that miss the box kept, fit on every
week, no projection band, offered() passing THIN, no tie band);
tests/test_period_backfills.py +2 checks (controls red: statYardage
instead of the text's gain, passer dropped when the catcher isn't
found). NFL_Sim and Bet Finder headless on the archived week + a real
build. Izzy: "Do nhl and nfl make sure player props are included". This
zip supersedes qfix.zip (same parser files) if that was not pushed.

PARSER (engines/nfl_quarters): the 10-22 rerun after (7) read receiving
yards 93.1%, rushing 89.3% but QB passing yards only 72.9%. From 2025's
box scores: QBs with the right attempts but short yards (completions
dropped when the catcher's name wasn't found; a penalty enforced after
the play riding statYardage — Dak wk1 +15). Now the gain is read from
the text ('for 12 yards', 'for no gain', '22 Yd pass from', '4 yard
rush'; statYardage only when the text has none) and the passer gets the
completion and yards with or without a named catcher. The backfill log
now prints completions with no catcher found and the first QBs whose
quarters still miss (event, id, box yds, quarters yds, att). NEXT: Izzy
reruns "NFL prior quarters"; the nightly refits on the new file itself.

MODEL (nfl_quarters.fit / pmf / test, run inside nfl_sim.build on its
own split: fit weeks < 10, test 10-18 of 2025): a player's 1Q / 1H stat =
his GAME projection (the Prop Lab's) x the measured distribution of
(1Q value / game projection) for players in his projection band (three
bands per stat — a small role blanks the 1st quarter far more often).
Only player-games whose quarters add up to his box (missing != zero).
Test: vs his own last-8 1Q / 1H hit rate at a line next to his own
1Q / 1H average. On the file before this fix (z): 1Q rec 6.2, rec yds
5.3, rush yds 2.8, carries 2.2, completions 2.5 (n 161, over-predicts —
the curve fixes delivery); 1H rec 7.3, rec yds 5.9, rush yds 3.1,
carries 2.8 — BEAT. QB yards / attempts 1Q and 1H, 1H completions:
thin or fail (n ~150 — the clean QB set is small until the rerun).
Team: points share 1Q 0.195, 1H 0.491; margin sd 6.2 / 10.4. Leading
after the 1Q fails vs the league rate (z -0.2), after the 1H thin
(1.7) — on the page labelled, never on the Bet Finder.

PAGES: NFL_Sim "1st quarter / 1st half" card (span toggle; points in the
span, who leads / tie; every player's line nearest a coin flip with the
test's delivered over / under, graded label). Bet Finder NFL: "Players —
1st quarter / 1st half", ONLY the span x stat keys that beat
(nfl_quarters.offered), per-player lines, the test's curves ("@q1_rec").
Not in SGP legs yet (the simulator draws whole games).

NIGHTLY: nfl_precompute loads data/nfl/prior_quarters.json -> nfl_sim
.build(..., quarters=) -> payload "sim" gains "quarters" {model, test,
team, team_test, cut_week, clean_rows}. VERIFY LINES: "NFL 1Q / 1H: N
player-game stats whose quarters add up ...", one per span x stat, and
"NFL q1_lead_home / h1_lead_home". SGP verdicts unchanged (UW, TW beat).

FILES: app/engines/nfl_quarters.py, app/engines/nfl_sim.py,
app/views/NFL_Sim.py, app/views/Bet_Finder.py, nfl_precompute.py,
nfl_quarters_prior.py, tests/test_nfl_quarter_props.py (NEW),
tests/test_period_backfills.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NHL 1st period: player props (point / SOG / goal) and period lines on the Simulator and Bet Finder; NFL quarter names fixed. 2026-10-22 (7)

**Suite 156, FAILING: none.** tests/test_nhl_sim.py +9 checks (5 new
controls, each red by exit code: equal thirds, no per-skater night, a
p1_ leg reading the final, shares() fitted on the test window, offered()
passing a THIN market); tests/test_period_backfills.py +2 checks (4
controls red: no offense-team filter, no whole-first-name tie-break, the
receiver-first scoring text read passer-first, the try in parentheses
left in). NHL_Sim and Bet Finder headless on the archived slate + a
real build. Ships WITH the MLB simulator (6) — mlb_sim.zip was never
pushed; this zip carries it. Izzy: "Do nhl and nfl make sure player
props are included".

MEASURED (last season, prior_periods.json, test = final 60 days,
17,102 skater-games; shares fitted on the 828 games before): goals by
period 0.294 / 0.349 / 0.357, shots 0.325 / 0.353 / 0.322. A 1st-period
prop = his game mean x the 1st's share (points / goals Poisson, SOG the
boards' NB) vs his OWN last-20 1st-period rate: point z 11.3, 1+ SOG
z 13.0, 2+ SOG z 12.1, goal z 11.9 — all BEAT, calibrated (point
predicted 12.7% vs 12.2%). Blending his own 1st-period history in made
it worse at every weight -> not in the number. Team lines (1st-period
O1.5, home leads after 1) vs the league's own rate: FAIL (z -0.1, n 484)
— shown on the page labelled, never offered on the Bet Finder.

SIMULATOR (engines/nhl_sim.simulate): now period by period. Per game the
team's shot environment Z, per skater his night U (gamma, var = 1/size -
shot_var so his game shots keep the boards' NB spread exactly), per
period his shots Poisson(m x share x Z x U), goals Binomial from those
shots at conv x (goal share / shot share), assists inside the period.
New outputs per skater p1sog / p1g / p1pts, per team sim["per"] (n x 3
regulation goals). leg_hits: "_game" stats prefixed p1_ read the 1st
period (p1_total, p1_home_win, p1_away_win, p1_home_margin). Re-graded
SGP kinds on real data: unchanged (PP z 3.3, PPP 3.9, PW 3.0 beat; GW,
PPPP thin; GG, PPopp fail; SS lift 1.026 z -0.2 now "fails" vs +0.3
"thin" before — noise around zero, same lift).

PAGES: NHL_Sim "The 1st period" card (team 1st-period goals, O1.5, who
leads after one with the test's label; every skater's 1st-period point /
goal / 1+ / 2+ SOG through the test's curves); SGP legs gain 1st-period
points / SOG / goals and 1st-period total / leads after the 1st. Bet
Finder NHL: "Skaters — 1st period" — only markets that BEAT
(nhl_periods.offered).

NIGHTLY: nhl_precompute parses this season's periods from the finals it
already reads (cur_periods, own try per game), adds last season's
data/nhl/prior_periods.json; nhl_sim.build(..., periods=) fits shares
before the test window, grades; games.json "sim" gains "periods"
{shares, test, games}. VERIFY LINES: "NHL periods: N last-season + M
this-season games; shares ...", one "NHL 1st-period <market>" line each.

NFL QUARTERS (engines/nfl_quarters): names now found ONLY on the team
with the ball (drive.team.id) — 'C.Williams' the Bears' QB, not a
defender, and a tackler in parentheses is never the receiver; a shared
form on one team goes to the player whose whole first name it spells
(Ty.Johnson before Tyler); scoring plays written 'X 22 Yd pass from Y'
read receiver-first; the try in parentheses is cut before the play is
read (it used to drop the whole touchdown as a two-point play). NEXT:
Izzy reruns the "NFL prior quarters" workflow; expect pass_yds well
above 74.2% (rush 88.4 / rec 91.7 up too). Then the 1Q / 1H props.

FILES: app/engines/nhl_periods.py (period model, shares, test, offered),
app/engines/nhl_sim.py, app/views/NHL_Sim.py, app/views/Bet_Finder.py,
nhl_precompute.py, app/engines/nfl_quarters.py, tests/test_nhl_sim.py,
tests/test_period_backfills.py; plus everything in (6).

---

---

## PICK UP HERE — MLB Game Simulator: plate appearance by plate appearance, base-running measured; SGPs graded by kind. 2026-10-22 (6)

**Suite 156, FAILING: none.** New tests/test_mlb_sim.py (5 controls, red
by exit code) — a synthetic season played by known base-running rules,
in Statcast's PA shape. MLB_Sim page headless on it. Izzy: "for mlb i
only want the simulator with the player stats".

NEEDS ONE NIGHTLY: precompute.MODEL_COLS now carries inning,
outs_when_up, on_1b / on_2b / on_3b (season frame only, dropped before
the per-player files, like inning_topbot). Until a nightly has run with
them the page says the simulator appears after the next nightly.

ONE GAME (engines/mlb_sim.simulate, numpy, 10k in ~0.9 s): each PA = the
batter vs the other side's starter (mlb_props.combine on the props
model's shrunk rates) until the starter's DRAWN batters-faced (his
starter_bf_dist) runs out, then a league-average pen; outcome 1B..OUT;
then the base-out transition DRAWN from the season's real PAs in that
state (state_rows / measure_transitions: 24 states x 7 outcomes ->
(after bases, runs, outs added); sparse cells borrow the same bases +
outcome over all outs). Runners keep order (_move: lead runners score
first; on an out the batter is out first). Runs credited to whoever
scores, RBI = runs on his PA (the site's RBI). No bottom 9th when home
leads, walk-offs, extras with the runner on 2nd, to 15, then a coin.
Gives: batters h / tb / hr / rbi / r / hrr / k / bb / s / d; starters k
/ outs / h / bb / er (runs while he's in); runs by inning (F5).

THE TEST (mlb_prop_precompute.build_sim, in build_prop_model's own try):
the last 30 days, walked forward exactly like the props test (counts
before the date; lineups and starters from the PAs): HH, HHH, TT (2+ TB),
HW, RW (HR + win), KW (starter Ks at floor(his expected)+0.5 + win),
HHopp. Marginals: the props boards' delivered chances (validation /
pitcher_validation curves); the win leg the simulator's own. Also a
runs check: simulated runs a team vs actual on 40 games — the
[verify] line prints both; on the synthetic season 4.43 / 4.62 vs 4.46.

PAGE (views/MLB_Sim.py, MLB nav after Model): confirmed lineup else last
game's (both nine needed), the game (runs, win %, total vs the posted
line, run line, first five), box score (hit / 2+ TB / HR / RBI / run
chances, H+R+RBI, K; starters' K, innings, runs), every batter over /
under (board's delivered chance; runs and H+R+RBI the simulator's own,
untested), the SGP builder (batters, starters' K / outs / hits / runs,
win, total, run line, F5 total and line), Bet Log, slip.

NIGHTLY VERIFY LINES: "MLB simulator: base-out transitions from N plate
appearances; runs per team simulated X vs actual Y; SGPs graded on N
games", "MLB SGP <kind> ...". ~2 minutes.

FILES: app/engines/mlb_sim.py, app/views/MLB_Sim.py,
tests/test_mlb_sim.py (NEW); mlb_prop_precompute.py, precompute.py,
app/app.py, app/views/Home.py (an Explore card — test_home wants a route),
HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NHL periods / NFL quarters, step 1: the one-time play-by-play backfills. 2026-10-22 (5)

**Suite 155, FAILING: none.** New tests/test_period_backfills.py (4
controls, red by exit code). Izzy (10-22): NHL and NFL period / quarter
lines WITH player props; MLB: the simulator with player stats.

TWO MANUAL WORKFLOWS, RUN ONCE EACH, then send the logs:
- "NHL prior periods" (nhl-periods-prior.yml -> nhl_periods_prior.py ->
  data/nhl/prior_periods.json): every 2025-26 regular-season summary ->
  engines/nhl_periods.parse: goals per period per team, team shots by
  period, each skater's [goals, assists, SOG] in P1 / P2 / P3 (OT out),
  the first goal. Goalies are dropped from a goal's participants (ESPN
  lists them). Refuses to write under 80% period lines or under 90% of
  skaters whose periods add up to their box-score goals.
- "NFL prior quarters" (nfl-quarters-prior.yml -> nfl_quarters_prior.py
  -> data/nfl/prior_quarters.json): every 2025 game's drives ->
  engines/nfl_quarters.parse. ESPN's NFL plays name players ONLY in the
  text, so box-score athletes are turned into the text's forms
  ('Amon-Ra St. Brown' -> 'A.St. Brown', 'Ja.Chase', suffix dropped) and
  found: pass -> passer first name, receiver first name after " to ";
  rush -> first name; TD on the play; No Play / two-point / sacks
  skipped; Q1-Q4 + OT slot. Each player's quarters CHECKED against his
  box line from the same summary; refuses under 80% rushing / receiving
  yards adding up. Logs print the play types and texts no name was found
  in — if it refuses, those lines say why.

NEXT: with those files, the NHL period / NFL quarter lines and per-period
player props (fit + test on last season, like NBA's 1Q points), and this
season's periods parsed nightly from the summaries the nightlies already
fetch. MLB simulator meanwhile (no backfill needed).

FILES: app/engines/nhl_periods.py, app/engines/nfl_quarters.py,
nhl_periods_prior.py, nfl_quarters_prior.py,
.github/workflows/nhl-periods-prior.yml, nfl-quarters-prior.yml,
tests/test_period_backfills.py (NEW); HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NFL Game Simulator: score, game script, QB-receiver yards together, TDs from points; SGPs graded by kind. 2026-10-22 (4)

**Suite 154, FAILING: none.** New tests/test_nfl_sim.py (6 controls, red
by exit code, listed in the test). NFL Simulator page headless on the
week-7 payload with the real sim block. Ships WITH the NHL simulator
(this zip carries every NHL file too; nhl_sim.py no longer imports
model_view, which pulls in streamlit). NEXT: NHL periods, NFL quarters,
MLB first 5.

ONE GAME (engines/nfl_sim.simulate): margin / total normal from the game
model -> team points; per team x = points / projected - 1 and script m =
(margin - projected) / sd. Each line = projection x (1 + e_score x +
e_script m), e MEASURED per stat on 2025 weeks 2-9 (volume-weighted least
squares): pass yds +0.53 / -0.15, rec yds +0.44 / -0.11, rush yds +0.10 /
+0.10 (ahead -> run). Yards: one residual per line, correlated by type at
the MEASURED residual correlations after the score: QB-receiver +0.27,
receiver-receiver 0.00, QB-rush -0.14, receiver-rush -0.04, back-back
+0.08 (Cholesky; shrunk if not positive definite); spread = the board's
cv less what the shocks gave; floored at 0 like the board. Counts NB with
the shocks. TDs: Poisson(team points x TDs per point), each passing at
QB pass_td / team expected TDs, handed out by td_exp split receiving /
rushing by targets vs carries; QB pass TDs = the passing ones.

FIRST TRY DROPPED (measured): the QB's yards as the SUM of his receivers'
— QB + top receiver priced x1.42 where real games ran ~x1.03 (a
receiver's 0.29 residual correlation, not the arithmetic of the sum).

THE TEST (2025 weeks 10-18, 137 games, + this season — grows nightly):
BEATS: a back's rushing yards + his team wins (z 2.7), a TD + his team
wins (z 2.2). THIN: QB + two receivers (z 0.7). FAILS: QB + top receiver,
both QBs over, QB + receiver TD, two teammates to score (n 120-270 each;
small — this season adds ~14 games a week). TDs in the test: anchored to
the market's implied points when 2025 has a line (95 of 272), else the
game model's projected points.

PAGE (views/NFL_Sim.py, NFL nav after Model): the game (score, win %,
total and spread vs the book's), box score by QB / backs / receivers,
every player over / under (the Prop Lab's delivered chance), the SGP
builder (players, team to win, totals, spreads), Bet Log, parlay slip.

NIGHTLY VERIFY LINES: "NFL simulator links", "NFL same-game parlays
graded on N games", "NFL SGP <kind> ...". ~20 s.

FILES: app/engines/nfl_sim.py, app/views/NFL_Sim.py,
tests/test_nfl_sim.py (NEW); nfl_precompute.py, app/app.py,
app/engines/nhl_sim.py, app/views/NHL_Sim.py, HANDOFF.md,
HANDOFF_ARCHIVE.md (+ the NHL simulator files)

---

---

## PICK UP HERE — NHL Game Simulator: shots, goals from shots, assists, OT; same-game parlays graded by kind. 2026-10-22 (3)

**Suite 153, FAILING: none.** New tests/test_nhl_sim.py (6 controls, red
by exit code, listed in the test). Simulator page headless on the 10-22
NHL slate (archive payload + the real sim block). NEXT: the NFL
simulator (Izzy: "start with the simulators first"), then NHL periods /
NFL quarters / MLB first 5.

ONE GAME (engines/nhl_sim.simulate, numpy, 10k in 0.12 s): each team's
shot environment Z (lognormal, variance 0.011 and home/away corr -0.14,
MEASURED on last season's team shots past the Poisson part); each
skater's SOG negative binomial at the board's size around mu x Z; HIS
goals Binomial(his shots, his goals-per-shot x Z^(e-1)), e = 0.32
measured (goals rise with shots, not one-for-one), scaled so the team
averages the GAME MODEL's goals (18 dressed skaters' rates add to more);
"someone else" for the rest; assists 0/1/2 per goal at 6/18/76%
(measured from team-game goal and assist totals: mean AND variance per
goal), from teammates other than the scorer by assist rate; tie -> OT,
home wins at the model's measured 0.686; saves = other side's shots -
its regulation goals.

FIRST TRY DROPPED (measured): a fixed team total shared among shooters
made two teammates' goals pull apart (lift 0.96 where real ones go
together) — it failed its test. Goals from his own shots: lift 1.00.

THE TEST (last season's final 60 days, 484 games, + this season — grows
nightly): the delivered chances multiplied vs x the lift. BEATS: 2
teammates with a point (z 3.4, lift 1.11), 3 with a point (z 4.0), a
point + his team wins (z 3.0). THIN: goal + his team wins (z 1.8), 4
point legs, 2 teammates over their shots lines. FAILS (no real link):
2 teammates to score, a point-getter from each side. sgp_support: a
beaten kind with 100+ graded can reach STRONG; anything else (unders,
totals, saves, 2+ points) stays THIN, and the page says why.

PAGE (views/NHL_Sim.py, NHL nav after Model): the game (average goals,
win %, OT %, puck line, total vs the book's), the box score (SOG range,
goal / point / 2+ / assist chances, starter's saves), every skater over
or under (delivered like the boards), the SGP builder (skaters, team to
win at the model's market-anchored chance, totals and puck lines at the
simulator's own, goalie saves), Bet Log and parlay slip.

NIGHTLY VERIFY LINES: "NHL simulator links", "NHL same-game parlays
graded on N games", "NHL SGP <kind> ... -> beats / thin / fails".
Runtime ~100 s (the walk-forward skater rows).

FILES: app/engines/nhl_sim.py, app/views/NHL_Sim.py,
tests/test_nhl_sim.py (NEW); nhl_precompute.py, app/app.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA learns this season: minutes pull, team minutes add to 240, ROLE / NEW TEAM flags, roster margin, nightly re-tune; a refresh on every page. 2026-10-22 (2)

**Suite 152, FAILING: none.** New tests/test_nba_upgrades.py (7 controls,
red by exit code, listed in the test) and tests/test_refresh_buttons.py
(1 control, red). Dry run of the nightly; Tonight, Props, Simulator,
First Basket, Trends, Next Man Up and the Bet Finder headless, plus 8
non-NBA pages with the new button. Ships with the 10-22 newcomers batch
below (Izzy uploaded nba_newcomers.zip but never unpacked it).

WHY (Izzy): "none of the teams will operate like last season ... the
site needs to recognize stuff like that and adapt." Every piece below
was measured on 2025-26 before it moved a number:

1. OLD-TEAM GAMES — NOT DISCOUNTED. 129 team changes last season (107 at
   the deadline). Cutting the old team's games in the long-run tracker or
   the shrink made it worse; cutting the 2-game window was thin (fit
   window fails, test z 2.3, pooled z 0.2). The 2-game half-life already
   moves his minutes within ~3 games. NEW TEAM is a flag, not a number.
2. THE MINUTES PULL (nm.DOWN_PULL, fitted 0.3): a drop below his
   long-run minutes is pulled 30% back (a rise is not). Drops held only
   ~40% over the next 10 games, rises ~52% (nm.role_check). Paired vs no
   pull on the unseen window: beats z 4.25; on traded players alone, z
   2.5. Scored on the SAME player-games (the pull lifts rows over 10 min).
3. TEAM MINUTES ADD UP (nc, piece 3): rotation (projected 10+, who
   plays) scaled by (220 / their sum)^0.5. Their sum ran 237 +/- 30. vs
   without, unseen: beats z 6.8. All 8 props tests improved (points Brier
   0.2364 -> 0.2338, PRA 0.2351 -> 0.2310). Tonight: why line says
   "team minutes ... scaled -6%". Backtest "who plays" = who played.
4. ROSTER MARGIN (engines/nba_roster): sum of tonight's projections,
   minutes to 240. Fit-window margin MAE 11.84 -> 11.45 at w 0.3; the
   unseen window THIN (z 0.4) -> weight 0, shown on Tonight as
   information ("Tonight's rosters say ..."). Totals did not help. The
   test window includes this season, so it is re-judged nightly; at
   "beats" the margin blends in (ngm.project mu=) and the Simulator
   follows.
5. ROLE ↑ / ↓: this season's minutes vs his opening-night projection,
   3+ minutes and 2 SE (sd 6.5 min/game), 3+ games. Flag only.
6. NIGHTLY RE-TUNE: champion = data/nba/settings.json (committed by the
   nightly, in the "Commit NFL projection log" step); challenger = the
   same grid on the 45 game-days before the newest 14; replaces only on
   "beats" there. Starts once this season has 21 game-days and 1,500
   player-games in the newest 14. Log: "[verify] NBA settings ...
   held / REPLACED"; Tonight shows "settings in use since ...". On last
   season's March as a fake season it replaced (k 600 -> 300, z 2.1).
   Leak, said here: a replaced set is fitted on days the props test also
   grades.

REFRESH: "⟳ Sync latest" under the header on every nav page except Live
(own Refresh), Bet Log, Home and the admin pages.

NIGHTLY VERIFY LINES TO READ: "NBA minutes pull 0.3 ... beats", "NBA
settings ...", "NBA role changes on 2025-26", "NBA team minutes add up:
... in the number: yes", "NBA roster margin: ... in the margin: weight",
"NBA rosters: N games with a roster margin; M players flagged".

FILES: nba_precompute.py, .github/workflows/nightly-data.yml,
app/engines/nba_model.py, nba_context.py, nba_roster.py (NEW),
nba_view.py, nfl_game_model.py, bet_finder.py; app/views/NBA.py,
NBA_Props.py, Bet_Finder.py, Results.py + the 18 pages with the new
button; tests/test_nba_upgrades.py, tests/test_refresh_buttons.py (NEW),
tests/test_nba.py; HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA newcomers (rookies, back from a lost season) on the site; the 10-21 slate graded. 2026-10-22

**Suite 150, FAILING: none.** test_nba +3 checks, control (side_props
without newcomer_rows — the bug) red by exit code. Dry run of the
nightly; Tonight and Props headless.

THE BUG (Izzy, 10-22: "players that came back from injury or got drafted
weren't on the roster"): side_props walked only the POOL (last season's
regular-season players + this season's), so a rookie, or a man who
missed all of 2025-26, did not exist on the site until his first
regular-season game — role_watch hid them too (sorted by minutes change,
None last, cut at 40). newcomer_rows: tonight's roster players missing
from the pool (no roster: this preseason's team) — 2+ preseason games ->
projected from them (nm.project_now on the preseason box scores), row
"new": True, the why says so; fewer -> g["<side>_no_data"], listed by
name under the team on Tonight. A NEW row is UNTESTED everywhere:
nv.chance forces it, bet_finder.support_at honours "_untested", Long
Shots skips it, the Bet Finder name carries "· NEW". Once he plays a
regular-season game he joins the pool and the tested model.

THE 10-21 SLATE, GRADED BY HAND (the nightly archive is public:
github.com/.../releases/download/nightly-data/statcast_data.tar.gz has
data/nba/games.json): 8 finals — model winners 4 of 7 (one 50/50), the
book's 6 of 8; margin MAE model 14.9 vs book 13.6 (last season's model
11.5); total MAE model 10.9 vs book 9.5; 2 of 8 finals outside the
model's 80% range (expected ~1.6). The weak point: team ratings carry
last season at 0.956 and know no offseason moves. NEXT NBA BUILD: team
projections from the sum of tonight's player projections (roster-aware,
context-adjusted) — test on last season vs the team-rating model first.

THE REPO IS PUBLIC (checked 10-22): the Bet Log must write to a PRIVATE
repo (BETLOG_REPO), never this one. Izzy told.

FILES: nba_precompute.py, app/engines/nba_view.py, app/engines/bet_finder.py,
app/views/Bet_Finder.py, app/views/NBA.py, tests/test_nba.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA finished for now: 1Q player points, Live tested, tests grow nightly, model vs book. 2026-10-21 (3)

**Suite 150, FAILING: none.** New tests/test_nba_quarters.py (4
controls, red by exit code: a game with no play-by-play read as 0; mu
ignoring his own first quarters; vs_book counting pushes; tested_nba
trusting every stat). test_nba_context wiring updated (season_data).
Dry run of the nightly offline; Props (1Q points), Bet Finder, Live (NBA,
halftime) and Tonight headless on its payload.

TESTS GROW NIGHTLY: nba_precompute builds season_data = last season's
players + this season's (merge_pool) and both seasons' finals. nc.fit(
season_data, model): fit window last season's, TEST window last season's
final 45 days + every game this season (n_this_season printed) — the
props verdicts, ladder and calibration curves now learn from this
season. First basket fit / book: prior + this season's play-by-play.

1Q PLAYER POINTS (engines/nba_quarters; stat "q1pts"; nm.PAGE_STATS):
mu = (1-W) x mu_pts x (C0 + C1 x min/36) + W x his last N first quarters.
MEASURED: share alone THIN (z 0.33); with W 0.4 of his last 20 BEATS his
own rate (z 2.47). C0 .22, C1 .05, size 2.84. Raw calls run overconfident
above 60% (0.74 called, 0.48 hit) — the delivered curve corrects it.
Joins model sizes / test ("@q1pts" curve); Props and Bet Finder offer it
only when fitted; trend games carry q1pts (his line).

LIVE, TESTED (nq.live_check -> model["live_check"]; lp.tested_nba):
points at the end of Q1 / Q2 / Q3 of every test game, the Live page's
chance of going over his line vs a naive read (his average x time left,
Poisson): 16,578 calls, BEATS z 6.4. Raw is badly overconfident at the
ends (97% called, 80% hit; 3% -> 13% — garbage-time rest and hot hands)
— the delivered curve is what the page prints. Points only (play-by-play
has points per quarter); rebounds / assists stay THIN; the page says so.

GAME MODEL VS BOOK (nba_precompute.vs_book -> game_model["vs_book"]):
this season's finished games with a recorded line, the model's P(over
the book's total) / P(home covers its spread; ESPN's spread is the
home side's) vs the book's 50/50, paired; pushes out. Tonight shows chips
from 30 games. Model weight stays 0 until it beats.

STILL TO WATCH (no build): offseason minutes (unmeasured), leaders'
overs, 2-leg points SGPs (z 1.95), first-team-to-score (thin).

FILES: app/engines/nba_quarters.py (new), app/engines/live_props.py,
app/engines/nba_context.py, app/engines/nba_model.py,
app/views/Bet_Finder.py, app/views/Live.py, app/views/NBA.py,
app/views/NBA_Props.py, nba_precompute.py, tests/test_nba_context.py,
tests/test_nba_quarters.py (new), HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA First Basket; first half / first quarter on the Simulator. 2026-10-21 (2)

**Suite 149, FAILING: none.** New tests/test_nba_first.py (3 controls,
red by exit code: pricing a game after adding it to the book; starters
ignoring the offseason gap; the first-team bet measured while its test
is thin). test_nba_sim +5 checks, control (half share of the predicted
total) red. Dry run of the nightly offline; First Basket and the
Simulator's half / quarter card headless on its payload.

THE BACKFILL RAN (nba-pbp-prior, 10-21): 1,235 of 1,235 games; quarter
lines, first field goal, first point, starters, quarter points in all;
tip in 1,233; 0 quarter lines off the final. First FG by a starter
100.0%; tip winner scored first 62.9%. Leaders: Queta / Murray / Edwards
15. data/nba/prior_pbp.json (1 MB) committed.

FIRST BASKET (engines/nba_first; views/NBA_First_Basket.py; NBA nav).
Walk-forward Book: tip records, who jumps for each team, last RECENT=5
starting fives, first FGs and starts per player. Five = most-started
in the last five games among tonight's available, filled by projected
minutes; across a 60-day gap the projected-minutes five (MEASURED: last
game's five picked April rest lineups — OKC without SGA / Holmgren;
recent-5 lifted the player test z 2.98 -> 3.88). Tip = jumper records
shrunk K_TIP to 50% (Bradley-Terry); team = tip x C + (1-tip)(1-C);
player = team x RHO x share (proj pts ^ G, blended LAMBDA with his own
first-basket rate shrunk K_HIST). Fitted on the fit window by log loss:
K_TIP 2 (grid edge), C 0.618, RHO 0.863, G 1.0, LAMBDA 0.5, K_HIST 60.
TEST (348 unseen games): player call 2.351 vs every-projected-starter-
equal 2.410 -> BEATS z 3.88; tip BEATS z 2.7; first team THIN z 0.9
(page caps it at THIN); scorer in our ten 91%. Calibration bins EDGES
-> delivered chance + support. Nightly: prices g["first_basket"] per
game; this season's play-by-play parsed from the summaries it already
fetches (cur_pbp) feeds the book.

HALVES / QUARTERS (nba_sim.quarter_links / periods / test_quarters):
measured on the fit window. WHO LEADS: the simulated game margin scaled
— P(leads at the half) = the game's own win chance. Two richer tries
LOST to that on unseen games (random per-team half share z -1.97;
fitted line + noise z -1.55). THE TOTAL: projected game total x the
share of the ACTUAL final scored in it (half 0.504, Q1 0.253) + measured
noise; fitting the share on the PREDICTED total (fit-window totals ran
4.6 high) sent halves 60% over on the test — fixed, now 51.6% / 53.1%
over at their middle lines (n 345). Simulator card: typical score, who
leads, total + range, over/under for a typed book total. Research, not
calls (the game model is untested against the book).

NEXT (Izzy's list): NHL periods / NFL quarters / MLB first five — each
its own backfill + test; then NHL / NFL simulators (links measured and
tested like NBA's).

FILES: app/engines/nba_first.py (new), app/views/NBA_First_Basket.py
(new), app/engines/nba_sim.py, app/views/NBA_Sim.py, app/app.py,
nba_precompute.py, tests/test_nba_first.py (new), tests/test_nba_sim.py,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — Simulator box score; NBA play-by-play backfill (first basket + quarters, step 1). 2026-10-21

**Suite 148, FAILING: none.** New tests/test_nba_pbp.py (3 controls, red
by exit code: a free throw as the first field goal; the tip team read
from the jump ball; the backfill writing on a shape change). test_nba_sim
+2 checks (box score; int16 stats).

Izzy's list (10-21): (1) the Simulator should show player stats; (2)
per-quarter stats in every eligible league; (3) a simulator where there
isn't one; (4) a First Basket page. Plan agreed in chat: (1) now; (4) and
NBA quarters/halves need data we don't have — the tip, the first field
goal and quarter scores live in play-by-play, last season's file has
none — so step 1 is a one-time backfill; NHL periods / NFL quarters / MLB
first 5 and simulators for NHL / NFL come after, each measured.

(1) NBA_Sim "The box score": per team, every player's typical (median)
and 10th-90th range for Pts / Reb / Ast / 3PM / PRA, team's top three per
stat bold, the players' sum beside the team's simulated score. 10,000
games stays: medians and ranges are steady to well under a point there
(the parlay already runs 500,000). Stats now int16 (a 10,000-game slate
4 MB, not 17), sim cache 16 -> 8 entries.

(4/2 step 1) engines/nba_pbp.parse: quarter lines per team (header
linescores), the tip (jumpers + the team of the first play after the
jump ball that names one), first FIELD GOAL (books settle "first basket"
on a field goal; a free throw is not one) and first point, starters
(nba_box), per-player points per quarter (OT left out). check(): quarter
lines add up to the final. nba_pbp_prior.py + nba-pbp-prior.yml (manual,
once): every 2025-26 final's summary -> data/nba/prior_pbp.json; refuses
to write under 80% parsed. SHAPE NOT YET SEEN FROM ESPN — the fixture is
the documented shape; the [verify] lines on the first run are the check.

NEXT: read the backfill's log; then First Basket (P(team scores first) =
tip x measured conversion; P(player | team) = his share, fitted on the
fit window, graded on the test window) and NBA 1Q / 1H team lines.

FILES: app/engines/nba_pbp.py (new), nba_pbp_prior.py (new),
.github/workflows/nba-pbp-prior.yml (new), app/engines/nba_sim.py,
app/views/NBA_Sim.py, tests/test_nba_pbp.py (new), tests/test_nba_sim.py,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA Long Shots: the ladder (30+ pts, 10+ reb, 5+ threes) graded on unseen games. 2026-10-20 (8)

**Suite 147, FAILING: none.** test_nba +2 controls (long_shots listing a
stat whose ladder has not beaten; nv.chance ignoring the ladder), red by
exit code; test_long_shots nav count 3 -> 4. Dry run of the nightly +
Long Shots (NBA) headless on its payload.

Izzy: "why is there no long shots for NBA?" — it was never wired, and it
could not be honestly: the props test grades each player at HIS line
(chances near 50%), and Long Shots lists only chances inside a graded
curve's range with 30+ calls (+300..+2000 = 4.8-25%).

nm.test_ladder: every test-window player-game graded at every rung of
nm.LADDER (pts 10..50 by 5, reb 4..16 by 2, ast 2..14 by 2, 3PM 1..7,
PRA 20..60 by 5), vs his own last-20 hit rate at that rung, bins
LADDER_EDGES (2-pt bins below 10%). Run on the context-adjusted rows in
nc.fit (ctx["ladder"] -> model["ladder"]); nm.fit keeps a plain one.
REAL 2025-26: pts z 13.5, reb 12.0, ast 14.4, 3PM 11.7, PRA 10.6 — all
BEAT. Long-shot bins well calibrated for pts / 3PM (8-9%: 0.090 called,
0.092 hit); raw reb / ast / PRA run high there (reb 8-9%: 0.090 vs
0.069) — the delivered curve corrects it. Caveat: n includes the many
0-1% rungs; the 2-25% bins hold 1,000-3,500 calls each.

nv.long_shots(games, model): rungs of stats whose ladder BEAT, as
long_shots.rows_from_markets markets ("35+ points"), delivered + support
through the ladder curve, Out players skipped, signals "~33 min · vs
OKC: pts -3% · teammate out". Long Shots page: SOURCES["NBA"]; NBA nav.
nv.chance: a line outside his own line's tested range now reads the
ladder curve when it beat — alt lines on Props / Bet Finder are measured
instead of capped as out of range.

LIVE AT HALFTIME (Izzy's screenshot, BOS @ DET 58-45 at the half: "Overtime
(or a clock the feed did not send)"): live_props.clock_min read only
"M:SS"; ESPN's NBA clock under a minute is "45.3" and at a break "0.0",
so every NBA quarter's last minute and halftime were unpriced. Now
seconds-only and "M:SS.s" read; remaining(..., detail) treats a
clockless break ("Halftime", "End of 3rd", "intermission") as the
period's end. Live's warning was NHL-only text on every sport — now per
sport (NOT_IN). test_live_props +3 checks, control (colon-only parse) red.

FILES: app/engines/nba_model.py, app/engines/nba_context.py,
app/engines/live_props.py, app/views/Live.py, tests/test_live_props.py,
app/engines/nba_view.py, app/views/Long_Shots.py, app/app.py,
nba_precompute.py, tests/test_nba.py, tests/test_long_shots.py,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — Same-game parlays graded by kind (2/3/4 legs, points/mixed); the test grows nightly. 2026-10-20 (7)

**Suite 147, FAILING: none.** test_nba_sim +3 controls, red by exit code
(a kind's verdict ignored; an under kept in range; the leg count ignored
with no combos test). Dry run of the nightly offline + the Simulator
page headless on its payload ("What has been graded" table rendered).

Izzy: "so none of them will give strong signals" -> build the way out.
nba_sim.test_combos: from every test game, the parlays people build —
2|pts (top-2 teammates; top scorer each side), 2|mixed (top scorer pts +
team's top rebounder reb), 3|pts (top-3 teammates), 3|mixed (pts + reb +
ast leaders), 4|pts (top-2 each side), 4|mixed (pts + reb leader each
side) — every leg an over at his own last-10 half-line, the delivered
chance per stat (that stat's curve), simulated at COMBO_SIMS = 20,000;
simulator (product x lift) vs multiplied, paired Brier per kind.
sgp_support(test, legs, combos): kind BEAT + all overs + 100+ graded ->
in range (STRONG allowed); beat with an under, or < 100 -> VALUE;
not beaten / never graded (5+ legs) -> THIN; sgp_guard() names which.

THE TEST GROWS: build(prior, model, pool, cur_finals) — the test window
is last season's final 45 days PLUS every game of this season (pool =
merge_pool, season_finals() converts this season's finals' shape). Links
stay fitted on last season. Checked with 6 re-dated days: +1,062
player-games, ~+58 per kind of pairs. Nightly sim step now ~47 s.

REAL 2025-26 (context model): no kind beats yet — 2|pts z 1.95 (the
closest), 3|pts 0.42, 4|pts 1.04, 2|mixed 0.35, 3|mixed -0.13, 4|mixed
0.78. The simulator moves the joint the right way in every pts kind
(3|pts: multiplied 11.6%, sim 12.8%, actual 13.3%), but the samples are
small. ALL kinds hit MORE than either predicts (4|mixed: 5.2% vs 8.2%) —
leaders' overs run 2-4 pts above their delivered chance on both windows.
A role shift (logit, per rank, fitted on the fit window) did NOT beat on
the test (pts z 0.1, reb -1.2, ast 1.9) — NOT shipped. Revisit with this
season's games.

FILES: app/engines/nba_sim.py, app/views/NBA_Sim.py, nba_precompute.py,
tests/test_nba_sim.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA context: tonight's opponent + teammates out; a proper fit score; opening night. 2026-10-20 (6)

**Suite 147, FAILING: none.** New tests/test_nba_context.py (5 controls,
red by exit code; the 5th first stayed GREEN — it checked the row's
ctx/why, not its mu; the check now asserts mu = base x opp x bump).
test_nba +1 control (offseason cut). Dry run of nba_precompute.main
offline on the real 2025-26 file (ESPN patched: one game, HOU @ OKC,
Amen Thompson Out) — every verify line below came from it; Tonight /
Props / Simulator / Trends / Next Man Up / Bet Log render headless on
that payload.

THE FIT SCORE WAS BIASED (found while fitting the context): nm._sse was
(mu - y)^2 / mu — its denominator grows with mu, so it rewards projecting
HIGH (on Poisson(10) it is minimised at 10.49). It called a teammate-out
redistribution that made every Brier WORSE a 10% improvement. Now
nm.deviance (Poisson deviance — minimised at the mean). Base refit with
it: HL 2, K 600, HL_LONG 120, K_LONG 100; every stat's Brier lower than
the chi fit (3PM z 2.06 -> 4.66). FIT_HL gained 1.

engines/nba_context — per stat, fit window, deviance; OFF unless better:
  OPPONENT (defense + pace): walk-forward factor per opponent (by
    position for 3s), (sum w*actual + K*m) / (sum w*proj + K*m), days
    half-life: pts hl120 k40, reb hl30 k100, ast hl30 k100, tpm hl120
    k100 by position. A day's games never see their own day.
  TEAMMATE OUT: rotation players (15+ min) who miss a team game leave
    ALPHA of their production to those who play, in proportion; weight
    0.5^(games already missed / HL) — teammates' own recent games carry a
    long absence already. pts a.3 hl2, reb a.3 hl2, ast a.45 hl.5, tpm
    a.2 hl.5. Trades are not absences.
TEST (unseen 45 days), context vs no context on the same lines: Points
z 8.5, Reb 2.4, Ast 4.3, 3PM 3.9, PRA 8.4, P+R 8.0, P+A 9.0, R+A 4.7 —
all BEAT. Vs his own rate: Points z 8.1 (was 4.9) ... R+A 9.5. The
top-scorer gap from entry (4) CLOSED: test window top-2 projected 20.18
vs actual 20.09 (was 19.14). The model's sizes / test / curves are the
context's (model["base_test"] keeps the plain one; model["context"] has
opp / mean / out / vs_base). Pages' captions read nv.in_the_number.

TONIGHT: nc.book_now walks last season + this one; nc.outs_now counts
this team's games since an Out player's last (cur + prior finals);
nc.apply_tonight sets row mu, row["ctx"], appends the why ("vs DET: pts
+4% · with X out: pts +3%"). Late scratches after the nightly are NOT
in it.

OPENING NIGHT (NOT MEASURED — the file has no offseason): with HL 2, a
star was projected off his last two April games (SGA 30.1 min). Running
.offseason(): across a 60+ day gap the recent window restarts from his
long-run averages at CARRY weight; project_now(today=) applies it before
a projection made across the gap. SGA 30.1 -> 33.2 (last season 33.3).
Also changes 2025-26 players back from 60+ day injuries (test numbers
moved in the third decimal).

SIMULATOR on the context model: links e pts 1.005 reb -0.26 ast 1.06 3PM
1.10; test 1,065 pairs z 1.7-2.0 across the last two fits — ON THE LINE
between THIN and BEATS; the nightly's verdict sets the SGP cap.
Nightly cost: base fit ~70 s, context ~35 s, sim ~25 s.

SGP LEGS (Izzy: "why 4?" — it was my pick, not a measurement): the
Simulator's builder takes up to nba_sim.SGP_MAX_LEGS = 8. Measured at
500,000 games: the link's noise is +/- 0.002 at 2 legs, 0.009 at 6,
0.017 at 8, 0.035 at 10. But the test grades two-leg pairs only and the
link grows with every leg (8 overs: x1.7, 6 HOU overs on the dry run:
x2.1) — so sgp_support(test, n_legs) caps 3+ legs at THIN (untested),
SGP_GUARD["thin_legs"] says why. test_nba_sim +1 control (n_legs
ignored). The Bet Finder's parlay slip never had a cap.

FILES: app/engines/nba_model.py, app/engines/nba_context.py (new),
app/engines/nba_sim.py, app/engines/nba_view.py, app/views/NBA.py,
app/views/NBA_Props.py, nba_precompute.py, tests/test_nba.py,
tests/test_nba_context.py (new), HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — Why 10,000 sims, and the parlay now runs 500,000. 2026-10-20 (5)

**Suite 146, FAILING: none.** test_nba_sim +2 controls, red by exit code
(joint_precise counting only the last chunk; simulating every player).

Izzy: "why 10,000? best simulator ever". MEASURED (one 4-leg SGP, 20
runs per size): the lift's run-to-run SD was 0.022 at 10k, 0.016 at
50k, 0.008 at 200k, 0.003 at 1M — at 10k the noise was as big as the
lift (+2%). The game numbers are fine at 10k (a 50% chance is +/- 0.5
pts); the parlay's link was not. Sim count is precision, not accuracy:
past the noise, more games add nothing — the model inside decides.

nba_sim.joint_precise: the parlay at SGP_SIMS = 500,000 games in
SGP_CHUNK = 100,000 chunks, simulating ONLY the leg players (a player's
draw needs the shared score and his own numbers, so the rest of the
roster changes nothing): 1.4 s, 62 MB peak here; cached per game + leg
set (_legs_run). Returns lift_se (from the all-hit count); the page says
"move together" / "pull apart" only when the lift is 2 SE from 1, else
"no real link". The game and player tables stay at 10,000.

NEXT, the real upgrades (each measured on the fit window, tested on the
unseen one, before shipping): tonight's opponent and pace in the props
(not in the number today); a teammate OUT moving minutes and usage
inside the sim (Next Man Up data already exists); then the top-scorer
gap (entry (4)).

FILES: app/engines/nba_sim.py, app/views/NBA_Sim.py, tests/test_nba_sim.py,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — Points model fixed (stars no longer shrunk to average); the Simulator passes; the Bet Log. 2026-10-20 (4)

**Suite 146, FAILING: none.** New tests/test_bet_log.py (4 controls, red
by exit code: minus price read like a plus price, open bets counted as
losses, a missing close scored 0, the save without [skip render] — the
last one first stayed GREEN because the replace hit the docstring's copy
of the words; redone on the code line). test_nba +1 control (project
ignoring k_long). test_nba_sim +1 control (sgp_support letting a beating
test be in range). Headless: Simulator -> log SGP -> Bet Log -> grade,
in session mode and against a fake GitHub store; slip logs a parlay and
a single.

WHY THE SIM WAS THIN (measured on the FIT window, then confirmed): not
the link. Real teammate points correlation 0.02; real "both over" lift
1.025 (fit) / 1.039 (test), +/- 0.07; the sim said 1.06. The gap was the
LEGS: a team's top-2 projected scorers went over their line 49-50% of
the time against 45% delivered — one-level shrinkage pulled every
scorer's per-minute rate toward his position group's.

THE FIX (engines/nba_model): two levels — recent rate (HL) shrunk by K
min toward HIS OWN long-run rate (HL_LONG), which is shrunk by K_LONG
min toward the league. Grid FIT_HL (2,3,5,10) x FIT_K (100,300,600,1200)
x FIT_HL_LONG (30,60,120) x FIT_K_LONG (100,300,1000), fit window only;
~63 s in the nightly. Real 2025-26: HL 3, K 600, HL_LONG 120, K_LONG 300.
Test window (unseen): Points THIN z0.8 -> BEATS z4.45; 3PM THIN -> BEATS
z2.06; PRA / P+R / P+A THIN -> BEATS (z 5.5-6.1); Reb 7.67, Ast 6.74,
R+A 8.3. Minutes MAE 5.11 vs 5.87 (was 5.39). walk / Running / project_now
take the two levels; params carry hl_long / k_long (absent = one level,
so an old payload still projects).

STILL OPEN: top-2 scorers still under-projected on the test window
(18.6 vs 20.0) — partly a test artifact (top-2 among players who PLAYED:
when a star sits, the next man is "top-2" and his usage jumps). Measure
a usage-share adjustment on the fit window before touching it.

SIMULATOR on the new model: links e pts 0.987 reb -0.276 ast 1.115 3PM
1.082; test 1,065 pairs, 0.1955 vs 0.1963, z 2.93 -> BEATS. sgp_support:
beats -> measured but in_range False -> at most VALUE (only two-man
points pairs were graded; STRONG on an SGP would claim more than that).
nba_sim.SGP_GUARD holds the page's two cap sentences.

BET LOG (engines/bet_log, engines/bet_log_ui, views/Bet_Log.py; in every
nav after Bet Finder; on Home): bets {id, placed, sport, kind single /
parlay / sgp, desc, legs, chance, price, stake, tier, result, close}.
Summary: record / profit / ROI; expected wins vs won; MODEL VS BOOK —
the same bets scored on squared error, our chance vs the break-even of
the price paid (mm.paired_verdict, shown from 30 graded bets); CLOSING
LINE in points of chance when a close is typed (missing = left out).
Logged from the parlay slip (parlay / sgp when all legs share a game /
single) and the Simulator. STORAGE: Render's disk is wiped per deploy,
so the log is data/bets/<user>.json written through GitHub's contents
API — env BETLOG_TOKEN (fine-grained token, this repo, Contents
read/write), optional BETLOG_REPO (a private repo, if this one is
public). Commit message "[skip render] [skip ci]". Stale sha -> reload,
merge, retry once. No token -> session only + download / upload.

SIMULATOR PAGE, READABILITY (Izzy's iPad screenshot): the "Typical
score" metric truncated to "BOS 108 – D..." and the book's total printed
as "<b>47%</b>" (st.caption shows tags as text). Now two team boxes (big
score, win %, scoring range; the favourite outlined), a "Typical result /
Total" line, the margin table shaded by share; players read Line /
Typical / Most nights / Over / Under / Lean (a side at 55%+, else
toss-up), <1% / >99% at the ends. test_nba_sim: no HTML in a caption
(control red).

FILES: app/engines/nba_model.py, app/engines/nba_sim.py,
app/engines/bet_log.py (new), app/engines/bet_log_ui.py (new),
app/views/Bet_Log.py (new), app/views/NBA_Sim.py, app/views/Bet_Finder.py,
app/views/Home.py, app/app.py, nba_precompute.py, tests/test_nba.py,
tests/test_nba_sim.py, tests/test_bet_log.py (new), HANDOFF.md,
HANDOFF_ARCHIVE.md

---

---

## PICK UP HERE — NBA Game Simulator: 10,000 games, same-game parlays priced together. 2026-10-20 (3)

**Suite 145, FAILING: none.** New tests/test_nba_sim.py with four negative
controls, each red by exit code: plain-Poisson draws (marginals), score
link removed (teammate lift), blowout minutes share removed (starters
sit), sgp_support treating every test as beating (the THIN cap). The
page rendered headless on the synthetic slate; SGP added to the slip.

Izzy: "Can we add a simulator?" ENGINE engines/nba_sim: each run draws a
margin and total from the game model (its fitted SDs), then every
player's stats: mean = his projection x minutes share for the game
script (close / comfortable / blowout, |margin| 10 / 20) x (1 + e x
shock) — points ride his team's score, the rest ride pace. The NB draw
is sized so each player ON HIS OWN keeps the props model's distribution
(test: worst gap 0.4 pts). The minutes share is normalised to average 1
over the simulated games: unnormalised, last season's bench bias (1.02-
1.05) moved bench means +3% and the sim no longer priced legs like the
props board. joint(): share of games where every leg hit; lift = joint /
product.

MEASURED ON 2025-26 (fit window, then the 45-day test window): e pts
0.969, reb -0.286, ast 1.11, 3PM 1.037; minutes share starter 1.037 /
0.967 / 0.877, bench 1.049 / 1.019 / 1.017. TEST: 1,065 same-game pairs
of top scorers (teammates and opponents), each leg's DELIVERED chance
(the points calibration curve), joint = product x sim lift vs plain
product: Brier 0.1929 vs 0.1934, z 1.86 -> THIN. Teammates: product
20.4%, sim 21.5%, actual 25.8% — right direction, under-corrected.
Opponents: 20.0 / 20.6 / 27.6. (On RAW legs it beat at z 4.9 — but the
raw points model is overconfident at the ends, 0.84 predicted vs 0.57
actual, so that was the curve's win, not the sim's.)

PAGE app/views/NBA_Sim.py (NBA nav: "Simulator"): pick a game -> win %,
typical score, total's middle 80%, margin buckets, P(over the book's
total) with the not-tested-against-the-book note; every player's 10th /
50th / 90th percentile for a stat, Over % coloured; SGP builder, 2-4
legs, each leg = nv.chance (delivered), joint = product x lift, fair
price, your price -> bf.judge with nba_sim.sgp_support(test): UNTESTED
-> capped at THIN until the test BEATS. Out players are not simulated.
Cached 15 min per game; seed from crc32 of the game, so stable.

NEXT: the sim under-corrects teammates (21.5 vs 25.8). Candidates to
measure, not guess: a shared player-level "hot night" shock, usage
redistribution when a teammate goes cold. Never tune it on the test
window.

FILES: app/engines/nba_sim.py (new), app/views/NBA_Sim.py (new),
nba_precompute.py, app/app.py, tests/test_nba_sim.py (new), HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NBA game model; colour on every measured NBA number. 2026-10-20 (2)

**Suite 144, FAILING: none.** test_nba gains a fourth negative control
(nba_game_model not attaching its projection) — red by exit code. Tonight
rendered headless with the game model on a simulated slate.

THE FIRST REAL NBA NIGHTLY (10-20): model fit in 6 s, HL 10 games, K 100
min. Test on the last 45 days of 2025-26 (6,754 player-games): Rebounds
BEATS (z 6.4), Assists BEATS (z 5.6), Reb+Ast BEATS (z 6.7); Points,
3PM, PRA, P+R, P+A THIN (z 0.8-1.6). Minutes MAE 5.39 vs season-average
5.89. 73 players projected, 5 held out, 1 Next Man Up board; role watch
40 (Julian Reese -24.9 min is real: 30.9 min over 13 late-2025 games).
Career feed: categories averages / totals / miscellaneous, labels
"2022-23" style — 73 fetched, 0 unreadable.

GAME MODEL (nba_precompute.nba_game_model): engines/nfl_game_model reused
as is — team ratings, normal margin / total with measured SDs, carryover
fitted. Offline on the real 2025-26 file: walk-forward 1,215 games, log
loss 0.600 vs coin 0.693 vs home-rate 0.689 (beats); margin MAE 11.54 vs
13.18 (beats); total MAE 15.34 vs 16.00 (beats). NO market history ->
model weight 0 on every game line (the market's own number prices game
bets on the Bet Finder, which now has NBA game lines). Payload
"game_model" (rates dropped); each slate game gets g["model"].

COLOUR (Izzy: "colour everything that requires measuring"): Tonight's
rotation cells coloured by the chance he clears HIS usual line
(mv.chance_css, legend under each game); verdict chips in TRUST_STYLE
colours, game-model chips added; win % chip coloured; a model-vs-book
total gap of 8+ reads "CHECK: the book likely knows why" (never a
"lean" — the model is not tested against the book); role watch Change
+/-4 coloured; Trends "Over %" coloured. Teams now stack (iPad width cut
the PRA column).

FILES: nba_precompute.py, app/views/NBA.py, app/views/NBA_Trends.py,
tests/test_nba.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NBA goes live: model, Tonight, Props, Trends, Next Man Up. 2026-10-20

**Suite 144 (+ test_nba), FAILING: none.** Three negative controls red by
exit code (listed in the test). Every NBA page, plus the Bet Finder,
Live and Milestone Watch on NBA, rendered headless on a simulated slate
(fitted model, a star out, preseason games) with no exceptions.

WHY: opening night 10-20; the NBA page was a coming-soon stub. Izzy: make
it special, preseason for reference, player trend charts, "create a gem".

DATA: nba_prior_season.py + MANUAL workflow nba-prior-season.yml (RUN
ONCE) -> data/nba/prior_season.json (2025-26 regular season, ~1,230
box scores; tuples [date, team, opp, min, pts, reb, ast, tpm, stl, blk,
tov]). engines/nba_box parses ESPN's summary by LABELS (MIN PTS REB AST
3PT STL BLK TO); did-not-play / zero minutes are not games.

MODEL (engines/nba_model.py): recency-weighted minutes x per-minute rate
shrunk to the position group's league rate by K minutes; combos = sums;
NB spread per stat by method of moments; last season carries at CARRY
0.5 across the offseason gap. HL (5/10/20/40) and K (0/30/100/300)
FITTED on the 45 days before the test window. TEST: last 45 days of
2025-26, line = his last-10 average at the half point, vs his own last-20
hit rate over it, paired verdict + "@stat" calibration (the NFL shape,
so curve_for / support_for / the guard read it unchanged). Simulated
season: all 8 stats beat. NOT in the number (said on the pages):
opponent, pace, a teammate out, rest.

NIGHTLY (nba_precompute.py, step in nightly-data.yml, archive expects
data/nba/games.json): slate (14-day lookahead), this season's box
scores (regular -> pool; PRESEASON -> reference only, never a rate),
fit + verify lines, roster + league injury list (Out never projected),
per-team props rows (min, mu, season / last-season lines, why, a
30-game + preseason TREND list tagged LAST / PRE / REG), Next Man Up
boards for 20+ min players OUT, WHAT IF boards for each team's top six,
the preseason role watch, milestones (NBA in engines/milestones with a
sport-aware REACH; ESPN "made-att" threes parsed).

PAGES (NBA nav: Tonight, Props, Player Trends, Next Man Up, Bet Finder,
Live, Milestone Watch, Results): NBA.py (game cards, injury chips,
projected rotations, Next Man Up teaser, role watch, model verdict
chips); NBA_Props.py (stat board, editable line from his last-10 half
point, chance delivered, your price -> guard, card + parlay slip, trend
chart); NBA_Trends.py (one player, all stats, charts with PRE toggle);
NBA_Next_Man_Up.py (the gem: OUT tonight + What If). engines/nba_view
is the one chance function for all of them. Bet Finder SOURCES["NBA"];
Live NBA (4 x 12, NB rest-of-game updated on what he has; untested ->
THIN); live injury check covers nba props. Switcher caption: NBA live.

FIRST RUNS: 1) "NBA prior season" workflow -> [verify] ~1,230 box
scores, scoring leader. 2) nightly -> "[verify] NBA model fit", one line
per stat (beats / thin / fails), minutes MAE, injuries, Next Man Up
boards, role watch, the career feed probe.

FILES: app/engines/nba_box.py, nba_model.py, nba_view.py,
app/views/NBA_Props.py, NBA_Trends.py, NBA_Next_Man_Up.py,
nba_prior_season.py, nba_precompute.py,
.github/workflows/nba-prior-season.yml, tests/test_nba.py (NEW);
app/views/NBA.py (rewritten), app/app.py, app/views/Bet_Finder.py,
app/views/Live.py, app/views/Milestones.py, app/views/Results.py,
app/engines/live_props.py, live_injuries.py, milestones.py,
espn_feed.py, slate_guard.py, app/styles/kc_theme.py,
.github/workflows/nightly-data.yml, tests/test_live_props.py,
tests/test_bet_finder.py, tests/test_milestones.py,
tests/test_nfl_nhl_wiring.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Parlay slip; the Live page's test on last season. 2026-10-18 (2)

**Suite 143 (+ test_parlay, test_live_check), FAILING: none.** Six
negative controls red by exit code (three per test). The slip rendered
headless on the Bet Finder (three legs, two same-game: THIN, linked).

WHY: Izzy bets parlays; every board judges singles, so he skipped legs
marked SKIP that may belong on a ticket (next to a strong leg, under a
boost) — and could not see a leg dragging a ticket down.

PARLAY (engines/parlay.py, NEW): joint = product of leg chances; payout =
the book's parlay price if typed, else the legs' product, boost on the
winnings; EV = joint * payout - 1; each leg's chance * decimal = carries
(> 1) / drags (< 1). Guard leg by leg: a CHECK leg -> CHECK; same-game
legs (game_id: the two abbreviations from any page's label) -> THIN
with the reason (the link is not priced); untested leg -> THIN; past
graded range -> VALUE. Ticket tiers by EV per $100: THIN < 10, VALUE
10-25, STRONG 25+ (display cuts). Stake = the single's Kelly rule on the
ticket. model_view.parlay_add_ui puts ANY typed leg (BET or SKIP) on
session_state["parlay"] from Bet Finder (props + game lines), Long
Shots and Live; the slip is judged at the bottom of the Bet Finder.
Izzy's 10-13 four-leg ticket: 1 in 356, +38,686 -> +9 per $100 (THIN),
Holmstrom carries +23%, Coyle / Hagens drag; a 25% boost -> STRONG.

LIVE TEST (nhl_live_check.py + MANUAL workflow nhl-live-check.yml, NEW):
last 90 days of 2025-26; pregame mu walk-forward (nhl_model.build on the
prior file alone, rates/probs/toi_scales — fitted 25,518 skater-games
from 2025-12-28 offline in 80 s); ESPN summaries' scoring plays by period
(plays[].scoringPlay or scoringPlays; scorer first when untyped;
shootout dropped); at the end of P1 / P2, live_props.nhl_chance vs a
naive read (his own season rate x time left), paired on squared error
per market (g1, g2, pt1, pt2, a1); calibration by checkpoint and by
score state. Refuses to write without scoring plays; prints the summary
probe. data/nhl/live_check.json -> live_props.tested(): a market that
BEAT gets its delivered chance + curve support (VALUE / STRONG possible
in range) for NHL Overs; everything else (Unders, shots, NFL) stays
UNTESTED. Game matched by the OPPONENT that night (traded players).

FILES: app/engines/parlay.py, nhl_live_check.py,
.github/workflows/nhl-live-check.yml, tests/test_parlay.py,
tests/test_live_check.py (NEW); app/engines/live_props.py,
app/engines/model_view.py, app/views/Bet_Finder.py,
app/views/Long_Shots.py, app/views/Live.py, HANDOFF.md,
HANDOFF_ARCHIVE.md (+ the 10-18 Live files, shipped together)

---

## PICK UP HERE — Live: player props over the rest of a game in progress. 2026-10-18

**Suite 141 (+ test_live_props), FAILING: none.** Three negative controls
red by exit code (listed in the test). Rendered headless on an NHL slate
with a faked live summary (2nd period, 10:00): Caufield 42% pregame ->
25.2% rest of game; a skater with a goal shows CASHED.

WHY: "I WANT TO LIVE BET MAKE IT POSSIBLE." Every board is pregame; a
mid-game price typed into the Bet Finder is judged against a full-game
chance and reads as a false VALUE.

ENGINE (engines/live_props.py, NEW, pure): remaining(sport, state,
period, clock) = fraction of regulation left (OT -> None, not priced).
rest_pmf: Poisson at m*f (goals, assists, points, TDs); NB counts with
the game rate's gamma UPDATED on what he already has (size r + have,
mean (r+have)/(r/m + 1 - f) * f — a hot start raises the rest); yards
normal, mean m*f, sd cv*m*sqrt(f). need = floor(line)+1 - have.
game_state / nhl_box / nfl_box read ESPN's live summary (header status,
boxscore groups via espn_feed.box_group_index).

PAGE (views/Live.py, NHL + NFL navs): games from load_slate_live /
load_week_live; ESPN summary re-read every 30 s (8 s timeout, both
hosts) + a Refresh button; stat / line / side; Has / Needs / Chance /
Worth it at / Your price; calls through bf.judge with
live_props.UNTESTED -> THIN at most (CHECK at a 10+ gap), Edge shown.

NOT IN THE NUMBER (on the page): score effects, an in-game injury, a
power play in progress. NEXT: test it — last season's NHL summaries
period by period (who had scored by the end of P1 / P2 vs the rest-of-
game chance) — and only then lift the THIN cap for what passes.

FILES: app/engines/live_props.py, app/views/Live.py,
tests/test_live_props.py (NEW); app/app.py, HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — MLB postseason: game logs, grading, trend windows. 2026-10-16

**Suite 140 (+ test_mlb_postseason_logs), FAILING: none.** Four negative
controls red by exit code (listed in the test).

WHY: Izzy, in the playoffs: "all of the data provided is for the last
game of regular season." The Stats API gameLog defaults to the REGULAR
season and every reader asked for it that way. Two consequences:
  1. Trend windows (2026 / L25 / L15 / L5, batters and pitchers) stopped
     at 09-27.
  2. GRADING: a postseason pick's date was never in the log, so
     calibration_pipeline closed it DID_NOT_PLAY at once — no postseason
     pick on Daily 13 / HR Edge / POTD / K Board ever counted.

FIX (engines/mlb_gamelog.py, NEW, pure): splits(get, url, group, season)
= regular log + postseason log (gameType "P", falling back to "F,D,L,W"),
every stats entry (trades), one row per gamePk, date order, "_post"
tag. A failed postseason read costs only postseason rows; a failed
regular read still raises (unknown != did-not-play). Used by
calibration_pipeline._mlb_line / _mlb_pitching_line (loaded by FILE
PATH — the pipeline has no app/ on sys.path), calibration._player_day_json
(its twin), batter_trends and pitcher_trends (opp label "(PS)").
reopen_postseason(record): ONE-TIME — MLB-board "dnp" picks dated >=
POSTSEASON_FROM (2026-09-28) are reopened once, stamped "ps_regraded",
so a genuine DNP is never reopened twice.

NOT CHANGED (rule 1): k_projection's own game-log reads (the K Board's
number) stay regular-season — adding October starts is a model change
and gets tested first. Statcast: pybaseball's query already asks for
PO; precompute now prints "[verify] Statcast postseason pitches in the
season pull: N" — if N is 0, the prop model's pitches stop at 09-27 too.

FIRST NIGHTLY: "Calibration: reopened N postseason pick(s)..." then the
board totals should rise; the Statcast line above.

FILES: app/engines/mlb_gamelog.py, tests/test_mlb_postseason_logs.py
(NEW); calibration_pipeline.py, app/engines/calibration.py,
app/engines/batter_trends.py, app/engines/pitcher_trends.py,
precompute.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — the live injury check; a starting-goalie probe. 2026-10-14 (3)

**Suite 139 (+ test_live_injuries), FAILING: none.** Three negative
controls red by exit code (listed in the test). Goal Edge and Long Shots
rendered headless with a simulated same-day scratch: the player left
both boards and the warning line named him.

WHY: the nightly reads injury tags once in the morning; scratches at
morning skate, NFL inactives and late downgrades landed after it. Izzy
wanted the models to know what they did not.

LIVE CHECK (engines/live_injuries.py, NEW): every NHL / NFL view now
loads through load_slate_live("nhl") / load_week_live() (all views but
Results). ESPN's league injury list is re-read at most every 10 min
(2 min after a failure; 6 s timeout per host, no retries — a page never
hangs on ESPN). Out / IR / Suspended NOW leaves props, skaters, goalie
props and goalies (an Out goalie no longer anchors likely_starter) and
NFL players; a new Questionable / Day-to-day is tagged. A deep copy —
the cached nightly slate is never mutated. render_note prints one line
(warning colour when someone was removed) on Goal Edge, Long Shots,
Bet Finder, POTD, NHL Model, TD Edge, NFL Projections, Milestones.
Tags never change a chance (rule 1).

NOT YET KNOWN: whether ESPN's NFL list carries game-day inactives as
"Out" — first Sunday will show it (names should appear in the warning).

GOALIE PROBE (nhl_precompute.goalie_probe, print only): after writing
games.json, prints any goalie/starter/probable key paths in ESPN's game
summary and in the NHL API gamecenter landing for the first unstarted
game. Read the "[verify] NHL goalie probe" lines; if a confirmed starter
exists, the next batch swaps likely_starter for it — and tests it first.

FILES: app/engines/live_injuries.py, tests/test_live_injuries.py (NEW);
nhl_precompute.py; every NHL/NFL view in app/views (imports +
load calls; render_note on the eight above), HANDOFF.md,
HANDOFF_ARCHIVE.md

---

## PICK UP HERE — the 10-14 nightly read; NHL career totals counted this season twice. 2026-10-14 (2)

**Suite 138, FAILING: none.** One new negative control, red by exit code
(test_milestones: is_current_season without the two-digit label).

THE 10-14 NIGHTLY (first run of the injury + milestone batch):
- NFL injuries: 490 roster tags, 800 on ESPN's league list; 23 players
  held out of the prop pool across 14 games. NHL: 19 roster tags, 131
  league-list tags; 4 slate skaters held out. Both sources answer.
- NFL careers: 360 fetched, 0 unreadable; labels "2023".."2026" — read
  right (Rodgers' prior 66,274 pass yds). 71 within reach, 16 reached.
- NHL careers: 400 fetched (the cap), 0 unreadable — but ESPN labels NHL
  seasons "26-27", not "2026-27". is_current_season missed it, so this
  season's row was counted as a past one and then added AGAIN from our
  box scores (Ovechkin prior GP 1,579 = 1,572 + this season's 7).
  FIX: the two-digit label is this season; milestones.FORMAT["nhl"] = 2
  makes PriorCareer start the NHL file over (the NFL file is kept). The
  next two nightlies refetch ~677 skaters at 400 a night; until then
  the NHL watch only lists players already refetched.
- NHL category for a defenseman is "defense", stat "games" (not
  gamesPlayed) — both already matched.

FILES: app/engines/milestones.py, milestone_log.py,
tests/test_milestones.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — who is actually playing (NHL + NFL injuries); the Milestone Watch. 2026-10-14

**Suite 138 (+ test_who_plays, test_milestones), FAILING: none.** Six
negative controls red by exit code (three per test, listed in each).
Milestones, Goal Edge and Long Shots rendered headless on an augmented
NHL slate (milestones, a day-to-day skater, a held-out list).

WHY: Izzy asked whether every player and injury report comes in. They
did not. NFL boards dropped only status == "Out" (an IR receiver who had
played kept his TD-board and Long Shots row); the NHL had NO injury
source — only Player of the Day skipped a skater who missed his team's
last game. MLB was already right (active-26 roster + transactions).
Then: "inform me when a player is close to a 300th goal" -> the watch.

WHO IS PLAYING (engines/availability.py, NEW — one reading for all):
- is_out: Out, any Reserve list (IR, LTIR, PUP, NFI), Suspended,
  Inactive. maybe_label: Questionable / Doubtful / Day-to-day / Probable.
  flag(row): the maybe label + "missed last game".
- NHL nightly: the roster's injury tag (_walk_roster now reads it into
  ROSTER_STATUS), else ESPN's league list (espn_feed.fetch_injury_list,
  both hosts; athlete id from the athlete or his link, else by name).
  apply_availability tags every skater; Out players leave the pool
  BEFORE the 18-skater cut; g[side_held_out] lists them. Rows carry
  "status"; Goal Edge has a Heads up column + the held-out caption;
  Long Shots prefixes the warning; POTD skips any tag; Bet Finder drops
  Out and marks the rest.
- NFL nightly: side_players reads roster tag, else the game's injury
  report (summary), else the league list, and drops Out BEFORE the role
  cap (a healthy WR takes the slot); held_out() lists who would have
  played. TD board / prop board / Bet Finder use av.is_out.
- NOT FIXED, stated: NFL inactives post ~90 min before kickoff, after
  the nightly; a skater scratched today shows as healthy until he misses
  a game (then the flag catches it).

MILESTONE WATCH (engines/milestones.py, milestone_log.py, views/
Milestones.py — all NEW; nav for MLB/NHL/NFL, Home card, Results card):
- career now = career BEFORE this season (ESPN common/v3 athletes/{id}/
  stats, per-season rows, this season's row excluded, a traded season's
  combined row read once) + this season from our own box scores. Prior
  careers in data/{nhl,nfl}/career_prior.json, fetched once per player
  per season (cap 400/night), committed by nightly-data.yml.
- Feed-shape guard: 20+ new players with >35% "no earlier season" = the
  shape changed; that night's fetch is NOT saved (PriorCareer.suspect).
- REACH (most needed in one game): 2 G / 2 A / 3 PTS, 400 pass yds,
  175 rush/rec yds, 4 pass TD, 3 TD, 12 rec; MLB 2 HR / 3 H / 4 RBI.
- Chance = bf.chance_at on the row's own pmf at need - 0.5 (delivered).
  Games-played marks show "if he plays".
- MLB: careers read live (stats API people bulk call, hitting career);
  game_type now on weather_engine games; postseason games never count
  (the page says so — every MLB game is postseason right now).
- Marks reached in the last 3 (NHL) / 8 (NFL) days -> payload
  "milestones_happened" -> Milestones page + Results.

FIRST NIGHTLY — read these lines:
  [verify] NHL injuries: N roster tags, N league-list tags ...; N held out
  [verify] NFL injuries / NFL held out of the prop pool
  [verify] NHL|NFL milestones: careers on file / fetched / unreadable;
      the career feed probe line (categories, names, last season labels).
  If the probe's season labels are not "2025-26"-style (NHL) or "2025"
  (NFL), is_current_season needs the real label; if categories are
  empty for everyone, the guard will refuse to save — both are the
  expected failure shapes, not silent ones.

FILES: app/engines/availability.py, app/engines/milestones.py,
milestone_log.py, app/views/Milestones.py, tests/test_who_plays.py,
tests/test_milestones.py (NEW); nhl_precompute.py, nfl_precompute.py,
app/engines/espn_feed.py, app/engines/edge_boards.py,
app/engines/nhl_model.py, app/engines/model_view.py,
app/engines/long_shots.py, app/engines/weather_engine.py,
app/views/NHL_Goal_Edge.py, app/views/Long_Shots.py,
app/views/Bet_Finder.py, app/views/NFL_TD_Edge.py, app/views/Results.py,
app/views/Home.py, app/app.py, .github/workflows/nightly-data.yml,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Long Shots page; the 10-11 NFL nightly read. 2026-10-11 (3)

**Suite 136 (+ test_long_shots), FAILING: none.** Three negative controls red by
exit code (listed in the test). Long Shots rendered headless for NHL
(60 rows, signals filled), NFL (TD rows); MLB is network (lineups) and is
wrapped per game, so a feed failure costs that game only.

THE 10-11 NIGHTLY (two-season NFL batch, confirmed):
- NFL prior box scores 272/272 parsed, 605 players, 95 with a recorded
  line; data/nfl/prior_logs.json committed.
- Prop test rows: 21,599 from 2025 + 5,199 from 2026 (was ~2,000 total).
- Defense strength: rush fitted 0.25 -> thin (z 0.06, n 1,023); rec 0.5
  -> thin (z 0.58, n 5,716); pass fitted 0.0 (n 231 to fit) -> all
  CONTEXT ONLY. The defense does not add on top of the model in NFL
  either; the guard (CHECK) stays the protection.
- All 12 NFL prop stats BEAT the player's own rate on 618-4,961 graded
  player-games each (passing yards n 618, was 92).

LONG SHOTS (engines/long_shots.py, views/Long_Shots.py; MLB nav, NHL +
NFL subpages, Home card): every player whose DELIVERED chance is in
+300..+2000 (1/21..1/4), only on TESTED markets with the raw call inside
its curve's graded range and >= STRONG_MIN_N calls in the band.
NHL: every nhl_model market; MLB: every mlb_props market (lineup or last
lineup); NFL: anytime TD (td curve). "Why it's live" signals for NHL:
ice time up (>= 5%), PP1, team goal env >= +5%, opposing goalie below the
league save rate. Price-range filter opens on +600..+2000. Typed prices
go through bet_finder.judge with the row's support (the one guard); BETs
land on the Bet Finder's session card.

FILES: app/engines/long_shots.py, app/views/Long_Shots.py,
tests/test_long_shots.py (NEW), app/app.py, app/views/Home.py,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NFL props tested on last season + this one; defense strength fitted. 2026-10-11 (2)

**Suite 135 (+ test_nfl_two_seasons), FAILING: none.** Three negative controls red
by exit code (one first came back GREEN: the null world never fitted a
strength above 0, so "adopt without the test" could not show; the fixture
now has fit weeks that suggest a strength and test weeks that do not).
NFL pages + Bet Finder rendered headless. This zip ALSO carries the
10-11 guard batch (bet_guard), which had not been pushed yet.

WHY: Izzy — "make NFL behave like MLB and NHL". NHL/MLB props are tested
on a full past season; the NFL test ran on this season's weeks only (92
QB games for passing yards), and its defense multipliers were all-or-
nothing (all three failed).

DATA: nfl_precompute.load_or_fetch_prior_logs — every 2025 box score
through THIS season's parser (parse_summary_final), finals in this
season's shape (week via PRIOR_WEEK1_TUESDAY 2025-09-02, abbrs from the
summary, recorded line from pickcenter, team boxes), fetched ONCE by the
nightly (~272 summaries) and committed as data/nfl/prior_logs.json
(nightly-data.yml commit step). Refuses to save under 90% parsed.

TEST (nfl_prop_check.run, prior=): walk_forward on 2025 AND 2026, rows now
8 fields (+ {strength: p} on STRENGTH_GRID 0/.25/.5/.75/1 for the
family's stats). split_rows: fit on 2025's first half of weeks; test on
2025's second half + all of 2026 (never a week the fit saw). fit_strength
per family (rush / rec / pass): lowest log loss on the fit block, then
paired vs strength 0 on the test block; in the number only on "beats".
Then the props are graded (verdicts + calibration) on BOTH seasons with
the adopted strengths — the curves the delivered chances and the guard
read are now built on thousands of rows, not hundreds.

PROJECTION: nfl_projection.project_player applies ratio ** strength
(league["matchup_strength"]; absent = 1.0, old behaviour). Why lines say
"in the number at 50% strength" or "context only".

READ IN THE NEXT NIGHTLY: "[verify] NFL prior box scores", "NFL prop
test rows {prior_rows, current_rows}", "NFL defense strength (fam)".

FILES (this batch): nfl_precompute.py, nfl_prop_check.py,
app/engines/nfl_projection.py, app/engines/model_view.py,
.github/workflows/nightly-data.yml, tests/test_nfl_two_seasons.py (NEW),
HANDOFF.md, HANDOFF_ARCHIVE.md — plus the guard batch's files.

---

## PICK UP HERE — the guard on every bet call: no false STRONG. 2026-10-11

**Suite 134 (+ test_bet_guard), FAILING: none.** Three negative controls red by
exit code (listed in the test). Every changed page rendered headless; the
Bet Finder replays Brissett UNDER 266.5 (-113/-113) as CHECK with the reason.

WHY: 10-11, DET @ ARI. Model ~200 pass yds for Brissett, book 266.5. The
Finder would have called UNDER 266.5 STRONG (78% vs 53% break-even). Izzy
leans on STRONG; a false one is the most expensive bug on the site.

THE GUARD (model_view.guarded_tier; every PROP call — _any_line_tool for
all sports, render_prop_value_tool, Bet Finder, Top Plays, NHL Goal Edge,
NHL POTD, NFL TD Edge, NFL Projections; game lines are market-anchored):
1. BOOK DISAGREES -> CHECK when our chance - the book's >= GAP_CHECK 0.10.
   MEASURED: 3,050 NHL + NFL 2025-26 game lines with model walk-forward and
   market both recorded; gaps 0-10 pts no difference (z 0.29/-0.73/-1.08),
   10-15 pts market right (z -2.52, n 314), 15+ market right (z -2.23,
   n 104). Transfer to props is the cautious side; re-measure on props
   once prop prices are recorded. Book's chance = de-vigged with the other
   side's price (Bet Finder "Other side" column, checker's optional box),
   else the price's break-even.
2. No graded curve -> at most THIN.
3. STRONG needs the raw call inside its curve's graded range with >= 30
   calls in the nearest band (STRONG_MIN_N); else VALUE. No curve attached
   -> STRONG capped at VALUE.
curve_for() now holds the curve choice delivered_over uses (unchanged).
TIER_STYLE gains "check" (amber). Stakes are shown only on BET tiers.

ALSO MEASURED (no code change, 2025 data in the repo): game script —
QB attempts vs the team's spread, 153 QB games with lines: -0.05 att per
point (se 0.09), yards +0.15 (se 0.79): NOT measurable. Defense pass yds
allowed (walk-forward, 369 QB games) does not carry into QB yards the way
a multiplier assumes (slope -0.54, se 0.13 — confounded, not usable). So
neither was put in the projection; the guard is the protection. NEXT:
record prop prices (needs a durable store the app can write) so the
model-vs-book test can run on props and GAP_CHECK be re-fitted for them.

FILES: app/engines/model_view.py, app/engines/bet_finder.py,
app/views/{Bet_Finder,Top_Plays,NHL_Goal_Edge,NHL_Player_Of_The_Day,
NFL_TD_Edge,NFL_Projections}.py, tests/test_bet_guard.py (NEW),
tests/test_bet_finder.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Bet Finder: type your book's prices, get BET or SKIP. 2026-10-09 (3)

**Suite 133 (+ test_bet_finder), FAILING: none.** Three negative controls red by
exit code (listed in the test). Bet Finder rendered headless on the NHL
archive: prices typed -> STRONG / VALUE / SKIP rows, stakes, the card;
NFL source renders; MLB source is network (lineups) and is wrapped so a
failed feed costs MLB, never the page.

FIRST, THE PP RESULT (10-09): prior_pp.json committed (47,229 of 47,229
skater-games). Run locally on it: PP-weighted ice time does NOT beat plain
ice time — sog thin z 1.16 (w 2.0), pts fails z -1.81 (w 1.5). Context
only; nothing changed. (The nightly that printed "0 skaters" had been
queued before the PP commit and checked out the older SHA.)

ALSO MEASURED 10-09 (no code): our g1 model vs "hot streak" hit rates on
2025-26 (16,955 games): beats last-5 (z 24.3), last-8 (z 18.2), last-20
(z 11.6). Players at 50%+ over their last 8 scored 29.4% next game; the
model said 30.3%.

WHY: Izzy, reading the boards: colour means LIKELY, and he could not tell
a good bet from a bad one. The rule is "book pays more than Worth it at";
this page applies it to a whole list at once.

ENGINE app/engines/bet_finder.py (pure, + model_view for delivered_over
/ edge_tier): chance_at (the DELIVERED chance, same as every board),
judge (BET iff edge > 0 on the printed grid, tiers THIN/VALUE/STRONG,
stake via value.assess), price_list, results, game_line_items (FINAL
chance at the posted line; no market -> left out), card_rows.

PAGE app/views/Bet_Finder.py: sport (defaults to the switcher's sport),
game, who (skaters/goalies, batters/starters, players), stat, line,
side; a 3-column data_editor (Player / Line / Your price — Line editable
for NFL, where lines differ by player); results table; game lines with
price inputs; "Tonight's card" in session state across sports, scaled
to the per-slate cap. In the MLB nav, NHL and NFL subpages, and a Home
explore card (test_home requires a route).

FILES: app/engines/bet_finder.py, app/views/Bet_Finder.py,
tests/test_bet_finder.py (NEW), app/app.py, app/views/Home.py,
HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — PP-weighted ice time: fitted, tested against plain ice time. 2026-10-09 (2)

**Suite 132 (+ test_nhl_pp_factor), FAILING: none.** Three negative controls red by
exit code (listed in the test). NHL pages rendered headless on the 10-06
archive: no exceptions.

FIRST, THE PROBE ANSWERED (10-09 nightly): ESPN's NHL box DOES carry
powerPlayTimeOnIce — 2,340 of 2,340 skater lines. Also evenStrength- and
shortHandedTimeOnIce (not used yet). First NHL Player of the Day: Mark
Scheifele 68.7%.

LAST SEASON'S PP MINUTES: nhl_prior_season.py --pp-only re-reads the
2025-26 box scores and writes ONLY data/nhl/prior_pp.json ({pid: {date:
minutes}}) — prior_season.json and everything fitted on it untouched; its
game rows stay six fields (every reader unpacks six). Manual workflow
"NHL prior PP minutes" (nhl-prior-pp.yml), run ONCE. A full prior-season
rebuild now writes both files. nhl_precompute.load_prior_pp lays the file
over the prior skaters as "pp"; pool_skaters carries pp from both seasons.

THE FACTOR (nhl_model.fit_pp, called inside fit_toi per family): weighted
minutes = TOI + (w - 1) x PP minutes; w = 1 IS today's ice-time ratio, so
the PP version nests it. w from PP_WEIGHTS and its strength fitted on the
train window, tested on the props window AGAINST THE ADOPTED PLAIN FACTOR;
in the chance only on "beats" (toi[fam]["pp"]["adopted"]). Needs
PP_MIN_COVERAGE 50% of fit rows with PP minutes, else a note.
MEASURED BEFORE SHIPPING: on the real 2025-26 file with RANDOM PP minutes
attached, both families FAIL (sog z -2.16, pts z -0.78) and the plain
alphas are unchanged (0.478 / 0.774) — the test does not invent an edge.
On a simulated season where PP minutes drive scoring it is adopted
(z >= 2). Cost: fit_toi went to ~3.5 min at full size.

PAGES: nhl_model.pp_note(toi) — one sentence, IN the chance / tested and
not / untested — on Goal Edge, NHL Model, Player of the Day; why lines
say "PP minutes weighted into his ice time" only when used.

AFTER THE WORKFLOW RUNS: read "[verify] NHL PP-weighted minutes (sog|pts)"
in the next nightly. Adopted -> the props validation, Top Plays, Goal
Edge, POTD all move with it automatically.

FILES: nhl_prior_season.py, nhl_precompute.py, app/engines/nhl_model.py,
app/views/{NHL_Goal_Edge,NHL_Model,NHL_Player_Of_The_Day}.py,
.github/workflows/nhl-prior-pp.yml (NEW), .github/workflows/nhl-prior-season.yml,
tests/test_nhl_pp_factor.py (NEW), HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — NHL: power-play minutes, 2+ goals, Player of the Day, the multi-goal check. 2026-10-09

**Suite 131 (+ test_nhl_pp_potd), FAILING: none.** Three negative controls red
by exit code (listed in the test). Goal Edge, NHL Player of the Day, NHL
Model, Top Plays and Results rendered headless against the 10-06 archive
both as-is (old games.json: no exceptions) and with the new fields added.

WHY: Izzy asked whether PP minutes are in the NHL model (they were not),
why nobody could see the night's multi-goal scorers coming, and for MLB's
Player of the Day structure in hockey.

POWER PLAY — CONTEXT ONLY. nhl_precompute.SKATER gains "pptoi" (ESPN's
PP TOI column under every spelling seen; ABSENT when the feed lacks it,
rule 6). The nightly prints the skater box columns it saw and how many
lines carried PP minutes: THAT IS THE PROBE — read it on the first run.
If ESPN has no PP column, the NHL's own API is the fallback (not built).
nhl_model.pp_units: PP1 = team's top 5 by last-5 PP minutes, PP2 next 5,
under 1.0 min none; {} when nobody has PP minutes (unknown, not zero).
Not in the number: prior_season.json has no PP minutes, so nothing to
test on yet. NEXT: once this season has ~60 days of PP lines, test a PP
factor walk-forward the way fit_toi was (adopt only on "beats").

2+ GOALS: ("g2", "Goal O1.5", "g", 2) added to MARKETS; Goals board
offers 1.5. Last season walk-forward: BEATS his own rate (z 4.86,
n 17,343). Calibration: calls of 10-19% (n 92) delivered 6.5% vs 11.5%
called — the delivered chance pulls the top of the list down to that.
Tried equal-count calibration bands for crowded markets (2+ goals has 98%
of calls under 10%); cross-fitted vs the 10-point bands: g2 thin (z 1.8),
pt2 thin, sog4 WORSE (z -2.4) -> not adopted, 10-point bands kept.

PLAYER OF THE DAY (edge_boards.nhl_player_of_the_day, views/
NHL_Player_Of_The_Day.py, NHL nav): 1+ point, gates = pt1 verdict beats,
20+ games both seasons, played his team's last game (nhl_model rows now
carry last_game / team_last_game). Ranked by DELIVERED chance; no matchup
nudges on top (already inside the chance — MLB nudges because its score
has none). Logged + graded nightly to data/top_plays/nhl_potd.json.

MULTI-GOAL WATCH + CHECK: top 10 by delivered 2+ goal chance logged to
nhl_multigoal.json (graded like Top Plays). nhl_multigoal_ranks.json keeps
each night's top-100 pre-game ranking; once every game of the night is
final, the two-goal scorers are recorded with their rank. Goal Edge shows
"X of Y were in our top 25; a random 25 would catch Z" — the yardstick.
Both new records are on the Results scorecard. nightly-data.yml commits
all three files.

FILES: nhl_precompute.py, app/engines/{nhl_model,edge_boards,scorecard}.py,
app/views/{NHL_Goal_Edge,NHL_Model,Results}.py, app/app.py,
app/views/NHL_Player_Of_The_Day.py + tests/test_nhl_pp_potd.py (NEW),
.github/workflows/nightly-data.yml, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — the Model Scorecard, and the NFL totals were already fixed. 2026-10-08

**Suite 130 (+ test_scorecard), FAILING: none.** Three negative controls red by
exit code (listed in tests/test_scorecard.py). Results page rendered
headless (streamlit AppTest) against the committed records: no exceptions.

WHY: Izzy asked that every model give its best possible performance. The
honest version of that is a record per model judged against the bar it
has to beat, checked every night, with a recent window that catches a
model that WAS good and stopped. That did not exist in one place.

THE NFL TOTALS 4-11 (looked into first, nothing changed): every graded
game bet so far (44 NFL, 23 NHL, 3 MLB) is formula "model-only", logged
10-03/10-04, i.e. BEFORE engines/market_blend went live. Rebuilt the blend
on 2025 (95 games with lines): total -> fails vs market (z -1.33),
moneyline thin, spread thin, w_used 0 everywhere. So today the final
chance IS the market's and no game bet clears the vig; the totals that
went 4-11 were the ones the 10-04 fix was built to stop. No over/under
lean either (8 over / 7 under). Rule 10: not retuned.

ENGINE: app/engines/scorecard.py (NEW, pure). Three kinds of record,
three targets (rule 9):
- pick boards (calibration.summary): vs the measured league rate.
- Top Plays (data/top_plays): vs the SUM of the delivered chances they
  printed (p_cal). Landing it = ON TARGET, which is the job.
- game bets (data/model_picks): market-anchored vs their logged chance;
  model-only = RETIRED, shown, never judged.
- boards graded vs their own printed number (K board, WNBA) = NO TARGET,
  never coloured. A 43% K board is not "bad": a Poisson count clears a
  non-integer mean less than half the time.
Verdict: MIN_N 30, |z| >= 2. SLIPPING also fires on the last 30 days
(>= 30 picks, z <= -2) — window anchored to the record's newest date.

PAGE: Results now opens with the scorecard (cards, not a table, so they
wrap on iPad; problems first). First real read: Daily 13, HR Edge, POTD
BEATING; NHL + MLB Top Plays ON TARGET; game bets NO PICKS YET.

NEXT (agreed order): NHL batch — PP-time probe (ESPN box score fields;
the free NHL API has PP TOI if ESPN does not), 2+ goals column + its
walk-forward verdict, NHL Player of the Day built like MLB's, and the
"where did tonight's multi-goal scorers rank" log. Then NFL Player of
the Week. The scorecard is how those get judged.

FILES: app/engines/scorecard.py, tests/test_scorecard.py (NEW),
app/views/Results.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — Goal Edge + Goalies to Target (NHL), TD Edge + Defenses to Target (NFL). 2026-10-06 (3)

**Suite 131 (+ test_edge_boards), FAILING: none.** Four negative controls
red by exit code (one first came back GREEN — the goalie fixture's game
goals agreed with the save-rate ranking, so it could not tell the two
apart; the fixture now makes them disagree). All four pages opened in a
real browser against the 10-06 nightly archive: no exceptions.

WHY: Izzy wanted hockey and football versions of HR Edge and Pitchers to
Target: one page that ranks the scoring chance, one that names who to
attack.

ENGINE: app/engines/edge_boards.py (NEW, pure). NOTHING NEW IS
ESTIMATED; it gathers what the nightly already fits and tests.
- nhl_goal_rows: every skater's Goal O0.5 from nhl_model through the g1
  calibration curve (the delivered chance, same as Top Plays), with exp
  G / SOG, ice time, goal environment, the goalie he SHOOTS AT and the
  DvP cards. No 0-100 composite: the ranked number has a graded record.
- likely_starter: most recent starts from the crease string; a TIE
  returns None (a split crease shows both names and their averaged save
  rate, never a guess).
- nhl_goalie_rows: ranked by HIS expected goals against = exp shots
  against x (1 - his shrunk save rate); the game model's team goals ride
  beside it as the cross-check. Saves are tested at TEAM level only, and
  the page says so.
- nfl_td_rows: projection_rows("Anytime TD") through the nightly NFL
  prop test's td calibration (nfl_prop_check), DvP td card, opponent TD
  and red-zone ranks.
- nfl_defense_rows: per position, the stat the defense allows MOST (of
  2-3), its rank and % vs league; sorted by SOFT count, then summed size.
  The page warns that max-of-three makes any defense look a bit softer.

PAGES (NEW): views/NHL_Goal_Edge.py, NHL_Goalies_To_Target.py,
NFL_TD_Edge.py, NFL_Defenses_To_Target.py: money columns first, chance
colours, price checker with the verdict box + matchup notices. Added to
SPORT_SUBPAGES in app.py (NHL: Goal Edge, Goalies to Target; NFL: TD
Edge, Defenses to Target).

FILES: app/engines/edge_boards.py, the four views, tests/test_edge_boards.py
(all NEW), app/app.py, HANDOFF.md, HANDOFF_ARCHIVE.md

---

## PICK UP HERE — money columns first on every model table (iPad width). 2026-10-06 (2)

**Suite 130 (+ test_money_columns_first), FAILING: none.** Three negative
controls red by exit code. NHL Model and Top Plays checked in a browser
at 1180px and 800px: every decision column visible without a swipe.

WHY: on the iPad the chance column and Defense vs pos sat off the right
edge, and the table would not scroll sideways for Izzy.

WHAT: model_view.lead_columns / prop_board_order (NEW) — one rule for
every model table: name, Pos, the line chances, Avg/Proj, Defense vs
pos, THEN GP / minutes / samples / team / status. Applied to
render_prop_board (MLB batters + starters, NHL skaters + goalies), the
NFL board (Low/Mid/High first), the game value table (Bet, Final, Price,
Fair, Edge, Tier, Stake, Trust, then Model/Market/Break-even/EV), Best
value tonight, Top Plays tonight (Player, Bet, Chance, Worth it at,
Matchup, Status, then Sport/Game) and Top Plays game bets. Reorder only:
nothing dropped, painters address columns by name, the value editor's
edits are keyed by row. Research boards untouched (own column groups).

NAMING NEAR-MISS: tests/test_column_order.py ALREADY EXISTS (Game Card
lineup order from the HR Score weights). The new test was first written
over it; restored from git — the new one is test_money_columns_first.py.

FILES: app/engines/model_view.py, app/views/Top_Plays.py,
tests/test_money_columns_first.py (NEW), HANDOFF.md

---

## PICK UP HERE — defense vs position on every sport, ice time in the NHL number, the NFL props graded, every chance DELIVERED, colour. 2026-10-06

**Suite 128 (+ test_defense_matchup), FAILING: none.** Nine negative
controls red by exit code (listed in the new test's docstring + the
calibration-ends control in test_top_plays). NHL Model, NFL Model, MLB
Model and Top Plays opened in a real browser from the 10-06 nightly
archive with the new NHL model block: no exceptions.

### WHY

Izzy: the boards "work" but give him the same obvious bet every night;
he wants to know WHY a play is suggested and whether the defense is
actually allowing it (this season AND last), a notice when a player
faces a soft/tough defense and the defense's rank vs his position, on
EVERY sport. No money for an odds feed — he checks his own book, so the
"your price" checker must be as accurate as it can be (no "STRONG" on a
-200 that is really a -350). And colour: plain black tables are hard to
read.

### MEASURED BEFORE BUILT (rule 1) — last season's NHL, walk-forward

| change | result on unseen games | in the number? |
|---|---|---|
| ice time (recent TOI / TOI the rate is built on)^alpha, shots | z 7.7, alpha 0.48, window 5 | YES |
| same, goals/assists/points | z 6.8, alpha 0.74, window 5 | YES |
| defense-vs-POSITION share on top of team shots/goals allowed | sog thin z 0.6, pts fails | NO — context |
| calibration past the curve's ends: carry the gap vs hold flat | better on 6/8 markets (z 2.1-8.4) | YES (all sports) |

The DvP result is the honest headline: a team's TOTAL shots allowed is
a stable trait (split-half 0.92) and the shots model already has it;
WHICH position gets them adds nothing measurable. It is still shown
(rank, tier, notice) because Izzy asked whether the defense allows it —
and the page says it is context.

### ENGINES

- **engines/defense_matchup.py (NEW, pure, all sports).** Rows (season,
  defense, game, group, stats) -> per defense x group x stat: this
  season / last / blended per game, ranks (1 = allows the MOST), quartile
  tier (soft/neutral/tough — a presentation cut, said so), split-half
  reliability ("is this matchup real?"), cards, one-sentence notices,
  badges ("SOFT · 3rd-most", "TOUGH · 2nd-fewest"). Season weight: the
  direct last->this fit is unidentified on two games a team (measured
  10-06: C 0.0, W 1.0 the same night), so a REFERENCE weight fitted on
  last season's first half -> second half is used until this season's
  likelihood prefers the direct fit by an LR test (1.92, scaled by the
  measured quasi-Poisson dispersion — yards are not counts). No
  games-played cutoff anywhere. MLB: mlb_starter_table / cards (the
  "defense" is the starter, per PA, at the props' fitted pitcher weight)
  and mlb_lineup_card (tonight's nine vs this season's team lineups).
- **nhl_model.** fit_toi (fit on the 60 days before the props window,
  tested on it; alpha 0 unless "beats"); validate_props now uses the
  adopted ice time so badges/calibration test the page's model;
  validate_dvp; DvP table; rows carry rate, ice, dvp cards, why.
  BUG FIXED: pool_skaters took EXHIBITION lines into every rate (the
  live dict holds preseason games parsed as a parser check) — now
  regular_ids only. ~2 min added to the nightly (fit_toi).
- **nfl_prop_check.py (NEW).** DvP from box scores with ROSTER
  positions (all 32 rosters read; box scores carry none; unknown -> ALL
  only). Last season's player-game lines parsed once ->
  data/nfl/prior_dvp.json (committed by the NFL step; written beside
  PRIOR_PLAYERS_PATH so tests stay sandboxed). THE NFL PROPS ARE NO
  LONGER UNTESTED: week-by-week walk-forward, line = floor(his average to
  date)+0.5, vs his own hit rate -> verdict + calibration per stat. Each
  defense multiplier family (rush/rec/pass) tested on vs off; only
  "beats" stays in (league["matchup_in_number"], read by
  nfl_projection.project_player; absent = all on, old files unchanged).
- **mlb_prop_precompute.** starter_allowed + team_batting in
  prop_model.json (batting team of the away side read from its batters'
  home games — never guessed). home_team rides into plate_appearances.
- **nfl_prop_odds** now owns STATS + stat_pmf (moved from model_view so
  the nightly prices exactly what the page prices); a zero/unmeasured
  yards cv returns no distribution instead of crashing.
- **top_plays_board.calibrate**: gap carried past the ends (the old flat
  top made Matthews 89% and Eichel 84.5% the same 84.4%).

### PAGES

- **Every prop board (model_view.render_prop_board, NFL board, Top
  Plays):** cells coloured by an ABSOLUTE chance band (80+ cyan, 65-79
  gold, 50-64 teal, 35-49 violet, under 35 faint — legend printed under
  each board, colour only), "Defense vs pos" column coloured by tier.
  Cells show the DELIVERED chance where a curve exists.
- **The checker** judges your price on the delivered chance
  (delivered_over: exact line's curve, else nearest tested line, else
  NFL "@stat" curve, else raw — and says which), answers in a coloured
  panel (STRONG / VALUE / THIN / NO VALUE), and under it prints the
  matchup notice and the WHY line for that player.
- NHL table adds TOI recent / TOI norm (window from the fit, rule 9).
- Top Plays logs `why`, `matchup`, `matchup_tier` with each play;
  Status green/red; the record's Delivered green at/above promised.

### FIRST RUNS — read these lines

    [verify] NHL ice time (sog): window 5 fitted alpha ~0.48 -> IN THE NUMBER (beats, z~7.7)
    [verify] NHL defense-vs-position (sog): thin ... -> context only
    [verify] NHL DvP table: 32 defenses; SOG to C league ~9.6 weight .. reliability ~0.63
    [verify] NFL prior defense lines: 272/272 box scores parsed      (first night only)
    [verify] NFL defense-vs-position: 32 defenses, N rostered positions, N 2025 lines
    [verify] NFL defense multiplier (rush|rec|pass): .. -> IN THE NUMBER | context only
    [verify] NFL prop rush_yds n=.. model .. vs his-own-rate .. -> beats|thin|fails
    [verify] matchup tables: N starters ranked; 30 team batting lines   (MLB)

### OPEN

- NFL walk-forward uses this season's weeks only (2025 has no per-week
  logs on disk); its sample grows weekly. Do not retune on a bad week
  (rule 10).
- MLB position split (platoon by batter hand) is still not in the
  number; the starter card is vs all batters.

### FILES, 2026-10-06

    app/engines/defense_matchup.py, nfl_prop_check.py, tests/test_defense_matchup.py   NEW
    app/engines/{nhl_model,model_view,nfl_projection,nfl_prop_odds,top_plays_board}.py
    app/views/{NHL_Model,NFL_Model,MLB_Model,GameCard,Top_Plays}.py
    nhl_precompute.py, nfl_precompute.py, mlb_prop_precompute.py, top_plays_log.py
    .github/workflows/nightly-data.yml (commit data/nfl/prior_dvp.json)
    tests/{test_top_plays,test_nfl_pipeline}.py

---

## PICK UP HERE — last season in every model, NFL props on the Model page, Top Plays with a record. 2026-10-04 (2)

**Suite 127, FAILING: none.** Twelve negative controls red by exit code;
the whole suite green on Python 3.11 too. NFL Model and Top Plays looked
at in a real browser from fixtures.

### WHY

Izzy: four weeks of NFL and one season of MLB is too little to judge a
player on — use last season; the NFL Model page had no player props; and
he wants a page he can hand his friends where everything shown is as
reliable as it can honestly be. Profit first, most likely outcomes up
front.

### LAST SEASON, AT A FITTED WEIGHT (model_math.fit_prior_weight)

    rate = (this season + w x last season + league x s) / (n + w x n_ly + s)

w is fitted by maximum likelihood of THIS season's totals predicted from
LAST season's alone, on everyone in both seasons. A last season shuffled
across players earns ~0 (asserted, live control in the test); a skill
that persists earns most of 1.

- **MLB game model**: 2025 finals via statsapi -> game_model.build's
  walk-forward-fitted team carryover (it existed; MLB never passed a
  prior). Starters: 2025 runs/outs at weights fitted on starters in both
  (mlb_model_precompute.fit_starter_prior_weight); a starter with only a
  2025 line now gets a layer. Validation, blend and page all use it.
- **MLB props**: 2025 per-player outcome counts from statsapi SEASON
  stats (one call each for hitting and pitching — not a second Statcast
  pull) + each 2025 starter's batters-faced. Weights per batter /
  pitcher / depth fitted in mlb_prop_precompute.fit_prior_weights; the
  walk-forward folds them in so the verdicts test the model the page uses.
  A line missing doubles/triples is left out, not split by a guess;
  traded players keep their largest line.
- **NFL player props**: every 2025 box score (272 summaries, the SAME
  parser) -> data/nfl/prior_players.json, raw totals per player
  (player_summaries now emits `tot`). Seven families with their own
  weights (shares, catch rate, ypc, ypt, TD per touch, QB rates, ypa —
  yardage via a quasi-Poisson likelihood). merge_prior recomputes every
  rate from weighted SUMS and flags a player who changed teams.
- **NHL** already did this (skaters pooled, team carryover) — unchanged.

Files written ONCE, the first night missing, committed by the nightly:
data/mlb/prior_season.json (Commit MLB game model), data/nfl/
prior_players.json (Commit NFL projection log). Under a near-complete
season they are refused, never saved partial.

### NFL PLAYER PROPS ON THE MODEL PAGE (model_view.render_nfl_props)

Under each game: pick a stat (passing yds/att/completions/TDs/INTs,
rushing yds, carries, receiving yds, receptions, targets, rush+rec,
TDs) -> every player's projection and a Low/Mid/High ladder of over
chances, then any line at your price. Yards are the measured-cv normal
discretised to whole yards (64.5 = P(65+), same as p_over). Out players
are left off; Questionable/Doubtful printed. UNTESTED badge — NFL prop
chances are not graded yet, so they never reach Top Plays.

### TOP PLAYS (views/Top_Plays.py, engines/top_plays_board.py, top_plays_log.py)

- **Props**: only lines whose market BEAT the player's own rate out of
  sample; probability CALIBRATED through that market's own walk-forward
  curve (PAV-monotone, linear between bins, flat past the ends) — the
  page shows what calls like it DELIVERED, not what the model claimed.
  One play per player; TB O0.5 never beside Hits O0.5. SHOW_N = 10 is a
  presentation choice. "Worth it at X or better" = fair price at the
  calibrated chance.
- **Logged before, graded after**: data/top_plays/mlb.json (slate-picks:
  grade then log, statsapi boxscore; batter lines from batting, starter
  plays from the STARTER's pitching line only, walks incl. HBP as the
  model counts them) and nhl.json (nhl_precompute, graded from the finals
  it already parsed). DNP -> void. The page leads with PROMISED vs
  DELIVERED overall and by band.
- **Game bets**: value at the posted price on the Final chance, ONLY in
  markets whose blend verdict is "beats" — empty until Market history has
  run and a market proves itself, and the page says why.

### ALSO

MLB walks markets relabelled "Walks+HBP" (rule 9: the model's walk
outcome includes HBP; books' walk props do not). edge_tier: +0.0 on the
printed grid is "none" — a price box at the fair price read THIN.

### FIRST RUNS

Nightly (writes both prior files) -> the next slate-picks run logs MLB
plays; the nightly logs NHL plays. Read:

    [verify] MLB 2025 prior season: ~2430 finals; N starters, N batters / N pitchers
    [verify] team carryover from 2025: ..   [verify] starter last-season weight: {..}
    [verify] last-season weights {'batter': .., 'pitcher': .., 'bf': ..}
    [verify] NFL prior players: 272/272 box scores ..; NFL last-season weights {..}
    [verify] top plays mlb: N candidate props, N selected, N new logged
    [verify] NHL top plays: graded N, voided N; N selected, N new logged

### FILES, 2026-10-04 (2)

    app/engines/top_plays_board.py, app/views/Top_Plays.py, top_plays_log.py   NEW
    tests/test_prior_season.py, tests/test_top_plays.py                         NEW
    app/engines/{model_math,mlb_game_model,mlb_props,model_view}.py
    app/views/{NFL_Model}.py, app/app.py (Top Plays in MLB/NFL/NHL navs)
    mlb_model_precompute.py, mlb_prop_precompute.py, nfl_precompute.py, nhl_precompute.py
    .github/workflows/{nightly-data,slate-picks}.yml
    tests/{test_game_model,test_mlb_props,test_nfl_pipeline,test_nhl_model,test_nhl_pipeline}.py
    HANDOFF.md, HANDOFF_ARCHIVE.md (09-27 projections entry rotated out)

---

## PICK UP HERE — every bet is priced on the market first, and there are far more props. 2026-10-04

**Suite 124, FAILING: none.** Fourteen negative controls red by exit code.
Python 3.11 venv (Render's runtime) runs the whole suite green too.
Pages looked at in a real browser against the site theme (NHL Model and
NFL Model from fixtures, the MLB prop board from the simulated season).

### WHY: THE FORMULA WAS PRICING THE MODEL AS IF IT WERE THE TRUTH

The first weekend of logged picks said so. NFL: **44 "value" bets out of
16 games**, edges up to 22 points — Colts-Commanders Over 46.5 at 75% on
a model whose total TIES the league average (MAE 10.96 vs 10.97). NHL
10-03: nine moneyline picks, mostly +170 to +230 dogs, 3-6. Every edge
was model % minus break-even, so whenever the model (team rates, plus
the MLB starter) disagreed with a market that also knows QBs, goalies,
injuries and weather, the page called the model right. Staking made it
worse: nearly every one of those 44 hit the 2% cap — about 88% of the
bankroll on one Sunday — and many were the same bet twice (ML + spread).

### THE FORMULA (engines/market_blend.py)

    logit(Final) = w * logit(model) + (1 - w) * logit(market no-vig)

w is the MODEL'S WEIGHT, fitted by maximum likelihood on past games that
have both a walk-forward model prediction and a recorded line, one per
market (moneyline / total / spread-run line-puck line). It is scored
CROSS-FITTED (fit on one half, score the other) against the market alone
with paired_verdict, and the model gets its say ONLY on "beats". "thin"
is NOT proof — on a simulated season where the market knew every true
strength, a noisy model still came out thin with w = 0.31 — so thin and
fails both price at the market. Badges: BEATS MARKET / NOT PROVEN YET /
MARKET WINS / UNTESTED. Every edge, tier, stake, logged pick and the
best-value strip use Final. No market line -> no Final -> no edge
claimed (the model is still shown).

A total with no over/under prices reads as 50% at its own line (that is
what a total line means); `priced` is recorded and the nightly prints
the share. The spread's sign is checked against BOTH `details` and the
moneyline (market_blend.home_spread) — either disagreeing means no
spread is priced.

**Until the Market history workflow runs, Final IS the market** — the
pages say so, and value can only come from a better price at the
reader's book than the posted one.

### THE HISTORY IT IS FITTED ON (market_history.py, NEW manual workflow)

`Market history` (Actions -> Run workflow) walks ESPN for NFL 2025, NHL
2025-26 and MLB 2026 regular season and writes data/market_lines/
{nfl_2025, nhl_2025-26, mlb_2026}.json — the scoreboard event's odds,
else the summary's pickcenter. ONLY writer of data/market_lines/.
Doubleheaders under one key are dropped, never guessed. The file says
"recorded line", not "closing line" — ESPN promises nothing more.
This season's NFL/NHL lines ride on the nightly's own finals rows
(`odds` via espn_feed.recorded_line), never a second fetch.

### STAKING

One bet per game SIDE: moneyline and spread on the same team are one
opinion (model_picks.GROUP) — value_bets keeps the higher-EV one, the
log's first-writer-wins key is (game, group). New "Max per slate"
setting (default 10%, a bettor preference like the per-bet cap): the
best-value strip scales every stake down together past it.
Results splits the record: "Market-anchored (from 10-04)" vs "Model only
(before 10-04)" — the new formula is judged on its own picks.

### MORE RESEARCH (all from distributions the models already had)

- **MLB batters** — 15 tested lines: hits 0.5/1.5/2.5, TB 0.5-3.5, HR,
  K 0.5/1.5, walks, singles, doubles, RBI 0.5/1.5. RBI = runs scoring on
  his PA (post_bat_score - bat_score), from a league table P(RBI | outcome,
  lineup slot) the nightly MEASURES — reads a touch high vs official RBI
  (errors, DPs); said under the table. No score columns -> no RBI market.
- **MLB starters** (mlb_props.project_pitcher) — K 3.5-6.5, hits allowed
  4.5/5.5, walks 1.5, HR 0.5: each slot of tonight's lineup against him,
  PA by PA, for his own (shrunk) batters-faced. Walk-forward vs his own
  rate (mlb_prop_precompute.validate_pitchers). BF is taken as
  independent of how the game goes (an early hook is not modelled) —
  stated on the page.
- **NHL** — skaters any line (SOG to 4.5, points 1.5 added) from stored
  means (nhl_model.skater_pmfs); **goalie saves** (shots NB at a measured
  size x his save rate shrunk by a fitted beta prior, last season + this),
  tested at TEAM level on last season (validate_saves). Both of a team's
  goalies are priced — who starts is not known until morning skate.
- **Team totals, alt spreads, alt totals** for all three sports
  (engines/alt_lines.py) — NFL one-side SD DERIVED from the measured
  margin/total SDs. Model only: no posted price exists to anchor them.
- **NFL QB** — completions, passing TDs, interceptions (his per-attempt
  rate shrunk by a FITTED beta prior, nfl_precompute.qb_rate_priors) and
  2+ TDs (the anytime Poisson read at two).
- **Prop board** (model_view.render_prop_board): pick a stat, every
  tested line in the table, and "check any line at your price" — line
  defaults to the one nearest 50% for that player, price defaults to the
  model's fair price so nothing reads as value until a real price is
  typed. Optional other-side price shows the book's own no-vig chance.

### RULES THIS BATCH ADDS

11, 12 and 13 in STANDING RULES above.

### FOR THE FIRST LOGS

    [verify] MLB moneyline: n=.. market LL .. vs blend (cross-fitted) .. -> beats|thin|fails
    [verify] NHL/NFL market coverage {... with_line ..}
    [verify] Hits O0.5 .. RBI O0.5 ..   [verify] K O4.5 .. (starters)
    [verify] Saves O24.5 (team level) ..   [verify] save prior ..
    [verify] RBI table measured: yes; slot 4 HR drives in 1/2/3/4: [..]

### FILES, 2026-10-04

    app/engines/market_blend.py, app/engines/alt_lines.py, market_history.py   NEW
    .github/workflows/market-history.yml                                         NEW
    tests/test_market_blend.py, tests/test_more_props.py                         NEW
    app/engines/{model_math,game_model,mlb_game_model,nfl_game_model,nhl_model,
                 model_picks,model_view,mlb_props,espn_feed,nfl_projection,
                 nfl_prop_odds}.py
    app/views/{MLB_Model,NHL_Model,NFL_Model,GameCard,Results,NFL_Projections}.py
    mlb_model_precompute.py, mlb_prop_precompute.py, nhl_precompute.py,
    nfl_precompute.py, nfl_projection_probe.py
    tests/test_value_picks.py, tests/test_mlb_props.py
    HANDOFF.md, HANDOFF_ARCHIVE.md (09-15 entry rotated out)

---

## PICK UP HERE — colour that says what to do, badges that say what to trust. 2026-10-03 (9)

**Suite 122, FAILING: none.** Six negative controls red by exit code.
Looked at in a real browser (Playwright screenshots of NFL/NHL Model
with the site theme) — that pass caught two things no test would:
steel-blue THIN read as a paler STRONG (now grey), and a raw 1.997-pt
edge printed "+2.0" under a THIN label (tier now on the printed 0.1-pt
grid, which is also how the log stores and Results buckets it).

### WHAT SHIPPED

**Edge tiers** on every value row and the new strip — STRONG (5+ pts,
cyan), VALUE (2-5, gold), THIN (0-2, grey), none — cut points shared
with model_picks.EDGE_BUCKETS so a colour names the Results bucket its
record lands in. Text label on every colour.

**Trust badges** per market: BEATS BASELINE / THIN EDGE / NOT PROVEN /
UNTESTED, from `model_math.paired_verdict` — paired per-game loss
differences vs the baseline, z >= 2 (a statistical convention, printed)
= beats, better-on-average = thin, else fails. Written into every
validation by the nightly (ml / total / spread verdicts on the game
models, a verdict per prop market). Older files fall back to the plain
booleans and can never show THIN. NFL prop chances are UNTESTED by
construction until graded.

**Best value tonight** atop MLB/NHL/NFL Model: every side with positive
EV at the POSTED price across the slate, strongest first, tinted, with
stake and trust. Games are projected once up front so strip and cards
read the same numbers.

Known: an editable data_editor cell ignores Styler formatting, so an
empty Price shows Streamlit's grey "None" placeholder; the caption says
what it means. Never pre-filled.

### FILES, 2026-10-03 (9)

    app/engines/model_math.py       paired_verdict, SIGNIFICANCE_Z
    app/engines/{game_model,nfl_game_model,nhl_model}.py, mlb_prop_precompute.py  verdicts
    app/engines/model_view.py       tiers, trust, legend, styled tables, best-value strip
    app/engines/mlb_props.py        market_verdicts -> verdict strings
    app/views/{MLB_Model,NHL_Model,NFL_Model,GameCard,NFL_Projections}.py
    tests/test_value_picks.py       section 8

---

## PICK UP HERE — a picks file with two writers, and a second leaking test. 2026-10-03 (8)

**Suite 122, FAILING: none.** Four negative controls red by exit code.

The first nightly after the value batch died at "Commit graded model
picks": `CONFLICT (add/add) in data/model_picks/mlb.json`. Two causes,
both fixed at the mechanism:

1. **A second test leaked.** tests/test_calibration_lines ran
   calibration_picks.main() with only RECORD_PATH sandboxed, so in CI it
   wrote the real games.json AND created data/model_picks/mlb.json (3
   real value picks off real ESPN lines — the odds path works: "4/4
   projected, 4 with an ESPN line"). The restore step fixed the tracked
   file but not the NEW one. It now also removes untracked files under
   data/ by explicit path (never git clean — rule 7); run against a
   throwaway repo before shipping: tracked restored, leaked file gone,
   ignored app/data and root files untouched.
2. **mlb.json had two writers** — slate-picks logs it, the nightly
   graded it, and Izzy ran both at once. ONE OWNER PER FILE now:
   slate-picks logs AND grades MLB (`model_picks_grade.py mlb`); the
   nightly logs and grades NHL/NFL (`model_picks_grade.py nhl nfl`) and
   never stages mlb.json.

tests/test_ci_hygiene.py now pins all of it, reading CODE not comments
(its first draft failed on its own explanatory comments): restore step
position and untracked cleanup; every test that runs calibration_picks
.main() sandboxes BOTH MLB_SLATE_PATH and PICKS_ROOT (suite-wide — the
leak moved from one test to another); every log_picks call passes
root=PICKS_ROOT (AST); grading ownership per workflow.

### FILES, 2026-10-03 (8)

    tests/test_calibration_lines.py, tests/test_calibration_picks.py
    calibration_picks.py      PICKS_ROOT module-level
    model_picks_grade.py      sports as arguments
    .github/workflows/nightly-data.yml, slate-picks.yml
    tests/test_ci_hygiene.py

---

## PICK UP HERE — value, stakes and a graded record for every model pick. 2026-10-03 (7)

**Suite 122, FAILING: none.** Three negative controls red by exit code.

Izzy wants to stake model picks. Nothing showed they beat the BOOK —
only that they beat a coin flip — so this batch makes every pick
checkable at the real price and grades every value pick in public.

### WHAT SHIPPED

`engines/value.py` — break-even, edge, EV per $100, fractional Kelly
with a per-bet cap. Bankroll / fraction / cap are the BETTOR's risk
settings (rule 1 is about numbers that describe the world), defaults
1/4 Kelly and 2%, shown wherever a stake prints.

Every model card (MLB Model, Game Card, NHL Model, NFL Model) has a
value table: model %, fair price, the posted price pre-filled where ESPN
has one, EDITABLE so the reader types his own book's price; edge, EV,
stake, ✅. MLB/NHL prop tables get a "check a prop at your price" tool;
NFL Projections gets one with real over/under chances
(`engines/nfl_prop_odds.py`: game-to-game scatter MEASURED per market —
NB size for counts, pooled cv for yards — not yet graded, page says so).

`engines/model_picks.py` + `model_picks_grade.py` — every side with
positive EV at the POSTED price is logged pre-game, first writer wins
per (game, market), to data/model_picks/{mlb,nhl,nfl}.json; graded
nightly from statsapi / ESPN finals by game id; void after 3 days not
final. Results → "Model picks": W-L-P, units, ROI, split by edge bucket
and market. **If bigger edges do not do better, the model's confidence
is not real — that table is the check.** MLB lines come from ESPN
(`espn_feed` gained "mlb", odds only) via calibration_picks at slate
time; odds_of now reads over/under and spread PRICES when published and
never fills in -110.

### RULES THIS BATCH ADDS

A side with no posted price is never logged (an assumed -110 reports a
profit nobody saw). A pick after first pitch is not a pick. Two
staking_controls() on one page is a duplicate-widget crash — the second
consumer uses current_staking().

### FOR THE FIRST LOGS

    mlb model: N/N games projected, N with an ESPN line, N new value pick(s)
    [verify] ... with a posted moneyline: N, total price: N
    [verify] NHL/NFL value picks logged this run: N
    model picks <sport>: graded N, voided N | record W-L-P ...

### FILES, 2026-10-03 (7)

    app/engines/{value,model_picks,nfl_prop_odds}.py, model_picks_grade.py   NEW
    tests/test_value_picks.py                                                NEW
    app/engines/{model_view,mlb_game_model,espn_feed}.py
    app/views/{MLB_Model,GameCard,NHL_Model,NFL_Model,NFL_Projections,Results}.py
    calibration_picks.py, nhl_precompute.py, nfl_precompute.py
    .github/workflows/{nightly-data,slate-picks}.yml
    tests/test_nhl_pipeline.py, tests/test_nfl_pipeline.py, tests/test_nhl_model.py

---

## PICK UP HERE — the first model nightly died on a file a TEST wrote. 2026-10-03 (6)

**Suite 121, FAILING: none.** One negative control red by exit code.

### WHAT THE FIRST REAL RUN SAID (before it died)

    MLB  2,430 finals, 2,428 with both starters, 376/376 start logs.
         walk-forward 2,415 games: log loss 0.6847 vs coin 0.6931 vs
         home-rate 0.6924. Starters USED (team-only 0.6876).
         Totals MAE 3.555 vs league-average 3.567 — barely better.
    NHL  fit on 2025-26: 1,292-game walk-forward 0.6874 vs 0.6931/0.6939.
         All SIX skater markets beat the skater's own rate (17,343 each).
         Goals came back Poisson (dispersion None), as hockey should.
    NFL  2025 fetched (272). Walk-forward 0.6441 vs 0.6931/0.6988;
         margin MAE 10.66 vs 11.44 home-edge; total MAE 10.96 vs 10.97 —
         the TOTAL is a tie with the league average. Say so; don't tune.

The MLB prop model did NOT run: it lives in precompute.py, which comes
after the step that failed. Its verdicts arrive with the next nightly.

### THE FAILURE

tests/test_calibration_picks sandboxed RECORD_PATH but not
MLB_SLATE_PATH. In CI the schedule fetch works, so each of its six
cp.main() calls rewrote the REAL data/mlb/games.json — silently, for
weeks. Harmless until "Commit MLB game model" (new today) did `git pull
--rebase --autostash` while upstream had a fresh games.json: the stash
pop conflicted, that step still pushed, and "Commit NFL projection log"
died on `U data/mlb/games.json` (exit 128) — after every model was built,
before the archive was published or Render redeployed.

Fixed twice: the test stubs the slate writer and sandboxes its path; and
nightly-data.yml now has "Restore any tracked files the tests touched"
between the tests and the first commit — a future leak is a ::warning::
with the file list, then restored. tests/test_ci_hygiene.py pins the
step's existence and position. (Offline, test_calibration_picks never
reached the network, so the leak was invisible locally — rule 5 again.)

### FILES, 2026-10-03 (6)

    tests/test_calibration_picks.py   slate writer stubbed + sandboxed
    .github/workflows/nightly-data.yml restore step after Run tests
    tests/test_ci_hygiene.py          NEW

---

## PICK UP HERE — a day with no WNBA games took the late refresh red. 2026-10-03 (5)

**Suite 120, FAILING: none.** Two negative controls red by exit code.

The 10-03 `intl-late-refresh` run failed at the WNBA step with "every
ESPN scoreboard source failed". It had not: site.api answered a REAL
scoreboard with events=[] — there were no games — while cdn.espn gave
nothing parseable and the header gave no scoreboard. require_events=True
counted the honest empty answer as a failure, and the step's red took
the whole job red although NPB and KBO had succeeded.

`espn_wnba.fetch_today()` runs the require_events=True pass first (so on
a game day a host answering [] cannot shadow one with the slate), and
only if nobody has games accepts an empty answer — and only from a host
that returned a real scoreboard. All hosts broken still raises, naming
each. wnba_precompute.main uses it; the downstream "zero box scores ->
refuse to publish" guard is untouched and still catches real outages.

Fixture lesson (rule 5): the source NAMED "site.api" is served from
site.web.api.espn.com, so a fake that routes by hostname hands every
source the wrong answer. Route by URL path. And a bare {"id"} event is
correctly dropped by _normalize_header_events — game-day fixtures need
a full competitions block.

### FILES, 2026-10-03 (5)

    app/engines/espn_wnba.py   fetch_today()
    wnba_precompute.py         tonight via fetch_today
    tests/test_wnba_off_day.py NEW — replays the logged responses

---

## PICK UP HERE — NFL game model: the site's own line beside the market's. 2026-10-03 (4)

**Suite 119, FAILING: none.** Three negative controls red by exit code.
**No extra workflow:** the first nightly after this lands fetches the
2025 season (~125 scoreboard calls) into data/nfl/prior_season.json and
the existing "Commit NFL projection log" step commits it; later nights
read it.

### WHY

nfl_projection anchors TDs to the MARKET's implied points — right for a
prop, but a board anchored to the line can never disagree with it.
`engines/nfl_game_model.py` is the independent opinion: points per side
from game_model's pairing on ESPN team ids, margin and total treated as
NORMAL with SDs measured as walk-forward residuals (the one assumption,
named on the page). Gives win %, fair spread, P(cover) on the posted
spread (read only through implied_totals' favourite check — a line that
contradicts itself gets no cover probability and says why), P(over),
and the no-vig moneyline gap.

Fitted on 2025 while 2026 has four weeks (same carryover machinery as
NHL); validation reports log loss vs coin and home-rate, margin MAE vs
"home team by the league's usual edge", total MAE vs league average.

### FOR THE FIRST LOG

    [verify] NFL 2025 prior season: 272 regular-season finals
    [verify] NFL model fit on prior season: k=.. carryover=.. sd_margin=~13-14
    [verify] week games with a projection: 16 of 16 (or 14 on a bye week)

Under 250 prior finals is REFUSED and not written (a partial season
written once would be read forever); the model then fits on 2026 alone
that night and the log says so.

### FILES, 2026-10-03 (4)

    app/engines/nfl_game_model.py, app/views/NFL_Model.py, nfl_prior_season.py  NEW
    tests/test_nfl_game_model.py                                                NEW
    nfl_precompute.py         ids on finals, PRIOR_PATH, model block + per-game model
    .github/workflows/nightly-data.yml   commit step also adds prior_season.json
    app/app.py                NFL -> Model subpage
    tests/test_nfl_pipeline.py (PRIOR_PATH sandboxed), tests/test_nfl_nhl_wiring.py

---

## PICK UP HERE — NHL game model + skater props, standing on last season. 2026-10-03 (3)

**Suite 118, FAILING: none.** Four negative controls red by exit code.
**Run the `NHL prior season` workflow ONCE** (manual; commits
data/nhl/prior_season.json, ~1,300 box scores), then the nightly. Until
the prior file exists the model fits on this season alone and says so.

### WHY LAST SEASON

The season opened 09-29. A few dozen finals cannot fit anything and a
three-game team rating is noise, so `engines/nhl_model.py` fits on
2025-26 and starts each team from its 2025-26 rating REGRESSED by a
measured carryover (split-half slope inside the prior season — the
weaker stand-in for a year-to-year fit, stated on the page). This
season's games then move each team through the fitted shrinkage. League
constants (home edge, OT home-win rate) come from the SAME season as
the fit — measured on this week's handful they were noise; asserted.

### THE TRAP THE FIXTURE CAUGHT

The site.web.api HEADER shape — the one production actually gets —
DROPS ESPN's season block (`_normalize_header_events` rebuilds events
without it). The collector required season.type == 2, so against the
real feed it would have kept **0 of 900** finals. It now falls back to
the 2025-26 regular-season date window when the type is absent; the
control proves the 0-of-900.

### WHAT IT IS

Goals: game_model on ESPN team ids, market moneylines and total parsed
by `espn_feed.odds_of` (both published shapes, EVEN = +100). Shots: the
same pairing fitted on squared error (`game_model.fit_volume`) — volume
is the output, not a winner. Skaters: SOG/G/A per game, gamma-Poisson
shrunk toward F or D, scaled by tonight's team shot and goal ratios;
SOG negative binomial with measured size. Props validated walk-forward
on the last 60 days of 2025-26 against each skater's own hit rate.

### ALSO

`tests/test_nfl_nhl_wiring` asserted the NHL nav EQUALS three pages and
went red when Model was added — rewritten as a floor plus an exists-on-
disk check (rule from 08-17: adding is not a regression; losing is).
`nhl_precompute.PRIOR_PATH` is module-level so test_nhl_pipeline runs
against no prior file and stays a parser test.

### FILES, 2026-10-03 (3)

    app/engines/nhl_model.py, app/views/NHL_Model.py, nhl_prior_season.py   NEW
    .github/workflows/nhl-prior-season.yml                                  NEW
    tests/test_nhl_model.py                                                 NEW
    nhl_precompute.py         ids on finals, model block in games.json
    app/engines/game_model.py score_only walk-forward, fit_volume, constants
    app/engines/espn_feed.py  moneylines in odds_of
    app/app.py                NHL -> Model subpage
    tests/test_nhl_pipeline.py, tests/test_nfl_nhl_wiring.py

---

## PICK UP HERE — MLB game model + props, every number fitted or measured. 2026-10-03 (2)

**Suite 117, FAILING: none.** Six negative controls red by exit code.
Built and tested against simulated seasons in statsapi's / Statcast's
real shapes — the audit box cannot reach either. **First real run is
the nightly: dispatch Nightly Statcast Data once, read the [verify]
lines, then open MLB -> Model.**

### WHAT IT IS

`engines/game_model.py` (shared with NHL): offense x opponent defense /
league x home multiplier per side -> negative-binomial runs -> win %,
fair line, total. `engines/model_math.py` holds the distributions, odds
and fitters, once, for every sport. MLB adds a STARTER LAYER
(`engines/mlb_game_model.py`): his share of the game (outs/start) and
his RA9, each shrunk by a gamma-Poisson prior fitted over every starter.

Nothing chosen by eye: shrink_k is fitted by walk-forward log loss,
dispersion by method of moments on the residuals, home/road and the
extra-inning home win rate are measured. **The starter layer is only
used if the walk-forward says it beats team-only** (`use_starters`).

Props (`engines/mlb_props.py`, builder `mlb_prop_precompute.py`, called
from precompute.main on the season frame it already holds): per-PA
outcomes by odds-ratio (batter x pitcher / league), beta-binomial priors
fitted per outcome, PA count from slot + the measured team-PA histogram,
starter exposure from his real batters-faced. Each market is scored
walk-forward over the last 30 days against the player's OWN hit rate;
markets that do not beat it are starred on the page.

### WHAT TO CHECK IN THE FIRST NIGHTLY LOG

    [verify] N finals ... with both starters      -> ~2,400, nearly all
    starters used: True/False (team-only X, with starters Y)
    [verify] Hits O0.5 ... BEATS / does not beat baseline   (x5 markets)

A market that does not beat baseline is a FINDING, not a bug — rule 10.

### THE BUG THE FIRST DRAFT HAD

`clean_finals` rebuilt each row from five fields and dropped the starter
ids, so "with starters" scored identical to team-only to four decimals.
Rows now carry every key; asserted, control red.

### KNOWN LIMITS, STATED ON THE PAGE

Props leave out park, weather, platoon and the specific bullpen. Starter
priors are fitted on full-season totals (two numbers of look-ahead).
`inning_topbot` rides in the season frame only (MODEL_COLS) and never
reaches a per-player parquet, so ENGINE_COLS == _KEEP_COLS still holds.
Not yet done: calibration_picks does not write the model into
games.json, so Home's best-games card does not use it.

### FILES, 2026-10-03 (2)

    app/engines/{model_math,game_model,mlb_game_model,mlb_props,model_view}.py  NEW
    app/views/MLB_Model.py              NEW page, listed after Game Card
    mlb_model_precompute.py, mlb_prop_precompute.py                  NEW
    app/views/GameCard.py               Game Model card + prop expander
    app/views/Home.py                   Explore card for Model (test_home)
    app/app.py, precompute.py, .github/workflows/nightly-data.yml
    tests/test_game_model.py, tests/test_mlb_props.py                NEW

---

## PICK UP HERE — audit before the model: clean, plus one time bomb defused. 2026-10-03

**Suite 115, FAILING: none.** One negative control red by exit code.
Audited on a bare container: all 114 prior scripts green, compiles under
a real 3.11, pyflakes zero undefined names, every view rendered in
AppTest with zero exceptions (offline — live feeds are blocked from the
audit box, so this proves no-crash paths, not live numbers).

### THE ONE REAL FINDING

Eight call sites still passed `use_container_width=`, which Streamlit
marks "will be removed after 2025-12-31". 1.59.2 still accepts it, so
nothing was broken — but app.py's nav uses it, so the first Streamlit
bump that drops it takes down EVERY page at once. All eight now use
`width="stretch"` / `width="content"` (Home keeps its compact switch).
`tests/test_no_deprecated_width.py` is tokenize-based, so the word in a
comment never counts, and self-checks its own detector first.

### HOUSEKEEPING

`dedupe-fix.zip` deleted from the repo root — byte-identical to the
09-27 (4) batch already on main. `*.zip` was listed twice in
.gitignore. README now names NFL/NHL and the real suite size.

### FILES, 2026-10-03

    app/app.py, app/views/{Home,HR_Edge_Board,GameCard}.py
    app/engines/{bvp,trend_chart,calibration_trend}.py
    tests/test_no_deprecated_width.py   NEW
    README.md, HANDOFF.md, .gitignore   dedupe-fix.zip DELETED

---

---

## PICK UP HERE — 49 entries for 16 games, and two dead pages. 2026-09-27 (4)

**Suite 114, FAILING: none.** Eight negative controls red by exit code.
Verified by rendering every page against the ACTUAL broken live file.

### THE FEED ANSWERS A DATE WITH A WEEK

`nfl_precompute` walks every day from the opener to the end of the
week. **ESPN's NFL scoreboard answers any date inside the current week
with the WHOLE week's fixtures**, so each of those days handed back the
same sixteen games and every one was appended again.

The 09-27 file held **49 entries for 16 real games**, each player three
or four times on every board, and both the Projections page and The
Week died outright on `StreamlitDuplicateElementKey`.

**The numbers were never wrong.** Each duplicate carried the same
correctly-normalised projection; `logs` was already keyed by event id so
league constants and team profiles were untouched (team_games 66 was
right all along). Only the ROWS multiplied.

`week_events` and `finals` are dicts keyed by event id now, not lists.
A later fetch of the same event overwrites the earlier one, which is
what we want: the last read carries the freshest status and score.

### AND NO VIEW SHOULD HAVE DIED OF IT

A duplicate Streamlit key raises, and that takes the WHOLE page down —
not one card. Three keys were data alone: the projection cards on the
player's NAME (not unique; the league has had two Michael Thomases), and
both game cards on the event id. All three now carry a positional slot,
so a future duplicate draws an odd card instead of a blank page.

Both hardenings are asserted in `test_nfl_nhl_wiring`, with controls.

### THE FIXTURE COULD NOT HAVE CAUGHT THIS

`test_nfl_pipeline`'s fixture gave each day its own games — the one
shape the live feed never has. There is now a second fetcher in that
file returning the same week-2 fixtures for all seven days of the week,
which is what ESPN actually does, and it asserts each game and each
player appears ONCE. Rule 5, again: a fixture that does not reproduce
production's shape is not a test of production.

### FILES, 2026-09-27 (4)

    nfl_precompute.py               week_events/finals keyed by event id
    app/views/NFL.py                game card takes a positional slot
    app/views/NHL.py                same
    app/views/NFL_Projections.py    projection cards keyed by position
    tests/test_nfl_pipeline.py      section 8 — the week-wide feed replayed
    tests/test_nfl_projection.py    section 9 — dedupe + key shape
    tests/test_nfl_nhl_wiring.py    no view keys a card on data alone

---

---

## PICK UP HERE — the anytime board was twice as confident as reality, and is rebuilt. 2026-09-27 (3)

**Suite 114, FAILING: none.** Seven negative controls red by exit code.
Validated against the REAL week-3 slate pulled from the nightly release,
not a fixture.

### WHAT THE PROBE FOUND

Walk-forward over weeks 1-3 (`nfl_projection_probe`, 09-27):

    projected 0- 9%  ->  actually scored 16.2%   (n=185)
    projected 50-59% ->  actually scored 33.3%   (n=9)
    projected 90-99% ->  actually scored 50.0%   (n=6)

Every band above 30% came in around half its claim, and there was no
middle at all: 185 of 243 player-games sat in 0-9% and the rest jumped
past 30%. Measured on the real slate, **65% of skill players had a flat
0%** against a **23.0% real base rate**, while a tight end with ONE score
in ONE game rendered at 88%.

Cause: splitting a team's expected touchdowns by the player's share of
its ACTUAL scores. On three games that is noise — zero for most, and
enormous for whoever happened to score.

### THE REBUILD

Share now comes from OPPORTUNITY (carries + targets, which repeats) x
his own conversion rate, shrunk toward the league by a beta-binomial
prior, then normalised so a team's players divide its expected TDs.

**The shrinkage is fitted, not chosen.** `td_opportunity_prior()` fits
the prior by maximum likelihood over every skill player in the league,
by golden-section search on log(strength). Method of moments was tried
first and rejected: it needs a minimum-touches cutoff to keep its
variance estimate sane, and that cutoff would be a number chosen by eye
(rule 1).

Result on the real slate:

    live before   mean 18.1%   zeros 65%   median  0.0%   max 90.8%
    rebuilt       mean 21.7%   zeros  0%   median 18.0%   max 76.0%
    reality       23.0%

**The fitted strength came out at 164 touches, and the likelihood is
nearly flat above it** (-590.4 at the fit vs -590.7 at 1000). That is a
real finding, not a fitting artefact: after three weeks the data cannot
yet tell one converter from another, so the honest model is "scores
follow the ball". As real differences emerge the fitted strength falls
on its own and good red-zone players come through. **Nothing to retune
by hand — do not add one.**

The board now leads with Henry, Walker, Gibbs, Taylor, which is how
anytime markets actually behave.

### THE YARDAGE MARKETS DO NOT BEAT A SEASON AVERAGE

Also from the probe, and left alone deliberately:

    rushing yards   projection 25.01  vs season average 25.09
    receiving yards            25.53                    25.90
    receptions                  1.86                     1.83  (loses)

Within noise on every market. The matchup multiplier is NOT earning its
complexity — but it was not removed, because three weeks is too thin to
kill a feature on (rule 10), and it is the mechanism that expresses the
matchup the page exists to show. **It is now stated on the page** that
these test within noise of a season average. Re-measure in a few weeks;
if it still does not separate, drop it.

### WHAT IS STILL OPEN

- Re-run the probe now the estimator has changed. The calibration curve
  is the check, and it has NOT yet been run against the rebuild.
- No grader still. The dated projection log accumulates; nothing scores
  it.
- The tests above this batch pass NO prior, so they exercise the
  fallback path. The new path has its own section; keep both.

### FILES, 2026-09-27 (3)

    nfl_precompute.py               td_opportunity_prior() + fitted into league
    app/engines/nfl_projection.py   attach_td_shares rebuilt; TD/touch, touches on the row
    app/views/NFL_Projections.py    TD/touch column, rewritten explanation, measured-honesty note
    tests/test_nfl_projection.py    section 8 — the new estimator, 7 controls

---

---

## PICK UP HERE — a test of mine took the whole nightly down. 2026-09-27 (2)

**Suite 114, FAILING: none.** Four negative controls red by exit code,
**two of which came back green first** (below).

### THE OUTAGE

The 09-27 nightly ran, built the projections, wrote
`data/nfl/projections/2026-09-27.json` and committed it — correctly.
The NEXT nightly then failed at the "Run tests" gate and refused to
fetch anything, for every league, MLB included.

The failing check was mine, from the batch hours earlier:

    check("running the pipeline left no fixture projections in the repo",
          not _repo_log.exists() or not any(_repo_log.glob("*.json")))

It asserts that directory is EMPTY. But the whole point of that
directory is to fill up: main() writes a file there every run and the
workflow commits it. So the first successful night guaranteed every
later night would fail. A self-blocking gate, shipped green, because
locally the directory was empty and stayed empty.

**The property I meant** is that running the pipeline UNDER TEST adds
nothing to the real record — not that the record is empty. Now
snapshotted before and compared after. Guard the thing you mean.

### AND THE FIRST FIX COULDN'T FAIL EITHER

Comparing the SET OF FILENAMES before and after passed both negative
controls on any day the log already held a file: a leak writes to
TODAY's filename, so the name set is unchanged while the real record has
been silently overwritten with fixture data. The comparison is now over
sha256 of the contents, and the controls are run in both repo states —
clean, and with a committed file present.

### WHAT THE NIGHTLY PROVED BEFORE IT BROKE

The league constants came out of 66 real team-games at
**td_per_point 0.1096, ypc 4.20, yards/target 7.61, catch rate 0.684** —
every one where real football sits. The measurement path is sound; only
the test was wrong.

### FILES, 2026-09-27 (2)

    tests/test_nfl_pipeline.py   emptiness check -> before/after content hash

---

---

## PICK UP HERE — projections for every NFL market, with no fitted weights in them. 2026-09-27

**Suite 114, FAILING: none.** 15 negative controls red by EXIT CODE —
**three came back green first** (section 5). Every page rendered in
AppTest against current-week data with zero exceptions; all files
compile under a real 3.11.

### 0. FIRST: THE 09-18 BATCH NEVER LANDED

The repo had three NFL tabs and no `live_days`, so that whole batch —
the week-wide live overlay, the final result line, the how-to-read
panels — was rebuilt here from scratch. **Check `git log` against the
handoff before assuming a batch shipped.** What reached production was
the 09-16 build, which is why Thursday's final still sat on the card as
"scheduled" days later.

### 1. WHAT THE PROJECTION IS

`app/engines/nfl_projection.py`. A projection is a volume times a rate:

    expected volume    = his share of his team's carries or targets
                         x his team's carries or targets a game
    matchup multiplier = what the defence allows per attempt
                         / the league average per attempt
    projected yards    = volume x his own rate x that multiplier

Touchdowns anchor to the MARKET rather than to our own guess at scoring:

    implied points = (total -/+ spread) / 2          EXACT arithmetic
    team TDs       = implied points x td_per_point   MEASURED nightly
    lambda         = team TDs x his share of them
    P(anytime)     = 1 - exp(-lambda)                THE ONE ASSUMPTION

Nine markets: anytime TD, rushing and receiving yards, receptions,
targets, carries, passing yards, attempts, scrimmage yards.

### 2. NO FREE PARAMETERS, DELIBERATELY

Rule 1 is the whole design constraint. There is no blend weight, no
shrinkage factor, no fitted coefficient anywhere in the engine. Every
constant it divides by — `td_per_point`, league ypc, yards per target,
catch rate — is recomputed by `league_constants()` from the season's
real finals on every nightly, shipped in games.json, and printed in the
run log and on the page. Every multiplier is a ratio of two measured
numbers.

That is a v1 restriction, NOT a claim of optimality, and the page says
so. Three questions stay open and `nfl_projection_probe.py` measures
them walk-forward (profiles from weeks before W, projections for W,
scored against W's real box scores):

  1. does the full-strength matchup multiplier help, or overshoot?
  2. does a share measured over a few games predict the next one?
  3. is the Poisson anytime step calibrated?

It prints mean absolute error against two baselines — his season
average and his last game — and says outright when the projection
**does not beat the season average**, because a model that cannot is
not earning its complexity. **Run it (`NFL projection probe`, manual)
before trusting any of this, and again every few weeks.**

### 3. THE SAMPLE TRAVELS WITH THE NUMBER

A TD share of 2-of-2 and one of 9-of-18 both read as "high" and are not
the same claim. There is no shrinkage applied to the first — that would
be a number chosen by eye — so the raw fraction is a COLUMN ("3 of 4")
and appears in the why-line. In the fixture a 1-of-1 player outranks a
3-of-4 player, which is the honest output and exactly why the counts
are on the row.

Every row also carries the arithmetic that produced it, as a sentence:
share → volume, own rate → adjusted rate, implied points → team TDs →
lambda. A projection nobody can take apart is indistinguishable from
one that was made up.

### 4. THE LINE IS CHECKED AGAINST ITSELF

ESPN states `spread` relative to the HOME team. That convention is the
one thing that could silently invert every projection on a card, so
`implied_totals` does not trust it: `details` names the favourite by
abbreviation, and when the name contradicts the sign it returns **no
implied totals at all** plus the reason, which the page prints. A
backwards implied total would not look wrong — it would look like a
confident projection of the wrong team.

### 5. THREE CONTROLS CAME BACK GREEN

- **"defensive rates read from own offence"** — the fixture hand-wrote
  `ypc_allowed` into the team profiles, so `team_research`'s defensive
  computation was never executed. Rule 2, exactly: a fixture cannot test
  a constant it replaces. Now run on real finals and asked directly.
- Then that new check ALSO could not fail: the fixture's MIA rushed 2
  for 10, so their own ypc and the 130/26 they allowed were both 5.00.
  Two different behaviours, one number. Changed to 2 for 4.
- **"live overlay today-only"** and **"Projections dropped from nav"** —
  no tests existed for either; both were lost with the 09-18 batch.

### 6. THE LOG, AND WHAT IS STILL MISSING

The nightly writes each slate's projections to
`data/nfl/projections/<date>.json` **in the repo**, committed by its own
workflow step — build_data/ is rebuilt every run, so a record written
there cannot accumulate. Only games that have NOT kicked off are logged:
a projection made after the whistle is not a projection.

**NOT BUILT: the grader.** Nothing yet scores those logged files
against box scores or puts NFL on the Results page. The log exists so
that when the grader is written there is a real record to grade rather
than a standing start. That is the next job, with the probe.

Also absent, and stated on the page: no sportsbook prop lines. The
public feed carries game odds only, so the board projects and the
reader compares against his own book. Do not invent lines to fill that
column.

### 7. THE SUITE WAS WRITING INTO THE REAL PROJECTION LOG

Caught only because an uncommitted-changes check flagged a `data/nfl/`
that had been deleted minutes earlier. `main()` writes the log to a REPO
path on purpose — that is the only way it accumulates — so every run of
`tests/test_nfl_pipeline.py`, which calls `main()` four times against
synthetic games, filed fixture projections under today's date. Nothing
in the file would have said so, and a grader reading it later would
have scored claims the site never made, for players who were never on
the slate.

The path is now the module constant `nfl_precompute.PROJECTION_LOG`,
the test redirects it to a temp dir, and a check asserts the repo log is
empty after the suite runs. Both controls red. **Any future test that
calls main() must redirect it too.**

### FILES, 2026-09-27

    app/engines/nfl_projection.py     NEW  the engine
    nfl_projection_probe.py           NEW  walk-forward measurement
    app/views/NFL_Projections.py      NEW  the board
    nfl_precompute.py                 team_game_usage, league_constants, per-attempt
                                      allowed rates, shares, TD counts, projection log
    app/engines/nfl_week.py           live_days()
    app/styles/kc_theme.py            how_to_read()
    app/views/NFL.py                  week-wide overlay, final result line, panel
    app/views/NFL_Mismatch.py         panel
    app/views/NFL_Props.py            panel
    app/views/NHL_Crease.py           panel
    app/views/NHL_Shots.py            panel
    app/app.py                        "Projections" in the NFL nav
    .github/workflows/nightly-data.yml      commit the projection log
    .github/workflows/nfl-projection-probe.yml  NEW  manual
    tests/test_nfl_projection.py      NEW
    tests/test_nfl_pipeline.py        live_days checks
    tests/test_nfl_nhl_wiring.py      Projections page, panels, log committed

Suite 113 -> 114.

---

## PICK UP HERE — NFL and NHL are live tabs, each built its own way. 2026-09-15

**Suite 113, FAILING: none.** 18 negative controls, all red by EXIT
CODE, and **one came back green on the first attempt** (section 5).
Every new page rendered with zero exceptions in Streamlit's AppTest
harness in all four data states: full, stale, preseason, nothing on disk.
All files compile under Python 3.11 (Render's version), checked with a
real 3.11 interpreter rather than the 3.12 container.

Repo audit first, before any change: 110/110 green, pyflakes zero
undefined names, the pipeline alive (MLB slate for 09-15 on disk, HR
research log grading into September).

### 1. WHY EACH LEAGUE LOOKS DIFFERENT

**NFL is a WEEK, not a night.** Football is researched days ahead and a
week runs Tuesday to Monday, so `data/nfl/games.json` is stamped
`week`, `week_start_et`, `week_end_et`. Three pages:

- **The Week** — every game grouped by TV window (TNF, Sunday
  Early/Late/Night, MNF), line, weather or roof, network, injuries, key
  players, and a ranked tale of the tape.
- **Mismatch Finder** — every offense-vs-defense pairing on the slate,
  sorted by `edge = defender rank - attacker rank`. Tiers are the gap as
  a share of the league (60/35/15%) and are labelled as DISTANCE, not
  probability. Nothing fitted.
- **Prop Lab** — QBs / backs / pass-catchers, season / L3 / last game,
  beside what the opposing defense allows in that phase.

**NHL is the crease and the shot clock.** Nightly Eastern slate.

- **Tonight's Ice** — goalie duel, top shooters, tale of the tape
  (W-L-OTL, points %, shot share, PP/PK), and a countdown banner.
- **Crease Report** — every goalie: starts, crease share of the last 10,
  pooled SV%/GAA, L5 SV% over STARTS, SA/60.
- **Shots Lab** — per-game SOG/P/G/A/TOI/HIT/BLK for season, L10, L5,
  plus hit-rate COUNTS (2+ SOG, 3+ SOG, 1+ PT).

Neither logs calibration picks, which is why Home still lists no board
for either (test_wnba_routing_and_home_scope still passes as written).

### 2. DATES — VERIFIED, NOT ASSUMED

NFL 2026 kicked off **Wed Sep 9**; week 1 is Tue Sep 8 – Mon Sep 14, so
`week_of` counts from `WEEK1_TUESDAY`. NHL preseason is **Sep 19–26**,
opening night **Tue Sep 29** (84 games). Both checked against the
leagues' own announcements on 09-15. Next season these constants move —
`nfl_week.SEASON_START/WEEK1_TUESDAY`, `nhl_rink.PRESEASON_START/
REGULAR_SEASON_START`.

### 3. WHY NFL IS NOT IN slate_guard

slate_guard compares ONE date. A week is a range, and stamping a fake
single date on it is a right number under a wrong label (rule 9). So
`nfl_week.load_week` applies the same contract to the range: a week that
ended before today returns `games=[]` and the state "stale". NHL IS in
slate_guard (`slate_date_et`, Eastern) and uses the existing
future-slate branch for its lookahead.

`slate_guard.payload_field(league, key)` is new: side tables beside the
games (the goalie sheet) are read through the guard's own file choice
instead of a second hand-rolled read.

### 4. PRESEASON IS PARSED AND COUNTED NOWHERE

Exhibition box scores are the wrong sample (split squads, prospects),
but they are REAL hockey box scores two weeks before opening night. So
`nhl_precompute` parses them, reports `exhibition_finals_parsed`, and
excludes them from every number. That makes Sep 19–26 a free parser
check. **Read the nightly log on Sep 20 for the `[verify]` line.**

An OT loss is an OTL only when the summary says so (`period > 3`, or
"OT"/"SO" in the detail). A loss whose length cannot be known is counted
as regulation AND flagged on the profile (`otl_unverified`) and on the
card — never silently guessed.

### 5. THE CONTROL THAT STAYED GREEN

"Credit every goalie in the game with a start" passed the first NHL
fixture, because every fixture game had exactly one goalie per team — so
correct and broken were indistinguishable (rule 4, again). Fixed by
adding a RELIEF appearance (Kochetkov pulled, Andersen finishes); now
the control is red and the test also proves a relief outing is a GP, not
a start, and that L5 SV% reads starts only.

### 6. WHAT IS NOT MEASURED — SAY IT OUT LOUD

**ESPN's NFL and NHL feeds have not been measured from Actions.** They
are the same hosts the WNBA probe measured with a different sport
segment, and `espn_feed` reuses espn_wnba's `get_json` and
`_normalize_header_events` rather than copying them. Box-score column
names are matched two ways (machine `keys`, then display `labels`), and
both fetchers refuse to publish when finals exist but nothing parsed.

**Run the `NFL + NHL feed probe` workflow once** (manual, touches
nothing). It prints each host's status and shape, every player group's
keys/labels, and what the real parsers read. If a column is missing,
add its name to the alias tuple at the top of the fetcher — do not
default it to zero.

Also not built: NFL playoffs (the page says so after week 18), NHL
playoffs, confirmed NHL starting goalies (crease share is labelled as
NOT a confirmation), and caching of past NHL summaries — by March the
NHL backfill is ~1,000 summary calls a night. Measure its runtime in
the nightly before optimising.

### FILES, 2026-09-15

    app/engines/espn_feed.py          NEW  league-parameterised ESPN access
    app/engines/nfl_week.py           NEW  week math, week guard, mismatches, prop rows
    app/engines/nhl_rink.py           NEW  phase/countdown, crease + shots rows, tape
    app/engines/slate_guard.py        nhl registered; payload_field()
    app/views/NFL.py                  REWRITTEN (was coming-soon)
    app/views/NFL_Mismatch.py         NEW
    app/views/NFL_Props.py            NEW
    app/views/NHL.py                  REWRITTEN (was coming-soon)
    app/views/NHL_Crease.py           NEW
    app/views/NHL_Shots.py            NEW
    app/app.py                        NFL + NHL subpage navs
    app/styles/kc_theme.py            caption: "...NFL · NHL live — NBA soon"
    nfl_precompute.py                 NEW  (repo root)
    nhl_precompute.py                 NEW  (repo root)
    nfl_nhl_probe.py                  NEW  (repo root)
    .github/workflows/nightly-data.yml   NFL + NHL steps, verifier entries
    .github/workflows/nfl-nhl-probe.yml  NEW  manual
    tests/test_nfl_pipeline.py        NEW
    tests/test_nhl_pipeline.py        NEW
    tests/test_nfl_nhl_wiring.py      NEW

Suite 110 -> 113.

---


## PICK UP HERE — the longest window on the card was under the stabilisation point. 2026-08-17 (3)

**Suite 108, FAILING: none.** Seven negative controls red by exit code.
One existing test went red on a CORRECT change and was rewritten — that
is section 3.

### 1. THE PROBLEM: 25 GAMES IS ~110 PA

The Game Card's longest batter window was Last 25 Games / Last 60 PA.
Against the published stabilisation points:

    HR rate       170 PA        <- the longest window was UNDER this
    ISO           160 AB        <- and this
    HR/FB          50 FB
    barrel/EV/LA   50 BBE       (~18 games — well covered already)

So every power read on the lineup table was taken on a sample too thin
for the stat being read. The contact-quality columns were fine; the
outcome-shaped ones were not, and they rendered in the same font.

Added, batter side: **Last 75 / Last 50 Games** and **Last 300 / 250 /
200 PA**. Ask in PA when the target is a PA count — games-to-PA moves
with playing time, so a platoon bat's 50 games is ~150 PA where a
regular's is ~215.

Pitcher splits went Season / L10 / L5 / L3 / Last game. Added **L25 /
L20 / L15** (~140 / 110 / 85 IP).

### 2. WHAT THE PITCHER WINDOWS ARE NOT FOR

Everything on the pitcher side that stabilises does so around **70
balls in play — five or six starts**. L15, L20 and L25 are all well
past it, so the longer two buy no extra stability, only more April.
**L15 is the one to use.**

And the number a long pitcher window LOOKS like it should give you is
the one it cannot: a pitcher's HR rate needs ~1,320 batters faced,
HR/FB ~400 fly balls. That is 200+ innings, more than a season. **No
window offerable in-season makes HR-allowed reliable.** Use these for
the batted-ball profile — FB%, hard contact allowed, what the arsenal
does — which is what zone_adj already leans on. The comment above
_sw_opts says this so the next reader does not have to rediscover it.

### 3. A TEST FROZE THE MENU INSTEAD OF THE PROPERTY

`test_pitcher_splits_window` asserted
`set(opts.values()) == {season, l10, l5, l3, l1}` — exact equality. It
went red the moment a window was ADDED, which is a correct change
failing a test that had pinned the wrong thing.

Rewritten as a floor: the short windows must SURVIVE (they are the "is
he right, right now" read the control exists for), the long ones must
be present, and everything offered must really slice. **Adding a window
is not a regression; losing one is.** Both directions have controls —
dropping L3 and dropping L15 each fail it now.

Its 12-game fixture also made a correct L25 look like a no-op, so the
frame builder is parameterised and section 2 measures against 60 games.
Same bug shape in the new test on its first run: the vacuity guard
counted deduped window KEYS (14 across three controls) rather than the
controls themselves. Guard the thing you mean.

### 4. THE LONG WINDOWS LIE QUIETLY, AND THE CONTROL SAYS SO

Every slice is a `tail()`. Ask for the last 250 PA from a rookie with
90 and you get 90, correctly computed, under a label reading 250.
Nothing errors, no rate is wrong — the sample is just a third of what
the label claims, next to a veteran's real 250.

This is the mirror of THIN_WINDOWS, so `LONG_WINDOWS` now exists beside
it in recency_windows with that written down, the lineup control
carries help text saying it, and a test asserts the help text still
says it. Also worth remembering: **the parquet only holds this season.**
In April every long window IS the season; by late August "Last 300 PA"
and "season" converge for an everyday bat. These windows earn most from
April to June.

### FILES TOUCHED, 2026-08-17 (3)

    app/engines/recency_windows.py       l20/l50/l75/l200/l250/l300 + LONG_WINDOWS
    app/views/GameCard.py                both window controls + help text
    tests/test_pitcher_splits_window.py  exact set -> floor; fixture parameterised
    tests/test_long_windows.py           NEW

Suite 107 -> 108.

### NOT MEASURED — SAY IT OUT LOUD

The stabilisation points above are PUBLISHED research, not measured on
this model. Carleton has since warned that a stat at its stabilisation
point is not thereby predictive of the NEXT sample of the same size.
Which window best predicts an actual HR **for this model** is an open
question the research log could answer — it already carries per-bat
components and graded outcomes. **No window here is a measured default,
and none is set as the default.** Season still is.

Still standing: **do not touch HR Edge.** Rule 10.

---

---

## PICK UP HERE — the morning lineup now says which parts it is unsure about. 2026-08-17 (2)

**Suite 107, FAILING: none.** Eight negative controls, red by EXIT
CODE — and **two of them came back green on the first attempt and had
to be fixed.** That is in section 4 and it is the most useful part of
this entry.

### 1. THE PROBLEM

Slate breakdowns get recorded in the MORNING. MLB posts a real lineup
1-3 hours before first pitch, so at 8am there is no lineup for any game
on the board — not here, not at Rotowire, nowhere. Every morning read
is a projection.

Measured on our own research log, 2026-08-12..16:

    ~80% of a team's bats repeat from one game to the next
    40% of bats started EVERY game their team played
    28% started two thirds or more
    24% sat between a third and two thirds   <- the coin flips
     9% rare

So last night's nine gets about seven right and two wrong, every night,
and the two are not random: catcher, platoon corner, DH rotation.

**The uncertainty is not evenly spread, and that is the whole opening.**

### 2. AND THE SLOT BARELY MATTERS — CHECK THE MODEL'S OWN NUMBERS

From the same log, mean absolute contribution per rated bat:

    slot_adj    0.59   (capped +/-1.2)   <- the smallest term in the model
    zone_adj    3.80   (range -9..+15)
    pen_adj     1.99
    ctx_adj     1.97

Batting 2nd instead of 5th moves a bat by at most 2.4 points. A bat who
does not play at all costs the whole pick. **Second-guessing the ORDER
in the morning is solving the wrong problem; presence is the problem.**

### 3. WHAT SHIPPED

`lineup_lock_precompute.py` (new, nightly) — per team, how often each
bat actually started over the last WINDOW_GAMES completed games, plus
the same split by the hand of the opposing STARTER. Every start counted
is a real posted lineup from MLB's boxscore endpoint. Writes
`data/mlb/lineup_lock.json`, committed by the nightly like
calibration.json. Self-verifies in the log: if every bat comes back at
100% or none do, that is a boxscore parse failure, not a league.

`app/engines/lineup_lock.py` (new) — READER ONLY. No requests, no
roster, no statcast import, and `tests/test_lineup_lock` asserts that
from the AST so a future edit cannot quietly add one. The Boards column
took the Game Card down on 08-16 by building during a render; this
cannot.

`app/views/GameCard.py` — one caption above the PROJECTED lineup:

    Projected lineup — 7 locks, 2 in question (Caratini, Crooks) ·
    start rates over the last 14 team games · provisional, not yet
    checked against outcomes.

Deliberately not a single confidence percentage. One number over nine
rows hides WHICH two are soft, and which two is the entire useful part
when you are talking through a slate on camera. Confirmed lineups skip
it entirely — once MLB posts the order there is nothing to project, and
a test asserts the call sits inside the unconfirmed branch.

`lineup_lock_probe.py` + `.github/workflows/lineup-lock-probe.yml`
(new, manual) — the measurement. **WINDOW_GAMES = 14 IS A GUESS AND IS
LABELLED AS ONE** (`window_is_measured: false`, and the caption says
"provisional" until it flips). The probe answers the forecast question
— given a bat started N of the last W, how often does he start the NEXT
one — across windows 7/14/21, with the hand split on and off, against
the naive baseline "he started last game". **If the rate does not beat
that baseline, drop the column and keep showing last game's nine.**
Same trap as the HR Edge 11.9% baseline: any plausible method clears a
bar nobody checked.

### 4. TWO CONTROLS CAME BACK GREEN, AND WHY

Both were caused by the perf fix in section 5, and both are standing
rules biting again.

**A duplicated guard is a half-tested guard.** After the rewrite, the
`not team` check existed in BOTH `start_rate` and `_lookup`. Breaking
`_lookup`'s copy left the suite green, because the test only ever
called `start_rate` — while `attach()`, the function the Game Card
actually uses, goes through `_lookup`. One guard now, in `_lookup`, and
the test exercises both entry points.

**A test that clears a cache by hand cannot test that the cache
notices.** The memo control stayed green because the fixture called
`clear_cache()` before every read — it told the memo to forget instead
of checking it noticed. The new check rewrites the file and re-reads
WITHOUT clearing. That is rule 4 in its exact documented form: a
control that did not modify anything is not a passing control, and a
fixture that cannot tell the two behaviours apart proves nothing.

### 5. THE FEATURE WAS 19 MS PER CARD BEFORE IT SHIPPED

First version wrapped the file read in `st.cache_data` and parsed the
JSON per call. On a real-sized file (30 teams, ~1,000 bats, 110 KB),
attaching one nine-man lineup cost **19.03 ms** — nine asks, nine full
league parses.

`st.cache_data` is the wrong tool one layer down: it SERIALISES what it
stores, so even a cached dict is re-unpickled per call and the 110 KB
is paid again. Replaced with a plain memo keyed on
(path, mtime_ns, size), plus resolving the team once for the lineup
instead of once per bat.

    attach + caption per card:  19.03 ms  ->  0.049 ms
    first read, cold:            2.17 ms

`roster.py` already keeps a response memo below `st.cache_data` for the
same reason. **Generalise: st.cache_data is for expensive results, not
for a file you are about to read nine times in a row.**

### FILES TOUCHED, 2026-08-17 (2)

    lineup_lock_precompute.py                 NEW  nightly builder
    lineup_lock_probe.py                      NEW  the measurement
    app/engines/lineup_lock.py                NEW  reader only
    app/views/GameCard.py                     projected-lineup caption
    .github/workflows/nightly-data.yml        build + commit steps
    .github/workflows/lineup-lock-probe.yml   NEW  manual
    tests/test_lineup_lock.py                 NEW

Suite 106 -> 107.

### NEXT — IN ORDER

1. **Run the probe.** Until it has, the caption says provisional and it
   should. Set WINDOW_GAMES from the widest spread that still beats the
   naive baseline, then flip `window_is_measured` to True.
2. **If the hand split does not beat the flat rate, take it out.** It
   is complexity that has to earn its place.
3. Still standing from 08-16: **do not touch HR Edge.** Rule 10.
   `benchmark_probe.py` in 2-3 weeks.

---

---

## PICK UP HERE — two caches were smaller than a slate. 2026-08-17

**Suite 106, FAILING: none.** Six negative controls, all confirmed red
by EXIT CODE. No behaviour changed — this batch is entirely about the
site not re-doing work it has already done.

### 1. THE SAME CACHE BUG AS 08-16, ONE FILE OVER

`weak_spots_json` sat at `max_entries=16`. That was right when the only
consumer was the weak-spots expander on the card in front of you. It is
not right now, because the function gained callers and nobody resized
it:

  1. the weak-spots quadrant       (_render_pitcher_detail)
  2. the per-slot leak panel       (GameCard, sorted by leak)
  3. edge.py's zone-fit component, via `zone_band_xslg` — which runs
     PER BATTER, so every rated bat asks for its pitcher again

Measured on a 30-starter slate: browsing the slate and then going back
to the first eight starters cost **291 ms of pure recomputation, against
1.6 ms warm**, because all eight had been evicted. Raised to 256. The
payload is a 2.4 KB JSON string, so that is ~0.6 MB — free next to the
frame caches.

**This is the second time in two days a fix reached one consumer and
missed another,** and the 08-16 entry says so in its own words about
the arsenal window and the wind arrow. The pattern is not "I forgot a
file". It is that the guard was written against the callers I knew
about.

### 2. SO THE CACHE TEST NOW WALKS THE GLOB

`tests/test_cache_sizing` checked four batter caches BY NAME. It was
green through all 291 ms of the above, because `weak_spots_json` was
not one of the four.

Rewritten to parse every `@st.cache_data` under `app/engines` out of the
AST and apply the rule: **a cache keyed on a player id must hold the
players one slate can put through it** — 300 bats, 150 arms. A new
engine is covered the day it is written.

It found one on its first run that I had not: `get_first_pitch_swing`
at 256, just under a slate, and keyed on window and side as well as
batter. Raised to 512.

Two more per-player caches raised, both network-backed, where a miss is
a statsapi round-trip rather than a disk read:

    batter_trends._game_log_json    32 -> 512
    pitcher_trends._game_log_json   32 -> 256

`pitcher_trends._game_log_json` also took its parameter as `batter_id`,
copied from batter_trends, on a function that only ever receives a
pitcher. Renamed — standing rule 9, a right value under a wrong label.

**The one exemption carries its own kill switch.** `_k_vs_team_json`
stays at 64 because only its own module calls it and only about
tonight's probables (~30 arms). The test asserts that condition: the
day anything outside `k_projection.py` calls it, the exemption is void
and the full floor applies. An exemption without a condition is how
these numbers rot in the first place.

### 3. THE TRIM RAN ON FILES THE NIGHTLY HAD ALREADY TRIMMED

`_read_local_parquet` carried a comment claiming the trim "costs
nothing when the file is already trimmed". Measured, it does:
`df[keep].copy()` copies the whole frame whether or not anything needs
changing.

    pd.read_parquet on a nightly file    3.4 ms
    _trim_and_downcast on that frame     0.8 ms   <- pure waste
    the new _conforms check              0.1 ms

New `_conforms()` short-circuits when the frame is already exactly what
the slow path would return. **16% off every precomputed read, ~0.24 s
per cold board pass over 300 batters.** Small. Free. Not the headline.

Two things about it worth keeping:

- **The fast path returns the input frame, uncopied,** and that is only
  safe because both call sites hand it a frame they just constructed,
  and both consumers are `st.cache_data` (which serialises, so callers
  get their own object regardless). Verified empirically — mutating a
  returned frame does not leak into a later cache read. A third call
  site passing a shared frame must copy first; the docstring says so.
- **`_conforms` compares column ORDER,** so it depends on
  `precompute.ENGINE_COLS` and `statcast_engine._KEEP_COLS` staying in
  step. If they diverge the check fails on every real file, the fast
  path silently stops firing, and nothing breaks — the site just goes
  back to the old cost with no symptom. `tests/test_trim_fast_path`
  compares the two modules' own literals so that cannot happen quietly.

### 4. WHAT I MEASURED AND DID NOT BUILD

**Threaded parquet reads.** The obvious next idea, and it is wrong here:
4 and 8 workers over 200 batter files came back at 0.78x and 0.96x —
SLOWER than serial. The read is CPU-bound (decompress plus downcast)
and Render free tier is one core. Do not revisit without a bigger box.

**`_get_batter_df` memory.** Not a bug, but the number to know if OOM
ever comes back: the payload is ~230 KB per batter, so 450 entries is
**~100 MB**, and `_get_pitcher_df` at 180 is another ~50 MB. The frame
caches ARE the memory profile; every small cache raised in this batch
is a rounding error against them. If the 512 MB ceiling gets tight
again, that is the line item — not the JSON caches.

### FILES TOUCHED, 2026-08-17

    app/engines/statcast_engine.py    _conforms + fast path, first_pitch_swing 512
    app/engines/pitcher_weakspots.py  weak_spots_json 16 -> 256
    app/engines/batter_trends.py      _game_log_json 32 -> 512
    app/engines/pitcher_trends.py     _game_log_json 32 -> 256, param renamed
    tests/test_cache_sizing.py        REWRITTEN - AST glob over every cache
    tests/test_trim_fast_path.py      NEW

Suite 105 -> 106.

**ROTATED IN THIS BATCH.** Adding this entry took the file to 1,408
lines and `tests/test_handoff_size` failed, as designed. The two oldest
entries (2026-08-12 "last" and "night") moved to `HANDOFF_ARCHIVE.md`:
back to 12 entries, 1,305 lines. Rules untouched.

### STILL TRUE FROM 08-16

Nothing is queued and that is deliberate. `benchmark_probe.py` is the
thing to run. **Do NOT refit weights, move floors, or change the cap** —
standing rule 10. Worth knowing while you wait: HR Edge has gone 2-for-19
across 08-12 through 08-15, which is exactly the stretch rule 10 was
written for. At a 12% base rate that is indistinguishable from noise,
and changing anything now resets the clock.

---

---

## PICK UP HERE — arsenal freshness, cross-board tokens, morning wind. 2026-08-16

**Suite 105, FAILING: none.** Everything below shipped with negative
controls confirmed red.

### 1. THE ARSENAL WAS STALE, AND IN THREE PLACES AT ONCE

`get_weak_spots` read usage and damage off the SAME window, which forces
a bad trade either way:

  season only -> damage well-sampled, USAGE STALE. A pitcher who
                 scrapped his curve in June still showed 16% curveballs.
  recent only -> usage current, DAMAGE COLLAPSES. The floor is 150
                 pitches / 35 batted balls per pitch type and thirty
                 days does not clear it for anything but a fastball.

**Fixed by giving them different windows: rank by 30-day usage, rate on
season damage.** Usage is a proportion and settles in ~450 pitches;
damage is a rate over batted balls and needs the year. Both are
published per pitch (`usage`, `usage_recent`, `usage_drift`) because THE
GAP IS THE SIGNAL — 7% on the season and 18% over the last month is a
pitcher who changed something, shown as `+11 pts` on the chart.

**Top 3 are marked, never truncated.** A fourth pitch thrown 9% still
leaves the yard, and a pitch a pitcher has just ADDED appears at the
bottom of that list before it appears anywhere else on the site.

**THE PART I GOT WRONG FIRST.** I fixed the weak-spot quadrant and
called it done. There are THREE arsenal displays on the Game Card — the
quadrant, "Both Starters — Arsenal Comparison", and the usage pills —
and the other two still read season usage, so one card could say 13%
sweeper in one panel and 17% in another. Now `Pitch Arsenal` in
statcast_engine is the single 30-day source all three read, with
`Pitch Arsenal Season` kept alongside for the drift number.
`ARSENAL_USAGE_DAYS` and `USAGE_DAYS` are both 30 and a test fails if
they drift apart.

Guarded by `tests/test_arsenal_freshness`.

Layout fixes in the same batch: labels no longer collide (they flip
below the bubble when the slot above is taken), the caption wraps to two
lines instead of running off the viewBox, and edge labels anchor inward.

### 2. CROSS-BOARD TOKENS — and the outage they caused

New `Boards` column on the lineup table: `HR13 · H4` means 13th on HR
Edge, 4th on Daily 13. Blank when a bat is on no board, which is most of
them — blank rather than a dash, because a column of dashes reads as
missing data instead of a clean no.

**THIS TOOK THE GAME CARD DOWN ON ITS FIRST DEPLOY.** The first version
called `get_hr_edge_board()` and `get_daily_13()` directly, on my claim
that both were "already built and cached for the slate". That is only
true if the reader visited those pages first. Landing on a Game Card
cold, it rebuilt the entire HR Edge board — ~270 rated bats — and
scanned the league for Daily 13 before a single row could draw. Both
boards cache with `show_spinner=False`, so the page just sat blank: no
error, no spinner, nothing.

**`board_ranks(allow_build=False)` is now the default** and reads today's
published picks out of `calibration.json` — one file read, ~27ms, and
the SAME list the site published so a token can never disagree with the
board it names. Live building is behind `allow_build=True`.

Cost of the cheap path: ranks 1-5 per board rather than up to 25. If
deeper ranks are wanted, the honest fix is having the nightly write a
fuller index — NOT rebuilding during a render.

Guarded by `tests/test_board_ranks` — it asserts the default cannot
build, that every build sits behind the guard, and that "today" resolves
in Eastern (without that, after 8pm ET it reads tomorrow's empty entry
and every token silently vanishes).

**Generalise this:** a convenience column must never be able to build
anything. Anything decorating a page has to read, not compute.

### 3. WIND ARROWS NOW WORK IN THE MORNING

MLB does not publish `gameData.weather` until close to first pitch, so a
card opened at 8am had only an NWS compass forecast. Two failures:

- **The grade ignored it.** `_hr_weather` was handed `g["weather_wind"]`
  — MLB only — while `_wind_raw` (computed four lines above WITH the
  forecast fallback) went unused. Temperature fell back correctly, wind
  did not, so a morning card showed a real temperature beside "wind
  pending official".
- **The arrow pointed at real-world north.** A compass forecast drew a
  rose at its true bearing: correct, and useless for knowing whether a
  ball carries.

Both were already solvable. `wind_engine` carries the home-plate-to-
centre-field bearing for 29 parks and **was already resolving these same
forecasts to score them elsewhere on the site** — the Weather Board
called a wind "pending" while HR Edge had scored it. New
`wind_engine.field_angle()` returns the resolved field direction so the
arrow points the way the grade is reasoning.

    SW 12 mph -> Wrigley    0 deg   straight out
    SW 12 mph -> Comerica -112 deg  crosswind
    NE 12 mph -> Wrigley  +180 deg  straight in

Guarded by `tests/test_wind_forecast_arrow`.

**AND THE SAME MISS HAPPENED AGAIN, ONE FILE OVER.** The Weather Board
was fixed and the Game Card was not — its conditions strip has its own
`wind_arrow` call and was not passing the park, so the identical
forecast resolved on one page and drew a neutral swirl on the other.
That is the SECOND time in two days a fix reached one consumer and
silently missed another (the arsenal window was fixed in one of three
panels the same way).

So the guard is not "check the two places I know about":
`tests/test_wind_forecast_arrow` now walks every `.py` under `app/` and
fails on any `wind_arrow()` call without `home_team`. A call without it
cannot work in the morning, which is when the wind read matters most.

**When a fix has multiple call sites, grep for all of them before
declaring it done, and write the test against the glob rather than the
known callers.**

Resolved forecasts still render DASHED — the direction is right now, the
fact that it is a forecast has not changed. An official field-relative
string still wins when it arrives: measured beats modelled, and a test
pins that order.

### 4. CACHE SIZING — a caller count doubled and nobody resized

`get_batter_iso_vs_hand` sat at `max_entries=64`, correct when
pen_context was its only caller. The platoon term (2026-08-13) calls it
TWICE per batter, once per hand, so a full slate is ~600 lookups against
64 slots. Near-total thrash, and **every miss reads that batter's whole
parquet from disk.** Raised to 1024, same for
`get_batter_profile_windowed` (season + l15 per batter is ~600 entries
against a 384 cap).

A cache smaller than the working set does not fail — it evicts silently
and the page gets slower the longer you use it. `tests/test_cache_sizing`
now checks each per-batter cache against one slate.

**RULE: when a function gains a caller, re-size its cache.**

### 5. MEASURED, THEN NOT BUILT

Asked for a tiered cap — 2nd/3rd bat on a team must be within X of the
team leader. Measured it first:

    gap <=  5 behind leader:  9.4%   |  gap >  5:  7.8%
    gap <= 20:                7.5%   |  gap > 20: 12.5%

**No signal, and the direction flips with the threshold.** Building it
would have meant picking a number that looked principled and was not.
Not built. (8 homers across 96 teammate bats — nowhere near enough
either way.)

### 6. BENCHMARK — the Results page baseline is too easy

`benchmark_probe.py` (new, reads the research log, no nightly step).

HR Edge is 19/89 = 21.3% against the published 11.9% baseline, p=0.003.
**But 11.9% is every league starter including slap hitters**, and the
board picks sluggers — any power-sorted list clears that bar with no
model in it. The probe runs the honest comparison: model top five vs
naive top fives (ISO, HR/FB, SLG, Brl/PA, HH%) from the same pool on the
same nights.

Currently 2/10 vs 2/10. That is ten picks and means nothing. **Re-run in
2-3 weeks** — at five a night a month is ~150 an arm.

### FILES TOUCHED, 2026-08-15 to 08-16

    app/engines/statcast_engine.py   arsenal source + cache sizing
    app/engines/pitcher_weakspots.py usage window split
    app/engines/weakspot_view.py     labels, caption, recent-usage plot
    app/engines/board_ranks.py       NEW - cross-board tokens
    app/engines/wind_engine.py       NEW field_angle()
    app/engines/weather_icons.py     forecast arrows
    app/views/GameCard.py            Boards column
    app/views/Weather_Board.py       forecast wind to grade AND arrow
    benchmark_probe.py               NEW - model vs naive lists
    tests/test_cache_sizing.py             NEW
    tests/test_arsenal_freshness.py        NEW
    tests/test_board_ranks.py              NEW
    tests/test_wind_forecast_arrow.py      NEW

Suite went 102 -> 105.

**NOT in the repo:** `SITE_CAPABILITIES.md` was written this session as a
briefing doc for a separate assistant working on the YouTube side. It
describes what the site offers and its honest limits, with no strategy in
it. Commit it if that hand-off is worth keeping; it goes stale the moment
the model changes materially.

### WHERE THE RECORD STANDS

    HR Edge   19/89  = 21.3%  vs 11.9% published baseline  (p=0.003)
    Daily 13  133/200 = 66.5% vs 62% baseline

Both are ahead. Neither is settled — and see section 6 above for why the
HR Edge baseline is the easy opponent.

### NEXT — AND THE ANSWER IS MOSTLY "NOT YET"

**Nothing is queued, and that is deliberate.** The research log records
~270 rated bats a night with season AND l15/l5 windows plus the graded
outcome. It needs another 2-3 weeks before anything is tuned. Until
then:

- `benchmark_probe.py` is the thing to run — model vs naive lists.
- Do NOT refit weights, move floors, or change the cap. At a 12% base
  rate a bad week and a broken model look identical, and every change
  resets the clock. This is standing rule 10 and it is the one most
  likely to get ignored.

**Open items, none urgent:**

- **Bullpen weak spots.** `get_weak_spots(pitcher_id)` already works on
  relievers — nothing in it is starter-specific, and the sample floors
  drop the TTO/slot sections on their own because a reliever never
  clears 60 BBE facing the order once. Needs a view that aggregates the
  pen as ONE arm, weighted by innings and split by hand.
- **Custom floor sets.** `hr_floors` already computes 9 floors and
  `evaluate()` takes any subset, so a "highlight bats meeting MY floors"
  feature is small. The trap: a self-chosen floor set is unfalsifiable —
  you pick floors that light up bats you already like. The honest
  version logs each saved set alongside the boards so it gets a hit rate
  against the baseline and can be WRONG.
- **Research page part 2.** Part 1 shipped (`build_player_game_logs`
  writes one row per player per game so a threshold moves live instead
  of being baked in). Part 2 is the view. Open decision: where saved
  filter presets live — `streamlit_authenticator` gives a username to
  key on, so it is a storage question, not a feasibility one.

---

## PICK UP HERE — column order derived from the model's weights. 2026-08-14 (3)

**2 files (1 new test). Suite 100, FAILING: none.** Four controls red.

### THE ORDER WAS AN ACCIDENT

Lineup columns rendered in whatever order `_stat_row` happened to
insert. The six volume and distance columns went in right after Form and
pushed **Brl/PA — 28% of HR Score on its own — out past ten others**, so
a reader scanning left to right met batted-ball distance before the
thing the score is mostly made of.

### THE ANSWER IS NOT TASTE

`engines/top_plays` multiplies out to a real ranking:

    Brl/PA     28%   POWER    .40 x .70
    FB95%      18%   CONVERGE .30 x .60
    EV90       12%   POWER    .40 x .30
    Clears%    12%   CONVERGE .30 x .40
    HRWindow%  11%   LAUNCH   .22 x .50
    PullAir%   11%   LAUNCH   .22 x .50

`_COL_ORDER` in GameCard puts the model's verdicts first, then the
scored inputs HEAVIEST FIRST, then outcomes, then contact quality, then
volume/distance, then the raw form deltas. Left to right is the score's
own reasoning in its own order.

**AND IT MOVES WITH THE WEIGHTS.** When the research log has enough
graded outcomes to refit them, this order follows — which is the entire
reason it is derived rather than typed. `tests/test_column_order` reads
`_W_POWER` etc. out of top_plays and asserts the on-screen order matches
what they multiply out to, so a refit that forgets the table fails a
test instead of shipping a stale layout.

Two smaller rules pinned there:

- **HR and NearHR stay adjacent.** The PAIR is the read — 3 homers
  against 12 near misses is a different hitter from 12 against 3, and
  splitting them destroys the comparison NearHR exists for.
- **A column absent from `_COL_ORDER` still renders**, at the end.
  Dropping one silently is how a stat vanishes and nobody notices for a
  month.

### CONTROL LESSON, AGAIN

C1 (reverse the scored inputs) reported GREEN on its first run because
the shell heredoc turned `\n` into a literal backslash-n and the edit
never applied — "no match" scrolled past above a green line. **A control
that did not modify anything is not a passing control.** Re-fired with a
real newline: red.

### NEXT
Nothing. The research log needs weeks. Re-run mlb_form_probe /
mlb_platoon_probe / mlb_weakspot_probe every few weeks.

---

---

## PICK UP HERE — six new columns, weak-spot gem wired. 2026-08-14 (2)

**7 files (1 new test). Suite 99, FAILING: none.** Four controls red.

### THE WEAK-SPOT PANEL WAS HALF-FINISHED

`slot_rows` shipped in engines/weakspot_view and **was never called**.
The "Weak spot vs this lineup" section in GameCard still built its own
list in batting order 1-9 — the roster-printout problem the function was
written to fix.

Now wired. Slots are SORTED BY LEAK, so the top rows ARE the answer
instead of nine numbers to scan, and slots below the sample floor drop
out entirely rather than rendering an empty track. The caption says the
ordering out loud and states the caveat that makes the join necessary: a
slot line partly reflects WHICH hitters have batted there, which is
exactly why it is shown against tonight's order rather than alone.

Import moved to module scope — it is used ~1,700 lines from the function
that had the local import.

### SIX NEW COLUMNS ON THE LINEUP TABLE

| column | what it answers | needs a re-pull |
|---|---|---|
| **HR** | season home runs | no |
| **NearHR** | hit hard enough AND at an angle to leave, and did not | no |
| **L5 PA/G** | how many swings he actually gets | no |
| **AvgDist / 300+ / 350+** | how FAR his contact travels | **yes** |

**NEAR HR reuses `in_window`** — the same launch window the LAUNCH axis
uses — rather than inventing a second threshold, so a near miss and a
home-run trajectory are the same shape by construction. Read against HR
as a PAIR: 1 home run against 60 near misses is a hitter the ball is not
falling for; 26 against 0 is one who has cashed everything.

**L5 PA/G is the volume column.** Every other number on that table is a
RATE, and a bat hitting ninth simply gets fewer chances than one hitting
second. Built from the per-game lines `build_player_game_logs` already
writes — factored into `_player_game_logs()` so build_hr_metrics does
not depend on another function's side effect or on ordering in main().

**`hit_distance_sc` added to ENGINE_COLS and _KEEP_COLS.** Only
populates going forward, so historical rows are NaN — and they must STAY
NaN. A 0 in a count column is indistinguishable from a hitter who
genuinely never cleared 300 feet. Control C3 makes it 0 and goes red.

### ON FORM — WHY YOURS REACHES 98 AND A COMPETITOR'S TOPS OUT NEAR 69

Not a bug, a different measurement. **A percentile is uniform by
construction**: rank 502 hitters and somebody is at 98 and somebody is
at 4, every night. Their column clusters 41-69, which is the shape of a
RATE, not a rank.

The trade, stated plainly:
- **ours always discriminates** — guaranteed spread, no night where
  everyone looks alike
- **theirs is comparable across nights** — 62% means the same in April

**The weakness in ours worth knowing:** on a night when nobody is
moving, the 98th-percentile bat may be barely above his own baseline and
still read 98%. The percentile ranks; it cannot size. That is what dEV
and dHH% are for, and why keeping them was right. Read together: 96%
with dEV +1.7 is a real move, 96% with +0.2 is a technicality.

### FIXTURE LESSONS (both cost a cycle here)

- `_mask()` rejects a scalar from a missing column, so a fixture must
  carry EVERY column the builder reads, not just the ones under test.
- **A control that cannot distinguish the two behaviours stays green.**
  C4 (L5 PA/G over all games instead of the last five) passed twice
  because every fixture game had the same PA count — last-five and
  all-games gave the identical mean. Only games of DIFFERENT sizes
  (8 PA x7 then 4 PA x5) made it fire.

### NEXT
Nothing structural. The research log needs weeks. Re-run
mlb_form_probe / mlb_platoon_probe / mlb_weakspot_probe every few weeks;
distributions drift.

---

## PICK UP HERE — weak spots redrawn, thresholds measured. 2026-08-14

**5 files (2 new). Suite 96, FAILING: none.** Six controls red.

### THE THRESHOLDS WERE FLAGGING 40% OF EVERYTHING

`mlb_weakspot_probe.py`, 5,032 buckets across 451 pitchers — every
bucket the panel actually draws:

    10th   25th   median   75th   90th
   0.394  0.453   0.523   0.598  0.675

At `XSLG_HOT = 0.550` the panel flagged **40.2%** of buckets as "hitters
do real damage here". A phrase that marks the dangerous QUARTER cannot
apply to two buckets in five: a panel where nearly half the bars are red
says nothing about WHERE a pitcher gets hurt, which is its only job.

xSLG measured ON CONTACT excludes strikeouts, so it sits far above the
per-PA figure people quote. 0.550 sat near the MIDDLE of this
distribution, not near its top.

Now the measured 75th and 25th: `XSLG_HOT = 0.598`, `XSLG_COLD = 0.453`.

**Fifth scale on this site set by eye.** Clears%, FB95%, HRWindow% and an
EV floor were the others — all measured, all wrong, three unreachable at
one end. Re-run the probe every few weeks.

### THE BARS ARE GONE — `app/engines/weakspot_view.py`

Nineteen horizontal bars, no shape. Three of the groups were the wrong
form for their data:

- **A pitch type carries TWO numbers** — usage and damage. A bar draws
  one, so usage was demoted to a subtitle where it stopped being
  comparable across pitches.
- **Up/middle/down is a strike zone** that was being drawn sideways.
- **Times through the order is a three-point trend** drawn as three
  unconnected bars, which hides the only thing it says.

Replaced by:

| panel | why |
|---|---|
| `arsenal_svg` | usage on x, damage on y, bubble area = batted balls. Position answers the question — top right is "thrown often, gets hit", the only quadrant worth acting on |
| `zone_svg` | up / middle / down stacked as an actual zone, shaded by damage |
| `tto_svg` | three passes as a connected line; the SHAPE is the finding |

Pitches under the sample floor are **named** underneath rather than
dropped — "he throws a sweeper 9% of the time and we cannot rate it" is
worth knowing, and omitting it makes the arsenal look smaller than it is.

These are SVG STRINGS, not Streamlit widgets: one markdown call instead
of ~19 nested column layouts, and the whole thing is unit-testable
without a Streamlit runtime. The old version could not be.

### THE SLOT PANEL BECAME THE GEM

The flat 1-9 slot list is gone from the weak-spots card entirely. Nine
slots in batting order is a roster printout, and the panel's own caveat
admits a slot line partly reflects WHICH hitters batted there rather
than the pitcher — close to unactionable alone.

`slot_rows()` **sorts by leak** and joins to tonight's lineup. That
ordering is the change: sorted by damage, the top rows ARE the answer
instead of something to scan for. And the join answers the caveat — the
claim is no longer "he is bad at slot 4", it is "the soft spots in this
order line up with these bats tonight", which is true whatever causes
the softness. Unmeasured slots drop out rather than rendering empty.

The "vs this lineup" section in GameCard (~line 2020) already did the
join; it now has the sorted, hitter-joined rows to draw.

### AN EXISTING TEST HAD TO CHANGE, AND WHY THAT WAS RIGHT

`test_gamecard_ui` asserted "every group uses the same row unit"
(`_ws_group(` >= 5). Correct for a bar stack: one shape, repeated, no
hand-rolled variants. Wrong now that three groups are deliberately
spatial.

The rule it was really protecting — **don't hand-roll a new visual
language inline in the view** — still holds and is what it asserts now:
the panels come from one engine module, the view contains no `<svg>` of
its own, and whatever stays a bar still goes through the one bar
renderer. Changed rather than deleted.

### ALSO

- WNBA combo tabs (Pts+Reb / Pts+Ast / Reb+Ast) lost their colour
  because `f"wnba_{label}_{side}"` put a **`+`** into the CSS selector,
  which is not a legal identifier — the browser discarded the whole rule
  block. Sanitised in `render_html_table`; two cases pin it.
- `AvgEV` and `Form` are on the HR Edge board with measured scales.
  Form reads AvgEV and HH% only, per-input bands 7.3% and 48%.
- Cap is `GAME_CAP = 3`, `CAP_UNIT = "team"` — looser than 2-per-game by
  design; both constants in one place to revert.

### NEXT
Nothing structural. The research log needs weeks. `mlb_form_probe` and
`mlb_platoon_probe` are in the repo; re-run every few weeks.

---

## PICK UP HERE — slam_engine.py was overwritten with statcast_engine.py. Restored from git. 2026-08-13 (3)

**3 files (1 new test). Suite 94, FAILING: none.** Control confirmed red
against the break.

### THE SYMPTOM

    ImportError: cannot import name 'slam_from_profile'
                 from 'engines.slam_engine'
    app/views/GameCard.py, line 38

Whole page down in production, found by a user.

### THE CAUSE — not a rename, a clobber

    commit dd9f481  Thu Aug 13 17:17:52 2026
    Update fmt.Println message from 'Hello' to 'Goodbye'
    app/engines/slam_engine.py | 1730 +++++++++++++++++++++++++++++---
    1 file changed, 1618 insertions(+), 112 deletions(-)

A 112-line engine replaced by 1,730 lines, under a commit message from
some other language's tutorial. `diff` against `statcast_engine.py`
returns ONE hunk: the seventeen-line, three-column addition dated today
(`swing_length`, `bat_score`, `post_bat_score`). Those columns belonged
in `statcast_engine._KEEP_COLS`. What was actually written was
statcast_engine's entire contents, plus the columns, into slam_engine.py.

`slam_from_profile` was not renamed and did not move. It, and
`_league_hrfb`, were deleted. Nothing in the repo documents SLAM's
formula either — `grep -i slam` across HANDOFF.md, README.md and
READING_THE_BOARDS.md returns zero lines — so there was no path to
rebuilding it from the working tree. **Only git had it.**

Two already-red tests were downstream of this one commit:
`test_league_anchors` (`slam_engine no longer reads the measured
anchor` — `_league_hrfb` gone with the file) and `test_columns` (`build
writes columns the engine discards` — the addition landed in the wrong
file, so the nightly wrote three columns statcast_engine threw away).

### THE FIX

    git show --stat dd9f481                       # confirm the clobber
    git show 95614a4:app/engines/slam_engine.py \
      | grep -n "def slam_from_profile\|def _league_hrfb"
    git checkout 95614a4 -- app/engines/slam_engine.py

`95614a4` ("Refactor slam_engine.py by removing
compute_slam_all_windows") is the last commit that touched the file
before dd9f481. Both functions verified present — `_league_hrfb` at 45,
`slam_from_profile` at 59 — BEFORE the checkout, not after.
`test_league_anchors` green immediately: both engines read the same
anchor, a measured value is used when present, neither scores against
the raw literal.

**No tourniquet shipped.** A guarded import with a stub returning `{}`
was written and held while history was checked; the restore made it
unnecessary and it was thrown away rather than committed. A permanent
stub is an empty panel that looks like measured data.

### WHAT SHIPPED BESIDE THE RESTORE

**1. `app/engines/statcast_engine.py`** — the three columns, verbatim
with their comment, in the file they were meant for. `test_columns`
green. Matters tonight: they only populate going forward.

**2. `app/views/GameCard.py`** — one line.
`tier = matchup_tier(slam) if slam is not None else None`. It previously
fed `0.0` into `matchup_tier`, which returns **"Weak"** — a fabricated
read on a bat that was never measured, sitting in the same column as
tiers that were. Two lines above, SLAM itself already renders as an em
dash in exactly that case. Matchup is derived from SLAM; a missing SLAM
now blanks both. Unrelated to the outage, found while reading the path.

**3. `tests/test_view_engine_imports.py` — NEW. The control.**
Checks via `ast` that every name in every `from engines.X import ...`
across `app/views/` exists in that engine — 183 imports today. Reads
both sides as source, so no streamlit and no data archive; runs bare.

Two neighbours existed and neither covers this case.
`test_view_imports.py` checks that every name a view CALLS is bound
somewhere in that view — it passes on this break, because the import
line was present and correctly spelled; the name it asked for is what
stopped existing. `test_probe_imports.py` guards the probes' reach into
engine internals, the cheaper direction: a broken probe is noticed by
whoever runs it, a broken view is a dead page in production.

Negative control confirmed against the clobbered tree:

    BROKEN: GameCard.py imports slam_from_profile from
            engines.slam_engine — that name does not exist

`KNOWN_TOURNIQUETS` is deliberately empty. Any `except ImportError`
fallback added to a view must be listed there, and the test fails both
ways — unlisted fallback appears, or a listed one starts resolving again
and the dead stub is still sitting in front of it.

### THE RULE THIS ADDS

**A whole-file write is a deletion of everything in that file.**
The three-column edit was correct, small, and reviewed. It went to the
wrong path and cost the SLAM engine, because writing a file replaces it
— an edit that only ADDS lines cannot do this. Prefer targeted edits;
when a full-file write is unavoidable, diff against what is on disk
first. `diff` would have shown 1,618 unexplained insertions in a
seventeen-line change, and so would `git show --stat` before the push.

**Corollary, from a near-miss the same night:** the new test was first
written as `tests/test_view_imports.py`, which already existed and does
something different. Check the directory before naming a file. Same
failure, one directory over.

---

## PICK UP HERE — Daily 13 was picking bench bats, and the grader was mislabelling starters. 2026-08-13 (2)

**4 files (1 new test). Suite 92, FAILING: none.** Four controls red.

### THE NUMBER THAT STARTED IT

    daily13   221 picks | hit 133  miss 67  dnp 16 (7.2%)
    hr_edge    79 picks | hit  18  miss 61  dnp  0 (0.0%)
    potd       17 picks | hit   8  miss  9  dnp  0 (0.0%)

One Daily 13 slot in fourteen went to someone who never appeared, while
two other boards had ZERO across 96 picks. That gap is the whole story
and it had two separate causes.

### CAUSE 1 — the fallback pool was a 26-man ROSTER

`get_confirmed_lineup` failing dropped Daily 13 to
`get_live_team_roster`, which contains every bench bat and backup
catcher. The recency cutoff is a weak filter: a backup who started twice
last week clears it.

HR Edge and Player of the Day fall back to the last STARTING LINEUP —
nine men who start. That is the entire difference in the table above.

Daily 13 now does the same, with the roster kept as a last resort for a
team with no posted lineup to fall back on at all.

### CAUSE 2 — a starter was being recorded as a DNP

**James McCann appeared ungraded on two Daily 13 days while playing —
and homering — for Arizona.** So the 7.2% is not purely bench bats;
some of it is real starters the grader could not find.

`_mlb_line` read **`stats[0]`** and ignored every other entry. A player
who changes teams mid-season can come back as more than one, so every
game after the move was invisible. Now every entry's splits are read.

And there was no way to say *"the API answered, he wasn't there."* A
timeout, a rate limit and a genuine bench night all returned None, were
held open three days, then closed `dnp` — identical permanent records
for completely different events.

Three returns now:

| return | meaning | grade() does |
|---|---|---|
| dict | he played | grade it |
| `DID_NOT_PLAY` | API answered, not in his log | close `dnp` at once |
| `None` | request failed | hold, retry |

A pick still closed after FINALIZE_AFTER_DAYS with no answer gets
`dnp_reason` and prints a warning naming the player. **A collection
failure must be visible, not filed under the same word as a bench
night.**

### WHAT WAS NOT A BUG

The three "ungraded" picks from 2026-08-12 are one day old and inside
the three-day window by design. Closing early is what poisoned whole
days before. They resolve on their own.

### WORTH SEEING

**Daily 13 is 133 of 200 resolved — 66.5% against a 62% baseline, over
200 picks.** That is the strongest evidence on the site, and it is
currently buried under a board that reads "8/13" on a day where three
picks had not resolved.

### NEXT
Research page part 2. Then the calibration bands — score to observed
rate from the research log, which is what turns a score into something
a subscriber can act on. Do not tune weights before that exists.

---

## PICK UP HERE — the record was grading the 1 PM board. 2026-08-13

**5 files (1 new test). Suite 91, FAILING: none.** Four controls red.

### THE RECORD AND THE BOARD WERE DIFFERENT LISTS

hr_edge graded FOUR picks on 2026-08-12 — Alonso, Schwarber, Harper,
Encarnacion-Strand, all miss. The user reported seeing Ohtani, Carroll
and Riley in the top 5. Both were right.

Reconstructed from the 270-row research log, the board's real ranking:

     1. Cal Raleigh     edge 100  raw 106.8
     2. Shohei Ohtani   edge 100  raw  99.7
     3. Pete Alonso     edge  99  raw  None
     4. Kyle Schwarber  edge  99  raw  None
     5. Austin Riley    edge  99  raw  98.7

**Four picks on a fifteen-game slate is two confirmed lineups at 1 PM
against a 2-per-game cap.** The record froze there and never looked
again.

### CAUSE 1 — stat=None IS A MARKET

    logged_markets = {p.get("stat") for p in existing["picks"]}
    fresh = [r for r in rows if r.get("stat") not in logged_markets]

hr_edge, daily13 and potd carry `stat=None` on every pick. After the
1 PM run `logged_markets == {None}`; at 5 and 7 PM every row was also
None, so `fresh` was empty. **Every single-market board froze at the
first run that produced anything.** The per-market rule was written for
the WNBA boards, which have five real markets, and silently froze the
MLB ones. The log said "every market already logged" — true, and
completely misleading.

Fixed: a board whose markets are all None REPLACES its picks each run.

**BUT REPLACEMENT ALONE WAS WRONG, and an existing test caught it.**
`test_calibration_picks.py` re-runs with a thinner board and asserts the
fuller one survives — retry safety is what three daily runs are FOR, and
plain replacement traded it away: a 7 PM hiccup returning two games would
overwrite a good fifteen-game record. Guard is
`len(rows) >= len(existing["picks"])`. `>=` not `>`, because an
equal-sized evening board rests on more confirmed lineups and should win
a tie.

### CAUSE 2 — the board threw away every unconfirmed game

`get_hr_edge_board(confirmed_only=True)` was the default, so before a
lineup posted the game was simply absent. The list therefore APPEARED
through the afternoon rather than refining, and reordered wholesale under
anyone reading it.

`_lineup_for` already falls back to the team's last posted lineup,
already drops anyone since placed on the IL, and already reports
`confirmed=False` upward so the weaker claim stays visible. **That good
information was being discarded to avoid labelling it.**

Now: `confirmed_only=False` by default on both `get_hr_edge_board` and
`top_hr_edge`. Every game is rated from the morning. A **Lineup** column
reads CONFIRMED or *projected* per row, and the caption reads
"N of M lineups confirmed" with the fallback explained.

`get_confirmed_lineup` already has ttl=300, so a lineup posted at 5:32 is
on the board by 5:37. "Soonest possible" needed no work.

### WHAT THIS DOES AND DOES NOT SOLVE

Solved: the board no longer materialises out of nowhere, the record no
longer grades lunchtime, and a projected row is visibly a weaker claim.

**NOT solved: a projected row can still change.** A bat rated off
yesterday's card may not be in tonight's lineup at all. The badge makes
that visible; nothing makes it stop. The user considered per-window locks
(11 AM / 5:30 PM / 8 PM for the late West Coast games, and the same shape
for WNBA) and chose this instead — one always-complete list that refines,
rather than three locked ones. Revisit if projected rows prove unstable.

### NEXT
Research page part 2 (the view; presets storage still undecided). The
per-game log table builds on the next nightly. The research grader's
data-root fix is in — expect `graded 270 bat(s) for 2026-08-12`.

---

## PICK UP HERE — the research grader was reading the wrong data root. 2026-08-13

**3 files. Suite 90, FAILING: none.** Control red.

### 270 ROWS SAT UNGRADED FOR A DAY

The nightly ran and graded calibration for 2026-08-12 normally. The
research log did not grade a single row.

**precompute writes to `build_data/data/statcast/batters/`. The grader
read `app/data/statcast/batters/`.**

    OUT_ROOT = Path("build_data")                        precompute.py:62
    BATTER_DIR = ROOT / "app" / "data" / ...       hr_research_log.py:63

`app/data/` only exists once `fetch_data.py` unpacks the published
release asset — which happens on Render and in a Codespace and **never on
the CI runner**. So the grader found zero files, every lookup returned
"cannot tell", and the coverage guard refused to close the night.

**The guard worked exactly as designed.** It stopped 270 rows being
written as DNP against games that had been played. What it could not do
was say why: inside `_homered`, "no rows for this batter" and "no file
for this batter" are the same return value, and they mean opposite
things — a pull that has not caught up versus a path that is wrong.

### FIXED

- `BATTER_DIRS` is now a tuple, build_data first (freshest at grading
  time), app/data second (Codespace and Render).
- The refusal message now reports **how many bats had NO FILE AT ALL**
  and **which roots exist**, so the two causes are distinguishable from
  the log.

### THE TEST THAT WOULD HAVE CAUGHT IT — and why the other nine could not

Every existing case monkeypatches `BATTER_DIRS` to a temp directory. **A
fixture cannot test a constant it replaces.** Flipping the module back to
the broken single path left all nine green.

Case 10 compares the two modules' own literals: it reads `OUT_ROOT` and
`DATA_DIR` out of precompute's SOURCE and asserts one of the grader's
roots resolves to `<that>/batters`. Reads the source rather than
importing precompute, because precompute pulls in engines.hr_floors and
needs app/ on sys.path plus a streamlit shim — dragging an import graph
in to compare two string literals is how a test starts failing for
reasons unrelated to what it checks.

**Generalise this.** Any two modules agreeing on a filesystem path by
convention have this exposure, and no amount of behavioural testing finds
it. The metrics reader pointing at the wrong directory for weeks was the
same defect class.

### WHAT TO EXPECT ON THE NEXT NIGHTLY

`hr_research: graded 270 bat(s) for 2026-08-12` — the backlog clears in
one run, because grade() walks every ungraded date, not just yesterday.

### YESTERDAY'S RECORD, for the avoidance of doubt

hr_edge 2026-08-12: **0 for 4**, all four graded `miss` (Alonso,
Schwarber, Harper, Encarnacion-Strand). Four picks, not five — the
2-per-game cap on a thin slate, as designed.

Last four nights: 1/5, 1/5, 2/5, 0/4 = **4 of 19, ~21% against a 12%
baseline.** Ahead of the league rate, and nineteen picks.

---

---

## PICK UP HERE — every HTML table on the site shared one CSS selector. 2026-08-12 (late)

**3 files (1 new test). Suite 90, FAILING: none.** Three controls red.

### IT WAS NEVER THE COLOURS

Reported as "the WNBA FG%/3P% columns grade backwards": 56.7 FG% rendered
poor, 30.0 rendered elite, in a table captioned "higher is better".

**They were not inverted.** An inversion is still ordered, and this was
not — 0.0 rendered good on one team while 33.1 rendered elite on another.
No value-based theory fits, and three were killed by measurement before
the real one turned up:

1. Fractions vs percentages — dead. `fg_pct` runs 0.0-100.0 consistently.
2. Values arriving as strings — real (every stat column is `object`
   dtype by design, so numbers sit flush under left-aligned headers) but
   NOT the cause: `to_numeric` parses them, and the debug panel showed
   `FG%: min=30.0 max=56.7 nulls=0/14`.
3. The grader itself — dead, and decisively. Fed the exact 14-row Sky
   frame, the Styler returns ELITE for 56.7 and POOR for 30.0. Correct
   at both ends.

### THE ACTUAL CAUSE

pandas builds Styler selectors from `table_uuid`:

    #T_{uuid}_row0_col10 { background-image: ... }

`render_html_table` used `f"lc{key}"`, and **key defaults to `""`**. Of
24 call sites only 9 pass a key at all. Every keyless table emitted CSS
under `#T_lc_row*_col*` — identical selectors, equal specificity, so in
one DOM **the last table rendered wins for all of them.**

The WNBA team table is the worst case: it renders inside two nested
loops (once per prop tab, once per side) under a single hardcoded
`key="wnba_636"`, so a three-game slate painted dozens of grids all
claiming the same selectors. Every team's table wore the colours
computed for whichever rendered last. **GameCard has nine keyless tables
on one page** with the same collision.

That explains what nothing else could: FG% and 3P% matching each OTHER
within a row (both taking col10/col11 from a different table where those
landed in one tier), and MIN looking right most of the time (after the
same sort, minutes correlate by row position across teams, so the wrong
colours land plausibly).

**Every colour in every one of these tables has been wrong** — just
invisible in columns where teams happen to look alike.

### THE FIX

`uid = f"lc{key}_{next(_TABLE_SEQ)}"` — a module-level `itertools.count`.

**`key` is now a readable LABEL, not the uniqueness mechanism.** A
counter guarantees distinct selectors even when two callers pass the same
key or none. Uniqueness must not depend on every future caller
remembering to invent a name; this bug is the proof nobody sustains that.
The key survives in the uuid so devtools shows
`lcwnba_Points_away_7` rather than `lc_7`, and the WNBA call site now
passes `f"wnba_{label}_{side}"`.

No other call site needs touching — the counter covers them all.

### THE DIAGNOSTIC THAT FOUND IT

A temporary expander rendered ON THE PAGE (not to logs) printing
`df.columns`, dtype, nulls, min/max and samples. Removed in this commit.
Worth repeating as a technique: reading Render logs from a tablet is
worse than looking at the table already open, and it took one tap to
produce the `FG%: min=30.0 max=56.7` line that killed hypothesis 2.

### NEXT
Unchanged. Research page part 2 (the view, plus deciding where saved
filter presets live), then WNBA. The per-game log table builds on the
next nightly. Tomorrow's checkpoint is still
`hr_research: graded N bat(s) for 2026-08-12`.

---

---

## PICK UP HERE — dead code cleared, and what is deliberately NOT fixed. 2026-08-12 (close)

**5 files. Suite 88, FAILING: none.**

### DELETED, promised at the start of the day and not delivered until now

- `calibration.implied_pct()` — zero references anywhere including
  tests. It converted American odds to an implied percentage; nothing in
  this app has ever had a price to convert.
- `slate_guard.today_et()` — zero references, superseded by
  `today_for(league)`.

**Deleting `today_et` ORPHANED `EASTERN`,** which was its only consumer
and then sat defined-and-unused with a comment still pointing at it.
That is the shape this kind of cleanup usually takes: removing a
function leaves its constants behind, and the second pass is the one
people skip. `EASTERN` is gone too, and the comment that referenced it
now says which module actually holds one — slate_guard holds no timezone
of its own, every zone comes from the league table, so a league's
timezone is stated in exactly one place instead of two that can
disagree.

Also trimmed: `import json` in kbo_probables_probe, `timedelta` in
kbo_fragment_probe. The remaining `from __future__ import annotations`
hits in the scan are false positives.

### NOT FIXED, ON PURPOSE — read before "finishing" these

**1. The WNBA form band.** It saturates: 75th percentile of 3PM form is
94.9, the 90th is exactly 100. The defect is real and measured. The FIX
is not, because it requires choosing a new band, and the raw deviation
distribution needed to choose one honestly has not been printed yet —
`wnba_props_probe.py` now reports it (with the 10th percentile, so both
edges of a band are visible) but has not been re-run since.

Picking a nicer-looking number here is precisely what produced three
broken colour scales earlier today. **Run the probe, read the raw dev %
rows, then set the band per stat** — and consider whether a stat whose
typical line is 1.0 should use a percentage band at all.

**2. Consistency cannot reach 100 and form can.** Consistency tops out
near 70 league-wide. So the effective weight of form at the top of the
range exceeds its nominal 25%. Fixing this means rescaling a component,
which changes every WNBA score, and it should be done together with (1)
rather than twice.

**3. `hr_intent_pct` and `hr_threat_pct` are published and read by
nothing.** Verified this time: no dynamic `_pct` access exists in any
view. They are still LEFT IN — deleting parquet columns has downstream
reach this repo cannot see from a grep, and they cost almost nothing.
Decide deliberately, not as cleanup.

**4. The 103 `hr_research` rows logged before the afternoon fix** lack
`game_pk`, `edge_raw`, `AvgEV` and `floors_met`. Nothing to backfill:
the board state and the thresholds that produced them are gone. They
remain valid for score-versus-outcome.

### THE STATE TO COME BACK TO

Nothing is queued. `hr_research_log` runs at 1, 5 and 7 PM and grades
each morning after the nightly. The next real step is **three to four
weeks of graded bat-nights**, then refit the HR axis weights and re-set
the nine floors against outcomes instead of choosing them.

Everything decided today was decided by measurement, and the two things
above are unfinished for exactly that reason — there is no measurement
for them yet.

---

## PICK UP HERE — WNBA measured, and the props form component saturates. 2026-08-12 (final)

**3 files. Suite 88, FAILING: none.**

### THE WNBA BAR, MEASURED (123 qualified players of 308)

| stat | CONSISTENCY median | 75th | 90th | **league max** |
|---|---|---|---|---|
| Points | 33.3 | 41.8 | 50.3 | 63.6 |
| Rebounds | 28.5 | 38.2 | 50.3 | 70.9 |
| Assists | 27.3 | 36.4 | 48.8 | 62.4 |
| PRA | 40.6 | 50.3 | 57.3 | 69.7 |
| 3PM | 18.2 | 29.6 | 43.8 | 68.5 |

Written into READING_THE_BOARDS. **A consistency score of 50 is a strong
reading, not a mediocre one** — nobody in the league exceeds ~71 and the
medians sit in the twenties and thirties. The bar differs per stat: 45
is top-decile on 3PM and ordinary on PRA.

### TWO PROBLEMS THE FIRST RUN EXPOSED. NEITHER IS FIXED, ON PURPOSE.

**1. FORM SATURATES ON LOW-COUNT STATS.** `form` scales
`(l10 - season) / season * 100` across a +/-25% band. For 3PM, where a
typical line is 1.0, going 1.0 -> 1.4 is +40% and clamps to 100.
Measured: the 75th percentile of 3PM form is **94.9** and the 90th is
**exactly 100**. A quarter of the league pinned at the ceiling of a
component means that component has stopped separating anyone.

This is the Clears% defect in a new place: a fixed band chosen by
eye, applied to a quantity whose real spread nobody measured.

**2. CONSISTENCY CANNOT REACH 100 AND FORM CAN.** Consistency tops out
near 70 league-wide; form regularly hits 100. So although the board
weights consistency 35% and form 25%, **at the top of the range form has
more room to move a score than consistency does.** Nominal weights and
effective weights are not the same thing, and the docstring describes
the nominal ones.

**Why nothing was changed:** picking a nicer-looking band is exactly
what produced three broken colour scales earlier today. The probe now
also reports the RAW deviation percentages (and the 10th percentile, so
both edges of a band are visible — a median/75th/90th table only shows
one). Set the band from that distribution, per stat, and consider
whether a stat with a typical line of 1.0 should use a percentage band
at all.

**The prediction I got wrong, recorded because it is the useful part:**
I told the user form would sit near 50 by construction, since it
measures a player against her own baseline. Measured medians run 50 to
58 with a saturating upper tail. The reasoning was sound and the number
was not — which is the argument for the probe existing.

### STATE OF PLAY

Nothing structural is queued. `hr_research_log` runs nightly; the honest
next step is three to four weeks of graded bat-nights, then refit the HR
axis weights and re-set the floors against outcomes rather than
choosing them. The WNBA form band wants the same treatment: measure,
then set.

READING_THE_BOARDS.md is complete — every "measure this yourself" in it
is now a real number.

---

---

## PICK UP HERE — probe crash fixed, Daily 13 docstring. 2026-08-12 (last)

**3 files. Suite 88, FAILING: none.** Control confirmed red.

### THE PROBE CRASHED ON ITS FIRST REAL RUN

```
if (p.get("gp") or 0) < MIN_GP:
AttributeError: 'str' object has no attribute 'get'
```

**`players.json` is keyed BY PLAYER ID, not a list.** Iterating it yields
the id strings. `league_percentiles()` in `engines/wnba_props.py` does
exactly this unwrap — `if isinstance(players, dict): players =
list(players.values())` — three lines from where it reads the same file,
and the probe was written without copying it.

The lesson is not "remember the unwrap." It is that **the shape of a
payload belongs in one place**, and a probe reading a file the engine
already reads should look at how the engine reads it. Rule 21 in a form
it had not taken here before: not duplicated LOGIC, duplicated
ASSUMPTIONS about a file.

Fixed, then verified against a synthetic 308-player fixture built with
the dict-keyed shape that crashed it — the previous fixture used a list,
which is why the probe passed its pre-ship run and failed in the field.
**A fixture that does not reproduce production's shape is not a test of
production.**

`test_probe_imports.py` now asserts BOTH readers unwrap it: if the
engine ever stops, the probe's copy is the only one left and it rots
silently.

### Daily 13 docstring

Said the floor was 60% of games with a hit; `MIN_HIT_RATE` is 50.0. The
page body renders the real constant, so nothing on screen contradicted
the wrong text — the worst version, because the next reader goes looking
for a floor that does not exist.

**Now it names the constants and states no number.** A threshold copied
into prose has no way to stay true. (The first pass at this fix restated
"currently 50%" one line after saying the number was not repeated —
caught by the check, not by reading it back.)

### STILL OUTSTANDING
`wnba_props_probe.py` has still not produced real output. Run it after
this lands; the WNBA section of READING_THE_BOARDS is the last place in
the guide that tells the reader to measure something themselves.

---

## PICK UP HERE — the other two colour scales were broken too. 2026-08-12 (night)

**4 files. Suite 88, FAILING: none.** Control confirmed red.

### MEASURED, AND BOTH WERE WRONG

`FB95%` and `HRWindow%` were flagged as suspect in the previous entry
and deliberately left alone until measured. Measured now, 373 hitters at
150+ PA:

| stat | median | 65th | 75th | 90th | **MAX** | old scale |
|---|---|---|---|---|---|---|
| FB95 % | 11.49 | 13.45 | 15.07 | 18.66 | **30.89** | (15, 25, 35, 45) |
| HRWindow % | 25.10 | 26.62 | 27.74 | 30.14 | **41.94** | (15, 25, 35, 45) |

**FB95% was the worse of the two.** The top two tiers were unreachable —
nobody in the league hit 35 — and the 90th percentile did not clear the
SECOND cut. Three quarters of hitters sat in the bottom tier.

**HRWindow% was broken only at the top**, which is why it survived
longer: the league maximum fell short of the fourth cut, so the elite
tier could never be earned, and the 90th percentile did not reach the
third. The bottom half of that scale worked fine. **A scale can be half
right and still tell the reader nothing where it matters.**

Both are now median / 65th / 75th / 90th, the same shape as the Clears%
fix. HRWindow%'s cut points are deliberately close together (std 4.19) —
small differences flip tiers because that is what the league actually
looks like. A wider, prettier scale would just be the old bug again.

**THREE SCALES, ONE DEFECT, and the pattern is worth naming.** All three
were round numbers spanning 15-45 (or 10-40) for a per-batted-ball rate.
None was caught by looking at the site — a uniformly-coloured column
looks graded. All three were caught by measuring. **Assume any scale not
in `_LEAGUE_MAX` in test_number_formats.py is unverified.**

The guard now covers six stats and asserts both directions: the bottom
cut must be beatable and the top cut must be reachable.

### STILL OUTSTANDING
`wnba_props_probe.py` has not been run — the WNBA section of
READING_THE_BOARDS still tells the reader to measure it themselves.
That is the last "measure this" left in the guide.

Also unresolved: `app/views/Daily_13.py`'s module docstring says the
floor is 60% of games with a hit. `daily_13.MIN_HIT_RATE` is 50.0. The
page body renders the real constant, so only the docstring lies — but it
will send someone hunting for a floor that does not exist.

---

---

## PICK UP HERE — the WNBA had no measured bar. 2026-08-12 (late)

**3 files (2 new). Suite 88, FAILING: none.** Two controls red.

### `wnba_props_probe.py` — one-shot

`hr_floors_probe` gave MLB batters a league context, so "Brl/PA 8.79"
reads as top decile instead of as a bare number. The WNBA board had no
equivalent, so a 71 consistency score could only be read against
tonight's other names and meant nothing on its own.

This prints median / 75th / 90th for CONSISTENCY (and its clear-rate and
floor-rate halves) and FORM, per stat, across every player clearing the
board's own floors.

**IT MEASURES 60% OF THE SCORE AND SAYS SO.** Consistency (35%) and form
(25%) are properties of the PLAYER, readable from the season log.
Matchup (25%) and pace (15%) are properties of TONIGHT and need a slate.
A probe that quietly reported a partial score as the whole thing is
exactly the kind of number this repo keeps having to unwind.

**Availability is deliberately NOT applied.** The board excludes players
who have not appeared recently and should. But this measures what the
LEAGUE looks like, not who is playable tonight, and dropping every
injured player would bias the distribution toward whoever is healthy
this week.

No formula is reimplemented — `_line_for`, `_clear_rate`, `_floor_rate`
and `_scale` are imported from the engine. Same reason `hr_floors_probe`
stopped carrying its own copy of the thresholds: a probe that computes
its own clear-rate measures a stat the board does not have.

Verified against a synthetic 120-player league before shipping (rule
22), not first-executed in production.

### `tests/test_probe_imports.py` — new

The probes import PRIVATE engine helpers by name. That is the right
design and its cost is that **a rename breaks a probe silently**:
nothing imports these files, no page renders them, and the break only
surfaces weeks later when someone runs one by hand.

This asserts the names still resolve, and that the props weights still
sum to 1.0 with the player-intrinsic share at 60% — because the probe
prints that fraction to the reader and would misstate it if the weights
moved. It does not run the probes; they need an archive not in the repo.

**A stale `app/engines/__pycache__` held a control edit alive through a
`cp` restore during this work** and produced a phantom failure in the
suite. `find app -name __pycache__ -exec rm -rf {} +` before believing a
surprising red.

### `READING_THE_BOARDS.md` — new this session

Full reading guide for every board: what each one answers, what the
columns mean, the measured MLB thresholds, and a workflow. Section 0 is
the one that matters — the league baselines (a hit is a 62% event, a
homer 12%), and what beating them actually looks like.

**Section 7 opens with the structural gap: there are no odds anywhere in
this app.** Every board rates the quality of a spot; none knows the
price being offered. "Good enough to bet" is unanswerable from this site
alone, and every threshold in that section is written as "strong
reading", never as "profitable".

Candidate for the Glossary expander later.

### NEXT
Unchanged: three or four weeks of graded bat-nights, then refit the axis
weights and re-set the floors against outcomes. Before touching FB95%
or HRWindow% in stat_scales, measure them.

---

## PICK UP HERE — an unreachable colour scale, and four fields the research log was dropping. 2026-08-12 (evening)

**4 files. Suite 87, FAILING: none.** Five controls confirmed red.

### THE BOARD WAS CALLING ITS BEST CLEARS% HITTER BAD AT IT

`stat_scales.SCALES["Clears%"]` was `(10.0, 20.0, 30.0, 40.0)`.

**Clears Anywhere is a rate in TENTHS of a percent.** The nightly
measures the league mean at 0.32%; across 373 hitters at 150+ PA the
median is 0.00, the 75th is 0.63, the 90th is 0.93. **Nobody in baseball
reaches the first cut point**, so every cell in that column rendered in
the bottom tier — a bat at 1.01, above the 90th percentile of the whole
league, in the same red as one at 0.13.

`_magnitude_column`'s own docstring says a colour reads as a verdict.
This one delivered the same verdict to everybody, which is worse than no
colour: the column looked graded and was not.

Now `(0.15, 0.40, 0.65, 0.95)` — median, ~65th, 75th, 90th, from the
measured distribution. The first cut sits just above zero on purpose:
over half of qualified hitters have never once put a ball on a
trajectory that leaves every park, so "has done it at all" genuinely is
what separates the bottom tier here.

**TWO NEIGHBOURS ARE SUSPECT AND WERE DELIBERATELY NOT TOUCHED.**
`FB95%` and `HRWindow%` are both `(15, 25, 35, 45)` — round numbers
spanning the same range, written in the same style, neither checked
against a real distribution. The HR-window league mean is 25.1%, so that
scale's median lands on its second cut and the top tier may be close to
unreachable; FB95% is unmeasured entirely. **Replacing one guess with
another is what produced the bug above**, so there is a one-line
measurement command in the comment beside them. Run it before changing
either.

The guard added to `test_number_formats.py` is "the top tier must be
reachable and the bottom cut must be beatable", checked against the
2026-08-12 league maxima for four stats — not a pin on the exact
numbers. Re-tuning a scale stays free; re-typing a tens-of-percent scale
onto a tenths-of-a-percent stat does not.

### THE RESEARCH LOG WAS DROPPING FOUR FIELDS

`data/hr_research/2026-08.ndjson` logged 103 rows on 2026-08-12 without
them. All four are things that came into existence AFTER the logger was
written, and `PROFILE_KEYS` / `EDGE_KEYS` were never revisited.

| field | what its absence costs |
|---|---|
| `game_pk` | **the worst one.** Every row read as its own game, so the log could never measure same-game correlation or evaluate the 2-per-game cap — the exact question the cap was built to answer |
| `edge_raw` | only the clamped integer was stored, so every bat that pinned at 100 is the same number and the board's real order is unrecoverable. The clamp erasing separation is what `edge_raw` was ADDED to fix; storing only `edge` put the bug back inside the measurement |
| `AvgEV` | the floor set names it, so the qualification tier was not reconstructable from a stored row — which is most of why the nine metrics are captured |
| `floors_met` | derivable in principle, but only against the thresholds IN FORCE THAT NIGHT, and those are measured nightly and move. Storing the count records what the board said, not what today's thresholds would say about a bat from three weeks ago |

**The 103 rows already on disk keep their gaps.** They are still valid
for score-vs-outcome; they cannot answer the cap or tier questions.
Nothing to backfill — the thresholds and the board state that produced
them are gone.

### ALSO IN FROM THE OTHER ACCOUNT (not my work, recorded here so the
### next session does not rediscover it)

`Styler.format()` REPLACES the display function for every column rather
than merging with the earlier `.format(precision=2, na_rep="—")` in
`_base_styler`. Any view adding its own format call silently stripped
precision and na_rep from every column it did not name — unlisted
numeric columns fell to pandas' default of SIX decimals, and missing
values printed the literal `nan` instead of the em dash.

**The `PA` column added in the previous batch shipped rendering as
`543.000000` on the live board.** Same root cause already recorded in
`Strikeout_Board.py` as `10.370000` — one defect, patched twice at the
symptom, never at the source. Fixed at the source now
(`styler.format.precision` set to 2 as a floor), plus explicit formats
across six views and `test_number_formats.py`.

### VERIFY

1. Suite: **87 files, FAILING: none.**
2. Open HR Edge. **Clears% should now show a range of colours** — the
   0.13s at the bottom, the 0.9+ at the top. If it is still uniformly
   red, Render has not redeployed.
3. After tonight's 5 PM and 7 PM pick runs, a fresh row should carry all
   four fields:
   `python -c "import json;r=[json.loads(l) for l in open('data/hr_research/2026-08.ndjson')][-1];print({k:r.get(k) for k in ('game_pk','edge_raw','AvgEV','floors_met')})"`
   Any `None` there means the board stopped supplying that key, not that
   the logger stopped asking.
4. `data/hr_research/2026-08.ndjson` should be well past 103 rows for
   2026-08-12 once lineups are posted. If it stalls near 100, something
   is gating the board harder than lineup availability.

### NEXT
Nothing structural. Three or four weeks of graded bat-nights, then refit
the axis weights and re-set the floors against outcomes instead of
choosing them. Before touching FB95% or HRWindow%, measure them.

---

## PICK UP HERE — floors as a tier, and the board's ordering fixed. 2026-08-12

**8 files (1 new engine, 1 new test). Suite 86, FAILING: none.**
Nine controls confirmed red.

### THE PROBE RESULT THAT DECIDED THIS

`hr_floors_probe.py` against 373 hitters at 150+ PA:

- **21 clear all nine floors. 33 more miss by exactly one.**
  About a third of qualifying hitters are in any night's confirmed
  lineups, so a hard AND gate leaves roughly SEVEN bats. **A top-15
  board cannot be built from that.** Tier, not filter.
- **Brl% did 89% of all the cutting** (373 -> 87). The remaining eight
  floors removed 66 between them. Nine conditions behaving like one,
  because they are all power proxies of each other.
- The only two still earning their place at the end were ISO (-8) and
  ClearsAnywhere (-7). ClearsAnywhere is the one floor in the set that
  is not a power proxy, and its median is 0.00 — over half of qualified
  hitters have never once put a ball on a trajectory that leaves every
  park.

**THREE OF THE NINE WERE NOT DOING WHAT THEY WERE MEANT TO.**

| floor | what happened |
|---|---|
| EV 91 | cleared **373 of 373** and removed nothing |
| HH% 40 | the league median to two decimals (39.95); removed **one** more bat after the barrel floors |
| PullAir% 10 | below the median too (11.89) |

The EV one is the instructive failure. It was meant as a floor on
AVERAGE exit velocity, where 91 sits above a league average near 89. The
only EV column was `EV90` — the 90th PERCENTILE of a hitter's batted
balls, median **104.2**. Right number, wrong stat, and it looked strict
the whole time. `AvgEV` now exists in the profile so 91 means what it
was meant to mean.

### `app/engines/hr_floors.py` — ONE definition, as percentiles

Imported by the board, the probe and the research log. Three copies of
nine numbers is nine chances to disagree, and this repo has already paid
for that with anchors typed separately into precompute and
statcast_engine.

**Stored as the PERCENTILE each floor was reaching for, resolved nightly
against the scale core** — the same pattern `hr_anchors` already uses. A
literal is a photograph of one season: set at the 75th in 2026 and left
alone it is the median by 2028, and nothing about a hardcoded 40
announces that the league moved. Brl/PA 8.0 was already the 90th and ISO
.200 the ~78th, so those barely move; HH%, FB%, PullAir% and the EV
floor snap up to the 75th, which is where "firm" was meant to be.

The literals in `FLOOR_SPECS` are a FALLBACK for an archive published
before this shipped — they are the values MEASURED on 2026-08-12, not
the values as originally typed.

`ClearsAnywhere` is deliberately NOT a percentile: its median is 0.00,
so a percentile floor would resolve to zero and pass everybody. "Has
done it at all" is the real threshold.

**Unmeasured fails its floor and is named in `missed`.** A bat with no
bat-tracking data has not cleared the Blast floor — and the DENOMINATOR
does not move, because a 9/9 that quietly became 8/8 would be one number
meaning two different things.

`_FLOOR_COLUMNS` in precompute is **deliberately partial**: HH%, FB%,
Blast%, ISO and AvgEV live in the per-player profile and have no column
in hr_metrics, so those keep the fallback until they do. A mapping that
guessed at a column name would publish a floor built from the wrong
stat — which is precisely what the EV90 mix-up already cost once.

### THE BOARD'S ORDERING WAS PARTLY THE SCHEDULE

`rows.sort(key=r["edge"])` — an INTEGER clamped to 0-100, ~270 bats
sharing 101 possible values, on a stable sort. **Ties resolved by the
order the build loop produced rows in: game order, away before home,
lineup order.** Rule 25 in a new place.

And **teammates tie far more often than strangers**, because they share
`ctx_adj` EXACTLY — same park, temperature, wind, opposing arsenal. Tied
teammates land adjacent. That is a real contributor to one lineup
appearing to take over the top of the board, and it is a separate cause
from the one the cap addresses.

The clamp compounds it: adjustments span **+/-67** (bvp 15, zone 15, pen
10, park 10, temp 4, pitch 8, slot 5), so a strong bat in a strong spot
pins at 100 beside one several points behind it — separation erased
exactly where the reader looks.

Now sorted on `edge_raw` (unrounded, unclamped, carried from
`edge_components` for SORTING ONLY — the displayed number stays the
bounded integer), with the tiebreak **said out loud**: HR Score, then HR
Threat. When the matchup layer cannot separate two bats, the better
hitter goes first. That is a choice and it belongs in the code as one.

### THE FIDELITY PROMISE, MADE TRUE

The docstring said a bat's edge here equals its edge on the Game Card.
Two differences had accumulated under it:

- **`batting_order` was never passed.** The slot term is worth up to
  five points, it was on the card and absent here, and THIS is the board
  that gets logged. Fixed — and only on a CONFIRMED lineup, because
  yesterday's order is a guess about tonight that would price a slot the
  hitter may not be in.
- **`batter_vs_pitch` is omitted**, deliberately, for cost. Now stated
  in the docstring instead of contradicted by it.

### `cap_per_game` — 2 per game

**Per GAME, not per team.** Park, temperature, wind and the opposing
arsenal apply to BOTH sides, so a team cap of two still lets one
hitter-park matinee put four bats in a top fifteen. The game is the unit
the correlation travels on.

- Order preserved. It filters an already-ranked list; it never re-ranks.
- **The overflow is returned, not discarded** — a capped-out bat has to
  stay reachable under the board with the rule named. Silently dropping
  a hitter from a list people bet off is worse than the stacking.
- A row with no game key is never capped away: unknown fails OPEN, so it
  can only ever show MORE bats. That is only safe if the key is really
  there, so a test asserts the board carries `game_pk` — from the
  outside, a cap doing nothing looks identical to a cap that works.
- **Applied to the logged top 5 as well.** The record's job is to
  measure what the site told you to play. It is a selection-rule change,
  not a metric change: what is graded (did the bat homer) and the
  baseline (share of league starters with a home run) are unchanged,
  exactly as when HRThreat and Clears% entered the scoring.
- **On a thin slate the list comes back SHORT.** Two confirmed games at
  5 PM means four picks, not five. The cap is absolute on purpose: a
  rule that stops applying when it is inconvenient cannot be read off
  the page.

### VERIFY

1. Suite: **86 files, FAILING: none.**
2. Next nightly log should carry a new line:
   `HR floors (measured): brl_pa 9.xx · brl_pct 10.xx · pull_air 15.xx`.
   Only three keys — the rest have no column in hr_metrics yet and keep
   their fallback, which is expected, not a failure.
3. Re-run `python hr_floors_probe.py`. It now reads the shared floors,
   so the numbers will differ from the 2026-08-12 run above — that IS
   the change. Expect FEWER qualifiers, since HH%/FB%/PullAir%/EV all
   rose to the 75th.
4. Open HR Edge. Top 15 should show at most two bats per GAME, an
   `N/9` floors column, and the capped-out bats below with the rule
   stated.

### NEXT
Nothing structural. The research log is the queue now — three or four
weeks of graded bat-nights, then refit the axis weights and re-set the
floors against outcomes instead of choosing them. `floors_met` is
derivable retroactively from what the log already captures.

---

## PICK UP HERE — the measuring instrument, not more structure. 2026-08-12

**3 files (2 new scripts + 1 new test). Suite 85, FAILING: none.**
Runs alongside the scoring batch below; neither depends on the other.

### WHY THIS AND NOT NINE NEW FLOORS

Nine hard qualification floors were proposed for the HR board (Brl% 11,
Brl/PA 8, HH% 40, FB% 26, EV 91, Blast% 18, PullAir% 10, ISO .200, plus
the clears-any-park contour). Every one of those nine already EXISTS and
is computed per batter — five of them feed HR Score as ranking inputs
and four are display-only. **None of them gates anything**, which is the
real hole: a bat at 3% Brl/PA is not excluded, he takes a low percentile
and can still ride park, weather and pen into the top 15.

The floors are a good idea. They were not buildable yet, for one reason:

**calibration.json records the top 5. The board rates ~270 bats a night
and discards 265.** After sixteen days that is ~80 graded HR picks, all
from the extreme top of the distribution, and it cannot answer the
question everything rests on — *does an 88 HR Edge homer more often than
a 71?* You cannot validate a ranking by only ever recording its first
five rows. Every weight in top_plays and every proposed floor is an
opinion until the middle of the distribution is on disk beside the top.

Three or four weeks of this gives ~8-10k graded bat-nights, and then
each of those arguments becomes a query.

### `hr_research_log.py`

    python hr_research_log.py log      # evening, beside calibration_picks
    python hr_research_log.py grade    # next morning, after the nightly

Writes `data/hr_research/YYYY-MM.ndjson`, one line per bat-night: the
edge components kept SEPARATE from hr_score (a miss from mis-rating the
hitter and a miss from mis-rating the park want opposite fixes), plus
all nine floor metrics, plus the result.

**It is NOT a second pick record.** It never touches calibration.json,
feeds no page, and must never be used to report a hit rate — it contains
every bat on the slate, most of which the site never recommended.

Grades off `app/data/statcast/batters/{id}.parquet`, the files the
nightly already writes. No network, no Stats API. Grading 270 bats a
night through `_mlb_line` would be 270 HTTP requests; this is a
dataframe lookup against the same source the metrics come from.

**THE GUARD THAT MATTERS.** "No rows for this batter on this date" is
ambiguous: he did not play, or the pull has not reached that date. Read
the second as the first and a whole night closes as DNP with a permanent
0 against each bat, and the file looks complete. A real slate always has
most of its bats appearing, so **under 50% appearing means the pull is
behind and the whole night is left ungraded.** This is the same mistake
that once closed 45 WNBA picks as DNP against games already played.

### `hr_floors_probe.py` — one-shot, run it before deciding anything

Reads every batter parquet, computes metrics by calling the engine's own
`_compute_batted_ball_metrics` (a probe that reimplements Brl% measures
a stat the site does not have), and prints four things:

1. **Where each proposed floor sits in the real league** — median, 75th,
   90th, and whether the floor is below the median. Two of the nine look
   like they may be: HH% 40 is near league average and PullAir% 10 is
   well under the measured anchor of 18. A floor below the median is a
   label, not a filter.
2. Each floor alone.
3. **The AND cascade**, so you can see which floor does the cutting.
   These nine are heavily correlated — a bat at 8% Brl/PA clears 91 EV,
   40% HH and .200 ISO by construction — so nine conditions may act like
   two, and the risk is thinking you built a wide net.
4. How many clear all nine, and **how many miss by exactly one**. That
   near-miss count decides hard gate vs a "floors met: 8/9" tier.

Rough guide in the output: about a third of qualifying hitters are in
any night's confirmed lineups, so under ~45 qualifiers means a hard gate
cannot fill a top-15 board.

### TWO TEST BUGS FOUND, both the same species as the last round

**1. A FUNCTION NAMED NARROWER THAN ITS SCOPE.** `_read(date_str)` read
like a day's rows and returned the whole month, so "tonight is ungraded"
picked up last night's graded rows and failed against working code.
Renamed `_read_month`. The write in `grade()` also keyed its destination
off `rows[0]["date"]` rather than the file it came from — same month by
construction, which is exactly the kind of assumption that puts a
month's rows in another month's file the first time it breaks.

**2. A CASE PASSING ON THE WRONG GUARD.** "Tonight is never graded"
passed because the coverage guard fired, not because of the date check —
the fixture had no batter rows for today. So the control that deleted
the date check stayed green. The fixture now covers today, which is the
realistic case anyway: **a 1 PM game lands in the pull hours before the
7 PM games finish**, and without the date check the grader would close
tonight's board at 4 PM.

Six controls confirmed red.

### NEXT — in this order, and the order is the point

1. Run `hr_floors_probe.py`. Nobody knows what the nine floors leave.
2. Wire the two logger calls into CI and let it run 3-4 weeks.
3. THEN decide floors, and refit the axis weights against real graded
   bat-nights instead of choosing them.

The HR Edge board batch (unclamped sort key, stated tiebreak,
`batting_order` on confirmed lineups, sample column, 2-per-game cap) is
still unstarted and is independent of all of the above.

---

## PICK UP HERE — HR scoring math and floors rebuilt. 2026-08-12

**5 files. Suite 84, FAILING: none** (the five streamlit-only ones in a
bare container, as always). **NOT YET RUN AGAINST A REAL NIGHTLY** —
every number below is verified against synthetic frames only. Rule 22:
read the next `nightly-data` log before trusting the table.

### THE DOUBLE COUNT, AND IT WAS THE SAME BUG TWICE

`hr_score` fed an "INTENT" axis from `hr_intent_pct`. HRIntent is the
mean of bat speed, HR window % and pull air % — and the last two WERE
the LAUNCH axis. So two columns entered the score through two doors, on
two different scales, while the docstring said the axes were
independent. Stated weights were power .45 / launch .30 / intent .15.
What the arithmetic actually produced:

    Brl/PA 37.5% | EV90 12.5% | HR window 22.2% | pull air 22.2%
    bat speed 5.6%

Launch plane carried 44% against power's 50%, and bat speed — the one
input measuring the SWING rather than the result of a swing — carried a
twentieth. That is the identical failure the docstring describes in the
version BEFORE it, where Barrel%, Hard-Hit% and EV were averaged as
three axes while measuring one thing. The fix for that bug contained it.

**Four axes now, and no column appears in two of them:**

| axis | weight | inputs |
|---|---|---|
| POWER | .40 | Brl/PA (.70), EV90 (.30) |
| CONVERGENCE | .30 | FB95 % (.60), Clears Anywhere % (.40) |
| LAUNCH | .22 | HR window % (.50), pull air % (.50) |
| PROCESS | .08 | bat speed, alone |

**FB95 was already computed, ranked, displayed — and scored nothing.**
Its own comment calls it the intersection that predicts home runs. It is
in the score now, as its own axis with Clears Anywhere: hard contact
ACTUALLY PUT IN THE AIR is not power and is not launch, and a bat can
sit top-decile in both and rarely combine them in one swing.

Correlation between axes remains — every batted-ball stat correlates
with every other. Nothing is literally entered twice, and the weights
say what the arithmetic does. **They are still calibration constants,
not fitted.** Refit them once calibration has graded history.

### COVERAGE FLOOR — one axis is not a score

Renormalising over live axes stops a MISSING axis reading as a zero. It
did nothing about a bat with only one axis PRESENT, which received a
full 0-100 indistinguishable from a bat measured on four. A score now
needs `_MIN_LIVE_WEIGHT` (0.60) of its own definition and must include
POWER.

**The Savant-only path is deliberately exempt.** When
`hr_metrics.parquet` is absent — fresh deploy, or an archive predating
it — the Savant percentile average is a complete score on its own, and
that fallback is the only reason the site did not go blank for the weeks
the metrics reader pointed at the wrong directory. The floor governs the
NEW path only: under-covered falls back to Savant, and returns None only
when neither source has the bat.

### THE GAP WAS A COUNT

`xhr_gap` was `xhr - hr` in whole home runs, percentile-ranked as if it
were a rate, then worth +/-8 on the score. **A count carries playing
time inside it.** A 550-PA bat can run six either way; a 60-PA bat
structurally cannot. Both tails of that percentile were regulars, and
part of what the correction rewarded was being in the lineup every
night. It was also the one figure in `build_hr_metrics` that skipped the
shrinkage every other rate gets.

Now `xhr_gap_rate`: per SCOREABLE batted ball, regressed with
`K_XHR_GAP = 150`. Per batted ball and not per PA on purpose — contact
rate is already inside Brl/PA in the power axis, and putting it in the
conversion correction too would be the same double-count one layer down.
`xhr_gap_rate_raw` ships alongside for display, and the raw count stays.

`hr_score` reads `xhr_gap_rate_pct`. **If that name ever reverts to
`xhr_gap_pct` the adjustment silently stops firing** — the new nightly
does not publish that column — and every score shifts with no error.
`test_hr_score` case 6 pins it.

### UNTRACKED CONTACT WAS BEING SCORED AS ZERO

The worst of the batch, because it looked like nothing. A batted ball
with no exit velocity or launch angle binned to NaN, missed the grid
merge, and took `fillna(0.0)` — **unmeasured contact scored as contact
that had no chance of leaving, while it stayed in the denominator.** Two
hitters who swung identically got different numbers because one played
in front of cameras that missed more balls. Missing-is-not-zero is
applied correctly three other places in that same function; the xHR path
was the one leak.

Three separate cases now, and they are NOT the same:

| what | treatment |
|---|---|
| no EV/LA at all | excluded from numerator and denominator |
| tracked, OUTSIDE the grid region (EV<80, LA outside 8-50) | a real 0.0 — the region was drawn where home runs happen |
| tracked, IN region, bucket dropped for thin sample | excluded, not zeroed — those buckets sit at the extremes where probability is HIGHEST, so zeroing them understated exactly the contact xHR exists to find |

`bbe_scored` is the denominator every xHR-derived rate divides by, and
`hr_tracked` is what the gap subtracts — an untracked home run used to
land in the subtrahend with nothing on the other side of it, pushing a
hitter's gap negative for doing the thing the metric rewards.
`HRM_MIN_TRACKED_BBE = 25`; below it xHR, the gap and Clears read N/A.

**The nightly now prints the scoreable share.** If that number is not in
the high nineties, read it before trusting anything above.

### THE PERCENTILE SCALE COMES FROM REGULARS

Inclusion is 50 PA / 30 BBE, deliberately low so a bench bat in
tonight's lineup still scores. But ranking everyone against everyone let
several hundred thin bats — all shrunk to the league mean BY
CONSTRUCTION — pile into the middle of every distribution and stretch
the tails. A regular's percentile depended on how many part-timers
happened to clear the floor that week.

`HRM_CORE_PA = 150` defines the scale; everyone else is PLACED on it by
searchsorted. Thin bats still rank, and still rank fairly. Under 30 core
bats it falls back to whole-pool ranking and says so in the log —
early April is a real state, not an error.

### ALSO

- `_regress` returns NaN on a zero league denominator instead of
  dividing by nothing and printing a numpy warning into the nightly log.
- Clears Anywhere divided by total BBE; it can only ever be counted on a
  ball that reached the grid, so it divides by `bbe_scored` now.
- HRThreat's comment said "60% outcome / 40% process". The genuinely
  process-only share is bat speed at 40/3 ~= 13%: HRIntent's other two
  inputs are outcomes. **Weights unchanged, label fixed** — the 60/40
  outcome lean is the decision; a right number under a wrong label is
  the one error nobody downstream can catch.
- `_league_hrfb()` was opening and re-parsing `baselines.json` once per
  hitter, inside the per-batter loop. `lru_cache`.
- `rank_batters` now carries `hr_pa` / `hr_bbe` so a board can show the
  denominator. Nothing renders them yet — that is the HR Edge batch.
- **`hr_intent_pct` and `hr_threat_pct` are now published and read by
  nothing.** `hr_threat_pct` already was. Left in rather than deleted: a
  key-literal grep cannot see a dynamic access, and this repo has had a
  sweep wrongly report rendered fields as unrendered for exactly that
  reason. Check the views for an f-string access before removing.

### TWO CONTROLS THAT DID NOT FIRE, both fixture bugs, both recorded

**1. A BOUND ASSERTED AGAINST ITS OWN CONSTANT.** `test_hr_score` case 5
read `2 * tp._XHR_MAX_ADJ + 1`. Widening the constant from 8 to 30
widened the bound with it, and the case stayed green through a control
that turned a bounded correction into the largest term in the score. A
test that derives its expectation from the thing under test measures
nothing. Literal now, plus a separate assertion pinning the constant.

**2. A FIXTURE WHOSE VALUES COULD NOT MOVE.** The scale case measured
`brl_per_pa_pct`, and every bat in that fixture barrels everything — so
all forty regulars tied on that column, and searchsorted gives ties the
same position whatever the scale is built from. It went green against a
control that ranked everyone together. Measured on `ev90_pct` now, where
the regulars actually spread and the part-timers sit in the MIDDLE of
that spread, which is where they do the most damage. Same round: the
untracked-contact fixture had no untracked HOME RUN, so `hr` and
`hr_tracked` were equal and the tracked-HR subtraction was untestable.

Same lesson as the KBO rounds and rules 25/26: **a test that cannot fail
is not evidence.** Twelve controls confirmed red across the two files.

### VERIFY, in order

1. `git pull`, run the suite. **84 files, FAILING: none.**
2. **Read the next `nightly-data` log.** The HR metrics line now ends
   with the core size and the scoreable share:
   `N in the 150+ PA scale core · X of Y batted balls scoreable (Z%)`.
   A low Z, or a core under 30, changes how everything above reads.
3. `python -c "import pandas as p;d=p.read_parquet('app/data/statcast/hr_metrics.parquet');print(d[['bbe','bbe_scored','xhr_gap','xhr_gap_rate']].describe())"`
   — `xhr_gap_rate` should be small and centred near zero, and
   `bbe_scored` should sit just under `bbe`.
4. **Open HR Edge and Player of the Day.** Scores will MOVE — the axes
   and the scale both changed. That is expected. What is not expected is
   blank scores: if a column is empty, the nightly has not republished
   yet and `hr_score` is on the Savant fallback.

### NEXT
The HR Edge board batch, unstarted: sort on the unclamped float with a
stated tiebreak (integer `edge` + a stable sort currently resolves ties
by slate iteration order, and teammates share `ctx_adj` exactly so they
tie more often than strangers), pass `batting_order` on confirmed
lineups, correct the fidelity docstring, show the sample column, then
the 2-per-game cap.

---

## PICK UP HERE — tier 2's cause found and fixed. 2026-08-11

**3 files. Suite 83, FAILING: none.**

### THE DIAGNOSTIC NAMED IT, AS DATA

    mlb slate: no projected total — not enough real run data for both teams yet
      schedule says home='Detroit Tigers' away='Cleveland Guardians'
      standings knows 30 clubs, e.g. ['Angels', 'Astros', 'Athletics']
      home matched: False | away matched: False

**The two MLB endpoints disagree about what a team is called.** Schedule
says "Detroit Tigers"; standings says "Tigers". Every lookup missed, all
fifteen games, and tier 2 wrote zero totals **with no error** — the
fetch succeeded, so nothing was wrong to report.

My hypothesis was right in shape and **wrong in detail**: I assumed
standings used the LONGER form. Printing both is what settled it.

### THE FIX — DERIVED, NOT HAND-WRITTEN

`canonical()` reduces either vocabulary to the abbreviation, and the
alias index is **built from `engines/team_abbreviations`** — the map the
app already uses and has verified. A second hand-written table of thirty
clubs would be a second thing to be wrong, and would drift on a rename.
Verified: **all 30 standings short names resolve, to 30 distinct clubs.**

**Ambiguous suffixes resolve to NOTHING.** "Sox" ends both Red Sox and
White Sox; a suffix matching more than one club maps to None. Guessing
would put the wrong offense on a card with nothing on screen to
contradict it.

`parse_standings` keys every record by BOTH name and abbreviation,
pointing at ONE dict. End to end, the exact failing matchup — Cleveland
Guardians @ Detroit Tigers — now projects **8.4**.

### TWO TEST BUGS FOUND WHILE FIXING IT, both the same shape

**1. A STUB THAT DID NOT MATCH THE INTERFACE.** `_Resp` exposed
`.json()` and I "fixed" it toward `.content` — but
`fetch_team_run_rates` uses `requests.GET` and `r.json()`. I had been
editing the test to match a DIFFERENT engine's shape. The original stub
patched `requests.get` correctly; my edit broke it, the call fell
through to a real request, and "22 of 30 is refused" passed on a
sandbox 403 instead of the guard.

**2. A FIXTURE THAT COULD NOT EXERCISE ITS OWN ASSERTION.** The
partial-league guard now counts distinct clubs rather than keys, because
dual keying makes `len(rates)` 60. The control for that did NOT fire —
the fixture used "Club 0".."Club 21", which `canonical()` does not
recognise, so they were keyed once and key-count equalled club-count.
Real names now, and the control fires.

Both are the same lesson as the KBO rounds: **a test that cannot fail is
not evidence.** Four controls now confirmed red — raw-name lookup,
ambiguous coin-flip, guard counting keys, unknown-name fallback.

### VERIFY
Re-run Slate Picks. Expect `15 with a projected total`. If it is still
0, the reason now prints with both canonical forms and whether they
matched — read that, do not infer.

Also confirmed live in the 11:40 run: **13 of 15 with a modeled edge**
at 7:40 AM ET, and **12 weather from NWS forecast**. Both earlier fixes
are working.

---

## PICK UP HERE — tier 2 wrote 0, and the reason was thrown away. 2026-08-11

**One file: `calibration_picks.py`.** Suite 83, FAILING: none.

### THE RUN — 2026-08-11 11:40 UTC, manual

    mlb slate: wrote 15 game(s) for 2026-08-11
      (13 with a modeled edge, 3 roofed, 12 weather from NWS forecast,
       0 with a projected total)

Everything else worked. **13 of 15 with a modeled edge at 7:40 AM ET** —
probables were already posted, better than expected. **12 weather from
NWS forecast** — that fix is live and doing its job.

**0 with a projected total, and NO error line above it.** So
`fetch_team_run_rates` SUCCEEDED — a failure would have logged
`no team run rates (...)`. The fetch worked and every projection failed.

### AND THE REASON WAS COMPUTED AND DISCARDED

`project_total` returns `(None, {"reason": ...})`. The code did:

    _t, _why = project_total(...)
    if _t is not None: ...

`_why` bound and never printed. **Rule 20, in the one place where the
reason IS the answer** — fifteen games, fifteen discarded explanations,
and a log line that says what happened but not why.

Now printed ONCE per run (fifteen identical lines would be noise), along
with the schedule's team names, the standings' team names, and whether
each matched.

### THE HYPOTHESIS, AND IT IS ONLY THAT

`run_rates` is keyed by the name **standings** uses. `home`/`away` come
from the **schedule**. If those vocabularies differ, every lookup misses.

Reproduced offline: matched names give a total of 8.7; a mismatch gives
exactly `(None, "not enough real run data for both teams yet")` — the
observed symptom.

**Do not fix this on that basis.** The next run prints the actual names
from both sources and says whether they matched. That is a fact; the
above is a guess that happens to fit. Nine rounds of KBO were spent on
guesses that fit.

### NEXT
Re-run Slate Picks manually. Read the three new lines under
`no projected total`. If the names differ, the fix is a mapping at the
lookup — and `engines/team_abbreviations` already exists for exactly
this kind of translation.

---

## PICK UP HERE — scope answered, window walk built. 2026-08-11

**3 files. Suite 83, FAILING: none.** `kbo_official.py` still NOT wired
into `kbo_precompute`.

### THE SCOPE ANSWER — run 85401634630

`GetKboGameDate` returns a **CURSOR, not a range**:

    BEFORE_G_DT 20260809 | NOW_G_DT 20260811 | AFTER_G_DT 20260812

previous / current / next game date. So a window is one call per date
either way. **The cursor is deliberately NOT used for the walk** —
following `AFTER_G_DT` costs an extra request per step to skip off-days
that `GetKboGameList` already reports as empty in a single call. Twice
the traffic to learn something the cheaper call tells us anyway.

It also carries the SAME trailing ASP.NET error page, which confirms
that quirk is site-wide rather than specific to one method. The engine's
tolerance is right for every endpoint here.

**Full migration is therefore cheap: ~14 POSTs for a fortnight**, one
per calendar date, against the league's own servers with a courtesy
pause. That is fewer requests than the current weekly walk of a fan site.

### `fetch_window(start, days)` — the one property that matters

**An off-day and a broken date are NOT the same thing.** Off-day = code
100, no rows, no error. A 503 = a recorded gap. Conflating them means a
nightly either publishes a fortnight with holes it does not know about,
or refuses to publish over a Monday with no baseball.

Errors are COLLECTED, never raised: one bad date must not cost the other
thirteen. Verified with a stubbed walk containing both an off-day and a
503 — the good dates still come back, and the gap is named.

### A TEST BUG WORTH RECORDING
The cursor-not-used assertion first checked the whole source and failed
on the **paragraph explaining why the cursor is unused** — rule 26
again, in a file written the same day I cited it. Now strips comment
lines and asserts the reasoning is still present. Control confirms it
fires when the cursor is genuinely used.

### THE MIGRATION MAP — what still needs deciding

`kbo_precompute` takes four things from mykbostats. The official source
covers three outright:

| what | mykbostats | GetKboGameList |
|---|---|---|
| schedule, venue, time | `parse_week` weekly walk | `G_DT` `G_TM` `S_NM` |
| probables | homepage scrape | `T_PIT_P_NM` / `B_PIT_P_NM` **+ player ids** |
| cancellation | `VOID_RISK_PAT` text | `CANCEL_SC_NM` official |
| **scoreline H2H** | `parse_week` scorelines | **UNVERIFIED** |

The first three are strict upgrades — official names, official status,
and player ids the scrape never had. **H2H is the open one.** The row
carries `B_SCORE_CN` and `GAME_RESULT_CK`, so past dates probably return
scores, but nobody has called this for a past date. **That is the last
thing to check before the swap** — one probe against a date last week.

Do not migrate until it is checked: dropping mykbostats while H2H
silently empties would take a rendered section off the KBO board.

---

## PICK UP HERE — KBO engine built. Scope probe pending. 2026-08-11

**3 files. Suite 83, FAILING: none.** `app/engines/kbo_official.py` is
NEW and NOT YET WIRED into anything.

### CONFIRMED ON A REAL SLATE — run 85398873888

    20260811HHOB0  한화 @ 두산   19:00  away 왕옌청   home 곽빈    정상경기
    20260811LTSK0  롯데 @ SSG   19:00  away 비슬리   home 아빌라   정상경기
    20260811SSHT0  삼성 @ KIA   19:00  away 페덱     home 올러    정상경기
    20260811KTNC0  KT  @ NC     19:00  away 로건     home 라일리   정상경기
    20260811LGWO0  LG  @ 키움    19:00  away 카라스코  home 안우진   정상경기
    5 of 5 game(s) have BOTH starters named.

One POST to `/ws/Main.asmx/GetKboGameList` gives game ids, teams, time,
stadium, BOTH starters with player ids, status and cancellation.

### THE ENGINE, AND THE TWO THINGS IT REFUSES TO DO

**`app/engines/kbo_official.py`** — parse + fetch, nothing else. It does
not project, grade or rank; it turns one response into records.

**1. THE TRAILING ERROR PAGE IS IGNORED, PERMANENTLY.** The server
returns a COMPLETE, SUCCESSFUL document — `{"game":[...], "code":"100",
"msg":"성공"}` — and then staples an ASP.NET runtime error page to the
same body. `json.loads` refuses the lot with "Extra data: char 8398".
It is present on EVERY successful call, so treating it as a failure
means never succeeding. `raw_decode` reads document one and stops.

**2. BOTH STARTERS OR NEITHER.** `starters_for` excludes a game unless
both sides are named. One name beside a blank reads as "the other team
hasn't announced" — a claim about the league, when the truth is we read
one side. `game_records` still returns every game, so a caller wanting
the schedule is not punished by the gate.

Cancellation compares against the ONE known-normal value (정상경기)
rather than listing reasons: the field is free text and a whitelist
would pass an unlisted reason through as fine.

`tests/test_kbo_official.py` (NEW, #83) — 30 assertions. Five negative
controls: json.loads instead of raw_decode, half-a-matchup, **T/B
swapped** (which would flip every starter on the board and look
normal), a reason whitelist, and a non-100 code treated as success.

**The code-check control initially did NOT fire** — the check lived in
`fetch_game_list`, which needs network, and nothing exercised it. Added
a stubbed-`requests` block; it now fails correctly. Worth noting because
a 200 with a failure code and a genuine off-day both arrive as "no
rows", and reading that wrong renders a broken call as "no KBO games
today" — a normal-looking page making a false statement about the
league.

### NOT WIRED YET, ON PURPOSE — the scope question

`GetKboGameList` takes ONE date. The pipeline currently walks WEEKS off
mykbostats. So the migration is either narrow (probables only, keep
mykbostats, stay bound by AUP clause 6 — pointless) or full (replace the
schedule walk too).

The cost of full depends on `GetKboGameDate`, the other web method round
5 found and nobody has called. **The probe now calls it.** A month of
dates in one response makes full cheap; one date makes it ~14 calls for
a fortnight — still fine against the league's own servers, but worth
knowing before committing.

**Run the probe, read the SCOPE PROBE block, then decide.** Building the
pipeline change on an assumption about that endpoint is exactly the
mistake the last nine rounds were made of.

---

## PICK UP HERE — KBO SOLVED. The answer was in the payload all along. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### THE BYTE WINDOW EXPLAINED IT AND THEN ANSWERED THE WHOLE QUESTION

The trailing bytes at char 8398:

    ...  "code": "100",  "msg": "성공"  }
    >>> FAILS HERE >>>
    '<!DOCTYPE html>...<title>런타임 오류</title>...'

**The JSON is complete and successful** — `code 100`, `msg 성공`
("success") — and the server then appends an **ASP.NET runtime error
page** to the same response. That is the "Extra data" and the "Expecting
value". Rounds 7 and 8 theorised about BOMs and concatenated documents;
it was a stack trace bolted onto a valid payload, and no amount of
inference was going to produce that.

Keeping partial documents paid off immediately: **`parsed 5 game
row(s)`**, `using G_ID=20260811HHOB0`.

### AND THE STARTERS WERE IN THAT PAYLOAD THE ENTIRE TIME

The window printed the key list, and it contains:

    T_PIT_P_NM / T_PIT_P_ID    away starter, name and player id
    B_PIT_P_NM / B_PIT_P_ID    home starter, name and player id
    CANCEL_SC_NM               cancellation status, in words
    GAME_SC_NM  AWAY_NM  HOME_NM  S_NM  G_TM  LINEUP_CK

T = top of the inning = away, B = bottom = home. **One JSON call to
`/ws/Main.asmx/GetKboGameList` gives game ids, teams, start time,
stadium, BOTH STARTERS with player ids, cancellation status and a lineup
flag.**

`StartPitcher.aspx` — chased since round 1 — is the deep ANALYSIS page,
not the source of the names. It does work (**200, 7253b, 선발 x2, headed
선발투수 전력분석**), so the endpoint hunt was not wasted; it is just not
what probables need.

### THE LESSON, AND IT IS THE SAME ONE NINE TIMES OVER

Every round that printed raw material moved forward. Every round that
reasoned from an error message shipped a fix for a cause that did not
exist. The thing that finally cracked it was pointing the dump AT THE
FAILURE instead of at the start of the body — a two-line change I could
have made at round 6.

### WHAT SHIPS IN THIS FILE
The probe now prints, per game: id, teams, time, BOTH starters, status
and cancellation — then counts how many rows have BOTH names. That count
is the gate a real parser needs: **half a matchup reads as a whole one**,
so a board must fill both sides or show neither.

### NEXT — this is now a build, not a question
1. Run it once more and read the starters table. Confirm names are
   populated at a sane KST hour (this run was 19:xx, games already
   underway).
2. Write the parser into `kbo_precompute`: one POST to
   `GetKboGameList`, tolerate the trailing error page via `raw_decode`,
   read `T_PIT_P_NM`/`B_PIT_P_NM`, gate on both-or-neither.
3. **`CANCEL_SC_NM` is a bonus** — an official cancellation field, which
   is a better source than the homepage text `VOID_RISK_PAT` currently
   scrapes. Worth comparing before switching.
4. **Then drop mykbostats** (AUP clause 6 forbids using their content
   for betting). That was the point of all nine rounds.

---

## PICK UP HERE — KBO round 9. I kept dumping the wrong 1200 bytes. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### THE ERROR MOVED, WHICH MEANS ROUND 8 ALSO FIXED THE WRONG THING

    round 7:  Extra data: line 336 column 2 (char 8397)   body 11460
    round 8:  Expecting value: line 336 column 2 (char 8399)  body 11462

Round 8 switched to `raw_decode` for concatenated documents. It DID
consume document one — the offset advanced past it — and then found
something at char 8399 that is not the start of any JSON value. So the
body is not simply two JSON objects, and round 8's fix, like round 7's,
addressed a cause inferred from an exception message rather than seen.

### THE ACTUAL MISTAKE, AND IT HAS BEEN RUNNING FOR THREE ROUNDS

| what the probe printed | covers |
|---|---|
| first 40 bytes on the wire | chars 0-40 |
| RAW JSON, first 1200 chars | chars 0-1200 |
| **the failure** | **char 8399 of 11462** |

**Every diagnostic in this probe looks at the START of the body. The
problem has never once been at the start.** I added "print the raw
material" three times and every time pointed it at the beginning, then
theorised about 8kb of bytes nobody had looked at.

Round 9 prints a **window around the reported offset** — 250 chars
before, 350 after, in repr, plus the last 200 chars of the body. Whatever
sits at 8399 will be readable instead of guessable.

It also keeps whatever documents DID parse rather than discarding them.
**The first document has parsed successfully in both round 7 and round
8** — the game rows were available both times and were thrown away over
what follows them.

### VERIFIED OFFLINE
Trailing HTML, a genuine second document, trailing junk, and a clean
body: the window reports the stop offset and shows the bytes for each,
and partial documents still yield their game rows.

### THE HONEST STATE
`GetKboGameList` returns **200 with ~11.5kb of real game data on every
run since round 6**, including `G_ID`, `SEASON_ID`, `AWAY_ID`, `HOME_ID`
and `GAME_SC`. The endpoint is not the problem and has not been for
three rounds. **The problem is entirely in how this probe reads it.**

If round 9's window does not make the cause obvious, that is the point to
stop probing and open the URL in a browser — five minutes with the raw
response beats a tenth round of inference.

---

## PICK UP HERE — KBO round 8. My round-7 fix was for the wrong cause. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### THE DIAGNOSTIC WORKED, AND DISPROVED MY OWN FIX

Round 7 added "print the first 40 bytes and the full exception" because
round 6's `could not parse as JSON (JSONDecodeError)` said nothing about
the cause. It immediately earned its place:

    JSONDecodeError: Extra data: line 336 column 2 (char 8397)
    first 40 bytes on the wire: b'{\r\n  "game": [\r\n    {\r\n      "LE_ID": 1,'
    declared encoding: 'UTF-8'  content-type: 'text/plain; charset=UTF-8'

**NO BOM.** The body starts with a plain brace. Round 7 "fixed" a BOM
that was never there — I formed that hypothesis from an exception NAME,
confirmed it in isolation against a synthetic BOM, and shipped it. **A
plausible cause, reproduced in a test I wrote myself, is not the same as
the actual cause.** The `utf-8-sig` decode was harmless and beside the
point; the diagnostic line is what found the truth.

### THE REAL SHAPE: SEVERAL CONCATENATED JSON DOCUMENTS

`Extra data` at char 8397 of 11460 means the first document ENDS there
and another begins. The endpoint returns `{"game":[...]}` followed by at
least one more object. `json.loads` parses exactly one document and
refuses the rest — so it discarded a complete answer for the **second
round running**, both times reporting it as an endpoint failure.

`raw_decode` consumes one document at a time and reports where it
stopped. All documents are merged, so a single-document payload behaves
identically and this cannot regress if the endpoint ever changes.

Verified offline against five shapes: round 7's real two-document CRLF
body, three documents, a single document, a BOM as well, and a
ScriptService `d` wrapper. **All five parse; the game row comes out of
every one.**

### THE PATTERN, THREE TIMES OVER NOW

- rounds 2-4: searched HTML for an id that lives behind a web method
- round 6: got a perfect 200 and reported NO GAME ROWS
- round 7: fixed a BOM that did not exist

Every one is the same failure: **acting on a hypothesis about what is
there instead of printing what is there.** Every recovery came from a
line that dumped raw material. The probe is now mostly made of those
lines, which is why it keeps making progress.

### THIS IS STILL THE LAST HOP
`GetKboGameList` -> real `G_ID` -> `StartPitcher.aspx`. The first call is
confirmed working with real data in hand; only the second's response is
unseen.

- **A fragment with Korean names** -> round 9 is the parser, and
  mykbostats can go (AUP clause 6).
- **500 on StartPitcher** -> `srId` is the only value still guessed.
- **Parse still fails** -> the printed document list and key names are
  the answer. Do not theorise from the exception name; that is what
  produced rounds 7 and 8.

---

## PICK UP HERE — KBO round 7. The endpoint WORKS. My parser threw it away. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### ROUND 6 SUCCEEDED AND THE PROBE REPORTED FAILURE

    CALLING .../ws/Main.asmx/GetKboGameList
      json body: {'leId': '1', 'srId': '0', 'date': '20260811'}
      -> 200 | 11461b
      ---- RAW JSON ----
      { "game": [ { "LE_ID": 1, "SR_ID": 0, "SEASON_ID": 2026,
                    "G_DT": "20260811", "G_ID": "20260811HHOB0",
                    "G_TM": "19:00", "S_NM": "잠실", "AWAY_ID": "HH", ...
      could not parse as JSON (JSONDecodeError)
    NO GAME ROWS.

**200. Eleven kilobytes of perfect JSON. Every field needed.** And the
probe said NO GAME ROWS — because `json.loads` raised *"Unexpected UTF-8
BOM"*. Three bytes. A working answer, discarded, and reported as a
failure of the endpoint.

That is the same shape as every other bug in this sequence, now on my
own side of the wire: **the output could not distinguish "the source
failed" from "I mishandled what the source gave me."** `could not parse
as JSON (JSONDecodeError)` names the exception and says nothing about
the cause, when the first forty bytes would have named it instantly.

Two fixes, both about that:
- `lr.content.decode("utf-8-sig")` — strips a BOM, no-op without one.
  Explicit UTF-8 matters twice over here: the payload carries Korean
  stadium names (잠실) and `requests` guesses ISO-8859-1 when the server
  omits a charset, which would mangle every one while still parsing.
- On any decode failure it now prints **the first 40 bytes as a repr**,
  the declared encoding and the Content-Type. An exception name is not a
  diagnosis.

### AND ROUND 2'S GUESS WAS RIGHT ALL ALONG

`G_ID: "20260811HHOB0"` — exactly the `20YYMMDD + 4 letters + digit`
shape round 2 assumed and got zero matches for. **The format was never
wrong. The place was.** It lives behind this web method and was never in
the page, so no amount of searching the HTML at any format could have
found it. Rounds 2, 3 and 4 were unwinnable, not badly aimed.

### KEYS, NOW KNOWN AND NO LONGER GUESSED

    LE_ID  SR_ID  SEASON_ID  G_DT  G_DT_TXT  G_ID  HEADER_NO
    G_TM   S_NM   AWAY_ID    HOME_ID   GAME_SC

Matched case-insensitively with the old guesses kept behind them: the
dump showed the FIRST row's keys, and a name seen once is not a name
confirmed on every row.

Verified offline end to end against the real payload shape, BOM
included: 2 rows parsed, the `GAME_SC == "1"` game selected over the
finished one, `G_ID`/`SEASON_ID`/`AWAY_ID`/`HOME_ID` all read, Korean
intact.

### THIS IS THE LAST HOP
The chain is now: `GetKboGameList` -> real `G_ID` -> `StartPitcher.aspx`.
Both calls confirmed reachable; only the second's response is unseen.

- **A fragment with Korean names** -> round 8 is the parser, and
  mykbostats can go (AUP clause 6).
- **A 500 on StartPitcher** -> `srId` is the only value still guessed.
- **Empty fragment** -> check `GAME_SC` values in the dump; every game
  may already be live or final at that hour.

---

## PICK UP HERE — KBO round 6. THE CALL IS FOUND. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### ROUND 5 FOUND IT, in the path sweep

    $.ajax({ type: "post", url: "/ws/Main.asmx/GetKboGameList",
             dataType: "json",
             data: { leId: "1", srId: srId, date: $("#txtGameDate").val() } })

**`/ws/Main.asmx/GetKboGameList`** builds `.game-list-n`, and it returns
**JSON, not markup**. Invisible to rounds 1-4 because it is a `.asmx`
web method behind `$.ajax` rather than an `S2iAjaxHtml` block — only the
"every quoted path" sweep could see it.

### THE IRONY, RECORDED SO IT IS NOT REPEATED

**v1 of this probe guessed `.asmx` endpoint names, got 401/401/500, and
that was written down as "no endpoint found"** — which sent four rounds
down the HTML path looking for something that was never there.

**The `.asmx` route was right the whole time.** v1 guessed the wrong
method names, and a wrong guess and a dead route return the same thing.
`GetKboGameList` and `GetKboGameDate` were sitting in the page's own
script for all five runs, waiting to be read rather than guessed.

That is the same lesson as rounds 2, 3 and 4, one level up: **a probe
that guesses can only ever confirm or deny its own guess.** It cannot
tell you what is actually there.

### ALSO: .asmx WANTS JSON, NOT FORM FIELDS

A ScriptService method needs `Content-Type: application/json` and a JSON
body, and answers `{"d": ...}`. Posting form-encoded data yields a 500
that looks exactly like a dead endpoint — almost certainly what v1 hit,
on top of the wrong names.

### ROUND 6

1. POST JSON to `GetKboGameList` with `{leId:"1", srId:"0", date:YYYYMMDD}`.
   **`leId: "1"` is the page's own literal, not an assumption.** `srId`
   `"0"` is the ONE guess left and is labelled in the output.
2. Unwrap `{"d": ...}` defensively — d-as-list, d-as-object, d-as-JSON-
   string and bare-list all handled; **verified offline against all four.**
   The shape inside is NOT guessed at: it prints the raw JSON and the
   key names off the first row.
3. Pick a game with status `1` (the page's own preview branch), read the
   id by case-insensitive key match (`G_ID`/`gameId`/`gid`), and chain
   straight into `StartPitcher.aspx` with real values.

Team codes are read from whatever key the row carries; if none matches,
it sends EMPTY and says so rather than inventing a code.

### READ THE LOG LIKE THIS
- **A fragment with Korean names** -> round 7 is the parser. mykbostats
  can go (AUP clause 6).
- **SOAP fault on GetKboGameList** -> field names or content type. Read
  the fault string; it is descriptive.
- **Empty game list** -> check a date you KNOW has games before
  concluding.
- **`NO ID-LOOKING KEY`** -> the key list is printed. Name it explicitly
  next round; do not guess a third time.

---

## PICK UP HERE — KBO round 5. The page is a SHELL. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### THE MEASUREMENT THAT SETTLES IT

    main page: 200 57178b

**Five runs, 11:21 / 11:35 / 19:07 / 19:20 / 19:26 KST — byte-identical
every time.** A live game centre whose size never moves by a single byte
across eight hours of a playing day is not rendering games. It is a
static frame that fetches everything after load.

That explains all four previous rounds at once:

| round | looked for | why it found nothing |
|---|---|---|
| 1 | 선발 in rendered content | it is in script only |
| 2 | ids matching `20260811LGOB0` | no ids in script — script's `gameId` starts `""` |
| 3 | ids under any pattern | same: they are markup attributes |
| 4 | `<li g_id=...>` in the HTML | **the `<li>`s do not exist until a fetch draws them** |

Round 4 was the right idea aimed at the right place — the place is just
empty on arrival. `$(".game-list-n > li[g_id=...]")` reads a list that
JavaScript builds.

### ROUND 5 STOPS NARROWING AND DUMPS EVERYTHING

Rounds 1-4 each guessed one layer deeper and each guess was wrong in the
same way: assuming the thing was somewhere and searching for its shape.
Round 5 asks the page to name its own calls.

- **`S2iAjax*`**, not just `S2iAjaxHtml` — a `Json` variant would have
  been invisible to every previous round.
- **Every ajax-shaped call**: `$.ajax`, `$.post`, `$.get`, `$.getJSON`,
  `.load`, `S2iAjax*`.
- **Every quoted path in the script.** This is the real safety net —
  it catches `.asmx` web methods and anything called through a wrapper
  the regexes do not know.

**What to look for: the call that builds `.game-list-n`.** It has to
come first. StartPitcher cannot be reached without a `g_id`, and the
`g_id` does not exist until that list is drawn.

Verified offline: the sweep finds `/Schedule/GameCenter/GameList.aspx`,
a `.load()` target, and `/ws/Schedule.asmx/GetGames` in one pass.

### THE HONEST STATE OF THIS THREAD

Five rounds, and the endpoint is confirmed but still uncalled. What has
been genuinely won:

- the game centre does NOT serve starters (reverses a finding that sat
  in this file for three sessions),
- the exact `param` contract, verbatim,
- the id source (`li.attr("g_id")`),
- and now that the page is a shell.

Every one of those came from a round that PRINTED THE SOURCE instead of
reporting a count. Every dead end came from a round that searched for a
shape it had assumed. That is the pattern worth keeping.

**If round 5 also comes back empty, stop probing and open the page in a
browser with devtools.** Five rounds is enough to say the static text is
not going to give it up; watching the network tab for thirty seconds
would. That is not defeat, it is the cheaper tool.

---

## PICK UP HERE — KBO round 4. The ids were never in the script. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### ROUND 3 ANSWERED IT, by printing the source instead of a count

Run 85390946879. All three id patterns found zero — and then the
excerpts said why:

    var seasonId = li.attr("season");   var gameSc   = li.attr("game_sc");
    var gameId   = li.attr("g_id");     var awayTeam = li.attr("away_id");
    var homeTeam = li.attr("home_id");

and, at the top of the page:

    var gameId = "";

**The ids are HTML ATTRIBUTES on `<li>` elements in `.game-list-n`.**
The script's `gameId` starts EMPTY and is filled from the clicked list
item (or a `gameId` URL parameter). So no regex over script values could
ever have found one — there are none. They are not `data-` prefixed
either, which is why that sweep missed them too.

**Rounds 2 and 3 were both looking in the wrong PLACE, not for the wrong
shape.** Three patterns over the wrong corpus is still zero. What broke
the deadlock was round 3 printing the page's own source when it found
nothing, rather than reporting a count — the count is what made the
first two failures unreadable.

### ROUND 4 READS THE MARKUP

No attribute name is guessed. It captures the whole opening `<li>` tag
and prints it verbatim, so every attribute is visible — including
`le_id`/`sr_id`, which the page has still not shown a source for.

It picks a game with **`game_sc == "1"`**, which is not a guess either:
that is the page's own branch — `1` -> setPreview, `2`/`5` -> setLive,
`3` -> setReview. Only a preview game has starters to preview. If none
exists it says so and calls that a TIMING result, not a dead endpoint.

Every value now comes from the page: `gameId` <- `g_id`, `seasonId` <-
`season`, `awayTeam` <- `away_id`, `homeTeam` <- `home_id`, with the
field names from the `param` block round 2 printed. **The only
assumption left is `leId`/`srId`**, defaulted to "1"/"0" and explicitly
labelled in the output as the first suspects if the call fails.

Verified offline against markup matching round 3's description: two
`<li>`s, one final and one scheduled — it skips the final and picks the
scheduled one, and lists every attribute it saw.

### READ THE LOG LIKE THIS
- **A fragment with Korean names** -> round 5 writes the parser, keyed
  on markup somebody has seen. mykbostats can go (AUP clause 6).
- **`GAME LIST <li> TAGS: 0`** -> the list is filled by an earlier
  fetch. Print the `.game-list-n` block and read it, the same way round
  3 read the script. Do NOT guess an attribute name.
- **`NO game_sc==1`** -> every game today is live or final. Timing, not
  a dead endpoint. Re-run earlier in the KST day.
- **A 500 with real values** -> `leId`/`srId` are wrong; they are the
  last unknown.

### ALSO IN THIS RUN
Tier 2 reproduces (`30 entries | 30 w/stats | 30 w/runs`). NPB
reproduces (157 rows, 109 upcoming, zero risk vocabulary). Nightly ran
GREEN after the `calibration_picks.py` fix — archive published, 2548
entries, all four required files present.

---

## PICK UP HERE — KBO round 3. 2026-08-11

**One file: `kbo_fragment_probe.py`.** Suite unchanged at 82.

### ROUND 2 GOT THE CONTRACT, then stopped on a bad guess

The valuable half worked. Run 85388251099 printed the page's own call
block verbatim:

    S2iAjaxHtml({ url: "/Schedule/GameCenter/Preview/StartPitcher.aspx",
      param: { leId, srId, seasonId, awayTeam, homeTeam,
               awayPit, homePit, gameId }, async: false })

**EIGHT fields**, and round 2 was sending four — `awayTeam`, `homeTeam`,
`awayPit`, `homePit` were all missing. Printing the block BEFORE calling
is the only reason we know that instead of chasing a 500.

Then: `GAME IDS: 0 on the page`. The probe stopped rather than firing
blind, which was right — but the id format was **my second wrong guess
in this file**. `20260811LGOB0` matched nothing in 57KB, and a count of
zero cannot distinguish "no ids here" from "ids in a shape I did not
anticipate".

### ROUND 3 STOPS GUESSING

- **Three id patterns, not one**, and it reports which hit. The round-2
  guess is KEPT so its failure stays visible rather than being quietly
  replaced. The third keys on the NAME the page uses (`gameId: "..."`)
  rather than what the value looks like — that one cannot be wrong about
  format.
- **`data-*` attributes** dumped too, in case the ids live in markup.
- **When nothing matches, it PRINTS THE SOURCE** — every `gameId`
  mention in the script, verbatim, up to twelve. Round 2 printed a count
  and stopped; a count is what made "wrong guess" and "no ids" look
  identical.
- **All eight field names**, from the page's own `param` block.
  `awayPit`/`homePit` are sent EMPTY on purpose: setPreview checks
  `if (awayPit == undefined)` before firing, which reads as "this
  endpoint RESOLVES the starters" rather than "you pass them in". If
  that reading is wrong the response will say so.

Verified offline against five plausible id shapes — the round-2 format,
3-letter codes, no sequence digit, lowercase, and a wholly different
`KBO-2026-0811-07`. **All five are caught by at least one pattern.**
Round 2 would have found only the first.

### READ THE LOG LIKE THIS
- **A fragment with Korean names** -> round 4 writes the parser, keyed
  on markup somebody has now seen. mykbostats can go (AUP clause 6).
- **200, empty body** -> the params are right but something else is
  needed; the CALL BLOCKS section is still the reference.
- **`NO IDS MATCHED ANY PATTERN`** -> read the `gameId` excerpts it
  prints. Do NOT guess a third format.
- **`gameId does not appear at all`** -> it is supplied by a fetch that
  happens BEFORE this one. Find that call, not this value.

### ALSO CONFIRMED IN RUN 85388251099
Tier 2 reproduces: `standings 200 | 30 entries | 30 w/stats | 30 w/runs`.
NPB reproduces: 157 rows, 109 upcoming, zero risk vocabulary.

### WORKFLOWS — only THREE are scheduled
`nightly-data` (6 AM ET), `slate-picks` (1/5/7 PM ET), `intl-late-refresh`
(5:20 AM ET). The other **nine are manual-only probes** costing nothing
when idle, six of which have already answered their question. Worth
KEEPING: each records how a source was verified, and deleting them loses
the reasoning behind a parser's shape. If the Actions sidebar gets
noisy, move them to an archive folder rather than deleting.

---

## PICK UP HERE — NPB parity CLOSED, KBO round 2 ready. 2026-08-10

**Suite 82, FAILING: none.** Three files.

### NPB PARITY — CLOSED, and the answer is "there is nothing to show"

KBO's board carries `void_risk` — the league's own "Chance of Heat
Cancellation", published in advance on a game still ON. NPB's carried
nothing there, and **a missing badge is unreadable**: on one board it
meant "no risk", on the other "not measured", with nothing on screen
telling them apart.

Measured three times, most recently run 85313739682:

    157 dated rows | 109 upcoming | 0 cancel | zero risk vocabulary

across 中止 雨天 順延 延期 恐れ 見込み 予備日 微妙 流れ. npb.jp publishes
no advance warning of any kind.

**So the label says that**: `no rainout warning published`, on
`app/views/NPB.py`, gated to **scheduled AND open-air** games only —
under a roof the question is already answered by the roof badge, and two
hedges on one card read as more doubt than either deserves.

**WHAT IT DELIBERATELY DOES NOT SAY:** that NPB never calls a game off in
advance. The probe found ZERO cancelled games anywhere on the page, so
the forward-cancellation case had no opportunity to appear and remains
UNMEASURED. Claiming it would be the same overreach as the badge this
replaces. Re-run in the June rainy season to settle it.

### KBO ROUND 2 — `kbo_fragment_probe.py` (NEW) + its own workflow job

Round one established the game centre does NOT render starters
(`x8 raw, x0 rendered`) and handed over the endpoint its own script
calls. This one calls it.

**IT PARSES NOTHING, ON PURPOSE.** `S2iAjaxHtml` injects markup so the
response is an HTML fragment nobody has seen, and every wrong answer in
this whole sequence came from a probe that invented the structure it
parsed — v1 NPB split on a `<div class="date">` that does not exist, v1
KBO guessed three `.asmx` names (401/401/500), v2 KBO matched
`[가-힣]{2,4}` and returned ten Korean UI words as names. This prints the
raw fragment and lets a human decide what the container is. A parser
comes NEXT round, keyed on markup somebody has actually looked at.

**THE POST FIELD NAMES ARE ALSO UNKNOWN AND ARE NOT GUESSED.**
`setPreview` names nine values; the AJAX `data:` block is what maps them
onto fields. The probe prints that block VERBATIM *before* attempting any
call, because a 500 from wrong field names looks exactly like a 500 from
a dead endpoint — and last time that ambiguity was read as "no endpoint
found". The params it does send are labelled `FIRST GUESS`. It tries GET
and POST both, since a 405 from the wrong verb is also indistinguishable
from a dead route.

Verified offline: the game-id regex matches `20260811LGOB0` and the
call-block regex captures a realistic `S2iAjaxHtml({url:..., data:{...}})`
including its field names. **The live call is untested** — that is the
run.

Added as a SEPARATE workflow job (`kbo-fragment`), not bolted onto
`kbo-probables`: different questions, and one failing must not hide the
other's output.

### NEXT
1. **Actions → Open-question probes.** Read `kbo-fragment`'s RAW
   FRAGMENT section. If names are in there, round three writes the
   parser and mykbostats can go (AUP clause 6). If the body is empty,
   the CALL BLOCKS section holds the right field names.
2. **Tomorrow's 1 PM slate-picks** is the first with tier 2 —
   `grep -c proj_total data/mlb/games.json`, and the log ends
   `N with a projected total`.
3. `live_hits` is committed and unused. Viability check first: real
   denominators in the 40-70 range, or the floors refuse most states.

---

## PICK UP HERE — TIER 2 IS LIVE. 2026-08-10.

**Suite 82, FAILING: none.** The last dark piece of item C is wired.

### THE ANSWER, run 85313739682

```
standings regularSeason  200 | 30 entries | 30 w/stats | 30 w/runs
                             e.g. Rays: 519 runs in 117 G
TIER 2 BUILDABLE
```

**The `e.g.` line is what makes it a finding rather than a count.**
`teams/stats` printed `?: 591 runs in 119 G` — no team name, because
there wasn't one. That row is the LEAGUE AGGREGATE, and it looks like a
club until you notice the blank. It survived two rounds recorded as
"PARTIAL: 1 of 30". Standings gives a named club.

### WHAT SHIPPED

**`app/engines/mlb_run_rates.py` (NEW).** Turns one standings response
into `{"rs_pg", "ra_pg", "games"}` per club. Thin on purpose — three of
the four probe rounds went wrong in the PARSE, not the fetch, so
`parse_standings()` is pure and tested offline against a payload
matching the real shape.

**`calibration_picks._write_mlb_slate`** fetches once for all 30 clubs
BEFORE the per-game loop (inside it would be thirty requests a slate),
measures `league_rs_pg` from those same clubs, and writes `proj_total`.

**`run_total.project_total` is unchanged and is the SAME engine KBO and
NPB use.** `league_rs_pg` is a parameter it measures from whatever teams
it is handed, not a frozen constant, so MLB's run environment goes in
with no second copy of the maths. Verified end to end on a 30-club
payload: league 4.256 rs/pg, and totals of 10.1 (Rockies@Dodgers), 9.3
(WhiteSox@Yankees), 7.5 (Guardians@Mariners) — a sensible spread around
an MLB average.

**ERA IS NOT PASSED.** `run_total` shades a total by the starters' ERA
against the league's, and neither figure is on disk for MLB.
`starter_adjustment` returns 0.0 for a missing ERA, so this is the pure
team-rate projection — a real, smaller claim, and better than inventing
an ERA to make a bigger one. Adding starter ERA later would sharpen it.

### TWO WAYS A WRONG NUMBER REACHES THE FRONT PAGE, both refused

1. **A ZERO WHERE A MEASUREMENT IS MISSING.** A club with `runsScored`
   absent is unmeasured, not one that has scored no runs. A 0.00 rs_pg
   drags the league average down AND makes that club the worst offense
   in baseball — both invisible on a card. Such clubs are dropped.
2. **A PARTIAL LEAGUE.** 30 or nothing. With 22, eight games get no
   projected total, tier 2 fires on some and not others, and the ranking
   silently mixes two sorts — some games on three tiers, some on two,
   nothing on screen saying so. `fetch_team_run_rates` refuses and says
   why. The probe refused a partial for the same reason and was right to.

A standings outage returns a reason rather than raising: this runs
beside six pick builders and must cost tier 2, not the day's picks.

`tests/test_mlb_run_rates.py` (NEW, #82) — 20 assertions, 5 negative
controls (zero-for-missing, accept-a-partial, count-divisions,
outage-raises, fetch-inside-the-loop), all confirmed red.

### VERIFY, and this one is visible on the page
1. Next slate-picks run, the log line now ends `N with a projected
   total`. Expect it to equal the game count.
2. `grep -c proj_total data/mlb/games.json` — non-zero.
3. **Home's hero card.** With tier 1 tied (two games at edge_net 3 on
   08-10), tier 2 now breaks that tie, and `why_first` may say "Highest
   projected run total on the slate" where it used to fall to the
   alphabetical tiebreak.

### STILL OPEN
- **KBO fragment probe.** `/Schedule/GameCenter/Preview/StartPitcher.aspx`
  confirmed at 11:35 KST. `S2iAjaxHtml` injects markup, so these return
  **HTML FRAGMENTS, NOT JSON** — the next probe fetches with a live
  gameId and dumps ~2KB RAW, unparsed. Guessing structure is what made
  v1 and v2 wrong. This is the last thing before dropping mykbostats.
- **NPB label still not in the repo.** `grep -c "NO ADVANCE"
  app/views/NPB.py` returns 0. The verdict is earned and reproduces
  cleanly (157 rows, 109 upcoming, zero risk vocabulary).

---

## PICK UP HERE — 2026-08-10. KBO UNBLOCKED. MLB probe was under-reporting.

**Suite 81, FAILING: none.**

### KBO — THE ENDPOINT, AT LAST. Run 85311921317.

```
'선발' x8 raw, x0 in RENDERED content | 19 script blocks
THE PAGE'S OWN AJAX CALL (verbatim from its <script>):
  url: /Schedule/GameCenter/Preview/StartPitcher.aspx
  url: /Schedule/GameCenter/Preview/LineUp.aspx        (+6 more)
  setPreview(section, leId, srId, seasonId, gameId, awayTeam, homeTeam, awayPit, homePit)
```

**`/Schedule/GameCenter/Preview/StartPitcher.aspx`** — named
unambiguously, pulled verbatim from the page's own script, at **11:21
KST** so the "starters not posted yet" caveat does not apply.

**These return HTML FRAGMENTS, not JSON.** `S2iAjaxHtml` injects markup.
Whatever comes back is a page to parse, not a payload to read — which
shapes the next probe: fetch it with a real `gameId` and **dump the raw
fragment unparsed**. Do not guess its structure; guessing the structure
is what made v1 and v2 both wrong.

This is the last thing between here and dropping mykbostats (AUP clause
6 forbids using their content for betting).

### MLB — THE PROBE WAS WRONG, NOT THE API. Run 85312622391.

```
standings regularSeason  200 | 30 entries | 30 w/stats | 0 w/runs
```

Thirty entries. Thirty carrying `runsScored`. **Zero counted.** The
verdict then ranked shapes by `w/runs`, picked `teams/stats hitting` with
its ONE league-aggregate row, and reported *"tier 2 stays dark"* —
declaring tier 2 unbuildable off a payload holding all thirty clubs.

**Cause: two places extracted entries and only one learned the new
shape.** `_diagnose` was taught the standings nesting
(`records[].teamRecords[]`); `main()` kept its own copy keyed on the
top-level lists, which are empty for standings. Diagnostic saw thirty,
counter saw none, in the same row of the same line.

Third time this repo has been bitten by a computed thing and a rendered
thing disagreeing because they were derived separately — and the worst
version yet, because it produced a **confident negative about an endpoint
that works.** "Tier 2 is not buildable" is exactly the kind of finding
that gets written down and closes an avenue for months.

`_entries()` is now the single extractor and both callers go through it.
Verified offline: 30 entries / 30 w/stats / **30 w/runs**, verdict flips
to TIER 2 BUILDABLE.

**A third copy was still hiding in `_diagnose`'s fallback branch and the
new test found it, not me.** That is the assertion earning its place on
its first run.

`tests/test_mlb_rsra_probe.py` (NEW, #81) pins that exactly one place
extracts entries, that the diagnostic and counter agree, and that
`teams/stats` and hydrate still parse. Four negative controls, all red.

### NEXT
1. **Re-run the MLB probe.** Expect `30 entries | 30 w/stats | 30
   w/runs` and TIER 2 BUILDABLE. If so, write RS/RA into the slate and
   let `run_total` compute `proj_total` — the ranking is already wired
   and tested for it.
2. **Write the KBO fragment probe** — fetch StartPitcher.aspx with a live
   gameId, dump ~2KB raw.
3. **NPB reproduces cleanly** (157 rows, 109 upcoming, zero risk
   vocabulary; score-tag gap 153 vs 47-with-digits confirms the
   played-check fix holds). The label is still NOT in the repo —
   `grep -c "NO ADVANCE" app/views/NPB.py` returns 0.

---

## PICK UP HERE — MLB standings shape added to the probe. 2026-08-10

**One file. Suite 80, FAILING: none.** Not a finding — an instrument.
Run it and read the diagnostics.

### WHY

Every `teams/stats` shape returns ONE entry, and that entry is the
LEAGUE AGGREGATE (591 runs in 118 G), not a club. That is not "statsapi
lacks per-team runs" — it is that endpoint answering a league-level
question. The probe correctly refused to call it a finding.

Standings answers the right question: each `teamRecord` carries
`runsScored` and `runsAllowed` for THAT club, and `leagueId=103,104`
covers all 30 in one call. That is exactly what tier 2 of the best-games
ranking needs and has never had.

**STILL A HYPOTHESIS. Nobody has called this endpoint.**

### TWO WAYS IT WOULD HAVE SILENTLY MISREPORTED, both fixed first

Adding the url alone would not have worked, and both failures look like
"the endpoint is broken" rather than "the probe is wrong" — the exact
pattern that has now burned this repo three times.

1. **`_diagnose` counted the wrong level.** Standings nests one deeper:
   entries live under `records[].teamRecords[]`, not a top-level `teams`
   or `stats` list. Counting `records` alone reports **6** (the
   divisions) for a payload holding all 30 clubs — and 6-of-30 reads
   exactly like the partial failure this probe already refused once.
2. **`_walk_for_runs` looked only for `runs`.** Standings spells it
   `runsScored` / `runsAllowed`. The walker would have traversed a
   perfect payload, found nothing, and reported 0 with runs — the
   endpoint working and the probe calling it empty.

Verified offline against payloads matching each API's documented shape:
`teams/stats` -> 1 entry / (591, 118); a 3-club standings stub -> 3
entries across 2 division records; a full 6-division stub -> **30
entries, 30 with runs, verdict flips to TIER 2 BUILDABLE**.

### READ IT LIKE THIS

- `entries 30 | 30 w/runs` -> tier 2 is buildable. Next is writing RS/RA
  into the slate and letting `run_total` compute `proj_total`; the
  ranking is already wired and tested for it.
- `entries 30 | 0 w/runs` -> the query is wrong, not the API. Docs, not
  a new source.
- `entries 6` -> the nesting fix did not land.

### The KBO probe on the same run
Should now exit 0 and print `THE PAGE'S OWN AJAX CALL` with the url and
the `setPreview(... awayPit, homePit)` signature. **That url is the next
real step** — call it with a live gameId. If it prints `NONE FOUND`, the
script changed shape: dump it and read it. Do NOT guess a url; v1
guessed three `.asmx` names and got 401/401/500.

---

## PICK UP HERE — live hits props, engine only. 2026-08-10

**Suite 80 files, FAILING: none.** New engine + test. **NOTHING RENDERS
YET** — this is deliberately engine-first, headless and testable, before
a view touches it.

### WHAT IT ANSWERS

"He's 1-for-2 and I want 2+ hits — what are my chances?"
`conditional_rate(df, hits_so_far=1, pa_so_far=2, line=2)`

An EMPIRICAL CONDITIONAL FREQUENCY: his real games that reached the same
state, and how many finished at or above the line. Numerator and
denominator both real, both returned.

**NOT a model.** "He needs one more hit in two likely at-bats, his rate
is .270, assume a binomial" produces a confident number from an
assumption nobody can check. PAs are not independent draws — the pitcher
changes, the order turns over, a blowout empties the bench. All of that
is inside the real games; none of it is inside a binomial.

### PINCH HITS — HANDLED BY DOING NOTHING, AND THAT IS THE POINT

A game where he was lifted after 2 PAs with 1 hit FINISHED with 1 hit.
It lands in the denominator, not the numerator, and correctly counts as
a loss. No substitution detection needed.

**The failure mode is the opposite: someone "cleaning" the short games
out.** Measured at a 12% removal rate — keeping them **42.3%**, dropping
them **48.8%**. Six and a half points of pure optimism, biased exactly
the way that costs the bettor, and invisible on screen.

**DO NOT add a minimum-PA filter to `_game_states`.** A game that ended
early is a result, not a defect. `removal_rate()` reports removals
separately, which is the honest place for it.

### THE BULLPEN — BESIDE THE NUMBER, NEVER BLENDED IN

The base rate ALREADY covers bullpens structurally: in every historical
game where he was 1-for-2, his later ABs also came against relievers.
Late pen exposure is the normal shape of a game and is baked in.

What it cannot see is THIS pen. Adjusting for that needs a weight — how
many points is a B-grade pen worth? — which would be invented and then
hidden inside one number. Same argument as the best-games strict tiers.
The caller shows pen quality alongside, with its own label and window,
from the Bullpen Board data that already exists.

### WINDOWS — ONE, STATED, NOT MIXED

| quantity | window |
|---|---|
| conditional frequency | the batter pull's span (season; `DEFAULT_START_DATE`) |
| pen quality | Bullpen Board's own — shown beside, never folded in |
| batter recent form | **NOT USED, deliberately** |

Conditioning on state already cuts ~150 games to ~60. Adding "and he's
hot" takes it to ~15 — trading a real measurement for a noisier one to
chase a signal unverifiable at that size. If form is wanted later, show
BOTH numbers with BOTH denominators. Do not merge them.

### SAMPLE FLOORS, and the arithmetic behind them

`MIN_SHOW = 25` (no percentage below it), `MIN_TRUST = 50`. A .270 hitter
over 150 games reaches 0-for-2 ~80 times and 1-for-2 ~59 — comfortable.
But 2-for-2 happens ~11 times and 3-for-3 about 3. The count is ALWAYS
returned even when the rate is not: "6 of 11" is useful, "55%" off 11
games is not.

Interval is **Wilson, not the normal approximation** — the normal one
returns 33%-117% at 3-of-4, and a band claiming more than certainty is
worse than no band because it looks like arithmetic. Control 5 proves it.

### Six negative controls, all confirmed red
filter short games (the big one) · treat the state as "at least" · read
`line` as remaining · drop the floor · normal approximation · fold
removal into the rate.

### NEXT, and read this before building the view

1. **It is unproven and must say so on screen** until graded. This is the
   first number on the site a person acts on WITHIN SECONDS with money
   already down — every other board is published pregame and graded
   after. Log the state at query time `(batter, hits, PAs, line, ts)` into
   the calibration record from day one and show its hit rate against the
   league baseline like every other board.
2. `DEFAULT_START_DATE` caps this at ONE SEASON, ~150 games. Widening to
   two doubles every denominator but mixes a player who may have changed.
   A real trade — make it deliberately, do not inherit it.
3. WNBA points (the 11-at-halftime case) is **NOT buildable**:
   `parse_boxscore` stores final lines only, no period splits anywhere.
   ESPN exposes them; that is a new fetch, new storage, new nightly cost.
   Probe first.

---

## PICK UP HERE — 2026-08-10, KBO probe filter

**Suite 79 files, FAILING: none.** One file changed, one added.

### THE KBO PROBE COULD NOT HAVE ANSWERED ITS OWN QUESTION

v2 reported *"NAMES ARE ON THE PAGE: 10 candidates near starter markers,
server-rendered, no XHR. The KBO migration is unblocked."* It was not.
The ten were:

    기록이 됩니다 등록 라인업 선택 업데이트 전력 전력분석 전력비교 키플레이

"is recorded", "will be", "register", "lineup", "select", "update",
"power", "power analysis", "power comparison", "key play". UI vocabulary,
every one. **Two independent causes, both now fixed.**

**1. THE CORPUS.** The probe counted 선발 in RAW html, so eight
occurrences inside a `setPreview()` function and a **commented-out alert
string** were read as a server-rendered table. A commented-out alert is
not even executed. It now strips `<script>`/`<style>` and prints BOTH
counts, because the gap is the finding: raw high + rendered zero means
the page references starters and fetches them over AJAX — a completely
different next step from "parse the table".

**2. THE FILTER.** `[가-힣]{2,4}` plus a hand-written stoplist. A
stoplist cannot win: it needs the word foreseen, and rendered content has
its own nav labels and headers, so the same false positive would return
from a different corpus. Now structural — **exactly three syllables, and
the first is a common Korean surname.** Korean names are overwhelmingly
surname + two-syllable given name; surnames are a small closed set.

Syllable count must come first: 전 is a genuine surname, so 전력 and
전력분석 sail through a surname check alone.

**Precision over recall, deliberately.** Rare two- and four-syllable
names are dropped. For a probe that is the right trade — a missed name
understates, an invented one misdirects and cost a session here.

**MY FIRST VERSION LEAKED and I only caught it by testing against the
actual ten.** 기록이 passed: 기 IS a surname, and the word is a noun plus
a subject particle. The rare surname tail (기 반 왕 금 옥 육 맹 제 모 탁
국 어 은 편 용) is all genuine surnames AND common noun syllables — it
buys almost no recall and costs precision on every noun starting with
one. Dropped. Result: **0/10 UI words accepted, 11/11 real KBO pitcher
names caught.**

**It is still a heuristic.** 이용자 ("user") is three syllables starting
with the commonest surname in Korea; no syllable rule separates that from
a person. That is why the probe now prints the ACCEPTED names *and* the
REJECTS, and why the verdict says to check them against tonight's actual
probables. A count can be wrong in silence; a list cannot.

### `tests/test_kbo_name_filter.py` (NEW, #79)

Pins the exact ten verbatim, asserts real names still pass (a filter
rejecting everything would satisfy the first half alone), and asserts the
DATA FLOW rather than the presence of a line.

**That last part was a bug in my own test.** It first checked only that a
`re.sub(r"<script` call existed somewhere. Setting `rendered = html` on
the line above left that call in place doing nothing and the assertion
stayed green — the same failure as rule 26, where an assertion matched a
workflow's comment instead of its command. It now walks the AST: every
`rendered` assignment must be a Call, and nothing may slice raw `html`
afterwards. Six negative controls, all confirmed red.

### NOT DONE, and needs your other session

**The NPB label is NOT in this repo.** `grep -c "NO ADVANCE" app/views/NPB.py`
returns 0. A version of it existed in my workspace — well written, citing
run 85245341493 and correctly distinguishing "no forward WARNING"
(measured: 109 upcoming games, zero risk vocabulary) from "never cancels
in advance" (NOT measured: zero `<div class="cancel">` anywhere on the
page, so the case had no chance to appear). It was never committed. Find
it in that session or re-write it — do NOT let the two of you write it
twice.

### RUN 85252013581 — the KBO fix landed and REVERSED a recorded finding

```
STRUCTURE: 57178b | '선발' x8 raw, x0 in RENDERED content | 19 script blocks
ALL starter vocabulary is inside <script>
```

**The game centre does not serve starters server-side.** Retracted at
its source below (search RETRACTED). The other two probes reproduced
exactly: NPB `157 rows | 109 upcoming | 0 risk vocabulary`, MLB still
`1 club with runs, not 30` (the league aggregate, 591 runs in 118 G).

**And the run exposed a second bug, in the probe's own exit path.** It
printed *"NO STARTER VOCABULARY AT ALL ... re-run mid-afternoon KST"*
and `exit 1`. Both halves wrong: the vocabulary was there eight times,
and timing cannot move JavaScript into the DOM. Worse, exiting
suppressed the AJAX url — the one genuinely useful thing the run could
produce.

Fixed by splitting the two zeros, which are different questions:

| condition | meaning | action |
|---|---|---|
| `n_raw == 0` | genuinely absent | timing IS a real explanation — re-run |
| `n_raw > 0, rendered == 0` | referenced in script | NOT a failure. Print the endpoint, exit 0 |

The referenced-not-rendered branch now extracts `S2iAjaxHtml({url: ...})`
and the `setPreview(... awayPit, homePit)` signature **from the script
text** — `rendered` is empty by definition there, so extracting from it
would always find nothing and look like the endpoint had vanished. If no
url matches it says so rather than guessing; v1 guessed three `.asmx`
names and got 401/401/500.

Verified offline against markup matching the logged shape: the url
`/Schedule/GameCenter/StartPitcher.aspx` and the setPreview signature
both extract correctly. Three more negative controls on top of the six
already on the name filter.

### Still open
- **Tier 2 (`proj_total`)** — MLB probe correctly refused to half-fire:
  the one entry with runs is the LEAGUE AGGREGATE (591 runs in 118 G),
  not a club. Standings endpoint is the untested lead.
- **KBO AJAX** — `setPreview(... awayPit, homePit)` and
  `S2iAjaxHtml({url: "/Schedule/GameCenter..."})` are in the CONTEXT
  output. Extract the URL verbatim and call it with a real gameId. Do not
  guess `.asmx` names again — v1 did and got 401/401/500.

---

## PICK UP HERE — state as of 2026-08-10 (evening)

Perf audit + correctness sweep on the shipped item C. **Suite 77 files**
(one new). Everything below was MEASURED, not inferred.

### PERFORMANCE — no action needed, and here are the numbers

Benchmarked against real data with a cache shim standing in for
streamlit, so these reflect what the app does including cache hits:

| path | cold | warm |
|---|---|---|
| calibration record (162 KB) | 5.82 ms | **0.07 ms** |
| `summary()` | — | 0.09 ms |
| `load_slate("mlb")` | — | 0.08 ms |
| `rank_games()` over 10 real games | — | 0.03 ms |

One Home paint = **10 file reads, 0.6 ms**. `_load_cached(stamp)` is
earning its keep at 83x on the record.

- **`slate_guard` has no caching and reads two paths per call. Checked
  before flagging: 0.08 ms. Leave it.** A cache there would need the same
  mtime-stamp treatment or it would serve a stale slate.
- **Growth is the only thing to watch.** 158 KB over 15 days = 10.6
  KB/day, ~1.9 MB by season end. The cold merge is linear, so ~70 ms
  cold at 2 MB. Not urgent; know it before it surprises you.
- Cold start ~500 ms, essentially all pandas/requests/bs4 pulled through
  `statcast_engine`. Per PROCESS, not per request. Not worth restructuring.

### THREE REAL BUGS, all found by looking at the produced file

The 2026-08-10 slate looked complete — 10 games, both starters, 8 edges.
It was not. **Read the artifact your pipeline writes, not just its exit
code.**

**1. Weather was null on all ten games.** `weather_temp`, `weather_wind`,
`weather_condition` — zero of ten. `wind_adj` was 0 on every game (one
distinct value in the whole file). MLB does not post park weather until
close to first pitch, and slate-picks' FIRST and most important run is
1 PM ET, six hours early.

GameCard has done the right thing all along — its "in-house weather
desk" falls back to the National Weather Service and its own comment
says MLB posts late and it fills the gap "most of the day".
`_write_mlb_slate` never asked. **Two parts of one app disagreeing about
the weather for one game — rule 21, and the slate was the wrong side.**

Fixed: NWS fallback (roofed parks skipped, as Weather_Board does),
`weather_source` recorded so a forecast is never mistaken for an
observation, and the temperature now feeds `grade_matchup` so the
>=80F/<=65F O/U signals can fire on the 1 PM build at all.

**2. TWO WIND ENGINES, and the slate called the one that can't read
MLB's format.** `wind_engine.wind_hr_adj` handles compass
("12 mph SW", what NWS gives). `player_of_the_day._wind_hr_adj` handles
field-relative ("8 mph Out To CF", MLB's own). `_parse_wind` returns None
for field-relative ON PURPOSE — its docstring says so and names the other
function. So on the 5 and 7 PM runs, where MLB HAS posted a wind, the
slate wrote `wind_adj` 0 and `wind_note` None. Silently. Measured:

    "8 mph Out To CF"   -> (0, None)      "15 mph In From CF" -> (0, None)

Fixed with a router: field-relative first (it states which way the ball
carries), compass as fallback. Not merged into one function — they answer
with different confidence from different inputs. **`tests/test_mlb_slate_wind.py`
(NEW, #77)** asserts both engines are CALLED, not merely imported; two
negative controls confirm it catches the revert.

**3. `why_first` said "weather and park swing" having read no weather.**
Consequence of 1 and 2: the swing was real but came from the park factor
alone. A wrong number is catchable; **a right number under a wrong label
is not.** `_swing()` now returns which signals it measured and the label
names only those.

### Also fixed
- **`edge_signals` were published and read by nothing.** The file holds
  `"WHIP: edge Boston Red Sox (1.28 vs 1.55)"`; the card showed a bare
  letter. Rule 20, on the one page whose claim is "here is where the
  model has an opinion" — the reasoning IS the product. `edge_reasons()`
  now renders the lead game's signals.
- **NPB probe's played-check was wrong, and it is why v2's verdict was
  absurd.** Production requires DIGITS inside `<div class="score1">`;
  the probe tested for the tag's PRESENCE. Scheduled games carry an empty
  placeholder, so 154 of 157 future rows were discarded as played —
  that is the "3 upcoming" number. Now uses production's regex, and
  STRUCTURE prints both counts so the gap is visible. **Copying a
  selector is not copying a parser.**

### Two handoff items were stale
- `wnba-lineup-probe.yml` is ALREADY gone from the root.
- The admin-credential check cannot work as written: `auth_config.yaml`
  is gitignored and lives on Render's disk, so it never appears in a zip
  or a fresh clone. **It has to be checked on Render**, not from the repo.

### PITCHER SPLITS WINDOW — new, his request

The Game Card's STATS / STRIKES tables were **season only**, on a page
whose whole job is tonight's matchup. A starter's season line can be four
months old, and every other window control in the app — the grade window
ten lines above it, the lineup filter, Bullpen Board, Player of the Day
— already offered one.

Now: **Season / L10 / L5 / L3 / Last game**. Nothing estimated —
`get_pitcher_advanced_splits` slices raw Statcast rows through
`recency_windows` BEFORE any metric is computed, so IP, the games count
and every rate are honest for the window.

`l3` and `l1` are new keys in `recency_windows`, the ONE shared
definition — not a second map in the view.

**THE SAMPLE PROBLEM, and what was done about it.** `Last game` is about
25 batters faced. A .400 BA against on one night renders in the same
column, font and colour scale as a .240 over 700. statcast_engine already
carried a long comment about the empty-split case rendering "BA .000,
SLG .000, WHIP 0.00" — a line describing the most dominant pitcher who
ever lived — whose stated reason was that **"the table has no sample
column to contradict it."**

Three things fix that and are pinned by
`tests/test_pitcher_splits_window.py` (NEW, #78):

- **`G` (games) is now a column in BOTH tables**, second, right after
  Split — a denominator read after the number it qualifies has already
  done its damage. STRIKES had no IP either, so it previously had no
  sample at all.
- **`G` is never colour-ranked.** It is a sample size; shading it would
  claim more games is better or worse.
- **`THIN_WINDOWS` lives in `recency_windows`**, beside the slicing, so
  the warn-list cannot drift from the window list. A thin window prints
  a small-sample line above the table naming the actual game count, and
  calls out the platoon rows separately — a starter can face three
  lefties in a game, and "vs LHB" over three at-bats is an anecdote.

Also removed: `splits_vs_r` / `splits_vs_l`, the old season-only fetches.
The Matchup table was their only consumer and it now fetches per window,
so leaving them would have been two cached calls nothing read — rule 20,
in the same batch that fixed another instance of it.

**Six negative controls, all confirmed red:** drop G from STRIKES, offer
a window `apply_window` doesn't implement, wire the control to nothing,
remove the warning, colour-rank G, make `l1` slice to zero.

`_games` was also added to the `empty` return of
`get_pitcher_advanced_splits` — the populated path always had it, so a
caller reading the sample got a KeyError on exactly the case where the
sample matters most.

### Verify
1. `git pull`, run the suite. **78 files, FAILING: none.**
2. **After the next slate-picks run**, read the log line — it now ends
   `N weather from NWS forecast`. On the 1 PM run that number should be
   close to the open-air game count. If it is 0, the NWS fallback is not
   firing and tier 3 is back to park-only.
3. `grep -c nws_forecast data/mlb/games.json` — non-zero on a 1 PM build.
4. **The ranked card still has never been seen.** Three games, one line
   naming the tier the sort used, now with the lead game's actual
   signals beneath it.

---

## PICK UP HERE — state as of 2026-08-10 (afternoon)

**Everything below this block is still accurate. This is the delta.**

### The red test was the test's own bug, not a leaked fixture

`tests/test_slate_guard.py` was the only failing test. FIX-THIS-NEXT.md
ranked "a stale fixture on disk" first; **it was wrong, and the way it
was wrong is the interesting part.**

`staleness_note()` for MLB reads BOTH locations and keeps whichever
declares the later slate date — `app/data/mlb/games.json` (which the
test stubbed) and repo-root `data/mlb/games.json` (which it did not
touch at all). That second path was empty for months, so the omission
was invisible. The moment `calibration_picks` wrote a REAL dated slate
there, that file out-dated every fixture the test wrote, every MLB case
returned `ok=True`, and `staleness_note` returned `''` for all five.

**The test was defeated by the feature it was written to protect.** The
five assertions were fine; they were never reached. Fixed by backing up,
blanking and restoring the repo-root path too — the same
backup/blank/restore the other three leagues already had. Verified with
a real dated slate in place, and the real file is byte-identical
afterwards.

Generalises, and it is now rule 27: **a test that stubs a path must stub
every path the code under test reads.** `_read()` deliberately reads two
locations; a fixture covering one of them is a fixture covering none.

### Item C's before-1PM state is CONFIRMED LIVE

Screenshot at 11:02 ET: "Tonight's MLB slate builds around 1 PM ET, once
MLB posts probable starters." Framed section, hairline rule, no false
alarm. Verify-list step 2 is closed. **Step 3 — the ranked card itself —
is still unseen**, and needs a look after a same-day `slate-picks` run.

### Decisions taken, so nobody re-opens them

- **Dome flags stay in `intl_venues.py`. CLOSED, decided against.**
  Moving them to published data would break the "unknown ≠ open"
  guarantee that `roof()` exists to provide: a fetch failure or partial
  write would silently return `None` for every venue, where source code
  cannot fail to load. It also makes a fallback depend on the network
  that its caller already fell back FROM. And it buys nothing — 12 NPB
  venues and 11 KBO patterns that change about once a decade are a
  constant, not data. Same reasoning as `park_factors.py`. **Do not
  re-propose this as a cold-start fix.**
- **WNBA Volume now carries season AND L5, paired.** Not a swap. A bare
  "FTA L5" of 6 is unreadable — the reader cannot tell a player who
  always draws six from one whose attempts just doubled, and the
  doubling is the only reason to open the tab. The pair is the signal.
  L10 deliberately not added: six columns for two stats on a tab already
  carrying ten, read on an iPad, and L10 sits between two numbers the
  reader already has.
  **Stocks stays season-only on purpose** — the precompute windows the
  COMBINED `stocks` figure but not `stl`/`blk` separately, so there is no
  `l5_stl` to show, and deriving one from the combined number would put a
  label on a quantity that isn't what it says. Rule 21 cuts the other
  way here: the asymmetry is honest because the data is asymmetric.
- **mykbostats is going, not staying.** Clause 6 forbids betting use.
  This is no longer "unexamined" — it is decided. See E3 below; the only
  thing standing between here and dropping it is probables.

### Three probes delivered, NONE of them run yet

All three write nothing, commit nothing, and print a verdict line. **Run
them before building anything on top of what they ask about** — rule 22
exists because this repo has shipped correct, tested code with no
working source behind it.

**FIRST RUN 08-10, run 85209788549 — two probes were WRONG and were
rewritten. Read this before trusting any verdict from them.**

- **KBO: ~~a real finding~~ — WRONG, AND RETRACTED 2026-08-10. See the
  block at the top of this file.** This said
  `Schedule/GameCenter/Main.aspx` is "server-rendered and already
  contains 선발 투수" and that the client-side premise was false for that
  page. **It is not server-rendered.** Run 85252013581, with the probe
  finally separating script from content, measured
  `'선발' x8 raw, x0 in RENDERED content | 19 script blocks`. All eight
  live inside a `setPreview()` function and a **commented-out alert
  string** — the page TALKS ABOUT starters and fetches them over AJAX
  after load. A commented-out alert is not even executed.

  **Three runs recorded this as an unblock and it never was.** v1 read
  raw html, v2 read raw html and added a stoplist filter that passed ten
  Korean UI words as names. The original premise in this file — KBO
  probables are client-side — was RIGHT all along, for the game centre
  too. Do not re-derive the retraction; it cost three runs.

  The `.asmx` guesses returned 401/401/500 and must not be retried:
  guessing is what produced them. The real next step is the endpoint the
  page itself calls, which the probe now prints verbatim from its script
  rather than exiting before it gets there.
- **NPB: the probe was wrong, not the site.** v1 split on
  `<div class="date">`, which does not exist on that page, found zero
  dated blocks, and reported "no forward-looking warnings" — a verdict
  it had never measured. `npb_precompute.parse_games()` has parsed this
  exact page in production for months using `<tr id="dateMMDD">`. v2
  uses its selectors verbatim and prints a STRUCTURE line first; if that
  says zero rows, the NPB build is already broken and nothing after it
  is an answer.
- **MLB: verdict NOT earned, do not record it.** v1 tried one hydrate
  shape, got 0/30 and printed "NOT BUILDABLE HERE". **Zero out of thirty
  is the signature of a malformed query, not a missing field**, and v1
  could not tell those apart because it never checked whether any stats
  block came back. v2 tries four documented shapes and prints entries /
  w-stats / w-runs per shape. **Tier 2 is not closed.**

The generalisation, and it is the same one as rule 27: **a probe that
invents the structure it parses can manufacture either answer.** When
the pipeline already parses a page, the probe reads it the same way — a
second parser is a second thing to be wrong. Two of three v1 probes
guessed; both guessed wrong; one of them would have shipped a label
asserting something never checked.

| script | answers | if the answer is "no" |
|---|---|---|
| `npb_void_probe.py` | does npb.jp publish a forward-looking cancellation warning like KBO's? | ship a LABEL saying NPB publishes none, not an invented badge. That still closes the parity gap — rule 21 is about the reader being able to tell, not about both boards having the same badge |
| `mlb_rsra_probe.py` | can tier 2 (`proj_total`) be built from team RS/RA on statsapi, which we already depend on? | tier 2 stays dark. **Still do not substitute the O/U signal count** — it counts signals toward Over and is not a number of runs |
| `kbo_probables_probe.py` | is there a direct endpoint for KBO probables, which the rendered page draws client-side? | ship KBO without probables and label the board, rather than keeping a source clause 6 forbids |

`kbo_probables_probe` prints the `.asmx`/`.ashx` URLs the schedule page
itself references. **If the guessed endpoints 404, that list is the real
output** — it is ground truth and the guesses are not.

All three must run from **Actions**, not a Codespace: Korean and
Japanese sites geo-fence and rate-limit by region, and ESPN already
taught this repo that an IP-range result from a laptop predicts nothing.

`.github/workflows/open-question-probes.yml` runs all three on manual
dispatch — Actions tab, "Open-question probes", Run workflow. Three
SEPARATE jobs on purpose: they answer unrelated questions, and as
sequential steps a Japanese site being down would hide the MLB answer.
**Record what each verdict said in this file**, including a "cannot be
built" — that closes an item just as well as a yes, and an unrecorded
probe result means somebody runs it again in three weeks.

### Suite

**76 files** (was 75; `tests/test_wnba_context_windows.py` is new).
Same five streamlit-only failures in a bare container, green in the
Codespace.

`test_wnba_context_windows` asserts the PROPERTY, not the columns: for
every context column, the window named in the header and the window of
the key behind it must agree, and no recent-form column ships without
its season baseline. Rename or drop a column and it stays quiet; feed
"FTA L5" the season key and it goes red. **Three negative controls
confirmed red** — label/key mismatch, orphaned L5 with no baseline, and
a windowed key with the window stripped from its header.

---

## PICK UP HERE — state as of 2026-08-10

**Item C is LIVE and its CI half has really executed.** First real run of
`calibration_picks._write_mlb_slate()` produced:

```
2026-08-09 | 15 games | 14 with an edge
```

Tier 1 of the ranking is alive on a real slate — `grade_matchup`
resolved both starters' splits on 14 of 15 games. That was the single
biggest unknown in the whole item and it is closed. Suite in the
Codespace: **76 files, FAILING: none.** (My container shows 5 failing;
they are the streamlit-only ones documented below and are expected.)

**Still never seen: the ranked card itself.** Every load so far has hit
a degrade path, because the slate is only current on the ET day it was
built. First sighting will be after a `slate-picks` run, on that same
day.

### Two Home defects found by looking at the live page, both now fixed

Neither was in the item. Both showed up only once real screenshots
existed, which is the argument for looking at the page rather than the
suite.

**1. THE THIRTEEN-HOUR DEAD ZONE.** slate-picks runs at 1, 5 and 7 PM ET
because probables don't exist before midday. So from midnight to 1 PM —
over half of every day — there is legitimately no MLB slate for today,
and Home's top card was saying *"the slate-picks job hasn't published
since"*: the sentence for a broken workflow, fired daily at a workflow
that is fine, pointing whoever read it at something green.

Same mistake this repo already made once, with the WNBA warning that
said "the nightly fetch may be failing" through the All-Star break. The
rule left behind: **a confident wrong diagnosis is worse than no
message.**

`slate_guard._not_built_yet()` now separates *not due yet* from *broken*.
It is deliberately narrow and fires only when all three hold: the league
has a known build hour (`_FIRST_BUILD_HOUR`, **MLB alone** — the absence
of the other three is the mechanism, not an oversight); that hour hasn't
come round yet in the league's own timezone; and what's on disk is
either nothing or **exactly yesterday's** slate. That last clause is
what stops this becoming "mute the warning when it's inconvenient" — a
three-day-old slate is a real outage at any hour and keeps shouting.

`_FIRST_BUILD_HOUR["mlb"] = 13` duplicates slate-picks' first cron
(`0 17 * * *` UTC). The duplication is deliberate — reading a workflow
file at request time to render a sentence would be worse — and
`test_slate_guard` now **pins the constant to the cron** and fails if
either moves without the other. A known one-hour hole under EST is
written down in the constant's comment rather than left to be
discovered.

**2. THE EMPTY STATE WASN'T A CARD.** The no-slate branch was
`st.caption(note)` — loose grey text floating above the chip rail with
no frame, at the top of the landing page. Honest words in a presentation
that reads as "something failed to load", and it's the state a reader
sees for most of the day. It's a proper card now, matching "Today's
board isn't published yet" further down the same page. No "build it
live" button, unlike that card: rule 5, Home makes zero network calls.

### Five negative controls, all confirmed red

After two tests shipped last session that passed without proving
anything (rules 25 and 26), every case here was verified by breaking the
code on purpose:

| mutation | caught by |
|---|---|
| give the other leagues a build hour | kbo/npb/wnba each get MLB's message |
| drop the "exactly yesterday" guard | 3-day-old slate stops being a fault |
| drop the hour check | 15:00 gets the gentle message |
| revert the branch entirely | 06:00 gets the outage message |
| move the cron, not the constant | the cron/constant pin |

One note on method: the first mutation initially failed via a `KeyError`
crash in an unrelated earlier test rather than via its own assertion —
an artifact of an inconsistent mutation, not a weak test. Re-run in the
realistic shape (all four leagues given an hour) it fails on the three
intended assertions by name.

### Verify, in order

1. `git pull`, run the suite. **76 files, FAILING: none** in the
   Codespace.
2. Load Home **before 1 PM ET** → "Tonight's MLB slate builds around
   1 PM ET…", inside a card, not floating.
3. Load Home **after a slate-picks run, same ET day** → the ranked card.
   **Nobody has seen this yet.** Check three games, a one-line reason
   above them naming the tier the sort used, and the lead game genuinely
   holding the biggest `edge_net` in `data/mlb/games.json`.
4. KBO and NPB chips unchanged.

---

## PICK UP HERE — state as of 2026-08-09

**Everything below the NEXT "PICK UP HERE" is background from 08-07 and
is still accurate. This block is what changed today.**

### ITEM C IS BUILT. It has never executed. Read the next paragraph.

The best-games hero card is shipped, tested and wired end to end, and
**not one line of the CI half has run in production.** Rule 22 exists
because of exactly this: `parse_homepage_schedule()` was correct and
tested and had no caller, and KBO died every run while 66 tests stayed
green. `_write_mlb_slate()` is a new function whose first real execution
will be a scheduled job. Read the slate-picks log before believing it.

**The near-miss, recorded because it is the same bug twice.** The slate
was first written to repo-root `data/mlb/` while `slate_guard` read only
`app/data/`. That is a green run, a log line saying the file was
written, and a card that never sees it. Worse: `app/data/` is
GITIGNORED and only arrives via the nightly release archive, and
slate-picks publishes no archive — so writing there would have left the
file on the Actions runner to die with the job.

The repo had already solved this and I nearly missed it.
`engines/calibration._repo_path()` documents the identical split:
Render checks out the whole repository, so repo-root `data/` resolves in
production, and `app/` is the service root, not the checkout root.
`slate_guard._read` now reads BOTH locations and prefers whichever
declares the later slate date — not first-wins, because on the day both
exist first-wins would pin the app to whichever path was checked first
and the staleness would be invisible.

### The pieces

- **`app/engines/best_games.py` (NEW).** The ranking, and nothing else.
  No streamlit, no network, no file reads — which is the whole reason it
  is an engine and not code inside the view: it can be tested headlessly.
- **`slate_guard`** gains `mlb` (Eastern; an MLB schedule day IS an
  Eastern day) and the two-location read above.
- **`calibration_picks._write_mlb_slate()`** runs FIRST in `main()`,
  before the pick builders, in its own try. A slate failure must not cost
  the picks and a pick failure must not cost the slate. Every number it
  writes comes from an engine the site already uses — weather_engine for
  the schedule, matchup_grades for the edge, park_factors, wind_engine.
  There is no second copy of any ranking logic.
- **`Home._render_best_games()`** at the very top of `render()`.
- **`tests/test_best_games.py` (NEW, #76).**

### The ranking, as decided, and one thing it cannot do yet

Strict tiers: **biggest modeled edge → highest projected run total →
biggest weather/park swing.** Closest matchup rejected — a coin flip is
the ABSENCE of a modeled opinion. Tiers, not a weighted composite: the
weights would be invented, and the card can always say why a game is
first in one true clause.

**TIER 2 NEVER FIRES AND THAT IS NOT A BUG.** `engines/run_total` needs
each team's runs scored and allowed per game; nothing on disk carries
those for MLB. So `proj_total` is deliberately never written, ranking
falls through to tier 3, and the tier is wired and tested so it lights up
the day the field exists — same posture as `announced_starters()` for
WNBA. **Do not substitute the O/U signal count for it.** That counts
signals toward Over; it is not a number of runs, and ranking by it would
be a different quantity wearing the decided label. If you want tier 2
live, the work is a team RS/RA source for MLB, and it is a new scraper
with a new failure mode — probe it first.

**MISSING IS NOT ZERO**, per tier. A game with no posted starters has no
edge; that is not an edge of zero and must not outrank a game measured at
zero, nor be treated as the worst game on the slate. A game missing only
the total still competes normally on edge and on swing.

The weather/park swing weights in `best_games` are **calibration
constants, not measurements** — judgements about how much each signal
moves a game, in one file, like `styles/stat_scales.py`. The score is an
ORDERING quantity used to break a tie and is never displayed; the card
names the signals that fired, because those are real.

### Three degrade paths, all exercised by hand

| on disk | card shows |
|---|---|
| nothing, or a past date | slate_guard's own sentence, naming the date |
| slate, no starters posted | "N games — starters not posted yet" |
| slate with signals | the ranked card |

The middle one earns its branch: it is what every morning looks like, and
ranking an unscored slate produces ALPHABETICAL ORDER WEARING THE COSTUME
OF A RANKING. `has_any_signal()` is the guard.

### Rules held

Rule 5 (Home makes zero network calls) — the card reads CI's file;
`test_best_games` fails on `requests`/`urlopen`/`httpx`/
`get_todays_games_with_weather` appearing in Home.py. Rule 4 (Home cannot
write `lc_sport_seg`) — the jump uses `_goto_sport` when the switcher is
not on MLB. Rule 10 and the design rule — the hero is forward-looking and
last night's graded outcome stays below it; the test asserts the ORDER of
the `_render_*` calls by parsing `render()`, because a substring search
cannot see order.

### TWO TESTS THAT PASSED WITHOUT PROVING ANYTHING

Both caught by breaking the code on purpose. Both are the same lesson.

**1. The alphabetical tiebreak was rescuing broken tiers.**
`rank_games` ends with a team-name tiebreak so the card does not reshuffle
between refreshes. When a tier stops discriminating the sort falls
through to it — and three of the six ranking fixtures were named such
that alphabetical produced the RIGHT answer anyway. Re-introducing the
exact bug the module exists to prevent (missing edge sorting as zero)
left every assertion green.

Fixed by naming every expected winner `z-...` and every loser `a-...`, so
a broken tier now falls through to alphabetical and puts the LOSER first.
**Seven negative controls now run**: missing-as-zero, each tier deleted,
tiers 1 and 2 swapped, unverified park factor read, hero moved below Last
night, `has_any_signal` forced true. All seven go red.

**2. A workflow assertion matched the COMMENT, not the command.**
`test_calibration_picks` asserts slate-picks commits `data/mlb/games.json`.
Deleting the path from the git-add left the test green — because the long
explanatory comment above the step still named the file. This repo puts a
paragraph above every tricky step, so any assertion about what a workflow
DOES has to strip comment lines first. `_commands_only()` now does.

That test also had to change for a legitimate reason: it pinned the exact
string `git status --porcelain -- data/calibration.json`, and moving two
paths into a shell variable broke the spelling while keeping the
property. Rule 11. It now asserts git status / never git diff / both
paths present, and four controls confirm each clause bites.

### The rest of the batch (see the 08-07 block for context)

- **KBO was publishing a leaderboard to nobody.**
  `_render_batting_leaders()` was written in full and never called, while
  `kbo_precompute` wrote `batters.json` every run. Rule 20's third
  disguise: computed-never-rendered, written-never-called, and now
  **rendered-never-invoked**. `tests/test_no_dead_renderers.py` (NEW,
  #75) fails on any `_render_*` in a view without a call site in its own
  file. Exact rather than heuristic because nothing imports a view.
- **WNBA live tracking was a STARTING problem, not a fetching one.**
  `st.fragment` fixes `run_every` at creation and a fragment rerun does
  not re-run module scope, so the poll interval was decided from a
  snapshot taken before the fragment ever ran. Open the board at 6:55 for
  a 7:00 tip and it polled NEVER. The condition is now "is there a game
  tonight that has not finished". Also: `_render_slate` already returned
  the right answer and the caller threw it away while recomputing it.
- **WNBA context columns carry their window** — `FTA szn`, `TO szn`,
  `STL szn`, `BLK szn`. Zero columns added. `l5_fta`/`l10_fta`/`l5_to`/
  `l10_to` are published nightly and still read by nothing; switching to
  them is data-free and is HIS call, not a cleanup.
- `roster.py`'s `utcnow()` → ET, the only naive datetime in the repo.
- `sport_switcher()`'s docstring said "Only MLB is wired to real data",
  contradicting the caption twenty lines below it.
- `staleness_note` named the wrong job for MLB ("the nightly build"),
  which would have sent you to debug `nightly-data` while `slate-picks`
  was the one down.
- Four unused imports.

### A WRONG CALL IN THIS SESSION, recorded so it isn't repeated

A crude sweep for "fields a pipeline writes that no view reads" reported
KBO's **home/away splits and H2H run averages as unrendered.** Both are
rendered fine. The sweep collected dict-key literals and grepped `app/`,
so it could not follow keys consumed inside the same function
(`home_w`/`away_l` build `home_record`, which KBO.py draws) or keys
renamed at the publish boundary (`a_avg_runs` ships as `away_avg_runs`).
It also flagged `l15_pra`, which `player_of_the_day` builds with an
f-string. **A key-literal grep cannot see a rename or a dynamic access**,
and dynamic access is the normal idiom here for anything windowed.

What survived verification: `quality_starts`, `earned_runs`, `risp_avg`,
`high_total`, `low_total` are genuinely published and read by nothing.
Leaf stat fields, not features.

### Do these in order

1. Upload the batch, `git pull`, run the suite. Expect **`TESTS:76`**
   with the same five streamlit-only failures.
2. **Watch the next `slate-picks` run and read one line:**
   `mlb slate: wrote N game(s) for <date> (M with a modeled edge, ...)`.
   `M` will be 0 on an early run and that is expected — probables post
   one to three hours before first pitch. If the line is ABSENT, the
   slate step failed and the message above it says why.
3. **Then confirm the commit landed** — `data/mlb/games.json` must appear
   in the repo. If the log says it wrote the file and the repo has no such
   file, the commit step is the problem, not the writer. That distinction
   is the whole reason step 2 and step 3 are separate.
4. **Open Home after a slate-picks run.** Before probables: "N games —
   starters not posted yet". After: the ranked card.
5. **Open the WNBA board BEFORE a tipoff and leave it.** Scores should
   start moving within ~75s with no reload.
6. KBO board should show a **Batting Leaders** card.
7. Still watch the KBO coverage line on a day KBO actually plays (V2).

---

## PICK UP HERE — state as of 2026-08-07

**Everything below the next divider is background. This block is what
you do first.**

### V2 IS DONE. F2 is answered. Pitcher H2H is unblocked but useless yet.

Runs 84488187205 (late refresh) and 84488729291 (probe) closed three
items between them. No errors in either.

### The coverage counter earned itself on its first run
It printed:

```
KBO: slate 2026-08-07 coverage — venue 0/5, first pitch 0/5, a named starter 5/5
NPB: slate 2026-08-07 coverage — venue 6/6, first pitch 6/6, a named starter 6/6
```

Two things wrong in that line, and **only one of them was in the
scraper**:

- **`venue 0/5` was CORRECT.** Every KBO game on 2026-08-07 was called
  for extreme heat. The probe dumped the card:
  `Kia Tigers LG Twins Canceled Extreme Heat` — no `<time>` element at
  all. A called game has no clock, `_card_time_venue` correctly refused
  to read "Extreme Heat" as a venue, and NPB's 6/6 on the same run
  proves the pipeline path works. **The schedule-card fix is working;
  KBO has simply been heat-canceled two days running.**
- **`a named starter 5/5` was a LIE.** KBO writes
  `g.get("away_starter") or "TBD"`, so the field is never falsy. The
  KBO copy of the counter tested truthiness while the NPB copy tested
  against "TBD" — two copies of one idea, disagreeing inside a single
  run, on a slate the homepage had just reported `0 of 15` starters
  for.

Both are fixed in this batch: the counter now lives in
`app/engines/intl_slate.py`, both pipelines import it (rule 21), a
called-off slate explains its own zeros, and
`tests/test_slate_coverage.py` pins all of it.

### Pitcher game logs: the OPP column is there
Round 4 parsed `GameLogs.aspx` with `pd.read_html` — four tables, one
per month, 19 starts:

```
columns: ['APR','OPP','ERA','RES','PA','IP','H','HR','BB','HBP','K','R','ER','OAVG']
first row: [4.02, 'SAMSUNG', 0.0, nan, 25, '6', 2, 0, 5, 0, 4, 1, 0, 0.1]
```

Per-start, per-opponent, server-rendered, and readable with the same
`pd.read_html` the leaderboards already use. **Pitcher-vs-team H2H is
buildable for KBO.** Two landmines are recorded under the item below —
read them before writing the parser, one of them silently corrupts
dates.

### UI batch, 2026-08-07 — seven changes, all shipped together

1. **Game picker is a carousel.** Pagination removed entirely
   (`gc_page`, `PAGE_SIZE`, "Page 1 of 3"). The whole slate is now one
   horizontally scrollable, scroll-snapped row of real `st.button`s.
   Streamlit has no carousel and buttons cannot live in raw HTML, so
   the scrolling is CSS on a keyed container (`st-key-gc_gamestrip`) —
   the same mechanism every card already uses. Selection state and the
   `_pick_game` callback are untouched.
2. **Weak spots rebuilt.** It rendered in FOUR visual languages stacked
   (borderless table, two bordered box-grids, prose captions) with the
   colour key described in a sentence above all of it. Now one unit
   everywhere: a labelled row with a bar whose LENGTH is the xSLG and
   whose COLOUR is the verdict, one drawn legend at the top. Length
   first, colour as confirmation — a colour-only heatmap is unreadable
   to anyone colour-blind and slow for everyone else.
3. **Missing batter names — fixed.** The bullpen "vs this arsenal"
   table called `.set_index("Player")`, and `_base_styler` calls
   `.hide(axis="index")`, so the names were dropped before rendering.
   `HR_Edge_Board` lost its rank column to the identical mistake.
   `tests/test_gamecard_ui.py` now fails on ANY `.set_index()` in a
   view, because this is a class of bug and not two instances.
4. **Switch hitters labelled.** A switch hitter renders two or three
   rows. The combined row (no probable posted, `stand=None`, i.e. every
   PA from both sides) was labelled with a bare "S" while its siblings
   read "S (L)" / "S (R)" — same player, same batting order, different
   numbers, nothing to tell them apart. It now reads **"S (both)"**.
   It is deliberately NOT labelled with a side: that row is a blend,
   and naming a side would have been a confident wrong answer.
5. **L25 everywhere.** `apply_window` always supported `l25`; the Game
   Card's lineup Window was the only control missing it. Also filled
   the gaps in Bullpen Board (L10, L5) and batter trends (L10).
6. **Cards flattened.** `div[class*="st-key-card_"]` had a gradient and
   two shadows on every panel — the page read as a stack of grey slabs
   competing with dense tables for contrast. Now transparent, separated
   by space and a hairline. Third generation of this card: outline →
   surface+shadow → flat. Glossary keeps a red left rule so the
   reference block stays findable.
7. **League nav restyled, wiring untouched.** Still
   `st.segmented_control` with key `lc_sport_seg` — `app.py` and
   `Home.py` both depend on that machinery (rule 4) and none of it
   moved. Purely CSS: pill shape, 44px tap targets for iPad, and the
   active league filled rather than outlined so you can tell at a
   glance which board you are on.

**One test needed updating, not weakening.** `test_stale_state.py`
named two call sites by hand and one of them stopped existing in the
rewrite. It now finds every subscript using `gc_selected_game_idx` by
pattern and asserts each runs after the clamp, plus asserts `gc_page`
stays gone — a half-removed pager whose state survives unclamped is
precisely the stale-index crash that file exists for.

### Visual batch 2, 2026-08-07 — colour meaning, grid, picker, header

**Cell colour is now ABSOLUTE.** `app/styles/stat_scales.py` (new) holds
four cut points per stat in raw units; `_magnitude_column` uses them
when the column has a scale and only falls back to the old
column-relative normalisation when it does not. Before this, colour came
from each column's own min and max — the same .285 was gold in one table
and violet in another, and changing a filter recoloured every cell
without a value moving. **Direction is still the caller's**
(`favor_high` / `favor_low`), because 26% whiff is elite for a pitcher
and awful for a hitter; the number carries no verdict of its own, so the
scale must not invent one.

**Those cut points are calibration constants, not measurements.** They
are judgements about where a stat stops being average, anchored on
ordinary league ranges, and nothing recomputes them. Argue with them in
that one file — never special-case a scale at a call site, which is how
an app ends up with five definitions of "good".
`tests/test_stat_scales.py` pins the property that matters: the same
value renders identically regardless of what else is in the column.

**Tables got vertical rules.** The only structure was horizontal, so a
run of eight numbers read as a stripe and you had to track back to the
header to know which stat you were on. Hairlines at a twelfth the
strength of the row rules — you should feel the columns, not see them;
a full-strength grid becomes graph paper and fights the cell fills,
which are the signal. Numbers right-aligned so the ones column stacks.
No column gained or lost anything.

**Picker cards carry first pitch**, and the selected card lifts via
box-shadow rather than thickening its border — a 2px-on-select border
shifted every neighbour by a pixel as you moved along the strip, which
reads as jitter on a swipe.

**Headline and conditions.** Venue, first pitch and time are one meta
line with rules instead of a second gold headline. The weather band is a
fixed four-column grid with hairline dividers, ordered
condition/temp/wind/park — the three that change hourly first, the
constant anchoring the end.

### Two-layer bug: the switch-hitter label, 2026-08-07

The label fix shipped earlier was correct and **still showed a bare "S"
on screen.** `bats_chip()` in table_style.py rendered
`str(v).strip().upper()[:1]` — right for "L" and "R", silently
destructive for every qualified label. "S (both)", "S (L)" and "S (R)"
all came out as "S", so the lineup showed the same player twice at the
same batting order with different numbers and nothing telling the rows
apart. The view was fixed; the formatter threw the fix away one layer
later.

**Rule 20 again — follow the signal to the pixel.** A correct value that
a downstream formatter truncates is indistinguishable from never having
fixed it. `tests/test_gamecard_ui.py` now asserts the chip returns what
it was handed, for every label the view can produce.

The chip also no longer uppercases the whole string (that turned
"S (both)" into a shouted "S (BOTH)"), sizes to its content instead of a
fixed 17px box, and cannot wrap inside a narrow Bats column.

### Tables use the whole window

`.block-container` had Streamlit's default side gutters even under
`layout="wide"`. On a page whose main content is fourteen-column stat
tables, that gutter was the difference between reading five columns and
reading nine — every pixel of it came straight off the data. Now
`max-width: 100%` with minimal side padding, and `.lc-tbl-wrap` cells
carry tighter HORIZONTAL padding only. Vertical padding is untouched on
purpose: row height is what makes a dense table scannable, and squeezing
it turns the board into a spreadsheet.

### One control language, site-wide — 2026-08-07

The pill treatment was written scoped to the league nav. Every other
segmented control and pill group kept the older bordered-grey style, so
the SAME widget looked like two different things depending which page
you were on — Bats and Window on the Game Card, form window on WNBA,
prop tabs, every board's filters.

That is not a taste problem. A control's whole job is to answer "which
one is on", and when the answer is styled differently in two places the
reader re-learns it on every page.

The rule now lives **unscoped** in `kc_theme`. Three states, no
ambiguity: unselected is transparent with muted text and no border (a
row of options should not look like a row of buttons demanding to be
pressed), hover is the faintest wash, selected is filled accent with
dark text and is the only strong thing in the group. Plain `st.button`
matches — same pill radius, same quiet default, same filled accent at
`type="primary"`, which is what the game picker's cards use.

The nav keeps only what is genuinely nav-specific: centred, and 44px
instead of 40 because it is the first thing touched on every page.

**A real bug fell out of this.** The mobile block was setting
`stButtonGroup` to `min-height: 38px` — SHRINKING touch targets on the
one device where they matter most. Now 44px there too.
`tests/test_control_language.py` asserts no control anywhere is under
40px, that the selected state is defined unscoped, and that scoped
overrides set layout only and never a background colour — a per-board
colour override is exactly how the drift started.

**The test needed two goes.** Its first version read the MOBILE override
of `.stButton > button` because that rule appears earlier in the sheet,
and reported the base rule missing when it was fine. It now asks "does
ANY rule for this selector declare the property" rather than "does the
first one" — a test that parses CSS has to know the difference between
a rule and an override.

### Why KBO, NPB and Home missed the restyle — 2026-08-07

**Three selectors draw cards, and only one of them was flattened.**

- `div[class*="st-key-card_"]` — container cards, what the MLB views use.
  Flattened first.
- `.pf-card` — raw HTML from `card_open()`/`card_close()`. **This is what
  KBO and NPB render**, so both international boards kept the previous
  generation of the design while every other page moved on.
- A local override in `Home.py` for `st-key-card_home_`, which outlived
  the global rule it was overriding — the home page was the only page
  still drawing gradients and shadows.

Nothing in the code said the three had to agree, and they do: it is the
same object to a reader. `tests/test_control_language.py` now asserts
none of them paints a gradient or a shadow, wherever it is defined,
including the copy inside Home.py.

**What survived on Home, deliberately:** the coloured top rule and the
hover lift. Those carry information — which board is live, and that the
card is clickable. The fill and the shadow said nothing.

**Expanders joined the control language.** "Every pick from last night",
"Weak spots", the glossary — the one control that opens something, and
still a filled grey slab with a hard border while everything else had
gone quiet-until-active. Now a wide button: transparent, faint wash on
hover, hairlines above and below, 44px target, and the header takes the
accent when open. The open state keys off `details[open]` — the
browser's own flag — so it cannot drift with a Streamlit release the way
an internal class name would (rule 9).

### Do these in order

1. Upload this batch, `git pull`, run the suite. Expect
   **`TESTS:70 FAILING: none`**.
2. **Run `Late slate refresh` on a day KBO actually plays.** The line
   to read is the coverage line. On a played slate, `venue 5/5,
   first pitch 5/5` closes V2 for good. `a named starter 0/5` is
   EXPECTED and is not a defect — see F2.
3. Everything else is a build decision, not a verification. The
   biggest open product item is still **C** (best-games hero card),
   which is blocked on recording an MLB slate and has been the whole
   time.

### Decisions taken, do not re-litigate
- **The repo stays PUBLIC.** Going private would 404 the release-asset
  download in `app/fetch_data.py` — Render falls back to live Statcast
  pulls and says so in a warning that fails nothing, i.e. a silent data
  outage — and private repos stop getting free Actions minutes. If it
  ever goes private: create a fine-grained PAT, set `GITHUB_TOKEN` in
  Render, confirm the build log prints `[fetch_data] OK`, THEN flip.
- **He commits via GitHub's web editor**, which writes straight to
  `main`. The Codespace is therefore usually BEHIND, not ahead.
  `git pull` first; "nothing to commit, working tree clean" is the
  expected result there, not a failure.
- **A red workflow is not automatically a repo defect.** `The job was
  not acquired by Runner of type hosted` plus an internal-server-error
  correlation id is GitHub's. Check githubstatus.com before debugging,
  and do not re-run into an outage — queued runs all fire at once when
  capacity returns, which is exactly how two concurrent publishes
  happen.

---

## READ THIS BEFORE YOU ACT ON ANYTHING BELOW

A stale handoff that gets trusted is worse than no handoff: it sends a
session to redo something already done, or — as of this audit — to
believe a feature is live when it has never once executed. This file is
a summary. **The repo is the truth, and a green repo is not a green
pipeline (rule 14).**

```bash
cd /workspaces/honestygfymodel
git pull
git log --oneline -12
fails=""
for t in tests/*.py; do python "$t" >/dev/null 2>&1 || fails="$fails $(basename $t)"; done
echo "FAILING:${fails:- none}"
```

Then, for anything marked PENDING, **check it is still pending.**

```bash
ls tests/*.py | wc -l                                     # 76
python tests/test_no_dead_renderers.py | tail -1          # both leaderboards draw
python tests/test_best_games.py | tail -1                 # Home makes no network calls
grep -c _render_batting_leaders app/views/KBO.py          # 3 = def + 2 call sites
grep -c _could_go_live app/views/WNBA.py                  # 2 = live poll starts pre-tip
grep -c utcnow app/engines/roster.py                      # 0 = no naive datetimes left
grep -c \'"mlb"\' app/engines/slate_guard.py               # 2 = item C UNBLOCKED
grep -c _write_mlb_slate calibration_picks.py             # 2 = defined AND called
grep -c _render_best_games app/views/Home.py              # 2 = def + call
grep -c _not_built_yet app/engines/slate_guard.py         # 2 = def + call
grep -c 'st.caption(note)' app/views/Home.py              # 1 = the comment only
ls data/mlb/games.json                                    # appears after a slate-picks run
grep -c void_risk kbo_precompute.py                       # 3  = V3 in
grep -c void_reason app/views/KBO.py                      # 3  = board shows it
python tests/test_return_arity.py | tail -1               # FAILING: none
grep -c fetch_homepage_schedule kbo_precompute.py         # 2  = defined AND called
grep -cE '^\s+_hp, _hs =' kbo_precompute.py               # 0  = the crash is gone
                                                          #      (anchored: the docstring
                                                          #       quotes the broken line)
grep -c _card_time_venue kbo_precompute.py                # 2  = venue/time fix in
grep -c 'fetch failed twice' app/engines/intl_weather.py  # 1  = weather retry in
grep -rc publish-archive .github/workflows/nightly-data.yml  # 1  = item G closed
grep -c coverage_line kbo_precompute.py                    # 2  = shared counter in
grep -c coverage_line npb_precompute.py                    # 2  = and on both boards
wc -l wnba_precompute.py                                  # 1085 = comments restored
grep -c intl_weather npb_precompute.py                    # >0 = NPB weather WIRED
grep -c _weather_badges app/views/KBO.py                  # 2  = KBO shows weather
grep -c _weather_badges app/views/NPB.py                  # 2  = NPB shows weather
# (item C is now BUILT — see the 08-09 block. The two greps above
#  replace these; they said 0 when C was blocked.)
grep -c 'class="venue"' kbo_precompute.py                 # 2  = schedule-page regex
                                                          #      still dead; TODAY is
                                                          #      repaired from the homepage
ls .github/workflows/ | wc -l                             # 11
ls wnba-lineup-probe.yml                                  # should NOT exist — stray
```

**Update this file in the same commit that ships the work.**

---

## AUDIT, 2026-08-06 (second) — repo zip + the logs of failed run 84386218583

Checked on disk and against a real workflow log, not believed.

### THE HEADLINE: KBO has been failing every run, and nobody saw it.

The last session shipped the homepage venue/time repair, watched 66
tests go green, and pushed. **The repair has never executed.** Every
`intl-late-refresh` run since has died in `kbo_precompute.main()`:

```
ValueError: not enough values to unpack (expected 2, got 0)
  File "kbo_precompute.py", line 874, in main
    _hp, _hs = fetch_homepage_starters()
```

`fetch_homepage_starters()` returns ONE dict. The call site was
rewritten for a two-value contract the function was never given, and
`fetch_homepage_schedule()` — the other half — was never written at
all. `parse_homepage_schedule()` existed, was correct, was tested, and
had **no production caller**: rule 20 one layer deeper than last time.
Not "computed and never rendered" — written and never *called*.

The crash was the lucky outcome. Unpacking a dict yields its KEYS, so
on a slate where exactly two games had announced starters that line
would have **succeeded**, bound two game-id strings to `_hp` and `_hs`,
and every lookup after it would have found nothing while reporting
nothing wrong. The loud failure is why this was caught in one day
instead of the several weeks the last three silent scraper deaths took.

What that failure actually cost, from the run log:

- KBO step exits 1. NPB and WNBA ran fine and were published.
- The repack still ran, `data/kbo/` was "present", the archive was
  uploaded and Render was deployed — **with the nightly's stale KBO
  slate inside**. The site kept showing something, which is why this
  read as "not fixed yet" rather than "hard down".
- The failure was reported honestly at the end (`::error::KBO refresh
  failed - the archive kept the nightly's KBO slate`) and the job went
  red. That design is correct; keep it.

**Fixed in this batch** (see below). The lesson is now rule 22.

### Items the previous file listed as PENDING that are already DONE

- **0b — sweep for committed secrets. RUN, and it is clean.** Every
  match in `*.yaml`/`*.yml`/`*.toml` is a `${{ secrets.X }}` reference
  or the word "secret" in a log line. `app/auth_config.example.yaml`
  carries `key: REPLACE_ME__run_the_command_above` and a comment
  explaining why. Nothing live is committed. **Item closed.**
- **`likely_starters` double-docstring.** Already merged —
  `app/engines/wnba_props.py:603` has one docstring. **Item closed.**
- **NPB weather** is not just wired but working: run 84386218583 logged
  `weather: 5 venues, max 36°C, 1 at or above 35°C heat threshold` and
  `1 of 5 slate games at or above a 50% precipitation chance`. No
  `no coordinates for` line appeared anywhere in the run — that clears
  the watch-item under W on all three venue-lookup fixes.

### Real, and fixed in this batch

1. **The KBO crash.** `fetch_homepage_schedule()` now exists as a
   sibling of `fetch_homepage_starters()` — same cached document, so
   still one HTTP request — and `main()` calls the two separately. Kept
   separate rather than merged into a tuple return because membership
   of the starters map has to keep meaning "this game has announced
   starters"; `test_kbo_homepage_starters` depends on it. (This used to
   name `test_kbo_heat_risk`, which is DELETED — see O1-original.)
2. **`tests/test_return_arity.py` (NEW, test #67).** Static, no imports,
   no network. Parses each pipeline file, works out how many values each
   module-level function can return, and flags any call site in that file
   that unpacks a different number. It reports only definite
   contradictions and skips anything ambiguous — a test that cries wolf
   gets switched off. **Verified by re-introducing the exact broken line
   and watching it go red**, then removing it. It names no function, so a
   rename doesn't defeat it.
3. **A dead local in `main()`** — `_venues` was built from every
   upcoming game and never read, left behind by the move to Open-Meteo.
   Removed.
4. **This file.** The old item V's body survived as an unlabelled
   fragment under the pitcher-H2H section, still saying the board reads
   `TBD · TBD KST / TBD ET` on every game. Removed.
5. **A stale comment** in `tests/test_kbo_homepage_starters.py`
   describing `hp_time`/`hp_venue` keys that no longer exist anywhere in
   the codebase.

---

## OPEN — in priority order

### V2. KBO venue + time for future dates — CLOSED.
`parse_week` reads both off schedule-card text via `_card_time_venue`,
which reuses `HOME_TIME_VENUE` rather than adding a fifth regex to the
file that has lost four. `datetime=` is still alive so the markup key
wins where it exists; the text is a fallback only.

Confirmed working on 2026-08-07 by **NPB reporting 6/6 venue and 6/6
first pitch on the same run** KBO reported 0/5 — because every KBO game
that day was heat-canceled and a called card carries no `<time>`
element at all. See `tests/test_kbo_schedule_card.py`, which pins the
trap: `ds-game-card__sub is-prose` holds the VENUE on an upcoming card
and the words **"Extreme Heat"** on a canceled one, so requiring a
clock immediately before the venue is what separates them. Without
that, `venue_for_game()` would hunt for coordinates for a city called
Extreme Heat, miss, and fall back silently.

`week_of` is honoured for forward dates (asked 2026-08-20, served
2026-08-18..23). **One thing left:** watch the coverage line on a day
KBO actually plays. 5/5 there and this never needs looking at again.

### F2. KBO probables — the schedule page shows them ONLY AFTER the fact.
Round 2 counted `ds-game-team__starter` per card:

```
past/today: 10 cards, 7 carrying a starter span
upcoming:   20 cards, 0 carrying a starter span   (current week)
upcoming:   30 cards, 0 carrying a starter span   (two weeks out)
```

Fifty upcoming cards, zero starters — including games one day out, at
00:30 KST, well inside any announcement window. Combined with every
homepage measurement also reading 0, the hypothesis worth testing is no
longer "our regex broke" but **mykbostats v3 stopped publishing
probables in advance at all** and only fills the span once a lineup is
actual. `parse_homepage_starters()` is correct and costs nothing, so
leave it in; it lights up automatically if they come back.

**Do not widen either regex.** If probables matter, they need a source
that publishes them — which is item E3, and the reason to finish it.

### O1. CLOSED, and it uncovered a worse bug. See V3 below.

### V3. A CANCELLATION WAS ONLY READ FOR GAMES ALREADY PLAYED.
`parse_week`'s status block sat behind `if gdate < today_str:`, so a
game called off for TODAY or any future date still shipped as
`scheduled`. Measured on the live page 2026-08-07: mykbostats listed
**every KBO game through 08-09 as Canceled** in a heat wave, and the
board would have shown all fifteen as on. That is the void problem
itself — the board saying a game is playable when the source says it is
not — and it is the worst direction to be wrong in on a betting site.

NPB never had it: `<div class="cancel">` is checked with no date gate.
KBO was the odd one out, which is rule 21 in its quiet form.

Fixed. The cancellation check now runs on every date. `FINAL_PAT` stays
past-only on purpose (a future game has no score to parse), and a
postponed game can no longer also be graded final.

Two new fields ship on every KBO slate row, deliberately separate
because they answer different questions and a game never has both:

- **`void_reason`** — why a called game was called (`Extreme Heat`).
  Absent on a bare `Canceled`, which is a real difference in the source
  and not a gap to fill in.
- **`void_risk`** — the site's forward-looking warning on a game that
  is STILL ON. Three phrasings measured: `Chance of Heat Cancellation`,
  `Chance of Rainout`, `Forecast Uncertain`.

This is what O1 was asking for, taken off the homepage (today only) and
onto the schedule page (the whole week). Quoted verbatim, never mapped
onto our own scale — Open-Meteo gives a temperature against
`HEAT_CANCEL_C`, which is still unverified; this is the site DECIDING.
Both render on the KBO board ahead of the measured badge.

`tests/test_kbo_void_signals.py` pins the separation both ways: the
warning must never be read as a cancellation, and a decision must never
be read as a warning. Negative controls run — the test throws on the
pre-fix tree, and fails if the risk pattern is widened to overlap
`Cancel`.

**NPB parity is OWED here and is not done.** npb.jp has not been
checked for a forward-looking warning of its own. Until someone looks,
KBO shows a signal NPB does not, and a missing badge is unreadable —
it means "no risk" on one board and "not measured" on the other. Check
npb.jp's schedule markup before building anything else on this.

**`fetch_homepage_conditions()` — RESOLVED 2026-08-10, deleted.** See
O1-original below for the reasoning and for where its test's properties
went.

### O1-original — CLOSED 2026-08-10. Deleted, and here is the why.
Open across four sessions as "delete it and say why, or keep it as a
cross-check and wire it — do not leave it neither." Deleted.

The argument FOR wiring it was real and is worth recording, because it
is why this sat open so long: Open-Meteo only gives a temperature
against `HEAT_CANCEL_C`, and that threshold is still UNVERIFIED, whereas
the site's own warning is the *league's actual judgement*, published in
advance. That is a thing our forecast genuinely cannot reproduce.

It was answered by V3. `parse_week()` now reads `VOID_RISK_PAT` off the
SCHEDULE page — the same league judgement, quoted verbatim, for THE
WHOLE WEEK instead of today only. So the signal was never lost; it was
already being read better, from a page already fetched. Wiring the
orphan would have meant two answers to one question from two requests,
with no rule for which wins.

Deleted with it: `parse_homepage_conditions()`, `HEAT_RISK_PAT`,
`TEMP_PAT`, and `tests/test_kbo_heat_risk.py` (**76 -> 75 test files**;
it tested only those two functions, so keeping it meant keeping dead
code to keep a test green).

**Every property that test held was checked for a home before deleting,
not assumed.** All but one were already covered — warning-vs-decision by
`test_kbo_void_signals` (and against the LIVE reader, which is strictly
better), and the leak/absent/independence checks by
`test_kbo_homepage_starters`. The one exception, "the two readers are
separate functions", was MOVED into `test_kbo_homepage_starters` along
with a new check that the deleted readers stay deleted. Deleting a test
that guards a real property, because the code it happened to name went
away, is how a guarantee evaporates without anyone deciding to drop it.

### W2. Open-Meteo now retries once. Watch that it is enough.
Run 84398190888 fetched ten dates; nine succeeded and the ONE that
timed out was the first, which is today's — the slate actually on
screen. So a single 25-second blip cost the displayed board every
badge while nine days nobody looks at were forecast fine. The cost is
not spread evenly across dates, so "it usually works" was not good
enough for the first one.

`intl_weather.forecast()` now retries once after 2 seconds, then gives
up and prints `fetch failed twice`. **If that line ever appears, it is
a real outage, not a blip.** Not yet observed in production.

### C. Best-games hero card — BUILT 2026-08-09, NOT YET EXECUTED.
Everything this item asked for is on disk: `slate_guard` knows `mlb`,
`calibration_picks._write_mlb_slate()` writes the slate at 1/5/7 PM ET,
`engines/best_games.py` ranks it, Home leads with it and degrades three
ways. Details, the near-miss on WHERE the file goes, and the two tests
that passed without proving anything are all in the 08-09 block at the
top of this file.

**What is left is verification, not building.** The CI half has never
run. Read the `mlb slate: wrote N game(s)` line in the next slate-picks
log, then confirm `data/mlb/games.json` actually appears in the repo —
those are two separate failures and step 2 and step 3 of the top block
keep them apart on purpose.

**The one piece genuinely still missing is TIER 2.** `proj_total` is
never written because `engines/run_total` needs per-team runs scored and
allowed and nothing on disk carries them for MLB. The tier is wired and
tested and fires the day the field exists. Building it means a new MLB
team RS/RA source — a new scraper with a new failure mode, so probe it
before writing a parser. **Do not** substitute the O/U signal count:
that counts signals toward Over and is not a number of runs.

### PITCHER H2H — BUILDABLE FOR KBO. Blocked on knowing who starts.
Probe round 4 parsed
`eng.koreabaseball.com/Teams/PlayerInfoPitcher/GameLogs.aspx?pcode=55268`
with `pd.read_html`: **four tables, one per month, 19 starts.**

```
columns: ['APR','OPP','ERA','RES','PA','IP','H','HR','BB','HBP','K','R','ER','OAVG']
first row: [4.02, 'SAMSUNG', 0.0, nan, 25, '6', 2, 0, 5, 0, 4, 1, 0, 0.1]
```

Per-start, per-opponent, server-rendered, no JSON blobs, reachable from
the 20 player links on `PitchingLeaders.aspx` — a page the pipeline
already fetches. Read with the same `pd.read_html` the leaderboards use,
so this is an extension of existing code, not a new parser.

**TWO LANDMINES. Read before writing anything.**

1. **The date column is a FLOAT and it collides.** The header is the
   month (`APR`), the value is `4.02` = April 2. But `6.3` appears in
   the June table, and as a float that is indistinguishable from June 3
   (`6.03` → `6.03`) versus June 30 (`6.30` → `6.3`). **Pandas has
   already destroyed the distinction by the time you see it.** Take the
   month from the column header and the day from the RAW STRING, not
   the parsed float. A wrong date silently mis-orders a pitcher's
   season and mis-attributes starts.
2. **`IP` mixes types** — `'6'`, `4`, `'4 1/3'` in the same column.
   `_parse_ip()` already exists in `kbo_precompute`; use it rather than
   float().

Also: `RES` is `nan` for a no-decision, which is a real outcome and not
missing data.

**WHY IT IS STILL BLOCKED.** Pitcher-vs-team H2H answers "how has
tonight's starter done against tonight's opponent" — and **we do not
know who is starting.** F2 established that mykbostats no longer
publishes probables in advance, and 50 upcoming schedule cards carried
zero starter spans. Building this now yields a lookup with nothing to
key on. **Finish E3 first**, or accept that the feature only lights up
retroactively.

**NPB remains a dead end.** `/bis/eng/players/` is a 218-char stub with
no links; the Japanese leaderboard links only `/bis/players/`, which has
**0 tables**. Nothing we fetch reaches a per-start log. If this ships
for KBO only the boards will disagree — rule 21 — so say so on the page
rather than letting one board look richer for no stated reason.

Separately, both leagues' season lines come from leaderboards listing
QUALIFIED pitchers only — 20 for a 10-team league — so most starters
have no season line at all. Coverage gap in the source, not a parse
failure.

### E3. KBO source migration — probe DELIVERED, not yet run.
**Decided 08-10: mykbostats is going.** `kbo_probables_probe.py` is the
probe this section asked for. Run it from Actions and read the verdict
line; if no endpoint exists, ship KBO without probables and label the
board. See the top block.

### E3 (original note).
mykbostats clause 6 forbids betting use, so the rest should move to
`eng.koreabaseball.com`. `DailySchedule.aspx` returns a whole month
(98KB, ~130 games, a POSTPONED column) in one GET. **Probables are the
blocker** — the Korean schedule serves 0 occurrences of 선발/투수/예고,
drawn client-side. One probe to find the XHR endpoint settles it. Until
then: keep mykbostats for probables only, or drop them.

### D. Daily cold start — CLOSED 08-10, decided against.
Dome flags STAY in `intl_venues.py`. Reasoning in the top block: it
would break the "unknown is not open" guarantee, make a fallback depend
on the network its caller fell back from, and buy nothing on a table
that changes about once a decade. **Do not re-propose.** The cold-start
problem itself, if it still bites, needs a different fix.

### HEAT_CANCEL_C = 35.0 is still UNVERIFIED.
Matches the commonly cited figure and 폭염경보 criteria but was never
confirmed against a published KBO rule, which may key on apparent
temperature or a KMA warning. Every run logs max temps whether or not
the flag fires — a week of logs beside real cancellations calibrates
it. **Do not quietly tune the number without recording why.** See O1:
the site's own advance warning is a free check on this number.

### Smaller
- **`wnba-lineup-probe.yml` sits in the repo ROOT** as a byte-identical
  duplicate of `.github/workflows/wnba-lineup-probe.yml`. Inert —
  GitHub only reads the workflows directory — but it is exactly the
  artefact "Upload files flattens folders" leaves behind. One-line
  delete: `git rm wnba-lineup-probe.yml`.
- Unread terms for Baseball Savant and npb.jp (see SOURCES section in
  git history of this file).
- KBO probables cover **TODAY only** — the homepage has no future
  slate. Not a bug; V2 is the fix for the venue/time half.
- News section: pushed back on twice (rule 5 — Home can't fetch).
- Five tests import `streamlit` and so only pass where it is installed
  (`test_data_paths`, `test_home`, `test_pen_roster_drift`,
  `test_wnba_grading_honesty`, `test_wnba_injury_gate`). Green in the
  Codespace, red in a bare container. Not a defect — know it before
  reporting "5 failing".

### CLOSED — do not reopen
- **WNBA starters.** ESPN publishes no `today_starter`;
  `stats.wnba.com` hangs on datacenter ranges and Render is one. The
  inference says LIKELY. `announced_starters()` exists, so a real
  source would light it up automatically. Run 84386218583:
  `0 announced starters` on all three games, as expected. **Needs a new
  source, not another attempt.**
- **0b, committed secrets.** Swept 2026-08-06. Clean.
- **`likely_starters` double-docstring.** Already merged.

---

## RULES — how not to break things

1. **Verify what is ON DISK, never a script's own report.**
2. **Commit before running anything that reverts.**
3. **f-strings in the CSS blocks need `}}`.**
4. **Home cannot write `lc_sport_seg`** — use `_goto_sport()`.
5. **Home makes zero network calls, on purpose.**
6. **Never hand-write a dependency list in a workflow.**
7. **Home looks empty outside board hours (1, 5, 7 PM ET) — correct.**
8. **ESPN blocks by IP range, not User-Agent.**
9. **Don't fix layout by guessing at Streamlit's internal classes.**
10. **Above the "Today" tag, everything must be about today.**
11. **A test that greps source must assert the PROPERTY, not the
    spelling.**
12. **NEVER `git clean -xfd`.** `.gitignore` hides
    `app/auth_config.yaml` and `app/data/`, both unrecoverable.
13. **`|| echo "... continuing"` hides real defects** — something must
    run the code. Run `python -m pyflakes` on the pipeline files.
14. **A green repo is not a green pipeline.** Check Actions after any
    push touching a `*_precompute.py` or `tests/`.
15. **Long content is delivered as an uploaded FILE, never retyped
    into chat.** Retyping a base64 script caused the WNBA outage and
    destroyed 203 comment lines.
16. **Verify a replacement against the ORIGINAL, not a syntax
    checker.** Compare parsed ASTs with docstrings stripped.
17. **A substring is not an element.** `.count("player-link")` matched
    `data-ds-setting="player-links"` and inflated a whole table.
18. **Scrape the PRODUCT, not the STYLING.** Class names change on a
    rewrite; visible text and URLs do not. Three separate regexes in
    `kbo_precompute` died to one mykbostats rebuild.
19. **Never align ids on a partial list.** If the compare link's pid
    count is not exactly 2×games, drop them all.
20. **A computed field nobody renders is not a feature.** The weather
    pipeline was complete and correct for days while every board showed
    nothing, and the licence credit was printed for data that never
    appeared. When wiring a signal, follow it to the pixel.
21. **Parity between KBO and NPB is structural, not remembered.**
    Shared logic goes in an engine both views import; a test asserts
    neither hardcodes its own copy. A signal on one board and not the
    other is unreadable.
22. **NEW — unit tests on a parser cannot see a wiring error one frame
    up.** `parse_homepage_schedule()` was correct and tested and had no
    caller; `main()` unpacked two values from a one-value function and
    KBO failed every run while 66 tests stayed green. **When you add a
    function, the same change must add its caller and something that
    executes the caller.** `tests/test_return_arity.py` catches the
    specific shape; the habit it stands for is: after any change to a
    `*_precompute.py`, run the file or read the Actions log. Do not
    ship a function whose first real execution is in production.

23. **NEW — a probe that samples the wrong rows answers the wrong
    question.** Round 1 of `intl_v2_probe` fetched the CURRENT week,
    where every KBO game was already played or heat-canceled, and
    reported `'pm': 0`, `'°': 0`, `datetime=: 0`. That read as "the
    schedule page has no time or venue" and nearly closed item V2 as
    impossible. A finished card shows a score where an upcoming one
    shows a clock. Round 2 asked for a week two weeks out and got the
    opposite answer. **Before believing a zero, check that the sample
    could have produced a non-zero.**
24. **NEW — a red workflow is not always a repo defect.** `The job was
    not acquired by Runner of type hosted` and an internal-server-error
    correlation id are GitHub's, not yours. Check
    githubstatus.com before debugging, and do NOT re-run into an
    outage — queued runs all fire at once when capacity returns, which
    is exactly how two concurrent publishes happen.

---
25. **NEW — a ranking test can pass on its tiebreak.** `rank_games`
    ends with an alphabetical tiebreak so the card does not reshuffle
    between refreshes. Break a tier and the sort falls through to it —
    and three of six fixtures were named so that alphabetical produced
    the RIGHT answer anyway. Re-introducing the exact bug the module
    exists to prevent left every assertion green. **Name the expected
    winner so it loses the tiebreak**, then break the tier on purpose
    and watch the case go red. This generalises: whenever a sort has a
    fallback, a test of the primary key must be constructed so the
    fallback cannot supply the same answer.
27. **NEW — a test must stub every path the code under test reads.**
    `slate_guard._read()` deliberately reads TWO locations and keeps the
    later-dated one. `test_slate_guard` stubbed only `app/data/`, which
    was invisible for months because the repo-root path was empty. The
    day `calibration_picks` wrote a real dated slate there, that file
    out-dated every fixture, every MLB case returned ok, and five
    load-bearing assertions passed without ever being reached. **The
    test was defeated by the feature it was written to protect.** A
    fixture covering one of two read paths covers neither. Sibling of
    rule 25: both are a test going green for a reason that has nothing
    to do with the thing it asserts.

---
26. **NEW — an assertion about a workflow must read what it RUNS.**
    A test asserting slate-picks commits `data/mlb/games.json` stayed
    green after the path was deleted from the git-add, because the
    explanatory comment above the step still named the file. This repo
    puts a paragraph above every tricky step, so a substring search over
    a workflow matches prose far more often than code. Strip comment
    lines first. Sibling of rule 17: a substring is not an element, and
    a comment is not a command.

---

## The repo

`iamjpescobar/honestygfymodel` — Streamlit sports betting analytics app,
**Los Cappers**. Renders on Render. MLB, WNBA, KBO, NPB.

- Entrypoint is **`app/app.py`**, not `app.py`.
- Pages in **`app/views/`**, deliberately NOT `pages/` — Streamlit
  auto-registers `pages/` and would expose every page pre-auth.
- Engines in `app/engines/`. Theme in `app/styles/kc_theme.py`.
- Tests in `tests/` — **83 files, plain scripts, not pytest.**
- Data comes off disk; the nightly publishes a release asset.
- `requirements.txt` fully pinned, including transitives.

---

## How he works

- **iPad, GitHub Codespaces in Safari.** No local machine. Screenshots
  only — every command must print ONE short line. Never ask him to
  paste terminal output.
- Long heredocs have scrambled when pasted. **Keep pasted commands to
  one line.**
- **Uploading a file is the most reliable delivery** (rule 15).
- He can hand a new session the **repo zip plus this handoff** and have
  it audited from scratch — and, as of this audit, **the failed run's
  log zip too**. The log is what turned "the fix isn't showing up yet"
  into an exact line number. Keep doing both.
- GitHub web **"Upload files" flattens folders** — never use it here.
  The web **file editor** keeps the path and auto-generates the commit
  message. Editor yes, Upload files no.
- **Always say whether a file is a repo file or a script to run.**
- **Workflows run from the branch.** Commit and push BEFORE Run
  workflow.

---

## DESIGN RULE — do not violate

**Past results must never sit where they could read as a suggestion for
today's slate.** A large headline naming a player and an outcome reads
as a recommendation no matter what label sits above it, and on a
betting site that ambiguity costs someone money. Every graded figure
keeps its tense visible. This is why the top-of-page hero must be item
C, which is forward-looking, and not a recycled result.

---

## Working agreements

- He asked for the whole app reviewed, not just reported bugs.
- Comments explain **why**, including what broke before. It is the
  codebase's best feature; it has been destroyed once and rebuilt.
- Be explicit about verified vs assumed. Confident hypotheses that
  turned out wrong: the KBO failure was a missing dependency, not a
  source outage; the WNBA backfill's empty days were a payload-shape
  mismatch behind three 200s; a red test had no bug behind it; the WNBA
  outage was a transcription error; "2 real anchors per game" was an
  undercount of site chrome and the true figure was zero; and — this
  audit — "the venue fix is shipped, just waiting on a refresh" when it
  had never run.
- When you get something wrong, say so plainly and move on.
- Don't build something you can't verify.
