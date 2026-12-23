---
doc_type: character
id: champ
status: draft_for_review
canon_version: 1.2
---
# Champ

## 1. Snapshot

- **Who:** 5, giant brindle pitbull. Sophie's brother, from the same litter.
- **In one line:** Fast legs, soft heart, and a nose that is never wrong.
- **Role in the story:** The scout. He finds the way, and he always knows who is sad.
- **Opposite of:** Sophie. He runs ahead and she stands firm.

## 2. Appearance

From the portrait:

- Big, deep-chested and muscular, with long legs and a narrow waist, usually caught mid-trot with one front paw lifted. Shoulder height reaches Ellie's ribs.
- Warm brown coat with dark **brindle stripes** from head to tail. A thin white blaze runs up between his eyes and widens over his muzzle. White on the chest and on the toes of every paw.
- Amber-orange eyes, a dark nose, and a thoughtful, slightly worried brow. Both ears stand up and fold over at the tips. The ears are his main facial expression.
- A long, tapering tail with a dark tip, carried high.
- **Teal bandana** knotted at the back of his neck, under a studded leather collar with a round **cyan medallion**.
- Brown leather harness with a brass **compass rose** on the chest. A small canvas saddle pack on his back holds rolled charts and a green bottle.
- Leather and brass cuffs on both front legs, each with two small cyan lights.
- **Magic look:** ribbons of teal and pale-gold wind around his paws, with leaves caught in them.

For the sprite, the readable shapes are the stripes, the teal bandana, the saddle pack and the high tail. He must look leaner than Sophie at 16-bit size.

| Version | Used | Change |
|---|---|---|
| `champ_unlit` | b01 to b03 | As the portrait, but the medallion and cuff lights are dark. They are old Tidewright pieces he dug up on the beach, and they light when he is Kindled in b04 **[new]** |
| `champ_default` | b04 onward | As the portrait |
| `champ_searching` | b21 | Wet, tail down, nose to the sand |

## 3. Personality

- **Optimist.** Every door is about to open and every stranger is about to have food.
- **Restless.** Circles three times before lying down, then gets up again.
- **Nosy.** Reads the world by smell and shares his findings.
- **Honest judge of people,** with one mistake: he likes Corin at once, and he is right to. The Corin he smelled is real.
- **Afraid of:** clockwork parrots and thunder. He pretends he is not.
- **Likes:** mango, fish heads, running for no reason. **Dislikes:** baths, closed gates.

## 4. Voice

No words, ever. Sounds: short bark (look), double bark (follow me), huff (disagree), whine (someone is hurt), and a huge squeaking yawn. Other characters may translate, and Ellie is usually right.

- Text box style: `*Champ huffs and points with his whole face.*`
- In battle: `*WOOF!*`
- Victory: runs one full lap around the party.
- Low HP: limps, and still wags.

## 5. Backstory

Champ and Sophie washed into Lantern Cove as pups in a fishing crate, five years before the game. **[new]** Ellie, then eight, nursed them. Champ learned the island by following smells, so he knows every path, burrow and buried pumpkin on Verbena Cay. When Maren and Tomas sailed, he sat on the dock for two days. Since then he has not let Ellie go to the shore alone.

## 6. Motives

| | |
|---|---|
| **Want** | Go with Ellie. Also snacks |
| **Need** | To learn that he cannot find everyone by running faster |
| **Fear** | Being left on the dock again |
| **False belief** | Someone who goes out of smelling range is gone |
| **Truth he reaches** | Someone out of reach can still be found. He is the one who hands Ellie the compass |

## 7. Relationships

| With | Bond |
|---|---|
| `ellie` | His person. |
| `sophie` | Sister, pillow and rival for the bed. She outranks him. |
| `caelen` | Has decided that Caelen needs supervision near ropes. |
| `tessa` | Racing partner. Unsettled score. |
| `kate` | She throws things. Excellent. |
| `levi` | Tries to steal his boots. |
| `jen` | Gets the best ear scratches from her when she thinks nobody is watching. |
| `corin` | Loved him first. After b16 he growls once, then whines. In b25 he sniffs Corin's hand and his tail moves. |
| `varek` | Will not go near the pocket watch. |

## 8. Arc, beat by beat

| Beat | What he does |
|---|---|
| b01 | Refuses to let Ellie walk the shore alone. Finds the stranded sea bird by scent. |
| b02 | Nudges Gran's hand. It does not move. He is the first to show that something is wrong with her. |
| b03 to b04 | Finds the way around the falling pier. Puts a paw on the core with the others and is Kindled. |
| b06 | Chases the clockwork magpie and is beaten to it by Tessa. Respect. |
| b08 | First aboard the *Windrunner*, and finds an old glove of Dario's. Corin puts it in his pocket and says nothing. **[new]** |
| b14 | Center of the deck pillow. |
| b16 | Growls at Corin for the first time. |
| b20 to b21 | Searches the shoreline until dark **[new]**, then lies down across Ellie's feet. |
| b22 | Pulls the compass out of Ellie's bag and drops it in her lap. **This is the moment the story turns.** |
| b23 to b24 | Leads the crew through Ashmere, then finds the trails up the mountain. |
| b27 | Reaches Caelen half a second after Ellie. |
| b30 | Asleep in the sun on the dock. |

## 9. Combat role and ability growth

**Job:** first striker. High speed and evasion, medium damage, low defense. He slows enemies and speeds up friends.

**Growth idea:** he goes from a single dash, to setting the pace for the team, to a strike that cannot be dodged.

**Exploring:** `scent_trail` shows a faint dotted trail to hidden paths and buried objects. It works whenever Champ is in the crew, active or not.

| Learned | Ability | id | MP | Element | Power | Effect |
|---|---|---|---|---|---|---|
| Passive | Sidestep | `sidestep` |  | physical |  | +15% evasion. |
| Level 1 | Brindle Dash | `brindle_dash` | 3 | physical | 120 | Always acts first in the queue. |
| Level 5 | Ankle Nip | `ankle_nip` | 4 | physical | 90 | 60% chance of slow. |
| Level 10 | Come-On Howl | `come_on_howl` | 8 | wind |  | Gives haste for 3 turns. |
| Level 16 | Double Dash | `double_dash` | 10 | physical | 100 | Two dashes on random enemies. |
| Level 23 | Brindle Blur | `brindle_blur` | 8 | wind |  | +40% evasion for 3 turns; dodging triggers a counterattack. |
| Level 29 | Bowl Over | `bowl_over` | 14 | physical | 130 | Runs through the whole enemy line. |
| Level 36 | Lightning Dash | `lightning_dash` | 18 | wind | 280 | Cannot miss. |
| Field | Scent Trail | `scent_trail` |  | physical |  | Reveals hidden paths and buried objects. |

**Sea-Syncs**

| Name | id | With | Unlock | Effect |
|---|---|---|---|---|
| Old Faithfuls | `old_faithfuls` | `sophie` | level 3 | Champ dashes, Sophie lands on top. Causes guard_break. |
| Dog Pile | `dog_pile` | `ellie`, `sophie` | level 8 | Heals the party and gives regen. |
| Zoomies | `zoomies` | `tessa` | level 14 | Six hits on random enemies. |

**AI default:** slow the fastest enemy, then attack the one with the lowest HP.

## 10. Quests, gear and Hope Gauge

| Gear | id | Slot | Found | Bonus |
|---|---|---|---|---|
| Good Teeth | `good_teeth` | weapon | start | strength +3 |
| Brass Fangs | `brass_fangs` | weapon | port_brass shop | strength +9 |
| Prism Fangs | `prism_fangs` | weapon | starlight_shoals shop | strength +24, speed +4 |
| Stormrunner Fangs | `stormrunner_fangs` | weapon | mount_ignis chest | strength +36, speed +8 |
| Compass-Rose Harness | `compass_rose_harness` | armor | start | defense +2 |
| Festival Ribbon | `festival_ribbon` | accessory | `sq_zip_line_showdown` | Restores 3% MP each turn |

- **His quests:** `sq_runaway_shell_bots` (sniffs out the buried beacon) and `sq_messages_in_neon_bottles` (tracks faint scents to find each owner).

## 11. Continuity rules

1. Champ is brindle, fast, and wears teal. Sophie is solid red-brown, strong, and wears red. Never swap them.
2. He is male. She is female. They are siblings.
3. He never speaks, even in dreams or visions.
4. He is Kindled at Verbena Cay and cannot be controlled.
5. No dog dies, is lost or is left behind at any point.

## 12. Game data

```yaml
id: champ
display_name: Champ
role: Scout and fast striker
age: 5
home: lantern_cove
home_note: null
portrait: Champ.jpeg
kind: party
join_beat: b01
join_level: 1
leave_beat: null
return_beat: null
kindled_by: core_verbena
base_stats: {max_hp: 62, max_mp: 8, strength: 13, magic: 3, defense: 9, resistance: 7, speed: 15}
growth_per_level:
  max_hp: 11
  max_mp: 1.2
  strength: 2.1
  magic: 0.5
  defense: 1.4
  resistance: 1.1
  speed: 1.2
weak_to: [static]
resists: [wind]
weapon_tag: dog_fang
armor_tag: dog_harness
starting_gear: [good_teeth, compass_rose_harness]
personal_gear:
- id: good_teeth
  name: Good Teeth
  slot: weapon
  found: start
  bonus: {strength: 3}
- id: brass_fangs
  name: Brass Fangs
  slot: weapon
  found: port_brass shop
  bonus: {strength: 9}
- id: prism_fangs
  name: Prism Fangs
  slot: weapon
  found: starlight_shoals shop
  bonus: {strength: 24, speed: 4}
- id: stormrunner_fangs
  name: Stormrunner Fangs
  slot: weapon
  found: mount_ignis chest
  bonus: {strength: 36, speed: 8}
- id: compass_rose_harness
  name: Compass-Rose Harness
  slot: armor
  found: start
  bonus: {defense: 2}
quest_gear: [festival_ribbon]
story_items:
- id: compass_rose_harness
  note: null
abilities:
- id: sidestep
  name: Sidestep
  learn_type: passive
  learn_value: null
  mp: 0
  target: self
  element: physical
  kind: passive
  power: 0
  effect: +15% evasion.
- id: brindle_dash
  name: Brindle Dash
  learn_type: level
  learn_value: 1
  mp: 3
  target: one_enemy
  element: physical
  kind: physical
  power: 120
  effect: Always acts first in the queue.
- id: ankle_nip
  name: Ankle Nip
  learn_type: level
  learn_value: 5
  mp: 4
  target: one_enemy
  element: physical
  kind: physical
  power: 90
  effect: 60% chance of slow.
- id: come_on_howl
  name: Come-On Howl
  learn_type: level
  learn_value: 10
  mp: 8
  target: one_ally
  element: wind
  kind: support
  power: 0
  effect: Gives haste for 3 turns.
- id: double_dash
  name: Double Dash
  learn_type: level
  learn_value: 16
  mp: 10
  target: random_enemies
  element: physical
  kind: physical
  power: 100
  effect: Two dashes on random enemies.
- id: brindle_blur
  name: Brindle Blur
  learn_type: level
  learn_value: 23
  mp: 8
  target: self
  element: wind
  kind: support
  power: 0
  effect: +40% evasion for 3 turns; dodging triggers a counterattack.
- id: bowl_over
  name: Bowl Over
  learn_type: level
  learn_value: 29
  mp: 14
  target: all_enemies
  element: physical
  kind: physical
  power: 130
  effect: Runs through the whole enemy line.
- id: lightning_dash
  name: Lightning Dash
  learn_type: level
  learn_value: 36
  mp: 18
  target: one_enemy
  element: wind
  kind: physical
  power: 280
  effect: Cannot miss.
- id: scent_trail
  name: Scent Trail
  learn_type: field
  learn_value: null
  mp: 0
  target: field
  element: physical
  kind: field
  power: 0
  effect: Reveals hidden paths and buried objects.
sea_syncs: [old_faithfuls, dog_pile, zoomies]
boss_fights: []
palette:
  coat: '#9a6238'
  brindle_stripes: '#4a2f20'
  white_markings: '#f0e4d4'
  nose: '#3a302f'
  eyes: '#c9762c'
  bandana: '#2f8a8c'
  leather: '#6e402a'
  brass: '#c79a45'
  saddle_pack: '#a08a62'
  cyan_glow: '#7ff0ea'
  wind_magic: '#cfe8b0'
expressions: [tongue_out, alert_ears, head_tilt, worried, proud, asleep]
special_animations: [sniff_trail, point_with_paw, dash_blur, spin_before_lying, tail_wag, join_dog_pile]
voice_direction: Barks, huffs and one very long yawn. No words.
music_theme:
  id: mus_theme_dogs
  description: hand drum and plucked bass, quick version
relationships:
- with: ellie
  bond: his person
- with: sophie
  bond: sister
- with: tessa
  bond: racing partner
- with: corin
  bond: liked him first
- with: caelen
  bond: supervises him
story_states:
- from_beat: b01
  state: Never more than a few steps from Ellie.
- from_beat: b04
  state: Kindled, one paw on the core.
- from_beat: b16
  state: Growls at Corin for the first time.
- from_beat: b21
  state: Lies across Ellie's feet.
- from_beat: b22
  state: Gives Ellie the compass.
- from_beat: b27
  state: Reaches Caelen half a second after Ellie.
- from_beat: b30
  state: Asleep on the dock.
```
