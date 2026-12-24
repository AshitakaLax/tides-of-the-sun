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


def floor_light() -> np.ndarray:
    """Green light that a window lays on the floor: loose pixels, never a paler floor."""
    f = Room(3, 2)
    patch = f.shape([(6, 1), (30, 1), (42, 30), (18, 30)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, patch & ((f.xx + f.yy * 2) % 5 == 0), LIGHT[3])
    pixel.paint(img, patch & ((f.xx + f.yy * 2) % 10 == 0) & (f.yy < 18), LIGHT[4])
    return img


def door_light() -> np.ndarray:
    """Daylight that comes in at the door."""
    f = Room(3, 2)
    patch = f.shape([(17, 32), (31, 32), (43, 6), (5, 6)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, patch & ((f.xx + f.yy * 2) % 5 == 0) & (f.yy > 13), LIGHT[4])
    pixel.paint(img, patch & ((f.xx + f.yy * 2) % 10 == 0), LIGHT[4])
    return img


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


def pod_string(lit: bool, frame: int = 0) -> np.ndarray:
    """A cable that hangs in two bows, with three pods on it."""
    f = Room(4, 2)
    spots = ((8, 7), (28, 10), (48, 7))
    if lit:
        return f.raw([f.merge([f.rays(x + 4, y + 6.5, 7.4, (frame + k) % 4, CYAN[2]), pod(f, x, y, True)]) for k, (x, y) in enumerate(spots)])
    cable = f.limb([(0, 3), (12, 8), (22, 7), (32, 11), (42, 7), (52, 8), (63, 3)], [1.4] * 7, "jungle_bark")
    return f.end([cable] + [pod(f, x, y) for x, y in spots])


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
    return f.end(layers + [sketch(f, 2 + (0 if tall else 0), top, 12, 8, 3 if tall else 11)], (10, 30, 7, 1.6))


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
    far = np.hypot(f.xx + 0.5 - 24, f.yy + 0.5 - 38)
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
    put("pod_string_light", *[pod_string(True, k) for k in range(4)], frames=4, glow=True)
    put("pod_string", pod_string(False))
    put("doormat", doormat(1))
    put("doormat_wide", doormat(2))
    put("door_posts", door_posts())
    put("door_posts_wide", door_posts(2))
    page.new_row()

    put("drawings_a", drawings(4, 1))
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

    for name in glowing:
        page.info["objects"][name]["glow"] = True
