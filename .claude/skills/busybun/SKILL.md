---
name: busybun
description: Context, workflow and recipes for Busy Bun (folder BusyBun-forms), the user's Anvil top-down canvas game (a bao bun on a culinary journey) built as native Anvil Forms, with guest play, accounts and an #admin level builder. Load this before any feature request, bug fix, new level/territory/collectable, art change or deploy for this project.
---

# Busy Bun: working on the game

**What it is:** a 2D top-down canvas game on anvil.works (busybun.com). A bao bun collects meat and ingredients, does
neighbours' errands, smashes pest nests, and enters a steamer to finish a level. 16 worlds / 118 built-in levels
(6 territories × 3 hand-drawn + worlds 7-16 × 10 generated), bonuses, oven knobs, 13 pests incl. 2 bosses, collectables
(37 ingredients, 13 recipes with perks, 9 hats, chopsticks, postcards, 25 badges, coins, stars), guest play + accounts,
leaderboards, and a level builder at `#admin`.

**Where it lives:**
- Folder `C:\Users\arkvi\Documents\CLAUDE\BusyBun-forms\` = the git clone of **github.com/arkulinskis/BusyBun**.
  "git" layout: the folder *is* the Anvil app; pushing is the deploy. Native Forms on master since
  2026-11-08 (forms branch merged). The old source folder `C:\Users\arkvi\Documents\CLAUDE\BusyBun` is retired
  (RETIRED.md; its deploy.py refuses to run): never deploy from it.
- Made in the shape of `APP_MAKER\template-forms` (read its guide for the general patterns: pages, layout, items,
  dialogs, accessibility, design kit). `APP_MAP.md` is the code map: read it first.

**What the user wants:** "see the extent you can take it to make it fun": a culinary journey that taps into collecting.
Claude assumes and builds; Claude deploys. The look is the cartoon kitchen: dough/cream surfaces, soy-sauce red, gold,
chunky ink outlines with hard `0 4px 0` shadows, Fredoka + Nunito, emoji items. Light only. Every page fits 390 px.

## Workflow

1. `git pull --ff-only` (read any "Edited ..." commits from the Anvil IDE).
2. Edit: a page's template and Python side by side (`client_code/Pages/X/form_template.html` + `__init__.py`), engines
   in `theme/assets/bb-*.js`, styles in `theme/assets/app.css`.
3. `python tools/check.py` (no -I) → **ALL CHECKS PASSED**: Anvil's validator, JS syntax, asset hashes, the server
   tests (`tools/testing/test_server.py`, strict mock reading anvil.yaml's db_schema; includes the LevelPack check).
4. `python -I tools/ui_test.py` (Docker running) → smoke test `tools/ui/smoke.js` at 1280 and 390 px in the local App
   Server (container `busybun-dev`): every address as a guest, a new player and the admin, a level starts and pauses.
   `--shots DIR` = screenshots. `--stop` stops the container. Server edits need `--restart`.
5. Commit as arkulinskis with the Co-Authored-By line; push. New tables/columns: the user accepts Anvil's Schema
   Mismatch alert ("The schema of the source code is correct").

## Architecture (Forms)

```
client_code/
  startup.py        admin_whoami -> state.me, Privacy & Terms kit, router.start()
  router.py         "" title (Landing), #journey #pantry #kitchen #shop #badges (hub, Layouts/Shell), #play/<level>, #admin
  rules.py          the game rules + diff/merge for sync (shared with the server); Catalog.py (shared too)
  bun.py            the game state in the browser (st: me, progress, status, journey, catalog, market...), ensure()/act()
                    (guests call the guest_ twins with the progress kept in localStorage "bb.guest.v1"), lookups
                    (level_info, goals, where_found...), sound/music/toast/portrait bridges to window.BB
  flows.py          dialogs several pages open: how to play, sign in (+ adopt guest progress), settings, daily box,
                    level intro, postcard, item info
  auth.py, state.py, legal.py (legal kit: don't edit here)
  Layouts/Shell     player bar (avatar = settings, coins/stars/chopsticks, daily box, settings), the 5 tabs, footer
  Pages/            Landing (title + Watch + footer), Journey, Pantry, Kitchen, Shop, Badges, Play, Admin
  Components/       Portrait (the bun on a canvas), LevelThumb, TitleBg (falling food), Stage (the play screen engine),
                    LevelBuilder (the admin editor engine)
  Items/            WorldCard, RoadNode, PantrySection, PantryItem, PostcardTile, RecipeCard, OfferCard, HatCard,
                    BadgeCard, Chip, Goal, BoardRow, Banner, TerritoryEditor, PlayerRow, FeedbackRow
  Dialogs/          HowTo, SignIn, LevelIntro, Start, Pause, Lose, Results, ItemInfo, Postcard, Cook, Daily, Settings, NewLevel
server_code/        Game.py (journey, get_world, sync, leaderboards; rules come from client_code/rules.py), Levels.py,
                    LevelPack.py (generated), Admin.py, legal_server.py, seo_routes.py, SchemaCheck.py
theme/assets/       app.css, app-kit.js, ark-music.js, bb-kit.js (window.BB helpers + Sound), bb-art.js (drawing),
                    bb-engine.js (BB.Game), bb-stage.js (play HUD/touch, title bg, road layout, click sound),
                    bb-builder.js (level editor), legal-kit.js
tools/              check.py, assets.py, ui_test.py + ui/smoke.js, gen_levels.py, testing/, live/drive.mjs
```

- **Pages/menus/dialogs/lists are Forms; the engines stay JavaScript.** Text in items is set once with
  `dom_nodes[...].textContent` (no innerHTML lists); changing header text uses Labels.
- **Buttons**: Anvil Buttons with roles `["bb-btn", "red"|"green"|"cream"|"jade", "small"|"big", "block"]`; app.css
  aliases every `.bb-btn` rule to `.anvil-role-bb-btn > button`. Plain `<button class="bb-btn">` also works.
- **Dialogs**: `flows.dialog(Form(...), closable=False)` for the old "noClose" cards (Start, Lose, Results, Cook).
  Each closes with `raise_event("x-close-alert", value=...)`; the page acts on the value.
- **After an action** (buy, cook, wear, daily): `router.show()` redraws the page from `bun.st` (like the old renderHub).
- **Play**: `Pages/Play` mounts `Components/Stage` (BB.mountStage) and opens `Dialogs/Start`; the stage sends
  "pause"/"win"/"lose" (JSON) back; a win goes to `bun.act("finish_level", key, result)` and `Dialogs/Results`.
  "Next level" sets `bun.st["open"]` so the Journey opens that level's intro card. Leaving the page destroys the engine.
- **Admin**: `Pages/Admin` shows a sign-in card to non-admins; admins get Levels (Components/LevelBuilder: the
  engine's server calls go through its `_emit` with the ADMIN_CALLS whitelist; "+ New level" opens Dialogs/NewLevel),
  Territories, Players and Feedback (Forms + items).

## App mode (installed-app feel, 2026-11-10; pilot for every app)

- **head_html `app-mode` block** (between `<!-- app-mode:start -->` and `<!-- app-mode:end -->`): Anvil's own head tags
  come first and win, so it points them at ours: `<link rel=manifest>` -> `/_/api/manifest.json`
  (`server_code/app_mode.py`: dough colours, name "Busy Bun", shortcuts Journey/Kitchen/Shop, `id: "/"` kept so old
  installs stay), every `theme-color` -> ours, the iPhone icon (`apple-touch-icon.png`) and title. Adds
  `html.bb-app` when running from the home screen; **`?app=1` forces it** for testing in a normal browser.
  `window.bbThemeColor(c)` sets the status bar; `router._chrome` calls it per page (BAR / HUB_BAR).
- **Icons**: `python -I tools/app_icons.py` renders icon-192/512, icon-maskable-512 and apple-touch-icon (opaque:
  iPhones turn transparency black) from `Art.drawBun` with headless Chrome. Then `python tools/assets.py`.
- **app.css "app mode" block** (end of file): launch splash (logo + line around the boot spinner, pinned to the centre
  until `startup.py` adds `html.bb-ready`; fails safe after 25 s), dvh heights, safe-area padding (top bar, main, HUD,
  title), `touch-action: manipulation`, no selection/callout on controls and canvases, tab press, page slides
  (`html[data-nav=fwd|back] .g-panel .g-page`; Anvil reuses the slot's `anvil-dropzone`, so animate the page's own
  `.g-page` root), and installed-only rules (`html.bb-app`: no trailer section or landing footer, title fills `100dvh`).
- **Haptics**: `HAPTIC` map in bb-kit.js inside `Sound.play` (bonk, crate, hurt, nest, boss, errand, unlock, clear,
  star, cook, win, fail; never coins/pickups). Switch `bb.haptics` (Settings "Vibration", shown only where
  `navigator.vibrate` exists: Android; iPhones have no web vibration).
- **Install button** in Settings: Chrome/Edge's kept `beforeinstallprompt` (`window.bbInstall`, `bun.install()`), or
  the Share > Add to Home Screen tip on iPhone/iPad; hidden when already installed.
- **Service worker**: none of ours. Anvil already registers `/_/service-worker` for the whole site (cache "v0",
  refreshes in the background); a second one at scope "/" would replace it. Theme files are served `no-cache`.

## Offline play and sync (2026-11-10)

- **Anvil boots the app offline**: its service worker (`/_/service-worker`, cache "v0") keeps the page (with the app's
  Python), the runtime and every `/_/theme/` file once the game has been opened online. Fonts live in theme/assets
  (fredoka/nunito/caveat.woff2, no Google Fonts) so they're cached too. `startup.py`: if `admin_whoami` raises
  AppOfflineError, the game opens as `bun.cached_me()` (who played last on this device) with `bun.set_online(False)`.
- **The rules run in the browser**: `client_code/rules.py` (shared; the server imports it, as it does
  `client_code/Catalog.py`). `bun.act(name, ...)` scores every action on the device, saves it, and (signed in,
  online) syncs. Game.py keeps thin wrappers + the old per-action callables/guest_* twins for pages open from before.
  The market and the daily box use a seeded generator (`rules._rng`), so browser and server get the same items.
- **Saves on the device** (`theme/assets/bb-store.js`, IndexedDB "busybun"/"kv", localStorage fallback): `world`
  (journey + catalog from `get_world`), `current` (last player), `acct:guest`, `acct:u:<email>` = {progress, base (what
  the server last confirmed), finishes (wins not on the leaderboards yet), sync_id + sent + sent_fin (a sync in
  flight)}. The old `bb.guest.v1` moves into `acct:guest` on first load.
- **Sync = additive**: `rules.diff(base, progress)` -> server `sync(delta, sync_id, finishes, today)` ->
  `rules.merge` adds it to the account (plays/clears, coins, items, stats add up; stars/hats/badges/postcards combine;
  best time wins; daily box and market keep the later day; coins never below 0). `progress["sync"]` remembers the last
  40 sync ids, so a retry is never added twice. Play during a sync is kept (`bun._adopt`: diff from `sent`).
  When: on ensure(), after every action (background, except a win: Results syncs then loads the leaderboard), when the
  phone says it's online again (`BBStore.onNet`), and every 20 s while offline (`bun._retry`).
- **Accounts on one device**: each keeps its own save; signing out syncs first (`bun.before_sign_out`); offline,
  sign-in and sign-out are blocked with a message. On sign-in, guest progress on the device -> "Keep your guest
  progress?" (`bun.after_sign_in`): yes = `rules.add_progress` into the account + sync; no = asked again only after
  more guest play.
- **Top bar pill** (`Layouts/Shell.refresh_net`): 📴 Offline / ☁️ Syncing / hidden. Leaderboards offline show a note.
- **Tests**: server tests cover the user's example (phone 10 online, 10 offline, computer 15, phone syncs -> 25 levels,
  11-20 played twice, 35 runs) and retries. Browser: `?test=1` exposes `window.bbTest` (state/win/sync/ensure);
  `tools/live/drive.mjs` takes `KEEP_SW=1` and `CHROME_ARGS="--proxy-server=127.0.0.1:9 --proxy-bypass-list=<-loopback>"`
  (true offline, same profile). Local http: "remember me" doesn't survive a browser restart (sign in again in tests).

## Daily Dish, Grandma's help, first play (2026-11-20)

- **Daily Dish** (`#daily` = `Pages/Daily`, in the Shell layout but not a tab; `#play/dish`): `rules.dish_of(day, jr)` picks
  one level a day for everyone with seeded generators (`dish-twist:`, `dish-level:`, `dish-secret:` + the date), from
  the part of the journey `Catalog.DISH_DAYS` gives the weekday (easy Monday ... spicy Sunday; no bonus rounds, no
  bosses Mon-Thu). `Catalog.DISH_TWISTS` (6) = the perks/hearts every bun gets (Glass Dumpling only Mon-Thu).
  `DISH_EPOCH` 2026-11-20 = Dish #1. `rules.apply_dish`: first win of the day = 20 coins + the secret ingredient, a stamp
  in `progress.dish.days` (last 31), the day's best in `progress.dish.best`, stat `dishes` (badge Daily Regular at 7);
  it never unlocks levels. `dish` is in normalize/diff/clean_delta/merge (days union, best = later day or faster).
- **Board**: `server_code/Dish.py` + table `dish_runs` (day, user, name, time, hearts, at). `dish_submit(day, level,
  result)`: signed in, today (+-1 day), today's level, `rules.check_goals`, time >= `Levels.min_time(data, twist perks)`,
  best per player per day kept. `dish_board(day, time)`: anyone, top 10 + total + you + `rank_if`. The device keeps
  the day's best run under `dish_pending` (bb-store) until it's on the board: guests after sign-in
  (`bun.dish_flush(adopt_guest=True)` in after_sign_in), offline players when back online. `Dialogs/DishResults` has the
  Share card (`bun.share`: navigator.share, else clipboard + toast).
- **Plausible times** (`Levels.min_time(data, perks=None)`): the shortest route through what the goals force (errand
  neighbours, their ingredients when there are no spares, nests, all meats when the goal needs every one) as a minimum
  spanning tree over 8-way grid distances, at the best sustained speed for those perks (`bun_speed`), plus nest/boss
  bonk gaps; a Sand Timer level is only held to the way to the timer. Generous by design (floors are 3-12 s; real runs
  are far slower). `Game.sync` puts a finish on a leaderboard only for a cleared level and a time >= the floor, and
  drops delta best times below it; `finish_level` checks it too.
- **Grandma's help**: the engine's `lose` event has `{by, goals, time, found, totalItems}` (`hurtPlayer(.., p.k)`
  remembers the last hit). `bun.loss_info` + `TIPS` make the lose card's line and tip; `bb.fails` (localStorage) counts
  losses in a row per level (a win clears it); after 2, `Dialogs/Lose` offers "Try with Grandma's help" ->
  `bun.st["assist_for"]` -> `Pages/Play` mounts the stage with `{"assist": True}` (+1 heart, shield; `opts.hearts` /
  `opts.assist` in bb-engine.js). An assisted win scores normally (stars count) but `bun.act(..., assisted=True)` keeps
  it off `st["finishes"]`. Settings: "Offer Grandma's help" (`bb.assist`). The Daily Dish never offers help.
- **Straight into the kitchen**: Landing's Play goes to `#play/<next level>` while the player has no wins (else the
  Journey); `#play/first` resolves the same way. Journey shows a one-time "Your journey" toast after the first wins
  (`bb.journeyTip`). Landing reads the guest save from the device store (`acct:guest`), not the old `bb.guest.v1`.
- `router._on_click`: with a query in the address (`?fbclid=` on shared links, `?test=1`) `<a href="#x">` sets the hash
  instead of reloading (Anvil's `<base href>`). `?test=1` also has `bbTest.event(name, json)`: send the play page an
  engine event (win/lose).


- Every progress-changing rule is an `apply_*(progress, ...)` in `client_code/rules.py` (shared). New action = the
  rule there + a branch in `bun.act` (it then syncs through the additive merge; add new fields to diff/merge/clean_delta).
- Progress is one Simple Object in `users.progress`; `normalize()` cleans anything from a browser.
- `apply_finish` caps everything by `Levels.totals(level data)` and requires the goals; NPC order = order of `t:"npc"`.
- Collectables live only in `client_code/Catalog.py` (shared with the server) (sent to the client). Art: emoji for items; the rest is drawn in
  `bb-art.js`.
- Engine: `bb-engine.js` (`BB.Game`). World units are tiles. Static tiles are cached offscreen; water/stoves/conveyors/
  crates are drawn per frame.
- Levels: built-ins are ASCII in `Levels.py` (`from_ascii`, `SYMBOLS`, digits via `legend`, `n` = next npc, `O` = next
  nest). Seeded only when missing (`seed_defaults`): editing a built-in doesn't change a live game unless the admin
  uses "↺ Original". `Levels.check` (server) and `check()` in bb-builder.js are the same rules: keep them in step.
- Combat: `attacking()` in bb-engine.js (dashing or 0.15 s after) bonks instead of hurting; `player.safe` blocks damage
  briefly after a dash or a bounce.
- Built-in level versions: `Game.upgrade_builtins()` replaces live built-in data only if it still equals the old
  shipped version, so admin edits survive. To ship a level change, add a new layer the same way.
- **Worlds 7-16** live in `LevelPack.py`, written by `tools/gen_levels.py`. Never edit LevelPack by hand: change `WORLDS`
  or the generator and rerun `python -I tools/gen_levels.py` (a server test fails if they disagree).
- Live installs get new territories through `Game.seed_new_territories()` (never re-adds levels to existing ones).
- Bosses: `Catalog.BOSSES` (`king`, `queen`); `Catalog.FLYERS` may sit over walls (keep `FLYERS` in bb-builder.js in step).
- Feedback: Prepsto is the only channel ("Submit feedback", code xww6ue9). The old `feedback` table stays readable in
  Admin → Feedback.

## New Dawn: races, remix, maker, costumes, portals (2026-12-26)

- **Opening fast**: `theme/assets/bb-store.js` asks `GET /_/api/world` (Game.world_http) while Anvil is still loading;
  `bun._load_world` uses that text and falls back to the `get_world` call. The server keeps the finished journey as one
  text in `app_settings` ("world"); `Admin.admin_state()` drops it (every admin change ends there) and it is rebuilt at
  least daily. Editing the tables by hand in Anvil: open #admin once afterwards.
- **First screen**: `BB.launch()` (head_html) puts the 3D counter (`bb-counter.js`) up before Anvil has loaded; Landing
  takes the same stage over (`BB.adoptLaunch`). Through the door or Play while loading = `#play/first` (startup.py).
  `BB.launched` must always exist, startup reads it on every address. nd-stage.js must not be `defer`.
- **Journey table**: `bb-world3d.js` (`BB.world3d`), 16 plates, a click picks the world.
- **Races**: `Runs.py`, table friend_runs, `#race/<token>`; the engine option `record` writes positions as text, `ghost`
  plays them. `Runs.check_run` + `Levels.min_time` check it. 30 days, key in the browser (`extras.keys`) or the account.
- **Weekly remix**: `rules.remix_of(day, journey)`, `Catalog.REMIX_RULES`; a new rule or level must pass
  `python tools/live/remix_proof.py` (autopilot in the real engine).
- **Level maker**: `#maker` (`bb-maker.js`), `Maker.py`, table made_levels, `#made/<token>`. Limits in `Catalog.MAKER`. The
  maker's own recording is the proof. Two reports hide a level. No coins, stars, badges or boards.
- **Costumes / Play Pass**: `bb-costumes.js`, `Catalog.COSTUMES`, `lifetime_config.py` ($5 once). Looks only. No secret
  `stripe_secret_key` = all free. The server checks the pass again (Game._check_costume).
- **Help**: after 3 losses "Calmer pests" (engine option `slow`) and "Skip this level" (`rules` skips). Off the boards.
- **Controls**: `BB.controls/setControls` (two / thumb, left / right); one thumb: drag to roll, tap or flick to dash.
- **Marks without colour**: `Art.dangerRing` (toothed ring = hurts), `Art.mapMark` (minimap shapes). Always on.
- **Save code**: `Runs.save_code_*`, table save_codes, 180 days, guests only (Settings).
- **Stickers**: `python tools/stickers.py` draws theme/assets/sticker-*.png and sticker-pack.zip from the game's art.
- **Portals**: `portal/` + `python tools/portal.py <local|crazygames|crazygames-full|poki>` packs `portal/build/` (no Anvil,
  no sign-in, no outside links). One adapter: `portal/adapter.js`. Test: `python tools/live/portal_test.py`. Pack again
  after changing the engine, art or levels. Ad code lives only there, never on busybun.com.

## Recipes

- **New ingredient/recipe/hat/badge:** Catalog.py (badge logic in `Game.check_badges`, progress bars for count badges in
  `Items/BadgeCard` COUNTS; hat drawing in `Art.drawHat`).
- **New tile:** Catalog.TILES + `Art.drawTile` (+ `Art.SOLID` if solid) + engine behaviour.
- **New pest:** Catalog.PESTS (+ `boss`/FLYERS) + `PEST` table and AI in bb-engine.js + `Art.drawPest` + `bun.PEST_EMOJI`
  + the nest map in bb-builder.js + a `PEST_TIP` in gen_levels.py.
- **New world:** `WORLDS` in tools/gen_levels.py, a theme in `Art.THEMES` + Catalog.THEMES + `.th-<key>` in app.css (+
  `bun.DARK_THEMES` if dark), a music mood in bb-kit.js, then regenerate.
- **New page:** `Pages/X` + router PAGES/_form (+ a tab in Layouts/Shell if it belongs in the hub) + smoke.js.

## Gotchas

- **Continue with Google** (auth.py `google`): `login_with_google()` returns None for someone without an account, so it
  then calls `signup_with_google()`; on the sign-up view the Privacy & Terms tick comes first.
- Guest progress lives in the device store (`acct:guest`; the old localStorage `bb.guest.v1` moves there on first
  load and is deleted); after sign-in `bun.after_sign_in` offers to add it to the account. Other browser keys: `bb.sfx`, `bb.music`, `bb.seenNew`, `bb.lastHat`, `bb.fails`, `bb.assist`, `bb.journeyTip`,
  `bb.dashPos.port` / `bb.dashPos.land`.
- **Movable Dash button (phones, 2026-11-10):** `moveableDash` in bb-stage.js. A tap dashes at once; holding still for
  2 s (`DASH_HOLD_MS`, moving > 14 px first cancels) picks it up, it follows the finger, and the drop spot is saved in
  localStorage only (centre as fractions of the play area, one per orientation). CSS `.g-dash.placed` turns `--dx/--dy`
  into left/top with `clamp()` so it never leaves the screen. Settings "Reset Dash button" (shown only once moved) calls
  `BB.resetDash`. ui_test can't emulate touch: test it with a stub page + synthetic `TouchEvent`s via tools/live/drive.mjs.
- `ADMIN_EMAILS` in Game.py grants admin on sign-in; Users email confirmation is off.
- Loading spinner: Anvil's `#loadingSpinner` is restyled in app.css to the bouncing bun; `Art.installMascot()` draws it
  into `--bb-mascot` at load.
- Headless Chrome emoji look flatter than on real devices.
- `python -I` hides PyYAML: run check.py / assets.py without `-I`.

## Privacy & Terms (legal kit)

From `C:/Users/arkvi/Documents/CLAUDE/APP_MAKER/legal-kit` (`apps/busybun.json`): change it there, build and install
into this folder, then `python tools/assets.py`. Don't edit `theme/assets/legal-kit.js`, `client_code/legal.py` or
`server_code/legal_server.py` here. Sign-up keeps the tick box (`legal.consent_field()` in Dialogs/SignIn).

## Music

Mood -> tracks in `Sound.startMusic` (TRACKS / MOOD_TRACKS in bb-kit.js); the synth tune is the fallback. Player =
`window.ArkMusic` (theme/assets/ark-music.js, a copy written by `APP_MAKER/tools/music_sync.py`: edit the
canonical copy and re-sync, never this one).
