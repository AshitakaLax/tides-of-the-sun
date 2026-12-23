---
doc_type: settlement
id: driftlight
name: Driftlight
island: starlight_shoals
kind: floating village
population: 220
beats: [b15, b16]
services: [inn, general_shop, armory, save]
side_quests: [sq_messages_in_neon_bottles]
first_visit_level: 24
music: mus_starlight
---
# Driftlight

## 1. Overview

A village of rafts that has been a village for so long that some rafts have gardens. It is famous for one night a year, when it sends up a lantern for every person anyone is missing. That is the night the crew arrives.

Build it as the warmest town in the game. It has to hold the coldest scene.

## 2. Layout and maps

Thirty rafts tied in a ring around a pool of open water called the Eye. One long dock runs south, pointing at Mount Ignis. The *Windrunner* moors at its end, so whoever watches the ship is a long way from the music.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_driftlight | Driftlight | town | 55x50 | map_shoals_flats, map_driftlight_long_dock, map_lantern_house, map_raft_inn, map_tide_market, map_prism_shelf (by diving bell, from b15) | ring of rafts, the Eye, diving-bell winch |
| map_driftlight_long_dock | The Long Dock | town | 15x60 | map_driftlight | ship mooring; the b16 scene |
| map_lantern_house | The Lantern House | interior | 24x18 | map_driftlight | paper, frames, names on the walls |
| map_raft_inn | The Easy Mooring | interior | 18x14 | map_driftlight | inn; everything swings gently |
| map_tide_market | Tide Market | interior | 20x14 | map_driftlight | two shops under one sail |

## 3. Look and sound

Faded sailcloth roofs, rope rails, painted oars for fences. After dark each step makes a ring of light in the water between the planks.

Uses the island palette. Ambient sound is water under wood, wind chimes made of net weights, and somebody always practicing the waltz.

## 4. Daily life and culture

Nobody asks how you came here. They ask who pulled you out. If somebody falls in the water, whoever is nearest goes in after them without discussion, and afterward they share a towel and a hot drink. It is their whole legal system.

**Lantern Night.** You do not write your own name. You write the name of someone you would like to see come home. Isaura lights the first, and it is always blank, for people nobody knows to miss.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| isaura | Isaura | lantern-mother | map_lantern_house | calm, exact, unexpectedly silly | wind that stays down for one evening |
| npc_fitch | Fitch | bell-diver | map_driftlight | fearless below water, nervous above it | somebody to check his knots |
| npc_coraline_day | Coraline Day | armorer, works in shell | map_tide_market | cheerful, enormous arms | to arm-wrestle Levi; she wins |
| npc_tomkin | Tomkin | innkeeper, 12, minding it for his aunt | map_raft_inn | very professional | nobody to notice he burned the rice |
| npc_nan_pelican | Nan Pelican | oldest resident | map_driftlight | was pulled out of the water at six; tells it well | to do the pulling, just once more |
| npc_the_quartet | The Quartet | musicians, all cousins | map_driftlight | cannot agree on tempo | to finish the waltz together |

## 6. Services

| service | detail |
|---|---|
| inn | The Easy Mooring, 250 marks |
| save | the blank lantern on the Eye |

| item_id | shop | price | from |
|---|---|---|---|
| it_golden_mango | Tide Market | 80 | b15 |
| it_reef_tonic | Tide Market | 150 | b15 |
| it_driftglass | Tide Market | 60 | b15 |
| it_sun_pepper | Tide Market | 120 | b15 |
| it_storm_broth | Tide Market | 320 | b15 |
| lagoon_sunguard | Coraline Day | 2600 | b15 |
| storm_amber | Coraline Day | 2500 | b15 |
| lagoon_orrery | Coraline Day | 2700 | b15 |
| pearlweave | Coraline Day | 2100 | b15 |
| lagoon_plate | Coraline Day | 2400 | b15 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b15 | fading | patchy glow; outer rafts Quieted; half the lanterns still flat |
| b15 end | festival | everything lit; stalls, music, names on paper |
| b16 | red night | lanterns turn red one at a time from the south; the waltz stops mid-bar |
| after b16 | dark | lanterns taken in; every raft tied with a second rope |
| b17 | defiant | ropes doubled; lanterns ready to go up again; Isaura saves one for Corin |
| b30 | free | the waltz is finished |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b15 | the Eye | Caelen relights Isaura's lantern three times in the wind. She lends the core and gives the fifth First Voice. |
| b15 | the Long Dock | "I trust you. You don't have to do anything about it. I just do." Corin is left holding the relay with music behind him. |
| b16 | the rafts | Free walking. Write one name on a lantern. Ellie's choices are Mother and Father, Gran, or nobody yet. |
| b16 | the Long Dock | Red light. Varek alone. The offer is made politely, to everyone, and some villagers do lower their eyes. The battle. Then Corin at the edge of the light. |

**Staging rule for b16.** Nobody restrains Corin, and nobody pushes him. He walks eleven steps to Varek, with the player able to count them. He is still wearing the chain.

## 9. Side quests here

### sq_messages_in_neon_bottles: Messages in Neon Bottles

| field | value |
|---|---|
| giver | npc_nan_pelican |
| opens / closes | b15 / b18 |
| needs in party | champ |
| recommended level | 30 |
| reward | starlight_lantern |
| Hope Gauge | 8 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_driftlight | Nan has seen lights under the sand at low tide. | Nan spoken to |
| 2 | map_glass_grotto | Champ follows three faint scents: marigold, cocoa and tar. Each leads to one glowing bottle. | three bottles |
| 3 | map_brass_quay_docks | Marigold: from a boy who fell asleep on the pier after the *Marigold* sank, to the person he shared a blanket with. It is for Hanna Teague. It is not signed, and she knows whose handwriting it is. | delivered |
| 4 | map_fernhollow | Cocoa: Siro's question for Mattie Plum, fifty years late. She laughs until she has to sit down. The answer is yes. | delivered |
| 5 | map_anchor_inn | Tar: from a young sailor to Dame Orla, his ship's cook, the week before the great storm, saying he has asked his captain for a transfer home. He got it. He is alive, and he is her postman. | delivered |
| 6 | map_driftlight | Tell Nan. | reward given |

**Why it matters.** Three voices, freely given, that waited years to be heard. It carries the largest Hope Gauge reward because it is the finale in small. The first bottle is Corin's. If it is delivered during b17, the crew learns it after losing him.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_dl_01 | map_lantern_house | it_storm_broth x1 | behind the paper racks |
| ch_dl_02 | map_driftlight | 900 marks | under the Eye, during the diving-bell ride |

**On the wall of names.** Among thousands in the Lantern House, one old label reads *Ilse and Mara*, in a careful, upright hand. It means nothing until b18 or b25. Varek has been here before, as a guest.

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| isaura | b15, First Voice | "We light them for people we can't see. That's all a lantern is." |
| npc_nan_pelican | b15 | "Six years old, blue as a plum, and a woman I'd never met says, 'Got you.' Best two words there are." |
| npc_tomkin | inn | "Welcome-to-the-Easy-Mooring-please-ignore-the-smell." |
| npc_coraline_day | after arm-wrestling | "Again? You sure, Prince? I can do left-handed." |
| npc_nan_pelican | after b16 | "He's not drowned, that boy. He's just gone under. There's a difference. I'd know." |

## 12. Ties to other places

- Skein strings the lines, Driftlight hangs the lanterns, and each believes it does the hard part.
- The bottles link it to Brass Quay, Fernhollow and Kingsreach.

## 13. Invented for this document

The village, its customs, the contents of the bottles, the wall label and every resident except Isaura. The lantern festival and the quest are from the original design. The betrayal is from the canon.
