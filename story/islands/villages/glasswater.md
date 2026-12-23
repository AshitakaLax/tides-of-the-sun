---
doc_type: settlement
id: glasswater
name: Glasswater
island: crownhaven_atoll
kind: research city
population: 2500
beats: [b11, b13]
services: [inn, tech_shop, save]
side_quests: [sq_rogue_blueprint]
first_visit_level: 17
music: mus_crownhaven_glass
---
# Glasswater

## 1. Overview

The brass-and-glass half of Crownhaven. Everyone is clever, nobody has slept, and every table has a cup of cold coffee on a drawing. It is Jen's home and the place where Corin runs out of reasons to say no.

By day it is the funniest town in the game. By night, in b13, it is the loneliest, and it is the same map.

## 2. Layout and maps

Glass domes stand on short piers over the lagoon, joined by covered walks. At night the floors are lit from below. The workshops are at the edge, and the farthest one has been empty since spring.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_glasswater | Glasswater | town | 55x45 | map_causeway, map_jens_study, map_beaker_inn, map_test_vault, map_empty_workshop | domes, tram stop, floating test tanks |
| map_jens_study | Jen's Study | interior | 16x14 | map_glasswater | books in perfect order, one drawer that is not |
| map_beaker_inn | The Warm Beaker | interior | 18x12 | map_glasswater | inn and only good kitchen |
| map_test_vault | The Test Vault | dungeon | 30x25 | map_glasswater | shield-bot, hover-cart; site of sq_rogue_blueprint |
| map_empty_workshop | The Empty Workshop | interior | 14x12 | map_glasswater | dust, a cold stove, an intercepted beacon |

## 3. Look and sound

Green glass, brass ribs, white walkways, water everywhere underfoot. Chalk equations run off blackboards onto windows and along handrails.

Uses the island palette. `mus_crownhaven_glass` is glass harmonica and clockwork. In b13 there is no music, only water, footsteps and a hum.

## 4. Daily life and culture

Nothing is finished here, only current. A failed experiment gets applause. A failed experiment with smoke gets cake. They have no guards, because they trust their locks, which is the flaw in the place.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| npc_pim_hartley | Pim Hartley | inventor, 17 | map_glasswater | talks in drafts, apologizes to machines | her hover-cart back before anyone notices |
| npc_dean_abernathy | Dean Abernathy | head of the bay | map_glasswater | vague, brilliant, wears two hats at once | to remember what the second hat is for |
| npc_osei | Osei | cook and innkeeper | map_beaker_inn | the only one who sleeps | clean plates returned |
| npc_vesper_lin | Vesper Lin | signals researcher | map_glasswater | tired, watchful | to know why her intercepted beacons keep moving |
| npc_unit_nine | Unit Nine | tea-serving robot | map_glasswater | extremely slow, extremely proud | to be asked for tea |

## 6. Services

| service | detail |
|---|---|
| inn | The Warm Beaker, 150 marks |
| save | the tram stop bench |

| item_id | shop | price | from |
|---|---|---|---|
| it_reef_tonic | Pim's Counter | 150 | b11 |
| it_smoke_shell | Pim's Counter | 50 | b11 |
| it_driftglass | Pim's Counter | 60 | b11 |
| festival_streamer | Pim's Counter | 1500 | b11 |
| glassthread_coat | Pim's Counter | 1200 | b11 |
| static_ground_pin | Pim's Counter | 1100 | b12 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b11 | dimmed | half the domes dark; staff working by lamplight; the tram stuck |
| b12 end | bright | every dome lit; everyone is testing something at once |
| b13 | night | empty walks, one red light in the farthest window |
| b14 | morning after | the empty workshop is locked; Vesper says a beacon has burned out |
| after sq_rogue_blueprint | airborne | Pim's hover-cart delivers lunch, mostly to the right domes |
| b17 | working | everyone is trying to break the relay link from a distance and failing cheerfully; Vesper reports that all her beacons have gone out |
| b30 | free | the tram has a second carriage, painted by Kate |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b11 | Jen's study | She packs one bag. She takes a letter out of the untidy drawer, looks at it and puts it in her spellbook. |
| b12 | Jen's study | The relay is built here overnight. Everyone holds something. |
| b13 | walkways, then empty workshop | Corin walks alone. Coins clink with each step. Every person he passes is kind to him. The red light, the thrown purse, half a conversation. Then the player is Jen, coming back for her notes, and she sees him go. |

**Staging rule for b13.** The player hears only Corin's half. What Varek said is shown in b25 and must not be hinted at anywhere else.

## 9. Side quests here

### sq_rogue_blueprint: The Rogue Blueprint

| field | value |
|---|---|
| giver | npc_pim_hartley |
| opens / closes | b12 / b18 |
| needs in party | jen, caelen |
| recommended level | 23 |
| reward | sky_thruster_part |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_glasswater | Pim has locked her prototype hover-cart in the test vault, with her lunch and the only blueprint. | Pim spoken to |
| 2 | map_test_vault | Jen decodes a keypad with old-world symbols. Match four pairs; a wrong guess makes the keypad sigh. | door opens |
| 3 | map_test_vault | The door will not stay open. Caelen holds it, politely, for as long as it takes, while the others go in. The active party is three until step 5. | reach the cart |
| 4 | map_test_vault | Battle: a shield-bot, using the en_brass_sentry entry at level 23 with `shielded` every third turn, and two en_security_drone. | battle won |
| 5 | map_test_vault | Pim slips out under Caelen's arm. He says, "Take your time." He has been holding it for the whole battle. | reward given |

**Why it matters.** A boy holds something heavy open so that others can get out. It is the second time, after the pier, and the player should be smiling. The third time is b20.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_gw_01 | map_glasswater | it_reef_tonic x2 | in a floating tank, `scent_trail` |
| ch_gw_02 | map_test_vault | 600 marks | behind the cart, `heavy_lift` |
| ch_gw_03 | map_empty_workshop | 100 marks | from b14: the purse Corin left. Taking it makes Jen go quiet. |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| npc_pim_hartley | quest | "It's fine! It's completely fine! It's locked in a *very* safe place!" |
| npc_dean_abernathy | any | "Ah! You must be the... no, don't tell me... the lunch." |
| npc_vesper_lin | b12 | "We catch his beacons and shelve them. They don't talk to us. They're waiting for somebody in particular." |
| npc_osei | b13, to Corin | "You look like a lad who's skipped supper. It's on the stove. No charge." |
| npc_unit_nine | any | "Tea. In. Nine. Minutes." |

## 12. Ties to other places

- The Tangled Aqueduct's conduits and Glasswater's domes use the same old design. Jen is delighted and Dean Abernathy is annoyed.
- Vesper's shelf of beacons explains how one could be found here at all.

## 13. Invented for this document

The city's name and customs, the test vault, the morning-after state, the purse in the workshop and every resident. The inventor, the vault, the shield-bot and the reward are from the original design. The beacon scene is from the canon.
