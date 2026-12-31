# Progress

Read this after `BUILD_PROMPT.md`. It says what is finished and what comes next.

| # | milestone | status | branch | suggested release |
|---|---|---|---|---|
| 0 | Foundation | done | `milestone-0-foundation` | none |
| 1 | Verbena Cay | partial | `milestone-1-verbena-cay` | v0.1.0 |
| 2 | Port Brass | partial | `milestone-2-port-brass` | v0.2.0 |
| 3 | Mistwood Isle | partial | `milestone-3-mistwood-isle` | v0.3.0 |
| 4 | Crownhaven Atoll | partial | `milestone-4-crownhaven-atoll` | v0.4.0 |
| 5 | Starlight Shoals | in progress | `milestone-5-starlight-shoals` | v0.5.0 |
| 6 | Last sail and the Channel | not started |  | v0.6.0 |
| 7 | Mount Ignis | not started |  | v0.7.0 |
| 8 | Finale | not started |  | v0.9.0 |
| 9 | Finish | not started |  | v1.0.0 |

What comes next: milestone 5, Starlight Shoals. Milestones 1 to 4 are `partial` for one reason only:
nobody has listened to their music and sounds yet.

Status is `not started`, `in progress`, `partial` or `done`. Marking a milestone `done` switches on
the strict asset checks for it, so do that last.

## Rules of this file

- Every id in the design belongs to exactly one milestone below. In the checklists of milestones 1
  to 8, backticks mark an id that is assigned there, and nothing else. `tests/content/test_progress.gd` fails when an
  id is missing, listed twice or unknown, and `tools/assets/make_manifest.py` takes each asset's
  milestone from here.
- A place's later look or late-opening chest is listed in the milestone where it opens, as
  `place/state` or by its own id.
- Tick a line only when it is in the game and tested. Do not delete lines.

## Milestone 0: Foundation

- [x] Godot 4.8 project with the display, input and texture settings of section 4
- [x] `.gdignore` in the design, tool and document folders
- [x] Design documents converted to `data/`, repeatable, with checks against the documents
- [x] Test runner that exits nonzero on a failure, a crash or an empty test
- [x] Pixel font, window and button art, logo, launcher icons
- [x] Title screen stub: New Game, Continue, Exit, by touch, keyboard and gamepad
- [x] Debug option that opens a screen and saves a screenshot
- [x] `CLAUDE.md`, this file, `docs/DECISIONS.md`, `docs/ASSETS.csv`, `docs/android_build.md`
- [x] Android export preset without a key path or password
- [x] Release workflow and pull request workflow
- [x] Debug APK from the pull request's CI

## Milestone 1: Verbena Cay

### Plan

Each part leaves the game working and ends in a commit. Art and audio run beside the code and meet
it through `docs/ASSET_LAYOUT.md`.

1. **Rules without screens** (`scripts/party/`, `scripts/battle/`): party state, inventory, gear,
   levels, statuses, the ATB battle as plain objects, saves, and the battle simulator.
2. **Field** (`scripts/world/`, `tools/maps/`): the map builder, walking, collision, camera, exits,
   touch controls, and all 16 maps to walk through.
3. **Scenes** (`scripts/story/`): dialogue box, the list of cutscene steps, choices, story states.
4. **Battle screen** (`scenes/battle/`): the rules of part 1 with menus, targets, effects and retry.
5. **Menus**: status, gear, items, save slots, shop, inn, Hope Gauge.
6. **Story**: b01 to b05, both quests, the moss, log, turtle and scent puzzles, first sailing.
7. **Art and sound**: style guide and first set, then the rest of the island; synthesizer, then tracks.
8. **Proof**: scripted player with and without quests, simulator runs, screenshots, pull request.

### What is left

Everything below is in the game and tested. The status is `partial` for one reason: nobody has
listened to the 12 tracks and 55 sounds, so they are `draft` in `docs/ASSETS.csv`. When the person
has heard them, set those rows to `final` and this milestone to `done`. Milestone 2 does not have to
wait for that; it starts when the pull request is merged.

### Story beats

- [x] `b01` The Reef and the Bird
- [x] `b02` Gran Goes Quiet
- [x] `b03` The Boy Under the Pier
- [x] `b04` The First Core
- [x] `b05` A Voice for the Road

### Side quests

- [x] `sq_runaway_shell_bots` The Runaway Shell-Bots
- [x] `sq_missing_bone_cracker` Sophie's Missing Bone-Cracker

### Maps, with their people, chests and encounters

- [x] `map_verbena_shallows` The Far Reef: encounters `enc_vc_01`
- [x] `map_verbena_hill_road` Aqueduct Road: encounters `enc_vc_03`
- [x] `map_verbena_north_path` North Point Path: chests `ch_vc_01`; encounters `enc_vc_02`
- [x] `map_cave_landing` Cave Landing
- [x] `map_sea_cave_mouth` Sea Cave: The Mouth: chests `ch_vc_02`; encounters `enc_vc_04`
- [x] `map_sea_cave_gallery` Sea Cave: Moss Gallery: chests `ch_vc_03`, `ch_vc_04`; encounters `enc_vc_05`, `enc_vc_06`
- [x] `map_sea_cave_well` Sea Cave: The Tide-Well
- [x] `map_lantern_cove` Lantern Cove: people `npc_old_siro`, `npc_wren`, `npc_ines_and_cal`; chests `ch_lc_03`
- [x] `map_odile_cottage` Gran Odile's Cottage: people `gran_odile`; chests `ch_lc_02`
- [x] `map_hammock_house` The Hammock House: people `npc_benno`
- [x] `map_net_and_needle` Net and Needle: people `npc_philippa`
- [x] `map_cove_lighthouse` Cove Lighthouse: people `bastian`; chests `ch_lc_01`
- [x] `map_windmill_rise` Windmill Rise: people `npc_marrow`, `npc_pip_and_dot`, `npc_duchess`
- [x] `map_old_mill` The Old Mill: people `npc_tilde`; chests `ch_wr_01`
- [x] `map_bastian_shed` Bastian's Garden Shed
- [x] `map_spring_cave` Spring Cave: chests `ch_wr_02`

### Places and how they change

- [x] Island: `verbena_cay`
- [x] Settlements: `lantern_cove`, `windmill_rise`
- [x] Shops: `shop_lantern_cove_net_and_needle`, `shop_windmill_rise_marrow`
- [x] Story states: `lantern_cove/ordinary`, `lantern_cove/Quieted`, `lantern_cove/cured`, `windmill_rise/ordinary`, `windmill_rise/becalmed`, `windmill_rise/busy`, `windmill_rise/cured`, `windmill_rise/tidy`, `windmill_rise/watered`

### Cast, battle and items

- [x] Characters: `ellie`, `champ`, `sophie`, `caelen`
- [x] Looks: `ellie_default`, `champ_unlit`, `champ_default`, `sophie_unlit`, `sophie_default`, `sophie_ironwood`, `caelen_pier`
- [x] Abilities: `wild_call_seabird`, `tide_mend`, `moss_glow`, `sidestep`, `brindle_dash`, `ankle_nip`, `scent_trail`, `stand_fast`, `power_slam`, `bone_cracker`, `heavy_haul`, `guardians_cover`, `shield_bash`, `brace`, `wild_call_sea_turtle`
- [x] Enemies: `en_tide_slime`, `en_stray_crab_bot`, `en_wind_imp`, `en_grey_gull`
- [x] Bosses: `boss_old_clamps`
- [x] Items: `it_mango`, `it_golden_mango`, `it_pumpkin_loaf`, `it_coconut_water`, `it_aloe_salve`, `it_sun_pepper`, `it_cove_stew`
- [x] Gear: `lantern_branch`, `cove_tunic`, `squires_sunguard`, `sun_crest_cuirass`, `good_teeth`, `compass_rose_harness`, `better_teeth`, `sunstone_harness`, `copper_band`, `shell_charm`, `ironwood_collar`
- [x] Key items: `tide_compass`, `sun_shield`, `core_verbena`

### Music

- [x] `mus_title`, `mus_verbena_cay`, `mus_verbena_quiet`, `mus_sea_cave`, `mus_theme_ellie`, `mus_theme_caelen`, `mus_theme_dogs`, `mus_battle`, `mus_boss`, `mus_victory`, `mus_defeat`, `mus_theme_dogs_slow`

Named here, because the documents describe these tracks without an id: mus_title, mus_battle, mus_boss, mus_victory, mus_defeat, mus_theme_dogs_slow.

### Systems and work

- [x] docs/ART_STYLE.md, agreed before anything is mass-produced
- [x] Tasks T002 to T009 of the reference, with real content
- [x] Field movement, collision, camera, map changes and spawn points
- [x] Touch controls: stick, confirm, cancel, menu, all through the input actions
- [x] Dialogue box, cutscene step list, choices
- [x] Party, inventory, gear, levels and the status screens
- [x] ATB battles with Attack, Ability, Item and Defend, wait mode, retry
- [x] Field skills: scent trail, heavy haul, moss glow
- [x] Saves: three slots, autosave, versioned, replace-on-write
- [x] Text for every beat, person, story state, shop and sign
- [x] Audio player with separate music and sound volumes
- [x] Scripted player: one run that skips every quest, one that does them all
- [x] Battle simulator with fixed seeds
- [x] First sailing, to the edge of Port Brass
- [x] Map builder from text grids, and the music synthesizer with its checks
- [x] Debug jump to any map, beat or battle
- [x] A basic shop, the inn, save points and the healing pool
- [x] Hope Gauge, counting from the first quest
- [x] Moss Gallery: dark moss to relight, and snails as stepping stones
- [x] The turtle in Spring Cave, calmed by waiting; the logs moved in the right order; Bastian's tea

## Milestone 2: Port Brass

### Plan

1. Contract: ship maps, new ground, gear wheels, dials (levers, valves, water), vaults, hums, night,
   asset rows and layout rules. Everything else builds on this commit.
2. Side by side, one branch each: city (family brass_quay, docks, plaza, terraces), coast (families port_brass and
   gullrest, spit, hills, Gullrest, yard, berth), Undertow (four maps), rooms and ship (six rooms,
   deck, cabin, sea chart), Tessa, Corin, enemies and bosses, effects and icons, villagers, audio.
   Meanwhile the engine: hits and random targets, new statuses and enemy moves, boss parts, Sea-Syncs,
   bench page, shops that buy, sea chart, camp, the race, the bell pad.
3. Story: b06 to b08, both quests, everybody's words in each state, camp talks. They need finished maps.
4. Playthroughs, balance, screenshots, documents, pull request.

### What is left

Everything below is in the game and tested. The status is `partial` because the 5 tracks and 28 sounds are
`draft`: nobody has heard them. Please listen, best on a phone's speaker and with headphones:

| track | where it plays |
|---|---|
| `mus_port_brass` | the city, its rooms, the spit and the hills |
| `mus_gullrest` | Gullrest, the yard, the berth, the ship and the camp |
| `mus_undertow` | the four maps of the Undertow |
| `mus_theme_tessa` | the chase in b06, the supper in b07, the end of the race |
| `mus_theme_corin` | his first scene at the end of b06, and the race up the Bell Tower |

The sounds to check first: the gear wheels, the crane's hook, the awnings of the race, the three notes of the
chorus and `sea_sync`. When they are right, set the rows to `final` in `docs/ASSETS.csv` and this milestone to `done`.

### Story beats

- [x] `b06` The Magpie of Brass Quay
- [x] `b07` Under the Bell Tower
- [x] `b08` The Windrunner

### Side quests

- [x] `sq_great_canopy_race` The Great Canopy Race
- [x] `sq_clockwork_parrot_chorus` The Clockwork Parrot Chorus

### Maps, with their people, chests and encounters

- [x] `map_port_brass_spit` The Long Spit: chests `ch_pb_01`; encounters `enc_pb_01`
- [x] `map_port_brass_hills` Copperback Hills: chests `ch_pb_02`; encounters `enc_pb_02`
- [x] `map_undertow_entry` Undertow: Bell Cellar: encounters `enc_pb_03`
- [x] `map_undertow_gears` Undertow: The Gear Hall: chests `ch_pb_03`; encounters `enc_pb_04`
- [x] `map_undertow_canal` Undertow: Tide Canal: chests `ch_pb_04`, `ch_pb_05`; encounters `enc_pb_05`, `enc_pb_06`
- [x] `map_undertow_well` Undertow: The Tide-Well
- [x] `map_brass_quay_docks` The Docks: people `npc_widow_teague`
- [x] `map_brass_quay_plaza` Teapot Plaza: people `npc_quill_courier`
- [x] `map_brass_quay_terraces` The Terraces: chests `ch_bq_01`
- [x] `map_bell_tower` The Bell Tower: people `npc_professor_chime`; chests `ch_bq_03`
- [x] `map_guild_hall` Guild Hall: people `npc_captain_fenn`; chests `ch_bq_02`
- [x] `map_salt_cellar_inn` The Salt Cellar: people `npc_salt_and_lime`
- [x] `map_quay_armory` Brill and Daughter: people `npc_brill`, `npc_nettie_brill`
- [x] `map_odalys_shop` Odalys's Ribbons: people `odalys`
- [x] `map_gullrest` Gullrest: people `npc_lettie`, `npc_two_coats`, `npc_figurehead`; chests `ch_gr_02`
- [x] `map_bellamy_yard` Bellamy's Yard: people `mags_bellamy`; chests `ch_gr_01`
- [x] `map_windrunner_berth` The Last Berth
- [x] `map_upside_down` The Upside-Down: people `npc_dogwatch`
- [x] `map_windrunner_deck` The Windrunner
- [x] `map_windrunner_cabin` Below Deck

### Places and how they change

- [x] Island: `port_brass`
- [x] Settlements: `brass_quay`, `gullrest`
- [x] Shops: `shop_brass_quay_market`, `shop_brass_quay_brill_and_daughter`, `shop_gullrest_letties`, `shop_gullrest_the_upside_down`
- [x] Story states: `lantern_cove/proud`, `brass_quay/half_awake`, `brass_quay/sinking`, `brass_quay/cured`, `brass_quay/record`, `brass_quay/in_tune`, `gullrest/closed`, `gullrest/open`

### Cast, battle and items

- [x] Characters: `tessa`, `corin`
- [x] Looks: `caelen_default`, `tessa_default`, `corin_harbor`
- [x] Abilities: `trade_wind`, `come_on_howl`, `big_lean`, `ward_of_light`, `sun_blade`, `canopy_step`, `quick_flick`, `ribbon_call_kittens`, `ribbon_call_teacup_bear`, `ribbon_snare`, `canopy_vault`, `hook_feint`, `harbor_step`, `twin_hook_flurry`, `harbor_shortcut`, `undertow`
- [x] Sea-Syncs: `old_faithfuls`, `dog_pile`, `harbor_rivals`, `ribbon_tempest`
- [x] Enemies: `en_rogue_parrot`, `en_dock_bandit`, `en_bandit_bruiser`, `en_neon_moth`, `en_gear_mite`
- [x] Bosses: `miniboss_magpie`, `boss_crane_colossus`
- [x] Items: `it_storm_broth`, `it_reef_tonic`, `it_wake_up_bell`, `it_driftglass`, `it_smoke_shell`
- [x] Gear: `brassrim_sunguard`, `brass_fangs`, `courier_ribbon`, `bell_and_star_vest`, `dockside_hooks`, `harbor_coat`, `quilted_vest`, `riveted_mail`, `dockhand_harness`, `bell_anklet`, `feather_boots`
- [x] Key items: `compass_chain`, `core_port_brass`, `harmonic_tuner`
- [x] Ship upgrades: `ship_paddle_engine`

### Music

- [x] `mus_port_brass`, `mus_gullrest`, `mus_undertow`, `mus_theme_tessa`, `mus_theme_corin`

### Systems and work

- [x] Bench and swapping outside battle
- [x] Sea-Syncs in battle
- [x] Shops: buy, sell, compare gear
- [x] Sea chart and return travel
- [x] The *Windrunner*: deck and cabin (the documents give it no map id)
- [x] Camp scenes
- [x] Neon night on every second evening visit
- [x] Field skills: Corin's harbor shortcut and Tessa's canopy vault
- [x] Text for every beat, person, story state, shop and sign
- [x] Gear Hall: moving floors and three levers. Tide Canal: three water levels
- [x] Bosses with parts: the Magpie's awnings, and the crane's hook, winch and lamp
- [x] The chase in b06 over three screens
- [x] Rooftop race against 75 seconds, with falling parcels
- [x] Finding a note by its volume, and playing three notes back
- [x] Cosmetic sails, and 15% off in Port Brass after the race

## Milestone 3: Mistwood Isle

### Plan

Art, maps and audio run beside the code, one lane each, and meet it through `docs/ASSET_LAYOUT.md`,
`tools/maps/map_text.gd` and the list of assets. Each part leaves the game working.

1. **Formats**: trap tiles, weather and new plants in the map texts; enemies of the two hands two
   levels lower; colors, extra assets and the layout of their files.
2. **Engine**: the party split in two teams, each on its own map; weather; befriending; the five
   enemies, the Rootbound Idol, the new abilities and Sea-Syncs; pictures in scenes; the raptors.
3. **Lanes**: forest, Fernhollow, High Ceiba, temple, rooms, scenery, Kate, enemies, effects, people, audio.
4. **Story**: b09, b10, Dino-Sitting Duty, everybody's lines, signs, journal.
5. **Play it**: scripted playthroughs with and without the quest, saves of milestone 2, balance at the
   levels people really arrive with, screenshots of every place and scene, documents, pull request.

### What is left

Everything below is in the game and tested. The status is `partial` because the 5 tracks and 17 sounds are
`draft`: nobody has heard them. Please listen, best on a phone's speaker and with headphones:

| track | where it plays |
|---|---|
| `mus_mistwood` | the landing, the Fern Trail, the forecourt, the valley, the grove and the Cloud Stair |
| `mus_fernhollow` | Fernhollow and its houses |
| `mus_temple` | the temple from the Hall of Traps on, and the Old Waterworks |
| `mus_high_ceiba` | High Ceiba and the Keepers' Hall |
| `mus_theme_kate` | her voice in the temple and the meeting in b09, and the three raptors in Fernhollow |

The sounds to check first: the rain, the raptors, the Idol's open palm and the crickets at night. When they are
right, set the rows to `final` in `docs/ASSETS.csv` and this milestone to `done`. The chest `ch_hc_02` in the drained
channel opens with The Tangled Aqueduct, a quest of milestone 4.

### Story beats

- [x] `b09` The Loudest Girl in the Jungle
- [x] `b10` The Temple of Two Hands

### Side quests

- [x] `sq_dino_sitting_duty` Dino-Sitting Duty

### Maps, with their people, chests and encounters

- [x] `map_mistwood_landing` Black Sand Landing
- [x] `map_mistwood_trail` Fern Trail: chests `ch_mw_01`; encounters `enc_mw_01`, `enc_mw_02`
- [x] `map_mossy_valley` The Mossy Valley
- [x] `map_berry_grove` Berry Grove: chests `ch_mw_05`
- [x] `map_cloud_stair` The Cloud Stair: encounters `enc_mw_06`
- [x] `map_temple_steps` Temple: Forecourt: chests `ch_mw_02`, `ch_mw_06`; encounters `enc_mw_03`
- [x] `map_temple_hall` Temple: Hall of Traps
- [x] `map_temple_left_hand` Temple: Left Hand: chests `ch_mw_03`; encounters `enc_mw_04`
- [x] `map_temple_right_hand` Temple: Right Hand: chests `ch_mw_04`; encounters `enc_mw_05`
- [x] `map_temple_mural` Temple: Mural Room
- [x] `map_temple_well` Temple: The Tide-Well
- [x] `map_fernhollow` Fernhollow: people `npc_bram`, `npc_mattie_plum`, `npc_twig_and_bean`; chests `ch_fh_02`
- [x] `map_joss_house` Papa Joss's House: people `papa_joss`; chests `ch_fh_01`
- [x] `map_seedhouse` The Seedhouse: people `npc_sorrel`
- [x] `map_canopy_inn` The Low Branch: people `npc_oriel`
- [x] `map_high_ceiba` High Ceiba: people `npc_yara`, `npc_ilan`, `npc_old_tomasa`; chests `ch_hc_01`
- [x] `map_keepers_hall` The Keepers' Hall: people `keeper_amaro`, `npc_little_sefa`
- [x] `map_ceiba_aqueduct` The Old Waterworks

### Places and how they change

- [x] Island: `mistwood_isle`
- [x] Settlements: `fernhollow`, `high_ceiba`
- [x] Shops: `shop_fernhollow_seedhouse`, `shop_high_ceiba_tomasas_loom`
- [x] Story states: `fernhollow/sparking`, `fernhollow/cured`, `fernhollow/charmed`, `high_ceiba/shut_in`, `high_ceiba/cured`

### Cast, battle and items

- [x] Characters: `kate`
- [x] Looks: `kate_default`
- [x] Abilities: `wild_call_monkeys`, `living_current`, `double_dash`, `ground_shaker`, `steady_ground`, `ribbon_call_star_sprite`, `keep_up`, `hi_there`, `amber_spark`, `dino_call_raptor`, `dino_call_triceratops`, `friend_to_everyone`
- [x] Sea-Syncs: `zoomies`, `dino_stampede`
- [x] Enemies: `en_vine_golem`, `en_static_beetle`, `en_dart_frog`, `en_cable_snake`, `en_stone_attendant`
- [x] Bosses: `boss_rootbound_idol`
- [x] Items: `it_pearl_dew`
- [x] Gear: `fernheart_staff`, `ruin_crushers`, `lucky_amber`, `explorers_coat`, `gullrest_cutters`, `fernweave_robe`, `ceiba_plate`, `barkhide_harness`, `raptor_whistle`
- [x] Key items: `amber_focus`, `core_mistwood`
- [x] Ship upgrades: `ship_reef_keel`

### Music

- [x] `mus_mistwood`, `mus_temple`, `mus_fernhollow`, `mus_high_ceiba`, `mus_theme_kate`

### Systems and work

- [x] Two-team dungeon: splitting the party in the temple
- [x] Befriending: Kate's way to end some battles
- [x] Rain and mist
- [x] Text for every beat, person, story state, shop and sign
- [x] Hall of Traps: dust tiles and Kate's footprints
- [x] Water wheels and mirrors that open the way for the other team
- [x] The basket lift from b10
- [x] Raptors: fetch, the right mango for each, and walking them home

## Milestone 4: Crownhaven Atoll

### Plan

As in milestone 3, art, maps and audio run beside the code, one lane each, and meet it through
`docs/ASSET_LAYOUT.md`, `tools/maps/map_text.gd` and the list of assets. Each part leaves the game working.

1. **Formats**: petals on the wind, footsteps with a sound of their own, the red night of b13; colors, extra
   assets and the layout of their files; a test that nobody can be shut in by the doors of the Ring.
2. **Engine**: nine members in every menu; Levi's and Jen's abilities and Royal Anchor; the five enemies and
   Warden Prime; one person who walks alone; the keypad; the cores aboard and which of them leads.
3. **Lanes**: reef and Causeway, Kingsreach, Glasswater, vault, palace rooms, glass rooms, scenery, Levi, Jen,
   enemies, effects, people, audio.
4. **Story**: b11, b12, b13, the three quests, everybody's lines, letters home, return visits, journal.
5. **Play it**: scripted playthroughs with and without the quests, saves of milestone 3, balance at the levels
   people really arrive with, screenshots of every place and scene, documents, pull request.

### Story beats

- [x] `b11` The Prince Comes Home
- [x] `b12` The Causeway Vault
- [x] `b13` The Red Lantern

### Side quests

- [x] `sq_tangled_aqueduct` The Tangled Aqueduct
- [x] `sq_kings_lost_shanty` The King's Lost Shanty
- [x] `sq_rogue_blueprint` The Rogue Blueprint

### Maps, with their people, chests and encounters

- [x] `map_crown_reef` Crown Reef: chests `ch_ch_01`, `ch_ch_05`; encounters `enc_ch_01`
- [x] `map_causeway` The Causeway: chests `ch_ch_02`; encounters `enc_ch_02`
- [x] `map_vault_lift` Vault: Lift Hall: encounters `enc_ch_03`
- [x] `map_vault_ring` Vault: The Ring: chests `ch_ch_03`; encounters `enc_ch_04`, `enc_ch_05`
- [x] `map_vault_archive` Vault: Archive: chests `ch_ch_04`; encounters `enc_ch_06`
- [x] `map_vault_core` Vault: The Tide-Well
- [x] `map_kingsreach_harbor` Royal Harbor: people `npc_levis_crew`; chests `ch_kr_03`
- [x] `map_kingsreach` Kingsreach: people `npc_captain_isolde`, `npc_hugh_the_florist`; chests `ch_kr_01`
- [x] `map_throne_room` The Throne Room: people `king_alaric`, `queen_seraphine`
- [x] `map_royal_rooms` The Royal Rooms
- [x] `map_royal_museum` The Royal Museum: people `npc_curator_pell`; chests `ch_kr_02`
- [x] `map_anchor_inn` The Crossed Anchors: people `npc_dame_orla`
- [x] `map_royal_outfitters` Royal Outfitters
- [x] `map_glasswater` Glasswater: people `npc_pim_hartley`, `npc_dean_abernathy`, `npc_vesper_lin`, `npc_unit_nine`; chests `ch_gw_01`
- [x] `map_jens_study` Jen's Study
- [x] `map_beaker_inn` The Warm Beaker: people `npc_osei`
- [x] `map_test_vault` The Test Vault: chests `ch_gw_02`
- [x] `map_empty_workshop` The Empty Workshop

### Chests that open on a return visit

- [x] `ch_vc_05` in The Far Reef
- [x] `ch_hc_02` in The Old Waterworks

### Places and how they change

- [x] Island: `crownhaven_atoll`
- [x] Settlements: `kingsreach`, `glasswater`
- [x] Shops: `shop_kingsreach_flower_market`, `shop_kingsreach_royal_outfitters`, `shop_glasswater_pims_counter`
- [x] Story states: `gullrest/visited`, `high_ceiba/thirsty`, `high_ceiba/green`, `kingsreach/faltering`, `kingsreach/relit`, `kingsreach/singing`, `glasswater/dimmed`, `glasswater/bright`, `glasswater/night`, `glasswater/airborne`

### Cast, battle and items

- [x] Characters: `levi`, `jen`
- [x] Looks: `levi_default`, `jen_default`
- [x] Abilities: `coral_haven`, `emerald_bloom`, `brindle_blur`, `iron_hide`, `over_here`, `cartwheel_combo`, `rigging_drop`, `dino_call_trex`, `royal_frame`, `anchor_drop`, `gauntlet_rush`, `show_off`, `ground_swell`, `heavy_lift`, `second_reading`, `light_lance`, `slow_hour`, `quicken`, `read_weakness`, `decode`
- [x] Sea-Syncs: `royal_anchor`
- [x] Enemies: `en_security_drone`, `en_reef_stalker`, `en_brass_sentry`, `en_glass_wisp`, `en_siphon_tick`
- [x] Bosses: `boss_warden_prime`
- [x] Gear: `causeway_sunguard`, `festival_streamer`, `museum_amber`, `harbor_anchor`, `princes_coat`, `court_orrery`, `hourglass_robes`, `crosswind_hooks`, `moss_mantle`, `glassthread_coat`, `palace_cuirass`, `glass_clasp_harness`, `static_ground_pin`, `royal_signet`
- [x] Key items: `core_relay`, `core_crownhaven`, `emerald_seed`, `sky_thruster_part`
- [x] Ship upgrades: `ship_storm_prow`

### Music

- [x] `mus_crownhaven`, `mus_crownhaven_stone`, `mus_crownhaven_glass`, `mus_theme_levi`, `mus_theme_jen`, `mus_theme_varek`, `mus_kings_shanty`, `mus_kings_shanty_band`

Named here, because the documents describe them without an id: the shanty on the King's cylinder, and the
same shanty once the palace band has learned it.

### Systems and work

- [x] Corin's solo scene in b13
- [x] Heavy lift
- [x] The return to High Ceiba for The Tangled Aqueduct
- [x] Sandbar chests that need the sky-thruster
- [x] Text for every beat, person, story state, shop and sign
- [x] Decode, the three locks of the Lift Hall and the paired doors of the Ring
- [x] Display cases carried before a battle, a cylinder found by ear, a symbol keypad
- [x] Letters home from Kate, one at each port, read by Papa Joss (through milestone 6)
- [x] Dogwatch's talk and the Queen's label, both after b12

## Milestone 5: Starlight Shoals

Status: in progress on branch `milestone-5-starlight-shoals`.

### Plan

As before, art, maps and audio run beside the code, one lane each, and meet it through `docs/ASSET_LAYOUT.md`,
`tools/maps/map_text.gd` and the list of assets. Each part leaves the game working.

1. **Formats**: breath under water with vents, one-way zip-lines, steps that glow, the condition `starry`; colors, extra
   assets and the layout of their files; tests that no diver is far from air and no line leaves anybody behind.
2. **Engine**: thirteen abilities and two Sea-Syncs; the five enemies, the Gloam Ray and the first meeting with
   Varek; Corin gone from everywhere; one core at a time from b16; the ride along the lines, the path in the
   sky and the name on a lantern; the two near cays on the chart.
3. **Lanes**: flats and grotto, Driftlight, Skein, Prism Deep, rooms and cays, scenery, Varek and the charm, enemies,
   effects, people, audio.
4. **Story**: b14, b15, b16, both quests, everybody's lines before and after, return visits, letters, journal.
5. **Play it**: scripted playthroughs with and without the quests, saves of milestone 4, balance at the levels people
   really arrive with, screenshots of every place and scene in both sizes, documents, pull request.

### Story beats

- [ ] `b14` Stars on the Bow
- [ ] `b15` The Fifth Core
- [ ] `b16` Lantern Night

### Side quests

- [ ] `sq_messages_in_neon_bottles` Messages in Neon Bottles
- [ ] `sq_zip_line_showdown` The Zip-Line Showdown

### Maps, with their people, chests and encounters

- [ ] `map_shoals_flats` The Star Flats: chests `ch_ss_01`; encounters `enc_ss_01`
- [ ] `map_shoals_towers` Tower Row: chests `ch_ss_05`; encounters `enc_ss_02`
- [ ] `map_glass_grotto` The Glass Grotto: encounters `enc_ss_03`
- [ ] `map_prism_shelf` Prism Deep: The Shelf: chests `ch_ss_02`; encounters `enc_ss_04`
- [ ] `map_prism_wall` Prism Deep: The Wall: chests `ch_ss_03`; encounters `enc_ss_05`
- [ ] `map_prism_hall` Prism Deep: Drowned Hall: chests `ch_ss_04`; encounters `enc_ss_06`
- [ ] `map_prism_well` Prism Deep: The Tide-Well
- [ ] `map_driftlight` Driftlight: people `npc_fitch`, `npc_nan_pelican`, `npc_the_quartet`; chests `ch_dl_02`
- [ ] `map_driftlight_long_dock` The Long Dock
- [ ] `map_lantern_house` The Lantern House: people `isaura`; chests `ch_dl_01`
- [ ] `map_raft_inn` The Easy Mooring: people `npc_tomkin`
- [ ] `map_tide_market` Tide Market: people `npc_coraline_day`
- [ ] `map_skein` Skein: people `npc_kip`, `npc_mother_abalone`; chests `ch_sk_01`
- [ ] `map_riggers_loft` The Riggers' Loft: people `npc_juno_marl`
- [ ] `map_relay_top` Relay Top: people `npc_gus`; chests `ch_sk_02`
- [ ] `map_cay_teakettle` Teakettle Cay: chests `ch_cay_teakettle`
- [ ] `map_cay_long_nap` Long Nap Cay: chests `ch_cay_long_nap`

### Chests that open on a return visit

- [ ] `ch_gw_03` in The Empty Workshop

### Places and how they change

- [ ] Island: `starlight_shoals`
- [ ] Settlements: `driftlight`, `skein`
- [ ] Shops: `shop_driftlight_tide_market`, `shop_driftlight_coraline_day`, `shop_skein_riggers_loft`
- [ ] Story states: `glasswater/morning_after`, `driftlight/fading`, `driftlight/festival`, `driftlight/red_night`, `driftlight/dark`, `skein/busy`, `skein/strung`, `skein/watchful`

### Cast, battle and items

- [ ] Characters: `varek`
- [ ] Looks: `ellie_charm`, `varek_lantern`
- [ ] Abilities: `cleansing_rain`, `wild_call_manta`, `bowl_over`, `avalanche_slam`, `dawn_ward`, `ribbon_parade`, `crosscurrent`, `dino_call_pteranodon`, `princes_vow`, `borrowed_minute`, `dawn_array`, `null_decree`, `harpoon_drag`
- [ ] Sea-Syncs: `sun_and_anchor`, `deep_time`
- [ ] Enemies: `en_mirage_jelly`, `en_prism_shark`, `en_storm_elemental`, `en_coral_golem`, `en_gloam_fry`
- [ ] Bosses: `boss_gloam_ray`, `scripted_varek_first_meeting`
- [ ] Gear: `coral_crook`, `lagoon_sunguard`, `prism_fangs`, `reef_crushers`, `shooting_star_wand`, `storm_amber`, `reefbreaker`, `lagoon_orrery`, `pearlweave`, `lagoon_plate`, `prismscale_harness`, `festival_ribbon`
- [ ] Key items: `pier_charm`, `core_starlight`, `starlight_lantern`
- [ ] Ship upgrades: `ship_glider_sails`

### Music

- [ ] `mus_starlight`, `mus_prism_deep`, `mus_lantern_night`, `mus_skein`

### Systems and work

- [ ] Voyage scenes and camp talks in b14, with Dario in the telling
- [ ] The diving bell and air
- [ ] The scripted first meeting with Varek, with half a second of silence for his power
- [ ] Corin leaves everywhere: party, bench, Sea-Syncs, gear returned
- [ ] Glowing footsteps at night
- [ ] Text for every beat, person, story state, shop and sign
- [ ] One-way zip-lines, steering on them, and drawing a path in the sky
- [ ] Three prisms that make white light
- [ ] A name written on a lantern in b16
- [ ] One core at a time on the sea chart from b16
- [ ] Corin at the *Marigold* memorial after b14, and at Relay Top between b15 and b16

## Milestone 6: Last sail and the Channel

### Story beats

- [ ] `b17` The Last Free Sail
- [ ] `b18` The Edge of the Storm
- [ ] `b19` The Catwalk
- [ ] `b20` The One Who Held

### Side quests

- [ ] `sq_sunken_lighthouse` The Sunken Lighthouse

### Maps, with their people, chests and encounters

- [ ] `map_channel_north` The Black Avenue: chests `ch_oc_01`; encounters `enc_oc_01`, `enc_oc_02`
- [ ] `map_channel_towers` The Broken Towers: chests `ch_oc_02`, `ch_oc_03`; encounters `enc_oc_03`, `enc_oc_04`
- [ ] `map_channel_edge` The Edge
- [ ] `map_lock_gatehouse` Tide-Lock: Gatehouse: chests `ch_oc_04`; encounters `enc_oc_05`
- [ ] `map_lock_catwalk` Tide-Lock: The Catwalk
- [ ] `map_last_light_rock` Last Light Rock: people `npc_gerald`; chests `ch_ll_02`
- [ ] `map_lamp_floor` The Lamp Floors: people `npc_eudora_finch`
- [ ] `map_drowned_floors` The Drowned Floors: chests `ch_ll_01`
- [ ] `map_cay_marigold` Marigold Cay: chests `ch_cay_marigold`
- [ ] `map_cay_first_step` First Step Cay: chests `ch_cay_first_step`

### Places and how they change

- [ ] Island: `obsidian_channel`
- [ ] Settlements: `last_light_rock`
- [ ] Story states: `lantern_cove/tired`, `windmill_rise/slow`, `brass_quay/dimmed`, `gullrest/waiting`, `fernhollow/hushed`, `high_ceiba/thoughtful`, `kingsreach/rationed`, `glasswater/working`, `driftlight/defiant`, `skein/on_watch`, `last_light_rock/signaling`, `last_light_rock/lit`, `last_light_rock/behind_the_party`

### Cast, battle and items

- [ ] Looks: `sophie_guard`, `tessa_still`, `corin_bound_arc`, `jen_spent`
- [ ] Abilities: `last_brace`, `bind_arc`, `shadow_step`, `dino_call_brachiosaurus`, `stopped_clock`, `lightning_dash`, `wall_of_sophie`, `grand_ribbon_finale`
- [ ] Enemies: `en_whirl_eel`, `en_static_wraith`, `en_ironbound_marine`, `en_tower_gargoyle`
- [ ] Bosses: `boss_corin_catwalk`
- [ ] Gear: `wellkeepers_sash`
- [ ] Key items: `sea_glass_map`, `tide_core_shard`

### Music

- [ ] `mus_obsidian_channel`, `mus_last_light`, `mus_theme_corin_minor`

Named here, because the documents describe this track without an id: mus_theme_corin_minor.

### Systems and work

- [ ] Every island's tired state from b17
- [ ] Versions of the earlier quests without Corin
- [ ] Point of no return, and the separate save it offers in b18
- [ ] The held button in b20, with music stopped
- [ ] Palette that loses its warm colors toward the south
- [ ] Text for every beat, person, story state, shop and sign
- [ ] Storm sailing with whirlpools, and battles on the ship's deck
- [ ] Members locked into the active party: Ellie and Caelen at the gatehouse
- [ ] Gatehouse counterweights; the lighthouse's hatch, pumps and mirror
- [ ] A setting that changes the hold in b20 to one press
- [ ] Setting the Tide-Core Shard in an accessory
- [ ] Caelen's absence: his dimmed empty slot, his accessory returned, his level on return

## Milestone 7: Mount Ignis

### Story beats

- [ ] `b21` The Silence Before the Ash
- [ ] `b22` The Spark of Hope
- [ ] `b23` The Still Village
- [ ] `b24` The Cinder Citadel
- [ ] `b25` The Boy at the Gate

### Side quests

- [ ] `sq_lava_lizard_friend` Kate's Lava-Lizard Friend
- [ ] `sq_echoes_of_the_tide_lock` Echoes of the Tide-Lock

### Maps, with their people, chests and encounters

- [ ] `map_ignis_beach` The Ash Beach
- [ ] `map_ember_ridge` Ember Ridge: chests `ch_mi_03`; encounters `enc_mi_01`
- [ ] `map_outer_slopes` The Outer Slopes: chests `ch_mi_01`, `ch_mi_02`; encounters `enc_mi_02`
- [ ] `map_citadel_road` The Citadel Road: encounters `enc_mi_03`
- [ ] `map_citadel_docks` Citadel: The Docks: chests `ch_mi_04`; encounters `enc_mi_04`
- [ ] `map_citadel_works` Citadel: The Works: chests `ch_mi_05`, `ch_mi_06`; encounters `enc_mi_05`
- [ ] `map_citadel_bridges` Citadel: Obsidian Bridges: chests `ch_mi_07`, `ch_mi_08`; encounters `enc_mi_06`
- [ ] `map_citadel_gate` Citadel: The Inner Gate
- [ ] `map_cinder_landing` Cinder Landing
- [ ] `map_way_station` The Way Station: people `npc_steward_brindlewick`; chests `ch_cl_01`
- [ ] `map_surveyors_tent` The Surveyors' Tent: people `maren`, `tomas`; chests `ch_cl_02`
- [ ] `map_ashmere` Ashmere: people `npc_ash_ball_child`, `npc_ash_baker`, `npc_ash_couple`, `npc_ash_cat`; chests `ch_am_01`
- [ ] `map_ashmere_school` The Schoolroom: people `npc_ash_teacher`

### Places and how they change

- [ ] Island: `mount_ignis`
- [ ] Settlements: `cinder_landing`, `ashmere`
- [ ] Shops: `shop_cinder_landing_way_station`
- [ ] Story states: `cinder_landing/silent`, `cinder_landing/resolved`, `cinder_landing/hub`, `ashmere/Stilled`, `ashmere/touched`

### Cast, battle and items

- [ ] Looks: `ellie_hollow`, `champ_searching`, `caelen_spirit`, `corin_unarmed`, `kate_quiet`
- [ ] Abilities: `spring_tide`, `crimson_flurry`, `caldera_shockwave`, `last_anchor`, `gatebreaker`, `unwritten_hour`, `bring_him_home`
- [ ] Enemies: `en_ember_wisp`, `en_ash_hound`, `en_ironbound_enforcer`, `en_ironbound_signaller`, `en_slag_walker`
- [ ] Bosses: `miniboss_magma_wyrm`, `boss_cinder_titan`, `boss_corin_gate`
- [ ] Items: `it_cinder_ointment`
- [ ] Gear: `stormrunner_fangs`, `mountain_jaws`, `parade_marshal`, `heart_of_the_volcano`, `crown_anchor`, `unwritten_orrery`, `cinderproof_cloak`, `obsidian_plate`, `emberhide_harness`, `lava_glass_ring`, `caldera_heartstone`
- [ ] Key items: `surveyors_journal`, `unbreakable_shield`

### Music

- [ ] `mus_mount_ignis`, `mus_cinder_landing`, `mus_ashmere`, `mus_citadel`

### Systems and work

- [ ] Ellie without magic in b21 and b22
- [ ] Remy among the ferrymen in the citadel docks
- [ ] The time of night readable from any screenshot
- [ ] The clockwork steward runs the shop and inn
- [ ] Text for every beat, person, story state, shop and sign
- [ ] Asking each friend at the campfire in b22
- [ ] Citadel: searchlights, valves, turning fans and three magma gates
- [ ] The wyrm's peaceful way through, after Kate's quest
- [ ] Choosing the warm stone, and 40 seconds of falling cinders
- [ ] Three golden memories on the Outer Slopes

## Milestone 8: Finale

### Story beats

- [ ] `b26` Every Voice
- [ ] `b27` Caelen Comes Home
- [ ] `b28` The Tide-Engine
- [ ] `b29` Letting Go
- [ ] `b30` Free Tides

### Maps, with their people, chests and encounters

- [ ] `map_caldera_rim` Caldera: The Rim: chests `ch_mi_09`
- [ ] `map_caldera_heart` The Heart of the Caldera

### Places and how they change

- [ ] Story states: `lantern_cove/free`, `windmill_rise/free`, `brass_quay/free`, `gullrest/free`, `fernhollow/free`, `high_ceiba/free`, `kingsreach/free`, `glasswater/free`, `driftlight/free`, `skein/free`, `last_light_rock/free`, `cinder_landing/closed`, `cinder_landing/free`, `ashmere/the_Set_begins`, `ashmere/free`

### Cast, battle and items

- [ ] Looks: `ellie_voices`, `caelen_returned`, `corin_home`, `levi_suitcases`, `varek_engine`, `varek_broken`
- [ ] Abilities: `wild_call_every_voice`, `radiant_aegis`, `static_lash`, `iron_order`, `total_silence`
- [ ] Sea-Syncs: `unbreakable_ward`
- [ ] Bosses: `boss_varek_tide_engine`
- [ ] Gear: `first_tide_staff`, `returned_sunguard`
- [ ] Key items: `sun_key`

### Music

- [ ] `mus_every_voice`, `mus_final_battle`, `mus_free_tides`, `mus_lantern_waltz_finished`

Named here, because the documents describe these tracks without an id: mus_final_battle, mus_lantern_waltz_finished.

### Systems and work

- [ ] Order of the voices in b26
- [ ] Set meter
- [ ] Three-phase final battle with swapping inside battle
- [ ] Three endings
- [ ] Epilogue on every island
- [ ] Credits
- [ ] Text for every beat, person, story state and sign
- [ ] One button in b29: open the hand
- [ ] Mara's voice counting waves in b29. Ilse and Mara are never shown
- [ ] Voices, lines and guests that depend on the quests done
- [ ] No play after the credits; the b18 save stays
- [ ] Ellie's birthday parcel, opened in b30

## Milestone 9: Finish


### Systems and work

- [ ] Full playthroughs from the title screen to each ending
- [ ] Balance pass with the simulator
- [ ] Steady 60 frames per second on a mid-range phone, APK under 200 MB
- [ ] Options: text speed, battle speed, volume, button size, reduced flashing
- [ ] Bestiary and quest log, if missing
- [ ] Every draft asset replaced
- [ ] Store-quality icon, and screenshots in the README
