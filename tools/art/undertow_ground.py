"""The ground of the Undertow Clockworks: iron floors, brick walls, the canal at three levels, the depth.

Everything down here was built, so edges are straight. `lay` says which pixels around a tile belong to
it, and each painter works from that. `make_tiles_undertow.py` puts the tiles on the sheet.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import palette
import pixel
from ground import flat, marked, stamp, water
from tiles import PAD, T, Bank, E, N, NE, NW, S, SE, SW, WEST, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
IRON, BRICK, TOP, PIT, CANAL, SILT, STONE, BRASS = (RAMP[n] for n in ("grate", "old_brick", "under_top", "pit", "canal", "silt", "quay_stone", "brass"))
VERDE, CYAN = RAMP["verdigris"], RAMP["cyan"]
Painter = Callable[[int, int, int], np.ndarray]


# Iron floor ----------------------------------------------------------------------------------------

TREAD, DIP = mix(IRON[2], IRON[3], 0.4), mix(IRON[1], IRON[2], 0.6)


def tread() -> np.ndarray:
    """Checker plate: short raised bars, each with a shade below it. They go on across every border."""
    img = flat(IRON[2])
    for x, y, way in ((1, 5, 1), (9, 13, 1), (5, 1, -1), (13, 9, -1)):
        for i in range(3):
            pixel.put(img, (x + i) % T, (y - i * way) % T, TREAD)
            pixel.put(img, (x + i) % T, (y - i * way + 1) % T, DIP)
    return img


def plate(kind: str) -> np.ndarray:
    img = tread()
    wet, shine = mix(IRON[2], CANAL[2], 0.4), mix(IRON[3], CANAL[3], 0.4)
    if kind == "worn":
        for x, y, n in ((4, 6, 5), (2, 7, 9), (3, 8, 10), (6, 9, 5)):
            pixel.rect(img, x, y, n, 1, TREAD)
    elif kind == "seam":
        pixel.rect(img, 0, 7, T, 1, IRON[1])
        pixel.rect(img, 0, 8, T, 1, TREAD)
        for x in (3, 11):
            for y in (4, 10):
                pixel.rect(img, x, y, 2, 2, BRASS[1])
                pixel.put(img, x, y, BRASS[2])
    elif kind == "slots":
        pixel.rect(img, 1, 2, 14, 12, IRON[1])
        pixel.rect(img, 2, 3, 13, 11, IRON[2])
        for y in (4, 7, 10):
            pixel.rect(img, 3, y, 10, 1, IRON[0])
            pixel.rect(img, 3, y + 1, 10, 1, TREAD)
    elif kind == "rust":
        stamp(img, 4, 5, "..rr..\n.rrrr.\nrrRrrr\n.rrRr.\n...r..", {"r": mix(IRON[2], RAMP["rust"][1], 0.3), "R": mix(IRON[2], RAMP["rust"][2], 0.35)})
    elif kind == "drops":
        stamp(img, 8, 9, "..www.\n.wWWww\nwwwww.\n.ww...", {"w": wet, "W": shine})
        stamp(img, 3, 3, "ww", {"w": wet})
    return img


CALM_IRON = tread()
IRONS = [plate(k) for k in ("plain", "plain", "worn", "plain", "plain", "seam", "plain", "drops", "plain", "plain", "slots", "rust")]


# Brick wall ----------------------------------------------------------------------------------------

TOPS = [
    marked("under_top", 1, [(3, 4, "22"), (10, 11, "00")]),
    marked("under_top", 1, [(8, 3, "0"), (4, 11, "22\n..2")]),
    marked("under_top", 1, [(11, 7, "2\n0"), (2, 13, "00")]),
    marked("under_top", 1, []),
]
MORTAR = mix(BRICK[0], BRICK[1], 0.35)
TONES = [BRICK[2], BRICK[2], mix(BRICK[1], BRICK[2], 0.45), mix(BRICK[2], BRICK[3], 0.35), BRICK[2], mix(BRICK[2], RAMP["plum"][1], 0.25)]


def bricks(img: np.ndarray, rows: list[tuple[int, int]], variant: int) -> None:
    """Rows of bricks at the given heights, each with its number. A brick that crosses the border of the
    tile has the same tone everywhere, so any two pieces of wall fit together."""
    for y, row in rows:
        shift = 4 * (row % 2)
        pixel.rect(img, 0, y, T, 4, MORTAR)
        for k in range(-1, 2):
            x = k * 8 + shift
            crosses = x < 0 or x + 8 > T
            tone = BRICK[2] if crosses else TONES[(variant * 5 + row * 3 + k * 2) % len(TONES)]
            for i in range(7):
                if 0 <= x + i < T:
                    pixel.put(img, x + i, y, mix(tone, BRICK[3], 0.45))
                    pixel.put(img, x + i, y + 1, tone)
                    pixel.put(img, x + i, y + 2, mix(tone, BRICK[1], 0.5) if i > 0 else tone)


def face(variant: int) -> np.ndarray:
    """The upper half of a wall: a coping of dressed stone and three rows of brick."""
    img = flat(MORTAR)
    bricks(img, [(4, 1), (8, 2), (12, 3)], variant)
    for y, color in ((0, TOP[4]), (1, STONE[1]), (2, mix(STONE[0], STONE[1], 0.5)), (3, BRICK[0])):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, 15, 0, 1, 3, STONE[0])
    if variant == 2:  # a brick has fallen out
        pixel.rect(img, 8, 8, 7, 3, BRICK[0])
        pixel.rect(img, 8, 10, 7, 1, BRICK[1])
    elif variant == 5:  # damp
        for x, n in ((3, 5), (4, 8), (5, 9), (6, 6), (7, 3)):
            for y in range(4, 4 + n):
                pixel.put(img, x, y, mix(BRICK[1], VERDE[1], 0.35 if (x + y) % 2 else 0.2))
    elif variant == 6:
        stamp(img, 9, 4, "babb\n.ab.\n.a..", {"a": VERDE[0], "b": VERDE[1]})
    return img


def foot(variant: int) -> np.ndarray:
    """The lower half, dark and wet where it meets the ground."""
    img = flat(MORTAR)
    bricks(img, [(0, 4), (4, 5), (8, 6), (12, 7)], variant + 3)
    yy, xx = np.mgrid[0:T, 0:T]
    line = 11 - np.array([0, 0, 1, 1, 2, 1, 1, 0, 0, 0, 1, 2, 2, 1, 0, 0])[(xx + variant * 5) % T]
    wet = yy >= line
    for shade in [tuple(c) for c in np.unique(img.reshape(-1, 4), axis=0)]:
        old = "#%02x%02x%02x" % tuple(int(v) for v in shade[:3])
        pixel.paint(img, wet & (img == np.array(shade)).all(axis=2), mix(old, TOP[1], 0.42))
    pixel.rect(img, 0, 15, T, 1, TOP[0])
    if variant in (1, 4, 6):
        stamp(img, (variant * 5) % 11, 11, "..bc..\n.abbc.\nabbabb\naababa", {"a": VERDE[0], "b": VERDE[1], "c": VERDE[2]})
    elif variant == 3:  # white lime from a leak
        for x, n in ((6, 7), (7, 10), (8, 5)):
            pixel.rect(img, x, 1, 1, n, mix(BRICK[3], STONE[4], 0.45))
    return img


FACES, FEET = [face(v) for v in range(8)], [foot(v) for v in range(8)]


# Depth, steps, water -------------------------------------------------------------------------------

DEPTH = [
    flat(PIT[1]),
    marked("pit", 1, [(3, 5, "222"), (11, 12, "2")]),
    flat(PIT[1]),
    marked("pit", 1, [(9, 3, "2"), (4, 11, "0000")]),
    flat(PIT[1]),
    marked("pit", 1, [(6, 8, "2222\n..22"), (12, 2, "00")]),
]


def steps() -> np.ndarray:
    """Iron treads with worn brass noses, four to a tile."""
    img = flat(IRON[1])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, BRASS[2])
        pixel.rect(img, 0, y + 1, T, 1, IRON[3])
        pixel.rect(img, 0, y + 3, T, 1, IRON[0])
        pixel.rect(img, (y * 5 + 3) % 11, y, 4, 1, BRASS[3])
        pixel.rect(img, (y * 3 + 9) % 12, y, 3, 1, BRASS[1])
    for x in (0, 15):
        pixel.rect(img, x, 0, 1, T, IRON[0])
    return img


def rungs() -> np.ndarray:
    img = flat(PIT[1])
    for y in range(1, T, 5):
        pixel.rect(img, 2, y, 12, 1, IRON[4])
        pixel.rect(img, 2, y + 1, 12, 1, IRON[2])
        pixel.rect(img, 2, y + 2, 12, 1, PIT[0])
    for x in (2, 12):
        pixel.rect(img, x, 0, 1, T, BRASS[3])
        pixel.rect(img, x + 1, 0, 1, T, BRASS[1])
    return img


RIPPLES = [([(2, 4, 6, 0)], [(12, 11, 1)]), ([(9, 12, 7, 2)], [(4, 6, 3)]), ([(5, 9, 4, 1), (12, 2, 4, 3)], []), ([(1, 13, 5, 3)], [(10, 5, 0)])]
MIDDLE = [water("canal", f, *r) for r in RIPPLES for f in range(4)]

# High water is paler, because it is nearer, and more of it moves.
RAMP["canal_brim"] = [CANAL[1], mix(CANAL[2], CANAL[3], 0.2), mix(CANAL[2], CANAL[3], 0.62), mix(CANAL[3], CANAL[4], 0.45), "#e4fbf0"]
BRIM = RAMP["canal_brim"]
SWELL = [([(1, 3, 8, 0), (9, 10, 6, 2)], [(4, 8, 1)]), ([(7, 5, 7, 1), (0, 13, 6, 3)], [(12, 2, 3)]),
         ([(3, 7, 8, 2), (11, 14, 5, 0)], [(6, 11, 0)]), ([(10, 2, 6, 3), (4, 11, 7, 1)], [(2, 6, 2)])]
HIGH = [water("canal_brim", f, *r) for r in SWELL for f in range(4)]


def bed(variant: int) -> np.ndarray:
    """The floor of the canal when the water is out: ribbed silt, puddles and a few pebbles."""
    img = flat(SILT[2])
    soft, dim = mix(SILT[2], SILT[3], 0.55), mix(SILT[1], SILT[2], 0.45)
    pool = {"w": CANAL[2], "W": CANAL[3], "e": SILT[1], "g": CANAL[4]}
    rows = (
        [(2, 4, "..aaaa..\naa....aa"), (9, 11, "bb")],
        [(8, 3, "aaaa\n....aa"), (3, 12, ".bb\nb..")],
        [(4, 7, "..aaa...\naa...aaa"), (12, 2, "b")],
        [(1, 10, "aaaaa\n.....aa"), (10, 5, "bbb")],
        [(3, 5, "...eeee...\n.eewwwwee.\newwwWWwwwe\n.wwwwwwww.\n...wgww..."), (12, 13, "aa")],
        [(6, 9, ".S.\nSsd\n.dd"), (2, 3, "aaaa\n....a")],
        [(9, 8, "..eee.\n.ewwwe\newwWww\n.wwww."), (2, 4, "aaa")],
        [(3, 3, "aaaaa"), (8, 12, "aaaa\n....aa")],
    )[variant]
    for x, y, art in rows:
        stamp(img, x, y, art, {"a": soft, "b": dim, "S": SILT[4], "s": SILT[3], "d": SILT[1]} | pool)
    return img


BED = [bed(v) for v in range(8)]

# The water of the Tide-Well has a light of its own: teal with gold in it.
RAMP["well_water"] = [CANAL[1], mix(CANAL[2], CYAN[1], 0.4), mix(CANAL[3], CYAN[1], 0.5), mix(CYAN[2], CANAL[3], 0.35), RAMP["bellmetal"][3]]
WELL = [water("well_water", f, *r) for r in RIPPLES for f in range(4)]


# Edges ---------------------------------------------------------------------------------------------

WIDE = 12  # how far around the tile the painters look
YY, XX = np.mgrid[-WIDE:T + WIDE, -WIDE:T + WIDE]


def lay(mask: int) -> np.ndarray:
    """The pixels that belong to a ground, from the neighbors of a tile that have it too."""
    out = np.zeros((T + 2 * WIDE, T + 2 * WIDE), bool)
    a, b = WIDE, WIDE + T
    out[a:b, a:b] = True
    for bit, rows, cols in ((N, slice(0, a), slice(a, b)), (S, slice(b, None), slice(a, b)), (WEST, slice(a, b), slice(0, a)), (E, slice(a, b), slice(b, None)),
                            (NW, slice(0, a), slice(0, a)), (NE, slice(0, a), slice(b, None)), (SW, slice(b, None), slice(0, a)), (SE, slice(b, None), slice(b, None))):
        if mask & bit:
            out[rows, cols] = True
    return out


def spread(tile: np.ndarray) -> np.ndarray:
    at = np.arange(-WIDE, T + WIDE) % T
    return tile[np.ix_(at, at)].copy()


def cut(img: np.ndarray) -> np.ndarray:
    """Back to the margin that `Page.edge` expects."""
    a = WIDE - PAD
    return img[a:-a, a:-a]


def fill(img: np.ndarray, area: np.ndarray, tile: np.ndarray) -> None:
    pixel.over(img, np.where(area[..., None], spread(tile), 0).astype(np.uint8))


GIRDER = 6


def iron_over_pit(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of a ledge: a steel kerb, and toward the viewer the riveted girder that carries it."""
    land = lay(mask)
    img = spread(flat(PIT[1]))
    front = land & ~pixel.shift(land, 0, -GIRDER)
    top = land & ~front
    fill(img, top, CALM_IRON)
    kerb = top & ~(pixel.shift(top, 1, 0) & pixel.shift(top, -1, 0) & pixel.shift(top, 0, 1) & pixel.shift(top, 0, -1))
    second = top & ~kerb & ~(pixel.shift(top, 2, 0) & pixel.shift(top, -2, 0) & pixel.shift(top, 0, 2) & pixel.shift(top, 0, -2))
    pixel.paint(img, second, IRON[1])
    pixel.paint(img, kerb, IRON[3])
    pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), IRON[4])
    pixel.paint(img, front, IRON[1])
    pixel.paint(img, front & pixel.shift(top, 0, 1), IRON[0])
    pixel.paint(img, front & pixel.shift(top, 0, 3) & (XX % 8 == 3), IRON[3])
    pixel.paint(img, front & pixel.shift(top, 0, 4) & (XX % 8 == 3), IRON[0])
    pixel.paint(img, facing(land, 0, 1), PIT[0])
    pixel.paint(img, front & (facing(land, -1, 0) | facing(land, 1, 0)), IRON[0])
    return cut(img)


def iron_by_stone(mask: int, frame: int, number: int) -> np.ndarray:
    """Floor plates that end at the stone rim of the canal: a dark joint with brass screws."""
    land = lay(mask)
    img = spread(CALM_IRON)
    joint = land & ~(pixel.shift(land, 1, 0) & pixel.shift(land, -1, 0) & pixel.shift(land, 0, 1) & pixel.shift(land, 0, -1))
    pixel.paint(img, joint, IRON[0])
    inner = land & ~joint & (pixel.shift(joint, 1, 0) | pixel.shift(joint, 0, 1))
    pixel.paint(img, inner, TREAD)
    return cut(img)


QUAY = marked("quay_stone", 2, [(3, 4, "33"), (11, 9, "1"), (6, 12, "3")])
LIP = 9


def stone_by_canal(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of the canal. Where the water lies in front of it, its wet face shows; `bank` and `brim`
    go on from there for each level of the water."""
    land = lay(mask)
    img = spread(QUAY)
    pixel.paint(img, ~land, CANAL[1])
    front = land & ~pixel.shift(land, 0, -(T - LIP))
    top = land & ~front
    pixel.paint(img, top & (XX % T == 15), STONE[1])
    pixel.paint(img, top & (XX % T == 0), STONE[3])
    edge = top & ~(pixel.shift(top, 1, 0) & pixel.shift(top, -1, 0) & pixel.shift(top, 0, 1) & pixel.shift(top, 0, -1))
    pixel.paint(img, edge, STONE[4])
    pixel.paint(img, top & (pixel.shift(edge, 1, 0) | pixel.shift(edge, -1, 0) | pixel.shift(edge, 0, 1) | pixel.shift(edge, 0, -1)) & ~edge, STONE[3])
    pixel.paint(img, facing(land, 1, 0) & top, STONE[1])
    pixel.paint(img, front, STONE[1])
    pixel.paint(img, front & pixel.shift(top, 0, 1), STONE[0])
    pixel.paint(img, front & (XX % T == 15), STONE[0])
    pixel.paint(img, front & ((XX * 3 + YY * 5) % 13 == 4), VERDE[1])
    pixel.paint(img, front & ~pixel.shift(land, 0, -2), mix(STONE[0], VERDE[0], 0.4))
    return cut(img)


def wall_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """The top of a wall where it ends beside anything else: a coping that catches the light."""
    land = lay(mask)
    img = spread(TOPS[3])
    pixel.paint(img, ~land, TOP[0])
    one = land & ~(pixel.shift(land, 1, 0) & pixel.shift(land, -1, 0) & pixel.shift(land, 0, 1) & pixel.shift(land, 0, -1)
                   & pixel.shift(land, 1, 1) & pixel.shift(land, -1, 1) & pixel.shift(land, 1, -1) & pixel.shift(land, -1, -1))
    inside = land & ~one
    two = inside & ~(pixel.shift(inside, 1, 0) & pixel.shift(inside, -1, 0) & pixel.shift(inside, 0, 1) & pixel.shift(inside, 0, -1))
    rest = inside & ~two
    three = rest & ~(pixel.shift(rest, 2, 0) & pixel.shift(rest, -2, 0) & pixel.shift(rest, 0, 2) & pixel.shift(rest, 0, -2))
    pixel.paint(img, three, TOP[3])
    pixel.paint(img, two, STONE[1])
    pixel.paint(img, two & (pixel.shift(one, 1, 0) | pixel.shift(one, 0, 1)), TOP[4])
    pixel.paint(img, one, TOP[0])
    joints = ((XX % 8 == 7) & (pixel.shift(two, 0, 1) | pixel.shift(two, 0, 2) | two)) & (three | two) & ~facing(two, 1, 0)
    pixel.paint(img, joints & (YY % 16 < 5), TOP[1])
    return cut(img)


KERB = Bank(1.2, [0] * T, 7)


def iron_by_well(mask: int, frame: int, number: int) -> np.ndarray:
    """The kerb of the Tide-Well: pale stone with an inlay of brass, rounded at the corners."""
    d = KERB.distance(mask)
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    img = wide(WELL[frame])
    land = d > 0
    below = pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2) | pixel.shift(land, 0, 3)
    pixel.paint(img, (d > -3 - frame % 2) & ((xx + yy * 3 + frame) % 7 < 4), RAMP["well_water"][3])
    pixel.paint(img, pixel.shift(below, 0, 1) & ~land, CANAL[1])
    pixel.paint(img, below & ~land, STONE[1])
    pixel.paint(img, pixel.shift(land, 0, 1) & ~land, STONE[2])
    pixel.over(img, np.where(land[..., None], wide(CALM_IRON), 0).astype(np.uint8))
    pixel.paint(img, land & (d < 7), IRON[0])
    pixel.paint(img, land & (d < 6), STONE[2])
    pixel.paint(img, land & (d < 4.4) & (d > 2.4), BRASS[1])
    pixel.paint(img, land & (d < 3.6) & (d > 2.4), BRASS[2])
    pixel.paint(img, land & (d < 1.2), STONE[4])
    pixel.paint(img, land & (d >= 5) & (d < 6), STONE[3])
    return img
