---
doc_type: character
id: sophie
status: draft_for_review
canon_version: 1.2
---
# Sophie

## 1. Snapshot

- **Who:** 5, giant solid-brown pitbull. Champ's sister, from the same litter.
- **In one line:** A boulder that loves you.
- **Role in the story:** The anchor. When everything is falling apart, she sits down next to somebody.
- **Opposite of:** Champ. He finds the trouble and she ends it.

## 2. Appearance

From the portrait:

- Same height as Champ and clearly heavier. Broad head, barrel chest, thick legs planted wide.
- One solid, warm **red-brown** coat with no stripes. Small white patches on the throat and chest, and pale toes.
- Amber-brown eyes, a dark nose, and ears that fold over at the tips like Champ's. A huge, open, tongue-out grin.
- Tail held low and relaxed.
- **Red bandana** knotted at the back of her neck.
- Heavy brown leather harness with a tooled breastplate, brass scrollwork, and a glowing **amber stone in a brass sun** at its center. Small brass-edged plates sit over her shoulders.
- Curved iron guards edged in brass on both front legs, carved with glowing amber runes.
- In the portrait she also wears the **Ironwood Collar**: a wide, dark, carved band with brass bars. That is her reward from `sq_missing_bone_cracker`, and the log and the stone aqueduct behind her belong to the same quest.
- **Magic look:** rings of amber light and cracked paving spreading from one planted paw, with small stones jumping.

For the sprite, the readable shapes are the block body, the red bandana, the amber glow on her chest and the very wide smile.

**About the amber stone.** It looks like the gem in Caelen's shield because it is the same old Warden pattern, an ordinary piece from Bastian's sea chest. It is **not** part of the Sun-Key and never reacts to the compass. **[new]**

| Version | Used | Change |
|---|---|---|
| `sophie_unlit` | b01 to b03 | Plain leather collar. The amber stone and runes are dark until she is Kindled in b04 **[new]** |
| `sophie_default` | b04 onward | As the portrait, with the plain leather collar |
| `sophie_ironwood` | after `sq_missing_bone_cracker` | Exactly as the portrait |
| `sophie_guard` | b20 to b22 | Current look, sitting pressed against Ellie in every scene |

## 3. Personality

- **Calm.** Nothing hurries her except food and Ellie's voice.
- **Gentle on purpose.** She knows how strong she is and carries eggs without cracking them.
- **Stubborn.** When she plants her feet, the discussion is over.
- **Quietly bossy.** She herds people to bed.
- **Afraid of:** nothing outside. She does not like it when Ellie cries.
- **Likes:** driftwood logs, laps too small for her, the cook. **Dislikes:** raised voices.

## 4. Voice

No words, ever. One low woof, rarely used, so that it matters when it comes. Also deep sighs, snores, and a thump of the tail.

- Text box style: `*Sophie sits on the problem.*`
- In battle: `*...Woof.*`
- Victory: flops over and waits to be admired.
- Low HP: still standing, just closer to Ellie.

## 5. Backstory

She came ashore in the same crate as Champ. **[new]** She was the runt until she started eating, and then she was not. By two she was hauling nets with the fishers of Lantern Cove, who paid her in fish. The "bone-cracker" of her side quest is her favorite chew, a length of ironwood that she has carried home every evening for years.

When Maren and Tomas left, Champ waited on the dock. Sophie went to Ellie's room and lay across the doorway.

## 6. Motives

| | |
|---|---|
| **Want** | Everyone in one place where she can see them |
| **Need** | To let the people she guards take some risks of their own |
| **Fear** | Something getting past her |
| **False belief** | If she stands in front, nothing can reach them |
| **Truth she reaches** | Caelen stood in front too, and trusted her to carry the rest. Afterward, what the others need is someone beside them |

## 7. Relationships

| With | Bond |
|---|---|
| `ellie` | Her job, and her heart. |
| `champ` | Little brother by nine minutes, and she does not let him forget it. **[new]** |
| `caelen` | Sat on him the day they met. Recognizes a fellow wall. |
| `kate` | Official bed. Papa Joss made it a condition in b09, and Sophie takes it seriously. |
| `levi` | Tug-of-war. The score is even, and he tells people he let her win. |
| `jen` | Lies on her feet when she works too late. |
| `tessa` | Landing pad. |
| `corin` | Let him sleep against her side, which she does for few people. After b16 she stands between him and Ellie. In b25 she is the first to walk up to him. |
| `varek` | The only person she ever growls at. |

## 8. Arc, beat by beat

| Beat | What she does |
|---|---|
| b01 | Holds the reef bucket in her mouth and is proud of it. |
| b02 | Lies down across Gran's feet. Told to stay, she is in the skiff before Ellie is. |
| b03 to b04 | Takes the weight of the beam off Caelen. Licks the core, and is Kindled. |
| b06 | Blocks an alley with her whole body. |
| b09 | Becomes Kate's official bed. |
| b14 | The pillow. |
| b16 | Puts herself between Ellie and Corin. Does not growl at him. |
| b20 | Caelen says, "Sophie. Take her home." She takes Ellie by the belt and carries her to the ship. She has never once let Ellie leave a shore alone. |
| b21 | Does not move from Ellie's side. |
| b24 | Breaks doors with Levi. |
| b25 | After the duel, walks up to Corin and leans on him. It is the first forgiveness he gets. |
| b27 | Completes the dog-pile. |
| b28 | Holds the line when Varek's harpoon tries to drag someone away. |
| b30 | Asleep on Champ. |

## 9. Combat role and ability growth

**Job:** tank and armor breaker. The most HP in the party and the lowest speed. She opens enemies up so that others can hurt them.

**Growth idea:** she guards one friend, then the whole party. `stand_fast` means Varek's Harpoon Drag cannot move her, so she is a real answer to the final boss.

**Exploring:** `heavy_haul` moves logs, boulders and wreckage. It works whenever Sophie is in the crew, active or not.

| Learned | Ability | id | MP | Element | Power | Effect |
|---|---|---|---|---|---|---|
| Passive | Stand Fast | `stand_fast` |  | physical |  | Immune to being knocked back or dragged; -10% damage taken. |
| Level 1 | Power Slam | `power_slam` | 4 | physical | 130 | 70% chance of guard_break. |
| Level 5 | Bone Cracker | `bone_cracker` | 6 | physical | 160 | Double damage to targets with guard_break. |
| Level 9 | Big Lean | `big_lean` | 6 | physical |  | Takes all damage aimed at one ally for 2 turns. |
| Level 15 | Ground Shaker | `ground_shaker` | 12 | physical | 110 | 30% chance of stun. |
| Level 22 | Iron Hide | `iron_hide` | 8 | physical |  | Defense up 60% for 3 turns. |
| Level 30 | Avalanche Slam | `avalanche_slam` | 18 | physical | 270 | Removes shields, then hits. |
| Level 36 | Wall of Sophie | `wall_of_sophie` | 20 | physical |  | Takes every hit aimed at the party for 1 turn, at half damage. |
| Field | Heavy Haul | `heavy_haul` |  | physical |  | Moves logs, boulders and wreckage. |

**Sea-Syncs**

| Name | id | With | Unlock | Effect |
|---|---|---|---|---|
| Old Faithfuls | `old_faithfuls` | `champ` | level 3 | Champ dashes, Sophie lands on top. Causes guard_break. |
| Dog Pile | `dog_pile` | `ellie`, `champ` | level 8 | Heals the party and gives regen. |
| Dino-Stampede | `dino_stampede` | `kate` | level 16 | Sophie leads the herd. |

**AI default:** break armor on the toughest enemy, guard anyone below 40% HP.

## 10. Quests, gear and Hope Gauge

| Gear | id | Slot | Found | Bonus |
|---|---|---|---|---|
| Better Teeth | `better_teeth` | weapon | start | strength +4 |
| Ruin Crushers | `ruin_crushers` | weapon | mistwood_isle chest | strength +16 |
| Reef Crushers | `reef_crushers` | weapon | starlight_shoals shop | strength +27 |
| Mountain Jaws | `mountain_jaws` | weapon | mount_ignis chest | strength +42, max_hp +60 |
| Sunstone Harness | `sunstone_harness` | armor | start | defense +4 |
| Ironwood Collar | `ironwood_collar` | accessory | `sq_missing_bone_cracker` | defense +8 |
| Festival Ribbon | `festival_ribbon` | accessory | `sq_zip_line_showdown` | Restores 3% MP each turn |

- **Her quest:** `sq_missing_bone_cracker` (hauls the driftwood off the aqueduct).

## 11. Continuity rules

1. Sophie is solid red-brown, strong, and wears red. Champ is brindle, fast, and wears teal. Never swap them.
2. The amber stone on her harness is not part of the Sun-Key.
3. She never speaks.
4. She growls only at Varek.
5. She is Kindled at Verbena Cay and cannot be controlled.
6. No dog dies, is lost or is left behind at any point.

## 12. Game data

```yaml
id: sophie
display_name: Sophie
role: Tank and armor breaker
age: 5
home: lantern_cove
home_note: null
portrait: Sophie.jpeg
kind: party
join_beat: b01
join_level: 1
leave_beat: null
return_beat: null
kindled_by: core_verbena
base_stats: {max_hp: 86, max_mp: 8, strength: 14, magic: 3, defense: 14, resistance: 8, speed: 7}
growth_per_level:
  max_hp: 15
  max_mp: 1.1
  strength: 2.3
  magic: 0.4
  defense: 2.3
  resistance: 1.2
  speed: 0.5
weak_to: [static]
resists: [physical]
weapon_tag: dog_fang
armor_tag: dog_harness
starting_gear: [better_teeth, sunstone_harness]
personal_gear:
- id: better_teeth
  name: Better Teeth
  slot: weapon
  found: start
  bonus: {strength: 4}
- id: ruin_crushers
  name: Ruin Crushers
  slot: weapon
  found: mistwood_isle chest
  bonus: {strength: 16}
- id: reef_crushers
  name: Reef Crushers
  slot: weapon
  found: starlight_shoals shop
  bonus: {strength: 27}
- id: mountain_jaws
  name: Mountain Jaws
  slot: weapon
  found: mount_ignis chest
  bonus: {strength: 42, max_hp: 60}
- id: sunstone_harness
  name: Sunstone Harness
  slot: armor
  found: start
  bonus: {defense: 4}
quest_gear: [ironwood_collar, festival_ribbon]
story_items:
- id: sunstone_harness
  note: null
abilities:
- id: stand_fast
  name: Stand Fast
  learn_type: passive
  learn_value: null
  mp: 0
  target: self
  element: physical
  kind: passive
  power: 0
  effect: Immune to being knocked back or dragged; -10% damage taken.
- id: power_slam
  name: Power Slam
  learn_type: level
  learn_value: 1
  mp: 4
  target: one_enemy
  element: physical
  kind: physical
  power: 130
  effect: 70% chance of guard_break.
- id: bone_cracker
  name: Bone Cracker
  learn_type: level
  learn_value: 5
  mp: 6
  target: one_enemy
  element: physical
  kind: physical
  power: 160
  effect: Double damage to targets with guard_break.
- id: big_lean
  name: Big Lean
  learn_type: level
  learn_value: 9
  mp: 6
  target: one_ally
  element: physical
  kind: support
  power: 0
  effect: Takes all damage aimed at one ally for 2 turns.
- id: ground_shaker
  name: Ground Shaker
  learn_type: level
  learn_value: 15
  mp: 12
  target: all_enemies
  element: physical
  kind: physical
  power: 110
  effect: 30% chance of stun.
- id: iron_hide
  name: Iron Hide
  learn_type: level
  learn_value: 22
  mp: 8
  target: self
  element: physical
  kind: support
  power: 0
  effect: Defense up 60% for 3 turns.
- id: avalanche_slam
  name: Avalanche Slam
  learn_type: level
  learn_value: 30
  mp: 18
  target: one_enemy
  element: physical
  kind: physical
  power: 270
  effect: Removes shields, then hits.
- id: wall_of_sophie
  name: Wall of Sophie
  learn_type: level
  learn_value: 36
  mp: 20
  target: all_allies
  element: physical
  kind: support
  power: 0
  effect: Takes every hit aimed at the party for 1 turn, at half damage.
- id: heavy_haul
  name: Heavy Haul
  learn_type: field
  learn_value: null
  mp: 0
  target: field
  element: physical
  kind: field
  power: 0
  effect: Moves logs, boulders and wreckage.
sea_syncs: [old_faithfuls, dog_pile, dino_stampede]
boss_fights: []
palette:
  coat: '#a8683c'
  coat_shadow: '#74432a'
  white_markings: '#ecd9c4'
  nose: '#4a4040'
  eyes: '#a8602a'
  bandana: '#c4483c'
  leather: '#6a3d28'
  brass: '#c79a45'
  leg_guard_iron: '#5a4c44'
  ironwood_collar: '#5a3424'
  amber_glow: '#ffb43a'
expressions: [calm, big_grin, side_eye, stern, soft_eyes, asleep]
special_animations: [lean_on_ally, haul_log, slam, plant_feet, sit_on_someone, join_dog_pile]
voice_direction: One low woof, used sparingly. Sighs and snores.
music_theme:
  id: mus_theme_dogs
  description: hand drum and plucked bass, slow version
relationships:
- with: ellie
  bond: her heart
- with: champ
  bond: brother
- with: kate
  bond: official bed
- with: levi
  bond: tug-of-war rival
- with: caelen
  bond: fellow wall
- with: corin
  bond: first to forgive
- with: varek
  bond: growls
story_states:
- from_beat: b01
  state: Stands between Ellie and the water.
- from_beat: b04
  state: Kindled. Licked the core.
- from_beat: b09
  state: Appointed official bed of Kate.
- from_beat: b16
  state: Puts herself between Ellie and Corin.
- from_beat: b20
  state: Carries Ellie to the ship.
- from_beat: b21
  state: Will not leave Ellie's side.
- from_beat: b25
  state: First to walk up to Corin afterwards.
- from_beat: b27
  state: Completes the dog-pile.
- from_beat: b30
  state: Asleep on Champ.
```
