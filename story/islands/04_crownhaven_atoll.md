---
doc_type: island
id: crownhaven_atoll
name: Crownhaven Atoll
order: 4
act: 1
beats: [b11, b12, b13]
level_in: 17
level_out: 24
settlements: [kingsreach, glasswater]
dungeon: causeway_vault
boss: boss_warden_prime
core: core_crownhaven
side_quests: [sq_kings_lost_shanty, sq_rogue_blueprint]
music: mus_crownhaven
portrait_backdrop: Levi.jpeg, Jen.jpeg
---
# Crownhaven Atoll

## 1. Overview

A ring of coral with a city at each end and a mile of bridge between them. One city remembers everything and the other invents everything. Both are losing power.

Crownhaven ends Act I. The party reaches its full nine, the enemy gets a name and a reason, and Jen's relay lets the borrowed cores work as one. It is also the island where Corin is lost, in a room with nobody watching but the player.

**The feeling to aim for:** arriving somewhere grand and finding the grown-ups frightened.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | the maker's mark, the mural, Tessa's immunity | Varek's name and past; Kindling explained; the compass is the Needle; Corin's secret meeting |
| battle | two-team play | nine members, Levi's slow heavy hits, Jen's time magic, enemies with switching weaknesses |
| exploring | every field skill so far | `heavy_lift` and `decode` |
| ship | the reef keel | `ship_storm_prow` and `core_relay`, needed for Starlight Shoals |
| people | three First Voices | the First Voice of `king_alaric` |
| party | seven | Levi and Jen join in b11 |

## 3. Geography and maps

The atoll is a broken circle of reef eight kilometers across around a calm turquoise lagoon. Kingsreach stands on the high western islet, Glasswater on the low eastern one. The Causeway, a bridge of old white arches, carries a road and a hovering tram between them. Below its middle pier, under the water, is the vault that keeps both cities alight.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_crown_reef | Crown Reef | field | 50x40 | map_kingsreach_harbor | wading paths, wrecks, reef-stalkers |
| map_causeway | The Causeway | field | 90x16 | map_kingsreach, map_glasswater, map_vault_lift | arches, tram, broken pillars |
| map_vault_lift | Vault: Lift Hall | dungeon | 25x25 | map_causeway, map_vault_ring | old lift behind three locks |
| map_vault_ring | Vault: The Ring | dungeon | 50x50 | map_vault_lift, map_vault_archive, map_vault_core | round corridor of moving doors and lagoon windows |
| map_vault_archive | Vault: Archive | dungeon | 30x25 | map_vault_ring | drones, records, save point |
| map_vault_core | Vault: The Tide-Well | boss room | 28x22 | map_vault_ring | Tideglass Core, siphon, boss |

## 4. Look and sound

**Look.** Levi's portrait shows the stone side: towers with red roofs above a working harbor, bougainvillea, blue crystal lamps, a tram on tall arches. Jen's portrait shows the glass side from a white balcony: green-glass domes, brass ribs, crystal spires.

| use | hex |
|---|---|
| palace stone | #E6CFA5 |
| roof red | #B9543A |
| bougainvillea | #D6417B |
| royal blue | #274C8E |
| lagoon | #35B8C6 |
| glass green | #6CC7B0 |
| brass | #BF9440 |
| crystal cyan | #7DEBFF |

**Weather.** Clear and windy, with visible storm cloud on the southern horizon that is never remarked on until b14.

**Sound.** `mus_crownhaven` is one melody in two versions: brass band for Kingsreach, glass harmonica and clockwork for Glasswater. On the Causeway they play together. `mus_theme_varek` is heard here for the first time, only its bass line, under the King's confession.

## 5. History and culture

Crownhaven's rulers have a small amount of power and a large amount of ceremony. They command their own harbor and nobody else's. King Alaric's grandfather wrote that rule and Alaric has kept it. Eighteen years ago, on the Night of Open Water, keeping it cost 212 lives (canon 1.6). On the atoll it is spoken of as "the storm." Nobody mentions the captain who begged the King to decide for them.

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| creeping | b11 | power fails district by district; the King and Queen are Quieted by turns, an hour on and an hour off |
| peak | b12 | security drones treat everyone as intruders; the tram stops over the water |
| cured | b12 end | every lamp in both cities comes on, in daylight |
| lent | b12 to b16 | healthy; the storm on the horizon is closer |
| the Draw | b17 to b29 | see section 13 |
| free | b30 | Varek's hearing, Corin's return, Levi's farewell |

## 7. Main story beats

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b11 | map_kingsreach_harbor, map_throne_room, map_glasswater | Levi rows in as the party docks. A pillar falls in the throne room; he catches it, and Jen is under it finishing a sentence. | `heavy_lift`, `decode` |
| b12 | map_causeway, all Vault maps, map_throne_room | Jen reads the locks, Levi opens them. The core wakes under both their hands. The King names Varek, admits his part and lends the core. Jen builds the relay. | nine members, switching cores |
| b13 | map_glasswater, map_empty_workshop | The player controls Corin alone, then Jen. The beacon burns red. | a slow walk with no battle and one interaction |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_kings_lost_shanty | kingsreach | b12 | b18 | levi, jen | royal_signet |
| sq_rogue_blueprint | glasswater | b12 | b18 | jen, caelen | sky_thruster_part |

Steps are in `villages/kingsreach.md` and `villages/glasswater.md`.

## 9. Dungeon: the Causeway Vault

**Site id:** `causeway_vault`. **Length:** 35 minutes. **Idea it teaches:** security is not the same as safety.

| room | map_id | content |
|---|---|---|
| 1. Lift Hall | map_vault_lift | Three locks: a riddle for Jen, a weight for Levi, a keyhole only a ribbon-critter fits. |
| 2. The Ring | map_vault_ring | Doors open and shut in a pattern. Each terminal lets the player hold one door open, but closes another. There is always a way through without trapping anybody. |
| 3. Archive | map_vault_archive | Save point. Old fleet records with one captain's petition, refused, signed with a mark the party knows. |
| 4. The Tide-Well | map_vault_core | Fourth siphon. The guardian is the vault's own security machine. |

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_security_drone | Malfunctioning Security Drone | 18 | swift | 168 | 41 | 28 | 14 | 15 | 33 | light | static | light | Scan: next attack on the target cannot miss | it_wake_up_bell 15% | 143 | 93 |
| en_reef_stalker | Armored Reef-Stalker | 18 | tank | 385 | 48 | 28 | 34 | 18 | 17 | physical | nature | water | Shell Guard: takes the next hit for an ally | it_golden_mango 12% | 178 | 116 |
| en_brass_sentry | Brass Sentry | 19 | grunt | 255 | 48 | 29 | 21 | 19 | 25 | physical | water | physical | Halt: 25% stun | it_driftglass 12% | 158 | 100 |
| en_glass_wisp | Glass Wisp | 20 | caster | 216 | 35 | 62 | 18 | 28 | 25 | light | physical | light | Glare: 30% blind on all | it_reef_tonic 12% | 174 | 108 |
| en_siphon_tick | Siphon Tick | 21 | swarm | 143 | 36 | 32 | 14 | 13 | 30 | static | nature | static | Sip: drains 15 MP | it_coconut_water 20% | 96 | 58 |
| boss_warden_prime | Warden Prime | 23 | boss | 2840 | 78 | 60 | 55 | 46 | 36 | light | changes each phase | changes each phase | see phases | it_storm_broth x2, 100% once | 3496 | 1477 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_ch_01 | map_crown_reef | en_reef_stalker x2 | 4 | optional |
| enc_ch_02 | map_causeway | en_security_drone x2, en_brass_sentry x1 | 4 | |
| enc_ch_03 | map_vault_lift | en_brass_sentry x2, en_siphon_tick x2 | 2 | |
| enc_ch_04 | map_vault_ring | en_security_drone x2, en_glass_wisp x1 | 4 | |
| enc_ch_05 | map_vault_ring | en_siphon_tick x4 | 2 | |
| enc_ch_06 | map_vault_archive | en_glass_wisp x2, en_brass_sentry x1 | 3 | |

### Boss: Warden Prime

A security machine that has been ordered to protect the vault from everyone, including the people it was built for.

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 65% | Blue shutters: weak to physical, resists light and time. | Levi |
| 2 | 65% to 30% | Red shutters: weak to light, resists physical. Marks one member; the marked member takes double damage until someone covers them. | Jen, `over_here` |
| 3 | 30% to 0% | Changes shutters every 2 turns and calls 2 siphon ticks. | reading the enemy with `read_weakness` |

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_ch_01 | map_crown_reef | 700 marks | a sea chest from Levi's lost ship, washed in on the reef; he asks to carry it himself |
| ch_ch_02 | map_causeway | it_storm_broth x1 | under the tram line, `canopy_vault` |
| ch_ch_03 | map_vault_ring | glass_clasp_harness | behind the door that closes when you open the main one |
| ch_ch_04 | map_vault_archive | static_ground_pin | Jen decodes a drawer |
| ch_ch_05 | map_crown_reef | it_pearl_dew x1 | dry sandbar, needs `sky_thruster_part` |

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| b10 onward | the reef keel crosses Crown Reef |
| b12 | the Tideglass Core and the relay complete the storm prow; storm seas can be survived |
| b14 | the chart opens to Starlight Shoals |

## 13. Return visits and epilogue

| when | state of the island |
|---|---|
| b14 to b16 | Healthy. The King asks for news of the weather and means Varek. |
| b17 | Every second lamp is off to save power. The King hears that Varek holds the relay. He would lend it again, and asks them to tell Varek that he is sorry. |
| b18 to b29 | Closed once `point_of_no_return` is set. Stilled in b22. The King had just lit the lamp he promised to keep on. |
| b30 | Varek is brought before the King, who dismisses the guards and sits down beside him. Corin turns himself in. Levi and Jen sail. |

## 14. Invented for this document

The atoll's shape, the Causeway, the vault rooms, the fleet records, the enemies Brass Sentry, Glass Wisp and Siphon Tick and all map names. The twin cities, drones and reef-stalkers are from the original design. The vault, boss and confession are from the canon.
