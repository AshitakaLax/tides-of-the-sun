"""The palace garden: a bandstand, a fountain, roses, clipped hedges, and statues whose noses are worn away,
because it brings luck to touch them."""

from __future__ import annotations

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from kingsreach_kit import BRASS, BRASS_INK, CLOTH, CREST, LEAF, PROOF, STONE, TRIM, Stone

CLIP, GRASS, STAT = RAMP["clipped"], RAMP["palace_garden"], RAMP["bridge_stone"]


def _oval(f: Stone, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1


# Music ---------------------------------------------------------------------------------------------

def bandstand_floor() -> np.ndarray:
    """The round stage of the bandstand, eight by four tiles, one step high."""
    f = Stone(8, 4)
    img, s, w = f.blank(), RAMP["honey_flag"], RAMP["wood"]
    side = _oval(f, 64, 35, 62, 27)
    top = _oval(f, 64, 29, 62, 27)
    pixel.paint(img, side | top, s[1])
    pixel.paint(img, side & ~top & (f.xx % 12 == 0), s[0])
    pixel.paint(img, (side | top) & ~pixel.shift(side, 0, -1), s[0])
    pixel.paint(img, top, s[4])
    boards = _oval(f, 64, 29, 58, 24)
    pixel.paint(img, boards, w[3])
    pixel.paint(img, boards & (f.yy % 5 == 0), w[2])
    pixel.paint(img, boards & (f.yy % 5 == 1), blend(w[3], w[4], 0.5))
    pixel.paint(img, boards & (f.yy % 5 != 0) & ((f.xx + f.yy // 5 * 17) % 41 == 0), w[2])
    pixel.paint(img, boards & ~pixel.shift(boards, 0, 1), w[1])
    return img


def bandstand_roof() -> np.ndarray:
    """What stands on it: six thin columns and a red roof like a hat. One sees the band between the columns."""
    f = Stone(8, 7)
    layers = []
    for x, y in ((22, 88), (106, 88)):  # the far columns
        layers.append(f.limb([(x, y), (x, 40)], [3, 3], "trim_stone"))
        layers.append(f.limb([(x - 2, y), (x + 2, y)], [3, 3], "trim_stone"))
    roof = f.slope([(62, 6), (66, 6), (126, 38), (2, 38)], PROOF, ridge=False)
    eave = f.blank()
    pixel.rect(eave, 5, 39, 118, 4, TRIM[2])
    pixel.rect(eave, 5, 39, 118, 1, TRIM[3])
    pixel.rect(eave, 5, 42, 118, 1, TRIM[1])
    for k, x in enumerate(range(6, 122, 8)):  # a hem of cloth
        tone = CLOTH if k % 2 else RAMP["cream"]
        for y in range(6):
            pixel.rect(eave, x + (y > 3), 43 + y, 7 - 2 * (y > 3), 1, tone[2 if tone is CLOTH else 3])
    layers += [f.layer(eave), roof, f.finial(64, 8)]
    for x in (8, 119):
        layers.append(f.limb([(x, 104), (x, 47)], [4, 4], "trim_stone"))
        layers.append(f.limb([(x - 3, 105), (x + 3, 105)], [3, 3], "trim_stone"))
    return f.done(layers)


def music_stand() -> np.ndarray:
    f = Stone(1, 2)
    page = f.blank()
    pixel.rect(page, 3, 9, 11, 8, RAMP["cream"][3])
    pixel.rect(page, 8, 9, 1, 8, RAMP["cream"][1])
    for y in (11, 13, 15):
        pixel.rect(page, 4, y, 3, 1, "#2b2233")
        pixel.rect(page, 10, y, 3, 1, "#2b2233")
    return f.done([f.limb([(8, 27), (8, 17)], [1.6, 1.6], "crown_brass"), f.limb([(4, 30), (8, 26), (12, 30)], [1.6, 1.6, 1.6], "crown_brass"), f.layer(page)], (9, 30.4, 5, 1.2))


# Water ---------------------------------------------------------------------------------------------

def garden_fountain(frame: int) -> np.ndarray:
    """Three basins, one above the other, and on top a brass fish with a crown. The fish looks surprised."""
    f = Stone(5, 6)
    m, img = RAMP["lagoon"], f.blank()
    low, rim = _oval(f, 40, 78, 38, 14), _oval(f, 40, 70, 38, 15)
    wall = low | rim | f.box(2, 70, 76, 8)
    pixel.paint(img, wall, TRIM[2])
    pixel.paint(img, wall & (f.xx < 20), TRIM[3])
    pixel.paint(img, wall & (f.xx > 58), TRIM[1])
    pixel.paint(img, wall & (f.xx % 13 == 6), TRIM[1])
    pixel.paint(img, rim, TRIM[3])
    pool = _oval(f, 40, 70, 34, 12)
    pixel.paint(img, pool, m[1])
    pixel.paint(img, pool & pixel.shift(pool, 0, 2), m[2])
    for k in range(9):  # rings that run outward
        a, r = np.radians(k * 40 + frame * 13), 0.5 + (frame * 0.12 + k * 0.17) % 0.42
        x, y = round(40 + 33 * r * steady.cos(a)), round(71 + 11 * r * steady.sin(a))
        pixel.rect(img, x - 1, y, 4, 1, m[3])
    layers = [f.layer(img)]
    for cy, rx, ry, neck in ((49, 21, 6, 16), (32, 12, 4, 12)):
        dish = f.blank()
        pixel.rect(dish, 37, cy + 2, 6, neck, TRIM[2])
        pixel.rect(dish, 37, cy + 2, 2, neck, TRIM[3])
        pixel.rect(dish, 42, cy + 2, 1, neck, TRIM[1])
        under = _oval(f, 40, cy + 3, rx - 2, ry) & (f.yy >= cy)
        pixel.paint(dish, under, TRIM[1])
        plate = _oval(f, 40, cy, rx, ry)
        pixel.paint(dish, plate, TRIM[3])
        pixel.paint(dish, _oval(f, 40, cy, rx - 2.4, ry - 1.4), m[2])
        pixel.paint(dish, _oval(f, 40, cy, rx - 2.4, ry - 1.4) & (f.yy < cy - ry / 3), m[1])
        layers.append(f.layer(dish))
    falls = f.blank()
    for x, y0, y1 in ((20, 50, 68), (27, 53, 73), (40, 54, 76), (53, 53, 73), (60, 50, 68), (29, 33, 46), (51, 33, 46), (40, 36, 50)):
        for y in range(y0, y1):
            if (y + frame * 4 + x) % 12 < 9:
                pixel.put(falls, x, y, m[3] if (y + frame * 4 + x) % 12 > 2 else m[4])
        pixel.rect(falls, x - 1 - frame % 2, y1, 3 + frame % 2 * 2, 1, m[4])
    layers.append(falls)
    layers.append(f.grid("....3.3.3....\n....33333....\n....22222....\n...3333322...\n..332222221..\n3.3wk222kw1.2\n3333222222122\n.32222o222221\n3.3222o222212\n..322222221..\n...3222211...\n....32221....\n...32.2.21...", BRASS_INK | {"k": "#2b2233", "w": "#ffffff", "o": BRASS[0]}, 34, 14))
    jet = f.blank()
    for k, (x, y) in enumerate(((37, 12), (35, 11), (33, 11), (31, 13), (30, 16), (29, 20), (29, 25), (43, 12), (45, 11), (47, 11), (49, 13), (50, 16), (51, 20), (51, 25))):
        if (k + frame) % 4:
            pixel.put(jet, x, y, m[4])
    layers.append(jet)
    return f.done(layers, (43, 91, 38, 3))


# Stone people --------------------------------------------------------------------------------------

FIGURES = {
    "king": """
....3.3.3...
....33333...
....33332...
....32222...
...3n2k22...
....32222...
....33321...
...3333221..
..333332221.
.33332322221
.33322322221
.332223221.1
.33222322112
.32.22322112
.32.2232211.
.33322322211
..3.2232221.
....2232221.
...32232221.
...322322211
..3222322221
..3222322221
..3222322221
..3222222221
""",
    "queen": """
....3.3.3...
....33333...
....33322...
...332222...
...33n2k2...
...3322221..
...33333221.
....333321..
...3333221..
..333332221.
..3233322.21
..3233222.21
..3323222.21
...33322221.
....33222...
...3332221..
...3323221..
..33323222..
..333232221.
.3332322221.
.33323222221
.33232222221
333232222221
.33322222211
""",
    "sailor": """
....33333...
...3333322..
...2222222..
....32222...
...3n2k22...
....32222...
....33321...
...333322.33
..3333322133
.33333322231
.3332322221.
.3322322211.
.3312322211.
.3312322211.
.3112222211.
.33.222221..
..3.333321..
....33.22...
....32.22...
....32.21...
....32.21...
....32.21...
...332.221..
...322.221..
""",
}


def statue(name: str) -> np.ndarray:
    """A person of white stone on a pedestal. Only the nose shines."""
    f = Stone(2, 4)
    ink = {"1": STAT[1], "2": STAT[2], "3": STAT[3], "k": STAT[0], "n": "#ffffff"}
    base = f.blank()
    for x, y, w, h in ((5, 36, 22, 4), (7, 40, 18, 15), (4, 55, 24, 6)):
        pixel.rect(base, x, y, w, h, STONE[2])
        pixel.rect(base, x, y, w, 1, STONE[3])
        pixel.rect(base, x + w - 4, y, 4, h, STONE[1])
        pixel.rect(base, x, y + h - 1, w, 1, STONE[1])
    plate = f.blank()
    pixel.rect(plate, 10, 44, 11, 6, BRASS[2])
    pixel.rect(plate, 10, 44, 11, 1, BRASS[3])
    pixel.rect(plate, 12, 46, 7, 1, BRASS[0])
    pixel.rect(plate, 12, 48, 5, 1, BRASS[0])
    moss = f.dots([(8, 53, CLIP[2]), (9, 54, CLIP[2]), (8, 54, CLIP[3]), (24, 58, CLIP[2]), (23, 59, CLIP[3]), (6, 38, CLIP[2])])
    return f.done([f.layer(base), f.layer(plate, line=False), f.grid(FIGURES[name], ink, 10, 12), moss], (18, 62, 14, 1.8))


def garden_bench() -> np.ndarray:
    """A bench of pale stone. It is just wide enough for two who do not mind."""
    f = Stone(3, 2)
    img = f.blank()
    pixel.rect(img, 3, 6, 42, 9, TRIM[2])
    pixel.rect(img, 3, 6, 42, 1, TRIM[3])
    for x in range(7, 42, 6):
        pixel.rect(img, x, 9, 3, 4, TRIM[1])
    pixel.rect(img, 3, 14, 42, 1, TRIM[1])
    pixel.rect(img, 2, 16, 44, 4, TRIM[3])
    pixel.rect(img, 2, 20, 44, 2, TRIM[1])
    for x in (5, 37):
        pixel.rect(img, x, 22, 6, 7, TRIM[2])
        pixel.rect(img, x + 4, 22, 2, 7, TRIM[1])
    for x in (1, 43):
        pixel.rect(img, x, 3, 4, 14, TRIM[2])
        pixel.rect(img, x, 3, 4, 2, TRIM[3])
    return f.done([f.layer(img)], (25, 30, 21, 1.4))


# Green things --------------------------------------------------------------------------------------

def _leaves(f: Stone, mask: np.ndarray, ramp: list[str], seed: int = 0) -> np.ndarray:
    """A clipped mass of leaves, lit from the top left."""
    img = f.blank()
    rough = (f.xx * 7 + f.yy * 5 + seed) % 11
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, mask & ~pixel.shift(mask, -3, -4), ramp[1])
    pixel.paint(img, mask & (rough < 2), ramp[1])
    lit = mask & pixel.shift(mask, -4, -5) & ~pixel.shift(mask, 5, 6)
    pixel.paint(img, lit, ramp[3])
    pixel.paint(img, lit & (rough < 3), ramp[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), ramp[4])
    return f.layer(img)


def topiary(shape: str) -> np.ndarray:
    """Trees that have been told what to be."""
    f = Stone(2, 4)
    tub = f.blank()
    pixel.rect(tub, 9, 50, 14, 11, PROOF[2])
    pixel.rect(tub, 9, 50, 3, 11, PROOF[3])
    pixel.rect(tub, 20, 50, 3, 11, PROOF[1])
    pixel.rect(tub, 8, 49, 16, 3, PROOF[3])
    if shape == "balls":
        mask = pixel.disc(f.w, f.h, 16, 37, 9.4) | pixel.disc(f.w, f.h, 16, 21, 7) | pixel.disc(f.w, f.h, 16, 9, 4.6)
    elif shape == "cone":
        mask = pixel.poly(f.w, f.h, [(16, 3), (27, 46), (5, 46)])
    else:  # the gardener says that it is an anchor
        mask = pixel.disc(f.w, f.h, 16, 38, 10.4) | f.box(5, 28, 22, 10) & (np.abs(f.xx - 16) > 6) | f.box(14, 12, 5, 26) | f.box(9, 17, 15, 5) | pixel.disc(f.w, f.h, 16, 9, 5)
        mask &= ~pixel.disc(f.w, f.h, 16, 9, 2)
    trunk = f.limb([(16, 52), (16, 14)], [3, 2.4], "wood")
    return f.done([trunk, _leaves(f, mask, CLIP, 3), f.layer(tub)], (18, 62, 11, 1.6))


def rose_bed(ramp: str) -> np.ndarray:
    """A bed of roses, three tiles long, behind a low edge of stone."""
    f = Stone(3, 2)
    r, img = RAMP[ramp], f.blank()
    mask = np.zeros((f.h, f.w), bool)
    for x, y, rad in ((7, 15, 7), (17, 12, 8), (28, 14, 8), (39, 12, 8), (24, 19, 8), (10, 21, 6), (40, 20, 6)):
        mask |= pixel.disc(f.w, f.h, x, y, rad)
    pixel.paint(img, mask, LEAF[2])
    pixel.paint(img, mask & ((f.xx * 7 + f.yy * 5) % 11 < 4), LEAF[1])
    pixel.paint(img, mask & ((f.xx * 3 + f.yy * 7) % 13 < 2), LEAF[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -2), LEAF[1])
    roses = f.blank()
    for x, y in ((5, 11), (13, 8), (20, 11), (27, 8), (35, 11), (41, 8), (9, 18), (16, 16), (24, 17), (31, 16), (38, 18), (43, 15), (3, 18)):
        pixel.grid(roses, x - 2, y - 2, ".aa.\nabca\nacbd\n.dd.", {"a": r[3], "b": r[2], "c": r[1], "d": r[2]})
    edge = f.blank()
    pixel.rect(edge, 0, 25, 48, 5, TRIM[2])
    pixel.rect(edge, 0, 25, 48, 1, TRIM[3])
    pixel.rect(edge, 0, 29, 48, 1, TRIM[1])
    for x in range(11, 48, 12):
        pixel.rect(edge, x, 26, 1, 4, TRIM[1])
    return f.done([f.layer(img), roses, f.layer(edge)], (25, 30.6, 24, 1.2))


def rose_arch() -> np.ndarray:
    """An arch of roses over a garden path, five wide with an opening of three. Bees live in it and mind their own business."""
    f = Stone(5, 5)
    g = f.blank()
    outer, inner = f.arch_mask(6, 10, 68, 70), f.arch_mask(17, 21, 46, 59)
    lattice = outer & ~inner
    pixel.paint(g, lattice & ((f.xx + f.yy) % 6 < 2), TRIM[2])
    pixel.paint(g, lattice & ((f.xx - f.yy) % 6 < 2), TRIM[3])
    pixel.paint(g, lattice & (~pixel.shift(outer, 2, 2) | ~pixel.shift(outer, -2, 2)), TRIM[2])
    spots = [(12, 74, 5), (10, 64, 6), (13, 54, 6), (11, 44, 6), (15, 33, 7), (23, 22, 7), (33, 15, 7), (43, 13, 6), (53, 17, 7), (62, 26, 7), (67, 37, 6), (68, 48, 6), (66, 59, 5), (69, 69, 5)]
    return f.done([g, f.bloom(spots, 5, "coral_pink", 0.3)])


def garden_tree(ramp: str) -> np.ndarray:
    """An old round tree. In spring it is one color, and the whole city comes to look at it."""
    f = Stone(4, 5)
    g = CLIP if ramp == "clipped" else RAMP[ramp]
    trunk = f.limb([(32, 77), (31, 60), (32, 44)], [9, 6.4, 6], "leather")
    arms = [f.limb([(32, 54), (20, 38)], [4, 3], "leather"), f.limb([(32, 52), (45, 36)], [4, 3], "leather")]
    crown = np.zeros((f.h, f.w), bool)
    for x, y, r in ((32, 18, 15), (17, 27, 13), (47, 26, 13), (31, 35, 14), (12, 36, 9), (52, 36, 9)):
        crown |= pixel.disc(f.w, f.h, x, y, r)
    img = f.blank()
    pixel.paint(img, crown, g[2])
    rough = (f.xx * 7 + f.yy * 11 + (f.xx // 3) * (f.yy // 3)) % 13
    low = crown & ~pixel.shift(crown, 0, -7)
    pixel.paint(img, low, g[1])
    pixel.paint(img, crown & (rough < 3), g[1])
    for x, y, r in ((24, 12, 8), (11, 23, 7), (42, 20, 7), (26, 29, 7)):
        light = pixel.disc(f.w, f.h, x, y, r) & crown
        pixel.paint(img, light & (rough > 4), g[3])
        pixel.paint(img, light & (rough == 11) & pixel.disc(f.w, f.h, x - 2, y - 2, r - 3), g[-1])
    pixel.paint(img, low & (rough == 9), g[2])
    return f.done([trunk, *arms, f.layer(img)], (35, 77, 17, 2.6))


def hedge(flowers: str) -> np.ndarray:
    """A clipped hedge, three tiles long and as high as a chin. It is popular with people who are not there."""
    f = Stone(3, 2)
    mask = f.box(1, 9, 46, 21)
    mask[9, 1] = mask[9, 46] = False
    img = f.blank()
    rough = (f.xx * 7 + f.yy * 5) % 11
    pixel.paint(img, mask, CLIP[1])
    pixel.paint(img, mask & (rough < 3), CLIP[2])
    pixel.paint(img, mask & (f.yy < 16), CLIP[3])
    pixel.paint(img, mask & (f.yy < 16) & (rough < 4), CLIP[2])
    pixel.paint(img, mask & (f.yy == 9), CLIP[4])
    pixel.paint(img, mask & (f.yy == 16) & (rough % 3 > 0), CLIP[2])
    pixel.paint(img, mask & (f.yy > 26), CLIP[0])
    layers = [f.layer(img)]
    if flowers:
        r = RAMP[flowers]
        layers.append(f.dots([(x, y, r[2 + k % 2]) for k, (x, y) in enumerate(((5, 12), (6, 12), (13, 20), (14, 20), (22, 13), (23, 14), (31, 22), (32, 21), (40, 12), (41, 13), (37, 19), (9, 23), (26, 24)))]))
    return f.done(layers, (25, 30.6, 23, 1.2))


def cypress() -> np.ndarray:
    f = Stone(2, 5)
    mask = np.zeros((f.h, f.w), bool)
    for y in range(3, 70):
        half = 9.4 * min(1.0, (y - 1) / 34) if y < 48 else 9.4 - (y - 48) * 0.16
        mask[y, max(0, round(16 - half)):round(16 + half)] = True
    return f.done([f.limb([(16, 77), (16, 66)], [4, 4], "leather"), _leaves(f, mask, CLIP, 8)], (18, 77.6, 11, 1.8))


def bush() -> np.ndarray:
    f = Stone(1, 1)
    mask = pixel.disc(f.w, f.h, 8, 8, 6.6) | pixel.disc(f.w, f.h, 4, 10, 4) | pixel.disc(f.w, f.h, 12, 10, 4)
    return f.done([_leaves(f, mask, CLIP, 2), f.dots([(5, 6, "#ffffff"), (10, 8, "#ffffff"), (7, 11, "#ffffff")])], (9, 14.6, 7, 1.2))


def lawn_flowers() -> np.ndarray:
    img = pixel.new(16, 16)
    for x, y, name in ((3, 4, "cream"), (11, 3, "coral_pink"), (7, 9, "coral_gold"), (13, 12, "cream"), (3, 13, "coral_pink")):
        r = RAMP[name]
        pixel.grid(img, x - 1, y - 1, ".a.\naba\n.a.\n.l.", {"a": r[3], "b": RAMP["coral_gold"][2] if name != "coral_gold" else r[1], "l": GRASS[1]})
    return img


def long_grass() -> np.ndarray:
    img = pixel.new(16, 16)
    for x, y, h in ((3, 12, 5), (5, 13, 7), (7, 12, 5), (11, 9, 5), (13, 10, 6), (10, 15, 4)):
        pixel.rect(img, x, y - h, 1, h, GRASS[3])
        pixel.rect(img, x + 1, y - h + 2, 1, h - 2, GRASS[1])
    return img


def sundial() -> np.ndarray:
    """A sundial with a line of verse around it. It has been an hour late since the museum got its dome."""
    f = Stone(2, 2)
    img = f.blank()
    pixel.rect(img, 11, 13, 10, 15, TRIM[2])
    pixel.rect(img, 11, 13, 3, 15, TRIM[3])
    pixel.rect(img, 18, 13, 3, 15, TRIM[1])
    pixel.rect(img, 8, 27, 16, 3, TRIM[2])
    pixel.rect(img, 8, 29, 16, 1, TRIM[1])
    top = _oval(f, 16, 11, 11, 4.6)
    pixel.paint(img, pixel.shift(top, 0, 2), TRIM[1])
    pixel.paint(img, top, TRIM[3])
    pixel.paint(img, top & (f.xx > 16) & (f.yy > 10) & (f.xx - 16 < (f.yy - 9) * 3), TRIM[1])
    hand = f.grid("..3\n.32\n322", BRASS_INK, 14, 8)
    return f.done([f.layer(img), hand], (18, 30.4, 10, 1.4))


def listeners_chairs() -> np.ndarray:
    """Folding chairs for the audience. There were four. There are never enough now."""
    f = Stone(3, 2)
    layers = []
    for x, y in ((6, 6), (21, 4), (36, 7)):
        layers += [f.limb([(x, y + 20), (x + 1, y)], [1.8, 1.8], "wood"), f.limb([(x + 7, y + 20), (x + 6, y)], [1.8, 1.8], "wood")]
        seat = f.blank()
        pixel.rect(seat, x, y + 1, 8, 4, CLOTH[2])
        pixel.rect(seat, x, y + 1, 8, 1, CLOTH[3])
        pixel.rect(seat, x - 1, y + 10, 10, 4, CLOTH[2])
        pixel.rect(seat, x - 1, y + 10, 10, 1, CLOTH[4])
        layers.append(f.layer(seat))
    return f.done(layers, (25, 30, 20, 1.6))


def crest_flowerbed() -> np.ndarray:
    """A flower bed that shows the crest of the house. From down here one sees mostly tulips."""
    f = Stone(4, 3)
    img = f.blank()
    out, bed = _oval(f, 32, 26, 31, 20), _oval(f, 32, 25, 28, 17)
    pixel.paint(img, out, TRIM[2])
    pixel.paint(img, out & (f.xx < 24), TRIM[3])
    pixel.paint(img, out & ~pixel.shift(out, 0, -2), TRIM[1])
    pixel.paint(img, bed, LEAF[1])
    pixel.paint(img, bed & ((f.xx + f.yy * 3) % 5 < 2), LEAF[2])
    rows = CREST.strip("\n").split("\n")
    for y in range(9, 42, 3):
        for x in range(4, 60, 3):
            if not bed[y, min(x + 1, 63)] or not bed[y, x]:
                continue
            i, j = (x - 21) // 3, (y - 8) // 3
            sign = rows[j][i] if 0 <= j < len(rows) and 0 <= i < 7 else "."
            r = RAMP["coral_gold"] if sign != "." else RAMP["royal_blue"]
            pixel.rect(img, x, y, 3, 2, r[3])
            pixel.put(img, x + y % 2, y, r[-1] if sign == "." else "#fff2c0")
            pixel.put(img, x + 2, y + 1, r[2])
    return f.done([f.layer(img)], (33, 45, 30, 1.6))
