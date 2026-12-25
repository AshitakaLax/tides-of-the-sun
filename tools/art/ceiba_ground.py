"""The ground of High Ceiba and the Old Waterworks: village street, old slabs, mossy retaining walls, the
sea of cloud beside the ridge, water and the dry bed of the aqueduct.

Everything here was built long ago and is swept every morning: straight walls, soft corners, moss only
where a broom does not reach. `make_tiles_high_ceiba.py` puts the tiles on the sheet.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import palette
import pixel
import steady
import tiles
from ground import JAGGED, flat, marked, stamp, water
from tiles import PAD, T, Bank, facing, wide
from undertow_ground import XX, YY, cut, fill, lay, spread

RAMP, mix = palette.RAMPS, palette.mix
FERN, MOSS, LEAF, COB, SLAB, WALL, CLOUD, BED, EARTH, DAWN, WATER = (RAMP[n] for n in (
    "fern", "mossy", "great_leaf", "village_cobble", "village_slab", "temple_stone", "cloud_sea", "dry_bed", "jungle_earth", "dawn_pink", "jungle_water"))
Painter = Callable[[int, int, int], np.ndarray]


# Green ---------------------------------------------------------------------------------------------

BLADE, TUFT = "3.\n13", "3..3\n1313\n.11."
CALM_GRASS = marked("fern", 2, [(4, 6, BLADE), (12, 12, "1")])
GRASS = [
    marked("fern", 2, [(2, 3, BLADE), (10, 6, BLADE), (5, 12, BLADE), (13, 13, "1")]),
    marked("fern", 2, [(8, 3, TUFT), (3, 10, BLADE), (13, 11, BLADE)]),
    marked("fern", 2, [(1, 8, TUFT), (11, 2, BLADE), (9, 12, BLADE), (6, 3, "1")]),
    marked("fern", 2, [(4, 5, BLADE), (11, 9, "w.w\n3w1\n131"), (2, 13, BLADE), (13, 2, BLADE)], {"w": RAMP["orchid"][3]}),
]
CALM_ROAD = marked("jungle_earth", 3, [(4, 7, "2"), (11, 10, "4")])
ROAD = [
    marked("jungle_earth", 3, [(3, 4, "44\n.2"), (11, 2, "22"), (8, 11, "44\n.2"), (13, 9, "2")]),
    marked("jungle_earth", 3, [(6, 2, "2222\n...4"), (12, 8, "44\n.2"), (6, 13, "22")]),
    marked("jungle_earth", 3, [(4, 6, ".44.\n4332\n.221"), (12, 3, "4"), (11, 13, "44\n.2")]),
]


def leaves(variant: int) -> np.ndarray:
    """Jungle that nobody walks into: big pointed leaves over dark ones. What crosses the border of the
    tile is the same in every variant."""
    g = LEAF
    img = flat(g[1])
    bright, dull = {"1": g[0], "2": g[1], "3": g[2], "4": g[3]}, {"1": g[0], "2": g[1], "3": mix(g[2], g[1], 0.5), "4": g[2]}
    blade = ("..3..\n.343.\n33432\n33422\n.322.\n..2..", "33...\n4333.\n34433\n.2243\n..122", "...33\n.3334\n33443\n3422.\n221..")
    border = [(14, 0, 0, 1), (6, 13, 1, 0), (11, 12, 2, 0), (13, 6, 0, 1), (0, 11, 1, 0), (15, 12, 0, 1)]
    inside = (((3, 1, 2, 0), (8, 2, 0, 1), (5, 6, 1, 0), (9, 7, 2, 0), (2, 6, 0, 1)), ((2, 2, 0, 1), (7, 1, 1, 0), (9, 5, 0, 0), (4, 7, 2, 0)),
              ((4, 1, 1, 1), (9, 3, 2, 0), (2, 5, 0, 0), (7, 8, 0, 1)), ((3, 3, 0, 0), (8, 2, 0, 1), (4, 8, 2, 1), (9, 7, 1, 0)))[variant]
    for x, y, shape, tone in sorted(border + list(inside), key=lambda v: (v[1] + 4) % T):
        stamp(img, x, y, blade[shape], dull if tone else bright)
    return img


THICKET = [leaves(v) for v in range(4)]


# Stone people walk on ------------------------------------------------------------------------------

def cobbles(variant: int) -> np.ndarray:
    """The village street: small rounded stones, washed pale, with a little moss between a few of them."""
    joint, soft, dim = mix(COB[2], COB[1], 0.55), mix(COB[2], COB[3], 0.6), mix(COB[2], COB[1], 0.18)
    img = flat(COB[2])
    number = 0
    for row, starts in enumerate(((0, 5, 11), (2, 8, 13), (0, 6, 10), (3, 9, 14))):
        y = row * 4
        pixel.rect(img, 0, y + 3, T, 1, joint)
        for k, x in enumerate(starts):
            w = (starts + (starts[0] + T,))[k + 1] - x
            tone = (number * 7 + variant * 5) % 12
            for i in range(w - 1):
                for j in range(3):
                    if tone in (0, 7):
                        pixel.put(img, (x + i) % T, y + j, soft)
                    elif tone == 5:
                        pixel.put(img, (x + i) % T, y + j, dim)
            for j in range(3):
                pixel.put(img, (x + w - 1) % T, y + j, joint)
            pixel.put(img, (x + w - 2) % T, y + 2, joint)
            if tone in (0, 3, 8):
                pixel.put(img, (x + 1) % T, y, COB[4] if tone == 0 else COB[3])
                pixel.put(img, x % T, y, COB[3])
            number += 1
    if variant == 3:
        for x, y in ((5, 3), (6, 3), (7, 3), (12, 9), (12, 10), (1, 13)):
            pixel.put(img, x, y, mix(MOSS[1], COB[1], 0.35))
    return img


CALM_COBBLE = cobbles(1)


def slabs(variant: int) -> np.ndarray:
    """Large old slabs, worn hollow by feet."""
    seam, soft = mix(SLAB[2], SLAB[1], 0.62), mix(SLAB[2], SLAB[3], 0.55)
    img = flat(SLAB[2])
    pixel.rect(img, 0, 9, T, 1, seam)
    pixel.rect(img, 0, 15, T, 1, seam)
    pixel.rect(img, 3, 0, 1, 9, seam)
    pixel.rect(img, 11, 10, 1, 5, seam)
    pixel.rect(img, 4, 0, 12, 1, soft)
    pixel.rect(img, 0, 0, 3, 1, soft)
    pixel.rect(img, 0, 10, 11, 1, soft)
    pixel.rect(img, 12, 10, 4, 1, soft)
    if variant == 1:
        stamp(img, 8, 3, "s..\n.s.\n.ss\n...s", {"s": seam})
        stamp(img, 5, 12, "33", {"3": SLAB[3]})
    elif variant == 2:
        stamp(img, 2, 7, "m.\nmm\nmMm\n.m.", {"m": mix(MOSS[1], SLAB[1], 0.3), "M": MOSS[2]})
        stamp(img, 10, 4, "33.\n.33", {"3": SLAB[3]})
    elif variant == 3:
        for y, x, w in ((3, 7, 6), (4, 6, 8), (5, 8, 5)):
            pixel.rect(img, x, y, w, 1, soft)
        stamp(img, 3, 12, "s", {"s": seam})
    return img


CALM_SLAB = slabs(0)


def treads(variant: int = 0) -> np.ndarray:
    """Four broad steps to a tile, hollow in the middle after so many feet."""
    img = flat(SLAB[2])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, SLAB[4])
        pixel.rect(img, 0, y + 1, T, 1, SLAB[3])
        pixel.rect(img, 0, y + 3, T, 1, WALL[1])
        pixel.rect(img, (y * 3 + 2 + variant * 5) % 11, y + 2, 5, 1, mix(SLAB[2], SLAB[1], 0.3))
        pixel.rect(img, (y * 5 + 4 + variant * 3) % 10, y, 4, 1, SLAB[3])
    return img


# The walls that hold up a terrace ------------------------------------------------------------------

def crown(variant: int) -> np.ndarray:
    """The top of a wall, and the ground nobody gets to: flat stones that moss has almost closed over."""
    img = flat(mix(WALL[2], MOSS[1], 0.45))
    seam = mix(WALL[1], MOSS[0], 0.4)
    pixel.rect(img, 0, 7, T, 1, seam)
    pixel.rect(img, 0, 15, T, 1, seam)
    pixel.rect(img, (4, 11)[variant % 2], 0, 1, 7, seam)
    pixel.rect(img, (12, 3)[variant % 2], 8, 1, 7, seam)
    ink = {"a": MOSS[1], "b": MOSS[2]}
    stamp(img, (6, 1)[variant % 2], 2, ".bb.\nbbab\n.aa.", ink)
    stamp(img, (2, 7)[variant % 2], 10, "bb.\nabb\n.a.", ink)
    return img


FIT = mix(WALL[2], WALL[3], 0.5)  # a slightly paler stone
WARM = mix(WALL[2], WALL[1], 0.3)


def blocks(variant: int, foot: bool) -> np.ndarray:
    """The face of a retaining wall: fitted stones of different width, moss under the coping, ferns in the
    joints, and here and there an old carved wave. The seams meet in every variant."""
    img = flat(WALL[2])
    courses = ((0, 5), (5, 5), (10, 6)) if foot else ((3, 4), (7, 5), (12, 4))
    for c, (y, h) in enumerate(courses):
        starts = ((0, 7), (4, 12), (1, 9))[c if not foot else (c + 1) % 3]
        for k, x in enumerate(starts):
            w = starts[1] - starts[0] if k == 0 else T - starts[1] + starts[0]
            tone = (c * 5 + k * 3 + variant * 4 + foot * 2) % 7
            for i in range(w):
                if tone in (0, 4):
                    pixel.rect(img, (x + i) % T, y, 1, h, FIT if tone == 0 else WARM)
                pixel.put(img, (x + i) % T, y, WALL[3])
                pixel.put(img, (x + i) % T, y + h - 1, WALL[1])
            pixel.rect(img, (x + w - 1) % T, y, 1, h, WALL[1])
            pixel.rect(img, x, y + 1, 1, h - 2, WALL[3])
            pixel.put(img, (x + w - 1) % T, y + h - 1, WALL[0])  # soft corners
    if foot:
        pixel.rect(img, 0, 13, T, 1, WALL[1])
        pixel.rect(img, 0, 14, T, 1, mix(WALL[1], WALL[0], 0.5))
        pixel.rect(img, 0, 15, T, 1, WALL[0])
    else:
        pixel.rect(img, 0, 0, T, 1, SLAB[4])
        pixel.rect(img, 0, 1, T, 1, SLAB[3])
        pixel.rect(img, 0, 2, T, 1, WALL[0])
        pixel.rect(img, 0, 3, T, 1, WALL[1])
        beard = (1, 2, 1, 0, 0, 1, 0, 0, 0, 1, 2, 3, 2, 1, 0, 0) if variant % 3 != 1 else (0, 1, 0, 0) * 4
        for x in range(T):  # moss hangs from the coping, longer in some places
            long_ = beard[(x + variant * 3) % T]
            for j in range(long_):
                pixel.put(img, x, 3 + j, MOSS[1] if j == long_ - 1 else mix(MOSS[1], MOSS[2], 0.6))
    ink = {"0": FERN[0], "1": FERN[1], "2": FERN[2], "3": FERN[3]}
    if variant == 2:
        stamp(img, 3, 5 if foot else 8, "3..2..3\n.32223.\n..313..\n.2.1.2.\n...1...", ink)
    elif variant == 3 and foot:
        for x, h in ((9, 3), (10, 5), (11, 4), (12, 2), (2, 2), (3, 3)):
            pixel.rect(img, x, 13 - h, 1, h, mix(MOSS[1], WALL[1], 0.3))
    elif variant == 3:  # a drain hole with a green beard
        pixel.rect(img, 9, 9, 4, 3, WALL[0])
        pixel.rect(img, 10, 10, 2, 2, "#24242b")
        pixel.rect(img, 10, 12, 2, 4, mix(MOSS[1], WALL[1], 0.4))
    elif variant == 4 and not foot:  # a wave, cut into one long stone
        pixel.rect(img, 1, 8, 14, 7, FIT)
        pixel.rect(img, 1, 8, 14, 1, WALL[3])
        pixel.rect(img, 1, 15, 14, 1, WALL[1])
        stamp(img, 2, 10, "..11....11..\n.1..1..1..1.\n1....11....1\n3333....333.", {"1": WALL[1], "3": WALL[4]})
    return img


FACES, FEET = [blocks(v, False) for v in range(5)], [blocks(v, True) for v in range(4)]


# Cloud, water, the dry bed -------------------------------------------------------------------------

CLOUD_TOP = mix(CLOUD[2], CLOUD[3], 0.5)
HEAPS = ([], [(7, 10, 6.4, 5.4), (12, 13, 3.4, 2.6)], [(10, 7, 4.6, 3.4), (5, 14, 4.2, 2.8)], [(5, 9, 4.4, 3.2)])


def cloud(variant: int, frame: int) -> np.ndarray:
    """The sea of cloud far below: heaps with crests the dawn has touched, and soft hollows behind them. They
    drift by one pixel and back, so slowly that one has to stop to see it."""
    img = flat(CLOUD_TOP)
    y, x = np.mgrid[0:T, 0:T] + 0.5
    if variant in (0, 3):
        for x0, y0, w in ((3, 4, 7), (9, 11, 6)) if variant == 0 else ((6, 14, 8),):
            pixel.rect(img, x0, y0, w, 1, mix(CLOUD_TOP, CLOUD[2], 0.6))
            pixel.rect(img, x0 + 1, y0 + 1, w - 3, 1, mix(CLOUD_TOP, CLOUD[2], 0.6))
    dx = (0, 0, 1, 1)[(frame + variant) % 4]
    for i, (cx, cy, rx, ry) in enumerate(HEAPS[variant]):
        far = steady.hypot((x - cx - dx * (0.6 if i else 1)) / rx, (y - cy) / ry)
        up = y < cy + 0.5
        pixel.paint(img, (steady.hypot((x - cx - dx) / (rx + 1.6), (y - cy) / (ry + 1.8)) < 1) & up & (y < cy - 1), CLOUD[2])
        pixel.paint(img, (far < 1) & up, CLOUD[3])
        pixel.paint(img, (far < 1) & up & (x > cx + rx * 0.45), mix(CLOUD[2], CLOUD[3], 0.75))
        pixel.paint(img, (far < 1) & up & (steady.hypot((x - cx - dx + 0.4) / rx, (y - cy - 1.4) / ry) >= 1) & (x < cx + rx * 0.7), mix(CLOUD[4], DAWN[3], 0.6))
        pixel.paint(img, (far < 1) & up & (y > cy - 1) & ((x + y) % 2 < 1), CLOUD_TOP)
    return img


CLOUDS = [cloud(v, f) for v in range(4) for f in range(4)]
CALM_CLOUD = flat(CLOUD_TOP)
SHALLOW = [water("jungle_water", f, [(1, 3, 6, 0), (8, 11, 5, 2)], [(4, 4, 0), (11, 12, 2)]) for f in range(4)]
RAMP.setdefault("ceiba_deep", [WATER[0], mix(WATER[0], WATER[1], 0.4), mix(WATER[1], WATER[2], 0.12), mix(WATER[2], WATER[3], 0.2), WATER[4]])
DEEP = [water("ceiba_deep", f, [(7, 4, 7, 1), (0, 12, 5, 3)], [(10, 5, 3)]) for f in range(4)]


def bed(variant: int) -> np.ndarray:
    """The floor of the aqueduct without water: long stones under dried mud, cracks, last year's leaves."""
    img = flat(BED[2])
    crack, soft = mix(BED[2], BED[1], 0.55), mix(BED[2], BED[3], 0.6)
    rows = (
        [(2, 4, "c...c\n.ccc.\n...c.\n...cc")],
        [(8, 3, "ssss.\n..sss"), (3, 11, "cc.\n.cc\n..c")],
        [(5, 8, ".lL\nllL\nl.."), (11, 3, "ss")],
        [(3, 3, "cc..c\n.cccc\n..c..\n.cc.."), (10, 12, "sss")],
        [(9, 9, ".oO\nllo\n.l."), (2, 4, "sss\n..ss")],
        [(7, 5, "ss\n.sss"), (12, 12, "c")],
    )[variant]
    ink = {"c": crack, "s": soft, "l": mix(MOSS[1], BED[1], 0.4), "L": MOSS[1], "o": RAMP["hearth"][1], "O": mix(RAMP["hearth"][2], BED[2], 0.4)}
    for x, y, art in rows:
        stamp(img, x, y, art, ink)
    return img


BEDS = [bed(v) for v in range(6)]
RIM = marked("village_slab", 2, [(3, 4, "33"), (11, 9, "1"), (6, 12, "3")])


# Edges ---------------------------------------------------------------------------------------------

STRAIGHT = Bank(0, [0.0] * T, 0.01)
TURF = Bank(2.2, JAGGED, 4)
HEDGE = Bank(1.0, [2.0, 1.0, 0.2, 0, 0, 0.3, 1.2, 2.0, 1.0, 0.2, 0, 0, 0, 0.3, 1.0, 2.0], 5)
FLOOR = {"cobble": lambda f: CALM_COBBLE, "paving": lambda f: CALM_SLAB, "grass": lambda f: CALM_GRASS, "road": lambda f: CALM_ROAD, "pit": lambda f: CALM_CLOUD,
         "deep": lambda f: DEEP[f], "shallow": lambda f: SHALLOW[f], "canal": lambda f: BEDS[5], "stairs": lambda f: treads(), "terrace": lambda f: crown(0)}
SHADE = {"cobble": COB[1], "paving": SLAB[1], "grass": FERN[1], "road": EARTH[2], "pit": CLOUD[1], "stairs": WALL[1], "terrace": WALL[1], "canal": BED[1]}


def parapet(under: str) -> Painter:
    """The rim of a wall from above: a strip of the street behind it, then a thick coping, moss in its joints."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        img = wide(FLOOR[under](frame))
        if under == "pit" and not mask & tiles.N:  # the street above ends in stone here
            pixel.paint(img, yy < 3, SLAB[2])
        back = np.where(mask & tiles.N, -99, 3 - yy)
        body = (d >= 0) & (back <= 0)
        inner = np.where(mask & tiles.N, d, np.minimum(d, yy - 3))
        pixel.over(img, np.where(body[..., None], wide(crown(number % 2)), 0).astype(np.uint8))
        rim = body & (inner < 9)
        pixel.paint(img, rim, SLAB[3])
        joint = rim & ((xx % 8 == 7) & (yy < 12) | (yy % 8 == 7) & (yy >= 12)) & (inner >= 1)
        pixel.paint(img, joint, mix(SLAB[2], SLAB[1], 0.55))
        pixel.paint(img, joint & (inner >= 6), MOSS[1])
        pixel.paint(img, body & (inner >= 9) & (inner < 10), mix(WALL[1], MOSS[0], 0.4))
        pixel.paint(img, body & (inner >= 1) & (inner < 2.2) & ((yy < 7) | (xx < 6)), SLAB[4])
        pixel.paint(img, body & (inner >= 0) & (inner < 1), WALL[0])
        pixel.paint(img, facing(body, -1, 0) | facing(body, 1, 0), WALL[0])
        if under == "pit":
            pixel.paint(img, pixel.shift(body, 0, 1) & ~body, CLOUD[1])
        return img

    return paint


def ring(land: np.ndarray, deep: int = 1) -> np.ndarray:
    return land & ~(pixel.shift(land, deep, 0) & pixel.shift(land, -deep, 0) & pixel.shift(land, 0, deep) & pixel.shift(land, 0, -deep))


DROP = 8


def ledge(ground: str) -> Painter:
    """Where the village ends and the cloud begins: a low curb, and toward us the first stones of the wall
    that goes down and down."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(CALM_CLOUD)
        below = pixel.shift(land, 0, -DROP)
        below[-DROP:] |= land[-1]
        front = land & ~below
        top = land & ~front
        fill(img, top, FLOOR[ground](0))
        curb = ring(top, 4)
        pixel.paint(img, curb, SLAB[3])
        pixel.paint(img, curb & ((XX + YY) % 8 == 6), mix(SLAB[2], SLAB[1], 0.55))
        pixel.paint(img, ring(top, 5) & ~curb, SHADE[ground])
        pixel.paint(img, ring(top), WALL[0])
        lit = facing(top, -1, 0) | facing(top, 0, -1)
        pixel.paint(img, (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1)) & top & ~ring(top), SLAB[4])
        pixel.paint(img, facing(top, 0, 1), SLAB[4])
        pixel.paint(img, front, WALL[2])
        pixel.paint(img, front & pixel.shift(top, 0, 1), WALL[0])
        pixel.paint(img, front & pixel.shift(top, 0, 2) & ~pixel.shift(top, 0, 1), WALL[1])
        pixel.paint(img, front & ((XX % 8 == 3) & (YY % T < 12) | (XX % 8 == 7) & (YY % T >= 12)), WALL[1])
        pixel.paint(img, front & (YY % T == 12), WALL[1])
        pixel.paint(img, front & ((XX * 3 + number) % 11 < 2) & (YY % T > 12), MOSS[1])
        pixel.paint(img, facing(land, 0, 1), WALL[0])
        pixel.paint(img, front & (facing(land, -1, 0) | facing(land, 1, 0)), WALL[0])
        pixel.paint(img, pixel.shift(land, 0, 1) & ~land, CLOUD[1])
        return cut(img)

    return paint


def turf(under: str) -> Painter:
    """Grass that has crept a little way over what lies beside it."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        grass = TURF.distance(mask) > 0
        img = wide(FLOOR[under](0))
        pixel.paint(img, pixel.shift(grass, 0, 1) & ~grass, SHADE[under])
        pixel.over(img, np.where(grass[..., None], wide(CALM_GRASS), 0).astype(np.uint8))
        pixel.paint(img, facing(grass, -1, 0) | facing(grass, 0, -1), FERN[3])
        pixel.paint(img, facing(grass, 1, 0), FERN[1])
        pixel.paint(img, facing(grass, 0, 1), FERN[0])
        return img

    return paint


def square_edge(mask: int, frame: int, number: int) -> np.ndarray:
    """The old square under the tree: long pale border stones between its slabs and the street."""
    d = STRAIGHT.distance(mask)
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    img = wide(CALM_SLAB)
    pixel.paint(img, d < 5, SLAB[3])
    pixel.paint(img, (d < 5) & ((xx + yy) % T == 9) & (d >= 1), mix(SLAB[3], SLAB[1], 0.6))
    pixel.paint(img, d < 1, SLAB[1])
    pixel.paint(img, (d >= 1) & (d < 2), SLAB[4])
    pixel.paint(img, (d >= 4) & (d < 5), mix(SLAB[2], SLAB[1], 0.6))
    return img


def jungle(under: str) -> Painter:
    """A wall of leaves: dark outline, light on the top left, a dark foot and a shadow."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = HEDGE.distance(mask)
        bush = d > 0
        img = wide(FLOOR[under](0))
        below = (pixel.shift(bush, 0, 1) | pixel.shift(bush, 1, 1) | pixel.shift(bush, 0, 2)) & ~bush
        pixel.paint(img, below, SHADE[under])
        pixel.over(img, np.where(bush[..., None], wide(THICKET[number % 4]), 0).astype(np.uint8))
        foot = bush & ~(pixel.shift(bush, 0, -3) | (np.arange(d.shape[0])[:, None] >= d.shape[0] - 3))
        pixel.paint(img, foot & (d > 1), LEAF[1])
        lit = facing(bush, -1, 0) | facing(bush, 0, -1)
        pixel.paint(img, bush & ~lit & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1)), LEAF[3])
        pixel.paint(img, lit | facing(bush, 1, 0) | facing(bush, 0, 1), LEAF[0])
        return img

    return paint


def stair_side(mask: int, frame: int, number: int) -> np.ndarray:
    """Stairs between two walls, with a stone rail on each side."""
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    img = wide(treads(number % 2))
    if not mask & tiles.WEST:
        for x, color in ((0, SLAB[3]), (1, SLAB[4]), (2, SLAB[3]), (3, WALL[0]), (4, WALL[1])):
            pixel.paint(img, xx == x, color)
    if not mask & tiles.E:
        for x, color in ((15, WALL[1]), (14, SLAB[3]), (13, SLAB[4]), (12, WALL[0])):
            pixel.paint(img, xx == x, color)
    return img


def stair_in_cloud(mask: int, frame: int, number: int) -> np.ndarray:
    """The top of the Cloud Stair. Its sides fall away into white."""
    yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
    img = stair_side(mask, frame, number)
    for bit, x in ((tiles.WEST, 0), (tiles.E, 15)):
        if not mask & bit:
            pixel.paint(img, xx == x, WALL[0])
    return img


LIP = 8


def rim_by_canal(under: str) -> Painter:
    """The stone rim of a channel. Where the bed lies in front of it, its inner face shows, with the line
    the water left."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(RIM)
        fill(img, ~land, FLOOR[under](frame))
        front = land & ~pixel.shift(land, 0, -(T - LIP))
        top = land & ~front
        pixel.paint(img, top & (XX % T == 15), mix(SLAB[2], SLAB[1], 0.6))
        pixel.paint(img, top & (XX % T == 0), SLAB[3])
        edge = ring(top)
        pixel.paint(img, ring(top, 2) & ~edge, SLAB[3])
        pixel.paint(img, edge, SLAB[4])
        pixel.paint(img, facing(land, 1, 0) & top, SLAB[1])
        pixel.paint(img, front, WALL[2])
        pixel.paint(img, front & pixel.shift(top, 0, 1), WALL[0])
        pixel.paint(img, front & ((XX + 4) % 8 == 0), WALL[1])
        pixel.paint(img, front & ~pixel.shift(land, 0, -4), mix(WALL[1], MOSS[1], 0.35))
        pixel.paint(img, front & ~pixel.shift(land, 0, -4) & pixel.shift(land, 0, -3), mix(BED[3], WALL[3], 0.5))
        pixel.paint(img, facing(land, 0, 1), WALL[0])
        # What the rim throws on the bed.
        shade = (pixel.shift(land, 1, 0) | pixel.shift(land, 2, 0) | pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2)) & ~land
        if under == "canal":
            pixel.paint(img, shade, BED[1])
        return cut(img)

    return paint


def joint_by_rim(ground: str) -> Painter:
    """A floor that ends at the rim of a channel: one dark joint."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(FLOOR[ground](0))
        pixel.paint(img, ring(land), mix(SLAB[1], SLAB[0], 0.3) if ground == "paving" else SHADE[ground])
        return cut(img)

    return paint


KERB = Bank(1.0, [0] * T, 5)


def basin(ground: str, under: str) -> Painter:
    """A stone basin full of water: a rounded curb with a wet inner face, and ripples that come and go."""
    pond = {"deep": DEEP, "shallow": SHALLOW}[under]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = KERB.distance(mask)
        yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
        img = wide(pond[frame])
        land = d > 0
        below = pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2) | pixel.shift(land, 0, 3)
        pixel.paint(img, (d > -3 - frame % 2) & ((xx + yy * 3 + frame) % 7 < 4), mix(WATER[2], WATER[3], 0.45))
        pixel.paint(img, pixel.shift(below, 0, 1) & ~land, WATER[0])
        pixel.paint(img, below & ~land, WALL[1])
        pixel.paint(img, below & ~land & (xx % 8 == 3), WALL[0])
        pixel.over(img, np.where(land[..., None], wide(FLOOR[ground](0)), 0).astype(np.uint8))
        pixel.paint(img, land & (d < 6), SHADE[ground])
        pixel.paint(img, land & (d < 5), SLAB[3])
        pixel.paint(img, land & (d < 5) & ((xx + yy) % 8 == 6), mix(SLAB[2], SLAB[1], 0.6))
        pixel.paint(img, land & (d < 1.2), SLAB[4])
        return img

    return paint
