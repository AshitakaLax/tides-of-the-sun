---
doc_type: settlement
id: cinder_landing
name: Cinder Landing
island: mount_ignis
kind: base camp
population: 2, both Stilled
beats: [b22]
services: [inn, general_shop, armory, save]
side_quests: [sq_lava_lizard_friend]
first_visit_level: 35
music: mus_cinder_landing
---
# Cinder Landing

## 1. Overview

A Tidewright way station on a warm shelf above the beach, and beside it one patched tent that Ellie helped to sew. This is the last inn, the last shop and the place where the story turns from grief to purpose.

There is nobody awake to talk to except the crew and one very old, very polite machine. That emptiness is deliberate. The player should notice how much they miss being talked over.

## 2. Layout and maps

| map_id | name | kind | size in tiles | connects to | what is there |
|---|---|---|---|---|---|
| map_cinder_landing | Cinder Landing | town | 35x28 | map_ignis_beach, map_ember_ridge, map_way_station, map_surveyors_tent | campfire ring, warm spring, view north to the islands |
| map_way_station | The Way Station | interior | 20x14 | map_cinder_landing | bunks, counter, the steward |
| map_surveyors_tent | The Surveyors' Tent | interior | 12x10 | map_cinder_landing | two cots, instruments, the journal, a tent flap about to be opened |

## 3. Look and sound

Pale old stone kept warm from beneath, steam, blue lamps. The tent is the only soft thing on the mountain: sailcloth in four colors with crooked child's stitching along one seam.

Uses the island palette plus lamp blue #6FB7FF, the same blue as Lantern Cove's lanterns for people at sea. `mus_cinder_landing` is the Verbena Cay tune on one guitar, very slow, and it starts only after Ellie's magic returns.

## 4. Daily life and culture

The station was built for travelers visiting the Heart in the days when people did. Its steward has swept the floor every morning for about a thousand years. In that time it has had nine guests. It remembers how each of them took their tea.

## 5. People

| id | name | role | map_id | personality | want |
|---|---|---|---|---|---|
| npc_steward_brindlewick | Brindlewick | clockwork steward; inn and shop | map_way_station | courteous, unhurried, delighted | for someone to stay to breakfast |
| maren | Maren | Ellie's mother, Stilled | map_surveyors_tent | see the journal | reaching for the tent flap |
| tomas | Tomas | Ellie's father, Stilled | map_surveyors_tent | see the journal | pencil in hand, mid-joke |

Champ believes that the steward was named after him. Nobody corrects him.

## 6. Services

| service | detail |
|---|---|
| inn | the bunks, free. "Guests do not pay. Guests are the point." |
| save | the campfire |
| special | sets the `tide_core_shard`, if the player has it |

Brindlewick sells from old stores and from the crates that washed up with the *Windrunner*.

| item_id | shop | price | from |
|---|---|---|---|
| it_golden_mango | Way Station | 80 | b22 |
| it_reef_tonic | Way Station | 150 | b22 |
| it_driftglass | Way Station | 60 | b22 |
| it_sun_pepper | Way Station | 120 | b22 |
| it_storm_broth | Way Station | 320 | b22 |
| it_cinder_ointment | Way Station | 140 | b22 |
| cinderproof_cloak | Way Station | 3600 | b22 |
| obsidian_plate | Way Station | 4200 | b22 |
| emberhide_harness | Way Station | 3800 | b22 |
| lava_glass_ring | Way Station | 2800 | b22 |

## 7. How it changes with the story

| from beat | state | visible change |
|---|---|---|
| b22 start | silent | no music, no shop; the player can only walk to the tent |
| b22 end | resolved | the shop opens, music starts, every seabird on the mountain is sitting on the roof |
| b23 to b25 | hub | crew members say one new line after each beat |
| b26 | closed | the way down is shut |
| b30 | free | Maren opens the tent flap and her daughter is standing there; Brindlewick makes breakfast for eleven |

## 8. Story beats here

| beat | place | staging |
|---|---|---|
| b22 | the tent | Ellie recognizes the stitching before she recognizes anything else. |
| b22 | the shelf's edge | The lights of the islands go out one at a time: Starlight, Crownhaven, Port Brass, Mistwood, and last of all Verbena Cay. |
| b22 | the campfire | Champ drops the compass in her lap. It points up the mountain. The charm is warm. Jen reads the journal aloud and leaves nothing out. |
| b22 | the campfire | Ellie asks each person. The player walks her to each one and presses confirm. Then she calls. |

## 9. Side quests here

### sq_lava_lizard_friend: Kate's Lava-Lizard Friend

| field | value |
|---|---|
| giver | kate |
| opens / closes | b22 end / b26 |
| needs in party | kate |
| recommended level | 36 |
| reward | caldera_heartstone |
| Hope Gauge | 3 points |

| step | map_id | what the player does | done when |
|---|---|---|---|
| 1 | map_ember_ridge | Kate has stopped beside a cracked vent. A small magma-plated gecko is hiding in it. She does not shout. It is the first time she has met an animal quietly. | Kate spoken to |
| 2 | map_ember_ridge | Find a stone that is warm but not hot. Three choices; hold each to feel it through the controller or see it glow. | stone offered |
| 3 | map_ember_ridge | Clear falling cinders from the nest for 40 seconds. No battle. | nest safe |
| 4 | map_ember_ridge | It climbs onto Ellie's boot and goes to sleep. She smiles before she notices. | reward given |

**Why it matters.** The magma wyrm in b24 is its mother. Name choices for the gecko: Cinder, Pebble or Kevin.

## 10. Secrets and treasure

| chest_id | map_id | contents | how to reach it |
|---|---|---|---|
| ch_cl_01 | map_way_station | it_pearl_dew x1 | Brindlewick has been keeping it for the tenth guest |
| ch_cl_02 | map_surveyors_tent | nothing | a parcel with Ellie's name on it, for her birthday. She leaves it shut until b30. |

## 11. Sample dialogue

| speaker | state | line |
|---|---|---|
| npc_steward_brindlewick | first meeting | "Seven guests. *Seven.* Forgive me. I shall need to find the good cups." |
| npc_steward_brindlewick | shop | "I am told that money is customary. I find it charming." |
| npc_steward_brindlewick | before the climb | "Breakfast is at dawn. I will lay a place for the young man as well." |
| tomas (journal margin) | b22 | "M. says the King Tide figures are certain. I say the soup is not." |
| maren (journal) | b22 | "The Face, a sun that shelters, borne by a Warden. Ask Bastian when we are home." |

## 12. Ties to other places

- The rest of the chart from Gran Odile's cottage is pinned inside the tent.
- Eudora's biscuit tin from Last Light Rock is on the shelf, empty.

## 13. Invented for this document

The way station, the steward, the birthday parcel and the gecko's names. The camp and the quest are from the original design. The tent and the journal are from the canon, along with the rule that a machine must run the shop.
