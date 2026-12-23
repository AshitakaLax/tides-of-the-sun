---
doc_type: island
id: starlight_shoals
name: Starlight Shoals
order: 5
act: 2
beats: [b14, b15, b16]
level_in: 24
level_out: 31
settlements: [driftlight, skein]
dungeon: prism_deep
boss: boss_gloam_ray
core: core_starlight
side_quests: [sq_messages_in_neon_bottles, sq_zip_line_showdown]
music: mus_starlight
portrait_backdrop: none
---
# Starlight Shoals

## 1. Overview

There is almost no land here. There is a sheet of warm clear water, a hand deep in places, with villages floating on it and stars in it at night. It is the most beautiful place in the game and the crew arrives at its happiest.

Then the lanterns turn red. The Shoals carry the turning point of the whole story, so everything before it should be gentle, bright and unhurried. The player should want to stay.

**The feeling to aim for:** the last good evening of a holiday.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | Corin's secret in b13, Dario's story in b14, the relay from b12 | the betrayal, the Draw, Varek's plan, the loss of the relay |
| battle | everything the party knows | Null Decree and `bound`, met first in a battle that cannot be lost |
| exploring | `canopy_vault` | zip-lines between towers; the diving bell |
| ship | the storm prow | `ship_glider_sails` for bonus cays; after b16, only one core at a time |
| people | four First Voices | the fifth, `isaura`; the islands' answers in b17 |
| party | nine | Corin leaves; eight remain |

## 3. Geography and maps

Thirty kilometers of sandbank, coral head and tidal lagoon. Nothing stands higher than a person except the relay towers, which are tall masts sunk into the coral and joined by zip-lines. Driftlight, the larger village, is moored in the central lagoon. Skein hangs around the northern towers. In the middle of the lagoon the bottom falls away into a round blue shaft: Prism Deep.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_shoals_flats | The Star Flats | field | 60x40 | map_driftlight, map_shoals_towers, map_glass_grotto | ankle-deep water that mirrors the sky |
| map_shoals_towers | Tower Row | field | 80x25 | map_shoals_flats, map_skein | six towers and their zip-lines |
| map_glass_grotto | The Glass Grotto | dungeon | 35x30 | map_shoals_flats | half-submerged cave full of bottles; site of sq_messages_in_neon_bottles |
| map_prism_shelf | Prism Deep: The Shelf | dungeon | 40x25 | map_driftlight (by diving bell), map_prism_wall | coral terraces, first air pocket |
| map_prism_wall | Prism Deep: The Wall | dungeon | 25x60 | map_prism_shelf, map_prism_hall | the long drop with beams of colored light |
| map_prism_hall | Prism Deep: Drowned Hall | dungeon | 45x35 | map_prism_wall, map_prism_well | Tidewright hall, air, save point |
| map_prism_well | Prism Deep: The Tide-Well | boss room | 30x24 | map_prism_hall | Pearl Core, siphon, boss |

## 4. Look and sound

**Look.** No portrait shows this island, so it is described in full. By day: white sand under pale turquoise water, driftwood platforms, sailcloth roofs in faded pinks and yellows. By night: the plankton glows wherever anything moves, so footsteps leave light. Paper lanterns hang on every line.

| use | hex |
|---|---|
| shallow lagoon | #8FE6DC |
| lagoon | #38B2C4 |
| deep shaft | #143B6B |
| sand | #FBF1D9 |
| driftwood | #A88F74 |
| lantern gold | #FFD37A |
| starlight violet | #A9A2F0 |
| Varek red | #D42A3C |

**Weather.** Still and clear. Heat lightning far to the south.

**Sound.** `mus_starlight` is music box, soft steel pan and a cello. `mus_prism_deep` is the same tune with everything muffled. `mus_lantern_night` begins as a waltz and is cut off in the middle of a bar in b16. It is not completed until b30.

## 5. History and culture

The first people here were wreck survivors who tied their rafts together and then could not think of a reason to untie them. Everybody's family story begins with being pulled out of the water. They light lanterns every year for whoever has not been pulled out yet.

It is no accident that Varek chooses to make his offer here. These are his own people in every way but the lesson they drew.

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| creeping | b15 | the glow is patchy; footsteps on the south side leave no light; outer rafts Quieted |
| peak | b15 | the color beams in Prism Deep go out one by one |
| cured | b15 end | the whole lagoon lights at once, visible from both villages |
| the red night | b16 | lanterns turn red; the sea goes flat |
| the Draw | b17 to b29 | see section 13; it starts here first because Varek does |
| free | b30 | lanterns in every color but red |

## 7. Main story beats

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b14 | the *Windrunner* | Five days of voyage. The Shoals appear at dusk on the fifth. | camp talks |
| b15 | map_driftlight, all Prism maps | The diving bell goes down. The Pearl Core wakes. Isaura lends it. Caelen hands Corin the relay watch. | diving bell, air pockets |
| b16 | map_driftlight, map_driftlight_long_dock | Lantern Night. The *Iron Vow*. Varek's offer, a short battle, Corin's choice. | surviving Null Decree |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_messages_in_neon_bottles | driftlight | b15 | b18 | champ | starlight_lantern |
| sq_zip_line_showdown | skein | b15 | b18 | tessa, ellie | festival_ribbon |

Steps are in `villages/driftlight.md` and `villages/skein.md`.

## 9. Dungeon: Prism Deep

**Site id:** `prism_deep`. **Length:** 35 minutes. **Idea it teaches:** go down together, come up together.

The active four ride a brass diving bell on a cable. The other members work the winch above and can be heard through the speaking tube, so the whole crew takes part.

| room | map_id | content |
|---|---|---|
| 1. The Shelf | map_prism_shelf | Outside the bell the party has 60 seconds of air, refilled at any bubble vent. Vents are never more than 25 seconds apart. Running out returns the player to the last vent with no other loss. |
| 2. The Wall | map_prism_wall | The bell descends through beams of colored light. Turning three prisms makes white light, which opens the hall. Corin and Caelen argue cheerfully about the winch overhead. |
| 3. Drowned Hall | map_prism_hall | Dry air, save point. A long row of stone seats faces an empty one. Tidewright rule: nobody sat in it. |
| 4. The Tide-Well | map_prism_well | Fifth and last siphon. The guardian swims outside the glass and strikes through it. |

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_mirage_jelly | Mirage Jellyfish | 25 | caster | 279 | 42 | 75 | 22 | 34 | 29 | light | wind | water | Mirage: makes two false copies; hitting a copy wastes the turn | it_driftglass 15% | 266 | 150 |
| en_prism_shark | Prism Shark | 26 | swift | 256 | 56 | 39 | 20 | 20 | 42 | water | nature | light | Refract: next light spell cast at it is returned | it_golden_mango 15% | 287 | 159 |
| en_storm_elemental | Storm Elemental | 27 | grunt | 382 | 65 | 40 | 29 | 26 | 32 | wind | physical | wind | Thunderclap: 30% stun on all | it_storm_broth 6% | 309 | 168 |
| en_coral_golem | Coral Golem | 28 | tank | 639 | 70 | 41 | 51 | 27 | 23 | physical | light | water | Brittle Hug: 40% slow | it_reef_tonic 15% | 414 | 222 |
| en_gloam_fry | Gloam Fry | 28 | swarm | 200 | 47 | 41 | 18 | 16 | 37 | static | light | static | Dim: 25% blind | it_aloe_salve 20% | 166 | 89 |
| boss_gloam_ray | Gloam Ray | 30 | boss | 3570 | 99 | 75 | 70 | 58 | 44 | static | light | water | see phases | it_pearl_dew, 100% once | 5820 | 2160 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_ss_01 | map_shoals_flats | en_mirage_jelly x2, en_prism_shark x1 | 4 | |
| enc_ss_02 | map_shoals_towers | en_storm_elemental x2 | 3 | |
| enc_ss_03 | map_glass_grotto | en_mirage_jelly x2, en_coral_golem x1 | 2 | side quest only |
| enc_ss_04 | map_prism_shelf | en_prism_shark x2, en_gloam_fry x2 | 3 | |
| enc_ss_05 | map_prism_wall | en_gloam_fry x4 | 3 | |
| enc_ss_06 | map_prism_hall | en_coral_golem x1, en_storm_elemental x2 | 4 | |

### Boss: Gloam Ray

A storm elemental in the shape of a great ray, dark except for its edges.

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 60% | Circles outside the glass. Its shadow falls across the member it will strike in 2 turns. | shields ahead of time |
| 2 | 60% to 25% | Puts out the lights: accuracy drops by 40% until any light ability is used. | light abilities |
| 3 | 25% to 0% | Breaks in. A gust hits everyone every turn, but it can no longer move. | all-out attack |

### Scripted battle: first meeting with Varek (`scripted_varek_first_meeting`)

Three rounds on the long dock. Its data is in `characters/varek.md` section 12. Round one, he waits. Round two, Null Decree. Round three, `harpoon_drag` on Caelen, who has stepped in front of someone. Then Varek lowers his weapon and starts talking. The party cannot fall below 1 HP and cannot win. No items are lost.

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_ss_01 | map_shoals_flats | 1200 marks | visible only at night, where no footprints glow |
| ch_ss_02 | map_prism_shelf | it_storm_broth x2 | side vent, Champ |
| ch_ss_03 | map_prism_wall | shooting_star_wand | ledge between the second and third prism, Tessa |
| ch_ss_04 | map_prism_hall | coral_crook | beneath the empty seat; Ellie asks first |
| ch_ss_05 | map_shoals_towers | it_pearl_dew x1 | top of the sixth tower |

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| b14 | the storm prow brings the ship through the outer squalls |
| b15 | the Pearl Core gives glider sails: short hops to the treasure cays in `progression.md` |
| b16 | the relay is stolen; only one core works at a time, so only one ship upgrade can be used at once |
| b17 | the chart opens to every island and to the Obsidian Channel |

## 13. Return visits and epilogue

| when | state of the island |
|---|---|
| b17 | The glow is weak and the nights are dark. Isaura would lend it again. The villages hold a second Lantern Night if sq_zip_line_showdown is played now. |
| b18 to b29 | Closed once `point_of_no_return` is set. Stilled in b22, the first light to go out. |
| b30 | The lanterns go up again, in every color but red, and the waltz is finished. |

## 14. Invented for this document

The geography, founding story, air-pocket rules, the empty seat, the enemies Coral Golem and Gloam Fry and all map names. Crystal lagoons, floating villages, zip-lines, mirage jellyfish, prism sharks and storm elementals are from the original design. The dungeon, boss and betrayal are from the canon.
