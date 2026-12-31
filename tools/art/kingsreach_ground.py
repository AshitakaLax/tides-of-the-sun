"""The ground of Kingsreach: honey-colored setts, pale flags on the great stair, clipped lawns and hedges, the
walls that hold up four terraces, harbor timber and the green water of the lagoon.

Old, warm and swept every morning. `make_tiles_kingsreach.py` puts the tiles on the sheet.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import palette
import pixel
import tiles
from ground import JAGGED, SMOOTH, flat, marked, stamp, water
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
COB, FLAG, WALL, PATH, HEDGE_GREEN, LAWN, LEAF, BLOOM, TIMBER, SEA, LAGOON = (RAMP[n] for n in (
    "honey_cobble", "honey_flag", "honey_wall", "garden_path", "clipped", "palace_garden", "bloom_leaf", "bougainvillea", "quay_plank", "lagoon_deep", "lagoon"))
Painter = Callable[[int, int, int], np.ndarray]
YY, XX = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]


# Green ---------------------------------------------------------------------------------------------

BLADE, TUFT = "3.\n13", "3..3\n1313\n.11."
CALM_GRASS = marked("palace_garden", 2, [(4, 6, BLADE), (12, 12, "1")])
GRASS = [
    marked("palace_garden", 2, [(2, 3, BLADE), (10, 6, "3"), (5, 12, BLADE), (13, 13, "1")]),
    marked("palace_garden", 2, [(8, 3, BLADE), (3, 10, "3"), (13, 11, BLADE)]),
    marked("palace_garden", 2, [(1, 8, TUFT), (11, 2, "3"), (9, 12, BLADE)]),
    marked("palace_garden", 2, [(4, 5, BLADE), (11, 9, "w.w\n3y1\nw3w"), (2, 13, "1")], {"w": "#fbf7e6", "y": RAMP["coral_gold"][2]}),
]
CALM_ROAD = marked("garden_path", 2, [(4, 7, "1"), (11, 10, "3")])
ROAD = [
    marked("garden_path", 2, [(3, 4, "33"), (11, 2, "1"), (8, 11, "3"), (13, 9, "1"), (5, 14, "1")]),
    marked("garden_path", 2, [(6, 2, "1"), (12, 8, "33"), (2, 9, "3"), (6, 13, "11")]),
    marked("garden_path", 2, [(4, 6, "3"), (12, 3, "b.\nbB"), (11, 13, "1"), (1, 11, "33")], {"b": BLOOM[3], "B": BLOOM[2]}),
]


def hedge_top(variant: int) -> np.ndarray:
    """A clipped hedge from above: small leaves, close together, and a few blossoms that nobody had the
    heart to cut."""
    g = HEDGE_GREEN
    img = flat(g[2])
    low, high = mix(g[2], g[1], 0.6), mix(g[2], g[3], 0.75)
    for y in range(T):
        for x in range(T):
            k = (x * 5 + y * 3 + (y // 2) * 7) % 11
            if k in (0, 4):
                pixel.put(img, x, y, high)
            elif k in (2, 7):
                pixel.put(img, x, y, low)
            elif k == 9 and (x + y) % 2:
                pixel.put(img, x, y, g[1])
    spots = ((), ((4, 5), (11, 10)), (), ((8, 3),))[variant]
    for x, y in spots:
        stamp(img, x, y, ".3.\n323\n.2.", {"3": BLOOM[3], "2": BLOOM[2]})
    return img


THICKET = [hedge_top(v) for v in range(4)]


# Stone people walk on ------------------------------------------------------------------------------

def setts(variant: int) -> np.ndarray:
    """The street: honey-colored setts in running bond, soft at the corners after three hundred years."""
    joint, soft, dim = mix(COB[2], COB[1], 0.5), mix(COB[2], COB[3], 0.55), mix(COB[2], COB[1], 0.16)
    img = flat(COB[2])
    number = 0
    for row, starts in enumerate(((0, 6, 11), (3, 8, 14), (1, 6, 12), (4, 9, 15))):
        y = row * 4
        pixel.rect(img, 0, y + 3, T, 1, joint)
        for k, x in enumerate(starts):
            w = (starts + (starts[0] + T,))[k + 1] - x
            tone = (number * 5 + variant * 7) % 13
            color = soft if tone in (0, 6) else dim if tone in (3, 9) else None
            if color:
                for i in range(w - 1):
                    for j in range(3):
                        pixel.put(img, (x + i) % T, y + j, color)
            for j in range(3):
                pixel.put(img, (x + w - 1) % T, y + j, joint)
            pixel.put(img, (x + w - 2) % T, y + 2, joint)
            if tone in (0, 4, 8):
                pixel.put(img, x % T, y, COB[3])
                pixel.put(img, (x + 1) % T, y, COB[3] if tone else COB[4])
            number += 1
    if variant == 3:
        stamp(img, 5, 6, "b.\nBb", {"b": mix(BLOOM[3], COB[3], 0.25), "B": BLOOM[2]})
    return img


CALM_COBBLE = setts(1)


def flags(variant: int) -> np.ndarray:
    """Broad pale flags, two to a tile, laid for a procession."""
    seam, soft = mix(FLAG[2], FLAG[1], 0.55), mix(FLAG[2], FLAG[3], 0.6)
    img = flat(FLAG[2])
    for y, x in ((0, 7), (8, 15)):
        pixel.rect(img, 0, y + 7, T, 1, seam)
        pixel.rect(img, 0, y, T, 1, soft)
        pixel.rect(img, x, y, 1, 7, seam)
    if variant == 1:
        pixel.rect(img, 9, 1, 6, 5, soft)
        stamp(img, 2, 11, "s.\n.s", {"s": seam})
    elif variant == 2:
        stamp(img, 2, 2, "3..\n.33", {"3": FLAG[3]})
        stamp(img, 10, 11, "s..\n.ss", {"s": seam})
    elif variant == 3:
        pixel.rect(img, 1, 9, 6, 5, mix(FLAG[2], FLAG[1], 0.14))
        stamp(img, 11, 3, "33", {"3": FLAG[4]})
    return img


CALM_FLAG = flags(0)


def treads(variant: int = 0) -> np.ndarray:
    """Four broad steps to a tile. The grand stair is seventeen tiles high, which makes sixty-eight."""
    img = flat(FLAG[2])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, FLAG[4])
        pixel.rect(img, 0, y + 1, T, 1, FLAG[3])
        pixel.rect(img, 0, y + 3, T, 1, mix(FLAG[1], FLAG[0], 0.25))
        pixel.rect(img, (y * 3 + 2 + variant * 5) % 11, y + 2, 5, 1, mix(FLAG[2], FLAG[1], 0.4))
        pixel.rect(img, (y * 5 + 4 + variant * 3) % 10, y, 4, 1, FLAG[3])
    return img


def boards(variant: int) -> np.ndarray:
    """Harbor timber laid across, bleached by salt, with iron bolts."""
    img = flat(TIMBER[2])
    for i in range(3):
        y, h = (0, 5, 11)[i], (5, 6, 5)[i]
        if (i * 2 + variant) % 3 == 0:
            pixel.rect(img, 0, y, T, h, mix(TIMBER[2], TIMBER[1], 0.22))
        pixel.rect(img, 0, y, T, 1, TIMBER[3])
        pixel.rect(img, 0, y + h - 1, T, 1, mix(TIMBER[1], TIMBER[0], 0.6))
        pixel.rect(img, (variant * 5 + i * 7) % 11, y + 2, 5, 1, mix(TIMBER[2], TIMBER[1], 0.6))
        joint = (4 + variant * 6 + i * 5) % T
        if (i + variant) % 3 == 1:
            pixel.rect(img, joint, y, 1, h - 1, TIMBER[0])
            for dx in (-2, 2):
                pixel.put(img, (joint + dx) % T, y + 2, TIMBER[1])
    return img


DEEP = [water("lagoon_deep", f, [(7, 4, 7, 1), (0, 12, 5, 3)], [(10, 5, 3)]) for f in range(4)]
SHALLOW = [water("lagoon", f, [(1, 3, 7, 0), (8, 11, 6, 2)], [(4, 3, 0), (11, 11, 2)]) for f in range(4)]


# The walls that hold up a terrace ------------------------------------------------------------------

def crown(variant: int) -> np.ndarray:
    """The top of a wall, and yards nobody gets to: broad flags with grass in the joints."""
    img = flat(mix(WALL[2], WALL[3], 0.25))
    seam = mix(WALL[2], WALL[1], 0.55)
    for y, x in ((7, (4, 11)[variant % 2]), (15, (12, 3)[variant % 2])):
        pixel.rect(img, 0, y, T, 1, seam)
        pixel.rect(img, x, y - 7, 1, 7, seam)
    ink = {"a": LEAF[1], "b": LEAF[2], "c": LEAF[3]}
    if variant == 1:
        stamp(img, 5, 5, ".c.\nbab", ink)
    else:
        stamp(img, 10, 13, "c.b\nbab", ink)
    return img


FIT, WARM = mix(WALL[2], WALL[3], 0.55), mix(WALL[2], WALL[1], 0.28)


def blocks(variant: int, foot: bool) -> np.ndarray:
    """The face of a terrace wall: great dressed blocks under a rounded coping. The seams meet in every
    variant."""
    img = flat(WALL[2])
    courses = ((0, 6), (6, 7), (13, 3)) if foot else ((4, 6), (10, 6))
    seam = mix(WALL[1], WALL[2], 0.15)
    for c, (y, h) in enumerate(courses):
        starts = ((2, 10), (6, 14), (2, 10))[c]
        for k, x in enumerate(starts):
            tone = (c * 5 + k * 3 + variant * 4 + foot * 2) % 7
            for i in range(8):
                if tone in (0, 4):
                    pixel.rect(img, (x + i) % T, y, 1, h, FIT if tone == 0 else WARM)
                pixel.put(img, (x + i) % T, y, WALL[3])
                pixel.put(img, (x + i) % T, y + h - 1, seam)
            pixel.rect(img, (x + 7) % T, y, 1, h, seam)
            pixel.rect(img, x % T, y + 1, 1, h - 2, WALL[3])
            pixel.put(img, (x + 7) % T, y + h - 1, WALL[1])
    if foot:
        pixel.rect(img, 0, 13, T, 1, WALL[3])
        pixel.rect(img, 0, 14, T, 1, WALL[1])
        pixel.rect(img, 0, 15, T, 1, WALL[0])
    else:
        for y, color in enumerate((WALL[4], WALL[3], WALL[2], WALL[0], WALL[1])):
            pixel.rect(img, 0, y, T, 1, color)
    ink = {"1": LEAF[1], "2": LEAF[2], "3": LEAF[3], "b": BLOOM[2], "B": BLOOM[3]}
    if variant == 2 and foot:  # a caper bush in a joint
        stamp(img, 4, 4, "..3..3\n.32123\n323213\n.2121.\n..1...", ink)
    elif variant == 3 and foot:
        stamp(img, 9, 8, "3.3.\n.323\n3212\n1111", ink)
    elif variant == 3:  # a drain hole and what the rain has written below it
        pixel.rect(img, 9, 8, 4, 3, WALL[0])
        pixel.rect(img, 10, 9, 2, 2, "#2b2233")
        pixel.rect(img, 10, 11, 2, 5, mix(WALL[1], WALL[2], 0.4))
    elif variant == 4 and not foot:  # an iron ring for a banner
        stamp(img, 6, 7, ".ii.\ni..i\ni..i\n.ii.", {"i": RAMP["iron"][1]})
    return img


FACES, FEET = [blocks(v, False) for v in range(5)], [blocks(v, True) for v in range(4)]

# Edges ---------------------------------------------------------------------------------------------

STRAIGHT = Bank(0, [0.0] * T, 0.01)
TURF = Bank(1.8, [v * 0.7 for v in JAGGED], 4)
BUSH = Bank(1.0, [0, 0.6, 1, 1, 0.4, 0, 0, 0.6, 1, 0.4, 0, 0, 0.6, 1, 0.6, 0], 3)
REEF = Bank(4.2, [-v for v in SMOOTH], 5)
FLOOR = {"cobble": lambda f: CALM_COBBLE, "paving": lambda f: CALM_FLAG, "grass": lambda f: CALM_GRASS, "road": lambda f: CALM_ROAD, "pier": lambda f: boards(0),
         "deep": lambda f: DEEP[f], "shallow": lambda f: SHALLOW[f], "stairs": lambda f: treads(), "terrace": lambda f: crown(0)}
SHADE = {"cobble": COB[1], "paving": FLAG[1], "grass": LAWN[1], "road": PATH[1], "pier": TIMBER[1], "deep": SEA[1], "shallow": LAGOON[1], "stairs": WALL[1]}


def parapet(under: str) -> Painter:
    """The rim of a wall from above: a strip of the street behind it, then a broad rounded coping."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        img = wide(FLOOR[under](frame))
        back = np.where(mask & tiles.N, -99, 3 - YY)
        body = (d >= 0) & (back <= 0)
        inner = np.where(mask & tiles.N, d, np.minimum(d, YY - 3))
        pixel.over(img, np.where(body[..., None], wide(crown(number % 2)), 0).astype(np.uint8))
        rim = body & (inner < 8)
        pixel.paint(img, rim, WALL[3])
        joint = rim & ((XX % T == 7) & (YY < 11) | (YY % T == 7) & (YY >= 11)) & (inner >= 1)
        pixel.paint(img, rim & (inner >= 5), mix(WALL[2], WALL[3], 0.5))
        pixel.paint(img, joint, mix(WALL[2], WALL[1], 0.6))
        pixel.paint(img, body & (inner >= 8) & (inner < 9), mix(WALL[1], WALL[0], 0.25))
        pixel.paint(img, body & (inner >= 1) & (inner < 2.2) & ((YY < 7) | (XX < 6)), WALL[4])
        pixel.paint(img, body & (inner >= 0) & (inner < 1), WALL[0])
        pixel.paint(img, facing(body, -1, 0) | facing(body, 1, 0), WALL[0])
        return img

    return paint


def turf(under: str) -> Painter:
    """A lawn behind a low curb of honey stone. The front of the curb faces us."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        img = wide(CALM_GRASS)
        curb = d < 4
        pixel.paint(img, curb, WALL[3])
        pixel.paint(img, curb & ((XX + YY) % T == 6), WALL[1])
        pixel.paint(img, (d >= 1) & (d < 2), WALL[4])
        pixel.paint(img, d < 1, WALL[0])
        pixel.paint(img, (d >= 4) & (d < 5), LAWN[1])
        if not mask & tiles.S:
            front = YY >= 11
            pixel.paint(img, front, WALL[2])
            pixel.paint(img, YY == 11, WALL[4])
            pixel.paint(img, front & (YY > 11) & (XX % T == 6), WALL[1])
            pixel.paint(img, YY == 10, LAWN[1])
            pixel.paint(img, YY >= 15, WALL[0])
            for bit, near in ((tiles.WEST, XX < 1), (tiles.E, XX > 14)):
                if not mask & bit:
                    pixel.paint(img, near, WALL[0])
        fringe = np.array(JAGGED)[(XX + YY * 3) % T] > 0.9
        pixel.paint(img, (d >= 4) & (d < 5) & fringe & (YY < 10), LAWN[3])
        return img

    return paint


def path_in_grass(mask: int, frame: int, number: int) -> np.ndarray:
    """A gravel path that the lawn leans over a little."""
    path = TURF.distance(mask) > 0
    img = wide(CALM_ROAD)
    lawn = ~path
    pixel.paint(img, pixel.shift(lawn, 0, 1) & ~lawn, PATH[1])
    pixel.over(img, np.where(lawn[..., None], wide(CALM_GRASS), 0).astype(np.uint8))
    pixel.paint(img, facing(lawn, -1, 0) | facing(lawn, 0, -1), LAWN[3])
    pixel.paint(img, facing(lawn, 1, 0), LAWN[1])
    pixel.paint(img, facing(lawn, 0, 1), LAWN[0])
    return img


def curbed(ground: str, light: list[str]) -> Painter:
    """A floor with a border of long stones where it meets another one."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        img = wide(FLOOR[ground](0))
        pixel.paint(img, d < 5, light[3])
        pixel.paint(img, (d < 5) & (d >= 1) & ((XX + YY) % T == 9), mix(light[3], light[1], 0.6))
        pixel.paint(img, d < 1, light[1])
        pixel.paint(img, (d >= 1) & (d < 2), light[4])
        pixel.paint(img, (d >= 4) & (d < 5), mix(light[2], light[1], 0.6))
        return img

    return paint


def hedge(under: str) -> Painter:
    """A clipped hedge as high as a hip: a lit top with square shoulders, and a darker side toward us."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        bush = BUSH.distance(mask) > 0
        g = HEDGE_GREEN
        img = wide(FLOOR[under](0))
        below = (pixel.shift(bush, 0, 1) | pixel.shift(bush, 1, 1) | pixel.shift(bush, 1, 0)) & ~bush
        pixel.paint(img, below, SHADE[under])
        pixel.over(img, np.where(bush[..., None], wide(THICKET[number % 4]), 0).astype(np.uint8))
        lit = facing(bush, -1, 0) | facing(bush, 0, -1)
        near = bush & ~lit & (pixel.shift(lit, 1, 0) | pixel.shift(lit, 0, 1))
        pixel.paint(img, near, g[4])
        pixel.paint(img, bush & ~lit & ~near & (pixel.shift(near, 1, 0) | pixel.shift(near, 0, 1)) & ((XX + YY) % 3 > 0), g[3])
        if not mask & tiles.S:
            side = bush & (YY >= 9)
            pixel.paint(img, side, g[1])
            pixel.paint(img, side & ((XX * 5 + YY * 3) % 7 < 2), mix(g[1], g[2], 0.7))
            pixel.paint(img, side & ((XX * 3 + YY * 5) % 11 == 0), g[0])
            pixel.paint(img, bush & (YY == 8), g[3])
            if number % 3 == 0:
                for x, y in ((4, 10), (11, 12)):
                    for dx, dy, tone in ((0, 0, 3), (1, 0, 2), (0, 1, 2)):
                        pixel.paint(img, side & (XX == x + dx) & (YY == y + dy), BLOOM[tone])
        pixel.paint(img, facing(bush, -1, 0) | facing(bush, 0, -1) | facing(bush, 1, 0) | facing(bush, 0, 1), g[0])
        return img

    return paint


def _cheeks(img: np.ndarray, mask: int, left: tuple, right: tuple) -> None:
    """The stone rails beside a stair. Each color is one column, from the outside in."""
    if not mask & tiles.WEST:
        for x, color in enumerate(left):
            pixel.paint(img, XX == x, color)
    if not mask & tiles.E:
        for x, color in enumerate(right):
            pixel.paint(img, XX == 15 - x, color)


def stair_side(mask: int, frame: int, number: int) -> np.ndarray:
    """Stairs between two walls, with a broad stone cheek on each side."""
    img = wide(treads(number % 2))
    _cheeks(img, mask, (WALL[2], WALL[3], WALL[4], WALL[3], WALL[0], FLAG[1]), (WALL[1], WALL[3], WALL[4], WALL[3], WALL[0]))
    joint = (YY == 7) & ((XX < 4) if not mask & tiles.WEST else (XX > 11) if not mask & tiles.E else False)
    pixel.paint(img, joint, mix(WALL[2], WALL[1], 0.6))
    return img


def quay_rim(ground: str) -> Painter:
    """A quay that ends at the water: long coping stones, and below them the first of the wall."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        img = wide(FLOOR[ground](0))
        side = d < 5
        pixel.paint(img, side, WALL[3])
        pixel.paint(img, side & (d < 1), WALL[0])
        pixel.paint(img, side & (d >= 1) & (d < 2), WALL[4])
        pixel.paint(img, side & (d >= 4), WALL[1])
        pixel.paint(img, side & (d >= 1) & (d < 4) & ((XX + YY) % T == 8), WALL[1])
        if not mask & tiles.S:
            low = YY >= 5
            pixel.paint(img, low, WALL[3])
            pixel.paint(img, YY == 5, WALL[1])
            pixel.paint(img, YY == 6, WALL[4])
            pixel.paint(img, low & (YY > 5) & (YY < 11) & (XX % T == 11), WALL[1])
            pixel.paint(img, low & (YY > 6) & (YY < 10) & (XX % T == 12), WALL[4])
            pixel.paint(img, YY == 10, mix(WALL[2], WALL[3], 0.3))
            pixel.paint(img, YY == 11, WALL[0])
            pixel.paint(img, YY > 11, WALL[1])
            pixel.paint(img, (YY > 11) & (XX % 8 == 5), mix(WALL[1], WALL[0], 0.5))
            for bit, near in ((tiles.WEST, XX < 1), (tiles.E, XX > 14)):
                if not mask & bit:
                    pixel.paint(img, near, WALL[0])
        return img

    return paint


def stair_in_water(mask: int, frame: int, number: int) -> np.ndarray:
    """The landing stair: its lowest steps are green and wet, and go on under the water."""
    img = wide(treads(number % 2))
    _cheeks(img, mask, (WALL[0], WALL[4], WALL[3], WALL[1]), (WALL[0], WALL[1], WALL[3], WALL[4]))
    if not mask & tiles.S:
        wet = mix(FLAG[1], LEAF[1], 0.4)
        line = 9 + (0, 1, 2, 1)[frame]
        pixel.paint(img, (YY >= 4) & (YY % 4 != 3) & (YY < 8), mix(FLAG[2], FLAG[1], 0.4))
        pixel.paint(img, (YY >= 8) & (YY < 11), wet)
        pixel.paint(img, YY == 8, mix(FLAG[2], wet, 0.4))
        sea = YY >= line
        pixel.over(img, np.where(sea[..., None], wide(DEEP[frame]), 0).astype(np.uint8))
        pixel.paint(img, (YY == 12) & sea & (XX % 7 != frame), mix(SEA[2], FLAG[1], 0.35))
        pixel.paint(img, (YY == line) & ((XX * 3 + frame * 5) % 11 < 7), SEA[4])
        pixel.paint(img, (YY == line + 1) & ((XX * 3 + frame * 5) % 11 > 5), SEA[3])
    return img


def wharf_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A timber pier over the water: a beam along its sides, and toward us the heads of its posts."""
    img = wide(boards(number % 3))
    _cheeks(img, mask, (TIMBER[0], TIMBER[4], TIMBER[3], TIMBER[1]), (TIMBER[0], TIMBER[1], TIMBER[2], TIMBER[0]))
    if not mask & tiles.N:
        pixel.paint(img, YY == 0, TIMBER[0])
        pixel.paint(img, YY == 1, TIMBER[4])
        pixel.paint(img, (YY == 2) | (YY == 3), mix(TIMBER[2], TIMBER[3], 0.4))
        pixel.paint(img, YY == 4, TIMBER[1])
    if not mask & tiles.S:
        pixel.paint(img, YY == 8, TIMBER[0])
        pixel.paint(img, YY == 9, TIMBER[4])
        pixel.paint(img, (YY == 10) | (YY == 11), TIMBER[2])
        pixel.paint(img, YY == 12, TIMBER[0])
        pixel.paint(img, YY > 12, TIMBER[1])
        for x in (3, 11):
            pixel.paint(img, (YY > 8) & (YY < 12) & (XX == x), TIMBER[1])
            pixel.paint(img, (YY > 8) & (YY < 11) & (XX == x + 1), RAMP["iron"][1])
        pixel.paint(img, YY == 15, TIMBER[0])
    return img


def sill(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the timber meets the stone quay: one long iron-bound beam."""
    img = wide(boards(number % 3))
    d = STRAIGHT.distance(mask)
    pixel.paint(img, d < 4, TIMBER[2])
    pixel.paint(img, d < 1, TIMBER[0])
    pixel.paint(img, (d >= 1) & (d < 2), TIMBER[4])
    pixel.paint(img, (d >= 3) & (d < 4), TIMBER[0])
    pixel.paint(img, (d >= 2) & (d < 3) & ((XX + YY) % 8 == 3), RAMP["iron"][1])
    return img


def reef_edge(mask: int, frame: int, number: int) -> np.ndarray:
    """Pale water where the lagoon's floor drops away: one step of middle blue, then the deep."""
    d = REEF.distance(mask)
    img = wide(DEEP[frame])
    middle = mix(LAGOON[1], SEA[2], 0.5)
    pixel.paint(img, d > -2.6, mix(middle, SEA[2], 0.5))
    pixel.paint(img, (d > -2.6) & (d < -1.6) & ((XX + YY * 2 + frame) % 5 < 2), SEA[2])
    pixel.paint(img, d > -0.6, middle)
    pixel.over(img, np.where((d > 0.8)[..., None], wide(SHALLOW[frame]), 0).astype(np.uint8))
    pixel.paint(img, (d > 0.8) & (d < 1.9) & ((XX * 3 + YY + frame * 2) % 8 < 3), LAGOON[3])
    return img
