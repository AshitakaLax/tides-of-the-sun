"""What stands around in High Ceiba: gardens that wait for water, carved stones under repair, brooms in a very
neat row, laundry, a bell nobody has to climb to, and the sea of cloud beside it all.

The carvings are new and belong to the invented Tidewrights: hands, waves, suns, wheels and leaves.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from ceiba_houses import Home
from ceiba_tree import foliage
from houses import LINE, RAMP, blend
from tiles import T

STONE, SLAB, WOOD, MOSS, LEAF, FERN, ROPE, ORCHID, AMBER, CLAY, IRON, EARTH, CLOUD, DAWN, WATER, BRASS, CYAN = (RAMP[n] for n in (
    "temple_stone", "village_slab", "village_wood", "mossy", "great_leaf", "fern", "woven", "orchid", "amber_glow", "hearth", "iron", "jungle_earth", "cloud_sea", "dawn_pink",
    "jungle_water", "brass", "cable_cyan"))
CHALK = "#f7f4e6"


# Gardens -------------------------------------------------------------------------------------------

DRY_PLANT = ["..1....\n.121.1.\n..1.12.\n..11.1.\n...1...", ".1...1.\n121.12.\n.1.11..\n..11...\n...1..."]
GREEN_PLANT = ["..3.33.\n.343.33\n3322333\n.33232.\n..212..", ".33..3.\n3433343\n.322333\n33222.3\n..121.."]


def _edging(f: Home, x: int, y: int, w: int, h: int) -> np.ndarray:
    """A bed with a rim of stones, the front one higher."""
    img = f.blank()
    pixel.rect(img, x, y, w, h, STONE[3])
    pixel.rect(img, x, y, w, 1, SLAB[4])
    pixel.rect(img, x, y, 1, h, SLAB[4])
    pixel.rect(img, x, y + h - 5, w, 5, STONE[2])
    pixel.rect(img, x, y + h - 5, w, 1, SLAB[4])
    pixel.rect(img, x, y + h - 1, w, 1, STONE[1])
    for i in range(x + 9, x + w - 3, 11):
        pixel.rect(img, i, y + h - 4, 1, 4, STONE[1])
    for i in range(x + 14, x + w - 3, 17):
        pixel.rect(img, i, y, 1, 2, STONE[1])
    return img


def garden_bed(state: str) -> np.ndarray:
    """Taro and beans in two rows. Dry, the earth has cracked and everything hangs its head; green, one can
    hardly see the earth."""
    f = Home(4, 2)
    img = _edging(f, 1, 4, 62, 27)
    dry = state == "dry"
    soil = (blend(EARTH[3], RAMP["dry_bed"][2], 0.5), blend(EARTH[2], EARTH[3], 0.4)) if dry else (EARTH[1], EARTH[0])
    pixel.rect(img, 3, 6, 58, 20, soil[0])
    for y in (11, 18, 25):
        pixel.rect(img, 3, y, 58, 1, soil[1])
    if dry:
        for x, y, rows in ((8, 13, "c..\n.cc\n.c."), (27, 7, "c.c\n.c."), (44, 14, "cc.\n..c\n..c"), (55, 8, "c.\ncc"), (19, 20, "cc.\n.cc"), (36, 21, ".c\nc.")):
            pixel.grid(img, x, y, rows, {"c": EARTH[2]})
    plants = f.blank()
    ink = {"1": RAMP["thatch"][0], "2": RAMP["thatch"][1]} if dry else {"1": FERN[0], "2": FERN[1], "3": FERN[2], "4": FERN[3]}
    for row, y in enumerate((6, 14, 19)):
        for k in range(7 if not dry else 5):
            x = 4 + k * (8 if not dry else 12) + row % 2 * 4
            if x < 55:
                pixel.grid(plants, x, y, (DRY_PLANT if dry else GREEN_PLANT)[(k + row) % 2], ink)
                if not dry and (k + row) % 3 == 0:
                    pixel.rect(plants, x + 3, y + 1, 2, 2, (ORCHID[2], AMBER[3], CLAY[2])[k % 3])
    return f.done([f.layer(img), plants], (34, 30.6, 31, 1.4))


def bean_poles(state: str) -> np.ndarray:
    """Beans on six poles tied together at the top."""
    f = Home(3, 3)
    layers = [f.layer(_edging(f, 2, 29, 44, 18))]
    dry = state == "dry"
    soil = f.blank()
    pixel.rect(soil, 4, 31, 40, 11, blend(EARTH[3], RAMP["dry_bed"][2], 0.5) if dry else EARTH[1])
    layers.append(soil)
    for foot, top in ((10, 15), (38, 32), (19, 16), (29, 31)):
        layers.append(f.limb([(foot, 39), (top, 5)], [2, 2], "village_wood"))
    layers.append(f.limb([(9, 8), (39, 8)], [2.4, 2.4], "village_wood"))
    green = f.blank()
    if dry:
        for x, y in ((12, 24), (16, 15), (21, 30), (30, 19), (34, 27), (31, 10)):
            pixel.grid(green, x, y, "1..\n21.\n.1.\n.12", {"1": RAMP["thatch"][1], "2": RAMP["thatch"][2]})
    else:
        foliage(green, [(14, 12, 7), (33, 12, 7), (23, 10, 7), (12, 21, 7), (35, 21, 7), (16, 29, 7), (32, 29, 7), (24, 20, 5), (12, 36, 5), (36, 36, 5)], 41, FERN)
        for x, y in ((11, 18), (17, 24), (32, 18), (36, 30), (26, 14)):
            pixel.rect(green, x, y, 1, 5, FERN[4])
            pixel.put(green, x + 1, y + 4, FERN[3])
    return f.done(layers + [green], (26, 46.6, 23, 1.4))


def runnel(state: str, frame: int) -> np.ndarray:
    """A narrow stone channel along the gardens, made to be stepped over. Dry, or with quick clear water."""
    img = pixel.new(4 * T, T)
    pixel.rect(img, 0, 3, 64, 10, SLAB[3])
    pixel.rect(img, 0, 3, 64, 1, SLAB[4])
    pixel.rect(img, 0, 12, 64, 1, STONE[1])
    pixel.rect(img, 0, 2, 64, 1, SLAB[1])
    pixel.rect(img, 0, 13, 64, 1, STONE[0])
    for x in range(7, 64, 16):
        pixel.rect(img, x, 3, 1, 2, SLAB[1])
        pixel.rect(img, (x + 8) % 64, 10, 1, 3, SLAB[1])
    pixel.rect(img, 0, 5, 64, 5, STONE[1])
    if state == "dry":
        bed = RAMP["dry_bed"]
        pixel.rect(img, 0, 6, 64, 4, bed[2])
        for x, y, w in ((4, 7, 4), (17, 8, 3), (30, 7, 5), (43, 8, 4), (56, 7, 3)):
            pixel.rect(img, x, y, w, 1, bed[1])
        for x in (12, 38, 52):
            pixel.rect(img, x, 8, 2, 1, MOSS[1])
    else:
        pixel.rect(img, 0, 6, 64, 4, WATER[2])
        for x in range(64):
            if (x + 64 - frame * 4) % 16 < 6:
                pixel.put(img, x, 7, WATER[3])
            if (x + 72 - frame * 4) % 16 < 4:
                pixel.put(img, x, 8, WATER[4])
    return img


def rain_gauge() -> np.ndarray:
    """A glass tube on a post, with a scale in beans. It says: nothing."""
    f = Home(1, 2)
    img = f.blank()
    pixel.rect(img, 5, 5, 6, 14, "#cfe9e4")
    pixel.rect(img, 5, 5, 1, 14, "#ffffff")
    pixel.rect(img, 10, 5, 1, 14, "#8fb9b6")
    pixel.rect(img, 4, 4, 8, 1, "#ffffff")
    for y in range(7, 18, 2):
        pixel.rect(img, 8, y, 2, 1, CLAY[1])
    pixel.rect(img, 6, 18, 4, 1, WATER[3])
    band = f.blank()
    for y in (8, 16):
        pixel.rect(band, 4, y, 8, 1, BRASS[2])
    return f.done([f.limb([(8, 30), (8, 18)], [4, 4], "village_wood"), f.layer(img), band], (9, 30.8, 6, 1.2))


def seed_trays() -> np.ndarray:
    """Seedlings in trays on a low table, each tray with a name on a stick."""
    f = Home(2, 2)
    table = f.blank()
    pixel.rect(table, 1, 14, 30, 4, WOOD[3])
    pixel.rect(table, 1, 14, 30, 1, WOOD[4])
    pixel.rect(table, 1, 18, 30, 2, WOOD[1])
    for x in (3, 26):
        pixel.rect(table, x, 20, 3, 11, WOOD[2])
        pixel.rect(table, x + 2, 20, 1, 11, WOOD[1])
    trays = f.blank()
    for x in (2, 12, 22):
        pixel.rect(trays, x, 11, 8, 5, CLAY[1])
        pixel.rect(trays, x, 11, 8, 1, CLAY[3])
        pixel.rect(trays, x + 1, 12, 6, 1, EARTH[0])
        for k in range(3):
            pixel.grid(trays, x + 1 + k * 2, 8 + k % 2, "3\n2\n1", {"1": FERN[1], "2": FERN[2], "3": FERN[3]})
        pixel.rect(trays, x + 7, 7, 1, 5, WOOD[4])
        pixel.rect(trays, x + 5, 6, 3, 2, CHALK)
    return f.done([f.layer(table), f.layer(trays)], (17, 30.6, 16, 1.4))


# Work --------------------------------------------------------------------------------------------------------

def tool_row() -> np.ndarray:
    """Brooms, a ladder and buckets in a row, each on its own peg, in order of size. Every one of them has
    a string with knots: that is how one knows who has it now, and who is late."""
    f = Home(5, 3)
    back = f.blank()
    pixel.rect(back, 2, 9, 76, 4, WOOD[2])
    pixel.rect(back, 2, 9, 76, 1, WOOD[4])
    pixel.rect(back, 2, 12, 76, 1, WOOD[1])
    posts = [f.limb([(5, 47), (5, 7)], [4, 4], "village_wood"), f.limb([(75, 47), (75, 7)], [4, 4], "village_wood")]
    layers = [f.layer(back)] + posts
    for i, (x, top) in enumerate(((12, 8), (20, 10), (28, 12), (35, 14))):
        layers.append(f.limb([(x, 38), (x, top)], [1.8, 1.8], "village_wood"))
        layers.append(f.grid(".333.\n32323\n23232\n32323\n2.2.2", {"2": ROPE[1], "3": ROPE[3]}, x - 2.5, 38))
        layers.append(f.knots(x + 2, top + 7, (("orchid", "mossy"), ("amber_glow",), ("cable_cyan", "orchid", "hearth"), ("mossy", "mossy"))[i], 11))
    ladder = f.blank()
    for x in (42, 52):
        pixel.rect(ladder, x, 3, 2, 44, WOOD[3])
        pixel.rect(ladder, x + 1, 3, 1, 44, WOOD[1])
    for y in range(7, 46, 6):
        pixel.rect(ladder, 44, y, 8, 2, WOOD[3])
        pixel.rect(ladder, 44, y + 1, 8, 1, WOOD[1])
    bucket = "..sss..\n.s...s.\ns.....s\n3222221\nssmmmss\n3222221\n.32221.\n.22211."
    ink = {"1": WOOD[1], "2": WOOD[2], "3": WOOD[3], "s": IRON[1], "m": IRON[2]}
    return f.done(layers + [f.layer(ladder), f.grid(bucket, ink, 57, 38), f.grid(bucket, ink, 66, 38), f.grid(bucket, ink, 61, 31)], (42, 46.6, 38, 1.6))


def lending_post() -> np.ndarray:
    """The board of strings: one for every tool in the village. To be read with the fingers."""
    f = Home(2, 2)
    layers = [f.limb([(4, 31), (4, 4)], [4, 4], "village_wood"), f.limb([(28, 31), (28, 4)], [4, 4], "village_wood"), f.limb([(1, 6), (31, 6)], [4, 4], "village_wood")]
    ramps = ("orchid", "mossy", "amber_glow", "cable_cyan", "hearth", "dawn_pink")
    for i, x in enumerate(range(8, 26, 3)):
        layers.append(f.knots(x, 8, tuple(ramps[(i * 2 + k) % 6] for k in range(1 + (i * 5) % 4)), 10 + (i * 7) % 6))
    return f.done(layers, (17, 30.6, 15, 1.4))


def laundry(full: bool) -> np.ndarray:
    """A line between two poles. `full` is the day when there is water again and everybody washes everything."""
    f = Home(6, 3)
    posts = [f.limb([(5, 47), (5, 6)], [4, 4], "village_wood"), f.limb([(91, 47), (91, 6)], [4, 4], "village_wood")]
    lines = [f.washing(6, 9, 90, 9, "c.T.s.D.k.c" if not full else "scDtsckdCs", 4)]
    sheet = f.blank()
    if not full:
        r = RAMP["orchid"]
        pixel.rect(sheet, 70, 11, 15, 16, r[2])
        pixel.rect(sheet, 70, 11, 2, 16, r[3])
        pixel.rect(sheet, 83, 11, 2, 16, r[1])
        pixel.rect(sheet, 70, 23, 15, 2, SLAB[4])
        pixel.rect(sheet, 76, 11, 1, 12, r[1])
        lines.append(f.layer(sheet))
    else:
        lines.append(f.washing(6, 20, 90, 20, "CdSckTsDc", 4))
    return f.done(lines + posts, (50, 46.6, 47, 1.4))


def bench() -> np.ndarray:
    """A split log on two stones, worn to a shine by generations of meetings."""
    f = Home(2, 1)
    img = f.blank()
    pixel.rect(img, 2, 5, 28, 5, WOOD[3])
    pixel.rect(img, 2, 5, 28, 1, WOOD[4])
    pixel.rect(img, 2, 8, 28, 1, WOOD[2])
    pixel.rect(img, 2, 9, 28, 1, WOOD[1])
    pixel.rect(img, 8, 6, 12, 1, "#fbe6b8")
    for x in (5, 22):
        pixel.rect(img, x, 10, 5, 5, STONE[2])
        pixel.rect(img, x, 10, 1, 5, STONE[3])
        pixel.rect(img, x + 4, 10, 1, 5, STONE[1])
    return f.done([f.layer(img)], (17, 14.6, 14, 1.4))


def stool() -> np.ndarray:
    """A child's stool that is much too important. It has a round rug, a cushion with tassels, and a red rope on
    brass posts on both sides, so that nobody larger sits down by mistake."""
    f = Home(3, 3)
    rug = f.blank()
    far = steady.hypot((f.xx + 0.5 - 24) / 21, (f.yy + 0.5 - 39) / 8)
    for limit, color in ((1.0, SLAB[4]), (0.93, ORCHID[1]), (0.74, SLAB[3]), (0.66, blend(ORCHID[2], ORCHID[1], 0.6)), (0.4, ORCHID[1])):
        pixel.paint(rug, far < limit, color)
    seat = f.grid("""
...hHHHHHHHHh...
..hHHHHHHHHHHh..
.hhhhhhhhhhhhhh.
yppppppppppppppy
y44444444444444y
o33333333333333o
.o222222222222o.
..33........33..
..32.111111.32..
..32........32..
..32........32..
.332........332.
.32..........32.
.32..........32.
""", {"H": DAWN[4], "h": DAWN[3], "p": DAWN[1], "4": WOOD[4], "3": WOOD[3], "2": WOOD[2], "1": WOOD[1], "o": AMBER[1], "y": AMBER[2]}, 16, 25)
    rope, posts = f.blank(), f.blank()
    for x0, x1 in ((3, 13), (34, 44)):
        for x in range(x0, x1 + 1):
            sag = round(2.4 * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2))
            pixel.rect(rope, x, 32 + sag, 1, 2, CLAY[2])
            pixel.put(rope, x, 33 + sag, CLAY[1])
        for x in (x0 - 1, x1):
            pixel.rect(posts, x, 30, 2, 12, BRASS[2])
            pixel.rect(posts, x, 30, 1, 12, BRASS[3])
            pixel.rect(posts, x, 29, 2, 2, BRASS[4])
            pixel.rect(posts, x - 1, 42, 4, 1, BRASS[1])
    return f.done([f.layer(rug), rope, f.layer(posts), seat])


def telescope() -> np.ndarray:
    """A long brass tube on three legs, pointed at the neighbors in Fernhollow. For the weather, they say."""
    f = Home(2, 2)
    tube = f.blank()
    for k in range(20):
        x, y = 5 + k, 13 - k // 3
        thick = 3 if k < 7 else 4 if k < 14 else 5
        for j in range(thick):
            pixel.put(tube, x, y + j, BRASS[(3, 4, 2, 2, 1)[j] if j < thick - 1 else 1])
    for k in (7, 14):
        pixel.rect(tube, 5 + k, 13 - k // 3 - 1, 1, 6, BRASS[1])
    pixel.rect(tube, 24, 6, 2, 6, "#cfe9e4")
    return f.done([f.limb([(15, 14), (8, 31)], [2, 2], "village_wood"), f.limb([(16, 14), (24, 31)], [2, 2], "village_wood"), f.limb([(15, 14), (16, 30)], [2, 2], "village_wood"), f.layer(tube)], (17, 30.6, 11, 1.4))


def bell(frame: int = 0) -> np.ndarray:
    """The meeting bell on the edge of the upper terrace. Its rope hangs down past the wall to the street
    below, because the council found that running up the stairs made people late."""
    f = Home(2, 7)
    post = [f.limb([(6, 46), (6, 6)], [4, 4], "village_wood"), f.limb([(3, 8), (25, 8)], [4, 4], "village_wood"), f.limb([(7, 20), (15, 9)], [2.6, 2.6], "village_wood")]
    b = BRASS
    ink = {"1": b[1], "2": b[2], "3": b[3], "4": b[4], "k": IRON[1]}
    ball = f.grid("...kk...\n..3322..\n.343221.\n.343221.\n.343221.\n33432221\n33333221\n.111111.\n...kk...", ink, 15, 10)
    rope = f.blank()
    for y in range(18, 106):
        x = 19 + round(1.4 * steady.sin(y / 11.0) * min(1, (y - 18) / 30))
        pixel.put(rope, x, y, ROPE[3] if y % 3 else ROPE[1])
        pixel.put(rope, x + 1, y, ROPE[1] if y % 3 else ROPE[2])
    end = f.grid(".oOo.\noOOoo\n.ooo.\n.r.r.\nr.r.r", {"o": ORCHID[2], "O": ORCHID[3], "r": ROPE[3]}, 17, 104)
    return f.done(post + [f.layer(rope), ball, end])


def ladder_lean() -> np.ndarray:
    f = Home(1, 3)
    img = f.blank()
    for y in range(3, 47):
        x = 5 - (y - 3) // 14
        for at in (x, x + 8):
            pixel.rect(img, at, y, 2, 1, WOOD[3])
            pixel.put(img, at + 1, y, WOOD[1])
        if y % 6 == 2:
            pixel.rect(img, x + 2, y, 6, 1, WOOD[4])
        elif y % 6 == 3:
            pixel.rect(img, x + 2, y, 6, 1, WOOD[1])
    return f.done([f.layer(img)], (9, 46.8, 7, 1.2))


def broom_and_bucket() -> np.ndarray:
    f = Home(1, 2)
    bucket = "..sss..\n.s...s.\ns.....s\n3wwwww1\nssmmmss\n3222221\n.32221.\n.22211."
    ink = {"1": WOOD[1], "2": WOOD[2], "3": WOOD[3], "s": IRON[1], "m": IRON[2], "w": WATER[3]}
    return f.done([f.limb([(12, 5), (11, 24)], [1.8, 1.8], "village_wood"), f.grid(".333.\n32323\n23232\n2.2.2", {"2": ROPE[1], "3": ROPE[3]}, 9, 25), f.grid(bucket, ink, 1, 22)], (8, 30.8, 7, 1.2))


def jars() -> np.ndarray:
    """Three storage jars with plaited lids: rain, rice, and one with a face somebody's grandchild has added."""
    f = Home(2, 2)
    big = """
...rrrr...
..rRrRrr..
...2222...
.33222221.
3332222211
33w22222w1
3322222211
3322222211
3322222211
.33222211.
..222211..
"""
    faced = big.replace("33w22222w1", "3322222211").replace("3322222211\n3322222211\n.33", "332k22k211\n33222222k1\n.33", 1)
    ink = lambda r: {"1": r[1], "2": r[2], "3": r[3], "w": CHALK, "r": ROPE[1], "R": ROPE[3], "k": r[0]}
    return f.done([f.grid(big, ink(STONE), 11, 9), f.grid(big, ink(CLAY), 2, 19), f.grid(faced, ink(CLAY), 20, 20)], (17, 30.6, 16, 1.4))


def jar_one() -> np.ndarray:
    f = Home(1, 1)
    return f.done([f.grid("...rr...\n..rRRr..\n..2222..\n.332221.\n33322211\n33222211\n33222211\n33222211\n.322221.\n..2211..", {"1": CLAY[1], "2": CLAY[2], "3": CLAY[3], "r": ROPE[1], "R": ROPE[3]}, 4, 5)], (8, 14.8, 6, 1.2))


# Carved stones under repair --------------------------------------------------------------------------------------

def _slab(f: Home, x: int, y: int, w: int, h: int) -> np.ndarray:
    img = f.blank()
    pixel.rect(img, x, y, w, h, STONE[3])
    pixel.rect(img, x, y, w, 2, STONE[4])
    pixel.rect(img, x, y, 2, h, STONE[4])
    pixel.rect(img, x + w - 3, y + 2, 3, h - 2, STONE[2])
    pixel.rect(img, x + 2, y + h - 3, w - 2, 3, STONE[2])
    pixel.rect(img, x, y + h - 1, w, 1, STONE[1])
    for px, py in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        img[py, px] = 0
    return img


HAND = """
....1...1....
...131.131...
...131.131.1.
1..131.131131
31.131.131131
131131.131131
1311313313131
.131333333331
.133333333331
..1333333331.
...13333331..
....131131...
"""


SUN = """
.......1.......
.......1.......
..1.........1..
...1.11111.1...
....133313.....
.1.13331331.1..
...13331331....
11.13331331.11.
...13331331....
....133313.....
...1.11111.1...
..1.........1..
"""


def carving_hands() -> np.ndarray:
    """Two open hands and what they hold between them: half a sun each. The stone is cracked, tied with string
    until the paste is dry, and covered in chalk marks and very small numbers."""
    f = Home(3, 3)
    img = _slab(f, 4, 4, 40, 36)
    ink = {"1": STONE[1], "3": blend(STONE[3], STONE[4], 0.6)}
    pixel.grid(img, 8, 20, HAND, ink)
    pixel.grid(img, 27, 20, "\n".join(r[::-1] for r in HAND.strip("\n").split("\n")), ink)
    pixel.grid(img, 16, 6, SUN, ink)
    crack = f.blank()
    for i, (x, y) in enumerate(((34, 4), (33, 6), (34, 8), (32, 11), (33, 14), (31, 17), (32, 20), (30, 23), (31, 27), (29, 31), (30, 35), (29, 38))):
        pixel.rect(crack, x, y, 1, 3, STONE[0])
        pixel.rect(crack, x - 1, y, 1, 3, "#e9dfc4")
    string = f.blank()
    for y in (10, 32):
        for x in range(4, 45):
            pixel.put(string, x, y + (x * 3 // 41) % 2, ROPE[3] if x % 3 else ROPE[1])
        pixel.grid(string, 38, y - 2, "r.r\n.r.\nr.r", {"r": ROPE[4]})
    chalk = f.blank()
    for x, y, rows in ((8, 7, "w.w\n.w.\nw.w"), (38, 25, ".w\nww\n.w\n.w"), (9, 35, "ww.w\n..w."), (15, 6, "wwww"), (36, 16, "w\nw\nw")):
        pixel.grid(chalk, x, y, rows, {"w": CHALK})
    blocks = [f.limb([(7, 43), (18, 43)], [5, 5], "village_wood"), f.limb([(30, 43), (41, 43)], [5, 5], "village_wood")]
    return f.done(blocks + [f.layer(img), crack, string, chalk], (27, 46.4, 23, 1.6))


def carving_wheel() -> np.ndarray:
    """A round stone with a wheel of leaves, in two halves that nearly fit. Wedges hold them apart until
    Yara has decided which half is wrong."""
    f = Home(3, 3)
    img = f.blank()
    for cx, side in ((22.5, -1), (26.5, 1)):
        dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - 23
        far = steady.hypot(dx, dy)
        half = (far < 19.5) & ((dx < 0.5) if side < 0 else (dx > -0.5))
        pixel.paint(img, half, STONE[3])
        pixel.paint(img, half & (far > 17.5) & (dx + dy < 2), STONE[4])
        pixel.paint(img, half & (far > 17.5) & (dx + dy >= 2), STONE[2])
        pixel.paint(img, half & (np.abs(far - 15.5) < 0.6), STONE[1])
        pixel.paint(img, half & (np.abs(far - 5) < 0.7), STONE[1])
        pixel.paint(img, half & (far < 2.4), STONE[1])
        angle = (np.degrees(steady.arctan2(dy, dx)) + 360) % 45 - 22.5
        off = np.abs(steady.sin(np.radians(angle)) * far)
        leaf = half & (far > 6.4) & (far < 14.2) & (off < 2.7 * (1 - np.abs((far - 10) / 4.4) ** 2))
        pixel.paint(img, pixel.grow(leaf) & half & (far > 6) & (far < 14.6), STONE[1])
        pixel.paint(img, leaf, blend(STONE[3], STONE[4], 0.7))
        pixel.paint(img, leaf & (off < 0.6), STONE[2])
    wedge = [f.grid("33333\n.222.\n..1..", {"1": WOOD[1], "2": WOOD[2], "3": WOOD[3]}, 22, 5), f.limb([(10, 43), (40, 43)], [5, 5], "village_wood")]
    chalk = f.blank()
    for x, y, rows in ((9, 11, "w\nw\nw"), (35, 9, "w.w\n.w.\nw.w"), (20, 40, "ww"), (28, 40, "ww"), (6, 24, "www"), (40, 24, "www"), (21, 21, "w"), (27, 24, "w")):
        pixel.grid(chalk, x, y, rows, {"w": CHALK})
    string = f.blank()
    for x in range(4, 46):
        pixel.put(string, x, 30 + round(2.2 * (1 - ((x - 25) / 21) ** 2)), ROPE[3] if x % 3 else ROPE[1])
    return f.done([f.layer(img), string, chalk] + wedge, (27, 46.2, 22, 1.6))


def carving_waves() -> np.ndarray:
    """A long stone with waves and leaves, lying on two logs, half washed and half still black from the smoke
    of festivals."""
    f = Home(3, 2)
    img = _slab(f, 2, 8, 44, 17)
    row = "..11....11....11....11.\n.1..1..1..1..1..1..1..1\n1....11....11....11....\n......1.....1.....1...."
    pixel.grid(img, 5, 11, row, {"1": STONE[1]})
    pixel.grid(img, 28, 11, "..11....11....\n.1..1..1..1...\n1....11....11.\n..............", {"1": STONE[1]})
    pixel.grid(img, 6, 18, ".1..1..1..1..1..1..1..1..1..1..1..1..\n131131131131131131131131131131131131\n.1..1..1..1..1..1..1..1..1..1..1..1..", {"1": STONE[2], "3": STONE[1]})
    sooty = np.zeros((f.h, f.w), bool)
    sooty[8:25, 30:46] = True
    sooty &= img[..., 3] > 0
    for shade in (STONE[4], STONE[3], STONE[2]):
        at = (img[..., :3] == np.array(pixel.rgb(shade))).all(axis=2) & sooty & (f.xx + (f.yy * 5) % 4 > 32)
        pixel.paint(img, at, palette.mix(shade, IRON[1], 0.4))
    logs = [f.limb([(9, 28), (9, 25)], [6, 6], "village_wood"), f.limb([(39, 28), (39, 25)], [6, 6], "village_wood")]
    brush = f.grid("33333\n22222\nwwwww", {"3": WOOD[3], "2": WOOD[1], "w": CHALK}, 27, 5)
    return f.done(logs + [f.layer(img), brush], (25, 30.4, 23, 1.6))


# Green things and stones ----------------------------------------------------------------------------------------------

def tree(frame: int = 0) -> np.ndarray:
    """A young tree fern: a thin trunk and a green umbrella."""
    f = Home(3, 4)
    img = f.blank()
    ends = ((3, 25), (6, 14), (13, 6), (24, 3), (35, 6), (42, 14), (45, 25), (12, 30), (36, 30))
    for i, (x, y) in enumerate(sorted(ends, key=lambda e: e[1])):
        back = y < 10
        r = (FERN[0], FERN[1], FERN[2]) if back else (FERN[1], FERN[2], FERN[3])
        n = 26
        for k in range(n + 1):
            t = k / n
            px, py = 24 + (x - 24) * t, 20 + (y - 20) * t - 7 * t * (1 - t) * 2
            long_ = round(4 * (1 - t) + 1.5)
            for j in range(-long_, long_ + 1):
                down = abs(j) // 2
                pixel.put(img, round(px) + (j if abs(y - 20) > abs(x - 24) else j // 3), round(py) + (down if abs(y - 20) > abs(x - 24) else j), r[1] if (k + j) % 2 else r[0])
            pixel.put(img, round(px), round(py), r[2])
    pixel.rect(img, 22, 18, 5, 4, RAMP["jungle_bark"][2])
    return f.done([f.limb([(24, 62), (25, 40), (24, 20)], [6, 5, 4.4], "jungle_bark"), f.layer(img)], (27, 62.4, 13, 1.8))


def fern(kind: int) -> np.ndarray:
    f = Home(1, 1)
    rows = ("""
......3.......
.3...343...3..
343..232..343.
.232..23.232..
3.2322323223.3
43.222222232.4
.33211221.133.
..2211122122..
.2....11....2.
""", """
...3.....3....
..343...343...
...23.3.32....
.3..2343..23..
343.123212343.
.2322122123.3.
..23212212232.
.32.2111122..3
.......1......
""")[kind]
    return f.done([f.grid(rows, {"1": FERN[0], "2": FERN[1], "3": FERN[2], "4": FERN[3]}, 1, 5)])


def bush() -> np.ndarray:
    f = Home(1, 1)
    img = f.blank()
    foliage(img, [(5, 9, 6), (11, 9, 6), (8, 7, 7)], 51, LEAF)
    for x, y in ((5, 6), (10, 9), (11, 4)):
        pixel.put(img, x, y, ORCHID[3])
    return f.done([f.layer(img)], (9, 14.6, 7, 1.2))


def orchid() -> np.ndarray:
    f = Home(1, 1)
    return f.done([f.grid("...o..o....\n..oOooOo.o.\n...m..m.oOo\n...g.g...m.\n.g..gg..g..\n..gGgGgg.g.\n.gGg.gGgg..\n..g...gg...", {"o": ORCHID[2], "O": ORCHID[4], "m": ORCHID[1], "g": FERN[1], "G": FERN[2]}, 2, 6)])


def flowers() -> np.ndarray:
    img = pixel.new(T, T)
    pixel.grid(img, 2, 5, "..p....w..\n.pPp..wYw.\n..p.p..w..\n..g.Pp.g..\nw.g.g..g.p\nYwggg.gg.P\n.g..g.g.gg", {"p": ORCHID[2], "P": ORCHID[4], "w": "#ffffff", "Y": AMBER[3], "g": FERN[1]})
    return img


def blades(frame: int) -> np.ndarray:
    img = pixel.new(T, T)
    lean = (0, 1, 1, 0)[frame]
    for x, h in ((2, 6), (4, 9), (6, 7), (8, 10), (10, 7), (12, 9), (14, 5)):
        for k in range(h):
            at = x + (lean if k > h * 0.6 else 0)
            pixel.put(img, at, 15 - k, FERN[3] if k > h - 3 else FERN[1])
            pixel.put(img, at + 1, 15 - k, FERN[0] if k < h - 3 else FERN[1])
    return img


def rock(kind: int) -> np.ndarray:
    """A block that has rolled out of some wall long ago, too good to throw away."""
    f = Home(1, 1)
    rows = ("...3333...\n.33443322.\n3344333221\n3333332211\n3m33322211\nmM32222111\n.mm221111.", ".44444444.\n3333333321\n3311113321\n3133331321\n3111133321\n32222222mm\n.1111111m.")[kind]
    return f.done([f.grid(rows, {"1": STONE[1], "2": STONE[2], "3": STONE[3], "4": STONE[4], "m": MOSS[1], "M": MOSS[2]}, 3, 7)], (9, 14.6, 7, 1.2))


# Cloud -------------------------------------------------------------------------------------------------------------------

def _billow(img: np.ndarray, puffs: list[tuple[float, float, float]]) -> None:
    """Round heaps of cloud, from the back to the front: rose light on top, blue below, no outline."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    for cx, cy, r in puffs:
        far = steady.hypot(xx + 0.5 - cx, (yy + 0.5 - cy) * 1.35)
        body = far < r
        pixel.paint(img, body, CLOUD[3])
        up = steady.hypot(xx + 0.5 - cx + r * 0.1, (yy + 0.5 - cy + r * 0.2) * 1.35)
        pixel.paint(img, body & (up > r * 0.86), palette.mix(CLOUD[2], CLOUD[3], 0.45))
        pixel.paint(img, body & (yy + 0.5 > cy + r * 0.42), CLOUD[2])
        crest = body & ~pixel.shift(body, 0, 2) & (xx < cx + r * 0.6)
        pixel.paint(img, crest, palette.mix(CLOUD[4], DAWN[3], 0.6))
        pixel.paint(img, body & ~pixel.shift(body, 0, 1) & (xx < cx + r * 0.3), CLOUD[4])
        low = body & ~pixel.shift(body, 0, 3) & ~crest & (xx < cx + r * 0.5) & ((xx + yy) % 2 == 0)
        pixel.paint(img, low, palette.mix(CLOUD[3], DAWN[3], 0.6))


def cloud_bank(kind: int, frame: int) -> np.ndarray:
    """A heap of cloud, 8 by 4 tiles. It breathes by a pixel in four frames."""
    img = pixel.new(8 * T, 4 * T)
    sway = (0, 0, 1, 1)[frame]
    sets = ([(30, 30, 16), (56, 22, 20), (86, 28, 18), (108, 36, 12), (14, 42, 12), (42, 42, 20), (72, 44, 24), (100, 46, 17)],
            [(20, 34, 13), (44, 30, 17), (70, 36, 15), (96, 26, 19), (114, 38, 11), (32, 46, 17), (60, 48, 18), (88, 46, 21), (12, 50, 9)])[kind]
    _billow(img, [(x + sway * (1 if i % 2 else -1) * 0.8, y + (0.8 if sway and i % 3 == 0 else 0), r) for i, (x, y, r) in enumerate(sets)])
    # The lower rim dissolves in broken rows.
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    img[(yy > 56) & ((xx // 3 + yy) % 2 == 0)] = 0
    img[(yy > 59) & ((xx // 4 + yy) % 3 > 0)] = 0
    return img


def cloud_foot(frame: int) -> np.ndarray:
    """Cloud that laps at the foot of a wall. It lies in front of the lowest stones, four tiles wide, and joins on
    both sides."""
    img = pixel.new(4 * T, 2 * T)
    sway = (0, 0.7, 1.4, 0.7)[frame]
    puffs = [(0, 21, 11), (16, 23, 9), (30, 20, 12), (47, 23, 9), (64, 21, 11), (8, 27, 9), (23, 28, 9), (39, 27, 10), (55, 28, 9)]
    _billow(img, [(x + (sway if i % 2 else 0) * (0 < x < 64), y + (sway * 0.5 if i % 3 else 0) * (0 < x < 64), r) for i, (x, y, r) in enumerate(puffs)])
    yy, xx = np.mgrid[0:32, 0:64]
    img[(yy > 28) & ((xx // 4 + yy) % 2 == 0)] = 0
    return img


def far_peak() -> np.ndarray:
    """The lower peak of the island: a green summit that looks out of the cloud like a hat somebody lost."""
    f = Home(8, 5)
    img = f.blank()
    line = np.interp(np.arange(f.w), [0, 16, 34, 48, 60, 74, 92, 110, 128], [80, 58, 36, 20, 12, 18, 34, 56, 80])
    line = line + 1.6 * steady.sin(np.arange(f.w) / 3.1) + 1.2 * steady.sin(np.arange(f.w) / 1.7)
    hill = f.yy > line
    haze = lambda c, k: palette.mix(c, CLOUD[2], k)
    pixel.paint(img, hill, haze(LEAF[2], 0.42))
    ridge = np.interp(f.yy, [0, 12, 40, 80], [60, 60, 70, 60])
    pixel.paint(img, hill & (f.xx > ridge + 3 * steady.sin(f.yy / 5.0)), haze(LEAF[1], 0.42))
    pixel.paint(img, hill & (f.yy < line + 3) & (f.xx < 62), haze(LEAF[3], 0.35))
    tufts = (f.xx * 7 + f.yy * 11 + (f.xx // 4) * (f.yy // 3) * 5) % 17
    pixel.paint(img, hill & (tufts < 1) & (f.xx < ridge), haze(LEAF[3], 0.45))
    pixel.paint(img, hill & (tufts == 5) & (f.xx % 2 == 0), haze(LEAF[1], 0.4))
    pixel.paint(img, hill & (f.yy > 52) & ((f.yy * 3 + f.xx // 5) % 7 < (f.yy - 50) // 5), CLOUD[2])
    img[f.yy > 70] = 0
    _billow(img, [(10, 66, 14), (32, 62, 14), (56, 67, 15), (82, 62, 16), (108, 66, 16), (124, 72, 10), (22, 74, 12), (46, 75, 13), (70, 75, 14), (96, 75, 14)])
    img[(f.yy > 74) & ((f.xx // 4 + f.yy) % 2 == 0)] = 0
    return img
