# THE FRONTIER — Roadmap Progress

Full roadmap: [Readme.md](../Readme.md)

## Phase 0 — Project Setup ✅ (2026-09-16)

- [x] Install Godot 4.x (4.7.2 stable, /Applications/Godot.app)
- [x] Create Godot project (`project.godot`)
- [x] Git repository (GitHub: AdventurePathQuest)
- [x] Folder structure per roadmap
- [x] Resolution 1920×1080, canvas_items stretch
- [x] Input map (WASD + arrows)
- [x] Main Scene (`scenes/main.tscn`)
- [x] GameManager autoload
- [x] PlayerData (Lv1 / Power 100 / HP 100 / Speed 50 / Gold 10)
- [x] 3D test world (floor + props + lighting + shadows)
- [x] Orthographic isometric camera (pitch −30°, yaw 45°)
- [x] Camera follow + player test movement

## Phase 1 — Core Gameplay Prototype ✅ Sprint 01 (2026-09-16)

Ravenfall → Blackwood → Enemy Selection → Auto Combat → Reward → Ravenfall

- [x] EnemyData resource (`scripts/enemies/enemy_data.gd`)
- [x] 3 enemies as `.tres` data: Forest Wolf, Wild Boar, Alpha Wolf (`data/enemies/`)
- [x] Auto combat per README rules — speed order, immediate death, no counterattack (`scripts/combat/combat_manager.gd`)
- [x] Damage formula: Power × 10% per hit (min 1) — tune `DAMAGE_FACTOR`
- [x] Reward: +50% enemy Power, +gold
- [x] Defeat rule (prototype): escape with 1 HP
- [x] Ravenfall UI overlay on 3D world — stats, Rest (full heal), Enter Blackwood
- [x] Blackwood enemy-selection scene
- [x] Combat scene with HP bars + battle log
- [x] Headless test `tests/loop_test.tscn` — full battle vs Wolf verifies Power/Gold/HP

## Phase 2 — Progression ✅ (2026-09-16) — Prototype 0.2

- [x] EXP + Level Up: enemies grant EXP (Wolf 40 / Boar 60 / Alpha 150), need = level × 100, growing faster past Lv. 15
- [x] Level-up growth: +20 Max HP, +10 Power, +2 Speed, full heal
- [x] ItemData resource; items as `.tres` (`data/items/`, `data/equipment/`)
- [x] Potion Shop: Small Potion +30 HP, 5 gold
- [x] Blacksmith: Iron Sword (called Rusty Sword until 2026-12-31, id `rusty_sword`) ATK+10 (10g), Reinforced Sword ATK+25 (20g) — weapons own-once. Since 2026-12-31 each job has its own first weapon, ATK+30
- [x] Inventory + Bag UI (use potions, equip weapons); combat uses Power + weapon ATK
- [x] ShopManager autoload; quick potion use on the Blackwood map screen
- [x] Tests extended: buy/use/equip/level-up all verified headless

## 🔀 Direction change (2026-10-20) — open world + real-time action

Turn-based automatic combat and node-based map selection are dropped. The game
becomes an open world where the hero walks out of Ravenfall into the wilds and
fights monsters in real time where they stand. Full spec and the OW1–OW6 plan:
[game_design.md → Direction change](game_design.md#direction-change-2026-10-20-open-world--real-time-action-combat).

- [x] OW1 Seamless world (town → road → Blackwood in one scene, 10 monster types in camps)
- [x] OW2 Hero combat (attack, dodge, HP HUD, potion hotkey) — 2026-12-28
- [x] OW3 Monster AI (wander, aggro, chase, telegraphed attack, leash, HP bars, death; hero faints and wakes in town) — 2026-12-28
- [x] OW4 Rewards and respawn; rest and shops only in town — 2026-12-28
- [x] OW5 Boss lair and world treasure — 2026-12-28
- [x] OW6 Remove the old turn-based / node-map code, update tests — 2026-12-28

## 🌐 Online MMO (decided 2026-12-28)

Design: [game_design.md → Online](game_design.md#online-mmo-with-zones-2026-12-28).

- [x] ON1 Players see each other through a dedicated server — 2026-12-28
- [x] ON2 Shared monsters: the server runs AI, damage, reward shares and respawns — 2026-12-28
- [x] ON3 Accounts and a database instead of the local save file; hero stats and HP on the server — 2026-12-28
- [x] ON4 Chat, parties, shared EXP — 2026-12-28
- [x] ON5 Zones and channels (40 players per channel; replaced on 2026-12-31), second zone Crystal Caves — 2026-12-28

Other work ([design](game_design.md#farming-skills-save-and-offline-hunting-2026-12-28)):

- [x] Save / load (part of the MVP) — 2026-12-28
- [x] Offline hunting: chosen at Captain Astrid, paid at login by server time — 2026-12-28
- [x] Skills Q / E / R, checked by the server — 2026-12-28
- [x] Each class has its own Q / E / R — 2026-12-29
- [x] Crystal Golem, the boss of the Crystal Caves — 2026-12-29
- [x] Greenwater Coast, the third zone, Lv. 16 to 30, with the Kraken ([design](game_design.md#greenwater-coast-built-2026-12-31)) — 2026-12-31
- [x] Everyone meets in towns; outside, each hero or party has a map of its own — 2026-12-31
- [ ] Town channels with a limit, once we know how many players one holds
- [x] Monster drops: 11 materials, to sell — 2026-12-29
- [x] Weapon upgrades to +10 at the smith — 2026-12-29
- [x] Better ground, light and colour ([what and why](assets.md#visual-quality)) — 2026-12-29
- [x] Sound effects, music and ambience, with volume sliders on F12 ([design](game_design.md#sound-2026-12-29)) — 2026-12-29

Fixes after the first full playthrough with a slow connection — 2026-12-29:

- [x] A hero no longer stays behind and gets hit when the "leaving" message is lost
- [x] A camp's sign no longer covers the reward text
- [x] Captain Astrid's window no longer overlaps the skill bar

### Visual detail (plan agreed 2026-12-29)

One step at a time; the user sees before and after pictures from the same spots
before the next step goes in. Every step must stay under 16.6 ms per frame on the
development Mac, keep name tags, red warnings and the hero easy to see, and pass
all tests. Not planned: outdoor light shafts, motion blur, realism.

- [x] 1. Smooth edges (SMAA). Shadows stay as they were: the sharper setup we tried came out blurrier
- [x] 2. Forest floor: grass, flowers, ferns, bushes and fallen logs; clearings and trails stay bare. Only what is near the view is drawn, trees included
- [x] Players zoom out to 20 (a camp and its surroundings); 60 only in development builds
- [x] 3. Trees and rocks: 2 pines, 3 leafy trees with soft, rounded leaves, 3 rocks — 2026-12-31
- [x] 4. Monsters modelled and animated in Blender: all 16 kinds — 2026-12-29
- [x] 5. Caves: 4 kinds of pillars, rubble, rock walls, crystals that light the ground, 8 light shafts, standing stones round the lair — 2026-12-29
- [x] 6. Town: streets, walls and roofs with real relief and moss, wood and cloth surfaces, timbered gables, new fountain and market stalls, street lamps, benches, flowers and lawns — 2026-12-31
- [ ] 7. New heroes, dressed by what they wear. Done 2026-12-31: bare hero with 8 faces, 8 hairstyles and a choice of colours; 15 outfits (5 jobs with the new Archer, class 1 to 3) in slots; one skeleton with 25 clips, capes and robes that move; relaxed standing poses, one of its own for Mage and Archer; one shader for cloth, leather, metal and so on; creation screen, and a screen with the account's hero before entering. The game shows class 1 outfits, joined into one mesh each; townspeople have looks of their own. 40 heroes on the square, zoomed out to 20: 16.3 ms a frame, 2.7 of it for them, so close to the limit. Open: classes 2 and 3 and single pieces of equipment in the game, which need simpler models for heroes further away first (class 3 has twice the triangles) Restyled the same day after the look of Petit Planet, with the same clothes: 2.5 heads tall instead of 3.3, short slim limbs, big shoes, bigger eyes, a tiny nose, hair in smooth masses and a softer, less shiny finish (townspeople share the body and changed with it).

### UI in the style of a full-page inventory — 2026-12-31

- [x] Theme: navy glass, thin cream lines, cream pills for the main button of a window
- [x] Inventory page (F2): hero, weapon and stats; tiles with tabs, search and sort; the chosen item compared with the weapon in hand; equip, use, upgrade and sell
- [x] Our own icons instead of emoji everywhere: menus, skills, shops, quests, start screens
- [x] Painted pictures for all 16 skills, and an explosion for every skill — 2027-01-01
- [x] Skill trees (K): 1 skill point per level; skills, upgrades and passives — 2027-01-01
- [x] Keys 1 to 5 and weapon paths: 28 new skills and 12 new weapons (greatsword, katars, hammer, crossbows, water and lightning staves); burn, slow and stun — 2027-01-01
- [x] Item icons drawn anew; rarity (common, rare, epic, legendary) colours the card of an item and does nothing else yet

### Menu, big map and a new Ravenfall — 2026-12-31

- [x] Menu folded into the bottom-right corner; one settings window; rest, shops and upgrades only from the townspeople
- [x] Big map (M): place, continent, world ([design](game_design.md#menu-and-big-map-2026-12-31))
- [x] New plan of the capital, plaza unchanged, reviewed by an agent ([design](game_design.md#ravenfalls-plan-2026-12-31))
- [x] Buildings modelled anew in Blender

### Rooms, conversations and the townspeople — 2027-01-01

- [x] The server serves a hero only beside the townsperson they ask
- [x] Rooms inside the guild hall, inn, magic shop and general store, with the townspeople in them ([design](game_design.md#rooms-and-conversations-2027-01-01))
- [x] Conversations with a large picture before the blurred world
- [ ] The user's anime pictures of the five townspeople ([prompts](npc_portraits.md))
- [ ] New 3D models of the townspeople after those pictures
- [x] Players' stalls on the plaza, open while their owner is away, with a search ([design](game_design.md#players-stalls-2027-01-01))

### Launcher — 2027-01-01
- ✅ A small launcher installs the game, updates it at every start and repairs it; a patch downloads only what changed ([launcher.md](launcher.md)). `tools/build_release.py` builds the game and the launcher for macOS and Windows, `tools/test_launcher.py` plays a player's visits.
- ✅ 37 buildings and the plaza's booth got the import records they lacked: every fresh copy of the project imported them anew, which also made patches bigger.
- ✅ The icon: the winged sword on a compass, chosen by the user from six.
- Waiting for the user: the three opening pictures ([opening_art.md](opening_art.md)), and where to host the files.

### A server on the internet — 2027-01-01
- ✅ The game server runs on Linux; `deploy/setup.sh` installs or updates it in one go, starts it again after a crash and backs up the database every night ([server.md](server.md)). Tried on a simulated Debian 12 with a client on the Mac: sign up, log in, wrong password, a false server, crash, update, restoring a backup.
- ✅ A release carries the server's address and certificate, so players just log in.
- Waiting for the user: which server to rent.

### Planned, not started

Nothing here is built. Each item needs the user's go-ahead first. Details and
open questions: [game_design.md → Planned](game_design.md#planned-not-started-2026-12-29).

Gameplay:

Assets for these are prepared, see [assets.md](assets.md) (2026-12-29).

- [ ] Classes and weapons: start as a Beginner, a job at Lv. 10, classes 2 to 4 at 30, 50 and 70, level cap 80, weapons in four rarities. Draft and order (CL1 to CL5): [game_design.md](game_design.md#classes-and-weapons-draft-2026-12-31-cl1-to-cl3-built). CL1 to CL3 are done: Beginner, the job at Lv. 10, skills at 10, 15 and 22, level cap 80, a weapon of its own for every job, seen in the hand, class 2 at Lv. 30 after a trial, with rare weapons
- [ ] A bundled font with Thai letters

Before a public launch:

- [ ] Playtest on two real computers
- [ ] Load test with many players
- [ ] Password reset
- [ ] Chat: mute, report, word filter
- [ ] Limit on how often a player may send requests
- [ ] Login limit that suits players sharing one internet address

## Phase 3 — Data-Driven Content (superseded by the direction change above)

Maps as data files, Blackwood expanded to 10–15 nodes with branching routes,
more enemies/items, events
