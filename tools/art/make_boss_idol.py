"""The Rootbound Idol: the stone gardener of the Temple of Two Hands, with its two arms of roots.

It has a kind, round face, a beard of moss, an apron with a sprout on it and a sunhat of leaves. Roots have grown
over it, the Static has turned their tips grey and violet, and they pull at it like strings. In battle it faces
right. There are five looks of four rows (idle, attack, hurt, defeat):

1. its stone arms are tied to its sides, and the roots beside it do the fighting,
2. wrapped in thick green vines that heal it,
3. without them, cracked and bare, with its own two fists,
4. one open palm raised, still and waiting, with a warm light in it. Who strikes it now is struck back,
5. bowed and out of breath, the hat over its eyes.

When it is beaten the roots let go. It sits down, the hat falls into its lap, and flowers open.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, RAMP, ball, bulk, burst, flat, lined, poly, polar, sparks, stamp, tube, turned
from growth import carve, crack, flower, leaf, mass, moss_on, smooth, strand, tufts
from rig import Point

W, H = 128, 112
SIZE = (W, H)
GROUND = H - 1
STONE, ILL, BARK, HAT, MOSS, FERN, AMBER, PAINT = (RAMP[n] for n in ("temple_stone", "root_ill", "root_bark", "sunhat", "mossy", "fern", "amber_glow", "jungle_water"))
CYAN = RAMP["cable_cyan"]
HIP = (60, 96)
NECK = (68, 52)
CHEEK = palette.mix(STONE[3], RAMP["dawn_pink"][1], 0.55)
LINE.setdefault(pixel.rgb(CHEEK), STONE[0])

# The face. D is the edge of the eye, V U W its light, L the lit lower lid.
EYES = {
    "ill": ("..DDDDDD.\n.DVVVVVUD\nDVWWVVVUD\nDVWWVVUUD\n.DVVVUUD.\n..DDDDD..\n...LLL...", ".DDDDD.\nDVVVVUD\nDWWVVUD\nDWWVUUD\n.DVUUD.\n..DDD..\n..LLL.."),
    "flare": (".DDDDDDD.\nDVWWWWWVD\nDWWWWWWWD\nDWWWWWWWD\nDVWWWWWVD\n.DVVVVVD.\n..DDDDD..", ".DDDDD.\nDWWWWWD\nDWWWWWD\nDWWWWWD\nDVWWWVD\n.DVVVD.\n..DDD.."),
    "warm": ("..DDDDDD.\n.DDDDDDDD\nDUVVVVVUD\nDVVWWVVUD\n.DVWWVUD.\n..DDDDD..\n...LLL...", ".DDDDD.\nDDDDDDD\nDVVVVUD\nDVWWVUD\n.DWWUD.\n..DDD..\n..LLL.."),
    "calm": (".........\n.........\nDD.....DD\n.DDDDDDDD\n..LDDDDL.\n....LL...", ".......\n.......\nDD...DD\n.DDDDD.\n..LLL.."),
    "shut": (".........\nDDD......\n..DDDD...\n....LDDD.\n..DDDDL..\nDDDLL....", ".......\n....DDD\n..DDDL.\nDDDL...\n..DDD..\n...LDDD"),
    "tired": (".........\n.DDDDDDD.\nDDDDDDDDD\nDUUUVVUUD\n.DDDDDDD.\n...LLL...", ".......\n.DDDDD.\nDDDDDDD\nDUUVUUD\n.DDDDD.\n..LLL.."),
}
NOSE = "...LL..\n..LLMM.\n.LMMMMS\n.MMMMSS\n.SSSSSD\n..DDDD."
MOUTHS = {
    "worried": "...DDDDDDD..\n.DDLLLLLLDD.\nDL........LD",
    "smile": "DD.........D\n.DDD.....DDL\n..LDDDDDDDL.\n....LLLLLL..",
    "open": "..DDDDDDDD..\n.DKKKKKKKKD.\n.DKKKKKKKKD.\n..DKKKKKKDL.\n...DDDDDDL..",
    "grit": ".DDDDDDDDDD.\nDSLDSLDSLDSD\nDDDDDDDDDDDD\n.LLLLLLLLLL.",
}
# On the apron: a sprout that stands in an open hand. In the palm: a small sun.
SPROUT = """
....xx.....xx....
...xxxx...xxxx...
...xxxxx.xxxxx...
....xxxx.xxxx....
......xxxxx......
........x........
........x........
..x.....x.....x..
..xx....x....xx..
...xx.xxxxx.xx...
....xxxxxxxxx....
......xxxxx......
"""
SUN = "....x....\n.x.....x.\n...xxx...\n..xxxxx..\nx.xxxxx.x\n..xxxxx..\n...xxx...\n.x.....x.\n....x...."


@dataclass
class Idol:
    move: Point = (0, 0)
    lean: float = 0  # of the body, in degrees to the right
    head: Point = (0, 0)
    nod: float = 0
    hat: tuple[float, float, float] | None = (0, 0, 0)  # how far it has slipped, and its tilt
    eye: str = "ill"
    brow: float = 1  # 1 is worried, 0 calm, -1 stern
    mouth: str = "worried"
    near: tuple[Point, Point, str] = ((27, 77), (41, 90), "fist")  # elbow, hand and what the hand does
    far: tuple[Point, Point, str] = ((99, 75), (88, 88), "fist")
    turn: tuple[float, float] = (0, 0)  # of the two hands
    roots: str = "bound"  # bound, stubs, letgo or fallen
    pull: float = 0  # how far the roots are drawn tight
    vines: float = 0  # 0 none, 1 wrapped, above 1 they swell
    lash: tuple[Point, ...] = ()
    cracks: int = 0
    sit: bool = False
    front: bool = False  # the near arm lies over the head
    glow: int = 0  # the light in the palm, 0 to 4
    big: float = 1  # the palm, when it comes nearer
    motes: tuple[tuple[float, float, int], ...] = ()
    rays: bool = False
    flowers: str = ""  # bud or open
    ring: tuple[float, ...] = ()
    spikes: float = 0
    burst: tuple[float, float] | None = None
    trail: tuple[Point, ...] = ()
    chips: tuple[tuple[float, float, float], ...] = ()
    leaves: tuple[tuple[float, float, float], ...] = ()
    sparks: tuple[Point, ...] = ()


def curve(points: list[Point]) -> list[Point]:
    """A soft closed outline through a few points."""
    n = len(points)
    line, _ = smooth([points[-2], points[-1], *points, points[0], points[1]], [1] * (n + 4), 5)
    return line[10:-10]


def shaped(points: list[Point]) -> np.ndarray:
    return poly(SIZE, curve(points))


# Stone ---------------------------------------------------------------------------------------------

def block(a: Point, b: Point, wa: float, wb: float) -> np.ndarray:
    """One piece of an arm or leg."""
    mask = tube(SIZE, [a, b], [wa, wb])
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    d = math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2)
    return lined(mass(mask, mid, d / 2 + wa * 0.66, d / 2 + wa * 0.66, "temple_stone", (0.4, 0.84, 1.2)))


def fist(at: Point, turn: float, back: bool = False) -> list[np.ndarray]:
    go = lambda points: turned(points, at, turn)
    mask = shaped(go([(-8, -7), (0, -8.6), (8, -7), (9.6, 0), (8, 7), (0, 8), (-8, 7), (-9, 0)]))
    img = mass(mask, at, 12, 11, "temple_stone", (0.36, 0.8, 1.1))
    for x in (-3.4, 1, 5.4):  # the fingers are folded in
        crack(img, mask, go([(x, 0.6), (x, 7.4)]), "temple_stone")
    crack(img, mask, go([(-7, 0.4), (8.6, 0.4)]), "temple_stone")
    layers = [lined(img)]
    if not back:
        layers.append(lined(bulk(tube(SIZE, go([(-6.6, 1), (0, 2.6)]), [5.4, 5]), STONE, deep=1, lit=1, glint=False)))
    return layers


def palm(at: Point, turn: float, glow: int, big: float = 1, spread: float = 1) -> list[np.ndarray]:
    """An open hand that shows its inside: four fingers up, the thumb out, a small sun cut into it."""
    go = lambda points: turned(points, at, turn, big)
    layers = []
    warm = glow > 0
    for x, long, a in ((-8.4, 11, -13), (-2.9, 14, -4), (2.7, 13.4, 4), (8, 10.4, 13)):
        a *= spread
        tip = (x + steady.sin(math.radians(a)) * long, -7 - steady.cos(math.radians(a)) * long)
        finger = tube(SIZE, go([(x, -5), tip]), [6.2 * big, 5.4 * big])
        img = bulk(finger, STONE, deep=1 if big == 1 else 2, lit=1, glint=False)
        joint = tube(SIZE, go([(x + (tip[0] - x) * 0.55 - 2, -5 + (tip[1] + 5) * 0.55), (x + (tip[0] - x) * 0.55 + 2, -5 + (tip[1] + 5) * 0.55)]), [1, 1]) & finger
        pixel.paint(img, joint, STONE[1])
        layers.append(lined(img))
    layers.append(lined(bulk(tube(SIZE, go([(-7, 6), (-14, 0.6), (-16, -4.4)]), [8 * big, 6.4 * big, 5 * big]), STONE, deep=1, lit=1, glint=False)))
    mask = shaped(go([(-11, -6), (0, -8), (11, -6), (12, 2), (8.6, 10), (0, 12), (-8.6, 10), (-12, 2)]))
    img = mass(mask, at, 17 * big, 16 * big, "temple_stone", (0.3, 0.72, 1.3))
    x, y = at[0] - 4, at[1] - 4
    if warm:
        halo = ball(SIZE, at, (5.4 + glow * 0.8) * big) & mask
        pixel.paint(img, halo, palette.mix(STONE[3], AMBER[2], 0.55))
        pixel.paint(img, ball(SIZE, at, (4 + glow * 0.5) * big) & mask, AMBER[3])
        pixel.grid(img, round(x), round(y), SUN, {"x": AMBER[2] if glow < 3 else AMBER[1]})
        pixel.paint(img, ball(SIZE, at, (1 + glow * 0.55) * big) & mask, AMBER[4])
    else:
        carve(img, mask, SUN, x, y, "temple_stone")
    layers.append(lined(img))
    return layers


def hand(kind: str, at: Point, turn: float, glow: int, back: bool, big: float) -> list[np.ndarray]:
    if kind == "palm":
        return palm(at, turn, glow, big, 1.5)
    if kind == "loose":  # hangs down with half open fingers
        go = lambda points: turned(points, at, turn)
        layers = [lined(bulk(tube(SIZE, go([(x, 2), (x * 1.1, 9 - abs(x) * 0.2)]), [4.8, 4.2]), STONE, deep=1, lit=1, glint=False)) for x in (-5, 0, 5)]
        mask = shaped(go([(-7.4, -6), (0, -7), (7.4, -6), (8.4, 1), (6, 5.4), (0, 6), (-6, 5.4), (-8.4, 1)]))
        layers.append(lined(mass(mask, at, 11, 10, "temple_stone", (0.36, 0.8, 1.1))))
        layers.append(lined(bulk(tube(SIZE, go([(-6 if back else 6, -1), (-8.6 if back else 8.6, 5)]), [4.8, 4]), STONE, deep=1, lit=1, glint=False)))
        return layers
    return fist(at, turn, back)


def arm(shoulder: Point, elbow: Point, at: Point, kind: str, turn: float, glow: int, back: bool, big: float = 1) -> list[np.ndarray]:
    dx, dy = at[0] - elbow[0], at[1] - elbow[1]
    n = math.sqrt(dx * dx + dy * dy) or 1
    wrist = (at[0] - dx / n * 7, at[1] - dy / n * 7) if kind != "palm" else (at[0] - dx / n * 10, at[1] - dy / n * 10)
    layers = [block(shoulder, elbow, 16, 13), block(elbow, wrist, 13, 12)]
    joint = ball(SIZE, elbow, 6.4)
    img = mass(joint, elbow, 8, 8, "temple_stone", (0.4, 0.86, 1.2))
    pixel.paint(img, ball(SIZE, elbow, 2.2), STONE[1])
    layers.append(lined(img))
    # A painted cuff with a wave.
    cuff = tube(SIZE, [(wrist[0] - dx / n * 2.4, wrist[1] - dy / n * 2.4), (wrist[0] + dx / n * 1.4, wrist[1] + dy / n * 1.4)], [13.6, 13.6])
    side = poly(SIZE, [(wrist[0] - dx / n * 3 + s * dy / n * 9, wrist[1] - dy / n * 3 - s * dx / n * 9) for s in (-1, 1)] + [(wrist[0] + dx / n * 3 + s * dy / n * 9, wrist[1] + dy / n * 3 - s * dx / n * 9) for s in (1, -1)])
    layers.append(lined(bulk(cuff & side, PAINT, deep=2, lit=1, glint=False)))
    return layers + hand(kind, at, turn, glow, back, big)


def leg(hip: Point, foot: Point, back: bool) -> list[np.ndarray]:
    layers = [block(hip, (foot[0], foot[1] - 6), 21, 19)]
    x, y = foot
    shoe = shaped([(x - 11, y - 3), (x - 8, y - 9), (x + 2, y - 10), (x + 12, y - 7), (x + 15, y - 2), (x + 13, y), (x, y + 0.4), (x - 10, y)]) & (np.arange(H)[:, None] < GROUND)
    img = mass(shoe, (x, y - 2), 17, 11, "temple_stone", (0.4, 0.82, 1.1))
    for k in (4, 8.4):
        crack(img, shoe, [(x + k + 1, y - 6), (x + k + 2, y)], "temple_stone")
    return layers + [lined(img)]


def torso(p: Idol, at) -> list[np.ndarray]:
    mask = shaped([at(*q) for q in ((29, 62), (36, 50), (52, 45), (74, 45), (88, 51), (95, 64), (95, 80), (89, 94), (76, 100), (46, 100), (34, 94), (28, 79))])
    centre = at(60, 72)
    img = mass(mask, centre, 39, 33, "temple_stone")
    # The apron keeps some of its old paint.
    front = shaped([at(*q) for q in ((51, 57), (66, 55), (84, 57), (90, 70), (90, 86), (85, 95), (68, 98), (50, 95), (46, 84), (47, 68))]) & mask
    apron = mass(front, at(68, 74), 28, 30, "jungle_water", (0.3, 0.8, 9))
    worn = np.zeros_like(front)
    for x, y, r in ((52, 62, 3), (49, 90, 4), (87, 73, 3), (62, 95, 3), (84, 92, 3.4), (74, 57, 2.2)):
        worn |= ball(SIZE, at(x, y), r) | ball(SIZE, at(x + r, y + 1), r * 0.7)
    apron[~front | worn] = 0
    pixel.over(img, apron)
    hem = front & ~pixel.shift(front, 1, 1)
    pixel.paint(img, front & ~pixel.shift(front, -1, -1), STONE[0])
    pixel.paint(img, hem, STONE[4])
    x, y = at(68, 82)
    pale = [PAINT[0], STONE[4], STONE[4], STONE[4], STONE[4]]
    mark = np.zeros_like(front)
    for dy, row in enumerate(SPROUT.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch == "x":
                mark[min(round(y) - 6 + dy, H - 1), min(round(x) - 8 + dx, W - 1)] = True
    mark &= front
    pixel.paint(img, pixel.shift(mark, 1, 1) & front & ~mark, PAINT[0])
    pixel.paint(img, mark, pale[1])
    if p.cracks:
        for line in (((38, 52), (42, 60), (39, 66), (44, 74)), ((80, 98), (77, 90), (82, 84), (78, 78)), ((92, 66), (86, 69), (84, 64)))[: 1 + p.cracks]:
            crack(img, mask, [at(*q) for q in line], "temple_stone", 1.6)
        for line in (((42, 60), (48, 61), (50, 57)), ((39, 66), (33, 69)), ((77, 90), (70, 92)), ((82, 84), (88, 86)), ((44, 74), (42, 82))):
            crack(img, mask, [at(*q) for q in line], "temple_stone")
        chip = poly(SIZE, [at(*q) for q in ((31, 84), (39, 82), (41, 90), (36, 97), (30, 92))]) & mask
        pixel.paint(img, chip, STONE[1])
        pixel.paint(img, chip & ~pixel.shift(chip, 1, 1), STONE[0])
    moss_on(img, mask, [(*at(34, 53), 6), (*at(43, 48), 5), (*at(91, 56), 4.4)])
    return [lined(img)]


# Head and hat --------------------------------------------------------------------------------------

def head(p: Idol, on) -> list[np.ndarray]:
    layers = []
    jaw = [(50, 36), (50, 44), (53, 52), (60, 57), (69, 59.4), (79, 58), (86, 53), (90.6, 45), (91.6, 38)]
    mask = shaped([on(*q) for q in ((49, 40), (50, 28), (58, 20), (70, 18), (83, 21), (91, 31), (92, 42), (87, 53), (75, 59), (61, 57), (52, 51))])
    img = mass(mask, on(69, 39), 25, 23, "temple_stone", (0.34, 0.74, 1.08))
    for x, y in ((58, 47), (89, 46)):  # faded paint on its cheeks
        pixel.paint(img, ball(SIZE, on(x, y), 3.2) & mask, CHEEK)
    if p.cracks:
        crack(img, mask, [on(*q) for q in ((52, 27), (56, 32), (54, 38), (57, 42))], "temple_stone", 1.4)
        crack(img, mask, [on(*q) for q in ((56, 32), (61, 31))], "temple_stone")
    if p.hat is None or p.sit:  # under the hat: moss, and one sprout that has been waiting for light
        cap = shaped([on(*q) for q in ((47, 34), (50, 24), (60, 15), (72, 14), (86, 19), (93, 30), (84, 27), (76, 30), (66, 26), (57, 31))])
        layers.append(lined(img))
        img = tufts(cap, on(70, 34), 26, 22, "mossy", 5, 2)
        layers += [lined(flat(tube(SIZE, [on(70, 17), on(70, 9)], [1.6, 1.4]), FERN[2])), leaf(SIZE, on(70, 9), -28 + p.nod, 9, 6, "fern"), leaf(SIZE, on(70, 9), -152 + p.nod, 8, 5.4, "fern")]
    layers.append(lined(img))
    # Beard: moss that hangs from its jaw.
    beard = np.zeros((H, W), bool)
    for i, (x, y) in enumerate(jaw):
        long = (3, 3, 6, 7.4, 9, 7.6, 5.4, 3, 2)[i]
        a, b = on(x, y), on(x + 0.4, y)
        beard |= tube(SIZE, [a, (b[0], b[1] + long)], [8 if 0 < i < 8 else 5, 2.6])
    hair = tufts(beard, on(69, 54), 26, 17, "mossy", 4.4, 1)
    layers.append(lined(hair))
    ink = {"D": STONE[0], "L": STONE[4], "M": STONE[3], "S": STONE[2], "K": "#2a1c2a"} | (dict(zip("UVW", (AMBER[1], AMBER[2], AMBER[4]))) if p.eye in ("warm", "calm") else dict(zip("UVW", ILL[2:])))
    for rows, (x, y) in zip(EYES[p.eye], (on(58.6, 37), on(80, 37))):
        layers.append(stamp(SIZE, rows, ink, x, y - 1, line=False))
    layers.append(stamp(SIZE, NOSE, ink, *on(70, 42), line=False))
    layers.append(stamp(SIZE, MOUTHS[p.mouth], ink, *on(66, 50), line=False))
    for (x0, x1), way in (((57, 67.4), 1), ((80, 89), -1)):  # mossy brows say the most about its mood
        y = 34.4
        lift = 2.4 * p.brow * way
        ends = [on(x0, y + lift), on((x0 + x1) / 2, y - 1.6), on(x1, y - lift)]
        layers.append(lined(bulk(tube(SIZE, ends, [3.4, 4.6, 3.4]), MOSS, deep=1, lit=1, glint=False)))
    return layers


def sunhat(centre: Point, tilt: float, rx: float = 41, ry: float = 10.4, bloom: str = "") -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Leaves as long as an arm, laid in a ring around a woven crown. Returns what is behind the head and what is before it."""
    c, s = steady.cos(math.radians(tilt)), steady.sin(math.radians(tilt))

    def at(a: float, r: float, up: float = 0) -> Point:
        x, y = steady.cos(math.radians(a)) * rx * r, steady.sin(math.radians(a)) * ry * r - up + 2.6 * r * r
        return centre[0] + x * c - y * s, centre[1] + x * s + y * c

    def petal(a: float, k: int) -> np.ndarray:
        long = 1 + (k * 5 % 4) * 0.04
        side = lambda w: [(w * 0.4, 0.3), (w, 0.6), (w * 0.92, 0.8), (w * 0.5, 0.94)]
        left = [at(a - w, r) for w, r in side(21)]
        right = [at(a + w, r) for w, r in side(21)]
        tip = at(a, long)
        mask = poly(SIZE, [*left, tip, *right[::-1]])
        light = -0.6 * steady.cos(math.radians(a)) - 0.4 * steady.sin(math.radians(a))
        tone = 3 if light > 0.1 else 2
        img = flat(mask, HAT[tone])
        up = poly(SIZE, [at(a, 0.3), *(left if steady.cos(math.radians(a)) > 0 else right), tip]) & mask  # the half that lies higher
        pixel.paint(img, mask & ~up, HAT[tone - 1])
        rib = tube(SIZE, [at(a, 0.3), at(a, long * 0.95)], [1, 1]) & mask
        pixel.paint(img, rib, HAT[tone + 1])
        return lined(img)

    back, front = [], []
    turns = [k * 27.7 + 8 for k in range(13)]
    order = sorted(turns, key=lambda a: steady.sin(math.radians(a)))
    under = poly(SIZE, [at(a, 0.8) for a in range(0, 360, 20)])
    back.append(lined(flat(under, HAT[0])))
    for a in order:
        (front if steady.sin(math.radians(a)) > 0.05 else back).append(petal(a, turns.index(a)))
    crown = shaped([at(180, 0.45), at(188, 0.43, 6), at(225, 0.36, 10), at(270, 0.2, 11.6), at(315, 0.36, 10), at(352, 0.43, 6), at(0, 0.45), at(45, 0.5), at(90, 0.54), at(135, 0.5)])
    img = mass(crown, at(270, 0.1, 5), rx * 0.48, 14, "sunhat", (0.34, 0.76, 1.1))
    for k in (-3, -1.6, 0, 1.6, 3):  # woven leaves run up to the top
        line = tube(SIZE, smooth([at(90, 0.45, 2), at(90 - k * 26, 0.43, 6), at(270, 0.12, 12)], [1, 1, 1])[0], [1] * 13) & crown
        pixel.paint(img, line, HAT[1])
    stalk = at(270, 0.2, 11)
    front += [leaf(SIZE, stalk, -32 + tilt, 7, 4.4, "fern"), leaf(SIZE, stalk, -146 + tilt, 6, 4, "fern")]
    front.append(lined(img))
    band = [at(180, 0.47, 1), at(135, 0.52, 1), at(90, 0.55, 1), at(45, 0.52, 1), at(0, 0.47, 1)]
    front.append(strand(SIZE, band, [3, 3.6, 3.8, 3.6, 3], "root_bark", "twist"))
    x, y = at(128, 0.55, 2)
    blossom = pixel.new(*SIZE)
    flower(blossom, x, y, bloom or "bud")
    front.append(blossom)
    return back, front


# What has grown over it ----------------------------------------------------------------------------

def base_roots(p: Idol) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Roots that stand out of the ground around its feet, behind and before it."""
    ill = 0.62
    if p.roots == "bound":
        t = p.pull
        back = [strand(SIZE, [(80, 92), (101, 98 - t), (120, 109)], [9, 8, 3.4], "root_bark", ill=ill),
                strand(SIZE, [(38, 90), (18, 96 - t), (5, 109)], [9, 8, 3.4], "root_bark", ill=ill)]
        front = [strand(SIZE, [(44, 92), (31, 99 - t), (24, 104), (12, 109.4)], [11, 11, 8, 3], "root_bark", ill=0.8),
                 strand(SIZE, [(82, 93), (92, 100 - t), (100, 105), (112, 109.4)], [11, 11, 8, 3], "root_bark", ill=0.8),
                 strand(SIZE, [(62, 91), (56, 101), (45, 106), (38, 109.6)], [10, 11, 8, 4], "root_bark", ill=0.9, offset=5),
                 strand(SIZE, [(66, 91), (74, 101), (82, 106), (88, 109.6)], [9, 10, 8, 4], "root_bark", ill=0.9, offset=9)]
        return back, front
    if p.roots == "stubs":  # torn off, but they still hold its feet
        back = [strand(SIZE, [(98, 109.4), (106, 102), (115, 100), (120, 93)], [8, 6, 4, 2], "root_bark", ill=0.5),
                strand(SIZE, [(24, 109.4), (15, 103), (8, 101), (4, 94)], [8, 6, 4, 2], "root_bark", ill=0.5)]
        front = [strand(SIZE, [(27, 110), (36, 106), (46, 103), (56, 106), (64, 109.6)], [6, 5, 5, 5, 2], "root_bark", ill=0.8),
                 strand(SIZE, [(103, 110), (95, 106), (84, 104), (74, 107)], [6, 5, 4.6, 2], "root_bark", ill=0.76),
                 strand(SIZE, [(20, 110), (28, 103), (31, 97), (26, 92)], [5, 5, 4, 1.8], "root_bark", ill=0.6)]
        return back, front
    if p.roots == "letgo":
        back = [strand(SIZE, [(98, 109.4), (110, 98), (106, 86), (114, 78)], [8, 7, 5, 2], "root_bark", ill=0.6),
                strand(SIZE, [(24, 109.4), (12, 98), (16, 84), (8, 76)], [8, 7, 5, 2], "root_bark", ill=0.6)]
        front = [strand(SIZE, [(20, 109), (32, 105), (42, 108.4), (52, 106)], [7, 7, 6, 3], "root_bark", ill=0.7),
                 strand(SIZE, [(108, 109), (97, 105), (86, 108.4), (78, 106)], [7, 7, 6, 3], "root_bark", ill=0.7)]
        return back, front
    back = [strand(SIZE, [(12, 109), (20, 103), (32, 101)], [6, 7, 7], "root_bark"), strand(SIZE, [(122, 109), (116, 102), (104, 99)], [5, 6, 6], "root_bark")]
    front = [strand(SIZE, [(4, 108), (14, 105), (24, 108), (36, 106), (46, 109)], [3, 6, 7, 6, 3], "root_bark"),
             strand(SIZE, [(124, 108.6), (114, 106), (105, 109)], [3, 5, 4], "root_bark")]
    return back, front


def bindings(p: Idol, at) -> list[np.ndarray]:
    """Roots that run around its body, each a little tighter when they pull."""
    t = p.pull
    go = lambda points: [at(x, y) for x, y in points]
    return [strand(SIZE, go([(27, 93), (40, 88 - t), (64, 91), (86, 84 - t), (98, 72)]), [9, 9, 8, 7, 3], "root_bark", ill=0.8, offset=3, tuck=(6, 0)),
            strand(SIZE, go([(99, 92), (86, 78 + t), (62, 70), (40, 74 + t), (24, 66), (26, 54)]), [9, 9, 8, 7, 5, 2], "root_bark", ill=0.76, offset=11, tuck=(6, 0)),
            strand(SIZE, go([(23, 79), (40, 63 - t), (62, 62), (84, 66 - t), (100, 60), (101, 50)]), [7, 8, 7, 6, 4, 2], "root_bark", ill=0.7, offset=7, tuck=(6, 0))]


def strings(p: Idol, at, on) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Thin roots that climb up its back and hold its head like the strings of a puppet."""
    t = p.pull
    back = [strand(SIZE, [at(34, 60), at(37, 44), on(40, 27), on(33, 13 - t), on(40, 5 - t)], [8, 7, 5, 4, 2], "root_bark", ill=0.5),
            strand(SIZE, [at(92, 60), at(101, 46), on(104, 32), on(111, 22 - t), on(106, 14 - t)], [6, 6, 5, 3.6, 2], "root_bark", ill=0.5)]
    front = [strand(SIZE, [at(38, 56), on(44, 48), on(50, 41), on(56.6, 44)], [7, 6, 5, 2], "root_bark", ill=0.56)]
    return back, front


def wrapping(p: Idol, at) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Green vines as thick as its arms, wound around it from the ground up to its beard. Their buds glow."""
    fat = p.vines
    go = lambda points: [at(x, y) for x, y in points]
    back = [leaf(SIZE, at(x, y), a, long, 10, r) for x, y, a, long, r in ((25, 62, -146, 17, "fern"), (24, 84, 172, 16, "vine_thick"), (99, 64, -36, 17, "vine_thick"), (100, 86, 8, 16, "fern"), (33, 50, -114, 16, "vine_thick"), (94, 51, -60, 15, "fern"))]
    back += [strand(SIZE, go([(30, 70), (20, 58), (22, 42), (30, 36), (33, 43)]), [8, 7, 5, 3.6, 2], "vine_thick", "twist"),
             strand(SIZE, go([(96, 70), (106, 60), (107, 46), (100, 41), (98, 47)]), [8, 7, 5, 3.4, 2], "vine_thick", "twist")]
    front = []
    # Those that fall to the right lie below, those that climb lie above.
    for k, (row, w) in enumerate(((((23, 72), (44, 88), (70, 99), (98, 104)), 9), (((30, 54), (52, 72), (78, 84), (101, 86)), 9.4), (((25, 101), (48, 100), (74, 90), (102, 70)), 12.6), (((21, 86), (44, 82), (70, 70), (97, 54)), 12), (((22, 107), (48, 108), (78, 104), (108, 106)), 10))):
        w *= fat
        front.append(strand(SIZE, go(row), [w * 0.84, w, w, w * 0.84], "vine_thick", "twist", offset=k * 5, tuck=(5, 7)))
    for x, y, a, long in ((36, 66, 100, 11), (56, 90, 60, 12), (84, 66, 96, 11), (90, 92, 30, 12), (68, 101, 130, 11), (31, 92, 150, 11), (74, 76, 30, 11)):
        front.append(leaf(SIZE, at(x, y), a, long, 7.4, "fern"))
    for x, y in ((46, 80), (88, 76), (58, 100), (33, 100)):
        c = at(x, y)
        r = 2.2 + fat * 1.4
        img = flat(ball(SIZE, c, r), RAMP["moss"][2])
        pixel.paint(img, ball(SIZE, (c[0] - 0.6, c[1] - 0.6), r - 1.2), RAMP["moss"][3])
        pixel.paint(img, ball(SIZE, (c[0] - 0.9, c[1] - 0.9), r - 2.4), RAMP["moss"][4])
        front.append(lined(img))
    return back, front


def draw(p: Idol) -> np.ndarray:
    drop = 11 if p.sit else 0

    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - HIP[0], y - HIP[1])], HIP, p.lean)
        return qx + p.move[0] - (13 if p.sit else 0), qy + p.move[1] + drop

    def on(x: float, y: float) -> Point:
        root = at(*NECK)
        (qx, qy), = turned([(x - NECK[0], y - NECK[1])], root, p.lean * 0.5 + p.nod)
        return qx + p.head[0], qy + p.head[1] + 2

    layers: list[np.ndarray] = []
    hat = None
    if p.hat is not None and not p.sit:
        cx, cy = on(69, 20)
        hat = sunhat((cx + p.hat[0], cy + p.hat[1]), p.lean * 0.5 + p.nod + p.hat[2], bloom=p.flowers)
    roots_back, roots_front = base_roots(p)
    held_back, held_front = strings(p, at, on) if p.roots == "bound" else ([], [])
    vines_back, vines_front = wrapping(p, at) if p.vines else ([], [])
    layers += roots_back + held_back + vines_back
    if hat:
        layers += hat[0]
    far_shoulder, near_shoulder = at(88, 60), at(36, 61)
    if p.sit:
        layers += seat_leg((66, 97), (104, 99), True)
    else:
        layers += leg(at(77, 94), (80, GROUND - 1.4), True)
    bound = p.roots == "bound" or p.vines
    place = (lambda q: at(*q)) if bound else (lambda q: (q[0] + p.move[0], q[1] + p.move[1]))
    layers += arm(far_shoulder, place(p.far[0]), place(p.far[1]), p.far[2], p.turn[1], p.glow if p.far[2] == "palm" else 0, True) if not p.front or p.far[2] != "palm" else []
    layers += torso(p, at)
    if p.sit:
        layers += seat_leg((38, 101), (86, 104), False)
        if p.hat is not None:
            lap = sunhat((68 + p.hat[0], 93 + p.hat[1]), p.hat[2], 29, 9, p.flowers)
            layers += lap[0] + lap[1]
            layers += hand(p.far[2], place(p.far[1]), p.turn[1], 0, True, 1)
    else:
        layers += leg(at(45, 95), (45, GROUND - 0.6), False)
    near = arm(near_shoulder, place(p.near[0]), place(p.near[1]), p.near[2], p.turn[0], p.glow if p.near[2] == "palm" else 0, False)
    if not p.front:
        layers += near
    if p.roots == "bound":
        layers += bindings(p, at)
    layers += roots_front
    layers += vines_front
    layers += head(p, on)
    if hat:
        layers += hat[1]
    layers += held_front
    if p.front:
        layers += near
    if p.far[2] == "palm" and p.front:
        layers += arm(far_shoulder, place(p.far[0]), place(p.far[1]), "palm", p.turn[1], p.glow, True, p.big)
    if p.lash:
        layers.append(strand(SIZE, list(p.lash), [13, 11, 9, 7, 3][-len(p.lash):], "vine_thick", "twist"))
        tip, before = p.lash[-1], p.lash[-2]
        a = math.degrees(steady.arctan2(tip[1] - before[1], tip[0] - before[0]))
        layers += [leaf(SIZE, tip, round(a) + d, 10, 6, "fern") for d in (-34, 34)]
    out = pixel.stack(layers, LINE)
    extras(out, p, at, on)
    return out


def seat_leg(hip: Point, foot: Point, back: bool) -> list[np.ndarray]:
    """Stretched out in front of it, with the sole to be seen."""
    layers = [block(hip, foot, 19, 17)]
    x, y = foot[0] + 8, foot[1] - 3
    sole = shaped([(x - 6, y - 9), (x + 1, y - 11.6), (x + 7, y - 8), (x + 8, y + 2), (x + 5, y + 8.4), (x - 4, y + 8.4), (x - 7, y + 2)]) & (np.arange(H)[:, None] < GROUND)
    img = mass(sole, (x, y), 12, 14, "temple_stone", (0.3, 0.7, 1.1))
    carve(img, sole, "..xxx..\n.x...x.\n.x.x.x.\n.x..xx.\n..x....", x - 3, y - 4, "temple_stone")
    return layers + [lined(img)]


def extras(out: np.ndarray, p: Idol, at, on) -> None:
    if p.trail:
        n = len(p.trail)
        mask = tube(SIZE, *smooth(list(p.trail), [1 + 8 * (i / (n - 1)) for i in range(n)]))
        free = mask & (out[..., 3] == 0)
        pixel.paint(out, free, RAMP["cream"][3])
        pixel.paint(out, free & ~pixel.shift(mask, 1, 2), RAMP["temple_stone"][3])
    if p.spikes:
        spikes(out, p.spikes)
    if p.burst:
        burst(out, p.burst, 14, GROUND)
    yy, xx = np.mgrid[0:H, 0:W]
    for x, y, size in p.motes:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if size else ():
            pixel.put(out, round(x) + dx, round(y) + dy, AMBER[3] if size > 1 else AMBER[2])
        pixel.put(out, round(x), round(y), AMBER[4] if size else AMBER[3])
    if p.rays:  # light leaves the palm in short rays
        c = p.far[1]
        c = (c[0] + p.move[0], c[1] + p.move[1])
        for i in range(12):
            a = i * 30 + 15
            r0, r1 = 23 + (i % 2) * 2, 25.6 + p.glow * 1.6 + (i % 2) * 2
            ray = tube(SIZE, [polar(c, a, r0), polar(c, a, r1)], [1.4, 1]) & (out[..., 3] == 0)
            pixel.paint(out, ray, AMBER[3] if i % 2 else AMBER[2])
    for r in p.ring:  # a push of warm air in front of the hand
        c = (p.far[1][0] + p.move[0] - 26, p.far[1][1] + p.move[1])
        arc = ball(SIZE, c, r) & ~ball(SIZE, (c[0] - 2.4, c[1]), r - 0.8) & (np.abs(yy - c[1]) < r * 0.74) & (xx > c[0])
        arc &= out[..., 3] == 0
        pixel.paint(out, pixel.grow(arc) & (out[..., 3] == 0) & ~arc, AMBER[2])
        pixel.paint(out, arc, AMBER[4])
    for x, y, a in p.chips:
        mask = poly(SIZE, turned([(-3, -1.6), (1, -3), (3.4, 0), (1, 2.6), (-2.6, 2)], (x, y), a))
        pixel.over(out, pixel.outline(bulk(mask, STONE, deep=1, lit=1, glint=False), LINE))
    for x, y, a in p.leaves:
        pixel.over(out, pixel.stack([leaf(SIZE, (x, y), a, 7, 4.6, "sunhat" if int(a) % 2 else "fern")], LINE))
    sparks(out, p.sparks, "root_ill")
    if p.flowers and p.sit:
        look = {"bud": ("half", "bud", "bud"), "open": ("big", "open", "small")}[p.flowers]
        for x, y, size, ramp in ((14, 101, 0, "orchid"), (34, 104, 1, "dawn_pink"), (24, 107, 2, "amber_glow"), (4, 105, 2, "orchid"), (115, 104, 0, "dawn_pink"), (124, 107, 2, "orchid"), (31, 57, 1, "orchid"), (38, 63, 2, "dawn_pink"), (79, 63, 1, "amber_glow"), (61, 107, 1, "amber_glow")):
            flower(out, x, y, look[size], ramp, "hearth" if ramp == "amber_glow" else "amber_glow")


def spikes(out: np.ndarray, high: float) -> None:
    """Roots that shoot out of the ground in front of it."""
    layers = []
    for x, tall, bend in ((94, 20, -3), (104, 30, 4), (114, 38, -2), (122, 24, 3)):
        t = tall * high
        layers.append(strand(SIZE, [(x - bend, GROUND + 2), (x + bend, GROUND - t * 0.5), (x + bend * 2, GROUND - t)], [8, 6, 1.6], "root_bark", ill=0.5))
    pixel.over(out, pixel.stack(layers, LINE))


# Poses ---------------------------------------------------------------------------------------------

def ending(first: Idol) -> list[Idol]:
    """The same in every look: the roots let go, it sits down, the hat falls into its lap and flowers open."""
    away = Idol(move=(-2, 1), lean=-7, head=(-1, 0), nod=-5, hat=(-3, -3, -17), eye="shut", brow=1, mouth="open", near=((23, 74), (17, 90), "loose"), far=((104, 72), (112, 86), "loose"), turn=(14, -14),
                roots="letgo", cracks=1, leaves=((26, 20, 31), (110, 18, 200), (20, 48, 101), (116, 52, 330)), sparks=((8, 70), (118, 70), (104, 26)))
    seat = Idol(sit=True, nod=5, head=(0, 1), eye="calm", brow=0.3, mouth="smile", near=((16, 88), (34, 97), "loose"), far=((93, 82), (87, 85), "loose"), turn=(-60, 34), hat=(0, 0, -5), roots="fallen", cracks=1, flowers="bud")
    return [first, away, seat, replace(seat, nod=2, head=(0, 0), eye="warm", flowers="open")]


def poses() -> list[list[Idol]]:
    rows = []
    # 1. With its arms of roots beside it.
    a = Idol()
    rows.append([a, replace(a, head=(0, 1), hat=(0, 0.4, 0), pull=0.8), replace(a, head=(1, 1), nod=2, pull=1.6), replace(a, head=(0, 0), nod=1, pull=0.8)])
    rows.append([replace(a, lean=-7, move=(-2, -2), nod=-6, eye="flare", brow=-0.4, mouth="grit", pull=3),
                 replace(a, lean=5, move=(1, 2), nod=5, eye="flare", brow=-1, mouth="open", hat=(0, -4, 3), pull=-1, spikes=0.5, burst=(106, 108)),
                 replace(a, lean=7, move=(2, 2), nod=6, eye="flare", brow=-1, mouth="open", hat=(0, -1, 2), pull=-1, spikes=1),
                 replace(a, lean=3, move=(1, 1), nod=3, eye="ill", mouth="grit", spikes=0.45)])
    rows.append([replace(a, lean=-9, move=(-4, 0), nod=-7, eye="shut", brow=1.4, mouth="open", hat=(-1, -2, -6), pull=2, chips=((103, 44, 20), (110, 60, 70), (100, 28, 130)), sparks=((106, 74),)),
                 replace(a, lean=-4, move=(-2, 0), nod=-3, eye="shut", brow=1.4, mouth="grit", pull=1, chips=((108, 78, 50),))])
    rows.append(ending(replace(a, lean=-8, move=(-3, 0), nod=-6, eye="flare", brow=1.6, mouth="open", hat=(0, -2, -5), pull=2, sparks=((100, 40), (22, 40), (104, 72)))))
    # 2. Wrapped in green vines.
    b = Idol(vines=1, eye="calm", brow=0.2, mouth="smile", roots="stubs", cracks=1)
    b = replace(b, eye="ill", brow=0.8, mouth="worried")
    rows.append([b, replace(b, vines=1.05, head=(0, 0.4)), replace(b, vines=1.1, head=(0, -0.4), nod=1), replace(b, vines=1.05)])
    rows.append([replace(b, lean=-6, move=(-1, 0), nod=-4, eye="flare", brow=-0.6, mouth="grit", lash=((30, 66), (18, 46), (20, 22), (36, 12))),
                 replace(b, lean=2, move=(1, 0), nod=2, eye="flare", brow=-1, mouth="open", lash=((34, 60), (40, 26), (66, 6), (98, 10), (116, 26))),
                 replace(b, lean=6, move=(2, 1), nod=5, eye="flare", brow=-1, mouth="open", lash=((52, 74), (80, 62), (104, 72), (114, 90), (120, 105)), burst=(114, 109)),
                 replace(b, lean=2, move=(1, 0), nod=2, mouth="grit", lash=((52, 80), (78, 78), (98, 90), (108, 84), (105, 76)))])
    rows.append([replace(b, lean=-8, move=(-4, 0), nod=-7, eye="shut", brow=1.4, mouth="open", hat=(-1, -2, -6), vines=1.08, leaves=((104, 40, 330), (112, 62, 21), (100, 82, 50), (14, 48, 201), (108, 24, 290))),
                 replace(b, lean=-4, move=(-2, 0), nod=-3, eye="shut", brow=1.4, mouth="grit", vines=0.96, leaves=((110, 74, 41), (106, 52, 350)))])
    rows.append(ending(replace(b, lean=-8, move=(-3, 0), nod=-6, eye="flare", brow=1.6, mouth="open", vines=0.86, hat=(0, -2, -5), leaves=((104, 34, 331), (112, 56, 20), (102, 78, 51), (14, 44, 200)))))
    # 3. Cracked and bare.
    c = Idol(roots="stubs", cracks=2, near=((22, 78), (31, 93), "fist"), far=((103, 72), (111, 83), "fist"), turn=(8, -10), brow=0.8)
    rows.append([c, replace(c, head=(0, 1), near=((22, 78.6), (31, 94), "fist"), far=((103, 73), (111, 84), "fist")), replace(c, move=(0, 1), head=(1, 1), nod=2, near=((22, 78), (31, 93), "fist"), far=((103, 72), (111, 83), "fist")),
                 replace(c, head=(0, 1), nod=1, near=((22, 78.6), (31, 94), "fist"), far=((103, 73), (111, 84), "fist"))])
    rows.append([replace(c, lean=-9, move=(-3, 0), nod=-5, eye="flare", brow=-1, mouth="grit", near=((15, 44), (20, 21), "fist"), turn=(170, -30), far=((108, 66), (114, 54), "fist"), front=True),
                 replace(c, lean=3, move=(2, 0), nod=2, eye="flare", brow=-1, mouth="open", near=((38, 34), (62, 13), "fist"), turn=(200, 0), far=((104, 74), (108, 86), "fist"), front=True, trail=((14, 30), (24, 12), (40, 5), (56, 6))),
                 replace(c, lean=14, move=(0, 2), nod=8, eye="flare", brow=-1, mouth="open", hat=(1, -3, 2), near=((78, 76), (105, 97), "fist"), turn=(-20, 0), far=((112, 74), (114, 84), "fist"), front=True, burst=(108, 109), trail=((72, 12), (96, 22), (112, 46), (116, 76))),
                 replace(c, lean=8, move=(3, 1), nod=4, mouth="grit", near=((64, 82), (90, 94), "fist"), turn=(-10, 0), far=((108, 74), (113, 85), "fist"), front=True)])
    rows.append([replace(c, lean=-10, move=(-4, 0), nod=-8, eye="shut", brow=1.4, mouth="open", hat=(-1, -2, -6), near=((14, 72), (9, 88), "fist"), far=((104, 62), (116, 70), "fist"), chips=((104, 40, 20), (112, 54, 70), (98, 24, 130), (120, 90, 10))),
                 replace(c, lean=-5, move=(-2, 0), nod=-3, eye="shut", brow=1.4, mouth="grit", near=((18, 76), (22, 92), "fist"), chips=((106, 58, 50), (118, 98, 10)))])
    rows.append(ending(replace(c, lean=-9, move=(-3, 0), nod=-7, eye="flare", brow=1.6, mouth="open", hat=(0, -2, -5), near=((15, 72), (11, 88), "fist"), far=((106, 64), (117, 72), "fist"), sparks=((104, 38), (14, 40), (108, 94)))))
    # 4. One open palm raised. It stands straight and waits.
    d = Idol(roots="stubs", cracks=2, move=(-9, 0), eye="calm", brow=0, mouth="smile", near=((23, 78), (30, 94), "loose"), turn=(0, 4), far=((112, 77), (121, 47), "palm"), glow=2, front=True, motes=((103, 18, 1), (125, 24, 0), (121, 72, 1)))
    rows.append([d, replace(d, glow=3, head=(0, 0.5), motes=((104, 13, 1), (124, 18, 1), (122, 67, 0))), replace(d, glow=4, head=(0, 1), motes=((104, 8, 0), (124, 13, 2), (99, 68, 1), (123, 63, 1))),
                 replace(d, glow=3, head=(0, 0.5), motes=((102, 22, 1), (125, 9, 1), (99, 63, 1)))])
    rows.append([replace(d, lean=-9, move=(-6, 0), nod=-3, eye="warm", brow=-0.6, mouth="grit", near=((16, 78), (22, 94), "fist"), far=((98, 80), (100, 58), "palm"), turn=(0, -4), glow=4, rays=True, motes=()),
                 replace(d, lean=15, move=(4, 1), nod=0, eye="warm", brow=-1, mouth="open", hat=(-2, -3, -4), near=((20, 64), (8, 76), "fist"), turn=(30, 8), far=((98, 66), (99, 58), "palm"), big=1.36, glow=4, ring=(41, 48), motes=(), leaves=((122, 20, 311), (124, 98, 40))),
                 replace(d, lean=17, move=(5, 1), nod=0, eye="warm", brow=-1, mouth="open", hat=(-3, -5, -7), near=((19, 63), (6, 73), "fist"), turn=(30, 10), far=((99, 66), (101, 57), "palm"), big=1.44, glow=4, ring=(46,), motes=((122, 18, 1), (125, 90, 1))),
                 replace(d, lean=6, move=(2, 0), eye="warm", brow=-0.2, near=((22, 74), (22, 90), "loose"), far=((102, 72), (106, 53), "palm"), big=1.1, glow=1, motes=((124, 24, 0), (122, 84, 0)))])
    rows.append([replace(d, lean=-8, move=(-10, 0), nod=-5, eye="shut", brow=1.2, mouth="grit", hat=(-1, -2, -5), near=((18, 76), (18, 92), "loose"), far=((110, 74), (118, 46), "palm"), turn=(8, -8), glow=1, motes=(), chips=((120, 14, 20), (118, 84, 70))),
                 replace(d, lean=-4, move=(-9, 0), nod=-2, eye="shut", brow=1, near=((21, 77), (25, 93), "loose"), far=((111, 76), (120, 47), "palm"), glow=2, motes=())])
    rows.append(ending(replace(d, lean=-8, move=(-9, 0), nod=-6, eye="warm", brow=1.4, mouth="open", hat=(0, -2, -5), near=((18, 74), (18, 90), "loose"), far=((108, 72), (117, 46), "palm"), turn=(8, -6), glow=1, motes=(), sparks=((16, 40),))))
    # 5. Bowed.
    e = Idol(roots="stubs", cracks=2, lean=15, move=(-7, 5), head=(1, 9), nod=17, hat=(5, 5, 9), eye="tired", brow=1, mouth="worried", near=((44, 88), (60, 101), "loose"), far=((108, 86), (110, 100), "loose"), turn=(-6, 4), leaves=((121, 82, 160),))
    low = replace(e, move=(-7, 6), head=(1, 10), leaves=((121, 97, 171),))
    rows.append([e, replace(low, move=(-7, 5.6), head=(1, 9.6), leaves=((117, 90, 201),)), low, replace(low, move=(-7, 5.6), head=(1, 9.6), leaves=((116, 105, 190),))])
    rows.append([replace(e, lean=8, move=(-8, 3), head=(0, 5), nod=8, hat=(3, 2, 4), eye="ill", mouth="grit", near=((26, 86), (30, 100), "fist")),
                 replace(e, lean=16, move=(-3, 3), head=(1, 5), nod=10, hat=(3, 2, 6), eye="ill", mouth="open", near=((62, 76), (92, 74), "loose"), turn=(-80, 4), front=True, trail=((40, 100), (62, 92), (80, 82))),
                 replace(e, lean=17, move=(-6, 4), head=(1, 7), nod=13, hat=(4, 4, 8), mouth="open", near=((70, 80), (100, 90), "loose"), turn=(-50, 4), front=True),
                 replace(e, leaves=((121, 82, 160),))])
    rows.append([replace(e, lean=4, move=(-9, 4), head=(-1, 6), nod=4, hat=(2, -1, 0), eye="shut", brow=1.4, mouth="open", near=((20, 86), (18, 101), "loose"), far=((104, 84), (112, 96), "loose"), chips=((104, 44, 20), (112, 60, 70), (94, 26, 130), (120, 84, 10))),
                 replace(e, lean=10, move=(-8, 5), head=(0, 8), nod=10, hat=(3, 2, 4), eye="shut", brow=1.4, mouth="grit", near=((34, 88), (42, 101), "loose"), chips=((116, 74, 50),))])
    rows.append(ending(replace(e, lean=4, move=(-7, 4), head=(-1, 6), nod=2, hat=(2, -2, 0), eye="flare", brow=1.6, mouth="open", near=((20, 86), (20, 101), "loose"), sparks=((106, 40), (12, 60)))))
    return rows


def main() -> None:
    drawn: dict[str, np.ndarray] = {}
    rows = []
    for row in poses():
        for p in row:
            if repr(p) not in drawn:
                drawn[repr(p)] = draw(p)
        rows.append([drawn[repr(p)] for p in row])
    pixel.save(pixel.sheet(rows, 4), "enemies/boss_rootbound_idol.png")
    (pixel.ASSETS / "enemies/boss_rootbound_idol.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
