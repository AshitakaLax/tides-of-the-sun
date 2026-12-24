"""Tiles and objects for the sea cave and the spring cave of Verbena Cay. The layout is in docs/ASSET_LAYOUT.md.

Limestone in green light: a dark, calm top, a pale wet face two tiles high, a floor between the two in
tone, and water that glows a little. The brightest greens are kept for what is lit: moss, crystal, well.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import cave_things as things
import make_tiles_verbena as cay
import make_tiles_windmill_rise as rise
import palette
import pixel
from ground import marked, stamp, water
from tiles import T, Bank, Page, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
STONE, TOP, FLOOR, POOL, MOSS = (RAMP[n] for n in ("cave", "cave_top", "cave_floor", "cave_pool", "moss"))


# Ground --------------------------------------------------------------------------------------------

WET = {"w": mix(FLOOR[2], RAMP["cyan"][1], 0.22), "W": mix(FLOOR[3], RAMP["cyan"][2], 0.25), "s": "#f3e3c8", "p": "#e3a58f"}
FLOORS = [
    marked("cave_floor", 2, [(3, 4, "11"), (11, 9, "3"), (6, 13, "1")]),
    marked("cave_floor", 2, [(9, 3, "3"), (4, 9, ".11\n1..")]),
    marked("cave_floor", 2, [(2, 6, "33\n.1"), (12, 12, "11")]),
    marked("cave_floor", 2, [(7, 5, "1.\n.1\n.1\n1."), (13, 13, "3")]),
    marked("cave_floor", 2, [(12, 4, "33\n31\n.1"), (3, 11, "1")]),
    marked("cave_floor", 2, [(5, 2, "1"), (10, 12, "3"), (13, 7, "11")]),
    marked("cave_floor", 2, [(1, 9, "111..\n...11"), (11, 3, "3")]),
    marked("cave_floor", 2, [(4, 6, "3"), (9, 10, "1"), (14, 2, "1")]),
    marked("cave_floor", 2, [(3, 6, "...www....\n.wwwwwww..\nwwwwwWWwww\n.wwwwwwww.\n..ww.www.."), (12, 13, "1")], WET),
    marked("cave_floor", 2, [(9, 8, ".s.\nsps\n.11"), (3, 12, "3"), (4, 3, "11")], WET),
]
CALM_FLOOR = marked("cave_floor", 2, [(5, 10, "1"), (12, 4, "3")])
TOPS = [
    marked("cave_top", 2, [(3, 4, "33"), (10, 11, "11")]),
    marked("cave_top", 2, [(8, 3, "1"), (4, 11, "33\n..3")]),
    marked("cave_top", 2, [(11, 7, "3\n1"), (2, 13, "11")]),
]
CALM_TOP = marked("cave_top", 2, [])
RIPPLES = [([(2, 4, 6, 0)], [(12, 11, 1)]), ([(9, 12, 7, 2)], [(4, 6, 3)]), ([(5, 9, 4, 1), (12, 2, 4, 3)], []), ([(1, 13, 5, 3)], [(10, 5, 0)])]
STILLS = [[water("cave_pool", f, *r) for f in range(4)] for r in RIPPLES]
STILL = STILLS[0]

# The middles of the blocks in each piece of rock face.
BLOCKS = [
    [(4, 5), (13, 8), (6, 14)],
    [(6, 4), (3, 12), (12, 10)],
    [(7, 6), (2, 14), (12, 14)],
    [(2, 5), (11, 7), (7, 15)],
    [(5, 7), (13, 4), (13, 13)],
    [(8, 3), (2, 10), (10, 12)],
    [(4, 5), (12, 9), (3, 14)],
    [(9, 4), (3, 10), (12, 13)],
]


def face(variant: int, upper: bool) -> np.ndarray:
    """The front of the rock: rounded blocks, each lit from the top left. Every tile begins with a
    lit edge and ends with a dark one, because it may stand at a corner."""
    img = pixel.new(T, T)
    yy, xx = np.mgrid[0:T, 0:T]
    points = BLOCKS[variant] if upper else [(15 - x, (y * 5 + 3) % 14) for x, y in BLOCKS[(variant + 2) % 8]]
    away = np.array([(xx + 0.25 * (yy - y) - x) ** 2 + (1.45 * (yy - y)) ** 2 for x, y in points])
    block = away.argmin(axis=0) + 1
    first, last = (3, T) if upper else (0, 13)
    block[:first], block[last:] = 0, 0
    around = np.pad(block, 2)
    up, left, down, right = (around[2 + dy:2 + dy + T, 2 + dx:2 + dx + T] != block for dx, dy in ((0, -1), (-1, 0), (0, 1), (1, 0)))
    up2, left2, right2 = (around[2 + dy:2 + dy + T, 2 + dx:2 + dx + T] != block for dx, dy in ((0, -2), (-2, 0), (2, 0)))
    if upper:
        down[T - 1] = False
    else:
        up[0], up2[:2] = False, up2[2]
    pixel.paint(img, block >= 0, STONE[2])
    pixel.paint(img, right2 | pixel.shift(down, 0, -1), mix(STONE[1], STONE[2], 0.45))
    pixel.paint(img, up2 | left2, mix(STONE[2], STONE[3], 0.5))
    pixel.paint(img, up | left, STONE[3])
    pixel.paint(img, down | right, mix(STONE[1], STONE[2], 0.2))
    pixel.paint(img, down & (xx % 5 > 1), STONE[1])
    pixel.paint(img, up & left, STONE[2])
    if upper:
        # The lit rim under the dark top.
        pixel.rect(img, 0, 0, T, 1, STONE[4])
        pixel.rect(img, 0, 1, T, 1, STONE[3])
        pixel.rect(img, 0, 2, T, 1, STONE[1])
        for x in ((3, 4, 11), (7, 13, 14), (2, 9), (5, 6, 12))[variant % 4]:
            pixel.put(img, x, 0, STONE[3])
    else:
        # Wet stone at the foot, and a dark line where it meets floor or water.
        for x in range(T):
            deep = 12 + (0, 1, 1, 0, 0, 1, 2, 1, 0, 0, 1, 1, 2, 1, 1, 0)[(x + variant * 5) % 16]
            for y in range(deep, T):
                pixel.put(img, x, y, STONE[1])
        pixel.rect(img, 0, T - 1, T, 1, STONE[0])
        for x in ((2, 9), (5, 12), (1, 10), (7,), (4, 11), (8, 13))[variant % 6]:
            pixel.rect(img, x, 13, 3, 2, STONE[2])
            pixel.rect(img, x, 13, 2, 1, STONE[3])
            pixel.put(img, x + 2, 14, STONE[1])
    pixel.rect(img, T - 1, 1 if upper else 0, 1, T, STONE[1])
    return img


HANG = "bcbbcbcb\nabbcbba.\n.abbab..\n.ab.ab..\n..b..a..\n..a....."
TUFT = "..cc...\n.bccb..\nabbcbb.\n.aabba."
SUN = """
.....d.....
..d..l..d..
...l...l...
....ddd....
.d.d.g.dld.
.l.dg.gd.l.
....ddd....
...d...d...
..l..d..l..
.....l.....
"""
WAVE = """
...ddd.....ddd..
..dl..d...dl..d.
..d.dd.d..d.dd.d
..d..d.d..d..d.d
dd..d..ldd..d..l
lldd..llllddd.ll
"""


def faces(upper: bool) -> list[np.ndarray]:
    out = [face(v, upper) for v in range(8)]
    green = {"a": MOSS[0], "b": MOSS[1], "c": MOSS[2]}
    if upper:
        stamp(out[1], 5, 0, HANG, green)
        stamp(out[3], 1, 0, "bcbb\nabba\n.ab.\n.a..", green)
        stamp(out[6], 9, 0, "cbcb\nabba\n.ba.\n..a.", green)
    else:
        stamp(out[1], 1, 11, TUFT, green)
        stamp(out[3], 7, 11, TUFT, green)
        stamp(out[6], 4, 3, ".cc.\nbbcb\nabba\n.a..", green)
        for x in range(1, 14):
            for y in range(12):
                pixel.put(out[4], x, y, mix(STONE[2], STONE[3], 0.55))
        stamp(out[4], 2, 1, SUN, {"l": STONE[4], "d": STONE[1], "g": RAMP["amber"][3]})
        for y in range(3, 11):
            pixel.rect(out[5], 0, y, T, 1, STONE[4] if y == 3 else STONE[1] if y == 10 else mix(STONE[2], STONE[3], 0.55))
        stamp(out[5], 0, 4, WAVE, {"l": STONE[4], "d": STONE[1]})
    return out


# Edges ---------------------------------------------------------------------------------------------

LEDGE = Bank(2.0, [0, 0, 0.6, 1, 1, 1, 0.6, 0, 0, -0.6, -1, -1, 0, 0.6, 0.6, 0], 5)
RIM = Bank(1.4, [0, 0, 0, 0.8, 0.8, 0, 0, 0, 0, 0, 0.8, 0.8, 0.8, 0, 0, 0], 3)


def floor_by_pool(mask: int, frame: int, number: int) -> np.ndarray:
    """A worn stone ledge over still water. Below its south side the front of the ledge shows."""
    d = LEDGE.distance(mask)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    img = wide(STILL[frame])
    land = d > 0
    below = pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2) | pixel.shift(land, 0, 3)
    beside = below | pixel.shift(land, 1, 1) | pixel.shift(land, 1, 0)
    reach = (-3.2, -3.8, -4.4, -3.8)[frame]
    pixel.paint(img, (d > reach) & ((xx + yy * 3 + frame) % 7 < 4), mix(POOL[2], POOL[3], 0.55))
    pixel.paint(img, d > -2.2, POOL[3])
    pixel.paint(img, pixel.shift(below, 0, 2) & ~land, POOL[1])
    pixel.paint(img, pixel.shift(below, 0, 2) & ~land & ((xx * 3 + yy * 5 + frame * 2) % 9 < 3), POOL[3])
    pixel.paint(img, beside & ~land, STONE[0])
    pixel.paint(img, (pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2)) & ~land, STONE[1])
    pixel.paint(img, pixel.shift(land, 0, 1) & ~land & (xx % 5 > 0), STONE[2])
    pixel.over(img, np.where(land[..., None], wide(CALM_FLOOR), 0).astype(np.uint8))
    pixel.paint(img, land & (d < 3.4) & ((xx + yy) % 2 == 0), mix(FLOOR[1], FLOOR[2], 0.4))
    pixel.paint(img, land & (d < 2.2), mix(FLOOR[1], FLOOR[2], 0.4))
    pixel.paint(img, land & (d < 1.1), FLOOR[4])
    pixel.paint(img, facing(land, 1, 0) | (land & (d < 1.1) & ((xx * 5 + yy * 7) % 11 < 3)), FLOOR[3])
    return img


def wall_rim(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The top of the rock where it ends beside floor or water: a lit lip, then the dark."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = RIM.distance(mask)
        yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
        img = wide(CALM_FLOOR if under == "floor" else STILL[frame])
        rock = d > 0
        shade = (pixel.shift(rock, 1, 1) | pixel.shift(rock, 0, 1) | pixel.shift(rock, 1, 0)) & ~rock
        pixel.paint(img, shade, FLOOR[1] if under == "floor" else POOL[1])
        pixel.over(img, np.where(rock[..., None], wide(CALM_TOP), 0).astype(np.uint8))
        pixel.paint(img, rock & (d < 6) & ((xx * 3 + yy * 5) % 7 < 3), TOP[3])
        pixel.paint(img, rock & (d < 4.4), TOP[3])
        pixel.paint(img, rock & (d < 3.2), TOP[4])
        pixel.paint(img, rock & (d < 2.2), STONE[2])
        lit = facing(rock, -1, 0) | facing(rock, 0, -1)
        second = rock & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1)) & (d < 2.4)
        dark = facing(rock, 1, 0) | facing(rock, 0, 1)
        pixel.paint(img, second, STONE[3])
        pixel.paint(img, rock & (d < 2.2) & (pixel.shift(dark, -1, 0) | pixel.shift(dark, 0, -1)), STONE[1])
        pixel.paint(img, lit | dark, STONE[0])
        return img

    return paint


def build() -> Page:
    page = Page()
    page.ground("cave_floor", FLOORS)
    page.ground("cave_wall", TOPS)
    page.new_row()
    page.ground("cave_wall_face", faces(True))
    page.ground("cave_wall_foot", faces(False))
    page.new_row()
    page.animated("pool", [frame for still in STILLS for frame in still])
    page.info["tiles"]["pool"].update(count=len(STILLS), frames=4)
    page.edge("cave_floor/pool", floor_by_pool, 4)
    page.edge("cave_wall/cave_floor", wall_rim("floor"))
    page.edge("cave_wall/pool", wall_rim("pool"), 4)

    page.thing("moss", [[things.moss(False, f) for f in range(4)], [things.moss(True, f) for f in range(4)]], ["dark", "lit"])
    page.thing("shell_lantern", [[things.shell_lantern(f) for f in range(4)]])
    page.thing("stalagmite", things.shadow(things.dripstone(16, 16, [(4.5, 13.5, 8, 6), (9.5, 15, 13, 9)]), 10, 14, 7, 1.8))
    page.thing("stalagmite_b", things.shadow(things.dripstone(16, 32, [(12, 28.5, 12, 6), (7, 31, 25, 10.5)]), 9, 30, 8, 2))
    page.thing("stalagmite_c", things.shadow(things.dripstone(16, 16, [(11.5, 13, 9, 6), (4.6, 14, 6, 5.5), (8.5, 15, 5, 6)]), 9, 14, 8, 1.8))
    page.thing("crystal", things.crystals(16, 16, [(4.5, 13, 8, 4, -2), (11.5, 13, 9, 4, 2.4), (8, 14.4, 13, 5, 0.4)], "cyan"))
    page.thing("crystal_b", things.crystals(16, 16, [(5, 13, 10, 4.4, -1.6), (12, 13.4, 6, 3.6, 2), (8.6, 14.4, 8, 4.4, 1)], "violet"))
    page.thing("chest", [[cay.chest(cay.CHEST_CLOSED)], [cay.chest(cay.CHEST_OPEN)]], ["closed", "open"])
    page.thing("dig_spot", [[things.dig_spot(False)], [things.dig_spot(True)]], ["covered", "dug"])
    page.thing("slab", things.slab())
    page.new_row()
    page.thing("healing_pool", [[things.healing_pool(f) for f in range(4)]])
    page.thing("log", cay.log())
    page.new_row()
    page.thing("snail", [[things.afloat(things.snail(False, f), f) for f in range(4)]])
    page.thing("snail_asleep", [[things.snail_asleep(f) for f in range(2)]])
    page.thing("shell_bot", [[rise.shell_bot(f) for f in range(4)]])
    page.thing("siphon_cracked", things.siphon_cracked())
    page.thing("sea_shells", cay.small(things.SHELLS, {"w": "#f7ead2", "p": "#e7a792", "o": "#a8655c", "y": RAMP["coral_gold"][3], "g": RAMP["coral_gold"][2]}, dy=1))
    page.new_row()
    page.thing("sea_turtle", [[things.turtle(f) for f in range(4)]])
    page.thing("moss_gap", things.moss_gap())
    page.new_row()
    page.thing("carved_arch", things.carved_arch())
    page.thing("mural", things.mural())
    page.thing("hanging_moss", things.hanging_moss())
    page.thing("stalactites", things.stalactites())
    page.thing("snails_down", things.snails_down(0))
    page.thing("moss_patch", things.moss_patch(0))
    page.thing("moss_patch_b", things.moss_patch(1))
    page.new_row()
    page.thing("snails_across", [[things.snails_across(f) for f in range(2)]])
    page.new_row()
    page.thing("tide_well", [[things.tide_well(s, f) for f in range(2)] for s in ("awake", "lent", "siphoned")], ["awake", "lent", "siphoned"])
    return page


if __name__ == "__main__":
    build().save("verbena_sea_cave")
