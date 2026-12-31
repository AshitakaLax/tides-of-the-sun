"""The archive of the Causeway Vault, and what its keepers left behind: seats, hooks, height marks, tea. And the
machines that still sleep in their niches."""

from __future__ import annotations

import math

import numpy as np

import cave_things as cave
import pixel
import steady
from rig import Rig
from undertow_things import block, disc, ellipse, shaded, tiles
from vault_things import BRASS, IRON, LINE, PLATE, RAMP, RED, RUG, SEA, SHAFT, WELL, WOOD, bolts, done, halo, mix, shadow

AMBER = RAMP["sign_sun"]
PAPER = ["#64505a", "#b59c86", "#e4d2ad", "#fbf2d8", "#fffaea"]
OAK = [WOOD[0], WOOD[1], mix(WOOD[1], WOOD[2], 0.6), WOOD[3], WOOD[4]]
SPINES = [RUG, RAMP["roof"] + [RAMP["roof"][3]], RAMP["teal"] + [RAMP["teal"][3]], [WOOD[0], WOOD[1], WOOD[3], WOOD[4], PAPER[2]], [IRON[0], IRON[1], IRON[3], IRON[4], PLATE[4]]]
WARM_SHADE = WOOD[1]


# Shelves ---------------------------------------------------------------------------------------------

def shelf(wide: int, seed: int) -> np.ndarray:
    """A bookcase four tiles high: ledgers, chart rolls and brass tubes, and a rail for the ladder."""
    img = tiles(wide, 4)
    w = wide * 16
    block(img, 0, 2, w, 60, OAK)
    pixel.rect(img, 0, 2, w, 4, OAK[3])
    pixel.rect(img, 0, 2, w, 1, OAK[4])
    pixel.rect(img, 0, 5, w, 1, BRASS[2])
    pixel.rect(img, 0, 6, w, 1, BRASS[1])
    for bay in range(wide // 2):
        x0 = bay * 32 + 3
        for row in range(4):
            y0 = 8 + row * 13
            pixel.rect(img, x0, y0, 27, 11, WOOD[0])
            x, k = x0 + 1, seed * 7 + bay * 5 + row * 11
            while x < x0 + 26:
                k += 1
                kind = (k * 5 + row * 3) % 13
                if kind == 0 and x < x0 + 18:  # chart rolls, seen from their ends
                    for i, j in ((0, 0), (4, 0), (8, 0), (2, -4), (6, -4)):
                        pixel.paint(img, disc(img, x + 2 + i, y0 + 9 + j, 2.1), PAPER[2])
                        pixel.put(img, x + 2 + i, y0 + 9 + j, PAPER[0])
                        pixel.put(img, x + 1 + i, y0 + 8 + j, PAPER[3])
                    x += 12
                    continue
                if kind == 1:  # a tube of brass
                    pixel.rect(img, x, y0 + 2, 3, 9, BRASS[2])
                    pixel.rect(img, x, y0 + 2, 1, 9, BRASS[3])
                    pixel.rect(img, x, y0 + 4, 3, 1, BRASS[0])
                    x += 4
                    continue
                if kind == 5:  # a gap where somebody has not brought it back
                    x += 3
                    continue
                ramp = SPINES[(k * 3 + bay) % len(SPINES)]
                broad, tall = 2 + (k * 7) % 3, 7 + (k * 5) % 3
                broad = min(broad, x0 + 27 - x)
                pixel.rect(img, x, y0 + 11 - tall, broad, tall, ramp[2])
                pixel.rect(img, x, y0 + 11 - tall, 1, tall, ramp[3])
                if broad > 2:
                    pixel.rect(img, x + broad - 1, y0 + 11 - tall, 1, tall, ramp[1])
                pixel.rect(img, x, y0 + 13 - tall, broad, 1, BRASS[3] if k % 2 else ramp[1])
                x += broad + (1 if k % 6 == 0 else 0)
            pixel.rect(img, x0 - 1, y0 + 11, 29, 1, OAK[3])
            pixel.rect(img, x0 - 1, y0 + 12, 29, 1, OAK[1])
    pixel.rect(img, 0, 60, w, 2, OAK[1])
    return shadow(done(img), w / 2 + 1, 62, w / 2, 2, WARM_SHADE)


def shelf_ladder() -> np.ndarray:
    """A ladder on wheels that leans at the shelves."""
    img = tiles(1, 4)
    for x in (3, 11):
        pixel.rect(img, x, 3, 2, 58, BRASS[2])
        pixel.rect(img, x, 3, 1, 58, BRASS[3])
    for y in range(9, 58, 7):
        pixel.rect(img, 5, y, 6, 2, WOOD[3])
        pixel.rect(img, 5, y + 1, 6, 1, WOOD[1])
    for x in (3, 11):
        pixel.paint(img, disc(img, x + 1, 61, 2), IRON[1])
        pixel.put(img, x + 1, 60, IRON[4])
    return done(img)


def card_cabinet() -> np.ndarray:
    """An index: many small drawers with labels, three by two tiles. One stands open."""
    img = tiles(3, 2)
    block(img, 1, 3, 46, 26, OAK)
    pixel.rect(img, 0, 1, 48, 3, OAK[3])
    pixel.rect(img, 0, 1, 48, 1, OAK[4])
    for row in range(3):
        for col in range(5):
            x, y = 3 + col * 9, 6 + row * 7
            block(img, x, y, 8, 6, OAK)
            pixel.rect(img, x + 2, y + 1, 4, 2, PAPER[3])
            pixel.rect(img, x + 3, y + 4, 2, 1, BRASS[3])
    block(img, 21, 14, 8, 8, OAK)
    pixel.rect(img, 22, 13, 6, 2, PAPER[3])
    pixel.rect(img, 22, 14, 6, 1, PAPER[1])
    pixel.rect(img, 23, 17, 4, 2, PAPER[3])
    pixel.rect(img, 24, 20, 2, 1, BRASS[3])
    return shadow(done(img), 25, 30, 23, 1.8, WARM_SHADE)


def decode_drawer(state: str) -> np.ndarray:
    """A cabinet of iron among all the oak, with a lock of three rings. Open, its lowest drawer has slid out."""
    img = tiles(2, 3)
    open_ = state == "open"
    block(img, 2, 6, 28, 38, IRON)
    pixel.rect(img, 1, 4, 30, 3, IRON[3])
    pixel.rect(img, 1, 4, 30, 1, IRON[4])
    for y in (9, 29):
        pixel.rect(img, 4, y, 24, 1, BRASS[2])
    block(img, 5, 31, 22, 11, IRON)
    if open_:
        pixel.rect(img, 5, 30, 22, 4, IRON[0])
        block(img, 4, 34, 24, 11, IRON)
        pixel.rect(img, 4, 34, 24, 1, BRASS[3])
        pixel.rect(img, 13, 39, 6, 2, BRASS[2])
    else:
        pixel.rect(img, 13, 36, 6, 2, BRASS[2])
    pixel.paint(img, disc(img, 16, 19, 8.6), IRON[0])
    for r, tone in ((8, BRASS[1]), (7.2, BRASS[2]), (5.6, IRON[1]), (4.8, BRASS[2]), (3, IRON[1]), (2.2, WELL[2] if open_ else BRASS[3])):
        pixel.paint(img, disc(img, 16, 19, r), tone)
    turn = (0, 0, 0) if open_ else (2, 5, 1)
    for r, k in ((6.4, turn[0]), (4.0, turn[1])):
        a = math.radians(k * 45 - 90)
        pixel.rect(img, int(16 + steady.cos(a) * r - 0.5), int(19 + steady.sin(a) * r - 0.5), 2, 2, WELL[3] if open_ else IRON[0])
    pixel.rect(img, 15, 7, 2, 3, WELL[2] if open_ else RED[2])
    return shadow(done(img), 17, 45, 14, 2, WARM_SHADE)


# Reading ------------------------------------------------------------------------------------------------

def shade(img: np.ndarray, x: int, y: int) -> None:
    """The shade of a reading lamp: green glass with a brass hem."""
    g = RAMP["dome_glass"]
    pixel.grid(img, x, y, "....tt....\n..cbbbaa..\n.cbbbbbaa.\ncbbbbbbbaa\ndddddddddd", {"a": g[1], "b": g[2], "c": g[3], "t": BRASS[2], "d": BRASS[2]})


def shade_light(img: np.ndarray, x: int, y: int, frame: int, reach: float) -> None:
    pixel.rect(img, x + 1, y + 5, 8, 1, AMBER[4])
    pixel.rect(img, x + 2, y + 6, 6, 1, AMBER[3])
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    dx, dy = np.abs(xx + 0.5 - x - 5), yy - y - 6
    cone = (dy >= 0) & (dy < reach) & (dx < 4 + dy * 0.62) & (img[..., 3] == 0)
    pixel.paint(img, cone & ((xx + yy) % 2 == 0) & (dy < reach * 0.6), AMBER[3])
    pixel.paint(img, cone & (xx % 2 == 0) & (yy % 2 == frame // 2 % 2), AMBER[3])


def reading_table(seed: int) -> np.ndarray:
    """A table for people who stay long: an open book, a cup, a lamp of green glass."""
    img = tiles(4, 2)
    pixel.rect(img, 3, 22, 4, 8, WOOD[1])
    pixel.rect(img, 57, 22, 4, 8, WOOD[1])
    block(img, 1, 9, 62, 14, OAK)
    pixel.rect(img, 1, 9, 62, 1, OAK[4])
    pixel.rect(img, 3, 11, 58, 9, RUG[1])
    pixel.rect(img, 3, 11, 58, 1, RUG[0])
    pixel.rect(img, 1, 21, 62, 2, OAK[1])
    x = 10 if seed % 2 == 0 else 36
    pixel.grid(img, x, 11, ".cccc.cccc.\ncwwwwcwwwwc\ncwllwcwllwc\ncwwwwcwwwwc\ncwlwwcwllwc\ncwwwwcwwwwc\n.bbbb.bbbb.", {"w": PAPER[3], "c": PAPER[2], "l": PAPER[1], "b": WOOD[0]})
    at = 40 if seed % 2 == 0 else 14
    pixel.rect(img, at, 9, 2, 7, BRASS[2])
    pixel.rect(img, at - 3, 15, 8, 2, BRASS[2])
    pixel.rect(img, at - 3, 16, 8, 1, BRASS[1])
    shade(img, at - 4, 3)
    pixel.grid(img, 54 if seed % 2 == 0 else 5, 12, "www.\nwwwk\nwww.", {"w": PLATE[4], "k": PLATE[3]})
    for k, ramp in enumerate((SPINES[1], SPINES[2])):
        pixel.rect(img, (24 if seed % 2 == 0 else 24) + k, 15 - k * 3, 9, 3, ramp[2])
        pixel.rect(img, (24 if seed % 2 == 0 else 24) + k, 15 - k * 3, 9, 1, ramp[3])
        pixel.rect(img, 32 + k, 16 - k * 3, 1, 1, PAPER[3])
    return shadow(done(img), 33, 29, 30, 2.4, WARM_SHADE)


def reading_table_light(seed: int, frame: int) -> np.ndarray:
    img = tiles(4, 2)
    shade_light(img, (40 if seed % 2 == 0 else 14) - 4, 3, frame, 13)
    return img


def reading_chair() -> np.ndarray:
    """A chair with a cushion, pushed back as if somebody would return at once."""
    img = tiles(1, 2)
    pixel.rect(img, 3, 22, 2, 7, WOOD[1])
    pixel.rect(img, 11, 22, 2, 7, WOOD[1])
    block(img, 2, 5, 12, 12, OAK)
    pixel.rect(img, 4, 7, 8, 8, RUG[2])
    pixel.rect(img, 4, 7, 8, 1, RUG[3])
    block(img, 2, 17, 12, 6, OAK)
    pixel.rect(img, 3, 16, 10, 4, RUG[2])
    pixel.rect(img, 3, 16, 10, 1, RUG[3])
    pixel.rect(img, 3, 19, 10, 1, RUG[1])
    return shadow(done(img), 9, 29, 7, 1.8, WARM_SHADE)


def archive_lamp(frame: int) -> np.ndarray:
    """The lamp where one rests and saves: a crystal under glass that looks like a small lighthouse."""
    img = tiles(1, 3)
    block(img, 2, 41, 12, 5, BRASS)
    pixel.rect(img, 5, 26, 6, 15, IRON[2])
    pixel.rect(img, 5, 26, 1, 15, IRON[4])
    pixel.rect(img, 10, 26, 1, 15, IRON[1])
    pixel.rect(img, 5, 32, 6, 2, BRASS[2])
    block(img, 2, 23, 12, 4, BRASS)
    pixel.paint(img, ellipse(img, 8, 15, 6, 8.4), SEA[1])
    pixel.paint(img, ellipse(img, 8, 15, 6, 8.4) & ~ellipse(img, 8.6, 15.4, 5.4, 7.8), SEA[4])
    lit = WELL[4] if frame in (1, 2) else WELL[3]
    pixel.paint(img, pixel.poly(16, 48, [(8, 8), (11, 14), (8, 22), (5, 14)]), WELL[2])
    pixel.paint(img, pixel.poly(16, 48, [(8, 8), (8, 22), (5, 14)]), lit)
    pixel.grid(img, 4, 2, "...bb...\n..bccb..\n.bccbbb.\nbbbbbbbb", {"b": BRASS[2], "c": BRASS[3]})
    return shadow(done(img), 9, 46, 7.4, 1.8, WARM_SHADE)


def archive_lamp_light(frame: int) -> np.ndarray:
    img = tiles(3, 3)
    pixel.paint(img, pixel.poly(48, 48, [(24, 8), (27, 14), (24, 22), (21, 14)]), WELL[2])
    pixel.paint(img, pixel.poly(48, 48, [(24, 8), (24, 22), (21, 14)]), WELL[4] if frame in (1, 2) else WELL[3])
    halo(img, 24, 15, 9, 16, frame, WELL[2])
    return img


# The records -------------------------------------------------------------------------------------------

NAMES = 212


def names_wall() -> np.ndarray:
    """One long wall with two hundred and twelve names in brass, under a wave. Whoever counts the strokes finds
    that none is missing."""
    img = tiles(15, 3)
    w = 240
    slate = [IRON[0], "#1c2740", "#243350", "#324668", IRON[3]]
    pixel.rect(img, 2, 2, w - 4, 44, BRASS[1])
    pixel.rect(img, 2, 2, w - 4, 1, BRASS[3])
    pixel.rect(img, 2, 2, 1, 44, BRASS[3])
    pixel.rect(img, 4, 4, w - 8, 40, slate[0])
    pixel.rect(img, 5, 5, w - 10, 38, slate[2])
    for x in range(5 + 46, w - 10, 46):
        pixel.rect(img, x, 5, 1, 38, slate[1])
        pixel.rect(img, x + 1, 5, 1, 38, slate[3])
    # The wave above, and the ships that ride on it.
    for x in range(8, w - 8):
        y = 11 + round(1.6 * steady.sin(x * 0.2618))
        pixel.put(img, x, y, BRASS[2])
        pixel.put(img, x, y + 1, BRASS[1])
    for x in (30, 78, 126, 174, 214):
        y = 8 + round(1.6 * steady.sin((x + 3) * 0.2618))
        pixel.grid(img, x, y - 4, "...b...\n..bb...\n.bbb...\n...b...\nbbbbbbb\n.bbbbb.", {"b": BRASS[2]})
    count, columns = 0, 53
    for row in range(4):
        for col in range(columns):
            x, y = 14 + col * 4, 18 + row * 6
            pixel.rect(img, x, y, 3, 2, BRASS[2] if (col * 7 + row * 3) % 5 else BRASS[3])
            pixel.rect(img, x, y + 2, 3, 1, slate[1])
            count += 1
    assert count == NAMES
    for x in (3, w - 6):
        for y in (3, 41):
            bolts(img, [(x, y)])
    return done(img)


def flower_jar() -> np.ndarray:
    """A jar with three flowers in it, below the names. They are not old."""
    img = tiles(1, 2)
    g, rose, white = RAMP["vine"], RAMP["sign_star"], PLATE
    for x, y, tip in ((7, 12, 5), (9, 10, 11), (8, 14, 8)):
        pixel.paint(img, Rig(16, 32).limb_mask([(8, 22), (x, y)], [1.2, 1.2]), g[2])
        for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
            pixel.put(img, x + dx, y + dy, rose[2] if tip != 8 else white[4])
        pixel.put(img, x, y, BRASS[3])
    pixel.grid(img, 4, 20, ".cbbbba.\n.cbbbba.\ncbbbbbba\ncbbbbbba\ncbbbbbba\n.bbbbaa.", {"a": SEA[1], "b": SEA[3], "c": SEA[4]})
    return shadow(done(img), 9, 27, 6, 1.6, WARM_SHADE)


def lectern() -> np.ndarray:
    """A desk with one letter under glass: a page full of a firm hand, a stamp of red across it, and a mark."""
    img = tiles(2, 3)
    pixel.rect(img, 13, 28, 6, 15, WOOD[2])
    pixel.rect(img, 13, 28, 1, 15, WOOD[4])
    pixel.rect(img, 18, 28, 1, 15, WOOD[1])
    block(img, 7, 41, 18, 5, OAK)
    desk = pixel.poly(32, 48, [(3, 8), (29, 8), (31, 29), (1, 29)])
    shaded(img, desk, OAK)
    pixel.rect(img, 1, 28, 30, 3, OAK[3])
    pixel.rect(img, 1, 30, 30, 1, OAK[1])
    page = pixel.poly(32, 48, [(7, 10), (25, 10), (26, 27), (6, 27)])
    pixel.paint(img, pixel.grow(page), BRASS[1])
    pixel.paint(img, page, PAPER[3])
    for i, (x, n) in enumerate(((9, 13), (8, 15), (9, 14), (8, 11))):
        pixel.rect(img, x, 12 + i * 2, n, 1, PAPER[1])
    pixel.grid(img, 8, 20, cave.MARK, {"k": WOOD[0], "b": BRASS[1], "w": PAPER[3], "e": WOOD[0], "r": RED[2]})
    pixel.grid(img, 17, 19, "rrrrrrrr\nr.rr.r.r\nrr.rr.rr\nrrrrrrrr", {"r": RED[1]})
    for i in range(4):
        pixel.put(img, 24 - i, 11 + i, PAPER[4])
    return shadow(done(img), 17, 45, 12, 2, WARM_SHADE)


def code_terminal() -> np.ndarray:
    """An iron desk that knows one word. Five rings of letters stand above its screen."""
    img = tiles(3, 3)
    block(img, 5, 30, 38, 15, IRON)
    pixel.rect(img, 3, 43, 42, 3, BRASS[1])
    pixel.rect(img, 3, 43, 42, 1, BRASS[2])
    block(img, 2, 4, 44, 27, IRON)
    pixel.rect(img, 2, 4, 44, 2, BRASS[2])
    pixel.rect(img, 2, 4, 44, 1, BRASS[3])
    for k in range(5):
        x = 6 + k * 7
        block(img, x + 1, 8, 6, 8, BRASS)
        pixel.rect(img, x + 2, 10, 4, 4, PAPER[3])
        pixel.rect(img, x + 2, 10, 4, 1, PAPER[1])
    pixel.rect(img, 6, 18, 36, 11, IRON[0])
    for x in (10, 18, 26, 34):
        pixel.rect(img, x, 34, 5, 3, BRASS[2])
        pixel.rect(img, x, 36, 5, 1, BRASS[1])
    return shadow(done(img), 25, 46, 22, 2, WARM_SHADE)


def code_terminal_light(frame: int) -> np.ndarray:
    """Five letters nobody can read from here, and a cursor that waits for a sixth."""
    img = tiles(3, 3)
    letters = (".k.\nkkk\n.k.\nk.k", "k..\nkkk\n..k\n.k.", "kkk\n...\nk.k\n.k.", "..k\n.k.\nkkk\n.k.", "k.k\n.k.\n...\nkkk")
    for k, rows in enumerate(letters):
        pixel.grid(img, 9 + k * 5, 21, rows, {"k": WELL[3]})
    if frame % 4 < 2:
        pixel.rect(img, 35, 21, 2, 4, WELL[4])
    pixel.rect(img, 9, 26, 27, 1, WELL[1])
    return img


def sea_globe() -> np.ndarray:
    """A globe that shows the sea as it was known then: five islands, and a white spot in the south."""
    img = tiles(2, 3)
    pixel.rect(img, 15, 30, 3, 12, BRASS[2])
    pixel.rect(img, 17, 30, 1, 12, BRASS[1])
    block(img, 7, 41, 18, 4, BRASS)
    pixel.paint(img, disc(img, 16, 18, 13.6), BRASS[1])
    pixel.paint(img, disc(img, 15.6, 17.6, 13), BRASS[2])
    pixel.paint(img, disc(img, 16, 18, 11.6), SEA[1])
    pixel.paint(img, disc(img, 15, 17, 10.4), SEA[2])
    pixel.paint(img, disc(img, 13.6, 15.4, 7) & (np.mgrid[0:48, 0:32][0] % 4 == 1), SEA[3])
    for x, y, rows in ((9, 12, ".gg\nggg"), (16, 10, "gg\n.g"), (20, 17, "gg\ngg"), (11, 20, "ggg\n.g."), (17, 23, "g")):
        pixel.grid(img, x, y, rows, {"g": BRASS[3]})
    pixel.rect(img, 14, 26, 5, 2, PLATE[4])
    return shadow(done(img), 17, 45, 11, 2, WARM_SHADE)


def book_cart() -> np.ndarray:
    """A trolley with ledgers that somebody meant to put back."""
    img = tiles(2, 2)
    for y in (12, 22):
        block(img, 2, y, 28, 3, OAK)
        for k in range(8):
            ramp = SPINES[(k * 3 + y) % 5]
            tall = 6 + (k * 5 + y) % 3
            pixel.rect(img, 4 + k * 3, y - tall, 3, tall, ramp[2])
            pixel.rect(img, 4 + k * 3, y - tall, 1, tall, ramp[3])
    for x in (2, 28):
        pixel.rect(img, x, 3, 2, 24, BRASS[2])
        pixel.rect(img, x, 3, 1, 24, BRASS[3])
    for x in (5, 26):
        pixel.paint(img, disc(img, x, 28, 2.6), IRON[1])
        pixel.put(img, x - 1, 27, IRON[4])
    return shadow(done(img), 17, 29.6, 14, 1.8, WARM_SHADE)


# What the keepers left ------------------------------------------------------------------------------------

def bench() -> np.ndarray:
    """A bench for tired guards, with a cushion that somebody has mended with a patch."""
    img = tiles(3, 2)
    for x in (4, 40):
        pixel.rect(img, x, 22, 4, 7, IRON[1])
        pixel.rect(img, x, 22, 1, 7, IRON[3])
    block(img, 1, 5, 46, 7, OAK)
    pixel.rect(img, 1, 5, 46, 1, OAK[4])
    block(img, 1, 14, 46, 9, OAK)
    pixel.rect(img, 3, 12, 42, 7, RUG[2])
    pixel.rect(img, 3, 12, 42, 1, RUG[3])
    pixel.rect(img, 3, 18, 42, 1, RUG[1])
    pixel.rect(img, 23, 12, 1, 7, RUG[1])
    rose = RAMP["roof"]
    pixel.rect(img, 31, 13, 6, 5, rose[2])
    for x in range(30, 38, 2):
        pixel.put(img, x, 13, PAPER[3])
        pixel.put(img, x, 17, PAPER[3])
    return shadow(done(img), 25, 29, 23, 2)


def height_marks() -> np.ndarray:
    """Strokes in the enamel with small dates: a child has grown up here. The highest one is as high as a guard's belt."""
    img = tiles(1, 2)
    pixel.rect(img, 3, 3, 11, 28, PLATE[3])
    pixel.rect(img, 3, 3, 11, 1, PLATE[4])
    pixel.rect(img, 13, 3, 1, 28, PLATE[1])
    pixel.rect(img, 3, 30, 11, 1, PLATE[1])
    for y, n, color in ((27, 5, RAMP["sign_star"][1]), (24, 4, RAMP["sign_moon"][1]), (20, 6, SEA[1]), (17, 5, RAMP["sign_fish"][1]), (13, 6, RAMP["roof"][1]), (10, 5, RUG[2])):
        pixel.rect(img, 4, y, n, 1, color)
        pixel.rect(img, 10, y, 2, 1, IRON[2])
    pixel.grid(img, 5, 5, "r.r.r\n.rrr.\nr...r", {"r": RAMP["roof"][2]})  # a crab drawn on top
    return done(img)


def hooks() -> np.ndarray:
    """Three hooks: a keeper's cap, a raincoat, and below them a very small raincoat in yellow."""
    img = tiles(2, 2)
    block(img, 1, 3, 30, 4, OAK)
    blue, sun = RUG, RAMP["sign_sun"]
    pixel.grid(img, 2, 6, "...kk....\n..bbbb...\n.bcbbbb..\n.bbbbbbb.\nkkkkkkkkk\n.kkkkkkk.", {"b": blue[2], "c": blue[3], "k": blue[0]})
    coat = pixel.poly(32, 32, [(15, 6), (17, 6), (21, 10), (22, 26), (11, 26), (12, 10)])
    shaded(img, coat, [blue[0], blue[1], blue[2], blue[3]])
    pixel.rect(img, 16, 10, 1, 15, blue[0])
    for y in (13, 17, 21):
        pixel.put(img, 17, y, BRASS[3])
    small = pixel.poly(32, 32, [(26, 9), (27, 9), (29, 12), (30, 21), (23, 21), (24, 12)])
    shaded(img, small, [sun[0], sun[1], sun[2], sun[3]])
    pixel.rect(img, 26, 12, 1, 8, sun[1])
    for x in (5, 15, 26):
        pixel.rect(img, x, 4, 2, 3, BRASS[2])
        pixel.put(img, x, 4, BRASS[4])
    return done(img)


def stool() -> np.ndarray:
    """A step for somebody who is too small for the window."""
    img = tiles(1, 1)
    pixel.rect(img, 3, 9, 2, 5, WOOD[1])
    pixel.rect(img, 11, 9, 2, 5, WOOD[1])
    block(img, 2, 5, 12, 4, [OAK[0], OAK[1], OAK[3], OAK[4]])
    pixel.rect(img, 5, 6, 2, 1, RAMP["sign_star"][2])
    pixel.rect(img, 9, 6, 2, 1, RAMP["sign_star"][2])
    return shadow(done(img), 9, 14, 6.6, 1.6)


def tea_corner(frame: int) -> np.ndarray:
    """A small stove with a kettle and two cups, of which one is much smaller. It is warm: some machine still makes
    tea for the watch."""
    img = tiles(2, 2)
    block(img, 2, 14, 18, 15, IRON)
    pixel.rect(img, 1, 12, 20, 3, IRON[3])
    pixel.rect(img, 1, 12, 20, 1, IRON[4])
    pixel.rect(img, 6, 18, 10, 7, IRON[0])
    pixel.rect(img, 7, 20, 8, 4, AMBER[1])
    pixel.rect(img, 8 + frame % 2, 20, 3, 3, AMBER[2])
    pixel.rect(img, 12 - frame % 2, 21, 2, 2, AMBER[3])
    pixel.rect(img, 6, 26, 10, 1, BRASS[2])
    pixel.grid(img, 4, 3, "...bb......\n..cbbb.....\n.cbbbba.bb.\n.cbbbbabb..\n.cbbbbab...\n.bbbbaa....\n..aaaa.....", {"a": BRASS[1], "b": BRASS[2], "c": BRASS[3]})
    block(img, 22, 17, 9, 3, OAK)
    pixel.rect(img, 23, 20, 1, 9, WOOD[1])
    pixel.rect(img, 29, 20, 1, 9, WOOD[1])
    pixel.grid(img, 22, 12, "www..\nwwwk.\nwww..\nwww..\nwww..", {"w": PLATE[4], "k": PLATE[3]})
    pixel.grid(img, 27, 14, "ss.\nssk\nss.", {"s": RAMP["sign_star"][3], "k": RAMP["sign_star"][2]})
    out = done(img)
    for i in range(3):
        y = 2 - (frame + i * 2) % 4
        if y >= 0:
            pixel.put(out, 12 + i % 2, y, PLATE[4])
    return shadow(out, 17, 29.6, 14, 1.8)


def child_drawing() -> np.ndarray:
    """A drawing in a frame of brass: a big round machine with one eye, and a small person who holds its hand."""
    img = tiles(2, 2)
    block(img, 3, 3, 26, 23, BRASS)
    pixel.rect(img, 5, 5, 22, 19, PAPER[3])
    pixel.grid(img, 6, 6, """
......bbbbbb........
.....b......b....y..
....b..kkkk..b..y.y.
....b..k..k..b...y..
....b..k.kk..b......
....b..kkkk..b..rr..
.b..b........b..rr..
..bbb..yyyy..bb.....
....b..yyyy..b.brrr.
....b........b..brbr
.....bbbbbbbb...rrr.
......b....b....r.r.
.....bb...bb...rr.rr
....................
gggggggggggggggggggg
.g..g.gg..g..g.g..g.
""", {"b": RUG[2], "k": WOOD[0], "y": AMBER[2], "r": RAMP["sign_star"][1], "g": RAMP["sign_fish"][1]})
    return done(img)


def roster() -> np.ndarray:
    """The duty board: little brass tags on hooks. Most hooks are empty, and three tags still hang under `rest`."""
    img = tiles(2, 2)
    block(img, 1, 4, 30, 22, OAK)
    pixel.rect(img, 3, 6, 26, 18, RUG[1])
    pixel.rect(img, 3, 6, 26, 1, RUG[0])
    pixel.rect(img, 4, 8, 11, 2, PLATE[4])
    pixel.rect(img, 17, 8, 11, 2, PLATE[4])
    pixel.rect(img, 16, 7, 1, 16, RUG[3])
    for row in range(3):
        for col in range(3):
            for x0 in (5, 18):
                pixel.put(img, x0 + col * 4, 12 + row * 4, BRASS[1])
    for x, y in ((18, 13), (22, 13), (18, 17)):
        pixel.rect(img, x, y, 3, 3, BRASS[2])
        pixel.put(img, x, y, BRASS[4])
        pixel.put(img, x + 2, y + 2, BRASS[1])
    return done(img)


def toy_fish() -> np.ndarray:
    """A wooden fish on wheels, with a string."""
    img = tiles(1, 1)
    red = RAMP["roof"]
    pixel.grid(img, 0, 3, """
.b...bbbb...
.bb.bcccbb..
.bbbcccccwb.
..bbbbbbbkb.
.bbbbbabbbb.
.bb.aabbba..
.b...aaaa...
""", {"a": red[1], "b": red[2], "c": red[3], "w": PAPER[3], "k": WOOD[0]})
    for x in (4, 8):
        pixel.rect(img, x, 10, 3, 3, BRASS[2])
        pixel.put(img, x + 1, 11, BRASS[0])
    for x, y in ((12, 9), (13, 10), (14, 10), (15, 11)):
        pixel.put(img, x, y, PAPER[2])
    return shadow(done(img), 8, 13, 6, 1.4)


def bucket(frame: int) -> np.ndarray:
    """A pail that catches the drops of the whole sea."""
    img = tiles(1, 2)
    pixel.grid(img, 3, 20, "ccbbbbbbaa\nkwwwwwwwwk\nccbbbbbbaa\n.cbbbbbba.\n.cbbbbbba.\n.cbbbbbba.\n..bbbbbb..", {"a": IRON[1], "b": IRON[2], "c": IRON[4], "w": SEA[3], "k": IRON[1]})
    out = done(img)
    if frame < 3:
        y = 2 + frame * 8
        pixel.rect(out, 8, y, 1, 2, SEA[4])
        pixel.put(out, 8, y + 2, "#ffffff")
    else:
        for x in (5, 11):
            pixel.put(out, x, 19, SEA[4])
        pixel.rect(out, 6, 21, 5, 1, SEA[4])
    return shadow(out, 9, 27, 6, 1.6)


def trunk() -> np.ndarray:
    """A chest of iron for tools, two tiles wide."""
    img = tiles(2, 2)
    block(img, 2, 12, 28, 17, IRON)
    pixel.rect(img, 1, 9, 30, 6, IRON[2])
    pixel.rect(img, 1, 9, 30, 1, IRON[4])
    pixel.rect(img, 1, 14, 30, 1, IRON[0])
    for x in (6, 23):
        pixel.rect(img, x, 9, 3, 20, BRASS[2])
        pixel.rect(img, x + 2, 9, 1, 20, BRASS[1])
        pixel.put(img, x, 9, BRASS[4])
    block(img, 13, 13, 6, 5, BRASS)
    pixel.rect(img, 15, 15, 2, 2, IRON[0])
    pixel.grid(img, 11, 21, ".kk...kk.\nk..k.k..k\n....k....\n.kk...kk.\nk..k.k..k", {"k": IRON[3]})
    return shadow(done(img), 17, 29.6, 15, 1.8)


# The sleepers ------------------------------------------------------------------------------------------

def sleeper(kind: str) -> np.ndarray:
    """A machine of the watch in its niche, as tall as the wall: round shoulders, a chest behind shutters like
    eyelids, one eye that is shut. `folded` has its hands in its lap, `blanket` was tucked in by somebody."""
    img = tiles(4, 4)
    w, h = 64, 64
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    arch = pixel.poly(w, h, [(3, 63), (3, 20), (8, 9), (18, 2), (46, 2), (56, 9), (61, 20), (61, 63)])
    inner = pixel.poly(w, h, [(7, 63), (7, 21), (12, 12), (20, 6), (44, 6), (52, 12), (57, 21), (57, 63)])
    pixel.paint(img, arch, BRASS[1])
    pixel.paint(img, arch & ~pixel.shift(arch, 1, 1), BRASS[3])
    pixel.paint(img, pixel.grow(inner), BRASS[0])
    pixel.paint(img, inner, SHAFT[0])
    pixel.paint(img, inner & (yy > 50), SHAFT[2])
    body = pixel.new(w, h)
    for side in (-1, 1):
        leg = f.limb_mask([(32 + side * 8, 48), (32 + side * 9, 59)], [9, 11])
        pixel.over(body, f.tone(leg, IRON, 1, 2))
    layers = [f.layer(body)]
    torso = pixel.new(w, h)
    round_ = ellipse(torso, 32, 36, 16, 18)
    pixel.over(torso, f.tone(round_, IRON, 2, 3))
    pixel.paint(torso, round_ & ellipse(torso, 25, 25, 6, 4), IRON[3])
    pixel.paint(torso, ellipse(torso, 32, 39, 11, 11), BRASS[1])
    pixel.paint(torso, ellipse(torso, 31.6, 38.6, 10.4, 10.4), BRASS[2])
    chest = ellipse(torso, 32, 39, 9.4, 9.4)
    pixel.paint(torso, chest, IRON[2])
    for k in range(-2, 3):
        bow = yy - 39 - k * 4 - 1.4 * (1 - ((xx + 0.5 - 32) / 10) ** 2)
        pixel.paint(torso, chest & (bow >= 0) & (bow < 1), IRON[4])
        pixel.paint(torso, chest & (bow >= 1) & (bow < 2), IRON[0])
    layers.append(f.layer(torso))
    for side in (-1, 1):  # round shoulders, and arms that end in hands of brass in its lap
        layers.append(f.limb([(32 + side * 18, 32), (32 + side * 19, 41), (32 + side * 13, 48)], [9, 8, 7], "vault_iron", lit=1, dark=2))
        cap = pixel.new(w, h)
        ball = ellipse(cap, 32 + side * 17, 27, 7, 7.4)
        pixel.over(cap, f.tone(ball, IRON, 2, 2))
        pixel.paint(cap, ball & (yy == 31), BRASS[2])
        layers.append(f.layer(cap))
        layers.append(f.limb([(32 + side * 13, 49), (32 + side * 5, 51)], [7, 7.4], "crown_brass"))
    head = pixel.new(w, h)
    dome = ellipse(head, 32, 18, 10.6, 9)
    pixel.over(head, f.tone(dome, BRASS, 2, 2))
    pixel.paint(head, ellipse(head, 32, 19, 6.4, 5.6), BRASS[0])
    lid = ellipse(head, 32, 19, 5.4, 4.6)
    pixel.paint(head, lid, IRON[3])
    pixel.paint(head, lid & (yy < 17), IRON[4])
    bow = yy - 20 - 1.6 * (1 - ((xx + 0.5 - 32) / 5.4) ** 2)
    pixel.paint(head, lid & (bow >= 0) & (bow < 1), IRON[0])
    pixel.paint(head, lid & (bow >= 1), IRON[2])
    pixel.rect(head, 31, 7, 2, 3, IRON[3])
    layers.append(f.layer(head))
    if kind == "blanket":
        rose = RAMP["roof"]
        cloth = pixel.new(w, h)
        spread = pixel.poly(w, h, [(13, 42), (24, 39), (40, 40), (51, 43), (53, 62), (11, 62)])
        pixel.paint(cloth, spread, rose[2])
        pixel.paint(cloth, spread & ((xx + yy) % 12 < 2), rose[3])
        pixel.paint(cloth, spread & ((xx - yy) % 12 < 2), rose[1])
        pixel.paint(cloth, spread & ~pixel.shift(spread, 0, 2), PAPER[3])
        layers.append(f.layer(cloth))
    figure = pixel.stack(layers, LINE)
    pixel.over(img, np.where(inner[..., None], figure, 0).astype(np.uint8))
    pixel.rect(img, 2, 60, 60, 4, BRASS[2])
    pixel.rect(img, 2, 60, 60, 1, BRASS[3])
    pixel.rect(img, 2, 63, 60, 1, BRASS[1])
    return done(img)


def sleeper_light(frame: int) -> np.ndarray:
    """A service lamp on the chest of a sleeper that breathes very slowly."""
    img = tiles(4, 4)
    ramp = AMBER
    if frame in (1, 2):
        pixel.rect(img, 47, 34, 2, 2, ramp[2])
        pixel.put(img, 47, 34, ramp[3])
    else:
        pixel.rect(img, 47, 34, 2, 2, ramp[1])
    return img


def ring_map() -> np.ndarray:
    """A relief on the wall that shows the Ring from above: the round way, the hub, the four terminals, and eight
    doors in the colors of their terminals. A bar is a door, a square is a terminal."""
    img = tiles(5, 4)
    block(img, 2, 2, 76, 60, BRASS)
    pixel.rect(img, 4, 4, 72, 56, RUG[0])
    pixel.rect(img, 5, 5, 70, 54, RUG[1])
    pixel.paint(img, ellipse(img, 40, 32, 34, 25.4), IRON[0])
    pixel.paint(img, ellipse(img, 40, 32, 33, 24.4), PLATE[2])
    pixel.paint(img, ellipse(img, 39.6, 31.4, 33, 24.4) & ~ellipse(img, 40.4, 32.6, 33, 24.4), PLATE[4])
    pixel.paint(img, ellipse(img, 40, 32, 24, 15.6), IRON[0])
    pixel.paint(img, ellipse(img, 40, 31, 11, 8), IRON[3])
    pixel.paint(img, ellipse(img, 40, 31, 10, 7), PLATE[3])
    pixel.rect(img, 38, 38, 4, 5, IRON[3])  # the way from the hub over the bridge
    pixel.rect(img, 38, 41, 18, 3, IRON[3])
    pixel.rect(img, 53, 33, 5, 11, IRON[3])
    pixel.rect(img, 53, 32, 12, 5, PLATE[2])
    pixel.rect(img, 52, 23, 8, 8, IRON[3])
    pixel.rect(img, 53, 24, 6, 6, PLATE[3])
    pixel.rect(img, 25, 41, 8, 8, IRON[3])
    pixel.rect(img, 26, 42, 6, 5, PLATE[3])
    pixel.rect(img, 37, 55, 6, 4, PLATE[2])
    pixel.rect(img, 37, 5, 6, 4, PLATE[2])

    def color(way: str) -> list[str]:
        return RAMP["sign_" + way]

    for way, x, y, w in (("sun", 7, 40, 11), ("sun", 26, 47, 6), ("fish", 7, 25, 11), ("fish", 37, 38, 6),
                         ("star", 62, 40, 11), ("star", 53, 38, 5), ("moon", 62, 25, 11), ("moon", 53, 29, 6)):
        pixel.rect(img, x, y, w, 3, IRON[0])
        pixel.rect(img, x, y, w, 2, color(way)[2])
        pixel.rect(img, x, y, w, 1, color(way)[3])
    for way, x, y in (("sun", 14, 45), ("fish", 11, 32), ("star", 66, 35), ("moon", 60, 17)):
        pixel.rect(img, x, y, 5, 5, IRON[0])
        pixel.rect(img, x + 1, y + 1, 3, 3, color(way)[3])
        pixel.put(img, x + 2, y + 2, PLATE[4])
    pixel.paint(img, disc(img, 40, 31, 3), WELL[1])
    pixel.paint(img, disc(img, 40, 31, 2), WELL[3])
    return done(img)
