# Tides of the Sun-Key

**Read `BUILD_PROMPT.md` and `docs/PROGRESS.md` first.** The prompt says how to work and the
progress file says what comes next. Then read `docs/DECISIONS.md`, `git log --oneline -20`,
`git status` and any open pull request. Read only the design files the current milestone needs.

An offline 16-bit style JRPG for Android. Godot 4.8-stable Standard, typed GDScript, Compatibility
renderer. One milestone per session and per branch (`milestone-N-name`), ending in one pull request.

## Which source wins

1. `BUILD_PROMPT.md` on scope and process
2. `story/story_canon.md` on plot, flags, quests and endings
3. `story/characters/*.md` on the main characters, `portraits/` on how they look
4. `story/islands/**/*.md` on places and what is in them
5. `reference/architecture_overview.md` on code, as changed by section 3 of the prompt

A document beats a data file generated from it. `story/`, `portraits/` and `reference/` are
read-only. Log a real contradiction in `docs/DECISIONS.md` and put it in the milestone report.

## Commands

`godot` is the Godot 4.8-stable binary. Python needs `pip install -r tools/requirements.txt`.

```bash
godot --headless --path . --import                                      # must print no ERROR
godot --headless --path . --script res://tests/run_tests.gd             # all tests, nonzero on failure
godot --headless --path . --script res://tests/run_tests.gd -- --only=maps      # one suite
godot --headless --path . --script res://tests/run_tests.gd -- --dir=self_check # must fail
godot --headless --path . --script res://tests/run_tests.gd -- --only=battles --report  # simulator table
tools/shot.sh title 2400x1080 /tmp/title.png                            # screenshot (needs xvfb-run)

python tools/data/extract.py                                            # documents to content.json
godot --headless --path . --script res://tools/data/build_resources.gd  # content.json to data/
python tools/assets/make_manifest.py                                    # docs/ASSETS.csv
python tools/art/make_title.py                                          # one art tool; each make_*.py
```

All of these are repeatable: same input, same files. CI runs them and fails if git sees a change.

## Where things are

| path | what |
|---|---|
| `scripts/core/` | `Main` (screens and fades), `GameSession` (the only autoload), `Content` (look up design data by id), `Balance` (every formula), `Screenshot` |
| `scripts/party/`, `scripts/battle/` | Party, bag, levels; the battle as plain rules that return events |
| `scripts/data/` | Resource classes for the design data |
| `scripts/ui/`, `scripts/title/`, `scenes/` | Screens |
| `data/` | Generated `.tres` files. Never edit or add one by hand: the builder removes it |
| `text/` | Translation files. Player-facing text lives here, not in code |
| `assets/` | Made by `tools/art/` and `tools/audio/`. Listed in `docs/ASSETS.csv`, laid out as in `docs/ASSET_LAYOUT.md` |
| `tests/` | `unit`, `content`, `scenes`, and `self_check` (broken on purpose) |

## Ground rules

- **Screen:** base 320x240, tiles 16x16, nearest filter, landscape, integer scale. Height is always
  240; width is 426 at 16:9 and 533 at 20:9. Backgrounds cover 640x240. Anchor UI to edges and call
  `ScreenFit.fit()` for the safe area. A room smaller than the view gets a dark surround.
- **Input:** touch, keyboard and gamepad drive the same actions (`move_*`, `confirm`, `cancel`,
  `menu`, `pause`). Touch targets are at least 48dp: use `ScreenFit.current_touch_row()`. Android's
  back button sends `cancel`.
- **Saves:** versioned JSON in `user://saves`, three slots, an autosave and the b18 save. Write a
  temporary file, then replace. Every milestone loads the saves of earlier ones.
- **Data:** never retype a design number. Prose a script cannot parse becomes a hand-written
  resource that names its document. Maps are text grids in `tools/maps/`.
- **Flags:** the canon's own names. Set once, never unset.
- **Battle:** side-view ATB, wait mode by default, encounters visible on the map, retry after a loss.
- **Story:** section 3.4 of the canon is binding. Caelen is absent b21 to b26, Corin's look changes
  at b16, nobody guesses the shield's secret before b22, and the tone stays PG.
- **Art:** original, drawn by code in `tools/art/`, light from the top left, colored dark outlines,
  no blur, no mixed pixel sizes. Open every image and a real screenshot before calling it `final`.
- **Music:** composed as notes and rendered by `tools/audio/`. Nobody can hear it here, so ask the
  person to listen.
- Plain scenes, few abstractions, stable ids, definitions separate from runtime state.

## Limits

- Never commit a keystore, password or key path, make a replacement signing key, or publish a
  release or tag. `docs/android_build.md` has the person's steps.
- Never say something was heard, seen or tested on a phone when it was not. Never weaken or skip a
  test to make it pass.
- Ask the person only when a choice would change the approved story, cost money or cannot be undone.
  Note other decisions in `docs/DECISIONS.md`.
- Commit small working steps, and update `docs/PROGRESS.md` before a long one.
