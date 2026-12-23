---
doc_type: progression
id: progression
name: Progression, items and rewards
---
# Progression, items and rewards

This document shows how each island builds on the one before, and defines everything that more than one island uses: levels, state changes, ship upgrades, items, shared gear and treasure cays. All numbers are starting values for tuning.

## 1. What each island adds

Each row needs what is in the rows above it. Nothing is taught twice, and nothing is dropped.

| order | island_id | new in battle | new in exploring | new in the story | way on to the next island | field skills used |
|---|---|---|---|---|---|---|
| 1 | verbena_cay | weaknesses, cover, guard_break | paths by scent, moving heavy things | the Static, siphons, a core lent | Seedlight path through the fog | scent_trail, heavy_haul |
| 2 | port_brass | swapping, slow and stun, Sea-Syncs with Corin | rooftops, back doors, water levels | the siphons are one plan; immunity suspected | the *Windrunner* and paddle engine | canopy_vault, harbor_shortcut |
| 3 | mistwood_isle | two teams, enemies that regrow | befriending instead of fighting | the Sun-Key legend | reef keel | friend_to_everyone |
| 4 | crownhaven_atoll | time magic, changing weaknesses | lifting gates, reading old panels | Varek named; Kindling explained; relay built | storm prow | heavy_lift, decode |
| 5 | starlight_shoals | bound and Null Decree | diving bell, zip-lines | the betrayal; the relay lost | the chart opens in b17 | all |
| 6 | obsidian_channel | Bind-Arc, fighting while locked | none | the sacrifice; the barrier opens | the ship drifts through | all |
| 7 | mount_ignis | rotating the whole crew, the Set meter | every skill once more | the rescue, the key let go | the voyage home | all, one each |

## 2. Level curve

A party member needs `6 * level * level + 14 * level` XP to go up from their current level. Every member receives full XP from every battle, whether active or on the bench. A side quest gives half of the XP needed for its recommended level, and each main story beat gives a quarter of the XP needed for the current level.

| island | enter at | leave at (target) | battles placed | reached |
|---|---|---|---|---|
| Verbena Cay | 1 | 5 | 13 | 6 |
| Port Brass | 5 | 11 | 17 | 12 |
| Mistwood Isle | 11 | 17 | 17 | 17 |
| Crownhaven Atoll | 17 | 24 | 19 | 24 |
| Starlight Shoals | 24 | 31 | 19 | 30 |
| The Obsidian Channel | 31 | 35 | 18 | 36 |
| Mount Ignis | 35 | 42 | 24 | 45 |


"Reached" is the calculated level for a player who fights every placed encounter once and does the quests that are open on a first visit. Players who skip optional battles arrive one or two levels lower, which the game allows for. If a later test shows a gap, change the number of times an encounter is placed before changing anything else.

## 3. State changes and the canon flags behind them

Settlement documents say "from beat b05" and so on. This table gives the flag to test for each one. All flags are defined in `story_canon.md`.

| state key | canon flag | where it is used |
|---|---|---|
| b01 | game_started | Verbena Cay |
| b02 | static_seen | Verbena Cay |
| after b03 | caelen_joined | Verbena Cay side quests |
| end of b04 | core_verbena_awake | Verbena Cay cured |
| b05 | core_verbena_lent | Lantern Cove shop, leaving the island |
| b06 | port_brass_open | Port Brass, first visit |
| b07 start | corin_joined | Port Brass |
| b07 end | core_port_brass_lent | Port Brass cured, side quests |
| b08 | core_port_brass_lent | Gullrest open |
| b08 end | windrunner_gained | sea chart |
| b09 | windrunner_gained | Fernhollow, first visit |
| b10 end | core_mistwood_lent | Mistwood cured, basket lift |
| b11 | ship_reef_keel | Crownhaven, first visit |
| b12 end | core_crownhaven_lent | Crownhaven cured, side quests, Tangled Aqueduct |
| b13 | relay_built | Glasswater |
| b14 | starlight_open | sea chart |
| b15 | starlight_open | Starlight Shoals, first visit |
| b15 end | core_starlight_lent | festival, side quests |
| after b16 | corin_left | every settlement: remove Corin |
| b17 | free_roam_open | every island's tired state |
| b18 end | point_of_no_return | close every island but Mount Ignis |
| b21 | ignis_landed | Ash Beach |
| b22 start | ignis_landed | Cinder Landing silent |
| b22 end | ellie_magic_restored | shop, side quests |
| b23 | ellie_magic_restored | Ashmere |
| b26 | corin_turned_back | way down closed |
| b27 end | set_started | cut-ins |
| b29 end | world_awake | everyone wakes |
| b30 | sun_key_released | epilogue state of every island |

A state that begins with a beat tests a flag that is already set when the beat starts. A state marked "end" tests a flag that the beat sets. When a side quest is finished its own flag is set: the quest id followed by `_done`.

## 4. Ship upgrades

The canon (1.7) defines these. This is what each opens in the island documents.

| ship upgrade | from | opens |
|---|---|---|
| ship_paddle_engine | b08 | Mistwood Isle, open sea |
| ship_reef_keel | b10 | Crownhaven Atoll |
| ship_storm_prow | b12 | Starlight Shoals from b14, the Obsidian Channel from b17 |
| ship_glider_sails | b15 | the two near treasure cays |
| sky_thruster_part | sq_rogue_blueprint | dry sandbars: chests ch_vc_05 and ch_ch_05 |
| sea_glass_map | sq_sunken_lighthouse | the two far treasure cays |

From b16 only one of the four core upgrades works at a time. The player picks it on the sea chart.

## 5. Treasure cays

Tiny one-screen islands with a single chest and one thing to look at. They close with every other island in b18.

| cay_id | map_id | name | needs | what is there | contents |
|---|---|---|---|---|---|
| cay_teakettle | map_cay_teakettle | Teakettle Cay | ship_glider_sails | a rock that whistles | it_pearl_dew x1 |
| cay_long_nap | map_cay_long_nap | Long Nap Cay | ship_glider_sails | one hammock, nobody's; Sophie takes it | 1500 marks |
| cay_marigold | map_cay_marigold | Marigold Cay | sea_glass_map | wild marigolds around a small lifebuoy | wellkeepers_sash |
| cay_first_step | map_cay_first_step | First Step Cay | sea_glass_map | a Tidewright footprint in stone, child-sized | it_pearl_dew x2 |

## 6. Consumables

Money is counted in marks, brass coins with a rising sun on one side.

| item_id | name | effect | price |
|---|---|---|---|
| it_mango | Sun Mango | heals one ally 60 HP | 20 |
| it_golden_mango | Golden Mango | heals one ally 250 HP | 80 |
| it_pumpkin_loaf | Pumpkin Loaf | heals one ally 100 HP | 35 |
| it_cove_stew | Cove Stew | heals all allies 80 HP | 90 |
| it_storm_broth | Storm Broth | heals all allies 300 HP | 320 |
| it_coconut_water | Coconut Water | restores 20 MP to one ally | 40 |
| it_reef_tonic | Reef Tonic | restores 70 MP to one ally | 150 |
| it_pearl_dew | Pearl Dew | restores one ally's HP and MP completely | not sold |
| it_aloe_salve | Aloe Salve | cures blind and guard_break | 25 |
| it_wake_up_bell | Wake-Up Bell | cures sleep, stun and slow | 30 |
| it_driftglass | Driftglass Bead | cures bound | 60 |
| it_sun_pepper | Sun Pepper | revives one fallen ally at 30% HP | 120 |
| it_cinder_ointment | Cinder Ointment | one ally takes 50% less fire damage for one battle | 140 |
| it_smoke_shell | Smoke Shell | escape any battle that is not a boss | 50 |

## 7. Shared armor and accessories

Personal weapons and quest rewards are in `characters/01_ability_and_gear_registry.md`. These are the pieces anyone with the right tag can wear.

| gear_id | name | slot | tag | bonus | first found | price |
|---|---|---|---|---|---|---|
| quilted_vest | Quilted Vest | armor | light | defense +7, resistance +7 | port_brass | 260 |
| riveted_mail | Riveted Mail | armor | heavy | defense +10, resistance +4 | port_brass | 320 |
| dockhand_harness | Dockhand Harness | armor | dog_harness | defense +9, resistance +4 | port_brass | 300 |
| fernweave_robe | Fernweave Robe | armor | light | defense +12, resistance +13 | mistwood_isle | 620 |
| moss_mantle | Moss Mantle | armor | light | defense +13, resistance +17 | mistwood_isle | 980 |
| ceiba_plate | Ceiba Plate | armor | heavy | defense +17, resistance +8 | mistwood_isle | 760 |
| barkhide_harness | Barkhide Harness | armor | dog_harness | defense +15, resistance +8 | mistwood_isle | 700 |
| glassthread_coat | Glassthread Coat | armor | light | defense +17, resistance +21 | crownhaven_atoll | 1200 |
| palace_cuirass | Palace Cuirass | armor | heavy | defense +25, resistance +14 | crownhaven_atoll | 1450 |
| glass_clasp_harness | Glass-Clasp Harness | armor | dog_harness | defense +22, resistance +14 | crownhaven_atoll | 1300 |
| pearlweave | Pearlweave | armor | light | defense +23, resistance +28 | starlight_shoals | 2100 |
| lagoon_plate | Lagoon Plate | armor | heavy | defense +33, resistance +20 | starlight_shoals | 2400 |
| prismscale_harness | Prismscale Harness | armor | dog_harness | defense +29, resistance +21 | starlight_shoals | 2200 |
| cinderproof_cloak | Cinderproof Cloak | armor | light | defense +30, resistance +36, fire damage -25% | mount_ignis | 3600 |
| obsidian_plate | Obsidian Plate | armor | heavy | defense +43, resistance +27, fire damage -25% | mount_ignis | 4200 |
| emberhide_harness | Emberhide Harness | armor | dog_harness | defense +38, resistance +28, fire damage -25% | mount_ignis | 3800 |
| copper_band | Copper Band | accessory | any | max_hp +25 | verbena_cay | 250 |
| bell_anklet | Bell Anklet | accessory | any | immune to stun | port_brass | 1600 |
| static_ground_pin | Static Ground Pin | accessory | any | static damage -25% | crownhaven_atoll | 1100 |
| lava_glass_ring | Lava-Glass Ring | accessory | any | fire damage -40% | mount_ignis | 2800 |
| wellkeepers_sash | Wellkeeper's Sash | accessory | any | all stats +5 | cay_marigold | not sold |

## 8. Side quests in one table

| quest_id | island | settlement | opens | closes | needs | hope | reward |
|---|---|---|---|---|---|---|---|
| sq_runaway_shell_bots | verbena_cay | windmill_rise | after b03 | b18 | ellie, champ | 3 | shell_charm, 60 marks, better nets for Lantern Cove |
| sq_missing_bone_cracker | verbena_cay | windmill_rise | after b03 | b18 | sophie, caelen | 3 | ironwood_collar, free inn at Lantern Cove for good (from b05) |
| sq_great_canopy_race | port_brass | brass_quay | b07 end | b18 | tessa | 3 | feather_boots, 15% Port Brass discount |
| sq_clockwork_parrot_chorus | port_brass | brass_quay | b07 end | b18 | ellie; corin until b16 | 6 | harmonic_tuner, 200 marks |
| sq_dino_sitting_duty | mistwood_isle | fernhollow | b10 | b18 | kate | 3 | raptor_whistle, access to map_berry_grove |
| sq_tangled_aqueduct | mistwood_isle | high_ceiba | after b12 | b18 | ellie, levi, jen | 3 | emerald_seed |
| sq_kings_lost_shanty | crownhaven_atoll | kingsreach | b12 | b18 | levi, jen | 3 | royal_signet, a scene with the King and Queen |
| sq_rogue_blueprint | crownhaven_atoll | glasswater | b12 | b18 | jen, caelen | 3 | sky_thruster_part |
| sq_messages_in_neon_bottles | starlight_shoals | driftlight | b15 | b18 | champ | 8 | starlight_lantern |
| sq_zip_line_showdown | starlight_shoals | skein | b15 | b18 | tessa, ellie | 3 | festival_ribbon |
| sq_sunken_lighthouse | obsidian_channel | last_light_rock | b17 | b18 | none | 3 | sea_glass_map, tide_core_shard |
| sq_lava_lizard_friend | mount_ignis | cinder_landing | b22 end | b26 | kate | 3 | caldera_heartstone |
| sq_echoes_of_the_tide_lock | mount_ignis | ashmere | b22 end | b26 | ellie | 6 | unbreakable_shield; `unbreakable_ward` becomes usable from b27; the brightest ending |


The five First Voices give 50 points in the main story. All thirteen quests together give 50 more, for a full gauge of 100. The rules for the gauge, the Set meter and the endings are in canon 3.2 and 3.3.

## 9. Marks earned against marks needed

| island | marks from battles, bosses and chests | cost of one of every piece of gear sold there |
|---|---|---|
| Verbena Cay | 723 | 0 |
| Port Brass | 2818 | 2030 |
| Mistwood Isle | 5000 | 3960 |
| Crownhaven Atoll | 8669 | 11150 |
| Starlight Shoals | 13936 | 23800 |
| The Obsidian Channel | 14467 | 0 |
| Mount Ignis | 27869 | 14400 |

A player outfits the active four, not everyone, so roughly half of a shop's stock is enough. Starlight Shoals is meant to feel expensive on the first visit. The marks earned in the open part of the Obsidian Channel pay for the rest, because the player can still sail back and shop until the point of no return in b18.

