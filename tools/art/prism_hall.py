"""The drowned hall of the Tidewrights: a row of stone seats and one that stands apart, pillars, windows into the sea, floor
pictures of small stones, carvings, and a lamp of pearl. Used by make_tiles_prism.py.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from prism_ground import ABYSS, BRASS, BUBBLE, CREAM, DIM, GOLD, KELP, ORANGE, PALE, PALE_LIT, PEARL, ROCK, ROSE, SAND, SEA, SOFT, STONE, TEAL, VIOLET
from prism_life import ellipse, shadow, tiles
from rig import Rig
from shipwright import chance
from tiles import T
from undertow_things import block, chest

mix, LINE = palette.mix, palette.LINE_OF
FLOOR_SHADE = STONE[1]


def line(img: np.ndarray) -> np.ndarray:
    return pixel.outline(img, LINE, STONE[0])


# Seats -------------------------------------------------------------------------------------------------

SEAT_SIGNS = ["...w...\n..www..\n.ww.ww.\nww...ww", "..www..\n.wwwww.\nw.w.w.w\n..www..", "ww...w.\nwwwwwww\nwwwww..\nww...w.", "...w...\n.wwwww.\n..www..\n.w...w.", "..ww...\n.wwww..\n..ww.w.\n..wwww."]
GROWN = [("T.T\ntTt", {"T": TEAL[3], "t": TEAL[2]}), (".P.\nPpP", {"P": ROSE[3], "p": ROSE[2]}), ("", {}), ("G.\ngG", {"G": GOLD[3], "g": GOLD[2]}), ("", {})]


def seat(number: int) -> np.ndarray:
    """One of ten: stone, with a high round back, arms that many arms have polished, and a sign of its own."""
    img = pixel.new(32, 48)
    yy, xx = np.mgrid[0:48, 0:32]
    side = np.abs(xx + 0.5 - 16)
    back = (side < 11) & (yy >= 11) & (yy < 34) | ellipse(img, 16, 11.5, 11, 8.5)
    pixel.paint(img, back, STONE[2])
    pixel.paint(img, back & ~pixel.shift(back, 1, 1), STONE[4])
    pixel.paint(img, back & ~pixel.shift(back, -1, 0) & (yy > 6), STONE[1])
    panel = (side < 7) & (yy >= 11) & (yy < 30) | ellipse(img, 16, 11.5, 7, 5.5)
    pixel.paint(img, panel, DIM)
    pixel.paint(img, panel & ~pixel.shift(panel, 0, 1), STONE[1])
    pixel.grid(img, 13, 14, SEAT_SIGNS[number], {"w": BRASS[1]})
    pixel.grid(img, 13, 13, SEAT_SIGNS[number], {"w": BRASS[3]})
    block(img, 5, 43, 22, 4, STONE)
    block(img, 8, 34, 16, 10, STONE)
    pixel.rect(img, 8, 29, 16, 5, STONE[3])
    pixel.rect(img, 8, 29, 16, 1, SOFT)
    pixel.rect(img, 10, 30, 11, 3, STONE[4])  # where it is worn
    pixel.rect(img, 8, 34, 16, 1, STONE[1])
    for x in (4, 23):
        block(img, x, 26, 5, 18, STONE)
        pixel.rect(img, x, 24, 5, 3, STONE[4])
        pixel.rect(img, x, 27, 5, 1, STONE[1])
    out = line(img)
    rows, ink = GROWN[number]
    if rows:
        pixel.grid(out, 6 + number * 5, 40, rows, ink)
    return out


def seats() -> np.ndarray:
    """Five of them in a row."""
    img = tiles(10, 3)
    for i in range(5):
        pixel.over(img, seat(i), i * 32, 0)
    return shadow(img, 81, 45.6, 79, 3, FLOOR_SHADE)


HAND = """
.....o..o.......
....owoowo.o....
....owoowoowo...
.o..owoowoowo...
owo.owwowoowo...
owwoowwwwowwo...
.owwowwwwwwwo...
..owwwwwwwwwo...
...owwwwwwwo....
....owwwwwwo....
.....owwwwo.....
"""


def empty_seat() -> np.ndarray:
    """The seat that nobody took, from behind: larger than the others, without a scratch, and on its back an open hand."""
    img = tiles(3, 4)
    yy, xx = np.mgrid[0:64, 0:48]
    side = np.abs(xx + 0.5 - 24)
    for x in (2, 39):  # the arms reach away from us
        block(img, x, 30, 7, 28, STONE)
        pixel.rect(img, x, 27, 7, 4, STONE[4])
    back = (side < 17) & (yy >= 17) & (yy < 60) | ellipse(img, 24, 17.5, 17, 14)
    pixel.paint(img, back, STONE[2])
    pixel.paint(img, back & ~pixel.shift(back, 2, 2), STONE[3])
    pixel.paint(img, back & ~pixel.shift(back, 1, 1), STONE[4])
    pixel.paint(img, back & ~pixel.shift(back, -2, 0) & (yy > 10), STONE[1])
    for grow, tone in ((13.5, BRASS[2]), (12.3, STONE[2])):
        inner = (side < grow) & (yy >= 18) & (yy < 50 + (grow > 13)) | ellipse(img, 24, 18.5, grow, grow - 3)
        pixel.paint(img, inner, tone)
        if grow > 13:
            pixel.paint(img, inner & (xx + yy < 44), BRASS[3])
    pixel.grid(img, 17, 22, HAND, {"o": STONE[1], "w": STONE[4]})
    wave = 41 + np.round(1.6 * steady.sin((xx + 0.5) * math.pi / 6))
    pixel.paint(img, (side < 12) & ((yy == wave) | (yy == wave + 4)), STONE[4])
    pixel.paint(img, (side < 12) & ((yy == wave + 1) | (yy == wave + 5)), STONE[1])
    block(img, 5, 55, 38, 7, STONE)
    pixel.rect(img, 5, 55, 38, 1, STONE[4])
    return shadow(line(img), 25, 60.6, 23, 3.2, FLOOR_SHADE)


def seat_hollow() -> np.ndarray:
    """Where the seat stood: a clean pale square with a hollow in it, and the marks of its move."""
    img = tiles(6, 2)
    pixel.rect(img, 2, 2, 42, 28, PALE)
    pixel.rect(img, 2, 2, 42, 1, STONE[1])
    pixel.rect(img, 2, 2, 1, 28, STONE[1])
    pixel.rect(img, 2, 29, 42, 1, PALE_LIT)
    pixel.rect(img, 11, 7, 25, 19, STONE[0])
    pixel.rect(img, 12, 9, 23, 17, mix(STONE[0], ROCK[0], 0.5))
    pixel.rect(img, 11, 7, 25, 2, STONE[1])
    pixel.rect(img, 11, 26, 25, 1, STONE[4])
    for y in (8, 13, 21, 26):
        for x in range(45, 95):
            if chance(x // 3, y, 7) < 200:
                pixel.put(img, x, y + (x // 17) % 2, STONE[3] if y % 2 else STONE[1])
    return img


# Pillars, windows, walls ---------------------------------------------------------------------------------

def pillar(look: int) -> np.ndarray:
    """As thick as an oak. `look` 1: coral has climbed it; 2: the upper half is gone."""
    img = tiles(2, 6)
    yy, xx = np.mgrid[0:96, 0:32]
    x = xx + 0.5 - 16
    top = 44 if look == 2 else 12
    broken = top + np.array([0, 2, 5, 4, 1, 0, 3, 6, 4, 2, 1, 3, 5, 3, 0, 2])[xx % 16] if look == 2 else top
    shaft = (np.abs(x) < 10) & (yy >= broken) & (yy < 84)
    pixel.paint(img, shaft, STONE[2])
    for a, b, tone in ((-10, -8, STONE[3]), (-8, -5, STONE[4]), (-5, -3, STONE[3]), (4, 7, DIM), (7, 10, STONE[1])):
        pixel.paint(img, shaft & (x > a) & (x < b), tone)
    pixel.paint(img, shaft & ((xx % 5) == 1) & (np.abs(x) < 8), mix(STONE[1], STONE[2], 0.4))
    for y in (24, 72):
        if y > top + 8:
            ring = (np.abs(x) < 11) & (yy >= y) & (yy < y + 4)
            pixel.paint(img, ring, BRASS[2])
            pixel.paint(img, ring & (yy == y), BRASS[3])
            pixel.paint(img, ring & (yy == y + 3), BRASS[1])
            pixel.paint(img, ring & (np.abs(x + 6) < 1.6) & (yy == y + 1), BRASS[4])
    if look < 2:
        block(img, 3, 6, 26, 7, STONE)
        block(img, 1, 1, 30, 6, STONE)
        pixel.rect(img, 1, 1, 30, 2, STONE[4])
        for cx in (6, 26):  # two waves that roll outward
            pixel.paint(img, ellipse(img, cx, 10, 4.6, 4.6), STONE[3])
            pixel.paint(img, ellipse(img, cx, 10, 3.2, 3.2), STONE[1])
            pixel.paint(img, ellipse(img, cx, 10, 1.7, 1.7), STONE[4])
    else:
        rim = shaft & ~pixel.shift(shaft, 0, 3)
        pixel.paint(img, rim, STONE[4])
    block(img, 4, 82, 24, 6, STONE)
    block(img, 2, 87, 28, 7, STONE)
    pixel.rect(img, 2, 87, 28, 1, STONE[4])
    out = line(img)
    if look:
        for x0, y0, rows, ink in ((5, 78, ".P..\nPpP.\nqpPp", {"P": ROSE[3], "p": ROSE[2], "q": ROSE[1]}), (8, 60, "T.T\ntTt\n.t.", {"T": TEAL[3], "t": TEAL[2]}),
                                  (17, 66, ".G.\nGgG\n.g.", {"G": GOLD[3], "g": GOLD[2]}), (20, 86, "V.V.\nvVvV\n.vv.", {"V": VIOLET[3], "v": VIOLET[2]}), (9, 48 if look == 1 else 54, "OO.\noOO\n.oo", {"O": ORANGE[3], "o": ORANGE[2]})):
            pixel.grid(out, x0, y0, rows, ink)
    return shadow(out, 18, 92, 15, 3.4, FLOOR_SHADE)


def fallen() -> np.ndarray:
    """The missing half of a pillar. Small fish use it as a street."""
    img = tiles(4, 2)
    yy, xx = np.mgrid[0:32, 0:64]
    body = (xx >= 8 + (yy % 5)) & (xx < 56) & (yy >= 7) & (yy < 27)
    pixel.paint(img, body, STONE[2])
    for a, b, tone in ((7, 9, STONE[3]), (9, 12, STONE[4]), (12, 14, STONE[3]), (20, 23, DIM), (23, 27, STONE[1])):
        pixel.paint(img, body & (yy >= a) & (yy < b), tone)
    pixel.paint(img, body & (yy % 5 == 1) & (yy > 8) & (yy < 25), mix(STONE[1], STONE[2], 0.4))
    pixel.paint(img, body & (xx >= 20) & (xx < 24), BRASS[2])
    pixel.paint(img, body & (xx >= 20) & (xx < 24) & (yy < 11), BRASS[3])
    end = ellipse(img, 55, 17, 6, 10)
    pixel.paint(img, end, STONE[3])
    pixel.paint(img, ellipse(img, 55.6, 17.4, 4.4, 8), STONE[1])
    pixel.paint(img, ellipse(img, 56, 18, 3, 6), STONE[0])
    out = line(img)
    pixel.grid(out, 30, 5, ".P.P\nPpPp\n.pp.", {"P": ROSE[3], "p": ROSE[2]})
    pixel.grid(out, 12, 23, "T.T.\ntTtT\n.tt.", {"T": TEAL[3], "t": TEAL[2]})
    return shadow(out, 33, 27.4, 29, 3.6, FLOOR_SHADE)


def tall_window(frame: int) -> np.ndarray:
    """A window as high as the wall. Light comes down through the sea behind it, over a far forest of kelp."""
    img = tiles(3, 5)
    yy, xx = np.mgrid[0:80, 0:48]
    side = np.abs(xx + 0.5 - 24)

    def opening(half: float) -> np.ndarray:
        return (side < half) & (yy >= 23) & (yy < 58 + half) | (steady.hypot(xx + 0.5 - 24, yy + 0.5 - 23) < half)
    whole, glass = opening(21), opening(16.5)
    pixel.paint(img, whole, STONE[2])
    pixel.paint(img, whole & ~pixel.shift(whole, 1, 1), STONE[4])
    pixel.paint(img, whole & ~pixel.shift(whole, -1, 0) & (yy > 20), STONE[1])
    pixel.paint(img, opening(18), BRASS[1])
    pixel.paint(img, opening(18) & (xx + yy < 40), BRASS[3])
    sea = np.full((80, 48), "", dtype=object)
    for y, tone in ((6, SEA[4]), (16, mix(SEA[3], SEA[4], 0.4)), (28, SEA[3]), (42, mix(SEA[2], SEA[3], 0.5)), (56, SEA[2]), (68, SEA[1])):
        broken = yy + ((xx // 2 + frame) % 3 == 0) * 2 + ((xx // 5) % 2)
        pixel.paint(img, glass & (broken >= y), tone)
    slant = xx + yy * 0.35 + frame * 1.5
    pixel.paint(img, glass & (slant % 17 < 4) & (yy < 52) & ((xx + yy) % 2 == 0), SEA[4])
    for x0, tall in ((12, 26), (17, 34), (22, 22), (29, 38), (35, 28)):
        bend = np.round(1.6 * steady.sin((yy + x0) * 0.17 + frame * 1.6))
        stem = (np.abs(xx - x0 - bend) < 1.2) & (yy > 75 - tall)
        leaf = (yy > 77 - tall) & ((yy + x0) % 6 < 2) & (np.abs(xx - x0 - bend) < 3.4)
        pixel.paint(img, glass & (stem | leaf), mix(SEA[1], KELP[0], 0.5))
    for x0 in (24,):
        pixel.paint(img, glass & (np.abs(xx + 0.5 - x0) < 1), BRASS[2])
    for y in (23, 46):
        pixel.paint(img, glass & (yy >= y) & (yy < y + 2), BRASS[2])
        pixel.paint(img, glass & (yy == y + 1), BRASS[1])
    for a, b in (((12, 40), (20, 30)), ((28, 20), (33, 14)), ((28, 62), (35, 52))):
        pixel.paint(img, Rig(48, 80).stroke(a, b) & glass, BUBBLE[3])
    pixel.rect(img, 1, 74, 46, 5, STONE[3])
    pixel.rect(img, 1, 74, 46, 1, STONE[4])
    pixel.rect(img, 1, 78, 46, 1, STONE[1])
    return line(img)


def side_glass() -> np.ndarray:
    """A window in a side wall, seen from above: a strip of glass between rails of brass."""
    img = tiles(1, 4)
    pixel.rect(img, 3, 0, 10, 64, STONE[0])
    pixel.rect(img, 4, 0, 8, 64, BRASS[1])
    pixel.rect(img, 4, 0, 1, 64, BRASS[3])
    pixel.rect(img, 6, 0, 4, 64, SEA[4])
    pixel.rect(img, 6, 0, 1, 64, BUBBLE[3])
    for y in (0, 32):
        block(img, 2, y + 12, 12, 7, BRASS)
        pixel.rect(img, 2, y + 18, 12, 2, STONE[0])
        pixel.rect(img, 7, y + 2, 2, 5, BUBBLE[4])
    return img


def window_light() -> np.ndarray:
    """What a tall window throws on the floor."""
    img = tiles(4, 4)
    yy, xx = np.mgrid[0:64, 0:64]
    x = xx - yy * 0.3
    for left in (4, 22):
        inside = (x > left) & (x < left + 15) & (yy > 1) & (yy < 60) & ((yy + 4) % 20 > 2)
        strong = yy < 34
        pixel.paint(img, inside & ((xx + yy) % 2 == 0) & strong, SOFT)
        pixel.paint(img, inside & ((xx + yy * 2) % 4 == 0) & ~strong, SOFT)
    return img


def arch_to_well(frame: int) -> np.ndarray:
    """The way to the well: a great arch with a band of waves, and pearl light that breathes in the dark behind it."""
    img = tiles(6, 5)
    yy, xx = np.mgrid[0:80, 0:96]
    side = np.abs(xx + 0.5 - 48)

    def opening(half: float, middle: float = 40) -> np.ndarray:
        return (side < half) & (yy >= middle) | (steady.hypot(xx + 0.5 - 48, yy + 0.5 - middle) < half)
    whole, door = opening(38.6), opening(24)
    pixel.paint(img, whole, STONE[2])
    pixel.paint(img, whole & ~pixel.shift(whole, 2, 2), STONE[4])
    pixel.paint(img, whole & ~pixel.shift(whole, -2, 0) & (yy > 14), STONE[1])
    d, a = steady.hypot(xx + 0.5 - 48, yy + 0.5 - 40), steady.arctan2(yy + 0.5 - 40, xx + 0.5 - 48)
    band = opening(34) & ~opening(27.4)
    pixel.paint(img, band, DIM)
    along = np.where(yy < 40, a * 30.6, np.where(xx < 48, -96.1 - (yy - 40), yy - 40.0))
    out = np.where(yy < 40, d, side) - 30.6
    wave = 1.8 * steady.sin(along * math.pi / 6)
    pixel.paint(img, band & (np.abs(out - wave) < 1.1), BRASS[2])
    pixel.paint(img, band & (np.abs(out - wave) < 1.1) & (xx + yy < 74), BRASS[3])
    pixel.paint(img, opening(25.4), STONE[0])
    pixel.paint(img, door, mix(STONE[0], PEARL[0], 0.4))
    for size, tone in ((19 + frame, PEARL[0]), (13 + frame, PEARL[1]), (7.4 + frame * 0.6, PEARL[2]), (3.4, PEARL[3])):
        pixel.paint(img, door & ((steady.hypot((xx + 0.5 - 48) / size, (yy + 0.5 - 46) / (size * 1.25)) < 1) | (side < size * 0.8) & (yy > 46) & (size > 12)), tone)
    way = (side < 13 + (yy - 58) * 0.5) & (yy >= 58) & door
    pixel.paint(img, way, STONE[2])
    pixel.paint(img, way & ((yy - 58) % 6 == 0), PEARL[3])
    pixel.paint(img, way & ((yy - 58) % 6 == 5), STONE[1])
    for s in (-1, 1):
        x = int(48 + s * 37 - 8)
        block(img, x, 68, 16, 12, STONE)
        pixel.rect(img, x, 68, 16, 2, STONE[4])
    block(img, 40, 0, 16, 12, STONE)
    pixel.grid(img, 44, 2, "...ww...\n..wwww..\n.wwwwww.\nw.wwww.w\n..wwww..\n...ww...", {"w": PEARL[2]})
    return line(img)


def carving(look: int) -> np.ndarray:
    """A picture cut into the wall. 0: small boats under stars. 1: many people carry one long beam."""
    img = tiles(4, 2)
    block(img, 1, 1, 62, 29, STONE)
    pixel.rect(img, 3, 3, 58, 25, STONE[1])
    pixel.rect(img, 4, 4, 57, 24, DIM)
    lit, low = STONE[4], STONE[0]

    def cut(x: int, y: int, rows: str) -> None:
        pixel.grid(img, x, y + 1, rows, {"w": low})
        pixel.grid(img, x, y, rows, {"w": lit})
    if look == 0:
        for x, y in ((8, 14), (26, 11), (44, 14)):
            cut(x, y, "....w......\n....ww.....\n....www....\n....wwww...\n....w......\nwwwwwwwwwww\n.wwwwwwwww.")
        for x in range(4, 58, 9):
            cut(x, 23, "..ww.....\n.w..w....\nw....wwww")
        for x, y in ((7, 7), (20, 6), (23, 9), (40, 7), (57, 8), (37, 11)):
            cut(x, y, ".w.\nwww\n.w.")
    else:
        cut(6, 8, "wwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww\nwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwww")
        for i in range(8):
            tall = (0, 2, 1, 3, 0, 2, 3, 1)[i]  # small ones reach higher
            x = 7 + i * 6 + (i % 2)
            cut(x, 10 + tall, "w.w.w\nwwwww\n.www.\n" + ".www.\n" * (5 - tall // 2) + ".w.w.\n" * (5 - (tall + 1) // 2))
            for y in range(10, 10 + tall):
                pixel.put(img, x, y, lit)
                pixel.put(img, x + 4, y, lit)
        cut(5, 24, "w" * 54)
    return line(img)


# Pictures of small stones ------------------------------------------------------------------------------

JOINTS = {tone: low for ramp in (STONE, TEAL, GOLD, ORANGE, CREAM, SEA, SAND, ROSE, VIOLET, KELP) for low, tone in zip(ramp, ramp[1:])}  # each a shade darker


def laid(columns: int, rows: int, colors: np.ndarray) -> np.ndarray:
    """A picture of stones, each two pixels wide, with the joints between them. `colors` holds one color for each, or nothing."""
    img = tiles(columns, rows)
    left, top = (columns * T - colors.shape[1] * 3) // 2, (rows * T - colors.shape[0] * 3) // 2
    for y in range(colors.shape[0]):
        for x in range(colors.shape[1]):
            color = colors[y, x]
            if color:
                pixel.rect(img, left + x * 3, top + y * 3, 3, 3, JOINTS.get(color, STONE[1]))
                pixel.rect(img, left + x * 3, top + y * 3, 2, 2, color)
    return img


def tinted(colors: np.ndarray, area: np.ndarray, tones: list[str], seed: int = 0) -> None:
    """No two stones side by side have quite the same color."""
    yy, xx = np.nonzero(area)
    pick = chance(xx, yy, seed) % len(tones)
    for y, x, p in zip(yy, xx, pick):
        colors[y, x] = tones[int(p)]


M = 26
BLUES, DEEPS = [SEA[2], mix(SEA[2], SEA[3], 0.5), SEA[2]], [SEA[1], SEA[1], mix(SEA[1], SEA[2], 0.5)]
CREAMS, GOLDS = [CREAM[3], CREAM[2], SAND[4]], [GOLD[2], GOLD[2], GOLD[3]]


def round_field() -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:M, 0:M]
    d = steady.hypot(xx + 0.5 - M / 2, yy + 0.5 - M / 2)
    colors = np.full((M, M), "", dtype=object)
    tinted(colors, d < 13, [STONE[3], PALE, STONE[4]], 1)
    tinted(colors, d < 12, [TEAL[2], TEAL[1]], 2)
    tinted(colors, d < 11, GOLDS, 3)
    return colors, xx + 0.5, yy + 0.5, d < 10


def mosaic_wave() -> np.ndarray:
    colors, x, y, inside = round_field()
    tinted(colors, inside, [SAND[4], SAND[3], CREAM[3]], 4)
    sun = steady.hypot(x - 19, y - 8.4) < 2.6
    tinted(colors, inside & sun, GOLDS, 5)
    outer, hollow = steady.hypot(x - 11.5, y - 13.4), steady.hypot(x - 14.6, y - 12.2)
    wave = (outer < 7.4) & (hollow > 5.0) | (y > 17.4 + 0.9 * steady.sin(x * 0.9))
    tinted(colors, inside & wave, [TEAL[1], TEAL[2], TEAL[1]], 6)
    tinted(colors, inside & (y > 20.4 + 0.8 * steady.sin(x * 0.8 + 2)), DEEPS, 7)
    foam = (outer < 7.4) & (outer > 6.2) & (y < 16) & (hollow > 5.0) | (outer < 7.4) & (hollow > 5.0) & (x > 13) & (y < 10) | (np.abs(y - 17.6 - 0.9 * steady.sin(x * 0.9)) < 0.6) & (x > 12)
    tinted(colors, inside & foam, CREAMS, 8)
    return laid(5, 5, colors)


def mosaic_hand() -> np.ndarray:
    colors, x, y, inside = round_field()
    tinted(colors, inside, DEEPS, 4)
    f = Rig(M, M)
    hand = f.limb_mask([(12.8, 15.4), (13, 17.6)], [8, 7])
    for tip, root, thick in (((9.4, 7.2), (10.4, 13), 2.0), ((12.0, 5.4), (12.4, 13), 2.0), ((14.8, 5.8), (14.4, 13), 2.0), ((17.4, 7.8), (16.0, 14), 2.0), ((6.2, 12.6), (10.4, 17), 2.2)):
        hand |= f.limb_mask([tip, root], [thick, thick])
    hand |= f.limb_mask([(13, 18), (13, 23)], [5.4, 5.8])
    tinted(colors, inside & hand, [ORANGE[3], CREAM[3], ORANGE[3]], 5)
    tinted(colors, inside & hand & ~pixel.shift(hand, -1, 0), [ORANGE[2]], 6)
    drop = steady.hypot(x - 13, y - 16.4)
    tinted(colors, hand & (drop < 2.4), [TEAL[2], TEAL[3]], 7)
    for px, py in ((5, 8), (20, 10), (21, 16), (6, 19), (19, 20), (17, 4)):
        colors[py, px] = CREAM[4]
    return laid(5, 5, colors)


CLOTHES = [TEAL[2], ROSE[2], GOLD[2], VIOLET[2], ORANGE[2], TEAL[3], CREAM[3], ROSE[3], KELP[3]]
SKINS = [ORANGE[3], ORANGE[1], CREAM[2], ORANGE[2]]


def mosaic_roof() -> np.ndarray:
    """Many small figures under one roof. None of them is larger than it has to be, and one of them is a dog."""
    w, h = 37, 26
    yy, xx = np.mgrid[0:h, 0:w]
    colors = np.full((h, w), "", dtype=object)
    tinted(colors, colors == "", [STONE[3], PALE, STONE[4]], 1)
    tinted(colors, (xx > 0) & (xx < w - 1) & (yy > 0) & (yy < h - 1), [TEAL[2], TEAL[1]], 2)
    field = (xx > 1) & (xx < w - 2) & (yy > 1) & (yy < h - 2)
    tinted(colors, field, DEEPS, 3)
    for px, py in ((5, 4), (9, 3), (28, 3), (32, 5), (3, 7), (25, 5), (13, 5)):
        colors[py, px] = CREAM[4]
    slope = 4 + np.abs(xx - 18) * 0.5
    under = field & (yy > slope + 1) & (np.abs(xx - 18) < 15)
    tinted(colors, under, [GOLD[3], CREAM[3], GOLD[3]], 4)
    tinted(colors, field & (yy >= slope - 0.6) & (yy <= slope + 1.2) & (np.abs(xx - 18) < 17), [ORANGE[1], ORANGE[2]], 5)
    tinted(colors, field & (yy > 21), [SAND[2], SAND[3]], 6)
    for i, (x, tall) in enumerate(((5, 5), (8, 7), (11, 4), (14, 8), (17, 6), (20, 7), (23, 4), (26, 6))):
        foot = 22
        colors[foot - tall:foot, x:x + 2] = CLOTHES[i]
        colors[foot - tall - 2:foot - tall, x:x + 2] = SKINS[(i * 3) % 4]
        if i < 7 and i != 5:
            colors[foot - 3, x + 2] = SKINS[(i * 3) % 4]  # hand in hand
    for x, y in ((29, 21), (31, 21), (29, 20), (30, 20), (31, 20), (31, 19), (32, 19), (32, 18), (28, 19)):
        colors[y, x] = ORANGE[0]
    return laid(7, 5, colors)


# Lamp and small things ---------------------------------------------------------------------------------

def hall_lamp(frame: int) -> np.ndarray:
    """A shell of stone on a stem, and in it a light like a small moon that has never gone out."""
    img = tiles(2, 3)
    f = Rig(32, 48)
    foot = pixel.new(32, 48)
    block(foot, 7, 41, 18, 5, STONE)
    block(foot, 10, 37, 12, 5, STONE)
    pixel.rect(foot, 7, 41, 18, 1, STONE[4])
    layers = [f.layer(foot), f.limb([(16, 38), (16, 28)], [6, 5], "prism_stone"), f.limb([(16, 33), (16, 31)], [8, 8], "prism_brass")]
    bowl = pixel.new(32, 48)
    yy, xx = np.mgrid[0:48, 0:32]
    cup = ellipse(bowl, 16, 20, 13, 9.6) & (yy >= 19)
    pixel.paint(bowl, cup, CREAM[2])
    pixel.paint(bowl, cup & ((xx - 16) * 9 // np.maximum(1, 31 - yy) % 3 == 0), CREAM[1])
    pixel.paint(bowl, cup & (yy < 21), CREAM[4])
    glow = pixel.new(32, 48)
    r = (8.0, 8.4, 8.8, 8.4)[frame]
    for size, tone in ((r, PEARL[2]), (r - 1.4, PEARL[3]), (r - 3.6, PEARL[4])):
        pixel.paint(glow, ellipse(glow, 16 - (8 - size) * 0.25, 14 - (8 - size) * 0.25, size, size), tone)
    layers += [glow, f.layer(bowl)]
    img = pixel.stack(layers, LINE)
    far = steady.hypot(xx + 0.5 - 16, yy + 0.5 - 14)
    empty = img[..., 3] == 0
    pixel.paint(img, empty & (far < 12.6 + (frame % 2)) & ((xx + yy + frame) % 2 == 0), PEARL[2])
    pixel.paint(img, empty & (far >= 12.6) & (far < 15.8) & ((xx + yy * 2 + frame) % 5 == 0), PEARL[2])
    return shadow(img, 17, 45, 13, 2.6, FLOOR_SHADE)


def urn(look: int) -> np.ndarray:
    img = tiles(1, 2)
    yy, xx = np.mgrid[0:32, 0:16]
    body = ellipse(img, 8, 20, 6.6, 8) | (np.abs(xx + 0.5 - 8) < 3) & (yy > 8) & (yy < 30) | (np.abs(xx + 0.5 - 8) < 4.4) & ((yy == 8) | (yy == 9) | (yy > 27) & (yy < 30))
    ramp = (TEAL, ORANGE)[look]
    pixel.paint(img, body, mix(ramp[1], STONE[1], 0.2))
    pixel.paint(img, body & (xx < 6), mix(ramp[1], ramp[2], 0.6))
    pixel.paint(img, body & (xx > 11), mix(ramp[0], ramp[1], 0.5))
    pixel.paint(img, body & ((yy == 16) | (yy == 23)), CREAM[2])
    pixel.paint(img, body & (yy == 19 + (xx // 2) % 2), CREAM[3])
    return shadow(pixel.outline(img, LINE, ramp[0]), 9, 29.4, 6.6, 2, FLOOR_SHADE)


def bench() -> np.ndarray:
    """For everybody who was not one of the ten."""
    img = tiles(3, 2)
    for x in (4, 37):
        block(img, x, 16, 7, 12, STONE)
    block(img, 1, 12, 46, 6, STONE)
    pixel.rect(img, 1, 10, 46, 4, STONE[3])
    pixel.rect(img, 1, 10, 46, 1, STONE[4])
    out = line(img)
    pixel.grid(out, 33, 9, ".P.\nPpP", {"P": ROSE[3], "p": ROSE[2]})
    return shadow(out, 25, 27.6, 23, 2.6, FLOOR_SHADE)


def add_to(page) -> None:
    page.thing("stone_seats", seats())
    page.thing("empty_seat", empty_seat())
    page.thing("seat_hollow", seat_hollow())
    page.thing("pillar", pillar(0))
    page.thing("pillar_coral", pillar(1))
    page.thing("pillar_broken", pillar(2))
    page.thing("pillar_fallen", fallen())
    page.thing("tall_window", [[tall_window(f) for f in range(2)]])
    page.thing("side_glass", side_glass())
    page.thing("window_light", window_light())
    page.thing("arch_to_well", [[arch_to_well(f) for f in range(2)]])
    page.thing("carving_boats", carving(0))
    page.thing("carving_beam", carving(1))
    page.thing("mosaic_wave", mosaic_wave())
    page.thing("mosaic_hand", mosaic_hand())
    page.thing("mosaic_roof", mosaic_roof())
    page.thing("hall_lamp", [[hall_lamp(f) for f in range(4)]])
    page.info["objects"]["hall_lamp"]["glow"] = True
    page.thing("urn", urn(0))
    page.thing("urn_b", urn(1))
    page.thing("stone_bench", bench())
    page.thing("chest", chest(), ["closed", "open"])
