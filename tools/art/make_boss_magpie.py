"""The Magpie of Brass Quay: a clockwork bird the size of a cart, sent out to collect Tidewright metal.

It keeps what it has stolen in a cage in its belly, where everybody can see it. In battle it sits on the
awnings of the market and dives. Rows: idle, attack (the dive), hurt, defeat: its spring runs down, the
cage falls open and it sits in its own loot. On the map it stands, and flees with the compass in its beak.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import RAMP, LINE, ball, blade, bolts, bulk, flat, gear, key, lens, lined, poly, polar, puff, sparks, spring, stamp, tube, turned
from rig import Point

W, H = 152, 108
SIZE = (W, H)
INK, SHEEN, ENAMEL, BRASS, STEEL = (RAMP[n] for n in ("magpie_ink", "magpie_sheen", "enamel", "brass", "steel"))
RED = [*RAMP["red"], "#ffe0c4"]
OFF = [RAMP["iron"][0], RAMP["iron"][0], RAMP["iron"][1], RAMP["iron"][2], RAMP["iron"][3]]
GROUND = H - 2
LEFT, TOP = 10, 4  # the poses below are written for a frame of 136x104

COMPASS = """
..bBb..
.bWWwb.
BWWrWwb
BWWkWwb
bWkWWwb
.bwwwb.
..bbb..
"""
COMPASS_INK = {"b": BRASS[2], "B": BRASS[4], "W": "#fffaf0", "w": RAMP["cream"][2], "r": RAMP["red"][2], "k": RAMP["slate"][0]}
COIN = ".Tt.\nTttS\nTttS\n.SS."
COIN_INK = {"T": BRASS[4], "t": BRASS[3], "S": BRASS[1]}
SPOON = "...tT\n...tt\n..s..\n.s...\ns...."
SPOON_INK = {"T": STEEL[3], "t": STEEL[2], "s": STEEL[1]}


@dataclass
class Magpie:
    move: Point = (0, 0)
    tilt: float = 0  # how far the body leans, nose down
    head: Point = (0, 0)  # moved from its place on the neck
    look: float = 0  # how far the beak points down
    beak: float = 0  # how wide it stands open
    eye: str = "on"  # on, shut, dim or off
    wing: tuple[float, float, float] | None = None  # angle, spread and length of the near wing; folded without
    far: tuple[float, float, float] | None = None
    tail: tuple[float, float] = (190, 9)
    legs: str = "stand"  # stand, crouch, tuck, reach or sit
    turn: float = 0  # the key
    cage: str = "shut"  # shut, open or empty
    neck: bool = False  # its neck has come apart and shows the spring
    loot: tuple[tuple[float, float, str], ...] = ()  # what has fallen out
    feathers: tuple[tuple[float, float, float, str], ...] = ()  # loose ones: x, y, angle and ramp
    lines: tuple[tuple[Point, Point], ...] = ()
    sparks: tuple[Point, ...] = ()
    steam: tuple[tuple[float, float, float], ...] = ()


def wing(root: Point, angle: float, spread: float, long: float, far: bool) -> list[np.ndarray]:
    """An open wing: a fan of eight tin feathers, white with dark tips, under a row of short bright ones."""
    layers = []
    count = min(max(round(abs(math.radians(spread)) * long / 6.5), 3), 8)
    for i in range(count):  # the long ones, from the trailing edge to the leading one
        t = i / (count - 1)
        a = angle + spread * (1 - t)
        n = long * (0.62 + 0.38 * steady.power(t, 0.7))
        white = blade(SIZE, root, a, n, 9.5, "enamel" if not far else "magpie_ink", tip=0.3)
        if not far:
            dark = blade(SIZE, root, a, n, 9.5, "magpie_ink", tip=0.3)
            yy, xx = np.mgrid[0:H, 0:W]
            outer = steady.hypot(xx - root[0], yy - root[1]) > n * 0.74
            white[outer] = dark[outer]
        layers.append(white)
    short = max(count // 2, 2)
    for i in range(short):
        a = angle + spread * (1 - (i + 0.5) / short) * 0.94
        layers.append(blade(SIZE, root, a, long * (0.42 + 0.14 * i / short), 11, "magpie_sheen" if not far else "magpie_ink", rivet=not far))
    return layers


def draw(p: Magpie) -> np.ndarray:
    pivot = (64, 66)

    def at(x: float, y: float) -> Point:
        (qx, qy), = turned([(x - pivot[0], y - pivot[1])], pivot, p.tilt)
        return qx + p.move[0] + LEFT, qy + p.move[1] + TOP

    layers: list[np.ndarray] = []
    if p.far:
        layers += wing(at(76, 48), *p.far, True)

    # Tail: long steps of green tin, the longest on top.
    root = at(45, 68)
    aim, spread = p.tail
    for i, long in ((3, 30), (-3, 30), (2, 36), (-2, 36), (1, 41), (-1, 41), (0, 45)):
        layers.append(blade(SIZE, root, aim + p.tilt + i * spread / 2, long, 8.4, "magpie_sheen" if i % 2 == 0 else "magpie_ink", tip=0.25))

    # Legs, the far one first.
    feet = {"stand": ((LEFT + 76, GROUND), (LEFT + 62, GROUND)), "crouch": ((LEFT + 79, GROUND), (LEFT + 60, GROUND)), "tuck": None, "reach": None, "sit": None}[p.legs]
    hips = (at(72, 80), at(61, 81))
    for hip, side in zip(hips, (0, 1)):
        ramp = "dark_brass" if side == 0 else "brass"
        if feet:
            foot = feet[side]
            knee = ((hip[0] + foot[0]) / 2 - 5, (hip[1] + foot[1]) / 2 + 1)
        elif p.legs == "tuck":
            knee, foot = (hip[0] - 8, hip[1] + 6), (hip[0] - 15 + side * 3, hip[1] + 10)
        elif p.legs == "reach":
            knee, foot = (hip[0] + 6, hip[1] + 8), (hip[0] + 19 - side * 5, hip[1] + 11)
        else:
            knee, foot = (hip[0] + 6, GROUND - 4), (hip[0] + 24 - side * 8, GROUND - 1)
        layers.append(lined(bulk(tube(SIZE, [hip, knee], [8, 4]), RAMP["magpie_ink"], deep=1, lit=1, glint=False)))
        layers.append(lined(bulk(tube(SIZE, [knee, foot], [3.4, 3]), RAMP[ramp], deep=1, lit=0)))
        layers.append(lined(bulk(ball(SIZE, knee, 2.8), RAMP[ramp], deep=1, lit=1)))
        layers += claws(foot, {"stand": 0, "crouch": 0, "tuck": 60, "reach": -30, "sit": -70}[p.legs], ramp)

    # Body: an egg of white enamel under a black back.
    shell = tube(SIZE, [at(46, 68), at(59, 64), at(74, 57)], [17, 34, 36])
    body = bulk(shell, ENAMEL, deep=4, lit=2)
    back = shell & poly(SIZE, [at(20, 60), at(44, 62), at(58, 56), at(74, 56), at(84, 62), at(96, 70), at(104, 40), at(80, 20), at(40, 36)])
    dark = bulk(shell, INK, deep=3, lit=2)
    body[back] = dark[back]
    seam = back & ~pixel.shift(back, 0, -1)
    pixel.paint(body, seam, INK[0])
    pixel.paint(body, pixel.shift(seam, 0, 1) & shell & ~back, ENAMEL[1])
    for a, b in ((at(52, 60), at(50, 84)), (at(60, 40), at(57, 56))):
        cut = tube(SIZE, [a, b], [1.1, 1.1]) & shell
        pixel.paint(body, cut & back, INK[0])
        pixel.paint(body, cut & ~back, ENAMEL[1])
    layers.append(lined(body))
    layers.append(bolts(SIZE, [at(47, 65), at(47, 72), at(55, 78)], "steel"))
    layers += key(SIZE, at(57, 46), -112 + p.tilt, p.turn, 1.25)

    layers += cage(at(76, 70), p.cage)

    # Neck and head.
    neck = at(80, 47)
    hx, hy = at(88, 31)
    hx, hy = hx + p.head[0], hy + p.head[1]
    if p.neck:
        layers.append(spring(SIZE, neck, (hx - 2, hy + 6), 11, 4.6))
    else:
        throat = tube(SIZE, [neck, (hx - 1, hy + 2)], [25, 21])
        layers.append(lined(bulk(throat, INK, deep=2, lit=2)))
        for t in (0.25, 0.6):  # collars of the neck
            c = (neck[0] + (hx - neck[0]) * t, neck[1] + (hy - neck[1]) * t)
            a = math.degrees(steady.arctan2(hy - neck[1], hx - neck[0])) + 90
            layers.append(flat(tube(SIZE, [polar(c, a, 13), polar(c, a, -13)], [1, 1]) & throat, INK[0]))
    layers += face((hx, hy), p)

    # The near wing.
    shoulder = at(74, 51)
    if p.wing:
        layers += wing(shoulder, *p.wing, False)
        layers.append(lined(bulk(ball(SIZE, shoulder, 8), ENAMEL, deep=2, lit=2)))
        layers += [gear(SIZE, shoulder, 5.4, 8, p.turn * 180, "brass", hub="steel", deep=1.6)]
    else:
        for i, (long, ramp) in enumerate(((50, "magpie_ink"), (47, "magpie_sheen"), (42, "magpie_ink"), (35, "magpie_sheen"))):
            layers.append(blade(SIZE, at(74, 46 + i * 3.6), 166 + p.tilt - i * 3.4, long, 9, ramp, rivet=i > 2))
        layers.append(lined(bulk(tube(SIZE, [at(76, 50), at(66, 54), at(55, 58)], [17, 14, 6]), ENAMEL, deep=2, lit=2)))
        layers += [gear(SIZE, at(77, 49.6), 5.4, 8, p.turn * 180, "brass", hub="steel", deep=1.6)]

    out = pixel.stack(layers, LINE)
    put = lambda x, y: (x + LEFT, y + TOP)
    for a, b in p.lines:
        mask = tube(SIZE, [put(*a), put(*b)], [1, 1]) & (out[..., 3] == 0)
        pixel.paint(out, mask, RAMP["cyan"][3])
    for x, y, what in p.loot:
        rows, ink = {"compass": (COMPASS, COMPASS_INK), "coin": (COIN, COIN_INK), "spoon": (SPOON, SPOON_INK)}[what]
        pixel.over(out, pixel.outline(stamp(SIZE, rows, ink, *put(x, y), line=False), LINE))
    for x, y, angle, ramp in p.feathers:
        pixel.over(out, pixel.stack([blade(SIZE, put(x, y), angle, 12, 5.4, ramp)], LINE))
    for x, y, r in p.steam:
        pixel.over(out, puff(SIZE, put(x, y), r))
    sparks(out, tuple(put(x, y) for x, y in p.sparks))
    return out


def claws(foot: Point, turn: float, ramp: str) -> list[np.ndarray]:
    """Three toes of brass that end in steel."""
    layers = []
    for a in (170, 38, 8) if turn != 60 else (200, 80, 40):  # a fist in flight
        toe = polar(foot, a + turn, 5 if turn == 60 else 9 if a < 90 else 7)
        layers.append(lined(bulk(tube(SIZE, [(foot[0], foot[1] - 2), (toe[0], min(toe[1], GROUND))], [3.2, 1.8]), RAMP[ramp], deep=0, lit=1, glint=False)))
    return layers


def cage(c: Point, state: str) -> list[np.ndarray]:
    """A round window in the belly with brass bars, and stolen things behind them."""
    hole = ball(SIZE, c, 10.4)
    layers = [lined(bulk(ball(SIZE, c, 12.6), BRASS, deep=1, lit=1, glint=False)), lined(flat(hole, "#1c1830"))]
    if state != "empty":
        pile = pixel.new(W, H)
        for rows, ink, dx, dy in ((COIN, COIN_INK, -9, 4), (COIN, COIN_INK, 5, 5), (COIN, COIN_INK, -4, 6), (COIN, COIN_INK, 1, 7), (COMPASS, COMPASS_INK, -3.4, -2.6)):
            pixel.over(pile, pixel.outline(stamp(SIZE, rows, ink, c[0] + dx, c[1] + dy, line=False), LINE))
        pile[~hole] = 0
        layers.append(pile)
    if state == "shut":
        img = pixel.new(W, H)
        for dx in (-6, 5):
            x = math.floor(c[0]) + dx
            for shade, k in ((BRASS[3], 0), (BRASS[1], 1), (BRASS[0], 2)):
                pixel.paint(img, hole & (np.arange(W)[None, :] == x + k), shade)
        layers.append(img)
    else:  # the little door hangs from its hinge
        door = poly(SIZE, [(c[0] + 9, c[1] - 9), (c[0] + 15, c[1] - 7), (c[0] + 16, c[1] + 12), (c[0] + 10, c[1] + 10)])
        inner = poly(SIZE, [(c[0] + 11, c[1] - 6), (c[0] + 13.6, c[1] - 5), (c[0] + 14, c[1] + 9), (c[0] + 11.4, c[1] + 8)])
        layers.append(lined(bulk(door & ~inner, BRASS, deep=1, lit=1, glint=False)))
    return layers


def face(c: Point, p: Magpie) -> list[np.ndarray]:
    turn = p.look
    go = lambda points, extra=0.0: turned(points, c, turn + extra)
    layers = []
    # Beak: two halves of steel, the upper one with a small hook.
    gape = p.beak
    lower = poly(SIZE, turned([(7, 1), (28, 3), (20, 7.6), (7, 9.4)], c, turn + gape * 0.6))
    if gape > 4:
        layers.append(lined(flat(poly(SIZE, [*turned([(7, 1), (22, 3)], c, turn - gape * 0.4), *turned([(20, 5), (7, 8)], c, turn + gape * 0.6)]), RAMP["red"][1])))
    layers.append(lined(bulk(lower, STEEL, deep=1, lit=0)))
    upper = poly(SIZE, turned([(6, -8), (17, -6.4), (28, -1.6), (34.6, 3.4), (34, 5.4), (28, 3.6), (7, 2)], c, turn - gape * 0.4))
    layers.append(lined(bulk(upper, STEEL, deep=2, lit=1)))
    nostril = turned([(13, -3)], c, turn - gape * 0.4)[0]
    layers.append(flat(tube(SIZE, [nostril, (nostril[0] + 2, nostril[1])], [1.2, 1.2]), STEEL[0]))
    # Head: a black dome with a crest plate.
    skull = poly(SIZE, go([(-14, 3), (-13, -7), (-6, -13.6), (3, -14), (10, -10), (13, -3), (11, 6), (5, 12), (-6, 12.6), (-12, 9)]))
    img = bulk(skull, INK, deep=3, lit=2)
    plate = poly(SIZE, go([(-13, -4), (-6, -13), (3, -13.4), (7, -11), (-2, -8), (-8, -1)])) & skull
    pixel.paint(img, plate, SHEEN[2])
    pixel.paint(img, plate & ~pixel.shift(plate, 1, 1), SHEEN[3])
    pixel.paint(img, plate & ~pixel.shift(plate, -1, -1), SHEEN[1])
    layers.append(lined(img))
    layers.append(bolts(SIZE, go([(-9, 6), (-2, 9)]), "steel"))
    # Eye: a red lamp in a brass ring, with a lid that makes it greedy.
    ex, ey = go([(4, -3)])[0]
    glass = {"on": RED, "shut": RED, "dim": [RED[0], RED[0], RED[1], RED[2], RED[3]], "off": OFF}[p.eye]
    layers += lens(SIZE, (ex, ey), 4.4, glass, wide=1.9)
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = xx + 0.5 - ex, yy + 0.5 - ey
    lid = ball(SIZE, (ex, ey), 4.4) & {"on": dy < -1.6 + dx * 0.35, "shut": np.abs(dy - 0.5) > 0.8, "dim": dy < -0.4, "off": dy < 0}[p.eye]
    img = flat(lid, INK[2])
    pixel.paint(img, lid & ~pixel.shift(lid, 0, 1), INK[3])
    pixel.paint(img, lid & ~pixel.shift(lid, 0, -1), INK[0])
    layers.append(img)
    return layers


def poses() -> list[list[Magpie]]:
    a = Magpie()
    idle = [a, replace(a, head=(0, 1), turn=0.25, tail=(192, 9)), replace(a, head=(1, 2), look=8, turn=0.5, tail=(196, 10), eye="shut"),
            replace(a, head=(0, 1), look=3, turn=0.75, tail=(192, 9))]
    attack = [replace(a, legs="crouch", move=(-7, 6), tilt=-6, head=(-4, 5), look=4, wing=(-104, -62, 56), far=(-74, -40, 50), tail=(172, 14), turn=0.2),
              replace(a, legs="tuck", move=(-4, -4), tilt=8, head=(3, 1), look=12, beak=26, wing=(-126, -56, 58), far=(-98, -34, 50), tail=(188, 14), turn=0.4),
              replace(a, legs="tuck", move=(-6, 0), tilt=33, head=(9, 3), look=27, wing=(-162, -22, 62), far=(-146, -16, 56), tail=(178, 5), turn=0.6,
                      lines=(((20, 8), (46, 24)), ((4, 14), (20, 24)), ((58, 10), (72, 20)))),
              replace(a, legs="reach", move=(4, -4), tilt=-14, head=(3, 2), look=16, wing=(-116, -62, 54), far=(-60, -46, 50), tail=(158, 18), turn=0.8)]
    hurt = [replace(a, move=(-7, 0), tilt=-12, head=(-9, 2), look=-26, beak=34, eye="shut", wing=(-128, -64, 46), tail=(172, 20),
                    feathers=((112, 58, 30, "magpie_sheen"), (118, 26, -50, "enamel"), (100, 88, 70, "magpie_ink")), sparks=((106, 46), (96, 78), (24, 40))),
            replace(a, move=(-4, 1), tilt=-5, head=(-5, 4), look=-6, beak=10, eye="shut", wing=(-160, -36, 46), tail=(180, 14), turn=0.3, feathers=((116, 74, 100, "magpie_sheen"),), sparks=((104, 52),))]
    down = replace(a, move=(-6, 14), tilt=-10, head=(16, 20), look=34, eye="off", legs="sit", tail=(172, 22), cage="empty", neck=True, wing=(150, 24, 46), turn=0.5,
                   loot=((104, 95, "compass"), (92, 97, "coin"), (114, 98, "coin"), (120, 97, "spoon"), (86, 98, "coin"), (97, 93, "coin")),
                   feathers=((12, 100, 8, "magpie_sheen"), (30, 101, -10, "enamel")))
    defeat = [replace(a, move=(-4, 1), tilt=-7, head=(0, -9), look=-14, beak=30, eye="dim", neck=True, wing=(-150, -56, 46), tail=(176, 20), turn=0.1, sparks=((100, 30), (62, 28), (112, 58), (30, 58)),
                      steam=((58, 22, 4), (63, 14, 3))),
              replace(a, move=(-5, 8), tilt=-8, head=(13, 6), look=18, beak=18, eye="dim", neck=True, cage="open", legs="sit", wing=(172, 20, 48), tail=(174, 22), turn=0.35, sparks=((92, 80), (52, 40)),
                      loot=((94, 82, "compass"), (104, 76, "coin"), (110, 88, "coin"), (98, 94, "coin"), (116, 78, "spoon")), feathers=((22, 88, 40, "magpie_sheen"), (122, 60, 80, "enamel"))),
              down, replace(down, head=(16, 21), look=37, turn=0.6)]
    return [idle, attack, hurt, defeat]


# On the map ----------------------------------------------------------------------------------------
# 48x48, facing right like in battle. Too small for all of the feathers above, so it is drawn again.

F = (48, 48)
SMALL_KEY = ("""
.TTT...TTT.
T...b.T...b
T...bbb...s
T...bsb...s
.bss.b.bss.
.....i.....
.....i.....
""", """
.TTTb.
.T.bb.
.T.Tb.
.b.bs.
..bs..
..i...
..i...
""", """
..Tb.
..Tb.
..bb.
..bs.
..bs.
..i..
..i..
""")


def small(i: int, flee: bool) -> np.ndarray:
    """Standing it tilts its head. In flight its wings beat, and Ellie's compass hangs from its beak."""
    dy = (0, 1, 1, 0)[i] if not flee else (2, 0, -1, 1)[i]
    x0, y0 = (-2, dy) if not flee else (-3, dy - 1)
    at = lambda x, y: (x + x0, y + y0)
    layers = []
    if flee:
        up = (-104, -152, 140, -176)[i]
        for a, long in ((up + 34, 17), (up + 18, 20)):
            layers.append(blade(F, at(29, 25), a, long, 5, "magpie_ink"))
    tail = 176 if flee else (190, 192, 195, 192)[i]
    for a, long, ramp in ((9, 10, "magpie_ink"), (-9, 10, "magpie_ink"), (0, 13, "magpie_sheen")):
        layers.append(blade(F, at(17, 32), tail + a, long, 5, ramp))
    for x, ramp in ((29, "dark_brass"), (23, "brass")):
        if flee:
            knee = at(x - 3, 39)
            layers.append(lined(bulk(tube(F, [at(x, 36), knee, at(x - 7, 41)], [3, 2.2, 2]), RAMP[ramp], deep=0, lit=1, glint=False)))
        else:
            layers.append(lined(bulk(tube(F, [at(x, 35), (x - 2, 41)], [3.4, 2]), RAMP["magpie_ink"], deep=0, lit=1, glint=False)))
            layers.append(lined(flat(tube(F, [(x - 2, 41), (x, 45.4)], [2, 2]) | tube(F, [(x - 3, 45.6), (x + 4, 45.6)], [1.5, 1.5]), RAMP[ramp][2])))
    shell = tube(F, [at(17, 32), at(23, 30.6), at(30, 27.6)], [8, 15, 16])
    body = bulk(shell, ENAMEL, deep=2, lit=1)
    back = shell & poly(F, [at(8, 28), at(16, 30), at(24, 27), at(32, 27), at(42, 32), at(42, 14), at(14, 14)])
    dark = bulk(shell, INK, deep=1, lit=1)
    body[back] = dark[back]
    layers.append(lined(body))
    rows = SMALL_KEY[(0, 1, 2, 1)[i]]
    wide = len(rows.split("\n")[1])
    layers.append(stamp(F, rows, {"T": BRASS[3], "b": BRASS[2], "s": BRASS[1], "i": STEEL[1]}, *at(21 - wide // 2, 17)))
    c = at(30, 32)
    window = flat(ball(F, c, 3.6), "#1c1830")
    if not flee:
        pixel.paint(window, ball(F, (c[0], c[1] + 2.6), 2.6) & ball(F, c, 3.6), BRASS[3])
    layers += [lined(flat(ball(F, c, 5), BRASS[2])), window]
    layers.append(flat(tube(F, [(c[0], c[1] - 4), (c[0], c[1] + 4)], [1, 1]), BRASS[3]))
    # Head.
    hx, hy = at(35 + (i in (1, 2)) * (0 if flee else 1), 18 + (0 if flee else (0, 0, 1, 0)[i]))
    layers.append(lined(bulk(tube(F, [at(31, 25), (hx, hy + 2)], [12, 11]), INK, deep=1, lit=1, glint=False)))
    turn = 6 if flee else (0, 2, 8, 2)[i]
    if flee:
        cx, cy = turned([(11, 4)], (hx, hy), turn)[0]
        chain = [(cx, cy), (cx - 1 - i % 2, cy + 3), (cx - (3, 2, 1, 2)[i], cy + 6)]
        layers.append(lined(flat(tube(F, chain, [1, 1, 1]), BRASS[3])))
        layers.append(stamp(F, COMPASS, COMPASS_INK, chain[-1][0] - 3.5, chain[-1][1]))
    layers.append(lined(bulk(poly(F, turned([(3, -3.4), (8, -2.6), (12.4, 1.2), (11.8, 2.6), (8, 3.2), (3, 4)], (hx, hy), turn)), STEEL, deep=1, lit=1, glint=False)))
    layers.append(flat(tube(F, [*turned([(5, 1.2), (10.6, 1.4)], (hx, hy), turn)], [0.9, 0.9]), STEEL[0]))
    skull = ball(F, (hx, hy), 6.6)
    img = bulk(skull, INK, deep=1, lit=1, glint=False)
    plate = skull & poly(F, turned([(-8, 0), (-5, -8), (4, -8), (0, -4.6), (-4, -1)], (hx, hy), turn))
    pixel.paint(img, plate, SHEEN[2])
    pixel.paint(img, plate & ~pixel.shift(plate, 1, 1), SHEEN[3])
    layers.append(lined(img))
    ex, ey = turned([(2, -1)], (hx, hy), turn)[0]
    eye = flat(ball(F, (ex, ey), 2.9), BRASS[2])
    pixel.paint(eye, ball(F, (ex, ey), 1.9), RED[2])
    pixel.put(eye, math.floor(ex - 0.6), math.floor(ey - 0.2), RED[4])
    if not flee and i == 2:
        pixel.paint(eye, ball(F, (ex, ey), 1.9), INK[2])
    layers.append(lined(eye))
    # The near wing.
    shoulder = at(29, 26)
    if flee:
        for k in range(4):
            a = up - 14 + (3 - k) * (-13 if up < 0 else 13)
            n = (17, 20, 23, 25)[k]
            white = blade(F, shoulder, a, n, 5.4, "enamel")
            tip = blade(F, shoulder, a, n, 5.4, "magpie_ink")
            yy, xx = np.mgrid[0:48, 0:48]
            outer = steady.hypot(xx - shoulder[0], yy - shoulder[1]) > n * 0.7
            white[outer] = tip[outer]
            layers.append(white)
        layers.append(blade(F, shoulder, up - 22, 11, 7, "magpie_sheen"))
    else:
        for k, (n, ramp) in enumerate(((21, "magpie_ink"), (19, "magpie_sheen"), (15, "magpie_sheen"))):
            layers.append(blade(F, at(30, 24 + k * 2), 164 - k * 6, n, 5, ramp))
    layers.append(lined(bulk(tube(F, [at(31, 25), at(26, 27.4)], [7.4, 5.4]), ENAMEL, deep=1, lit=1)))
    layers.append(bolts(F, [at(30, 24)], "brass"))
    return pixel.stack(layers, LINE)


# The awnings ---------------------------------------------------------------------------------------

A = (64, 40)
CLOTH = (RAMP["red"], RAMP["cream"])
MANGO = ".gg.\nyooo\nooor\n.rr."
MANGO_INK = {"g": RAMP["leaf"][2], "y": RAMP["amber"][3], "o": RAMP["amber"][2], "r": RAMP["amber"][1]}


def cloth(top: list[Point], low: list[Point], dark: float = 0.0, scallop: float = 5, sway: float = 0, count: int = 8, first: int = 0) -> np.ndarray:
    """Striped canvas between an upper and a lower edge, each two points, with a hem of round flaps.
    Its stripes grow wider toward the front."""
    img = pixel.new(*A)
    (ax, ay), (bx, by) = top
    (cx, cy), (dx, dy) = low
    for y in range(A[1]):
        for x in range(A[0]):
            px, py = x + 0.5, y + 0.5
            guess = 0.5
            for _ in range(6):  # where between the edges this pixel lies
                upper, lower = ay + (by - ay) * guess, cy + (dy - cy) * guess
                sag = steady.sin(math.pi * min(max(guess, 0), 1)) * 1.6
                v = (py - upper) / max(lower + sag - upper, 0.1)
                left, right = ax + (cx - ax) * v, bx + (dx - bx) * v
                guess = (px - left) / max(right - left, 0.1)
            if not 0 <= guess < 1 or v < 0:
                continue
            ramp = CLOTH[(int(guess * count) + first) % 2]
            inside = guess * count % 1
            flap = v - 1
            deep = scallop / max(lower - upper, 1) * (0.45 + 0.55 * steady.sin(math.pi * (inside + sway * 0.12)))
            if v <= 1:
                shade = 3 if v < 0.16 or inside < 0.16 and v < 0.6 else 1 if v > 0.9 else 2
            elif flap < deep:
                shade = 1 if inside > 0.72 or flap > deep - 0.12 else 2
            else:
                continue
            pixel.put(img, x, y, palette.mix(ramp[shade], ramp[0], dark if v <= 1 else dark / 2))
    return img


def post(x: float, foot: float = 39, lean: float = 0, top: float = 19) -> list[np.ndarray]:
    return [lined(bulk(tube(A, [(x + lean, top), (x, foot - 0.6)], [2.4, 2.4]), RAMP["wood"], deep=1, lit=1, glint=False))]


def stall() -> list[np.ndarray]:
    """Two boxes of mangoes in the shade below."""
    layers = []
    for x in (14, 32):
        fruit = pixel.new(*A)
        for k, (dx, dy) in enumerate(((1, 1), (5, 0), (9, 1), (13, 0))):
            pixel.over(fruit, pixel.outline(stamp(A, MANGO, MANGO_INK, x + dx, 28 + dy, line=False), LINE))
        layers.append(fruit)
        box = pixel.new(*A)
        for k, shade in enumerate((3, 2, 0, 3, 2, 1)):
            pixel.rect(box, x, 32 + k, 17, 1, RAMP["wood"][shade])
        for dx in (0, 1, 15, 16):
            pixel.rect(box, x + dx, 32, 1, 6, RAMP["wood"][2 if dx in (0, 15) else 1])
        layers.append(lined(box))
    return layers


SHADOW = """
..xxxx.........xxx........
.xxxxxxxx....xxxxxx..xxx..
xxxxxxxxxxxxxxxxxxxxxxxxxx
.xxxxxxxxxxxxxxxxxxxxxxx..
...xx..xxxxxxxxxxxxxx.....
.......xxxxxxxxxxx........
......xxxxxxxxx...........
.....xxx.xxx..............
"""


def awning(state: str, i: int) -> np.ndarray:
    layers: list[np.ndarray] = []
    if state == "torn":
        flap = (0, 1, 2, 1)[i]
        layers += post(7) + post(58, lean=-2, top=21) + stall()
        # The bird went through the middle: both halves of the ridge have dropped, and rags hang from them.
        for top, low, first in (([(10, 8), (27, 15)], [(3, 20), (25, 27)], 0), ([(38, 16), (54, 9)], [(40, 28), (61, 21)], 1)):
            layers.append(lined(cloth(top, low, scallop=6, sway=flap, count=4, first=first)))
        for points, k in (([(25, 15), (30, 16), (31 + flap * 0.5, 24), (29 + flap, 31), (27, 24)], 0), ([(35, 17), (41, 16), (39, 24), (36 - flap, 30), (35 - flap * 0.5, 23)], 1)):
            layers.append(lined(bulk(poly(A, points), CLOTH[k], deep=1, lit=1, glint=False)))
        for a, b, tip in (((9, 7.6), (28, 15.4), 1), ((37, 16.6), (55, 8.6), -1)):
            layers.append(lined(bulk(tube(A, [a, b], [2.6, 2.6]), RAMP["wood"], deep=1, lit=1, glint=False)))
            x, y = b if tip > 0 else a
            layers.append(lined(flat(poly(A, [(x - tip, y - 1.6), (x + tip * 4, y - 0.4), (x + tip * 1.6, y + 0.2), (x + tip * 3.4, y + 1.6), (x - tip, y + 1.6)]), RAMP["wood"][4])))
        out = pixel.stack(layers, LINE)
        for x, y in ((3, 35), (52, 35), (57, 35)):
            pixel.over(out, pixel.outline(stamp(A, MANGO, MANGO_INK, x, y, line=False), LINE))
        return out
    shake = (0, 1, 0, -1)[i] if state == "marked" else 0
    wind = (0, 1, 2, 1)[i]
    layers += post(7) + post(57) + stall()
    layers.append(lined(flat(tube(A, [(8, 27), (56, 27)], [1.6, 1.6]), RAMP["wood"][1])))
    sheet = cloth([(11 + shake, 7), (53 + shake, 7)], [(3, 20), (61, 20)], sway=wind if state == "whole" else shake * 2)
    if state == "marked":
        # The shadow of the bird grows and trembles on the canvas.
        dark = stamp(A, SHADOW, {"x": "#000000"}, 19 + shake * 2, 9 + (i % 2), line=False)[..., 3] > 0
        for ramp in CLOTH:
            for k in (2, 3):
                same = (sheet[..., :3] == pixel.rgb(ramp[k])).all(axis=2) & dark & (sheet[..., 3] > 0)
                pixel.paint(sheet, same, palette.mix(ramp[1], ramp[0], 0.6))
    layers.append(lined(sheet))
    layers.append(lined(bulk(tube(A, [(10 + shake, 7), (54 + shake, 7)], [2.6, 2.6]), RAMP["wood"], deep=1, lit=1, glint=False)))
    out = pixel.stack(layers, LINE)
    if state == "marked":
        lines = pixel.new(*A)
        for x, lean in ((4, -2), (17, -1), (45, 1), (58, 2)):  # short lines: here it comes
            for k in range(3 + i % 2):
                pixel.put(lines, x + round(lean * k * 0.7), 4 - k + (i % 2 and abs(lean) == 2), RAMP["brass"][4])
                pixel.put(lines, x + 1 + round(lean * k * 0.7), 4 - k + (i % 2 and abs(lean) == 2), RAMP["brass"][3])
        behind = pixel.outline(lines, LINE)
        pixel.over(behind, out)
        out = behind
    return out


def main() -> None:
    pixel.save(pixel.sheet([[draw(p) for p in row] for row in poses()], 4), "enemies/miniboss_magpie.png")
    (pixel.ASSETS / "enemies/miniboss_magpie.json").write_text(json.dumps({"frame": [W, H]}) + "\n")
    pixel.save(pixel.sheet([[small(i, flee) for i in range(4)] for flee in (False, True)], 4), "enemies/field_miniboss_magpie.png")
    (pixel.ASSETS / "enemies/field_miniboss_magpie.json").write_text(json.dumps({"frame": [48, 48], "states": ["idle", "flee"]}) + "\n")
    pixel.save(pixel.sheet([[awning(state, i) for i in range(4)] for state in ("whole", "marked", "torn")], 4), "enemies/miniboss_magpie_awning.png")
    (pixel.ASSETS / "enemies/miniboss_magpie_awning.json").write_text(json.dumps({"frame": [64, 40], "states": ["whole", "marked", "torn"]}) + "\n")


if __name__ == "__main__":
    main()
