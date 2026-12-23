---
doc_type: island
id: mistwood_isle
name: Mistwood Isle
order: 3
act: 1
beats: [b09, b10]
level_in: 11
level_out: 17
settlements: [fernhollow, high_ceiba]
dungeon: temple_of_two_hands
boss: boss_rootbound_idol
core: core_mistwood
side_quests: [sq_dino_sitting_duty, sq_tangled_aqueduct]
music: mus_mistwood
portrait_backdrop: Kate.jpeg
---
# Mistwood Isle

## 1. Overview

The first island with no harbor lights. Mistwood is all height and green: cloud on the peaks, waterfalls, and stone stairs that go up into trees and do not come down again. The ruins hum, because their cables still carry sunlight.

The mood is wonder. This is where the player meets Kate, the first true history of the world and the words that decide the ending: *Given, it opens. Taken, it sleeps.* It is the last island before the story has a villain with a name, and it should be the most fun.

**The feeling to aim for:** finding something enormous in the woods and being told it is friendly.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | the mural of an offered light in the sea cave; siphons on two islands | the Sun-Key legend, needed by Jen in b12 and b22 |
| battle | swapping members from b06 | two teams at once; enemies that regrow unless hit by their weakness |
| exploring | `canopy_vault`, `heavy_haul`, `scent_trail` | `friend_to_everyone`, Kate's way past things others would fight |
| ship | the paddle engine | `ship_reef_keel`, which opens Crownhaven |
| people | two First Voices | the First Voice of `keeper_amaro` |
| party | six | Kate joins in b09 |

## 3. Geography and maps

Three green peaks stand in a row with a saddle between each. Fernhollow sits in the lower saddle, above a narrow black-sand landing. High Ceiba is on the upper saddle, a day's climb by foot or ten minutes by basket lift once it works. Between them, half swallowed by the forest, is the Temple of Two Hands. From its top step Mount Ignis is a smudge on the horizon.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_mistwood_landing | Black Sand Landing | field | 35x20 | map_mistwood_trail | where the *Windrunner* anchors |
| map_mistwood_trail | Fern Trail | field | 45x60 | map_mistwood_landing, map_fernhollow, map_temple_steps | switchbacks, rope bridges, the hollow tree |
| map_mossy_valley | The Mossy Valley | field | 40x40 | map_fernhollow, map_berry_grove | hidden sanctuary of real baby dinosaurs; closed until sq_dino_sitting_duty |
| map_berry_grove | Berry Grove | field | 20x20 | map_mossy_valley | reward area |
| map_cloud_stair | The Cloud Stair | field | 30x60 | map_temple_steps, map_high_ceiba, map_fernhollow (by basket lift, from b10) | steep stair in mist; basket lift to Fernhollow from b10 |
| map_temple_steps | Temple: Forecourt | dungeon | 40x25 | map_mistwood_trail, map_cloud_stair, map_temple_hall | statues Kate has named |
| map_temple_hall | Temple: Hall of Traps | dungeon | 35x35 | map_temple_steps, map_temple_left_hand, map_temple_right_hand | where Kate is found |
| map_temple_left_hand | Temple: Left Hand | dungeon | 35x40 | map_temple_hall, map_temple_mural | water and vines |
| map_temple_right_hand | Temple: Right Hand | dungeon | 35x40 | map_temple_hall, map_temple_mural | light and stone |
| map_temple_mural | Temple: Mural Room | dungeon | 24x18 | map_temple_left_hand, map_temple_right_hand, map_temple_well | the Sun-Key mural, save point |
| map_temple_well | Temple: The Tide-Well | boss room | 26x22 | map_temple_mural | Amber Core, siphon, boss |

## 4. Look and sound

**Look.** Kate's portrait shows it: broad mossy steps, carved blocks with small cyan lights set into them, cables hung like vines, orchids, a waterfall by a stepped tower and the volcano far across the water. Machines and plants have grown together so long that neither would work alone.

| use | hex |
|---|---|
| deep jungle | #1F5B3A |
| fern | #5FAE4E |
| moss | #9BBF4A |
| wet stone | #7A7F73 |
| mist | #D8E8E2 |
| amber glow | #FFB03B |
| cable cyan | #56E0E0 |
| orchid | #C86BC9 |

**Weather.** Mist until the player reaches the temple, then shafts of sun. Rain falls for a minute at a time.

**Sound.** `mus_mistwood` is flute, shaker, log drum and frogs that keep time. `mus_temple` is one long held chord with drops of marimba. `mus_theme_kate` arrives with a kazoo.

**A care note for artists.** The original design calls the temples Taíno-inspired. Taíno and Kalinago communities are living peoples. Use the general forms of island stonework and plant life and draw new carvings for the invented Tidewrights. Do not copy real sacred objects or symbols. The people of High Ceiba are drawn as a modern community, not as a lost one.

## 5. History and culture

The Tidewrights worked here longest and left the most behind. Their descendants kept the upper village and the duty of looking after the temple. Fernhollow began as a camp for people who came to study the plants and never left.

Amber from Mistwood remembers living things (canon 1.8). Local people hold a piece to the light when they miss somebody. Kate holds hers up because of dinosaurs.

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| creeping | b09 | cables spark; beetles carry charge; birds silent in the middle of the island; a few people Quieted |
| peak | b10 | the temple's vines move against the light, not toward it |
| cured | b10 end | frogs, all of them, at once |
| lent | b10 to b16 | healthy; the basket lift works |
| the Draw | b17 to b29 | see section 13 |
| free | b30 | a new fern has grown through the hall and nobody will let it be cut |

## 7. Main story beats

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b09 | map_fernhollow, map_temple_steps, map_temple_hall | Fernhollow is worried about sparks and about Kate. She is in the Hall of Traps sharing a mango with a baby velociraptor. Papa Joss lets her go on two conditions. | trap tiles, Dino Call |
| b10 | map_temple_left_hand to map_temple_well, map_high_ceiba, map_mistwood_trail | Two teams open the temple. Kate reads the mural aloud. She greets the Amber Core with a hug and it wakes. Keeper Amaro lends it. On the trail down, Corin leaves a note in the hollow tree, goes back and tears it up. | leading two teams |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_dino_sitting_duty | fernhollow | b10 | b18 | kate | raptor_whistle |
| sq_tangled_aqueduct | high_ceiba | b12, a return visit | b18 | ellie, levi, jen | emerald_seed |

Steps are in `villages/fernhollow.md` and `villages/high_ceiba.md`.

## 9. Dungeon: the Temple of Two Hands

**Site id:** `temple_of_two_hands`. **Length:** 35 minutes. **Idea it teaches:** neither half can do it alone.

| room | map_id | content |
|---|---|---|
| 1. Forecourt | map_temple_steps | Two statues with open palms. Heavy fallen stone cleared by Sophie. |
| 2. Hall of Traps | map_temple_hall | Pressure tiles fire harmless but rude puffs of dust that send the player back to the door. Kate's muddy footprints show the safe path. |
| 3. Left Hand | map_temple_left_hand | Team one. Water wheels raise and lower lily pads. Each wheel turned here lights a crystal in the Right Hand. |
| 4. Right Hand | map_temple_right_hand | Team two. Mirrors carry light to seed pods, which open into bridges in the Left Hand. The player switches teams at any time with the menu button. Three exchanges, each needing the other side to go first. |
| 5. Mural Room | map_temple_mural | The teams meet. Save point. Two hands hold the two halves of a golden sun: a Needle that finds and a Face that shelters. |
| 6. The Tide-Well | map_temple_well | Third siphon. The Idol was a gardener-statue and still wears a sunhat of leaves. |

**Rule for the two teams.** The player splits seven members into four and three. Ellie must be on one team and Kate on the other. Each team can win its own encounters, and enemies there are set two levels lower.

**Hint handled fairly.** Caelen's shield glows in the mural room. Tessa says it must be the core next door, and moves on.

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_vine_golem | Vine-Golem | 12 | tank | 255 | 35 | 20 | 24 | 13 | 13 | physical | fire | water | Regrow: heals 10% each turn unless hit by fire or wind | it_golden_mango 10% | 84 | 68 |
| en_static_beetle | Static-Charged Beetle | 12 | swarm | 80 | 23 | 20 | 8 | 8 | 21 | static | nature | static | Discharge: hits all for power 60 when defeated by a physical attack | it_aloe_salve 15% | 34 | 27 |
| en_dart_frog | Dart-Frog Mimic | 13 | caster | 138 | 25 | 43 | 12 | 19 | 19 | nature | wind | nature | Lullaby: 30% sleep | it_wake_up_bell 20% | 78 | 60 |
| en_cable_snake | Cable Snake | 14 | swift | 130 | 34 | 23 | 11 | 12 | 28 | static | water | static | Coil: 25% stun | it_reef_tonic 10% | 89 | 66 |
| en_stone_attendant | Stone Attendant | 15 | grunt | 199 | 40 | 24 | 17 | 16 | 22 | physical | light | physical | Polite Shove: moves the target to last in the ATB queue | it_driftglass 12% | 101 | 73 |
| boss_rootbound_idol | Rootbound Idol | 16 | boss | 1890 | 59 | 42 | 40 | 32 | 28 | nature | fire | nature | see phases | it_pearl_dew, 100% once | 1760 | 911 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_mw_01 | map_mistwood_trail | en_static_beetle x4 | 3 | |
| enc_mw_02 | map_mistwood_trail | en_vine_golem x1, en_dart_frog x2 | 3 | |
| enc_mw_03 | map_temple_steps | en_dart_frog x2, en_static_beetle x2 | 2 | |
| enc_mw_04 | map_temple_left_hand | en_cable_snake x2, en_vine_golem x1 | 3 | team one |
| enc_mw_05 | map_temple_right_hand | en_stone_attendant x2 | 3 | team two |
| enc_mw_06 | map_cloud_stair | en_stone_attendant x1, en_cable_snake x2 | 3 | |

### Boss: Rootbound Idol

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 55% | Two root arms, left and right. Defeating one makes the other regrow it in 3 turns. Both must fall in the same window. | spread damage |
| 2 | 55% to 0% | Wraps itself in vines that heal 5% a turn. Fire or wind strips them. Every fourth turn it raises an open palm: attacking then triggers a power 150 counter; waiting makes it lower its guard for a full turn. | `amber_spark`, and patience |

Holding back when it offers an open hand is the temple's lesson in battle form.

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_mw_01 | map_mistwood_trail | it_golden_mango x2 | rope-bridge ledge, Tessa |
| ch_mw_02 | map_temple_steps | 350 marks | Kate asks a statue nicely |
| ch_mw_03 | map_temple_left_hand | ruin_crushers | under the third water wheel, Sophie |
| ch_mw_04 | map_temple_right_hand | barkhide_harness | behind a mirror |
| ch_mw_06 | map_temple_steps | gullrest_cutters | wedged in the hollow back of a statue; Corin recognizes the maker |
| ch_mw_05 | map_berry_grove | it_storm_broth x2 | after sq_dino_sitting_duty |

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| b08 onward | paddle engine, open sea |
| b10 | the Amber Core hardens the hull into the reef keel; the reefs around Crownhaven can be crossed |

## 13. Return visits and epilogue

| when | state of the island |
|---|---|
| b11 to b16 | Healthy. The Tangled Aqueduct opens after b12. |
| b17 | Mist does not lift until noon. Keeper Amaro asks one question, whether anyone has been hurt, and says he would lend it again. |
| b18 to b29 | Closed once `point_of_no_return` is set. Stilled in b22. The frogs go on singing. |
| b30 | Papa Joss hears a story he did not already know. |

## 14. Invented for this document

The geography, both teams' puzzles, the Mossy Valley map, the statues, the enemies Dart-Frog Mimic, Cable Snake and Stone Attendant, all map names and the art care note. Emerald peaks, stone temples with solar cables, vine-golems, charged beetles and the raptor valley are from the original design. The temple, mural and boss are from the canon.
