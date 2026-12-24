"""The ground of Brass Quay: wet cobbles, pale paving, timber, harbor water, and the walls and stairs
that lift one street above the next. Straight edges everywhere: people built this."""

from __future__ import annotations

from typing import Callable

import numpy as np

import ground
import palette
import pixel
import tiles
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
COB, PAVE, WALL, SEA, TIMBER = (RAMP[n] for n in ("cobble", "paving", "terrace", "harbor", "timber"))
FULL = T + 2 * PAD
YY, XX = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
STRAIGHT = Bank(0, [0.0] * T, 0.01)
CURB = Bank(1.0, [0.0] * T, 3)


# Streets -------------------------------------------------------------------------------------------

def setts(variant: int) -> np.ndarray:
    """Round-headed cobbles in rows. The joints are the same in every variant, the odd stones are not."""
    joint, soft = mix(COB[2], COB[1], 0.42), mix(COB[2], COB[3], 0.45)
    img = ground.flat(COB[2])
    number = 0
    for row, starts in enumerate(((0, 5, 11), (3, 8, 13), (1, 6, 12), (4, 10, 14))):
        y = row * 4
        pixel.rect(img, 0, y + 3, T, 1, joint)
        for k, x in enumerate(starts):
            w = ((starts + (starts[0] + T,))[k + 1]) - x
            tone = (number * 7 + variant * 5) % 12
            for i in range(w - 1):
                for j in range(3):
                    if tone == 0:
                        pixel.put(img, (x + i) % T, y + j, soft)
                    elif tone == 5:
                        pixel.put(img, (x + i) % T, y + j, mix(COB[2], COB[1], 0.2))
            for j in range(3):
                pixel.put(img, (x + w - 1) % T, y + j, joint)
            pixel.put(img, (x + w - 2) % T, y + 2, joint)
            if tone in (0, 3, 8):  # rain still stands on some of them
                pixel.put(img, x % T, y, COB[3])
                pixel.put(img, (x + 1) % T, y, COB[4] if tone == 3 and variant % 2 else COB[3])
            number += 1
    return img


def slabs(variant: int) -> np.ndarray:
    """Worn square flags, laid corner to corner."""
    seam, soft = mix(PAVE[2], PAVE[1], 0.5), mix(PAVE[2], PAVE[3], 0.5)
    img = ground.flat(PAVE[2])
    for y in range(T):
        for x in range(T):
            a, b = (x + y) % T, (x - y) % T
            if (x // 8 + y // 8 + variant) % 4 == 0 and a > 0:
                pixel.put(img, x, y, soft)
            if a == 0 or b == 0:
                pixel.put(img, x, y, seam)
    marks = (((3, 8), (12, 7)), ((8, 3), (9, 13)), ((13, 9), (2, 7)), ((8, 11), (7, 4)))[variant]
    for x, y in marks:
        pixel.rect(img, x, y, 2, 1, PAVE[3])
        pixel.put(img, x + 1, y + 1, seam)
    return img


def harbor(frame: int) -> np.ndarray:
    """Calm water between the piers: short dashes that drift, and now and then a glint."""
    return ground.water("harbor", frame, [(7, 3, 6, 1), (0, 9, 5, 3), (9, 14, 4, 0)], [(12, 6, 3), (3, 13, 1)])


def boards(variant: int) -> np.ndarray:
    """Thick wharf timber laid across, silver-brown from salt, with iron bolts."""
    img = ground.flat(TIMBER[2])
    for i in range(3):
        y, h = (0, 5, 11)[i], (5, 6, 5)[i]
        shade = (i * 2 + variant) % 3
        if shade == 0:
            pixel.rect(img, 0, y, T, h, mix(TIMBER[2], TIMBER[1], 0.25))
        pixel.rect(img, 0, y, T, 1, TIMBER[3])
        pixel.rect(img, 0, y + h - 1, T, 1, TIMBER[0])
        pixel.rect(img, (variant * 5 + i * 7) % 11, y + 2, 5, 1, mix(TIMBER[2], TIMBER[1], 0.6))
        joint = (4 + variant * 6 + i * 5) % T
        if (i + variant) % 3 == 1:
            pixel.rect(img, joint, y, 1, h - 1, TIMBER[0])
            for dx in (-2, 2):
                pixel.put(img, (joint + dx) % T, y + 2, TIMBER[1])
    return img


def treads(variant: int = 0) -> np.ndarray:
    """Four broad steps to a tile: a lit nose, a worn tread, a dark riser."""
    img = ground.flat(WALL[3])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, WALL[4])
        pixel.rect(img, 0, y + 2, T, 1, mix(WALL[2], WALL[3], 0.3))
        pixel.rect(img, 0, y + 3, T, 1, WALL[1])
        pixel.rect(img, (y * 3 + 2 + variant * 5) % 13, y + 1, 3, 1, WALL[4])
        pixel.rect(img, (y * 5 + 7 + variant * 3) % 12, y + 3, 4, 1, WALL[0])
        pixel.put(img, (y * 7 + 3) % T, y + 1, WALL[2])
    return img


# The walls that hold up a street -------------------------------------------------------------------

def flags(variant: int) -> np.ndarray:
    """The top of a wall, or a yard nobody can get to."""
    seam = mix(WALL[2], WALL[1], 0.4)
    img = ground.flat(WALL[2])
    pixel.rect(img, 0, 7, T, 1, seam)
    pixel.rect(img, 0, 15, T, 1, seam)
    pixel.rect(img, (4, 11)[variant % 2], 0, 1, 8, seam)
    pixel.rect(img, (12, 3)[variant % 2], 8, 1, 8, seam)
    pixel.rect(img, 2 + variant * 4, 3, 3, 1, WALL[3])
    pixel.rect(img, 11 - variant * 3, 11, 2, 1, WALL[3])
    return img


def blocks(variant: int, foot: bool) -> np.ndarray:
    """Two rows of tiles make a face: the upper one hangs under the coping, the lower one stands in the
    street. The seams meet in every variant."""
    img = ground.flat(WALL[2])
    soft, warm = mix(WALL[2], WALL[3], 0.5), mix(WALL[2], WALL[1], 0.35)
    top = 0 if foot else 3
    courses = ((0, 5), (5, 5), (10, 6)) if foot else ((3, 4), (7, 5), (12, 4))
    for c, (y, h) in enumerate(courses):
        starts = ((0, 7), (4, 12), (1, 9))[c if not foot else (c + 1) % 3]
        for k, x in enumerate(starts):
            w = (starts[1] - starts[0]) if k == 0 else T - starts[1] + starts[0]
            tone = (c * 5 + k * 3 + variant * 4 + foot * 2) % 7
            if tone in (0, 4):
                for i in range(w):
                    pixel.rect(img, (x + i) % T, y, 1, h, soft if tone == 0 else warm)
            for i in range(w):
                pixel.put(img, (x + i) % T, y, WALL[3])
                pixel.put(img, (x + i) % T, y + h - 1, WALL[1])
            pixel.rect(img, (x + w - 1) % T, y, 1, h, WALL[1])
            pixel.rect(img, x, y + 1, 1, h - 2, WALL[3])
    if not foot:
        pixel.rect(img, 0, 0, T, 1, WALL[4])
        pixel.rect(img, 0, 1, T, 1, WALL[3])
        pixel.rect(img, 0, 2, T, 1, WALL[0])
        pixel.rect(img, 0, 3, T, 1, WALL[1])
    else:
        pixel.rect(img, 0, 13, T, 1, WALL[1])
        pixel.rect(img, 0, 14, T, 1, mix(WALL[1], WALL[0], 0.5))
        pixel.rect(img, 0, 15, T, 1, WALL[0])
    leaf = RAMP["leaf"]
    if variant == 2:  # a fern in a joint
        ground.stamp(img, 5, top + 6, "..b.\nbab.\n.abb\n.a..", {"a": leaf[1], "b": leaf[2]})
    if variant == 3 and foot:  # moss where the rain runs down
        for x, h in ((9, 3), (10, 5), (11, 4), (12, 2)):
            pixel.rect(img, x, 13 - h, 1, h, mix(leaf[2], WALL[1], 0.45))
    if variant == 3 and not foot:  # a drain hole
        pixel.rect(img, 9, 9, 4, 3, WALL[0])
        pixel.rect(img, 10, 10, 2, 2, "#2b2233")
        pixel.rect(img, 10, 12, 2, 4, mix(WALL[1], WALL[0], 0.25))
    return img


CALM_COBBLE, CALM_PAVING = setts(1), slabs(1)
FLOOR = {"cobble": lambda f: CALM_COBBLE, "paving": lambda f: CALM_PAVING, "pier": lambda f: boards(0), "grass": lambda f: ground.CALM_GRASS,
         "deep": harbor, "stairs": lambda f: treads()}
SHADE = {"cobble": COB[1], "paving": PAVE[1], "pier": TIMBER[1], "grass": RAMP["grass"][1], "deep": SEA[1], "stairs": WALL[1]}


# Edges ---------------------------------------------------------------------------------------------

def parapet(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The rim of a wall seen from above: a strip of the street behind it, then a thick coping."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = STRAIGHT.distance(mask)
        img = wide(FLOOR[under](frame))
        back = np.where(mask & tiles.N, -99, 3 - YY)  # the street reaches a little into the tile in the north
        body = (d >= 0) & (back <= 0)
        inner = np.where(mask & tiles.N, d, np.minimum(d, YY - 3))
        pixel.over(img, np.where(body[..., None], wide(flags(number % 4)), 0).astype(np.uint8))
        rim = body & (inner < 9)
        pixel.paint(img, rim, WALL[3])
        pixel.paint(img, rim & ((XX % 8 == 7) & (YY < 12) | (YY % 8 == 7) & (YY >= 12)) & (inner >= 1), mix(WALL[3], WALL[1], 0.45))
        pixel.paint(img, body & (inner >= 9) & (inner < 10), WALL[1])
        pixel.paint(img, body & (inner >= 1) & (inner < 2.2) & ((YY < 7) | (XX < 6)), WALL[4])
        pixel.paint(img, body & (inner >= 0) & (inner < 1), WALL[0])
        pixel.paint(img, facing(body, -1, 0) | facing(body, 1, 0), WALL[0])
        return img

    return paint


def quay_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """Cobbles that end at the water: long granite coping stones, and below them the first of the wall."""
    d = STRAIGHT.distance(mask)
    img = wide(CALM_COBBLE)
    south = not mask & tiles.S
    side = d < 5
    pixel.paint(img, side, WALL[3])
    pixel.paint(img, side & (d < 1), WALL[0])
    pixel.paint(img, side & (d >= 1) & (d < 2), WALL[4])
    pixel.paint(img, side & (d >= 4), WALL[1])
    pixel.paint(img, side & (d >= 1) & (d < 4) & ((XX + YY) % T == 8), WALL[1])
    if south:
        low = YY >= 6
        pixel.paint(img, low, WALL[3])
        pixel.paint(img, YY == 6, WALL[1])
        pixel.paint(img, YY == 7, WALL[4])
        pixel.paint(img, low & (YY > 6) & (YY < 12) & (XX % T == 11), WALL[1])
        pixel.paint(img, low & (YY > 7) & (YY < 11) & (XX % T == 12), WALL[4])
        pixel.paint(img, YY == 11, mix(WALL[2], WALL[3], 0.3))
        pixel.paint(img, YY == 12, WALL[0])
        pixel.paint(img, YY > 12, WALL[1])
        pixel.paint(img, (YY > 12) & (XX % 8 == 5), WALL[0])
        for bit, near in ((tiles.WEST, XX < 1), (tiles.E, XX > 14)):
            if not mask & bit:
                pixel.paint(img, near, WALL[0])
    return img


def wharf_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A pier over the water: a beam along its sides, a bumper of old rope, and the heads of its posts."""
    img = wide(boards(number % 3))
    if not mask & tiles.WEST:
        for x, shade in ((0, 0), (1, 4), (2, 3), (3, 1)):
            pixel.paint(img, XX == x, TIMBER[shade])
    if not mask & tiles.E:
        for x, shade in ((15, 0), (14, 1), (13, 2), (12, 0)):
            pixel.paint(img, XX == x, TIMBER[shade])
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


def square_edge(mask: int, frame: int, number: int) -> np.ndarray:
    """The square: a border of long pale stones between its flags and the cobbles of the street."""
    d = STRAIGHT.distance(mask)
    img = wide(CALM_PAVING)
    pixel.paint(img, d < 5, PAVE[3])
    pixel.paint(img, (d < 5) & ((XX + YY * 1) % T == 9) & (d >= 1), mix(PAVE[3], PAVE[1], 0.6))
    pixel.paint(img, d < 1, PAVE[1])
    pixel.paint(img, (d >= 1) & (d < 2), PAVE[4])
    pixel.paint(img, (d >= 4) & (d < 5), mix(PAVE[2], PAVE[1], 0.6))
    return img


def garden(under: str) -> Callable[[int, int, int], np.ndarray]:
    """A raised bed: a stone curb, then clipped grass that leans over it."""

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = CURB.distance(mask)
        img = wide(FLOOR[under](0))
        g = RAMP["grass"]
        body = d > 0
        pixel.paint(img, (pixel.shift(body, 1, 1) | pixel.shift(body, 0, 1)) & ~body, SHADE[under])
        pixel.over(img, np.where(body[..., None], wide(ground.CALM_GRASS), 0).astype(np.uint8))
        curb = body & (d < 4)
        pixel.paint(img, curb, WALL[3])
        pixel.paint(img, curb & ((XX + YY) % 8 == 6), WALL[1])
        pixel.paint(img, facing(body, -1, 0) | facing(body, 0, -1), WALL[4])
        pixel.paint(img, facing(body, 1, 0) | facing(body, 0, 1), WALL[0])
        if not mask & tiles.S:  # the front of the curb faces us and is a little higher
            front = body & (YY >= 11)
            pixel.paint(img, front, WALL[2])
            pixel.paint(img, front & (YY == 11), WALL[4])
            pixel.paint(img, front & (YY > 11) & (XX % 8 == 6), WALL[1])
            pixel.paint(img, facing(body, 0, 1), WALL[0])
            curb = curb | front
        blade = body & ~curb & pixel.grow(curb)
        pixel.paint(img, blade, g[1])
        lawn = body & ~curb & ~blade
        fringe = np.array(ground.JAGGED)[(XX + YY * 3) % T] > 0.9
        pixel.paint(img, blade & fringe, g[3])
        pixel.paint(img, pixel.shift(lawn, 0, 1) & curb & fringe & (YY < 13), g[2])
        return img

    return paint


def stair_side(mask: int, frame: int, number: int) -> np.ndarray:
    """Stairs between two walls: a stone rail with a lit top on each side."""
    img = wide(treads(number % 2))
    if not mask & tiles.WEST:
        for x, shade in ((0, 3), (1, 4), (2, 3), (3, 0), (4, 1)):
            pixel.paint(img, XX == x, WALL[shade])
    if not mask & tiles.E:
        for x, shade in ((15, 1), (14, 3), (13, 4), (12, 0)):
            pixel.paint(img, XX == x, WALL[shade])
    return img


def stair_in_water(mask: int, frame: int, number: int) -> np.ndarray:
    """The Dyers' steps: they go on under the water. The lowest ones are green and wet."""
    img = wide(treads(number % 2))
    if not mask & tiles.WEST:
        for x, shade in ((0, 0), (1, 4), (2, 3), (3, 1)):
            pixel.paint(img, XX == x, WALL[shade])
    if not mask & tiles.E:
        for x, shade in ((15, 0), (14, 1), (13, 3), (12, 4)):
            pixel.paint(img, XX == x, WALL[shade])
    if not mask & tiles.S:
        wet = mix(WALL[2], RAMP["leaf"][1], 0.4)
        line = 9 + (0, 1, 2, 1)[frame]
        pixel.paint(img, (YY >= 4) & (YY % 4 != 3) & (YY < 8), mix(WALL[2], WALL[1], 0.3))
        pixel.paint(img, (YY >= 8) & (YY < 11), wet)
        pixel.paint(img, YY == 8, mix(WALL[3], wet, 0.4))
        sea = YY >= line
        pixel.over(img, np.where(sea[..., None], wide(harbor(frame)), 0).astype(np.uint8))
        pixel.paint(img, (YY == 12) & sea & (XX % 7 != frame), mix(SEA[2], WALL[2], 0.35))
        pixel.paint(img, (YY == line) & ((XX * 3 + frame * 5) % 11 < 7), SEA[4])
        pixel.paint(img, (YY == line + 1) & ((XX * 3 + frame * 5) % 11 > 5), SEA[3])
    return img
