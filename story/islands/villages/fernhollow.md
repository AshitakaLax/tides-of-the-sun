---
doc_type: settlement
id: fernhollow
name: Fernhollow
island: mistwood_isle
kind: jungle town
population: 300
beats: [b09, b10]
services: [inn, general_shop, armory, save]
side_quests: [sq_dino_sitting_duty]
first_visit_level: 11
music: mus_fernhollow
---
# Fernhollow

## 1. Overview

Kate's home: a town of botanists, cooks and storytellers in houses grown as much as built. Everybody here is curious and nobody knocks. Meeting Fernhollow first explains Kate completely.

## 2. Layout and maps

Round houses on two levels, on the ground and in the lower branches, circle an open cooking green. Solar cables run from the temple to every porch lamp.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_fernhollow | Fernhollow | town | 50x45 | map_mistwood_trail, map_joss_house, map_seedhouse, map_canopy_inn, map_mossy_valley, map_cloud_stair (by basket lift, from b10) | cooking green, cable masts, story stump |
| map_joss_house | Papa Joss's House | interior | 16x14 | map_fernhollow | 400 drawings of Mount Ignis |
| map_seedhouse | The Seedhouse | interior | 18x14 | map_fernhollow | glass-roofed shop and plant library |
| map_canopy_inn | The Low Branch | interior | 16x16 | map_fernhollow | inn in a tree, very slightly swaying |

## 3. Look and sound

Woven walls, broad leaf roofs, ladders everywhere, cyan lamps shaped like seed pods. Labels hang on every plant and most people's hats.

Uses the island palette plus hearth orange #E8783A. `mus_fernhollow` is the island tune with clapping and a singer who hums.

## 4. Daily life and culture

Supper is cooked together and paid for with a story. A true story buys a bowl. A good one buys two. Parents travel for work, so children are raised by whoever is nearest, and everyone is nearest. A question is considered a gift, which is why Kate has never been told to be quiet.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| papa_joss | Papa Joss | storyteller, Kate's grandfather | map_joss_house | twinkling, slow, misses nothing | Kate to see the world and also never leave |
| npc_sorrel | Sorrel Vance | keeper of the Seedhouse, shopkeeper | map_seedhouse | exact, whispers to seedlings | brass-pollen for the clinic |
| npc_bram | Bram | cable-mender | map_fernhollow | gloomy, singed, very good at his job | one quiet week |
| npc_oriel | Oriel | innkeeper | map_canopy_inn | sleepwalks, in a tree | a railing |
| npc_mattie_plum | Mattie Plum | cook, 70s | map_fernhollow | flirts with everyone equally | an answer to a question a sailor never sent |
| npc_twig_and_bean | Twig and Bean | Kate's best friends, 9 and 7 | map_fernhollow | exhausted by her, devoted to her | a turn at talking |

## 6. Services

| service | detail |
|---|---|
| inn | The Low Branch, 80 marks |
| save | the story stump |

| item_id | shop | price | from |
|---|---|---|---|
| it_golden_mango | Seedhouse | 80 | b09 |
| it_reef_tonic | Seedhouse | 150 | b09 |
| it_aloe_salve | Seedhouse | 25 | b09 |
| it_wake_up_bell | Seedhouse | 30 | b09 |
| it_sun_pepper | Seedhouse | 120 | b09 |
| fernheart_staff | Seedhouse | 900 | b09 |
| fernweave_robe | Seedhouse | 620 | b09 |
| ceiba_plate | Seedhouse | 760 | b09 |
| barkhide_harness | Seedhouse | 700 | b09 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b09 | sparking | cables flicker; six neighbors Quieted on their porches; Bram runs from mast to mast |
| b10 end | cured | steady lamps; supper on the green; basket lift opens |
| after sq_dino_sitting_duty | charmed | baby raptors visit at supper and are fed under the table |
| b17 | hushed | supper is early and quiet; Papa Joss asks Kate for one promise, that she will come back and tell it properly |
| b30 | free | Kate's parents are home for harvest |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b09 | cooking green | Everyone the player asks says, "Oh, you'll hear her before you see her." |
| b09 | Papa Joss's house | After the temple hall. Two conditions: a letter from every port, and she sleeps next to Sophie. Kate asks Sophie. Sophie agrees. |
| b10 | cooking green | Farewell supper. The party must pay with a story, and Caelen tells the one about the tide pool. |

## 9. Side quests here

### sq_dino_sitting_duty: Dino-Sitting Duty

| field | value |
|---|---|
| giver | npc_bram |
| opens / closes | b10 / b18 |
| needs in party | kate |
| recommended level | 16 |
| reward | raptor_whistle, access to map_berry_grove |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_fernhollow | Three baby raptors are chewing the solar cables. Bram has a net. Kate stands in front of it. | Kate volunteers |
| 2 | map_fernhollow | Play fetch: throw a stick so that each raptor lands away from a cable. Three throws. | three good throws |
| 3 | map_fernhollow | Each raptor likes a different mango: green, ripe, or squashed. Watch the tail to tell. | all three fed |
| 4 | map_mossy_valley | Walk them home. They stop when Kate stops and wander when she runs. | valley reached |
| 5 | map_mossy_valley | The mother is large, real and standing right behind everyone. Kate says hello. | reward given |

**Why it matters.** No battle in the whole quest. It proves the babies are real, unlike the golden giants Kate calls from amber, and it sets up her handling of the wyrm in b24.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_fh_01 | map_joss_house | it_golden_mango x1 | under drawing number 212, which is upside down |
| ch_fh_02 | map_fernhollow | 250 marks | tree-level path, `canopy_vault` |

**Letters home.** From b11 onward the player can post one letter from Kate at each port. Papa Joss reads them aloud on return visits. All five by b17 earns `it_pearl_dew`.

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| papa_joss | b09 | "She was born asking what the ceiling was for." |
| npc_bram | b09 | "It's sparks or it's Kate. On Tuesdays it's both." |
| npc_twig_and_bean | after Kate leaves | "It's so quiet." / "Give it back." |
| npc_mattie_plum | any | "Handsome crew. Sit. No, *you* sit by *me*, big fellow." |

## 12. Ties to other places

- The brass-pollen in `sq_great_canopy_race` is for Sorrel's clinic. If the race is done, she says who it helped.
- Siro's fifty-year-old bottle in `sq_messages_in_neon_bottles` is for Mattie Plum.
- Chili and cocoa go to Lantern Cove.

## 13. Invented for this document

The town's name and customs, every resident except Papa Joss, the letters home and the five-letter reward. The quest, the raptors, the cables and the berry grove are from the original design.
