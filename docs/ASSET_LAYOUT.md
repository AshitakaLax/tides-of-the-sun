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
| `special*` of the cast | field size plus 8 each way: 24x32, dogs 32x32 | up to 6 frames | one row per animation, named in the `.json` beside it |
| `battle_en_*`, bosses | one size per file | up to 4 frames | idle, attack, hurt, defeat, and for a boss the same four again for each later phase |
| `field_en_*`, `prop_*` | one size per file | up to 4 frames | idle, then any other states the list names |
| `fx_*` | 64x64, or 640x240 for a whole screen | up to 8 frames | one |

- The party stands on the right and faces left. Enemies stand on the left and face right.
- Feet rest on the bottom row of the frame, in the middle. A frame never moves the feet by itself.
- When a file has frames of an unlisted size, a `.json` beside it says `{"frame": [w, h]}`. It may
  also name its rows: `"states": ["idle", "swim"]`. `scripts/core/sheet_info.gd` reads it.
- Two people who are always together, and the goat, have wider frames: see `WIDE_PEOPLE` in
  `tools/assets/make_manifest.py`.

## Interface

| file | size | what is where |
|---|---|---|
| `window`, `button*` | 24x24, 16x16 | nine-patches |
| `dialogue_window` | 72x24 | three nine-patches of 24x24: the box, the frame of the face, the name tab |
| `save_slot` | 48x24 | two nine-patches of 24x24: plain, chosen |
| `battle_gauges` | 48x30 | rows of 5: empty bar, HP, low HP, MP, ATB filling, ATB full |
| `battle_shadow` | 96x24 | rows of 8: small, medium and large fighters |
| `hope_gauge` | 128x24 | rows of 12: empty, full |
| `emotes` | 144x16 | surprise, question, dots, heart, sweat, note, anger, sleep, and the mark over things to look at |
| `touch_stick` | 128x64 | base, thumb |
| `touch_buttons` | 96x32 | confirm, cancel, menu |

## Tiles

One PNG per tile family, 16 columns of 16x16 tiles, with a `.json` beside it:

```json
{"tiles": {"sand": {"at": [0, 0], "count": 4}, "deep": {"at": [0, 1], "frames": 4}},
 "edges": {"sand/shallow": {"at": [0, 2]}, "shallow/deep": {"at": [0, 5], "frames": 4}},
 "objects": {"palm": {"at": [0, 20], "size": [3, 4], "frames": 2},
             "moss": {"at": [6, 20], "size": [1, 1], "frames": 2, "states": ["dark", "lit"]}}}
```

- `at` is column and row. `count` tiles to the right are variants of the same ground, picked by
  position. `frames` are animation frames: whole tiles to the right for a tile, whole blocks below
  one another for edges, whole objects to the right for an object. Up to 4, a quarter second each.
- **Ground names** are the ones in `scripts/world/map_text.gd`. What is solid is decided there.
- **Edges** `"a/b"`: ground `a` drawn lying on ground `b`, 47 tiles in reading order, three rows of
  16 with the last place empty. Bits say which neighbors are also `a`: north 1, north-east 2, east 4,
  south-east 8, south 16, south-west 32, west 64, north-west 128. A corner bit counts only when both
  sides next to it are set. The 47 values that can happen, sorted from 0 to 255, are the 47 tiles.
- **Objects** are anything that stands on the ground: trees, houses, furniture. The bottom row
  touches the ground, and people walk behind the rest. `states` are rows of the object below one
  another, in that order. `size` is in tiles.
- `"glow": true` on an object: neither night nor the Static dims it. For neon, lit windows and lamps
  only, drawn as an object of its own over the dark sign or lamp it belongs to.
- Only the healthy colors are drawn. The game drains color with one shader, so that grey can creep
  in and color can spread out from the cave.

| family | ground names |
|---|---|
| `brass_quay` | deep, pier, cobble, paving, terrace, stairs, grass |
| `port_brass` | the ten of `verbena_cay` |
| `port_brass_interior` | floor, rug, ladder, stairs, grating, pit, and the looks below |
| `undertow_clockworks` | grating, brick_wall, canal, canal_low, canal_high, canal_rim, pit, ladder, stairs, pool |
| `windrunner` | deck, hull, deep, floor, wall, ladder |
| `mistwood_isle` | deep, shallow, sand (black), grass, road, paving (old mossy slabs), pier (rope bridges and planks), cliff, cliff_top, stairs, thicket, pit (depth full of mist) |
| `fernhollow` | grass, road, paving, pier (walks between the trees), cliff, cliff_top, stairs, ladder, thicket, deep, shallow |
| `high_ceiba` | grass, road, cobble, paving, terrace, stairs, thicket, pit (the cloud below the ridge), deep, shallow, canal, canal_rim |
| `temple_of_two_hands` | paving, trap_tile, grass, wall, stairs, ladder, deep, shallow, pit, pool, thicket, cliff, cliff_top |
| `mistwood_isle_interior` | floor, rug, wall, ladder, stairs, paving, terrace, deck, brick_wall: looks of rooms, see below |
| `crownhaven_atoll` | deep, shallow, sand, grass, paving (the Causeway's white stone), pier (wading planks), cliff (reef rock), cliff_top, stairs, thicket, pit (between the arches of the bridge), canal_rim (its parapet) |
| `kingsreach` | deep, shallow, grass, road, cobble, paving, terrace (the walls of the four terraces), stairs, pier, thicket (hedges and bougainvillea) |
| `glasswater` | deep, shallow, paving (white walkways), floor (glass, lit from below at night), pier (covered walks), stairs, terrace, grass |
| `causeway_vault` | floor, paving, grating, wall, stairs, ladder, pit, deep (lagoon behind windows), pool, rug |
| `crownhaven_atoll_interior` | floor, paving, cobble, rug, stairs, wall, terrace, brick_wall: looks of rooms, see below |
| `starlight_shoals` | deep (the edge of the lagoon), shallow (the mirror of the Star Flats), sand, pier (driftwood planks and tower platforms), ladder, stairs, cliff (coral rock), cliff_top, pit (open sky or water far below a tower), cave_floor, cave_wall, pool (the grotto) |
| `driftlight` | deep, shallow, sand, pier (rafts), floor (swept rafts of the ring), grass (raft gardens), stairs, ladder |
| `skein` | deep, shallow, pier (platforms), grating (rope nets one can walk on), ladder, pit (the drop to the sea far below) |
| `prism_deep` | sand, cave_floor (coral terraces), paving and floor (Tidewright stone), grating, cliff, cliff_top, cave_wall, wall, stairs, ladder, pit (the shaft), deep (the sea behind glass), pool |
| `starlight_shoals_interior` | floor, paving, rug, deck, stairs, ladder, wall, terrace, brick_wall: looks of rooms, see below |
| `treasure_cays` | deep, shallow, sand, grass, cliff, cliff_top, stairs, pier |
| `glasswater_interior` | floor, paving, grating, rug, stairs, wall, terrace, brick_wall, pit: looks of rooms, see below |

- In `crownhaven_atoll_interior`: `wall` is honey stone with blue banners (throne room, museum), `terrace` the
  papered walls people live between, `brick_wall` whitewash over old ship's timber (the inn); `paving` is
  marble, `floor` parquet, `cobble` flagstones.
- In `glasswater_interior`: `wall` is green glass between brass ribs, `terrace` white panels full of chalk,
  `brick_wall` the iron of the test vault; `floor` is pale wood, `paving` white tiles, `grating` the vault's.
- In `starlight_shoals_interior`: `wall` is painted planks under a sail (the Easy Mooring, the Tide Market), `terrace`
  the paper and names of the Lantern House, `brick_wall` tarred timber with pulleys (the Riggers' Loft); `floor` is
  driftwood, `deck` rope-bound planks, `paving` shell inlay.
- All families of the Shoals use the same ramps of `palette.py` (`STARLIGHT`), so that nobody sees a border.
- The four families of Crownhaven outdoors and in the vault use the same ramps of `palette.py` (`CROWNHAVEN`).
- In `mistwood_isle_interior`: `wall` is woven reed over posts, `terrace` the carved stone of High Ceiba,
  `brick_wall` the inside of a living tree; `floor` is split bamboo, `paving` worn stone, `deck` tree wood.
- The four outdoor families of Mistwood use the same ramps of `palette.py` (`MISTWOOD`), so that a player
  walks from one to the next without seeing a border.
- In `port_brass_interior` a ground name means one look of a room. Walls: `wall` coral plaster, `terrace`
  cream, `cliff` mint, `brick_wall` the bare tower, `cave_wall` the inside of a hull. Floors: `floor`
  parquet, `paving` glazed tiles, `cobble` flagstones, `deck` old ship's boards.
- `gullrest` has objects only and stands on the ground of `port_brass`; so has `crownhaven_causeway`, on that
  of `crownhaven_atoll`.
- A map may name several families. The first gives the ground, and objects come from the first family
  that has them, then from `props/`.
- `terrace` and `brick_wall` are walls like `cliff` and `wall`: a face of two tiles under a top.
- `canal_low` is the wet bed of the canal, on which people walk. `canal_high` is water up to the rim.
  In both, bridges, floats and doors that depend on the water are objects with `if=dial:canal_water=N`.

## Things that move or have parts

Each has a `.json` with `frame` and, where it has more than one row, `states`. On a map every column of a row
is shown in turn, so a row with fewer pictures than the sheet has columns repeats them.

| file | frame | rows |
|---|---|---|
| `props/gear_wheel` | 112x112 | The arm points down, left, up, right. Four columns: that side, and 1, 2 and 3 quarters of the way to the next side clockwise. Walkable are the hub, tiles (2,2) to (4,4), and an arm three tiles wide from the hub to the edge; the rest is open iron over a pit |
| `props/note_birds` | 16x16 | one, two, three; then flying one, two, three |
| `props/pub_crab` | 32x24 | idle, snap, fed |
| `props/critters` | 24x24 | kitten, bear, star |
| `props/windrunner` | 192x144 | canvas_cover, plain, orange, blue, green, violet: seen from the side in her berth |
| `props/windrunner_lights` | 192x144 | one: the ship's windows and lamps, laid over her at night (`"glow": true`) |
| `props/tram` | 64x40 | run, stuck |
| `enemies/miniboss_magpie_awning` | 64x40 | whole, marked, torn |
| `enemies/boss_crane_colossus_hook` | 32x96 | idle, reach, hold, hurt, broken |
| `enemies/boss_crane_colossus_cargo` | 32x32 | crate, barrel, anchor, broken |
| `props/raptor_family` | 24x24 | for each of `biscuit`, `crumb`, `toast`: `_chew`, `_sit`, `_happy`, `_tail_up`, `_tail_twitch`, `_tail_curl`, `_eat`; facing left |
| `props/raptor_mother` | 64x64 | idle, bow, nuzzle; facing left |
| `props/stick` | 16x16 | fly, lie |
| `props/basket_lift` | 48x64 | still, moving: the basket on its rope, big enough for somebody to stand in |
| `ui/throw_mark` | 24x16 | one row, 2 frames |
| `enemies/boss_rootbound_idol` | 128x112 | five looks of four rows (idle, attack, hurt, defeat): with its arms, wrapped in vines, without them, open palm raised, bowed with its guard down |
| `enemies/boss_rootbound_idol_left_arm`, `_right_arm` | 64x96 | idle, attack, fallen, growing |
| `enemies/field_boss_rootbound_idol` | 48x48 | idle, freed: before the fight, and in flower after it |
| `props/levis_rowboat` | 48x32 | rowing (Levi at the oars, 4 frames), empty (moored); facing left |
| `props/throne_pillar` | 64x96 | whole, cracked, falling (4 frames), caught (leaning, over somebody who holds it), down |
| `props/hover_cart` | 48x40 | parked, flying, lunch (with a stack of lunch boxes) |
| `props/windrunner_prow` | 192x144 | one: a cyan crystal prow, laid over the ship in her berth |
| `props/post_box` | 16x24 | one: brass and red, with a sun over the slot |
| `props/marmalade` | 16x16 | sit, sleep, walk, wash; facing left |
| `props/core_relay` | 24x24 | parts, half, running |
| `props/beacon` | 16x24 | dark, red, dying (4 frames, once) |
| `props/phonograph` | 24x24 | still, playing |
| `props/purse` | 16x16 | fly, lie |
| `props/diving_bell` | 48x64 | open (hangs above the water, door open, room for somebody to step in), closed (lamp lit, sways), deep (stands on the sea floor, warm light in the window, bubbles) |
| `props/diving_bell_lights` | 48x64 | open, closed, deep: the lamp and the window of the bell, laid over her at night (`"glow": true`) |
| `props/bell_winch` | 48x48 | still, turning: crank, drum and speaking tube |
| `props/iron_vow` | 224x144 | far (a black shape with one red lamp), near (seen from the side, red lamps, sails like shutters), dark (without lamps) |
| `props/neon_bottle` | 16x16 | buried, marigold, cocoa, tar; `"glow": true` |
| `props/sky_lantern` | 16x24 | gold, pink, blue, violet, green, blank, red: 4 frames of a flame that breathes; `"glow": true` |
| `props/gull` | 32x24 | far, nearer, near: 4 frames of wings, seen from in front |
| `props/zip_rider` | 48x64 | straight, left, right, grab, bump: Tessa on her pulley, seen from behind |
| `props/zip_hook` | 32x32 | far, nearer, near: the hook at the end of a line, 2 frames that swing |
| `props/guide_birds` | 24x16 | one row, 4 frames: a white seabird from below, flying right |
| `ui/air_gauge` | 96x16 | empty, full: a row of bubbles in a brass tube; the full row is cut off from the right |
| `enemies/boss_gloam_ray` | 160x96 | three looks of four rows (idle, attack, hurt, defeat): outside the glass, with the lights out, broken in |
| `enemies/boss_gloam_ray_shadow` | 48x16 | one: its shadow, which lies over whoever it will strike |
| `enemies/field_boss_gloam_ray` | 48x48 | idle, freed: before the fight, and small and bright outside the glass after it |
| `ui/keypad` | 24x24 | plain, chosen, matched: the key; then eight rows of one symbol each, dark and lit. Symbols 1 and 2 are two halves of one picture, as are 3 and 4, 5 and 6, 7 and 8 |
| `enemies/boss_warden_prime` | 128x112 | two looks of four rows (idle, attack, hurt, defeat): blue shutters, red shutters; then one row `turn` for the change from one to the other |
| `enemies/field_boss_warden_prime` | 48x48 | idle, resting: before the fight, and shut down after it |

`people/raptor_*` and `people/dino_professor` are laid out like villagers, in 24x24: they walk.

Weather lies over the map: `effects/weather_mist` 256x128 and `weather_rain` 128x128 repeat in both
directions, `weather_splash` has 4 frames of 16x16, `weather_sun` is 320x240, `weather_cloud` has three
wisps of 96x16 below one another, `weather_petals` six frames of 8x8 in three rows, one for each color of petal
(a petal is drawn at full strength). They are drawn in one to three flat, fully opaque shades with hard edges. The game
lays each over the map with one even transparency, as old consoles did.

The Magpie has one phase and four rows. The Crane Colossus has three phases and twelve rows.
Actors of the race, `special_join_dog_pile` and all other special animations face left in battle.

`ui/sync_gauge` is 96x48: rows of 16 with a gauge of 96x16 empty, full, and flashing.
`ui/sea_chart` is the sea with frame and compass rose only. The islands are in `ui/sea_chart_islands`,
frame 64x48, one row per island in the order of the story, columns: hidden under clouds, known, chosen.
The cays are in `ui/sea_chart_cays`, frame 24x24, laid out the same way.

## Pictures

Battle backgrounds and story pictures are 640x240. The middle 320 pixels must make sense alone,
because a narrow screen shows only those. In a battle background the ground starts at y = 120, and people
stand on it from y = 145 to 167. Story pictures are in `assets/story/`.

## Sound

- OGG Vorbis, 44100 Hz; music in stereo, effects in mono.
- Music loops from the end of the file to `loop_start`, in seconds, written in
  `assets/music/loops.json` as `{"mus_title": 3.2}`. A track that plays once is not in that file.
- Peaks stay below -1 dBFS. Music sits near -16 LUFS, effects near -14 LUFS.
