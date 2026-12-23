# Ability and Gear Registry

Master list of ability, Sea-Sync and gear ids. The character documents repeat these rows exactly. Quest and enemy documents should refer to these ids. Costs and powers are starting values for tuning. Names not in the original design are **[new]**.

`learn` is a level, `passive`, `field` (used while exploring), `quest <id>`, `story` or `boss`. In `boss` rows, enemies means the party.


## `ellie`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `wild_call_seabird` | Wild Call: Seabird | level 1 | 4 | one_enemy | wind | magic | 130 | A seabird dives at the target. |
| `tide_mend` | Tide Mend | level 2 | 4 | one_ally | water | heal | 120 | Heals one ally. |
| `moss_glow` | Moss Glow | level 4 | 5 | one_ally | nature | support | 0 | Gives regen for 3 turns. |
| `wild_call_sea_turtle` | Wild Call: Sea Turtle | level 6 | 8 | all_allies | water | support | 80 | Gives shielded; absorbs magic x 0.8 damage. |
| `trade_wind` | Trade Wind | level 9 | 8 | all_enemies | wind | magic | 110 | A gust hits every enemy. |
| `wild_call_monkeys` | Wild Call: Monkeys | level 13 | 9 | random_enemies | nature | magic | 60 | Four thrown-fruit hits on random enemies. |
| `living_current` | Living Current | level 17 | 12 | all_enemies | water | magic | 140 | A wave hits every enemy; 25% chance of slow. |
| `coral_haven` | Coral Haven | level 21 | 16 | all_allies | water | heal | 110 | Heals the whole party. |
| `cleansing_rain` | Cleansing Rain | level 26 | 14 | all_allies | water | support | 0 | Cures every status except bound. |
| `wild_call_manta` | Wild Call: Manta | level 30 | 18 | one_enemy | water | magic | 260 | A great manta strikes one enemy. |
| `spring_tide` | Spring Tide | level 38 | 28 | one_ally | nature | heal | 200 | Revives one fallen ally and heals them. |
| `emerald_bloom` | Emerald Bloom | quest sq_tangled_aqueduct | 14 | all_enemies | nature | magic | 150 | Vines erupt under every enemy. |
| `wild_call_every_voice` | Wild Call: Every Voice | story | 0 | all_allies | nature | story | 0 | The finale ritual. Used once, by script. |

## `caelen`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `guardians_cover` | Guardian's Cover | passive | 0 | one_ally | physical | passive | 0 | Takes the hit for any ally below 30% HP, once per round. |
| `shield_bash` | Shield Bash | level 2 | 3 | one_enemy | physical | physical | 110 | 40% chance of stun. |
| `brace` | Brace | level 3 | 4 | all_allies | physical | support | 0 | Party takes 25% less physical damage until his next turn. |
| `ward_of_light` | Ward of Light | level 7 | 6 | one_ally | light | support | 140 | Gives shielded; absorbs magic x 1.4 damage. |
| `sun_blade` | Sun Blade | level 11 | 8 | one_enemy | light | physical | 170 | A light-charged slash. |
| `steady_ground` | Steady Ground | level 15 | 10 | all_allies | light | support | 0 | Party is immune to stun and slow for 3 turns. |
| `over_here` | Over Here! | level 20 | 6 | self | physical | support | 0 | Draws all single-target enemy attacks for 2 turns. |
| `dawn_ward` | Dawn Ward | level 27 | 18 | all_allies | light | support | 110 | Gives shielded and regen to the party. |
| `last_brace` | The Last Brace | story | 0 | all_allies | light | story | 0 | His stand at the Tide-Lock. Used once, by script. |
| `radiant_aegis` | Radiant Aegis | story | 24 | all_allies | light | support | 200 | Learned in b27. Shields the party, clears bound and prevents it for 2 turns. Usable even while he is bound. |

## `champ`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `sidestep` | Sidestep | passive | 0 | self | physical | passive | 0 | +15% evasion. |
| `brindle_dash` | Brindle Dash | level 1 | 3 | one_enemy | physical | physical | 120 | Always acts first in the queue. |
| `ankle_nip` | Ankle Nip | level 5 | 4 | one_enemy | physical | physical | 90 | 60% chance of slow. |
| `come_on_howl` | Come-On Howl | level 10 | 8 | one_ally | wind | support | 0 | Gives haste for 3 turns. |
| `double_dash` | Double Dash | level 16 | 10 | random_enemies | physical | physical | 100 | Two dashes on random enemies. |
| `brindle_blur` | Brindle Blur | level 23 | 8 | self | wind | support | 0 | +40% evasion for 3 turns; dodging triggers a counterattack. |
| `bowl_over` | Bowl Over | level 29 | 14 | all_enemies | physical | physical | 130 | Runs through the whole enemy line. |
| `lightning_dash` | Lightning Dash | level 36 | 18 | one_enemy | wind | physical | 280 | Cannot miss. |
| `scent_trail` | Scent Trail | field | 0 | field | physical | field | 0 | Reveals hidden paths and buried objects. |

## `sophie`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `stand_fast` | Stand Fast | passive | 0 | self | physical | passive | 0 | Immune to being knocked back or dragged; -10% damage taken. |
| `power_slam` | Power Slam | level 1 | 4 | one_enemy | physical | physical | 130 | 70% chance of guard_break. |
| `bone_cracker` | Bone Cracker | level 5 | 6 | one_enemy | physical | physical | 160 | Double damage to targets with guard_break. |
| `big_lean` | Big Lean | level 9 | 6 | one_ally | physical | support | 0 | Takes all damage aimed at one ally for 2 turns. |
| `ground_shaker` | Ground Shaker | level 15 | 12 | all_enemies | physical | physical | 110 | 30% chance of stun. |
| `iron_hide` | Iron Hide | level 22 | 8 | self | physical | support | 0 | Defense up 60% for 3 turns. |
| `avalanche_slam` | Avalanche Slam | level 30 | 18 | one_enemy | physical | physical | 270 | Removes shields, then hits. |
| `wall_of_sophie` | Wall of Sophie | level 36 | 20 | all_allies | physical | support | 0 | Takes every hit aimed at the party for 1 turn, at half damage. |
| `heavy_haul` | Heavy Haul | field | 0 | field | physical | field | 0 | Moves logs, boulders and wreckage. |

## `tessa`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `canopy_step` | Canopy Step | passive | 0 | self | wind | passive | 0 | +20% evasion. |
| `quick_flick` | Quick Flick | level 6 | 3 | one_enemy | physical | physical | 70 | Hits twice. |
| `ribbon_call_kittens` | Ribbon Call: Bow Kittens | level 6 | 6 | all_allies | light | heal | 60 | A quick small heal for the party. |
| `ribbon_call_teacup_bear` | Ribbon Call: Teacup Bear | level 9 | 6 | one_ally | light | support | 0 | Attack and magic up 25% for 3 turns. |
| `ribbon_snare` | Ribbon Snare | level 11 | 7 | one_enemy | wind | support | 0 | 80% chance of slow; 40% on bosses. |
| `ribbon_call_star_sprite` | Ribbon Call: Star-Sprite | level 13 | 6 | one_ally | light | support | 0 | Cures every status, including bound, on one ally. Not usable while Tessa herself is bound. |
| `cartwheel_combo` | Cartwheel Combo | level 19 | 11 | random_enemies | physical | physical | 55 | Five hits on random enemies. |
| `ribbon_parade` | Ribbon Parade | level 27 | 18 | all_allies | light | heal | 90 | Heals and gives haste for 2 turns. |
| `grand_ribbon_finale` | Grand Ribbon Finale | level 36 | 26 | all_enemies | light | magic | 210 | The whole critter squad charges. |
| `canopy_vault` | Canopy Vault | field | 0 | field | wind | field | 0 | Crosses gaps, awnings and zip-lines. |

## `kate`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `hi_there` | Hi There! | passive | 0 | self | light | passive | 0 | 10% chance each battle that one normal enemy skips its first turn. |
| `amber_spark` | Amber Spark | level 12 | 4 | one_enemy | fire | magic | 120 | A spark from her amber crystal. |
| `dino_call_raptor` | Dino Call: Raptor | level 12 | 8 | one_enemy | physical | magic | 140 | Also gives Kate haste for 1 turn. |
| `dino_call_triceratops` | Dino Call: Triceratops | level 14 | 10 | all_allies | physical | support | 100 | Gives shielded to the party. |
| `dino_call_trex` | Dino Call: T-Rex Roar | level 20 | 16 | all_enemies | physical | magic | 90 | 50% chance of stun; 25% on bosses. |
| `dino_call_pteranodon` | Dino Call: Pteranodon | level 25 | 15 | all_enemies | wind | magic | 160 | A diving pass over the enemy line. |
| `dino_call_brachiosaurus` | Dino Call: Brachiosaurus | level 32 | 24 | one_enemy | physical | magic | 290 | One enormous foot. |
| `caldera_shockwave` | Caldera Shockwave | quest sq_lava_lizard_friend | 22 | all_enemies | fire | magic | 200 | Fire bursts behind the summoned dinosaur. |
| `bring_him_home` | Bring Him Home! | story | 0 | all_allies | fire | support | 0 | Learned in b23. Party strength and magic up 20% for 3 turns. Once per battle. |
| `friend_to_everyone` | Friend to Everyone | field | 0 | field | light | field | 0 | Opens extra dialogue with NPCs, creatures and statues. |

## `levi`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `royal_frame` | Royal Frame | passive | 0 | self | physical | passive | 0 | Below 25% HP, strength rises 30%. |
| `anchor_drop` | Anchor Drop | level 18 | 8 | one_enemy | physical | physical | 190 | Slow to start: his next ATB bar fills at half speed. |
| `gauntlet_rush` | Gauntlet Rush | level 18 | 6 | one_enemy | physical | physical | 60 | Three quick punches. |
| `show_off` | Show-Off | level 19 | 5 | self | physical | support | 0 | Draws attacks and raises strength 25% for 2 turns. |
| `ground_swell` | Ground Swell | level 23 | 13 | all_enemies | water | physical | 140 | The hammer sends a wave through the line. |
| `princes_vow` | Prince's Vow | level 28 | 12 | one_ally | physical | support | 0 | If the ally would fall in the next 3 turns, they stay at 1 HP. |
| `last_anchor` | Last Anchor | level 38 | 26 | one_enemy | physical | physical | 330 | His strongest single blow. |
| `gatebreaker` | Gatebreaker | story | 18 | one_enemy | physical | physical | 240 | Learned in b23. Destroys shields and barriers. |
| `heavy_lift` | Heavy Lift | field | 0 | field | physical | field | 0 | Raises gates, pillars and sluices. |

## `jen`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `second_reading` | Second Reading | passive | 0 | self | time | passive | 0 | The first spell she casts in a battle costs no MP. |
| `light_lance` | Light Lance | level 18 | 8 | one_enemy | light | magic | 170 | A beam from her orrery staff. |
| `slow_hour` | Slow Hour | level 18 | 9 | all_enemies | time | support | 0 | 60% chance of slow; 30% on bosses. |
| `quicken` | Quicken | level 20 | 10 | one_ally | time | support | 0 | Gives haste for 4 turns. |
| `read_weakness` | Read Weakness | level 22 | 5 | one_enemy | light | support | 0 | Shows HP and weakness; target takes 20% more damage for 3 turns. |
| `borrowed_minute` | Borrowed Minute | level 26 | 18 | one_ally | time | heal | 0 | Returns an ally's HP to its value two turns ago, if higher. |
| `dawn_array` | Dawn Array | level 30 | 22 | all_enemies | light | magic | 190 | Star diagrams open over the enemy line. |
| `stopped_clock` | Stopped Clock | level 35 | 24 | all_enemies | time | support | 0 | Stuns all; bosses lose half their ATB bar instead. |
| `unwritten_hour` | Unwritten Hour | level 40 | 40 | all_allies | time | heal | 100 | Revives and heals the whole party. Once per battle. |
| `decode` | Decode | field | 0 | field | time | field | 0 | Reads old-world panels, blueprints and signals. |

## `corin`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `hook_feint` | Hook Feint | level 6 | 3 | one_enemy | physical | physical | 110 | Lowers the target's evasion for 2 turns. |
| `harbor_step` | Harbor Step | level 6 | 5 | self | wind | support | 0 | +30% evasion for 2 turns; the next hit does 50% more. |
| `twin_hook_flurry` | Twin-Hook Flurry | level 8 | 7 | one_enemy | physical | physical | 65 | Three hits. |
| `undertow` | Undertow | level 12 | 8 | one_enemy | water | physical | 140 | Hooks the target's feet; 50% chance of slow. |
| `keep_up` | Keep Up! | level 16 | 8 | one_ally | wind | support | 0 | Gives haste for 2 turns. Slightly longer (3) on Caelen. |
| `rigging_drop` | Rigging Drop | level 21 | 12 | one_enemy | physical | physical | 200 | A leap from above. Cannot miss. |
| `crosscurrent` | Crosscurrent | level 26 | 15 | all_enemies | water | physical | 140 | Slides through the whole enemy line. |
| `harbor_shortcut` | Harbor Shortcut | field | 0 | field | physical | field | 0 | Opens hidden routes in Port Brass. |
| `bind_arc` | Bind-Arc | boss | 0 | one_enemy | static | physical | 150 | 60% chance of bound for 2 turns. |
| `shadow_step` | Shadow Step | boss | 0 | self | static | support | 0 | Counters the next physical attack. |
| `crimson_flurry` | Crimson Flurry | boss | 0 | one_enemy | static | physical | 70 | Four hits. |

## `varek`

| id | Name | Learn | MP | Target | Element | Kind | Power | Effect |
|---|---|---|---|---|---|---|---|---|
| `null_decree` | Null Decree | boss | 0 | all_enemies | static | support | 0 | Gives bound to the party for 2 turns and empties their ATB bars. |
| `harpoon_drag` | Harpoon Drag | boss | 0 | one_enemy | physical | physical | 180 | Drags the target forward; they take 25% more damage for 1 turn. |
| `static_lash` | Static Lash | boss | 0 | all_enemies | static | magic | 130 | Crimson lightning across the party. |
| `iron_order` | Iron Order | boss | 0 | self | static | support | 0 | Shields himself and one ally or device. |
| `total_silence` | Total Silence | boss | 0 | all_enemies | static | magic | 250 | Charged for 2 turns with a clear warning; a shield or Brace is expected. |

## Sea-Syncs

Each costs every partner 25% of their maximum MP.

| id | Name | Partners | Unlock | Target | Power | Effect |
|---|---|---|---|---|---|---|
| `old_faithfuls` | Old Faithfuls | champ, sophie | level 3 | one_enemy | 220 | Champ dashes, Sophie lands on top. Causes guard_break. |
| `dog_pile` | Dog Pile | ellie, champ, sophie | level 8 | all_allies | 140 | Heals the party and gives regen. |
| `unbreakable_ward` | Unbreakable Ward | caelen, ellie | quest sq_echoes_of_the_tide_lock; usable from b27 | all_allies | 300 | A living shield of light and leaves. Nobody can fall for 1 turn. |
| `harbor_rivals` | Harbor Rivals | caelen, corin | level 10; gone once Corin leaves in b16 | one_enemy | 240 | Shield and hooks strike from both sides. |
| `ribbon_tempest` | Ribbon Tempest | tessa, ellie | quest sq_clockwork_parrot_chorus | all_enemies | 210 | Wind and ribbons sweep the field. |
| `zoomies` | Zoomies | tessa, champ | level 14 | random_enemies | 80 | Six hits on random enemies. |
| `dino_stampede` | Dino-Stampede | kate, sophie | level 16 | all_enemies | 230 | Sophie leads the herd. |
| `royal_anchor` | Royal Anchor | levi, jen | level 22 | one_enemy | 340 | Jen freezes the moment before impact. |
| `sun_and_anchor` | Sun and Anchor | levi, caelen | level 25 | one_enemy | 300 | Caelen launches Levi off his shield. |
| `deep_time` | Deep Time | kate, jen | level 28 | all_enemies | 260 | Jen opens the past and Kate invites it in. |

## Personal gear

| Character | Slot | Tag | id | Name | Found | Bonus |
|---|---|---|---|---|---|---|
| `ellie` | weapon | `staff` | `lantern_branch` | Lantern Branch | start | magic +4 |
| `ellie` | weapon | `staff` | `fernheart_staff` | Fernheart Staff | mistwood_isle shop | magic +14 |
| `ellie` | weapon | `staff` | `coral_crook` | Coral Crook | starlight_shoals chest | magic +26 |
| `ellie` | weapon | `staff` | `first_tide_staff` | First Tide Staff | mount_ignis chest | magic +40, max_mp +20 |
| `ellie` | armor | `light` | `cove_tunic` | Cove Tunic | start | defense +3, resistance +3 |
| `caelen` | weapon | `shield_blade` | `squires_sunguard` | Squire's Sunguard | start | strength +4, defense +3 |
| `caelen` | weapon | `shield_blade` | `brassrim_sunguard` | Brassrim Sunguard | port_brass shop | strength +10, defense +6 |
| `caelen` | weapon | `shield_blade` | `causeway_sunguard` | Causeway Sunguard | crownhaven_atoll shop | strength +18, defense +10 |
| `caelen` | weapon | `shield_blade` | `lagoon_sunguard` | Lagoon Sunguard | starlight_shoals shop | strength +24, defense +14 |
| `caelen` | weapon | `shield_blade` | `returned_sunguard` | Returned Sunguard | story b27 | strength +40, magic +25, defense +22 |
| `caelen` | armor | `heavy` | `sun_crest_cuirass` | Sun-Crest Cuirass | start | defense +5, resistance +2 |
| `champ` | weapon | `dog_fang` | `good_teeth` | Good Teeth | start | strength +3 |
| `champ` | weapon | `dog_fang` | `brass_fangs` | Brass Fangs | port_brass shop | strength +9 |
| `champ` | weapon | `dog_fang` | `prism_fangs` | Prism Fangs | starlight_shoals shop | strength +24, speed +4 |
| `champ` | weapon | `dog_fang` | `stormrunner_fangs` | Stormrunner Fangs | mount_ignis chest | strength +36, speed +8 |
| `champ` | armor | `dog_harness` | `compass_rose_harness` | Compass-Rose Harness | start | defense +2 |
| `sophie` | weapon | `dog_fang` | `better_teeth` | Better Teeth | start | strength +4 |
| `sophie` | weapon | `dog_fang` | `ruin_crushers` | Ruin Crushers | mistwood_isle chest | strength +16 |
| `sophie` | weapon | `dog_fang` | `reef_crushers` | Reef Crushers | starlight_shoals shop | strength +27 |
| `sophie` | weapon | `dog_fang` | `mountain_jaws` | Mountain Jaws | mount_ignis chest | strength +42, max_hp +60 |
| `sophie` | armor | `dog_harness` | `sunstone_harness` | Sunstone Harness | start | defense +4 |
| `tessa` | weapon | `ribbon_wand` | `courier_ribbon` | Courier Ribbon | start | strength +7, magic +6 |
| `tessa` | weapon | `ribbon_wand` | `festival_streamer` | Festival Streamer | crownhaven_atoll shop | strength +18, magic +16 |
| `tessa` | weapon | `ribbon_wand` | `shooting_star_wand` | Shooting Star Wand | starlight_shoals chest | strength +25, magic +24 |
| `tessa` | weapon | `ribbon_wand` | `parade_marshal` | Parade Marshal | mount_ignis chest | strength +36, magic +36, speed +5 |
| `tessa` | armor | `light` | `bell_and_star_vest` | Bell-and-Star Vest | start | defense +6, resistance +6 |
| `kate` | weapon | `amber_focus` | `lucky_amber` | Lucky Amber | start | magic +13 |
| `kate` | weapon | `amber_focus` | `museum_amber` | Museum Amber | crownhaven_atoll shop | magic +20 |
| `kate` | weapon | `amber_focus` | `storm_amber` | Storm Amber | starlight_shoals shop | magic +27 |
| `kate` | weapon | `amber_focus` | `heart_of_the_volcano` | Heart of the Volcano | mount_ignis chest | magic +42 |
| `kate` | armor | `light` | `explorers_coat` | Explorer's Coat | start | defense +10, resistance +10 |
| `levi` | weapon | `anchor_hammer` | `harbor_anchor` | Harbor Anchor | start | strength +22 |
| `levi` | weapon | `anchor_hammer` | `reefbreaker` | Reefbreaker | starlight_shoals shop | strength +31 |
| `levi` | weapon | `anchor_hammer` | `crown_anchor` | Crown Anchor | mount_ignis chest | strength +48 |
| `levi` | armor | `heavy` | `princes_coat` | Prince's Coat | start | defense +20, resistance +12 |
| `jen` | weapon | `orrery_staff` | `court_orrery` | Court Orrery | start | magic +22 |
| `jen` | weapon | `orrery_staff` | `lagoon_orrery` | Lagoon Orrery | starlight_shoals shop | magic +31 |
| `jen` | weapon | `orrery_staff` | `unwritten_orrery` | Unwritten Orrery | mount_ignis chest | magic +48, max_mp +30 |
| `jen` | armor | `light` | `hourglass_robes` | Hourglass Robes | start | defense +12, resistance +20 |
| `corin` | weapon | `twin_hooks` | `dockside_hooks` | Dockside Hooks | start | strength +8 |
| `corin` | weapon | `twin_hooks` | `gullrest_cutters` | Gullrest Cutters | mistwood_isle chest | strength +15 |
| `corin` | weapon | `twin_hooks` | `crosswind_hooks` | Crosswind Hooks | crownhaven_atoll shop | strength +22 |
| `corin` | armor | `light` | `harbor_coat` | Harbor Coat | start | defense +6, resistance +4 |

## Quest rewards from the original design

| id | Name | Slot | For | Quest | Effect |
|---|---|---|---|---|---|
| `shell_charm` | Shell-Charm | accessory | ellie | `sq_runaway_shell_bots` | healing +20%, magic +2 |
| `ironwood_collar` | Ironwood Collar | accessory | sophie | `sq_missing_bone_cracker` | defense +8 |
| `feather_boots` | Feather-Boots | accessory | anyone but the dogs | `sq_great_canopy_race` | speed +6, evasion +8% |
| `harmonic_tuner` | Harmonic Tuner | key_item | party | `sq_clockwork_parrot_chorus` | Unlocks ribbon_tempest |
| `raptor_whistle` | Raptor Whistle | accessory | kate | `sq_dino_sitting_duty` | Every Dino Call also gives the party haste for 1 turn |
| `emerald_seed` | Emerald Seed | key_item | ellie | `sq_tangled_aqueduct` | Teaches emerald_bloom |
| `royal_signet` | Royal Signet | accessory | levi | `sq_kings_lost_shanty` | strength +12 |
| `sky_thruster_part` | Sky-Thruster Part | key_item | windrunner | `sq_rogue_blueprint` | Glide over shallow reefs |
| `starlight_lantern` | Starlight Lantern | key_item | party | `sq_messages_in_neon_bottles` | Party is immune to blind and sleep |
| `festival_ribbon` | Festival Ribbon | accessory | anyone | `sq_zip_line_showdown` | Restores 3% MP each turn |
| `sea_glass_map` | Sea-Glass Map | key_item | windrunner | `sq_sunken_lighthouse` | Reveals hidden treasure cays |
| `caldera_heartstone` | Caldera Heartstone | accessory | kate | `sq_lava_lizard_friend` | Fire damage taken -50%; teaches caldera_shockwave |
| `unbreakable_shield` | Unbreakable Shield | key_item | party | `sq_echoes_of_the_tide_lock` | Unlocks unbreakable_ward (usable from b27) |
