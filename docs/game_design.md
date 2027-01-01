# THE FRONTIER — Game Design

See the full design in the root [Readme.md](../Readme.md) (Technical Roadmap v0.2).

This file will hold detailed game design notes as they evolve beyond the roadmap:

- Enemy roster & stats
- Node/map layouts for Blackwood
- Economy tuning (gold, potions, equipment prices)
- Event & treasure tables

---

## Direction change (2026-10-20): open world + real-time action combat

**Decision (user, 2026-10-20):** drop turn-based auto combat and node-based map
selection. THE FRONTIER becomes an **open world** where the hero walks out of
Ravenfall into the wild and **fights monsters in real time, right where they
stand** — no separate combat screen, no clicking an enemy card.

### What changes

| Area | Before (Prototype 0.2) | New direction |
|---|---|---|
| World | Town → world map → pick a region → node map | One continuous open world: Ravenfall's gate opens onto the wilderness; Blackwood is a region you walk into |
| Picking a fight | Click an enemy node / card | Walk up to a monster; it notices you and attacks |
| Combat | Automatic, turn order by Speed, battle log | Real-time action: you move, attack and dodge yourself |
| Combat screen | Separate scene (`scenes/combat/combat.tscn`) | Removed — fights happen in the world |
| Map progression | `MapManager` nodes + unlock rules | Regions and spawn zones; the boss lair opens when its condition is met |

### Real-time combat rules (first version)

- **Controls:** WASD move (existing), Shift sprint (existing), **left click / J = attack** (hold to keep swinging; the hero turns to the nearest monster), **Space = dodge roll** (short invulnerable dash, cooldown), **Q = drink potion**.
- **Stats carry over** from `PlayerData` / `EnemyData` so balance work isn't lost:
  - Damage per hit = attacker Power × 10% (same `DAMAGE_FACTOR`), weapon ATK still adds to the hero's Power.
  - Speed sets attack rate and move speed (higher Speed → shorter swing cooldown).
  - HP unchanged; level-up growth unchanged.
- **Monster AI:** idle / wander in its spawn zone → **aggro** when the hero comes within range → chase → wind-up (telegraphed) → attack → returns home if the hero runs too far (**leash**).
- **Feedback:** HP bar over each monster, hero HP in the HUD, hit sparks + damage numbers + hit-flash (existing `Vfx`), knock-back on hit.
- **Rewards:** on kill, gold + EXP as before (`GameManager.apply_victory_rewards`), Power reward kept, guild quest kills still count (`QuestManager.record_kill`). Gold/EXP pop as floating text; loot drops can come later.
- **Death:** hero at 0 HP faints and wakes in Ravenfall with 1 HP (same spirit as the old "escape with 1 HP" rule).
- **Respawn:** common monsters respawn in their zone after a delay; the boss doesn't.
- **Treasure:** chests sit in the world; walk up and press F (same interaction as NPCs).

### Open world layout (first version)

- Ravenfall (walled town, existing) → south gate → **road into the wilds** → **Blackwood** (pines, clearing, wolves + boars) → **Alpha Wolf's lair** deeper in (the boss appears after 3 Forest Wolves and 2 Wild Boars are defeated).
- Same isometric camera that follows the hero; the minimap grows to show the region around the hero.
- Region edges and locked future areas (Ancient Ruins, Saltmere Harbor) are blocked by terrain or gates for now.

### Blackwood region (OW1, built)

`scripts/world/forest_region.gd`, placed in `scenes/main.tscn`. The forest starts at the south gate and covers x 70–295, z −115–115 (about twice the town). It has about 1,500 MultiMesh trees, dirt trails from the road to every clearing, rocks and glowing mushrooms, and invisible walls round town + forest. Trees between the camera and the hero dither away (`shaders/forest_foliage.gdshader`). The minimap shows the town while you're inside and switches to the forest view outside the gate, with red camp dots and a purple lair dot.

Monsters live in camps, one type per camp, weaker near town and stronger deeper in.

| Tier | Monster | Model | Power | HP | Gold | EXP | Camps (count) |
|---|---|---|---|---|---|---|---|
| 1 | Green Slime | slime | 15 | 25 | 4 | 15 | 2 (5, 4) |
| 1 | Forest Bat | bat | 20 | 20 | 5 | 20 | 2 (4, 4) |
| 1 | Shroomling | shroom | 22 | 35 | 6 | 25 | 2 (4, 3) |
| 2 | Forest Wolf | wolf | 30 | 40 | 8 | 40 | 2 (4, 3) + 2 lair guards |
| 2 | Thorn Beetle | beetle | 35 | 70 | 10 | 45 | 1 (3) |
| 2 | Wild Boar | boar | 45 | 60 | 12 | 60 | 1 (3) |
| 2 | Giant Spider | spider | 55 | 70 | 15 | 80 | 1 (3) |
| 3 | Treant Sapling | treant | 60 | 120 | 18 | 100 | 1 (3) |
| 3 | Brown Bear | bear | 80 | 140 | 25 | 130 | 1 (2) |
| Boss | Alpha Wolf | alpha | 90 | 600 | 30 | 150 | Lair at the far end (1), ring of standing stones |

The old gate trigger that opened the world map is gone; walking out of the gate leads straight into the forest.

### Phased plan

| # | Step | Done when |
|---|---|---|
| ✅ OW1 | **Seamless world:** extend the ground beyond the gate, road into a Blackwood region built in the same scene (reuse the 3D forest from V8) | Walk from the fountain to Blackwood without a loading screen |
| ✅ OW2 | **Hero combat:** attack (click / J) with swing animation + hitbox, dodge roll, hero HP in HUD, potion hotkey | Hero can swing and dodge anywhere |
| ✅ OW3 | **Monster AI:** wander, aggro, chase, telegraphed attack, leash, HP bars, hit reactions, death | A wolf notices you, attacks, and can be killed |
| ✅ OW4 | **Rewards & death:** gold / EXP / Power / quest progress on kill, level-up burst, respawn timers (faint → wake in town was built in OW3) | A full hunt loop works with the guild quests |
| ✅ OW5 | **Boss & treasure:** Alpha Wolf lair with its unlock rule, boss attack pattern, world chests opened with F | Boss fight works; chests give their rewards once |
| ✅ OW6 | **Clean-up:** remove the combat scene, node map logic and world-map travel that no longer apply; update tests to the new loop | Old turn-based code is gone; tests cover the real-time loop |

### Reference games (2026-10-20): Genshin, Yulgang, Ragnarok, Cabal

After seeing OW1, the user said it doesn't yet feel like an open world. The games they named are the target feel. Nothing has been changed yet; this is a note for the next session.

What these games share, and what THE FRONTIER is still missing:
- **A world of zones:** several fields, forests and caves around the town. Monster level rises with distance from town, and each zone feels different (terrain, colour, monsters). Today there is one flat square forest with invisible walls.
- **Natural terrain:** hills, rivers, cliffs and mountains as borders instead of invisible walls.
- **Living monsters:** they wander, some aggro, they respawn after dying, and they show a name and level overhead.
- **MMORPG HUD:** HP/MP/EXP bars, a skill hotbar (1–9), loot dropped on the ground to pick up.
- **Farming loop:** go out, level up, return to town to buy or upgrade, then go out again.

Decided 2026-12-28: **world structure** is zones linked by warps (Ragnarok/Yulgang/Cabal), as an online MMO. See [Online](#online-mmo-with-zones-2026-12-28).

Decided 2026-12-28: **combat control** is direct action, see [Farming, skills, save and offline hunting](#farming-skills-save-and-offline-hunting-2026-12-28).

### Farming, skills, save and offline hunting (2026-12-28)

All numbers are starting values to tune by playtesting.

**Farming style:** Yulgang-style hunting spots (camps, respawns, drops) with simplified Genshin-style control. No bot: the player walks, attacks and dodges.

- Hold attack to keep swinging. The hero turns to the nearest monster, moves on to the next when it dies, and one swing can hit several monsters.
- Gold and EXP are collected automatically.
- Common monsters should die in 2–4 hits and respawn after 20–30 s. Dodging should matter most against bosses and elites.
- If testers find holding the button tiring, consider an auto-attack toggle that swings when a monster is in reach. Moving and dodging stay manual.

**Skills (after OW3, once monsters gang up on the hero):** pressed by hand, usable while attack is held, aimed at the current target.

| Key | What it is | Cooldown | Unlock |
|---|---|---|---|
| 1 | Plain attack skill of the weapon in hand | 5 s | Lv.10 |
| 2 | Second skill of the weapon | 7 s | Lv.12 |
| 3 | Shared by the job: move, open a fight or get out of one | 8 s | Lv.15 |
| 4 | Shared by the job: help or control | 18 s | Lv.18 |
| 5 | Great skill of the weapon, for bosses and big groups | 30 s | Lv.22 |

- **Keys 1 to 5 and weapon paths (2027-01-01, asked for by the user):** they replace Q, E and R; the potion moved from 1 to Q. Every job has two kinds of weapon, the Mage three elements. The weapon in hand decides which five skills are on the keys, so a change of weapon is a change of skills (`Skills.BARS`, `ItemData.kind`). Greatsword and hammer are slow and heavy, katars and crossbows quick and light, all about equal in damage per second.
  - Burn (also poison and bleeding) costs 15% of the blow every second; slow halves the speed; stun stops a monster. A boss can't be stunned and is slowed by a quarter only. `Monster.afflict()`, run by the server.
  - The gift at the job change is the first kind; the smith sells the other common ones for 10 gold and forges the rare ones at Lv. 30.
  - Not built: choosing freely which skills go on which key.
- Cooldowns only, no MP. Farming without skills must work, just slower.
- **Built 2026-12-28** with one set for all heroes; **each class got its own set 2026-12-29**. `scripts/player/skills.gd` holds the numbers, `player.gd` plays them, `hero_hud.gd` shows them at the bottom of the screen. Tests: `tests/skill_test.tscn`, `tests/net_zone_test.tscn`.

Damage is in normal hits; all are starting values.

| Job and weapon | 1 | 2 | 5 |
|---|---|---|---|
| Knight, sword | **Sword Flurry** 1.7×: three quick cuts at all in front of you | **Piercing Thrust** 2×: a lunge through everything in a line | **Sword Storm** 4.8×: blades of light fly out all round you |
| Knight, greatsword | **Sweep** 1.5×: cuts everything around you | **Ground Cleaver** 1.9×, slow 2 s: splits the ground far ahead and slows | **Finisher** 6×: a huge blow to all in front of you |
| Mage, fire staff | **Fireball** 1.5×, burn 3 s: explodes on a monster and burns all beside it | **Flame Wave** 1.8×, burn 4 s: a wall of fire rolls out ahead and burns | **Meteor** 5×, burn 4 s: falls on a monster and burns all around it |
| Mage, water staff | **Water Orb** 1.6×, slow 2.5 s: bursts on a monster and slows all beside it | **Geyser** 2.1×, slow 3 s: water shoots up under a monster and slows | **Tidal Wave** 4.8×, slow 4 s: a great wave sweeps away all ahead of you |
| Mage, lightning staff | **Lightning Bolt** 2.4×, stun 0.6 s: strikes the nearest monster and stuns it | **Chain Lightning** 2×: leaps between four monsters | **Thunderstorm** 4.6×, stun 1.2 s: lightning rains on a monster and stuns all around it |
| Rogue, dagger | **Fan of Knives** 1.5×: throws knives in a wide fan | **Venom Stab** 2.2×, burn 6 s: poisons the nearest monster for a long time | **Storm of Knives** 4.5×: knives fly out all round you |
| Rogue, katar | **Cross Claws** 1.8×: two crossing cuts at all in front of you | **Frenzy** 3×: a storm of cuts at the nearest monster | **Assassinate** 8×: one deadly blow to the nearest monster |
| Barbarian, axe | **Whirlwind** 1.3×: spins through everything around you | **Flying Axe** 2.1×: an axe of light cuts through a line | **Blood Storm** 4.4×, burn 4 s: a red storm of blades; all it cuts keep bleeding |
| Barbarian, hammer | **Hammer Smash** 1.7×, stun 0.8 s: crushes all in front of you and stuns | **Tremor** 1.9×, slow 3 s: a wave of broken ground runs ahead and slows | **Earthquake** 4.5×: breaks the ground far around you |
| Archer, bow | **Arrow Fan** 1.4×: five arrows in a fan | **Piercing Arrow** 2.3×: one arrow through everything in its way | **Rain of Arrows** 4.5×: arrows fall on a monster and all around it |
| Archer, crossbow | **Rapid Bolts** 2.4×: three bolts at the nearest monster | **Explosive Bolt** 1.9×, burn 3 s: blows up on a monster and burns | **Bolt Barrage** 4.6×: countless bolts at everything ahead |

| Job | 3 | 4 |
|---|---|---|
| Knight | **Shoulder Charge** 1.5×: dashes at a monster; a hit halves the damage you take | **Battle Cry**: you deal 25% more damage for a while |
| Mage | **Arcane Burst** 2×: blasts all around you, then jumps back | **Mana Shield**: you take half damage for a while |
| Rogue | **Shadow Dash** 2×: dashes far to a monster and cuts | **Smoke Bomb** 0.8×, slow 4 s: slows all around you; a hit halves the damage you take |
| Barbarian | **Leap Slam** 1.6×: leaps at a monster and hits all around | **Savage Roar** 0.6×, stun 1.5 s: stuns every monster around you |
| Archer | **Evasive Shot** 1.8×: shoots ahead while jumping back | **Snare Trap** 0.8×, stun 2 s: catches a monster and all beside it |

- Classes have the same stats. The normal attack follows the weapon (`Skills.basic`). The Archer's (2026-12-31) is a shot at the first monster in line up to 9 m away, for 0.85×. Whether that is a fair price for the distance needs playtesting.
- **Skill points and skill trees (2027-01-01):** each level after the first brings 1 point, spent in the skill window (K, or the book in the menu, which shows how many wait). `scripts/ui/skill_window.gd`; the trees and every number are in `scripts/player/skills.gd` (`BARS`, `UPGRADES`, `PASSIVES`).
  - Each job has one page for each kind of weapon (its three skills and the mastery of that weapon) and one for what all its weapons share. A row opens from left to right: the one before needs half its levels, at most 5 (Sweep Lv. 5 opens Wide Sweep). The last shared passive also needs the one above it. The Beginner has a small tree of 4.
  - **Skills** start at Lv. 1 and go to 20, each level 5% of the first damage, so 95% at most (Battle Cry and Mana Shield last longer instead). They also need the hero level that unlocks them.
  - **Upgrades** change one skill, two for each, 5 levels: Wide (range +6%), Quick (cooldown -6%), Far (dash +0.5 m), Steady (guard +0.6 s), Lasting (burn, slow, stun or Battle Cry +12%), Twin (one more monster, 2 levels).
  - **Passives** always work, 10 levels:

| Passive | Each level | Jobs |
|---|---|---|
| Mastery of a weapon | all damage with it in hand +2% | each weapon path |
| Might | all damage +1.5% | all |
| Weapon Mastery | normal attacks +4% | Knight, Archer |
| Swift Hands | attack speed +2% | Rogue, Barbarian, Archer, Beginner |
| Clear Mind | all cooldowns -1.5% | Mage |
| Toughness | max HP +30 | Knight, Mage, Barbarian |
| Iron Skin | damage taken -2% | Knight, Barbarian |
| Second Wind | a kill heals 0.5% of max HP | Knight, Mage, Barbarian |
| Giant Slayer | damage to bosses +2% | Knight, Mage, Archer |
| First Strike | damage to unhurt monsters +4% | Mage, Rogue, Archer |
| Executioner | damage to monsters below 30% HP +3% | Rogue |
| Fury | damage while below half HP +3% | Barbarian |
| Light Feet | move speed +1% | Rogue, Archer |
| Scavenger | gold from monsters +2% | Rogue |

  - One weapon path with the shared page takes over 200 points and Lv. 80 brings 79, so players choose a path and a way within it.
  - Points are laid out first; Reset takes them back, Apply spends them for good. Only taking a job brings back those of the Beginner.
  - Points aren't stored: they are the level minus what is spent, so heroes made earlier have all of theirs. Online the server checks each point (`GameManager.perform("skill")`) and works out damage, cooldown and range itself.
  - Other players see a skill at its first size, without the Wide of its owner.
  - The monsters' HP was set for skills without levels; playtest whether bosses fall too fast.
  - Idea, not built: paying gold to get all points back.
- **Every skill ends in an explosion (2027-01-01):** only the look and sound changed, no number did. `skills.gd` says what each skill shows, `scripts/vfx/skill_vfx.gd` holds the parts: lumps of fire that burn out, shock ring, cracks in the ground, magic circle, arc of the blade, pillar of light, whirlwind, rocks, sparks, smoke, lightning.
  - Each class has its colours: Knight blue and gold, Mage fire and violet, Rogue teal, violet and red, Barbarian fire and rocks, Archer green; water is aqua, lightning pale violet. Key 5 is always the biggest: a pillar of light, rocks and a second ring.
  - Meteor and Rain of Arrows draw a magic circle where they will land.
  - Sizes follow `reach` and `area`, so class 2 explodes wider. The picture shakes only for the player who used the skill.
  - All parts are drawn once out of sight when the first world opens (`SkillVfx.warm_up`), so that the first skill does not stop the game.
- Weapons in the hand differ too: the Knight carries a sword and no shield, the Barbarian axe and shield, the Rogue two knives, the Mage a staff, the Archer a bow. Since 2027-01-01 also greatsword, katars, hammer, a pair of hand crossbows, and a staff for each element.
- Fireball and Meteor follow their target until they land. With no monster in reach they come down 5 m ahead.
- A new hero is a Beginner with one skill: **Heavy Blow** (key 1, 1.8×, 2.6 m in front, 5 s) from Lv. 3 (2026-12-31). The look and, once chosen, the job can't be changed later.

- A skill cuts a normal swing short. A dodge cancels a skill, and its cooldown is still spent. The dash gives no invulnerability.
- Online the server checks weapon, level, cooldown, reach, number of targets and damage, and halves the damage a guarding Knight takes; other players see the move and its effect. Cooldowns carry over between zones.

**Save (after OW4, part of the MVP):**

- Autosave on level-up, quest claim, purchase, entering town and quitting, plus every 1–2 minutes while hunting.
- Saves level, EXP, Power, HP, gold, items, equipment, quests, chests and boss state.
- Loading always starts the hero in town.
- **Built 2026-12-28:** `scripts/systems/save_manager.gd`, one slot in `user://save.json`, test `tests/save_test.tscn`. It also saves on the first kill of each kind and on opening a chest; the timer is 60 s. The start screen offers Continue, and New Game asks before replacing a save. An unreadable save is kept as `save.json.broken`.

**Offline hunting (after save):** before quitting, the player sends the hero to a camp. Nothing runs while the game is closed; the next launch works out the result from the elapsed time and shows a summary to claim.

| Rule | Value |
|---|---|
| Unlock | Kill 20 of that monster by hand |
| Rate | 25% of active hunting |
| Longest time counted | 8 hours |
| EXP cap per claim | One level at the hero's current level for the full 8 hours, and the same share of it for less time |
| Gives | EXP, gold, materials, all less for a hero more than 5 levels away from the monster |
| Never gives | Bosses, rare items, quest progress, Power |

- The EXP cap is needed because the first levels are cheap (level × 100): at 3 wolves a minute, 8 hours at 25% is about 14,400 EXP, enough to go from Lv.5 to about Lv.17.
- Elapsed time must come from the server: this is an online game, so the local clock can't be trusted.
- **Built 2026-12-28:** `scripts/systems/offline_hunt.gd`, tests `tests/hunt_test.tscn` and `tests/net_test.tscn`. Online only.
  - The target is chosen once at Captain Astrid and stays until changed; there is nothing to do before quitting. The reward is paid and shown at the next login.
  - Time away runs from the hero's last save on the server, which is when the player left.
  - One kill takes 16 s plus the fight (the monster's HP against the hero's damage and swing speed), at a quarter of that pace. The level-gap rule applies to the EXP.
  - Changed 2026-12-29: the EXP cap grows evenly with the time away (4 hours = half a level). With one full level per claim it was reached in 4–15 minutes, so logging in often paid far more than a night away.
  - Gold follows the EXP paid, so the cap limits it too: 8 hours of wolves at Lv.1 bring 100 EXP and 20 gold.

**Order:** OW3 → OW4 → save → offline hunting. Skills can start any time after OW3.

### Hero combat (OW2, built 2026-12-28)

`scripts/player/player.gd` (attack, dodge), `scripts/ui/hero_hud.gd` (level, HP, potion count), test `tests/hero_combat_test.tscn`.

- **Attack:** reach 2.4 m, 150° arc, turns to the nearest monster within 3.5 m. One swing takes 35 / Speed seconds (0.7 s at Speed 50, limited to 0.35–1.0 s). The hero moves at 40% speed while swinging.
- **Dodge:** about 4 m in 0.35 s, 0.9 s between rolls, cancels a swing. Monster strikes miss during the roll (`Player.invulnerable`).
- **Potion (Q):** drinks the weakest potion that heals fully, otherwise the strongest one owned.

### Monster AI (OW3, built 2026-12-28)

`scripts/enemies/monster.gd`, spawned by `forest_region.gd`, test `tests/monster_test.tscn`.

- **Wander** within 3 m of its spot → **notice** the hero within 7 m, or when hit → **chase** → **wind up** 0.6 s (leans back, red "!") → **strike** → pause. More than 18 m from home it gives up, walks back and heals fully.
- **Dodging:** the strike's direction is locked when the wind-up starts, so stepping aside, backing off or rolling all work.
- **Speed stat:** moves at 2.5 + Speed × 0.05 m/s (at most 5.5, always slower than the hero's walk of 6). Pause between strikes is 60 / Speed seconds, limited to 1.0–2.5.
- **Hits** knock monsters back, except the boss and any monster winding up. Being hit doesn't cancel a wind-up.
- **The hero can push through monsters**, so a pack can't box them in.
- **Fainting:** at 0 HP the hero falls, then wakes by the fountain with 1 HP.

### Rewards and respawn (OW4, built 2026-12-28)

- **Kill:** gold, EXP, Power (50% of the monster's, first kill of each kind only; from a monster more than 5 levels above the hero it waits and comes with the level that closes the gap) and guild quest progress, through `GameManager.apply_victory_rewards`. Floating text over the hero, plus the level-up burst.
- **Respawn:** a common monster returns to its spot 20–30 s after dying. The boss never comes back.
- **HUD:** an EXP bar under the HP bar.
- **Rest, shops and upgrades** are had only from the townspeople (since 2026-12-31; before that also from the menu): Tilda, Mira, Elowen and Borin. The server allows each request only beside the one it is made to (`TownNpcs.serves`), since 2027-01-01.
- **Why Power is once per kind:** with respawns it would grow without limit and make levels and weapons pointless.

### Boss and treasure (OW5, built 2026-12-28)

`scripts/enemies/boss_monster.gd`, `scripts/world/world_chest.gd`, placement in `forest_region.gd`, test `tests/boss_test.tscn`.

- **Unlock:** the Alpha Wolf appears once 3 Forest Wolves and 2 Wild Boars are defeated, the same counts as the guild quests. Kills count without the quests. The sign over the lair shows what is left.
- **Moves, repeating:** claw, claw, slam, claw, charge. Below 50% HP the pauses are 40% shorter.

| Move | Warning | Damage | How to avoid |
|---|---|---|---|
| Claw | 0.6 s, "!" | ×1 (9) | Step aside or back |
| Slam | 1.1 s, red circle of 4 m | ×2 (18) | Leave the circle or roll as it lands |
| Charge | 0.9 s, red lane of 9 m | ×1.5 (14) | Step out of the lane |

- **HP is 600** (was 90): real-time hits would have ended the fight in seconds.
- **Chests:** five, in camp clearings, opened with F. In every zone (user, 2026-12-31): a hero can open each chest once, what is in it is fixed and never random (the zones' `CHESTS` lists), and then it disappears for good. Party members each have their own.

| Chest | Gold | Item |
|---|---|---|
| Green Slime camp (far) | 30 | Small Potion |
| Shroomling camp (near) | 40 | Greater Potion |
| Giant Spider camp | 80 | Greater Potion |
| Brown Bear camp | 100 | Elixir |
| Alpha Wolf's lair (locked until it is defeated) | 150 | Elixir |

### Monster drops (built 2026-12-29)

Every monster drops a material; its data file lists them as `drops = {id: chance}`. Materials are items of type `material` in `data/items/`. Rules: `GameManager.apply_victory_rewards`, `ShopManager.sell`; tests: `tests/loop_test.tscn`, `tests/hunt_test.tscn`, `tests/net_zone_test.tscn`. All numbers are starting values.

- **Straight into the bag**, like gold and EXP; the piece hops up beside the hero to show it. Nothing lies on the ground, so there is nothing to grab from others.
- **Everyone rolls for themselves**, and the chance follows the damage share: half the damage, half the chance. A party divides it like gold, so a group finds as much in total as one hero would.
- **Selling:** all but the epic ones at once at the General Store, or one kind from the inventory (F2) while standing with Mira, with a click only, never a key. The inventory upgrades a weapon only beside Borin. No shop sells materials.
- **Inventory (F2), built 2026-12-31:** a page over the whole screen, `scripts/ui/inventory.gd`, test `tests/inventory_test.tscn`. Left the hero with weapon and stats, middle the items as tiles, right the chosen item next to the equipped one. Q and E turn the tabs, F equips or drinks, Esc closes. The colour of a tile is the item's rarity (`ItemData.rarity`: common, rare, epic, legendary), which has no effect on play so far. The hero can't move and the world isn't drawn meanwhile, but it goes on: monsters still hit.
- **Offline hunting** brings the average number for the kills it pays, rounded down: 8 hours of wolves at Lv. 9 are 7 pelts.

| Material | Gold | Dropped by (chance) |
|---|---|---|
| Slime Gel | 4 | Green Slime 35% |
| Bat Wing | 6 | Forest Bat, Cave Bat 35% |
| Mushroom Cap | 8 | Shroomling 35% |
| Wolf Pelt | 12 | Forest Wolf 35%, Alpha Wolf 100% |
| Beetle Shell | 14 | Thorn Beetle, Crystal Beetle 35% |
| Boar Tusk | 16 | Wild Boar 35% |
| Spider Silk | 20 | Giant Spider, Cave Spider 35% |
| Treant Bark | 24 | Treant Sapling 35% |
| Bear Claw | 32 | Brown Bear, Crystal Bear 35% |
| Crystal Shard | 40 | Crystal Slime 35%, other cave monsters 20%, Crystal Golem 100% |
| Golem Core | 300 | Crystal Golem 100% |

### Weapon upgrades (built 2026-12-29)

Borin the smith upgrades the equipped weapon with materials and gold, up to +10. Rules and prices: `ShopManager.UPGRADES`; tests: `tests/loop_test.tscn`, `tests/save_test.tscn`, `tests/net_zone_test.tscn`. All numbers are starting values.

- **Each upgrade gives +8 ATK and always succeeds.** No chance of failing or breaking: the cost is the hunt, not luck.
- **Each step needs the next monster's material**, so upgrades lead through Blackwood and the caves to the Crystal Golem.
- **Upgrades belong to one weapon.** Changing to another sword starts at +0; the old one keeps its own.
- All ten cost 3810 gold and give +80 ATK: with a job's first weapon that is 110 instead of 30.

| To | Gold | Materials |
|---|---|---|
| +1 | 30 | 3 Slime Gel |
| +2 | 60 | 3 Bat Wing, 3 Mushroom Cap |
| +3 | 100 | 4 Wolf Pelt |
| +4 | 150 | 4 Beetle Shell |
| +5 | 220 | 4 Boar Tusk |
| +6 | 300 | 4 Spider Silk |
| +7 | 400 | 4 Treant Bark |
| +8 | 550 | 4 Bear Claw |
| +9 | 800 | 6 Crystal Shard |
| +10 | 1200 | 6 Crystal Shard, 1 Golem Core |

### Crystal Golem (built 2026-12-29)

The Crystal Caves' boss, Lv. 15, in the far south corner (1131, 30). Data: `data/enemies/crystal_golem.tres`; moves: `KITS` in `boss_monster.gd`; tests: `tests/boss_test.tscn`, `tests/net_zone_test.tscn`. All numbers are starting values.

- **Slow and heavy:** walks at 4 m/s and never charges, but keeping away doesn't help: its crystals reach 14 m.
- **Moves, repeating:** punch, punch, slam, punch, crystals. If its target is more than 6 m away, or it has come no nearer for 1.5 s (held up by a chest or a rock), it uses the crystals instead. Below 50% HP the pauses are 40% shorter, like the Alpha's.

| Move | Warning | Damage | How to avoid |
|---|---|---|---|
| Punch | 0.6 s, "!" | ×1 (18) | Step aside or back |
| Slam | 1.3 s, red circle of 5 m | ×2.5 (45) | Leave the circle or roll as it lands |
| Crystals | 1.2 s, red circle of 2.2 m under **every** hero within 14 m | ×1.5 (27) | Keep moving; heroes standing together share the circles, not the damage |

- **8000 HP:** at 3000 a Lv. 15 hero with the best sword, only holding attack and never dodging, won in 18 s and lost 162 of 380 HP. At 8000 the same fight takes 49 s and costs 504 HP, so a hero alone has to dodge or drink. Skills shorten it.
- **Always in its lair**, no condition. Online it respawns 5 minutes after dying, offline it stays defeated, both like the Alpha.
- **Reward:** 600 EXP, 80 gold, 90 Power (first kill), its hoard (300 gold and an Elixir), a Golem Core and a Crystal Shard.
- Marked `boss = true` in its data, which also keeps it out of offline hunting and lowers the damage share a kill needs to 5%.

### Greenwater Coast (built 2026-12-31)

The third zone, Lv. 16–30: green meadows and groves on a mainland and four islands in a turquoise sea, joined by boardwalks, with a lighthouse, fishers' huts and a jetty (`scripts/world/greenwater_coast.gd`). Everyone passes through it on the way to class 2. All numbers are starting values.

- **Way in:** where the cobbled road from Ravenfall's gate ends (149, 0). So a hero of Lv. 20 is there soon after logging in, without crossing the caves. No level is required, like everywhere.
- **Land:** 235 × 180 m at x 3000. Every camp lies on the waterline, half beach and half shallows, because these are monsters of the sea. A hero can wade out 4 m; deep water is closed, except round the Kraken. Weaker monsters live near the warp, the boss at the far end in its cove.
- **The shape of the land** comes from circles in the script (`CIRCLES`, `LAGOONS`). Sea, grass, beach, walls and minimap all read the same map of "metres from the sea", so they can't disagree. `tests/zone_test.tscn` checks that every camp and chest can be walked to.
- **The first version was sandy** and looked like a desert with sea monsters in it (user, 2026-12-31). That map is kept as `saltmere_coast.gd`, zone `desert` ("Saltmere Sands"), without a warp. If it is used one day it needs monsters of the desert.
- **Pace:** 5 hits a kill at Lv. 16, 9 at Lv. 28, for a hero with the first-kill Power of the older zones. 7 kills for Lv. 16, 15 for Lv. 20, 27 for Lv. 29: past Lv. 15 a level needs `level × 100 × (1 + 0.2 × (level − 15))` EXP. In a simulation of hunting without a break, Lv. 16 to 30 takes about 26 minutes (10 before this rule).

| Monster | Level | HP | Power | EXP | Gold | Material (35%) |
|---|---|---|---|---|---|---|
| Sand Crab | 16 | 440 | 135 | 260 | 33 | Crab Claw (45) |
| Drift Jelly, floats | 18 | 560 | 145 | 280 | 36 | Jelly Drop (50) |
| Barrel Hermit, a hermit crab in a barrel | 20 | 680 | 160 | 300 | 40 | Crab Claw |
| Greedy Pelican | 22 | 800 | 175 | 320 | 43 | Sea Feather (58) |
| Reef Turtle, coral on its back | 24 | 1000 | 190 | 345 | 47 | Coral Branch (66) |
| Lantern Angler, a deep-sea fish on two feet | 26 | 1100 | 205 | 370 | 52 | Glow Lure (74) |
| Old Walrus | 28 | 1250 | 220 | 400 | 56 | Walrus Tusk (84) |
| **Kraken**, boss | 30 | 45000 | 320 | 2500 | 200 | Tide Heart (900) 100%, Pearl (60) 100% |

All but the boss also drop a Pearl (10%). 51 monsters in 13 camps; 4 chests: crab cove, smugglers' camp, walrus rock and the Kraken's hoard (500 gold, 2 Elixirs).

**Kraken:** always in its cove, back 5 minutes after dying, like the golem. Moves, repeating: punch, wave, punch, slam, geysers.

| Move | Warning | Damage | How to avoid |
|---|---|---|---|
| Punch | 0.6 s, "!" | ×1 (32) | Step aside or back |
| Wave | 1.5 s, red ring from 4.5 to 10 m, white at its safe middle | ×2 (64) | Run **to** the Kraken, or out of the ring |
| Slam | 1.3 s, red circle of 5.5 m | ×2.5 (80) | Leave the circle or roll as it lands |
| Geysers | 1.2 s, red circle of 2.2 m under every hero within 14 m | ×1.5 (48) | Keep moving |

- A target more than 6 m away gets geysers and waves in turn. So does one the Kraken can't get at, for example behind a rock; the golem uses its crystals then.
- Bosses give up 26 m from home, other monsters 18 m.

**After three reviews (2026-12-31):** art, gameplay and code. Offline hunting now pays gold and materials by the level-gap rule too, not only EXP. "Sell all" keeps epic materials. Bosses mark their moves with a bright edge.

**After two more reviews (2026-12-31), online and map:**
- A leader's map passes to the next leader only if another member is in it. Before, a leader alone outside lost the map, and with it a killed boss came back.
- When the last hero leaves a map, its monsters go home and heal.
- A monster held up by a railing, a wall or a tree for 1.5 s gives up, goes home and heals, so it can't be killed safely from the other side. Bosses keep their own answer (crystals, geysers).
- The server saves up at most 28 m of movement per hero, so many small steps no longer add up to a teleport.
- The leader can remove members who are in another place.
- Every trail can be walked to its end. Boardwalks start 5 m from a camp's middle and stand only over real water.
- Camp signs show the level, the first signpost says where to begin, and the minimap colours camps by level like the name tags and shows warps.

**Proposed, not built (the user decides):**
- **One boss per friend:** whoever joins the parties of friends idle in town, one after another, meets a living boss in each map without the 5-minute wait. A boss could pay each hero only once per 5 minutes, saved with the hero.
- A landmark each for the quiet meadows round (3040, 30) and (3190, 30).
- **Server size:** about 90 heroes outside fill one server process (estimate from a test with 80 maps); in a town the traffic is the limit, 1.2 kB/s per neighbour in sight.
- Uses for the new materials: upgrades beyond +10, the Tide Heart in a class 3 weapon.
- Guild quests for the caves and the coast. A boss whose HP grows with the number of heroes. Gulls, small crabs that flee and fish shadows.

- Kills and opened chests live in `PlayerData` (`kills`, `opened_chests`), ready for the save system.

### Online: MMO with zones (2026-12-28)

**Decision (user, 2026-12-28):** THE FRONTIER is an online game played with other people: an MMO split into zones. Since 2026-12-31: shared towns, own maps outside them (see [below](#online-mmo-with-zones-2026-12-28)). OW1–OW6 were built as single-player and are being moved to the server step by step.

**Principle:** clients draw the game and send input; the server decides anything that has value (damage, rewards, items, saves).

| # | Step | Done when |
|---|---|---|
| ✅ ON1 | **Presence:** dedicated server, players see each other's name, hero, movement, swings and rolls | Two players walk together |
| ✅ ON2 | **Shared monsters:** the server runs AI, damage, rewards, respawns | Two players fight the same wolf |
| ✅ ON3 | **Accounts:** login and a database replace `user://save.json` | Progress follows the account to another computer |
| ✅ ON4 | **Social:** chat, parties, shared EXP | A party hunts together |
| ✅ ON5 | **Zones and channels** | Walking through a warp moves the player to another zone |

**ON1, built 2026-12-28:** `scripts/net/net.gd` (server and client), `remote_players.gd`, `remote_player.gd`, test `tests/net_test.tscn` (starts a real server and a second player).

- Start a server: `Godot --headless --path . -- --server`. It accepts only this computer by default; add `--bind=*` for the local network and `--port=` for a port other than UDP 24565.
- Clients join from the start screen. Each sends its position 15 times a second. The server rejects malformed reports and moves faster than 14 m/s (plus 3 m slack), then sends everyone a snapshot.
- Losing the server returns the player to the start screen with the reason.
- **Leaving (fixed 2026-12-29):** a client says goodbye three times before it closes, because on a slow connection a single message was sometimes lost and the hero stood there being hit for 17–33 s. A client that crashes or loses its connection is removed after about 10–13 s (`Net.SILENCE_MS`).

**ON2, built 2026-12-28:** the server builds `ForestRegion` and simulates every monster; clients show puppets (`scripts/net/remote_monsters.gd`). Heroes on the server are `scripts/net/net_hero.gd`.

- The server checks each swing: rate, reach and the claimed targets.
- **The boss online** is always there, respawns 5 minutes after dying and has no unlock condition, because one member's kills can't lock a party's boss. Offline rules are unchanged.
- **Chests** are per player.

**ON3, built 2026-12-28:** accounts and heroes live in the server's SQLite database (`scripts/net/account_store.gd`). Offline play and `user://save.json` still exist separately; an offline hero can't be taken online.

- **Accounts:** a name (3–16 letters of any language, digits or `_`; also the name others see) and a password (8–128 characters). One hero per account. An account can play in one place at a time.
- **Creating a hero** (2026-12-31): an account without a hero goes to the creation screen: job, 8 faces, 7 eye colours, 8 hairstyles, 10 hair colours, 7 skins (`scripts/characters/look.gd`). One that has a hero sees that hero, its job and level, and enters the world from there. The server keeps the look, makes invalid choices valid and tells the other players. Heroes from before that get the first of everything.
- **Passwords** are stored as salted PBKDF2-HMAC-SHA256 hashes (600,000 rounds). At most 10 login attempts a minute per address.
- **The server owns** level, EXP, Power, HP, gold, items, quests and chests. Menus and hotkeys go through `GameManager.act()`: offline it applies the rule at once, online it asks the server, which runs the same rule (`GameManager.perform()`) and sends the hero back. Shops, resting and quests need the hero in town; chests need it nearby.
- **Saving:** after every reward and every request, and on leaving. A server crash loses at most HP changes.
- **Encryption:** DTLS. On its first start the server makes `server.key` and `server.crt` in its data folder (`user://server`, or `--data=folder`).
- **To play from another computer,** copy `server.crt` into the project folder as `res://server.crt` for the clients. `tools/build_release.py --cert` does that for a release, and [server.md](server.md) is how to run the server on the internet. Without it a client only connects to a server on its own computer, because it couldn't tell a fake server from the real one. **Never share or commit `server.key` or `server.db`.**
- **Add-on:** `addons/godot-sqlite` 4.9 (MIT, third-party binaries for macOS, Windows x86_64 and Linux x86_64). Only the server uses it.
- **Before a public launch:** password reset (there is no e-mail address on file), database backups, limits on how often a player may send requests, and a test with real lag and many players. The facing of a swing and walking through walls are not checked by the server.

**ON4, built 2026-12-28:** chat and parties, `scripts/ui/social_hud.gd`; the rules run on the server in `scripts/net/net.gd`.

- **Chat:** Enter to type, Enter to send, Esc to cancel; the hero stands still meanwhile. The button beside the box switches between everyone on the server (all zones) and the party. 120 characters, 5 messages (or invitations) per 10 seconds. Nothing is stored.
- **Party:** up to 4. F6 lists the players in the same town with Invite; an invitation lasts 30 seconds. The leader (👑) invites and removes; if the leader leaves, the next member leads. A party ends when one member is left, and a player who disconnects leaves it.
- **Shared reward (proposed, tune after playtests):** the party counts as one fighter against other players, so its members' damage is added up. That share is split equally between the members who fought or are within 50 m, and EXP gets +10% per extra member (two get 55% each, four get 32.5% each). Gold has no bonus. The level-gap rule then applies to each member separately. Quests and first-kill Power count for all of them if the party did enough damage.
- **Before a public launch:** mute, report and a word filter for chat.

**ON5, built 2026-12-28:** the server runs *rooms* (`scripts/net/room.gd`): a town, or one hero's map of a zone, each with its own physics world, heroes and monsters. Players only see, meet and fight others in the same room. Tests: `tests/zone_test.tscn` (offline), `tests/net_zone_test.tscn` (online).

- **Zones** are listed with their warps in `scripts/world/zones.gd`. Each has its own stretch of coordinates. `scenes/main.tscn` is the scene for every zone; `scripts/world/world.gd` swaps the town for the zone's region.
- **Ravenfall and Blackwood stay one zone,** so walking from the fountain into the forest still has no loading screen.
- **Crystal Caves** (`crystal_caves.gd`), the second zone: 23 monsters in 6 camps, the [Crystal Golem](#crystal-golem-built-2026-12-29) in its lair, 3 chests. The warp is deep in Blackwood, past the bat camp in the far south-east. No level is required.
- **Greenwater Coast** (`greenwater_coast.gd`), the third zone, Lv. 16 to 30: see [Greenwater Coast](#greenwater-coast-built-2026-12-31).

| Crystal Caves monster (starting values) | Level | HP | Power | EXP | Gold |
|---|---|---|---|---|---|
| Crystal Slime | 11 | 100 | 85 | 145 | 28 |
| Cave Bat | 12 | 85 | 90 | 155 | 30 |
| Crystal Beetle | 13 | 150 | 100 | 185 | 36 |
| Cave Spider | 14 | 130 | 110 | 205 | 40 |
| Crystal Bear | 15 | 220 | 125 | 250 | 50 |

- **Warps:** walk into the ring. Online the server checks the hero really stands there. Fainting in any zone leads back to the fountain, and a login always starts there.
- **Across rooms:** chat to everyone and party chat work everywhere, and the party's HP bars show where a member is. Kills are shared only with members in the same room or who helped fight.

**Towns and own maps (user, 2026-12-31; replaces the shared channels):** in a town you meet everyone who is online there; outside, every hero has a map of their own, and nobody can take their monsters. Only a party meets outside.

| Rule | Value |
|---|---|
| Town | One room for everyone, no limit for now. Channels, each with a limit, come later |
| Outside | One map per hero and zone, with its own monsters and bosses |
| Party | Everyone plays in the leader's map, up to 4. Joining or leaving outside moves the hero over at once, to the same spot |
| The leader leaves | The next leader takes the map over; the others stay in their fight, the old leader goes to another one |
| An empty map | Stands still and is kept 5 minutes, as long as a boss takes to return, so leaving and coming back doesn't revive a boss |

- **No loading screen at the gate:** the server swaps the people and monsters round the hero while they walk. A town ends 3 m outside its wall for those who leave and at the wall for those who return.
- New towns only need `"town"` with their bounds in `zones.gd`.
- **Cost:** a map opens in 1.5 ms and takes about 1 MB (building one used to take 500 ms), because the colliders of a zone are worked out once and shared, and the server no longer builds monster models.
- **Consequences:** the rules for sharing a kill between strangers (below) stay in the code but no longer come up, since strangers never share a map. A boss is fought alone or by up to 4.
- **Not measured:** how many players one server holds. A full town sends everyone's position to everyone, which grows with the square of the crowd; that is what the channels are for.

**Sharing a kill (user, 2026-12-28):** players may compete for the same monster; the reward follows the damage.

| Rule | Value |
|---|---|
| EXP and gold | Split by share of damage. No last-hit bonus; damage beyond the HP left doesn't count |
| Quest progress and first-kill Power | Needs at least 20% of the damage (boss: 5%) |
| Who the monster chases | The hero who has hurt it most |
| Monster gives up and heals | The damage count starts again |

**Level gap (user, 2026-12-28):** monsters have levels 1–10 (Slime, Bat, Shroomling, Wolf, Beetle, Boar, Spider, Treant, Bear, Alpha). A hero up to 5 levels above or below gets full EXP; beyond that 10% less per level, never below 10%. It is applied after the split, to each player separately. Gold and quest EXP are not reduced.

**Name tags** (`scripts/enemies/monster_tag.gd`), shown within 12 m and coloured for each player's own level:

| Colour | Meaning |
|---|---|
| Red ▲ | More than 5 levels above the hero |
| Green | Within 5 levels |
| Grey ▼ | More than 5 levels below the hero |

The text sits on a dark plate so it reads on grass, dirt and shade, and the symbols help players who can't tell red from green. The colours in code are darker than they look, because tone mapping brightens them.

### Open questions

- Should the big map (M, [below](#menu-and-big-map-2026-12-31)) also offer **fast travel** later?
- Hero attack style per class (Knight melee arc, Mage projectile…) or one melee attack for all for now?

---

## Menu and big map (2026-12-31)

- **Menu:** one button in the bottom-right corner folds out Bag (F2), Skills (K), Map (M), Party (F6) and Settings (F12). `scripts/ui/nav_bar.gd`.
- **Settings:** volumes, and what the screen shows: small map, compass, coordinates, grid. Remembered on this computer (`user://settings.cfg`).
- **Big map:** M, the menu, or a click on the small map. Three sheets: the place the hero is in (drawn from the live scene, so it is always right), the continent and the world (painted, `assets/source/make_maps.py`). The wheel zooms through all three, dragging moves. Lands not yet in the game say so. `scripts/ui/world_map.gd`.
- One window at a time: each holds the hero still and stays shut while another is open.
- Test: `tests/town_test.tscn`.

## Ravenfall's plan (2026-12-31)

All streets and buildings are data in `scripts/world/town_layout.gd`; the townspeople in `town_npcs.gd`. Reviewed by an agent before the buildings were detailed.

- **Axis:** gate, High Street, fountain, guild hall at the head.
- **Shops** on High Street, first thing a newcomer passes: General Store, then Magic Shop.
- **Smith Lane** (left of the plaza): smithy and inn. **Church court** and the park on the right. Homes in the south and the Old Quarter.
- **The plaza is for players:** it stays as it was, and the townspeople work in their buildings, so that players can [sell things there](#players-stalls-2027-01-01).
- Fronts face +x or +z, the sides the camera sees. The test checks that no building stands on a street or in another and that everybody can be walked to.
- **Buildings** are modelled in Blender from shared pieces (`assets/source/town_kit.py`) and get their surfaces in the game (`scripts/world/building_model.gd`).

## Rooms and conversations (2027-01-01)

- **Rooms:** the guild hall, inn, magic shop and general store can be entered. Each room is a zone of its own in `scripts/world/zones.gd` ("inside") and shared like a town: everybody meets in it. The warm light before a door leads in, the one on the doormat out. The small map is hidden inside, and the big one begins with the continent.
- **Who is where:** Astrid in the guild hall, Tilda in the inn, Elowen in the magic shop, Mira in the general store. Borin works at his open smithy.
- **How a room is made:** `scripts/world/interior.gd` closes it in; `inside_<zone>.gd` adds the model from `assets/source/make_inside_<zone>.py`, its lamps and what stands in the way. Only the two far walls are built, so the camera sees in.
- **Conversation:** F shows the townsperson large before the blurred, dark world, with their words in a box and up to three answers: their service, a question, goodbye. F shows the whole line, then takes the lit answer, so F three times opens the shop. W and S or the mouse choose, Esc leaves. `scripts/ui/talk_view.gd`; the words are in `scripts/world/town_npcs.gd`.
- **Pictures:** `assets/ui/portraits/<name>.png`, painted by the user ([prompts](npc_portraits.md)). All five have theirs, for now cut out of screenshots of about 900 × 900. Whoever has none is shown as their 3D model.
- **Models after the pictures:** all five wear clothes of their own (`npc_<name>.glb`, made by `assets/source/heroes/townsfolk.py`; "outfit" in `scripts/world/town_npcs.gd`). 24,000 to 27,000 triangles each. Their skirts hang from the hips and hardly follow the legs ("gown" in `tailor.py`), since they only stand. Elowen and Borin have hair colours of their own, which players are not offered.
- **Coming back to town:** the town is built once and kept while the hero is in another zone (`scripts/world/world.gd`), so leaving a building takes about 0.14 s instead of 1.55 s. Monsters forget a hero who left. Another hero gets a town of their own.
- Tests: `tests/rooms_test.tscn` (doors, a conversation), `tests/net_zone_test.tscn` (the server sells only at the right counter).

## Players' stalls (2027-01-01)

A player opens a stall on the fountain plaza and sells to other players, online only. Rules: `scripts/systems/stalls.gd`; server: `scripts/net/net.gd`; windows: `scripts/ui/stall_window.gd`; the stall itself: `scripts/world/player_stall.gd`. Test: `tests/stall_test.tscn`.

**Selling**

1. On the plaza the bag (F2) has "Open a stall", from Lv. 10 on. The seller writes a sign (up to 30 letters) and picks up to 8 kinds of things, how many of each, and the price of one.
2. The hero sits down behind a small table at the free place nearest to them: first come, first served, one stall per account. They can't walk, fight, shop or drink until they close it, but can chat. The six market stalls are decoration.
3. The stall stays open for 8 hours, also while its owner is logged out; the hero stays sitting there. Offline hunting goes on as well. It closes by itself when the time is up or everything is sold, and the rest goes back into the bag.
4. The gold arrives at once. The owner's window lists the last 20 sales. If the stall closed while they were away, they read it at the next login.

**Buying**

1. Within 3 m of a stall, F opens it: things, prices, and the usual price for comparison.
2. "Search stalls" in the bag, or the button in any stall's window, lists what all stalls offer, cheapest first. "Show me" puts an arrow beside the hero that points to the stall.

**What may be sold:** materials, potions and forged (rare) weapons, which keep their upgrades. Not the weapon in hand, nor first weapons, which every hero is given. Only a hero who can wear a weapon and has none of that kind can buy it. Chests give nothing but potions that the shops sell too, so those are not kept apart; quests give no things yet.

**Safety, all on the server**

- A sale is one step in the database: thing and gold change hands together, or nothing does. A crash can neither lose nor double anything.
- What is offered leaves the bag and lies in the stall (`PlayerData.stall`), so nothing else can use it.
- While a stall is open, the server has one copy of its owner's data, which the owner's login uses too.
- The buyer sends the price they saw; if it has changed, the sale is refused.
- Every sale is written down (table `sales`: seller, buyer, thing, how many, price, tax), so that cheating and sales for real money can be found.
- A price lies between 1 gold and 100 times `ItemData.price`. The sign goes through the same cleaning as chat, and later the word filter.

**A tax takes gold out of the game:** 5% of each sale, rounded (`Stalls.TAX_PERCENT`).

**Room:** 20 places in two rings round the fountain, clear of the streets. With all taken a frame takes 13.6 ms instead of 12.2. When town channels come, each has its own plaza and the search should cover them all.

## Ravenfall city spec

> 🗑️ **2026-10-20:** the first prompt-based town was removed at the user's request, and Ravenfall was then rebuilt step by step from the user's instructions (fountain plaza, Guild palace, church, blacksmith, terraced houses, tavern, general store, magic shop, park, town wall, roads, trees). The table below is kept only as a reference to the original prompt; the current town lives in `scenes/main.tscn` + `scripts/world/*`.

Broken down from the art prompt ([`reference/ravenfall_prompt.md`](reference/ravenfall_prompt.md)).
Built by `scripts/world/ravenfall_village.gd` (layout) + `scripts/world/town_decor.gd` (procedural decor).

| Prompt requirement | In game |
|---|---|
| Ancient stone walls, main entrance gate | Hex wall ring 6 with blue-cone towers at the corners and 2 big towers flanking the gate |
| Rolling green hills, dense forests | Terrain flat inside the walls, rising into hills ~11 units high beyond radius 46; forest grows in noise patches with open meadows |
| Winding road into the wilderness | Catmull-Rom dirt road from the gate, over the river bridge, curving up into the hills |
| Large central stone plaza + ancient fountain | Paved round plaza r=7.5; procedural 2-tier stone fountain with water spray |
| Grand town hall | Castle at the north end of the main street (civic district) |
| Blacksmith with glowing forge | North-west crafts district; flickering orange light + embers |
| Cozy tavern | West district, lanterns + barrels out front (Rest) |
| General goods shop / potion shop | Market building (general goods) and mage tower (potion shop) on the plaza edge |
| Small marketplace, colourful stalls | 6 tinted tents (red/blue/yellow/green/pink/orange) around the fountain with goods |
| Church with tall bell tower | North-east church district, fenced flower garden |
| Timber-frame cottages | East + west residential districts |
| Flower gardens | 11 procedural flower beds (MultiMesh blooms on soil) |
| Stone pathways, interconnected streets | Paved main street + stone paths from the plaza to every district |
| Wooden fences | Church garden, west cottages, around the wheat fields |
| Warm lanterns | 15 wooden lantern posts with real warm lights along the street, plaza, tavern |
| Subtle magical atmosphere | Faint golden motes drifting over the town |
| Soft AO, warm natural light | SSAO + low golden sun (see V5) |

**Not possible with current packs (later):** tavern balconies, detailed stone/wood textures, waterfall.

---

## Visual Design Roadmap

The game is moving from grey boxes to the "Cute Fantasy" look in README §2,
**one small step at a time**. Each step is one small change: run the game,
take a screenshot, review it, then decide on the next step. We never change
everything at once.

### Decisions so far

| Topic | Decision |
|---|---|
| Asset source | CC0 low-poly packs by KayKit (Kay Lousberg). Free for commercial use; credit is optional but nice to include |
| Hero / NPC pack (until 2026-12-31; now our own bodies with its animations, see assets.md) | [KayKit Adventurers 1.0](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0): Knight, Mage, Rogue, Barbarian, with ~75 animations (Idle, Running_A, attacks, Hit, Death, Cheer) |
| Town / nature pack | [KayKit Medieval Hexagon 1.0](https://github.com/KayKit-Game-Assets/KayKit-Medieval-Hexagon-Pack-1.0): hex tiles, buildings (tavern, market, blacksmith, homes, well, windmill), trees, rocks, props. All models share one 16 KB texture atlas |
| Format | glTF (`.gltf` + `.bin`, or `.glb`) |
| Scale rule | Hex pack ×2.5 (one tile = 5 units across; tavern ≈ 3.5 tall). Characters ×0.7 (≈ 1.7 tall, matches the current player capsule) |
| Import rule | Copy only the models we use into `assets/`. Never the whole pack (the full packs are ~240 MB) |
| Ravenfall reference | [`docs/reference/ravenfall_golden_town.png`](reference/ravenfall_golden_town.png): a walled town in golden-hour light (supplied by the user) |
| Not in packs yet | Wolves / boar (Blackwood enemies). Choose the source in V8 (candidate: Quaternius animal packs, also CC0) |

### Steps

Each step has a **goal**, a **change**, and a **done check**. ⬜ = not started, ✅ = done.

| # | Step | Change | Done check |
|---|---|---|---|
| ✅ V1 (2026-10-20; the screen was replaced 2026-12-31, see ON3) | **Hero model + character select** | New first screen `scenes/ui/character_select.tscn`: pick Knight / Mage / Rogue / Barbarian from KayKit Adventurers (looks only, stats are the same). The orange capsule is replaced by the chosen hero (`CharacterModel`), which plays Idle / Running_A. Unused gear is hidden. *Note: we tried Knights from Quaternius / Vaporworks; none suited, so we stay with KayKit until a reference image or a model the user picks turns up* | Screenshot: the chosen hero walks around Ravenfall with WASD and looks the right size |
| 🗑️ V2 (removed 2026-10-20) | **Town ground** | `RavenfallVillage` (`scripts/world/ravenfall_village.gd`) builds the town from a data layout: 6 rings of hex grass plus a road from the square straight up toward Blackwood (the whole town is turned 15° to line up with the camera), and an invisible wall at radius 16 | Screenshot: a hex island with a road; the player can't walk off the edge |
| 🗑️ V3 (removed 2026-10-20) | **Town buildings** | Red-roof buildings around the square, following README §9: Tavern (Rest), Market (Potion Shop), Blacksmith, a well, Old Chapel, Abandoned House, 3 homes, a windmill. Each one faces the square and has a cylinder collider | Screenshot: each shop has a matching building |
| 🗑️ V4 (removed 2026-10-20) | **Nature & props** | Rings by distance: scattered single trees and rocks on the walkable edge (with colliders) → forest → hills → mountains (fixed seed so the layout is the same every visit). The road leaves a gap through the forest as the Blackwood entrance. Barrels, crates, sacks, flags and a weapon rack are placed by hand (props ×6 to match the hero). The 3 grey crates are gone | Screenshot: the town feels "cosy" and the edges are hidden |
| ✅ V5 (2026-10-20) | **Light & mood** | Warm sun with soft shadows, a sky with a warm horizon, ACES tonemap, light fog, faint glow, stronger SSAO. Ground tiles are tinted greener (`GRASS_TINT`), and road tiles get a milder tint so the path keeps its sandy colour (the pack's grass turns yellow under warm light) | Before/after screenshots compared side by side |
| 🗑️ V5b (removed 2026-10-20) | **Ravenfall big town (from reference)** | Rebuilt the town to match the reference image: hex wall ring 6 (corners + gate + 5 blue-cone towers), paved plaza with a well in the middle and market stalls, paved main street from the gate up to the manor (castle), blue-roof buildings ×1.5 (cathedral, tavern, blacksmith, market, mage tower, barracks, 20 homes), a garden pond, a river and road bridge outside the gate, wheat fields and a windmill top-right, then forest and hills out to ring 10. Low golden-hour sun with long shadows; camera size 18 | Overview and gameplay screenshots look close to the reference |
| 🗑️ V5c (removed 2026-10-20) | **Smooth ground (no hex tiles)** | Per user feedback: dropped the hex ground tiles. The ground is now one large terrain with two-tone noise. The plaza is a round stone disc, the main street a paved strip, the outer road a dirt strip; the river is a water strip with sandy banks and a real bridge model; the pond is an oval; the fields are rectangles. Hills with hex bases were replaced by forest. Hex coords are still used as the placement grid | No hex shapes visible on the ground |
| 🗑️ V5d (removed 2026-10-20) | **Ravenfall city spec from the art prompt** | Rebuilt the town from the prompt breakdown (table above): districts, fountain, colourful stalls, lanterns, flower beds, fences, forge glow, magic motes, stone paths, winding road, rolling hills | Every prompt item maps to something visible in the game |
| ✅ V6 (2026-10-20) | **UI theme** | User picked "Dark glass, gold rim" with the default font (compared 4 styles × 4 fonts on a live preview). One project-wide Theme, `themes/frontier_theme.tres`, built by `scripts/tools/build_theme.gd` and set as `gui/theme/custom`: translucent dark-brown panels with a gold border and shadow, dark buttons with gold rims (gold fill when toggled on, faded when disabled), cream text with a thin outline, gold separators, red HP bars. Combat background warmed to match. *Since 2026-12-31 navy glass with thin cream lines; pills, cream for what is on and for the main button (`PrimaryButton`)* | Town, Blackwood, combat and character select all use the same look |
| ✅ V7 (2026-10-20) | **Walk-up interaction** | Four NPCs round the fountain; within 3 m a "[F] Name — Role" prompt appears and F opens their shop or the guild quest board (`scripts/ui/npc_interaction.gd`) | Walk up to Borin, press F, the weapon shop opens |
| ✅ V8 (2026-10-20) | **World map + Blackwood map** | Walking out of the town gate opens a painted world map (`scenes/world/world_map.tscn`): Ravenfall, Blackwood, and three locked future regions; click to travel (the pin walks the road). Blackwood is now a 3D forest clearing (`scripts/world/blackwood_map.gd`) with the real monsters (procedural `CreatureModel`: wolf, boar, Alpha Wolf) and a treasure chest on stone-ringed spots along dirt trails. Hover for a card, click to fight (confirm panel) or open the chest; the boss waits in mist behind a lock until wolf + boar are beaten. Same MapManager logic as before | Click the wolf on the map, confirm, and the fight starts |
| ✅ V9 (2026-10-20) | **Combat stage** | A 3D clearing in the combat screen (`scripts/combat/combat_stage.gd`): hero and monster face off; attack (chop + lunge), hit, death and victory-cheer animations play in step with the battle log | One fight plays out with animation |
| ✅ V10 (2026-10-20) | **VFX** | `scripts/vfx/vfx.gd`: hit sparks + floating damage numbers in combat, golden level-up burst (combat and quest rewards), green heal glow (potions, rest), coin burst + sparkle when opening the chest | Each effect appears at the right moment |

### Working rules

- Do one step at a time, and only move on after reviewing the screenshot.
- Every step must keep all tests in `tests/` passing.
- When a step is done, tick ✅ in this table and add the date.
- Any step can be tweaked or reordered after review.

### Sound (2026-12-29)

Code: `scripts/systems/sound.gd` (autoload `Sound`). Files: [assets.md](assets.md).

- **Music follows the hero:** start screen and town, forest, caves, a boss fight (a hurt boss within 25 m), and a fanfare when the boss falls. It fades over 1.5 s.
- **World sounds** (blows, skills, steps, monsters, other players) come from where they happen, fade with distance and stop at 28 m. The hero is the listener, not the camera. The same sound within 50 ms plays once, so a skill that hits five monsters is one blow.
- **Hero and menu sounds** (hurt, level-up, coins, potion, quests, buttons) are the same everywhere. For menu actions `GameManager.perform()` names the sound, so online it plays only when the server has agreed.
- **Volume:** in the settings (F12), or the button on the start screen: music and effects apart, remembered on this computer. Not F11, which macOS uses to show the desktop.
- The server plays nothing.

New sound: put `<name>.ogg` in `audio/sfx/` and call `Sound.play("<name>")` or `Sound.play_at("<name>", position)`. `tests/sound_test.tscn` fails if a file is missing.

### Classes and weapons (draft 2026-12-31, CL1 to CL3 built)

Asked for by the user: everyone starts without a job; class 1 at Lv. 10, class 2 at 30, class 3 at 50, class 4 at 70; levels end at 80 in Phase 1; the beginner wears a wooden club, a rusty sword or a rusty knife. Everything else here is a proposal.

**The beginner** is called **Beginner** (chosen by the user; not "Novice", which is Ragnarok's word). No job on the creation screen, only the look. Class changes happen at Captain Astrid in the Guild Hall: at Lv. 10 the player picks one of the five jobs, for good; at 30, 50 and 70 a trial for that job's next class.

| | Beginner (1) | Class 1 (10) | Class 2 (30) | Class 3 (50) | Class 4 (70) |
|---|---|---|---|---|---|
| Sword | Beginner | Knight | Vanguard | Highblade | Dawnblade |
| Staff | Beginner | Mage | Runeweaver | Astromancer | Starcaller |
| Dagger | Beginner | Rogue | Shadowblade | Nightstalker | Moonreaper |
| Axe | Beginner | Barbarian | Ravager | Warbringer | Sunbreaker |
| Bow | Beginner | Archer | Strider | Hawkeye | Skypiercer |
| Outfit | made: the bare hero's linen and plain shoes | made | made | made | to make |
| Skills | one plain blow (key 1) at Lv. 3 | keys 1 to 5 at 10, 12, 15, 18 and 22 | the same, stronger | again | again |
| Weapons | the three beginner ones | common | rare | epic | legendary |

**Weapons.** A job wears only its own kind, from the level of the class. Power without a weapon is 190 at Lv. 10, 390 at 30, 590 at 50 and 790 at 70.

| Rarity | Lv. | ATK | Each upgrade | From |
|---|---|---|---|---|
| Beginner: Rusty Knife / Rusty Sword / Wooden Club | 1 | 5 / 7 / 9, the knife swings faster, the club slower | none | one of choice at the start, the others at the smith for a few gold |
| Common | 10 | 30 | +8 | a gift at the class change, then the smith |
| Rare | 30 | 90 | +14 | the smith, from monster materials |
| Epic | 50 | 170 | +20 | zone bosses |
| Legendary | 70 | 280 | +28 | the smith, from parts of several bosses |

The weapon in the hero's hand follows the one worn. The beginner, common and rare weapons have models; the 10 epic and legendary icons still need one.

**What stands in the way**
- Monsters end at Lv. 15. It takes about 50 kills to Lv. 10 and 430 to Lv. 30 (the best monster up to 2 levels above the hero), but then the level-gap rule leaves 10% of the EXP: over 3,000 kills from 30 to 50 and over 7,000 more to 80. Lv. 30 to 80 need new zones and monsters.
- Outfits of class 3 are heavier than those of class 2 and haven't been measured in a crowd yet.
- Heroes made so far already have a job. They keep it whatever their level.

**Order**
1. ✅ CL1 (2026-12-31): Beginner, the three beginner weapons, choice of job at Lv. 10, skill levels, level cap 80, server checks.
   - The creation screen asks for the look and the first weapon. The hero holds the beginner weapon that is equipped, for other players too.
   - `ItemData.pace`: a normal swing takes this many times as long and does this many times the damage (knife 0.8, sword 1, club 1.3), so the three do about the same per second. Skills don't change with it.
   - Beginner weapons cost 5 gold, can't be upgraded and only a Beginner can wear them; a Beginner can wear nothing else.
   - The job is chosen at Captain Astrid in the Guild Hall, after a warning that it is for good.
   - At Lv. 80 EXP stops at 0. Online the server decides on the weapon, the job and the level; clients need the same protocol.
2. ✅ CL2 (2026-12-31): the five common weapons, weapon kinds per job, the weapon in the hand.
   - Iron Sword (Knight), Oak Staff (Mage), Twin Knives (Rogue), Hunter's Axe (Barbarian), Ash Bow (Archer): ATK 30, a gift with the job, 10 gold at the smith, who shows each job only its own.
   - `ItemData.job` and `level` say who can wear a weapon; the server checks both.
   - The Reinforced Sword is now rare: Knight, Lv. 30, ATK 90. Since CL3 every job has a rare weapon.
   - Saves from before: a sword the hero can't wear becomes the job's first weapon and keeps the most upgrades; a hero with a job but no weapon gets one.
3. ✅ CL3 (2026-12-31): class 2 at Lv. 30 with rare weapons, simpler models for everyone but the player's own hero.
   - The trial is a quest at Captain Astrid from Lv. 30 on: defeat the Crystal Golem once, alone or with others. Claiming it brings the title, the outfit and stronger skills (`second` in `skills.gd`: about a third more damage, and most reach further, wider or last longer).
   - Rare weapons: Reinforced Sword, Ember Crescent (staff), Emerald Fangs, Warden's Axe, Greenheart Bow. ATK 90, +14 for each upgrade, Lv. 30. The smith forges one out of the job's first weapon, which hands its upgrades on, for 800 gold, 1 Golem Core and 10 Crystal Shards. The class doesn't matter for wearing it.
   - What a crowd costs is moving each point of a model by the bones, not the triangles drawn. Other players and NPCs therefore wear a mesh with half the points (`CharacterModel.simple`), made once per outfit in a thread. 40 heroes at the widest zoom, in ms per frame: class 1 16.5 → 15.5, class 2 17.3 → 16.0.
4. CL4: zones, monsters and bosses for Lv. 16 to 50, then class 3 and epic weapons. Lv. 16 to 30 is built: [Greenwater Coast](#greenwater-coast-built-2026-12-31).
5. CL5: the same for 50 to 80, class 4 outfits and legendary weapons.

### Planned, not started (2026-12-29)

Ideas only: nothing here is built or decided beyond what is written. New features are written down here first and built after the user agrees.

| Item | What it is | To decide first |
|---|---|---|
| Guild quest for the Crystal Golem | Like "Hunt the Alpha", for the second zone | Reward; the quest board says "In Blackwood" for every quest and would need the zone |
| Better weapons | Only two swords exist, 10 and 20 gold, the same for every class | Crafting or boss drops; weapons per class (staff, knives, axe) |
| Looks from equipment (agreed 2026-12-31) | A hero is a bare body; what is worn changes the look, slot by slot: head, chest, hands, legs, feet, back, main hand, off hand. Outfits for class 1 (humble), 2 (cool) and 3 (godlike) of each job. The models are being made; the game still has one slot, the weapon | Which slots give what; how items are found; other players' equipment sent over the network; when a hero advances to class 2 and 3; may a job wear another job's gear |

**Before a public launch**

| Item | Why |
|---|---|
| Two real computers | Online play has only run on one computer; the slow connection was simulated (160 ms there and back, 2% loss) |
| Load test | At most 2 people have fought together so far; a town has no limit yet |
| Password reset | There is no e-mail address on file, so a forgotten password loses the hero |
| Chat: mute, report, word filter | Players can't protect themselves from abuse |
| Request limit | One client could flood the server |
| Login limit | 10 logins a minute per internet address, successful ones included, so an internet café or school could be locked out |
| Joining on a slow connection | Took 3–7 s with the simulated line, against about 3 s without it. The server sometimes logs `TLS handshake error: -30464` while a client connects; every client still got in |
