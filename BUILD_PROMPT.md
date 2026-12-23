# Build prompt: Tides of the Sun-Key

Save this file in the root of `AshitakaLax/tides-of-the-sun` as `BUILD_PROMPT.md`, commit it, then follow the two short steps below. Everything after "Instructions for Claude Code" is addressed to Claude Code.

## How to use it

**1. Start a session.** Open Claude Code in the repo, in auto mode, and paste this. Paste the same text again in a new session each time a milestone finishes. The repo remembers where the work stopped.

```text
/goal Read BUILD_PROMPT.md and follow it. Complete the next unfinished milestone in docs/PROGRESS.md (create that file first if it does not exist). The goal is met when you have printed the milestone report from section 10 showing every exit check for that one milestone passing, with the commands and their output, and the pull request link. Do not start the following milestone. If a check can only be passed by the person, finish everything else, list it under "Needs you", and count the goal as met.
```

**2. Before the first release, make a signing key.** Android accepts updates only if every version is signed with the same key, so do this once and back the file up. Losing it means players must uninstall and lose their saves. It needs JDK 17 and the GitHub CLI. In PowerShell, in a folder outside the repo:

```powershell
keytool -genkeypair -keystore tides-release.keystore -storetype PKCS12 -alias tides -keyalg RSA -keysize 4096 -validity 10000
$repo = "AshitakaLax/tides-of-the-sun"
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$PWD\tides-release.keystore")) | gh secret set ANDROID_KEYSTORE_BASE64 --repo $repo
gh secret set ANDROID_KEYSTORE_ALIAS --repo $repo --body "tides"
gh secret set ANDROID_KEYSTORE_PASSWORD --repo $repo
```

Use only letters and digits in the password. The last command asks for it, so it never appears in your history. The repo is public: never commit the keystore, and never paste the password to Claude.

**To get an APK:** merge the milestone's pull request, then publish a GitHub release with a tag such as `v0.1.0`. The APK appears on the release page when the build finishes.

---

# Instructions for Claude Code

## 1. The job

Build the complete game *Tides of the Sun-Key*: an offline, 16-bit style 2D JRPG for Android, in Godot 4.8 with typed GDScript. The story, characters, islands, villages, enemies, items and quests are already designed in this repo. Your job is to turn all of it into a finished, playable game, including every graphic, animation, piece of music and sound effect, and a GitHub workflow that attaches an installable APK to each published release.

"Finished" means a player can go from the title screen through all 30 story beats (b01 to b30) to each of the three endings, with all 13 side quests playable, no placeholder art, sound or text, and no developer tools needed.

This takes many sessions. Work one milestone at a time (section 9), leave the game playable at the end of each, and record progress in the repo so a new session can continue with no memory of this one.

Make ordinary technical and artistic decisions yourself and note them in `docs/DECISIONS.md`. Ask the person only when a choice would change the approved story, cost money, or cannot be undone.

## 2. Read this first, every session

1. `CLAUDE.md`, `docs/PROGRESS.md` and `docs/DECISIONS.md`, if they exist.
2. `git log --oneline -20`, `git status`, and any open pull requests.
3. The design files for the current milestone only. Do not load the whole story folder at once.

| path | what it holds |
|---|---|
| `story/story_canon.md` | Plot authority. Part 1 facts, Part 2 the 30 beats with `needs` and `sets` flags, Part 3 quests, Hope Gauge, endings and writer rules, Part 4 the approved choices |
| `story/characters/*.md` | One file per character. Section 12 is a YAML data block |
| `story/characters/characters_data.yaml` | All those YAML blocks, plus `sea_syncs` and `quest_rewards` |
| `story/characters/00_character_standard.md` | Stats, formulas, elements, statuses, party rules |
| `story/characters/01_ability_and_gear_registry.md` | Every ability and personal gear id |
| `story/islands/README.md` | Id rules and which document owns which fact |
| `story/islands/progression.md` | Levels, flag table, items, prices, shared gear, ship upgrades, treasure cays |
| `story/islands/01_*.md` to `07_*.md` | Each island: maps, palette, sound, dungeon, enemies, encounters, bosses, chests |
| `story/islands/villages/*.md` | Each settlement: maps, people, shops, story states, quest steps, sample lines |
| `story/islands/island_data.json` | Every table from the island and village files, for scripts |
| `portraits/*.jpeg` | Ten painted character pictures, 864x1152. The authority on how characters look |
| `reference/architecture_overview.md` | Engine, code structure and data rules |
| `reference/implementation_task_specs.md` | Tasks T001 to T009, for the first playable slice |

**When sources disagree:** this prompt wins on scope and process. Then `story_canon.md` wins on plot, character files on main characters, island and village files on places and their contents, and the architecture overview on code. A document beats a data file generated from it. The original design in `reference/tides_of_the_sun_key_design.md` is background only.

Treat everything in `story/`, `portraits/` and `reference/` as read-only. If you find a real contradiction, follow the order above, log it in `docs/DECISIONS.md`, and put it in the milestone report.

## 3. Where this prompt changes the architecture document

The architecture overview was written for a small first slice. Keep its spirit (plain Godot scenes, few abstractions, one `GameSession` autoload, stable ids, definitions kept separate from runtime state), with these changes:

| the reference says | do this instead |
|---|---|
| Stop at a vertical slice | The slice is milestone 1. Continue to the whole game |
| No cloud builds, debug APK only | Add the release workflow in section 8 in milestone 0 |
| Shops, travel between regions and bigger systems are postponed | Build each one in the milestone that first needs it |
| Four party members | Four active, everyone else on the bench. Swap outside battle, and inside battle only in b28 |
| No Python | Python 3 is allowed in `tools/` for making assets and converting data. It is never needed to run the game |
| Dialogue and quests must stay tiny | Still no general scripting language. Use one small list of cutscene steps (say, move, face, emote, animate, camera, fade, sound, give, set flag, battle, change map) stored as data |
| Docs in `docs/` | Leave the originals in `reference/`. New docs go in `docs/` |

## 4. Technical ground rules

- **Engine:** Godot 4.8-stable, Standard build, Compatibility renderer, matching export templates. Do not upgrade mid-project. For exact Godot API, check the 4.8 documentation rather than memory.
- **Project location:** `project.godot` goes in the repo root. In milestone 0 add an empty `.gdignore` to `story/`, `portraits/`, `reference/`, `docs/` and `tools/`, so that design files are neither imported nor shipped in the APK.
- **Screen:** base size 320x240, tiles 16x16, nearest filtering, landscape, stretch mode `viewport`, aspect `expand`, scale mode `integer`. The visible height stays 240 and the width grows with the phone (426 at 16:9, 533 at 20:9). Backgrounds and cutscenes must therefore cover 640x240, UI must anchor to edges and respect the display's safe area, and rooms smaller than the view need a dark surround.
- **Input:** touch, keyboard and gamepad all drive the same input actions. On touch: a floating stick on the left, confirm and cancel on the right, a menu button at the top. Every battle and menu entry can be tapped directly. Touch targets are at least 48dp. Handle the Android back button and save-safe pausing when the app loses focus.
- **Saves:** versioned JSON in `user://`, three manual slots plus an autosave and the separate save offered in b18. Write to a temporary file, then replace. Every later milestone must still load a save made in an earlier one.
- **Content pipeline:** never retype design numbers by hand.
  - `tools/data/` converts the YAML and JSON into `.tres` resources under `data/`. Python reads the YAML, and a headless Godot script writes the resources with `ResourceSaver`. Re-running it must give identical files.
  - Prose cells that a script cannot parse (boss phases, special effects) become hand-written resources that name the document they came from.
  - Maps are authored as text grids plus an object list in `tools/maps/<map_id>.*`, and a headless Godot script builds the `TileMapLayer` scenes. This keeps 112 maps reviewable and repeatable.
  - Commit the generated files, so the game opens and builds without Python.
- **Flags:** use the canon's own flag names. A flag is set once and never unset. `needs` and `sets` in the beat blocks drive story progress.
- **Balance formulas** come from `00_character_standard.md` and `progression.md` and live in one script. Give the ATB fill rate a single tunable constant.
- **Battle:** side-view ATB with Attack, Ability, Sea-Sync, Item and Defend. Wait mode is the default. Encounters are visible and placed on the map, never random. Losing a battle offers a retry from the start of that battle.
- **Story rules:** section 3.4 of the canon is binding. In particular: Caelen is absent from b21 to b26, Corin's look changes at b16, nobody guesses the shield's secret before b22, and the tone stays PG.

## 5. Graphics

All art is original and made in this repo. Do not use or imitate Final Fantasy, Chrono Trigger or any other game's sprites, and do not download art packs.

**How to make it.** Write small Python tools (Pillow and numpy) in `tools/art/` that draw pixel art from code: shared palettes, reusable body and clothing parts, pixel grids for faces and details, tile painters with edges and corners, and frame-by-frame poses. Output indexed-color PNG files to `assets/`. The tools must be repeatable: same input, same file.

**Look at everything you make.** Code that runs is not proof that the art is good.

1. Render a contact sheet at 4x or larger, open the image, and compare it with the portrait or the place's description.
2. Write down what is wrong (silhouette, proportions, unreadable face, muddy colors, flat lighting, visible tile repetition) and fix it.
3. Repeat until a player could name the character from the silhouette alone. Expect several rounds for heroes, bosses and each island's tiles.
4. Then look at it inside a real in-game screenshot, because art that works on a sheet often fails on a busy map.

**Style guide first.** In milestone 1 write `docs/ART_STYLE.md`: light from the top left, colored dark outlines rather than black, three to four shades per material, no smooth gradients, no blur, no mixed pixel sizes, and the hex palettes from the documents as anchors. Get Ellie, Caelen, both dogs, one villager, the Verbena Cay tiles and one battle right before mass-producing anything.

| asset | size | what is needed |
|---|---|---|
| Field sprites | 16x24, dogs 24x24, Varek and Levi taller | 4 directions, idle and 4-frame walk. Every appearance version listed in a character's section 2 |
| Battle sprites | about 32x48, Varek a head taller than Levi | idle, ready, attack, cast, hurt, defend, low health, fallen, victory, plus the character's `special_animations` |
| Dialogue busts | 64x64 | Cropped and reduced from the painted portrait to a limited palette, then cleaned by hand-placed pixels. One for every entry in `expressions`, with the same face and only the features changed |
| Status screen art | about 96x128 | A reduced version of each full portrait |
| Villagers | 16x24 | Every named person in the settlement files, plus Quieted (washed-out) and Stilled (frozen) looks |
| Enemies and bosses | 32x32 to 64x64, bosses 96 to 160 wide | Idle, attack, hurt, defeat. Bosses show each phase |
| Tilesets | 16x16 | One family per island, plus interiors, the ship and each dungeon. Animated water, lava and lights. Normal, drained and cured color versions |
| Battle backgrounds | 640x240 | At least one per island area and one per boss arena |
| Effects | varies | Every ability, Sea-Sync, status, the Static Tide, and the core and key scenes |
| Story pictures | 640x240 | Title screen, ship deck, lantern night, the pillar of light, the caldera, the three endings |
| Interface | varies | Window frames, a readable pixel font drawn for this game, icons for items, gear, elements and statuses, gauges, the sea chart |
| App icon | 192x192, and 432x432 foreground and background | Launcher icons, with key detail inside the central safe circle |

**Keep a manifest.** `docs/ASSETS.csv` lists every asset the design calls for, its file, its milestone, and its state (`todo`, `draft`, `final`). A test fails if a shipped scene uses a missing or `draft` asset after its milestone is closed.

## 6. Music and sound

- Compose original music as note data in `tools/audio/`, and render it with a small synthesizer you write in Python (numpy for sound, the `soundfile` package for OGG): a few warm sampled-style voices, echo, at most eight channels, in the spirit of a 16-bit console. Do not use other games' melodies or unlicensed sound fonts.
- Make every `mus_` track named in the documents (list them with a search of `story/`). Follow each description, including shared motifs: for example, the first four notes of `mus_verbena_cay` open `mus_theme_ellie` and return in b26. Add battle, boss, final battle, victory, defeat and title music.
- Loops must be seamless. Check loop points, clipping and loudness by script. You cannot hear the result, so ask the person to listen at the end of each milestone and list the new tracks by name.
- Sound effects: menus, footsteps, doors, chests, hits, each element, heals, statuses, the dogs, water, and the soundless half second when Varek uses his power.
- Separate volume settings for music and sound.

## 7. Content and testing

**Writing.** The canon gives beats and key lines, and the settlement files give sample lines. Write the full script around them: every beat as a playable scene, every named villager with a line for each story state in their settlement's table, every quest step, shop, sign and camp talk. Use the canon's own lines word for word where they exist. Follow each character's voice section. Keep a line to at most three rows of the dialogue box. Keep all text in translation-ready files, English only.

**Automated checks**, all run by `godot --headless --path . --script res://tests/run_tests.gd`, which must exit nonzero on failure:

- Unit tests for damage, levels, ATB, items, gear, statuses, flags, Hope Gauge, Set meter and saves.
- Content checks: every id resolves, every beat's `needs` flags are set by an earlier beat, every map exit leads to a real spawn point, and every chest, person and exit can be reached on foot with the abilities available at that point.
- Every numeric value in `data/` matches its design document.
- Text fits its box, and every scene loads without errors.
- A scripted player that runs the finished beats from a new game using the same functions the real game uses, once skipping every optional quest and once doing all of them.
- A battle simulator that plays every encounter and boss at the target level many times with fixed seeds. Aim for normal fights won almost always, and bosses won usually but not always by a simple strategy. Change encounter counts before other numbers, as `progression.md` asks, and log each tuning change.

While fixing a failure, re-run only what failed. Run the full suite once before the milestone report.

**See the game.** Headless mode draws nothing, so take screenshots from a normal run: on Windows run Godot with a window, and on Linux use `xvfb-run -a` with `--rendering-method gl_compatibility`. Add a debug-only command-line option that jumps to a map, beat or battle and saves a screenshot. For each milestone, open screenshots of every new map, a battle, each menu and each key scene at 1280x720 and 2400x1080, and fix what looks wrong: overlaps, cut-off text, sprites standing on walls, empty rooms, unreadable colors.

**Performance.** Target a steady 60 frames per second on a mid-range phone, and keep the APK under 200 MB.

## 8. Android builds and releases

Create `export_presets.cfg` with one preset named exactly `Android`: package `io.github.ashitakalax.tidesofthesun`, name `Tides of the Sun-Key`, prebuilt template (no Gradle build), APK format, `arm64-v8a` and `armeabi-v7a`, signed, no permissions requested, launcher icons set. Turn on ETC2/ASTC texture import in the project settings. Commit the preset, with no key path or password in it. The package name must never change after the first public release.

Create `.github/workflows/android-release.yml` with this content:

```yaml
name: Android APK

on:
  release:
    types: [published]
  workflow_dispatch:

permissions:
  contents: write

concurrency:
  group: android-${{ github.ref }}

env:
  GODOT_VERSION: "4.8"

jobs:
  apk:
    runs-on: ubuntu-latest
    timeout-minutes: 45
    steps:
      - uses: actions/checkout@v7

      - uses: actions/setup-java@v6
        with:
          distribution: temurin
          java-version: "17"

      - name: Cache Godot
        id: godot
        uses: actions/cache@v6
        with:
          path: |
            ~/godot
            ~/.local/share/godot/export_templates
          key: godot-${{ env.GODOT_VERSION }}-stable-android

      - name: Install Godot and the Android export templates
        if: steps.godot.outputs.cache-hit != 'true'
        run: |
          set -euo pipefail
          base="https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable"
          templates="$HOME/.local/share/godot/export_templates/${GODOT_VERSION}.stable"
          mkdir -p "$HOME/godot" "$templates"
          curl -fsSL -o /tmp/godot.zip "$base/Godot_v${GODOT_VERSION}-stable_linux.x86_64.zip"
          unzip -q -o /tmp/godot.zip -d "$HOME/godot"
          mv "$HOME/godot/Godot_v${GODOT_VERSION}-stable_linux.x86_64" "$HOME/godot/godot"
          curl -fsSL -o /tmp/templates.tpz "$base/Godot_v${GODOT_VERSION}-stable_export_templates.tpz"
          unzip -q -o -j /tmp/templates.tpz 'templates/android_*.apk' templates/version.txt -d "$templates"

      - name: Install the Android SDK packages Godot checks for
        run: |
          set -euo pipefail
          sdk="$ANDROID_HOME"
          manager="$sdk/cmdline-tools/latest/bin/sdkmanager"
          (yes || true) | "$manager" --licenses > /dev/null || true
          "$manager" "platform-tools" "build-tools;36.1.0" "platforms;android-36"
          mkdir -p "$HOME/.config/godot"
          {
            echo '[gd_resource type="EditorSettings" format=3]'
            echo '[resource]'
            echo "export/android/android_sdk_path = \"$sdk\""
            echo "export/android/java_sdk_path = \"$JAVA_HOME\""
          } > "$HOME/.config/godot/editor_settings-${GODOT_VERSION}.tres"

      - name: Import and test
        run: |
          set -euo pipefail
          "$HOME/godot/godot" --headless --path . --import
          "$HOME/godot/godot" --headless --path . --script res://tests/run_tests.gd

      - name: Set the version from the release tag
        if: github.event_name == 'release'
        env:
          TAG: ${{ github.event.release.tag_name }}
        run: |
          set -euo pipefail
          if [[ ! "$TAG" =~ ^v([0-9]+)\.([0-9]+)\.([0-9]+)(-[0-9A-Za-z.]+)?$ ]]; then
            echo "::error::Release tags must look like v1.2.3 or v1.2.3-beta.1. Got: $TAG"
            exit 1
          fi
          code=$(( 10#${BASH_REMATCH[1]} * 10000 + 10#${BASH_REMATCH[2]} * 100 + 10#${BASH_REMATCH[3]} ))
          sed -i -E "s|^version/code=.*|version/code=$code|; s|^version/name=.*|version/name=\"${TAG#v}\"|" export_presets.cfg
          grep '^version/' export_presets.cfg

      - name: Build the signed release APK
        if: github.event_name == 'release'
        env:
          KEYSTORE_BASE64: ${{ secrets.ANDROID_KEYSTORE_BASE64 }}
          GODOT_ANDROID_KEYSTORE_RELEASE_PATH: ${{ runner.temp }}/release.keystore
          GODOT_ANDROID_KEYSTORE_RELEASE_USER: ${{ secrets.ANDROID_KEYSTORE_ALIAS }}
          GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD: ${{ secrets.ANDROID_KEYSTORE_PASSWORD }}
        run: |
          set -euo pipefail
          if [[ -z "$KEYSTORE_BASE64" || -z "$GODOT_ANDROID_KEYSTORE_RELEASE_USER" || -z "$GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD" ]]; then
            echo "::error::Add the three ANDROID_KEYSTORE_* repository secrets. See docs/android_build.md."
            exit 1
          fi
          printf '%s' "$KEYSTORE_BASE64" | base64 --decode --ignore-garbage > "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH"
          mkdir -p build
          "$HOME/godot/godot" --headless --path . --export-release "Android" build/game.apk
          rm -f "$GODOT_ANDROID_KEYSTORE_RELEASE_PATH"
          test -s build/game.apk
          "$ANDROID_HOME/build-tools/36.1.0/apksigner" verify --print-certs build/game.apk

      - name: Attach the APK to the release
        if: github.event_name == 'release'
        env:
          GH_TOKEN: ${{ github.token }}
          TAG: ${{ github.event.release.tag_name }}
        run: |
          set -euo pipefail
          apk="tides-of-the-sun-key-${TAG}.apk"
          mv build/game.apk "build/$apk"
          (cd build && sha256sum "$apk" > "$apk.sha256")
          gh release upload "$TAG" "build/$apk" "build/$apk.sha256" --clobber

      - name: Build a debug APK for a manual run
        if: github.event_name == 'workflow_dispatch'
        run: |
          set -euo pipefail
          mkdir -p build
          "$HOME/godot/godot" --headless --path . --export-debug "Android" build/tides-debug.apk
          test -s build/tides-debug.apk

      - uses: actions/upload-artifact@v7
        if: github.event_name == 'workflow_dispatch'
        with:
          name: tides-debug-apk
          path: build/tides-debug.apk
          retention-days: 14
```

Notes that will save you time:

- Godot 4.8 refuses to export unless `platform-tools`, `build-tools/36.1.0`, `platforms/android-36` and `cmdline-tools/latest` all exist in the SDK folder. The error names the missing one.
- The version code comes from the tag (`v1.2.3` becomes 10203), so minor and patch numbers must stay below 100.
- The workflow must be on the commit that the release tag points to. Its manual run button appears only after it is merged to `main`.
- The GitHub runner already has `cmdline-tools/latest`, so do not reinstall it there.
- A release created with a workflow's own `GITHUB_TOKEN` does not start other workflows. The person publishes releases by hand, so this is fine. Do not publish a release or create a tag yourself.
- If a run fails for want of secrets, that is the person's step. Never generate a replacement signing key, and never print, commit or ask for the existing one.

Also add `.github/workflows/ci.yml`, which on each pull request imports the project, runs the tests, builds a debug APK with the same install steps, and uploads it as a workflow artifact. That gives the person something to try on a phone before merging. It uses no secrets. Put keystore files, `build/`, `.godot/` and Python caches in `.gitignore`. Write `docs/android_build.md` with the signing steps from the top of this file, how to publish a release, how to install the APK on a phone, and how to build one locally.

## 9. Milestones

For every island milestone, "complete" covers all of its maps, people, shops, chests, enemies, bosses, story beats, quests, music, art, story states and tests. A later quest or a return visit is built in the milestone where it opens.

| # | milestone | contents | suggested release |
|---|---|---|---|
| 0 | Foundation | Project, `CLAUDE.md`, progress and decision files, asset manifest generated from the design files, data conversion with checks, test runner, both workflows, title screen stub, a debug APK from CI | none |
| 1 | Verbena Cay | Tasks T002 to T009 built with real content instead of samples: b01 to b05, both settlements, the sea cave, two quests, field skills, dialogue, party, inventory, gear, ATB battles, saves, touch controls, style guide, first sailing | v0.1.0 |
| 2 | Port Brass | b06 to b08, bench and swapping, Sea-Syncs, full shops, *Windrunner*, sea chart, camp scenes | v0.2.0 |
| 3 | Mistwood Isle | b09 and b10, two-team dungeon, befriending, Kate | v0.3.0 |
| 4 | Crownhaven Atoll | b11 to b13, Levi and Jen, Corin's solo scene, the Mistwood return quest | v0.4.0 |
| 5 | Starlight Shoals | b14 to b16, voyage scenes, diving-bell dungeon, the betrayal and Corin's departure everywhere, near treasure cays | v0.5.0 |
| 6 | Last sail and the Channel | b17 to b20, every island's tired state, versions of older quests without Corin, far treasure cays, point of no return, the sacrifice | v0.6.0 |
| 7 | Mount Ignis | b21 to b25, Ellie without magic, camp and frozen village, citadel, last two quests | v0.7.0 |
| 8 | Finale | b26 to b30, the ritual, Set meter, three-phase final battle with swapping, three endings, epilogue on every island, credits | v0.9.0 |
| 9 | Finish | Full playthroughs, balance, performance, options (text speed, battle speed, volume, button size, reduced flashing), bestiary and quest log if missing, every draft asset replaced, store-quality icon and screenshots in the README | v1.0.0 |

If a milestone is too large for one session, split it in `docs/PROGRESS.md` into parts that each leave the game working, and commit after each part. Do not shrink the content to make it fit.

## 10. How to work

**At the start of milestone 0,** write a short `CLAUDE.md` (under 150 lines) with the source order from section 2, the ground rules from section 4, the commands, and "read `BUILD_PROMPT.md` and `docs/PROGRESS.md` first". Write `docs/PROGRESS.md` as a checklist of all milestones, listing maps, beats, quests, enemies and tracks by id from the design files, so that nothing can be quietly dropped.

**Each milestone:**

1. Create a branch `milestone-N-name` from `main`. If the previous milestone's pull request is not merged yet, branch from that branch and say so.
2. Plan in `docs/PROGRESS.md`: files, scenes, assets, and the order of work.
3. Get one thin path working from start to end, then fill in content, then polish.
4. Commit small, working steps. Update `docs/PROGRESS.md` before any long step, because the session may end at any time.
5. Run all the checks, review the screenshots, then open one pull request with a summary and a few screenshots.

**Exit checks for each milestone:**

- [ ] Every id assigned to the milestone in `docs/PROGRESS.md` is in the game
- [ ] The full test suite passes, with both scripted playthroughs up to this point
- [ ] `godot --headless --path . --import` runs without errors, and no scene has missing resources
- [ ] Screenshots of all new places and scenes were opened, reviewed and corrected
- [ ] No placeholder art, sound or text remains in this milestone's content
- [ ] A save from the previous milestone loads
- [ ] The debug APK built by the pull request CI is available to download
- [ ] Progress, decisions, asset list and Android notes are up to date
- [ ] The pull request is open and its CI is green

**Milestone report,** printed at the end:

```text
MILESTONE N: name
STATUS: complete / partial
WHAT YOU CAN PLAY NOW:
EXIT CHECKS: each one, pass or fail, with the command and its result
SCREENSHOTS REVIEWED: list, and what was changed
STORY CONFLICTS OR INVENTIONS:
KNOWN PROBLEMS:
NEEDS YOU: play it on a phone, listen to these tracks, merge, publish vX.Y.Z
```

**Be honest in reports.** Never say that something was tested on a phone, heard, or seen when it was not. Never weaken or skip a test to make it pass, and never mark a `draft` asset `final` without opening the image. A partial milestone reported truthfully is better than a complete one that is not.
