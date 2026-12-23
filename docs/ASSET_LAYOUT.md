# Asset layout

How the pictures and sounds are laid out, so that art tools, audio tools and game code can be
written apart. File names and sizes of single assets are in `docs/ASSETS.csv`.

## Sprites

PNG with a transparent background. Frames sit in a grid without gaps. Unused frames at the end of a
row are empty, and the game counts the filled ones.

| kind | frame | columns | rows, top to bottom |
|---|---|---|---|
| `field_*` of the cast | from the list | idle, walk 1 to 4 | down, left, right, up |
| `npc_sprite_*` | 16x24 | idle, walk 1 to 4 | down, left, right, up in normal color, then the same four Quieted, then Stilled |
| `battle_*` of the cast | from the list | up to 4 frames | idle, ready, attack, cast, hurt, defend, low health, fallen, victory |
| `anim_*` | same as the battle sprite | up to 6 frames | one row per animation, in the order the list names them |
| `battle_en_*`, bosses | one size per file | up to 4 frames | idle, attack, hurt, defeat, and for a boss the same four again for each later phase |
| `field_en_*`, `prop_*` | one size per file | up to 4 frames | idle, then any other states the list names |
| `fx_*` | 64x64, or 640x240 for a whole screen | up to 8 frames | one |

- The party stands on the right and faces left. Enemies stand on the left and face right.
- Feet rest on the bottom row of the frame, in the middle. A frame never moves the feet by itself.
- When a file has frames of an unlisted size, a `.json` beside it says `{"frame": [w, h]}`.

## Tiles

One PNG per tile family, 16 columns of 16x16 tiles, with a `.json` beside it:

```json
{"tiles": {"sand": {"at": [0, 0]}, "water": {"at": [0, 4], "frames": 4, "solid": true}},
 "edges": {"sand/water": [0, 2]}}
```

- `at` is column and row. Animated frames follow to the right. `solid` stops walking, and `over`
  draws above people (treetops, roofs, arches).
- `edges` points to a block of 47 tiles, the usual blob set, for one ground meeting another.
- Only the healthy colors are drawn. The game drains color with one shader, so that grey can creep
  in and color can spread out from the cave.

## Pictures

Battle backgrounds and story pictures are 640x240. The middle 320 pixels must make sense alone,
because a narrow screen shows only those. In a battle background the ground starts at y = 120.

## Sound

- OGG Vorbis, 44100 Hz; music in stereo, effects in mono.
- Music loops from the end of the file to `loop_start`, in seconds, written in
  `assets/music/loops.json` as `{"mus_title": 3.2}`. A track that plays once is not in that file.
- Peaks stay below -1 dBFS. Music sits near -16 LUFS, effects near -14 LUFS.
