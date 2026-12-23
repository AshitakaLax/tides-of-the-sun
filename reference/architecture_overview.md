# Android JRPG — Architecture Overview

**Status:** Revised baseline for implementation  
**Target:** Android phones and tablets  
**Development:** Windows desktop + Claude Code  
**Engine:** Godot 4.8 Standard (pin the exact patch and matching export templates)  
**Language:** Typed GDScript only  
**Design reference:** 16-bit SNES-era JRPGs, especially the North American *Final Fantasy III* / *Final Fantasy VI* style

---

## 1. Product goal

Build one complete, offline, 2D JRPG for Android. Prove the essential gameplay before extracting reusable engine components or building content-authoring infrastructure.

The first playable version must demonstrate this loop:

**Explore → talk / investigate → enter a battle → win rewards → improve the party → advance the story → save and resume.**

The game should feel like a 16-bit JRPG, not like a generic game-engine demo. Prioritize responsive movement, readable menus, satisfying ATB combat, memorable characters, and a clear story over broad infrastructure.

### Explicit non-goals for the first playable version

Do not build these until the vertical slice proves they are needed:

- A separate reusable engine package or multiple game projects.
- A custom visual map editor or procedural world generator.
- A generic quest scripting language or complex event interpreter.
- Job/class switching, unless it is explicitly chosen as a core game mechanic.
- Networking, accounts, cloud saves, analytics, ads, or backend services.
- A database, Python runtime, external AI API, or runtime content download.
- Automated cloud builds or a large CI/CD platform.
- Multiple renderer paths or support for consoles.

The initial game may use fixed character identities and roles, with levels, stats, equipment, and learned abilities. A job system can be added later without blocking the core game.

---

## 2. Approved technology stack

| Area | Choice | Use |
|---|---|---|
| Engine | Godot 4.8 Standard | Game runtime, editor, Android export |
| Gameplay code | Typed GDScript | All game logic |
| Rendering | Compatibility renderer | 2D pixel art and broad Android GPU support |
| Maps | `TileMapLayer` + `TileSet` | Towns, interiors, routes, dungeons |
| Scenes | Godot scenes (`.tscn`) | World, characters, battles, menus |
| Static game data | Custom Godot Resources (`.tres`) | Characters, enemies, items, abilities, dialogue |
| Images | PNG | Tilesets, sprites, UI, effects |
| Audio | OGG / WAV | Music and sound effects |
| Save data | Versioned JSON in `user://` | Local save slots |
| Version control | Git | History, branches, rollback |
| AI implementation | Claude Code | Code, tests, resources, documentation |
| Android build | Godot Android export templates + Android SDK/JDK | Debug APK first; AAB only if publishing |

### Stack rules

1. Use the **Standard** Godot build, not the .NET build. Do not introduce C#; Godot documents Android C# support as experimental.
2. Pin the exact Godot 4.8 patch used by the project and use matching export templates. Do not casually upgrade the engine mid-feature.
3. Use the Compatibility renderer as the initial default. Revisit only if a measured limitation requires another renderer.
4. Use GDScript for game logic and Godot's built-in nodes, signals, resources, animation, audio, and input systems.
5. Do not add a plugin unless a specific delivered feature needs it. The first version does not require Dialogic or a third-party RPG framework.
6. The game must run offline. No server is required to play or save.
7. Python is not part of the runtime or required development stack. Add a small Python tool only later if a real asset-processing need appears.

---

## 3. Android-first design constraints

- Develop and run the editor on Windows. Export APKs and test them on physical Android devices throughout development.
- Use landscape orientation for the initial SNES-style presentation.
- Design around a 320×240 logical pixel-art canvas. Preserve pixel proportions; never stretch the image non-uniformly. Adapt the visible area and UI to modern phone aspect ratios.
- Use nearest-neighbor texture filtering and pixel-aligned movement/camera behavior.
- Provide large touch targets for movement, confirm, cancel, menu, and battle commands.
- Ensure touch controls do not cover dialogue text, party status, or battle choices.
- Keep all essential gameplay available without a network connection.
- Store saves in Godot's `user://` application data directory.
- Test the exported APK on a physical phone early; desktop success does not prove Android input, scaling, audio, or save behavior.

### Android build policy

The first milestone is a debug APK that installs and launches on a physical Android device. Use Godot's Android setup/export workflow. Add release signing, AAB packaging, Play Store setup, and automated cloud builds only when distribution is actually planned.

---

## 4. Minimal project structure

Keep the first game in one repository and one Godot project. Use folders to maintain boundaries without creating separate packages.

```text
jrpg-game/
├── CLAUDE.md
├── README.md
├── project.godot
├── export_presets.cfg              # Add when Android export is configured
├── docs/
│   ├── architecture_overview.md
│   └── implementation_task_specs.md
├── assets/
│   ├── sprites/
│   ├── tilesets/
│   ├── ui/
│   ├── music/
│   └── sfx/
├── data/
│   ├── characters/
│   ├── enemies/
│   ├── items/
│   ├── abilities/
│   └── dialogue/
├── scenes/
│   ├── main/
│   ├── world/
│   ├── battle/
│   └── ui/
├── scripts/
│   ├── core/
│   ├── world/
│   ├── party/
│   ├── battle/
│   ├── story/
│   ├── inventory/
│   └── ui/
└── tests/
    ├── unit/
    └── integration/
```

Do not add empty layers of folders or placeholder managers. Create a folder when its first real implementation is added.

---

## 5. Runtime architecture

Use ordinary Godot scenes, nodes, Resources, and signals. Do not create a service framework or global event bus.

### 5.1 Main scene

`Main.tscn` is the entry point. It loads the title screen or the active game scene.

### 5.2 Global state

Use at most one initial autoload: `GameSession`.

`GameSession` owns the current run's mutable state:

- Party member states.
- Inventory and equipment state.
- Story flags and simple objectives.
- Current map ID and spawn ID.
- Playtime and basic settings.

Keep battle-specific temporary state inside the battle scene/controller. Avoid storing duplicate copies of the same state in UI nodes.

### 5.3 Scene changes

Use a small `SceneRouter` only if more than one scene needs consistent transition and spawn handling. Otherwise use Godot's built-in scene change methods directly. Do not create a large scene-management framework.

### 5.4 Communication

- Use direct method calls for tightly related objects.
- Use Godot signals for one-to-many notifications such as `hp_changed`, `dialogue_finished`, `battle_finished`, and `quest_updated`.
- Do not add a custom EventBus unless concrete coupling problems appear.

---

## 6. Essential gameplay systems

### 6.1 World exploration

Use `TileMapLayer` nodes and `TileSet` resources. Each location is a normal Godot scene.

Required first-version behavior:

- Four-directional player movement.
- Collision with map geometry.
- Camera follow.
- Doors and map transitions with named spawn points.
- Interactable NPCs and objects.
- One town and one small dungeon for the vertical slice.

Do not build a full world map, procedural maps, or a custom editor in the first milestone.

### 6.2 Dialogue and story

Implement a small data-driven dialogue system sufficient for conversations, simple choices, and story progression.

Use simple story flags and objective counters for the first quest. Do not build a general-purpose quest scripting language, cutscene editor, or branching narrative engine at the start.

### 6.3 Party and progression

Target four active party members.

Each character needs:

- Stable ID and display name.
- Level and experience.
- HP / MP.
- Core combat statistics.
- Equipment slots.
- Learned abilities.

Use fixed character identities/roles in the initial version. Implement job switching only if it is confirmed as a core design requirement. This avoids building a large class system before the combat and progression loop is fun.

### 6.4 Inventory and equipment

First-version inventory needs:

- Consumables such as healing items.
- Weapons and armor.
- Equipment slots and basic compatibility rules.
- Item acquisition, removal, and use.
- Shop functionality only when the sample game needs it.

Do not implement crafting, item affixes, weight, durability, or a complex economy in the first version.

### 6.5 Battle system

Implement a classic side-view, menu-driven Active Time Battle system.

- Four party slots.
- One or more enemies.
- ATB gauges driven by character speed.
- Commands: Attack, Magic/Ability, Item, and Defend.
- Target selection.
- Physical and magical damage.
- HP / MP costs.
- Basic status effects only when required by the sample battle.
- Victory, defeat, XP, currency, and item rewards.

For touchscreen usability, start with a configurable **Wait** behavior: pause ATB progression while the player selects a command. Keep scheduling and damage calculations in scripts separate from battle UI and animation.

Do not implement dozens of status effects, elaborate enemy behavior trees, formations, summons, or multiplayer combat before the basic battle is working.

### 6.6 Save and load

Use a small, versioned JSON save format written under `user://`.

Persist only durable game state:

- Party member IDs, levels, XP, HP / MP, abilities, and equipment.
- Inventory quantities.
- Current map and spawn point.
- Story flags and objective progress.
- Relevant settings and playtime.

Use stable content IDs rather than serializing live scene trees or object references. Validate save data on load and write through a temporary file before replacing the target save where practical.

---

## 7. Data and content conventions

- Use custom Godot Resources (`.tres`) for authored definitions: character, enemy, item, ability, and dialogue data.
- Separate immutable definitions from mutable runtime state. A battle must not modify the shared enemy or item definition resource.
- Use stable snake_case IDs (for example, `iron_sword`, `forest_guardian`, `town_elder`).
- Reference content by ID, not by display name or fragile scene-node path.
- Keep balance formulas in one place; do not duplicate damage or progression formulas in UI code.
- Let Claude create resources directly. Do not build a separate content-generation service or AI API.
- Use original assets or assets with documented licenses. Do not copy or redistribute Final Fantasy sprites, music, maps, character designs, dialogue, or other copyrighted game assets.

---

## 8. Testing and quality

Use a small, repeatable test suite. Prefer tests for pure gameplay logic that can run without opening a scene.

Initial required tests:

- Experience and level-up calculations.
- Damage calculations and deterministic random variation.
- ATB readiness and command consumption.
- Inventory add/remove/use.
- Equipment compatibility and stat changes.
- Story flags and objective completion.
- Save/load round trip and invalid-save handling.

A lightweight GDScript test runner is sufficient initially. Add GUT or another test framework only if the custom runner becomes limiting and a release compatible with the pinned Godot version is available.

Every milestone must also pass:

```bash
godot --headless --editor --path . --quit
```

Run the game on desktop and install the exported debug APK on a physical Android device before calling Android support complete.

---

## 9. Definition of the first playable vertical slice

The first version is successful when a player can:

1. Launch the game on an Android phone.
2. Start a new game with a four-character party.
3. Walk around a small town using touch controls.
4. Speak to an NPC and receive a simple objective.
5. Enter a small dungeon.
6. Fight normal enemies using ATB combat.
7. Defeat one boss.
8. Receive experience and an item reward.
9. Equip or use an item and see the result in gameplay.
10. Complete the objective and return to town.
11. Save, close the app, reopen it, and continue from the saved state.

Only after this loop works should the project expand into a larger world, more characters, more abilities, a richer story, or optional job/class mechanics.

---

## 10. Official references

- Godot 4.8 stable release: https://godotengine.org/download/archive/4.8-stable/
- Android export: https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_android.html
- Renderer selection: https://docs.godotengine.org/en/stable/tutorials/rendering/renderers.html
- Godot system requirements: https://docs.godotengine.org/en/stable/about/system_requirements.html
- TileMap deprecation / TileMapLayer: https://docs.godotengine.org/en/stable/classes/class_tilemap.html
- GDScript and platform support: https://docs.godotengine.org/en/stable/about/list_of_features.html
