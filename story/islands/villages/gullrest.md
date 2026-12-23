---
doc_type: settlement
id: gullrest
name: Gullrest
island: port_brass
kind: salvagers' stilt village
population: 120
beats: [b08]
services: [rest, salvage_shop, shipyard, save]
side_quests: []
first_visit_level: 10
music: mus_gullrest
---
# Gullrest

## 1. Overview

A village built out of ships, by people who take them apart. It is where broken things are kept until somebody can bear to mend them, and one of those things is the *Windrunner*. The visit is short, and it turns Corin from a charming stranger into somebody with a wound.

## 2. Layout and maps

A boardwalk runs down the middle with a hull-house on each side. The slipway and the *Windrunner's* berth are at the far end, as far from town as possible. Corin asked for that.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_gullrest | Gullrest | town | 50x30 | map_port_brass_spit, map_bellamy_yard, map_upside_down | boardwalk, hull-houses, gull roosts |
| map_bellamy_yard | Bellamy's Yard | town | 30x25 | map_gullrest, map_windrunner_berth | slipway, tool wall, half-taken-apart ferry |
| map_windrunner_berth | The Last Berth | town | 30x20 | map_bellamy_yard | the ship under canvas |
| map_upside_down | The Upside-Down | interior | 18x12 | map_gullrest | common house in an overturned hull; food and beds |

## 3. Look and sound

Hulls turned over for roofs, portholes for windows, figureheads as street signs. Everything is sun-bleached grey with one part painted very bright. Hundreds of gulls watch.

| use | hex |
|---|---|
| bleached timber | #B9AE9C |
| tar | #3A3330 |
| rust | #A6522E |
| signal yellow | #F3C13A |

Ambient sound is gulls, hammering and accordion.

## 4. Daily life and culture

The rule of the yard is that no ship is broken up until somebody has said her name aloud and one good thing about her. People come here after bankruptcies, desertions and bad luck, and nobody asks which. It is the kindest place on the island and has the worst reputation.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| mags_bellamy | Mags Bellamy | shipwright | map_bellamy_yard | blunt, patient, talks to hulls | the boy to take his ship back |
| npc_dogwatch | Dogwatch | cook, one leg, former Ironbound recruit who walked away | map_upside_down | calm, sings while cooking | to warn others off without a lecture |
| npc_lettie | Lettie Spindrift | salvage seller, 19 | map_gullrest | treats junk as jewelry | a real customer |
| npc_two_coats | Two-Coats | retired pirate | map_gullrest | boasts, badly | someone to believe the whale story |
| npc_figurehead | Saint Perpetua | wooden figurehead | map_gullrest | silent | Kate talks to her later and swears she answers |

## 6. Services

| service | detail |
|---|---|
| rest | The Upside-Down, pay what you like: any amount from 0 marks |
| save | ship's bell on the boardwalk |
| shipyard | Mags fits each ship upgrade for free. She adds cosmetic sails: 300 marks each, four colors |

| item_id | shop | price | from |
|---|---|---|---|
| it_smoke_shell | Lettie's | 50 | b08 |
| it_driftglass | Lettie's | 60 | b08 |
| it_reef_tonic | Lettie's | 150 | b08 |
| it_cove_stew | The Upside-Down | 90 | b08 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| before b08 | closed | a plank across the boardwalk; "Not today, loves" |
| b08 | open | the party arrives with Corin; canvas comes off the ship |
| b11 | visited | Mags checks the new keel; the berth holds a potted plant |
| b17 | waiting | Mags checks every plank of the ship for the storm, and leaves the potted plant aboard; she keeps a plate for Corin |
| b30 | free | the first new ship in twenty years is on the slipway |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b08 | the boardwalk | Corin jokes all the way down, slower and slower. |
| b08 | the Last Berth | "I wondered when you'd come, love." Mags hands him the canvas rope and waits. He cannot pull it. Ellie takes hold of the rope next to him and does not say anything. They pull it together. |
| b08 | on deck | "Somebody should use her." The Bellmetal Core goes into the engine and the paddles turn. Corin takes the wheel. "Just to the next island." |
| b08 | the pier, night | A man with a covered lantern, and a coin. The player hears only, "Same as always, then." |

## 9. Side quests here

None start here. Dogwatch gives an optional conversation from b12 onward: he once signed on with a hard captain because the promise of never having to choose again sounded like rest. After b12 he can say the captain's name. Players who hear it understand Corin sooner.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_gr_01 | map_bellamy_yard | it_reef_tonic x1 | inside the half-broken ferry |
| ch_gr_02 | map_gullrest | bell_anklet | in the gull roost, `canopy_vault` |

**Small secret.** Height marks are cut in the *Windrunner's* mast, D and C, with dates. The C marks stop two years ago.

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| mags_bellamy | b08 | "Twice a week I pump her out. Not for you. For her. Well, a bit for you." |
| npc_dogwatch | b12 on | "He's not lying, the Admiral. That's the trouble. It *is* quiet." |
| npc_two_coats | any | "Big as a cathedral, that whale! Bigger! And it *apologized!*" |
| npc_lettie | shop | "Finest brass doorknob on the spit. No door. That's extra." |

## 12. Ties to other places

- Every wreck in the archipelago ends up here, including parts of the *Marigold*, which Mags keeps covered.
- Dogwatch's story prepares the player for the Ironbound at Mount Ignis.

## 13. Invented for this document

The village, its customs, Dogwatch, Lettie, Two-Coats and the figurehead. Mags Bellamy, the berth and the ship's history are from the canon. The game's pirate guild is from the original design.
