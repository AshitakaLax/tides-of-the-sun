"""What the Tidewrights left in the woods of Mistwood Isle: waystones with small cyan lights, fallen temple
blocks in the arms of roots, an arch of the old aqueduct, the open hand and the stone frog. Also loose rocks.
Used by make_tiles_mistwood.py.

The carvings are invented for this game: a wave, a sun with a face of rays, a wheel, a leaf and an open hand.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from forest_trees import moss_on, root
from rig import Rig
from shipwright import chance, ground_shadow

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
STONE, MOSSY, CYAN, ROCK = RAMP["temple_stone"], RAMP["mossy"], RAMP["cable_cyan"], RAMP["basalt"]
GLOW = {"d": CYAN[1], "c": CYAN[2], "C": CYAN[3], "W": CYAN[4]}

WAVE = """
...####.....
..#....#....
.#..##..#...
.#.#..#.#...
.#.#....#...
.#..#..#...#
#....##...#.
#........#..
.########...
"""
SUN = """
.....#.....
.#...#...#.
..#.....#..
....###....
...#...#...
##.#.#.#.##
...#...#...
....###....
..#.....#..
.#...#...#.
.....#.....
"""
WHEEL = """
...#####...
..#..#..#..
.#...#...#.
#.#..#..#.#
#...###...#
#####.#####
#...###...#
#.#..#..#.#
.#...#...#.
..#..#..#..
...#####...
"""
LEAF = """
......###
...###..#
..#...#.#
.#...#..#
.#..#..#.
#..#...#.
#.#...#..
##..##...
.###.....
#........
"""
HAND = """
...#.#.#...
...#.#.#.#.
...#.#.#.#.
...#.#.#.#.
.#.#######.
.#.#.....#.
..##..#..#.
...#.#.#.#.
...#..#..#.
....#...#..
.....###...
"""


def carve(img: np.ndarray, x: int, y: int, rows: str, light: bool = False) -> None:
    """Cuts lines into stone: a dark groove with a lit rim below it, or a groove full of light."""
    lines = rows.strip("\n").split("\n")
    for dy, row in enumerate(lines):
        for dx, ch in enumerate(row):
            if ch != "#":
                continue
            below = dy + 1 >= len(lines) or dx >= len(lines[dy + 1]) or lines[dy + 1][dx] != "#"
            if below and img[min(y + dy + 1, img.shape[0] - 1), x + dx, 3]:
                pixel.put(img, x + dx, y + dy + 1, STONE[4] if not light else STONE[1])
    for dy, row in enumerate(lines):
        for dx, ch in enumerate(row):
            if ch == "#":
                pixel.put(img, x + dx, y + dy, (CYAN[1] if (dx + dy) % 4 else CYAN[2]) if light else STONE[1])


def block(img: np.ndarray, x: int, y: int, w: int, h: int, top: int = 4, seed: int = 0) -> None:
    """A dressed block seen from slightly above: a pale top, a front in the shade, worn corners."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    pixel.rect(img, x, y, w, h, STONE[2])
    pixel.rect(img, x, y, w, top, STONE[3])
    pixel.rect(img, x, y, w, 1, STONE[4])
    pixel.rect(img, x, y + top - 1, w, 1, mix(STONE[3], STONE[4], 0.4))
    pixel.rect(img, x, y + top, w, 1, STONE[1])
    pixel.rect(img, x, y + top, 1, h - top, STONE[3])
    pixel.rect(img, x + w - 2, y + top, 2, h - top, STONE[1])
    pixel.rect(img, x, y + h - 2, w, 2, mix(STONE[1], STONE[2], 0.35))
    pixel.rect(img, x, y + h - 1, w, 1, STONE[1])
    here = (xx >= x + 1) & (xx < x + w - 2) & (yy > y + top) & (yy < y + h - 2)
    pixel.paint(img, here & (chance(xx, yy, seed) < 7), STONE[1])
    pixel.paint(img, here & (chance(xx, yy, seed + 1) < 5), STONE[3])
    for px, py in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        img[py, px] = 0


def hang(img: np.ndarray, spots: list[tuple[int, int, int]]) -> None:
    """Little ivy: x, y and length."""
    g = RAMP["fern_leaf"]
    for x, y, n in spots:
        for k in range(n):
            px = x + k // 3 % 2
            pixel.put(img, px, y + k, g[2] if k % 3 else g[3])
            pixel.put(img, px + 1, y + k, g[1])
            if k % 4 == 1:
                pixel.put(img, px - 1, y + k, g[3])


def only_light(img: np.ndarray) -> np.ndarray:
    """The glowing pixels of a picture, as a picture of their own."""
    out = pixel.new(img.shape[1], img.shape[0])
    for shade in CYAN[1:]:
        same = (img[..., :3] == np.array(pixel.rgb(shade))).all(axis=2) & (img[..., 3] > 0)
        pixel.paint(out, same, shade)
    return out


# Waystones -----------------------------------------------------------------------------------------

def waystone(variant: int, frame: int | None = 0) -> np.ndarray:
    """A carved post beside the way with lights set into it. They breathe slowly."""
    img = pixel.new(32, 48)
    if variant == 0:
        block(img, 6, 38, 20, 9, 3, 1)
        block(img, 9, 10, 14, 30, 4, 2)
        block(img, 7, 5, 18, 8, 4, 3)
        carve(img, 10, 18, SUN)
        lamps = ((15, 32), (11, 34), (19, 34))
    else:
        block(img, 5, 36, 22, 11, 4, 4)
        block(img, 8, 14, 16, 24, 4, 5)
        carve(img, 10, 21, WAVE)
        lamps = ((15, 32), (10, 41), (20, 41))
    moss_on(img, [(12, 9 if variant == 0 else 16, 8, 3), (24, 40, 4, 4), (8, 45, 4, 3)], 6 + variant)
    img = pixel.outline(img, LINE)
    hang(img, [(22, 12, 9), (9, 38, 5)] if variant == 0 else [(21, 18, 10), (7, 40, 5)])
    if frame is not None:
        for i, (x, y) in enumerate(lamps):
            step = (0, 1, 2, 1)[(frame + i) % 4]
            pixel.grid(img, x, y, ("dc\ncd", "cC\nCc", "CW\nWC")[step], GLOW)
            for px in (x - 1, x + 2):
                pixel.put(img, px, y, STONE[0])
                pixel.put(img, px, y + 1, STONE[0])
    return ground_shadow(img, 18, 45.4, 13, 2)


# Fallen stones of the temple -----------------------------------------------------------------------

def temple_block(variant: int) -> np.ndarray:
    """Blocks as large as a cart, half eaten by roots."""
    if variant == 0:  # two courses, with a wheel and a hand
        f = Rig(64, 64)
        img = pixel.new(64, 64)
        block(img, 4, 34, 28, 26, 6, 11)
        block(img, 31, 36, 27, 24, 6, 12)
        block(img, 11, 10, 34, 26, 7, 13)
        carve(img, 22, 21, WHEEL)
        carve(img, 12, 45, WAVE)
        carve(img, 40, 45, LEAF)
        for x, y in ((14, 24), (38, 24)):
            pixel.grid(img, x, y, "cd\ndc", GLOW)
        moss_on(img, [(18, 12, 9, 4), (38, 12, 7, 3), (9, 36, 6, 3), (52, 39, 7, 3), (30, 57, 6, 3)], 4)
        img = pixel.outline(img, LINE)
        roots = [f.limb([(50, 3), (45, 12), (47, 24), (38, 36), (42, 48), (36, 61)], [3, 4.4, 5, 5, 4.4, 3], "jungle_bark", False, dark=1),
                 f.limb([(46, 14), (53, 28), (59, 44), (58, 61)], [3.6, 4, 4, 3], "jungle_bark", False, dark=1),
                 f.limb([(44, 13), (30, 11), (18, 18), (13, 30), (6, 44), (5, 61)], [3.6, 3.6, 3.4, 3.4, 3.4, 2.8], "jungle_bark", False, dark=1)]
        for layer in roots:
            pixel.over(img, pixel.outline(layer, LINE))
        moss_on(img, [(46, 22, 3, 4)], 9)
        hang(img, [(26, 36, 8), (54, 44, 7), (12, 20, 8)])
        return ground_shadow(img, 34, 61.4, 29, 2.4)
    if variant == 1:  # a lintel that fell on its corner
        f = Rig(48, 48)
        img = pixel.new(48, 48)
        block(img, 6, 20, 36, 24, 7, 21)
        carve(img, 18, 30, HAND)
        for x in (10, 34):
            pixel.grid(img, x, 33, "c\nC\nc\nd", GLOW)
        moss_on(img, [(16, 22, 9, 3.4), (36, 23, 6, 3), (40, 42, 5, 4)], 8)
        img = pixel.outline(img, LINE)
        for layer in (f.limb([(34, 6), (33, 18), (38, 30), (35, 45)], [3, 4.4, 4.4, 3], "jungle_bark", False, dark=1), f.limb([(33, 17), (20, 20), (9, 30), (4, 45)], [3.6, 3.4, 3.4, 2.6], "jungle_bark", False, dark=1)):
            pixel.over(img, pixel.outline(layer, LINE))
        hang(img, [(28, 27, 7), (13, 27, 5)])
        return ground_shadow(img, 26, 45, 21, 2.4)
    img = pixel.new(32, 32)  # a corner stone that lies in the grass
    block(img, 4, 10, 23, 19, 6, 31)
    carve(img, 10, 18, LEAF)
    moss_on(img, [(9, 12, 6, 3), (25, 27, 4, 3)], 2)
    img = pixel.outline(img, LINE)
    hang(img, [(22, 16, 8)])
    return ground_shadow(img, 18, 29.4, 14, 2)


def fallen_column() -> np.ndarray:
    """A round column in three drums, lying down."""
    img = pixel.new(64, 32)
    yy, xx = np.mgrid[0:32, 0:64]
    for x0, x1, dy in ((4, 21, 1), (22, 40, 0), (42, 58, 2)):
        body = (xx >= x0) & (xx < x1) & (yy >= 11 + dy) & (yy < 28 + dy)
        pixel.paint(img, body, STONE[2])
        for lo, hi, shade in ((11, 13, STONE[3]), (13, 14, STONE[4]), (14, 17, STONE[3]), (24, 28, STONE[1])):
            pixel.paint(img, body & (yy >= lo + dy) & (yy < hi + dy), shade)
        pixel.paint(img, body & ((yy - dy - 11) % 5 == 4), mix(STONE[1], STONE[2], 0.3))
        end = ((xx + 0.5 - x0) / 3.4) ** 2 + ((yy + 0.5 - 19.5 - dy) / 8.5) ** 2
        pixel.paint(img, end <= 1, STONE[3])
        pixel.paint(img, (end <= 1) & (end > 0.6), STONE[1])
        pixel.paint(img, end <= 0.12, STONE[1])
    moss_on(img, [(12, 12, 7, 3), (32, 11, 8, 3), (52, 15, 6, 4), (24, 27, 6, 2)], 12)
    img = pixel.outline(img, LINE)
    hang(img, [(36, 14, 9), (15, 15, 7)])
    return ground_shadow(img, 34, 29.6, 29, 2)


# Rocks ---------------------------------------------------------------------------------------------

def rock(variant: int) -> np.ndarray:
    """Wet volcanic stones with a cap of moss."""
    shapes = ([((8.5, 9.5), 6.4, 5.2)], [((6, 10.5), 4.6, 3.9), ((11.4, 9), 3.9, 4.6)], [((8, 11), 6.8, 3.6), ((10.5, 7.6), 3.2, 2.8)])[variant]
    img = pixel.new(16, 16)
    yy, xx = np.mgrid[0:16, 0:16]
    for (cx, cy), rx, ry in shapes:
        far = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2
        lit = -((xx + 0.5 - cx) / rx * 0.7 + (yy + 0.5 - cy) / ry)
        body = far <= 1
        pixel.paint(img, (far <= 1.5) & ~body & (img[..., 3] > 0), ROCK[0])
        pixel.paint(img, body, ROCK[2])
        pixel.paint(img, body & (lit < -0.35), ROCK[1])
        pixel.paint(img, body & (lit > 0.45), ROCK[3])
        pixel.paint(img, body & (lit > 0.75), MOSSY[1] if variant != 1 else ROCK[4])
        pixel.paint(img, body & (lit > 1.0), MOSSY[2] if variant != 1 else ROCK[4])
    return ground_shadow(pixel.outline(img, LINE), 9, 14, 7.6, 1.8)


def boulder() -> np.ndarray:
    """A boulder of three broken columns with ferns on top."""
    img = pixel.new(32, 48)
    for x, y, w, h in ((3, 17, 10, 27), (12, 8, 10, 37), (21, 21, 8, 23)):
        pixel.rect(img, x, y, w, h, ROCK[2])
        pixel.rect(img, x, y, 1, h, ROCK[3])
        pixel.rect(img, x + w - 3, y, 3, h, ROCK[1])
        pixel.rect(img, x + w - 1, y, 1, h, ROCK[0])
        pixel.rect(img, x, y, w, 4, ROCK[3])
        pixel.rect(img, x + 1, y + 1, w - 2, 2, mix(ROCK[3], ROCK[4], 0.4))
        for k in (11, 20):
            if k < h - 4:
                pixel.rect(img, x, y + k, w - 1, 1, ROCK[0])
                pixel.rect(img, x, y + k + 1, w - 2, 1, ROCK[3])
        for px in (x, x + w - 1):
            img[y, px] = 0
    moss_on(img, [(8, 18, 5, 3), (17, 10, 5, 3), (25, 23, 4, 3), (10, 42, 6, 3)], 5)
    img = pixel.outline(img, LINE)
    hang(img, [(14, 12, 10), (24, 25, 6)])
    return ground_shadow(img, 18, 45, 15, 2)


def bay_rock(frame: int) -> np.ndarray:
    """Columns of black rock in the sea, with a collar of foam."""
    img = pixel.new(32, 32)
    for x, y, w, h in ((5, 11, 9, 16), (13, 4, 8, 24), (20, 14, 7, 13)):
        pixel.rect(img, x, y, w, h, ROCK[2])
        pixel.rect(img, x, y, w, 3, ROCK[3])
        pixel.rect(img, x, y, 1, h, ROCK[3])
        pixel.rect(img, x + w - 2, y + 3, 2, h - 3, ROCK[1])
        pixel.rect(img, x, y + 9, w - 1, 1, ROCK[0])
    img = pixel.outline(img, LINE)
    img[27:] = 0
    sea = RAMP["mist_sea"]
    reach = (0, 1, 2, 1)[frame]
    for k, shade in ((0, sea[4]), (1, sea[3])):
        pixel.rect(img, 4 - reach + k, 26 + k, 24 + 2 * reach - 2 * k, 1, shade)
    for x in range(3 - reach, 29 + reach, 5):
        pixel.put(img, x, 28, sea[3])
        pixel.put(img, x + 1, 28, sea[3])
    return img


# Large works ---------------------------------------------------------------------------------------

def aqueduct_arch() -> np.ndarray:
    """One arch of the old aqueduct across the stair, with a dry channel on top and a curtain of ivy."""
    w, h = 112, 112
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, spring, radius = 56, 54, 33
    dist = np.hypot(xx + 0.5 - cx, yy + 0.5 - spring)
    opening = ((dist < radius) & (yy < spring)) | ((yy >= spring) & (abs(xx + 0.5 - cx) < radius))
    wall = (yy >= 13) & ~opening & (xx >= 5) & (xx < w - 5)
    row = yy // 8
    x = xx + row % 2 * 7
    key = (row * 7 + x // 14 * 5) % 11
    pixel.paint(img, wall, STONE[2])
    pixel.paint(img, wall & (key < 3), mix(STONE[2], STONE[3], 0.5))
    pixel.paint(img, wall & (key == 7), mix(STONE[2], STONE[1], 0.5))
    pixel.paint(img, wall & ((yy % 8 == 0) | (x % 14 == 0)), STONE[3])
    pixel.paint(img, wall & ((yy % 8 == 7) | (x % 14 == 13)), STONE[1])
    pixel.paint(img, wall & (xx > cx) & (xx - cx > 45) & (yy % 8 < 7), mix(STONE[1], STONE[2], 0.4))
    ring = (dist >= radius) & (dist < radius + 8) & (yy < spring)
    angle = np.degrees(steady.arctan2(spring - yy - 0.5, xx + 0.5 - cx))
    pixel.paint(img, ring, STONE[3])
    pixel.paint(img, ring & (angle % 16 < 2), STONE[1])
    pixel.paint(img, ring & (dist >= radius + 7), STONE[1])
    pixel.paint(img, (dist >= radius) & (dist < radius + 1.4) & (yy < spring), STONE[0])
    for x0 in (3, w - 24):  # where the arch springs, and the feet
        pixel.rect(img, x0, spring - 2, 21, 5, STONE[3])
        pixel.rect(img, x0, spring - 2, 21, 1, STONE[4])
        pixel.rect(img, x0, spring + 3, 21, 1, STONE[0])
        pixel.rect(img, x0, h - 9, 21, 8, STONE[2])
        pixel.rect(img, x0, h - 9, 21, 1, STONE[4])
        pixel.rect(img, x0 + 17, h - 8, 4, 7, STONE[1])
        pixel.rect(img, x0, h - 1, 21, 1, STONE[0])
    pixel.rect(img, 1, 4, w - 2, 9, STONE[3])  # the channel
    pixel.rect(img, 1, 4, w - 2, 1, STONE[4])
    pixel.rect(img, 3, 6, w - 6, 2, STONE[1])
    pixel.rect(img, 3, 6, w - 6, 1, STONE[0])
    pixel.rect(img, 1, 9, w - 2, 1, STONE[4])
    pixel.rect(img, 1, 12, w - 2, 2, STONE[1])
    for x0 in range(14, w, 15):
        pixel.rect(img, x0, 9, 1, 4, STONE[1])
    pixel.rect(img, cx - 5, 12, 10, 11, STONE[3])
    pixel.rect(img, cx - 5, 12, 1, 11, STONE[4])
    pixel.rect(img, cx + 4, 12, 1, 11, STONE[1])
    pixel.rect(img, cx - 5, 22, 10, 1, STONE[0])
    pixel.grid(img, cx - 2, 15, ".cc.\ncCCc\ncCCc\n.dd.", GLOW)
    for x0 in (cx - 34, cx + 32):
        pixel.grid(img, x0, 26, "cd\ndc", GLOW)
        pixel.grid(img, x0, 32, "dc", GLOW)
    broken = (chance(xx // 5, 1, 3) < 70) & (yy < 6) & (yy >= 4)
    img[broken] = 0
    moss_on(img, [(16, 5, 13, 3), (48, 5, 12, 2.6), (90, 5, 14, 3), (12, 56, 9, 4), (100, 54, 9, 4), (10, 106, 9, 5), (102, 104, 8, 6)], 3)
    img = pixel.outline(img, LINE)
    hang(img, [(6, 14, 30), (10, 13, 19), (17, 14, 24), (27, 14, 12), (38, 13, 7), (74, 13, 8), (84, 14, 14), (95, 14, 28), (100, 13, 18), (105, 14, 34), (24, 40, 12), (88, 42, 10)])
    return img


def stone_hand(frame: int | None = 0) -> np.ndarray:
    """An open hand of stone, as tall as Tessa on Corin's shoulders. In its palm there is a light."""
    img = pixel.new(48, 64)
    block(img, 6, 46, 36, 16, 5, 41)
    hand = pixel.new(48, 64)
    parts = [((13, 12), (13, 30), 6), ((20, 7), (20, 30), 6.4), ((27, 8), (27, 30), 6.4), ((34, 13), (33, 30), 5.6)]
    f = Rig(48, 64)
    r = [STONE[0], STONE[1], mix(STONE[2], STONE[3], 0.35), STONE[4]]
    for a, b, w in parts:
        finger = f.tone(f.limb_mask([a, b], [w, w + 0.4]), r, 1, 2)
        pixel.over(hand, pixel.outline(finger, LINE | {pixel.rgb(c): STONE[0] for c in r}))
    palm = f.tone(f.limb_mask([(23, 33), (24, 42), (24, 50)], [27, 24, 17]), r, 1, 3)
    pixel.over(hand, pixel.outline(palm, LINE | {pixel.rgb(c): STONE[0] for c in r}))
    thumb = f.tone(f.limb_mask([(6, 27), (10, 36), (18, 42)], [5.6, 7, 8]), r, 1, 1)
    pixel.over(hand, pixel.outline(thumb, LINE | {pixel.rgb(c): STONE[0] for c in r}))
    img2 = pixel.outline(img, LINE)
    pixel.over(img2, hand)
    pixel.rect(img2, 6, 52, 36, 10, STONE[2])
    block(img2, 6, 50, 36, 12, 3, 42)
    moss_on(img2, [(34, 12, 4, 3), (20, 7, 4, 2), (10, 35, 5, 3), (14, 51, 9, 2.4), (38, 58, 5, 4)], 15)
    carve(img2, 19, 34, "..###..\n.#...#.\n#.....#\n#.....#\n#.....#\n.#...#.\n..###..")
    if frame is not None:
        step = (0, 1, 2, 1)[frame]
        pixel.grid(img2, 21, 36, (".d.\ndcd\n.d.", ".c.\ncCc\n.c.", ".C.\nCWC\n.C.")[step], GLOW)
    hang(img2, [(37, 16, 12), (12, 52, 7)])
    return ground_shadow(img2, 26, 61.6, 21, 2)


FROG = """
......aaaa........aaaa......
.....abbbca......abbbca.....
....abdddba.aaaa.abdddba....
....abd.dbabbbbbbabd.dba....
....abdddbbbbbbbbbbdddba....
...abbbbbbbbbbbbbbbbbbbca...
..abbbbbbbbbbbbbbbbbbbbbca..
..abbaabbbbbbbbbbbbbbaabca..
..abbbbaaaaaaaaaaaaaabbbca..
...abbbbbbbbbbbbbbbbbbbca...
..aaabbbbbbbbbbbbbbbbccaaa..
.abbbabeeeeeeeeeeeebbcabbca.
.abbbbabeebeebeebeebcabbbca.
abbbbbbabeeeeeeeeebcabbbbbca
abbbbbbbabbbbbbbbbcabbbbbbca
abbabbabbacccccccacbbabbabca
.aaaaaaaaaaaaaaaaaaaaaaaaaa.
"""


def stone_frog() -> np.ndarray:
    """A stone frog with a very patient face. Somebody has given it a hat of leaves."""
    img = pixel.new(32, 48)
    block(img, 2, 33, 28, 13, 5, 51)
    img = pixel.outline(img, LINE)
    ink = {"a": STONE[0], "b": mix(STONE[2], STONE[3], 0.4), "c": STONE[1], "d": STONE[4], ".": STONE[0], "e": STONE[4]}
    lines = FROG.strip("\n").split("\n")
    for dy, row in enumerate(lines):
        for dx, ch in enumerate(row):
            if ch != "." or (3 == dy and 6 < dx < 21 and row[dx - 1] == "d" and row[dx + 1] == "d"):
                pixel.put(img, 2 + dx, 20 + dy, ink[ch])
    moss_on(img, [(25, 27, 4, 3), (5, 34, 5, 2), (26, 44, 4, 3)], 5)
    g = RAMP["fern_leaf"]
    pixel.grid(img, 8, 15, "......aa........\n....aabbaa......\n..aabbccbbaa....\n.abbccccccbbaaa.\naabbbbbbbbbbbbca\n.aa.aaaaaaaaaaa.\n", {"a": g[0], "b": g[2], "c": g[3]})
    pixel.grid(img, 18, 14, ".a.\nabc\n.a.", {"a": "#f0745a", "b": "#ffd57c", "c": "#a93f4a"})
    return ground_shadow(img, 18, 45.6, 15, 1.8)
