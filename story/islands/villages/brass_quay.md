---
doc_type: settlement
id: brass_quay
name: Brass Quay
island: port_brass
kind: harbor city
population: 4000
beats: [b06, b07]
services: [inn, general_shop, armory, harness_maker, save]
side_quests: [sq_great_canopy_race, sq_clockwork_parrot_chorus]
first_visit_level: 5
music: mus_port_brass
---
# Brass Quay

## 1. Overview

The biggest town so far and the crossroads of the game. Players come back here more than anywhere else, so it is built around short loops: from the docks to the shops, inn and save point is under twenty seconds of walking.

## 2. Layout and maps

Three levels joined by stairs and a tram: docks at the waterline, the plaza above them, the painted terraces above that. The awnings form a second street over the first, and Tessa treats it as the real one.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_brass_quay_docks | The Docks | town | 60x30 | map_brass_quay_plaza, map_port_brass_spit | cranes, Dyers' steps, ferry office, *Marigold* memorial |
| map_brass_quay_plaza | Teapot Plaza | town | 45x40 | map_brass_quay_docks, map_brass_quay_terraces, map_bell_tower, map_salt_cellar_inn, map_guild_hall, map_quay_armory | market, neon awnings, fountain shaped like a teapot |
| map_brass_quay_terraces | The Terraces | town | 45x40 | map_brass_quay_plaza, map_odalys_shop, map_port_brass_hills | homes, Dyers' street, rooftop route |
| map_bell_tower | The Bell Tower | interior | 14x40 | map_brass_quay_plaza, map_undertow_entry | parrot chimes above, sealed cellar below |
| map_guild_hall | Guild Hall | interior | 24x18 | map_brass_quay_plaza | contract desk, notice board, long bar |
| map_salt_cellar_inn | The Salt Cellar | interior | 18x14 | map_brass_quay_plaza | inn |
| map_quay_armory | Brill and Daughter | interior | 16x12 | map_brass_quay_plaza | weapons, armor and dog harnesses |
| map_odalys_shop | Odalys's Ribbons | interior | 14x12 | map_brass_quay_terraces | dye vats, ribbon racks, Tessa's room upstairs |

## 3. Look and sound

By day, sun on plaster and washing lines. By night the neon turns the wet cobbles pink and cyan. On the Dyers' street the gutters run a different color each day of the week.

Uses the island palette. Ambient sound is hawkers, ticking and, from the end of b07, the tower bells. The parrot chime above them stays silent until `sq_clockwork_parrot_chorus` is done.

## 4. Daily life and culture

Breakfast is bought, never cooked. Business is shouted. A deal is closed by both people signing and then eating something fried. Children work as runners from the age of eight and are fiercely protected by the Couriers. Lateness is forgiven, but losing a parcel is not.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| odalys | Odalys | ribbon-dyer, Tessa's mother | map_odalys_shop | brisk, colorful, worries by tidying | Tessa home for one whole supper |
| npc_brill | Brill | armorer | map_quay_armory | honest to the point of losing sales | customers who read the label |
| npc_nettie_brill | Nettie Brill | harness maker, 16 | map_quay_armory | adores dogs, ignores their owners | to measure Sophie properly |
| npc_captain_fenn | Fenn Copperjaw | head of the Salvors, runs the bar | map_guild_hall | grand, sentimental, technically retired | to be asked about the old days |
| npc_quill_courier | Quillon | rival courier, 14 | map_brass_quay_plaza | smug, fast, fair | to beat Tessa once |
| npc_professor_chime | Professor Chime | bell-keeper | map_bell_tower | hums instead of finishing sentences | his birds in tune |
| npc_widow_teague | Hanna Teague | ferry office clerk | map_brass_quay_docks | careful, kind; one of the eleven Dario saved | to thank Dario's brother, who avoids her |
| npc_salt_and_lime | Salt and Lime | innkeepers, brothers | map_salt_cellar_inn | bicker in perfect rhythm | the last word |

## 6. Services

| service | detail |
|---|---|
| inn | The Salt Cellar, 40 marks |
| save | teapot fountain in the plaza |
| discount | 15% off everything in Port Brass for good, after sq_great_canopy_race |

| item_id | shop | price | from |
|---|---|---|---|
| it_mango | market | 20 | b06 |
| it_coconut_water | market | 40 | b06 |
| it_aloe_salve | market | 25 | b06 |
| it_wake_up_bell | market | 30 | b06 |
| it_sun_pepper | market | 120 | b06 |
| it_smoke_shell | market | 50 | b06 |
| it_cove_stew | market | 90 | b07 |
| brassrim_sunguard | Brill and Daughter | 480 | b06 |
| brass_fangs | Brill and Daughter | 420 | b06 |
| quilted_vest | Brill and Daughter | 260 | b06 |
| riveted_mail | Brill and Daughter | 320 | b06 |
| dockhand_harness | Brill and Daughter | 300 | b06 |
| copper_band | Brill and Daughter | 250 | b06 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b06 | half awake | lively plaza, silent Dyers' street; Odalys folds the same ribbon again and again |
| b07 start | sinking | more stalls stand in neat rows; nobody haggles |
| b07 end | cured | everyone talks at once; prices normal; side quests open |
| after sq_great_canopy_race | record | Tessa's time is painted on the plaza wall |
| after sq_clockwork_parrot_chorus | in tune | the chime plays at sunset; the glowing town tribute stands on the tower |
| b17 | dimmed | half the neon is off; Odalys signs the receipt a second time; Hanna Teague asks where Corin is, and is told |
| b30 | free | the parade |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b06 | docks to terraces | A chase in three short screens. The Magpie runs, Tessa passes it, waves, and comes back. Corin is leaning on a crane, clapping. He tosses Ellie a spare chain that matches his own. Then the fountain. |
| b06 | ribbon shop window | Tessa stops smiling for the length of one breath, and leads them on. |
| b07 | bell tower, then ribbon shop | The bells ring. Odalys asks why it is so late. She lends the core for the harbor and gives the second First Voice. Tessa signs for it in her courier book. |
| b07 | Dyers' street, evening | The street goes grey for a few minutes. Everyone slows except Tessa. |

## 9. Side quests here

### sq_great_canopy_race: The Great Canopy Race

| field | value |
|---|---|
| giver | npc_quill_courier |
| opens / closes | b07 end / b18 |
| needs in party | tessa |
| recommended level | 8 |
| reward | feather_boots, 15% Port Brass discount |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_brass_quay_plaza | Accept Quillon's challenge: carry a glass jar of brass-pollen to the ferry before it leaves. | contract signed |
| 2 | map_brass_quay_terraces | Run the rooftop route. Jump gaps, pick awnings that bounce, avoid those that tear. Target time 75 seconds; missed jumps cost time but never end the race. | end of terrace |
| 3 | map_brass_quay_plaza | Three parcels fall from Quillon's bag. Catch them with Ribbon Call critters. Helping costs four seconds and is the right thing to do. | parcels caught |
| 4 | map_brass_quay_docks | Hand the jar to Hanna Teague at the ferry. | under 75 seconds, retry freely |

**Why it matters.** The pollen is medicine for Fernhollow, and the player meets the person who receives it.

### sq_clockwork_parrot_chorus: The Clockwork Parrot Chorus

| field | value |
|---|---|
| giver | npc_professor_chime |
| opens / closes | b07 end / b18 |
| needs in party | ellie; corin until b16 |
| recommended level | 9 |
| reward | harmonic_tuner, 200 marks |
| Hope Gauge | 6 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_bell_tower | The birds have lost their tuning crystal and three notes have wandered off. Each note is a small glowing bird that repeats its own sound. | Professor spoken to |
| 2 | map_brass_quay_docks | Note one sits on a grumpy crab in a bandit's hat. Battle: en_dock_bandit x2, en_stray_crab_bot x2, or feed the crab an it_mango. | first note |
| 3 | map_brass_quay_terraces | Note two is in Odalys's washing. Follow the sound with the volume rising as the player gets closer. | second note |
| 4 | map_guild_hall | Note three has learned a rude song from Captain Fenn. Play three notes back to it in order. | third note |
| 5 | map_bell_tower | Corin races Ellie up the stairs. He is ahead, and slows down at the last flight so that she wins. | crystal placed |

**Why it matters.** It is the happiest Corin ever is, and Ellie may mention the race in b25 if it happened. **If played after b16,** Ellie climbs alone and finds two old sets of initials cut into the top step, C and D, for Corin and Dario. The reward is the same.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_bq_01 | map_brass_quay_terraces | 150 marks | awning route |
| ch_bq_02 | map_guild_hall | it_smoke_shell x2 | Corin's `harbor_shortcut` behind the bar |
| ch_bq_03 | map_bell_tower | it_storm_broth x1 | top balcony after the chorus quest |

**The memorial.** A bronze ferry wheel on the docks lists the *Marigold* dead. The last name is Dario's. Fresh marigolds appear every week. Hanna Teague leaves them, and Corin has never found out who does.

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| npc_brill | shop | "That one's overpriced. I know, I priced it." |
| npc_captain_fenn | b06 | "Pirates? In *my* guild hall? Sit down, have a drink, mind your purse." |
| odalys | b06, Quieted | "If you like, dear." |
| odalys | b07, cured | "Tessa. You're filthy, you're late, and you are never, ever to stop. Come here." |
| odalys | b07, First Voice | "Whoever you are out there, somebody saved you a plate." |
| npc_widow_teague | b08 on | "That boy with the hooks. Does he eat? Somebody should ask him if he eats." |
| npc_quill_courier | after the race | "I let you win." (pause) "Nobody believes me either." |

## 12. Ties to other places

- Buys salvage from Gullrest and pretends not to know where it came from.
- Sends brass-pollen to Fernhollow and parts to Glasswater.
- One of the neon bottles in `sq_messages_in_neon_bottles` is addressed to Hanna Teague.

## 13. Invented for this document

The city name, guild customs, Teapot Plaza, Hanna Teague's link to the *Marigold* and all residents except Odalys. Both quests are from the original design, as are the discount and the glowing tribute.
