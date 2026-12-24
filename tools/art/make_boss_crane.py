"""The Crane Colossus: a harbor crane that has reached down through the ceiling of the Tide-Well.

Its mast comes in at the top of the frame, so the picture is as tall as the floor of a battle is low. A lamp
is its eye, a gull has kept its nest on the roof of the winch house, and the door of the winch has the mark
that is on every siphon. In battle it faces right. Rows: idle, attack, hurt and defeat, three times:
shut; with the winch open and cargo on the rope; and tilted, steaming and without its armor. When it is
beaten the door with the mark breaks in two, and the lamp burns gold again as it did over the harbor.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
from clockwork import LINE, RAMP, ball, beam, bolts, bulk, burst, flat, gear, lens, lined, mark, polar, poly, puff, rope, sparks, stamp, tube, turned
from rig import Point, between

W, H = 160, 160
SIZE = (W, H)
GROUND = H - 2
TIMBER, BRASS, DARK, IRON, FAR, STEEL, ROCK = (RAMP[n] for n in ("timber", "brass", "dark_brass", "iron", "iron_far", "steel", "rock"))
MINT = ["#1f3d45", "#4b8478", "#7cc4a4", "#a9dfc0", "#d6f3dc"]
for shade in MINT:
    LINE.setdefault(pixel.rgb(shade), MINT[0])
INSIDE = "#1d1830"
RED = [*RAMP["red"], "#ffe6cc"]
GLASS = {"red": RED, "hot": [RAMP["red"][1], RAMP["red"][2], RAMP["amber"][2], RAMP["amber"][3], "#fff6d2"], "dim": [RED[0], RED[0], RED[1], RED[2], RED[3]],
         "off": [IRON[0], FAR[1], FAR[2], IRON[2], IRON[3]], "gold": RAMP["amber"]}
PIVOT = (56, 108)  # the middle of the winch house

NEST = """
..................
..n..n.nn..n..n...
.nmnnmnnmnnmnnmn..
nnmnmmnnmnmmnnmnn.
.mmnmmnmmnmnmnmm..
...mmmmmmmmmmm....
"""
GULL = """
......www...
.....wwwww..
.....wwkwoo.
.....wwwwwoo
...swwwwww..
gggggswwww..
.ggggggwww..
..kk.ggww...
"""
GULL_UP = """
g...........
gg....www...
ggg..wwwww..
.ggg.wwkwoo.
..gggwwwwwoo
...ggggwww..
..gggwwwww..
kk.wwwwww...
"""


@dataclass
class Crane:
    phase: int = 0
    move: Point = (0, 0)
    tilt: float = 0  # how far the winch house leans, nose down
    tip: Point = (134, 28)  # the end of the jib
    load: Point | None = (135, 86)  # what hangs from it: an iron weight, or a crate in phase 1
    crate: bool | None = None
    slack: bool = False  # the rope hangs loose
    lamp: Point = (0, 0)  # moved from its place
    glass: str = "red"
    lid: str = "angry"  # angry, wide, shut, sad or calm
    turn: float = 0  # of all gears, in degrees
    door: str = "shut"  # shut, open, falling or down
    plates: int = 3  # how many brass plates are left
    gull: str | None = "sit"  # sit, up or none
    steam: tuple[tuple[float, float, float], ...] = ()
    sparks: tuple[Point, ...] = ()
    burst: tuple[float, float] | None = None
    trail: tuple[Point, ...] = ()  # the path of the load, for a bright streak
    flying: tuple[tuple[float, float, float], ...] = ()  # splinters: x, y and angle


def leg(hip: Point, foot: Point, far: bool) -> list[np.ndarray]:
    """Two beams with an iron knee. Their length stays, so the knee goes out when the house sinks."""
    d = math.dist(hip, foot)
    side = -1 if foot[0] < hip[0] else 1
    knee = between(hip, foot, -side * math.sqrt(max(18.5 ** 2 - (d / 2) ** 2, 1.5)))
    ramp = "timber_far" if far else "timber"
    fx, fy = foot
    metal = FAR if far else IRON
    layers = [beam(SIZE, hip, knee, 8 if far else 10, ramp, grain=0 if far else 2), beam(SIZE, knee, (fx, fy - 5), 7 if far else 9, ramp, grain=0 if far else 2),
              lined(bulk(ball(SIZE, knee, 4.6 if far else 6), metal, deep=2, lit=1))]
    if not far:
        layers.append(bolts(SIZE, [(knee[0] - 1, knee[1] - 1)]))
    shoe = poly(SIZE, [(fx - 7, fy - 7), (fx + 7, fy - 7), (fx + 10, fy + 0.4), (fx - 10, fy + 0.4)])
    layers.append(lined(bulk(shoe, metal, deep=2, lit=0 if far else 1)))
    return layers


def lattice(a: tuple[Point, Point], b: tuple[Point, Point], rail: float, brace: float, count: int, far: bool = False) -> list[np.ndarray]:
    """Two rails with crossed braces between them, as in every crane. `a` and `b` are the ends of the rails."""
    layers = []
    way = lambda pair, t: (pair[0][0] + (pair[1][0] - pair[0][0]) * t, pair[0][1] + (pair[1][1] - pair[0][1]) * t)
    for i in range(count):
        t0, t1 = i / count, (i + 1) / count
        layers.append(beam(SIZE, way(a, t0), way(b, t1), brace, "timber_far"))
        layers.append(beam(SIZE, way(b, t0), way(a, t1), brace, "timber_far"))
    bands = tuple(i / count for i in range(1, count))
    layers.append(beam(SIZE, *b, rail, "timber", bands, grain=2))
    layers.append(beam(SIZE, *a, rail, "timber", bands, grain=3))
    return layers


def draw(p: Crane) -> np.ndarray:
    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - PIVOT[0], y - PIVOT[1])], PIVOT, p.tilt)
        return qx + p.move[0], qy + p.move[1]

    layers: list[np.ndarray] = []
    # The mast: down from the hole in the ceiling to an elbow, and on to the house.
    elbow = (38 + p.move[0] * 0.5, 36 + p.move[1] * 0.4)
    top, low = at(38, 74), at(66, 72)
    layers += lattice(((12, -8), (elbow[0] - 12, elbow[1] + 3)), ((38, -10), (elbow[0] + 12, elbow[1] - 5)), 7, 3.6, 2)
    layers += lattice(((elbow[0] - 12, elbow[1] + 1), top), ((elbow[0] + 12, elbow[1] - 3), low), 7, 3.6, 2)
    layers.append(gear(SIZE, elbow, 15, 14, p.turn, "dark_brass", spokes=5, deep=3))
    layers.append(gear(SIZE, elbow, 7.4, 8, -p.turn, "brass", deep=2))

    # Legs, ballast and the far side.
    layers += leg(at(42, 126), (46, GROUND - 4), True) + leg(at(78, 124), (84, GROUND - 4), True)
    x0, y0 = at(58, 128)
    stone = poly(SIZE, [(x0 - 13, y0), (x0 + 13, y0), (x0 + 12, y0 + 16), (x0 - 12, y0 + 16)])
    block = bulk(stone, ROCK, deep=3, lit=2)
    layers.append(lined(block))
    layers.append(beam(SIZE, (x0 - 14, y0 + 8), (x0 + 14, y0 + 8), 3, "iron"))

    layers += jib(p, at)

    # Gears at its back, which drive the winch.
    layers.append(gear(SIZE, at(20, 107), 17, 16, p.turn, "brass", spokes=5, deep=3))
    layers.append(gear(SIZE, at(22, 83), 9.4, 10, -p.turn * 1.6, "dark_brass", deep=2.4))

    layers += house(p, at)
    layers += leg(at(34, 126), (24, GROUND), False) + leg(at(84, 125), (100, GROUND), False)
    layers += head(p, at)

    out = pixel.stack(layers, LINE)
    extras(out, p, at)
    return out


def jib(p: Crane, at) -> list[np.ndarray]:
    """The long arm, its pulley, the rope from the winch and what hangs from it."""
    layers = []
    tx, ty = p.tip
    layers += lattice((at(56, 70), (tx - 3, ty - 2)), (at(78, 72), (tx + 2, ty + 5)), 5, 2.8, 4)
    # The rope runs up from the winch, over the pulley and down.
    layers.append(rope(SIZE, [at(52, 68), (tx - 2, ty - 7)], 1.8))
    if p.load:
        lx, ly = p.load
        crate = p.phase == 1 if p.crate is None else p.crate
        end = (lx, ly - (13 if crate else 10))
        mid = [((tx + 6 + end[0]) / 2 + 5, (ty + end[1]) / 2 + 3)] if p.slack else []
        layers.append(rope(SIZE, [(tx + 6, ty + 1), *mid, end], 2))
        layers += cargo_box((lx, ly), end) if crate else weight((lx, ly))
    else:
        end = (tx + 5 + (p.turn % 7), ty + 34)
        layers.append(rope(SIZE, [(tx + 6, ty + 1), (tx + 8, ty + 18), end], 2))
        for dx in (-2, 0, 2):  # frayed
            layers.append(flat(tube(SIZE, [end, (end[0] + dx, end[1] + 4)], [1, 1]), RAMP["canvas"][3]))
    layers.append(gear(SIZE, (tx, ty), 8.4, 10, p.turn * 1.4, "brass", deep=2, hub="steel"))
    layers.append(lined(bulk(tube(SIZE, [(tx - 5, ty + 6), (tx, ty), (tx + 4, ty - 5)], [3, 5, 3]), IRON, deep=1, lit=1)))
    layers.append(bolts(SIZE, [(tx - 1, ty - 1)]))
    return layers


def weight(c: Point) -> list[np.ndarray]:
    """An iron weight, as heavy as three people."""
    mask = ball(SIZE, c, 10)
    img = bulk(mask, IRON, deep=4, lit=2)
    pixel.paint(img, ball(SIZE, (c[0] - 4, c[1] - 4), 2), STEEL[3])
    ring = ball(SIZE, (c[0], c[1] - 11), 3.6) & ~ball(SIZE, (c[0], c[1] - 11), 1.7)
    band = mask & (np.abs(np.arange(H)[:, None] + 0.5 - c[1] - 1.5) < 2)
    pixel.paint(img, band, DARK[2])
    pixel.paint(img, band & ~pixel.shift(band, 0, 1), DARK[3])
    pixel.paint(img, band & ~pixel.shift(band, 0, -1), DARK[1])
    return [lined(flat(ring, STEEL[2])), lined(img)]


def cargo_box(c: Point, hang: Point) -> list[np.ndarray]:
    """A crate in a sling."""
    lean = (c[0] - hang[0]) * 1.2
    corners = turned([(-10, -8), (10, -8), (10, 9), (-10, 9)], c, -lean)
    mask = poly(SIZE, corners)
    wood = RAMP["wood"]
    img = bulk(mask, wood, deep=2, lit=1)
    line = lambda a, b, shade, wide=1.0: pixel.paint(img, tube(SIZE, turned([a, b], c, -lean), [wide, wide]) & mask, shade)
    line((-7, 6), (7, -5), wood[1], 3.4)
    line((-7, 5), (7, -6), wood[3], 1.6)
    for a, b in (((-10, -5), (10, -5)), ((-10, 6), (10, 6)), ((-7, -8), (-7, 9)), ((7, -8), (7, 9))):
        line(a, b, wood[0])
    layers = [lined(img)]
    for x in (-9, 9):
        layers.append(rope(SIZE, [hang, turned([(x, -7)], c, -lean)[0], turned([(x * 0.94, 9)], c, -lean)[0]], 1.4))
    return layers


def house(p: Crane, at) -> list[np.ndarray]:
    """The winch house: planks under a mint roof, brass plates on its corners, and the round door of the winch."""
    layers = []
    go = lambda points: [at(*q) for q in points]
    wall = poly(SIZE, go([(24, 80), (92, 76), (94, 128), (26, 131)]))
    img = bulk(wall, TIMBER, deep=3, lit=0)
    for k in range(1, 7):
        cut = tube(SIZE, go([(24, 80 + k * 8), (94, 76 + k * 8)]), [1.1, 1.1]) & wall
        pixel.paint(img, cut, TIMBER[0])
        pixel.paint(img, pixel.shift(cut, 0, 1) & wall & ~cut, TIMBER[3])
    shade = poly(SIZE, go([(20, 78), (96, 74), (96, 84), (20, 88)])) & wall  # under the roof
    for a, b in ((TIMBER[3], TIMBER[1]), (TIMBER[2], TIMBER[1])):
        pixel.paint(img, shade & (img[..., :3] == pixel.rgb(a)).all(axis=2), b)
    if p.plates < 3:  # planks have gone: ribs, dark and a turning gear behind them
        gap = poly(SIZE, go([(74, 82), (92, 82), (93, 121), (80, 124), (77, 112), (81, 104), (74, 97)]))
        pixel.paint(img, gap & wall, INSIDE)
        layers.append(lined(img))
        inner = gear(SIZE, at(85, 106), 10, 10, p.turn * 1.3, "dark_brass", spokes=4)
        inner[~(gap & wall)] = 0
        layers.append(inner)
        layers.append(beam(SIZE, at(88, 82), at(89, 124), 3, "timber_far"))
    else:
        layers.append(lined(img))
        layers += plate(go([(78, 78), (95, 76), (98, 100), (96, 129), (82, 130), (79, 104)]), [at(82, 82), at(91, 81), at(83, 125), at(92, 124), at(82, 104)])
        for k in range(3):  # a grille below the lamp, like teeth
            a, b = at(84, 107 + k * 5), at(94, 106.4 + k * 5)
            layers.append(flat(tube(SIZE, [a, b], [2.2, 2.2]), INSIDE))
            layers.append(flat(tube(SIZE, [(a[0] + 1, a[1]), (b[0] - 1, b[1])], [1, 1]), {"red": RED[2], "hot": RED[2], "dim": RED[1], "gold": RAMP["amber"][3], "off": INSIDE}[p.glass]))
    if p.plates > 1:
        layers += plate(go([(22, 78), (36, 78), (34, 92), (23, 94)]), [at(25, 82), at(32, 81), at(25, 90)])
        layers += plate(go([(23, 118), (34, 116), (40, 131), (24, 133)]), [at(26, 121), at(27, 129), at(35, 128)])
    # Roof: faded mint boards that hang over on both sides.
    roof = poly(SIZE, go([(14, 84), (28, 68), (84, 62), (102, 76), (101, 80), (15, 88)]))
    img = bulk(roof, MINT, deep=0, lit=0)
    for k in range(9):
        a, b = at(28 + k * 7, 68 - k * 0.75), at(14 + k * 11, 85 - k)
        cut = tube(SIZE, [a, b], [1, 1]) & roof
        pixel.paint(img, cut, MINT[1])
        pixel.paint(img, pixel.shift(cut, 1, 0) & roof & ~cut, MINT[3])
    eave = roof & ~pixel.shift(roof, 0, -3)
    pixel.paint(img, eave, MINT[1])
    pixel.paint(img, roof & ~pixel.shift(roof, 0, 2), MINT[3])
    pixel.paint(img, roof & ~pixel.shift(roof, 0, 1), MINT[4])
    for x, y, r in ((40, 78, 3.4), (76, 70, 3), (22, 84, 2.4), (93, 77, 2.6)):  # bare wood where paint has flaked
        flake = ball(SIZE, at(x, y), r) & roof
        pixel.paint(img, flake, TIMBER[2])
        pixel.paint(img, flake & ~pixel.shift(flake, 1, 1), TIMBER[1])
    layers.append(lined(img))
    if p.gull:
        nx, ny = at(34, 68)
        layers.append(stamp(SIZE, {"sit": GULL, "up": GULL_UP}.get(p.gull, GULL), {"w": RAMP["white"][3], "s": RAMP["white"][1], "g": RAMP["slate"][2], "k": RAMP["slate"][0], "o": RAMP["amber"][2]}, nx - 7, ny - (13 if p.gull == "up" else 9)))
        layers.append(stamp(SIZE, NEST, {"n": RAMP["canvas"][2], "m": RAMP["canvas"][1]}, nx - 10, ny - 3))
    layers += winch(p, at)
    return layers


def plate(points: list[Point], rivets: list[Point]) -> list[np.ndarray]:
    mask = poly(SIZE, points)
    img = bulk(mask, BRASS, deep=2, lit=1, glint=False)
    for x, y in rivets:
        pixel.put(img, round(x), round(y), BRASS[4])
        pixel.put(img, round(x) + 1, round(y) + 1, BRASS[0])
        pixel.put(img, round(x) + 1, round(y), BRASS[1])
    return [lined(img)]


def door_face(c: Point, r: float) -> list[np.ndarray]:
    face = ball(SIZE, c, r)
    img = bulk(face, DARK, deep=2, lit=2, glint=False)
    return [lined(img), mark(SIZE, c, r * 0.56, DARK[0], RED[2])]


def winch(p: Crane, at) -> list[np.ndarray]:
    c = at(55, 104)
    layers = [lined(bulk(ball(SIZE, c, 21), IRON, deep=2, lit=2))]
    for i in range(10):
        layers.append(bolts(SIZE, [polar(c, i * 36 + 18 + p.tilt, 18.8)]))
    hole = ball(SIZE, c, 16.4)
    if p.door == "shut":
        return layers + door_face(c, 16.4)
    # The drum: turns of rope between two brass rims, and a hub that shows how it spins.
    layers.append(lined(flat(hole, INSIDE)))
    drum = poly(SIZE, turned([(-13, -8), (13, -8), (13, 9), (-13, 9)], c, p.tilt)) & hole
    img = flat(drum, RAMP["canvas"][2])
    yy, xx = np.mgrid[0:H, 0:W]
    run = (xx - math.floor(c[0]) + (yy - math.floor(c[1])) * 0.34 + p.turn * 0.3) % 5
    pixel.paint(img, drum & (run < 1), RAMP["canvas"][0])
    pixel.paint(img, drum & (run >= 1) & (run < 2), RAMP["canvas"][1])
    pixel.paint(img, drum & (run >= 3) & (yy < c[1] - 1), RAMP["canvas"][3])
    pixel.paint(img, drum & (yy > c[1] + 5), RAMP["canvas"][1])
    layers.append(lined(img))
    for x in (-13, 13):
        rim = tube(SIZE, turned([(x, -11), (x, 12)], c, p.tilt), [4, 4]) & hole
        layers.append(lined(bulk(rim, BRASS, deep=1, lit=1)))
    for k in range(3):  # light runs round the drum
        y = ((p.turn * 0.6 + k * 8) % 24) - 11
        for x in (-13, 13):
            q = turned([(x, y)], c, p.tilt)[0]
            layers.append(flat(ball(SIZE, q, 1.2) & hole, BRASS[0]))
    if p.door == "open":  # swung back on its hinge, seen from the side
        hinge = at(35, 104)
        leaf = poly(SIZE, turned([(math.cos(math.radians(k * 24)) * 5.4 - 5, math.sin(math.radians(k * 24)) * 17) for k in range(15)], hinge, p.tilt - 4))
        layers.append(lined(bulk(leaf, DARK, deep=2, lit=2)))
        layers.append(lined(flat(tube(SIZE, [hinge, (hinge[0] + 4, hinge[1])], [3, 3]), IRON[2])))
    return layers


def head(p: Crane, at) -> list[np.ndarray]:
    """The lamp on its bent iron neck. Hood and lids are all the face it has."""
    layers = []
    cx, cy = at(112, 90)
    cx, cy = cx + p.lamp[0], cy + p.lamp[1]
    root = at(88, 88)
    layers.append(lined(bulk(tube(SIZE, [root, ((root[0] + cx) / 2 - 1, min(root[1], cy) - 9), (cx - 9, cy - 4)], [8, 8, 8]), IRON, deep=2, lit=1)))
    layers.append(lined(bulk(ball(SIZE, root, 6), BRASS, deep=2, lit=1)))
    drum = poly(SIZE, [(cx - 15, cy - 8), (cx - 3, cy - 14), (cx - 3, cy + 14), (cx - 15, cy + 8)])  # the back of the lamp
    layers.append(lined(bulk(drum, DARK, deep=3, lit=2)))
    colors = GLASS[p.glass]
    layers += lens(SIZE, (cx, cy), 11, colors, wide=3)
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = xx + 0.5 - cx, yy + 0.5 - cy
    glass = ball(SIZE, (cx, cy), 11)
    if p.glass not in ("off", "dim"):  # rings of a ship's lens
        for r in (9.4, 6.2):
            ring = ball(SIZE, (cx, cy), r) & ~ball(SIZE, (cx, cy), r - 1) & (dx + dy > 2)
            layers.append(flat(ring, colors[1 if r > 7 else 2]))
    upper = {"angry": dy < -3.5 + dx * 0.5, "wide": dy < -9.5, "shut": dy < 0, "sad": dy < -5 - dx * 0.4, "calm": dy < -4.5}[p.lid]
    lower = {"angry": dy > 8, "wide": dy > 11, "shut": dy > 1.2, "sad": dy > 9, "calm": dy > 6.5}[p.lid]
    for cover, way in ((upper, 1), (lower, -1)):
        cover = cover & glass
        img = flat(cover, IRON[2])
        pixel.paint(img, cover & ~pixel.shift(cover, 2, 2), IRON[3])
        pixel.paint(img, cover & ~pixel.shift(cover, 0, -way) & pixel.shift(glass, 0, -way), IRON[0])
        layers.append(img)
    # A visor above it, bent into a frown.
    drop = {"angry": 5, "wide": -1, "shut": 2, "sad": -5, "calm": -1}[p.lid]
    visor = poly(SIZE, [(cx - 14, cy - 11), (cx - 4, cy - 16.4), (cx + 7, cy - 14.6), (cx + 18, cy - 7 + drop), (cx + 15, cy - 4 + drop), (cx + 5, cy - 9.6 + drop * 0.4), (cx - 12, cy - 6)])
    layers.append(lined(bulk(visor, IRON, deep=2, lit=2)))
    layers.append(bolts(SIZE, [(cx - 8, cy - 11), (cx + 2, cy - 12)]))
    return layers


SPLINTER = [(-5, -1), (4, -1.6), (6, 0), (3, 1.4), (-4, 1)]


def extras(out: np.ndarray, p: Crane, at) -> None:
    if p.trail:
        mask = np.zeros((H, W), bool)
        n = len(p.trail)
        mask |= tube(SIZE, list(p.trail), [1 + 6 * (i / (n - 1)) for i in range(n)])
        free = mask & (out[..., 3] == 0)
        pixel.paint(out, free, RAMP["cream"][3])
        pixel.paint(out, free & ~pixel.shift(mask, 1, 2), RAMP["coral_gold"][3])
    if p.door in ("falling", "down"):
        c = (62 + p.move[0], 132) if p.door == "falling" else (120, GROUND - 6)
        layers = door_face(c, 15)
        out_door = pixel.stack(layers, LINE)
        if p.door == "falling":
            pixel.over(out, out_door)
        else:  # two halves on the ground
            yy, xx = np.mgrid[0:H, 0:W]
            crack = xx + 0.5 - c[0] + np.array([0, 1, 2, 1, 0, -1, -2, -1])[yy % 8]
            for side, dx, squash in ((-1, -7, 0.42), (1, 8, 0.36)):
                half = out_door.copy()
                half[(crack > 0) if side < 0 else (crack <= 0)] = 0
                pixel.over(out, squashed(half, c, dx, squash))
    for x, y, a in p.flying:
        mask = poly(SIZE, turned(SPLINTER, (x, y), a))
        pixel.over(out, pixel.outline(bulk(mask, RAMP["wood"], deep=1, lit=1, glint=False), LINE))
    for x, y, r in p.steam:
        pixel.over(out, pixel.outline(puff(SIZE, (x, y), r), {}, RAMP["white"][1]) if r > 4 else puff(SIZE, (x, y), r))
    if p.burst:
        burst(out, (p.burst[0], GROUND), p.burst[1], GROUND + 1)
    sparks(out, p.sparks)


def squashed(img: np.ndarray, c: Point, dx: float, by: float) -> np.ndarray:
    """A round thing that lies on the ground: whole rows are left out, never blended."""
    out = np.zeros_like(img)
    for k in range(-20, 21):
        y = math.floor(GROUND + 1 - (20 - k) * by * 0.86)
        source = math.floor(c[1] + k)
        if 0 <= source < H and 0 <= y < H:
            pixel.over(out, img[source:source + 1], round(dx), y)
    return out


def poses() -> list[list[Crane]]:
    rows: list[list[Crane]] = []
    a = Crane()
    rows.append([a, replace(a, move=(0, 1), tip=(134, 29), load=(138, 87), turn=6, lamp=(0, 1)), replace(a, move=(0, 2), tilt=1, tip=(134, 30), load=(136, 89), turn=12, lamp=(1, 1)),
                 replace(a, move=(0, 1), tip=(134, 29), load=(132, 88), turn=18, lamp=(1, 0))])
    return rows


def main() -> None:
    pixel.save(pixel.sheet([[draw(p) for p in row] for row in poses()], 4), "enemies/boss_crane_colossus.png")
    (pixel.ASSETS / "enemies/boss_crane_colossus.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
