# THE FRONTIER — Assets

Prepared 2026-12-29. **In use so far**: the grass, dirt and cave_floor materials, the evening sky and the smoke and glow effect textures, all for the look of the world; the smoke and lightning textures for the skills; the Crystal Golem; the 11 material models; the item icons, in the inventory and the shops; and all sounds and music. The rest waits for features still in [roadmap.md → Planned](roadmap.md#planned-not-started). Everything is free for commercial use without credit (CC0) or made by us.

Rule: only add files whose licence is stated on the author's own page, prefer CC0, and list them here.

## Made by us

| Files | How to rebuild |
|---|---|
| `assets/enemies/crystal_golem.glb`: Crystal Caves boss, 2.6 m tall, faces +Z. Animations: Idle, Walk, Punch, Slam, Roar, Hit, Death | `Blender --background --factory-startup --python assets/source/make_models.py -- golem` |
| `assets/enemies/wolf.glb`, `alpha_wolf.glb`: face +Z. Animations: Idle, Walk, Attack (bites at 0.6 s), Hit, Death. Import with "generate LODs" off | In `assets/source/wolf/`: `Blender -b --factory-startup --python fur.py`, then `... --python rig.py -- ../../enemies/wolf.glb`. For the Alpha Wolf: `fur.py -- alpha`, then `rig.py -- ../../enemies/alpha_wolf.glb alpha`. The body is measured on a photo; its numbers are the tables in `body.py` |
| `assets/enemies/`: `boar`, `slime`, `shroom`, `spider`, `bear`, `treant`, `bat`, `beetle` and the cave kinds `crystal_slime`, `cave_bat`, `crystal_beetle`, `cave_spider`, `crystal_bear` (`.glb`): face +Z. Animations: Idle, Walk, Attack (the blow lands at 0.6 s), Hit, Death. Import with "generate LODs" off | In `assets/source/creatures/`: `Blender -b --factory-startup --python boar.py -- ../../enemies/boar.glb`. A cave kind is its forest relative's file plus its name: `... --python slime.py -- ../../enemies/crystal_slime.glb crystal_slime`. Shared tools are in `kit.py`. Each script prints its `STRIDE`, which belongs in `KINDS` in `creature_model.gd` |
| `assets/props/drops/*.glb`: 11 monster materials, 3 potions, 2 swords, gold | same script with `items` |
| `assets/icons/items/*.png` (384 px): the 17 above, `beginner_knife`, `beginner_sword`, `beginner_club`, and 18 weapons, of which the game has the common and rare ones so far: `sword_`, `dagger_`, `axe_`, `bow_`, `staff_` + `common`, `rare`, `epic`, `legendary` (the common and rare swords are `rusty_sword` and `reinforced_sword`). One studio, `studio.py`, gives all the same light, outline and halo | `Blender -b --factory-startup --python assets/source/items/<swords, axes_bows, staves_potions or materials>.py -- [names]` |
| `assets/enemies/`: the coast's `sand_crab`, `hermit`, `drift_jelly`, `pelican`, `reef_turtle`, `angler`, `walrus` and the boss `kraken` (`.glb`), as above. The kraken has Punch, Slam, Wave and Roar instead of Attack | In `assets/source/creatures/`, as above; `hermit.py` uses `sand_crab.py` |
| The coast's 8 materials, icons and drop models | `Blender -b --factory-startup --python assets/source/items/coast_materials.py` and `... assets/source/make_coast_drops.py`, both `-- [names]` |
| `assets/icons/ui/*.svg` (white, coloured by the theme) | `python3 assets/source/make_icons.py` |
| `assets/icons/skills/*.png` (256 px): one for each of the 44 skills and 13 passives, with our own weapon icons in them; `assets/vfx/noise.png`, which the skills' effects read | `python3 assets/source/make_skill_art.py [names]` (needs numpy and pillow) |
| `assets/environments/forest/*.glb`: 2 pines, 3 leafy trees (also the pink and white ones in town), 3 rocks. Import them with "generate LODs" off, or the whole forest is simplified | `Blender --background --factory-startup --python assets/source/make_forest.py` |
| `assets/characters/hero/body.glb`: the bare hero in linen, skin in seven parts, `face_0` to `face_7` and hairstyles `hair_0` to `hair_7`, each in the pieces `_top` (crown), `_low` (sides and all that hangs) and `_fringe`; weapons, named after their item (`beginner_knife`, `beginner_sword`, `beginner_club`, `rusty_sword`, `reinforced_sword`, `staff_common`, `dagger_common`, `axe_common`, `bow_common` and the same four as `_rare`; `greatsword_`, `tidestaff_`, `stormstaff_`, `katar_`, `hammer_` and `crossbow_` + `common` and `rare`, made with their icons by `assets/source/heroes/arms.py`); `beginner_1.glb`: plain shoes; `<job>_<class>.glb` (knight, mage, rogue, barbarian, archer; 1 to 3): one mesh per slot (`worn_head`, `worn_chest`, `worn_hands`, `worn_legs`, `worn_feet`, `worn_back`, `worn_main`, `worn_off`). A mesh's `hides` says which parts of the body it covers: a hat hides `hair_top`, a hood or helmet also `hair_low`. `clips.glb`: the one skeleton all of them hang on and its clips: KayKit's turned onto it, with the movement of capes, robes and scarves written in, and our own `Idle_Staff`, `Idle_Bow`, `Bow_Shoot`, `Bow_Fan` and `Bow_Up`; hang the meshes under its `Skeleton3D`. `scripts/characters/character_model.gd` joins what is worn into one mesh per outfit and draws it with `shaders/hero.gdshader`: the vertex colours' alpha says what a surface is made of (codes in `tailor.py`), and skin, hair and eyes are tinted to the choices in `scripts/characters/look.gd`. 2.5 heads tall: everything is drawn on a body of 3.3 heads and given its final build by `grown` in `tailor.py`. Made for a scale of 0.85, facing +Z. Import with "generate LODs" off | In `assets/source/heroes/`: `Blender -b --factory-startup --python body.py`, then `knight.py` and the others, and `bones.py` for the clips (a new clip is a line in its list); `tailor.py` holds the tools and how to use them |
| `assets/environments/caves/*.glb`: 4 pillars, 2 heaps of rubble, 3 pieces of cave wall, 3 crystals, the lair's standing stone. Import them with "generate LODs" off | `Blender --background --factory-startup --python assets/source/make_caves.py` |
| `assets/environments/coast/*.glb`: 3 palms, 3 boulders, 3 cliffs, 3 corals, two halves of a wreck, a ship's rib, crates, rowboat, anchor, signpost, tent, fence and 5 small finds. Two meshes at most: `tint` takes a colour per instance, `paint` has its own. Import them with "generate LODs" off | `Blender --background --factory-startup --python assets/source/make_coast.py` (`-- palm_a rib` for some) |
| `assets/environments/coast/`: `lighthouse`, `stilt_hut`, `boardwalk`, `jetty_end`, `reeds`, `lilies`, `hydrangea`, `sea_arch`, `net_rack` (Greenwater Coast) | `Blender -b --factory-startup --python assets/source/make_green_coast.py [-- name ...]` |
| `assets/environments/town/*.glb`: lamp post, wall lantern, bench, barrels, crates, flower trough, 3 pots, hay cart, signpost, market stall, fountain, kerbstone, booth (a player's stall). Painted with vertex colours. Import them with "generate LODs" off | `Blender --background --factory-startup --python assets/source/make_town.py` |
| `assets/materials/blotches.png`: soft blotches that every town surface reads (`shaders/masonry.gdshaderinc`) | `python3 assets/source/make_noise.py` (needs numpy and pillow) |
| `audio/sfx/level_up.ogg`, `blast.ogg`, `blast_great.ogg` (explosions of the skills), `audio/ambience/fountain.ogg` | `python3 assets/source/make_sounds.py` (needs `pip install numpy soundfile`) |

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
| crab_claw | Sand Crab, Barrel Hermit |
| jelly_drop | Drift Jelly |
| sea_feather | Greedy Pelican |
| coral_branch | Reef Turtle |
| glow_lure | Lantern Angler |
| walrus_tusk | Old Walrus |
| pearl | Every monster of the coast |
| tide_heart | Kraken |

## Downloaded (all CC0)

| Files | Source |
|---|---|
| `assets/vfx/*.png` (29 effect textures; brightness turned into transparency, 256 px) | [Particle Pack, Kenney](https://opengameart.org/content/particle-pack-80-sprites) |
| `assets/materials/*` (grass, forest_floor, dirt, rock, cave_floor, cobble; colour, normal and roughness, 512 px) | [Poly Haven](https://polyhaven.com/license): leafy_grass, forest_floor, dirt_floor, mossy_rock, rock_ground_02, cobblestone_floor_04 |
| `assets/materials/sand_*` | [Poly Haven: aerial_beach_01](https://polyhaven.com/a/aerial_beach_01) |
| `assets/environments/evening_sky.hdr` | Poly Haven: evening_road_01_puresky |
| `assets/props/weapons/*` (arrow, smoke bomb) | [KayKit Adventurers, Kay Lousberg](https://github.com/KayKit-Game-Assets/KayKit-Character-Pack-Adventures-1.0) |
| `audio/music/town.ogg` | [Town Theme RPG](https://opengameart.org/content/town-theme-rpg) |
| `audio/music/forest.ogg` | [Dark Forest Theme](https://opengameart.org/content/dark-forest-theme) |
| `audio/music/caves.ogg` | [Crystal Cave (song18)](https://opengameart.org/content/crystal-cave-song18) |
| `audio/music/coast.ogg` | "Exploration6 - Tropical Island" from [JRPG Pack 1 Exploration, Juhani Junkala](https://opengameart.org/content/jrpg-pack-1-exploration), once as written and once with the drums filtered out |
| `audio/ambience/coast.ogg`, `audio/sfx/wave.ogg` | [Beach Ocean Waves](https://opengameart.org/content/beach-ocean-waves), [Solo Seagull Sound Effects](https://opengameart.org/content/solo-seagull-sound-effects), and surf noise of our own |
| The coast's 18 other sounds (`crab_`, `jelly_`, `hermit_`, `pelican_`, `turtle_`, `angler_`, `walrus_`, `kraken_`, `geyser`) | The packs of the next row, [40 CC0 Water, Splash and Slime SFX](https://opengameart.org/content/40-cc0-water-splash-slime-sfx) and Solo Seagull Sound Effects |
| `audio/music/boss.ogg` | [Boss Battle Music, Juhani Junkala](https://opengameart.org/content/boss-battle-music) |
| `audio/music/victory.ogg` | [Victory Fanfare Short](https://opengameart.org/content/victory-fanfare-short) |
| `audio/ambience/forest.ogg` | [Forest Ambience](https://opengameart.org/content/forest-ambience) |
| `audio/ambience/caves.ogg` | [Dripping Water Loop](https://opengameart.org/content/dripping-water-loop) |
| `audio/sfx/*` (all others but `level_up` and `blast*`) | [50 RPG Sound Effects](https://opengameart.org/content/50-rpg-sound-effects) and [Interface Sounds](https://opengameart.org/content/interface-sounds), both Kenney; [RPG Sound Pack](https://opengameart.org/content/rpg-sound-pack); [80 CC0 RPG SFX](https://opengameart.org/content/80-cc0-rpg-sfx); [80 CC0 Creature SFX](https://opengameart.org/content/80-cc0-creature-sfx) and [#2](https://opengameart.org/content/80-cc0-creture-sfx-2); [100 CC0 SFX](https://opengameart.org/content/100-cc0-sfx) |

Sound effects are mono with the same peak level; music is evened out to about -18 LUFS. The sounds were picked by name and measured, **not listened to**: a person should play them all once. The town, forest and caves tracks fade at their ends, so there is a short dip when they repeat; the boss track and the fountain loop without one.

## Fonts (Open Font License, free for commercial use; the licence files lie beside them)

| File | Use |
|---|---|
| `assets/fonts/Itim-Regular.ttf` ([Google Fonts](https://fonts.google.com/specimen/Itim)) | All text, through the theme; has Thai letters |
| `assets/fonts/CinzelDecorative-Black.ttf` ([Google Fonts](https://fonts.google.com/specimen/Cinzel+Decorative)) | The title on the start screen and in the launcher; no Thai letters |

The launcher has copies of both in `launcher/assets/fonts/`.

## Visual quality

Reference: a [clip](https://www.facebook.com/reel/4680556958892780) that turns a flat snow game into a rich one by naming twelve techniques one at a time. Our look stays cute and low-poly, so we take the techniques, not the realism. [Before and after](reference/quality_before_after.jpg), from the game itself.

| Technique | THE FRONTIER |
|---|---|
| Ambient occlusion, soft shadows | Already on |
| Procedural noise | **Done**: slow colour drift on the ground, blotches on the trees, uneven edges on trails and clearings |
| Normal maps, roughness maps | **Done** on the ground (`shaders/ground.gdshader`); softer in the caves so monsters and tags stand out |
| HDRI sky | **Done**: colours the light. The sky itself is never seen from our camera. Its brightness is `energy_multiplier` on the sky material; `ambient_light_energy` has no effect with it |
| Color grade | **Done**: slightly more contrast and saturation |
| Particles | **Done**: dust when running, floating motes (gold outside, blue in the caves) |
| Volumetric light | Not outdoors: in the trial it washed the picture out. **Done** in the caves as beams of light (`shaders/light_shaft.gdshader`), beside the trails and away from the fights |
| Planar reflection | Only for the pond and the fountain, later |
| Subsurface scattering | Later, for slimes and crystals |
| Motion blur | No: blurs the monster warnings players must read |

Cost at 1920×1080 on the development Mac, in ms per frame: town 9.4 → 9.9, gate 11.3 → 11.8, camp 10.6 → 11.2, zoomed out 12.5 → 13.3, caves 8.4 → 9.4. With smooth edges and forest plants, drawing only what is near the view: town 10.4, gate 11.3, camp 11.5, zoomed out 14.3, caves 10.9. With the modelled caves: 9.5 to 11.8 over six spots there. With the new town, interface shown, same spots before → after: square 12.1 → 13.3, gate 12.5 → 12.5, west 13.7 → 14.2, by the shops (one fades to show the hero) 14.8 → 15.7, tavern 15.4 → 16.0. With the modelled leafy trees, before → after: forest camp 12.2 → 12.7, forest road 12.9 → 13.3, deep forest 13.0 → 13.7, south 15.7 → 16.0, tavern 16.1 → 16.1. To pay for it, still pieces are joined (`scripts/world/mesh_merger.gd`), the minimap's trees are one mesh, and corner shading (SSAO) is at its lowest quality, which looks the same. Not measured on a slower computer.

## Still to prepare

| Item | Needs |
|---|---|
| Title logo, store pictures | The icon is done (`icon.png`); prompts for the opening pictures are in [opening_art.md](opening_art.md) |
| Credits screen | Not required by CC0, but fair to the authors |
| Signing | The build itself works ([launcher.md](launcher.md)); signing costs money on macOS and Windows |
