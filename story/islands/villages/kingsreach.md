---
doc_type: settlement
id: kingsreach
name: Kingsreach
island: crownhaven_atoll
kind: palace city
population: 6000
beats: [b11, b12, b30]
services: [inn, general_shop, armory, save]
side_quests: [sq_kings_lost_shanty]
first_visit_level: 17
music: mus_crownhaven_stone
---
# Kingsreach

## 1. Overview

The sunlit stone half of Crownhaven, and Levi's home. It is formal, floral and a little faded, like good curtains. The palace door is never locked. That was the present King's idea, and the city is quietly proud of it.

## 2. Layout and maps

Four terraces climb from the harbor to the palace. A grand stair runs up the middle, with sixty-eight steps that every resident can count in their sleep.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_kingsreach_harbor | Royal Harbor | town | 50x25 | map_kingsreach, map_crown_reef | cranes, fishing boats, an empty berth for the Prince's ship |
| map_kingsreach | Kingsreach | town | 55x50 | map_kingsreach_harbor, map_causeway, map_throne_room, map_royal_museum, map_anchor_inn, map_royal_outfitters | grand stair, flower market, palace garden |
| map_throne_room | The Throne Room | interior | 30x24 | map_kingsreach, map_royal_rooms | cracked pillars, two plain chairs |
| map_royal_rooms | The Royal Rooms | interior | 20x16 | map_throne_room | a cluttered sitting room, a shelf of Levi's letters |
| map_royal_museum | The Royal Museum | dungeon | 35x30 | map_kingsreach | drones, sound archive; site of sq_kings_lost_shanty |
| map_anchor_inn | The Crossed Anchors | interior | 18x14 | map_kingsreach | inn |
| map_royal_outfitters | Royal Outfitters | interior | 16x12 | map_kingsreach | weapons, armor |

## 3. Look and sound

Honey-colored stone, arcades, blue banners, bougainvillea spilling over every wall. Cyan crystal lamps have been fitted into brackets made for torches.

Uses the island palette. `mus_crownhaven_stone` is the brass band version, played slightly flat by a real band in the palace garden.

## 4. Daily life and culture

People bow, and then ask about your mother. Petitions are heard on the palace steps every morning by whoever is awake. Flowers are used as messages, which is why Levi's gift of a flower out of the rubble is ruder and more honest than he knows: it means *I saw you first.*

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| king_alaric | King Alaric | King | map_throne_room | gentle, near-sighted, carries one great regret | to say sorry to one man |
| queen_seraphine | Queen Seraphine | Queen | map_throne_room | sharp, funny, runs everything | her husband to sleep; her son to stop apologizing |
| npc_captain_isolde | Isolde Marr | captain of the guard | map_kingsreach | rigid outside, soft for stray cats | a clear order |
| npc_curator_pell | Pell | museum curator | map_royal_museum | reveres objects, afraid of the drones | his museum back |
| npc_dame_orla | Dame Orla | innkeeper, former fleet cook | map_anchor_inn | tells the truth at breakfast | people to remember the storm properly |
| npc_hugh_the_florist | Hugh | florist | map_kingsreach | translates flowers for the shy | one tasteful customer |
| npc_levis_crew | The Thirty | Levi's sailors, all safe, home by ferry from the end of b12 | map_kingsreach_harbor | adore him, will not let him feel bad | to buy him a drink |

## 6. Services

| service | detail |
|---|---|
| inn | The Crossed Anchors, 150 marks |
| save | the eighth step of the grand stair, where everyone rests |

| item_id | shop | price | from |
|---|---|---|---|
| it_golden_mango | flower market | 80 | b11 |
| it_reef_tonic | flower market | 150 | b11 |
| it_wake_up_bell | flower market | 30 | b11 |
| it_driftglass | flower market | 60 | b11 |
| it_sun_pepper | flower market | 120 | b11 |
| it_storm_broth | flower market | 320 | b11 |
| causeway_sunguard | Royal Outfitters | 1600 | b11 |
| crosswind_hooks | Royal Outfitters | 1500 | b11, removed after b16 |
| museum_amber | Royal Outfitters | 1500 | b11 |
| palace_cuirass | Royal Outfitters | 1450 | b11 |
| glass_clasp_harness | Royal Outfitters | 1300 | b11 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b11 | faltering | lamps out on two terraces; the King and Queen take turns being Quieted; guards on every stair |
| b12 end | relit | all lamps on; the pillars braced; side quest opens |
| after sq_kings_lost_shanty | singing | the band has learned the shanty and plays it too often |
| b17 | rationed | every second lamp is off; the Queen packs Levi's bag herself; the King sends a message for Varek |
| b30 | free | two plain chairs, and a third drawn up beside them |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b11 | Royal Harbor | Levi rows past the *Windrunner*, sunburned, and offers to carry the party's bags. The dockhands cheer. He looks as though he would rather they did not. |
| b11 | throne room | The pillar, the catch, the notebook. "You rhymed 'anchor' with 'anchor'." |
| b12 | throne room | The King sees the maker's mark and sits down on the step instead of the chair. The confession is told from there, at the children's eye level. Then the fourth First Voice. |
| b30 | throne room | The King sits beside Varek. |

## 9. Side quests here

### sq_kings_lost_shanty: The King's Lost Shanty

| field | value |
|---|---|
| giver | king_alaric |
| opens / closes | b12 / b18 |
| needs in party | levi, jen |
| recommended level | 23 |
| reward | royal_signet, a scene with the King and Queen |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_royal_rooms | The King asks in a whisper for a phonograph cylinder with the song he used to sing the Queen. She must not know. She is in the next room and can hear everything. | quest accepted |
| 2 | map_royal_museum | Quiet the museum drones. Three battles: en_security_drone x2, en_glass_wisp x1. Levi may carry display cases out of the way first; each saved case adds 50 marks to the reward. | three battles won |
| 3 | map_royal_museum | Find the cylinder by ear among twelve. Eleven are speeches. | right cylinder |
| 4 | map_kingsreach | Sunset in the garden. Levi plays it for Jen before he gives it back. She asks him to hum the chorus again. | scene ends |
| 5 | map_royal_rooms | Return it. The Queen sings the second verse, loudly, through the wall. | reward given |

**Why it matters.** The cylinder is Tidewright work and keeps voices. Jen remarks that a voice given freely does not seem to wear out. That is the finale explained in passing.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_kr_01 | map_kingsreach | 500 marks | third terrace, `canopy_vault` |
| ch_kr_02 | map_royal_museum | it_storm_broth x1 | behind the largest display, `heavy_lift` |
| ch_kr_03 | map_kingsreach_harbor | copper_band | under the empty berth, `scent_trail` |

**The gap on the wall.** One portrait frame in the throne room arcade is empty. The label has been taken down but the screw-holes remain. After b12 the Queen puts the label back: *Captain Varek, for courage.*

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| king_alaric | b12, First Voice | "I let you all choose, and I would again. But this time I'll keep a light on." |
| king_alaric | b11, clear hour | "Is that my boy? Come closer, I only see the outline. It's a good outline." |
| queen_seraphine | b11 | "You lost a ship. I've lost four. Sit down, eat something." |
| npc_dame_orla | b12 on | "They'll tell you it was weather. It was weather and a choice. Eat your eggs." |
| npc_captain_isolde | any | "I do not have a favorite cat. Her name is Marmalade." |

## 12. Ties to other places

- The two cities argue about the tram fare and nothing else.
- The King's old fleet cook, Dame Orla, once served with Varek. Her account agrees with the King's.
- `sq_messages_in_neon_bottles` brings a bottle here for Dame Orla.

## 13. Invented for this document

The city's name and customs, the empty frame, the Thirty as a group, the museum map and every resident except the King and Queen. The quest is from the original design.
