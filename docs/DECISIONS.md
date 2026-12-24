# Decisions

Newest milestone first. Each entry says what was chosen and why. Story questions are at the end of
each milestone, because they also go into its report.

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
