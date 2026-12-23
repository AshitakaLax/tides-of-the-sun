# Android JRPG — Implementation Task Specifications

**Engine:** Godot 4.8 Standard  
**Language:** Typed GDScript  
**Target:** Android first; desktop is the development and test platform  
**Architecture authority:** `docs/architecture_overview.md`

This plan intentionally contains a small number of end-to-end tasks. Each task delivers a visible or testable piece of the game. Do not create a general-purpose engine, content platform, or CI system before the playable loop exists.

---

## 1. Claude Code execution rules

Before starting a task, Claude Code must:

1. Read `CLAUDE.md` and `docs/architecture_overview.md`.
2. Read the complete task specification, including dependencies and acceptance criteria.
3. Inspect the existing project and preserve working behavior.
4. Confirm prerequisite tasks are complete.
5. State the files and interfaces it expects to create or modify.

While implementing:

- Use typed GDScript and built-in Godot functionality first.
- Keep game logic separate from presentation where it is practical and useful.
- Do not add dependencies, global singletons, abstractions, or features that are not required by the task.
- Do not change public interfaces without updating the architecture document and affected tests.
- Keep gameplay data in Resources and runtime state in runtime objects.
- Add automated tests for calculations and state changes.

Before marking a task complete:

- Run the relevant tests.
- Run the headless project validation command.
- Check for missing resources and runtime errors.
- Verify acceptance criteria explicitly.
- Report changed files, commands run, results, and remaining limitations.

A task is not complete merely because the code compiles.

---

## 2. Task dependency overview

```text
T001 Project + Android proof
  └── T002 Core scene, input, and test runner
       └── T003 Pixel-art world and player movement
            └── T004 NPC interaction and dialogue
       └── T005 Party, character progression, inventory, equipment
            └── T006 ATB battle foundation
                 └── T007 Enemies, encounters, rewards
       └── T008 Story objective and save/load
            └── T009 Vertical-slice integration and Android QA
```

T003 and T005 can be developed in parallel after T002 if their shared interfaces are agreed first. Avoid parallel edits to the same scenes or scripts.

---

## T001 — Create Godot project and prove Android export

**Priority:** Critical  
**Dependencies:** None

### Goal

Create the smallest valid game project and prove the chosen engine can produce an APK that runs on the target Android device before substantial game code is written.

### Implement

- Create a Godot 4.8 Standard project.
- Pin and document the exact Godot patch and matching export templates.
- Configure the Compatibility renderer.
- Configure a landscape, pixel-art-oriented project with a 320×240 logical design canvas.
- Create a minimal main scene with a visible test label or sprite.
- Initialize Git and add a suitable `.gitignore`.
- Configure an Android debug export preset.
- Use Godot's Android setup workflow for the SDK/JDK if appropriate.

### Deliverables

- `project.godot`
- `README.md`
- `.gitignore`
- `CLAUDE.md`
- `scenes/main/main.tscn`
- `export_presets.cfg` (once configured)
- `docs/android_build.md`

### Acceptance tests

- [ ] Project opens in the pinned Godot version without parse errors.
- [ ] Main scene runs on desktop.
- [ ] A debug APK exports successfully.
- [ ] APK installs and launches on a physical Android device.
- [ ] Pixel-art test asset is not blurred or stretched non-uniformly.
- [ ] Build and device-test steps are documented.

### Exit report

Record the device model, Android version, Godot patch, export-template version, APK result, and any limitations. Do not proceed with Android assumptions if this test fails.

---

## T002 — Core scene, input, and test runner

**Priority:** Critical  
**Dependencies:** T001

### Goal

Set up the minimal runtime shell and shared input actions.

### Implement

- Main menu with New Game, Continue (disabled until save exists), and Exit.
- A minimal `GameSession` autoload for current run state.
- InputMap actions for movement, confirm, cancel, menu, and pause.
- A small GDScript test runner for logic tests.
- A basic scene transition approach; create a `SceneRouter` only if the project needs shared transition/spawn behavior.

### Deliverables

- `scripts/core/game_session.gd`
- `scenes/main/main_menu.tscn`
- `scripts/core/input_setup.gd` or documented InputMap configuration
- `tests/run_tests.gd`
- `docs/development_commands.md`

### Acceptance tests

- [ ] Main menu loads and responds to keyboard input.
- [ ] Input actions are named and documented consistently.
- [ ] A sample passing test is detected as passing.
- [ ] A deliberately failing sample test makes the test command exit nonzero.
- [ ] Headless project validation passes.
- [ ] No unnecessary EventBus or service framework is introduced.

### Validation command

```bash
godot --headless --editor --path . --quit
godot --headless --path . --script res://tests/run_tests.gd
```

---

## T003 — Pixel-art world, player movement, and map transitions

**Priority:** Critical  
**Dependencies:** T002

### Goal

Make exploration feel like a classic top-down 16-bit RPG.

### Implement

- One small town map using `TileMapLayer` and `TileSet`.
- One player scene with four-directional movement and animation hooks.
- Collision with walls and world objects.
- Camera follow and pixel-aligned movement.
- One interior or dungeon test map.
- A door/entrance transition with a named destination spawn point.
- Touch movement controls using the same input actions as keyboard controls.

### Deliverables

- `scenes/world/player.tscn`
- `scenes/world/town.tscn`
- `scenes/world/dungeon.tscn`
- `scripts/world/player_controller.gd`
- `scripts/world/map_transition.gd`
- Required original or properly licensed placeholder art.

### Acceptance tests

- [ ] Player moves up, down, left, and right.
- [ ] Player cannot pass through blocking collision.
- [ ] Camera follows without visible pixel jitter.
- [ ] Player can enter and leave the test interior/dungeon.
- [ ] Destination spawn point is correct.
- [ ] Touch movement works on the Android APK.
- [ ] UI and playfield remain usable on the tested phone aspect ratio.

---

## T004 — NPC interaction and dialogue

**Priority:** High  
**Dependencies:** T003

### Goal

Allow the player to talk to characters and advance a small piece of story.

### Implement

- Reusable NPC scene.
- Interaction range and facing behavior.
- Simple dialogue data Resource.
- Dialogue box with speaker name and text.
- Optional one-question choice menu.
- Simple story flags that can be set by dialogue.
- Lock player movement while dialogue is active.

### Deliverables

- `scenes/world/npc.tscn`
- `scenes/ui/dialogue_box.tscn`
- `scripts/world/interaction_controller.gd`
- `scripts/story/dialogue_data.gd`
- `scripts/story/dialogue_controller.gd`
- One working town NPC conversation.

### Acceptance tests

- [ ] NPC can be interacted with only within range.
- [ ] Dialogue displays the correct speaker and text.
- [ ] Confirm advances dialogue; cancel/choice behavior is consistent.
- [ ] Player cannot walk away while dialogue is active.
- [ ] Dialogue can set a story flag.
- [ ] Dialogue completion restores player control.

---

## T005 — Party, character progression, inventory, and equipment

**Priority:** Critical  
**Dependencies:** T002

### Goal

Implement the minimum persistent RPG character systems needed by combat and exploration.

### Implement

- Four character definitions as Godot Resources.
- Runtime party-member state separate from shared definitions.
- HP, MP, core stats, level, and experience.
- One centralized level-up/experience calculation.
- Small inventory with item quantities.
- Consumable item use.
- Basic weapon and armor slots.
- Equipment stat modifiers.
- Simple party/status and inventory UI sufficient to inspect state.

Do not implement job switching, crafting, durability, item weight, or a large equipment taxonomy in this task.

### Deliverables

- Character and item Resource scripts.
- Four sample character resources.
- Three sample items and a small equipment set.
- Runtime party and inventory state scripts.
- Focused unit tests.

### Acceptance tests

- [ ] Four characters can be created from definitions without sharing mutable runtime state.
- [ ] XP and level-up calculations are correct at boundary values.
- [ ] HP/MP changes are clamped to valid limits.
- [ ] Items can be added, removed, and used.
- [ ] Equipment changes the correct stats.
- [ ] Invalid equipment or item operations fail safely.
- [ ] Tests run headlessly.

---

## T006 — ATB battle foundation

**Priority:** Critical  
**Dependencies:** T005

### Goal

Deliver the core battle system. Keep battle rules testable independently from menus, sprites, and animation.

### Implement

- Battle scene with four party positions and enemy positions.
- Runtime combatant state.
- ATB charge based on speed.
- Ready-state and command selection.
- Wait behavior: pause ATB while the player is selecting a command.
- Commands: Attack, Magic/Ability, Item, Defend.
- Target selection.
- Basic physical and magic/ability resolution.
- HP/MP costs and defeat detection.
- Battle UI with readable touch targets.

### Deliverables

- `scenes/battle/battle_scene.tscn`
- `scripts/battle/battle_controller.gd`
- `scripts/battle/atb_scheduler.gd`
- `scripts/battle/damage_rules.gd`
- `scripts/battle/battle_command.gd`
- Battle UI scenes/scripts.
- Unit tests for ATB and damage calculations.

### Acceptance tests

- [ ] ATB fills and character speed affects charge rate.
- [ ] A ready actor can select and execute a command.
- [ ] Wait behavior pauses charging during command selection.
- [ ] Attack, ability, item, and defend commands behave as specified.
- [ ] Targets are validated.
- [ ] Damage tests are deterministic through an injected/random-seedable RNG.
- [ ] Battle logic tests run without displaying the battle scene.
- [ ] Battle UI is usable with Android touch input.

---

## T007 — Enemies, encounters, and battle rewards

**Priority:** High  
**Dependencies:** T006

### Goal

Connect exploration to battles and make winning battles improve the party.

### Implement

- Enemy definitions as Resources.
- Two normal enemies and one boss for the sample game.
- Simple enemy action selection (basic attack and, optionally, one ability).
- One explicit encounter trigger in the dungeon.
- Victory and defeat handling.
- XP, currency, and one item reward.
- Return player to the correct world location after battle.

Avoid random encounter tables and complex enemy behavior trees until the fixed encounter works.

### Acceptance tests

- [ ] Encounter trigger starts the correct battle.
- [ ] Enemy actions select valid targets.
- [ ] Victory applies XP and configured rewards exactly once.
- [ ] Level-up is reflected in party state.
- [ ] Defeat has a defined, non-crashing outcome.
- [ ] Player returns to the correct map/spawn after battle.

---

## T008 — Story objective and save/load

**Priority:** Critical  
**Dependencies:** T004, T005, T007

### Goal

Make story progress and player progress persist between Android sessions.

### Implement

- One simple objective tracked using story flags and counters.
- Objective can be started through NPC dialogue.
- Objective updates when the required enemy/boss is defeated or item is obtained.
- Objective completion updates the story state and dialogue.
- Versioned JSON save file in `user://`.
- At least two save slots if this does not complicate the first implementation; otherwise start with one slot and document the extension point.
- Safe save/load and corrupt-file handling.

Persist IDs and values, never live Nodes or scene references.

### Acceptance tests

- [ ] Objective can be started and completed.
- [ ] Objective cannot grant completion rewards repeatedly.
- [ ] Save records party stats, XP, inventory, equipment, map/spawn, story flags, and settings.
- [ ] Load restores the same state.
- [ ] Save schema version is recorded.
- [ ] Missing or malformed save data is handled safely.
- [ ] Save survives closing and reopening the Android app.

---

## T009 — Integrate and validate the Android vertical slice

**Priority:** Critical  
**Dependencies:** T001–T008

### Goal

Deliver the first end-to-end playable sample, not a collection of disconnected demos.

### Required content

- One title screen.
- One small town.
- At least one NPC conversation.
- One clear story objective.
- One small dungeon.
- Four party members.
- Two normal enemy types.
- One boss.
- ATB combat.
- Three usable items and basic equipment.
- XP and level progression.
- Save/load.
- Android touch controls.

### End-to-end acceptance sequence

- [ ] Launch the APK.
- [ ] Start a new game.
- [ ] Move around town using touch controls.
- [ ] Speak to the NPC and accept the objective.
- [ ] Enter the dungeon.
- [ ] Trigger and win a normal battle.
- [ ] Defeat the boss.
- [ ] Receive XP and an item reward.
- [ ] Use or equip an item and verify the effect.
- [ ] Complete the objective and return to town.
- [ ] Save and close the app.
- [ ] Relaunch and verify restored progress.
- [ ] No crash, blocker, missing resource, or game-breaking layout issue occurs during the sequence.

### Required device checks

Record device model, Android version, screen resolution/aspect ratio, APK version, and known issues. Test touch input, menu readability, audio, save persistence, and repeated scene transitions.

---

## 3. Definition of done for every task

A task is complete only when:

- [ ] All listed deliverables exist.
- [ ] Acceptance criteria have been checked.
- [ ] Relevant unit/integration tests pass.
- [ ] `godot --headless --editor --path . --quit` passes.
- [ ] No missing resource or parse errors are introduced.
- [ ] Android compatibility has not been broken.
- [ ] Documentation is updated if an interface or project convention changed.
- [ ] Claude provides a concise completion report.

### Completion report template

```text
TASK: T00X — Name
STATUS: Complete / Blocked / Partial

FILES ADDED:
FILES CHANGED:

IMPLEMENTATION:

TEST COMMANDS:
TEST RESULTS:

ACCEPTANCE CRITERIA:
- [x] ...
- [ ] ...

ANDROID CHECK:
KNOWN LIMITATIONS:
FOLLOW-UP REQUIRED:
```

---

## 4. What is deliberately postponed

Do not add these until the vertical slice is playable and fun:

- Reusable engine extraction or a second game project.
- Full job/class switching and advanced character build systems.
- Full world map, airship/vehicle travel, and many interconnected regions.
- Procedural maps or random encounter generation.
- Elaborate enemy AI and a large status-effect library.
- A universal event scripting language or visual quest editor.
- Shops, crafting, economy simulation, and complex item systems beyond immediate gameplay needs.
- Cloud saves, accounts, analytics, ads, multiplayer, or online services.
- AI API integration or autonomous in-game content generation.
- GitHub Actions and release automation beyond a simple local APK build.

Add a postponed feature only when it supports a specific game-design requirement and has a clear acceptance test.
