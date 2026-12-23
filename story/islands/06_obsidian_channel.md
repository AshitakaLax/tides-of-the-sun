---
doc_type: island
id: obsidian_channel
name: The Obsidian Channel
order: 6
act: 2
beats: [b17, b18, b19, b20]
level_in: 31
level_out: 35
settlements: [last_light_rock]
dungeon: tide_lock
boss: boss_corin_catwalk
core: none
side_quests: [sq_sunken_lighthouse]
music: mus_obsidian_channel
portrait_backdrop: Corin.jpeg
---
# The Obsidian Channel

## 1. Overview

A strait of black water between the free islands and Mount Ignis, with a wall of storm across it. It is an island in this set of documents only because it needs the same information. Almost nobody lives here.

The Channel is short and narrow, with no shops worth the name and no way around. Everything that the player has collected goes in at one end. Caelen does not come out at the other.

**The feeling to aim for:** holding on.

## 2. What it builds on and what it hands forward

| strand | builds on | hands forward |
|---|---|---|
| story | the betrayal, the stolen relay, the islands' consent in b17 | Caelen's sacrifice, the open barrier, the golden light running toward the volcano |
| battle | `bound` from b16 | Bind-Arc; a duel in which Ellie and Caelen are both locked in |
| exploring | all field skills | none new; this place takes away rather than gives |
| ship | the storm prow | the engine fails; the ship is beached at Mount Ignis |
| people | five First Voices | none; it has no core |
| party | eight | Caelen is gone from b20 until b27 |

## 3. Geography and maps

Glass-black cliffs under the surface throw the current into whirlpools. Broken Tidewright sea-towers stand in two rows like a ruined avenue leading south. At the end of the avenue hangs the barrier, a wall of Static from sea to cloud. In the middle of it, over the largest whirlpool, is the Tide-Lock: two bronze gates as tall as a cathedral, and one narrow catwalk.

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_channel_north | The Black Avenue | sea | 60x60 | world chart, map_last_light_rock, map_channel_towers | whirlpools that turn the ship; reefs with salvage |
| map_channel_towers | The Broken Towers | dungeon | 45x40 | map_channel_north, map_channel_edge | climbable ruins, two optional battles, save point |
| map_channel_edge | The Edge | sea | 40x30 | map_channel_towers, map_lock_gatehouse | the last buoy; the point of no return |
| map_lock_gatehouse | Tide-Lock: Gatehouse | dungeon | 30x30 | map_channel_edge, map_lock_catwalk | counterweights, save point |
| map_lock_catwalk | Tide-Lock: The Catwalk | boss room | 60x10 | map_lock_gatehouse | braces, the duel, the last stand |

## 4. Look and sound

**Look.** Corin's portrait shows the mood: iron rail, wet stone, violet storm, crimson lightning and a volcano on the horizon. As the player goes south the palette loses one color at a time, warm colors first. The last warm thing on the screen is the gem in Caelen's shield.

| use | hex |
|---|---|
| black water | #10161F |
| foam | #9FB0BC |
| obsidian | #2A2733 |
| storm violet | #5A3B74 |
| old bronze | #7A6238 |
| Static crimson | #E0304A |
| far sunset | #E8935A |
| gem gold | #FFC23D |

**Weather.** Storm throughout. After b20 it is calm, clear and very quiet, which is worse.

**Sound.** `mus_obsidian_channel` is low strings, timpani and wind. `mus_theme_corin` returns in a minor key without its last note. In b20 all music stops when the player starts to hold the button. Only breath, wind and creaking metal remain. A single line of `mus_theme_caelen` returns with the light.

## 5. History and culture

The Tidewrights built the Lock to let the sea through to the Heart gently, so that the volcano and the tides could balance each other. Captains used to salute it. Two months before the game Varek closed it and filled the gap with Static. Anything the Lock absorbs is carried along the tide-line to the Heart of the Caldera (canon `rule_tideline`). That was a mercy of its design, and it is what saves Caelen.

## 6. The Static Tide here

| stage | beats | what the player sees |
|---|---|---|
| concentrated | b17 to b19 | a solid grey and crimson wall; sea birds turn back a mile away |
| discharged | b20 | the wall breaks into gold |
| gone | b21 onward | clear sky and a straight golden wake leading to the volcano, which nobody mentions |
| free | b30 | the Lock stands open for the first time in living memory |

## 7. Main story beats

| beat | map_id | what happens in the place | what the player learns to do |
|---|---|---|---|
| b17 | the *Windrunner*, any island | Free sailing. The islands hear the truth and lend their cores a second time. | complete old quests, final shopping |
| b18 | map_channel_north, map_channel_towers, map_channel_edge | Storm sailing. Lifelines. The game gives a clear warning and offers a separate save before `point_of_no_return`. | steer with the whirlpools, not against them |
| b19 | map_lock_gatehouse, map_lock_catwalk | The Lock begins to open. Corin is waiting. The duel, then the brace torn out. | fighting through `bound` |
| b20 | map_lock_catwalk | Caelen alone. One button. | holding on |

## 8. Side quests

| id | settlement | opens | closes | key characters | reward |
|---|---|---|---|---|---|
| sq_sunken_lighthouse | last_light_rock | b17 | b18 | anyone | sea_glass_map |

Steps are in `villages/last_light_rock.md`.

## 9. Dungeon: the Tide-Lock

**Site id:** `tide_lock`. **Length:** 15 to 20 minutes, kept short on purpose. **Idea it teaches:** some things have to be held by a person.

| room | map_id | content |
|---|---|---|
| 1. The Broken Towers | map_channel_towers | Optional climb with treasure. A last chance to train and save. |
| 2. Gatehouse | map_lock_gatehouse | Two counterweights: Sophie or Levi on one, everyone else on the other. The gates open halfway. Active party is chosen here with Ellie and Caelen locked in. Save point. |
| 3. The Catwalk | map_lock_catwalk | A straight line. Four braces, and three set easily. Corin stands at the fourth. |
| 4. The Hold | map_lock_catwalk | b20. See below. |

**The Hold, step by step.**

| seconds | what the player does | what happens |
|---|---|---|
| 0 to 5 | walks Caelen to the gap | the shield fits; the Lock stops |
| 5 to 20 | holds the confirm button | Corin shouts "Let go!" and then "Dario!"; Sophie carries Ellie |
| 20 to 50 | keeps holding | Jen's slowed time; the ship crawls toward the gate |
| 50 to 55 | keeps holding | the ship is clear; he smiles |
| 55 | nothing, input ends | the light |

If the player lets go early, Caelen drops to one knee and then stands again, and the scene waits. It cannot be failed. **Accessibility:** a setting changes the hold to a single press.

## 10. Enemies and boss

| id | name | level | role | max_hp | strength | magic | defense | resistance | speed | attack element | weak to | resists | ability | drops | xp | marks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| en_whirl_eel | Whirl Eel | 32 | swift | 330 | 68 | 47 | 24 | 25 | 50 | water | wind | water | Undertow: drags the target to the back; 30% slow | it_golden_mango 15% | 428 | 219 |
| en_static_wraith | Static Wraith | 32 | caster | 377 | 53 | 94 | 27 | 43 | 35 | static | light | physical | Hush: 25% bound for 1 turn | it_driftglass 25% | 428 | 219 |
| en_ironbound_marine | Ironbound Marine | 33 | grunt | 490 | 77 | 48 | 35 | 32 | 38 | physical | light | static | Close Ranks: raises defense of all allies | it_smoke_shell 15% | 455 | 230 |
| en_tower_gargoyle | Tower Gargoyle | 34 | tank | 815 | 83 | 49 | 61 | 33 | 27 | physical | water | wind | Stone Perch: takes 60% less damage every other turn | it_reef_tonic 15% | 602 | 302 |

### Encounters

| enc_id | map_id | enemies | times placed | note |
|---|---|---|---|---|
| enc_oc_01 | map_channel_north | en_whirl_eel x3 | 5 | on the ship's deck |
| enc_oc_02 | map_channel_north | en_static_wraith x2, en_whirl_eel x1 | 4 | on the ship's deck |
| enc_oc_03 | map_channel_towers | en_tower_gargoyle x1, en_static_wraith x2 | 4 | |
| enc_oc_04 | map_channel_towers | en_ironbound_marine x3 | 3 | they retreat by rowboat when beaten |
| enc_oc_05 | map_lock_gatehouse | en_ironbound_marine x2, en_tower_gargoyle x1 | 2 | |

### Boss: Corin on the catwalk (`boss_corin_catwalk`)

Numbers and abilities are in `characters/corin.md` section 12. The battle ends when he reaches 40% HP.

| phase | HP | behavior | the lesson |
|---|---|---|---|
| 1 | 100% to 70% | His hooks are already crimson, but he fights as he did when he was a friend, with the same feints in the same order. A player who remembers can predict him. | memory |
| 2 | 70% to 40% | The crimson on his hooks flares. He mirrors Caelen's last action. `bind_arc` on whoever healed last. `shadow_step` counters physical attacks for one turn after he laughs. | `ribbon_call_star_sprite` cures `bound` |

At 40% he stops, sees that he cannot win and looks at the brace. The scene takes over. There is no reward.

## 11. Treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_oc_01 | map_channel_north | 2000 marks | salvage inside a whirlpool, storm prow |
| ch_oc_02 | map_channel_towers | it_pearl_dew x1 | broken stair, `canopy_vault` |
| ch_oc_03 | map_channel_towers | it_storm_broth x3 | under rubble, `heavy_haul` |
| ch_oc_04 | map_lock_gatehouse | it_sun_pepper x3 | on the main path, given freely |

## 12. Travel and the Windrunner

| when | how the player travels |
|---|---|
| b17 | sail anywhere |
| b18 | the storm prow must be the active core; the ship can still turn back |
| b18 end | `point_of_no_return`: every other island closes |
| b20 | the Draw chokes the engine; the ship drifts through the gate and grounds on the beach at Mount Ignis |

## 13. Return visits and epilogue

| when | state of the place |
|---|---|
| b21 to b29 | Visible from the beach at Mount Ignis as an open gate and a calm sea. It cannot be entered. |
| b30 | The *Windrunner* passes through under sail. The crew stands up. Corin, aboard under his own promise, bows his head. |

## 14. Invented for this document

The avenue of towers, the gatehouse, the timing of the Hold, all four normal enemies and all map names. Whirlpools, sea-towers, the storm barrier, the suspended Tide-Lock, the ambush and the sacrifice are from the original design and the canon.
