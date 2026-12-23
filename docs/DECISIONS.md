# Decisions

Newest milestone first. Each entry says what was chosen and why. Story questions are at the end of
each milestone, because they also go into its report.

## Milestone 0: Foundation

### Project

- **One resource file per definition, plus an index.** `data/enemies/en_tide_slime.tres` is easy to
  review in a pull request. `Content` loads a file the first time its id is asked for, so 642 files
  cost nothing at start.
- **The documents are parsed directly.** `tools/data/extract.py` reads the markdown tables and YAML
  blocks, not `island_data.json`, because a document beats a file generated from it. The two agreed
  when compared. `tests/content/test_documents.gd` reads the documents a second time with its own
  small parser, so a converter mistake cannot hide.
- **The converter stops on anything it does not understand** instead of guessing.
- **A test fails if Godot logs any error while it runs**, or if it checks nothing. The tests in
  `tests/self_check` are broken on purpose, and CI makes sure they fail.
- **`ui_*` actions use the same keys and buttons as the game's own actions**, so menus and the field
  can never disagree.
- **Every formula is in `scripts/core/balance.gd`.** `ATB_RATE` is 2.5: a level 1 fighter waits
  about four seconds for a turn, at a speed of 10. It is a first value for tuning.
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
- Ability and enemy effects are prose. They are kept as `effect_text`, and the milestone that first
  uses one writes its behavior by hand. The phases of `miniboss_magpie` and `miniboss_magma_wyrm`
  are prose too.
- Six tracks the prompt or the documents ask for have no id: `mus_title`, `mus_battle`, `mus_boss`,
  `mus_victory`, `mus_defeat` and `mus_final_battle`.

### Where the documents disagree or leave a gap

None of these change the story.

- **Marks table.** `progression.md` gives 14467 marks for the Obsidian Channel. Adding up its
  battles, bosses and chests gives 14468, because of the single mark in Eudora's chest `ch_ll_02`.
  The chest is kept as written, and the test names the exception.
- **Personal weapon prices** are missing from the gear registry and given only in the shop tables.
  The shop price is used.
- **Caelen in b20.** The beat's data block leaves him out of `party`, though the text has the player
  hold the beam as him, alone. The game will treat it as his solo scene.
- **The *Windrunner*** is a place in b14 and b17 but has no map id. Milestone 2 will name its deck
  and cabin.
