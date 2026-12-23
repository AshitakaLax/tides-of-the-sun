---
doc_type: island
id: port_brass
name: Port Brass
order: 2
act: 1
beats: [b06, b07, b08]
level_in: 5
level_out: 11
settlements: [brass_quay, gullrest]
dungeon: undertow_clockworks
boss: boss_crane_colossus
core: core_port_brass
side_quests: [sq_great_canopy_race, sq_clockwork_parrot_chorus]
music: mus_port_brass
portrait_backdrop: Tessa.jpeg
---
# Port Brass

## 1. Overview

After sixty people and a goat, four thousand people and a machine for everything. Port Brass is noisy, generous and slightly crooked. Every ship in the Sundered Indies passes through, so every rumor does too.

The island adds money, shops worth saving for, a party larger than four, and Corin. It is where the player gets the *Windrunner* and the map opens up. It must also make the player like Corin without reservation, because Starlight Shoals depends on it.

**The feeling to aim for:** being thirteen in a big city with friends who know the way.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | the maker's mark from Verbena Cay | proof that the siphons are one plan; `rule_kindled` first suspected when Tessa is not Quieted |
| battle | four fixed members | swapping members, `slow` and `stun`, robbers who run away with marks |
| exploring | paths found by the dogs | rooftop routes with `canopy_vault`, back doors with `harbor_shortcut` |
| ship | the skiff | the *Windrunner* with `ship_paddle_engine`, open-sea travel to Mistwood |
| people | Gran Odile's First Voice | the First Voice of `odalys` |
| party | four | Tessa and Corin join in b06 |

## 3. Geography and maps

A steep horseshoe of hills around the best natural harbor in the islands. Brass Quay fills the inside of the horseshoe in painted terraces. A long sandspit runs out from the western arm, where the shipbreakers' village of Gullrest stands on stilts among the hulls. Under the city lies the Undertow, a flooded Tidewright clockworks that still drives the cranes, the tram and the bell tower. Citizens believe their great-grandparents built it.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_port_brass_spit | The Long Spit | field | 60x20 | map_brass_quay_docks, map_gullrest | sand road between city and stilt village, wrecks, bandit toll |
| map_port_brass_hills | Copperback Hills | field | 40x40 | map_brass_quay_terraces | orchards, old cannon platform, view of Mistwood on a clear day |
| map_undertow_entry | Undertow: Bell Cellar | dungeon | 25x20 | map_bell_tower, map_undertow_gears | iron stair, pump room |
| map_undertow_gears | Undertow: The Gear Hall | dungeon | 45x40 | map_undertow_entry, map_undertow_canal | giant turning gears that are also floors |
| map_undertow_canal | Undertow: Tide Canal | dungeon | 40x30 | map_undertow_gears, map_undertow_well | water level puzzle, save point |
| map_undertow_well | Undertow: The Tide-Well | boss room | 26x20 | map_undertow_canal | Bellmetal Core, siphon, boss |

## 4. Look and sound

**Look.** Tessa's portrait shows it: terraces of coral, cream and mint houses with tiled roofs, striped awnings, wooden cranes with brass gears, tall ships, a white bell tower and cobbles that shine after rain. At night tubes of neon come on under the awnings in the shapes of fish, fruit and teapots.

| use | hex |
|---|---|
| plaster coral | #E9967A |
| plaster cream | #F5E3C0 |
| shutter mint | #7CC4A4 |
| brass | #C9962F |
| cobble | #8E8578 |
| harbor blue | #2C7DA0 |
| neon pink | #FF5FA2 |
| neon cyan | #4DE8FF |

**Weather.** Short warm showers and sudden sun. Every second evening visit is a neon night.

**Sound.** `mus_port_brass` is a quick son-style tune with trumpet, tres guitar and a ticking clock as percussion. `mus_gullrest` is the same tune slowed down on accordion. `mus_undertow` is gears in 5/4 time. `mus_theme_corin`, his fiddle jig, first plays here.

## 5. History and culture

Port Brass has no ruler. It has guilds: the Couriers, the Cranewrights, the Dyers, the Pilots and the Salvors, who will deny being pirates and offer you a drink. Anything can be settled by a contract, a race or a meal. A signature matters more here than an oath, which is why Tessa signing for the core is a serious act.

The city's sorrow is the *Marigold*, the ferry that went down two years ago (canon 1.6). Everyone knows the name of the young pilot who saved eleven people. Fewer remember that he had a little brother.

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| creeping | b06 | trade is slow; neon flickers; whole streets Quieted, the Dyers' street among them |
| peak | b07 start | cranes swing by themselves; the city drops to a murmur |
| cured | b07 end | the bells ring; everyone starts talking at once. That evening one street goes grey again for a few minutes and Tessa runs straight through it, unaffected |
| lent | b08 to b16 | healthy and rich in gossip |
| the Draw | b17 to b29 | see section 13 |
| free | b30 | ships from every island at the quay |

## 7. Main story beats

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b06 | map_brass_quay_docks, map_brass_quay_plaza, map_brass_quay_terraces | A clockwork Magpie, one of many sent out to collect Tidewright metal, steals the Tide-Compass. Tessa runs it down over the awnings and buries it in kittens. Corin applauds, gives Ellie a spare chain and sends Caelen backward into the fountain. | shops, party swapping, `canopy_vault` |
| b07 | map_bell_tower, all Undertow maps | The party goes under the bell tower and finds the same maker's mark. Caelen takes a blow meant for Corin, who is angry about it. Tessa and Corin catch the core as it tips, and it wakes. Odalys lends it, and Tessa signs for it. | gear floors, water levels, boss with parts |
| b08 | map_port_brass_spit, map_gullrest, map_windrunner_berth | Corin takes them to Gullrest and steps aboard his brother's ship for the first time in two years. That night a man with a covered lantern pays him on the pier. | the ship, the sea chart, camp scenes |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_great_canopy_race | brass_quay | b07 end | b18 | tessa | feather_boots |
| sq_clockwork_parrot_chorus | brass_quay | b07 end | b18 | ellie, and corin until b16 | harmonic_tuner |

Steps are in `villages/brass_quay.md`.

## 9. Dungeon: the Undertow Clockworks

**Site id:** `undertow_clockworks`. **Length:** 25 minutes. **Idea it teaches:** a machine has a rhythm, and so does a team.

| room | map_id | content |
|---|---|---|
| 1. Bell Cellar | map_undertow_entry | Corin's `harbor_shortcut` opens a hatch the guilds had forgotten. First parrots. |
| 2. Gear Hall | map_undertow_gears | Gears are moving floors. A lever reverses them. Tessa vaults to levers the others cannot reach. Three levers in total; the third opens the canal. |
| 3. Tide Canal | map_undertow_canal | Two valves set the water to low, middle or high. Chests at high, a tunnel at low, the way on at middle. Save point. |
| 4. The Tide-Well | map_undertow_well | The second siphon, with the same mark. Above it, a harbor crane has reached down through the ceiling to guard it. |

**A quiet detail.** In the canal room there is a pilot's chalk mark, a small D with a fish under it, showing the safe channel. Corin touches it as he passes and says nothing. It means something only after b08.

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_rogue_parrot | Rogue Clockwork Parrot | 6 | swift | 63 | 19 | 12 | 6 | 6 | 18 | wind | physical | wind | Repeat After Me: copies the last enemy ability | it_coconut_water 12% | 20 | 26 |
| en_dock_bandit | Dockside Bandit | 7 | grunt | 100 | 23 | 14 | 9 | 8 | 14 | physical | light | none | Pickpocket: steals 30 marks, then tries to flee | it_smoke_shell 15% | 25 | 30 |
| en_bandit_bruiser | Bandit Bruiser | 8 | tank | 179 | 26 | 15 | 17 | 9 | 11 | physical | wind | physical | Barrel Roll: power 130, 20% stun | it_cove_stew 10% | 40 | 43 |
| en_neon_moth | Neon Moth | 8 | swarm | 56 | 17 | 15 | 6 | 6 | 17 | light | nature | light | Flicker: 25% blind | it_aloe_salve 15% | 16 | 17 |
| en_gear_mite | Gear Mite | 9 | caster | 99 | 19 | 32 | 9 | 14 | 15 | static | water | static | Seize Up: 30% slow | it_reef_tonic 8% | 40 | 39 |
| miniboss_magpie | The Magpie | 6 | boss | 420 | 29 | 20 | 18 | 14 | 16 | wind | physical | wind | see phases | it_smoke_shell x2, 100% once | 300 | 307 |
| boss_crane_colossus | Crane Colossus | 10 | boss | 1180 | 41 | 31 | 26 | 22 | 21 | physical | wind | physical | see phases | it_storm_broth, 100% once | 740 | 520 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_pb_01 | map_port_brass_spit | en_dock_bandit x2, en_bandit_bruiser x1 | 3 | |
| enc_pb_02 | map_port_brass_hills | en_rogue_parrot x3 | 2 | optional |
| enc_pb_03 | map_undertow_entry | en_rogue_parrot x2, en_neon_moth x2 | 3 | |
| enc_pb_04 | map_undertow_gears | en_gear_mite x2, en_rogue_parrot x1 | 4 | |
| enc_pb_05 | map_undertow_canal | en_neon_moth x3, en_gear_mite x1 | 3 | |
| enc_pb_06 | map_undertow_canal | en_bandit_bruiser x2, en_dock_bandit x1 | 2 | bandits looting the canal; one can be talked out of it by Tessa |

### Mini-boss: The Magpie

A clockwork bird the size of a cart, on the terraces in b06. It hops between three awnings and dives. Attack the awning it is about to land on to make it fall and lose a turn. Tessa joins the battle in the second round.

### Boss: Crane Colossus

A dock crane whose hook, winch and lamp each act separately.

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 60% | The hook grabs one party member, who cannot act until 150 damage is dealt to the hook. | change targets |
| 2 | 60% to 25% | The winch drops cargo on everyone every third turn, with a visible count of 3, 2, 1. | `brace` and `wild_call_sea_turtle` |
| 3 | below 25% | It swings faster and loses 50% defense. `harbor_rivals`, the Caelen and Corin Sea-Sync, is offered here for the first time. | Sea-Syncs |

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_pb_01 | map_port_brass_spit | it_storm_broth x1 | inside a wreck, found by Champ |
| ch_pb_02 | map_port_brass_hills | 200 marks | under the old cannon |
| ch_pb_03 | map_undertow_gears | it_reef_tonic x1 | top gear, Tessa only |
| ch_pb_04 | map_undertow_canal | dockhand_harness | water at low |
| ch_pb_05 | map_undertow_canal | it_sun_pepper x2 | water at high |

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| arrival | the skiff ties up at the Dyers' steps |
| b08 onward | The *Windrunner* sails from Gullrest with the Bellmetal Core driving her paddles. Mistwood Isle appears on the chart. The reefs north of it still close off Crownhaven. |

Port Brass stays the best place to turn marks into gear until Crownhaven.

## 13. Return visits and epilogue

| when | state of the island |
|---|---|
| b09 to b16 | Healthy. After b14 Corin will not walk past the *Marigold* memorial unless Caelen is in the party. |
| b17 | The neon burns low and red lamps show on the horizon. Odalys hears the truth and says she would lend it again. Tessa has her countersign the receipt. |
| b18 to b29 | Closed once `point_of_no_return` is set. Stilled in b22, in the middle of a sentence, like everyone. |
| b30 | Tessa has her mother sign for the core: *Delivered.* Her father Remy is home with a ribbon on his wrist. The parade takes up nine streets. |

## 14. Invented for this document

The guild system, the Undertow's layout, Copperback Hills, the Long Spit, the enemies Bandit Bruiser, Neon Moth and Gear Mite, all map names and the chalk mark. Cobbled plazas, neon awnings, clockwork cranes, pirate guilds, parrots and bandits are from the original design. The dungeon, boss and ferry are from the canon.
