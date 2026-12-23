---
doc_type: settlement
id: windmill_rise
name: Windmill Rise
island: verbena_cay
kind: farming hamlet
population: 16
beats: []
services: [save]
side_quests: [sq_runaway_shell_bots, sq_missing_bone_cracker]
first_visit_level: 2
music: mus_verbena_cay
---
# Windmill Rise

## 1. Overview

Four farms, two windmills and one very tidy garden shed on top of the island. It has no story scenes that the player must see, so it is the first place the game rewards simple curiosity. Both Verbena side quests happen here, and one of them quietly introduces the last Warden.

## 2. Layout and maps

The road arrives from the south under the aqueduct. The mills stand on the ridge, the pumpkin patch lies between them and Bastian's garden shed is at the east end with a view of the lighthouse where he lives.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_windmill_rise | Windmill Rise | town | 45x35 | map_verbena_hill_road, map_old_mill, map_bastian_shed, map_spring_cave | mills, pumpkin patch, aqueduct head, goat pen |
| map_old_mill | The Old Mill | interior | 14x18 | map_windmill_rise | grindstone, flour sacks, loft |
| map_bastian_shed | Bastian's Garden Shed | interior | 14x12 | map_windmill_rise | workbench, robot parts, mint polish, a kettle |
| map_spring_cave | Spring Cave | field | 24x20 | map_windmill_rise | the spring that feeds the aqueduct, an underground pool that reaches the sea |

## 3. Look and sound

White mill towers with patched canvas sails, orange pumpkins in rows, terracotta pots with solar panels and legs. Wind is always visible: grass moves in waves, sails turn, hats blow off.

Uses the island palette plus pumpkin #F08A2C and mill white #F6F1E4. The island tune plays with a slow creaking sail as its beat.

## 4. Daily life and culture

People here work by wind, not by clock. When the sails turn, everybody grinds. When they stop, everybody naps. They are proud of their pumpkins and hold a weighing each harvest that the same goat has won three times by eating the competition.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| bastian | Bastian | retired lighthouse keeper, last Warden; lives at Cove Lighthouse and gardens here | map_bastian_shed | few words, long pauses, dry; apologizes to furniture, which is how he and Caelen got along at once | to have done right by the boy |
| npc_marrow | Marrow Quill | pumpkin farmer | map_windmill_rise | theatrical about vegetables | one pumpkin the goat has not touched |
| npc_tilde | Tilde | miller | map_old_mill | deaf since childhood, signs, notices everything | wind before the flour runs out |
| npc_pip_and_dot | Pip and Dot | Tilde's twins, 8 | map_windmill_rise | interpret for their mother, with additions | a robot of their own |
| npc_duchess | Duchess | goat | map_windmill_rise | undefeated | pumpkins |

## 6. Services

| service | detail |
|---|---|
| rest | none; Bastian offers tea, which restores 30 HP to each member once per visit |
| save | the stone trough at the aqueduct head |
| shop | none; Marrow sells it_pumpkin_loaf at 35 marks after sq_runaway_shell_bots |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b01 | ordinary | reachable early; residents only wave and send Ellie home |
| b02 | becalmed | sails stopped; two farmhands Quieted; Marrow, Tilde and Bastian still themselves and worried |
| after b03 | busy | both side quests open, before or after the first dungeon |
| b05 | cured | sails turn |
| after sq_runaway_shell_bots | tidy | the bots keep a perfect spiral of pumpkins because Marrow decided she likes it |
| after sq_missing_bone_cracker | watered | the aqueduct runs; new flowers along Aqueduct Road |
| b17 | slow | sails turn at half speed; Marrow naps among the pumpkins; Bastian asks Caelen whether he is eating |
| b30 | free | the first weighing the goat loses |

## 8. Story beats here

None required. Asked about Caelen's shield, he says, "It was old when I got it." He believes that is all there is to say.

## 9. Side quests here

### sq_runaway_shell_bots: The Runaway Shell-Bots

| field | value |
|---|---|
| giver | bastian |
| opens / closes | after b03 / b18 |
| needs in party | ellie, champ |
| recommended level | 4 |
| reward | shell_charm, 60 marks, better nets for Lantern Cove |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_windmill_rise | Talk to Marrow. Six shell-shaped garden robots have sorted her pumpkins into triangles. | Marrow and Bastian spoken to |
| 2 | map_windmill_rise | Follow Champ's `scent_trail` from robot to robot. Each trail is oil and mint, because Bastian polishes them with mint. | trail reaches the spring |
| 3 | map_spring_cave | A frightened sea turtle has come up the underground pool and blocks the way. Ellie calms it by stopping, sitting down and waiting. Pressing nothing for five seconds is the solution. | turtle moves |
| 4 | map_spring_cave | Champ digs up the buried control beacon. It is stamped with a ship's wheel with an eye struck out: somebody left a signal test here months ago. One battle: en_stray_crab_bot x3. | beacon reset |
| 5 | map_windmill_rise | Return. Marrow asks for one triangle to be left. | reward given |

**Why it matters.** The beacon shows that whoever made the siphon was on the cay months ago. The turtle is the same one that helped lift Caelen clear of the pier, and the one that answers `wild_call_sea_turtle` at level 6.

### sq_missing_bone_cracker: Sophie's Missing Bone-Cracker

| field | value |
|---|---|
| giver | npc_tilde |
| opens / closes | after b03 / b18 |
| needs in party | sophie, caelen |
| recommended level | 4 |
| reward | ironwood_collar, free inn at Lantern Cove for good (from b05) |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_windmill_rise | The aqueduct is dry. Sophie's favorite chew, a length of ironwood called the Bone-Cracker, is missing too. | Tilde spoken to |
| 2 | map_verbena_hill_road | Storm driftwood has jammed the arches. Push three logs aside in the right order with `heavy_haul`. | three logs moved |
| 3 | map_verbena_hill_road | Caelen tries the fourth log, falls over it, and cheers for Sophie from the ground. | scene ends |
| 4 | map_verbena_hill_road | Two en_wind_imp and one en_stray_crab_bot were nesting behind it. So was the Bone-Cracker, holding the whole jam together. | battle won |
| 5 | map_windmill_rise | Sophie pulls it out. Water comes down all at once, mostly onto Caelen. Sophie decides he is hers, which matters in b20. Tilde turns the rest of the ironwood into a collar. | reward given |

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_wr_01 | map_old_mill | it_coconut_water x1 | loft ladder |
| ch_wr_02 | map_spring_cave | it_sun_pepper x1 | after the turtle moves |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| bastian | quest | "They are meant to water. ...I did not teach them geometry." |
| npc_marrow | quest | "Isosceles! They have made my prize-winners *isosceles!*" |
| npc_pip_and_dot | b05 | "Mama says thank you. Mama also says you should give us the dogs." |
| npc_tilde | b02 | (signs) "The wind stopped. It has never stopped. I do not like it." |

## 12. Ties to other places

- The mint polish, the shell robots and the spare parts all come from Brass Quay by ferry.
- Bastian's empty shield hook, at the lighthouse in Lantern Cove, is the matching half of Caelen's story in canon 1.5.

## 13. Invented for this document

The hamlet name, its residents other than Bastian, the turtle's patience puzzle, the beacon's scratched mark and Duchess the goat. Both quests, their characters and their main rewards are from the original design.
