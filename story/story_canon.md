---
doc_type: story_canon
id: story_canon
version: 1.2
status: approved
authority: This file wins over every other story document. Where it is silent, the original design wins.
---
# Tides of the Sun-Key: Story Canon

**How to use this file.** Part 1 holds the fixed facts. Part 2 tells the full story in play order, and every beat has a small data block listing what it needs and what it sets. Part 3 covers side quests, the Hope Gauge and endings. Part 4 lists the choices made while fixing the original design, so any of them can be changed.

Place and settlement ids come from `islands/location_registry.md`. Character ids come from `characters/00_character_standard.md`.

---

# Part 1. Decisions and fixed facts

## 1.1 The story in one paragraph

Long ago the Tidewrights built a network of Tide-Cores that keeps the sea warm and alive. Its master control, the Sun-Key, was split in two so that no one person could rule the tides. Admiral Varek lost his family on a night when everyone chose for themselves, and he means to use the network to end choice forever. Ellie carries one half of the key without knowing it, and Caelen carries the other. Whatever is taken by force turns cold. Only what is freely given stays warm. Every victory and every loss in the story comes from that one rule.

## 1.2 World rules

These are the laws of the world. Nothing in any document may break them.

| id | rule |
|---|---|
| `rule_gift` | **What is taken by force turns to Static. What is freely given stays warm.** This covers Tide-Cores, the relay and the Sun-Key. |
| `rule_static` | The Static Tide is the cold waste left when Varek's siphons drag power out of the cores by force. It drains warmth, then color, then wildlife, then people. |
| `rule_stages` | People are affected in three stages. **Quieted**: awake, flat, obedient, with no wishes of their own. **Stilled**: standing frozen, dreaming, unharmed. **Set**: permanent obedience to one will. Nobody has been Set when the game begins, and nobody ever is. |
| `rule_cure` | Waking an island's core cures its Quieted people at once. Stilled people wake only when the Tide-Engine stops. Set could never be undone, even by Varek. |
| `rule_kindled` | Anyone with a hand or paw on a Tide-Core at the moment it wakes becomes **Kindled**. Their will answers to that core and cannot be Quieted, Stilled or Set. This is why the party is immune, and why an army cannot be sent in their place. |
| `rule_corin_free` | Corin is Kindled at Port Brass, so Varek cannot control him. **Corin's betrayal is his own free choice, and so is his return.** |
| `rule_null` | Varek's **Null Decree** is a short-range pulse from his gauntlets. It locks abilities for a time. It never touches a Kindled person's will. |
| `rule_wells` | Each core sits in a Tide-Well. After a woken core is lent out, its well stays warm for about a season, so lending it does not hurt the island. |
| `rule_voices` | Cores and Tidewright devices keep voices. A voice freely given is kept even if the speaker is later Stilled. The Tide-Compass carries every voice given to Ellie. Harbor beacons are Tidewright devices too, and the network still holds the calls made over them on the Night of Open Water, Mara's among them. |
| `rule_key` | The Sun-Key is two parts: the **Needle** (Ellie's Tide-Compass) and the **Face** (the sun gem in Caelen's shield). It turns only for someone it was freely given to. Taken by force, it is dead metal. |
| `rule_tideline` | The Tide-Lock stands on the tide-line, the current that joins the network to the Heart of the Caldera. Whatever the Lock absorbs is carried to the Heart. |

## 1.3 The villain's plan

1. **The siphons.** About eight months before the game, Varek's crews secretly fixed a Null Siphon to each of the five Tide-Wells. Forced draining gave him little power and a great deal of Static.
2. **The better way.** Varek learned that lent cores give full power. When Ellie wakes the first core and the island lends it to her, he orders his ships to let her pass. **He lets the crew gather the cores for him.** This is why no fleet ever stops them.
3. **The relay.** At Crownhaven, Jen builds the **Tide-Core Relay**, which lets all the cores aboard work as one. Whoever holds it can draw on all five from any distance. Varek needs it handed to him freely by someone it was freely given to. That person is Corin.
4. **The Draw.** With the relay in his Tide-Engine, Varek pulls on the lent cores from Mount Ignis. The wells go cold, and island by island people are Quieted and then Stilled.
5. **The Set.** At dawn on the King Tide, the highest tide of the year, the Engine can make obedience permanent. The current through the Heart must be clear.
6. **The missing key.** Without the Sun-Key, the Set can still happen, but no one can ever adjust or undo it. With the key, Varek could command each person like a ship. He knows the key was split in two. He recognizes the Needle at Starlight Shoals. He never learns what the Face is until Caelen returns. The two brass keys on his belt are his failed copies.

## 1.4 How the big plot holes are closed

| problem | answer |
|---|---|
| Freeing Caelen should let Varek win | It does start the Engine, and everyone in the room knows it. Caelen's spirit blocks the Set, but the dawn King Tide will wash him away. If they leave him, he is lost **and** Varek wins at dawn. If they free him, the Engine starts at once but he lives, he brings back the Face of the Sun-Key, and the given voices slow the Engine. Varek steps aside and lets them do it because he thinks it helps him. |
| How Caelen reached the caldera | He absorbed the Tide-Lock's surge, and the tide-line carried him to the Heart (`rule_tideline`). Being Kindled kept his will whole, and the Face in his shield kept the rest of him whole. |
| Corin's motive and absence | He is a party member from Port Brass to Starlight Shoals. His brother Dario died saving strangers. He is watched, paid and then personally persuaded by Varek. |
| Jen's suspicion goes nowhere | She confronts him. He tells half the truth. She warns Caelen, who answers with trust and hands Corin the relay watch. Her regret matters in Act III. |
| Why the party is immune | They are Kindled. |
| Frozen islanders cannot lend voices | They gave them earlier, and the compass kept them. |
| Tide-Cores never recovered | One core is woken and lent on each of the five inhabited islands, in the main story. |
| The stolen relay is forgotten | It powers the Draw. Corin tears it out of the Engine in the final battle. |
| The Sun-Key is never mentioned | It is the compass and the shield together, and using it to let go is how the story ends. |

## 1.5 Cast facts

### Party

| id | age | home and family | joins | leaves |
|---|---|---|---|---|
| `ellie` | 13 | Lantern Cove. Lives with her grandmother **Gran Odile**. Parents **Maren** and **Tomas** are tide-surveyors who sailed three months ago and stopped writing. | b01 | never |
| `champ` | 5 | Ellie's dogs, brother and sister from one litter. Brindle. | b01 | never |
| `sophie` | 5 | As above. Solid brown. | b01 | never |
| `caelen` | 15 | Orphan raised by the Wardens, an almost vanished order that guarded the Tide-Wells. Came to Verbena Cay nine days ago to serve under **Bastian**, the last Warden, now the retired lighthouse keeper. | b03 | vanishes b20, returns b27 |
| `tessa` | 11 | Brass Quay. Courier. Mother **Odalys** dyes and sells ribbons. Father **Remy** is a ferryman, away on the lanes. | b06 | never |
| `corin` | 15 | Port Brass. No parents. Raised by his older brother **Dario**, a harbor pilot, who died two years ago at 20. | b06 | b16 |
| `kate` | 9 | Fernhollow. Lives with her grandfather **Papa Joss**, the town storyteller. Parents are traveling botanists who are safe and expected home for harvest. | b09 | never |
| `levi` | 23 | Kingsreach. Son of **King Alaric** and **Queen Seraphine**. | b11 | never |
| `jen` | 22 | Glasswater. Sage and adviser to the throne for ten months. | b11 | never |

### Others who matter to the plot

| id | who |
|---|---|
| `varek` | 48. Admiral. Patch over his left eye. Commands the flagship *Iron Vow* and the **Ironbound**, sailors who chose to follow him. |
| `gran_odile` | 70s. Wellkeeper of Verbena Cay, as her family has been for generations. |
| `bastian` | 70s. The last Warden. Gave Caelen his shield. |
| `mags_bellamy` | 60s. Shipwright of Gullrest. Looked after the *Windrunner* once Dario died. |
| `keeper_amaro` | 60s. Keeper of the temple at High Ceiba. |
| `isaura` | 50s. Lantern-mother of Driftlight, who leads the lantern festival. |
| `mara` | Varek's daughter, lost at age 6. Heard, never seen. |

### Who knew whom before the game

- Ellie and Caelen had not met. He arrived nine days ago, and she had been out at the far reef most of that time.
- Tessa and Corin know each other by sight. She delivers parcels, and he is always on the docks.
- **Levi and Jen have never met, but she knows him.** Levi left a year ago and Jen arrived two months later. The King's eyes are weak, so Jen has read all of Levi's letters home aloud to him, bad sea-shanties included.
- King Alaric and Varek know each other well (see 1.6).
- Bastian knows Gran Odile. Neither has told the children that the compass and the shield are anything but old family things, because neither knows more than a legend.

### Why each person joins

| id | reason |
|---|---|
| `ellie` | Her grandmother is Quieted, her reef is dying and her parents are missing. |
| `caelen` | A Warden protects a Wellkeeper. More simply, he will not let her go alone. |
| `tessa` | Her mother was Quieted and then cured. Tessa **signs for** the Port Brass core as a courier and will not rest until it is delivered home. |
| `corin` | Says he is coming "just to the next island." He owns the ship, he is lonely, and a stranger is paying him to report. |
| `kate` | The volcano. Papa Joss agrees if she writes from every port and sleeps next to Sophie. |
| `levi` | He was sent away to prove himself and came home thinking he had failed. |
| `jen` | She built the relay and only she can tend it. She is also curious about the man from the letters. |

## 1.6 Backstory timeline

| when | what |
|---|---|
| Long ago | The Tidewrights build the five Tide-Wells, the Tide-Lock and the Heart at Mount Ignis. They split the Sun-Key. Wellkeepers keep the Needle and Wardens keep the Face. |
| 18 years ago | **The Night of Open Water.** Varek, a decorated captain of Crownhaven, begs King Alaric to order the whole fleet to one harbor before a great storm. The King lets each captain choose. They scatter, and 212 people are lost, including Varek's wife **Ilse** and his daughter **Mara**, 6. Varek goes back into the wreckage for them and comes out with his scars and without his left eye. His pocket watch stopped that night. |
| 17 years ago | Varek asks the King for power to command every ship and every sailor. The King refuses. Varek resigns and disappears. |
| 6 years ago | Varek finds the ruined Tidewright station inside Mount Ignis and begins the Tide-Engine. |
| 2 years ago | The ferry *Marigold* sinks off Port Brass. Dario saves eleven strangers and goes back for a twelfth. Corin, 13, waits on the pier until morning. |
| 1 year ago | Levi's parents send him on a proving voyage. |
| 10 months ago | Jen becomes adviser at Crownhaven. |
| 8 months ago | Siphons are fixed to the five wells. The sea begins to dim. |
| 3 months ago | Maren and Tomas sail to find the cause. Maren leaves the Tide-Compass with Ellie. |
| 3 months ago | A "lantern man" starts paying Corin to note which ships come and go. Corin does not know who he works for. |
| 2 months ago | Maren and Tomas camp at Cinder Landing. Varek closes the Tide-Lock behind them and the storm barrier rises. The first trial of the Tide-Engine Stills the village of Ashmere and then the camp. |

### In-game calendar

This is for story logic only. The player is never timed.

| day | beats |
|---|---|
| 1 to 3 | Verbena Cay, b01 to b05 |
| 5 to 8 | Port Brass, b06 to b08 |
| 11 to 14 | Mistwood Isle, b09 to b10 |
| 18 to 22 | Crownhaven Atoll, b11 to b13 |
| 22 to 27 | Voyage, b14 |
| 27 to 29 | Starlight Shoals, b15 to b16 |
| 30 to 38 | The last free sail, b17 |
| 39 | Obsidian Channel, b18 to b20. Landing at dusk, b21 to b22. |
| Night of 39 | The ascent, b23 to b25 |
| Dawn of 40 | King Tide, b26 to b29 |
| About two weeks later | Epilogue, b30 |

## 1.7 Tide-Cores and the *Windrunner*

Each core has the same pattern: a siphon is hurting the island, the party beats its guardian, the core wakes, those touching it are Kindled, the Quieted recover, and one islander **lends the core** and gives a **First Voice** to the compass. In each case Caelen has done that person a small kindness, which is why their voices can call him home.

| core id | name | where | guardian boss id | lent by (First Voice) | Kindled there | ship effect |
|---|---|---|---|---|---|---|
| `core_verbena` | Seedlight Core (green) | `verbena_sea_cave` | `boss_old_clamps` (giant crab-bot) | `gran_odile` | ellie, caelen, champ, sophie | Lights a path through the fog so the skiff can reach Port Brass |
| `core_port_brass` | Bellmetal Core (gold) | `undertow_clockworks`, under the bell tower | `boss_crane_colossus` | `odalys` | tessa, corin | `ship_paddle_engine`: open-sea travel to Mistwood |
| `core_mistwood` | Amber Core (amber) | `temple_of_two_hands` | `boss_rootbound_idol` (vine-golem) | `keeper_amaro` | kate | `ship_reef_keel`: crosses shallow reefs, needed to reach Crownhaven |
| `core_crownhaven` | Tideglass Core (cyan) | `causeway_vault`, between the two cities | `boss_warden_prime` (security drone) | `king_alaric` | levi, jen | `ship_storm_prow` with the relay: survives storm seas, needed for Starlight and the Channel approach |
| `core_starlight` | Pearl Core (white) | `prism_deep`, under the lagoon | `boss_gloam_ray` (storm elemental) | `isaura` | (all already Kindled) | `ship_glider_sails`: short glides to bonus cays |

- **The storm prow does not open the barrier.** It lets the ship survive the water around it. The barrier is a wall of Static that only the Tide-Lock can part, and the Lock answers only to a ship carrying all five cores.
- After the relay is stolen, the ship can use only **one core at a time**. Earlier upgrades still work, one at a time. In the Channel the Draw is so strong that the engine fails, which is why the ship cannot outrun the whirlpool.
- The Sky-Thruster Part from `sq_rogue_blueprint` lets the ship hop dry sandbars to treasure chests. It is optional and never required.
- The Tide-Core Shard from `sq_sunken_lighthouse` is a chip of spare crystal, not a sixth core.
- **Getting the ship.** The *Windrunner* was Dario's, laid up at Gullrest and kept by Mags Bellamy. Corin owns her and has not set foot aboard in two years. He offers her in b08.

## 1.8 Key items

| id | item | facts |
|---|---|---|
| `tide_compass` | Tide-Compass | A brass compass brooch on Ellie's shawl, passed down by the Wellkeepers and left to her by Maren. It points to whatever is calling for help: the next core, then Caelen. It stores the First Voices. It is the **Needle**. |
| `sun_shield` | Caelen's shield | A Warden's shield with an amber sun gem, given to him by Bastian. It is the **Face**. It glows near the compass from b03, and everyone blames the nearest core. |
| `sun_key` | The Sun-Key | The compass seated in the shield. Whole only in b29. |
| `pier_charm` | Carved wooden charm | Caelen wears one, carved from a plank of the pier he held up in b03. He gives Ellie its **twin** in b14. |
| `compass_chain` | Spare compass chain | Corin gives it to Ellie in b06. It matches the chain on the small compass Dario left him. He still wears his after the betrayal, and she keeps hers. |
| `core_relay` | Tide-Core Relay | Built by Jen in b12, handed to Corin in b15, given to Varek in b16, torn out by Corin in b28. |
| `surveyors_journal` | The surveyors' journal | Maren and Tomas's notes, found at Cinder Landing in b22. Explains the Heart, the King Tide and the Face. |
| `amber_focus` | Kate's amber crystal | Amber remembers living things. Her giant dinosaurs are golden memories. The babies in the hidden valley are real. |

## 1.9 Who knows what, and when

| fact | learned by the party | how |
|---|---|---|
| The sea is dying because something is draining a well | b04 | The first siphon |
| Siphons are on more than one island | b07 | Same maker's mark at Port Brass |
| Touching a waking core protects you | b07 suspected, b12 confirmed by Jen | Tessa's street is Quieted again briefly and she is not |
| The legend of the Sun-Key, split in two | b10 | Temple mural |
| Varek is behind it, and his past | b12 | King Alaric's confession |
| The compass is the Needle | b12 | Jen |
| Corin's brother died saving strangers | b14 | Corin tells Jen, then the whole crew. Tessa works it out in b08 and says nothing. |
| Varek let them gather the cores | b16 | Varek says so |
| Corin had been reporting to Varek | b16 | Corin admits it |
| Caelen is alive in the Heart | b22 | Compass, charm and journal |
| The shield is the Face | b22 | Jen matches the journal to the mural |
| Freeing Caelen starts the Engine | b22 | The journal, and Jen says it plainly |
| Varek's daughter was named Mara | b25 | Corin, or earlier from the optional Sunken Lighthouse |

| character | secret | revealed |
|---|---|---|
| `corin` | Paid by the lantern man. Realizes in b12 that it is Varek. Meets Varek by beacon in b13. | The player sees half of b13. All of it is shown in b25. |
| `jen` | Saw Corin at the beacon in b13. Tells only Caelen. | Admits it to everyone in b17 |
| `varek` | Knows Caelen is alive in the Heart and hides it from Corin. Knows the Set will bind his own crew and Corin too. | b25 |
| `bastian`, `gran_odile` | Know old legends but do not know they apply | Say so in b30 |

## 1.10 Beat index and party

Active party is four. Everyone listed is available to swap in. Dogs count as full members.

| beat | title | place | available party |
|---|---|---|---|
| b01 | The Reef and the Bird | lantern_cove | ellie, champ, sophie |
| b02 | Gran Goes Quiet | lantern_cove | ellie, champ, sophie |
| b03 | The Boy Under the Pier | verbena_sea_cave | + caelen |
| b04 | The First Core | verbena_sea_cave | ellie, champ, sophie, caelen |
| b05 | A Voice for the Road | lantern_cove | same four |
| b06 | The Magpie of Brass Quay | brass_quay | + tessa, corin |
| b07 | Under the Bell Tower | undertow_clockworks | six |
| b08 | The Windrunner | gullrest | six |
| b09 | The Loudest Girl in the Jungle | fernhollow, temple_of_two_hands | + kate |
| b10 | The Temple of Two Hands | temple_of_two_hands, high_ceiba | seven |
| b11 | The Prince Comes Home | kingsreach, glasswater | + levi, jen |
| b12 | The Causeway Vault | causeway_vault, kingsreach | nine |
| b13 | The Red Lantern | glasswater | nine (Corin alone in the scene) |
| b14 | Stars on the Bow | windrunner | nine |
| b15 | The Fifth Core | prism_deep, driftlight | nine |
| b16 | Lantern Night | driftlight | nine, then corin leaves |
| b17 | The Last Free Sail | windrunner, any island | eight |
| b18 | The Edge of the Storm | obsidian_channel | eight |
| b19 | The Catwalk | tide_lock | eight |
| b20 | The One Who Held | tide_lock | eight, then caelen vanishes |
| b21 | The Silence Before the Ash | mount_ignis beach | seven |
| b22 | The Spark of Hope | cinder_landing | seven |
| b23 | The Still Village | ashmere | seven |
| b24 | The Cinder Citadel | cinder_citadel | seven |
| b25 | The Boy at the Gate | cinder_citadel | seven |
| b26 | Every Voice | caldera_heart | seven |
| b27 | Caelen Comes Home | caldera_heart | + caelen, eight |
| b28 | The Tide-Engine | caldera_heart | eight, with corin helping as an ally in the scene |
| b29 | Letting Go | caldera_heart | eight |
| b30 | Free Tides | all islands | epilogue |

---

# Part 2. The story in play order

Each beat opens with a data block. `needs` lists flags that must already be set, and `sets` lists flags the beat turns on. A flag is set once and never unset. `party` is who can be swapped in, and `must_be_active` is who is locked into the active four. Some flags are never listed under `needs`; they are there for townsfolk dialogue, side quests and the ship. Sample lines show tone and can be polished later.

## Act I. Setting Sail

### b01. The Reef and the Bird

```yaml
id: b01
place: lantern_cove
party: [ellie, champ, sophie]
needs: []
sets: [game_started, static_seen, wild_call_awake]
items_gained: []
boss: none
teaches: movement, talking, first battle
objective: Tend the reef and help the stranded bird
```

Ellie is thigh-deep in the shallows at dawn, brushing silt off a coral reef that has been fading for months. Champ digs a hole for no reason. Sophie holds the bucket in her mouth, and is proud of it. The compass brooch on Ellie's shawl was left by her mother: "So it always finds home."

The first true wave of the Static Tide rolls in. It is grey and makes no sound. A seabird falls into it and cannot rise. Ellie wades in after it, tide-slimes close around her, and her magic wakes for the first time. The bird flies. The reef stays grey.

**Sets up:** the Static, Ellie's Wild Call, the compass, her missing parents.

### b02. Gran Goes Quiet

```yaml
id: b02
place: lantern_cove
party: [ellie, champ, sophie]
needs: [static_seen]
sets: [gran_quieted, compass_points]
items_gained: [tide_compass]
boss: none
teaches: town, shop, save point
objective: Find out what is wrong with Gran, then follow the compass
```

Ellie runs home to tell Gran Odile. Gran is standing in the kitchen stirring an empty pot. "As you like," she says to everything. Half the village is the same: polite, blank, waiting to be told what to do. Most of the villagers who are still themselves have gone to the sea cave landing to gather glowing moss, the only lamp-light left.

The compass needle, which has always pointed north, swings around and points at the sea cave. Ellie takes the family skiff. She tells the dogs to stay. They are in the boat before she is.

**Sets up:** what being Quieted looks like, before the player learns the word. Gran in an ordinary kitchen is what the villain's peace really means.

### b03. The Boy Under the Pier

```yaml
id: b03
place: verbena_sea_cave
party: [ellie, champ, sophie, caelen]
needs: [compass_points]
sets: [caelen_joined, pier_saved, shield_glow_1]
items_gained: [sun_shield]
boss: none
teaches: full party of four, Guardian's Cover
objective: Save the people on the old pier
```

The old landing at the cave mouth is collapsing. A boy with a shield is under the main beam, holding it up alone while eleven villagers climb past him to safety. Sophie takes the beam's weight, Champ finds the way around, and Ellie calls a sea turtle to lift him clear.

He bows, trips backward into a tide pool, and apologizes to the pool. This is Caelen. He came nine days ago to serve under Bastian at the lighthouse. "A Warden stands with the Wellkeeper. That's you, I think. If you'd like. You can say no." She says yes.

He keeps a splinter of the pier in his pocket. As the compass comes near his shield, the sun gem glows. They both assume it is the cave.

**Sets up:** Caelen's nature, which is b20 in miniature. The wood for the charms. The first clue to the Sun-Key.

### b04. The First Core

```yaml
id: b04
place: verbena_sea_cave
party: [ellie, champ, sophie, caelen]
needs: [caelen_joined]
sets: [siphon_seen, core_verbena_awake, kindled_verbena]
items_gained: []
boss: boss_old_clamps
teaches: dungeon, boss, using companions to open paths
objective: Follow the needle to the bottom of the cave
```

Moss tunnels lead to a carved arch older than the village. Inside, a green crystal hangs in a stone cradle, with an iron device biting into it. The siphon's guardian is Old Clamps, a giant crab-bot. When it falls, the siphon cracks off, but the crystal stays dark.

Ellie puts her hand on it because it looks lonely. Caelen puts his beside hers to keep it from falling. Champ puts up a paw. Sophie licks it. It wakes, and warmth goes through all four of them. None of them understands yet what they have been given.

On the siphon is a maker's mark: a ship's wheel with an eye struck out.

**Sets up:** siphons, cores, Kindling, Varek's emblem.

### b05. A Voice for the Road

```yaml
id: b05
place: lantern_cove
party: [ellie, champ, sophie, caelen]
needs: [core_verbena_awake]
sets: [gran_cured, voice_verbena, core_verbena_lent, port_brass_open]
items_gained: [core_verbena]
boss: none
teaches: the Hope Gauge, first sailing
objective: Decide what to do next
```

Color returns to the cove. Gran Odile drops her spoon, swears mildly and hugs everyone, dogs first. She tells Ellie what Wellkeepers know: a core wakes for kindness, and a well stays warm for a season without its core. The sea is dimming everywhere. The needle now points across open water.

"So take it. I'm not losing it, child, I'm lending it. There's a difference, and the core knows." She speaks into the compass, as her mother taught her, and it chimes and keeps her words: *"Come home when you're ready. The door's open."* While Ellie packs, Caelen mends Gran's door hinge, badly, and she decides she likes him.

They sail in the family skiff with the core lighting a path through the fog.

**Sets up:** `rule_gift`, `rule_wells` and `rule_voices`, all in one friendly scene. The First Voice pattern.

### b06. The Magpie of Brass Quay

```yaml
id: b06
place: brass_quay
party: [ellie, champ, sophie, caelen, tessa, corin]
needs: [port_brass_open]
sets: [tessa_joined, corin_joined, magpie_beaten]
items_gained: [compass_chain]
boss: miniboss_magpie
teaches: party swapping, rooftop paths
objective: Get the Tide-Compass back
```

Brass Quay is loud, bright and only half awake. Whole streets have gone Quieted. A clockwork magpie snatches the compass off Ellie's shawl. It is one of many that Varek has sent out to collect Tidewright metal, because he is hunting for a key he has never seen.

Tessa comes over the awnings, corners it, and her Ribbon Call buries it in bow-tied kittens. An older boy leaning on a crane applauds. Corin tosses Ellie a spare compass chain, so nobody can snatch it again, and it matches his own. He tells Caelen that he fights well for someone who fell in the fountain. "I didn't fall in the fountain." Caelen steps back and falls in the fountain.

Corin will show them around. "Just as far as the next street."

Tessa stops smiling only once, outside a ribbon shop. Her mother Odalys is inside, folding the same ribbon again and again. Her father's ferry is ten days late.

**Sets up:** Corin's charm, the matching chains, his "just to the next" joke, Tessa's stakes, and the hunt for the key.

### b07. Under the Bell Tower

```yaml
id: b07
place: undertow_clockworks
party: [ellie, champ, sophie, caelen, tessa, corin]
needs: [tessa_joined, corin_joined]
sets: [core_port_brass_awake, kindled_port_brass, voice_port_brass, core_port_brass_lent, siphons_linked]
items_gained: [core_port_brass]
boss: boss_crane_colossus
teaches: Harbor Shortcut, Sea-Syncs
objective: Follow the needle under the harbor
```

Corin's secret shortcuts lead beneath the harbor to the Undertow Clockworks. The same maker's mark is on the siphon there. The Crane Colossus guards it. During the fight Caelen takes a blow meant for Corin, and Corin is angry about it afterward. "Don't do that. Don't ever do that for me."

Tessa and Corin are the ones who catch the Bellmetal Core as it tips from its cradle, and it wakes in their hands. The bells ring for the first time in months, and Odalys looks up and asks why it is so late.

Odalys lends the core on behalf of the harbor and gives her voice: *"Whoever you are out there, somebody saved you a plate."* She means Caelen too, who had carried every one of her spilled dye pots back upstairs. Tessa pulls out her courier book and signs for the core. "Couriers deliver. I signed for it."

One street goes grey again for a few minutes that evening as the Static ebbs. Everyone in it slows down except Tessa, who runs right through.

**Sets up:** Corin's wound, his Kindling, the first evidence of immunity, Tessa's promise.

### b08. The Windrunner

```yaml
id: b08
place: gullrest
party: [ellie, champ, sophie, caelen, tessa, corin]
needs: [core_port_brass_lent]
sets: [ship_paddle_engine, windrunner_gained, corin_ship_story]
items_gained: []
boss: none
teaches: the ship, camp scenes, return travel
objective: Find a ship that can cross open sea
```

A skiff cannot reach Mistwood, and every deep-water crew is Quieted or overdue. Corin leads them to Gullrest and then stops at the end of the dock. Under a tarpaulin lies a brigantine with a strange paddle engine. Mags Bellamy has kept her patched for two years. "I wondered when you'd come, love."

The *Windrunner* belonged to his brother. Corin says only that Dario was a pilot and is dead, and makes a joke, and nobody laughs. Tessa knows that name from the *Marigold* memorial on the docks. She opens her mouth, looks at him, and closes it again. It is his to tell. "Somebody should use her." The Bellmetal Core goes into the engine and the paddles turn. He takes the wheel as if he had never let go. "Just to the next island."

That night he walks to the end of the pier, where a man with a covered lantern pays him, and asks him to write down where the skiff girl goes. It is good money for nothing, and he takes it. The player sees the lantern and the coin, and hears only: "Same as always, then."

**Sets up:** the ship, Dario, and the first visible crack.

### b09. The Loudest Girl in the Jungle

```yaml
id: b09
place: temple_of_two_hands
party: [ellie, champ, sophie, caelen, tessa, corin, kate]
needs: [windrunner_gained]
sets: [kate_joined, mistwood_reached]
items_gained: []
boss: none
teaches: trap rooms, Dino Call
objective: Find the source of the voice in the ruins
```

Fernhollow's cables spark and its beetles are charged with Static. From inside the old temple comes one long cheerful conversation, all in the same voice. It is Kate, sitting in the middle of a trap-filled hall, sharing a mango with a baby velociraptor and telling a statue about volcanoes. Mount Ignis is a smudge on the horizon from the temple steps. She has drawn it four hundred times.

She learns everyone's names in ten seconds. She asks Corin why he looks sad, and he is so surprised that he almost answers. Her grandfather, Papa Joss, is the town storyteller. He agrees to let her go on two conditions: a letter from every port, and she sleeps next to Sophie.

**Sets up:** Kate's volcano dream, which turns in b21 and b22. Kate sees people plainly.

### b10. The Temple of Two Hands

```yaml
id: b10
place: temple_of_two_hands
party: [ellie, champ, sophie, caelen, tessa, corin, kate]
needs: [kate_joined]
sets: [core_mistwood_awake, kindled_mistwood, voice_mistwood, core_mistwood_lent, sun_key_legend, ship_reef_keel, shield_glow_2]
items_gained: [core_mistwood]
boss: boss_rootbound_idol
teaches: two-party puzzles
objective: Wake the core at the heart of the temple
```

The temple is built in two halves that only open together, so the player leads two groups. At the center is a mural. Two hands hold two halves of a golden sun: a **Needle that finds** and a **Face that shelters**. Between them are the words, *Given, it opens. Taken, it sleeps.* Kate reads it out loudly as a bedtime story she already knows. The Tidewrights broke their Sun-Key so that nobody could ever steer the sea alone.

The compass hums. Caelen's shield glows. The core is in the next room, so nobody wonders about it.

The Rootbound Idol falls, and Kate greets the Amber Core with a hug. Keeper Amaro of High Ceiba lends it and gives his voice: *"The young ones asked before they touched. Remember that they asked."* It was Caelen who had asked.

On the way out, Corin leaves a folded note in a hollow tree. A minute later he goes back, takes it out and tears it up.

**Sets up:** the title, the rule of giving, a fair clue about the shield, and Corin's wavering.

### b11. The Prince Comes Home

```yaml
id: b11
place: kingsreach
party: [ellie, champ, sophie, caelen, tessa, corin, kate, levi, jen]
needs: [ship_reef_keel]
sets: [levi_joined, jen_joined, crownhaven_reached]
items_gained: []
boss: none
teaches: Heavy Lift, Decode
objective: Get an audience with the King and Queen
```

The reef around Crownhaven has kept every deep ship out, but the *Windrunner* now rides over it. A rowboat arrives at the same time. In it is Prince Levi, sunburned, one year into the voyage that was to prove him, and home early. He lost his ship to reef-stalkers. He got all thirty of his crew ashore first, then rowed the last eleven miles. He believes that he has failed.

The King and Queen are Quieted by turns, clear one hour and blank the next, and the island's power is failing. A pillar falls in the throne room and Levi catches it. Beneath it is the royal adviser, Jen, calmly finishing a sentence in her notebook.

He sees her and forgets every word he knows, then offers her a flower from the rubble. "Prince Levi," she says, not looking up. "You rhymed 'anchor' with 'anchor' in your letter of the third of June." She has read all of them aloud to his father. She does not tell him that she kept that one.

**Sets up:** Levi's fear of failure, and a romance that starts with her a year ahead.

### b12. The Causeway Vault

```yaml
id: b12
place: causeway_vault
party: [ellie, champ, sophie, caelen, tessa, corin, kate, levi, jen]
needs: [levi_joined, jen_joined, sun_key_legend, siphons_linked]
sets: [core_crownhaven_awake, kindled_crownhaven, voice_crownhaven, core_crownhaven_lent, varek_named, compass_is_needle, kindling_understood, relay_built, ship_storm_prow]
items_gained: [core_crownhaven, core_relay]
boss: boss_warden_prime
teaches: nine-member party, core switching
objective: Save the Crownhaven core
```

The core lies in a vault beneath the causeway that joins the two cities. Jen reads the locks and Levi is the lock-pick. Warden Prime, the vault's own security machine, has been turned by the siphon. Levi and Jen wake the core together, each with a hand on it, and each a little too aware of the other hand.

Jen studies the readings and explains what has been happening. Whoever touches a waking core is **Kindled**, and no siphon can quiet them. A hundred guards sent after the source would be a hundred more people standing still. It has to be this crew.

King Alaric, clear-headed for the first time in weeks, sees the maker's mark and sits down. He tells them about the Night of Open Water, the captain who begged for one order, and the 212 names. "He was right about the storm. He was wrong about what it taught him. And I have never told him I was sorry." The mark belongs to Varek.

The King lends the core and gives his voice: *"I let you all choose, and I would again. But this time I'll keep a light on."* Caelen had sat with him through a blank hour, holding his hand so he would not wake alone.

Jen recognizes the compass as the Needle from the mural. Nobody knows where the Face is. She builds the Tide-Core Relay so that all the cores can work as one, and the ship can face the storm seas beyond. The King and Queen send Levi out again. This time they are not sending him away.

**Sets up:** the villain's human reason, immunity, half of the key, and the relay.

### b13. The Red Lantern

```yaml
id: b13
place: glasswater
party: [ellie, champ, sophie, caelen, tessa, corin, kate, levi, jen]
needs: [varek_named, relay_built]
sets: [corin_met_varek, jen_saw_corin]
items_gained: []
boss: none
playable: corin alone, then jen
objective: (Corin) Give the money back
```

Corin now knows who has been paying him. That night the player controls him alone, walking through Glasswater with a purse of coins to return. He finds an intercepted beacon burning red in an empty workshop. He throws the coins down. "I'm done. Find someone else."

The beacon answers, but the player hears only a low hum and Corin's half of the conversation. "How do you know that name?" A long silence. "...He had a choice. He could have stayed." A longer one. "She was how old?" The purse is still on the floor when he leaves.

Control passes to Jen, who has come back for her notes. She sees him go, and she sees the red light die.

**Sets up:** the betrayal, fairly and in plain sight. What Varek said is held back until b25.

## Act II. The Betrayal, the Storm and the Sacrifice

### b14. Stars on the Bow

```yaml
id: b14
place: windrunner
party: [ellie, champ, sophie, caelen, tessa, corin, kate, levi, jen]
needs: [ship_storm_prow, pier_saved, jen_saw_corin, corin_met_varek]
sets: [charm_given, dario_known, jen_warned_caelen, starlight_open]
items_gained: [pier_charm]
boss: none
teaches: camp talks
objective: Spend the voyage with the crew
```

Five days of good weather, told in small playable scenes. The dogs are everyone's pillows. Kate has drawn Mount Ignis on every chart, including the one they need. Tessa starts a cheering club with a membership of all of them. Levi performs a shanty. Jen corrects the scansion, and hums it later when she thinks she is alone.

Jen asks Corin about the beacon. He tells her about Dario: the *Marigold*, the eleven people, the twelfth, and waiting on the pier until it was light. "Everyone says he was a hero. I say he was all I had." It is true, and it is also not an answer. She sees that, and decides to give him time. She tells only Caelen about the beacon. A night later Corin tells the whole table about Dario himself, in two sentences, and Kate passes him her pudding.

On the bow, under the stars, Ellie asks Caelen whether he was scared under the pier. "The whole time. I don't think it's the opposite. I think you just get to be scared and do it anyway." He shows her the charm he carved from the pier, then gives her its twin, wrapped in a bandage because it was all he had. She holds his hand until the watch changes.

Corin is at the wheel behind them and hears all of it. When the talk turns to being willing to give everything, he hands the wheel to Levi and goes below.

**Sets up:** the charm, courage and fear, Corin's breaking point, and Jen's mistake.

### b15. The Fifth Core

```yaml
id: b15
place: prism_deep
party: [ellie, champ, sophie, caelen, tessa, corin, kate, levi, jen]
needs: [starlight_open, jen_warned_caelen]
sets: [core_starlight_awake, voice_starlight, core_starlight_lent, all_cores_gathered, relay_given_to_corin, ship_glider_sails]
items_gained: [core_starlight]
boss: boss_gloam_ray
teaches: diving-bell dungeon
objective: Wake the last core before the lantern festival
```

The Shoals glow at night and are fading at the edges. Beneath the lagoon is Prism Deep, where the Gloam Ray circles the Pearl Core. Everyone here is already Kindled, so the core simply wakes, as if it had been waiting for them.

Isaura, lantern-mother of Driftlight, lends it and gives her voice: *"We light them for people we can't see. That's all a lantern is."* Caelen had relit hers three times in the wind without being asked.

All five cores are aboard, and the festival is tonight. Someone has to stay on the ship and watch the relay. Jen looks at Caelen, and Caelen looks at Corin, and then he puts the relay in Corin's hands. "I trust you. You don't have to do anything about it. I just do." It is freely given, and that is exactly what Varek needs.

**Sets up:** everything that goes wrong in b16, through a good act.

### b16. Lantern Night

```yaml
id: b16
place: driftlight
party: [ellie, champ, sophie, caelen, tessa, corin, kate, levi, jen]
needs: [all_cores_gathered, relay_given_to_corin, corin_met_varek]
sets: [varek_met, corin_betrayed, relay_stolen, varek_plan_known, corin_left]
items_gained: []
items_lost: [core_relay]
boss: scripted_varek_first_meeting
teaches: Null Decree
objective: Enjoy the festival
```

Lanterns rise over the lagoon. One by one, they turn red. The *Iron Vow* slides out of the dark, and Admiral Varek walks down the dock alone.

He makes his offer to everyone there. No more storms that people sail into. No more fear, no more mistakes, no more empty chairs. All they need to give up is choosing. The heroes refuse. In the short battle that follows, Null Decree takes their abilities, and after three rounds he simply stops fighting. He sees the compass and asks Ellie for it, politely. She says no, and he does not try to take it. "It has to be given. So did the others. Why do you think my ships let you pass?"

He turns to the edge of the light. Corin is standing there with the relay.

"You can't take his hand," Ellie says. "You're Kindled. He can't make you."

"No," says Corin. "He can't." And he takes it. The smile he gives her is cold, and it does not hold for long. "People are too messy to rule themselves, Ellie. They go back into the water. Every time."

He gives Varek the relay of his own free will. The five cores on the *Windrunner* dim together, and the two of them are gone behind a wall of Static. Corin is still wearing his compass chain.

**Sets up:** the Draw, the crew's guilt, and the fact that Varek understands the rule of giving better than they do.

### b17. The Last Free Sail

```yaml
id: b17
place: windrunner
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
needs: [corin_betrayed, varek_plan_known, relay_stolen]
sets: [draw_begun, jen_confessed, channel_open, free_roam_open]
items_gained: []
boss: none
teaches: free travel to all islands, last chance for most side quests
objective: Tell the islands the truth, then sail for the Channel
```

Jen tells everyone what she saw in Glasswater and that she kept it quiet. Caelen says that he would still have handed over the relay. "Then I'd be sorry I was wrong. I'd rather that than be sorry I never tried."

Through the relay, Varek can pull on every core that was lent to them. Putting the cores back would take weeks, and the link would hold regardless. The relay itself has to be destroyed, and it is at Mount Ignis. Jen works out why he is hurrying: the King Tide is nine days away.

Ellie insists on telling the islands, because they lent the cores and deserve to know. The player may visit any or all of them. There are red lamps on the horizon, and people tire easily, but they are still themselves. In every town the answer is the same: they would lend it again. If the player sails directly to the Channel, these answers arrive by signal lamp instead.

The needle points straight at the storm.

**Sets up:** the islands' consent given a second time, this time knowing the risk. It is the emotional basis for b26.

### b18. The Edge of the Storm

```yaml
id: b18
place: obsidian_channel
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
needs: [channel_open, ship_storm_prow, all_cores_gathered]
sets: [channel_reached, point_of_no_return]
items_gained: []
boss: none
teaches: storm sailing
objective: Reach the Tide-Lock
```

Black water, whirlpools and broken sea-towers. The storm prow keeps the *Windrunner* alive, but the barrier ahead is a solid wall of Static. At its center hangs the Tide-Lock. Last Light Rock and the Sunken Lighthouse can be visited here.

The game warns the player clearly that entering the Lock closes every island behind them, and offers a separate save. The flag `point_of_no_return` is set only when the player confirms.

On deck, Caelen checks everyone's lifelines twice. He gets Kate's right and ties himself to a bucket.

**Sets up:** the last light moment before the loss.

### b19. The Catwalk

```yaml
id: b19
place: tide_lock
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
must_be_active: [ellie, caelen]
needs: [point_of_no_return, corin_betrayed]
sets: [lock_jammed, corin_duel_1]
items_gained: []
boss: boss_corin_catwalk
teaches: Bind-Arc, bound status
objective: Open the Tide-Lock by hand
```

The Lock recognizes the five cores and begins to open, but its old braces have to be set by hand from a catwalk above the whirlpool. The active party climbs, and Sophie follows Ellie up whether or not she is in the active four. Everyone else keeps the ship steady.

Corin is waiting. His hooks are now crimson with Bind-Arc. "Go home. The Lock turns you around, you sail back, nobody gets hurt. That's the deal I made." He believes it, because it is what Varek told him.

He and Caelen are exactly matched. When he sees that he cannot win, he does what he came to do and rips out the main brace.

**Sets up:** Corin meant to stop them, not to harm them. That is what makes him worth saving.

### b20. The One Who Held

```yaml
id: b20
place: tide_lock
party: [ellie, champ, sophie, tessa, kate, levi, jen]
needs: [lock_jammed, charm_given]
sets: [caelen_vanished, barrier_open, engine_failed]
items_gained: []
items_lost: [sun_shield]
boss: none
playable: caelen alone, holding the brace
objective: Hold on
```

The Lock was half open. Without its brace it starts to slam shut, and all the Static it has been holding back will discharge on whatever is underneath. The *Windrunner* is underneath. The Draw has choked her engine and the whirlpool has her.

Levi shouts everyone back aboard, and all but Ellie, Caelen and Sophie make it down. Levi takes the wheel. There is room for one person at the brace. Caelen sets his shield into the gap where the beam was, and the Lock stops. It will hold for as long as he does. Corin shouts at him to let go. He uses the wrong name. He shouts, "Dario!"

Ellie will not leave. Caelen does not lie to her. "I can't promise. Please go anyway." Then he looks at the dog. "Sophie. Take her home." Sophie, who has never once let Ellie leave a shore alone, takes hold of her belt and carries her to the ship. Jen spends everything she has to stretch ten seconds into thirty.

The player holds one button. The ship clears the gate. Ellie's spell is half cast when he smiles, not frightened at all, and lets the storm come to him instead of to them. There is a pillar of golden light, and then a calm sea and an open sky. The catwalk is empty. Corin stands in the smoke a moment too long, and then he is gone too.

**Sets up:** the path to the Heart. The player sees the golden light run *along the water toward the volcano*, but no one on the ship remarks on it.

### b21. The Silence Before the Ash

```yaml
id: b21
place: mount_ignis
party: [ellie, champ, sophie, tessa, kate, levi, jen]
needs: [caelen_vanished, barrier_open]
sets: [ignis_landed, ellie_magic_lost]
items_gained: []
boss: none
teaches: Ellie's abilities are locked, no battles in this beat
objective: Walk up the beach
```

Mount Ignis is enormous and everything that Kate ever dreamed of. She looks at it for a moment, then sits down in the ash beside Ellie and says nothing. It is the first time she has been quiet in the whole game.

Ellie tries to call a bird, and nothing comes. The compass is chiming, but she has put it in her bag and will not look at it. She holds the wooden charm so tightly that it leaves a mark. Nobody tells her to be strong. Levi carries the bags. Champ lies across her feet.

**Sets up:** the lowest point. The compass is already telling them the truth, and no one is ready to look.

## Act III. The Last Stand at Mount Ignis

### b22. The Spark of Hope

```yaml
id: b22
place: cinder_landing
party: [ellie, champ, sophie, tessa, kate, levi, jen]
needs: [ignis_landed, ellie_magic_lost, sun_key_legend, compass_is_needle, charm_given]
sets: [parents_found, world_stilled, caelen_alive_known, shield_is_face_known, rescue_risk_known, ellie_magic_restored]
items_gained: [surveyors_journal]
boss: none
teaches: Ellie's magic returns, last hub
objective: Rest at the camp
```

There is a camp above the beach. Ellie knows the tent, because she helped sew it. Maren and Tomas are inside, Stilled, her mother reaching to open the flap for someone. They have been here for more than three months, shut in behind the barrier.

Out at sea, the lights of the islands go out one at a time.

Champ pulls the compass from Ellie's bag and drops it in her lap. The needle is pointing up the mountain, steady, the way it points at anything that is calling for help. The charm around her neck is warm and gold. Its twin is somewhere in there.

Jen reads the surveyors' journal through the evening and lays it out without softening any of it:

1. Everything the Lock absorbs is carried to the **Heart of the Caldera**. Caelen is there. He is alive, and he is standing in the current, blocking it.
2. That is why the Set has not happened. He is holding the door, just as he held the pier and the Lock.
3. The King Tide comes at dawn and will wash him away. Then the Set happens anyway.
4. If they pull him out first, the Engine starts at once. They would have minutes to stop it.
5. The journal says that the Face of the Sun-Key is "a sun that shelters, borne by a Warden." It was his shield all along. Bring him home and the key is whole.

"So if we leave him, we lose him and everything else," says Levi. "And if we get him, we have to fight for it." He looks around. "I don't see a hard part."

Ellie asks each of them, one by one, whether they want to do this. Each of them says yes in their own way. Then she calls, and every seabird on the mountain answers.

**Sets up:** the whole plan for the finale, with its cost stated in advance.

### b23. The Still Village

```yaml
id: b23
place: ashmere
party: [ellie, champ, sophie, tessa, kate, levi, jen]
needs: [caelen_alive_known, ellie_magic_restored]
sets: [ashmere_seen, vows_made]
items_gained: []
boss: none
teaches: last preparations
objective: Pass through Ashmere to the citadel road
```

Ashmere was the first place the Engine reached. Its people stand in the street mid-step, a ball hanging from a child's hand on its string. This is what the whole world looks like now.

Levi drops the bravado and tells Jen that he is frightened, and that he will break every gate on the mountain anyway. She takes his hand and does not let go for some time. He has nothing to say, for the first time in the game. Kate climbs onto a wall: *"We're marching right up that mountain, befriending whatever lava-dinosaur lives there, stopping Varek, and bringing Caelen home!"*

**Sets up:** the stakes in human form and the final resolve.

### b24. The Cinder Citadel

```yaml
id: b24
place: cinder_citadel
party: [ellie, champ, sophie, tessa, kate, levi, jen]
needs: [vows_made]
sets: [citadel_entered, remy_found, magma_gates_broken]
items_gained: []
boss: boss_cinder_titan
optional_encounter: miniboss_magma_wyrm
teaches: final dungeon, everyone's field skills
objective: Break the three magma gates
```

The climb uses every skill the player has learned: Champ's trails, Sophie's strength, Tessa's leaps, Jen's decoding, Kate's friendliness, Ellie's animals. Levi breaks three magma gates, as promised.

At the citadel dock Tessa finds a row of Stilled ferrymen who had been made to haul cargo. One of them is her father, Remy. She puts a ribbon on his wrist, so that he will know she was here, and keeps going.

The magma wyrm blocks the upper bridge. If `sq_lava_lizard_friend` is done, the wyrm is the gecko's mother and lets Kate pass with a pat on the nose. If not, it is a battle, and it retreats alive. The Cinder Titan holds the last gate.

**Sets up:** arrival at Corin's gate with every member having earned their place.

### b25. The Boy at the Gate

```yaml
id: b25
place: cinder_citadel
party: [ellie, champ, sophie, tessa, kate, levi, jen]
must_be_active: [ellie]
needs: [magma_gates_broken, caelen_alive_known, dario_known, corin_duel_1]
sets: [corin_truth_shown, corin_turned_back, mara_known, control_chamber_open]
items_gained: []
boss: boss_corin_gate
objective: Get past Corin
```

Corin bars the door with everything Varek has given him. As his health falls, the missing half of b13 plays. Varek's voice was gentle. *"Your brother was told that he could choose. My Mara was six. She used to count the waves so she wouldn't be scared. Tell me, boy, what was the choice worth?"* It is the first time that anyone had understood him, and that is how it was done.

Ellie breaks his stance and then does not strike. She holds up the compass. The needle points past him, through the door. "He's alive, Corin. Caelen's in there. Varek knew."

He did not know. Varek had told him it was quick. Nor did he know that the Set will bind everyone, including Corin.

"Nobody comes back," he says.

"Nobody went to get him. We are." She shows him the chain on her shawl. "You gave me this before anyone paid you to be nice to me."

He puts down the blades. His hand opens the door. No one made him do that either.

**Sets up:** Corin's help in b26 and b28. Mara, for b29.

### b26. Every Voice

```yaml
id: b26
place: caldera_heart
party: [ellie, champ, sophie, tessa, kate, levi, jen]
must_be_active: [ellie]
needs: [control_chamber_open, corin_turned_back, voice_verbena, voice_port_brass, voice_mistwood, voice_crownhaven, voice_starlight, rescue_risk_known]
sets: [ritual_done]
items_gained: []
boss: none
objective: Call Caelen home
```

The Tide-Engine fills the caldera, finished and humming, and it is not turning. In its center is a column of gold light. Varek stands with his hand above the last switch, as he has stood for hours, waiting for dawn.

He looks at Ellie and understands what she has come to do, and he steps back. "By all means. Call him. You will save me the wait." Everyone in the room knows that he is right about what will happen. She does it anyway.

The islands are silent and cannot answer her. They do not have to, because they already did. She opens the compass, and the First Voices come out of it: Gran, Odalys, Amaro, the King, Isaura. *The door's open. Somebody saved you a plate. They asked. I'll keep a light on. That's all a lantern is.* Each one is speaking to a boy who once did them a small kindness. Every town the player helped adds its own voice. The crew call his name. Then, from the doorway, Corin's voice: "Come back. Please. This time come back."

**Sets up:** the payoff for every core, every quest and every small kindness.

### b27. Caelen Comes Home

```yaml
id: b27
place: caldera_heart
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
needs: [ritual_done]
sets: [caelen_returned, set_started]
items_gained: [sun_shield]
boss: none
objective: none, a story scene
```

The light folds in on itself and becomes a boy with a shield, who staggers, and catches himself on one knee, and says, "Sorry. Was I long?" Ellie runs the whole length of the stone floor. The dogs knock all of them over.

For a moment nobody pays Varek any attention at all. Then the switch comes down. The Heart is clear and the Engine begins to turn. Across the sea, the Stilled lift their heads together. The Set has begun, and a meter appears on the screen.

"Now," Varek says. "It ends."

**Sets up:** the final battle's timer. The cost arrives exactly as promised in b22.

### b28. The Tide-Engine

```yaml
id: b28
place: caldera_heart
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
needs: [set_started, caelen_returned, corin_turned_back]
sets: [relay_destroyed, varek_harness_broken]
items_gained: []
boss: boss_varek_tide_engine
teaches: swapping between phases, Set meter
objective: Beat Varek before the Set reaches 100 percent
```

The Set meter begins lower for each voice the player gathered (see 3.2). At 100 percent the battle is lost and can be retried.

- **Phase 1, the Admiral.** Varek fights in person with harpoon-blade and Null Decree. Caelen's Radiant Aegis is the answer to it.
- **Phase 2, the Harness.** Varek links himself to the Engine and draws on all five cores. At half health, Corin climbs the machine and tears out the relay with his bare hands. "It was given to me. I'm giving it back." It breaks. The cores belong to the crew again, the ship's horn sounds far below, and the meter drops.
- **Phase 3, the Last Order.** With no cores left, Varek drives the Engine on his own will. The active party changes between turns so that everyone gets a final blow. His dark brass harness shatters.

**Sets up:** the Engine is still turning. Beating Varek is not enough to stop it, and only the key can do that.

### b29. Letting Go

```yaml
id: b29
place: caldera_heart
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
needs: [varek_harness_broken, relay_destroyed, shield_is_face_known, compass_is_needle, mara_known]
sets: [sun_key_whole, sun_key_released, engine_stopped, world_awake]
items_gained: [sun_key]
items_lost: [sun_key]
boss: none
objective: Turn the Sun-Key
```

Caelen gives Ellie his shield. "Bastian told me it was never made to win. It was made to be handed on." She sets the compass into the sun, and the Sun-Key is whole for the first time in a thousand years.

Varek, on his knees, sees what the Face was. He asks for it. He does not threaten her. "You could end it. No one would ever drown again. Please."

"I can't make you stop hurting," Ellie says. "I would if I could. But you'd have to take it away from everybody." She does not give him the key. She gives him her hand.

The one holding the key could command every living thing in the sea, and Ellie turns it the other way. The key opens, and it keeps opening, until it is only light in the water and there is nothing left for anyone to hold. The Engine stops. No one will ever steer the tides again.

As the voices of the network drift out across the caldera, a very old one is among them. A small girl is counting waves. *"...eleven, and twelve, and thirteen..."* On Varek's belt, a watch that stopped eighteen years ago begins to tick.

**Sets up:** the title fulfilled, and the villain answered rather than destroyed.

### b30. Free Tides

```yaml
id: b30
place: epilogue
party: [ellie, champ, sophie, caelen, tessa, kate, levi, jen]
needs: [world_awake, sun_key_released]
sets: [game_complete]
items_gained: []
boss: none
objective: Bring the cores home
```

Color comes back into the sea. Everywhere, people finish the step or the sentence they had started. A child in Ashmere catches a ball. Maren opens the tent flap, and her daughter is standing there. The Ironbound, who have just learned that the Set was meant for them as well, lay down their badges.

The *Windrunner* sails home the long way and returns each core to its well:

- **Crownhaven.** Varek is brought before the King, who dismisses the guards and sits beside him. "I should have said this eighteen years ago." Corin turns himself in without being asked. Ellie promises to visit, and he smiles properly. He has signed the *Windrunner* over to her "until I'm out. Just to the next island." Levi's parents ask him to stay, and then laugh, and tell him to go. There is a sunset on deck, and Jen lets him finish a whole shanty. He still has to carry her suitcases.
- **Mistwood.** Papa Joss gets a story he has never heard before. Kate owns a small map of a volcanic island signed by the entire crew. She reports that the volcano was the best one ever, and that the best part was when it stopped.
- **Port Brass.** Tessa hands over the Bellmetal Core and has her mother sign the book. *Delivered.* Her father still has the ribbon on his wrist. The parade takes up nine streets.
- **Starlight Shoals.** The lanterns go up again, in every color but red.
- **Verbena Cay.** The reef has one new branch of coral, bright orange. Bastian looks at the clear glass in Caelen's shield and says that he had always wondered. Gran has set the table for far too many people, and it is not enough.

Ellie's compass is only a compass now. The needle drifts, points at nothing in particular, and settles. She and Caelen stand on the new pier, which he helped build and which is slightly crooked, and look at the horizon. They are free to choose whatever comes next.

---

# Part 3. Side quests, Hope Gauge and endings

## 3.1 Side quests

All thirteen come from the original design. The changes made here are only about timing and what each one connects to.

```yaml
side_quests:
  - {id: sq_runaway_shell_bots, opens_after: b03, closes_at: b18, needs_party: [ellie, champ], hope: 3}
  - {id: sq_missing_bone_cracker, opens_after: b03, closes_at: b18, needs_party: [sophie, caelen], hope: 3}
  - {id: sq_great_canopy_race, opens_after: b07, closes_at: b18, needs_party: [tessa], hope: 3}
  - {id: sq_clockwork_parrot_chorus, opens_after: b07, closes_at: b18, needs_party: [ellie], hope: 6}
  - {id: sq_dino_sitting_duty, opens_after: b10, closes_at: b18, needs_party: [kate], hope: 3}
  - {id: sq_tangled_aqueduct, opens_after: b12, closes_at: b18, needs_party: [ellie, levi, jen], hope: 3}
  - {id: sq_kings_lost_shanty, opens_after: b12, closes_at: b18, needs_party: [levi, jen], hope: 3}
  - {id: sq_rogue_blueprint, opens_after: b12, closes_at: b18, needs_party: [jen, caelen], hope: 3}
  - {id: sq_messages_in_neon_bottles, opens_after: b15, closes_at: b18, needs_party: [champ], hope: 8}
  - {id: sq_zip_line_showdown, opens_after: b15, closes_at: b18, needs_party: [tessa, ellie], hope: 3}
  - {id: sq_sunken_lighthouse, opens_after: b17, closes_at: b18, needs_party: [], hope: 3}
  - {id: sq_lava_lizard_friend, opens_after: b22, closes_at: b26, needs_party: [kate], hope: 3}
  - {id: sq_echoes_of_the_tide_lock, opens_after: b22, closes_at: b26, needs_party: [ellie], hope: 6}
```

`closes_at: b18` means the moment the player confirms the point of no return. `closes_at: b26` means entering the caldera.

| quest | how it connects to the main story |
|---|---|
| Runaway Shell-Bots | The keeper is Bastian. If asked, he says of Caelen's shield, "It was old when I got it." |
| Missing Bone-Cracker | Caelen cheers for Sophie. She trusts him afterward, which matters in b20. |
| Great Canopy Race | Shows Tessa's rule: a courier always delivers. |
| Clockwork Parrot Chorus | Corin races Ellie up the tower. **If played after b16**, Ellie climbs alone and finds two old sets of initials at the top, C and D, for Corin and Dario. |
| Dino-Sitting Duty | Proves that the baby dinosaurs are real and only the giant ones are amber memories. |
| Tangled Aqueduct | A return visit to Mistwood, because Levi and Jen join after it. |
| King's Lost Shanty | The recording is on a Tidewright cylinder that keeps voices, which is another clue for b26. |
| Rogue Blueprint | Gives the Sky-Thruster Part, for treasure only. |
| Messages in Neon Bottles | Delivers to Brass Quay, Fernhollow and Kingsreach. Voices freely given can wait a long time to be heard. |
| Zip-Line Showdown | Prepares the festival. **If played after b16**, the islanders hold a second Lantern Night in defiance. |
| Sunken Lighthouse | See below. |
| Lava-Lizard Friend | The gecko's mother is the magma wyrm in b24. |
| Echoes of the Tide-Lock | Three golden memories shaken loose as the tide-line carried Caelen up the mountain: a bandage pouch, a clumsy sketch of the crew that still includes Corin, and a half-carved third charm meant for him. |

**What the Sunken Lighthouse reveals.** By b18 everyone knows that Varek wants obedience. The stranded cartographer holds something that he never announced, one of his earliest orders. It says that the Set **can never be undone, even by him**, and that it will bind his own crew. The order is signed beneath a list of 212 names, and the last two are Ilse and Mara. The cartographer also saw two surveyors sail for Mount Ignis before the barrier rose. All of this is confirmed later in the main story, so skipping the quest leaves no gap.

## 3.2 Hope Gauge

The Gauge counts voices, and runs from 0 to 100.

| source | points |
|---|---|
| Five First Voices (main story, guaranteed) | 10 each, 50 in total |
| Twelve side quests | 44 in total, as listed above |
| Echoes of the Tide-Lock | 6 |

The ritual in b26 always works, because 50 points are guaranteed.

**Set meter in b28:** it starts at `50 - (hope - 50) / 2` percent, which is 50 percent with no side quests and 25 percent with all of them.

## 3.3 Endings

The main events of b29 and b30 happen in every ending. Nobody is lost and no fact changes. Higher tiers add scenes.

| ending | condition | what is added |
|---|---|---|
| `ending_open_tide` | hope 50 to 69 | The epilogue as written in b30. |
| `ending_bright_tide` | hope 70 to 89 | People from each town the player helped join Tessa's parade, and Varek writes his first letter to the King. |
| `ending_brightest_tide` | hope 90 or more, **or** Echoes of the Tide-Lock done | All of the above, and one last scene. A year on, Corin steps off a boat at Verbena Cay, Caelen gives him the third charm, now finished, and the whole crew sails again. |

If Echoes is done at a low score, the ending is still the brightest one, as the original design promises. Town cameos still depend on which quests were done.

## 3.4 Rules for writers and build tools

1. **Set and unset.** Nobody in the party is ever Quieted, Stilled or Set after being Kindled.
2. **After b22, only these are awake on Mount Ignis:** the party, Corin, Varek and the Ironbound, whose badges shield them until the Set. The camp's shop and inn at Cinder Landing must be run by a clockwork steward.
3. **Caelen is absent from b21 to b26.** No dialogue, quest or Sea-Sync may use him there. `sq_echoes_of_the_tide_lock` unlocks Unbreakable Ward, which becomes usable from b27.
4. **Corin is absent from b17 to b24,** apart from b19 and the moment of sacrifice in b20. Any scene in that window on another island needs a version without him.
5. **Corin's look changes at b16.** Before that he has plain hooks and an undamaged coat. His portrait shows him afterward.
6. **Nobody guesses the Face before b22.** The shield may glow, but characters explain it away.
7. **No one takes a core.** Every core is lent, by name, out loud.
8. **Varek never lies to the heroes.** He leaves things out. He lies only to Corin.
9. **PG.** The lost are "lost." Enemy sailors are knocked down and run. Machines break. Ellie and Caelen's affection stays at holding hands and hugging.

---

# Part 4. Choices made, and how to change them

Everything below was decided while closing the plot holes. None of it is in the original design. **The user approved all 18 choices on 2026-12-23**, so they are settled canon. The last column shows what to update if one is ever changed.

| # | choice | why | if you change it |
|---|---|---|---|
| 1 | The Sun-Key is two halves: Ellie's compass and Caelen's shield | It was missing from its own story, and both objects are in your portraits | Affects b10, b12, b22, b29 |
| 2 | "Taken turns cold, given stays warm" is the law of the world | One rule explains the Static, the lent cores, the betrayal and the ending | This holds up everything else |
| 3 | Touching a waking core makes you immune | Explains why only this crew can go | Affects every core scene |
| 4 | Varek let the crew collect the cores | Explains why he never attacks them | Affects b16 and b17 |
| 5 | Freeing Caelen starts the Engine, and they do it knowingly | Turns the biggest hole into the biggest choice | Affects b22, b26 to b28 |
| 6 | Corin's older brother Dario died saving strangers | Gives him a reason to hate sacrifice | Affects b07, b14, b20, b25 |
| 7 | Corin stays with the crew from Port Brass to Starlight Shoals | The betrayal hurts only if he was really there | Affects b06 to b16 |
| 8 | The *Windrunner* was Dario's ship | Gives the ship a history and explains how the crew gets her | Affects b08 and b30 |
| 9 | Varek lost his wife and daughter in a storm when everyone was allowed to choose | Makes him wrong for an understandable reason | Affects b12, b25, b29 |
| 10 | Varek survives and faces the King | Fits the PG tone and the theme | Affects b29 and b30 |
| 11 | Ellie lives with her grandmother, and her parents are found frozen at the volcano camp | Explains why she is alone, who built the camp, and how Jen learns the truth | Affects b02, b05, b22, b30 |
| 12 | Ellie's age is fixed at 13 | The original said 12 to 13 | Safe to change |
| 13 | Levi comes home early believing that he failed | Fits both "sent away" and "recruited at home" | Affects b11 |
| 14 | Jen has read Levi's letters aloud to the King | They can meet for the first time, and she still has the upper hand | Affects b11 |
| 15 | The Tangled Aqueduct is a return visit to Mistwood | Levi and Jen have not joined on the first visit | Quest timing only |
| 16 | The storm upgrade survives storms but cannot open the barrier | Keeps the Tide-Lock, and the sacrifice, necessary | Affects b18 to b20 |
| 17 | There are three endings, and all of them are happy | The original mentioned a "brightest" one only | Affects 3.3 only |
| 18 | Tessa's mother is Quieted, and Tessa signs for the core | Gives her a reason to join | Affects b06, b07, b30 |
