---
doc_type: character
id: kate
status: draft_for_review
canon_version: 1.2
---
# Kate

## 1. Snapshot

- **Who:** 9, dinosaur summoner, youngest of the crew.
- **In one line:** She has never met a stranger, a statue or a volcano she did not want to talk to.
- **Role in the story:** Fearless warmth. Her silence after Caelen vanishes tells the player how bad it is, and her rallying cry tells them it is time to stand up.
- **Opposite of:** Varek. He thinks people are a danger to each other. She thinks everybody is a friend who has not been introduced.

## 2. Appearance

From the portrait:

- Small and square-shouldered, arms usually in the air. Long, messy, wavy golden-blond hair, freckles, pink cheeks, and a laugh that shuts her eyes.
- Brass goggles with rainbow lenses pushed up on her forehead.
- Rust-orange explorer's coat with rolled tan cuffs, sewn-on patches and far too many pockets. Cream turtleneck printed with little footprints. Olive cargo trousers with patched knees. Scuffed, brass-toed boots.
- A fossil tooth on a cord around her neck.
- A backpack nearly her own size: water flask, spyglass, rolled map, and two amber crystals dangling off the side.
- **Weapon and focus:** a pointed amber crystal on a leather loop, held up in her fist.
- **Magic look:** swirling gold-orange light. Large dinosaurs appear as glowing golden figures. A teal-feathered baby raptor and a blue-gray baby triceratops appear solid.

For the sprite, the readable shapes are the hair, the orange coat and the huge backpack.

| Version | Used | Change |
|---|---|---|
| `kate_default` | b09 to b20, b22 onward | As the portrait |
| `kate_quiet` | b21 to b22 | Goggles down around her neck, hands in pockets **[new]** |

## 3. Personality

- **Loud, honest, kind.** She says the thing everyone is thinking, including the nice things.
- **Fearless rather than careless.** She has a plan. The plan is "be friends", and it works more often than it should.
- **A real expert.** Her volcano and dinosaur facts are correct for this world and useful in play.
- **Takes promises seriously,** especially pinky ones.
- **Afraid of:** being sent home because she is little.
- **Habits:** draws volcanoes on every map, names things, introduces people to statues.
- **Likes:** mango, rumbling, questions. **Dislikes:** "when you're older".

## 4. Voice

Loud, headlong, joined up with "and". Capital letters are allowed once per scene. Never written as baby talk. She is 9 and clever.

- Meeting: "Hi! I'm Kate, this is Biscuit, he's a velociraptor, he's a baby, don't step on that tile, what's your dog's name, can I pet BOTH of them?"
- In battle: "Dino Call! Everybody meet my friend!"
- Victory: "Good game! You were very scary!"
- Low HP: "I'm FINE. It's a small amount of ouch."
- To Varek: "You could've just asked for help. That's what you do when you're sad."
- From b20 until b22 she has **no lines at all**.
- Rallying cry, b23, from the original design: "We're marching right up that mountain, befriending whatever lava-dinosaur lives there, stopping Varek, and bringing Caelen home!"

## 5. Backstory

Kate lives in Fernhollow with her grandfather **Papa Joss**, the town storyteller. Her parents are traveling botanists. They are safe and are due home for harvest, and she is not a sad child about it. From the temple steps she can see the smudge of Mount Ignis on the horizon. She has drawn it four hundred times.

At six she found a lump of amber in a stream bed, and something inside it looked back at her. **[new]** Amber remembers living things. The large dinosaurs she calls are golden memories of animals that lived long ago. The babies are different. A few real dinosaurs still live in a hidden mossy valley on Mistwood, and Kate is the only person they have ever invited in. The baby raptor in the portrait is **Biscuit** and the little triceratops is **Professor**. **[new names]**

## 6. Motives

| | |
|---|---|
| **Want** | To see the biggest, coolest volcano ever |
| **Need** | To find out that brave people get sad, and to stay loud anyway |
| **Fear** | Being left behind for being small |
| **False belief** | "If you're friendly enough, nothing really bad can happen." |
| **Truth she reaches** | Bad things happen to friendly people. You go and get your friends back |

## 7. Relationships

| With | Bond |
|---|---|
| `papa_joss` | Agreed to let her go if she writes from every port and sleeps next to Sophie. She does both. |
| `sophie` | Bed, bodyguard and best listener. |
| `ellie` | The best grown-up who isn't one. Kate sits down beside her in b21 and does not say a word. |
| `tessa` | Co-conspirator. |
| `caelen` | Taught him 40 dinosaur names. He got 38 right, and she has forgiven him for the other two. |
| `corin` | Asked him why he looked sad ten seconds after meeting him, and nearly got an answer. Gives him her pudding in b14. |
| `levi` | A climbing frame. |
| `jen` | Asks her "why" until Jen runs out of answers, which Jen finds thrilling. |
| `varek` | The only person who is not scared of him. |

## 8. Arc, beat by beat

| Beat | What changes in her |
|---|---|
| b09 | Found sharing a mango with a baby raptor in a trap-filled hall, telling a statue about volcanoes. Papa Joss sets his two conditions. |
| b10 | Reads the Sun-Key mural aloud as a bedtime story she already knows. Greets the Amber Core with a hug and is Kindled. |
| b14 | Volcano diagrams on every chart. |
| b16 | Waves goodbye to Corin because nobody else will. |
| b20 | Stops talking. |
| b21 | Reaches the volcano she has waited for all game. Looks at it for a moment, then sits down in the ash beside Ellie and says nothing. |
| b22 | Says yes when Ellie asks. Her voice comes back. |
| b23 | The rallying cry, from the top of a wall. Also introduces herself to every Stilled person in Ashmere, so that they will not wake up among strangers. **[new]** |
| b26 | Hears Keeper Amaro's voice come out of the compass. |
| b28 | The T-Rex, at full size, at last. |
| b30 | Owns a small volcano map signed by the whole crew. Reports that the volcano was the best one ever, and that the best part was when it stopped. |

## 9. Combat role and ability growth

**Job:** hybrid. Each dinosaur is a different tool: speed, shield, stun, area, or one enormous foot. She is magic-based with better health than other casters.

**Growth idea:** the animals get bigger. By level 32 they do not fit on the screen.

**Exploring:** `friend_to_everyone` opens extra dialogue with people, animals and statues, and sometimes a gift.

| Learned | Ability | id | MP | Element | Power | Effect |
|---|---|---|---|---|---|---|
| Passive | Hi There! | `hi_there` |  | light |  | 10% chance each battle that one normal enemy skips its first turn. |
| Level 12 | Amber Spark | `amber_spark` | 4 | fire | 120 | A spark from her amber crystal. |
| Level 12 | Dino Call: Raptor | `dino_call_raptor` | 8 | physical | 140 | Also gives Kate haste for 1 turn. |
| Level 14 | Dino Call: Triceratops | `dino_call_triceratops` | 10 | physical | 100 | Gives shielded to the party. |
| Level 20 | Dino Call: T-Rex Roar | `dino_call_trex` | 16 | physical | 90 | 50% chance of stun; 25% on bosses. |
| Level 25 | Dino Call: Pteranodon | `dino_call_pteranodon` | 15 | wind | 160 | A diving pass over the enemy line. |
| Level 32 | Dino Call: Brachiosaurus | `dino_call_brachiosaurus` | 24 | physical | 290 | One enormous foot. |
| Quest sq_lava_lizard_friend | Caldera Shockwave | `caldera_shockwave` | 22 | fire | 200 | Fire bursts behind the summoned dinosaur. |
| Story | Bring Him Home! | `bring_him_home` |  | fire |  | Learned in b23. Party strength and magic up 20% for 3 turns. Once per battle. |
| Field | Friend to Everyone | `friend_to_everyone` |  | light |  | Opens extra dialogue with NPCs, creatures and statues. |

**Sea-Syncs**

| Name | id | With | Unlock | Effect |
|---|---|---|---|---|
| Dino-Stampede | `dino_stampede` | `sophie` | level 16 | Sophie leads the herd. |
| Deep Time | `deep_time` | `jen` | level 28 | Jen opens the past and Kate invites it in. |

**AI default:** Triceratops if the party has no shield, otherwise her strongest attack she can afford.

## 10. Quests, gear and Hope Gauge

| Gear | id | Slot | Found | Bonus |
|---|---|---|---|---|
| Lucky Amber | `lucky_amber` | weapon | start | magic +13 |
| Museum Amber | `museum_amber` | weapon | crownhaven_atoll shop | magic +20 |
| Storm Amber | `storm_amber` | weapon | starlight_shoals shop | magic +27 |
| Heart of the Volcano | `heart_of_the_volcano` | weapon | mount_ignis chest | magic +42 |
| Explorer's Coat | `explorers_coat` | armor | start | defense +10, resistance +10 |
| Feather-Boots | `feather_boots` | accessory | `sq_great_canopy_race` | speed +6, evasion +8% |
| Raptor Whistle | `raptor_whistle` | accessory | `sq_dino_sitting_duty` | Every Dino Call also gives the party haste for 1 turn |
| Festival Ribbon | `festival_ribbon` | accessory | `sq_zip_line_showdown` | Restores 3% MP each turn |
| Caldera Heartstone | `caldera_heartstone` | accessory | `sq_lava_lizard_friend` | Fire damage taken -50%; teaches caldera_shockwave |

- **Her quests:** `sq_dino_sitting_duty` and `sq_lava_lizard_friend`.
- The lava gecko of the second quest becomes a harmless visual in Caldera Shockwave, riding on the dinosaur's head. **[new]**

## 11. Continuity rules

1. She is 9. She fights through her summons and is never shown badly hurt.
2. Large dinosaurs are golden memories. Only the babies in the hidden valley are real.
3. Her parents are alive and well. Do not hint otherwise.
4. She is quiet only between b20 and b22. Do not spend that silence earlier.
5. If `sq_lava_lizard_friend` is done, the magma wyrm in b24 lets her pass. If not, it is fought and retreats alive.
6. She writes from every port. If a scene is in a port, there can be a letter.

## 12. Game data

```yaml
id: kate
display_name: Kate
role: Dinosaur summoner, unpredictable hybrid
age: 9
home: fernhollow
home_note: null
portrait: Kate.jpeg
kind: party
join_beat: b09
join_level: 12
leave_beat: null
return_beat: null
kindled_by: core_mistwood
base_stats: {max_hp: 56, max_mp: 18, strength: 9, magic: 12, defense: 8, resistance: 8, speed: 12}
growth_per_level:
  max_hp: 10
  max_mp: 2.9
  strength: 1.5
  magic: 2.1
  defense: 1.4
  resistance: 1.4
  speed: 0.95
weak_to: [static]
resists: [fire]
weapon_tag: amber_focus
armor_tag: light
starting_gear: [lucky_amber, explorers_coat]
personal_gear:
- id: lucky_amber
  name: Lucky Amber
  slot: weapon
  found: start
  bonus: {magic: 13}
- id: museum_amber
  name: Museum Amber
  slot: weapon
  found: crownhaven_atoll shop
  bonus: {magic: 20}
- id: storm_amber
  name: Storm Amber
  slot: weapon
  found: starlight_shoals shop
  bonus: {magic: 27}
- id: heart_of_the_volcano
  name: Heart of the Volcano
  slot: weapon
  found: mount_ignis chest
  bonus: {magic: 42}
- id: explorers_coat
  name: Explorer's Coat
  slot: armor
  found: start
  bonus: {defense: 10, resistance: 10}
quest_gear: [feather_boots, raptor_whistle, festival_ribbon, caldera_heartstone]
story_items:
- id: amber_focus
  note: null
- id: volcano_map
  note: null
abilities:
- id: hi_there
  name: Hi There!
  learn_type: passive
  learn_value: null
  mp: 0
  target: self
  element: light
  kind: passive
  power: 0
  effect: 10% chance each battle that one normal enemy skips its first turn.
- id: amber_spark
  name: Amber Spark
  learn_type: level
  learn_value: 12
  mp: 4
  target: one_enemy
  element: fire
  kind: magic
  power: 120
  effect: A spark from her amber crystal.
- id: dino_call_raptor
  name: 'Dino Call: Raptor'
  learn_type: level
  learn_value: 12
  mp: 8
  target: one_enemy
  element: physical
  kind: magic
  power: 140
  effect: Also gives Kate haste for 1 turn.
- id: dino_call_triceratops
  name: 'Dino Call: Triceratops'
  learn_type: level
  learn_value: 14
  mp: 10
  target: all_allies
  element: physical
  kind: support
  power: 100
  effect: Gives shielded to the party.
- id: dino_call_trex
  name: 'Dino Call: T-Rex Roar'
  learn_type: level
  learn_value: 20
  mp: 16
  target: all_enemies
  element: physical
  kind: magic
  power: 90
  effect: 50% chance of stun; 25% on bosses.
- id: dino_call_pteranodon
  name: 'Dino Call: Pteranodon'
  learn_type: level
  learn_value: 25
  mp: 15
  target: all_enemies
  element: wind
  kind: magic
  power: 160
  effect: A diving pass over the enemy line.
- id: dino_call_brachiosaurus
  name: 'Dino Call: Brachiosaurus'
  learn_type: level
  learn_value: 32
  mp: 24
  target: one_enemy
  element: physical
  kind: magic
  power: 290
  effect: One enormous foot.
- id: caldera_shockwave
  name: Caldera Shockwave
  learn_type: quest
  learn_value: sq_lava_lizard_friend
  mp: 22
  target: all_enemies
  element: fire
  kind: magic
  power: 200
  effect: Fire bursts behind the summoned dinosaur.
- id: bring_him_home
  name: Bring Him Home!
  learn_type: story
  learn_value: null
  mp: 0
  target: all_allies
  element: fire
  kind: support
  power: 0
  effect: Learned in b23. Party strength and magic up 20% for 3 turns. Once per battle.
- id: friend_to_everyone
  name: Friend to Everyone
  learn_type: field
  learn_value: null
  mp: 0
  target: field
  element: light
  kind: field
  power: 0
  effect: Opens extra dialogue with NPCs, creatures and statues.
sea_syncs: [dino_stampede, deep_time]
boss_fights: []
palette:
  hair: '#dcb565'
  skin: '#f3bd94'
  jacket: '#c4512c'
  cuffs: '#c79a62'
  sweater: '#efe6d2'
  trousers: '#66683c'
  boots: '#46322a'
  amber: '#f5a83a'
  summon_glow: '#ffd37a'
  raptor: '#3f9f8a'
  triceratops: '#7f97ad'
expressions: [neutral, eyes_shut_laugh, amazed, fierce, thoughtful, teary, roaring]
special_animations: [arms_up_cheer, draw_on_map, raise_amber, talk_to_statue, sit_quietly, t_rex_impression]
voice_direction: Loud, fearless, no pauses. High pitch.
music_theme:
  id: mus_theme_kate
  description: brass band and big toms
relationships:
- with: ellie
  bond: big sister
- with: sophie
  bond: official bed
- with: tessa
  bond: co-conspirator
- with: caelen
  bond: dinosaur student
- with: corin
  bond: saw his sadness
- with: jen
  bond: endless questions
- with: levi
  bond: climbing frame
- with: papa_joss
  bond: grandfather
story_states:
- from_beat: b09
  state: Volcano or bust.
- from_beat: b10
  state: Kindled.
- from_beat: b20
  state: Quiet for the first time in the game.
- from_beat: b21
  state: Reaches the volcano and says nothing.
- from_beat: b22
  state: Her voice returns.
- from_beat: b23
  state: The rallying cry.
- from_beat: b30
  state: Owns a signed volcano map.
```
