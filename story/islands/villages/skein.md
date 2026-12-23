---
doc_type: settlement
id: skein
name: Skein
island: starlight_shoals
kind: floating village
population: 80
beats: []
services: [rest, rigging_shop, save]
side_quests: [sq_zip_line_showdown]
first_visit_level: 25
music: mus_skein
---
# Skein

## 1. Overview

A village hung in the air over the water. Riggers and pearl divers live on platforms around the northern relay towers, and nobody uses stairs. It is Tessa's idea of heaven.

It has no required story scene. It gives the player speed and height just before, or just after, the story turns heavy.

## 2. Layout and maps

Three towers with platforms at three heights. Movement between them is by zip-line, and each line runs one way, so finding a way back is the fun of the map.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_skein | Skein | town | 45x55 | map_shoals_towers, map_riggers_loft, map_relay_top | platforms, hammocks, washing lines, one-way zip-lines |
| map_riggers_loft | The Riggers' Loft | interior | 18x14 | map_skein | rope, pulleys, shop |
| map_relay_top | Relay Top | field | 16x16 | map_skein | highest point in the Shoals; old signal relay |

## 3. Look and sound

Tarred rope, bright pulleys, hammocks like fruit, pearl shell inlaid in every railing. The sea is a long way down and very clear.

| use | hex |
|---|---|
| tarred rope | #5B4A3A |
| pulley red | #E0523F |
| pearl | #F3EDE6 |
| high sky | #7CC8F2 |

`mus_skein` is fast plucked strings with a rising whistle each time the player takes a line.

## 4. Daily life and culture

Every knot is tied by one person and checked by another, and both names go on a tag. People here do not say "trust me." They say "check mine." Newcomers think this is cold. It is the opposite, and it is worth hearing in the same week that Caelen trusts Corin.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| npc_juno_marl | Juno Marl | head rigger | map_riggers_loft | terse, exact, hums | a second pair of hands |
| npc_kip | Kip | line-runner, 13 | map_skein | second fastest person he has ever met, as of today | a rematch with Tessa |
| npc_mother_abalone | Mother Abalone | pearl diver, 60s | map_skein | can hold her breath through any argument | her grandson to come down for supper |
| npc_gus | Gus | relay-minder | map_relay_top | afraid of heights, too proud to say so | to be asked to do anything on the ground |

## 6. Services

| service | detail |
|---|---|
| rest | hammocks, free, 80% HP and MP |
| save | the tag board, where the player ties on a name |

| item_id | shop | price | from |
|---|---|---|---|
| prism_fangs | Riggers' Loft | 2400 | b15 |
| reef_crushers | Riggers' Loft | 2600 | b15 |
| reefbreaker | Riggers' Loft | 2700 | b15 |
| prismscale_harness | Riggers' Loft | 2200 | b15 |
| bell_anklet | Riggers' Loft | 1600 | b15 |
| it_smoke_shell | Riggers' Loft | 50 | b15 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b15 | busy | two lines down before the festival; side quest opens |
| after sq_zip_line_showdown | strung | every line runs both ways for the party |
| after b16 | watchful | red lamps on the southern horizon; lookouts in pairs |
| b17 | on watch | lookouts in pairs; new tags on every knot |
| b30 | free | a new line to Driftlight, named Tessa's Run |

## 8. Story beats here

None required. If the player visits between b15 and b16, Corin sits at Relay Top looking south. Talked to, he makes a joke about the view. It is not one of his better ones.

## 9. Side quests here

### sq_zip_line_showdown: The Zip-Line Showdown

| field | value |
|---|---|
| giver | npc_juno_marl |
| opens / closes | b15 / b18 |
| needs in party | tessa, ellie |
| recommended level | 29 |
| reward | festival_ribbon |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_skein | The relay has stopped right before the festival. The lantern lines are down. | Juno spoken to |
| 2 | map_shoals_towers | Tessa rides from tower to tower restringing three wires. Lean left and right to avoid gulls; grab the hook at each end. | three wires strung |
| 3 | map_relay_top | Battle: en_storm_elemental x3, nesting in the relay. | battle won |
| 4 | map_relay_top | Juno checks Tessa's knots and has Tessa check hers. Two names on one tag. | tag tied |
| 5 | map_shoals_flats | Ellie calls seabirds to guide the lanterns. Draw a path in the sky with the movement control. | lanterns away |

**If played after b16.** The lines were cut on the red night. Juno wants them back up, and the villages hold a second Lantern Night in defiance. Same steps, new dialogue, and the lanterns spell nothing at all. They are simply lit.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_sk_01 | map_skein | it_golden_mango x3 | lowest platform, reached only from the highest |
| ch_sk_02 | map_relay_top | 1000 marks | after the quest, with lines running both ways |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| npc_juno_marl | b15 | "Don't trust me. Check mine. Then I'll check yours. *That's* trust." |
| npc_kip | race | "Nobody's faster than me. Nobody was. Who IS that?" |
| npc_gus | any | "Lovely up here. Lovely. I'm holding this post because I like it." |
| npc_mother_abalone | after b16 | "Hold your breath, child. Then let it go. That's all anyone can do in a bad sea." |

## 12. Ties to other places

- Supplies rope to every harbor, including Gullrest, where Mags has opinions about it.
- The relay towers are Tidewright work, and Jen can date them from the prism shapes in Prism Deep.

## 13. Invented for this document

The village, the double-knot custom, the one-way lines and every resident. The zip-lines, the relay fault, the quest and its reward are from the original design.
