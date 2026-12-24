"""The Crane Colossus: a harbor crane that has reached down through the ceiling of the Tide-Well.

Its mast comes in at the top of the frame, which reaches the top of the screen. The end of its jib is where
the rope of the hook begins: the hook is a fighter of its own and hangs at (154, 24) of this frame. A lamp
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
import steady
from clockwork import LINE, RAMP, ball, beam, bolts, bulk, burst, flat, gear, lens, lined, mark, polar, poly, puff, rope, sparks, stamp, tube, turned
from rig import Point, between

W, H = 160, 160
SIZE = (W, H)
GROUND = H - 2
TIMBER, BRASS, DARK, IRON, FAR, STEEL, ROCK = (RAMP[n] for n in ("crane_timber", "brass", "dark_brass", "iron", "iron_far", "steel", "rock"))
MINT = ["#1f3d45", "#4b8478", "#7cc4a4", "#a9dfc0", "#d6f3dc"]
for shade in MINT:
    LINE.setdefault(pixel.rgb(shade), MINT[0])
INSIDE = "#1d1830"
RED = [*RAMP["red"], "#ffe6cc"]
GLASS = {"red": RED, "hot": [RAMP["red"][1], "#ee4a3c", "#ff7d55", "#ffbf96", "#fffaf0"], "dim": [RED[0], RED[0], RED[1], RED[2], RED[3]],
         "off": [IRON[0], FAR[1], FAR[2], IRON[2], IRON[3]], "gold": RAMP["amber"]}
PIVOT = (56, 108)  # the middle of the winch house

FLAKE = """
..xxx...
.xxxxxx.
xxyyxxxx
.xxxyy..
..xx....
"""
FLAKE_SMALL = """
.xx..
xxxxx
.yxx.
"""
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
    tip: Point = (146, 24)  # the end of the jib
    load: Point = (121, 60)  # what hangs from its second pulley
    kind: str = "weight"  # weight, crate, empty or frayed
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
    ramp = "timber_far" if far else "crane_timber"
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
    layers.append(beam(SIZE, *b, rail, "crane_timber", bands, grain=2))
    layers.append(beam(SIZE, *a, rail, "crane_timber", bands, grain=3))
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
    stone = poly(SIZE, [(x0 - 13, y0), (x0 + 13, y0), (x0 + 12, min(y0 + 16, GROUND)), (x0 - 12, min(y0 + 16, GROUND))])
    block = bulk(stone, ROCK, deep=3, lit=2)
    layers.append(lined(block))
    layers.append(beam(SIZE, (x0 - 14, y0 + 8), (x0 + 14, y0 + 8), 3, "iron"))

    layers += jib(p, at)

    # Gears at its back, which drive the winch.
    layers.append(gear(SIZE, at(20, 107), 17, 16, p.turn, "brass", spokes=5, deep=3))
    layers.append(gear(SIZE, at(22, 83), 9.4, 10, -p.turn * 1.6, "dark_brass", deep=2.4))

    layers += house(p, at)
    for hip, foot in ((at(34, 126), (24, GROUND)), (at(84, 125), (100, GROUND))):
        layers += leg(hip, foot, False)
        layers.append(lined(bulk(ball(SIZE, hip, 6), DARK, deep=2, lit=1)))
        layers.append(bolts(SIZE, [(hip[0] - 1, hip[1] - 1)]))
    layers += head(p, at)

    out = pixel.stack(layers, LINE)
    extras(out, p, at)
    return out


def jib(p: Crane, at) -> list[np.ndarray]:
    """The long arm, its pulley, the rope from the winch and what hangs from it."""
    layers = []
    tx, ty = p.tip
    layers += lattice((at(56, 70), (tx - 3, ty - 2)), (at(78, 72), (tx + 2, ty + 5)), 5, 2.8, 4)
    # One rope runs from the winch to the end of the jib, another down from its second pulley.
    layers.append(rope(SIZE, [at(52, 68), (tx - 2, ty - 7)], 1.8))
    layers += pulley(p.tip, 8, p.turn * 1.4)
    root = at(67, 71)
    px, py = root[0] + (tx - root[0]) * 0.66, root[1] + (ty - root[1]) * 0.66
    lx, ly = p.load
    end = (lx, ly - {"weight": 9, "crate": 14, "empty": 4, "frayed": 0}[p.kind])
    line = [(px, py), ((px + end[0]) / 2 + 5, (py + end[1]) / 2 + 3), end] if p.slack else [(px, py), end]
    layers.append(rope(SIZE, line, 2))
    if p.kind == "weight":
        layers += weight(p.load)
    elif p.kind == "crate":
        layers += cargo_box(p.load, end)
    elif p.kind == "empty":
        layers.append(lined(flat(ball(SIZE, (lx, ly - 1), 3.4) & ~ball(SIZE, (lx, ly - 1), 1.6), STEEL[2])))
    else:
        for dx in (-3, -1, 1, 3):
            layers.append(flat(tube(SIZE, [end, (end[0] + dx, end[1] + 4 - abs(dx) * 0.5)], [1, 1]), RAMP["canvas"][3]))
    layers += pulley((px, py), 6, -p.turn)
    return layers


def pulley(c: Point, r: float, turn: float) -> list[np.ndarray]:
    x, y = c
    big = r > 7
    return [gear(SIZE, c, r, 10 if big else 8, turn, "brass", deep=2 if big else 1.6, hub="steel"),
            lined(bulk(tube(SIZE, [(x - r * 0.6, y + r * 0.7), (x, y), (x + r * 0.5, y - r * 0.6)], [3, 4.6, 3]), IRON, deep=1, lit=1)), bolts(SIZE, [(x - 1, y - 1)])]


def weight(c: Point) -> list[np.ndarray]:
    """An iron weight, as heavy as three people."""
    mask = ball(SIZE, c, 8.4)
    img = bulk(mask, IRON, deep=4, lit=2)
    pixel.paint(img, ball(SIZE, (c[0] - 3.4, c[1] - 3.4), 1.7), STEEL[3])
    ring = ball(SIZE, (c[0], c[1] - 9.4), 3.4) & ~ball(SIZE, (c[0], c[1] - 9.4), 1.6)
    band = mask & (np.abs(np.arange(H)[:, None] + 0.5 - c[1] - 1.5) < 2)
    pixel.paint(img, band, DARK[2])
    pixel.paint(img, band & ~pixel.shift(band, 0, 1), DARK[3])
    pixel.paint(img, band & ~pixel.shift(band, 0, -1), DARK[1])
    return [lined(flat(ring, STEEL[2])), lined(img)]


def cargo_box(c: Point, hang: Point) -> list[np.ndarray]:
    """A crate in a sling."""
    lean = (c[0] - hang[0]) * 1.2
    corners = turned([(-9.6, -8), (9.6, -8), (9.6, 8.6), (-9.6, 8.6)], c, -lean)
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
        glow = {"red": RED[2], "hot": RED[2], "dim": RED[1], "gold": RAMP["amber"][3], "off": INSIDE}[p.glass]
        for k in range(3):  # a grille below the lamp, like teeth
            x, y = at(84, 105 + k * 5)
            layers.append(stamp(SIZE, "kkkkkkkkkk\nkrrrrrrrrk\nkkkkkkkkkk", {"k": INSIDE, "r": glow}, x, y, line=False))
    if p.plates > 1:
        layers += plate(go([(22, 78), (36, 78), (34, 92), (23, 94)]), [at(25, 82), at(32, 81), at(25, 90)])
        layers += plate(go([(23, 118), (34, 116), (40, 131), (24, 133)]), [at(26, 121), at(27, 129), at(35, 128)])
    # Roof: faded mint boards that hang over on both sides.
    roof = poly(SIZE, go([(14, 84), (28, 68), (84, 62), (102, 76), (101, 80), (15, 88)]))
    if p.phase == 2:  # boards have gone at the front: rafters show
        bite = poly(SIZE, go([(66, 58), (106, 66), (106, 84), (90, 85), (87, 77), (80, 78), (77, 71), (70, 72)])) & roof
        layers.append(lined(flat(bite, INSIDE)))
        for a, b in (((72, 65), (84, 80)), ((84, 63), (99, 78)), ((68, 66), (92, 65))):
            rafter = beam(SIZE, at(*a), at(*b), 3, "timber_far")
            layers.append(rafter)
        layers.append(lined(bulk(poly(SIZE, go([(70, 70), (74, 71), (71, 54), (67, 52)])), MINT, deep=1, lit=1)))  # one board stands up
        roof &= ~bite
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
    for x, y, rows in ((38, 76, FLAKE), (70, 67, FLAKE_SMALL), (90, 73, FLAKE_SMALL), (22, 80, FLAKE_SMALL)):  # bare wood where paint has flaked
        flake = stamp(SIZE, rows, {"x": TIMBER[2], "y": TIMBER[1]}, *at(x, y), line=False)
        flake[~roof] = 0
        pixel.over(img, flake)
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
    return [lined(img), mark(SIZE, c, r * 0.6, DARK[0], RED[2])]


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
        leaf = poly(SIZE, turned([(steady.cos(math.radians(k * 24)) * 5.4 - 5, steady.sin(math.radians(k * 24)) * 17) for k in range(15)], hinge, p.tilt - 4))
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
        mask |= tube(SIZE, list(p.trail), [1 + 7 * (i / (n - 1)) for i in range(n)])
        free = mask & (out[..., 3] == 0)
        pixel.paint(out, free, RAMP["cream"][3])
        pixel.paint(out, free & ~pixel.shift(mask, 1, 2), RAMP["coral_gold"][3])
    if p.door == "falling":
        pixel.over(out, pixel.stack(door_face((62 + p.move[0], 132), 15), LINE))
    elif p.door == "down":  # broken in two, right through the mark
        c = (80, 80)
        whole = pixel.stack(door_face(c, 13), LINE)
        yy, xx = np.mgrid[0:H, 0:W]
        crack = yy + 0.5 - c[1] + np.array([0, 1, 2, 1, 0, -1, -2, -1])[xx % 8]
        for part, x in (((crack < 0), 48), ((crack >= 0), 74)):
            half = whole.copy()
            half[~part] = 0
            if x == 74:  # the lower half stands on its broken edge as well
                half = half[::-1].copy()
            edge = half[..., 3] > 0
            pixel.paint(half, edge & ~pixel.shift(edge, 0, -1), DARK[4])
            y = int(np.nonzero(edge.any(axis=1))[0].max())
            pixel.over(out, pixel.outline(half, LINE), x - c[0], GROUND - y)
    for x, y, a in p.flying:
        mask = poly(SIZE, turned(SPLINTER, (x, y), a))
        pixel.over(out, pixel.outline(bulk(mask, RAMP["wood"], deep=1, lit=1, glint=False), LINE))
    for x, y, r in p.steam:
        pixel.over(out, pixel.outline(puff(SIZE, (x, y), r), {}, RAMP["white"][1]) if r > 4 else puff(SIZE, (x, y), r))
    if p.burst:
        burst(out, (p.burst[0], GROUND), p.burst[1], GROUND + 1)
    sparks(out, p.sparks)


def poses() -> list[list[Crane]]:
    a = Crane()
    idle = [a, replace(a, move=(0, 1), load=(123, 60), turn=6, lamp=(0, 1)), replace(a, move=(0, 2), tilt=1, load=(122, 61), turn=12, lamp=(1, 1)), replace(a, move=(0, 1), load=(119, 60), turn=18, lamp=(1, 0))]
    attack = [replace(a, move=(-6, 1), tilt=-6, tip=(142, 20), load=(94, 40), turn=30, lamp=(-3, -2)),
              replace(a, move=(1, 2), tilt=3, tip=(148, 28), load=(140, 84), turn=60, lamp=(2, 0), lid="wide", trail=((92, 60), (108, 76), (124, 84), (140, 84))),
              replace(a, move=(7, 4), tilt=8, tip=(151, 34), load=(146, 147), turn=80, lamp=(2, 3), burst=(146, 15), trail=((143, 74), (149, 92), (150, 112), (147, 132)), gull="up"),
              replace(a, move=(3, 2), tilt=3, tip=(148, 27), load=(140, 92), turn=88, lamp=(1, 2))]
    hurt = [replace(a, move=(-7, -1), tilt=-8, tip=(140, 20), load=(134, 50), turn=-8, lamp=(-5, -4), lid="shut", gull="up", sparks=((122, 66), (74, 84), (30, 118), (104, 112)), flying=((134, 96, 30), (126, 112, -50))),
            replace(a, move=(-3, 1), tilt=-3, tip=(144, 23), load=(114, 60), turn=-4, lamp=(-2, 0), gull="up", sparks=((112, 72),))]
    rows = [idle, attack, hurt, defeat(a)]

    # The winch stands open and cargo swings on the rope.
    b = replace(a, phase=1, door="open", kind="crate", load=(116, 62))
    rows.append([b, replace(b, move=(0, 1), load=(123, 63), turn=16, lamp=(0, 1)), replace(b, move=(1, 2), tilt=1, load=(128, 61), turn=32, lamp=(1, 1)), replace(b, move=(0, 1), load=(122, 63), turn=48, lamp=(1, 0))])
    rows.append([replace(b, move=(-5, 1), tilt=-6, tip=(142, 20), load=(106, 44), turn=80, lamp=(-3, -3), lid="wide"),
                 replace(b, move=(2, 2), tilt=3, tip=(148, 28), load=(140, 66), turn=120, lamp=(1, 0), trail=((104, 62), (116, 72), (128, 74), (138, 68))),
                 replace(b, move=(6, 3), tilt=6, tip=(150, 31), load=(130, 44), kind="empty", slack=True, turn=170, lamp=(3, 2), gull="up"),
                 replace(b, move=(3, 2), tilt=3, tip=(148, 27), load=(126, 64), kind="empty", turn=200, lamp=(2, 1))])
    rows.append([replace(b, move=(-7, -1), tilt=-8, tip=(140, 20), load=(136, 54), turn=-20, lamp=(-5, -4), lid="shut", gull="up", sparks=((122, 66), (60, 92), (30, 118), (104, 112)), flying=((134, 96, 30), (120, 116, -50), (18, 74, 70))),
                 replace(b, move=(-3, 1), tilt=-3, tip=(144, 23), load=(108, 60), turn=-10, lamp=(-2, 0), gull="up", sparks=((112, 72),))])
    rows.append(defeat(b))

    # Tilted and hot, its armor gone, the rope torn.
    c = replace(a, phase=2, door="open", kind="frayed", glass="hot", plates=0, tilt=9, move=(2, 3), load=(118, 62), gull="up")
    rows.append([replace(c, steam=clouds(0)), replace(c, move=(4, 5), tilt=11, load=(125, 60), turn=25, lamp=(1, 2), steam=clouds(1), gull="sit"), replace(c, move=(3, 6), tilt=9, load=(121, 63), turn=50, lamp=(3, 1), steam=clouds(2)),
                 replace(c, move=(0, 4), tilt=7, load=(112, 61), turn=75, lamp=(0, -1), steam=clouds(3), gull="sit")])
    rows.append([replace(c, move=(-8, 0), tilt=-9, tip=(132, 12), load=(104, 46), turn=110, lamp=(-4, -5), lid="wide", steam=clouds(1)),
                 replace(c, move=(5, 5), tilt=9, tip=(152, 74), load=(138, 94), turn=150, lamp=(-2, 2), steam=clouds(2), trail=((130, 8), (144, 22), (152, 42), (153, 62))),
                 replace(c, move=(9, 8), tilt=14, tip=(148, 146), load=(130, 142), slack=True, turn=180, lamp=(-10, -6), burst=(146, 21), steam=clouds(3), sparks=((156, 122), (134, 128))),
                 replace(c, move=(5, 6), tilt=9, tip=(152, 84), load=(134, 92), turn=190, lamp=(-2, 0), steam=clouds(0))])
    rows.append([replace(c, move=(-6, 1), tilt=-3, tip=(140, 20), load=(130, 56), turn=-20, lamp=(-6, -5), lid="shut", sparks=((122, 66), (60, 92), (84, 104), (30, 118), (108, 116)), steam=clouds(2), flying=((134, 96, 30), (120, 116, -50), (18, 74, 70))),
                 replace(c, move=(-1, 4), tilt=3, tip=(144, 23), load=(108, 60), turn=-10, lamp=(-3, 0), sparks=((112, 72), (82, 112)), steam=clouds(3))])
    rows.append(defeat(c))
    return rows


def clouds(k: int) -> tuple[tuple[float, float, float], ...]:
    """Steam from its joints, which rises and grows over four frames."""
    return tuple((x + steady.sin(k + i) * 2, y - (k * 5 + i * 7) % 20, 2.4 + ((k * 5 + i * 7) % 20) * 0.2) for i, (x, y) in enumerate(((8, 86), (14, 80), (98, 62), (106, 60), (84, 60), (62, 58))))


def defeat(a: Crane) -> list[Crane]:
    """A last jerk, then the knees give way, the jib comes down and the door with the mark falls off."""
    few = min(a.plates, 1)
    down = replace(a, move=(0, 19), tilt=3, tip=(150, 148), kind="frayed", load=(130, 150), slack=True, turn=20, lamp=(6, 18), glass="dim", lid="sad", door="down", plates=few, gull=None, steam=((90, 74, 3), (94, 66, 2.4)))
    return [replace(a, move=(-4, 0), tilt=-5, tip=(144, 22), turn=-16, lamp=(-3, -6), glass="dim", lid="wide", gull="up", sparks=((116, 70), (70, 80), (28, 108), (96, 118), (140, 34)), steam=((100, 66, 4), (106, 56, 3))),
            replace(a, move=(3, 11), tilt=8, tip=(154, 90), kind="frayed", load=(136, 112), slack=True, turn=-30, lamp=(2, 10), glass="off", lid="shut", door="falling", plates=few, gull=None,
                    sparks=((116, 82), (40, 88), (90, 112)), flying=((20, 72, 40), (140, 124, -30), (108, 60, 70)), steam=((14, 88, 4), (100, 70, 5))),
            down, replace(down, glass="gold", lid="calm", gull="sit", steam=())]


# The hook ------------------------------------------------------------------------------------------
# A fighter of its own, 32x96. Its rope comes down from the top edge, which lies at the end of the jib.

HOOK = (32, 96)
CURVE = [(16, 63), (15, 69), (8.4, 75), (6.6, 82), (10, 88), (16.4, 90), (23, 87), (26, 81), (24.6, 75)]
THICK = [5, 5.6, 7, 7.6, 7.8, 7.8, 6.6, 4.6, 1.8]


@dataclass
class Hook:
    x: float = 0  # how far the block has swung to the side
    y: float = 0
    turn: float = 0  # of the hook below the block
    latch: float = 0  # how far the latch stands open, in degrees
    light: str = "on"  # on, bright or off
    rope: str = "whole"  # whole, taut or torn
    fallen: float | None = None  # how far block and hook have fallen away from the torn rope
    lines: int = 0
    sparks: tuple[Point, ...] = ()


def hook(p: Hook) -> np.ndarray:
    bx, by = 16 + p.x, 54 + p.y  # the middle of the block
    layers = []
    if p.rope == "torn":
        end = (16 + p.x * 0.6, 30)
        layers.append(rope(HOOK, [(16, -2), (16, 14), end], 2.6))
        for dx in (-3, -1, 1, 3):
            layers.append(flat(tube(HOOK, [end, (end[0] + dx, end[1] + 6 - abs(dx) * 0.6)], [1.1, 1.1]), RAMP["canvas"][3]))
        by += p.fallen or 0
    else:
        layers.append(rope(HOOK, [(16, -2), ((16 + bx) / 2, by / 2 - 6), (bx, by - 9)], 2.6))
    go = lambda points: turned([(x - 16, y - 54) for x, y in points], (bx, by), p.turn)
    # The hook itself, then its latch.
    mask = tube(HOOK, go(CURVE), THICK)
    img = bulk(mask, IRON, deep=2, lit=1)
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), STEEL[2])
    latch = go([(15, 71)])[0]
    a, b = latch, polar(latch, 24 + p.turn - p.latch, 11)
    layers.append(lined(flat(tube(HOOK, [a, b], [2, 1.6]), BRASS[2])))
    layers.append(lined(img))
    ring = tube(HOOK, go([(11.6, 65), (20.4, 65)]), [4, 4])
    layers.append(lined(bulk(ring, DARK, deep=1, lit=1)))
    layers.append(lined(flat(ball(HOOK, latch, 1.6), BRASS[3])))
    # The block: two iron cheeks, a mint band and a brass wheel with a small red light.
    eye = go([(16, 45)])[0]
    layers.append(lined(bulk(ball(HOOK, eye, 3.4) & ~ball(HOOK, eye, 1.3), IRON, deep=1, lit=1)))
    cheek = poly(HOOK, go([(10, 46), (22, 46), (25.4, 50), (25, 59), (20, 63.6), (12, 63.6), (7, 59), (6.6, 50)]))
    face = bulk(cheek, IRON, deep=2, lit=1)
    band = cheek & poly(HOOK, go([(6, 45), (26, 45), (26, 48.6), (6, 48.6)]))
    pixel.paint(face, band, MINT[2])
    pixel.paint(face, band & ~pixel.shift(band, 0, 1), MINT[3])
    layers.append(lined(face))
    layers.append(gear(HOOK, go([(16, 55)])[0], 6.8, 10, p.turn * 3, "brass", deep=1.6))
    lamp = {"on": RED, "bright": [RED[1], "#ff7d55", "#ffbf96", "#ffffff", "#ffffff"], "off": GLASS["off"]}[p.light]
    layers += lens(HOOK, go([(16, 55)])[0], 2.5, lamp, "iron", 1)
    layers.append(bolts(HOOK, go([(9, 51), (22, 51), (9, 59), (22, 59)])))
    out = pixel.stack(layers, LINE)
    for k in range(p.lines):  # it rushes down
        x = (4, 27, 9, 23)[k]
        mask = tube(HOOK, [(x, 34 - k * 5), (x, 46 - k * 4)], [1, 1]) & (out[..., 3] == 0)
        pixel.paint(out, mask, RAMP["cream"][3])
    if p.rope == "taut":  # short strokes beside the rope: it strains
        for k in range(3):
            for side in (-1, 1):
                x, y = round(16 + side * 4), 14 + k * 11
                pixel.put(out, x, y, RAMP["cream"][3])
                pixel.put(out, x + side, y - 1, RAMP["cream"][3])
    sparks(out, p.sparks)
    return out


def hook_rows() -> list[tuple[str, list[np.ndarray]]]:
    a = Hook()
    held = Hook(x=2, turn=-2, rope="taut", light="bright", latch=2)
    return [("idle", [hook(p) for p in (a, replace(a, x=1, turn=-3, y=1), replace(a, y=1), replace(a, x=-1, turn=3, y=1))]),
            ("reach", [hook(p) for p in (replace(a, x=5, y=-14, turn=17, latch=50, light="bright"), replace(a, x=-4, y=-5, turn=-14, latch=66, light="bright", lines=2),
                                         replace(a, x=-6, y=3, turn=-21, latch=70, light="bright", lines=4), replace(a, x=-1, y=1, turn=-5, latch=2, light="bright"))]),
            ("hold", [hook(p) for p in (held, replace(held, x=1.4, turn=-0.8), replace(held, y=1), replace(held, x=2.4, turn=-3))]),
            ("hurt", [hook(p) for p in (replace(a, x=6, y=-3, turn=21, latch=60, sparks=((26, 60), (5, 74), (24, 40))), replace(a, x=-3, y=0, turn=-9, latch=24, sparks=((27, 70),)))]),
            ("broken", [hook(p) for p in (replace(a, rope="torn", fallen=-2, light="on", turn=10, x=3, latch=40, sparks=((16, 36), (24, 30), (9, 41))), replace(a, rope="torn", x=6, fallen=12, light="off", turn=18, latch=60),
                                          replace(a, rope="torn", x=4, fallen=34, light="off", turn=28, latch=70), replace(a, rope="torn", x=-2, fallen=90, light="off"))])]


# What the winch drops ------------------------------------------------------------------------------

BOX = (32, 32)


def falling(what: str, turn: float) -> np.ndarray:
    """A crate, a barrel or an anchor on its way down, with two strokes of wind above it."""
    c = (16, 18)
    go = lambda points: turned(points, c, turn)
    layers = []
    wood = RAMP["wood"]
    if what == "crate":
        mask = poly(BOX, go([(-10.5, -10), (10.5, -10), (10.5, 10.5), (-10.5, 10.5)]))
        img = bulk(mask, wood, deep=2, lit=1)
        inner = poly(BOX, go([(-7, -6.6), (7, -6.6), (7, 7), (-7, 7)]))
        pixel.paint(img, inner, wood[1])
        cross = tube(BOX, go([(-7, 6.4), (7, -6)]), [4, 4]) & inner
        pixel.paint(img, cross, wood[2])
        pixel.paint(img, cross & ~pixel.shift(cross, 1, 1), wood[3])
        pixel.paint(img, pixel.grow(inner) & ~inner & mask, wood[0])
        layers += [lined(img), bolts(BOX, go([(-9, -8.6), (8, -8.6), (-9, 8), (8, 8)]))]
    elif what == "barrel":
        mask = poly(BOX, go([(-7, -12), (7, -12), (9.6, -5), (10, 0), (9.6, 5), (7, 12), (-7, 12), (-9.6, 5), (-10, 0), (-9.6, -5)]))
        img = bulk(mask, wood, deep=3, lit=2)
        for x in (-4, 1.6, 6):
            pixel.paint(img, tube(BOX, go([(x * 0.8, -12), (x * 1.1, 0), (x * 0.8, 12)]), [1, 1, 1]) & mask, wood[0 if x > 5 else 1])
        layers.append(lined(img))
        for y in (-8, 8):
            hoop = tube(BOX, go([(-10, y), (0, y + 1), (10, y)]), [2.8, 2.8, 2.8]) & mask
            layers.append(lined(bulk(hoop, IRON, deep=1, lit=1)))
        lid = tube(BOX, go([(-6, -11.4), (6, -11.4)]), [1.6, 1.6])
        layers.append(flat(lid, wood[4]))
    else:
        ring = ball(BOX, go([(0, -11)])[0], 3.6) & ~ball(BOX, go([(0, -11)])[0], 1.7)
        layers.append(lined(flat(ring, STEEL[2])))
        layers.append(lined(bulk(tube(BOX, go([(0, -8), (0, 9)]), [4.4, 5]), IRON, deep=1, lit=1)))
        arms = tube(BOX, go([(-11, 1), (-7.6, 7), (0, 10.6), (7.6, 7), (11, 1)]), [2, 4, 6, 4, 2])
        flukes = poly(BOX, go([(-13, 5), (-11.6, -2.6), (-5.6, 3)])) | poly(BOX, go([(13, 5), (11.6, -2.6), (5.6, 3)]))
        layers.append(lined(bulk(arms | flukes, IRON, deep=1, lit=1)))
        layers.append(lined(bulk(tube(BOX, go([(-8, -5), (8, -5)]), [3.6, 3.6]), wood, deep=1, lit=1)))
    out = pixel.stack(layers, LINE)
    for x, y0, y1 in ((8, 0, 4), (24, 1, 5)):
        pixel.paint(out, tube(BOX, [(x, y0), (x, y1)], [1, 1]) & (out[..., 3] == 0), RAMP["cream"][3])
    return out


def shattered(i: int) -> np.ndarray:
    """Boards jump up in a cloud of dust and stay on the ground. Nothing sharp points at anyone."""
    out = pixel.new(*BOX)
    planks = (((16, 22, 0), (9, 18, -40), (23, 17, 50), (13, 11, 80), (21, 9, -70)), ((16, 25, 4), (6, 15, -70), (26, 14, 80), (11, 6, 20), (22, 5, -30)),
              ((16, 27, 2), (6, 22, -20), (26, 21, 30), (12, 20, 60), (22, 18, -50)), ((16, 29, 2), (7, 29, -6), (25, 29, 8), (13, 25.6, 16), (21, 26, -12)))[i]
    if i < 3:
        burst(out, (16, 30), (13, 17, 19)[i], 31)
    if i == 2:  # the dust thins out
        yy, xx = np.mgrid[0:32, 0:32]
        out[(yy < 26) | (xx % 9 > 5)] = 0
    for k, (x, y, turn) in enumerate(planks):
        board = poly(BOX, turned([(-7, -1.7), (5, -1.7), (7, -0.4), (5.6, 0.4), (7, 1.7), (-6, 1.7)], (x, y), turn)) & (np.arange(32)[:, None] < 31)
        pixel.over(out, pixel.outline(bulk(board, RAMP["wood"], deep=1, lit=1, glint=False), LINE))
        if k == 0 and i == 3:
            pixel.over(out, bolts(BOX, [(12, 28), (19, 28)]))
    if i == 0:
        sparks(out, ((6, 9), (27, 8)))
    return out


def cargo_rows() -> list[tuple[str, list[np.ndarray]]]:
    return [(what, [falling(what, t) for t in turns]) for what, turns in (("crate", (-10, -3, 6, 14)), ("barrel", (-16, -5, 8, 20)), ("anchor", (-12, -4, 4, 12)))] + [("broken", [shattered(i) for i in range(4)])]


# On the map ----------------------------------------------------------------------------------------

F = (48, 48)


def small(i: int) -> np.ndarray:
    """48x48. Its lamp follows whoever comes near, and the big gear turns."""
    dy = (0, 1, 1, 0)[i]
    turn = i * 18
    at = lambda x, y: (x, y + dy)
    layers = []
    for x0, x1, ramp in ((9, 14, "crane_timber"), (18, 23, "crane_timber")):
        layers.append(beam(F, (x0, -4), at(x1, 21), 3.4, ramp))
    layers.insert(0, beam(F, (9, 2), at(22, 12), 2, "timber_far"))
    layers.insert(0, beam(F, (19, 2), at(12, 14), 2, "timber_far"))
    layers.append(gear(F, (15.4, 9), 5, 8, turn, "dark_brass", deep=1.4))
    for hip, foot in (((18, 40), (18, 44)), ((29, 40), (31, 44))):
        layers.append(beam(F, at(*hip), foot, 3, "timber_far"))
        layers.append(lined(flat(tube(F, [(foot[0] - 2, foot[1]), (foot[0] + 2, foot[1])], [2.4, 2.4]), FAR[2])))
    layers.append(beam(F, at(22, 20), at(43, 5), 3, "crane_timber"))
    layers.append(beam(F, at(28, 20), at(44, 8), 2.4, "timber_far"))
    sway = (0, -1, -1, 0)[i]
    layers.append(rope(F, [at(44.4, 6), (44 + sway * 0.6, 14 + dy)], 1.2))
    layers.append(stamp(F, "..bb\n..bb\n..i.\n.ii.\nii..i\ni...i\nii.ii\n.iii.", {"b": MINT[2], "i": STEEL[2]}, 42 + sway, 11 + dy))
    layers.append(gear(F, at(43, 5.6), 3.6, 8, turn, "brass", deep=1.2))
    layers.append(gear(F, at(8.6, 33), 6, 10, turn, "brass", spokes=4, deep=1.6))
    wall = poly(F, [at(11, 23), at(35, 22), at(35, 41), at(11, 42)])
    img = bulk(wall, TIMBER, deep=1, lit=0)
    for y in (27, 31, 35, 39):
        pixel.paint(img, wall & (np.arange(48)[:, None] == y + dy), TIMBER[0])
        pixel.paint(img, wall & (np.arange(48)[:, None] == y + dy + 1), TIMBER[3])
    layers.append(lined(img))
    layers.append(lined(bulk(poly(F, [at(31, 23), at(36, 23), at(36, 41), at(32, 41)]), BRASS, deep=1, lit=1)))
    roof = poly(F, [at(7, 25), at(13, 18), at(32, 16.6), at(39, 23), at(38, 25), at(8, 27)])
    img = bulk(roof, MINT, deep=1, lit=1)
    for x in (14, 19, 24, 29):
        pixel.paint(img, tube(F, [at(x + 1.6, 18), at(x + (x - 22) * 0.3, 26)], [1, 1]) & roof, MINT[1])
    layers.append(lined(img))
    layers.append(stamp(F, ".wwo\ngww.\nnnnn", {"w": RAMP["white"][3], "o": RAMP["amber"][2], "g": RAMP["slate"][2], "n": RAMP["canvas"][2]}, *at(12, 15)))
    c = at(21.5, 33)
    layers.append(lined(bulk(ball(F, c, 7), IRON, deep=1, lit=1)))
    layers.append(lined(flat(ball(F, c, 5.4), DARK[2])))
    layers.append(stamp(F, ".k.k.kR\nk....R.\n..wwR.k\nkwkRkw.\n..Rww.k\n.R.....\nR.k.k.k", {"k": DARK[0], "w": RAMP["cream"][3], "R": RED[2]}, c[0] - 3.5, c[1] - 3.5, line=False))
    for hip, knee, foot in (((14, 41), (9, 42), (9, 46)), ((33, 41), (37.4, 42), (38, 46))):
        layers.append(beam(F, at(*hip), knee, 3.6, "crane_timber"))
        layers.append(lined(bulk(tube(F, [knee, foot], [3, 3]), TIMBER, deep=1, lit=0)))
        layers.append(lined(flat(poly(F, [(foot[0] - 3.4, 44), (foot[0] + 3.4, 44), (foot[0] + 4.4, 47), (foot[0] - 4.4, 47)]), IRON[2])))
        layers.append(lined(flat(ball(F, knee, 2), IRON[3])))
    cx, cy = at(40 + (i in (1, 2)), 30)
    layers.append(lined(flat(tube(F, [at(34, 27), (cx - 3, cy - 2)], [3, 3]), IRON[2])))
    layers += lens(F, (cx, cy), 3.8, RED, wide=1.4)
    lid = ball(F, (cx, cy), 3.8) & (np.arange(48)[:, None] < cy - (1.2 if i != 2 else -1))
    layers.append(flat(lid, IRON[2]))
    layers.append(lined(bulk(poly(F, [(cx - 5, cy - 4.6), (cx, cy - 6), (cx + 6, cy - 2), (cx + 5, cy - 0.6), (cx, cy - 3.2), (cx - 5, cy - 2.4)]), IRON, deep=1, lit=1)))
    return pixel.stack(layers, LINE)


def save(name: str, rows: list[tuple[str, list[np.ndarray]]]) -> None:
    """A sheet whose `.json` names its rows."""
    h, w = rows[0][1][0].shape[:2]
    pixel.save(pixel.sheet([frames for _, frames in rows], 4), f"enemies/{name}.png")
    (pixel.ASSETS / f"enemies/{name}.json").write_text(json.dumps({"frame": [w, h], "states": [state for state, _ in rows]}) + "\n")


def main() -> None:
    pixel.save(pixel.sheet([[draw(p) for p in row] for row in poses()], 4), "enemies/boss_crane_colossus.png")
    (pixel.ASSETS / "enemies/boss_crane_colossus.json").write_text(json.dumps({"frame": [W, H]}) + "\n")
    save("boss_crane_colossus_hook", hook_rows())
    save("boss_crane_colossus_cargo", cargo_rows())
    save("field_boss_crane_colossus", [("idle", [small(i) for i in range(4)])])


if __name__ == "__main__":
    main()
