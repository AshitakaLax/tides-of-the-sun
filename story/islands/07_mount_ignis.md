---
doc_type: island
id: mount_ignis
name: Mount Ignis
order: 7
act: 3
beats: [b21, b22, b23, b24, b25, b26, b27, b28, b29]
level_in: 35
level_out: 42
settlements: [cinder_landing, ashmere]
dungeon: cinder_citadel, caldera_heart
boss: boss_varek_tide_engine
core: none
side_quests: [sq_lava_lizard_friend, sq_echoes_of_the_tide_lock]
music: mus_mount_ignis
portrait_backdrop: Admiral_Varek.jpeg
---
# Mount Ignis

## 1. Overview

The volcano Kate has drawn four hundred times. It has been on the horizon of three other islands, and now it fills the screen.

Everything on Mount Ignis happens in one night. It starts at the lowest point of the story, on a beach where nobody speaks, and climbs without a break to sunrise. Every skill, friend and kindness the player has collected is asked for once on the way up.

**The feeling to aim for:** very tired people walking uphill on purpose.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | everything; most directly the mural (b10), the King's confession (b12), the charm (b14), the brace (b20) | the end of the network and of any key to it |
| battle | all statuses, Sea-Syncs and `bound` | party swapping between boss phases; the Set meter |
| exploring | each of the seven members' field skills is needed once in the citadel | nothing |
| ship | grounded; its horn is heard in b28 when the cores come back | the voyage home in b30 |
| people | five First Voices and every finished side quest | the ending tier (canon 3.3) |
| party | seven | Caelen returns in b27 |

## 3. Geography and maps

A steep cone three kilometers high, ash-black below and glowing at the seams. A curved beach on the north side faces the Channel. Cinder Landing sits on the first shelf above it. A road climbs a side ridge to Ashmere, a farming village on the shoulder where the soil is rich. Above Ashmere the ground belongs to Varek: iron stairs, obsidian bridges and the Cinder Citadel, built around the mouth of an older Tidewright station. Inside the crater is the Heart.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_ignis_beach | The Ash Beach | field | 50x20 | map_cinder_landing | the grounded *Windrunner*; no battles |
| map_ember_ridge | Ember Ridge | field | 45x40 | map_cinder_landing, map_ashmere | side ridge, cracked vents, the gecko's nest |
| map_outer_slopes | The Outer Slopes | field | 60x45 | map_ashmere, map_citadel_road | three golden memories; best training ground |
| map_citadel_road | The Citadel Road | field | 30x50 | map_outer_slopes, map_citadel_docks | iron stairs, sentries |
| map_citadel_docks | Citadel: The Docks | dungeon | 45x30 | map_citadel_road, map_citadel_works | Stilled ferrymen, first magma gate |
| map_citadel_works | Citadel: The Works | dungeon | 50x45 | map_citadel_docks, map_citadel_bridges | generators, second gate, save point |
| map_citadel_bridges | Citadel: Obsidian Bridges | dungeon | 60x30 | map_citadel_works, map_citadel_gate | lava falls, the magma wyrm, third gate |
| map_citadel_gate | Citadel: The Inner Gate | boss room | 26x20 | map_citadel_bridges, map_caldera_rim | Corin; save point before the door |
| map_caldera_rim | Caldera: The Rim | dungeon | 40x20 | map_citadel_gate, map_caldera_heart | last walk, last save, no battles |
| map_caldera_heart | The Heart of the Caldera | boss room | 40x34 | map_caldera_rim | the Tide-Engine, the column of light, Varek |

## 4. Look and sound

**Look.** Varek's portrait shows the summit: gear towers with fire at the top, lava falls, a stone balcony, violet cloud and red glowing glyphs. The lower slopes are quieter: grey ash like snow, black glass, small green ferns that have come back anyway.

| use | hex |
|---|---|
| ash | #5F5A5C |
| obsidian | #1D1A22 |
| lava | #FF6A1F |
| lava edge | #FFC043 |
| iron | #4A3A35 |
| Bind-Arc crimson | #F0304A |
| dawn | #F7B7A0 |
| Heart gold | #FFD75E |

**Light across the night.** Dusk violet in b21, blue lantern light in b22, moonlight in b23, red forge light in b24 and b25, gold from b26, and true sunrise at the end of b29. The player should be able to tell how late it is from any screenshot.

**Sound.** b21 has wind and surf only. `mus_mount_ignis` adds one instrument for each beat of the climb. `mus_ashmere` is a stopped music box. `mus_citadel` is anvils over low brass. `mus_every_voice` in b26 plays the five island tunes one after another and then together, and the player should realize that they always fitted. `mus_free_tides` ends the game.

## 5. History and culture

The Tidewrights chose this mountain because it was the one thing in the islands stronger than the sea. The Heart balanced the two. Farmers came for the soil and stayed three hundred years, on the understanding that they would leave when the mountain asked. They kept packed bags by the door. Varek came without asking the mountain anything.

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| waiting | b21 | clear sky; the Engine is finished and will not turn, because somebody is standing in the current |
| the lights go out | b22 | the islands on the horizon go dark one at a time |
| Stilled | b22 to b28 | everybody outside the party, Corin, Varek and the Ironbound stands frozen and dreaming |
| the Set | b27 end to b29 | the meter; the Stilled lift their heads together |
| free | b29 end | everyone finishes the step they had started |

**Who is awake here** (canon 3.4 rule 2): the party, Corin, Varek and the Ironbound, whose badges shield them. Machines and animals are not affected.

## 7. Main story beats

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b21 | map_ignis_beach | The crew walks up the beach. Ellie's abilities are locked. No battles. | nothing; just walk |
| b22 | map_cinder_landing | Her parents' tent. The compass, the charm, the journal. The choice is laid out with its cost. Her magic returns. | the last hub opens |
| b23 | map_ashmere | The still village. Vows. | last preparations |
| b24 | map_citadel_docks to map_citadel_bridges | Three magma gates, the ferrymen, the wyrm, the Titan. | everybody's field skill once |
| b25 | map_citadel_gate | Corin bars the door. The missing half of b13 is shown. He opens it himself. | winning without striking last |
| b26 | map_caldera_heart | The ritual. | choose the order of the voices |
| b27 | map_caldera_heart | Caelen comes home. Varek throws the switch. | none |
| b28 | map_caldera_heart | The Tide-Engine, three phases. | rotate everyone |
| b29 | map_caldera_heart | The key is made whole and let go. | one button: open the hand |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_lava_lizard_friend | cinder_landing | b22 | b26 | kate | caldera_heartstone |
| sq_echoes_of_the_tide_lock | ashmere | b22 | b26 | ellie | unbreakable_shield |

Steps are in `villages/cinder_landing.md` and `villages/ashmere.md`.

## 9. Dungeon: the Cinder Citadel and the Heart

**Site ids:** `cinder_citadel`, then `caldera_heart`. **Length:** 50 minutes. **Idea it teaches:** it took all of them.

| room | map_id | content | whose skill |
|---|---|---|---|
| 1. The Docks | map_citadel_docks | Champ finds a way around the searchlights. Ellie's gulls distract the last one. Remy is among the ferrymen; Tessa ties a ribbon on his wrist. First magma gate. | champ, ellie |
| 2. The Works, low | map_citadel_works | Coolant pipes. Jen reads the valves, and Sophie pushes the pump block home. | jen, sophie |
| 3. The Works, high | map_citadel_works | Tessa crosses the turning fans to the release. Second magma gate. Save point. | tessa |
| 4. Obsidian Bridges | map_citadel_bridges | The magma wyrm lies across the upper bridge. Kate goes first. | kate |
| 5. The Last Gate | map_citadel_bridges | The Cinder Titan holds the third magma gate. Levi breaks it, as he promised. | levi |
| 6. The Inner Gate | map_citadel_gate | Save point, then Corin. | |
| 7. The Rim | map_caldera_rim | Final save. A bench cut by the Tidewrights, facing east. | |
| 8. The Heart | map_caldera_heart | b26 to b29 without a break. After each lost battle the player restarts at the beginning of that battle, never earlier. | |

At each magma gate Levi uses `gatebreaker`. The gate has a health bar of 1500 and strikes back with heat every turn, so it is a short battle with a wall.

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_ember_wisp | Ember Wisp | 36 | caster | 439 | 59 | 104 | 30 | 48 | 38 | fire | water | fire | Flare: 20% of target max HP as fire | it_cinder_ointment 15% | 538 | 264 |
| en_ash_hound | Ash Hound | 37 | swift | 398 | 77 | 53 | 27 | 28 | 56 | fire | water | fire | Pack Call: gives haste to one ally | it_golden_mango 20% | 568 | 276 |
| en_ironbound_enforcer | Ironbound Enforcer | 38 | grunt | 589 | 88 | 55 | 40 | 36 | 42 | physical | light | static | Shield Wall: party deals 30% less physical damage for 1 turn | it_driftglass 20% | 598 | 289 |
| en_ironbound_signaller | Ironbound Signaller | 39 | caster | 487 | 63 | 112 | 33 | 52 | 41 | static | light | static | Lesser Decree: 35% bound for 1 turn | it_reef_tonic 20% | 629 | 301 |
| en_slag_walker | Slag Walker | 40 | tank | 1008 | 97 | 57 | 71 | 38 | 31 | fire | water | physical | Molten Step: leaves fire that hits all next turn | it_storm_broth 10% | 826 | 392 |
| miniboss_magma_wyrm | Magma Wyrm | 38 | boss | 2650 | 123 | 94 | 88 | 72 | 52 | fire | water | fire | see phases | it_pearl_dew, 100% once | 9196 | 3085 |
| boss_cinder_titan | Cinder Titan | 39 | boss | 3840 | 126 | 95 | 90 | 74 | 54 | fire | water | physical | see phases | it_storm_broth x3, 100% once | 9672 | 3211 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_mi_01 | map_ember_ridge | en_ember_wisp x3 | 3 | optional |
| enc_mi_02 | map_outer_slopes | en_ash_hound x3 | 5 | optional |
| enc_mi_03 | map_citadel_road | en_ironbound_enforcer x2, en_ironbound_signaller x1 | 4 | |
| enc_mi_04 | map_citadel_docks | en_ironbound_enforcer x3 | 3 | |
| enc_mi_05 | map_citadel_works | en_slag_walker x1, en_ember_wisp x2 | 5 | |
| enc_mi_06 | map_citadel_bridges | en_slag_walker x2, en_ironbound_signaller x1 | 4 | |

The Ironbound are people who chose to follow Varek. When beaten they drop their weapons and run.

### Mini-boss: Magma Wyrm

If `sq_lava_lizard_friend_done` is set there is no battle: the gecko is her baby, and Kate pats her on the nose. The drop is then given as a gift. Otherwise the wyrm fights until 25% HP and leaves alive. Every third turn she breathes in, and any water attack then cancels the blast.

### Boss: Cinder Titan

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 50% | Molten armor: physical attackers take 5% damage back. | magic, `caldera_heartstone` |
| 2 | 50% to 0% | Cools and hardens. Immune to fire, and one third of its armor cracks each time Sophie or Levi hits it. | armor breakers |

### Boss: Corin at the gate (`boss_corin_gate`)

Numbers and abilities are in `characters/corin.md` section 12. He fights with his back to the door the whole time and never steps away from it. At 0% the battle does not end by itself: the command menu shows Attack and one new command, **Hold out the compass**. Attack does nothing. Ellie lowers her staff every time.

### Final boss: Varek and the Tide-Engine (`boss_varek_tide_engine`)

Numbers and phases are in `characters/varek.md` section 12. This is what the arena does.

| phase | the arena | the Set meter |
|---|---|---|
| 1. The Admiral | the stone balcony in front of the Engine; clear floor | rises 1% each round |
| 2. The Harness | cables lift Varek into the Engine; five lights for five cores shine on him; at half health Corin tears out the relay, and the lights go out one at a time as each island's tune plays | rises 2% each round, falls 15% when the relay breaks |
| 3. The Last Order | the floor is breaking into rings; the sky is getting light | rises 2% each round, falls 1% for each different member who acts |

The starting value comes from the Hope Gauge (canon 3.2). The rises and falls in this table are starting values for tuning. At 100% the battle is lost and can be retried from its beginning.

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_mi_01 | map_outer_slopes | stormrunner_fangs | buried; Champ finds his own |
| ch_mi_02 | map_outer_slopes | it_storm_broth x2 | behind a cinder drift |
| ch_mi_03 | map_ember_ridge | heart_of_the_volcano | cracked vent; Kate has to be lifted up |
| ch_mi_04 | map_citadel_docks | parade_marshal | crane cab, Tessa |
| ch_mi_05 | map_citadel_works | mountain_jaws | under the pump block, Sophie |
| ch_mi_06 | map_citadel_works | unwritten_orrery | sealed Tidewright locker, Jen |
| ch_mi_07 | map_citadel_bridges | crown_anchor | behind the wyrm |
| ch_mi_08 | map_citadel_bridges | it_pearl_dew x1 | lower bridge |
| ch_mi_09 | map_caldera_rim | first_tide_staff | growing out of the rock beside the bench; it lets go when Ellie asks |

Each member finds their own last weapon by their own skill.

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| b21 to b29 | The ship is aground with a dead engine. No travel. The player may walk back to Cinder Landing until b26. |
| b28 | The relay breaks, the cores wake and the ship's horn sounds. |
| b30 | She floats off on the high tide and takes the cores home. |

## 13. Return visits and epilogue

| when | state of the island |
|---|---|
| b26 on | The way down is closed until the end. |
| b30 | Ash has begun to fall as fertilizer and nothing else. Ashmere unpacks its bags. A small magma gecko supervises. |

There is no play after the credits. The separate save offered in b18, before `point_of_no_return`, is kept, so that the player can go back from there, finish side quests and see a brighter ending.

## 14. Invented for this document

The village on the shoulder and its packed bags, the light plan, the room-by-room use of skills, the enemies Ember Wisp, Ash Hound, Slag Walker and the two Ironbound types, all map names and the Set meter's rate. Obsidian bridges, generators, lava falls, magma wyrms, cinder titans and elite enforcers are from the original design.
