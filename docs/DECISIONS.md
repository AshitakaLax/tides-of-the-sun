# Decisions

Newest milestone first. Each entry says what was chosen and why. Story questions are at the end of
each milestone, because they also go into its report.

## Milestone 5: Starlight Shoals

### Asked for by the person

- **Tired parties can be attacked as well** (asked for on 2026-12-31). The rule is gone that spared a party with less
  than two thirds of its HP. See the same point under milestone 4.

### What changed for the whole game

- **After b16 one core at a time drives the ship.** The canon says that keel, prow and sails no longer work
  together. The sea chart has a button for the part that works, and an island that needs another part says so.
  The dial `ship_core` keeps the choice. Nothing is out of reach, it only takes one more tap.
- **Corin leaves everywhere at once.** `party_loses` takes him out of the party and off the bench, puts his gear into the
  bag except what was his own from the start, and removes his Sea-Syncs. `test_events.gd` checks that no scene that can
  play after `corin_left` moves him or lets him speak.
- **On the bench for a while.** At the end of b15 Corin stays at the relay, so `bench corin` lets somebody step back. Until
  b16 he is on Relay Top and not on the ship.
- **A lever can have a scene for what has changed** (`on use`), besides the one for what it is (`on look`).
- **The map lies below everything else on the screen.** Ropes that hang over people were drawn over the dialogue box.
- **Zip-lines run one way.** `test_map_texts.gd` proves that wherever one ends there is a way out. After the quest
  Skein's lines run back as well.
- **Breath under water**: 60 seconds, and no vent is more than 25 seconds from the next. Without air nobody is
  hurt: the party wakes up at the last vent.

### Story conflicts and how they were settled

- **Who opens the empty workshop** (`ch_gw_03`). Glasswater's state for b14 has it locked, the chest opens "from b14".
  Vesper Lin has put the purse on her shelf and gives Ellie the key.
- **The age of the boy on the pier.** He waited there two years ago, at 13, as `corin.md` has it.
- **Where b16 begins.** The beat starts when the names are written, so the player picks the moment: the name table in the
  Lantern House asks first. Both quests can be finished before or after it.

### Inventions, all small

- Kate's fifth letter, from the post box of the Long Dock, brings a *Pearl Dew* from Papa Joss.
- What the Pearl Core does for the party while it leads, in the manner of the other four: everybody gets 8% of their MP
  back after a won battle (`relay.gd`).
- The prisms of the Wall: amber needs one turn, green two, blue one. A single color already shows at the gate, so that
  nobody has to guess what the puzzle wants.
- The three bottles are delivered in the order of the islands: Port Brass, Mistwood Isle, Crownhaven.
- The rides along the three wires and the path in the sky can be tried again at once and never fail the quest.
- Hammocks in Skein give back 80% of HP and MP for nothing.
- Shopkeepers' small talk, signs, the timetable of the ferries, the rules of the inn and everything that one can look
  at in the six villages and rooms.

### Battle

- **The Gloam Ray** is tested at the levels people really arrive with: 24 to 26. Somebody who walks around half the
  fights and comes at 23 still wins nine times out of ten, but has to heal.
- The scripted player ends b16 at level 26 without the quests and at 31 with all of them.
- **Varek cannot be beaten in b16** and does not have to be: the fight ends by itself, and nobody is asked to retry.

### Known limits

- `mus_starlight` ends without its home note on purpose, and the waltz of Lantern Night is cut at 119.6 seconds, in
  the middle of a bar, where the lanterns turn red. Nobody has heard either.
- The simulator counts the lights that go out in the Ray's fight, but cannot say whether the dark is easy to read on a phone.

## Milestone 4: Crownhaven Atoll

### Asked for by the person

- **Things and people are easier to reach** (asked for on 2026-12-31). Until then only the cell straight ahead
  of Ellie counted. Now the nearest thing counts that is up to one and a half cells from her feet, ahead or at
  her sides, or half a cell behind her. What is straight ahead still comes first, people and chests come
  before scenery, she turns to whatever she uses, and nothing is reached through a wall. The numbers are
  `REACH` and its neighbors in `world_screen.gd`.
- **In wild places the party can be attacked after a random time** (asked for on 2026-12-31). This changes the
  rule of `BUILD_PROMPT.md` that encounters are "never random"; the visible groups stay as they were. An
  `ambush` line in a map's text marks the place and names the encounters, always ones that are also seen on that
  map. In such a place something jumps out after 40 to 100 seconds, whether the party walks or stands. A "!"
  over Ellie and a bark from Champ announce it, and the battle gives the usual experience and marks.
  - *Where:* the hill road, the north path, the sea cave (mouth and gallery), the spit and the hills of Port
    Brass, the Undertow's entry and the south walk of the canal, the Mistwood trail, the forecourt of the temple, the
    Cloud Stair, the Crown Reef, the Causeway and two halls of the Vault's Ring. Never in towns, houses, on
    the ship, in puzzle rooms, at a light to rest at or in front of a boss.
  - *When not:* the clock stands still in menus, talks, scenes and battles, and there are at least 20 seconds
    of peace after any battle. Nobody attacks half a party, or somebody who walks alone. Groups that Kate made
    friends with keep their kind away on that map.
  - *Tired parties are attacked as well* (asked for on 2026-12-31). Version 0.4.0 was merged with a rule that left a
    party with less than two thirds of its HP alone. It is gone. Whoever is worn out and has nothing to eat should
    turn back, and the scripted player now does so on the Mistwood trail.
  - The numbers are at the top of `scripts/world/ambush.gd`.

### What changed for the whole game

- **Jen's relay lets one core lead.** The canon says that b12 teaches core switching and not what a core does
  for the party, so the four gifts are invented and small, each in the manner of its island: the Seedlight
  Core heals everybody by 10% after a won battle, the Bellmetal Core brings 15% more marks, the Amber Core
  finds things more often (+10%), and the Tideglass Core lets a battle begin with a quarter of the bar full. The
  last row of the Party page changes it. `scripts/party/relay.gd` has the numbers.
- **Somebody can walk alone.** b13 uses the split of the temple with a lock on it: the others sleep, the menu
  does not lead to them, and a save in the middle of that night keeps it so. Later solo scenes can use the same.
- **Nine people fit every menu.** The Party page shows cards, five beside each other, and a save slot nine
  small heads. Levi and Jen step into the four who fight when they join, and the game says so. The
  scripted player showed why: whoever left them on the bench met Warden Prime with four tired friends
  and won one battle in five.
- **Whoever stands behind a counter answers across it**, from one cell to each side as well, before the
  counter does.

### How it is built

- **King and Queen take turns** through a dial (`royal_hour`). Until the core wakes, one of the two is always in
  a blank hour, and after each talk it is the other one's.
- **The doors of the Ring are four dials** (`ring_a` to `ring_d`), and each terminal opens one door and shuts another.
  A test tries every order of terminals and proves that nobody can be shut in: the core's door and the archive
  can always still be reached.
- **Ways go around doors.** A path for a scene or for the scripted player counts an exit as twenty steps, so
  nobody walks out of a map by accident.
- **Boats, trams and fish glide** along a line that a map gives them. Before the core wakes the tram is stuck
  between two arches, with its lunch cart still aboard.
- **A pose can be held for a photograph.** Screenshots used to skip the poses of a scene.
- **Key items have words of their own in the bag** (`key.*` in `text/ui.po`). The *Items* page stopped at the
  first key item since milestone 1, because they have no effect text like other items. No test had opened that
  page with a key item in the bag. Now one does, with nine people and all key items so far.

### Rules the documents leave open

- **Warden Prime is made for level 19**, where the scripted player arrives without quests, with 21 when it did them.
  In the simulator Ellie, Champ, Levi and Jen win 61% at level 18, 86% at 19 and 93% at 20. Its shutters show in its
  color what works: blue for blows, red for light. The lamp in the archive gives everybody their HP and MP back
  before the fight, and saves.
- **Jen's part of Royal Anchor is time**, and Levi's is his blow, so each half meets one color of the shutters.
- **Over Here draws only what is meant for one person**, and for two turns.
- **The runaway shield-bot is a Brass Sentry of level 23.** The document gives the quest a level and no enemy.
- **Two chests are for Tessa's vault** (a roof in Kingsreach, a ledge of the Causeway), and the sandbars of two
  reefs want the ship with Pim's thruster.

### Pictures

- **What is not described was given a look**: the reef-stalker carries a garden of coral on its back, the sentry
  has a white moustache and a hand that says halt, the wisp is a small light under a glass bell, the tick is a
  full drop with legs. Warden Prime is a harbor master of iron with a lamp for a face.
- **The vault's red lamps stay red in battle** after the Warden has calmed down, and the tram in the
  background of the Causeway always runs. Both are one picture for the whole story.
- **The storm of the island document is on the horizon only**, in the backgrounds and in the picture of the King's window.
- **Signs of the old world are Jen's to read.** The keypad's eight signs are halves of four pictures (sun, wave,
  leaf, hourglass), and those on terminals and pillars mean nothing in any real writing.

### Story questions of this milestone

None of these change the plot.

- **Caelen sits with the King through a blank hour.** The documents say that the hours come and what they are,
  and leave open what one does with them. He holds the King's hand and talks about bread. In b12 the King
  remembers "a hand".
- **The first Heavy Lift is the pillar on the Causeway**, and b11 ends in Jen's study, because the hatch wants her notes.
  Whoever tries it before that is told so.
- **The three locks of the Lift Hall are one riddle, one weight and one ribbon**, for Jen, Levi and Tessa. The
  riddle's answer is "a secret", and the word of the core's door is what the keepers answer when they are asked
  whose the light is: "Nobody's. We asked."
- **Levi's lost ship is called *Seraphine*, after his mother, and Varek's old ship the *Far Light*.** The King says that
  his captain had people of his own on the water. He gives neither names nor an age: that is for b22.
- **The Queen's portrait of Varek has a label again**: "Captain Varek, for courage." It can be read after b12.
- **What the bright and the dim Glasswater need is time between them.** b13 begins when the player sleeps at the
  Warm Beaker, so the bright city stays as long as one likes. (See "Glasswater bright and night" below.)
- **The player hears only Corin's half** of what is said in b13, and nothing says who else may have heard it.
  Only the player sees that Jen keeps the letter of the third of June.
- **The words of the shanty are ours**, and the King's cylinder is number nine. Tessa finds it by ear among eight
  others. Afterward the palace band plays it.
- **Kate's letters begin here**, one at each post box, and Papa Joss reads them to whoever comes by. They go on
  through milestone 6.
- **Dogwatch knows Varek's voice**, and tells it after b12 to whoever goes back to Gullrest.
- **Glasswater's empty workshop is only reached at night here.** Its chest `ch_gw_03` is for milestone 5.
- **Small inventions**: a bath-tub in the museum with a sail, Orla's name boards, the rowboat *Mind Your Head*,
  the crew of the *Little Tern*, a cat called Marmalade, beds that say FALL HERE, a sign that says PLEASE
  DUCK, a family of keepers in the vault whose tea is still on the table.

## Milestone 3: Mistwood Isle

- **The two teams of the temple stand still and move in turn.** `Party.split` puts the others on hold,
  `GameSession.away` remembers their map, and the menu button takes the player to them. Whoever is led
  is saved with the exact place where they stood, so a save in the middle of the temple keeps both.
  Ellie leads one team and Kate the other. Nobody goes in with fewer than three.
- **What one team does for the other is a dial** (`wheel_1`, `mirror_1` and so on), so the two maps need
  not know about each other. Nothing that somebody can stand on ever goes away again: once a light has
  woken a pod its mirror holds fast. A team that wants to give up can call the other one back at the door.
- **Trap tiles hurt nobody.** They puff and put the party back at the door, as the document says. Small
  footprints show the way, and Champ's scent trail goes around them, too.
- **Making friends is one question before the fight.** With Kate in the party each of the five enemies of
  the island has an answer that befriends it. It gives the XP of the fight and no marks. A wrong answer
  means the fight, and nothing is lost by it. The group stays on the map as friends.

### How it is built

- **Weather is three pictures laid over the map** with an even transparency: mist before Kate joins,
  showers and shafts of sun after that, wisps of cloud at the ankles on the Cloud Stair. None of it falls on the
  dark around a room.
- **Tall enemies stand in the back row of a battle**, whatever their place in the group, so that nobody is hidden.
- **Something mute no longer hides something that answers.** Where two things stand on one cell, the first that has
  something to say is the one that Ellie looks at. A test finds things that nobody could ever reach.
- **The baby raptors follow the player's walk, not a script.** They stop when Kate stops and scatter when
  she runs. A dial counts how many are close by, and the exits ask it.
- **An ability that strikes here and there shows its effect with each blow.** That is new for Tessa's
  Cartwheel Combo as well.

### Rules the documents leave open

- **Encounters of the two hands are two levels lower** than their table says, because each is met by three
  or four people instead of four chosen ones.
- **The Rootbound Idol was made with the simulator**, for the level at which the scripted player really
  arrives. That is 13 without the quest and 14 with it. The first numbers were made for 14, and at 13 the four who
  start the game won 35% of the battles. With arms of 155 HP (190 before), slam 68, roots 51 and fist 122 the
  weaker parties win 81 to 96% at level 13, and all of them at least 98% at 14. The document's own numbers
  (its HP and strength, 5% healing, counter 150) are as they were. When it bows, the vines that heal it
  fall off as well. Without that a party that had used up its MP could not win any more.
- **Four beetles are the hardest of the ordinary fights**, because each of them discharges into everybody when a
  blow by hand squashes it. That is the document's lesson, so the numbers stay. Bram says so, and a leaf on one of
  the holes of the trail shows what helps.
- **The scripted player goes to bed.** Without quests it fights each group of the trail once and sleeps in
  Fernhollow when somebody is badly hurt, as a person would. Its luck has a seed (`--seed=3` tries another), and
  the playthroughs passed with eight different ones.
- **The Idol's raised palm means "please wait".** Kate says so before the fight. Whoever strikes it then gets
  pushed to the end of the line.
- **Six neighbors are Quieted in Fernhollow**, as the document says, and nobody else. The island hums on,
  so it loses only 12% of its color, and Fernhollow 40% until the core wakes.

### Pictures

- **Kate's eyes are green.** They are shut or in shadow on her portrait, and no document names a color.
- **The Tidewrights have signs of their own**: hand, wave, sun, wheel and leaf. They and the script on the
  mural are invented and mean nothing in any real writing. No sign of a real people is used.
- **The Amber Core is a drop of resin with a young leaf in it, held by two stone hands.** No document describes it.
  The Tide-Well, the battle in front of it, the icon and the scene in the Keepers' Hall show the same one.
- **Kate's amber crystal comes with Kate**, as a key item at the end of b09. The canon lists it and no beat hands it out.
- **What the enemies wear is invented**: a snail rides on the golem, the frog sits in a flower with a collar of leaves,
  the snake is a cable with a plug for a head, and the attendant has a cap and a bow tie. The Idol's sunhat of
  leaves is the document's, its apron is ours.
- **The forest has landmarks of its own**: a stone hand, a stone frog, waystones, a log over the stream, an
  arch of berries, mushrooms as tall as Kate. Players find their way by them, and nobody needs to know them.
- **The golden dinosaurs are light, the babies are animals**: only the ones Kate calls from her amber are
  amber-colored. The quest rests on that difference.

### Story questions of this milestone

None of these change the plot.

- **`map_canopy_inn`, `map_seedhouse` and `map_keepers_hall` got the furniture their people deserve**: a slate for
  Oriel's nights in bed, chalk around sleepwalking feet, a frog that has borrowed a packet of seeds, a sign
  that says ASK FIRST, the mended stones with bronze in the cracks.
- **Bram mends the torn cable before the temple can be reached.** The documents only say that he runs from mast to mast.
  It leads the player to Fernhollow first, where everybody says that they will hear Kate before they see her.
- **The core rests in the Keepers' Hall until it is lent**, on two stone hands that are made for it.
- **Sefa ends the meeting.** The document says that a council is over when the youngest understands. She is asked
  before Amaro lends the core.
- **The mother of the raptors gives Kate the whistle.** The document names the reward and not the giver.
- **Distances come from `steady.py` as well.** CI's processor put 80 pixels of Fernhollow's grass on the other side of an
  edge, because `np.hypot` may miss even a round result by its last digit. All 205 calls are replaced, which moved
  three pixels of water. With every sine, power and distance pushed off by its last digits, no picture changes.
- **The mother comes when all three are there**, anywhere in the nest, also while everybody stands still. Kate asks the
  player to wait for a missing one, so waiting has to be enough.
- **The little ones go home first and come to supper later.** The document has them under the tables of Fernhollow after
  the quest. They are in the valley until the party has been back in the village.
- **The party spends the night on Papa Joss's floor** at the end of b09. The canon goes from the meeting to the temple and
  does not say where they sleep.
- **Kate has a camp in the Hall of Traps**: a blanket, a stool, a tree, drawings of Mount Ignis, and a statue that
  listens. The documents only say that she is found there. The wider prints between the plates are a young raptor's,
  and he is light enough to walk where nobody else can.
- **Six statues stand in the forecourt.** The document has two with open palms and speaks of "statues Kate has
  named". The one that guards a chest wants somebody to shake its hand.

## Milestone 2: Port Brass

- **Things that can be set one way and back again are dials** (`GameSession.dials`): levers, valves, the
  canal's water, the ship's sails, the evening. Flags stay what the canon makes them, set once and
  never unset. A dial nobody has touched is at 0, so saves of milestone 1 load without a change. Three
  of them, written by that milestone's own code, are kept in `tests/saves` and played on.
- **The gear wheels of the Gear Hall keep a rhythm** instead of waiting for the player: they stand for
  1.7 seconds and turn for 0.7. Whoever stands on an arm rides along. Nobody can fall or be crushed.
- **The four who fight are the first four of the party**, and the Party page lets any two change places.
  Ellie always leads on the map, also from the bench. The bench gets full XP, as the document says.
- **Lamps are lit whenever it is night**, on a neon evening and in a scene that plays at night. People
  are tinted with the map, the party a little less, so that one finds it at once.
- **A neon evening comes on every second visit** to Brass Quay after its core is lent. Going in and out
  of a house is the same visit; the count goes on when the party has been out of the city.

### How it is built

- **A Sea-Sync waits in the queue** for its partners' bars and then strikes for all of them. Each partner
  gives a full turn and a quarter of their MP. If one of them falls or is held, it is called off: nobody
  loses MP, and whoever waited may choose again.
- **Bosses are scripts of their own** (`boss_script.gd`, one file each), and parts such as an awning or
  the crane's hook are fighters that belong to them.
- **The race and the bells are rules with a screen on top**, like the battle. A test runs the
  race a frame at a time and shows that 75 seconds can be beaten with all three parcels.
- **The ground goes on past the edge of narrow outdoor maps.** The documents make four of them 30 tiles
  wide, and a 20:9 display shows 33. The extra columns are only drawn.
- **Scenes keep people above the dialogue box.** In a room smaller than the screen a scene may push the
  floor up; at the end of a pier it may put the box at the top (`box top`).
- **Pictures come out the same on every processor.** GitHub's computers calculated an angle of the gear
  wheel differently in its last digit, and pixels on an edge changed sides. All art tools now take
  sines, angles and powers from `tools/art/steady.py`, which rounds to nine decimals. Tried by moving
  every result by one unit in its last digit: before, about 17 pictures changed, and now none.
- **The music and sounds of each milestone have their own size limit** in `check_audio.py`: 12 MB for the
  first, 8 MB for the second. It uses 6.5 MB, and the whole game is far below the 200 MB of an APK.

### Rules the documents leave open

- **Sea-Syncs are taught in b07**, so nobody has Old Faithfuls before that, whatever their level.
- **Enemies with the role "swift" dodge 10% of physical blows.** The documents give no number, and
  Hook Feint needs evasion to mean something.
- **A thief who has stolen flees on its next turn**, and gets away 60% of the time. Beating it
  returns the marks.
- **The Rogue Parrot repeats the last ability an enemy used** in this battle. With none so far it pecks.
- **The Magpie's awnings** have 24 HP. Up there every blow does 35%. Tearing the awning it sits on or
  makes for throws it to the ground for a turn. After two swoops all awnings are up again.
- **The Crane Colossus** holds one person until its hook has taken 150 damage, as the document says. The
  rest was found with the simulator: swing 53, glare 25, cargo 60 every third turn, last swings 65.
- **The Crane Colossus is made for level 8.** Level 9 needs every enemy of the Undertow, but they can be
  walked around, and the scripted player who fights what it meets comes at level 8. The first numbers were
  made for level 9, and at 8 the four who start the game won 1% of simulated battles with one mango. With the
  attacks at 70% they win 86%, and seven different parties win 83 to 100%. At level 9 all of them win. The
  playthrough checks the level it arrives with, so that the simulator cannot assume another one again.
  Just before the well there are a bell to rest at and a net with three mangoes.
- **There is no healing magic outside battle.** Items, inns, camp and a few resting places do it. The
  party also rests on the crossing to Port Brass and at the fountain after the Magpie: the scripted
  player came to that fight with a fifth of its HP and lost five times.
- **The Static takes a share of the color that depends on the place**: the Terraces 55%, spit and
  hills 30%, the rest of the city 12% and after b06 40%.
- **Shops pay half the price.** Things without a price are not for sale. The 15% off after the race holds
  in every shop on Port Brass.
- **The race**: a jump takes as long as the button is held, a missed one costs 2.6 seconds, and helping
  Quillon costs four in all. Losing a parcel or the time means another try; stopping is free.

### Pictures

- **Enemies the documents only name were given a look**: the parrot is a wind-up toy with a chipped beak,
  the mite two gears with legs, the moth two neon tubes. The crane is painted *Big Nella*, number four.
- **The windrunner's paddle wheel shows a smiling sun**, and her wheelhouse a teal band, so that the ship
  is known from every side: at her berth, on deck, on the chart and in the sailing picture.
- **Port Brass at night is the same map** with lights laid over it, not a second set of tiles.

### Story questions of this milestone

None of these change the plot.

- **The ship has two maps of its own**, `map_windrunner_deck` and `map_windrunner_cabin`. The documents
  describe deck and cabin and give no ids.
- **The Undertow got the parts its puzzles need**: a balcony one cannot see from below, a catwalk, a
  barred third lever, rafts on chains, a second pair of valves and bronze fish for the outfalls. The
  document names levers, wheels and water levels, and no plan.
- **The looters in the Tide Canal can be talked out of it** by Tessa, who knows the smallest one from
  the guild. Whoever would rather fight can.
- **Small inventions**: the tram's tunnels, the mosaic around the teapot, a cracked bell and a scale for
  dogs in the armory, the bucket called PRINCE, an empty outline for a child's hammer on Mags's
  wall, Beppe Marlo with his hat too big for him, a crab's hat that was somebody's
  grandfather's, and one blue lantern
  in Lantern Cove for each of the crew, two of them low enough for a dog.
- **The first crossing goes to Port Brass now.** In milestone 1 it ended in the fog. A save from then has
  seen the voyage and takes the short way.

## Milestone 1: Verbena Cay

- **Color is drained by a shader**, not by a second and third copy of each tileset. The Static can
  then creep over a map, and in b04 color can spread outward from the cave mouth as the island
  document describes. People keep drawn Quieted and Stilled looks, because their pose changes too.
- **The rules of battle know nothing of the screen.** `scripts/battle/battle.gd` takes commands and
  gives back events, so tests, the simulator and the battle screen all play the same battle. A
  battle works on copies and hands its outcome over at the end, which makes a retry exact.
- **Numbers the documents leave open** are constants in `balance.gd`: weak x1.5, resisted x0.5, slow
  x0.6, haste x1.5, guard_break halves defense, regen 8% a turn, blind misses half of all physical
  blows, statuses last three of the bearer's turns, damage varies by 10%.
- **Normal enemies attack, and use their own ability every third turn.** Casters attack with magic.
- **"Always acts first in the queue"** (Brindle Dash): enemies wind up for half a second before they
  strike, and the dash goes before a blow that is already on its way.
- **"Once per round"** (Guardian's Cover) means once between two of Caelen's own turns.
- **Whoever falls gets up with 1 HP after a won battle**, and everyone gets the full XP.
- **Old Clamps was too easy, then unfair, in the simulator.** Four open points are settled. Raising
  the claw takes him a turn of its own, so there is time to defend, and the claw has power 240. His
  slam hits the whole party, which is why Power Slam should end the tuck early. Bosses' bars fill 1.4
  times as fast as their speed says. The first version (power 120, a claw every turn) looked fine
  with three mangoes in the bag, but the scripted player without quests arrives with one or none and
  lost seven of eight, and defending as the hint says made it worse. Now a party of level 3 with one
  mango wins about 90 of 100 battles, 78 if it always defends, and a party of level 4 wins nearly all.
- **`docs/ASSET_LAYOUT.md` fixes frame order, tile files and loop points**, so that art, audio and
  code can be made apart.

### How it is built

- **Maps and scenes are written as text** (`tools/maps/*.txt`, `tools/events/<island>/*.txt`) and built
  into Godot scenes, one event resource per island and a translation file. A grid of letters and a
  list of steps are easy to review and to check: tests read them to prove that every exit leads
  somewhere, every thing can be reached on foot and every line fits the box.
- **Walking goes from tile to tile.** Movement is smooth, but everybody stands on a cell. Followers,
  scenes and the scripted player all find their way with the same grid.
- **The first event that fits plays.** Files are read in order of name: quests, then things, then
  villagers. So a quest line always comes before small talk.
- **What an ability does beyond its numbers is a table in code** (`ability_effects.gd`), and so are
  enemy moves. The documents describe them in prose, and each milestone adds its rows.
- **A map can name another track for a time in the story** (`music_when`). Champ's theme plays while
  he follows the smell of mint, and Sophie's slow version while she moves the logs. The documents
  give the dogs a theme but no place for it.
- **The export ships text resources.** Godot 4.8 turns them into binary files by default and lost
  every list of the design data on the way, so New Game failed in the APK but not in the project.
  The setting is off, and CI now plays the start of the exported game (`tools/export/smoke.gd`).
- **Tests give the screens the rows of real phones** (`ScreenFit.forced_row`): 48dp is 32 or 36 game
  pixels on most of them. Battle commands are 36 high, so only a display above 480 dpi at 1080p makes
  them grow over the fighters' feet.

### Rules the documents leave open

- **No critical hits.** The documents name none, and the simulator is easier to trust without them.
- **Only the Smoke Shell ends a normal battle early**, as its text says. There is no Flee command.
- **An enemy placed at another level than its own** keeps its speed, and its other numbers scale with
  `Balance.enemy_scale`.
- **Beaten enemies stay away until the party rests at an inn.** Whoever wants more levels sleeps
  first; whoever explores is left in peace.
- **A lost battle can be tried again at once**, with the party as it was before. The other choice leads
  to the title, where the autosave waits.
- **Scents have their own spots.** Champ sits up a few steps away, and golden dots lead to the spot.
- **Saves are version 1.** Milestone 0 could not save, so there is nothing older to load. Options are
  kept in a file of their own and hold for every save.
- **Dialogue longer than three rows is split at a sentence**, so no text is ever cut.
- **The dialogue box moves to the top** when it would cover Ellie, but not while a scene moves the camera.

### Pictures

- **Special animations are 8 pixels larger than the field sprite**, because kneeling with a staff and
  jumping need the room. They play on the map only.
- **The dogs' faces always show lit medallions**, also in b01 to b03, when the sprites are still dark.
  The portrait shows them lit, and a second set of 13 faces for three beats was not worth it.
- **One shell-bot.** The tiles of Windmill Rise and Spring Cave use the same small robot as the props.
- **Small rooms fade into the dark of their own walls** instead of a black frame.

### Story questions of this milestone

None of these change the plot.

- **The first voyage ends in sight of Port Brass** and returns to the cove, because the town is
  milestone 2. The skiff can be taken again.
- **The aqueduct's water comes down on Aqueduct Road**, where the jam is. The quest table lists the
  step at Windmill Rise, and Tilde's mill turns there a moment later.
- **A hammock still costs ten marks while Benno is Quieted.** The document gives a price and no
  exception, so Ellie leaves the money on the counter.
- **Bastian stands where the story needs him**: the lighthouse, his shed, the pumpkin field or the
  feast in the cove. The documents name the places without a table of times.

## Milestone 0: Foundation

### Project

- **One resource file per definition, plus an index.** `data/enemies/en_tide_slime.tres` is easy to
  review in a pull request. `Content` loads a file the first time its id is asked for, so 642 files
  cost nothing at start.
- **The documents are parsed directly.** `tools/data/extract.py` reads the markdown tables and YAML
  blocks, not `island_data.json`, because a document beats a file generated from it. The two agreed
  when compared. `tests/content/test_documents.gd` reads the documents a second time with its own
  small parser, so a converter mistake cannot hide.
- **The converter stops on anything it does not understand** instead of guessing. A review found
  conditions written in prose that it had passed over: several battles in one quest step, an enemy at
  another level, a chest that opens during a quest, a price in a sentence, a map that stays closed.
  They are read now, and `tests/content/test_conditions.gd` looks for them in the documents.
- **Hand-written resources live outside `data/`**, because the builder removes every file there that
  it did not write.
- **A test fails if Godot logs any error while it runs**, or if it checks nothing. The tests in
  `tests/self_check` are broken on purpose, and CI makes sure they fail.
- **`ui_*` actions use the same keys and buttons as the game's own actions**, so menus and the field
  can never disagree.
- **Every formula is in `scripts/core/balance.gd`.** `ATB_RATE` is 2.5: a level 1 fighter waits
  about four seconds for a turn, at a speed of 10. It is a first value for tuning.
- **Milestone 0 has two pull requests.** The first was merged while its review fixes were still being
  made, so those fixes came in a second one.
- **APKs are built by CI only.** This machine has no Android SDK, and installing one means accepting
  its licences for the person. `docs/android_build.md` has the local steps.
- **The preset asks for immersive mode and no permissions.** The three key fields are left out of
  it; the workflow passes them in as environment variables.

### Screens

- **The title picture is dawn over Verbena Cay**, with the green-lit cave, the lighthouse, the mills
  and Ellie's skiff with the dogs. The emblem is a sun crossed by a compass rose. It hints at the
  key without showing the compass and shield together, which would give away b22.
- **The picture is 640x240 and centered**, so a wider phone sees more of both shores.
- **Integer scaling leaves a black border on some phones** (134 pixels left and right at 2400x1080).
  That is the cost of even pixels, which the prompt asks for.
- **New Game shows a card with the island and the first beat's title, then returns to the title**
  until milestone 1 builds the reef. A written prologue was left out, because the facts that would
  fill it are revealed in b10, b12 and b22.
- **Continue is disabled until a save exists.** Cancel or Android's back button moves to Exit first
  and leaves on the second press.
- **The game pauses when its window loses focus**, as well as when Android pauses it: a call or the
  notification shade should not cost a turn. Keys pressed during a fade do nothing.
- **A touch row is at least 48dp and at most 48 game pixels high**, so three buttons still fit on a
  small phone with a very dense screen.
- **There is no sound yet.** The title track is planned with the rest of the first island's music in
  milestone 1, once the synthesizer exists.

### Reading the design

- Story states whose label names a beat rather than a flag are tied to flags in `EXTRA_STATE_KEYS`
  of `tools/data/extract.py`. For example "b10 start" begins at `kate_joined`, "after b16" at
  `corin_left`, and "b19 to b29" runs from `point_of_no_return` to `world_awake`.
- "Opens b15" for the two Starlight quests means the end of b15, at `core_starlight_lent`: the canon
  says `opens_after: b15`, and the flag table puts the side quests at "b15 end". `skein.md` lists the
  quest beside its first b15 state, which is read as part of the same visit.
- "Closes b18" is `point_of_no_return`, and "closes b26" is `corin_turned_back`.
- The Cinder Landing shop opens at `ellie_magic_restored`, when the steward wakes.
- The four treasure cays have no map or chest ids in the documents. They are one-screen maps,
  `map_cay_*`, 20x15, with chests `ch_cay_*`.
- Ability and enemy effects are prose. They are kept as `effect_text`, and what a document says
  about a boss outside its phase table as `fight_text`. The milestone that first uses one writes its
  behavior by hand.
- Nine tracks have no id of their own: `mus_title`, `mus_battle`, `mus_boss`, `mus_victory`,
  `mus_defeat`, `mus_final_battle`, the dogs' slow version `mus_theme_dogs_slow`, Corin's theme after
  b16 `mus_theme_corin_minor`, and the waltz with its ending, `mus_lantern_waltz_finished`.
- Shop stock marked "b12" (the moss mantle in High Ceiba, the ground pin in Glasswater) appears when
  b12 starts, at `crownhaven_reached`. "b12 end" is a different label with its own flag.
- A gate written on one side of a way holds on both: the cliff below North Point, and the diving bell.
- "Three battles: A, B" is the same battle three times. "Two battles: A and B" is one of each.
- The first fight with Varek uses the weaknesses in his own data block, since its table gives none.
- An ability belongs to the milestone whose "reached" level in `progression.md` covers it. The dogs'
  first Sea-Sync is ready at level 3, but Sea-Syncs are taught in b07, so it waits for milestone 2.
- Ilse and Mara get no picture: `supporting_cast.md` says they are never shown.
- `corin_harbor` gets its own faces, because the portrait shows him after the betrayal.

### Where the documents disagree or leave a gap

None of these change the story.

- **Marks table.** `progression.md` gives 14467 marks for the Obsidian Channel. Adding up its
  battles, bosses and chests gives 14468, because of the single mark in Eudora's chest `ch_ll_02`.
  The chest is kept as written, and the test names the exception.
- **Personal weapon prices** are missing from the gear registry and given only in the shop tables.
  The shop price is used.
- **Caelen in b20.** The beat's data block leaves him out of `party`, though the text has the player
  hold the beam as him, alone. The game will treat it as his solo scene.
- **Red night in Driftlight** has almost no length as a story state: Varek arrives and Corin leaves
  within b16, and the next state begins there. It is built as part of the b16 scene.
- **Glasswater "bright" and "night"** both begin inside b12, at `core_crownhaven_lent` and
  `relay_built`. Milestone 4 has to leave time between the two, or the bright city is never seen.
- **The empty workshop** is locked in Glasswater's state for b14, but the chest `ch_gw_03` inside it
  opens "from b14" and has Jen react. The chest keeps its flag; milestone 5 has to settle who opens
  the door.
- **The *Windrunner*** is a place in b14 and b17 but has no map id. Milestone 2 will name its deck
  and cabin.

### Left in the documents for later milestones

`data/` does not hold these. Each milestone reads its own documents for them.

- Dialogue and staging, room-by-room dungeon descriptions, and where save points stand.
- Story gates on travel: the skiff in b02, Gullrest before b08, High Ceiba's stair in b10, the tent
  in b22, the way down in b26, and which map each ship landing uses.
- Rewards in words: 15% off in Port Brass, free rests and drinks, cosmetic sails, Kate's letters,
  50 marks for each museum case, +5 from the Tide-Core Shard.
- Quest versions without Corin, and lines that depend on finished quests.
- The rates of the Set meter, the magma gates' 1500 HP, and the timing of the hold in b20.
- `ship_upgrades`, `sites`, `level_curve` and `marks_table` are in `content.json` for the tools and
  tests, but are not built into `data/`.
