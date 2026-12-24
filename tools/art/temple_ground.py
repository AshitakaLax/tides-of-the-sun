"""The ground of the Temple of Two Hands: worn slabs with moss in the joints, plates that puff dust, carved
walls under dark green tops, clear channels, the depth with its roots, and the amber water of the Tide-Well.

The Tidewrights built in straight lines, and the forest has rounded them off: stone edges are straight, moss
and leaves are not. `make_tiles_temple.py` puts the tiles on the sheet.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from ground import JAGGED, LUMPS, flat, stamp, water
from tiles import T, Bank, facing, wide
from undertow_ground import XX, YY, cut, fill, lay, spread

RAMP, mix = palette.RAMPS, palette.mix
SLAB, STONE, TOP, PIT, WATER, LOW, AMBER = (RAMP[n] for n in ("slab", "carved", "temple_top", "temple_pit", "clear_water", "clear_shallow", "well_amber"))
MOSS, FERN, JUNGLE, CYAN, BARK, MUD = (RAMP[n] for n in ("mossy", "fern", "jungle", "cable_cyan", "jungle_bark", "jungle_earth"))


# Slabs ---------------------------------------------------------------------------------------------

JOINT, EDGE, WORN = mix(SLAB[1], SLAB[2], 0.42), mix(SLAB[2], SLAB[3], 0.55), mix(SLAB[1], SLAB[2], 0.72)
GREEN = mix(MOSS[1], SLAB[2], 0.18)
MOSSY = {"a": MOSS[0], "b": mix(MOSS[0], MOSS[1], 0.55), "c": MOSS[1], "d": MOSS[2], "e": MOSS[3]}


def slab(uprights: list[int], extra: str = "") -> np.ndarray:
    """One course of paving. The long joint lies on the lowest row of every tile, the short ones differ, so the
    floor never looks like squared paper."""
    img = flat(SLAB[2])
    pixel.rect(img, 0, 15, T, 1, JOINT)
    pixel.rect(img, 0, 0, T, 1, EDGE)
    for x in uprights:
        pixel.rect(img, x, 0, 1, T, JOINT)
        pixel.rect(img, (x + 1) % T, 0, 1, 15, EDGE)
    if extra == "worn":
        stamp(img, 5, 6, "wwwww..\n..wwwww", {"w": mix(SLAB[2], SLAB[3], 0.32)})
    elif extra == "chip":
        stamp(img, 10, 3, "jj.\n.jj\n..j", {"j": WORN})
    elif extra == "crack":
        stamp(img, 5, 1, ".j..\n.j..\n..j.\n..j.\nj..j\n.jj.\n..j.\n..j.", {"j": JOINT})
    elif extra == "moss":
        stamp(img, 2, 12, "..cc...\n.ccdc.c\ncbccbcc", MOSSY)
    elif extra == "tuft":
        x = uprights[0] if uprights else 4
        stamp(img, x - 2, 10, "..c..\n.cdc.\nbcccb\n.bcb.\ncbcbc", MOSSY)
    elif extra == "half":
        pixel.rect(img, uprights[0] + 1, 8, T - 1 - uprights[0], 1, JOINT)
        pixel.rect(img, uprights[0] + 1, 9, T - 1 - uprights[0], 1, EDGE)
    elif extra == "leaf":
        stamp(img, 9, 7, ".k.\nklk\n.k.", {"k": mix(FERN[2], SLAB[2], 0.35), "l": FERN[3]})
    return img


CALM = slab([])
SLABS = [slab([5]), slab([11]), slab([]), slab([8], "worn"), slab([3]), slab([12], "tuft"), slab([6], "half"), slab([], "chip"),
         slab([9]), slab([], "moss"), slab([2, 10]), slab([7], "crack"), slab([13]), slab([4], "leaf"), slab([10], "moss"), slab([])]


# A small open hand, pressed into the stone. The ball of the thumb is on the left.
PALM = """
...h.h.h..
...h.h.h..
...h.h.h.h
...h.h.h.h
.h.hhhhhhh
.hhhhhhhh.
..hhhhhhh.
...hhhhh..
...hhhhh..
"""


def plate(variant: int) -> np.ndarray:
    """A pressure plate: a slab that lies a little too low, with a dark joint all around it and a hand on it that
    seems to say stop."""
    img = flat(JOINT)
    top = mix(SLAB[2], SLAB[1], 0.24)
    pixel.rect(img, 0, 0, T, T, mix(SLAB[0], SLAB[1], 0.4))
    pixel.rect(img, 1, 1, 14, 14, top)
    # Sunken: the shade lies on the upper left side, the light on the lower right.
    pixel.rect(img, 1, 1, 14, 1, SLAB[1])
    pixel.rect(img, 1, 1, 1, 14, SLAB[1])
    pixel.rect(img, 2, 14, 13, 1, EDGE)
    pixel.rect(img, 14, 2, 1, 13, EDGE)
    pixel.grid(img, 4, 4, PALM, {"h": EDGE})
    pixel.grid(img, 3, 3, PALM, {"h": mix(SLAB[1], SLAB[2], 0.12)})
    if variant == 1:
        stamp(img, 0, 12, "cc.\ndcc\nbcb\n.b.", MOSSY)
    elif variant == 2:
        stamp(img, 12, 1, "ccdc\n.bcb\n..b.", MOSSY)
    return img


PLATES = [plate(0), plate(0), plate(0), plate(1), plate(0), plate(2)]


# Moss that has grown over the slabs ----------------------------------------------------------------

GRASS_INK = {"1": FERN[1], "2": mix(FERN[1], FERN[2], 0.5), "3": FERN[2], "4": FERN[3], "m": MOSS[2], "w": "#f1f0d2", "o": RAMP["orchid"][2]}
LAWN = mix(FERN[1], FERN[2], 0.62)


def turf(marks: list[tuple[int, int, str]]) -> np.ndarray:
    img = flat(LAWN)
    for x, y, rows in marks:
        stamp(img, x, y, rows, GRASS_INK)
    return img


SPRIG, FROND, DOTS = "3.\n13", "3..3\n1313\n.11.", "m.m\n.3."
CALM_TURF = turf([(4, 6, SPRIG), (12, 12, "1")])
TURF_TILES = [
    turf([(2, 3, SPRIG), (10, 6, SPRIG), (5, 12, SPRIG), (13, 13, "1")]),
    turf([(8, 3, FROND), (3, 10, SPRIG), (13, 11, DOTS)]),
    turf([(1, 8, FROND), (11, 2, SPRIG), (9, 12, DOTS), (6, 3, "1")]),
    turf([(4, 5, SPRIG), (11, 9, "w.w\n3w1\n131"), (2, 13, SPRIG), (13, 2, SPRIG)]),
    turf([(3, 4, DOTS), (12, 7, SPRIG), (7, 11, "1")]),
]
LEDGE = mix(FERN[2], MOSS[2], 0.3)


def ledge(marks: list[tuple[int, int, str]]) -> np.ndarray:
    img = flat(LEDGE)
    for x, y, rows in marks:
        stamp(img, x, y, rows, GRASS_INK | {"2": FERN[2], "4": mix(FERN[3], MOSS[3], 0.4)})
    return img


CALM_LEDGE = ledge([(5, 6, "2"), (12, 9, "4.\n24")])
LEDGES = [ledge([(3, 4, "2.\n42\n.2"), (11, 10, "4.\n24"), (7, 13, "2")]), ledge([(9, 3, "4..4\n2424\n.22."), (2, 11, "4.\n24")]),
          ledge([(5, 8, "4.\n24"), (12, 5, "2.\n42"), (1, 2, "2")])]


# Walls ---------------------------------------------------------------------------------------------

def crown(marks: list[tuple[int, int, str]]) -> np.ndarray:
    """The top of a wall, far above: leaves that hardly show."""
    img = flat(TOP[1])
    for x, y, rows in marks:
        stamp(img, x, y, rows, {"0": TOP[0], "2": TOP[2]})
    return img


TOPS = [crown([(3, 4, "22.\n.02"), (10, 11, "0")]), crown([(8, 3, "0"), (4, 11, "2.2\n.2.\n.0.")]), crown([(11, 7, "2\n0"), (2, 13, "00")]), crown([])]
WALL_LIT, WALL_DIM, SEAM = mix(STONE[2], STONE[3], 0.6), mix(STONE[1], STONE[2], 0.5), mix(STONE[0], STONE[1], 0.55)
BLOCKS = [(0, 9), (0, 6, 13), (4, 12), (0, 11), (3, 10), (0, 8), (0, 7), (5, 13)]


def course(img: np.ndarray, y: int, high: int, joints: tuple[int, ...], tone: str) -> None:
    """One row of dressed blocks, with a lit upper edge and a seam below."""
    pixel.rect(img, 0, y, T, high, tone)
    pixel.rect(img, 0, y, T, 1, mix(tone, STONE[4], 0.32))
    pixel.rect(img, 0, y + high - 1, T, 1, SEAM)
    for x in joints:
        pixel.rect(img, x, y, 1, high, SEAM)
        pixel.rect(img, (x + 1) % T, y + 1, 1, high - 2, mix(tone, STONE[4], 0.22))


# The wave that runs along every wall of the temple: it goes on across each border.
WAVE = """
......bbbb......
....bb....b.....
...b...bb..b....
..b....b.b.b....
bb......b..bbbbb
"""


def face(variant: int) -> np.ndarray:
    """The upper half of a wall: a lip with moss on it, the band of waves, and the first course of blocks."""
    img = flat(STONE[2])
    pixel.rect(img, 0, 0, T, 1, STONE[4])
    pixel.rect(img, 0, 1, T, 2, STONE[3])
    pixel.rect(img, 0, 3, T, 1, STONE[0])
    pixel.rect(img, 0, 4, T, 7, WALL_DIM)
    pixel.grid(img, 0, 5, WAVE, {"b": mix(STONE[0], STONE[1], 0.7)})
    pixel.grid(img, 0, 6, WAVE, {"b": mix(STONE[2], STONE[3], 0.7)})
    pixel.grid(img, 0, 5, WAVE, {"b": mix(STONE[0], STONE[1], 0.7)})
    pixel.rect(img, 0, 11, T, 1, SEAM)
    course(img, 12, 4, BLOCKS[variant % 8], STONE[2])
    hang = {1: (2, "cddcc.\nbccbcb\n.b.bc.\n.b..b.\n....b."), 3: (8, "ccdcdc\nbcbccb\n.bb.b.\n..b..."), 4: (0, "dc.\nccb\nb.."), 6: (5, "cdcddcc\nbccbccb\nbbcb.bc\n.b.b..b\n.b....b\n.b.....")}
    if variant in hang:
        x, rows = hang[variant]
        stamp(img, x, 0, rows, MOSSY)
    return img


def foot(variant: int) -> np.ndarray:
    """The lower half: two courses of big blocks, damp and green where they meet the ground."""
    img = flat(STONE[2])
    course(img, 0, 8, BLOCKS[(variant + 3) % 8], WALL_LIT if variant % 3 == 0 else STONE[2])
    course(img, 8, 8, BLOCKS[(variant + 6) % 8], mix(STONE[1], STONE[2], 0.72))
    if variant == 2:  # a corner has broken off
        stamp(img, 4, 2, "ssss.\nskks.\n.sss.", {"s": SEAM, "k": STONE[0]})
    yy, xx = np.mgrid[0:T, 0:T]
    line = 12 - np.array([0, 0, 1, 1, 2, 1, 1, 0, 0, 0, 1, 2, 2, 1, 0, 0])[(xx + variant * 5) % T]
    pixel.paint(img, yy >= line, mix(STONE[1], MOSS[0], 0.55))
    pixel.paint(img, (yy >= line) & ((xx * 3 + yy * 5 + variant) % 7 < 2), mix(MOSS[0], MOSS[1], 0.5))
    pixel.rect(img, 0, 15, T, 1, STONE[0])
    if variant in (1, 5):
        stamp(img, (variant * 5) % 9, 9, "...c...\n.c.dc.c\ncdccccd\nbcbdcbc\n.bccbb.\nabbabba", MOSSY)
    elif variant == 4:
        stamp(img, 7, 0, "c..\nb.c\nb.b\ncb.\n.b.\n.c.\n.b.", MOSSY)
    return img


FACES, FEET = [face(v) for v in range(8)], [foot(v) for v in range(8)]


def masonry(variant: int) -> np.ndarray:
    """The outer walls of the temple and the platform it stands on: big pale blocks in the sun."""
    img = flat(STONE[3])
    joints = ((3, 11), (0, 8), (6, 13), (2, 9))
    for i, (y, high) in enumerate(((0, 8), (8, 8))):
        tone = SLAB[2] if (variant + i) % 3 else mix(SLAB[2], STONE[2], 0.4)
        pixel.rect(img, 0, y, T, high, tone)
        pixel.rect(img, 0, y, T, 1, SLAB[3])
        pixel.rect(img, 0, y + high - 1, T, 1, SLAB[1])
        for x in joints[(variant + i * 2) % 4]:
            pixel.rect(img, x, y, 1, high, SLAB[1])
            pixel.rect(img, (x + 1) % T, y + 1, 1, high - 2, SLAB[3])
    if variant == 1:
        stamp(img, 5, 5, "c.dc.\nccccb\nbcb.b\n.b..b\n.b...", MOSSY)
    elif variant == 3:
        stamp(img, 9, 9, "..j\n.j.\n.jj\nj..", {"j": SLAB[1]})
    return img


def masonry_foot(variant: int) -> np.ndarray:
    img = masonry(variant)
    yy, xx = np.mgrid[0:T, 0:T]
    line = 13 - np.array([0, 1, 1, 2, 1, 0, 0, 1, 2, 3, 2, 1, 0, 0, 1, 0])[(xx + variant * 3) % T]
    pixel.paint(img, yy >= line, mix(MOSS[0], MOSS[1], 0.4))
    pixel.paint(img, (yy >= line) & ((xx * 3 + yy * 7) % 6 < 2), MOSS[1])
    pixel.paint(img, yy == 15, MOSS[0])
    return img


def masonry_face(variant: int) -> np.ndarray:
    """Under the rim of a platform: a kerb, then blocks."""
    img = masonry(variant)
    pixel.rect(img, 0, 0, T, 1, SLAB[4])
    pixel.rect(img, 0, 1, T, 2, SLAB[3])
    pixel.rect(img, 0, 3, T, 1, SLAB[0])
    if variant == 2:
        stamp(img, 3, 0, "cddcdc.\nbccbccb\n.cb.b.b\n.b....b", MOSSY)
    return img


WALLS_OUT = [masonry(v) for v in range(4)]
OUT_FACES, OUT_FEET = [masonry_face(v) for v in range(4)], [masonry_foot(v) for v in range(4)]


# Steps and a way down ------------------------------------------------------------------------------

def steps(variant: int) -> np.ndarray:
    """Broad old steps, two to a tile: a sunny tread and a mossy riser."""
    img = flat(SLAB[3])
    for i, y in enumerate((0, 8)):
        pixel.rect(img, 0, y, T, 1, SLAB[4])
        pixel.rect(img, 0, y + 1, T, 3, SLAB[3])
        pixel.rect(img, 0, y + 4, T, 1, SLAB[2])
        pixel.rect(img, 0, y + 5, T, 2, mix(SLAB[1], SLAB[2], 0.35))
        pixel.rect(img, 0, y + 7, T, 1, SLAB[0])
        x = (variant * 5 + i * 7 + 3) % T
        pixel.rect(img, x, y, 1, 7, SLAB[1])
        if (variant + i) % 2:
            stamp(img, (x + 5) % T, y + 4, ".cdc.\ncbccb\nbcbbb", MOSSY)
        if variant == 2 and i == 0:
            stamp(img, 9, y, "ttt\n.t.", {"t": SLAB[2]})
    return img


STEPS = [steps(v) for v in range(4)]


def rungs() -> np.ndarray:
    """A ladder of roots, bound together long ago."""
    img = flat(STONE[1])
    for y in range(1, T, 5):
        pixel.rect(img, 2, y, 12, 1, BARK[4])
        pixel.rect(img, 2, y + 1, 12, 1, BARK[2])
        pixel.rect(img, 2, y + 2, 12, 1, STONE[0])
    for x in (2, 12):
        pixel.rect(img, x, 0, 1, T, BARK[3])
        pixel.rect(img, x + 1, 0, 1, T, BARK[1])
    return img


# The depth: roots that hang into the dark, and small lights that drift ---------------------------------

def depth(variant: int, frame: int) -> np.ndarray:
    img = flat(PIT[1])
    roots = ((), ((4, 0, "2..\n2..\n22.\n.2.\n.22\n..2\n..2"),), ((9, 8, "22222..\n...2222\n......2"),), ((11, 5, ".2.\n.2.\n2..\n2..\n2.2\n.22"), (2, 11, "2222\n...22")))[variant]
    for x, y, rows in roots:
        stamp(img, x, y, rows, {"2": PIT[2]})
    drift = {1: (10, 11), 3: (4, 6)}.get(variant)
    if drift:
        x, y = drift[0] + (0, 1, 2, 1)[frame], drift[1] - frame
        glow = (PIT[3], mix(PIT[4], MOSS[3], 0.5), mix(PIT[4], MOSS[3], 0.5), PIT[3])[frame]
        pixel.put(img, x % T, y % T, glow)
    return img


DEPTH = [depth(v, f) for v in range(4) for f in range(4)]


# Water ---------------------------------------------------------------------------------------------

RIPPLES = [([(2, 4, 6, 0)], [(12, 11, 1)]), ([(9, 12, 7, 2)], [(4, 6, 3)]), ([(5, 9, 4, 1), (12, 2, 4, 3)], []), ([(1, 13, 5, 3)], [(10, 5, 0)])]
DEEP = [water("clear_water", f, *r) for r in RIPPLES for f in range(4)]
SHALLOW = [water("clear_shallow", f, *r) for r in RIPPLES[:2] for f in range(4)]
WELL = [water("well_amber", f, *r) for r in RIPPLES for f in range(4)]


# Edges ---------------------------------------------------------------------------------------------

def rim(area: np.ndarray) -> np.ndarray:
    """The outermost pixels of an area on its straight sides."""
    return area & ~(pixel.shift(area, 1, 0) & pixel.shift(area, -1, 0) & pixel.shift(area, 0, 1) & pixel.shift(area, 0, -1))


def kerbed(img: np.ndarray, land: np.ndarray, high: int) -> tuple[np.ndarray, np.ndarray]:
    """Slabs that end at a kerb. Toward the viewer the last `high` rows are the side of the stone."""
    front = land & ~pixel.shift(land, 0, -high)
    top = land & ~front
    fill(img, top, CALM)
    edge = rim(top)
    second = rim(top & ~edge)
    pixel.paint(img, second, SLAB[3])
    pixel.paint(img, edge, SLAB[4])
    pixel.paint(img, facing(top, 1, 0), SLAB[1])
    pixel.paint(img, (edge | second) & (XX % T == 12), SLAB[1])
    pixel.paint(img, (edge | second) & (YY % T == 6) & ~pixel.shift(top, 0, 2), SLAB[1])
    return top, front


def slabs_over_pit(mask: int, frame: int, number: int) -> np.ndarray:
    """The floor breaks off: a kerb, two courses of stone below it, and roots that hang from them."""
    land = lay(mask)
    img = spread(DEPTH[0])
    top, front = kerbed(img, land, 9)
    pixel.paint(img, front, STONE[1])
    pixel.paint(img, front & pixel.shift(top, 0, 1), STONE[0])
    pixel.paint(img, front & pixel.shift(top, 0, 2) & ~pixel.shift(top, 0, 1), STONE[2])
    pixel.paint(img, front & pixel.shift(top, 0, 5) & ~pixel.shift(top, 0, 4), SEAM)
    pixel.paint(img, front & pixel.shift(top, 0, 4) & (XX % 16 == 5), SEAM)
    pixel.paint(img, front & ~pixel.shift(top, 0, 5) & (XX % 16 == 12), STONE[0])
    pixel.paint(img, front & ~pixel.shift(top, 0, 6), mix(STONE[0], STONE[1], 0.3))
    pixel.paint(img, facing(land, 0, 1), PIT[0])
    pixel.paint(img, front & (facing(land, -1, 0) | facing(land, 1, 0)), STONE[0])
    for x, long in ((3, 4), (10, 8)):
        hang = (XX % T == x) & ~land & pixel.shift(land, 0, 1)
        for i in range(long):
            pixel.paint(img, pixel.shift(hang, (i // 3) % 2, i) & ~land, MOSS[0] if i < 2 else PIT[3] if i < 5 else PIT[2])
        pixel.paint(img, front & (XX % T == x) & ~pixel.shift(top, 0, 4), MOSS[1])
        pixel.paint(img, front & (XX % T == x + 1) & ~pixel.shift(top, 0, 6), MOSS[0])
    return cut(img)


def slabs_by_water(ground: list[np.ndarray], ramp: list[str], high: int):
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        """The kerb of a channel, its wet side, and a line of light where the water touches it."""
        land = lay(mask)
        img = spread(ground[frame])
        near = np.zeros_like(land)
        for dx, dy in ((0, 1), (0, 2), (1, 0), (-1, 0), (0, -1)):
            near |= pixel.shift(land, dx, dy)
        pixel.paint(img, near & ~land, ramp[1])
        ring = pixel.shift(land, 0, 3) | pixel.shift(land, 2, 0) | pixel.shift(land, -2, 0) | pixel.shift(land, 0, -2)
        pixel.paint(img, ring & ~near & ~land & ((XX * 2 + YY * 3 + frame * 3) % 8 < 4), ramp[3])
        top, front = kerbed(img, land, high)
        pixel.paint(img, front, mix(STONE[1], ramp[1], 0.35))
        pixel.paint(img, front & pixel.shift(top, 0, 1), STONE[0])
        pixel.paint(img, front & (XX % T == 12), STONE[0])
        pixel.paint(img, front & ~pixel.shift(top, 0, 1) & ((XX * 3 + YY * 5) % 11 < 3), mix(MOSS[0], ramp[1], 0.3))
        pixel.paint(img, front & ~pixel.shift(land, 0, -1), ramp[0])
        return cut(img)

    return paint


WELL_KERB = Bank(1.2, [0] * T, 7)


def slabs_by_well(mask: int, frame: int, number: int) -> np.ndarray:
    """The round kerb of the Tide-Well: pale stone with a band of amber set into it. The water throws its light on it."""
    d = WELL_KERB.distance(mask)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    img = wide(WELL[frame])
    land = d > 0
    below = pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2) | pixel.shift(land, 0, 3)
    pixel.paint(img, (d > -3 - frame % 2) & ((xx + yy * 3 + frame) % 7 < 4), AMBER[3])
    pixel.paint(img, pixel.shift(below, 0, 1) & ~land, AMBER[1])
    pixel.paint(img, below & ~land, AMBER[0])
    pixel.paint(img, pixel.shift(land, 0, 1) & ~land, SLAB[1])
    pixel.over(img, np.where(land[..., None], wide(CALM), 0).astype(np.uint8))
    pixel.paint(img, land & (d < 7), SLAB[0])
    pixel.paint(img, land & (d < 6), SLAB[3])
    pixel.paint(img, land & (d < 4.4) & (d > 2.4), AMBER[1])
    pixel.paint(img, land & (d < 3.6) & (d > 2.4), AMBER[2])
    pixel.paint(img, land & (d < 1.2), SLAB[4])
    return img


CARPET = Bank(2.2, JAGGED, 4)
SHORE = Bank(1.6, JAGGED[::-1], 4)


def turf_on(under: list[np.ndarray], shade: str, bank: Bank = CARPET):
    """Moss that creeps over something, with single blades and a dark lip."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        green = bank.distance(mask) > 0
        img = wide(under[frame % len(under)])
        pixel.paint(img, (pixel.shift(green, 0, 1) | pixel.shift(green, 1, 1)) & ~green, shade)
        pixel.over(img, np.where(green[..., None], wide(CALM_TURF), 0).astype(np.uint8))
        pixel.paint(img, facing(green, -1, 0) | facing(green, 0, -1), FERN[3])
        pixel.paint(img, facing(green, 1, 0), FERN[1])
        pixel.paint(img, facing(green, 0, 1), FERN[0])
        return img

    return paint


def turf_by_water(mask: int, frame: int, number: int) -> np.ndarray:
    d = SHORE.distance(mask)
    img = turf_on(DEEP[:4], WATER[0], SHORE)(mask, frame, number)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    pixel.paint(img, (d < -2.2) & (d > -3.4) & ((xx * 2 + yy * 3 + frame * 3) % 8 < 4), WATER[3])
    return img


def turf_over_pit(mask: int, frame: int, number: int) -> np.ndarray:
    """Moss at the edge of the depth: earth and roots under it."""
    land = CARPET.distance(mask) > 0
    img = wide(DEPTH[0])
    yy, xx = np.mgrid[0:land.shape[0], 0:land.shape[1]]
    for i in range(1, 8):
        side = pixel.shift(land, 0, i) & ~land & (img[..., 0] == pixel.rgb(PIT[1])[0])
        pixel.paint(img, side, (MUD[1], MUD[1], MUD[1], MUD[0], MUD[0], PIT[2], PIT[0])[i - 1])
    pixel.paint(img, (pixel.shift(land, 0, 3) | pixel.shift(land, 0, 5)) & ~land & (xx % 7 == 3), BARK[2])
    pixel.over(img, np.where(land[..., None], wide(CALM_TURF), 0).astype(np.uint8))
    pixel.paint(img, facing(land, -1, 0) | facing(land, 0, -1), FERN[3])
    pixel.paint(img, facing(land, 1, 0), FERN[1])
    pixel.paint(img, facing(land, 0, 1), FERN[0])
    return img


def shallow_by_deep(mask: int, frame: int, number: int) -> np.ndarray:
    d = CARPET.distance(mask)
    img = wide(DEEP[frame])
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    pixel.paint(img, d > -1.4, mix(WATER[2], LOW[1], 0.6))
    pixel.over(img, np.where((d > 0)[..., None], wide(SHALLOW[frame]), 0).astype(np.uint8))
    pixel.paint(img, (d > 0) & (d < 1.2) & ((xx + yy * 2 + frame) % 5 < 2), LOW[3])
    return img


def wall_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """The top of a wall where it ends: a coping of pale stone, broken here and there by moss."""
    land = lay(mask)
    img = spread(TOPS[3])
    pixel.paint(img, ~land, TOP[0])
    one = rim(land) | land & ~(pixel.shift(land, 1, 1) & pixel.shift(land, -1, 1) & pixel.shift(land, 1, -1) & pixel.shift(land, -1, -1))
    inside = land & ~one
    two = rim(inside) | inside & ~(pixel.shift(inside, 1, 1) & pixel.shift(inside, -1, 1) & pixel.shift(inside, 1, -1) & pixel.shift(inside, -1, -1))
    rest = inside & ~two
    three = rim(rest)
    pixel.paint(img, three, TOP[2])
    pixel.paint(img, two, STONE[1])
    pixel.paint(img, two & (pixel.shift(one, 1, 0) | pixel.shift(one, 0, 1)), STONE[3])
    pixel.paint(img, one, TOP[0])
    pixel.paint(img, two & ((XX % T == 11) & ~pixel.shift(two, 0, 1) | (YY % T == 4) & ~pixel.shift(two, 1, 0)), TOP[0])
    green = (two | three) & ((XX % T > 3) & (XX % T < 8) | (YY % T > 8) & (YY % T < 13) & ~pixel.shift(two, 1, 0))
    pixel.paint(img, green & two, MOSS[0])
    pixel.paint(img, green & two & ((XX * 3 + YY) % 4 < 2), MOSS[1])
    return cut(img)


def kerb_over_wall(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of a platform, seen from above, where its outer wall begins."""
    land = lay(mask)
    img = spread(WALLS_OUT[0])
    fill(img, land, CALM)
    edge = rim(land)
    second = rim(land & ~edge)
    pixel.paint(img, second, SLAB[3])
    pixel.paint(img, edge, SLAB[4])
    pixel.paint(img, facing(land, 1, 0) | facing(land, 0, 1), SLAB[1])
    pixel.paint(img, (edge | second) & (XX % T == 12), SLAB[1])
    return cut(img)


def masonry_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """Outer wall beside something lower: a clean corner."""
    land = lay(mask | 1 | 16)
    img = spread(WALLS_OUT[number % 4])
    pixel.paint(img, ~land, SLAB[0])
    pixel.paint(img, facing(land, -1, 0), SLAB[4])
    pixel.paint(img, facing(land, 1, 0), SLAB[0])
    pixel.paint(img, land & pixel.shift(~land, -1, 0) & ~facing(land, 1, 0), SLAB[1])
    return cut(img)


# Leaves --------------------------------------------------------------------------------------------

FAN, FAN_B = "..4..\n.434.\n43334\n32123\n2.1.2", ".44.\n4334\n3223\n.12."
BLADES = "4...4\n34.43\n.343.\n..3..\n..2.."


def leaves(variant: int) -> np.ndarray:
    """Forest from above: big jungle leaves in the shade, ferns and an orchid among them."""
    img = flat(JUNGLE[1])
    deep, lit = {"1": JUNGLE[0], "2": JUNGLE[1], "3": JUNGLE[2], "4": JUNGLE[3]}, {"1": JUNGLE[1], "2": JUNGLE[2], "3": JUNGLE[3], "4": JUNGLE[4]}
    border = [(14, 1, 0), (5, 14, 1), (10, 13, 0), (13, 7, 1), (0, 12, 0), (1, 14, 1), (14, 11, 1)]
    inside = (((3, 2, 1), (8, 1, 0), (6, 6, 0), (2, 7, 0), (9, 9, 1)), ((2, 3, 0), (7, 2, 1), (9, 6, 0), (4, 8, 0), (8, 10, 1)),
              ((4, 1, 0), (9, 3, 0), (2, 6, 1), (6, 8, 0), (10, 9, 0)), ((3, 3, 0), (8, 4, 0), (5, 8, 1), (10, 9, 1), (1, 7, 0)))[variant]
    for x, y, tone in sorted(border + list(inside), key=lambda v: (v[1] + 3) % T):
        stamp(img, x, y, (FAN, FAN_B, BLADES)[(x * 3 + y) % 3], deep if tone else lit)
    if variant == 1:
        stamp(img, 5, 6, "o.o\nowo\n.o.", {"o": RAMP["orchid"][2], "w": RAMP["orchid"][4]})
    return img


THICKET = [leaves(v) for v in range(4)]
HEDGE = Bank(1.0, LUMPS, 5)


def hedge_on(floor: np.ndarray, shade: str):
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        bush = HEDGE.distance(mask) > 0
        img = wide(floor)
        pixel.paint(img, (pixel.shift(bush, 0, 1) | pixel.shift(bush, 1, 1) | pixel.shift(bush, 0, 2) | pixel.shift(bush, 1, 2)) & ~bush, shade)
        pixel.over(img, np.where(bush[..., None], wide(THICKET[(number * 5) % 4]), 0).astype(np.uint8))
        lit = facing(bush, -1, 0) | facing(bush, 0, -1)
        pixel.paint(img, bush & ~lit & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1)), JUNGLE[3])
        pixel.paint(img, bush & ~pixel.shift(bush, 0, -2) & (np.arange(bush.shape[0])[:, None] < bush.shape[0] - 2), JUNGLE[1])
        pixel.paint(img, lit | facing(bush, 1, 0) | facing(bush, 0, 1), JUNGLE[0])
        return img

    return paint
