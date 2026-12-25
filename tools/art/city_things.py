"""Small things in the streets of Brass Quay: lamps, crates, pots, washing, dye vats, cats."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from townhouses import LAMP_OFF, Town

WALL, COB, TIMBER, IRON, BRASS, WHITE, AMBER, WOOD = (RAMP[n] for n in ("terrace", "cobble", "timber", "iron", "brass", "wall_white", "amber", "wood"))


# Light ---------------------------------------------------------------------------------------------

def lamp_post(night: bool) -> np.ndarray:
    f = Town(1, 4, night)
    tones = (AMBER[2], AMBER[3], AMBER[4]) if night else LAMP_OFF
    head = f.grid("....bb....\n...bBBb...\n..bBBBbb..\n.bbbbbbbb.\n..yYYYyy..\n..yYWWYy..\n..yYWWYy..\n..yYYYYy..\n...bbbb...", {"b": BRASS[1], "B": BRASS[3], "y": tones[0], "Y": tones[1], "W": tones[2]}, 3, 2)
    return f.done([f.limb([(8, 60), (8, 12)], [2.6, 2], "iron"), f.limb([(4, 16), (12, 16)], [1.6, 1.6], "iron"), f.limb([(8, 61), (8, 57)], [6, 4], "iron"), head], (10, 62, 7, 1.8))


def tower_tribute() -> np.ndarray:
    """What the city put on its tower once the birds sang again: feathers of glass around the clock,
    full of light. As tall as from the clock down to the door, so that it lies on the tower."""
    f = Town(5, 10)
    img = f.blank()
    ramps = (RAMP["neon_pink"], RAMP["neon_cyan"], AMBER)
    for k in range(18):
        angle, r, long_ = np.radians(k * 20 - 90), ramps[k % 3], 23 if k % 2 else 28
        for d in range(18, long_):
            x, y = round(40 + d * 1.1 * steady.cos(angle)), round(18 + d * steady.sin(angle) * 0.95)
            if 0 <= y < 60:
                pixel.put(img, x, y, r[4] if d == long_ - 1 else r[3])
                pixel.put(img, x + 1, y, r[2])
    return img


# Cargo ---------------------------------------------------------------------------------------------

BIG_CRATE = """
.33333333333333.
3222222222222221
3211111111111121
3212222222222121
3212122222212121
3212212222122121
3212221221222121
3212222112222121
3212222112222121
3212221221222121
3212212222122121
3212122222212121
3212222222222121
3211111111111121
.11111111111111.
"""
SACK = """
...1331...
...2112...
..322221..
.33222221.
.32222221.
.32222211.
.22222211.
..222111..
"""


def crate() -> np.ndarray:
    f = Town(1, 1)
    return f.done([f.grid(BIG_CRATE, palette.keys(**{"0123": "wood"}), 0, 1, line=False)])


def crates() -> np.ndarray:
    """Three crates and a gull's idea of a nest."""
    f = Town(2, 3)
    ink = palette.keys(**{"0123": "wood"})
    far = palette.keys(**{"0123": "timber"})
    return f.done([f.grid(BIG_CRATE, far, 15, 30), f.grid(BIG_CRATE, ink, 1, 32), f.grid(BIG_CRATE, far, 7, 17),
                   f.grid("...33...\n..3k33b.\n..3333..\n33333...\n.22211..\n..1.1...", {"1": RAMP["steel"][1], "2": RAMP["steel"][2], "3": WHITE[3], "k": WOOD[0], "b": RAMP["coral_gold"][2]}, 11, 11)], (18, 46.6, 14, 1.4))


def barrel() -> np.ndarray:
    f = Town(1, 1)
    return f.done([f.barrel(2, 5)])


def barrels() -> np.ndarray:
    f = Town(2, 2)
    return f.done([f.barrel(10, 8), f.barrel(3, 19), f.barrel(16, 20)], (18, 31, 13, 1.4))


def sacks() -> np.ndarray:
    f = Town(2, 1)
    ink, dim = palette.keys(**{"0123": "canvas"}), palette.keys(**{"0123": "driftwood"})
    return f.done([f.grid(SACK, dim, 11, 1), f.grid(SACK, ink, 2, 6), f.grid(SACK, ink, 19, 7)])


def fish_baskets() -> np.ndarray:
    f = Town(2, 1)
    ink = {"1": RAMP["canvas"][1], "2": RAMP["canvas"][2], "3": RAMP["canvas"][3], "s": RAMP["steel"][2], "S": RAMP["steel"][3], "d": RAMP["steel"][1], "p": RAMP["coral_pink"][2]}
    rows = "..Ss..sS..\n.sSSsdSSs.\n3dssdSssd1\n3232323231\n2323232321\n.32323231.\n.21212121."
    other = "..pp..pp..\n.pSppppSp.\n3ppppppp11\n3232323231\n2323232321\n.32323231.\n.21212121."
    return f.done([f.grid(rows, ink, 3, 7), f.grid(other, ink, 18, 6)])


def rope_coil() -> np.ndarray:
    f = Town(1, 1)
    c, img = RAMP["canvas"], f.blank()
    for y, rx in ((12, 6), (9, 5.6), (6.4, 5)):
        ring = ((f.xx + 0.5 - 8) / rx) ** 2 + ((f.yy + 0.5 - y) / 2.8) ** 2 <= 1
        pixel.paint(img, ring, c[2])
        pixel.paint(img, ring & ~pixel.shift(ring, 0, 1), c[3])
        pixel.paint(img, ring & ~pixel.shift(ring, 0, -1), c[1])
    pixel.paint(img, ((f.xx + 0.5 - 8) / 2.4) ** 2 + ((f.yy + 0.5 - 6) / 1.2) ** 2 <= 1, c[0])
    return f.done([f.layer(img)])


def bollard() -> np.ndarray:
    f = Town(1, 1)
    return f.done([f.limb([(8, 13), (8, 6)], [5, 5], "iron"), f.limb([(5, 5), (11, 5)], [4, 4], "iron"), f.limb([(5, 10), (11, 11)], [2, 2], "canvas")], (9, 14.4, 6, 1.4))


def anchor() -> np.ndarray:
    f = Town(2, 2)
    return f.done([f.limb([(16, 26), (16, 7)], [4, 3], "iron"), f.limb([(9, 11), (23, 11)], [3, 3], "wood"), f.limb([(5, 19), (8, 26), (16, 28), (24, 26), (27, 19)], [2.6, 4, 5, 4, 2.6], "iron"),
                   f.grid(".3333.\n32..21\n3....1\n32..21\n.2211.", palette.keys(**{"0123": "iron"}), 13, 2), f.limb([(18, 9), (24, 16), (20, 21)], [2, 2, 2], "canvas")], (17, 30, 13, 1.8))


# Green things --------------------------------------------------------------------------------------

def flower_pot(ramp: str) -> np.ndarray:
    f = Town(1, 1)
    return f.done([f.pot(4, 6, ramp)])


def flower_tub() -> np.ndarray:
    """A half barrel in bloom."""
    f = Town(2, 2)
    tub = f.blank()
    pixel.rect(tub, 5, 19, 22, 11, WOOD[2])
    for x in range(5, 27, 4):
        pixel.rect(tub, x, 19, 1, 11, WOOD[3])
        pixel.rect(tub, x + 3, 19, 1, 11, WOOD[1])
    for y in (21, 27):
        pixel.rect(tub, 5, y, 22, 1, IRON[2])
        pixel.rect(tub, 5, y + 1, 22, 1, IRON[0])
    return f.done([f.creeper([(9, 14, 6), (17, 11, 7), (24, 14, 5.4)], "coral_pink", 4), f.layer(tub)], (18, 30.6, 13, 1.4))


def orange_tree() -> np.ndarray:
    """An orange tree in a glazed pot. The oranges belong to everybody, which is why there are never many."""
    f = Town(2, 3)
    g = RAMP["leaf"]
    pot, r = f.blank(), RAMP["blue"]
    for y in range(33, 46):
        half = 8 - max(0, y - 38) // 3
        pixel.rect(pot, 16 - half, y, half * 2, 1, r[2])
        pixel.rect(pot, 16 - half, y, 2, 1, r[3])
        pixel.rect(pot, 16 + half - 3, y, 3, 1, r[1])
    pixel.rect(pot, 7, 33, 18, 2, WHITE[3])
    for x in range(10, 22, 4):
        pixel.rect(pot, x, 38, 2, 2, WHITE[3])
    crown = f.blank()
    mask = np.zeros((f.h, f.w), bool)
    for x, y, rad in ((16, 12, 10), (9, 17, 7), (23, 17, 7), (16, 20, 8)):
        mask |= pixel.disc(f.w, f.h, x, y, rad)
    pixel.paint(crown, mask, g[2])
    pixel.paint(crown, mask & ((f.xx * 7 + f.yy * 3) % 11 < 3), g[1])
    pixel.paint(crown, mask & ~pixel.shift(mask, 0, -3), g[1])
    pixel.paint(crown, mask & ((f.xx * 5 + f.yy * 9) % 13 < 3) & (f.yy + f.xx < 32), g[3])
    for x, y in ((8, 16), (15, 9), (21, 14), (13, 20), (24, 20), (18, 23)):
        pixel.rect(crown, x, y, 3, 3, RAMP["amber"][2])
        pixel.put(crown, x, y, RAMP["amber"][3])
        pixel.put(crown, x + 2, y + 2, RAMP["amber"][1])
    return f.done([f.limb([(16, 34), (16, 24)], [3, 3], "wood"), f.layer(crown), f.layer(pot)], (18, 46.4, 11, 1.6))


def creeper(columns: int, rows: int, spots: list[tuple[int, int, int]], ramp: str, seed: int) -> np.ndarray:
    f = Town(columns, rows)
    return f.done([f.creeper(spots, ramp, seed)])


# Furniture -----------------------------------------------------------------------------------------

def bench() -> np.ndarray:
    f = Town(2, 1)
    img = f.blank()
    for y, tone in ((1, 3), (4, 2), (8, 4), (10, 2)):
        pixel.rect(img, 2, y, 28, 2, TIMBER[tone])
    pixel.rect(img, 2, 12, 28, 1, TIMBER[1])
    for x in (4, 26):
        pixel.rect(img, x, 0, 2, 15, IRON[1])
        pixel.rect(img, x, 0, 1, 15, IRON[2])
    return f.done([f.layer(img)], (17, 14.6, 14, 1.4))


def cafe_table(ramp: str) -> np.ndarray:
    """A round table under a parasol, two stools, two cups, one of them already empty."""
    f = Town(3, 4)
    r, c = RAMP[ramp], RAMP["wall_cream"]
    shade = f.blank()
    for y in range(4, 19):
        half = 5 + (y - 4) * 1.35
        for x in range(int(24 - half), int(24 + half) + 1):
            part = (x + 0.5 - 24) / half
            stripe = int(np.floor((np.degrees(steady.arcsin(max(-1, min(1, part)))) + 90) / 30))
            color = r if stripe % 2 == 0 else c
            pixel.put(shade, x, y, color[3] if part < -0.4 and stripe % 2 == 0 else color[2] if part < 0.45 else blend(color[2], color[1], 0.6))
    for x in range(1, 47):
        if x % 6 < 5 and abs(x - 24) < 22:
            pixel.put(shade, x, 19, r[1] if (x // 6) % 2 else c[1])
    table = f.blank()
    top = ((f.xx + 0.5 - 24) / 13) ** 2 + ((f.yy + 0.5 - 45) / 4.6) ** 2 <= 1
    pixel.paint(table, pixel.shift(top, 0, 2), WOOD[1])
    pixel.paint(table, top, WHITE[3])
    pixel.paint(table, top & (f.xx > 28), WHITE[2])
    for x in (18, 27):
        pixel.rect(table, x, 42, 4, 3, RAMP["wall_mint"][2])
        pixel.rect(table, x, 42, 4, 1, RAMP["leather"][1] if x < 20 else RAMP["wall_mint"][3])
    stools = [f.limb([(x, 61), (x, 54)], [3, 3], "wood") for x in (8, 40)] + [f.limb([(x - 3, 53), (x + 3, 53)], [4, 4], ramp) for x in (8, 40)]
    return f.done([f.limb([(24, 60), (24, 47)], [4, 3], "iron"), *stools, f.layer(table), f.limb([(24, 43), (24, 4)], [2, 2], "timber"), f.layer(shade), f.limb([(24, 2.6)], [3.6], "brass")], (26, 61.6, 19, 2))


def sign_post() -> np.ndarray:
    """Three arrows that point at the spit, the square and up."""
    f = Town(2, 3)
    c = RAMP["wall_cream"]
    layers = [f.limb([(16, 45), (16, 4)], [4, 3.4], "timber")]
    for y, left, ramp in ((7, True, "wall_coral"), (16, False, "wall_mint"), (25, True, "wall_cream")):
        points = [(2, y + 4), (6, y), (26, y), (26, y + 8), (6, y + 8)] if left else [(6, y), (26, y), (30, y + 4), (26, y + 8), (6, y + 8)]
        layers += [f.cloth(points, ramp), f.lettering(9, y + 3, 14, RAMP["wood"][0])]
    return f.done(layers, (18, 46.4, 9, 1.6))


def notice_pillar() -> np.ndarray:
    """A round pillar with bills on it, one over the other: ferries, races, a lost parrot."""
    f = Town(2, 3)
    r, img = RAMP["wall_mint"], f.blank()
    pixel.rect(img, 6, 9, 20, 36, WHITE[3])
    pixel.rect(img, 20, 9, 6, 36, WHITE[2])
    pixel.rect(img, 5, 42, 22, 5, r[1])
    pixel.rect(img, 5, 42, 22, 1, r[3])
    bills = f.blank()
    for x, y, w, h, ramp in ((7, 13, 8, 11, "wall_cream"), (15, 11, 9, 9, "wall_coral"), (9, 25, 9, 12, "coral_gold"), (17, 22, 8, 12, "wall_cream"), (14, 34, 8, 7, "wall_rose")):
        b = RAMP[ramp]
        pixel.rect(bills, x, y, w, h, b[3])
        pixel.rect(bills, x + w - 1, y, 1, h, b[1])
        pixel.rect(bills, x, y + h - 1, w, 1, b[1])
        for k in range(y + 2, y + h - 2, 2):
            pixel.rect(bills, x + 1, k, w - 3 - k % 3, 1, b[0] if k == y + 2 else b[1])
    bird = f.grid(".22.\n2k23\n.222\n..21", {"1": RAMP["leaf"][1], "2": RAMP["leaf"][2], "3": RAMP["coral_gold"][2], "k": WOOD[0]}, 11, 30, line=False)
    roof = f.cloth([(3, 9), (16, 1), (29, 9)], "wall_mint", dark=2)
    return f.done([f.layer(img), bills, bird, roof, f.limb([(16, 2)], [3], "brass")], (17, 46.6, 13, 1.6))


def telescope() -> np.ndarray:
    """One mark for a look at the horizon. Somebody has tied the lens cap on with a ribbon."""
    f = Town(1, 2)
    return f.done([f.limb([(8, 30), (8, 15)], [4, 3], "iron"), f.limb([(3, 14), (13, 9)], [6, 7.4], "brass"), f.limb([(1, 15.4), (3, 14)], [3, 3], "iron"), f.limb([(12, 6), (13, 12)], [2, 2], "coral_pink")], (9, 30.6, 6, 1.4))


def bunting() -> np.ndarray:
    """Little flags across the street, left from a feast nobody has had the heart to take down."""
    f = Town(8, 5)
    colors = ("wall_coral", "wall_cream", "wall_mint", "coral_gold", "wall_rose")
    img = f.blank()
    at = lambda x: round(3 + 13 * (1 - ((x - 64) / 63) ** 2))
    layers = []
    for i, x in enumerate(range(4, 118, 9)):
        y, r = at(x + 3), RAMP[colors[i % 5]]
        flag = f.blank()
        for k in range(8):
            pixel.rect(flag, x + k // 2, y + 1 + k, 7 - k // 2 * 2, 1, r[2] if k else r[3])
            pixel.rect(flag, x + k // 2, y + 1 + k, 1, 1, r[3])
        layers.append(f.layer(flag))
    for x in range(128):
        pixel.put(img, x, at(x), RAMP["canvas"][3 if x % 4 else 1])
    return f.done([*layers, img])


def street_washing(things: str, poles: bool = True) -> np.ndarray:
    """Washing on a line from house to house."""
    f = Town(5, 4)
    layers = [f.limb([(x, 62), (x, 4)], [3, 2.4], "timber") for x in (3, 76)] if poles else []
    return f.done([*layers, f.washing(3, 7, 76, 7, things, 5)])


# The Dyers -----------------------------------------------------------------------------------------

def dye_vat(ramp: str, frame: int) -> np.ndarray:
    """A copper vat as wide as a cart, with a paddle standing in it."""
    f = Town(2, 2)
    c, r = RAMP["rust"], RAMP[ramp]
    img = f.blank()
    rim = ((f.xx + 0.5 - 16) / 14.6) ** 2 + ((f.yy + 0.5 - 14) / 6) ** 2 <= 1
    belly = (np.abs(f.xx + 0.5 - 16) < 14.6 - np.maximum(0, f.yy - 23) * 0.8) & (f.yy >= 14) & (f.yy < 30)
    pixel.paint(img, belly, c[2])
    pixel.paint(img, belly & (f.xx < 9), c[3])
    pixel.paint(img, belly & (f.xx > 23), c[1])
    pixel.paint(img, belly & (f.yy == 24), c[1])
    pixel.paint(img, rim, c[4])
    dye = ((f.xx + 0.5 - 16) / 12.4) ** 2 + ((f.yy + 0.5 - 14.4) / 4.4) ** 2 <= 1
    pixel.paint(img, dye, r[2])
    pixel.paint(img, dye & ~pixel.shift(dye, 0, 2), r[1])
    for i, (x, y) in enumerate(((9, 14), (20, 16), (14, 17), (23, 13))):
        if (i + frame) % 4 < 2:
            pixel.rect(img, x, y, 2 + (i + frame) % 2, 1, r[3])
    drip = f.blank()
    pixel.rect(drip, 11, 19, 2, 6, r[2])
    pixel.rect(drip, 13, 19, 1, 3, r[2])
    return f.done([f.layer(img), drip, f.limb([(20, 15), (27, 1)], [2.4, 2.4], "wood")], (18, 30, 14, 2))


def dye_rack(state: str) -> np.ndarray:
    """Lengths of fresh cloth over two rails, to dry. In a silent street they hang quite still."""
    f = Town(4, 4)
    layers = [f.limb([(x, 62), (x, 5)], [3.4, 3], "timber") for x in (3, 60)] + [f.limb([(2, 8), (62, 8)], [3, 3], "timber")]
    colors = {"warm": ("coral_pink", "coral_gold", "red", "bougain"), "cool": ("blue", "teal", "plum", "wall_mint")}[state]
    for i, ramp in enumerate(colors):
        x, n = 6 + i * 13, (44, 36, 47, 39)[i]
        r = RAMP[ramp]
        cloth = f.blank()
        pixel.rect(cloth, x, 6, 12, n, r[2])
        pixel.rect(cloth, x, 6, 2, n, r[3])
        pixel.rect(cloth, x + 10, 6, 2, n, r[1])
        pixel.rect(cloth, x + 4 + i % 3, 10, 1, n - 6, r[1])
        pixel.rect(cloth, x + 7 - i % 2, 14, 1, n - 12, r[3])
        pixel.rect(cloth, x, 6, 12, 2, r[3])
        pixel.rect(cloth, x, 5 + n, 12, 1, r[1])
        for k in (2, 6, 9):
            pixel.rect(cloth, x + k, 6 + n, 1, 1 + k % 3, r[2])
        layers.append(f.layer(cloth))
    return f.done(layers, (33, 62, 28, 1.6))


# On the roofs and the walls --------------------------------------------------------------------------

def pigeon_loft(frame: int) -> np.ndarray:
    """A loft on stilts. The pigeons carry letters too, and do not mix with Couriers."""
    f = Town(2, 3)
    img = f.blank()
    pixel.rect(img, 4, 13, 24, 18, RAMP["wall_mint"][2])
    pixel.rect(img, 24, 13, 4, 18, RAMP["wall_mint"][1])
    for x in (7, 14, 21):
        for y in (16, 24):
            pixel.rect(img, x, y, 4, 5, "#2b2233")
            pixel.rect(img, x - 1, y + 5, 6, 1, WHITE[3])
    dove = {"2": RAMP["steel"][2], "3": WHITE[3], "1": RAMP["steel"][1], "k": WOOD[0], "b": RAMP["coral_gold"][2]}
    a = f.grid(".33.\nbk33\n.333\n.2221\n..1.", dove, 13, 24 - (frame == 1))
    b = f.grid("..33.\n..3kb\n2333.\n.223.\n..1..", dove, 22 if frame != 3 else 21, 2)
    return f.done([f.limb([(7, 46), (7, 30)], [3, 3], "timber"), f.limb([(25, 46), (25, 30)], [3, 3], "timber"), f.layer(img),
                   f.cloth([(1, 14), (8, 5), (24, 5), (31, 14)], "roof", dark=2), a, b])


def weather_vane(frame: int) -> np.ndarray:
    """A brass hare that runs with the wind."""
    f = Town(1, 3)
    turn = (0, 1, 0, -1)[frame]
    hare = ".....b.b\n.....bb.\n.bbb.bkb\nbbbbbbb.\n.bbbbb..\nb.....b."
    img = f.grid(hare, {"b": BRASS[2], "k": BRASS[0]}, 4 + turn, 8)
    return f.done([f.limb([(8, 46), (8, 12)], [2.4, 2], "iron"), f.limb([(3, 19), (13, 19)], [1.6, 1.6], "iron"), img, f.limb([(8, 45), (8, 42)], [7, 4], "wall_white")])


def roof_garden() -> np.ndarray:
    """Beans on strings, and a chair with a hat on it."""
    f = Town(2, 2)
    layers = [f.limb([(x, 29), (16, 4)], [1.8, 1.4], "timber") for x in (3, 11, 21, 29)]
    layers += [f.creeper([(8, 15, 5), (15, 9, 5), (22, 16, 5), (12, 21, 4), (21, 24, 4)], "red", 3)]
    box = f.blank()
    pixel.rect(box, 2, 26, 28, 5, RAMP["roof"][2])
    pixel.rect(box, 2, 26, 28, 1, RAMP["roof"][3])
    pixel.rect(box, 2, 30, 28, 1, RAMP["roof"][1])
    return f.done([*layers, f.layer(box)])


def wall_fountain(frame: int) -> np.ndarray:
    """A lion of stone in a niche. Its beard is moss and it has been drooling for two hundred years."""
    f = Town(2, 2)
    m = RAMP["shallow"]
    img = f.blank()
    niche = (steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 12) < 11) | (f.box(5, 12, 22, 14))
    pixel.paint(img, niche, WALL[1])
    pixel.paint(img, niche & (f.xx < 8), WALL[0])
    lion = f.grid(".3233323.\n332222233\n32k222k22\n322212221\n332111223\n.32kkk23.\n.13kkk31.\n..13331..", {"1": WALL[1], "2": WALL[2], "3": WALL[3], "k": WALL[0]}, 11, 5)
    bowl = f.blank()
    pixel.rect(bowl, 3, 22, 26, 8, WALL[2])
    pixel.rect(bowl, 3, 22, 26, 1, WALL[4])
    pixel.rect(bowl, 5, 23, 22, 2, m[2])
    pixel.rect(bowl, 3, 25, 26, 1, WALL[3])
    pixel.rect(bowl, 3, 29, 26, 1, WALL[1])
    water = f.blank()
    pixel.rect(water, 15, 12, 2, 11, m[3])
    pixel.put(water, 15 + frame % 2, 13 + frame * 2, m[4])
    pixel.rect(water, 12 + frame % 2, 23, 7 - frame % 2 * 2, 1, m[4])
    return f.done([f.layer(img), lion, f.layer(bowl), water])


def cellar_door() -> np.ndarray:
    """A store in the wall below the street above."""
    f = Town(2, 2)
    r, img = RAMP["wall_mint"], f.blank()
    arch = (steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 14) < 13) & (f.yy < 14) | f.box(3, 14, 26, 18)
    leaf = (steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 14) < 10.4) & (f.yy < 14) | f.box(6, 14, 20, 18)
    pixel.paint(img, arch, WALL[3])
    pixel.paint(img, arch & (f.xx > 16), WALL[2])
    pixel.paint(img, leaf, r[1])
    pixel.paint(img, leaf & (f.xx % 4 == 0), r[0])
    pixel.paint(img, leaf & (f.xx % 4 == 1), r[2])
    pixel.paint(img, leaf & (np.abs(f.xx - 15.5) < 1), r[0])
    for y in (15, 26):
        pixel.paint(img, leaf & ((f.yy == y) | (f.yy == y + 1)), IRON[1 + (y == 15)])
    return f.done([f.layer(img), f.dots([(13, 21, BRASS[3]), (18, 21, BRASS[3])])])


def balustrade() -> np.ndarray:
    """White railings on the edge of a street above."""
    f = Town(4, 1)
    img = f.blank()
    pixel.rect(img, 0, 3, 64, 1, WHITE[3])
    pixel.rect(img, 0, 4, 64, 2, WHITE[2])
    pixel.rect(img, 0, 6, 64, 1, WHITE[1])
    for x in range(1, 64, 5):
        pixel.rect(img, x, 7, 3, 7, WHITE[3])
        pixel.rect(img, x + 2, 7, 1, 7, WHITE[1])
        pixel.put(img, x, 10, WHITE[2])
    pixel.rect(img, 0, 14, 64, 1, WHITE[3])
    pixel.rect(img, 0, 15, 64, 1, WHITE[1])
    pixel.rect(img, 0, 2, 64, 1, WHITE[0])
    for x in (0, 60):
        pixel.rect(img, x, 1, 4, 15, WHITE[3])
        pixel.rect(img, x + 3, 1, 1, 15, WHITE[1])
    return img


LETTERS = {"T": "###\n.#.\n.#.\n.#.\n.#.", "E": "###\n#..\n##.\n#..\n###", "S": "###\n#..\n###\n..#\n###", "A": ".#.\n#.#\n###\n#.#\n#.#", "!": "#\n#\n#\n.\n#"}


def painted_wall(state: str) -> np.ndarray:
    """The wall the city paints on: a bay, ships, kites, the hands of children. In the white field stands
    the fastest runner, and until somebody runs there is only a question mark."""
    f = Town(7, 4)
    img = f.blank()
    sea, sky, c = RAMP["harbor"], RAMP["cyan"], RAMP["wall_cream"]
    pixel.rect(img, 1, 3, 110, 60, blend(sky[3], c[2], 0.35))
    pixel.paint(img, f.box(1, 40, 110, 23), sea[2])
    pixel.paint(img, f.box(1, 40, 110, 23) & ((f.yy + np.round(steady.sin(f.xx / 5.0)).astype(int)) % 6 == 0), sea[3])
    pixel.paint(img, pixel.disc(f.w, f.h, 20, 21, 11), RAMP["amber"][3])
    pixel.paint(img, pixel.disc(f.w, f.h, 20, 21, 8), RAMP["amber"][4])
    for k in range(10):
        a = np.radians(k * 36)
        pixel.paint(img, f.stroke((20 + 13 * steady.cos(a), 21 + 13 * steady.sin(a)), (20 + 16 * steady.cos(a), 21 + 16 * steady.sin(a))), RAMP["amber"][2])
    hills = f.yy > 40 - 9 * steady.exp(-((f.xx - 98) / 13.0) ** 2) - 5 * steady.exp(-((f.xx - 80) / 9.0) ** 2)
    pixel.paint(img, hills & f.box(62, 20, 49, 20), RAMP["leaf"][2])
    layers = [f.layer(img)]
    for x, y, ramp in ((14, 45, "wall_coral"), (96, 47, "coral_gold")):
        layers += [f.cloth([(x - 7, y), (x + 9, y), (x + 5, y + 6), (x - 4, y + 6)], "wood", line=False), f.cloth([(x, y - 14), (x + 8, y - 2), (x, y - 2)], ramp, line=False),
                   f.cloth([(x - 1, y - 11), (x - 1, y - 2), (x - 6, y - 2)], "wall_white", line=False)]
    kite = f.blank()
    pixel.paint(kite, f.stroke((92, 14), (84, 26)) | f.stroke((84, 26), (88, 34)), RAMP["bougain"][2])
    layers += [kite, f.cloth([(92, 6), (98, 12), (92, 19), (87, 12)], "bougain", line=False)]
    for i, (x, y) in enumerate(((32, 55), (43, 57), (54, 55), (65, 57), (76, 55))):
        r = RAMP[("coral_pink", "coral_gold", "wall_mint", "wall_rose", "wall_white")[i]]
        layers.append(f.grid("#.#.#\n#.#.#\n#####\n#####\n.###.", {"#": r[2] if i < 4 else r[3]}, x, y, line=False))
    field = f.blank()
    pixel.rect(field, 34, 9, 46, 27, WHITE[3])
    pixel.rect(field, 34, 9, 46, 1, WHITE[2])
    pixel.rect(field, 34, 35, 46, 1, WHITE[1])
    pixel.rect(field, 36, 11, 42, 23, RAMP["wall_cream"][3])
    layers.append(field)
    if state == "bare":
        layers.append(f.grid(".####.\n##..##\n....##\n...##.\n..##..\n......\n..##..", {"#": RAMP["dusk"][2]}, 54, 16, line=False))
        layers.append(f.lettering(42, 27, 30, RAMP["canvas"][2]))
    else:
        pink, x = RAMP["coral_pink"], 39
        for ch in "TESSA!":
            rows = "\n".join("".join(c * 2 for c in row) for row in LETTERS[ch].split("\n") for _ in (0, 1))
            n = len(LETTERS[ch].split("\n")[0]) * 2
            layers.append(f.grid(rows, {"#": pink[1]}, x + 1, 14, line=False))
            layers.append(f.grid(rows, {"#": pink[2]}, x, 13, line=False))
            x += n + 1
        layers.append(f.lettering(40, 27, 22, RAMP["blue"][1]))
        layers.append(f.grid("....3322\n.3322222\n33222221\n.3322211\n..332211", palette.keys(**{"0123": "coral_gold"}), 66, 26, line=False))
        layers.append(f.cloth([(30, 6), (38, 11), (36, 5)], "coral_pink"))
    frame_ = f.blank()
    for y in (2, 61):
        pixel.rect(frame_, 0, y, 112, 2, WALL[3])
        pixel.rect(frame_, 0, y, 112, 1, WALL[4])
    for x in (0, 110):
        pixel.rect(frame_, x, 2, 2, 61, WALL[3])
    layers.append(f.layer(frame_))
    return f.done(layers)


# Animals, water ------------------------------------------------------------------------------------

def cat(frame: int, ramp: str = "hair_black") -> np.ndarray:
    """Asleep in the sun, except for the tail."""
    f = Town(1, 1)
    r = RAMP[ramp]
    tail = ("..2\n.22\n22.", ".22\n.2.\n22.", "22.\n.2.\n22.", ".22\n.2.\n22.")[frame]
    return f.done([f.grid(tail, {"2": r[2]}, 11, 8), f.grid(".3...3....\n.33333.33.\n3333333332\n3k3k333322\n3333333222\n.222222221", {"1": r[1], "2": r[2], "3": r[3] if ramp != "hair_black" else blend(r[2], r[3], 0.4), "k": r[0]}, 2, 9)])


def pigeons(frame: int) -> np.ndarray:
    f = Town(2, 1)
    ink = {"1": RAMP["steel"][1], "2": RAMP["steel"][2], "3": RAMP["steel"][3], "k": WOOD[0], "b": RAMP["coral_gold"][2], "g": RAMP["verdigris"][2]}
    up = ".gg...\nbkg...\n.g222.\n.32221\n..221.\n..b.b."
    peck = "......\n.g222.\ngg2221\nkg221.\nb.b.b."
    layers = [f.grid(up if frame != 1 else peck, ink, 3, 9 if frame != 1 else 10), f.grid(peck if frame != 2 else up, ink, 12, 6 if frame != 2 else 5), f.grid(up if frame < 3 else peck, ink, 22, 9 if frame < 3 else 10)]
    return f.done(layers)


def puddle(big: bool) -> np.ndarray:
    """The last shower, with a piece of sky in it."""
    f = Town(3 if big else 2, 2 if big else 1)
    img = f.blank()
    spots = ((22, 15, 17, 8), (34, 19, 11, 6), (14, 21, 9, 5)) if big else ((15, 8, 12, 5), (22, 10, 7, 3.4))
    mask = np.zeros((f.h, f.w), bool)
    for x, y, rx, ry in spots:
        mask |= ((f.xx + 0.5 - x) / rx) ** 2 + ((f.yy + 0.5 - y) / ry) ** 2 <= 1
    water = blend(COB[2], RAMP["harbor"][3], 0.45)
    pixel.paint(img, mask, water)
    pixel.paint(img, mask & ~pixel.shift(mask, 0, 1), COB[1])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), COB[3])
    inside = mask & pixel.shift(mask, 0, 2) & pixel.shift(mask, 0, -2) & pixel.shift(mask, 2, 0) & pixel.shift(mask, -2, 0)
    pixel.paint(img, inside & ((f.xx - f.yy * 2) % 19 < 6) & (f.yy % 5 < 2), COB[4])
    return img


def painted_steps(columns: int, rows: int) -> np.ndarray:
    """Tiles set into the risers of a stair: every second step has a color of its own."""
    f = Town(columns, rows)
    img = f.blank()
    colors = ("wall_coral", "coral_gold", "wall_mint", "wall_rose")
    for k, y in enumerate(range(2, f.h, 8)):
        r = RAMP[colors[k % 4]]
        pixel.rect(img, 8, y, f.w - 16, 1, r[2])
        pixel.rect(img, 8, y + 1, f.w - 16, 1, blend(r[2], r[1], 0.7))
    return img


def tram_stop() -> np.ndarray:
    """A round plate on a pole: here it stops, if it feels like it."""
    f = Town(1, 3)
    plate = f.blank()
    far = steady.hypot(f.xx + 0.5 - 8, f.yy + 0.5 - 9)
    pixel.paint(plate, far < 7, RAMP["wall_mint"][2])
    pixel.paint(plate, (far < 7) & (f.xx + f.yy < 13), RAMP["wall_mint"][3])
    pixel.paint(plate, far < 5.4, RAMP["wall_cream"][3])
    tram = f.grid("..33..\n222222\n2w2w22\n222222\n.k..k.", {"3": BRASS[2], "2": RAMP["wall_coral"][1], "w": WHITE[3], "k": IRON[0]}, 5, 6, line=False)
    return f.done([f.limb([(8, 46), (8, 14)], [2.6, 2.2], "iron"), f.limb([(8, 46), (8, 44)], [6, 4], "iron"), f.layer(plate), tram], (10, 46.6, 6, 1.4))


def buffer_stop() -> np.ndarray:
    """Where the rails end. Painted by the same hand as the tram."""
    f = Town(1, 2)
    img = f.blank()
    for y in range(12, 20):
        for x in range(1, 15):
            stripe = (x + y) // 4 % 2
            pixel.put(img, x, y, RAMP["red"][2] if stripe else WHITE[3])
    return f.done([f.limb([(4, 30), (4, 20)], [3, 3], "timber"), f.limb([(12, 30), (12, 20)], [3, 3], "timber"), f.layer(img)], (9, 30.6, 6, 1.4))
