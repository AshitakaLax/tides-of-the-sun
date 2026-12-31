"""The ground of the Causeway Vault: pale plates, iron gratings, dark walls with a band of brass, the shaft
of the old well, its cyan water, and the lagoon outside the glass. `make_tiles_vault.py` puts the tiles on the sheet."""

from __future__ import annotations

import numpy as np

import palette
import pixel
from ground import flat, marked, stamp, water
from tiles import T, Bank, facing, wide
from undertow_ground import XX, YY, cut, fill, lay, spread

RAMP, mix = palette.RAMPS, palette.mix
IRON, BRASS, PLATE, TOP, SHAFT, SEA, WELL, WOOD, RUG = (RAMP[n] for n in (
    "vault_iron", "crown_brass", "vault_plate", "vault_top", "vault_shaft", "vault_sea", "well_cyan", "archive_wood", "archive_rug"))


# Floors --------------------------------------------------------------------------------------------

SOFT, DIM = mix(PLATE[2], PLATE[3], 0.5), mix(PLATE[1], PLATE[2], 0.5)


def plates(kind: str) -> np.ndarray:
    """Pale plates in rows as high as a tile. Some rows have a joint, and somebody has polished them for years."""
    img = flat(PLATE[2])
    pixel.rect(img, 0, 0, T, 1, SOFT)
    pixel.rect(img, 0, 15, T, 1, DIM)
    if kind.startswith("joint"):
        x = int(kind[5:])
        pixel.rect(img, x, 0, 1, 15, DIM)
        pixel.rect(img, x + 1, 1, 1, 14, SOFT)
        for y in (3, 11):
            pixel.put(img, x - 2, y, DIM)
            pixel.put(img, x + 3, y, DIM)
    elif kind == "worn":
        for x, y, n in ((3, 6, 4), (1, 7, 9), (4, 8, 9), (8, 9, 5)):
            pixel.rect(img, x, y, n, 1, SOFT)
    elif kind == "scratch":
        for i in range(5):
            pixel.put(img, 9 - i, 5 + i // 2, DIM)
        pixel.rect(img, 10, 11, 3, 1, DIM)
    elif kind == "brass":  # pins that somebody has stepped on for a hundred years
        for x in (3, 11):
            pixel.rect(img, x, 7, 2, 2, BRASS[1])
            pixel.put(img, x, 7, BRASS[2])
    elif kind == "drain":
        pixel.rect(img, 3, 4, 10, 7, PLATE[1])
        for y in (5, 7, 9):
            pixel.rect(img, 4, y, 8, 1, PLATE[0])
        pixel.rect(img, 3, 11, 10, 1, SOFT)
    return img


CALM_PLATE = plates("plain")
PLATES = [plates(k) for k in ("plain", "joint7", "plain", "plain", "worn", "joint7", "plain", "joint3", "plain", "scratch", "plain", "joint11",
                              "plain", "brass", "plain", "plain")]


def lattice(kind: str) -> np.ndarray:
    """Iron walkway: rows of slots, and between them bars that shine from many boots."""
    img = flat(IRON[2])
    dark, lit = mix(IRON[1], IRON[2], 0.3), mix(IRON[2], IRON[3], 0.5)
    for row in range(4):
        y, shift = row * 4 + 1, 4 * (row % 2)
        for k in range(2):
            for i in range(5):
                pixel.put(img, (k * 8 + shift + i) % T, y, dark)
                pixel.put(img, (k * 8 + shift + i) % T, y + 1, lit)
    if kind == "bolt":
        pixel.rect(img, 6, 6, 4, 4, IRON[1])
        pixel.rect(img, 6, 6, 3, 3, BRASS[2])
        pixel.put(img, 6, 6, BRASS[3])
    elif kind == "worn":
        for x, y, n in ((4, 7, 6), (3, 8, 9), (6, 11, 5)):
            pixel.rect(img, x, y, n, 1, lit)
    return img


CALM_LATTICE = lattice("plain")
LATTICES = [lattice(k) for k in ("plain", "plain", "worn", "plain", "bolt", "plain")]


def boards(variant: int) -> np.ndarray:
    """The floor of the reading room: old ship's oak, waxed. Somebody wanted it to be warm here."""
    img = flat(WOOD[2])
    for i in range(4):
        y = i * 4
        tone = mix(WOOD[2], WOOD[1], 0.35) if (i * 3 + variant) % 4 == 0 else WOOD[2]
        pixel.rect(img, 0, y, T, 4, tone)
        pixel.rect(img, 0, y, T, 1, mix(WOOD[2], WOOD[3], 0.55))
        pixel.rect(img, 0, y + 3, T, 1, WOOD[1])
        if (i + variant) % 3 == 0:
            joint = (5 + variant * 5 + i * 6) % 15
            pixel.rect(img, joint, y, 1, 4, WOOD[1])
            pixel.put(img, (joint + 2) % T, y + 1, BRASS[1])
    return img


BOARDS = [boards(v) for v in range(6)]

CARPET = [marked("archive_rug", 2, [(3, 3, "3"), (11, 11, "3")]), marked("archive_rug", 2, [(7, 7, ".3.\n343\n.3.")]),
          marked("archive_rug", 2, [(3, 3, "3"), (11, 11, "3")]), marked("archive_rug", 2, [(3, 11, "3"), (11, 3, "3")])]


# Walls ---------------------------------------------------------------------------------------------

TOPS = [marked("vault_top", 1, [(4, 5, "2"), (11, 12, "00")]), marked("vault_top", 1, []), marked("vault_top", 1, [(9, 3, "22")]), marked("vault_top", 1, [(2, 11, "2")])]
SEAM, SHINE = mix(IRON[1], IRON[2], 0.35), mix(IRON[2], IRON[3], 0.45)


def panel(img: np.ndarray, y0: int, y1: int) -> None:
    """Iron plates one tile wide. The joint is at the border of the tile, so they fit in any order."""
    pixel.rect(img, 0, y0, T, y1 - y0, IRON[2])
    pixel.rect(img, 15, y0, 1, y1 - y0, IRON[1])
    pixel.rect(img, 0, y0, 1, y1 - y0, SHINE)


def face(variant: int) -> np.ndarray:
    """The upper half of a wall: a coping, a band of brass, and iron plates."""
    img = flat(IRON[2])
    panel(img, 5, T)
    for y, color in ((0, IRON[4]), (1, IRON[3]), (2, BRASS[2]), (3, BRASS[1]), (4, IRON[0]), (5, SEAM)):
        pixel.rect(img, 0, y, T, 1, color)
    pixel.rect(img, (variant * 5 + 2) % 12, 2, 3, 1, BRASS[3])
    if variant % 3 == 1:
        for x in (3, 11):
            pixel.put(img, x, 8, IRON[4])
            pixel.put(img, x + 1, 9, IRON[1])
    elif variant == 3:  # a small grille through which somebody once spoke
        pixel.rect(img, 4, 8, 8, 6, IRON[1])
        for y in (9, 11, 13):
            pixel.rect(img, 5, y, 6, 1, IRON[0])
        pixel.rect(img, 4, 14, 8, 1, IRON[3])
    elif variant == 6:  # drops where the sea finds its way
        for x, n in ((6, 5), (7, 8), (11, 4)):
            pixel.rect(img, x, 6, 1, n, mix(IRON[2], SEA[2], 0.45))
    return img


def foot(variant: int) -> np.ndarray:
    """The lower half: plates, a rail of brass at the height of a hand, and a dark kick plate."""
    img = flat(IRON[2])
    panel(img, 0, 10)
    for y, color in ((3, IRON[1]), (4, BRASS[2]), (5, BRASS[1]), (6, IRON[1]), (10, IRON[3]), (11, IRON[1]), (12, IRON[1]), (13, IRON[1]), (14, IRON[1]), (15, IRON[0])):
        pixel.rect(img, 0, y, T, 1, color)
    if variant % 2 == 0:
        pixel.rect(img, 7, 3, 2, 4, BRASS[1])
        pixel.put(img, 7, 3, BRASS[3])
    if variant == 5:
        pixel.rect(img, 9, 11, 1, 4, mix(IRON[1], SEA[2], 0.5))
    return img


FACES, FEET = [face(v) for v in range(8)], [foot(v) for v in range(8)]


def steps() -> np.ndarray:
    img = flat(PLATE[1])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, BRASS[2])
        pixel.rect(img, (y * 5 + 3) % 11, y, 4, 1, BRASS[3])
        pixel.rect(img, 0, y + 1, T, 1, PLATE[3])
        pixel.rect(img, 0, y + 2, T, 1, PLATE[2])
        pixel.rect(img, 0, y + 3, T, 1, PLATE[0])
    return img


def rungs() -> np.ndarray:
    img = flat(IRON[1])
    pixel.rect(img, 0, 0, 1, T, IRON[0])
    pixel.rect(img, 15, 0, 1, T, IRON[0])
    for y in range(1, T, 5):
        pixel.rect(img, 3, y, 10, 1, IRON[4])
        pixel.rect(img, 3, y + 1, 10, 1, IRON[2])
        pixel.rect(img, 3, y + 2, 10, 1, IRON[0])
    for x in (2, 12):
        pixel.rect(img, x, 0, 1, T, BRASS[3])
        pixel.rect(img, x + 1, 0, 1, T, BRASS[1])
    return img


# Depth and water -----------------------------------------------------------------------------------

DARK_MARKS = [[(3, 5, "22"), (10, 12, "2")], [(12, 3, "222")], [(6, 9, "2222"), (1, 14, "0")], []]
GRAINS = [[(5, 11, 0)], [(11, 14, 2)], [], [(2, 6, 1), (13, 9, 3)]]


def depth(variant: int, frame: int) -> np.ndarray:
    """The shaft. Now and then a grain of light comes up from the well far below."""
    img = marked("vault_shaft", 1, DARK_MARKS[variant])
    for x, y, start in GRAINS[variant]:
        rise = (frame + start) % 4
        if rise < 3:
            pixel.put(img, x + rise % 2, y - rise * 2, SHAFT[4] if rise == 1 else SHAFT[3])
    return img


DEPTH = [depth(v, f) for v in range(4) for f in range(4)]

RIPPLES = [([(2, 4, 6, 0)], [(12, 11, 1)]), ([(9, 12, 7, 2)], [(4, 6, 3)]), ([(5, 9, 4, 1), (12, 2, 4, 3)], []), ([(1, 13, 5, 3)], [(10, 5, 0)])]
WELL_WATER = [water("well_cyan", f, *r) for r in RIPPLES for f in range(4)]

BOWS = [[(1, 3, "..aaa..\naa...aa"), (9, 10, "aa...a\n..aaa.")], [(5, 6, "a....a\n.aaaa."), (11, 13, ".aaa")],
        [(8, 2, ".aaaa.\na....a"), (0, 11, "aa..\n..aa")], [(3, 9, "aa..aa\n..aa..")]]


def lagoon(variant: int, frame: int) -> np.ndarray:
    """Clear water seen from above, with the net of light that lies on the bottom of a lagoon. The net is cut
    into short bows, so that it fits together in any order."""
    img = flat(SEA[2])
    lit = mix(SEA[2], SEA[3], 0.55)
    for i, (x, y, rows) in enumerate(BOWS[variant]):
        way = (0, 1, 1, 0)[(frame + i + variant) % 4]
        stamp(img, x + way, y, rows, {"a": lit})
    return img


LAGOON = [lagoon(v, f) for v in range(4) for f in range(4)]


# Edges ---------------------------------------------------------------------------------------------

def rim(area: np.ndarray, corners: bool = False) -> np.ndarray:
    """The outermost pixels of an area, with `corners` also around its inner corners."""
    deep = pixel.shift(area, 1, 0) & pixel.shift(area, -1, 0) & pixel.shift(area, 0, 1) & pixel.shift(area, 0, -1)
    if corners:
        deep &= pixel.shift(area, 1, 1) & pixel.shift(area, -1, 1) & pixel.shift(area, 1, -1) & pixel.shift(area, -1, -1)
    return area & ~deep


GIRDER = 7


def over_shaft(floor: np.ndarray, kerb: list[str]):
    """The rim of a floor above the shaft: a kerb, and toward the viewer the girder that carries it."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(flat(SHAFT[1]))
        front = land & ~pixel.shift(land, 0, -GIRDER)
        top = land & ~front
        fill(img, top, floor)
        edge = rim(top)
        second = rim(top & ~edge)
        third = rim(top & ~edge & ~second)
        pixel.paint(img, third, kerb[0])
        pixel.paint(img, second, kerb[1])
        pixel.paint(img, edge, kerb[2])
        pixel.paint(img, facing(top, -1, 0) | facing(top, 0, -1), kerb[3])
        pixel.paint(img, front, IRON[2])
        pixel.paint(img, front & pixel.shift(top, 0, 1), IRON[0])
        pixel.paint(img, front & pixel.shift(top, 0, 2) & ~pixel.shift(top, 0, 1), IRON[3])
        pixel.paint(img, front & (XX % 8 == 3) & pixel.shift(top, 0, 4), BRASS[2])
        pixel.paint(img, front & ~pixel.shift(land, 0, -2), IRON[1])
        pixel.paint(img, facing(land, 0, 1), SHAFT[0])
        pixel.paint(img, front & (facing(land, -1, 0) | facing(land, 1, 0)), IRON[1])
        return cut(img)
    return paint


plates_over_shaft = over_shaft(CALM_PLATE, [PLATE[1], PLATE[3], BRASS[2], BRASS[3]])
lattice_over_shaft = over_shaft(CALM_LATTICE, [IRON[1], IRON[3], IRON[3], IRON[4]])


def lattice_by_plates(mask: int, frame: int, number: int) -> np.ndarray:
    """An iron walk let into the pale floor, with a frame of brass."""
    land = lay(mask)
    img = spread(CALM_PLATE)
    fill(img, land, CALM_LATTICE)
    edge = rim(land, True)
    pixel.paint(img, rim(land & ~edge, True), IRON[1])
    pixel.paint(img, edge, BRASS[1])
    pixel.paint(img, facing(land, 1, 0) | facing(land, 0, 1), BRASS[2])
    return cut(img)


def plates_by_boards(mask: int, frame: int, number: int) -> np.ndarray:
    land = lay(mask)
    img = spread(BOARDS[1])
    fill(img, land, CALM_PLATE)
    edge = rim(land, True)
    pixel.paint(img, rim(land & ~edge, True), PLATE[1])
    pixel.paint(img, edge, BRASS[1])
    pixel.paint(img, facing(land, -1, 0) | facing(land, 0, -1), BRASS[2])
    return cut(img)


def carpet_on(floor: np.ndarray):
    """A blue carpet with a line of brass thread along its hem."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        land = lay(mask)
        img = spread(floor)
        fill(img, land, CARPET[0])
        one = rim(land, True)
        two = rim(land & ~one, True)
        three = rim(land & ~one & ~two, True)
        four = rim(land & ~one & ~two & ~three, True)
        pixel.paint(img, one, RUG[0])
        pixel.paint(img, two | four, RUG[1])
        pixel.paint(img, three, BRASS[2])
        pixel.paint(img, three & ((XX + YY) % 4 == 0), BRASS[3])
        return cut(img)
    return paint


def wall_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """The top of a wall where it ends: a coping of iron that catches the light, with pins of brass."""
    land = lay(mask)
    img = spread(TOPS[1])
    pixel.paint(img, ~land, TOP[0])
    one = rim(land, True)
    two = rim(land & ~one, True)
    three = rim(land & ~one & ~two, True)
    four = rim(land & ~one & ~two & ~three, True)
    pixel.paint(img, four, TOP[2])
    pixel.paint(img, three, IRON[1])
    pixel.paint(img, two, IRON[2])
    pixel.paint(img, two & (pixel.shift(one, 1, 0) | pixel.shift(one, 0, 1)), IRON[3])
    pixel.paint(img, one, IRON[0])
    across = pixel.shift(one, 0, 1) | pixel.shift(one, 0, -1)
    along = pixel.shift(one, 1, 0) | pixel.shift(one, -1, 0)
    pixel.paint(img, two & ((XX % 16 == 7) & across | (YY % 16 == 7) & along), BRASS[2])
    return cut(img)


KERB = Bank(1.2, [0] * T, 8)


def by_well(floor: np.ndarray):
    """The kerb of the Tide-Well: brass and pale stone, round at the corners, with light on the water beside it."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = KERB.distance(mask)
        yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
        img = wide(WELL_WATER[frame])
        land = d > 0
        below = pixel.shift(land, 0, 1) | pixel.shift(land, 0, 2) | pixel.shift(land, 0, 3) | pixel.shift(land, 0, 4)
        pixel.paint(img, (d > -3 - frame % 2) & ((xx + yy * 3 + frame) % 7 < 4), WELL[3])
        pixel.paint(img, pixel.shift(below, 0, 1) & ~land, WELL[1])
        pixel.paint(img, below & ~land, PLATE[1])
        pixel.paint(img, pixel.shift(land, 0, 1) & ~land, WELL[0])
        pixel.over(img, np.where(land[..., None], wide(floor), 0).astype(np.uint8))
        for reach, color in ((7, PLATE[0]), (6, PLATE[3]), (4.6, BRASS[1]), (3.6, BRASS[3]), (2.4, BRASS[1]), (1.4, PLATE[4])):
            pixel.paint(img, land & (d < reach), color)
        return img
    return paint
