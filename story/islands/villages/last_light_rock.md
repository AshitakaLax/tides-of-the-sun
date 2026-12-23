---
doc_type: settlement
id: last_light_rock
name: Last Light Rock
island: obsidian_channel
kind: sea-stack outpost
population: 1
beats: [b18]
services: [rest, save]
side_quests: [sq_sunken_lighthouse]
first_visit_level: 31
music: mus_last_light
---
# Last Light Rock

## 1. Overview

A finger of rock with half a brass lighthouse on it, the other half being under water. One cartographer is stranded inside, still working. It is the smallest settlement in the game and the last friendly door before the Lock.

It mirrors the lighthouse at Lantern Cove. The journey began beside a lamp that was lit and ends Act II beside one that has gone out, and the player relights it.

## 2. Layout and maps

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_last_light_rock | Last Light Rock | town | 24x24 | map_channel_north, map_lamp_floor | landing ledge, rope, a very determined tomato plant |
| map_lamp_floor | The Lamp Floors | interior | 14x30 | map_last_light_rock, map_drowned_floors | bunk, map table, lamp room at the top |
| map_drowned_floors | The Drowned Floors | dungeon | 25x35 | map_lamp_floor | flooded lower half; site of sq_sunken_lighthouse |

## 3. Look and sound

Green brass, barnacles, oil lamps in jars. Every wall is covered with charts, corrected in red, then in blue, then in red again.

Uses the Channel palette plus lamp gold #FFD98A. `mus_last_light` is a solo concertina and rain.

## 4. Daily life and culture

One person, with a timetable. Breakfast, soundings, tomato, charts, signal, supper, signal, sleep. The signal has gone out every night for fourteen weeks. "Somebody was bound to be passing. Nobody was. But bound to be."

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| npc_eudora_finch | Eudora Finch | cartographer, 50s | map_lamp_floor | talkative after fourteen weeks alone, precise, brave without noticing | to finish the map; also a biscuit |
| npc_gerald | Gerald | tomato plant | map_last_light_rock | thriving | sun |

## 6. Services

| service | detail |
|---|---|
| rest | the bunk, free, restores everything |
| save | the logbook |
| shop | none. Eudora gives one it_storm_broth, once |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b17 | signaling | a faint SOS light visible from the open sea |
| after sq_sunken_lighthouse | lit | the great lamp clears a permanent patch of fog on the world map |
| b19 to b29 | behind the party | from the beach at Mount Ignis one small light still shows to the north, and goes out during b22 with the rest |
| b30 | free | Gerald has a tomato |

Eudora is not Kindled. After b18 she is Stilled with everyone else.

## 8. Story beats here

None required. It can be visited at any time in b17 or b18 before the point of no return.

## 9. Side quests here

### sq_sunken_lighthouse: The Sunken Lighthouse

| field | value |
|---|---|
| giver | npc_eudora_finch |
| opens / closes | b17 / b18 |
| needs in party | none |
| recommended level | 32 |
| reward | sea_glass_map, tide_core_shard |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_channel_north | Follow the SOS between whirlpools. | landing reached |
| 2 | map_lamp_floor | Eudora is trapped above a jammed hatch. Sophie or Levi clears it, or any member turns the hand crank slowly. | hatch open |
| 3 | map_drowned_floors | Drain three floors in order with the old pumps. Two battles: en_static_wraith x2 and en_whirl_eel x2. | lens found |
| 4 | map_drowned_floors | An Ironbound dispatch case is wedged beneath the lens. | case found |
| 5 | map_lamp_floor | Set the lens. Aim the mirror by following Ellie's compass. | lamp lit |
| 6 | map_lamp_floor | Jen decodes the order while Eudora eats all the biscuits. | reward given |

**What the order says** (canon 3.1). The Set can never be undone, even by the man who starts it, and it will bind his own crew. It is signed beneath a list of 212 names, and the last two are Ilse and Mara. Eudora also saw two surveyors sail for Mount Ignis before the barrier rose. She describes the woman's laugh, and Ellie has to go and stand by the window.

**The Tide-Core Shard** is a chip of spare crystal. It is not a sixth core. Mags or the clockwork steward can set it in one accessory for +5 to every stat that accessory raises.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_ll_01 | map_drowned_floors | it_reef_tonic x3 | second drained floor |
| ch_ll_02 | map_last_light_rock | 1 mark | Eudora's emergency fund |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| npc_eudora_finch | first meeting | "Oh, *people!* Sit, sit. Not there, that's the Channel. That's also the Channel. Sit on the bed." |
| npc_eudora_finch | on Gerald | "He's an excellent listener. He's a tomato." |
| npc_eudora_finch | the surveyors | "Lovely couple. She laughed like a gate. I told them to turn back, and they gave me their spare biscuits." |
| npc_eudora_finch | farewell | "I'll keep the lamp on. I know it's not much. It's what the building's for." |

## 12. Ties to other places

- Her Sea-Glass Map reveals the treasure cays listed in `progression.md`.
- Her lamp is one of the lights that go out in b22.

## 13. Invented for this document

The name of the rock, Eudora Finch, Gerald, the floors and the use of the shard. The half-sunk lighthouse, the SOS, the stranded cartographer, the fog, the encrypted order and both rewards are from the original design.
