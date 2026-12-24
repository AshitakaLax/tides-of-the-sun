# Art style

How every picture in the game is drawn. The code is in `tools/art/`, sizes and file names are in
`docs/ASSETS.csv`, frames and rows in `docs/ASSET_LAYOUT.md`.

## Rules for every picture

- One pixel of the picture is one pixel of the 320x240 screen. Never scale a part up or down.
- Light comes from the top left: light on top and left edges, shade on bottom and right edges.
- Outlines are one pixel, in the dark shade of the material they surround. Never pure black.
- Three or four flat shades per material, and a glint only on metal, water and things that glow.
- No smooth gradients, no blur, no half-transparent pixels. Two bands of color meet in one or two
  rows of broken pixels, as in the sky and the shallows.
- Place the pixels of faces, eyes, badges and hands by hand, in a text grid.
- Draw healthy colors only. The game drains them with a shader where the Static Tide has passed.

## Palette

Each ramp is `line, shade, base, light` and sometimes `glint`. Take colors from these ramps by name
(`palette.RAMPS`); for a color between two shades use `palette.mix`. Add a ramp rather than a loose hex value.

| ramp | shades | used for |
|---|---|---|
| skin | `#6e2f35` `#cf8760` `#f3bd90` `#ffe0ba` | people; pick one, never mix |
| skin_tan | `#5a2a30` `#a8653f` `#d2935f` `#efbd87` |  |
| skin_brown | `#41202a` `#7a4632` `#a86a47` `#cf9466` |  |
| hair_honey | `#5c3424` `#a1692f` `#cf9844` `#f0c868` `#fbe7a0` | Ellie, Caelen, old people |
| hair_brown | `#3f2322` `#734726` `#a5703a` `#cf9d58` `#ecc985` |  |
| hair_white | `#565069` `#9c98ab` `#d3d2d8` `#f6f4ee` |  |
| green | `#17342f` `#256043` `#3f8f4c` `#74b85a` | Ellie's tunic, shawls and shirts, Caelen's cloak, Champ's bandana, Sophie's bandana |
| cream | `#64505a` `#b59c86` `#e4d2ad` `#fbf2d8` |  |
| blue | `#171e46` `#273b80` `#3b5fb2` `#6c97dc` |  |
| teal | `#123c4a` `#1b7079` `#30a59f` `#7bdcc4` |  |
| red | `#4d1630` `#9a2637` `#d8413f` `#f58561` |  |
| slate | `#262b45` `#46506f` `#6c7a99` `#9dadc2` | villagers' cloth, packs, belts, boots |
| umber | `#2d1c27` `#4c3334` `#6e4f45` `#94735d` |  |
| canvas | `#4c3733` `#927149` `#c2a066` `#e6cd92` |  |
| leather | `#38202a` `#69402d` `#97613a` `#c98f52` |  |
| wood | `#3b2438` `#6b4238` `#9c6a48` `#cf9c68` `#ecc792` | things people made |
| driftwood | `#4a3a48` `#83706a` `#b5a08c` `#dccbae` |  |
| brass | `#57301c` `#a56a28` `#dba33c` `#f8d970` `#fff6c4` |  |
| steel | `#333650` `#6b738d` `#a7b1c2` `#e4ecf0` `#ffffff` |  |
| iron | `#2b2a40` `#4b4c66` `#73778f` `#a5abba` |  |
| rock | `#4a4056` `#857a86` `#b9ac9f` `#e2d6b8` `#f8f0d6` | limestone and walls; tiles and terracotta |
| roof | `#5a2430` `#96392f` `#c8603a` `#ec9258` |  |
| brindle | `#2c191f` `#4f2d24` `#96602f` `#c48a48` | Champ, Sophie, white fur |
| redbrown | `#451b20` `#843a28` `#b95f36` `#df9152` |  |
| white | `#6a5e78` `#b4a9b4` `#ece5da` `#fffaf0` |  |
| sand | `#8a6656` `#c99f74` `#e6c78f` `#f2dda8` `#fdf1ce` | shore and sea; tide is the slimes' own blue |
| wet_sand | `#74574f` `#a98463` `#c4a077` `#d6b98a` |  |
| shallow | `#1b7f96` `#2ea6b0` `#3fc1c0` `#86dfd1` `#e2faec` |  |
| deep | `#123f69` `#1a5a88` `#1f6f9e` `#3a8fb6` `#8accd6` |  |
| tide | `#143a63` `#2169a0` `#3591c9` `#79d3e6` `#eafcff` |  |
| leaf | `#17353a` `#2a6643` `#4f9a4a` `#8cc454` `#cfe37c` | trees and hedges, turf, paths |
| grass | `#2a6643` `#418a48` `#5fac4e` `#86c456` `#b9dc6e` |  |
| road | `#6f5048` `#a57d5c` `#c39c70` `#dbb988` |  |
| coral_pink | `#6b2545` `#b8405f` `#ea6f77` `#ffae98` | living coral, flowers |
| coral_gold | `#6b3a2a` `#c27331` `#f0a848` `#ffdf8a` |  |
| amber | `#7a2f1c` `#c2541f` `#f08c2a` `#ffc764` `#fff6d2` | light: sun magic, Seedlight and cave moss, wind magic, lanterns at sea |
| moss | `#17504f` `#1f7f6a` `#3fc78f` `#7cf2b4` `#e0ffec` |  |
| cyan | `#14485f` `#1f8fae` `#4fd6e2` `#b8fbf4` `#ffffff` |  |
| lantern_blue | `#26397a` `#3f72c4` `#6fb7ff` `#c8e8ff` |  |
| static | `#454757` `#686c79` `#8a8f98` `#b6babf` | the Static Tide and what it has touched |
| static_edge | `#4d1630` `#7f2a40` `#b63a4b` `#e27a7c` |  |
| hair_black | `#1d1a2e` `#332f4a` `#4f4b69` `#7e7b98` | villagers and their clothes |
| plum | `#371d42` `#653568` `#955390` `#c78abb` |  |
| rose | `#54233f` `#924562` `#c76f7f` `#eda9a0` |  |
| dusk | `#2a2b56` `#4a5290` `#7683bd` `#a9b7de` |  |
| olive | `#29382f` `#566c3c` `#86a052` `#bfcc7c` |  |
| olive_far | `#29382f` `#40543a` `#556b3d` `#6d8549` |  |
| rust | `#3d1c22` `#6d2f28` `#a04b30` `#cc7a45` `#eba868` | Old Clamps, the Wind-Imp and Sophie's Ironwood |
| verdigris | `#173f45` `#2b6d68` `#519a86` `#8ccbaa` `#d3f0d2` |  |
| dredge | `#45272a` `#8c5a30` `#c79244` `#e9c26c` `#f9e6ab` |  |
| imp | `#35215c` `#6549a0` `#977fd4` `#c9b8f1` `#f3edff` |  |
| ironwood | `#2f1820` `#43251f` `#5a3424` `#a8744a` |  |
| paint_teal | `#1d3f4c` `#3a7c80` `#5fa9a0` `#9dd3bd` | houses and rooms |
| paint_coral | `#6a2c3c` `#b5605a` `#db8a76` `#f4b898` |  |
| limewash | `#5f5670` `#b3a9ae` `#ddd5c8` `#f6f1e4` |  |
| plaster | `#6b4438` `#cba06e` `#e8c68e` `#f7e2b2` |  |
| boards | `#7d5846` `#ab7d58` `#c39568` `#d5ab7c` |  |
| indoor_dark | `#1d1a30` `#2a2139` `#3d2d42` `#57404a` |  |
| cave | `#2b3355` `#576a8a` `#839ba9` `#b1cabe` `#ecf2d4` | the caves of Verbena Cay; violet for crystals |
| cave_top | `#17243b` `#1f3049` `#273c56` `#33506a` `#4a7083` |  |
| cave_floor | `#5e5a68` `#988f85` `#b9b198` `#d0c8aa` `#eee6c6` |  |
| cave_pool | `#0e3d52` `#156076` `#1c8493` `#45b9b4` `#c6f8e4` |  |
| violet | `#3b2a63` `#6a55a8` `#9d8bdc` `#d8ceff` `#ffffff` |  |
| moss_dark | `#26343f` `#3b4d53` `#566964` `#788a7c` |  |
| turtle | `#2c4a4a` `#5f8f7c` `#93bf9c` `#cfe6bd` | the turtle in Spring Cave |
| turtle_shell | `#44302e` `#7a5a35` `#a98446` `#d3b566` `#ece0a8` |  |
| dream | `#33264f` `#5a4687` `#8b74bd` `#c0b0e4` `#f1eafc` | effects of sleep, slow and blind |
| iron_far | `#2b2a40` `#393a54` `#4b4c66` `#5f617b` | iron behind other iron |

The `_wet` ramps are the same cloth and hair a step darker. Colors fixed by the island documents are marked `# anchor` in `palette.py`.

## Bodies

| | frame | head | body | legs | notes |
|---|---|---|---|---|---|
| people on the map | 16x24 | 10 or 11 rows, 10 to 12 wide | 7 to 9 rows | 3 or 4 rows | eyes are one dark pixel wide and two high, two pixels apart |
| people in battle | 32x48 | 17 rows, 14 to 16 wide | 18 rows | 7 to 9 rows | eyes 2x3 with white and one iris pixel; standing height 40 to 46 |
| dogs on the map | 24x24 | 9 to 13 rows | 9 to 11 rows | 4 to 6 rows | standing height 21 or 22 |
| dogs in battle | 32x32 | 14 or 15 rows | - | - | face three-quarter to the left, both eyes visible |
| small enemies | 32x32 battle, 24x24 map | - | - | - | the tide-slime |
| heavy enemies | 48x48 battle, 24x24 map | - | - | - | the crab-bot; bosses are larger |

| busts | 64x64 | about 45 rows | shoulders | - | near eye 10x10, far eye 7x10; face turned to the text |
| status pictures | 96x128 | - | - | - | the whole person, as on the portrait |

- Heads are about two fifths of a person. Hands are 2x2 on the map and 4x4 in battle.
- Feet stand on the bottom row, in the middle. Only the body moves over them, by one pixel in a walk.
- A held item is drawn over the body with an inner line (`pixel.inner_line`), so it never looks glued on.
- Battle poses must differ in outline, not only in a hand. Fill the pose black: can you still name it?

## Who is who, by outline alone

| | outline | colors that no one else in the party has |
|---|---|---|
| Ellie | tall staff with a leafy, glowing tip; one side ponytail; wide shawl and short tunic | honey hair, green, round brass compass brooch on cream |
| Caelen | spiky tousled hair; pointed shield as tall as his body; cloak to the ankles | blue cloak, steel shield with a brass rim and amber gem; bandage on his left cheek |
| Champ | lean, high thin tail, narrow waist, long legs | dark stripes, white blaze, teal bandana, cyan lights |
| Sophie | broad block, wide round head, short legs, tail low at the rump | solid red-brown, red bandana, brass guards, amber lights |

- `caelen_pier` is soaked: use the `_wet` ramps and a few drops. He has no charm yet.
- `*_unlit` dogs: medallion, cuffs, sun stone and runes use the `iron` ramp. Lit ones use the glow ramp
  with orange or cyan at the heart, so that they do not melt into the brass around them.
- Villagers share legs and arms from `walker.py`. Give each one a hat or hair, a cloth color and one odd detail.
- Quieted people are washed out, with eyes half shut and the head a pixel lower. Stilled people are grey, with
  closed eyes and one frame.

## Ground, edges, props and shadows

- **Ground** tiles are quiet: one flat base and three to seven marks one shade away. Marks never form a
  line with their neighbors. Two to four variants, or four frames for water.
- **Edges** are drawn over the lower ground by `tiles.Bank`: a distance to the border plus a small wave.
  Under an edge use the calmest version of the ground, because edge tiles repeat side by side.
  Grass overhangs what lies below it with single blades, and throws a one-pixel shade to the lower right.
  Sand meets water in four steps: dry, wet, foam, pale water.
- **Cliffs** are a lit top with a stone lip, a pale face of upright blocks, and a dark foot with fallen stones.
- **Props** have an outline and stand on the bottom row. People walk behind everything above that row.
- **Shadows** are a checkerboard of `#2f4a4c`, low and to the right of the foot, inside the
  picture. Characters have none in their files.
- **Water** moves by short dashes that grow, drift and shrink over four frames. Nothing in it is an outline.
- Something the player can use is brighter or more saturated than the ground. Something that only decorates is not.

## Battle backgrounds

- Horizon near y = 92, ground from y = 120. The middle 320 pixels hold one landmark and make sense alone.
- Fighters stand with their feet between y = 145 and 167, and menus cover what is below that.
- Keep the ground pale and calm from y = 140 to 225. Put detail at the far edge and in the bottom corners.
- Far things lose contrast: mix every shade 20 to 45 percent toward the sky's color at the horizon.
- The enemies' side may show the trouble and the party's side what is worth saving.

## Do

- Begin with the outline, then flat base colors, then light and shade, then the few details that matter.
- Move weight in an attack: gather back, stretch, strike low, recover. Effects never cover a face.
- Reuse: `walker.py` for map people, `fighter.py` and `rig.py` for battle people, `make_battle_dogs.py` for
  dogs, `tiles.py` and `ground.py` for tile families, `scenery.py` for skies, hills and rock.

## Do not

- Do not copy or trace sprites of an existing game.
- Do not shade every edge all the way round, and do not scatter single pixels to look detailed.
- Do not put two materials of the same color side by side. The crab-bot's claws are terracotta because brass
  claws vanished in front of its brass shell.
- Do not name a helper `make_*.py`. CI runs every file with that name.

## How to review

1. `python tools/art/review.py OUT.png 6 FRAME_W FRAME_H characters/ellie/battle_ellie_default.png` draws a
   contact sheet at 6x on a mid-tone with the real size beside it. Open it.
2. Lay it beside the portrait or the text that describes it. Write down what is wrong, fix it, look again.
3. At real size: can you tell who it is, where they look and what they are doing?
4. `python tools/art/mock.py map OUT.png [FRAME]` and `mock.py battle OUT.png [FRAME]` put it in a 426x240
   screen, times three. Then take a real screenshot with `tools/shot.sh`.
5. Run the tool twice. The files must be the same byte for byte.
