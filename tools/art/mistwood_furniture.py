"""What stands and hangs in the rooms of Mistwood Isle. `make_tiles_mistwood_interior.py` puts it on a page.

Things on a back wall are two tiles high: its lower edge is at y = 25, where the bamboo rail or the plinth begins.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from houses import LINE, RAMP, blend
from rooms import BRASS, CREAM, INK, IRON, STEEL, WOOD, Room, lamp_light
from tiles import Page

REED, BAMBOO, TREE, RINGS, STONE, WORN, BARK = (RAMP[n] for n in ("woven", "bamboo", "tree_wall", "tree_floor", "temple_stone", "worn_stone", "jungle_bark"))
MOSS, FERN, JUNGLE, HEARTH, CYAN, AMBER, ORCHID = (RAMP[n] for n in ("mossy", "fern", "jungle", "hearth", "cable_cyan", "amber_glow", "orchid"))
DAWN, MIST, LIGHT, RED, BLUE, TEAL, RUST, EARTH = (RAMP[n] for n in ("dawn_pink", "mist", "canopy_light", "red", "blue", "teal", "rust", "jungle_earth"))
OLIVE, WHITE, CANVAS, VIOLET, SHADE = (RAMP[n] for n in ("olive", "white", "canvas", "violet", "room_shade"))

# Drawing paper: lit, in the shade, its lower edge.
SHEET = ("#fff4d8", "#f3e3c0", "#dcc49a")
NIGHT = ("#3a4678", "#303b68", "#262f55")
for _shade in SHEET + NIGHT:
    LINE.setdefault(pixel.rgb(_shade), REED[0])


# Shared ----------------------------------------------------------------------------------------------

def leaf(f: Room, x: float, y: float, angle: float, long: float, wide: float, r: list[str], tone: int = 2) -> np.ndarray:
    """One leaf from its stalk to its tip, with a lit half and a midrib."""
    a = math.radians(angle)
    c, n = steady.cos(a), steady.sin(a)
    at = lambda t, side: (x + c * long * t - n * wide * side, y + n * long * t + c * wide * side)
    half = lambda side: [at(0, 0), at(0.25, side * 0.8), at(0.5, side), at(0.78, side * 0.66), at(1, 0)]
    whole, upper = f.shape(half(1) + half(-1)[::-1]), f.shape(half(1 if c < 0 else -1))
    return f.fill((whole, r[tone]), (whole & upper, r[tone + 1]), (whole & f.stroke(at(0.05, 0), at(0.85, 0)), r[tone - 1]))


def pot(f: Room, cx: float, top: int, low: int, half: float, r: list[str], band: str = "") -> np.ndarray:
    """A clay pot with a rim. It gets narrower toward the floor."""
    body = f.shape([(cx - half + 1, top), (cx + half - 1, top), (cx + half - 2.6, low), (cx - half + 2.6, low)])
    x, w = int(cx - half), int(half * 2)
    parts = [(body, r[2]), (body & (f.xx < cx - half * 0.4), r[3]), (body & (f.xx > cx + half * 0.3), r[1])]
    if band:
        parts.append((body & (f.yy == (top + low) // 2 + 1), band))
    return f.merge([f.fill(*parts), f.paint((x, top, w, 3, r[2]), (x, top, w, 1, r[3]), (x + w - 2, top + 1, 2, 2, r[1]))])


def canopy(f: Room, hole: np.ndarray, x: int, y: int, w: int, h: int) -> np.ndarray:
    """What every window of the island shows: green light, mist between far trees, leaves close by."""
    img = pixel.new(f.w, f.h)
    pixel.paint(img, hole, LIGHT[3])
    pixel.paint(img, hole & (f.yy < y + h * 0.3), LIGHT[4])
    far = hole & (f.yy > y + h * 0.5 + np.floor(steady.sin(f.xx * 0.9 + 1) * 1.4 + 0.5))
    pixel.paint(img, far, LIGHT[2])
    pixel.paint(img, hole & (f.yy > y + h * 0.72 + np.floor(steady.sin(f.xx * 1.3) * 1.2 + 0.5)), LIGHT[1])
    pixel.paint(img, far & (f.yy == int(y + h * 0.66)) & (f.xx % 5 < 3), MIST[2])
    for sx, sy, dx, n in ((x, y, 1, 5), (x + w - 1, y, -1, 6), (x + w - 1, y + 2, -1, 4)):
        for k in range(n):
            pixel.paint(img, hole & (f.xx == sx + dx * k) & (f.yy >= sy + k) & (f.yy < sy + k + 2), JUNGLE[3])
    return f.layer(img, line=False)


def window() -> np.ndarray:
    """A round window in a frame of bent cane, its reed blind rolled up."""
    f = Room(2, 2)
    frame, hole = f.oval(16, 16, 11.4, 9.8), f.oval(16, 16, 9.4, 7.8)
    cross = hole & ((f.xx == 15) | (f.yy == 16))
    return f.end([f.fill((frame, BAMBOO[2]), (frame & (f.xx + f.yy < 27), BAMBOO[3]), (frame & (f.xx + f.yy > 38), BAMBOO[1])), canopy(f, hole, 7, 8, 18, 16),
                  f.fill((cross, BAMBOO[1]), (cross & (f.yy < 14), BAMBOO[3]), line=False),
                  f.paint((5, 6, 22, 3, REED[2]), (5, 6, 22, 1, REED[3]), (5, 8, 22, 1, REED[1]), (9, 6, 1, 4, CREAM[2]), (22, 6, 1, 4, CREAM[2]))])


def knot_window() -> np.ndarray:
    """A knot-hole that nobody had to cut. The rings run round it, and a leaf looks in."""
    f = Room(2, 2)
    layers = []
    for rx, ry, dx, color in ((13.6, 11.4, 0, TREE[1]), (12.4, 10.2, 0.3, TREE[3]), (10.8, 8.8, 0.6, TREE[2]), (9.6, 7.6, 0.8, TREE[1])):
        layers.append((f.oval(15.4 + dx, 15.8, rx, ry), color))
    hole = f.oval(16.4, 16, 8.4, 6.4)
    return f.end([f.fill(*layers), canopy(f, hole, 8, 10, 17, 13), f.paint((7, 22, 18, 2, TREE[3]), (7, 23, 18, 1, TREE[1])), leaf(f, 25, 11, 150, 9, 2.4, FERN)])


def spill(f: Room, points: list[tuple[float, float]], heart: tuple[float, float]) -> np.ndarray:
    """Light on a floor: loose pixels, never a paler floor. They lie closer together near its `heart`."""
    patch = f.shape(points)
    far = steady.hypot(f.xx + 0.5 - heart[0], f.yy + 0.5 - heart[1])
    number = (f.xx * 5 + f.yy * 9) % 17
    img = pixel.new(f.w, f.h)
    pixel.paint(img, patch & (number == 0), LIGHT[3])
    pixel.paint(img, patch & (number == 7) & (far < 16), LIGHT[4])
    pixel.paint(img, patch & (number == 12) & (far < 9), LIGHT[4])
    return img


def floor_light() -> np.ndarray:
    """Green light that a window lays on the floor."""
    return spill(Room(3, 2), [(6, 1), (30, 1), (42, 30), (18, 30)], (22, 14))


def door_light() -> np.ndarray:
    """Daylight that comes in at the door."""
    return spill(Room(3, 2), [(17, 32), (31, 32), (43, 4), (5, 4)], (24, 28))


def door_posts(columns: int = 1) -> np.ndarray:
    """The two canes beside a door, seen from inside, with a vine that nobody planted."""
    f = Room(columns + 2, 1)
    layers = []
    for x in (11, f.w - 15):
        layers.append(f.paint((x, 0, 4, 16, BAMBOO[2]), (x, 0, 1, 16, BAMBOO[4]), (x + 3, 0, 1, 16, BAMBOO[1]), (x, 6, 4, 1, BAMBOO[0]), (x, 7, 4, 1, BAMBOO[3]), (x, 12, 4, 2, REED[1])))
    for x, y, angle in ((13, 2, 210), (12, 8, 160), (13, 13, 200), (f.w - 13, 4, -20), (f.w - 12, 10, 20)):
        layers.append(leaf(f, x, y, angle, 7, 1.8, FERN))
    return f.end(layers)


def doormat(columns: int) -> np.ndarray:
    """A mat plaited from palm leaves, with a fern in the middle."""
    f = Room(columns, 1)
    mat = f.box(1, 3, f.w - 2, 10)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, mat, REED[2])
    pixel.paint(img, mat & ((f.xx // 2 + f.yy // 2) % 2 == 0), REED[3])
    pixel.paint(img, mat & ((f.yy == 4) | (f.yy == 11) | (f.xx == 2) | (f.xx == f.w - 3)), HEARTH[2])
    cx = f.w // 2
    fern = f.grid("...g...\n.g.g.g.\n..ggg..\ng..g..g\n.ggggg.", {"g": JUNGLE[2]}, cx - 3, 5, line=False)
    return f.end([f.layer(img), fern])


POD = """
...kk...
...kk...
..hHhh..
.hHccdh.
.hHcccdh
hHccccdh
hHccccdh
hHccccdh
.hHcccdh
.hhccdh.
..hhhh..
...hh...
"""
POD_GLOW = """
........
........
...cc...
..cCCc..
..cCWCc.
..CWWCc.
..CWWCc.
..CWWCc.
..cCWCc.
...CCc..
...cc...
........
"""


def pod(f: Room, x: int, y: int, lit: bool = False) -> np.ndarray:
    if lit:
        return f.grid(POD_GLOW, {"c": CYAN[2], "C": CYAN[3], "W": CYAN[4]}, x, y, line=False)
    return f.grid(POD, {"k": BARK[1], "h": JUNGLE[2], "H": FERN[2], "c": "#7fb9b4", "d": "#4f8f90"}, x, y)


def pod_lamp() -> np.ndarray:
    """A lamp like a seed pod, on a cable from the temple. Its light is `pod_lamp_light`."""
    f = Room(1, 2)
    return f.end([f.limb([(14, 4), (10, 5), (8, 9)], [1.6] * 3, "jungle_bark"), pod(f, 4, 9)])


def pod_light(state: str, frame: int) -> np.ndarray:
    """`steady`, or `flicker` while something eats at the cables."""
    f = Room(1, 2)
    if state == "flicker" and frame in (1, 2):
        return f.raw([f.grid("..c.\n.cc.\n.cc.\n..c.", {"c": CYAN[2]}, 6, 13, line=False)] + ([f.dots([(13, 7, AMBER[4]), (15, 5, AMBER[3]), (12, 5, AMBER[3])])] if frame == 1 else []))
    return f.raw([f.rays(8, 15.5, 7.4, frame, CYAN[2]), pod(f, 4, 9, True)])


# Plants in every state of care -----------------------------------------------------------------------

CLAY = RAMP["roof"]


def soil(f: Room, cx: float, y: int, half: int) -> np.ndarray:
    return f.paint((int(cx - half), y, half * 2, 1, EARTH[1]), line=False)


def plant(kind: str) -> np.ndarray:
    """One pot, one tile wide and two high."""
    f = Room(1, 2)
    shade = (10, 30, 7, 1.8)
    if kind == "happy":  # somebody sings to it
        leaves = [leaf(f, 8, 20, a, n, 3, FERN, t) for a, n, t in ((-155, 9, 1), (-25, 9, 1), (-122, 14, 2), (-58, 14, 2), (178, 8, 2), (2, 8, 2), (-90, 17, 2))]
        bloom = [f.grid(".p.\npyp\n.p.", {"p": ORCHID[3], "y": AMBER[3]}, x, y) for x, y in ((2, 7), (11, 9), (7, 1))]
        return f.end(leaves + [pot(f, 8, 20, 30, 6, TEAL, CREAM[3])] + bloom, shade)
    if kind == "fine":  # a fern that wants nothing but company
        fronds = []
        for a, n in ((-165, 8), (-140, 11), (-115, 13), (-90, 14), (-65, 13), (-40, 11), (-15, 8)):
            t = math.radians(a)
            tip = (8 + float(steady.cos(t)) * n, 20 + float(steady.sin(t)) * n * 0.95 + abs(a + 90) * 0.02)
            line = f.stroke((8, 20), tip)
            img = pixel.new(f.w, f.h)
            pixel.paint(img, (pixel.grow(line) & ((f.xx + f.yy) % 2 == 0)) | line, FERN[2])
            pixel.paint(img, pixel.shift(line, -1, -1) & ((f.xx + f.yy) % 2 == 0), FERN[3])
            pixel.paint(img, line, FERN[1])
            fronds.append(f.layer(img))
        return f.end(fronds + [pot(f, 8, 20, 30, 6, CLAY)], shade)
    if kind == "thirsty":  # it has made its opinion clear
        stems = [f.limb([(8, 20), (8 + s * 2, 13), (8 + s * 6, 14)], [1.6, 1.4, 1.2], "olive") for s in (-1, 1)] + [f.limb([(8, 20), (8, 10), (11, 8)], [1.6, 1.4, 1.2], "olive")]
        limp = [leaf(f, x, y, a, n, 2, CANVAS, 1) for x, y, a, n in ((2, 14, 100, 9), (14, 14, 80, 9), (12, 8, 60, 8), (6, 14, 110, 6))]
        return f.end(stems + limp + [pot(f, 8, 21, 30, 5.5, CLAY), leaf(f, 11, 31, 185, 6, 1.4, CANVAS, 1)], shade)
    if kind == "mended":  # a splint, a bandage, a card
        stem = f.limb([(8, 21), (7, 14), (9, 6)], [2, 1.8, 1.6], "fern")
        splint = f.paint((10, 5, 2, 16, WOOD[3]), (10, 5, 1, 16, WOOD[4]))
        wrap = f.paint((6, 12, 6, 4, "#fffaf0"), (6, 14, 6, 1, CREAM[1]), (6, 15, 6, 1, CREAM[2]))
        leaves = [leaf(f, 8, 8, a, n, 2.4, FERN) for a, n in ((-160, 7), (-95, 7), (-30, 6))]
        card = f.merge([f.paint((1, 16, 5, 6, "#fffaf0"), (1, 21, 5, 1, CREAM[1])), f.dots([(2, 18, RED[2]), (4, 18, RED[2]), (3, 19, RED[2]), (2, 19, RED[2]), (4, 19, RED[2]), (3, 20, RED[2])])])
        return f.end([splint, stem, *leaves, wrap, pot(f, 8, 21, 30, 5.5, BLUE), card], shade)
    if kind == "new":  # two leaves and a glass over them
        glass = f.oval(8, 14, 5.4, 5.4) & (f.yy < 14) | f.box(3, 14, 11, 8)
        dome = f.fill((glass, "#cdeee0"), (glass & (f.xx < 5), "#f4fffa"), (glass & (f.xx > 11), "#a4d6cc"))
        sprout = f.merge([f.paint((8, 16, 1, 5, FERN[1]), line=False), f.grid("gg.GG\n.gGg.", {"g": FERN[2], "G": FERN[3]}, 6, 14, line=False)])
        return f.end([dome, sprout, f.paint((7, 7, 3, 2, BRASS[2]), (7, 7, 2, 1, BRASS[4])), pot(f, 8, 22, 30, 6, CLAY), f.paint((5, 25, 6, 3, "#fffaf0"), (6, 26, 4, 1, INK), line=False)], shade)
    if kind == "cactus":  # far from home, so it was given a hat
        body = f.oval(8, 15, 4.6, 8) & (f.yy < 22)
        arms = [f.limb([(4, 16), (1.6, 15), (1.8, 11)], [2.6, 2.6, 2.4], "moss"), f.limb([(12, 18), (14, 16), (14, 13)], [2.4, 2.4, 2.2], "moss")]
        ribs = f.fill((body, JUNGLE[3]), (body & (f.xx % 3 == 0), JUNGLE[2]), (body & (f.xx < 6), FERN[2]), (body & ((f.xx * 2 + f.yy * 3) % 7 == 0), CREAM[3]))
        hat = f.merge([f.fill((f.oval(8, 8, 4.4, 3.4) & (f.yy < 9), HEARTH[2]), (f.oval(7, 7, 2.4, 1.6), HEARTH[3])), f.paint((3, 8, 10, 2, CREAM[3]), (3, 9, 10, 1, CREAM[1])), f.paint((7, 3, 3, 2, CREAM[3]))])
        return f.end([f.fill((a[..., 3] == 255, JUNGLE[3])) for a in arms] + [ribs, hat, pot(f, 8, 21, 30, 5.5, CLAY, HEARTH[3])], shade)
    if kind == "orchid":
        stems = [f.limb([(8, 21), (6, 12), (3, 6)], [1.4] * 3, "fern"), f.limb([(8, 21), (10, 12), (12, 4)], [1.4] * 3, "fern")]
        flower = "p.p\nqPq\n.y."
        ink = {"p": ORCHID[3], "P": ORCHID[2], "q": ORCHID[4], "y": AMBER[2]}
        return f.end([leaf(f, 8, 21, a, n, 2.4, FERN, 1) for a, n in ((-170, 8), (-10, 8), (-150, 7), (-35, 7))] + stems + [f.grid(flower, ink, x, y) for x, y in ((1, 3), (4, 8), (10, 1), (11, 7), (8, 11))]
                     + [pot(f, 8, 21, 30, 5.5, STONE, MOSS[3])], shade)
    raise ValueError(kind)


def hanging_fern() -> np.ndarray:
    """A basket on a cord. Whoever walks below it gets a green hat."""
    f = Room(1, 2)
    cords = f.fill((f.stroke((8, 1), (3, 13)) | f.stroke((8, 1), (13, 13)), CANVAS[3]))
    tails = []
    for x, low, bend in ((2, 27, -1), (5, 30, 0), (8, 25, 0), (11, 31, 0), (14, 26, 1)):
        img = pixel.new(f.w, f.h)
        for y in range(15, low):
            pixel.put(img, x + (bend if y > 20 else 0), y, FERN[1])
            if y % 2:
                pixel.put(img, x - 1 + (bend if y > 20 else 0), y, FERN[2])
                pixel.put(img, x + 1 + (bend if y > 20 else 0), y - 1, FERN[3])
        tails.append(f.layer(img))
    basket = f.oval(8, 13, 6.6, 5) & (f.yy >= 13)
    crown = [leaf(f, 8, 14, a, n, 2, FERN) for a, n in ((-170, 8), (-145, 8), (-115, 7), (-65, 7), (-35, 8), (-10, 8))]
    return f.end([cords, *crown, f.fill((basket, REED[2]), (basket & ((f.xx + f.yy) % 2 == 0), REED[1]), (basket & (f.yy == 13), REED[3])), *tails])


# Papa Joss's house -----------------------------------------------------------------------------------

CRAYONS = (("#b5522f", "#8f3d2a"), ("#8a5bb0", "#6b4391"), ("#5d7f9e", "#456380"), ("#9b6a45", "#7a4f36"), ("#c8663f", "#a04a30"), ("#4f8f6a", "#3b7053"))


def sketch(f: Room, x: int, y: int, w: int, h: int, number: int) -> np.ndarray:
    """One of the four hundred. Always the same mountain, never the same picture."""
    img = pixel.new(f.w, f.h)
    night = number % 9 == 4
    s = NIGHT if night else SHEET
    pixel.rect(img, x, y, w, h, s[0] if number % 3 else s[1])
    pixel.rect(img, x, y + h - 1, w, 1, s[2])
    pixel.rect(img, x + w - 1, y, 1, h, s[2])
    lit, dim = CRAYONS[(number * 5 + number // 3) % len(CRAYONS)]
    cx, base, half = x + w // 2 + (number % 3 - 1), y + h - 2, w // 2 - 1
    peak = y + max(2, h // 3)
    for dx in range(-half, half + 1):
        top = peak + round(max(0, abs(dx) - 1) * (base - peak) / max(1, half))
        if x < cx + dx < x + w - 1:
            pixel.rect(img, cx + dx, top, 1, base + 1 - top, lit if dx <= 0 else dim)
    kind = number * 7 % 11
    if kind in (0, 3, 6, 8):  # it goes off
        for dx, dy, color in ((0, 0, AMBER[3]), (-1, 0, RED[2]), (1, 0, RED[2]), (0, -1, RED[2]), (-2, -1, HEARTH[2]), (2, -1, HEARTH[2]), (0, 1, RED[2]), (1, 2, RED[2])):
            if y < peak + dy < base:
                pixel.put(img, cx + dx, peak + dy, color)
    elif kind in (1, 4, 9):  # it smokes
        for dx, dy in ((0, 0), (1, -1), (2, -1), (3, -2)):
            if y < peak + dy and cx + dx < x + w - 1:
                pixel.put(img, cx + dx, peak + dy, RED[2] if dy == 0 else "#a7a0a8")
    elif kind in (2, 7):  # it smiles
        for dx, dy in ((-1, 2), (1, 2), (-1, 4), (0, 4), (1, 4)):
            if peak + dy < base:
                pixel.put(img, cx + dx, peak + dy, SHEET[0])
    else:  # it is asleep
        pixel.rect(img, cx - 1, peak, 3, 1, "#fffaf0")
    if number % 4 == 1:
        pixel.rect(img, x + 1, y + 1, 2, 2, "#ffe07a" if night else AMBER[2])
    if number % 5 == 2:
        pixel.rect(img, x + 1, base, w - 2, 1, BLUE[3])
    if number % 6 == 3 and w > 9:
        pixel.put(img, x + 2, base - 1, FERN[2])
        pixel.put(img, x + 3, base - 1, FERN[2])
        pixel.put(img, x + 2, base - 2, FERN[2])
    pin = f.dots([(x + w // 2, y, (RED[2], CYAN[2], AMBER[2], ORCHID[2])[number % 4])])
    return f.merge([f.layer(img), pin])


def drawings(columns: int, first: int, rows: tuple[int, ...] = (6, 13, 20)) -> np.ndarray:
    """A piece of wall that has long since disappeared behind paper."""
    f = Room(columns, 2)
    layers, number = [], first
    for row, y in enumerate(rows):
        x = 1 + (row * 2 + first) % 3
        while x < f.w - 8:
            w = (10, 12, 9, 11, 13)[number % 5]
            w = min(w, f.w - 1 - x)
            h = (8, 9, 8, 10)[number % 4]
            layers.append(sketch(f, x, y + (number * 3) % 3 - 1, w, h, number))
            x += w - (1 if number % 3 else 0)
            number += 1
    return f.end([layers[k] for k in sorted(range(len(layers)), key=lambda k: k * 7 % 5)])


def drawing_line(first: int) -> np.ndarray:
    """No wall was left, so the rest hang on a string like washing."""
    f = Room(5, 1)
    layers = [f.fill((f.stroke((0, 1), (20, 3)) | f.stroke((20, 3), (40, 1)) | f.stroke((40, 1), (60, 3)) | f.stroke((60, 3), (79, 1)), CANVAS[2]))]
    x, number = 3, first
    while x < 68:
        w = (10, 11, 9)[number % 3]
        layers.append(sketch(f, x, 3 + number % 2, w, (10, 9, 11)[number % 3], number))
        layers.append(f.paint((x + w // 2, 1, 1, 3, WOOD[4]), line=False))
        x += w + (3, 5, 4, 6)[number % 4]
        number += 1
    return f.end(layers)


def drawing_side(first: int) -> np.ndarray:
    """The side walls, which one sees from above, are full as well."""
    f = Room(1, 5)
    layers = [f.fill((f.stroke((8, 0), (6, 20)) | f.stroke((6, 20), (9, 40)) | f.stroke((9, 40), (7, 60)) | f.stroke((7, 60), (8, 79)), CANVAS[2]))]
    y, number = 1, first
    while y < 70:
        h = (9, 8, 10)[number % 3]
        layers.append(sketch(f, 2 + number % 2, y, (10, 11, 9)[number % 3], h, number))
        y += h + (2, 4, 3, 1)[number % 4]
        number += 1
    return f.end(layers)


def drawing_212() -> np.ndarray:
    """The one that hangs upside down. The number was added later, by somebody who can count."""
    f = Room(2, 2)
    img = pixel.new(22, 15)
    pixel.rect(img, 0, 0, 22, 15, SHEET[0])
    for dx in range(-9, 10):
        top = 5 + max(0, abs(dx) - 2) * 8 // 7
        if top < 14:
            pixel.rect(img, 11 + dx, top, 1, 14 - top, HEARTH[1] if dx > 0 else HEARTH[2])
    for x, y, color in ((9, 5, AMBER[3]), (10, 5, AMBER[3]), (11, 5, AMBER[3]), (12, 5, AMBER[3]), (13, 5, AMBER[3]), (10, 6, RED[2]), (11, 6, RED[2]), (11, 7, RED[2]), (12, 8, RED[2]), (12, 9, RED[2]),
                        (11, 3, RED[2]), (9, 3, HEARTH[3]), (13, 3, HEARTH[3]), (7, 2, HEARTH[2]), (15, 2, HEARTH[2]), (11, 1, HEARTH[2])):
        pixel.put(img, x, y, color)
    pixel.rect(img, 1, 13, 20, 1, BLUE[3])
    pixel.rect(img, 1, 1, 3, 3, AMBER[2])
    page = f.paint((3, 5, 26, 21, SHEET[0]), (28, 5, 1, 21, SHEET[2]), (3, 25, 26, 1, SHEET[2]), (3, 5, 26, 1, "#fffdf4"))
    turned = pixel.new(f.w, f.h)
    pixel.over(turned, img[::-1, ::-1].copy(), 5, 6)
    return f.end([page, f.layer(turned, line=False), f.words("212", 16, 20, INK), f.paint((4, 4, 3, 2, HEARTH[2]), (25, 4, 3, 2, HEARTH[2]), line=False)])


def drawing_table() -> np.ndarray:
    """Number four hundred and one is half done. The orange crayon is the shortest."""
    f = Room(3, 2)
    stack = [f.paint((3, 15 - k * 2, 12, 2, SHEET[0]), (3, 16 - k * 2, 12, 1, SHEET[2])) for k in range(5)]
    tin = f.merge([f.paint((36, 8, 1, 6, BLUE[2]), (38, 6, 1, 8, RED[2]), (40, 7, 1, 7, FERN[2]), (42, 8, 1, 6, ORCHID[2]), (39, 9, 1, 5, AMBER[2]), line=False), f.paint((35, 11, 9, 7, STEEL[1]), (35, 11, 9, 1, STEEL[3]), (35, 14, 9, 2, HEARTH[2]))])
    half = pixel.new(f.w, f.h)
    pixel.rect(half, 17, 12, 16, 7, SHEET[0])
    pixel.rect(half, 17, 18, 16, 1, SHEET[2])
    for dx in range(-6, 2):
        pixel.rect(half, 25 + dx, 13 + max(0, abs(dx) - 1), 1, 18 - 13 - max(0, abs(dx) - 1), HEARTH[2])
    pixel.put(half, 25, 13, RED[2])
    for x, y in ((27, 14), (28, 15), (29, 16), (30, 17)):
        pixel.put(half, x, y, HEARTH[1])
    crayon = f.paint((29, 13, 3, 2, HEARTH[2]), (32, 13, 1, 1, HEARTH[3]))
    return f.end([f.bench(1, 12, 46, 8, "woven"), *stack, sketch(f, 3, 1, 12, 8, 6), f.layer(half), crayon, tin, f.paint((8, 27, 4, 1, RED[2]), (30, 29, 4, 1, BLUE[3]))], (25, 30, 22, 1.8))


def drawing_pile(tall: bool) -> np.ndarray:
    """Early work."""
    f = Room(1, 2)
    layers = []
    n = 9 if tall else 4
    for k in range(n):
        dx = (0, 1, 0, -1, 1, 0, 2, 1, 0)[k]
        layers.append(f.paint((2 + dx, 28 - k * 2, 11, 2, SHEET[k % 2]), (2 + dx, 29 - k * 2, 11, 1, SHEET[2]), line=k % 3 == 0))
    top = 28 - (n - 1) * 2 - 6
    return f.end(layers + [sketch(f, 2, top, 12, 8, 3 if tall else 11)], (10, 30, 7, 1.6))


def drawings_floor(first: int) -> np.ndarray:
    """Sheets on the floor. Walk round them: the ones on the floor are the good ones."""
    f = Room(2, 1)
    return f.end([sketch(f, 1, 2, 11, 9, first), sketch(f, 17, 5, 12, 9, first + 1), sketch(f, 10, 7, 9, 8, first + 2)])


STONES = (("#8a8f9c", "#c3c8d2"), ("#c56b4c", "#efa27c"), ("#5c9c86", "#a3dcc0"), ("#b9a27a", "#ead9ae"), ("#7a68a8", "#b9a8e0"), ("#3f4252", "#7b8096"), ("#c98fa4", "#f4c9d6"))


def stone_shelf() -> np.ndarray:
    """Kate's collection. Every stone has a label, and the label has its name, not its kind."""
    f = Room(2, 2)
    boards = f.paint((1, 13, 30, 2, WOOD[3]), (1, 13, 30, 1, WOOD[4]), (1, 23, 30, 2, WOOD[3]), (1, 23, 30, 1, WOOD[4]), (3, 15, 1, 2, WOOD[1]), (28, 15, 1, 2, WOOD[1]), (3, 25, 1, 2, WOOD[1]), (28, 25, 1, 2, WOOD[1]))
    layers = [boards]
    for k, (x, low, w, h) in enumerate(((3, 13, 5, 4), (10, 13, 4, 6), (16, 13, 6, 3), (24, 13, 5, 5), (3, 23, 4, 5), (16, 23, 5, 4), (24, 23, 5, 3))):
        dark, light = STONES[k]
        body = f.oval(x + w / 2, low - h / 2, w / 2 + 0.3, h / 2 + 0.4) | f.box(x, low - max(1, h // 2), w, max(1, h // 2))
        layers.append(f.fill((body, dark), (body & (f.xx < x + w // 2) & (f.yy < low - h // 2 + 1), light)))
        layers.append(f.paint((x, low + 1, 4, 2, "#fffaf0"), (x + 1, low + 2, 2, 1, INK), line=False))
    amber = f.shape([(10, 23), (9.4, 19), (12, 15.4), (14.6, 19), (14, 23)])
    layers.append(f.fill((amber, AMBER[2]), (amber & (f.xx < 12), AMBER[3]), (amber & (f.xx > 12) & (f.yy > 20), AMBER[1])))
    layers.append(f.paint((10, 24, 4, 2, "#fffaf0"), (11, 25, 2, 1, RED[2]), line=False))
    return f.end(layers)


def stone_shelf_light(frame: int) -> np.ndarray:
    """The amber. Something inside it looks back."""
    f = Room(2, 2)
    spots = [(11, 19, AMBER[4]), (12, 21, AMBER[3])] if frame != 2 else [(12, 19, AMBER[3])]
    halo = [(8, 18), (16, 18), (12, 13)] if frame % 2 == 0 else [(8, 16), (16, 21)]
    return f.dots(spots + [(x, y, AMBER[3]) for x, y in halo])


def kate_bed() -> np.ndarray:
    """A quilt of footprints. Whoever made it has met a dinosaur, or a grandfather who has."""
    f = Room(2, 2)
    b = BAMBOO
    head = f.paint((2, 1, 28, 3, b[2]), (2, 1, 28, 1, b[4]), (2, 3, 28, 1, b[1]), (3, 4, 2, 5, b[2]), (27, 4, 2, 5, b[1]))
    sheet = f.paint((3, 6, 26, 22, CREAM[2]), (3, 6, 26, 5, CREAM[3]))
    pillow = f.paint((6, 5, 12, 6, "#fffaf0"), (6, 10, 12, 1, CREAM[1]), (16, 6, 2, 4, CREAM[2]))
    quilt = pixel.new(f.w, f.h)
    pixel.rect(quilt, 3, 12, 26, 16, HEARTH[2])
    for k in range(4):
        for j in range(3):
            if (k + j) % 2:
                pixel.rect(quilt, 3 + k * 7, 12 + j * 6, 7 if k < 3 else 5, 6, blend(HEARTH[2], HEARTH[1], 0.45))
    pixel.rect(quilt, 3, 12, 26, 1, CREAM[3])
    pixel.rect(quilt, 3, 13, 26, 1, CREAM[1])
    pixel.rect(quilt, 28, 12, 1, 16, HEARTH[1])
    track = f.merge([f.grid("t.t.t\n.ttt.\n..t..", {"t": SHEET[0]}, x, y, line=False) for x, y in ((5, 15), (18, 15), (11, 20), (23, 21), (5, 24))])
    raptor = f.grid("..tTt...\n.tkTTt..\ntTTTTt..\n.ccTt...\n..cTTt.t\n..cTTTtt\n...tTTt.\n...t.t..", {"t": TEAL[1], "T": TEAL[2], "c": CREAM[3], "k": WOOD[0]}, 19, 5)
    foot = f.paint((2, 27, 28, 3, b[2]), (2, 27, 28, 1, b[4]), (2, 29, 28, 1, b[1]), (3, 30, 2, 2, b[1]), (27, 30, 2, 2, b[1]))
    return f.end([head, sheet, pillow, f.layer(quilt), track, raptor, foot])


def stick_dino() -> np.ndarray:
    """A dinosaur of sticks and cord, as tall as the girl who built it. It has a mango stone for an eye."""
    f = Room(2, 2)
    stick = lambda *points, wide=2.0: f.limb(list(points), [wide] * len(points), "wood")
    layers = [stick((21, 18), (23, 29)), stick((12, 19), (12, 30)), stick((24, 17), (28, 20), (31, 27), wide=1.6), stick((10, 16), (22, 14), wide=2.6), stick((10, 21), (23, 19), wide=2.6)]
    for x in (12, 15, 18, 21):
        layers.append(stick((x, 14), (x + 1, 22), wide=1.4))
    layers += [stick((8, 18), (7, 30)), stick((18, 20), (18, 30)), stick((11, 17), (8, 10), (7, 4), wide=2.4), stick((8, 4), (1, 6), wide=2.4), stick((7, 7), (2, 8), wide=1.4)]
    for x, y in ((9, 16), (11, 20), (21, 15), (22, 19), (7, 6)):
        layers.append(f.paint((x, y, 2, 2, CREAM[3]), (x + 1, y + 1, 1, 1, CREAM[1]), line=False))
    layers += [f.paint((5, 3, 2, 2, AMBER[2]), (5, 3, 1, 1, AMBER[4])), leaf(f, 9, 3, -40, 8, 2, FERN), leaf(f, 8, 2, -80, 6, 1.6, FERN)]
    return f.end(layers, (17, 30, 14, 1.8))


def postcards() -> np.ndarray:
    """Her parents write from every place that has a plant and a post office."""
    f = Room(2, 2)
    board = f.paint((1, 6, 30, 20, REED[1]), (1, 6, 30, 1, REED[3]), (1, 25, 30, 1, REED[0]))

    def card(x: int, y: int, sky: str, land: str, spot: tuple[int, int, str]) -> np.ndarray:
        return f.merge([f.paint((x, y, 10, 7, "#fffaf0"), (x + 1, y + 1, 8, 3, sky), (x + 1, y + 4, 8, 2, land), (x + spot[0], y + spot[1], 2, 2, spot[2]))])

    pressed = lambda x, y, r: f.merge([f.paint((x, y, 7, 9, SHEET[0]), (x, y + 8, 7, 1, SHEET[2])), f.grid("..g..\ng.g.g\n.ggg.\n..g..\n.ggg.\n..g..", {"g": r}, x + 1, y + 1, line=False)])
    return f.end([board, card(3, 8, "#9fd8ea", RAMP["sand"][2], (6, 2, AMBER[2])), card(3, 17, DAWN[3], "#6a8fae", (2, 3, "#fffaf0")), card(20, 16, "#c8b8ec", FERN[2], (3, 2, RED[2])), pressed(14, 7, FERN[1]), pressed(22, 6, ORCHID[1]), pressed(14, 16, OLIVE[1]),
                  f.dots([(7, 8, RED[2]), (7, 17, CYAN[2]), (24, 16, AMBER[2]), (17, 7, RED[2]), (25, 6, CYAN[2]), (17, 16, RED[2])])])


HOOK_COLORS = (BLUE[2], ORCHID[2], CYAN[1], RED[2], AMBER[1])


def letter_rack(count: int) -> np.ndarray:
    """Five hooks, one for each port. Papa Joss has chalked in where the letters will hang."""
    f = Room(2, 2)
    back = f.paint((1, 4, 30, 22, WOOD[2]), (1, 4, 30, 1, WOOD[4]), (1, 25, 30, 1, WOOD[1]), (30, 5, 1, 20, WOOD[1]), (1, 12, 30, 1, WOOD[1]))
    layers = [back, f.words("KATE", 9, 6, CREAM[3])]
    for k in range(5):
        x = 3 + k * 5 + (k > 1) + (k > 3)
        if k < count:
            tilt = k % 2
            layers.append(f.paint((x, 15 + tilt, 5, 7, "#fffaf0"), (x, 21 + tilt, 5, 1, SHEET[2]), (x + 4, 15 + tilt, 1, 7, SHEET[1]), (x + 1, 16 + tilt, 1, 1, SHEET[2]), (x + 3, 16 + tilt, 1, 1, SHEET[2]), (x + 2, 17 + tilt, 1, 2, HOOK_COLORS[k])))
        else:
            chalk = blend(WOOD[2], CREAM[3], 0.45)
            layers.append(f.dots([(x, y, chalk) for y in (16, 18, 20)] + [(x + 4, y, chalk) for y in (16, 18, 20)] + [(x + 2, 15, chalk), (x + 2, 22, chalk), (x, 22, chalk), (x + 4, 22, chalk)]))
        layers.append(f.paint((x + 1, 13, 3, 1, BRASS[4]), (x + 2, 14, 1, 2, BRASS[3]), line=False))
        layers.append(f.paint((x + 1, 23, 3, 1, HOOK_COLORS[k]), line=False))
    return f.end(layers)


def height_marks() -> np.ndarray:
    """A cane with notches: Kate every birthday, and beside her somebody who grows a good deal faster."""
    f = Room(1, 2)
    b = BAMBOO
    layers = [f.paint((5, 4, 5, 26, b[2]), (5, 4, 1, 26, b[4]), (9, 4, 1, 26, b[1]), (5, 11, 5, 1, b[0]), (5, 21, 5, 1, b[0]))]
    layers.append(f.paint(*[(2, y, 5, 1, HEARTH[2]) for y in (8, 13, 17, 20, 23)], *[(8, y, 6, 1, TEAL[2]) for y in (15, 19, 25, 28)], line=False))
    return f.end(layers)


def story_chair() -> np.ndarray:
    """The back of the storyteller's chair: a fan of cane as wide as his arms when the story is about fish."""
    f = Room(3, 3)
    fan = f.oval(24, 22, 18.6, 20.6) & (f.yy < 34) | f.box(9, 28, 30, 10)
    inner = f.oval(24, 23, 14.6, 16.6) & (f.yy < 38) | f.box(12, 28, 24, 10)
    a = np.degrees(steady.arctan2(f.yy + 0.5 - 38, f.xx + 0.5 - 24))
    far = steady.hypot(f.xx + 0.5 - 24, f.yy + 0.5 - 38)
    r = REED
    img = pixel.new(f.w, f.h)
    pixel.paint(img, fan, r[3])
    pixel.paint(img, fan & (f.xx > 33), r[2])
    pixel.paint(img, fan & ((f.xx + f.yy) % 4 == 0), r[1])
    pixel.paint(img, inner, r[0])
    spoke = inner & (np.mod(a + 720, 15) < 6)
    pixel.paint(img, spoke, r[2])
    pixel.paint(img, inner & (np.abs(far - 15) < 1.2), r[3])
    pixel.paint(img, inner & (np.abs(far - 24) < 1.2), r[3])
    heart = f.oval(24, 11, 4.4, 3.6)
    sun = f.fill((heart, HEARTH[2]), (f.oval(24, 11, 2.4, 1.8), AMBER[3]))
    cushion = f.fill((f.oval(24, 31, 10, 9), HEARTH[2]), (f.oval(22, 28, 6, 4), HEARTH[3]), (f.oval(24, 31, 10, 9) & (f.yy > 35), HEARTH[1]))
    return f.end([f.layer(img), sun, cushion])


SQUARES = (HEARTH[2], CREAM[3], TEAL[2], AMBER[3], ORCHID[2], FERN[2], CREAM[2], RED[2])


def story_chair_front() -> np.ndarray:
    """Its arms and its seat, with a blanket of squares over his knees. Every square was a bad day once."""
    f = Room(3, 2)
    r = REED
    arms = []
    for x, light in ((5, r[3]), (35, r[2])):
        arms.append(f.paint((x, 7, 8, 21, r[2]), (x, 7, 8, 1, r[4]), (x, 8, 8, 3, light), (x, 11, 8, 1, r[0]), *[(x + k, 12, 1, 16, r[1]) for k in (1, 4, 7)], (x, 19, 8, 2, r[3]), (x, 28, 3, 3, r[1]), (x + 5, 28, 3, 3, r[1])))
    seat = f.paint((13, 10, 22, 6, HEARTH[3]), (13, 16, 22, 3, HEARTH[2]), (13, 19, 22, 9, r[1]), *[(k, 20, 1, 8, r[0]) for k in range(14, 35, 3)], (13, 28, 22, 1, r[2]))
    quilt = pixel.new(f.w, f.h)
    for j in range(4):
        for k in range(5):
            x, y = 14 + k * 4, 9 + j * 4
            pixel.rect(quilt, x, y, 4, 4, SQUARES[(k * 3 + j * 5) % 8])
            pixel.rect(quilt, x + 1, y + 1, 2, 2, SQUARES[(k * 5 + j * 3 + 2) % 8])
            pixel.rect(quilt, x, y + 3, 4, 1, blend(SQUARES[(k * 3 + j * 5) % 8], WOOD[1], 0.25))
    for k in range(14, 34, 2):
        pixel.put(quilt, k, 25, CREAM[3])
    return f.end([*arms, seat, f.layer(quilt)], (27, 30.4, 21, 1.6))


def cocoa_stove(frame: int) -> np.ndarray:
    """A clay stove, a copper pot of cocoa, and more cups than chairs."""
    f = Room(2, 2)
    clay = f.drum(13, 17, 11, 4, 11, "roof", "", (4,), "coral_gold")
    mouth = f.oval(13, 27, 4.4, 4) & (f.yy < 29)
    fire = f.fill((mouth, "#3a1722"), (mouth & (f.yy > 25 - (frame % 2)), HEARTH[2]), (mouth & (f.yy > 26) & (np.abs(f.xx - 13 - frame % 2) < 2), AMBER[3]), line=False)
    pan = f.drum(13, 11, 8, 3, 5, "copper", "#7a4630")
    foam = f.fill((f.oval(11 + frame % 3, 11.6, 2.6, 0.9), "#b9805a"), line=False)
    handle = f.limb([(20, 10), (26, 6)], [1.8, 1.8], "wood")
    wisp = pixel.new(f.w, f.h)
    for k in range(3):
        y = 7 - (frame + k * 3) % 8
        pixel.rect(wisp, 9 + k * 4 + (1 if (frame + k) % 4 < 2 else 0), y, 1, 2, "#fffaf0")
    cup = lambda x, y, c: f.paint((x, y, 5, 4, c), (x, y, 5, 1, "#7a4630"), (x + 5, y + 1, 1, 2, c), (x, y + 3, 5, 1, blend(c, WOOD[1], 0.4)))
    stool = f.paint((24, 24, 8, 2, WOOD[3]), (24, 24, 8, 1, WOOD[4]), (25, 26, 2, 5, WOOD[2]), (29, 26, 2, 5, WOOD[1]))
    return f.end([clay, fire, pan, foam, handle, stool, cup(25, 20, CYAN[2]), cup(26, 16, HEARTH[3]), f.layer(wisp, line=False)], (17, 30, 14, 1.8))


def cushion(ramp: list[str], mark: str) -> np.ndarray:
    """For listeners: a plait of cloth, sewn round and round. The hollow says how long the last story was."""
    f = Room(1, 1)
    r = [ramp[0], blend(ramp[1], REED[1], 0.3), blend(ramp[2], REED[2], 0.35), blend(ramp[3], REED[3], 0.4)]
    parts = [(f.oval(8, 9.6, 7, 5), r[1])]
    for k, tone in enumerate((r[2], mark, r[3], r[2], r[1])):
        parts.append((f.oval(8, 8.6, 7 - k * 1.4, 5 - k), tone))
    body = f.fill(*parts)
    stitch = (body[..., 3] == 255) & ((f.xx * 2 + f.yy * 3) % 7 == 0) & (f.yy < 13)
    pixel.paint(body, stitch, r[1])
    return f.end([body])


def story_jar() -> np.ndarray:
    """A jar of folded slips. Draw one, and Papa Joss has to tell it."""
    f = Room(1, 2)
    glass = f.box(3, 13, 10, 12) | f.oval(8, 13, 5, 2.4)
    slips = pixel.new(f.w, f.h)
    for k, (x, y) in enumerate(((4, 22), (7, 23), (10, 22), (5, 19), (8, 20), (10, 18), (4, 16), (7, 17))):
        pixel.rect(slips, x, y, 3, 2, (SHEET[0], DAWN[3], SHEET[1], CYAN[3])[k % 4])
        pixel.put(slips, x + 1, y + 1, INK)
    stump = f.drum(8, 25, 7, 2.4, 4, "wood")
    return f.end([stump, f.fill((glass, "#a9cfc4"), (glass & (f.xx < 5), "#e6fbf2")), f.layer(slips, line=False), f.paint((3, 10, 10, 2, REED[2]), (3, 10, 10, 1, REED[4])), f.paint((10, 14, 1, 6, "#f4fffa"), line=False)], (10, 30, 7, 1.6))


def boots() -> np.ndarray:
    """Small boots with brass toes, muddy to the ankle. The second-best pair."""
    f = Room(1, 1)
    pair = ".bBb...bBb.\n.dddd..dddd\n.bBb...bBb.\n.bBb...bBb.\nbBBbb.bBBbb\nbttTb.bttTb\nmmmmm.mmmmm"
    ink = {"b": RAMP["leather"][1], "B": RAMP["leather"][3], "d": RAMP["leather"][2], "t": BRASS[3], "T": BRASS[2], "m": EARTH[1]}
    return f.end([f.grid(pair, ink, 2, 7)], (9, 14, 7, 1.4))


def pod_stand() -> np.ndarray:
    """A lamp to read by: a bent cane, and a pod on the end of it. Its light is `pod_stand_light`."""
    f = Room(1, 2)
    return f.end([f.limb([(4, 29), (4, 8), (6, 4), (10, 4), (11, 8)], [2.2, 2.2, 2, 1.8, 1.4], "bamboo"), f.paint((1, 28, 8, 3, WOOD[2]), (1, 28, 8, 1, WOOD[4])), pod(f, 7, 7)], (9, 30.4, 6, 1.4))


def pod_stand_light(frame: int) -> np.ndarray:
    f = Room(1, 2)
    return f.raw([f.rays(11, 13.5, 6.6, frame, CYAN[2]), pod(f, 7, 7, True)])


# The Seedhouse ---------------------------------------------------------------------------------------

SKY = ("#bfe6e4", "#d8f2ea", "#f2fcf4")


def glass_roof(kind: str) -> np.ndarray:
    """Panes of the glass roof, over the back wall. Leaves lie on it, and rain, and somebody's belly."""
    f = Room(4, 1)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 0, 0, 64, 16, SKY[1])
    pixel.paint(img, (f.xx + f.yy * 2) % 32 < 7, SKY[2])
    pixel.paint(img, (f.xx * 3 + f.yy * 5) % 23 == 0, SKY[0])
    shade = blend(LIGHT[1], SKY[0], 0.35)
    above = lambda *of: f.fill((leaf(f, *of, FERN)[..., 3] == 255, shade), line=False)
    if kind == "leaves":
        for of in ((3, 3, 20, 11, 2.4), (28, 13, -25, 10, 2.4), (44, 4, 40, 9, 2.4), (60, 12, 200, 9, 2.4)):
            pixel.over(img, above(*of))
    elif kind == "frog":  # seen from below, and very much at home
        legs = f.stroke((20, 10), (16, 13)) | f.stroke((28, 10), (32, 13)) | f.stroke((21, 7), (17, 5)) | f.stroke((27, 7), (31, 5))
        toes = f.box(14, 13, 3, 1) | f.box(32, 13, 3, 1) | f.box(15, 4, 2, 2) | f.box(32, 4, 2, 2)
        pixel.paint(img, f.oval(24, 9, 5, 4) | f.oval(24, 5, 3.4, 2.8) | legs | toes, FERN[1])
        pixel.paint(img, f.oval(24, 9, 4, 3.2) | f.oval(24, 5, 2.6, 2), FERN[3])
        pixel.paint(img, f.oval(24, 9.4, 2.8, 2.2), MOSS[4])
        pixel.over(img, above(45, 12, -20, 12, 2.6))
    else:
        for x, y, n in ((5, 2, 6), (13, 6, 7), (27, 1, 9), (38, 5, 5), (55, 3, 8)):
            pixel.rect(img, x, y, 1, n, "#ffffff")
            pixel.rect(img, x, y + n, 2, 2, "#ffffff")
            pixel.put(img, x + 1, y + n + 1, SKY[0])
    b = BAMBOO
    for x in (0, 16, 32, 48):
        for dx, color in enumerate((b[0], b[3], b[1])):
            pixel.rect(img, x + dx, 0, 1, 16, color)
    pixel.rect(img, 0, 0, 64, 1, b[0])
    pixel.rect(img, 0, 1, 64, 1, b[2])
    return img


SEED_INK = (AMBER[2], RED[2], FERN[3], ORCHID[3], "#fff4d8", HEARTH[2], CYAN[2], MOSS[3])


def seed_shelf(seed: int) -> np.ndarray:
    """Seeds stand here like books: one packet, one spine, one drawing of what it means to become."""
    f = Room(4, 2)
    w = WOOD
    layers = [f.paint((1, 1, 62, 30, w[2]), (1, 1, 62, 1, w[4]), (1, 1, 2, 30, w[3]), (61, 1, 2, 30, w[1]), (3, 3, 58, 26, "#43302c"))]
    layers.append(f.paint((0, 0, 64, 1, BRASS[4]), (0, 1, 64, 1, BRASS[1]), line=False))
    img = pixel.new(f.w, f.h)
    spines = (JUNGLE[3], REED[2], FERN[1], HEARTH[1], OLIVE[2], CREAM[2], TEAL[1], EARTH[3], MOSS[1])
    for row, y in enumerate((4, 12)):
        x, k = 4, seed * 5 + row * 7
        while x < 58:
            color = spines[(k * 4 + row) % 9]
            if (k * 3 + row) % 13 == 5:  # a gap, and the next one leans into it
                for j in range(6):
                    pixel.rect(img, x + j // 3, y + j + 1, 2, 1, color)
                x += 5
                k += 1
                continue
            wide, low = 3 + (k * 7 % 5 == 0), int((k * 5) % 3 == 0)
            pixel.rect(img, x, y + low, wide, 7 - low, color)
            pixel.rect(img, x, y + low, 1, 7 - low, blend(color, "#fffaf0", 0.3))
            pixel.rect(img, x + wide - 1, y + low, 1, 7 - low, blend(color, "#2f1b2e", 0.35))
            pixel.rect(img, x, y + 2 + low, wide, 2, "#fff4d8")
            pixel.rect(img, x + 1, y + 2 + low, 1, 2, SEED_INK[k % 8])
            x += wide
            k += 1
        pixel.rect(img, 3, y + 7, 58, 1, w[3])
    for k in range(7):  # jars for those who will not stay in a packet
        x = 4 + k * 8
        color = SEED_INK[(k * 3 + seed) % 8]
        pixel.rect(img, x, 21, 6, 7, "#9cc4bc")
        pixel.rect(img, x, 21, 1, 7, "#e6fbf2")
        high = (4, 3, 5, 2, 4, 3, 5)[(k + seed) % 7]
        pixel.rect(img, x + 1, 28 - high, 5, high, color)
        for j in range(high):
            pixel.put(img, x + 1 + (j * 2 + k) % 5, 28 - high + j, blend(color, "#2f1b2e", 0.3))
        pixel.rect(img, x, 20, 6, 1, REED[3])
    pixel.rect(img, 3, 28, 58, 1, w[3])
    layers.append(f.layer(img, line=False))
    return f.end(layers)


def rail_ladder() -> np.ndarray:
    """It runs along a brass rail in front of the shelves. The snail on its third rung has been climbing since Tuesday."""
    f = Room(1, 3)
    b = BAMBOO
    rungs = [f.paint((4, y, 9, 2, b[3]), (4, y + 1, 9, 1, b[1])) for y in range(6, 44, 7)]
    rails = [f.limb([(4.5, 1), (2.5, 45)], [2.2, 2.4], "bamboo"), f.limb([(12, 1), (14, 45)], [2.2, 2.4], "bamboo")]
    wheels = f.paint((2, 45, 3, 2, BRASS[2]), (12, 45, 3, 2, BRASS[2]), (3, 0, 4, 2, BRASS[3]), (10, 0, 4, 2, BRASS[3]))
    snail = f.grid("....f.f\n.ss..ff\nsSss.ff\nssSsfff\n.fffff.", {"s": HEARTH[1], "S": HEARTH[3], "f": CREAM[3]}, 5, 15)
    return f.end(rungs + rails + [wheels, snail], (10, 46.6, 7, 1.2))


def seed_counter() -> np.ndarray:
    """The shop: brass scales that can weigh a single seed, packets in a rack, a bell, two golden mangoes."""
    f = Room(5, 2)
    front = pixel.new(f.w, f.h)
    for x in range(5, 74, 12):
        for dx, dy in ((4, 0), (3, 1), (4, 1), (5, 1), (2, 2), (4, 2), (6, 2), (3, 3), (4, 3), (5, 3), (4, 4)):
            pixel.put(front, x + dx, 22 + dy, FERN[4])
    scale = f.grid(".....B.....\nbbbbbBbbbbb\nd....b....d\nbbb..b..bbb\n.b...b...b.\n....bbb....\n...bbbbb...", {"b": BRASS[2], "B": BRASS[4], "d": BRASS[1]}, 5, 7)
    rack = [f.paint((24 + k * 5, 7 + k % 2, 4, 7, "#fff4d8"), (24 + k * 5, 7 + k % 2, 4, 2, c), (25 + k * 5, 10 + k % 2, 2, 2, d))
            for k, (c, d) in enumerate(((FERN[2], AMBER[2]), (HEARTH[2], RED[2]), (ORCHID[2], ORCHID[1]), (CYAN[1], FERN[2])))]
    tray = f.paint((22, 13, 23, 4, REED[2]), (22, 13, 23, 1, REED[4]), (22, 16, 23, 1, REED[1]))
    book = f.merge([f.paint((49, 12, 12, 5, "#fffaf0"), (55, 12, 1, 5, CREAM[1]), (49, 17, 12, 1, JUNGLE[2])), f.scribble(50, 13, 5, 2), f.scribble(57, 13, 4, 2)])
    chime = f.paint((64, 12, 5, 3, BRASS[2]), (64, 12, 2, 2, BRASS[4]), (66, 11, 1, 1, BRASS[3]), (63, 15, 7, 1, BRASS[1]))
    mangoes = []
    for x, y in ((73, 15), (75.4, 12.4)):
        skin = f.oval(x, y, 2.6, 2.2)
        mangoes.append(f.fill((skin, AMBER[2]), (skin & (f.xx > x) & (f.yy > y), HEARTH[2]), (f.oval(x - 0.6, y - 0.6, 1.4, 1), AMBER[4])))
    return f.end([f.bench(1, 12, 78, 7, "wood", "fern"), f.layer(front, line=False), scale, *rack, tray, book, chime, *mangoes])


def seedling_table(frame: int) -> np.ndarray:
    """The nursery. The sign says SHH. All of them lean toward the brass horn, in case somebody whispers."""
    f = Room(4, 2)
    layers = [f.bench(1, 17, 62, 7, "bamboo"), f.paint((5, 10, 40, 3, WOOD[3]), (5, 10, 40, 1, WOOD[4]), (5, 12, 40, 1, WOOD[1]), (7, 13, 2, 5, WOOD[2]), (41, 13, 2, 5, WOOD[1]))]
    for row, y in enumerate((10, 20)):
        for k in range(6):
            x = 7 + k * 6 + row * 2
            cup = (CLAY[2], HEARTH[3], CREAM[2], TEAL[2])[(k + row * 2) % 4]
            layers.append(f.paint((x, y - 2, 4, 4, cup), (x, y - 2, 4, 1, EARTH[1]), (x, y - 1, 1, 3, blend(cup, "#fffaf0", 0.35))))
            lean, kind = 1 + ((frame + k + row) % 4 == 0), (k * 3 + row) % 4
            sprout, high = pixel.new(f.w, f.h), (3, 4, 5, 3)[kind]
            for j in range(high):
                pixel.put(sprout, x + 1 + (lean if j > high // 2 else 0), y - 3 - j, FERN[1])
            top, tip = y - 3 - high, x + 1 + lean
            for dx, dy, color in ((-1, 0, FERN[2]), (1, 0, FERN[3]), (0, 0, FERN[2]), (-1, -1, FERN[3]), (1, -1, FERN[4])) + (((0, -1, ORCHID[3]),) if kind == 2 else ()):
                pixel.put(sprout, tip + dx, top + dy, color)
            layers.append(f.layer(sprout))
    horn = f.shape([(47, 8), (58, 3), (60, 13), (48, 11)])
    layers += [f.limb([(50, 10), (52, 14), (52, 18)], [2, 2, 2], "wood"), f.fill((horn, BRASS[2]), (horn & (f.yy < 7), BRASS[4]), (horn & (f.yy > 10), BRASS[1]), (f.oval(58.6, 8, 1.8, 4.6), BRASS[0]))]
    layers += [f.paint((49, 20, 13, 7, "#fffaf0"), (49, 26, 13, 1, CREAM[1])), f.words("SHH", 50, 21, JUNGLE[2])]
    return f.end(layers, (34, 30.4, 30, 1.6))


def whisper_stool() -> np.ndarray:
    """Sorrel sits here at closing time and tells them how the day was."""
    f = Room(1, 1)
    return f.end([f.paint((3, 9, 2, 6, WOOD[2]), (11, 9, 2, 6, WOOD[1]), (7, 10, 2, 5, WOOD[1])), f.fill((f.oval(8, 7.6, 6, 3), WOOD[1]), (f.oval(8, 6.6, 6, 3), FERN[2]), (f.oval(7, 6, 3.4, 1.4), FERN[3]))], (9, 14.4, 7, 1.6))


def care_shelf() -> np.ndarray:
    """The clinic's shelf: drops, bandages, a mortar, and a jar of brass-pollen with one spoonful left in it."""
    f = Room(2, 2)
    layers = [f.paint((1, 14, 30, 2, WOOD[3]), (1, 14, 30, 1, WOOD[4]), (1, 24, 30, 2, WOOD[3]), (1, 24, 30, 1, WOOD[4]))]
    for x, r in ((3, TEAL), (8, ORCHID), (13, FERN)):
        layers.append(f.paint((x, 8, 4, 6, r[2]), (x, 8, 1, 6, r[3]), (x + 1, 6, 2, 2, CREAM[2]), (x + 1, 10, 3, 2, "#fffaf0")))
    for x, y in ((19, 11), (24, 11), (21, 8)):
        layers.append(f.fill((f.oval(x + 2, y + 1.6, 2.6, 2.2), "#fffaf0"), (f.oval(x + 2, y + 1.6, 1, 0.8), CREAM[1])))
    layers.append(f.fill((f.oval(7, 20, 4.4, 4) & (f.yy >= 20), STONE[3]), (f.box(3, 19, 9, 2), STONE[4])))
    layers.append(f.limb([(8, 19), (11, 15.6)], [1.8, 1.8], "wood"))
    layers.append(f.paint((17, 17, 10, 7, "#bcd9cf"), (17, 17, 2, 7, "#f4fffa"), (19, 23, 5, 1, BRASS[3]), (20, 22, 2, 1, BRASS[4]), (17, 16, 10, 1, BRASS[2]), (26, 18, 1, 6, "#8fb8ae")))
    return f.end(layers)


def leaf_chart() -> np.ndarray:
    """An eye chart, but for leaves: large ones above, and at the bottom a line that only Sorrel can read."""
    f = Room(2, 2)
    layers = [f.paper(5, 5, 22, 21), f.paint((4, 4, 24, 2, WOOD[3]), (4, 4, 24, 1, WOOD[4]), (4, 25, 24, 1, WOOD[2])), leaf(f, 11, 13, -18, 11, 2.8, JUNGLE)]
    layers += [f.grid(".gg\nggg\ngg.", {"g": JUNGLE[3]}, x, 15, line=False) for x in (9, 15, 21)]
    layers += [f.grid(".g\ngg", {"g": JUNGLE[3]}, x, 19, line=False) for x in (8, 12, 16, 20, 24)]
    layers.append(f.dots([(x, 23, JUNGLE[3]) for x in range(8, 25, 2)]))
    return f.end(layers)


def clinic_cot() -> np.ndarray:
    """The cot is for people. But the little palm was so tired, and nobody had the heart."""
    f = Room(2, 2)
    b = BAMBOO
    bed = f.paint((1, 12, 30, 14, CREAM[3]), (1, 12, 30, 1, "#fffdf6"), (1, 25, 30, 1, CREAM[1]))
    quilt = f.paint((14, 11, 17, 15, TEAL[2]), (14, 11, 17, 1, TEAL[3]), (14, 12, 3, 14, "#fffaf0"), (17, 16, 14, 1, TEAL[3]), (17, 21, 14, 1, TEAL[3]), (30, 12, 1, 14, TEAL[1]))
    pillow = f.paint((2, 13, 8, 9, "#fffaf0"), (2, 21, 8, 1, CREAM[1]), (9, 14, 1, 7, CREAM[2]))
    frame = f.paint((0, 26, 32, 2, b[2]), (0, 26, 32, 1, b[4]), (1, 28, 2, 3, b[1]), (29, 28, 2, 3, b[1]))
    patient = [leaf(f, 10, 18, a, n, 1.8, FERN) for a, n in ((-178, 9), (155, 8), (-150, 9), (-118, 9), (-85, 8))]
    return f.end([bed, frame, pillow, f.limb([(10, 18), (15, 18)], [2.6, 2.6], "wood"), *patient, quilt], (17, 30.4, 15, 1.4))


def clinic_screen() -> np.ndarray:
    """Three frames of reed cloth. The painted leaf means: here nobody taps on the glass."""
    f = Room(2, 2)
    layers = []
    for k, x in enumerate((1, 11, 21)):
        y, h = 3 + k % 2 * 2, 25 - k % 2
        cloth = f.box(x, y, 9, h)
        edge_light, edge_dark = cloth & ((f.xx == x) | (f.yy < y + 2)), cloth & ((f.xx == x + 8) | (f.yy > y + 22))
        layers.append(f.fill((cloth, CREAM[3]), (cloth & ((f.xx + f.yy) % 4 == 0), CREAM[2]), (edge_light, BAMBOO[3]), (edge_dark, BAMBOO[1])))
        layers.append(f.paint((x, y + 24, 2, 4, BAMBOO[2]), (x + 7, y + 24, 2, 4, BAMBOO[1])))
    layers.append(leaf(f, 16, 21, -90, 12, 3, FERN))
    return f.end(layers, (17, 30, 15, 1.4))


def overdue_tree() -> np.ndarray:
    """A packet that somebody brought back eleven years late. By then it was no longer a packet. The card still hangs on it."""
    f = Room(3, 4)
    trunk = f.limb([(23, 52), (22, 42), (25, 32), (22, 22)], [7, 5.4, 4.4, 3.4], "wood")
    arms = [f.limb([(24, 36), (34, 28), (37, 22)], [3, 2.4, 1.8], "wood"), f.limb([(22, 40), (12, 32), (9, 26)], [2.8, 2.2, 1.6], "wood")]
    crown = [leaf(f, x, y, a, n, w, FERN, t) for x, y, a, n, w, t in (
        (22, 24, -170, 19, 5, 1), (24, 24, -8, 20, 5, 1), (22, 22, -140, 20, 5.4, 1), (24, 22, -42, 20, 5.4, 1), (9, 27, 150, 9, 3, 2), (37, 23, 25, 10, 3.2, 2),
        (22, 20, -115, 19, 5, 2), (25, 20, -64, 19, 5, 2), (10, 28, -120, 10, 3, 2), (36, 24, -70, 11, 3.2, 2), (23, 23, -90, 16, 4.6, 2))]
    fruit = [f.fill((f.oval(x, y, 2.4, 2.8), HEARTH[2]), (f.oval(x - 0.6, y - 1, 1, 1), AMBER[3])) for x, y in ((15, 31), (32, 32), (27, 28))]
    card = f.merge([f.fill((f.stroke((36, 27), (38, 36)), CANVAS[3])), f.paint((34, 36, 9, 12, "#fff4d8"), (34, 36, 9, 3, FERN[1]), (34, 47, 9, 1, CREAM[1])), f.scribble(36, 41, 6, 3)])
    tub = f.drum(23, 52, 13, 4.4, 8, "wood", EARTH[1], (3, 7), "brass")
    crack = f.dots([(16, 57, WOOD[0]), (17, 58, WOOD[0]), (17, 59, WOOD[0]), (18, 60, WOOD[0])])
    return f.end([tub, trunk, *arms, *crown, *fruit, card, crack], (27, 62, 18, 1.8))


def gear_rack() -> np.ndarray:
    """What the Seedhouse grows for travelers: a staff that has not quite finished, a robe, plate of ceiba bark."""
    f = Room(3, 2)
    pole = f.paint((1, 4, 46, 2, BAMBOO[2]), (1, 4, 46, 1, BAMBOO[4]), (2, 6, 2, 24, BAMBOO[2]), (44, 6, 2, 24, BAMBOO[1]), (0, 29, 6, 2, BAMBOO[1]), (42, 29, 6, 2, BAMBOO[1]))
    robe = f.cloth([(18, 8), (12, 12), (10, 20), (14, 21), (13, 28), (27, 28), (26, 21), (30, 20), (28, 12), (22, 8)], "fern", folds=[((17, 18), (16, 27)), ((23, 18), (24, 27))], lights=[((15, 12), (15, 18))])
    trim = f.paint((14, 26, 12, 1, AMBER[3]), (19, 9, 2, 16, AMBER[3]), (19, 7, 2, 2, BRASS[3]), line=False)
    bark = f.cloth([(33, 9), (42, 9), (43, 18), (40, 25), (35, 25), (32, 18)], "jungle_bark", folds=[((36, 10), (35, 23)), ((40, 11), (39, 22))], lights=[((34, 11), (34, 18))])
    knot = f.fill((f.oval(37.5, 16, 2.2, 2.4), AMBER[2]), (f.oval(37, 15.4, 1, 1), AMBER[4]))
    staff = [f.limb([(8, 30), (7, 18), (8, 7)], [2.2, 2.2, 2], "wood"), leaf(f, 8, 8, -120, 8, 2.2, FERN), leaf(f, 8, 8, -50, 7, 2, FERN), leaf(f, 7, 15, 200, 5, 1.6, FERN)]
    return f.end([pole, robe, trim, bark, knot, *staff], (25, 30.4, 21, 1.4))


def watering_can() -> np.ndarray:
    f = Room(1, 1)
    can = f.fill((f.box(4, 6, 7, 8), CYAN[1]), (f.box(4, 6, 2, 8), CYAN[2]), (f.box(4, 6, 7, 1), CYAN[3]), (f.box(4, 13, 7, 1), CYAN[0]))
    return f.end([f.limb([(5, 11), (1.6, 6)], [1.8, 1.6], "cable_cyan"), f.limb([(9, 6), (13, 6), (13, 11), (10, 12)], [1.2] * 4, "cable_cyan"), can, f.paint((0, 4, 3, 2, BRASS[3]))], (8, 14.4, 6, 1.4))


# The Low Branch --------------------------------------------------------------------------------------

def tree_rings() -> np.ndarray:
    """The floor of the inn is one slice of the tree. Four paper flags stand in it: somebody has begun to count."""
    f = Room(8, 8)
    r = RINGS
    cx, cy = 61.0, 65.0
    a = steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx)
    d = steady.hypot(f.xx + 0.5 - cx, (f.yy + 0.5 - cy) * 1.12) + steady.sin(a * 3 + 0.6) * 1.8 + steady.sin(a * 5) * 0.9
    img = pixel.new(f.w, f.h)
    soft, clear = blend(r[2], r[1], 0.45), blend(r[2], r[1], 0.85)
    at = 3.0
    for k in range(17):
        ring = np.abs(d - at) < 0.62
        gaps = np.mod(np.floor((a + 4) * 4 + k * 1.7), 9) == 0
        pixel.paint(img, ring & ~gaps, clear if k % 4 == 1 else soft)
        at += (3.2, 3.8, 2.6, 4.2, 3.0)[k % 5]
    pixel.paint(img, d < 1.8, r[1])
    for turn, near, far in ((0.5, 5, 24), (2.7, 9, 36), (-1.9, 4, 20), (-0.6, 30, 50)):  # cracks from the heart outward
        p = lambda t, bend: (cx + float(steady.cos(turn + bend)) * t, cy + float(steady.sin(turn + bend)) * t * 0.9)
        pixel.paint(img, f.stroke(p(near, 0), p((near + far) / 2, 0.05)) | f.stroke(p((near + far) / 2, 0.05), p(far, 0)), r[1])
    layers = [img]
    for x, y, color in ((68, 60, RED[2]), (84, 48, CYAN[2]), (38, 84, AMBER[2]), (100, 82, ORCHID[2])):
        layers.append(f.merge([f.paint((x, y - 7, 1, 8, WOOD[1]), line=False), f.paint((x + 1, y - 7, 5, 4, color), (x + 1, y - 7, 5, 1, "#fffaf0"), line=False)]))
    return f.raw(layers)


def low_branch() -> np.ndarray:
    """The branch that gave the inn its name comes in through one wall. Nobody had the heart to argue with it, so
    somebody planed the top flat and called it a counter."""
    f = Room(8, 3)
    limb = f.limb([(0, 36), (24, 35), (52, 34), (84, 33), (100, 30), (113, 22), (120, 12)], [15, 14, 13, 12, 9, 6, 3.4], "jungle_bark", lit=2, dark=3)
    bark = pixel.new(f.w, f.h)
    solid = limb[..., 3] == 255
    pixel.paint(bark, solid & ((f.xx + f.yy * 3) % 17 < 4) & (f.yy % 3 == 1) & (f.yy > 32), BARK[1])
    pixel.paint(bark, solid & ((f.xx * 2 + f.yy * 5) % 29 < 5) & (f.yy > 31) & (f.yy < 38), BARK[3])
    twig = [f.limb([(96, 32), (106, 34), (114, 31)], [4, 3, 2], "jungle_bark"), f.limb([(108, 27), (103, 16), (105, 8)], [3.4, 2.6, 1.6], "jungle_bark")]
    leaves = [leaf(f, x, y, a, n, w, FERN, t) for x, y, a, n, w, t in (
        (120, 12, -30, 8, 2.6, 2), (119, 13, -150, 10, 3, 1), (120, 11, -95, 10, 3, 2), (105, 9, -150, 10, 3, 2), (105, 8, -60, 9, 2.8, 2), (104, 14, 190, 9, 2.6, 1), (113, 31, 10, 11, 3, 2), (112, 32, 60, 10, 2.8, 1),
        (114, 21, 15, 10, 2.8, 1), (115, 20, -60, 8, 2.4, 2))]
    plank = f.paint((8, 23, 80, 6, WOOD[3]), (8, 23, 80, 1, WOOD[4]), (20, 26, 22, 1, WOOD[2]), (52, 25, 18, 1, WOOD[2]), (8, 29, 80, 3, WOOD[2]), (8, 31, 80, 1, WOOD[1]))
    moss = f.fill((((f.oval(94, 28, 7, 3) | f.oval(3, 30, 5, 3)) & solid), MOSS[2]), (f.oval(92, 27, 4, 1.4) & solid, MOSS[3]))
    props = f.paint((14, 41, 4, 7, BARK[2]), (14, 41, 1, 7, BARK[3]), (78, 38, 4, 10, BARK[2]), (78, 38, 1, 10, BARK[3]))
    book = f.merge([f.paint((44, 22, 14, 6, "#fffaf0"), (50, 22, 1, 6, CREAM[1]), (44, 28, 14, 1, ORCHID[1])), f.scribble(45, 23, 5, 2), f.scribble(52, 23, 5, 2)])
    chime = f.paint((64, 22, 6, 3, BRASS[2]), (64, 22, 2, 2, BRASS[4]), (66, 20, 2, 2, BRASS[3]), (63, 25, 8, 1, BRASS[1]))
    jug = f.fill((f.oval(18, 21, 4, 4.4), CYAN[1]), (f.oval(17, 20, 2.2, 2.6), CYAN[2]), (f.box(16, 14, 4, 4), CYAN[1]), (f.box(16, 14, 4, 1), CYAN[3]))
    flowers = [f.grid(".p.\npyp\n.p.", {"p": p, "y": AMBER[3]}, x, y) for x, y, p in ((14, 9, ORCHID[3]), (18, 8, HEARTH[3]), (16, 11, "#fffaf0"))]
    cups = f.merge([f.paint((x, 23, 4, 4, c), (x, 23, 4, 1, "#fffaf0"), (x + 3, 24, 1, 3, d)) for x, c, d in ((26, HEARTH[3], HEARTH[2]), (32, FERN[3], FERN[2]))])
    # A cord that is tied to the branch at one end. The other end is tied to the innkeeper.
    cord = f.limb([(74, 24), (76, 34), (72, 41), (77, 45)], [1.6] * 4, "red")
    return f.end([props, *twig, limb, f.layer(bark, line=False), moss, plank, jug, *flowers, cups, book, chime, cord, *leaves], (52, 46.4, 44, 1.6))


QUILTS = {"orchid": (ORCHID[1], ORCHID[2], ORCHID[4]), "teal": (TEAL[1], TEAL[2], CREAM[3]), "hearth": (HEARTH[1], HEARTH[2], AMBER[3]), "fern": (FERN[1], FERN[2], CREAM[3])}


def bunk(low: str, high: str, lift: int) -> np.ndarray:
    """Two beds, one over the other. `lift` moves the upper one: no two in this house are level, and the guests choose."""
    f = Room(2, 3)
    r = WOOD

    def bed(y: int, quilt: str) -> np.ndarray:
        dark, mid, trim = QUILTS[quilt]
        return f.merge([f.paint((2, y, 28, 10, CREAM[3]), (2, y + 9, 28, 1, CREAM[1])), f.paint((4, y + 1, 8, 6, "#fffaf0"), (4, y + 6, 8, 1, CREAM[1])),
                        f.paint((13, y, 17, 10, mid), (13, y, 2, 10, trim), (15, y + 4, 15, 1, trim), (13, y + 9, 17, 1, dark), (29, y, 1, 10, dark)),
                        f.paint((1, y + 10, 30, 4, r[2]), (1, y + 10, 30, 1, r[4]), (1, y + 13, 30, 1, r[1]))])

    top = 8 + lift
    posts = f.paint((0, 2 + lift, 3, 45 - lift, r[2]), (0, 2 + lift, 1, 45 - lift, r[4]), (29, 2 + lift, 3, 45 - lift, r[2]), (31, 2 + lift, 1, 45 - lift, r[1]))
    dim = f.paint((3, top + 14, 26, 32 - top - 12, "#4a3230"), line=False)
    ladder = f.merge([f.paint((22, top + 8, 2, 38 - top, BAMBOO[3]), (28, top + 8, 2, 38 - top, BAMBOO[2])), f.paint(*[(22, y, 8, 1, BAMBOO[4]) for y in range(top + 12, 45, 5)], line=False)])
    return f.end([dim, bed(31, low), bed(top, high), posts, ladder], (18, 46.4, 15, 1.4))


def hammock(ramp: list[str], sag: int, guest: bool = False) -> np.ndarray:
    """A hammock between two living posts. In one of them lies the first guest of the evening, or the last of the morning."""
    f = Room(3, 2)
    y = 8 + sag
    post = lambda x, light: f.merge([f.limb([(x, 30), (x, 3)], [3.6, 3], "tree_wall"), leaf(f, x, 4, light, 8, 2, FERN), leaf(f, x, 6, -90, 6, 1.8, FERN)])
    cloth = f.shape([(6, y - 2), (13, y + 3), (24, y + 6), (35, y + 3), (42, y - 2), (39, y + 8), (32, y + 13), (24, y + 14), (16, y + 13), (9, y + 8)])
    bow = (np.abs(f.xx - 23.5) ** 2) / 46
    lane = np.floor((f.yy + bow - y) / 2).astype(int)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, cloth, ramp[2])
    pixel.paint(img, cloth & (lane % 3 == 1), CREAM[3])
    pixel.paint(img, cloth & ~pixel.shift(cloth, 0, -2), ramp[1])
    cords = f.fill((f.stroke((2, y - 4), (7, y)) | f.stroke((46, y - 4), (41, y)) | f.stroke((2, y - 4), (8, y + 5)) | f.stroke((46, y - 4), (40, y + 5)), CANVAS[3]))
    fringe = f.dots([(x, y + 14 + x % 4 // 2, CREAM[3]) for x in range(17, 32, 2)])
    layers = [post(3, -20), post(45, 200), cords]
    if guest:
        s = RAMP["skin_tan"]
        body = f.fill((f.oval(22, y + 4, 12, 4.4), BLUE[2]), (f.oval(20, y + 2.6, 8, 2), BLUE[3]))
        hat = f.merge([f.paint((12, y - 8, 7, 5, REED[3]), (17, y - 8, 2, 5, REED[2]), (12, y - 5, 7, 2, RED[2])), f.paint((7, y - 3, 17, 2, REED[4]), (8, y - 1, 15, 1, REED[2]))])
        feet = f.merge([f.paint((x, y - 5 + k, 3, 8, s[2]), (x, y - 5 + k, 1, 8, s[3]), (x, y - 5 + k, 3, 1, s[3])) for k, x in enumerate((31, 35))])
        layers += [feet, body, hat]
    else:
        layers.append(f.paint((10, y - 1, 8, 4, "#fffaf0"), (10, y + 2, 8, 1, CREAM[1])))
    return f.end(layers + [f.layer(img), fringe], (25, 30.4, 18, 1.6))


def balcony() -> np.ndarray:
    """The finest view in Fernhollow, from two branches up. Where the railing ought to be hangs one rope,
    and on the rope a small board: SOON."""
    f = Room(4, 2)
    hole = f.oval(32, 18, 27, 15) & (f.yy < 18) | f.box(5, 17, 54, 15)
    ring = f.oval(32, 17, 31, 17) & (f.yy < 18) | f.box(1, 17, 62, 15)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, hole, LIGHT[4])
    pixel.paint(img, hole & (f.yy > 7), MIST[3])
    for cx, top, half in ((17, 9, 13), (32, 6, 14), (48, 10, 12)):  # the three peaks
        peak = hole & (f.yy > top + np.abs(f.xx - cx) * (22 - top) / half)
        pixel.paint(img, peak, blend(JUNGLE[3], MIST[2], 0.62))
        pixel.paint(img, peak & (f.xx < cx), blend(JUNGLE[4], MIST[2], 0.6))
    pixel.paint(img, hole & (f.yy > 15 + np.floor(steady.sin(f.xx * 0.35) * 1.6 + 0.5)), MIST[2])
    pixel.paint(img, hole & (f.yy > 18 + np.floor(steady.sin(f.xx * 0.8 + 1) * 1.5 + 0.5)), FERN[2])
    pixel.paint(img, hole & (f.yy > 18 + np.floor(steady.sin(f.xx * 0.8 + 1) * 1.5 + 0.5)) & ((f.xx * 3 + f.yy * 2) % 9 < 3), FERN[3])
    pixel.paint(img, hole & (f.yy > 22 + np.floor(steady.sin(f.xx * 0.6 + 3) * 1.5 + 0.5)), FERN[1])
    pixel.paint(img, hole & (f.yy > 23 + np.floor(steady.sin(f.xx * 0.6 + 3) * 1.5 + 0.5)) & ((f.xx + f.yy * 3) % 7 < 2), FERN[2])
    pixel.paint(img, hole & f.stroke((5, 12), (58, 5)), BARK[2])  # the basket lift, far away
    pixel.paint(img, hole & f.box(40, 8, 3, 3), REED[1])
    r = TREE
    frame = ring & ~hole
    wood = f.fill((frame, r[2]), (frame & ((f.xx + f.yy // 3) % 4 == 0), r[1]), (frame & (f.xx < 4), r[3]), (frame & (f.oval(32, 16, 28.6, 16) & ~f.oval(32, 17, 27.6, 15.4)) & (f.yy < 18), r[3]))
    sill = f.paint((1, 29, 62, 3, BAMBOO[2]), (1, 29, 62, 1, BAMBOO[4]), (1, 31, 62, 1, BAMBOO[0]))
    rope = f.limb([(3, 17), (16, 21), (32, 23), (48, 21), (61, 17)], [2] * 5, "canvas")
    pegs = f.paint((2, 15, 3, 14, WOOD[2]), (2, 15, 1, 14, WOOD[4]), (59, 15, 3, 14, WOOD[2]), (59, 15, 1, 14, WOOD[4]))
    board = f.merge([f.paint((23, 22, 18, 7, WOOD[4]), (23, 28, 18, 1, WOOD[2])), f.words("SOON", 24, 23, WOOD[0])])
    sock = f.grid("rr.\nrr.\ncc.\nrrr", {"r": RED[2], "c": CREAM[3]}, 50, 22)
    return f.end([f.layer(img, line=False), wood, sill, pegs, rope, board, sock])


def night_slate() -> np.ndarray:
    """NIGHTS IN BED, it says, and below it a number that has been wiped away many times."""
    f = Room(2, 2)
    chalk, faint = "#f4f0e4", "#6b7a80"
    smear = f.fill((f.oval(16, 20.5, 10, 3.6) & ((f.xx + f.yy) % 2 == 0), faint), line=False)
    zero = f.grid(".cc.\nc..c\nc..c\nc..c\n.cc.", {"c": chalk}, 14, 18, line=False)
    return f.end([f.paint((2, 4, 28, 22, WOOD[2]), (2, 4, 28, 1, WOOD[4]), (2, 25, 28, 1, WOOD[1]), (3, 5, 26, 19, "#34444a")), f.words("NIGHTS", 5, 6, chalk), f.words("IN BED", 5, 12, chalk), smear, zero])


def key_board() -> np.ndarray:
    """The keys of rooms that have no doors. Each hangs on a leaf of another tree."""
    f = Room(2, 2)
    layers = [f.paint((2, 6, 28, 18, WOOD[2]), (2, 6, 28, 1, WOOD[4]), (2, 23, 28, 1, WOOD[1]))]
    for k, (x, y) in enumerate(((5, 8), (12, 8), (19, 8), (8, 16), (15, 16), (22, 16))):
        r = (FERN, HEARTH, ORCHID, TEAL, MOSS, AMBER)[k]
        layers.append(f.paint((x, y, 1, 4, BRASS[4]), (x, y + 2, 2, 1, BRASS[3]), line=False))
        layers.append(f.grid(".l.\nlLm\nlmm\n.m.", {"l": r[3], "L": r[3], "m": r[2]}, x + 1, y + 2, line=False))
    return f.end(layers)


def sleep_steps(back: bool) -> np.ndarray:
    """Chalk round two bare feet. By day Oriel draws in where the night went: there, and thank goodness, back."""
    f = Room(1, 1)
    foot = "cc.c..\ncc...c\n......\n.cccc.\n.cccc.\n..ccc.\n..cc..\n.ccc..\n.cc..."
    ink = {"c": "#fffaf0" if not back else CYAN[3]}
    left, right = pixel.flip(f.grid(foot, ink, 8, 7, line=False)), f.grid(foot, ink, 9, 0, line=False)
    img = f.merge([left, right])
    return img[::-1].copy() if back else img


def stump_table() -> np.ndarray:
    """Breakfast on a stump. The soup in the blue bowl is level. The bowl is not."""
    f = Room(2, 2)
    top = f.oval(16, 14, 14.4, 7)
    side = pixel.shift(top, 0, 9) | f.box(2, 14, 29, 9)
    drum = f.fill((side, TREE[2]), (side & (f.xx % 5 == 0), TREE[1]), (side & (f.xx < 6), TREE[3]), (side & (f.xx > 24), TREE[1]), (top, RINGS[3]), (top & ~f.oval(16, 14, 13, 6), BARK[2]),
                  (f.oval(16, 14, 9, 4) & ~f.oval(16, 14, 8, 3.3), RINGS[1]), (f.oval(16, 14, 4.4, 2) & ~f.oval(16, 14, 3.4, 1.3), RINGS[1]))
    bowl = f.fill((f.oval(9, 12.4, 4, 2.8), CYAN[1]), (f.oval(9, 11.4, 4, 1.8), CYAN[3]), (f.oval(9.8, 11.8, 2.8, 1), HEARTH[2]))
    bread = f.fill((f.oval(21, 11, 5, 3), RAMP["coral_gold"][1]), (f.oval(20, 10, 4, 1.8), RAMP["coral_gold"][3]), (f.stroke((19, 9), (18, 11)) | f.stroke((22, 9), (21, 11)), RAMP["coral_gold"][1]))
    mango = f.fill((f.oval(15, 17.4, 2.6, 2), AMBER[2]), (f.oval(14.4, 16.8, 1.2, 0.8), AMBER[4]))
    return f.end([drum, bowl, bread, mango, f.paint((24, 15, 3, 3, "#fffaf0"), (24, 15, 3, 1, EARTH[1]))], (18, 30, 14, 1.6))


def stump_stool() -> np.ndarray:
    f = Room(1, 1)
    top = f.oval(8, 7, 5.6, 2.8)
    side = pixel.shift(top, 0, 6) | f.box(3, 7, 11, 6)
    return f.end([f.fill((side, TREE[2]), (side & (f.xx % 4 == 0), TREE[1]), (side & (f.xx < 5), TREE[3]), (top, RINGS[3]), (f.oval(8, 7, 2.8, 1.2), RINGS[1]))], (9, 14.6, 6, 1.4))


def innkeeper_bed() -> np.ndarray:
    """Oriel's own bed: a bell on each corner, sandbags on the quilt, and nobody in it."""
    f = Room(2, 2)
    dark, mid, trim = QUILTS["fern"]
    frame = f.paint((1, 9, 30, 17, WOOD[2]), (1, 9, 30, 1, WOOD[4]), (1, 26, 30, 4, WOOD[2]), (1, 29, 30, 1, WOOD[1]))
    sheet = f.paint((3, 11, 26, 14, CREAM[3]), (3, 24, 26, 1, CREAM[1]))
    pillow = f.paint((4, 12, 8, 9, "#fffaf0"), (4, 20, 8, 1, CREAM[1]))
    quilt = f.cloth([(14, 11), (29, 11), (29, 25), (17, 25), (19, 19), (14, 17)], "fern", folds=[((20, 13), (23, 23))], lights=[((16, 12), (27, 12))])
    bags = [f.fill((f.oval(x, y, 3.4, 2.4), CANVAS[2]), (f.oval(x - 0.8, y - 0.8, 1.8, 1), CANVAS[3])) for x, y in ((21, 15), (26, 21))]
    bells = [f.merge([f.paint((x, y, 3, 3, BRASS[2]), (x, y, 1, 2, BRASS[4])), f.dots([(x + 1, y + 3, BRASS[1])])]) for x, y in ((0, 5), (29, 5), (0, 26), (29, 26))]
    posts = f.paint((1, 3, 1, 7, WOOD[3]), (30, 3, 1, 7, WOOD[3]))
    return f.end([posts, frame, sheet, pillow, quilt, *bags, *bells], (17, 30.6, 15, 1.2))


def sway_lamp(lit: bool, frame: int) -> np.ndarray:
    """A pod on a long cord. It is the only thing in the house that hangs straight."""
    f = Room(1, 2)
    dx = (0, 1, 0, -1)[frame]
    if lit:
        return f.raw([f.rays(8 + dx, 19.5, 7, frame, CYAN[2]), pod(f, 4 + dx, 13, True)])
    return f.end([f.fill((f.stroke((8, 0), (8 + dx, 14)), BARK[2])), pod(f, 4 + dx, 13)])


def book_cart() -> np.ndarray:
    """Packets that want to go back on their shelf. A frog has taken out the top one."""
    f = Room(2, 2)
    w = WOOD
    packs = []
    for row, y in enumerate((8, 18)):
        x = 4
        for k in range(6):
            wide, high = 3 + (k + row) % 2, 6 + (k * 3 + row) % 2
            color = (FERN[1], HEARTH[1], REED[2], ORCHID[1], TEAL[1], MOSS[1])[(k * 5 + row * 2) % 6]
            packs.append(f.paint((x, y + 7 - high, wide, high, color), (x, y + 7 - high, 1, high, blend(color, "#fffaf0", 0.3)), (x, y + 2, wide, 2, "#fff4d8"), line=False))
            x += wide
    frame = f.paint((2, 15, 28, 2, w[3]), (2, 15, 28, 1, w[4]), (2, 25, 28, 2, w[3]), (2, 25, 28, 1, w[4]), (2, 5, 2, 22, w[3]), (28, 5, 2, 22, w[2]))
    back = f.paint((3, 8, 26, 17, "#5a4038"))
    wheels = [f.fill((f.oval(x, 28.4, 2.8, 2.8), BRASS[1]), (f.oval(x, 28.4, 1.2, 1.2), BRASS[4])) for x in (6.5, 25.5)]
    frog = f.grid(".k...k.\nggg.ggg\n.ggggg.\ngGGGGGg\nggGGGgg", {"g": FERN[2], "G": MOSS[4], "k": WOOD[0]}, 19, 3)
    return f.end([back, *packs, frame, *wheels, frog], (18, 30.6, 14, 1.2))


def floor_strip(side: str) -> np.ndarray:
    """The border of the bamboo floor, for corners that lie beside a wall."""
    f = Room(1, 1)
    b = BAMBOO
    if side == "left":
        return f.paint((0, 0, 1, 16, b[0]), (1, 0, 1, 16, b[3]), (2, 0, 1, 16, b[1]), line=False)
    if side == "right":
        return f.paint((15, 0, 1, 16, b[0]), (14, 0, 1, 16, b[3]), (13, 0, 1, 16, b[1]), line=False)
    return f.paint((0, 13, 16, 1, b[1]), (0, 14, 16, 1, b[3]), (0, 15, 16, 1, b[0]), line=False)


# The Keepers' Hall -----------------------------------------------------------------------------------

STRINGS = (HEARTH[2], CYAN[2], ORCHID[2], FERN[3], AMBER[2], RED[2], TEAL[2], DAWN[2])


def knots(f: Room, x: int, y: int, long: int, color: str, count: int) -> np.ndarray:
    """A string that says who has it now. The household is in the color, the person in the number of knots."""
    img = pixel.new(f.w, f.h)
    pixel.rect(img, x, y, 1, long, color)
    for k in range(count):
        pixel.rect(img, x - 1, y + 2 + k * 3, 3, 2, color)
        pixel.put(img, x - 1, y + 2 + k * 3, blend(color, "#fffaf0", 0.5))
    pixel.put(img, x + 1, y + long, color)
    return f.layer(img)


def long_table() -> np.ndarray:
    """Ten tiles of one plank. Each tool on it has its string hanging over the edge, so that everybody can read
    from the door who borrowed what."""
    f = Room(10, 2)
    w = WOOD
    legs = f.paint(*[(x, 22, 8, 9, STONE[2]) for x in (8, 76, 144)], *[(x, 22, 2, 9, STONE[3]) for x in (8, 76, 144)], *[(x + 6, 22, 2, 9, STONE[1]) for x in (8, 76, 144)], *[(x, 22, 8, 1, STONE[4]) for x in (8, 76, 144)])
    top = f.paint((1, 5, 158, 14, w[3]), (1, 5, 158, 1, w[4]), (1, 19, 158, 4, w[2]), (1, 19, 158, 1, w[4]), (1, 22, 158, 1, w[1]), (158, 5, 1, 14, w[2]))
    marks = f.paint(*[(x, y, n, 1, blend(w[3], w[2], 0.6)) for x, y, n in ((6, 9, 18), (40, 7, 12), (60, 15, 22), (98, 9, 14), (126, 14, 20), (30, 16, 10))], line=False)
    carve = f.paint(*[(x, 20, 3, 1, w[1]) for x in range(6, 156, 8)], line=False)
    stick = lambda a, b, wide=2.0, ramp="wood": f.limb([a, b], [wide, wide], ramp)
    tools = [
        # A mallet, a trowel, three chisels in order, a brush, a level, shears, a saw, a lantern, a bucket of pegs.
        stick((10, 14), (18, 10), 1.8), f.paint((16, 6, 6, 6, WOOD[1]), (16, 6, 6, 1, WOOD[3])),
        f.fill((f.shape([(27, 7), (36, 10), (27, 14)]), STEEL[2]), (f.shape([(27, 7), (36, 10), (27, 10)]), STEEL[3])), stick((24, 10), (27, 10), 2.4, "rust"),
        *[f.merge([f.paint((44 + k * 5, 6, 2, 5, STEEL[2]), (44 + k * 5, 6, 1, 5, STEEL[3])), f.paint((44 + k * 5, 11, 2, 5, HEARTH[1]), (44 + k * 5, 11, 1, 5, HEARTH[2]))]) for k in range(3)],
        f.merge([f.paint((66, 9, 9, 3, WOOD[1]), (66, 9, 9, 1, WOOD[3])), f.paint((66, 12, 9, 3, CREAM[3]), *[(x, 13, 1, 2, CREAM[1]) for x in (67, 69, 71, 73)])]),
        f.merge([f.paint((82, 9, 16, 4, BRASS[2]), (82, 9, 16, 1, BRASS[4])), f.paint((88, 10, 4, 2, CYAN[3]), (90, 10, 1, 2, "#ffffff"), line=False)]),
        f.limb([(104, 7), (112, 12)], [1.8, 1.8], "steel"), f.limb([(104, 13), (112, 8)], [1.8, 1.8], "steel"), f.fill((f.oval(115, 8, 2.6, 2) & ~f.oval(115, 8, 1.2, 0.8), RED[2]), (f.oval(115, 13, 2.6, 2) & ~f.oval(115, 13, 1.2, 0.8), RED[2])),
        f.merge([f.fill((f.shape([(122, 9), (136, 8), (136, 12), (122, 15)]), STEEL[2])), f.dots([(x, 14 - (x - 122) // 5, STEEL[0]) for x in range(123, 136, 2)]), f.paint((135, 7, 5, 6, WOOD[2]), (137, 9, 1, 2, WOOD[0]))]),
        f.merge([f.paint((146, 6, 6, 9, CYAN[1]), (147, 7, 4, 7, CYAN[3]), (146, 5, 6, 1, BRASS[3]), (146, 15, 6, 1, BRASS[2])), f.fill((f.stroke((147, 4), (149, 2)) | f.stroke((149, 2), (151, 4)), BRASS[1]))]),
    ]
    strings = [knots(f, x, 17, n, STRINGS[k], c) for k, (x, n, c) in enumerate(((13, 11, 2), (28, 9, 1), (50, 13, 3), (70, 10, 2), (90, 12, 3), (108, 9, 1), (130, 11, 2), (149, 13, 3)))]
    return f.end([legs, top, marks, carve, *tools, *strings], (84, 30.6, 76, 1.4))


def rota() -> np.ndarray:
    """The most sacred writing in High Ceiba: whose turn it is. A knotted string marks today."""
    f = Room(4, 2)
    layers = [f.paint((1, 2, 62, 25, WOOD[2]), (1, 2, 62, 1, WOOD[4]), (1, 26, 62, 1, WOOD[1]), (3, 4, 58, 21, "#fff4d8"), (3, 24, 58, 1, "#dcc49a")), f.words("ROTA", 24, 5, HEARTH[1])]
    lines = f.paint(*[(x, 11, 1, 13, "#dcc49a") for x in range(17, 60, 7)], *[(4, y, 56, 1, "#dcc49a") for y in (11, 17)], line=False)
    icons = {"b": ("w..\n.w.\nyyy", {"w": WOOD[2], "y": AMBER[1]}), "c": ("ccc\nccC\ncC.", {"c": CYAN[1], "C": CYAN[2]}), "p": ("s.s\nsss\n.s.", {"s": STEEL[1]}), "l": (".l.\nlLl\n.l.", {"l": AMBER[2], "L": AMBER[4]})}
    marks = []
    for row, (y, week) in enumerate(((12, "bclpbc"), (18, "pbcblc"))):
        for k, letter in enumerate(week):
            grid, ink = icons[letter]
            marks.append(f.grid(grid, ink, 19 + k * 7, y + 1, line=False))
        who = (FERN, ORCHID)[row]
        marks.append(f.grid(".hh.\n.ss.\nrrrr", {"h": (WOOD[1], "#d3d2d8")[row], "s": RAMP["skin_brown"][2], "r": who[2]}, 6 + row, y + 1, line=False))
        marks.append(f.paint((11, y + 2, 4, 1, INK), line=False))
    today = f.merge([f.paint((39, 9, 7, 1, RED[2]), (39, 23, 7, 1, RED[2]), (38, 9, 1, 15, RED[2]), (45, 9, 1, 15, RED[2]), line=False), knots(f, 42, 23, 7, RED[2], 1)])
    return f.end([*layers, lines, *marks, today])


def brooms() -> np.ndarray:
    """Eight brooms, bristles up, a hand's breadth apart. The last one is half as long and has a ribbon."""
    f = Room(4, 2)
    layers = [f.paint((1, 14, 62, 2, WOOD[2]), (1, 14, 62, 1, WOOD[4]))]
    for k in range(8):
        x, small = 4 + k * 8, k == 7
        y = 10 if small else 3
        layers.append(f.paint((x, y + 6, 2, 25 - y, WOOD[3]), (x + 1, y + 6, 1, 25 - y, WOOD[1])))
        head = f.shape([(x - 0.6, y + 7), (x + 2.6, y + 7), (x + 4.4, y), (x - 2.4, y)])
        r = RAMP["straw"] if k % 2 else RAMP["thatch"]
        layers.append(f.fill((head, r[2]), (head & (f.xx % 2 == 0), r[3]), (head & (f.xx > x + 2), r[1])))
        layers.append(f.paint((x - 1, y + 5, 4, 2, ORCHID[2] if small else (HEARTH[2], JUNGLE[3])[k % 2])))
        if not small:
            layers.append(f.paint((x - 1, 15, 4, 2, BRASS[2]), (x - 1, 15, 3, 1, BRASS[4]), line=False))
    layers.append(f.grid("p.p\n.P.\np.p", {"p": ORCHID[3], "P": ORCHID[4]}, 59, 18))
    return f.end(layers)


def mending_bench() -> np.ndarray:
    """Yara's bench: a stone hand with a seam of bronze, a sun in five numbered pieces, glue, and tea for the long wait."""
    f = Room(4, 2)
    s = STONE
    hand = f.grid("....SS......\n..SSssSS....\n..SsSsSsSS..\n..SsSsSsSs..\n..SsSsSsSs.S\n..SsbsssSsSs\n..Sssbsssss.\n...sssbssss.\n....sssbss..\n....sssssd..\n....sssssd..\n...SSSSSSSS.\n...sssssddd.", {"S": s[4], "s": s[3], "d": s[2], "b": BRASS[3]}, 5, 2)
    wheel = []
    for k, (cx, cy, a0) in enumerate(((31, 12, -90), (36, 14, -20), (34, 17, 50), (27, 17, 130), (26, 13, 200))):
        a = np.degrees(steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx))
        d = steady.hypot(f.xx + 0.5 - cx, (f.yy + 0.5 - cy) * 1.25)
        piece = (d < 6.4) & (d > 1) & (np.mod(a - a0 + 36 + 720, 360) < 72)
        wheel.append(f.fill((piece, s[3]), (piece & (d > 4.6), s[4]), (piece & (d < 2.4), AMBER[2])))
    pot_ = f.merge([f.paint((44, 12, 6, 6, EARTH[2]), (44, 12, 6, 1, EARTH[4]), (45, 13, 4, 1, BRASS[3])), f.limb([(47, 13), (50, 7)], [1.6, 1.4], "wood")])
    cup = f.paint((54, 13, 5, 4, CYAN[2]), (54, 13, 5, 1, MOSS[1]), (59, 14, 1, 2, CYAN[2]), (54, 16, 5, 1, CYAN[1]))
    clamp = f.merge([f.paint((3, 13, 14, 2, IRON[2]), (3, 13, 14, 1, IRON[3]))])
    return f.end([f.bench(1, 15, 62, 7, "wood"), hand, clamp, *wheel, pot_, cup, knots(f, 56, 22, 8, FERN[3], 2)], (34, 30.4, 30, 1.4))


def mended_carving(kind: str) -> np.ndarray:
    """A stone from the temple, whole again and waiting on its trestle. The seams are bronze, and nobody hides them."""
    f = Room(2, 2)
    s = STONE
    block = f.box(3, 2, 24, 21)
    side = f.fill((f.box(27, 3, 3, 21) | f.box(5, 23, 25, 1), s[1]), line=True)
    img = f.fill((block, s[3]), (block & (f.xx < 5), s[4]), (block & (f.yy < 4), s[4]), (block & (f.yy > 21), s[2]))
    trestle = f.paint((5, 23, 3, 8, WOOD[2]), (5, 23, 1, 8, WOOD[4]), (24, 23, 3, 8, WOOD[1]), (2, 23, 28, 2, WOOD[3]), (2, 23, 28, 1, WOOD[4]), (7, 28, 18, 1, WOOD[1]))
    dark = s[1]
    art, seam = pixel.new(f.w, f.h), pixel.new(f.w, f.h)
    if kind == "sun":  # two halves of one sun, and the hands that hold them
        disc, core = f.oval(15, 10, 6, 5.4), f.oval(15, 10, 3.6, 3.2)
        pixel.paint(art, disc & ~core, dark)
        pixel.paint(art, core & (f.xx != 14) & (f.xx != 15), AMBER[2])
        for k in range(10):
            pixel.put(art, int(15 + float(steady.cos(k * 0.6283 + 0.3)) * 8.4), int(10 + float(steady.sin(k * 0.6283 + 0.3)) * 7), dark)
        for x, y in ((9, 16), (8, 15), (7, 14), (6, 13), (8, 17), (9, 18), (10, 19), (7, 16), (6, 15), (11, 19)):
            pixel.put(art, x, y, dark)
            pixel.put(art, 29 - x, y, dark)
        spots = ((5, 7), (6, 8), (7, 8), (8, 9), (9, 9), (10, 10), (11, 11), (12, 12), (13, 13), (13, 14), (14, 15), (15, 16), (16, 17), (17, 17), (18, 18), (19, 19), (20, 20), (21, 21))
    else:  # a boat on two waves
        for x, y, n in ((8, 12, 14), (9, 13, 12), (10, 14, 10)):
            pixel.rect(art, x, y, n, 1, dark)
        for k in range(7):
            pixel.rect(art, 15, 4 + k, k + 1, 1, dark if k == 6 else blend(s[3], dark, 0.45))
        pixel.rect(art, 14, 4, 1, 8, dark)
        for y in (16, 19):
            for x in range(5, 25):
                pixel.put(art, x, y + (x // 2 % 3 == 1), dark)
        spots = ((21, 3), (20, 4), (20, 5), (19, 6), (19, 7), (20, 8), (21, 9), (22, 10), (23, 10), (24, 11), (25, 11), (26, 12))
    for x, y in spots:
        pixel.put(seam, x, y, BRASS[3])
    return f.end([trestle, side, img, f.layer(art, line=False), f.layer(seam, line=False), f.paint((3, 2, 5, 2, MOSS[2]), (3, 2, 4, 1, MOSS[3]), line=False)], (17, 30.4, 15, 1.4))


def string_board() -> np.ndarray:
    """One nail for each household, one string for each thing it has borrowed. Row four has not brought back the good ladder."""
    f = Room(3, 2)
    layers = [f.paint((1, 4, 46, 5, WOOD[2]), (1, 4, 46, 1, WOOD[4]), (1, 8, 46, 1, WOOD[1]))]
    for k in range(9):
        x = 5 + k * 5 - (k > 5)
        layers.append(knots(f, x, 8, (12, 16, 10, 18, 13, 9, 17, 12, 15)[k], STRINGS[(k * 3) % 8], (2, 4, 1, 5, 3, 1, 4, 2, 3)[k]))
        layers.append(f.paint((x, 6, 1, 1, BRASS[4]), line=False))
    return f.end(layers)


def tall_stool() -> np.ndarray:
    """The youngest sits at every meeting, so somebody built a stool that brings her up to the table. It has been
    made lower four times: there was always a youngest."""
    f = Room(1, 2)
    legs = [f.limb([(4, 16), (2.6, 30)], [2.4, 2.4], "wood"), f.limb([(12, 16), (13.4, 30)], [2.4, 2.4], "wood")]
    rungs = f.paint((3, 20, 10, 2, WOOD[3]), (3, 21, 10, 1, WOOD[1]), (3, 26, 10, 2, WOOD[3]), (3, 27, 10, 1, WOOD[1]))
    seat = f.fill((f.oval(8, 16.4, 7, 2.8), WOOD[1]), (f.oval(8, 15.2, 7, 2.8), ORCHID[2]), (f.oval(7, 14.4, 4.4, 1.4), ORCHID[3]))
    return f.end([*legs, rungs, seat], (9, 30.6, 7, 1.2))


def core_stand(state: str) -> np.ndarray:
    """Two stone hands, held out. `empty` they wait, `core` they carry the Amber Core and do not close."""
    f = Room(3, 2)
    s = [STONE[0], STONE[2], STONE[3], STONE[4]]
    foot = f.paint((15, 24, 18, 7, s[2]), (15, 24, 18, 1, s[3]), (15, 25, 3, 6, s[3]), (30, 25, 3, 6, s[1]), (11, 28, 26, 3, s[2]), (11, 28, 26, 1, s[3]), (11, 30, 26, 1, s[1]), (22, 25, 4, 3, s[0]), (23, 26, 2, 1, CYAN[3]))
    moss = f.paint((12, 28, 5, 2, MOSS[2]), (12, 28, 4, 1, MOSS[3]), (31, 29, 4, 1, MOSS[2]), line=False)

    def hand(flip: int) -> tuple[np.ndarray, np.ndarray]:
        x = lambda v: v if not flip else 47 - v
        part = lambda *points, wide=3.0: f.layer(f.tone(f.limb_mask([(x(a), b) for a, b in points], [wide] * len(points)), s))
        fingers = [part((12, 19), (6, 15), (4, 10), wide=2.6), part((13, 17), (9, 11), (8, 5), wide=2.6), part((15, 17), (13, 10), (13, 4), wide=2.6), part((17, 18), (17, 12), (18, 7), wide=2.6)]
        palm = part((13, 20), (19, 23), wide=8.0)
        thumb = part((18, 21), (21, 19), (22, 16), wide=2.8)
        return f.merge(fingers), f.merge([palm, thumb])

    (behind, before), (behind_2, before_2) = hand(0), hand(1)
    core = []
    if state == "core":
        gem = f.shape([(24, 0), (31, 7), (30.4, 17), (24, 22), (17.6, 17), (17, 7)])
        fern = f.grid("..k..\nk.k.k\n.kkk.\n..k..\nk.k.k\n.kkk.\n..k..", {"k": AMBER[1]}, 22, 8, line=False)
        core = [f.fill((gem, AMBER[2]), (gem & (f.xx < 23) & (f.yy < 14), AMBER[3]), (gem & (f.xx > 26) & (f.yy > 10), AMBER[1]), (f.shape([(24, 2), (27, 6), (24, 8), (20, 6)]), AMBER[4])), fern]
    return f.end([foot, moss, behind, behind_2, *core, before, before_2], (26, 30.6, 15, 1.4))


def core_light(frame: int) -> np.ndarray:
    """The light of the Amber Core over its stand: slow, warm, like something that breathes in its sleep."""
    f = Room(4, 3)
    cx, cy = 32, 27
    d = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
    img = pixel.new(f.w, f.h)
    wide = (0, 1, 2, 1)[frame]
    pixel.paint(img, (d > 13) & (d < 17 + wide) & ((f.xx * 5 + f.yy * 9) % 11 == 0), AMBER[4])
    pixel.paint(img, (d > 17) & (d < 23 + wide) & ((f.xx * 5 + f.yy * 9) % 17 == 0), AMBER[3])
    for k in range(5):  # sparks that rise
        x, y = 16 + k * 8, 34 - (frame * 6 + k * 9) % 32
        pixel.put(img, x, y, AMBER[4])
        pixel.put(img, x, y + 1, AMBER[2])
    pixel.paint(img, f.shape([(cx - 1, cy - 8), (cx + 1.6, cy - 4), (cx - 1, cy), (cx - 3.6, cy - 4)]), AMBER[4])
    return img


def hall_window() -> np.ndarray:
    """Three openings without glass. Up here the clouds use them as well."""
    f = Room(3, 2)
    s = STONE
    layers = [f.paint((2, 3, 44, 22, s[1]), (2, 3, 44, 1, s[4]), (1, 24, 46, 2, s[3]), (1, 24, 46, 1, s[4]), (1, 25, 46, 1, s[1]))]
    img = pixel.new(f.w, f.h)
    for x in (4, 18, 32):
        hole = f.box(x, 7, 12, 17) | f.box(x + 2, 5, 8, 2)
        pixel.paint(img, hole, DAWN[3])
        pixel.paint(img, hole & (f.yy < 10), DAWN[4])
        pixel.paint(img, hole & (f.yy > 15 + np.floor(steady.sin(f.xx * 0.4) * 2 + 0.5)), MIST[3])
        pixel.paint(img, hole & (f.yy > 19 + np.floor(steady.sin(f.xx * 0.7 + 2) * 1.4 + 0.5)), MIST[2])
    for x, top in ((19, 14), (34, 12)):  # tops of other ridges
        peak = (f.yy > top + np.abs(f.xx - x - 5) * 0.8) & (f.yy < 18) & (((f.xx >= 18) & (f.xx < 30)) | ((f.xx >= 32) & (f.xx < 44))) & (np.abs(f.xx - x - 5) < 6)
        pixel.paint(img, peak, blend(JUNGLE[4], DAWN[3], 0.5))
    vine = [leaf(f, x, y, a_, n, 1.8, FERN) for x, y, a_, n in ((4, 4, 80, 8), (45, 4, 110, 9), (31, 4, 95, 7))]
    return f.end([*layers, f.layer(img, line=False), *vine])


def two_hands_banner() -> np.ndarray:
    """Woven in green and gold: one hand below, one above, and between them a sun that neither of them holds."""
    f = Room(2, 2)
    cloth = f.shape([(4, 5), (28, 5), (28, 26), (22, 29), (16, 26), (10, 29), (4, 26)])
    img = f.fill((cloth, JUNGLE[2]), (cloth & (f.xx < 6), JUNGLE[3]), (cloth & (f.xx > 25), JUNGLE[1]), (cloth & ((f.xx == 7) | (f.xx == 24)), AMBER[2]), (cloth & ((f.xx + f.yy) % 6 == 0) & (f.xx > 7) & (f.xx < 24), blend(JUNGLE[2], JUNGLE[3], 0.6)))
    hand = "o.o.o..\no.o.o.o\nooooo.o\noooooo.\n.oooo.."
    ink = {"o": AMBER[3]}
    up, down = f.grid(hand, ink, 12, 20, line=False), f.grid("\n".join(row[::-1] for row in hand.split("\n")[::-1]), ink, 13, 7, line=False)
    sun = f.fill((f.oval(16, 16, 2.8, 2.8), HEARTH[2]), (f.oval(16, 16, 1.4, 1.4), AMBER[4]), line=False)
    return f.end([img, up, down, sun, f.paint((2, 4, 28, 2, WOOD[3]), (2, 4, 28, 1, WOOD[4]))])


def ask_sign() -> np.ndarray:
    """ASK FIRST. It does not say whom."""
    f = Room(2, 2)
    return f.end([f.paint((14, 17, 4, 13, WOOD[2]), (14, 17, 1, 13, WOOD[4]), (9, 28, 14, 3, WOOD[2]), (9, 28, 14, 1, WOOD[4])), f.paint((3, 3, 26, 16, WOOD[3]), (3, 3, 26, 1, WOOD[4]), (3, 18, 26, 1, WOOD[1]), (28, 3, 1, 16, WOOD[1])),
                  f.words("ASK", 11, 5, JUNGLE[0]), f.words("FIRST", 6, 11, JUNGLE[0])], (18, 30.4, 10, 1.4))


def root_lamps(lit: bool, frame: int = 0) -> np.ndarray:
    """A root of the great tree has come through the wall. It was offered the lamps, and it holds them."""
    f = Room(3, 2)
    spots = ((9, 10), (32, 12))
    if lit:
        return f.raw([f.merge([f.rays(x + 4, y + 6.5, 7.4, (frame + k * 2) % 4, CYAN[2]), pod(f, x, y, True)]) for k, (x, y) in enumerate(spots)])
    root = [f.limb([(0, 6), (12, 9), (24, 5), (36, 10), (47, 7)], [6, 5, 5, 4, 3], "jungle_bark"), f.limb([(22, 6), (24, 14), (21, 22), (23, 28)], [4, 3.4, 2.6, 1.6], "jungle_bark"), f.limb([(40, 10), (44, 18), (43, 25)], [3, 2.4, 1.4], "jungle_bark"),
            f.limb([(6, 8), (4, 16), (6, 22)], [3, 2.2, 1.4], "jungle_bark")]
    moss = f.paint((14, 5, 6, 2, MOSS[2]), (14, 5, 5, 1, MOSS[3]), (30, 6, 4, 2, MOSS[2]), line=False)
    return f.end([*root, moss] + [pod(f, x, y) for x, y in spots])


def buckets() -> np.ndarray:
    """Large, medium, small. The cloths over their rims are folded in three, as the rota says."""
    f = Room(3, 1)
    layers = []
    for x, w, top, c in ((1, 14, 5, HEARTH), (18, 12, 7, TEAL), (33, 10, 8, ORCHID)):
        body = f.shape([(x, top), (x + w, top), (x + w - 2, 15), (x + 2, 15)])
        rim, cx = f.oval(x + w / 2, top, w / 2, 2), x + w / 2
        grip = f.oval(cx, top, w / 2 - 0.6, top - 0.6) & ~f.oval(cx, top, w / 2 - 1.6, top - 1.6) & (f.yy < top)
        layers.append(f.fill((grip, IRON[2]), line=False))
        layers.append(f.fill((body, STEEL[2]), (body & (f.xx < x + w * 0.35), STEEL[3]), (body & (f.xx > x + w * 0.7), STEEL[1]), (body & (f.yy == 12), IRON[1]), (rim, STEEL[4]), (f.oval(cx, top, w / 2 - 1.4, 1.1), "#4f8f90")))
        layers.append(f.paint((x + 3, top, 4, 6, c[2]), (x + 3, top, 1, 6, c[3]), (x + 3, top + 4, 4, 1, CREAM[3])))
    return f.end(layers, (25, 14.6, 22, 1.2))


def shoe_row() -> np.ndarray:
    """Everybody leaves their shoes at the door, from the largest to the smallest. The smallest are the straightest."""
    f = Room(3, 1)
    layers = [f.paint((1, 10, 46, 3, WOOD[3]), (1, 10, 46, 1, WOOD[4]), (1, 12, 46, 1, WOOD[1]))]
    for k, (x, w, h) in enumerate(((3, 4, 9), (12, 4, 8), (21, 3, 7), (29, 3, 6), (37, 2, 4))):
        r = (RAMP["leather"], HEARTH, FERN, BLUE, ORCHID)[k]
        for side in (0, w):
            layers.append(f.paint((x + side, 11 - h, w, h, r[2]), (x + side, 11 - h, 1, h, r[3]), (x + side + (1 if w > 2 else 0), 12 - h, max(1, w - 2), 2, r[0])))
    return f.end(layers, (25, 14, 22, 1.2))


def tea_brazier(frame: int) -> np.ndarray:
    """A kettle on a dish of coals. The meeting lasts as long as the tea, and the tea lasts as long as the meeting."""
    f = Room(2, 2)
    dish = f.drum(16, 20, 12, 4, 8, "temple_stone", "#3a1722", (5,), "copper")
    coals = f.dots([(8 + k * 2, 20 + k % 3, (HEARTH[2], AMBER[3], HEARTH[2], RED[2])[(k + frame) % 4]) for k in range(9)])
    body = f.oval(16, 14, 7.4, 5.6)
    copper = RAMP["copper"]
    kettle = f.fill((body, copper[2]), (body & (f.yy > 16), copper[1]), (f.oval(13.6, 12, 3.4, 2), copper[3]))
    handle = f.paint((10, 2, 12, 1, IRON[3]), (9, 3, 1, 8, IRON[2]), (22, 3, 1, 8, IRON[1]), line=False)
    steam = f.dots([(27 + (frame + k) % 2, 8 - (frame * 2 + k * 3) % 9, "#fffaf0") for k in range(3)])
    lid = f.paint((13, 8, 7, 2, copper[3]), (15, 6, 3, 2, BRASS[3]))
    return f.end([dish, f.layer(coals, line=False), handle, f.limb([(22, 13), (27, 9)], [2.8, 2], "copper"), kettle, lid, f.layer(steam, line=False)], (18, 30, 13, 1.4))


def cloud_wisp(frame: int) -> np.ndarray:
    """Cloud on the floor, ankle high. It has come in by the window, and it will leave by the door when it is ready."""
    f = Room(3, 1)
    dx = (0, 1, 2, 1)[frame]
    img = pixel.new(f.w, f.h)
    for cx, cy, rx, ry in ((14, 9, 11, 3), (24, 7, 10, 3), (33, 10, 11, 2.6)):
        pixel.paint(img, f.oval(cx + dx, cy, rx, ry) & ((f.xx + f.yy) % 2 == 0), MIST[3])
    for cx, cy, rx, ry in ((16, 8, 7, 1.6), (29, 8, 8, 1.6)):
        pixel.paint(img, f.oval(cx + dx, cy, rx, ry), MIST[3])
    pixel.paint(img, f.oval(21 + dx, 6.6, 5, 1), MIST[4])
    return img


# The page --------------------------------------------------------------------------------------------

def furnish(page: Page) -> None:
    glowing = []

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        """One picture, frames of one state, or states with `frames` pictures each."""
        rows = [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)]
        page.thing(name, rows, states)
        if glow:
            glowing.append(name)

    put("window", window())
    put("knot_window", knot_window())
    put("floor_light", floor_light())
    put("door_light", door_light())
    put("pod_lamp", pod_lamp())
    put("hanging_fern", hanging_fern())
    page.new_row()
    put("pod_lamp_light", *[pod_light(s, k) for s in ("steady", "flicker") for k in range(4)], states=["steady", "flicker"], frames=4, glow=True)
    for kind in ("happy", "fine", "thirsty", "mended", "new", "cactus", "orchid"):
        put("plant_" + kind, plant(kind))
    page.new_row()
    put("doormat", doormat(1))
    put("doormat_wide", doormat(2))
    put("door_posts", door_posts())
    put("door_posts_wide", door_posts(2))
    page.new_row()

    put("drawings_b", drawings(3, 40))
    put("drawings_c", drawings(2, 77))
    put("drawing_line_a", drawing_line(120))
    put("drawing_212", drawing_212())
    page.new_row()
    put("drawing_side_a", drawing_side(200))
    put("drawing_side_b", drawing_side(233))
    put("pod_stand", pod_stand())
    put("pod_stand_light", *[pod_stand_light(k) for k in range(4)], frames=4, glow=True)
    page.new_row()
    put("drawing_line_b", drawing_line(301))
    put("drawing_line_c", drawing_line(254))
    page.new_row()
    put("drawings_floor_a", drawings_floor(350))
    put("drawings_floor_b", drawings_floor(377))
    for name, ramp, mark in (("a", HEARTH, CREAM[3]), ("b", TEAL, AMBER[3]), ("c", FERN, ORCHID[4])):
        put("cushion_" + name, cushion(ramp, mark))
    put("boots", boots())
    page.new_row()
    put("drawing_table", drawing_table())
    put("drawing_pile", drawing_pile(False))
    put("drawing_pile_tall", drawing_pile(True))
    put("stone_shelf", stone_shelf())
    put("kate_bed", kate_bed())
    put("stick_dino", stick_dino())
    put("postcards", postcards())
    put("height_marks", height_marks())
    put("story_jar", story_jar())
    page.new_row()
    put("story_chair", story_chair())
    put("story_chair_front", story_chair_front())
    page.new_row()
    put("stone_shelf_light", *[stone_shelf_light(k) for k in range(4)], frames=4, glow=True)
    put("cocoa_stove", *[cocoa_stove(k) for k in range(4)], frames=4)
    page.new_row()
    put("letter_rack", *[letter_rack(k) for k in range(6)], states=["empty", "one", "two", "three", "four", "five"])
    page.new_row()

    for kind in ("leaves", "frog", "rain"):
        put("glass_roof_" + kind, glass_roof(kind))
    page.new_row()
    for k in range(2):
        put(f"seed_shelf_{'ab'[k]}", seed_shelf(k))
    page.new_row()
    put("rail_ladder", rail_ladder())
    put("seed_counter", seed_counter())
    put("gear_rack", gear_rack())
    put("care_shelf", care_shelf())
    put("leaf_chart", leaf_chart())
    put("whisper_stool", whisper_stool())
    put("watering_can", watering_can())
    page.new_row()
    put("seedling_table", *[seedling_table(k) for k in range(4)], frames=4)
    page.new_row()
    put("clinic_cot", clinic_cot())
    put("clinic_screen", clinic_screen())
    put("overdue_tree", overdue_tree())
    page.new_row()

    put("tree_rings", tree_rings())
    page.new_row()
    put("low_branch", low_branch())
    put("bunk_a", bunk("teal", "orchid", 0))
    put("bunk_b", bunk("hearth", "fern", 4))
    page.new_row()
    put("hammock_a", hammock(HEARTH, 0))
    put("hammock_b", hammock(TEAL, 3))
    put("hammock_guest", hammock(FERN, 2, True))
    page.new_row()
    put("balcony", balcony())
    put("night_slate", night_slate())
    put("key_board", key_board())
    put("sleep_steps_there", sleep_steps(False))
    put("sleep_steps_back", sleep_steps(True))
    put("stump_table", stump_table())
    put("stump_stool", stump_stool())
    page.new_row()
    put("innkeeper_bed", innkeeper_bed())
    put("book_cart", book_cart())
    put("sway_lamp", *[sway_lamp(False, k) for k in range(4)], frames=4)
    put("sway_lamp_light", *[sway_lamp(True, k) for k in range(4)], frames=4, glow=True)
    for side in ("left", "right", "low"):
        put("floor_strip_" + side, floor_strip(side))
    page.new_row()

    put("long_table", long_table())
    put("rota", rota())
    page.new_row()
    put("brooms", brooms())
    put("mending_bench", mending_bench())
    put("string_board", string_board())
    put("hall_window", hall_window())
    put("two_hands_banner", two_hands_banner())
    page.new_row()
    put("mended_sun", mended_carving("sun"))
    put("mended_boat", mended_carving("boat"))
    put("ask_sign", ask_sign())
    put("root_lamps", root_lamps(False))
    put("tall_stool", tall_stool())
    put("buckets", buckets())
    put("shoe_row", shoe_row())
    page.new_row()
    put("root_lamps_light", *[root_lamps(True, k) for k in range(4)], frames=4, glow=True)
    page.new_row()
    put("cloud_wisp", *[cloud_wisp(k) for k in range(4)], frames=4)
    page.new_row()
    put("tea_brazier", *[tea_brazier(k) for k in range(4)], frames=4)
    put("core_stand", core_stand("empty"), core_stand("core"), states=["empty", "core"])
    page.new_row()
    put("core_light", *[core_light(k) for k in range(4)], frames=4, glow=True)
    page.new_row()

    for name in glowing:
        page.info["objects"][name]["glow"] = True
