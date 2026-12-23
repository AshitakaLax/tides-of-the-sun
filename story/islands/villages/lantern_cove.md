---
doc_type: settlement
id: lantern_cove
name: Lantern Cove
island: verbena_cay
kind: fishing village
population: 45
beats: [b01, b02, b05, b30]
services: [inn, general_shop, save]
side_quests: []
first_visit_level: 1
music: mus_verbena_cay
---
# Lantern Cove

## 1. Overview

Ellie's home village: a crescent of stilt cottages around a shallow bay hung with glass lanterns. It opens the game and closes it. The player should be able to name five people who live here before anything goes wrong.

## 2. Layout and maps

The beach runs north to south. The pier and net-sheds are in the middle, the shop and inn face them, Ellie's cottage is at the quiet south end and the lighthouse stands on the southern headland.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_lantern_cove | Lantern Cove | town | 50x40 | map_verbena_shallows, map_verbena_hill_road, map_verbena_north_path, map_odile_cottage, map_hammock_house, map_net_and_needle, map_cove_lighthouse, map_cave_landing (by skiff) | beach, pier, net-sheds, lantern lines, skiff mooring |
| map_odile_cottage | Gran Odile's Cottage | interior | 16x12 | map_lantern_cove | kitchen, Ellie's loft, two dog beds pushed together, chart table left by her parents |
| map_hammock_house | The Hammock House | interior | 16x14 | map_lantern_cove | inn; six hammocks and a stew pot |
| map_net_and_needle | Net and Needle | interior | 12x10 | map_lantern_cove | general shop |
| map_cove_lighthouse | Cove Lighthouse | interior | 12x20 | map_lantern_cove | Bastian's rooms, an empty shield hook on the wall, spiral stair, lamp room with a view of the whole island |

## 3. Look and sound

Weathered teal and coral paint, red tile roofs, porch steps that end in sand. Hundreds of small glass lanterns hang on lines across the bay: amber for people at home, blue for people at sea. At night the water doubles them.

Uses the island palette plus lantern amber #FFC764 and lantern blue #6FB7FF. Ambient sound is small waves, rope creak and one badly tuned guitar from the inn porch.

## 4. Daily life and culture

Boats go out before dawn and are back by noon. Afternoons are for mending. Everyone eats supper outdoors at one long table when the weather allows, and arguments wait until after pudding. The village has no mayor. Decisions happen at that table, slowly and out loud, which is exactly the kind of mess Varek cannot stand.

**Lantern custom.** Your lantern is lit by somebody else, never by yourself. Ellie lit her parents'. In b05 Gran Odile lights Ellie's. The harbor calls that being lent to the sea.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| gran_odile | Gran Odile | Ellie's grandmother, Wellkeeper | map_odile_cottage | brisk and loving; gives affection as orders | her family around one table again |
| bastian | Bastian | retired lighthouse keeper, last Warden | map_cove_lighthouse | few words, long pauses, dry | to have done right by the boy |
| npc_benno | Benno Tack | innkeeper | map_hammock_house | large, soft-voiced, proud of his stew | someone to finish the pot |
| npc_philippa | Philippa Reed | shopkeeper | map_net_and_needle | counts everything twice, gives children the extra | a proper cash box |
| npc_old_siro | Siro | oldest fisher | map_lantern_cove | tells every story as if it were a tide report | to be asked for one more story |
| npc_wren | Wren | girl of 7 | map_lantern_cove | copies everything Ellie does | to be allowed on the skiff |
| npc_ines_and_cal | Ines and Cal | young net-menders, newly married | map_lantern_cove | finish each other's sentences | to agree on a boat name |


## 6. Services

| service | detail |
|---|---|
| inn | The Hammock House, 10 marks. Free for good after sq_missing_bone_cracker. Restores HP and MP. |
| save | the harbor bell on the pier |
| shop | Net and Needle; until b05 Wren minds the counter and only knows the price of mangoes |

| item_id | price | from |
|---|---|---|
| it_mango | 20 | b02 |
| it_coconut_water | 40 | b05 |
| it_aloe_salve | 25 | b05 |
| it_sun_pepper | 120 | b05 |

Weapons are not sold here. Nobody on Verbena Cay has ever needed one.

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b01 | ordinary | full color; six people to talk to |
| b02 | Quieted | half the village stands at its work and answers politely to everything; lanterns dim to grey; the children are frightened; eleven villagers who are still themselves have gone to the sea cave landing for glowing moss |
| b05 | cured | color returns; long-table supper; pier under repair |
| b08 | proud | a blue lantern hangs for each party member |
| b17 | tired | red lamps on the horizon; people sit down often; Gran Odile: "Then I lend it twice. Eat something." |
| b30 | free | rebuilt pier; every lantern lit; farewell scene |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b01 | shallows | See the island document. If the player walks up the beach first, Siro takes off his hat to the bird on her shoulder. |
| b02 | Gran Odile's kitchen | Gran is stirring an empty pot. "As you like," she says to every question. Ellie's compass brooch swings to the north point. |
| b05 | long table, then pier | Gran drops the spoon, swears mildly and hugs the dogs first. Caelen mends her door hinge, badly. She lends the core, gives her First Voice into the compass and lights a blue lantern. |
| b30 | pier | The party comes home. |

## 9. Side quests here

None start here. `sq_runaway_shell_bots` pays the village with upgraded nets: afterward the net-sheds are full, and Philippa adds `it_cove_stew` at 90 marks.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_lc_01 | map_cove_lighthouse | it_mango x2 | top of the stair |
| ch_lc_02 | map_odile_cottage | 30 marks | Ellie's own piggy bank; she says sorry to it |
| ch_lc_03 | map_lantern_cove | it_golden_mango x1 | buried under the net-shed, found with `scent_trail` |

**Small secret.** The chart table in the cottage has a pencil line leading south from Verbena Cay that stops at the edge of the paper, with a question mark in her father's hand. The rest of that chart is in the tent at Cinder Landing.

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| npc_old_siro | b01 | "Tide's low, wind's fair, and my knee says trouble. My knee's been wrong twice. In sixty years." |
| npc_old_siro | b02 | "As you like." |
| npc_old_siro | b05 | "Where was I? The knee. I was right about the knee." |
| npc_wren | b02 | "I asked Mama if I could have cake for supper and she said yes. She just said *yes*. Ellie, I don't want it." |
| gran_odile | b05 | "I'll not have it said I sent you off hungry, unlit, or in the wrong shoes." |
| gran_odile | b05, First Voice | "Come home when you're ready. The door's open." |
| bastian | b05 | "He'll tell you he's fine. ...He is very truthful. Watch for the pause." |
| npc_benno | b08 | "Sixth bowl's on the house. So were the first five. I'm not a good businessman." |

## 12. Ties to other places

- Windmill Rise sends flour down and gets fish back by the same donkey.
- Benno buys his chili from Fernhollow traders, who have been late since the sea dimmed.
- Siro threw a bottle into the sea fifty years ago with a question for a girl in Fernhollow. It turns up in `sq_messages_in_neon_bottles`.

## 13. Invented for this document

The village name, the lantern custom, the long table and every resident except Gran Odile and Bastian, who are from the canon.
