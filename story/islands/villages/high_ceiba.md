---
doc_type: settlement
id: high_ceiba
name: High Ceiba
island: mistwood_isle
kind: ridge village
population: 90
beats: [b10]
services: [rest, craft_shop, save]
side_quests: [sq_tangled_aqueduct]
first_visit_level: 15
music: mus_high_ceiba
---
# High Ceiba

## 1. Overview

A village in the clouds, built around one enormous tree. Its people have looked after the Temple of Two Hands for longer than anyone has counted. They are not mysterious about it. They have a cleaning schedule.

High Ceiba gives the world a memory. When the player learns that the Tidewrights broke their own key on purpose, it is from people who still think that was a good decision.

## 2. Layout and maps

Terraces climb in a spiral around the ceiba. The old aqueduct leaves the temple, passes under the lowest terrace and once fed the gardens.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_high_ceiba | High Ceiba | town | 40x50 | map_cloud_stair, map_keepers_hall, map_ceiba_aqueduct | the great tree, terrace gardens, basket-lift head |
| map_keepers_hall | The Keepers' Hall | interior | 24x16 | map_high_ceiba | long table, cleaning rota, repaired carvings |
| map_ceiba_aqueduct | The Old Waterworks | dungeon | 40x30 | map_high_ceiba | wheels, sluice gate, conduits; site of sq_tangled_aqueduct |

## 3. Look and sound

Stone below, wood above, cloth awnings dyed with orchid and moss. The tree's roots hold lamps. Cloud drifts through the streets at ankle height, so walking looks like wading.

Uses the island palette plus dawn pink #F4B6A6. `mus_high_ceiba` is a slow round for three voices, where each enters before the last has finished.

## 4. Daily life and culture

A meeting ends when the youngest person present says they understand. Nothing in the temple is touched without asking out loud first, even by the people who dust it. The habit is so old that nobody is sure who they are asking. Since b10, they have a better idea.

Things are lent here, rarely sold. Every tool in the village has a string with knots showing who has it now.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| keeper_amaro | Keeper Amaro | head keeper of the temple | map_keepers_hall | plain-spoken, amused, tired knees | successors who ask before they touch |
| npc_yara | Yara | stone-mender, 30s | map_high_ceiba | meticulous, impatient with legends | to know how the core works, not just why |
| npc_ilan | Ilan | gardener | map_high_ceiba | measures everything in rain | water |
| npc_little_sefa | Sefa | youngest at every meeting, 6 | map_keepers_hall | takes the job very seriously | to be sure she understands |
| npc_old_tomasa | Tomasa | weaver, lift-keeper | map_high_ceiba | has views on everyone's posture | a visitor who says thank you to the basket |

## 6. Services

| service | detail |
|---|---|
| rest | a hammock under the tree, free |
| save | the lowest root of the ceiba |

| item_id | shop | price | from |
|---|---|---|---|
| it_driftglass | Tomasa's loom | 60 | b10 |
| it_storm_broth | Tomasa's loom | 320 | b10 |
| fernweave_robe | Tomasa's loom | 620 | b10 |
| moss_mantle | Tomasa's loom | 980 | b12 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b10 start | shut in | the stair is blocked by moving vines; Amaro meets the party at the top step |
| b10 end | cured | the core lent; the basket lift runs |
| b12 | thirsty | the waterworks jam with leftover charged vines; gardens wilt; side quest opens |
| after sq_tangled_aqueduct | green | water runs through every terrace; everyone's laundry is out |
| b17 | thoughtful | nobody hurries; Amaro lends the core again, aloud, by name; Sefa says she understands and does |
| b30 | free | the amber core is returned and Sefa says she understands |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b10 | temple door, then Keepers' Hall | Amaro asks who touched the core. Kate says everyone did, but Caelen asked first. Amaro is quiet, then lends it out loud, by name, and speaks the third First Voice. |

## 9. Side quests here

### sq_tangled_aqueduct: The Tangled Aqueduct

| field | value |
|---|---|
| giver | npc_ilan |
| opens / closes | after b12 / b18 |
| needs in party | ellie, levi, jen |
| recommended level | 22 |
| reward | emerald_seed |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_high_ceiba | Ilan shows them dry gardens. A return visit, now with Levi and Jen. | Ilan spoken to |
| 2 | map_ceiba_aqueduct | Trace the glowing conduits. Jen's `decode` shows the current; Ellie coaxes vines to let go of each junction. Four junctions, order shown by which wheel twitches. | four junctions clear |
| 3 | map_ceiba_aqueduct | Battle: en_vine_golem x2, en_cable_snake x2, all scaled to level 21. | battle won |
| 4 | map_ceiba_aqueduct | Levi bench-presses the boulder out of the sluice gate and grins at Jen. "Not bad, Prince." | gate open |
| 5 | map_high_ceiba | Water. Ilan gives Ellie a seed the size of a fist. | reward given |

**Why it matters.** It is the quietest romance scene in the game and gives Ellie `emerald_bloom`. Yara tells Jen about a carving of a warden with a shield that was damaged long ago. Neither of them realizes what it means.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_hc_01 | map_high_ceiba | it_storm_broth x1 | high branch, `canopy_vault` |
| ch_hc_02 | map_ceiba_aqueduct | 600 marks | drained channel after step 4 |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| keeper_amaro | b10, First Voice | "The young ones asked before they touched. Remember that they asked." |
| keeper_amaro | b10 | "People want it to be a prophecy. It's a maintenance record." |
| npc_little_sefa | b10 | "I understand. No. Wait. ...Now I understand." |
| npc_old_tomasa | lift | "Knees bent, back straight, and say thank you to the basket." |
| npc_yara | b12 on | "A key you break so nobody can use it. My ancestors were engineers. That must have hurt." |

## 12. Ties to other places

- Trades cloth for Fernhollow's seedlings.
- Amaro and Gran Odile have never met, but in b30 he sends her a knotted string, and she knows what it means.

## 13. Invented for this document

The village, its customs, the waterworks map, the damaged carving and every resident except Keeper Amaro. The quest and its reward are from the original design; its timing is from the canon.
