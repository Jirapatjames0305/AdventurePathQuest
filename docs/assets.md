# THE FRONTIER — Assets

Prepared 2026-12-29. **Nothing here is used by the game yet**: the features that need these files are still in [roadmap.md → Planned](roadmap.md#planned-not-started). Everything is free for commercial use without credit (CC0) or made by us.

Rule: only add files whose licence is stated on the author's own page, prefer CC0, and list them here.

## Made by us

| Files | How to rebuild |
|---|---|
| `assets/enemies/crystal_golem.glb`: Crystal Caves boss, 2.6 m tall, faces +Z. Animations: Idle, Walk, Punch, Slam, Roar, Hit, Death | `Blender --background --factory-startup --python assets/source/make_models.py -- golem` |
| `assets/props/drops/*.glb`: 11 monster materials, 3 potions, 2 swords, gold. `assets/icons/items/*.png`: the same 17 as 256 px icons, to replace the emoji | same script with `items` |
| `audio/sfx/level_up.ogg`, `audio/ambience/fountain.ogg` | `python3 assets/source/make_sounds.py` (needs `pip install soundfile`) |

| Material | Dropped by |
|---|---|
| slime_gel | Green Slime |
| wolf_pelt | Forest Wolf, Alpha Wolf |
| boar_tusk | Wild Boar |
| bat_wing | Forest Bat, Cave Bat |
| spider_silk | Giant Spider, Cave Spider |
| mushroom_cap | Shroomling |
| beetle_shell | Thorn Beetle, Crystal Beetle |
| treant_bark | Treant Sapling |
| bear_claw | Brown Bear, Crystal Bear |
| crystal_shard | Crystal Slime and the other cave monsters |
| golem_core | Crystal Golem |

## Downloaded (all CC0)

| Files | Source |
|---|---|
| `assets/vfx/*.png` (29 effect textures; brightness turned into transparency, 256 px) | [Particle Pack, Kenney](https://opengameart.org/content/particle-pack-80-sprites) |
| `assets/materials/*` (grass, forest_floor, dirt, rock, cave_floor, cobble; colour, normal and roughness, 512 px) | [Poly Haven](https://polyhaven.com/license): leafy_grass, forest_floor, dirt_floor, mossy_rock, rock_ground_02, cobblestone_floor_04 |
| `assets/environments/evening_sky.hdr` | Poly Haven: evening_road_01_puresky |
| `assets/props/weapons/*` (arrow, smoke bomb) | [KayKit Adventurers, Kay Lousberg](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0) |
| `audio/music/town.ogg` | [Town Theme RPG](https://opengameart.org/content/town-theme-rpg) |
| `audio/music/forest.ogg` | [Dark Forest Theme](https://opengameart.org/content/dark-forest-theme) |
| `audio/music/caves.ogg` | [Crystal Cave (song18)](https://opengameart.org/content/crystal-cave-song18) |
| `audio/music/boss.ogg` | [Boss Battle Music, Juhani Junkala](https://opengameart.org/content/boss-battle-music) |
| `audio/music/victory.ogg` | [Victory Fanfare Short](https://opengameart.org/content/victory-fanfare-short) |
| `audio/ambience/forest.ogg` | [Forest Ambience](https://opengameart.org/content/forest-ambience) |
| `audio/ambience/caves.ogg` | [Dripping Water Loop](https://opengameart.org/content/dripping-water-loop) |
| `audio/sfx/*` (60 of the 61) | [50 RPG Sound Effects](https://opengameart.org/content/50-rpg-sound-effects) and [Interface Sounds](https://opengameart.org/content/interface-sounds), both Kenney; [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack); [80 CC0 RPG SFX](https://opengameart.org/content/80-cc0-rpg-sfx); [80 CC0 Creature SFX](https://opengameart.org/content/80-cc0-creature-sfx) and [#2](https://opengameart.org/content/80-cc0-creture-sfx-2); [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx) |

Sound effects are mono with the same peak level; music is evened out to about -18 LUFS. The sounds were picked by name and measured, **not listened to**: a person should play them all once. The town, forest and caves tracks fade at their ends, so there is a short dip when they repeat; the boss track and the fountain loop without one.

## Visual quality

Reference: a [clip](https://www.facebook.com/reel/4680556958892780) that turns a flat snow game into a rich one by naming twelve techniques one at a time. Our look stays cute and low-poly, so we take the techniques, not the realism. [Before and after](reference/quality_before_after.jpg): a trial in a separate copy, not in the game.

| Technique | THE FRONTIER |
|---|---|
| Ambient occlusion, soft shadows | Already on |
| Procedural noise | Partly: grass colour, bricks. Trial used textures on the forest floor and trails |
| Normal maps, roughness maps | **Do first**: the ground is the flattest thing on screen. Files ready |
| HDRI sky | **Do**: colours the light. The sky itself is never seen from our camera. File ready |
| Color grade | **Do**: slightly more contrast and saturation; the caves need their own |
| Particles | **Do**: dust when running, floating motes, leaves. Textures ready |
| Volumetric light | Not outdoors: in the trial it washed the picture out. Maybe shafts of light in the caves |
| Planar reflection | Only for the pond and the fountain, later |
| Subsurface scattering | Later, for slimes and crystals |
| Motion blur | No: blurs the monster warnings players must read |

Apply one at a time with a screenshot each. All at once turned the picture pale and yellow. Measure the frame rate before and after on a slower computer.

## Still to prepare

| Item | Needs |
|---|---|
| Font with Thai letters | The game relies on the fonts of the player's computer; bundle one (candidate: Noto Sans Thai, Open Font License) |
| Skill icons | Only after the class skills are decided |
| Emoji in menus and signs | Look different on each system; replace with our own icons |
| App icon, title logo, store pictures | The game's final name and look |
| Credits screen | Not required by CC0, but fair to the authors |
| Export settings and signing | To give the game to players without Godot; signing costs money on macOS and Windows |
| Animated models for the other monsters | They are built from simple shapes in code and only bob and lunge |
