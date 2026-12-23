---
doc_type: settlement
id: ashmere
name: Ashmere
island: mount_ignis
kind: frozen village
population: 74, all Stilled
beats: [b23]
services: [save]
side_quests: [sq_echoes_of_the_tide_lock]
first_visit_level: 36
music: mus_ashmere
---
# Ashmere

## 1. Overview

A village stopped in the middle of an ordinary market morning. It was the first place the Tide-Engine reached. Everybody is unharmed, and nobody moves.

Ashmere is the villain's argument, made visible: no fear, no quarrels, no accidents and no empty chairs. It should be peaceful and unbearable. No monsters, no jump scares, no ruin.

## 2. Layout and maps

One street climbs from the lower gate to the upper gate, with a square halfway. The player has to walk its whole length, past everyone.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_ashmere | Ashmere | town | 30x55 | map_ember_ridge, map_outer_slopes, map_ashmere_school | street, market square, wall that Kate climbs |
| map_ashmere_school | The Schoolroom | interior | 16x12 | map_ashmere | a lesson on the tides on the board, half a word written |

## 3. Look and sound

Lava-stone walls, turquoise doors, geraniums. A thin layer of ash lies on everyone's shoulders. Colors are at half strength and everything casts a moonlight shadow. Laundry hangs at an angle in a wind that is not there.

Uses the island palette plus door turquoise #3FA7A0 at half saturation. `mus_ashmere` is a music box that plays three notes and stops, at long intervals.

## 4. Daily life and culture

By every front door is a packed bag, because the mountain might ask them to leave. Three hundred years of being ready. When the Static came there was no time to pick them up. Champ sniffs each one as he passes.

## 5. People

Everyone here was Stilled by the first trial of the Tide-Engine, about two months before the game begins, and wakes in b29. "Pose" is how the artist should draw them and "after" is what they do in b30.

| id | name | role | map_id | pose | after |
|---|---|---|---|---|---|
| npc_ash_ball_child | Mina | girl of 5 | map_ashmere | reaching for a ball on a string | catches it |
| npc_ash_baker | Corrado | baker | map_ashmere | handing over a loaf, mid-laugh | finishes the joke |
| npc_ash_couple | Bel and Anton | an old couple | map_ashmere | halfway through an argument | make up |
| npc_ash_teacher | Miss Laurent | teacher | map_ashmere_school | chalk on the board | finishes the word: *tomorrow* |
| npc_ash_cat | Soot | cat | map_ashmere | awake, and has been feeding itself from the fish stall | takes credit |

Interacting with a person shows one line of what the party sees, never what the person says.

## 6. Services

| service | detail |
|---|---|
| save | the bell in the square, which Tessa stills with her hand after it rings |
| rest | none; Cinder Landing is five minutes back |
| shop | a market stall with no one to pay. Taking from it is not possible. The party leaves a coin on the counter if the player tries. |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b23 | Stilled | as described |
| after sq_echoes_of_the_tide_lock | touched | three small gold lights hang over the square |
| b27 end | the Set begins | not visited, but shown in b28 cut-ins: the villagers lift their heads together |
| b29 end | free | sound comes back all at once |
| b30 | free | the bags are unpacked |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b23 | the street | The crew walks in single file without deciding to. Sophie stops at the child, and lies down next to her for a moment. |
| b23 | the square | Levi tells Jen that he is frightened. She takes his hand and does not let go for some time. |
| b23 | the wall | Kate climbs up: "We're marching right up that mountain, befriending whatever lava-dinosaur lives there, stopping Varek, and bringing Caelen home!" It echoes. Nobody answers. The crew does. |

## 9. Side quests here

### sq_echoes_of_the_tide_lock: Echoes of the Tide-Lock

| field | value |
|---|---|
| giver | ellie, when the compass chimes in the square |
| opens / closes | b22 end / b26 |
| needs in party | ellie |
| recommended level | 38 |
| reward | unbreakable_shield; `unbreakable_ward` becomes usable from b27; the brightest ending |
| Hope Gauge | 6 points |

As the tide-line carried Caelen up the mountain, three memories were shaken loose. Each is a golden shape on the Outer Slopes that shows a few seconds of him.

| step | map_id | what the player does | what it shows | done when |
|---|---|---|---|---|
| 1 | map_outer_slopes | Champ finds the first under a cinder drift: a dropped bandage pouch. | Caelen packing one bandage for each member of the crew, then going back to add two small ones for the dogs. | collected |
| 2 | map_outer_slopes | Tessa reaches the second on a ledge: a clumsy sketch of the whole crew. | Him drawing by lamplight. He draws Corin, stops, and leaves him in. This was after b16. | collected |
| 3 | map_outer_slopes | The third is guarded by its own reflection of the storm. Battle: en_ember_wisp x2, en_ash_hound x2. It is a half-carved wooden charm. | Him trying to carve a C, for Corin, and cutting his thumb. | collected |
| 4 | map_ashmere | Bring all three to the square. The lights rise. | The crew stands in a circle. No one makes a speech. | reward given |

**Why it matters.** It gives Ellie something to say to Corin in b25: "He drew you in. After." It also provides the charm that is finished and given to Corin in the brightest ending.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_am_01 | map_ashmere | it_golden_mango x3 | the upper gate, in a traveler's box marked "for whoever needs it" |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| narration | npc_ash_ball_child | The string is quite still. So is she. She looks as if she is about to win. |
| narration | npc_ash_couple | He is wrong and she is about to forgive him. You can tell. |
| tessa | in the square | "It's so tidy." (pause) "I hate it." |
| jen | schoolroom | "T, O, M. ...We should go." |
| kate | to the cat | "You're in charge until we get back." |

## 12. Ties to other places

- It answers Dogwatch's remark at Gullrest: "It *is* quiet."
- The fish stall's rope is tagged with two names, in the Skein fashion.

## 13. Invented for this document

The village's look, its packed bags, every resident and pose, the cat and what each memory shows. The village's existence and its place in the story are in the canon. The three objects are from the original design and the canon.
