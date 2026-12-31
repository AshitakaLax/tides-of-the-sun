"""The ground of Glasswater: white walks on short piers, floors of glass with the lagoon under them, covered
walks, garden beds, and the wall that holds up the observatory.

`floor_light` is what the glass floors look like at night, when lamps under the water shine up through them.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import ground
import palette
import pixel
import steady
import tiles
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
WALK, BRASS, SEA, SHOAL, GLOW, LAWN, STONE, SAND = (RAMP[n] for n in (
    "white_walk", "crown_brass", "glass_lagoon", "lagoon", "lit_floor", "palace_garden", "palace_stone", "atoll_sand"))
YY, XX = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
ROUND = Bank(0, [0.0] * T, 6)
SQUARE = Bank(0, [0.0] * T, 0.01)
REEF = Bank(3.6, [-v for v in ground.SMOOTH], 6)
SEAM = mix(WALK[2], WALK[1], 0.42)
UNDER = mix(SEA[1], SEA[0], 0.45)  # water in the shade of a walk


# Water ---------------------------------------------------------------------------------------------

def lagoon(frame: int) -> np.ndarray:
    return ground.water("glass_lagoon", frame, [(6, 3, 7, 1), (0, 11, 5, 3)], [(9, 3, 3), (2, 11, 1)])


def shoal(frame: int) -> np.ndarray:
    """Pale water over sand. The sun draws a loose net on the bottom."""
    img = ground.water("lagoon", frame, [(1, 4, 6, 0), (8, 12, 6, 2)], [(12, 8, 2)])
    net = mix(SHOAL[2], SHOAL[3], 0.5)
    for x, y in ((3, 8), (4, 9), (5, 9), (6, 8), (12, 1), (13, 0), (14, 1)):
        pixel.put(img, (x + (0, 1, 1, 0)[frame]) % T, y, net)
    return img


def shoal_rim(mask: int, frame: int, number: int) -> np.ndarray:
    d = REEF.distance(mask)
    img = wide(lagoon(frame))
    pixel.paint(img, d > -2.4, mix(SEA[2], SHOAL[2], 0.4))
    pixel.paint(img, (d > -2.4) & (d < -1.4) & ((XX + YY * 2 + frame) % 5 < 2), SEA[2])
    pixel.paint(img, d > -0.4, mix(SEA[2], SHOAL[2], 0.72))
    pixel.over(img, np.where((d > 1.2)[..., None], wide(shoal(frame)), 0).astype(np.uint8))
    pixel.paint(img, (d > 1.2) & (d < 2.2) & ((XX * 3 + YY + frame * 2) % 8 < 3), SHOAL[3])
    return img


# White walks ---------------------------------------------------------------------------------------

def slabs(variant: int) -> np.ndarray:
    """Broad white slabs, one and a half to a tile, worn a little by the sea and by people deep in thought."""
    img = ground.flat(WALK[2])
    pixel.rect(img, 0, 7, T, 1, SEAM)
    pixel.rect(img, 0, 15, T, 1, SEAM)
    pixel.rect(img, 4, 0, 1, 7, SEAM)
    pixel.rect(img, 12, 8, 1, 7, SEAM)
    lit = mix(WALK[2], WALK[3], 0.55)
    marks = (((6, 2, 4), (1, 10, 3)), ((8, 4, 3), (14, 11, 2), (2, 13, 4)), ((1, 1, 2), (6, 11, 4)), ((10, 1, 3), (5, 5, 2), (0, 12, 2)))[variant]
    for x, y, n in marks:
        pixel.rect(img, x, y, n, 1, lit)
    if variant == 1:
        pixel.rect(img, 5, 8, 7, 7, lit)
        pixel.rect(img, 7, 11, 3, 1, WALK[2])
    if variant == 3:
        pixel.put(img, 14, 3, WALK[1])
        pixel.put(img, 13, 4, SEAM)
    return img


CALM = slabs(0)


def walk_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A walk that ends over the water: a brass line in a curb, and in front the thick edge of the slab with the
    dark below it."""
    d = ROUND.distance(mask)
    img = wide(lagoon(frame))
    body = d > 0
    if not mask & tiles.S:  # the slab ends two pixels early, and its last five are the front
        low = d.copy()
        low[:-2] = np.minimum(d[:-2], d[2:])
        face = low > 0
        d = low.copy()
        d[:-5] = np.minimum(low[:-5], low[5:])
        body = d > 0
        pixel.paint(img, pixel.shift(face, 0, 2) & ~face, UNDER)
        pixel.paint(img, face, WALK[1])
        pixel.paint(img, face & ((XX + 3) % 8 == 0), mix(WALK[1], WALK[0], 0.6))
        pixel.paint(img, face & pixel.shift(body, 0, 1), WALK[4])
        pixel.paint(img, face & ~pixel.shift(face, 0, -1), WALK[0])
        pixel.paint(img, facing(face, -1, 0) | facing(face, 1, 0), WALK[0])
    pixel.over(img, np.where(body[..., None], wide(slabs(number % 4)), 0).astype(np.uint8))
    pixel.paint(img, body & (d < 4), WALK[3])
    pixel.paint(img, body & (d >= 3) & (d < 4), BRASS[2])
    pixel.paint(img, body & (d >= 3) & (d < 4) & ((XX + YY) % 8 == 2), BRASS[4])
    pixel.paint(img, body & (d >= 1) & (d < 2), WALK[4])
    pixel.paint(img, body & (d < 1), WALK[0])
    return img


# Glass floors --------------------------------------------------------------------------------------

def pane(frame: int, night: bool = False) -> np.ndarray:
    """One pane of floor: the lagoon below, a white cross of ribs, and the sky on the glass."""
    deep = mix(SEA[2], SHOAL[2], 0.45)
    img = ground.water("glass_lagoon", frame, [(3, 5, 6, 0), (8, 12, 5, 2)], [])
    img[(img[..., :3] == np.array(palette.rgb(SEA[2]))).all(axis=2)] = (*palette.rgb(deep), 255)
    for k in range(T):  # streaks of light, the same in each pane
        if 2 < k < 12:
            pixel.put(img, k, 13 - k, SHOAL[3])
        if 5 < k < 12:
            pixel.put(img, k + 1, 14 - k + 1, mix(deep, SHOAL[3], 0.5))
    rib, shade = WALK[2], mix(SEA[1], WALK[0], 0.3)
    pixel.rect(img, 0, 0, T, 1, rib)
    pixel.rect(img, 0, 0, 1, T, rib)
    pixel.rect(img, 1, 1, T - 1, 1, shade)
    pixel.rect(img, 1, 1, 1, T - 1, shade)
    pixel.put(img, 0, 0, BRASS[3])
    return img


def floor_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A glass floor in its brass frame, let into the white slabs."""
    d = SQUARE.distance(mask)
    img = wide(pane(frame))
    pixel.paint(img, d < 3, BRASS[2])
    pixel.paint(img, d < 1, WALK[1])
    pixel.paint(img, (d >= 1) & (d < 2), BRASS[3])
    pixel.paint(img, (d >= 2) & (d < 3), BRASS[1])
    pixel.paint(img, (d >= 1) & (d < 3) & ((XX + YY) % 16 == 0), BRASS[4])
    return img


# Covered walks -------------------------------------------------------------------------------------

def tiled(variant: int) -> np.ndarray:
    """The floor of a covered walk: small tiles in two whites, and a blue one that someone laid by mistake."""
    pale, cool = mix(WALK[2], WALK[3], 0.35), mix(WALK[2], WALK[1], 0.3)
    img = ground.flat(pale)
    for y in range(4):
        for x in range(4):
            if (x + y) % 2:
                pixel.rect(img, x * 4, y * 4, 4, 4, cool)
    for i in range(4):
        pixel.put(img, (i * 5 + variant * 3) % T, (i * 7 + variant * 5) % T, SEAM)
    if variant == 2:
        pixel.rect(img, 8, 4, 4, 4, RAMP["dome_glass"][3])
    return img


def covered_rim(mask: int, frame: int, number: int) -> np.ndarray:
    """A covered walk ends in a low white wall with a brass rail. Its south side faces us."""
    img = wide(tiled(number % 2))
    for bit, near, lit in ((tiles.WEST, XX, True), (tiles.E, T - 1 - XX, False)):
        if not mask & bit:
            pixel.paint(img, near == 0, WALK[0])
            pixel.paint(img, near == 1, WALK[4] if lit else WALK[3])
            pixel.paint(img, near == 2, BRASS[3] if lit else BRASS[2])
            pixel.paint(img, near == 3, WALK[2])
            pixel.paint(img, near == 4, WALK[0] if lit else mix(WALK[1], WALK[0], 0.5))
            pixel.paint(img, (near == 5) & lit, mix(WALK[2], WALK[1], 0.6))
    if not mask & tiles.N:
        pixel.paint(img, YY == 0, WALK[0])
        pixel.paint(img, YY == 1, WALK[3])
        pixel.paint(img, YY == 2, mix(WALK[2], WALK[1], 0.6))
    if not mask & tiles.S:
        for y, shade in ((5, WALK[0]), (6, WALK[4]), (7, BRASS[3]), (8, BRASS[1]), (9, WALK[3]), (10, WALK[2]), (11, WALK[2]), (12, WALK[1]), (13, WALK[0]), (14, UNDER), (15, UNDER)):
            pixel.paint(img, YY == y, shade)
        pixel.paint(img, (YY > 8) & (YY < 13) & (XX % 8 == 3), WALK[1])
        pixel.paint(img, (YY > 8) & (YY < 12) & (XX % 8 == 4), WALK[4])
        for bit, near in ((tiles.WEST, XX < 1), (tiles.E, XX > 14)):
            if not mask & bit:
                pixel.paint(img, near & (YY < 14), WALK[0])
    return img


def threshold(mask: int, frame: int, number: int) -> np.ndarray:
    """Where a covered walk begins: a brass strip."""
    img = wide(tiled(number % 3))
    d = SQUARE.distance(mask)
    pixel.paint(img, d < 3, WALK[3])
    pixel.paint(img, (d >= 1) & (d < 2), BRASS[2])
    pixel.paint(img, (d >= 2) & (d < 3), WALK[1])
    return img


def sill(side: str) -> np.ndarray:
    """Three tiles that lie where a covered walk meets a white one: both rails, and a brass strip on one side. The
    ground alone cannot know there that it has two neighbors."""
    every = tiles.N | tiles.E | tiles.S | tiles.WEST
    if side == "right":
        parts = [covered_rim(every & ~tiles.N, 0, 0), wide(tiled(0)), covered_rim(every & ~tiles.S, 0, 0)]
        img = np.vstack([p[PAD:PAD + T, PAD:PAD + T] for p in parts])
        for x, shade in ((13, WALK[3]), (14, BRASS[2]), (15, WALK[1])):
            pixel.rect(img, x, 0, 1, 2 * T + 5, shade)
        return img
    parts = [covered_rim(every & ~tiles.WEST, 0, 0), wide(tiled(0)), covered_rim(every & ~tiles.E, 0, 0)]
    img = np.hstack([p[PAD:PAD + T, PAD:PAD + T] for p in parts])
    for y, shade in ((0, WALK[3]), (1, BRASS[2]), (2, WALK[1])):
        pixel.rect(img, 0, y if side == "top" else 15 - y, 3 * T, 1, shade)
    return img


# Garden beds ---------------------------------------------------------------------------------------

def lawn(variant: int) -> np.ndarray:
    blade, tuft = "3.\n13", "3..3\n1313\n.11."
    marks = ([(2, 3, blade), (10, 6, blade), (5, 12, blade)], [(8, 3, tuft), (3, 10, blade), (13, 11, blade)],
             [(1, 8, tuft), (11, 2, blade), (9, 12, blade)], [(4, 5, blade), (11, 9, "w.w\n3w1\n131"), (2, 13, blade)])[variant]
    return ground.marked("palace_garden", 2, marks, {"w": RAMP["cream"][3]})


def bed(under: str) -> Callable[[int, int, int], np.ndarray]:
    """A raised bed with a white curb. The front of the curb is higher."""
    beds = Bank(1.0, [0.0] * T, 5)

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = beds.distance(mask)
        img = wide(CALM if under == "paving" else lagoon(frame))
        body = d > 0
        pixel.paint(img, (pixel.shift(body, 1, 1) | pixel.shift(body, 0, 1)) & ~body, WALK[1] if under == "paving" else UNDER)
        pixel.over(img, np.where(body[..., None], wide(lawn(0)), 0).astype(np.uint8))
        curb = body & (d < 4)
        pixel.paint(img, curb, WALK[3])
        pixel.paint(img, curb & ((XX + YY) % 8 == 6), WALK[1])
        pixel.paint(img, facing(body, -1, 0) | facing(body, 0, -1), WALK[4])
        pixel.paint(img, facing(body, 1, 0) | facing(body, 0, 1), WALK[0])
        if not mask & tiles.S:
            front = body & (YY >= 10)
            pixel.paint(img, front, WALK[2])
            pixel.paint(img, front & (YY == 10), WALK[4])
            pixel.paint(img, front & (YY == 11), BRASS[2])
            pixel.paint(img, front & (YY > 11) & (XX % 8 == 6), WALK[1])
            pixel.paint(img, facing(body, 0, 1), WALK[0])
            curb = curb | front
        inner = body & ~curb
        blade = inner & pixel.grow(curb)
        fringe = np.array(ground.JAGGED)[(XX + YY * 3) % T] > 0.9
        pixel.paint(img, blade, LAWN[1])
        pixel.paint(img, blade & fringe, LAWN[3])
        return img

    return paint


# The wall under the observatory, and its stairs ----------------------------------------------------

def wall_top(variant: int) -> np.ndarray:
    return slabs(variant)


def wall_face(variant: int, foot: bool) -> np.ndarray:
    """Honey stone between white posts, with water marks where it stands in the lagoon."""
    img = ground.flat(STONE[2])
    soft, warm = mix(STONE[2], STONE[3], 0.5), mix(STONE[2], STONE[1], 0.35)
    top = 0 if foot else 4
    for c, y in enumerate(range(top, T, 6)):
        starts = ((0, 8), (4, 12), (2, 9))[(c + (2 if foot else 0)) % 3]
        for k, x in enumerate(starts):
            w = (starts[1 - k] - x) % T
            tone = (c * 5 + k * 3 + variant * 4 + foot * 2) % 7
            for i in range(w):
                if tone in (0, 4):
                    pixel.rect(img, (x + i) % T, y, 1, 6, soft if tone == 0 else warm)
                pixel.put(img, (x + i) % T, y, STONE[3])
                pixel.put(img, (x + i) % T, min(y + 5, 15), STONE[1])
            pixel.rect(img, (x + w - 1) % T, y, 1, 6, STONE[1])
    if not foot:
        for y, shade in ((0, WALK[4]), (1, BRASS[2]), (2, WALK[2]), (3, WALK[0])):
            pixel.rect(img, 0, y, T, 1, shade)
    else:
        weed = mix(LAWN[2], STONE[1], 0.4)
        for x in range(T):
            h = (3, 4, 3, 5, 4, 3, 2, 3, 4, 6, 5, 4, 3, 2, 3, 4)[(x + variant * 5) % T]
            pixel.rect(img, x, 13 - h, 1, h, weed)
            if h > 4:
                pixel.put(img, x, 13 - h, LAWN[2])
        pixel.rect(img, 0, 13, T, 1, WALK[3])
        pixel.rect(img, 0, 14, T, 2, UNDER)
        pixel.rect(img, (variant * 5) % 12, 13, 3, 1, SEA[4])
    if variant == 2 and not foot:
        ground.stamp(img, 5, 8, "..b.\nbab.\n.abb\n.a..", {"a": LAWN[1], "b": LAWN[2]})
    return img


def parapet(under: str) -> Callable[[int, int, int], np.ndarray]:
    """The rim of the wall seen from above: a white balustrade."""
    below = {"paving": lambda f: CALM, "deep": lagoon}[under]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = SQUARE.distance(mask)
        img = wide(below(frame))
        body = d >= 0
        pixel.over(img, np.where(body[..., None], wide(CALM), 0).astype(np.uint8))
        rim = body & (d < 6)
        pixel.paint(img, rim, WALK[3])
        pixel.paint(img, body & (d >= 1) & (d < 2), WALK[4])
        pixel.paint(img, body & (d >= 3) & (d < 4), BRASS[2])
        pixel.paint(img, body & (d >= 5) & (d < 6), WALK[1])
        pixel.paint(img, body & (d < 1), WALK[0])
        return img

    return paint


def treads(variant: int = 0) -> np.ndarray:
    img = ground.flat(WALK[2])
    for y in range(0, T, 4):
        pixel.rect(img, 0, y, T, 1, WALK[4])
        pixel.rect(img, 0, y + 2, T, 1, mix(WALK[2], WALK[1], 0.3))
        pixel.rect(img, 0, y + 3, T, 1, WALK[0] if y % 8 else mix(WALK[1], WALK[0], 0.6))
        pixel.rect(img, (y * 3 + 2 + variant * 5) % 12, y + 1, 4, 1, WALK[3])
    return img


def stair_side(mask: int, frame: int, number: int) -> np.ndarray:
    img = wide(treads(number % 2))
    if not mask & tiles.WEST:
        for x, shade in ((0, WALK[0]), (1, WALK[4]), (2, BRASS[3]), (3, WALK[3]), (4, WALK[0]), (5, WALK[1])):
            pixel.paint(img, XX == x, shade)
    if not mask & tiles.E:
        for x, shade in ((15, WALK[0]), (14, WALK[2]), (13, BRASS[2]), (12, WALK[3]), (11, WALK[0])):
            pixel.paint(img, XX == x, shade)
    return img


# Light from below ----------------------------------------------------------------------------------

def floor_light(columns: int, rows: int, holes: list[tuple[int, int, int, int]] = (), panes: list[tuple[int, int, int, int]] = (), tired: bool = False) -> np.ndarray:
    """A glass floor at night, with one tile of white walk around it that catches some of the light. `panes` are
    areas of glass in tiles, inside a picture of `columns` by `rows`; without them all but the border is glass.
    A `tired` lamp is dim and lights nothing but its own pane."""
    img = pixel.new(columns * T, rows * T)
    yy, xx = np.mgrid[0:rows * T, 0:columns * T]
    glass = np.zeros(xx.shape, bool)
    for x, y, w, h in panes or [(1, 1, columns - 2, rows - 2)]:
        glass |= (xx >= x * T) & (xx < (x + w) * T) & (yy >= y * T) & (yy < (y + h) * T)
    for x, y, w, h in holes:
        glass &= ~((xx >= x * T) & (xx < (x + w) * T) & (yy >= y * T) & (yy < (y + h) * T))
    # How far each pixel is from the glass, in rings of one pixel.
    away = np.zeros(xx.shape, int)
    grown = glass.copy()
    for k in range(1, 15):
        more = pixel.grow(grown, k % 3 > 0)
        away[more & ~grown] = k
        grown = more
    near = np.zeros(xx.shape, int)  # and how deep inside it lies
    shrunk = glass.copy()
    for k in range(1, 40):
        near[shrunk] = k
        shrunk = ~pixel.grow(~shrunk) & shrunk
    dice = (xx * 13 + yy * 7) % 17
    # The slabs around it: only the seams and worn spots catch the light, fewer toward the rim.
    if not tired:
        spill = ~glass & (away > 0)
        dash = (((xx + yy // 2 * 5) % 7) < 4) & (yy % 2 == 0)
        pixel.paint(img, spill & dash & (away < 5) & (dice > 4), mix(GLOW[2], GLOW[1], 0.35))
        pixel.paint(img, spill & dash & (away >= 5) & (away < 10) & (dice > 9), GLOW[1])
        pixel.paint(img, spill & dash & (away >= 10) & (dice > 13), mix(GLOW[1], GLOW[0], 0.45))
        pixel.paint(img, spill & (away == 1), GLOW[1])
    lx, ly = xx % T, yy % T
    middle = np.maximum(np.abs(lx - 8), np.abs(ly - 8))
    shades = [GLOW[1], mix(GLOW[1], GLOW[2], 0.5), GLOW[2], mix(GLOW[2], GLOW[3], 0.55)] if tired else [GLOW[2], mix(GLOW[2], GLOW[3], 0.55), GLOW[3], GLOW[4]]
    pixel.paint(img, glass, shades[0])
    pixel.paint(img, glass & (middle < 7), shades[1])
    pixel.paint(img, glass & (middle < 5) & ~((middle == 4) & ((xx + yy) % 2 == 0)), shades[2])
    pixel.paint(img, glass & (steady.hypot(lx - 7.5, ly - 7.5) < 2.6), shades[3])
    pixel.paint(img, glass & (lx + ly == 13) & (lx > 2) & (lx < 11), shades[3])
    pixel.paint(img, glass & ((lx == 0) | (ly == 0)) & (near > 3), mix(GLOW[1], GLOW[0], 0.3))
    pixel.paint(img, glass & (near < 4), mix(BRASS[1], GLOW[2], 0.35))
    pixel.paint(img, glass & (near == 2), mix(BRASS[3], GLOW[3], 0.4))
    pixel.paint(img, glass & (near == 1), GLOW[0])
    return img
