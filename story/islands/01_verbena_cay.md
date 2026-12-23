---
doc_type: island
id: verbena_cay
name: Verbena Cay
order: 1
act: 1
beats: [b01, b02, b03, b04, b05]
level_in: 1
level_out: 5
settlements: [lantern_cove, windmill_rise]
dungeon: verbena_sea_cave
boss: boss_old_clamps
core: core_verbena
side_quests: [sq_runaway_shell_bots, sq_missing_bone_cracker]
music: mus_verbena_cay
portrait_backdrop: Ellie.jpeg
---
# Verbena Cay

## 1. Overview

Verbena Cay is home. It is small enough to walk across in ten minutes, and by the end of the first hour the player should know every path, dog and front door on it. That matters, because the whole story is about getting back here with everyone still themselves.

It teaches the basics one at a time: walking, talking, a first battle with Ellie and two dogs, a fourth party member who protects the others, one simple dungeon and one fair boss. It is also where the player first sees somebody they like go quiet.

**The feeling to aim for:** a warm morning with something slightly wrong in it.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | nothing, this is the start | the first siphon and its maker's mark, matched at Port Brass in b07 |
| battle | nothing | Attack, Ability, Item and Defend; weaknesses; Caelen's automatic cover |
| exploring | nothing | `scent_trail` and `heavy_haul`, used on every later island |
| ship | the family skiff | the Seedlight Core lights the fog path to Port Brass |
| people | nothing | the First Voice of `gran_odile`, used in b26 |
| party | Ellie, Champ and Sophie | Caelen joins in b03 |

## 3. Geography and maps

A green limestone island shaped like a cupped hand, about two kilometers long. The palm of the hand is the bay at Lantern Cove, facing west. Farmland climbs behind it to Windmill Rise. On the north point a white cliff holds the mouth of the sea cave, which glows green after dark. An old stone aqueduct runs from the hill spring down to the village, built by the same hands that made the Tide-Well, though nobody here remembers that.

Maps inside the two settlements are in their own documents.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_verbena_shallows | The Far Reef | field | 40x30 | map_lantern_cove | knee-deep reef flats where the game opens; half the coral is already grey |
| map_verbena_hill_road | Aqueduct Road | field | 30x50 | map_lantern_cove, map_windmill_rise | switchback road under the aqueduct arches; the first optional battles |
| map_verbena_north_path | North Point Path | field | 45x25 | map_lantern_cove, map_cave_landing | sea-grape thickets, one hidden path that Champ can smell; a cliff stops it short of the landing until b05, when villagers hang a rope ladder |
| map_cave_landing | Cave Landing | field | 30x20 | map_lantern_cove (by skiff), map_verbena_north_path (from b05), map_sea_cave_mouth | the old wooden pier that collapses in b03 |
| map_sea_cave_mouth | Sea Cave: The Mouth | dungeon | 30x25 | map_cave_landing, map_sea_cave_gallery | tidal pools, carved arch at the back |
| map_sea_cave_gallery | Sea Cave: Moss Gallery | dungeon | 40x35 | map_sea_cave_mouth, map_sea_cave_well | glowing moss, the light puzzle, save point |
| map_sea_cave_well | Sea Cave: The Tide-Well | boss room | 24x20 | map_sea_cave_gallery | round stone well, core, siphon, boss |

## 4. Look and sound

**Look.** Ellie's portrait shows it: a curved pale beach, red-roofed cottages on stilts, two white windmills on green hills, a cliff with a green-lit cave and one small sailing skiff. Everything is hand-made and a little mended. The only machines are Bastian's garden robots and the lighthouse lamp.

| use | hex |
|---|---|
| shallow water | #3FC1C0 |
| deep water | #1F6F9E |
| sand | #F2DDA8 |
| leaf | #4F9A4A |
| roof tile | #C8603A |
| cave moss glow | #7CF2B4 |
| Static grey | #8A8F98 |
| Static edge | #B63A4B |

**Weather.** Bright trade-wind cumulus by day. In b02 the wind stops, and the windmills with it. After b04 it returns.

**Sound.** `mus_verbena_cay` is a small tune for steel pan, nylon guitar and hand drum in a major key. Its first four notes are the opening of `mus_theme_ellie`, and they come back in b26. `mus_verbena_quiet` is the same tune with the drum removed and every third note missing. `mus_sea_cave` is slow marimba with water drips.

## 5. History and culture

About sixty people live here. Families fish, keep hives, grow pumpkins and mill flour. They mark a birth, a wedding or a safe return by hanging a glass lantern in the bay, so the harbor is full of small lights. A person who goes to sea leaves a lantern burning at home. Two lanterns have burned at Ellie's house for three months, for Maren and Tomas.

The Wellkeeper is an old title that now means whoever sweeps the steps of the cave shrine and leaves flowers there. Gran Odile does it every week. She knows the old sayings that go with it, and that a core wakes for kindness, but not how much of the legend is true. It is in fact the last surviving piece of a duty as old as the wells (canon 1.2).

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| creeping | before b01 | grey coral, dead calm patches, fish missing from the nets |
| ashore | b01 to b04 | a grey tideline across the beach; half the village Quieted; windmills stopped; colors at half strength |
| cured | end of b04 | color returns outward from the cave mouth; everyone Quieted recovers at once |
| lent | b05 to b16 | the well stays warm because the core was lent, not taken; the island is healthy |
| the Draw | b17 to b29 | see section 13 |
| free | b30 | the far reef grows its first new coral |

## 7. Main story beats

Dialogue and exact flags are in `story_canon.md` Part 2. This table says what the place does.

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b01 | map_verbena_shallows | Ellie brushes silt off the coral. The first wave of the Static Tide rolls in. She frees a fallen seabird and her Wild Call wakes. | walk, interact, first battle against two tide-slimes |
| b02 | map_lantern_cove, map_odile_cottage | Gran Odile is stirring an empty pot. The compass swings to the sea cave. The dogs are in the skiff before Ellie is. | talk to several people, use an item |
| b03 | map_cave_landing, map_sea_cave_mouth | The pier gives way under eleven villagers who came to gather glowing moss. Caelen holds the main beam until they are clear. | four-member party, Caelen's cover |
| b04 | map_sea_cave_gallery, map_sea_cave_well | The light puzzle, then the siphon and its guardian. All four touch the core and it wakes. | dungeon, save point, boss |
| b05 | map_lantern_cove | Gran Odile lends the core and gives the First Voice. The skiff can now cross the fog. | the full shop opens, leave the island |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_runaway_shell_bots | windmill_rise | b03 | b18 | ellie, champ | shell_charm |
| sq_missing_bone_cracker | windmill_rise | b03 | b18 | sophie, caelen | ironwood_collar |

Steps are in `villages/windmill_rise.md`.

## 9. Dungeon: the Verbena sea cave

**Site id:** `verbena_sea_cave`. **Length:** 15 to 20 minutes. **Idea it teaches:** light and living things open the way.

| room | map_id | content |
|---|---|---|
| 1. The Mouth | map_sea_cave_mouth | Straight path with two encounters. A log blocks a side pool; Sophie's `heavy_haul` clears it for the first chest. |
| 2. Moss Gallery | map_sea_cave_gallery | Three clumps of moss have gone dark. Ellie touches each one to light it. Lit moss makes snails move, and the snails are the stepping stones across the pool. A fourth clump, off the path and found by Champ, opens the chest alcove. |
| 3. Landing | map_sea_cave_gallery | Save point and healing pool. A mural shows a hand *offering* a light, not holding it. It means nothing yet and is the first statement of the story's one rule. |
| 4. The Tide-Well | map_sea_cave_well | A dark brass collar with red lights is clamped over the well: the first Null Siphon. The boss is the thing guarding it. |

**The maker's mark.** The siphon is stamped with a ship's wheel with an eye struck out. Caelen copies it down. The same mark appears on every siphon in the game.

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_tide_slime | Tide-Slime | 1 | swarm | 20 | 7 | 6 | 2 | 2 | 10 | water | wind | water | Cling: 20% slow | it_mango 15% | 1 | 4 |
| en_stray_crab_bot | Stray Crab-Bot | 2 | tank | 78 | 13 | 7 | 7 | 4 | 7 | physical | water | wind | Pinch: power 120 | it_aloe_salve 10% | 4 | 14 |
| en_wind_imp | Wind-Imp | 3 | swift | 41 | 13 | 8 | 4 | 4 | 14 | wind | physical | wind | Hat Snatch: steals 5 marks and returns them if beaten | it_coconut_water 12% | 6 | 15 |
| en_grey_gull | Grey Gull | 3 | caster | 47 | 10 | 16 | 4 | 7 | 10 | static | nature | none | Dull Cry: 25% blind | it_coconut_water 10% | 6 | 15 |
| boss_old_clamps | Old Clamps | 4 | boss | 460 | 22 | 17 | 13 | 12 | 15 | physical | water | physical | see phases | it_golden_mango, 100% once | 152 | 215 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_vc_01 | map_verbena_shallows | en_tide_slime x2 | 1 | tutorial, cannot be lost |
| enc_vc_02 | map_verbena_north_path | en_tide_slime x2, en_stray_crab_bot x1 | 2 | |
| enc_vc_03 | map_verbena_hill_road | en_wind_imp x2 | 3 | optional |
| enc_vc_04 | map_sea_cave_mouth | en_stray_crab_bot x2 | 2 | |
| enc_vc_05 | map_sea_cave_gallery | en_grey_gull x2, en_tide_slime x2 | 3 | |
| enc_vc_06 | map_sea_cave_gallery | en_wind_imp x1, en_stray_crab_bot x2 | 2 | |

### Boss: Old Clamps

A harbor-dredging crab the size of a cottage, patched for decades by villagers and hijacked by the siphon. The village children used to ride on it. It is a machine doing the wrong job, not a villain, and it wakes up friendly afterward.

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 50% | Alternates claws. The raised claw shows which party member it will hit. | Defend and Caelen's cover |
| 2 | 50% to 0% | Tucks into its shell for 2 turns, taking 75% less damage, then opens with a power 160 slam. | `power_slam` causes guard_break and ends the tuck early |

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_vc_01 | map_verbena_north_path | it_mango x3 | Champ smells the gap in the sea-grapes |
| ch_vc_02 | map_sea_cave_mouth | copper_band | Sophie clears the log |
| ch_vc_03 | map_sea_cave_gallery | it_coconut_water x2 | the fourth moss clump |
| ch_vc_04 | map_sea_cave_gallery | 80 marks | on the main path |
| ch_vc_05 | map_verbena_shallows | it_reef_tonic x1 | shallow reef pocket, needs `sky_thruster_part`; return visit |

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| b05 | The skiff leaves Lantern Cove with the Seedlight Core in a fishing basket at the bow. Its green light parts the fog on the one route to Port Brass. |
| b08 onward | The Windrunner anchors in the bay. She is too big for the pier, so the party rows in. |

## 13. Return visits and epilogue

| when | state of the island |
|---|---|
| b08 to b16 | Healthy. Villagers ask for news. Old Clamps gives children rides. |
| b17 | The wells begin to cool. People tire by noon and the mills turn slowly. Gran Odile hears the whole truth and says she would lend the core again. |
| b18 to b29 | Closed once `point_of_no_return` is set. From the night of b20 its people are Quieted, and in b22 they are Stilled. Its light is the last to go out. |
| b30 | The bay is full of lanterns. The reef has one new branch of bright orange coral. Ellie and Caelen stand on the new, slightly crooked pier. In two of the three endings this is the last image of the game. |

## 14. Invented for this document

Old Clamps' history, the lantern custom, the enemy Grey Gull, all map names, the hill road and the chest contents. The windmills, coves, moss caves, aqueduct, crab-bots, tide-slimes and wind-imps are from the original design.
