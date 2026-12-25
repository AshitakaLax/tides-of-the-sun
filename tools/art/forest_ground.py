"""The ground of Mistwood Isle outdoors: jungle floor, trodden earth with roots, mossy slabs, black sand,
basalt cliffs, treetops and the misty depth, and the edges between them. Used by make_tiles_mistwood.py.

The floor is calm and of a middle green, so that people stand out. What nobody can walk on is darker (treetops,
rock) or much paler (the mist in the depth).
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import palette
import pixel
import steady
import tiles
from ground import marked, stamp
from shipwright import chance
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
FLOOR, MOSS, TREES, ROCK, SLAB, EARTH, SAND, SEA, POOL, MIST = (RAMP[n] for n in (
    "jungle_floor", "moss_top", "treetops", "basalt", "temple_stone", "jungle_earth", "black_sand", "mist_sea", "mist_shallow", "mist_deep"))
BARK, FERN, STONE = RAMP["jungle_bark"], RAMP["fern"], RAMP["wet_stone"]
YY, XX = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]


# Textures ------------------------------------------------------------------------------------------

BLADE, TUFT, CLOVER = "3.\n13", "3..3\n1313\n.11.", ".3.\n313\n.1."
LITTER = {"b": mix(FLOOR[1], EARTH[2], 0.45), "B": mix(FLOOR[2], EARTH[3], 0.5), "m": mix(FLOOR[3], RAMP["mossy"][2], 0.35), "M": mix(FLOOR[2], RAMP["mossy"][2], 0.3)}
GRASS = [
    marked("jungle_floor", 2, [(3, 4, BLADE), (11, 9, "1"), (7, 13, "3")]),
    marked("jungle_floor", 2, [(10, 3, BLADE), (4, 11, BLADE), (13, 13, "1")]),
    marked("jungle_floor", 2, [(6, 5, TUFT), (12, 12, BLADE), (1, 14, "1")]),
    marked("jungle_floor", 2, [(2, 9, CLOVER), (9, 3, BLADE), (12, 7, "1")]),
    marked("jungle_floor", 2, [(5, 10, "Bb\n.b"), (11, 4, BLADE), (2, 3, "1")], LITTER),
    marked("jungle_floor", 2, [(5, 5, ".MMM.\nMMmMM\nMMMMM\n.MMM."), (12, 12, BLADE)], LITTER),
    marked("jungle_floor", 2, [(9, 9, TUFT), (3, 3, BLADE), (5, 13, "3")]),
    marked("jungle_floor", 2, [(12, 3, "3"), (4, 7, "1"), (9, 13, BLADE)]),
]
CLIFF_TOP = [
    marked("moss_top", 2, [(3, 4, "3.\n13"), (11, 10, "4.\n34"), (7, 13, "1")]),
    marked("moss_top", 2, [(8, 3, ".333.\n33433\n.333."), (3, 11, "1"), (13, 13, "3")]),
    marked("moss_top", 2, [(5, 8, "4.\n34"), (12, 5, "3.\n13"), (1, 2, "1"), (9, 13, "33")]),
    marked("moss_top", 2, [(10, 7, "33\n.1"), (3, 13, "3")]),
]
PEBBLE = "33\n.1"
ROOT = {"r": BARK[2], "R": BARK[3], "d": EARTH[1]}
ROAD = [
    marked("jungle_earth", 2, [(3, 4, PEBBLE), (11, 11, "11"), (13, 3, "3")]),
    marked("jungle_earth", 2, [(9, 3, "111"), (4, 10, "3"), (12, 13, PEBBLE)]),
    marked("jungle_earth", 2, [(6, 7, "1"), (12, 5, "3"), (2, 12, "11")]),
    marked("jungle_earth", 2, [(2, 5, "RR........\n.rRRr.....\n.ddrrRRr..\n...dddrrRR\n......dddd"), (12, 13, "1")], ROOT),
    marked("jungle_earth", 2, [(8, 6, "3"), (3, 13, "1"), (13, 10, "11")]),
    marked("jungle_earth", 2, [(5, 3, "...RR\n..Rrd\n.Rrd.\nRrd..\nrd...\nr...."), (12, 11, PEBBLE)], ROOT),
]
BLACK_SAND = [
    marked("black_sand", 2, [(3, 4, "1"), (11, 9, "3"), (6, 13, "1")]),
    marked("black_sand", 2, [(2, 5, "..111...\n11...11.\n......33"), (12, 12, "3")]),
    marked("black_sand", 2, [(9, 3, "3"), (4, 10, "11"), (13, 13, "4")]),
    marked("black_sand", 2, [(7, 9, "..111...\n11...11.\n......33"), (3, 3, "3"), (13, 4, "1")]),
    marked("black_sand", 2, [(5, 6, ".w.\nwpw\n.11"), (12, 12, "1"), (2, 13, "3")], {"w": "#ece9df", "p": "#d9a09a"}),
]
CALM = {
    "grass": marked("jungle_floor", 2, [(4, 6, BLADE), (12, 12, "1")]),
    "cliff_top": marked("moss_top", 2, [(5, 6, "1"), (12, 9, "3")]),
    "road": marked("jungle_earth", 2, [(4, 7, "1"), (11, 10, "3")]),
    "sand": marked("black_sand", 2, [(3, 5, "1"), (11, 11, "3")]),
}


def waves(ramp: str, frame: int, dashes: list[tuple[int, int, int, int]], glints: list[tuple[int, int, int]]) -> np.ndarray:
    """Water with short dashes that stretch, drift and shrink. A dash is x, y, length and phase."""
    c = RAMP[ramp]
    img = marked(ramp, 2, [])
    lit, low = mix(c[2], c[3], 0.5), mix(c[2], c[1], 0.55)
    for x, y, length, phase in dashes:
        step = (frame + phase) % 4
        size = max(2, length - (0, 2, 4, 2)[step])
        x += (0, 1, 2, 1)[step]
        for i in range(size):
            pixel.put(img, (x + i) % T, y, lit)
            pixel.put(img, (x + i + 1) % T, (y + 1) % T, low)
    for x, y, when in glints:
        if frame == when:
            pixel.put(img, x, y, c[4])
            pixel.put(img, (x + 1) % T, y, c[3])
    return img


DEEP = [waves("mist_sea", f, [(7, 4, 7, 1), (0, 12, 5, 3)], [(10, 4, 3)]) for f in range(4)]
SHALLOW = [waves("mist_shallow", f, [(1, 3, 6, 0), (8, 11, 6, 2)], [(4, 3, 0), (12, 7, 2)]) for f in range(4)]

PUFFS = ("", "", """
.....333......
...3333333.33.
..333333333333
.3.3.3.3.3.3.3
""", """
...11.........
.111111..111..
11111111111111
.1.1.1.1.1.1.1
""")


def depth(variant: int, frame: int) -> np.ndarray:
    """Mist far below, seen from above. Now and then a bank of it swells and sinks a little."""
    rows = PUFFS[variant].strip("\n").split("\n")
    x = (0, 1, 2, 1)[(frame + variant) % 4]
    return marked("mist_deep", 2, [(1 + x if i % 2 else 2 - x // 2, 5 + variant + i, row) for i, row in enumerate(rows)])


def drop(mask: int, frame: int, number: int) -> np.ndarray:
    """The depth beside high ground: a dark wall that goes down and is lost in the mist."""
    img = wide(CALM["pit"])
    away = np.full(img.shape[:2], 99.0)
    for bit, d, reach in ((tiles.N, YY, 1.0), (tiles.S, 15 - YY, 5.0), (tiles.WEST, XX, 1.9), (tiles.E, 15 - XX, 2.9)):
        if not mask & bit:
            away = np.minimum(away, d * reach)
    for corner, a, b, dx, dy in ((tiles.NW, tiles.N, tiles.WEST, XX, YY), (tiles.NE, tiles.N, tiles.E, 15 - XX, YY),
                                 (tiles.SE, tiles.S, tiles.E, 15 - XX, 15 - YY), (tiles.SW, tiles.S, tiles.WEST, XX, 15 - YY)):
        if mask & a and mask & b and not mask & corner:
            away = np.minimum(away, steady.hypot(dx, dy) * 1.9)
    grain = (XX + YY) % 2
    pixel.paint(img, away < 15, MIST[1])
    pixel.paint(img, (away >= 11) & (away < 15) & (grain == 0), MIST[2])
    pixel.paint(img, away < 7, MIST[0])
    pixel.paint(img, (away >= 5) & (away < 8.5) & (grain == 1), MIST[1])
    pixel.paint(img, (away < 5) & (XX % T % 5 == 0) & (away > 0), mix(MIST[0], ROCK[1], 0.5))
    pixel.paint(img, away < 2, mix(MIST[0], ROCK[1], 0.6))
    return img


CALM["pit"] = marked("mist_deep", 2, [])
WALL = pixel.new(T, T)  # the wall that goes down from the brink, seen from above
pixel.rect(WALL, 0, 0, T, T, mix(MIST[0], ROCK[1], 0.6))
CALM["deep"], CALM["shallow"] = DEEP[0], SHALLOW[0]


def basalt(variant: int) -> np.ndarray:
    """Columns of wet black rock, three to a tile, broken off at different heights with moss on the ledges.
    The columns run through from tile to tile, so that a face of any width and height can be built."""
    img = pixel.new(T, T)
    tones = (ROCK[2], mix(ROCK[2], ROCK[1], 0.5), mix(ROCK[2], ROCK[3], 0.22))
    for k, (x, w) in enumerate(((0, 5), (5, 6), (11, 5))):
        base = tones[k]
        pixel.rect(img, x, 0, w, T, base)
        pixel.rect(img, x, 0, 1, T, mix(base, ROCK[3], 0.6))
        pixel.rect(img, x + w - 2, 0, 1, T, mix(base, ROCK[1], 0.6))
        pixel.rect(img, x + w - 1, 0, 1, T, ROCK[0] if k != 1 else mix(ROCK[0], ROCK[1], 0.4))
        # Where one piece of the column stands on the next: a lit rim over a dark crack, both bent.
        for y in ((3 + variant * 5 + k * 6) % T, (11 + variant * 3 + k * 7) % T if (variant + k) % 3 == 0 else None):
            if y is None:
                continue
            for i in range(w - 1):
                bend = (0, 1, 1, 1, 0, 0)[i]
                pixel.put(img, x + i, (y + bend) % T, ROCK[0])
                pixel.put(img, x + i, (y + bend + 1) % T, ROCK[3] if i < w - 2 else ROCK[2])
    moss = {"a": RAMP["mossy"][0], "b": mix(RAMP["mossy"][1], TREES[2], 0.4), "c": RAMP["mossy"][1], "w": ROCK[4], "v": mix(ROCK[3], POOL[3], 0.5)}
    if variant == 1:
        stamp(img, 5, 5, ".cc..\ncbbc.\nbbabb\n.b.a.\n.b...", moss)
    elif variant == 2:
        stamp(img, 1, 1, "w\nw\nv\nv\n.\nv\nw", moss)
    elif variant == 3:
        stamp(img, 10, 8, ".cc.\ncbba\nbab.\n.b.b\n...b", moss)
    elif variant == 4:
        stamp(img, 6, 0, "vw\nvw\nvv\nwv\nvw\n.v\nvv\nwv\nvv\nvw\nvv\n.w\nvw\nvv\nwv\nvw", moss)
    elif variant == 5:
        stamp(img, 12, 3, "w\nv\nv\n.\nv", moss)
        stamp(img, 0, 10, "cc.\nbbc\nab.", moss)
    return img


CLIFF = [basalt(v) for v in (0, 1, 2, 3, 0, 5, 1, 4)]
FACE_ROCK = basalt(0)  # edges repeat side by side, so they show the plainest of the faces


def slabs(variant: int) -> np.ndarray:
    """Old paving of the Tidewrights: large worn stones with moss in the joints. Every variant ends in a joint
    below and to the right, so any of them fits beside any other."""
    img = pixel.new(T, T)
    base, warm, cool = mix(SLAB[2], SLAB[3], 0.25), mix(SLAB[2], SLAB[3], 0.55), mix(SLAB[2], STONE[2], 0.55)
    layout = (((0, 0, 16, 16),), ((0, 0, 16, 8), (0, 8, 16, 8)), ((0, 0, 8, 16), (8, 0, 8, 16)), ((0, 0, 16, 8), (0, 8, 8, 8), (8, 8, 8, 8)),
              ((0, 0, 16, 16),), ((0, 0, 9, 9), (9, 0, 7, 9), (0, 9, 16, 7)), ((0, 0, 16, 16),))[variant]
    green = mix(RAMP["mossy"][1], SLAB[1], 0.35)
    for i, (x, y, w, h) in enumerate(layout):
        pixel.rect(img, x, y, w, h, (base, warm, cool)[(i + variant) % 3])
        pixel.rect(img, x, y, w - 1, 1, mix(base, SLAB[4], 0.45))
        pixel.rect(img, x, y, 1, h - 1, mix(base, SLAB[4], 0.3))
        pixel.rect(img, x, y + h - 1, w, 1, SLAB[1])
        pixel.rect(img, x + w - 1, y, 1, h, SLAB[1])
        for px, py in ((x + 1, y + h - 1), (x + 2, y + h - 1), (x + w - 1, y + h - 2), (x + w - 1, y + 1), (x + w - 3, y + h - 1)):
            pixel.put(img, px, py, green)
        pixel.put(img, x + w - 1, y + h - 1, SLAB[0])
        pixel.put(img, x + w - 2, y + h - 2, mix(green, SLAB[2], 0.4))
    if variant == 0:
        stamp(img, 5, 5, "1.\n.1\n.11\n...1", {"1": SLAB[1]})
    elif variant == 4:  # half a wave, carved long ago
        stamp(img, 4, 4, "..1111..\n.1....1.\n1..11..1\n1.1..1.1\n1.1....1\n1..11111", {"1": mix(SLAB[1], SLAB[2], 0.35)})
    elif variant == 2:
        stamp(img, 2, 9, "gg\ngG\n.g", {"g": RAMP["mossy"][1], "G": RAMP["mossy"][2]})
    return img


PAVING = [slabs(v) for v in (0, 1, 2, 3, 0, 1, 5, 4)]
CALM["paving"] = slabs(6)


def mossy_steps(variant: int) -> np.ndarray:
    """Two broad steps to a tile: a pale worn tread, its lit front rim, a dark riser with moss in the corners."""
    img = pixel.new(T, T)
    green, soft = RAMP["mossy"][1], RAMP["mossy"][2]
    for k in range(2):
        y = k * 8
        pixel.rect(img, 0, y, T, 5, mix(SLAB[3], SLAB[2], 0.35))
        pixel.rect(img, 0, y, T, 1, mix(SLAB[2], SLAB[1], 0.4))
        pixel.rect(img, 0, y + 4, T, 1, mix(SLAB[3], SLAB[4], 0.55))
        pixel.rect(img, 0, y + 5, T, 2, SLAB[1])
        pixel.rect(img, 0, y + 7, T, 1, SLAB[0])
        joint = (4 + variant * 5 + k * 7) % 16
        pixel.rect(img, joint, y + 1, 1, 6, SLAB[1])
        pixel.put(img, joint, y + 5, SLAB[0])
        pixel.put(img, joint, y + 6, SLAB[0])
        x = (joint + 5 + variant * 3) % 12
        for i in range(2 + (variant + k) % 3):
            pixel.put(img, x + i, y + 6, green)
            pixel.put(img, x + i, y + 7, mix(green, SLAB[0], 0.5))
        if (variant + k) % 2:
            pixel.put(img, x + 1, y + 5, soft)
            pixel.put(img, x + 2, y + 4, green)
    return img


STAIRS = [mossy_steps(v) for v in range(4)]


def rope_planks(variant: int) -> np.ndarray:
    """Boards of a rope bridge, laid across the way north, with a dark gap after each."""
    w = RAMP["woven"]
    dark = mix(BARK[0], TREES[0], 0.5)
    img = pixel.new(T, T)
    for i in range(4):
        y = i * 4
        tone = (mix(w[2], BARK[3], 0.45), mix(w[2], BARK[3], 0.7), mix(w[2], BARK[3], 0.3), mix(w[1], BARK[3], 0.4))[(i + variant) % 4]
        pixel.rect(img, 0, y, T, 3, tone)
        pixel.rect(img, 0, y, T, 1, mix(tone, w[3], 0.55))
        pixel.rect(img, 0, y + 2, T, 1, mix(tone, BARK[1], 0.45))
        pixel.rect(img, 0, y + 3, T, 1, dark)
        for x in ((i * 5 + variant * 3) % 13, (i * 9 + variant * 7 + 6) % 13):
            pixel.rect(img, x, y + 1, 3, 1, mix(tone, BARK[1], 0.35))
    if variant == 2:
        pixel.rect(img, 5, 5, 3, 2, dark)
    elif variant == 3:
        stamp(img, 10, 9, "gg\n.g", {"g": RAMP["mossy"][1]})
    return img


PLANKS = [rope_planks(v) for v in (0, 1, 0, 2, 1, 3)]


def treetops(variant: int) -> np.ndarray:
    """The roof of the jungle from above: round heads of leaves in the dark. The heads that cross the border of
    a tile are the same in every variant."""
    t = RAMP["treetops"]
    img = marked("treetops", 0, [])
    yy, xx = np.mgrid[0:T, 0:T]
    border = [(0, 1, 5.4, 0), (8, 15, 5.0, 1), (15.5, 9, 5.0, 1)]
    inside = (((7.5, 7, 4.8, 0),), ((8, 6.5, 4.4, 1),), ((6, 6, 3.4, 0), (10.5, 9, 3.2, 1)), ((7.5, 7.5, 4.6, 0),))[variant]
    leaf = chance(xx // 2, yy // 2, 5) / 255 - 0.5
    fine = chance(xx, yy, 9)
    rounds = [(x, y + dy, r, tone) for x, y, r, tone in border + list(inside) for dy in (-T, 0, T)]
    for cx, cy, r, tone in sorted(rounds, key=lambda one: one[1]):
        dx = (xx + 0.5 - cx + T / 2) % T - T / 2
        dy = yy + 0.5 - cy
        far = steady.hypot(dx, dy * 1.05) + leaf * 1.8
        mask = far <= r
        lit = -(dx * 0.55 + dy * 0.95) / r + leaf * 0.7
        pixel.paint(img, mask, t[1])
        pixel.paint(img, mask & (lit > -0.35), mix(t[1], t[2], 0.6 if tone else 1.0))
        pixel.paint(img, mask & (lit > 0.5), mix(t[2], t[3], 0.35 if tone else 0.75))
        pixel.paint(img, mask & (lit > 0.95) & (fine < 130), t[3])
        pixel.paint(img, mask & (lit < -0.8), t[0])
    if variant == 3:
        stamp(img, 6, 5, "o.\noO", {"o": RAMP["orchid"][1], "O": RAMP["orchid"][2]})
    return img


THICKET = [treetops(v) for v in (0, 1, 2, 0, 1, 3, 2, 1)]


# Outlines ------------------------------------------------------------------------------------------

SMOOTH = [0, 0.3, 0.7, 1.0, 1.1, 1.0, 0.6, 0.1, -0.3, -0.7, -1.0, -1.1, -1.0, -0.7, -0.4, -0.1]
JAGGED = [0, 1, 0, 0.9, 2, 0.8, 0, 1, 0, 1.8, 0.9, 0, 1, 2, 0.7, 0]
LUMPS = [2.2, 1.2, 0.5, 0.2, 0, 0.3, 0.9, 1.8, 2.4, 1.2, 0.5, 0, 0, 0.3, 0.9, 1.8]
ROUGH = [0, 0, 1, 1, 0, 0, 0, 1, 1, 2, 1, 0, 0, 0, 1, 0]
SHORE, REEF, TURF, TRACK = Bank(4.6, SMOOTH, 6), Bank(4.2, [-v for v in SMOOTH], 5), Bank(2.2, JAGGED, 4), Bank(2.2, JAGGED[::-1], 4)
BUSHES, STEP, FACE, BRINK, STREAM = Bank(1.0, LUMPS, 5), Bank(1.4, ROUGH, 3), Bank(1.2, ROUGH, 2), Bank(2.4, ROUGH, 3), Bank(3.2, SMOOTH, 5)


def laid(img: np.ndarray, where: np.ndarray, texture: np.ndarray) -> None:
    pixel.over(img, np.where(where[..., None], texture, 0).astype(np.uint8))


def with_south(mask: int) -> int:
    """The same mask as if the ground went on to the south."""
    out = mask | tiles.S
    for corner, side in ((tiles.SE, tiles.E), (tiles.SW, tiles.WEST)):
        out = out | corner if out & side else out & ~corner
    return out


def with_ends(mask: int) -> int:
    """The same mask as if the ground went on to the north and south."""
    out = with_south(mask) | tiles.N
    for corner, side in ((tiles.NE, tiles.E), (tiles.NW, tiles.WEST)):
        out = out | corner if out & side else out & ~corner
    return out


# Low edges: grass, earth, slabs and sand -----------------------------------------------------------

DARK = {"sand": SAND[1], "road": EARTH[1], "paving": SLAB[1], "grass": FLOOR[1], "cliff_top": MOSS[1], "stairs": SLAB[1]}


def turf_over(img: np.ndarray, turf: np.ndarray, ramp: list[str], texture: np.ndarray, shade: str) -> None:
    pixel.paint(img, pixel.shift(turf, 0, 1) & ~turf, shade)
    laid(img, turf, texture)
    pixel.paint(img, facing(turf, -1, 0) | facing(turf, 0, -1), ramp[3])
    pixel.paint(img, facing(turf, 1, 0), ramp[1])
    pixel.paint(img, facing(turf, 0, 1), ramp[0])


def grass_on(under: str) -> Callable[[int, int, int], np.ndarray]:
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(CALM[under])
        turf_over(img, TURF.distance(mask) > 0, FLOOR, wide(CALM["grass"]), DARK[under])
        return img
    return paint


def in_grass(ground: str) -> Callable[[int, int, int], np.ndarray]:
    """A way in the grass: the blades hang over its edge."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(CALM[ground])
        turf_over(img, TRACK.distance(mask) <= 0, FLOOR, wide(CALM["grass"]), DARK[ground])
        return img
    return paint


def worn_into(ground: str, under: str) -> Callable[[int, int, int], np.ndarray]:
    """One dry ground fraying into another."""
    ramp = {"road": EARTH, "paving": SLAB}[ground]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = TRACK.distance(mask)
        img = wide(CALM[under])
        crumbs = (XX * 3 + YY * 5) % 7
        top = (d > 0.8) | ((d > -0.8) & (crumbs < 3))
        pixel.paint(img, pixel.shift(top, 0, 1) & ~top, DARK[under])
        laid(img, top, wide(CALM[ground]))
        pixel.paint(img, top & (d < 1.6) & (crumbs % 2 == 0), ramp[3])
        return img
    return paint


def sand_by_water(mask: int, frame: int, number: int) -> np.ndarray:
    """Black sand, a wet band that is darker still, a line of foam that breathes, then pale water."""
    d = SHORE.distance(mask)
    line = (0.0, 0.9, 1.6, 0.8)[frame]
    img = wide(CALM["sand"])
    pixel.paint(img, d < 4.4, mix(SAND[1], SAND[2], 0.35))
    pixel.paint(img, (d < 4.4) & (d >= 3.6) & ((XX + YY) % 4 < 2), SAND[2])
    pixel.paint(img, d < line + 1.2, SAND[1])
    sea = d < line
    laid(img, sea, wide(SHALLOW[frame]))
    pixel.paint(img, sea & (d > -2.4), mix(POOL[2], POOL[3], 0.5))
    pixel.paint(img, sea & (d <= line - 2.0) & (d > line - 3.0) & ((XX * 2 + YY * 3 + frame) % 9 < 5), POOL[3])
    pixel.paint(img, sea & (d > line - 1.1), POOL[4])
    pixel.paint(img, sea & (d > line - 1.1) & ((XX * 5 + YY * 3) % 11 == frame), POOL[3])
    return img


def reef_edge(mask: int, frame: int, number: int) -> np.ndarray:
    d = REEF.distance(mask)
    img = wide(DEEP[frame])
    half = mix(POOL[1], SEA[2], 0.5)
    pixel.paint(img, d > -2.6, half)
    pixel.paint(img, (d > -2.6) & (d < -1.6) & ((XX + YY * 2 + frame) % 5 < 2), SEA[2])
    pixel.paint(img, d > -0.6, mix(POOL[1], POOL[2], 0.4))
    laid(img, d > 0.8, wide(SHALLOW[frame]))
    pixel.paint(img, (d > 0.8) & (d < 1.9) & ((XX * 3 + YY + frame * 2) % 8 < 3), POOL[3])
    return img


def bank(top: str, water: str) -> Callable[[int, int, int], np.ndarray]:
    """Ground that ends above water: blades of grass, a hand of wet earth or stone, a bright ripple."""
    ramp = {"grass": FLOOR, "paving": SLAB, "cliff_top": MOSS}[top]
    under = {"grass": EARTH, "paving": SLAB, "cliff_top": ROCK}[top]
    sea = {"shallow": POOL, "deep": SEA}[water]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide({"shallow": SHALLOW, "deep": DEEP}[water][frame])
        turf = STREAM.distance(mask) > 0
        earth = turf | pixel.shift(turf, 0, 1) | pixel.shift(turf, 0, 2) | pixel.shift(turf, 0, 3)
        ripple = earth.copy()
        for _ in range(1 + (0, 1, 1, 0)[frame]):
            ripple = pixel.grow(ripple)
        pixel.paint(img, ripple & ~earth, sea[1])
        pixel.paint(img, facing(ripple, 0, 1) & ~earth & ((XX + frame * 3) % 8 < 5), sea[3])
        pixel.paint(img, (facing(ripple, 1, 0) | facing(ripple, -1, 0)) & ~earth & ((YY + frame) % 4 < 2), sea[3])
        pixel.paint(img, earth, under[1])
        pixel.paint(img, earth & ~turf & (XX % 5 == 1), under[2])
        pixel.paint(img, facing(earth, 0, 1) & ~turf, under[0])
        laid(img, turf, wide(CALM[top]))
        pixel.paint(img, facing(turf, -1, 0) | facing(turf, 0, -1), ramp[3])
        pixel.paint(img, facing(turf, 1, 0), ramp[1])
        pixel.paint(img, facing(turf, 0, 1), ramp[0])
        return img
    return paint


# High edges: cliffs, brinks, treetops --------------------------------------------------------------

FRINGE = np.array([9, 10, 9, 10, 12, 10, 9, 10, 9, 12, 11, 9, 10, 12, 10, 9])
ROOTS = np.array([0, 0, 3, 0, 0, 0, 1, 0, 0, 2, 0, 0, 0, 0, 4, 0])


def lip(img: np.ndarray, top: np.ndarray, ramp: list[str], number: int) -> None:
    """The southern end of high ground: a fringe over a rim of stone, and a dark line from which roots hang."""
    at = XX % T
    fringe = FRINGE[at]
    low = top & (YY >= fringe)
    pixel.paint(img, low & (YY < 13), ROCK[2])
    pixel.paint(img, low & (YY == 13), ROCK[3])
    pixel.paint(img, low & (YY == 13) & (at % 5 == number % 5), ROCK[4])
    pixel.paint(img, low & (YY > 13), ROCK[0])
    pixel.paint(img, low & (YY == fringe), ramp[0])
    pixel.paint(img, top & (YY == fringe - 1), ramp[1])
    pixel.paint(img, top & (YY == fringe - 2), ramp[3])
    pixel.paint(img, low & (YY < fringe + ROOTS[at]) & (YY > fringe), ramp[1])


def brow(top: str) -> Callable[[int, int, int], np.ndarray]:
    """High ground beside a cliff. Above the rock it ends in a lip; at the foot of the rock lies its shadow."""
    ramp = {"grass": FLOOR, "cliff_top": MOSS, "road": EARTH, "paving": SLAB}[top]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(CALM[top])
        shade = np.zeros((T + 2 * PAD, T + 2 * PAD), bool)
        if not mask & tiles.N:
            shade |= YY < 2 + (XX % T % 5 == 2)
        if not mask & tiles.WEST:
            shade |= XX < 2 + (YY % T % 5 == 1)
        pixel.paint(img, shade, DARK[top])
        lip(img, np.full_like(shade, not mask & tiles.S), ramp, number)
        return img
    return paint


def raised(mask: int, frame: int, number: int) -> np.ndarray:
    """A ledge or knoll of moss standing in the grass, with a rim of stone all around."""
    d = STEP.distance(with_south(mask))
    img = wide(CALM["grass"])
    top = d > 0
    pixel.paint(img, pixel.shift(top, 1, 1) & ~top, FLOOR[0])
    pixel.paint(img, pixel.shift(top, 2, 1) & ~top & ~pixel.shift(top, 1, 1), FLOOR[1])
    laid(img, top, wide(CALM["cliff_top"]))
    pixel.paint(img, top & (d < 2.4), ROCK[3])
    pixel.paint(img, top & (d < 1.4), ROCK[2])
    pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), ROCK[4])
    pixel.paint(img, facing(top, 1, 0), ROCK[0])
    pixel.paint(img, (d >= 2.4) & (d < 3.4) & ((XX + YY * 3) % 5 < 3), MOSS[3])
    lip(img, top & (not mask & tiles.S), MOSS, number)
    return img


def brink(top: str) -> Callable[[int, int, int], np.ndarray]:
    """Ground that ends above the misty depth: a rim, a hand of dark rock, and nothing."""
    ramp = {"grass": FLOOR, "cliff_top": MOSS, "paving": SLAB, "road": EARTH}[top]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(WALL)
        turf = BRINK.distance(with_south(mask)) > 0
        rock = pixel.grow(turf) | pixel.shift(turf, 1, 1) | pixel.shift(turf, 0, 2)
        pixel.paint(img, rock, ROCK[1])
        pixel.paint(img, facing(rock, -1, 0), ROCK[2])
        pixel.paint(img, facing(rock, 1, 0) | facing(rock, 0, 1), ROCK[0])
        laid(img, turf, wide(CALM[top]))
        pixel.paint(img, facing(turf, -1, 0) | facing(turf, 0, -1), ramp[3])
        pixel.paint(img, facing(turf, 1, 0) | facing(turf, 0, 1), ramp[0])
        lip(img, turf & (not mask & tiles.S), ramp, number)
        return img
    return paint


def cliff_foot(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The lowest row of a rock face, and its ends. To the north there is always more rock or high ground."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        stone = FACE.distance(with_ends(mask)) > 0
        ends = not mask & tiles.S
        img = wide(WALL if under == "pit" else CALM[under])
        col = XX % T
        foot = np.array([13, 13, 14, 13, 12, 14, 14, 15, 14, 14, 13, 12, 13, 14, 14, 12])[col]
        wet = under in ("shallow", "deep", "pit")
        if ends and not wet:
            stone &= YY < foot
        if not wet:
            shade = (pixel.shift(stone, 1, 1) | pixel.shift(stone, 0, 1) | pixel.shift(stone, 1, 0) | pixel.shift(stone, 2, 1)) & ~stone
            pixel.paint(img, shade, DARK[under])
        laid(img, stone, wide(FACE_ROCK))
        pixel.paint(img, facing(stone, -1, 0), ROCK[3])
        pixel.paint(img, facing(stone, 1, 0), ROCK[0])
        if ends and under == "pit":
            # The rock goes on down into the mist.
            pixel.paint(img, stone & (YY >= 4) & ((XX + YY * 2) % 4 == 0), MIST[0])
            pixel.paint(img, stone & (YY >= 9) & ((XX + YY) % 2 == 0), MIST[0])
            pixel.paint(img, stone & (YY >= 13), MIST[0])
        elif ends and wet:
            sea = {"shallow": POOL, "deep": SEA}[under]
            pixel.paint(img, stone & (YY >= 11), mix(ROCK[1], sea[1], 0.5))
            pixel.paint(img, YY >= 14, sea[1])
            pixel.paint(img, (YY == 13) & (col % 8 != 3), sea[4])
            pixel.paint(img, (YY == 14) & (col % 7 < 3), sea[3])
        elif ends:
            pixel.paint(img, stone & (YY > foot - 3) & ((XX + YY) % 4 > 0), ROCK[1])
            pixel.paint(img, facing(stone, 0, 1), ROCK[0])
            for x, y in ((3, 13), (12, 12)):
                body = (abs(XX - x) <= 1) & (abs(YY - y) <= 1) & stone.any(axis=0)[None, :]
                pixel.paint(img, body, ROCK[2])
                pixel.paint(img, body & (YY == y - 1) & (XX < x + 1), RAMP["mossy"][2] if x == 3 else ROCK[3])
                pixel.paint(img, body & (YY == y + 1), ROCK[0])
        return img
    return paint


HEM = np.array([10, 11, 12, 12, 11, 10, 8, 7, 8, 10, 11, 12, 11, 9, 8, 9])
HERBS = np.array([15, 14, 13, 14, 15, 15, 14, 15, 15, 13, 12, 13, 14, 15, 14, 15])


def forest_edge(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The border of the jungle. From the south one looks in under the leaves: dark, with trunks, and ferns in
    front. From the other sides one sees round heads of leaves with the light on them."""
    t = RAMP["treetops"]
    hanging = under in ("deep", "shallow", "pit", "cliff")

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide({"cliff": FACE_ROCK, "pit": WALL}.get(under, CALM.get(under)))
        d = BUSHES.distance(with_south(mask))
        open_south = np.zeros_like(d, bool)
        open_south[:] = not mask & tiles.S
        col = XX % T
        inside = d > 0
        leaves = inside & (~open_south | (YY < HEM[col]))
        below = inside & (d > 1) & open_south & (YY >= HEM[col])
        if hanging:
            if under == "pit":
                pixel.paint(img, below & (YY < 14), ROCK[1])
                pixel.paint(img, below & (YY < HEM[col] + 2), ROCK[0])
                pixel.paint(img, below & (YY >= 12), mix(MIST[0], ROCK[1], 0.6))
            elif under == "cliff":
                pixel.paint(img, below & (YY < HEM[col] + 3), ROCK[0])
                for x, long in ((2, 5), (9, 4), (12, 6)):
                    pixel.paint(img, below & (col == x) & (YY < HEM[col] + long), t[2])
            else:
                sea = {"deep": SEA, "shallow": POOL}[under]
                pixel.paint(img, below, t[0])
                pixel.paint(img, below & (YY >= 13), sea[1])
                pixel.paint(img, below & (YY == 14) & (col % 6 < 4), sea[3])
        else:
            pixel.paint(img, (pixel.shift(inside, 1, 1) | pixel.shift(inside, 1, 0) | pixel.shift(inside, 2, 1)) & ~inside, DARK[under])
            pixel.paint(img, below, t[0])
            for x, w in ((2, 2), (11, 3)):
                trunk = below & (col >= x) & (col < x + w)
                pixel.paint(img, trunk, BARK[1])
                pixel.paint(img, trunk & (col == x), BARK[2])
            herbs = below & (YY >= HERBS[col])
            pixel.paint(img, herbs, mix(FERN[0], FERN[1], 0.5))
            pixel.paint(img, herbs & (YY == HERBS[col]) & (col % 2 == 0), FERN[1])
        laid(img, leaves, wide(THICKET[number % 3]))
        lit = facing(leaves, -1, 0) | facing(leaves, 0, -1)
        low = facing(leaves, 1, 0) | facing(leaves, 0, 1)
        inner = leaves & ~lit & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1))
        speck = chance(XX % T // 2, YY % T // 2, 3) < 150
        pixel.paint(img, inner, t[3])
        pixel.paint(img, inner & speck, t[4])
        pixel.paint(img, leaves & ~inner & ~lit & pixel.shift(inner, 1, 1) & speck, t[3])
        hem = leaves & ~low & (pixel.shift(low, 0, -1) | pixel.shift(low, 0, -2))
        pixel.paint(img, hem, t[1])
        pixel.paint(img, hem & speck, t[2])
        pixel.paint(img, lit | low, t[0])
        return img
    return paint


# Built things: steps and bridges -------------------------------------------------------------------

def curb(mask: int, frame: int, number: int) -> np.ndarray:
    """Stone blocks along both sides of a stair. They reach to the border of the tile, so it does not matter
    what lies beside them."""
    img = wide(mossy_steps(number % 4))
    p, far = PAD, T + 2 * PAD
    for left in (True, False):
        if mask & (tiles.WEST if left else tiles.E):
            continue
        x = p if left else p + T - 5
        pixel.rect(img, x, 0, 5, far, SLAB[3])
        pixel.rect(img, x, 0, 1, far, mix(SLAB[0], SLAB[1], 0.4) if left else SLAB[4])
        pixel.rect(img, x + 4, 0, 1, far, SLAB[0])
        pixel.rect(img, x + 1, 0, 1, far, SLAB[4] if left else SLAB[3])
        pixel.rect(img, x + 3, 0, 1, far, SLAB[2])
        pixel.rect(img, x + 1, p + 7, 3, 1, SLAB[1])
        pixel.rect(img, x + 1, p + 8, 3, 1, SLAB[4])
        for y in (2, 3, 12):
            pixel.put(img, x + 1 + (y + number) % 3, p + y, RAMP["mossy"][1 + y % 2])
        pixel.rect(img, x + 5 if left else x - 1, 0, 1, far, SLAB[1])
    return img


def rope_bridge(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The sides of a bridge or plank walk. Over the depth and the rock it hangs on ropes; on the shore it has a
    beam at each side and posts in front."""
    rope = RAMP["woven"]
    dry = under in ("sand", "grass", "road")

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(FACE_ROCK if under == "cliff" else {"deep": DEEP, "shallow": SHALLOW}[under][frame] if under in ("deep", "shallow") else CALM[under])
        p, far = PAD, T + 2 * PAD
        boards = np.ones((far, far), bool)
        west, east = not mask & tiles.WEST, not mask & tiles.E
        ragged = np.array([0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 1])[YY % T]
        if west:
            boards &= XX >= 3 + ragged
        if east:
            boards &= XX < 13 - ragged
        shade = (pixel.shift(boards, 1, 1) | pixel.shift(boards, 2, 2)) & ~boards
        pixel.paint(img, shade, {"pit": MIST[1], "cliff": ROCK[0], "deep": SEA[1], "shallow": POOL[1]}.get(under) or DARK[under])
        laid(img, boards, wide(rope_planks(0)))
        if not mask & tiles.S and not dry:
            pixel.rect(img, 0, p + 12, far, 4, BARK[0])
            for x in (3, 11):
                pixel.rect(img, p + x, p + 11, 2, 5, BARK[2])
        for on, x in ((west, 1), (east, 14)):
            if not on:
                continue
            for y in range(far):
                at = (y - p) % T
                sag = 1 if 5 <= at <= 11 else 0
                px = p + x + (sag if x == 1 else -sag)
                pixel.put(img, px, y, rope[3] if at % 3 else rope[1])
                pixel.put(img, px + 1, y, rope[0] if at % 3 else rope[1])
            for y in (1, 9):  # Knots that hold the boards.
                pixel.rect(img, p + (1 if x == 1 else 12), p + y, 3, 1, rope[2])
                pixel.rect(img, p + (1 if x == 1 else 12), p + y + 1, 3, 1, rope[0])
        return img
    return paint


def under_planks(water: str) -> Callable[[int, int, int], np.ndarray]:
    """Water beside a plank walk: its posts go down into it, with a ring of ripples, and a shadow lies there."""
    sea = {"shallow": POOL, "deep": SEA}[water]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide({"shallow": SHALLOW, "deep": DEEP}[water][frame * 2])
        p, far = PAD, T + 2 * PAD
        if not mask & tiles.N:
            pixel.rect(img, 0, 0, far, p + 4, mix(sea[0], BARK[0], 0.4))
            pixel.rect(img, 0, p + 4, far, 2, sea[1])
            for x in (3, 11):
                pixel.rect(img, p + x, 0, 2, p + 7, BARK[2])
                pixel.rect(img, p + x + 1, 0, 1, p + 7, BARK[0])
                wash = (frame + x // 8) % 2
                pixel.rect(img, p + x - 1 - wash, p + 7, 4 + 2 * wash, 1, sea[4])
                pixel.rect(img, p + x, p + 8, 3, 1, sea[3])
        if not mask & tiles.WEST:
            pixel.rect(img, 0, 0, p + 2, far, sea[1])
        return img
    return paint


def add_to(page: tiles.Page) -> None:
    """All of the ground, in the layout of docs/ASSET_LAYOUT.md."""
    page.animated("deep", DEEP)
    page.animated("shallow", SHALLOW)
    page.ground("stairs", STAIRS)
    page.ground("cliff_top", CLIFF_TOP)
    page.new_row()
    page.ground("grass", GRASS)
    page.ground("cliff", CLIFF)
    page.new_row()
    page.ground("road", ROAD)
    page.ground("sand", BLACK_SAND)
    page.new_row()
    page.ground("paving", PAVING)
    page.ground("thicket", THICKET)
    page.new_row()
    page.ground("pit", [depth(v, f) for v in range(4) for f in range(4)])
    page.info["tiles"]["pit"] |= {"count": 4, "frames": 4}
    page.new_row()
    page.ground("pier", PLANKS)
    page.edge("shallow/deep", reef_edge, 4)
    page.edge("sand/shallow", sand_by_water, 4)
    page.edge("grass/shallow", bank("grass", "shallow"), 4)
    page.edge("shallow/pier", under_planks("shallow"), 2)
    page.edge("deep/pier", under_planks("deep"), 2)
    page.edge("pier/shallow", rope_bridge("shallow"))
    page.edge("pier/deep", rope_bridge("deep"))
    page.edge("pier/sand", rope_bridge("sand"))
    page.edge("pier/pit", rope_bridge("pit"))
    page.edge("pier/cliff", rope_bridge("cliff"))
    page.edge("grass/sand", grass_on("sand"))
    page.edge("road/grass", in_grass("road"))
    page.edge("paving/grass", in_grass("paving"))
    page.edge("road/sand", worn_into("road", "sand"))
    page.edge("paving/road", worn_into("paving", "road"))
    page.edge("cliff_top/grass", raised)
    page.edge("cliff_top/cliff", brow("cliff_top"))
    page.edge("grass/cliff", brow("grass"))
    page.edge("paving/cliff", brow("paving"))
    page.edge("grass/pit", brink("grass"))
    page.edge("cliff_top/pit", brink("cliff_top"))
    page.edge("paving/pit", brink("paving"))
    for under in ("grass", "sand", "shallow", "deep", "pit"):
        page.edge("cliff/" + under, cliff_foot(under))
    for under in ("grass", "sand", "cliff_top", "paving", "shallow", "deep", "cliff", "pit"):
        page.edge("thicket/" + under, forest_edge(under))
    page.edge("stairs/cliff", curb)
    for under in ("cliff_top", "pit", "thicket"):  # Not grass: the foot of a stair would lose its curbs to it.
        page.same_edge("stairs/" + under, "stairs/cliff")
    page.edge("pit/cliff", drop)
    for land in ("grass", "cliff_top", "paving", "thicket", "stairs", "road"):
        page.same_edge("pit/" + land, "pit/cliff")
