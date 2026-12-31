"""The ground of Driftlight: the lagoon, the deep round Eye, and thirty rafts of different wood.

There are three looks of raft, so that two that lie side by side are never the same: `floor` is swept boards,
`pier` rougher ones that run the other way, `deck` old round logs. Where two rafts touch, their edge draws the gap
between them, with water in it and ropes across. A raft that ends over open water shows what it floats on.
"""

from __future__ import annotations

from typing import Callable

import numpy as np

import ground
import palette
import pixel
import tiles
from shipwright import chance
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
SHOAL, LAGOON, DEEP, SAND, ROPE, LEAF = (RAMP[n] for n in ("star_shallow", "star_lagoon", "eye_blue", "star_sand", "tarred_rope", "leaf"))
WOODS = {"floor": RAMP["raft_pale"], "pier": RAMP["raft_brown"], "deck": RAMP["raft_silver"]}
HEMP, DRIFT = RAMP["canvas"], RAMP["star_driftwood"]
YY, XX = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
REEF = Bank(3.6, [-v for v in ground.SMOOTH], 6)
SHORE = Bank(4.2, ground.SMOOTH, 6)
FAR = Bank(6.0, [v * 1.6 for v in ground.SMOOTH], 7)


# Water ---------------------------------------------------------------------------------------------

def lagoon(frame: int) -> np.ndarray:
    return ground.water("star_lagoon", frame, [(6, 3, 6, 1), (0, 11, 5, 3)], [(9, 3, 3), (2, 11, 1)])


def eye(frame: int) -> np.ndarray:
    """Deep and still: two soft swells and no glint, because one tile lies beside the other. What shines on it is
    `stars_on_water` and `plankton`."""
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, DEEP[2])
    dx = (0, 1, 2, 1)[frame]
    light, dark = mix(DEEP[2], DEEP[3], 0.34), mix(DEEP[2], DEEP[1], 0.5)
    pixel.rect(img, 2 + dx, 4, 5 - frame % 2, 1, light)
    pixel.rect(img, 3 + dx, 5, 4, 1, dark)
    pixel.rect(img, 10 - dx, 12, 3 + frame % 2, 1, mix(DEEP[2], light, 0.7))
    pixel.rect(img, 9 - dx, 13, 3, 1, dark)
    return img


def shoal(frame: int) -> np.ndarray:
    """A hand deep over white sand, with the net of light that the sun draws there."""
    img = ground.water("star_shallow", frame, [(1, 4, 6, 0), (8, 12, 6, 2)], [(12, 8, 2)])
    net = mix(SHOAL[2], SHOAL[3], 0.6)
    for x, y in ((3, 8), (4, 9), (5, 9), (6, 8), (12, 1), (13, 0), (14, 1)):
        pixel.put(img, (x + (0, 1, 1, 0)[frame]) % T, y, net)
    return img


def shoal_rim(mask: int, frame: int, number: int) -> np.ndarray:
    d = REEF.distance(mask)
    img = wide(lagoon(frame))
    pixel.paint(img, d > -2.4, mix(LAGOON[2], SHOAL[2], 0.35))
    pixel.paint(img, (d > -2.4) & (d < -1.4) & ((XX + YY * 2 + frame) % 5 < 2), LAGOON[2])
    pixel.paint(img, d > -0.4, mix(LAGOON[2], SHOAL[2], 0.7))
    pixel.over(img, np.where((d > 1.2)[..., None], wide(shoal(frame)), 0).astype(np.uint8))
    pixel.paint(img, (d > 1.2) & (d < 2.2) & ((XX * 3 + YY + frame * 2) % 8 < 3), SHOAL[3])
    return img


def drop_off(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the bottom of the lagoon falls away: two steps of blue."""
    d = FAR.distance(mask)
    img = wide(lagoon(frame))
    one, two = mix(LAGOON[2], DEEP[2], 0.4), mix(LAGOON[2], DEEP[2], 0.72)
    for reach, shade in ((-4.5, one), (-0.5, two)):
        pixel.paint(img, d > reach, shade)
        pixel.paint(img, (d > reach) & (d < reach + 1.2) & ((XX + YY * 3 + frame) % 5 < 2), LAGOON[2] if shade == one else one)
    pixel.over(img, np.where((d > 3.5)[..., None], wide(eye(frame)), 0).astype(np.uint8))
    pixel.paint(img, (d > 3.5) & (d < 4.7) & ((XX * 3 + YY + frame * 2) % 7 < 3), two)
    return img


def sand(variant: int) -> np.ndarray:
    marks = ([(2, 3, "1"), (11, 5, "33"), (6, 10, "3"), (13, 13, "1")], [(3, 4, "..11...\n11...11."), (9, 11, "1"), (14, 1, "3")],
             [(5, 6, ".w.\nwpw\n.11"), (12, 12, "1"), (2, 13, "33")])[variant]
    return ground.marked("star_sand", 2, marks, {"w": RAMP["pearl_shell"][3], "p": RAMP["star_coral"][3]})


def beach(mask: int, frame: int, number: int) -> np.ndarray:
    d = SHORE.distance(mask)
    line = (0.0, 0.9, 1.6, 0.8)[frame]
    img = wide(ground.marked("star_sand", 2, [(3, 5, "1")]))
    pixel.paint(img, d < 4.0, SAND[1])
    pixel.paint(img, d < line + 1, mix(SAND[1], SAND[0], 0.5))
    sea = d < line
    pixel.over(img, np.where(sea[..., None], wide(shoal(frame)), 0).astype(np.uint8))
    pixel.paint(img, sea & (d > line - 1.1), SHOAL[4])
    pixel.paint(img, sea & (d <= line - 1.8) & (d > line - 2.8) & ((XX * 2 + YY * 3 + frame) % 9 < 5), SHOAL[3])
    return img


# Rafts ---------------------------------------------------------------------------------------------

def swept(variant: int) -> np.ndarray:
    """Broad boards laid across, three to a tile. A hundred years of feet have made them smooth."""
    w, img = WOODS["floor"], ground.flat(WOODS["floor"][2])
    seam_ = mix(w[2], w[1], 0.62)
    for i, (y, h) in enumerate(((0, 5), (5, 6), (11, 5))):
        if (i * 2 + variant) % 4 == 0:
            pixel.rect(img, 0, y, T, h, mix(w[2], w[1], 0.16))
        if (i + variant * 2) % 5 == 1:
            pixel.rect(img, 0, y, T, h, mix(w[2], w[3], 0.4))
        pixel.rect(img, 0, y, T, 1, mix(w[2], w[3], 0.75))
        pixel.rect(img, 0, y + h - 1, T, 1, seam_)
        pixel.rect(img, (variant * 5 + i * 7) % 11, y + 2, 5, 1, mix(w[2], w[1], 0.3))
        joint = (3 + variant * 6 + i * 5) % T
        if (i + variant) % 3 == 0:
            pixel.rect(img, joint, y, 1, h, seam_)
            for dx in (-2, 2):
                pixel.put(img, (joint + dx) % T, y + 2, w[1])
    return img


def rough(variant: int) -> np.ndarray:
    """Boards from wrecks, laid lengthwise. No two are of one width, and moss grows between them."""
    w, img = WOODS["pier"], ground.flat(WOODS["pier"][2])
    seam_ = mix(w[1], w[0], 0.3)
    for i, (x, broad) in enumerate(((0, 4), (4, 5), (9, 3), (12, 4))):
        tone = (i * 3 + variant * 5) % 7
        if tone in (0, 3):
            pixel.rect(img, x, 0, broad, T, mix(w[2], w[1], 0.35))
        elif tone == 5:
            pixel.rect(img, x, 0, broad, T, mix(w[2], w[3], 0.5))
        pixel.rect(img, x, 0, 1, T, mix(w[2], w[3], 0.7))
        pixel.rect(img, x + broad - 1, 0, 1, T, seam_)
        pixel.rect(img, x + 1, (variant * 5 + i * 6) % 12, 1, 3, mix(w[2], w[1], 0.45))
        if i == (variant * 3 + 1) % 4:
            y = 3 + variant * 5
            pixel.rect(img, x, y, broad - 1, 1, seam_)
            pixel.put(img, x + 1, y + 2, w[1])
    if variant == 2:
        ground.stamp(img, 7, 9, ".g\ngG\ngg\n.g", {"g": mix(LEAF[1], w[1], 0.35), "G": mix(LEAF[2], w[2], 0.4)})
    return img


def logs(variant: int) -> np.ndarray:
    """Round logs, silver with salt. The oldest rafts are made of them."""
    w, img = WOODS["deck"], ground.flat(WOODS["deck"][2])
    for i in range(3):
        y, h = (0, 5, 10)[i], (5, 5, 6)[i]
        pixel.rect(img, 0, y, T, 1, mix(w[2], w[3], 0.35))
        pixel.rect(img, 0, y + 1, T, 1, w[3])
        pixel.rect(img, 0, y + h - 2, T, 1, mix(w[2], w[1], 0.45))
        pixel.rect(img, 0, y + h - 1, T, 1, mix(w[1], w[0], 0.35))
        x = (variant * 6 + i * 5) % T
        for dx in range(3):
            pixel.put(img, (x + dx) % T, y + 2, w[1])
        if (i + variant) % 3 == 0:
            pixel.rect(img, (x + 8) % 13, y + 2, 3, 1, w[4])
    return img


BOARDS = {"floor": swept, "pier": rough, "deck": logs}


def _front(img: np.ndarray, kind: str, frame: int, low: np.ndarray, water: str) -> None:
    """The south side of a raft, and what it floats on: a beam with corks, log ends, or barrels. `low` are the
    pixels it may use."""
    w = WOODS[kind]
    sea = LAGOON if water == "deep" else DEEP
    y = YY - 8  # 0 is the lit edge of the deck, 7 the last row of the tile
    pixel.paint(img, low & (y == 0), w[4])
    pixel.paint(img, low & (y == 1), w[0])
    pixel.paint(img, low & (y > 1), mix(sea[1], sea[0], 0.5) if water == "deep" else sea[0])
    if kind == "floor":
        body = low & (y > 1) & (y < 5)
        pixel.paint(img, body, w[1])
        pixel.paint(img, body & (y == 2), mix(w[1], w[2], 0.6))
        pixel.paint(img, body & (XX % T == 15), w[0])
        u = XX % 8
        cork = low & (y > 2) & (y < 7) & (u > 1) & (u < 6)
        pixel.paint(img, cork, HEMP[2])
        pixel.paint(img, cork & (y == 3), HEMP[3])
        pixel.paint(img, cork & ((y == 6) | (u == 5)), HEMP[1])
        pixel.paint(img, cork & (u == 3), ROPE[2])
    elif kind == "deck":
        u, v = XX % 5 - 2, y - 4
        end = low & (y > 1) & (np.abs(u) + np.abs(v) < 4) & (np.abs(v) < 3)
        pixel.paint(img, end, w[2])
        pixel.paint(img, end & (u + v < -1), w[3])
        pixel.paint(img, end & (u == 0) & (v == 0), w[0])
        pixel.paint(img, end & (u + v > 1), w[1])
    else:
        u = XX % T
        cask = low & (y > 1) & (y < 7) & (u > 1) & (u < 14)
        yellow = RAMP["star_sail_yellow"]
        paint_ = mix(yellow[1], DRIFT[1], 0.45)
        pixel.paint(img, low & (y > 1) & (y < 3), w[1])
        pixel.paint(img, cask, paint_)
        pixel.paint(img, cask & (y == 3), mix(paint_, yellow[3], 0.45))
        pixel.paint(img, cask & ((y == 6) | (u == 2) | (u == 13)), mix(paint_, DRIFT[0], 0.55))
        pixel.paint(img, cask & ((u == 4) | (u == 11)), ROPE[1])
    foam = SHOAL[4] if water == "deep" else DEEP[3]
    pixel.paint(img, low & (y == 7) & ((XX * 3 + frame * 5) % 11 < 5), foam)
    if kind != "pier":
        pixel.paint(img, low & (y == 6) & ((XX * 3 + frame * 5 + 4) % 11 < 2), foam)


def raft_rim(kind: str, water: str) -> Callable[[int, int, int], np.ndarray]:
    """A raft that ends over the water: a worn beam round it, lashed at the corners."""
    w = WOODS[kind]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(BOARDS[kind](number % 3))
        beam, lit, dim = mix(w[2], w[3], 0.6), w[4], w[1]
        west, east, north, south = (not mask & bit for bit in (tiles.WEST, tiles.E, tiles.N, tiles.S))
        if north:
            for y, shade in ((0, w[0]), (1, lit), (2, beam), (3, dim)):
                pixel.paint(img, YY == y, shade)
        if west:
            for x, shade in ((0, w[0]), (1, lit), (2, beam), (3, beam), (4, dim)):
                pixel.paint(img, XX == x, shade)
        if east:
            for x, shade in ((15, w[0]), (14, dim), (13, beam), (12, beam), (11, dim)):
                pixel.paint(img, XX == x, shade)
        if south:
            pixel.paint(img, YY == 5, dim)
            pixel.paint(img, (YY == 6) | (YY == 7), beam)
            _front(img, kind, frame, YY >= 8, water)
        if west:
            pixel.paint(img, (XX == 0) & (YY < 15), w[0])
        if east:
            pixel.paint(img, (XX == 15) & (YY < 15), w[0])
        # Rope around the corner, where two beams cross.
        for x0, here in ((1, west), (11, east)):
            for y0, there in ((1, north), (4, south)):
                if here and there:
                    knot = (XX >= x0) & (XX < x0 + 4) & (YY >= y0) & (YY < y0 + 4)
                    pixel.paint(img, knot, HEMP[2])
                    pixel.paint(img, knot & ((XX + YY) % 3 == 0), HEMP[1])
                    pixel.paint(img, knot & (YY == y0) & (XX < x0 + 3), HEMP[3])
        # An inner corner: only the ends of the beams show.
        for corner, a, b, right, down in ((tiles.NE, tiles.N, tiles.E, True, False), (tiles.NW, tiles.N, tiles.WEST, False, False),
                                          (tiles.SE, tiles.S, tiles.E, True, True), (tiles.SW, tiles.S, tiles.WEST, False, True)):
            if mask & a and mask & b and not mask & corner:
                both = (XX > 11 if right else XX < 4) & (YY > 5 if down else YY < 3)
                pixel.paint(img, both, beam)
                if down:
                    _front(img, kind, frame, both & (YY >= 8), water)
                pixel.paint(img, both & (XX == (12 if right else 3)), dim)
                pixel.paint(img, both & (XX == (15 if right else 0)) & (YY < 15), w[0])
        return img

    return paint


def seam(kind: str, other: str) -> Callable[[int, int, int], np.ndarray]:
    """Two rafts side by side: a hand of dark water between them that never keeps still, and rope from beam to beam."""
    w, o = WOODS[kind], WOODS[other]
    dark, wet = LAGOON[0], mix(LAGOON[1], LAGOON[0], 0.3)

    def rope(img: np.ndarray, where: np.ndarray, along: np.ndarray, side: np.ndarray, at: int) -> None:
        for k, shade in enumerate((HEMP[2], HEMP[1], mix(HEMP[1], HEMP[0], 0.4))):
            pixel.paint(img, where & (side == at + k), shade)
        pixel.paint(img, where & (side == at + along % 2), HEMP[3])

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(BOARDS[kind](number % 3))
        beam, move = mix(w[2], w[3], 0.6), frame % 2
        west, east, north, south = (not mask & bit for bit in (tiles.WEST, tiles.E, tiles.N, tiles.S))
        gap = np.zeros(XX.shape, bool)
        rims = []
        if north:
            gap |= YY < 4
            rims.append((YY, ((4, w[4]), (5, beam), (6, w[1]))))
        if south:
            gap |= YY > 11
            rims.append((YY, ((8, w[1]), (9, beam), (10, w[4]), (11, w[0]))))
        if west:
            gap |= XX < 3
            rims.append((XX, ((3, w[0]), (4, w[4]), (5, beam), (6, w[1]))))
        if east:
            gap |= XX > 12
            rims.append((XX, ((12, w[0]), (11, w[1]), (10, beam), (9, w[1]))))
        for axis, shades in rims:
            for at, shade in shades:
                pixel.paint(img, axis == at, shade)
        for corner, a, b, here in ((tiles.NE, tiles.N, tiles.E, (XX > 12) & (YY < 4)), (tiles.NW, tiles.N, tiles.WEST, (XX < 3) & (YY < 4)),
                                   (tiles.SE, tiles.S, tiles.E, (XX > 12) & (YY > 11)), (tiles.SW, tiles.S, tiles.WEST, (XX < 3) & (YY > 11))):
            if mask & a and mask & b and not mask & corner:
                gap |= here
                pixel.paint(img, pixel.grow(here, True) & ~here, w[0])
        pixel.paint(img, gap, dark)
        pixel.paint(img, gap & ((XX * 2 + YY * 3 + move * 4) % 9 < 2), wet)
        pixel.paint(img, gap & ((XX * 3 + YY * 5 + move * 7) % 31 == 0), LAGOON[3])
        if north:  # the front of the raft beyond it
            pixel.paint(img, gap & (YY == 0) & ~(west & (XX < 3)) & ~(east & (XX > 12)), o[1])
        if (west or east) and mask & tiles.N and mask & tiles.S:
            for at in (3, 9):
                rope(img, (XX < 7) if west else (XX > 8), XX, YY, at)
        if (north or south) and mask & tiles.E and mask & tiles.WEST:
            for at in (3, 10):
                rope(img, (YY < 7) if north else (YY > 8), YY, XX, at)
        return img

    return paint


# Raft gardens, steps and ladders -------------------------------------------------------------------

def greens(variant: int) -> np.ndarray:
    """What grows on a raft: low, thick and a little salty."""
    blade, tuft = "3.\n13", "3..3\n1313\n.11."
    marks = ([(2, 3, blade), (10, 6, blade), (5, 12, blade)], [(8, 3, tuft), (3, 10, blade), (13, 11, blade)],
             [(1, 8, tuft), (11, 2, blade), (9, 12, blade)], [(4, 5, blade), (11, 9, "w.w\n3w1\n131"), (2, 13, blade)])[variant]
    return ground.marked("grass", 2, marks, {"w": RAMP["star_sail_yellow"][3]})


def bed(under: str) -> Callable[[int, int, int], np.ndarray]:
    """A garden bed with a rim of split oars, a hand high. Its front is higher."""
    beds = Bank(1.0, [0.0] * T, 4)
    c, g = DRIFT, RAMP["grass"]

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = beds.distance(mask)
        img = wide(BOARDS[under](0))
        body = d > 0
        pixel.paint(img, (pixel.shift(body, 1, 1) | pixel.shift(body, 0, 1)) & ~body, WOODS[under][0])
        pixel.over(img, np.where(body[..., None], wide(greens(0)), 0).astype(np.uint8))
        curb = body & (d < 4)
        pixel.paint(img, curb, c[3])
        pixel.paint(img, curb & (d >= 3), c[1])
        pixel.paint(img, facing(body, -1, 0) | facing(body, 0, -1), c[4])
        pixel.paint(img, facing(body, 1, 0) | facing(body, 0, 1), c[0])
        if not mask & tiles.S:
            front = body & (YY >= 9)
            pixel.paint(img, front, c[2])
            pixel.paint(img, front & (YY == 9), c[4])
            pixel.paint(img, front & (YY == 12), c[1])
            pixel.paint(img, front & (XX % 8 == 6), c[1])
            pixel.paint(img, facing(body, 0, 1), c[0])
            curb = curb | front
        inner = body & ~curb & pixel.grow(curb)
        fringe = np.array(ground.JAGGED)[(XX + YY * 3) % T] > 0.9
        pixel.paint(img, inner, g[0])
        pixel.paint(img, inner & fringe, g[3])
        return img

    return paint


def treads(variant: int) -> np.ndarray:
    """Steps from one raft up to a higher one: boxes of driftwood."""
    c, img = DRIFT, ground.flat(DRIFT[2])
    for y in range(0, T, 5):
        pixel.rect(img, 0, y, T, 1, c[4])
        pixel.rect(img, 0, y + 1, T, 1, c[3])
        pixel.rect(img, 0, y + 3, T, 1, c[1])
        pixel.rect(img, 0, y + 4, T, 1, c[0])
        pixel.rect(img, (y * 3 + variant * 5) % 12, y + 2, 4, 1, c[1])
    return img


def ladder() -> np.ndarray:
    """A swimmers' ladder into the lagoon."""
    c, img = DRIFT, lagoon(0)
    for x in (3, 11):
        pixel.rect(img, x, 0, 2, T, c[2])
        pixel.rect(img, x, 0, 1, T, c[4])
        pixel.rect(img, x + 2, 0, 1, T, LAGOON[1])
    for y in range(1, T, 5):
        pixel.rect(img, 5, y, 6, 1, c[4])
        pixel.rect(img, 5, y + 1, 6, 1, c[2])
        pixel.rect(img, 5, y + 2, 6, 1, LAGOON[1])
    return img


# Laid over a raft ----------------------------------------------------------------------------------

def quiet_boards(columns: int, rows: int) -> np.ndarray:
    """The boards of a raft on which nobody has hummed for weeks: no color is left in them. The rim is broken, so
    that one cannot say where it begins."""
    w, h = columns * T, rows * T
    img = pixel.new(w, h)
    s = RAMP["static"]
    yy, xx = np.mgrid[0:h, 0:w]
    tile = np.vstack([np.hstack([rough((x + y * 2) % 3) for x in range(columns)]) for y in range(rows)])
    light = tile[..., :3].astype(int).sum(axis=2)
    near = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy))
    here = near > chance(xx // 3, yy // 2, 5) / 255.0 * 14
    for low, high, shade in ((0, 250, mix(s[1], s[0], 0.4)), (250, 330, s[1]), (330, 430, mix(s[1], s[2], 0.55)), (430, 800, s[2])):
        pixel.paint(img, here & (light >= low) & (light < high), shade)
    return img


def gangplank(across: bool, frame: int, gap: int = 1) -> np.ndarray:
    """Boards from raft to raft over a gap of so many tiles, that give a little under every foot. `across` leads from
    west to east. The picture reaches one tile onto both rafts, and the boards half as far."""
    w, dy = DRIFT, (0, 0, 1, 1)[frame]
    long_ = (gap + 1) * T
    under = mix(LAGOON[1], LAGOON[0], 0.5)
    tones = (w[2], mix(w[2], w[3], 0.5), mix(w[2], w[1], 0.3))
    if across:
        img = pixel.new(long_ + T, 3 * T)
        pixel.rect(img, T, 9, gap * T, 37, under)
        for i, y in enumerate(range(5, 41, 6)):
            x, far = 8 - i % 3, long_ + (i * 2) % 3
            pixel.rect(img, x, y + dy, far, 5, tones[i % 3])
            pixel.rect(img, x, y + dy, far, 1, w[4] if i % 2 else w[3])
            pixel.rect(img, x, y + 5 + dy, far, 1, w[0])
            pixel.rect(img, x, y + dy, 1, 6, w[1])
            pixel.rect(img, x + far - 1, y + dy, 1, 6, w[1])
            pixel.rect(img, 13 + (i * 11 + 5) % 14, y + 2 + dy, 7, 1, w[1])
        for x in (11, long_ + 3):
            pixel.rect(img, x, 4 + dy, 2, 38, HEMP[2])
            for y in range(4, 42, 3):
                pixel.put(img, x, y + dy, HEMP[3])
                pixel.put(img, x + 1, y + 1 + dy, HEMP[1])
        return img
    img = pixel.new(3 * T, long_ + T)
    pixel.rect(img, 5, T, 42, gap * T, under)
    for i, x in enumerate(range(3, 45, 6)):
        y, far = 8 - i % 3 + dy, long_ + (i * 2) % 3 - dy
        pixel.rect(img, x, y, 5, far, tones[(i * 2) % 3])
        pixel.rect(img, x, y, 1, far, w[4] if i % 2 else w[3])
        pixel.rect(img, x + 5, y, 1, far, w[0])
        pixel.rect(img, x, y, 6, 1, w[1])
        pixel.rect(img, x, y + far - 1, 6, 1, w[0])
        pixel.rect(img, x + 2, 12 + (i * 9 + 3) % 18, 1, 7, w[1])
    for y in (11, long_ + 3):
        pixel.rect(img, 2, y + dy, 43, 2, HEMP[2])
        for x in range(2, 45, 3):
            pixel.put(img, x, y + dy, HEMP[3])
            pixel.put(img, x + 1, y + 1 + dy, HEMP[1])
    return img


def second_rope(across: bool) -> np.ndarray:
    """After Lantern Night every raft is tied a second time, with the thick black rope for storms."""
    r, img = ROPE, pixel.new(4 * T, T)
    for x in range(64):
        y = 7 + (0, 0, 1, 1, 1, 0, 0, -1, -1, 0)[x * 10 // 64]
        for k, shade in enumerate((r[0], r[3], r[2], r[1], r[0])):
            pixel.put(img, x, y - 2 + k, shade if (x + k) % 4 else r[1])
    for x in (9, 49):
        pixel.rect(img, x, 3, 5, 9, r[2])
        for y in range(3, 12, 2):
            pixel.rect(img, x, y, 5, 1, r[4])
        pixel.rect(img, x + 5, 3, 1, 9, r[0])
    return img if across else img.transpose(1, 0, 2).copy()
