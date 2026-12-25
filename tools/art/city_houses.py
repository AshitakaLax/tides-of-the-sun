"""The houses of Brass Quay. Every function draws one house, by day or by night.

A door one can enter stands open and lies in the column of the map's exit. Other doors are shut.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, ROOF_DIM, blend
from townhouses import Town

WHITE = "wall_white"


def door_column(column: int, wide: int = 14) -> int:
    """Left edge of a door in the middle of a tile column."""
    return column * 16 + 8 - wide // 2


# Homes ---------------------------------------------------------------------------------------------

def house_coral(night: bool) -> np.ndarray:
    """Coral plaster, mint shutters, and a balcony where somebody grows far too many flowers."""
    f = Town(5, 7, night)
    return f.done([
        f.chimney(58, 2, 8, 16),
        f.plaster(5, 30, 70, 82, "wall_coral", 5, bare=((62, 72),)),
        f.quoins(5, 32, 34), f.quoins(75, 32, 34, True),
        f.tiles(1, 79, 10, 28),
        f.sash(13, 38, 11, 23, "wall_mint", arch=True), f.sash(35, 38, 11, 23, "wall_mint", arch=True, who="person"), f.sash(57, 38, 11, 23, "wall_mint", arch=True, dark=True),
        f.balcony(9, 51, 62, "coral_pink"),
        f.sash(41, 77, 11, 15, "wall_mint", box="coral_gold", curtain="cream"), f.sash(61, 77, 9, 15, curtain="cream"),
        f.door(door_column(1), 85, 26, 14, "green"),
        f.lamp(34, 80),
        f.step(13, 22),
        f.pot(2, 102), f.pot(69, 102, "coral_gold"),
    ], (75, 110, 5, 2))


def house_cream(night: bool) -> np.ndarray:
    """Tall and narrow, with a white curved gable and one crooked chimney."""
    f = Town(4, 8, night)
    w = RAMP[WHITE]
    gable = f.blank()
    curve = pixel.shape(f.w, f.h, lambda d, s: (d.polygon([(4 * s, 34 * s), (4 * s, 26 * s), (12 * s, 25 * s), (17 * s, 14 * s), (47 * s, 14 * s), (52 * s, 25 * s), (60 * s, 26 * s), (60 * s, 34 * s)], fill=255),
                                                d.ellipse([20 * s, 3 * s, 44 * s, 27 * s], fill=255)))
    pixel.paint(gable, curve, RAMP["wall_cream"][2])
    rim = curve & ~(pixel.shift(curve, 0, 3) & pixel.shift(curve, 3, 0) & pixel.shift(curve, -3, 0))
    pixel.paint(gable, rim, w[3])
    pixel.paint(gable, curve & ~pixel.shift(curve, -1, 0), w[1])
    return f.done([
        f.limb([(52, 24), (54, 8)], [6, 6], "roof", dark=2), f.grid("2222222\n1111111", palette.keys(**{"0123": "roof"}), 51, 5),
        f.plaster(5, 32, 54, 96, "wall_cream", 0, bare=((10, 95),)),
        f.layer(gable),
        f.round_window(32, 18, 6, WHITE, lit=night),
        f.cornice(3, 32, 58),
        f.sash(13, 41, 11, 17, "green", arch=True, box="coral_pink"), f.sash(40, 41, 11, 17, "green", arch=True, who="cat"),
        f.cornice(4, 66, 56, teeth=False),
        f.sash(13, 73, 11, 20, "green", arch=True, dark=True), f.sash(40, 73, 11, 20, "green", arch=True),
        f.balcony(9, 84, 46),
        f.washing(8, 81, 56, 81, "s.C"),
        f.door(door_column(2), 101, 26, 14, "blue"),
        f.sash(10, 104, 11, 13, box="coral_gold", curtain="red"),
        f.lamp(26, 101), f.step(29, 22), f.pot(52, 118),
    ], (59, 126, 5, 2))


def house_mint(night: bool) -> np.ndarray:
    """A mint gable with white corners. Downstairs somebody sells bread under a pink awning."""
    f = Town(5, 7, night)
    goods = f.blank()
    pixel.rect(goods, 41, 90, 28, 12, "#3a2530" if not night else RAMP["amber"][3])
    pixel.rect(goods, 41, 96, 28, 1, RAMP["wood"][2])
    loaf = RAMP["hair_honey"]
    for i, (x, y) in enumerate(((43, 93), (49, 92), (56, 93), (62, 92), (43, 99), (50, 98), (57, 99), (63, 98))):
        pixel.rect(goods, x, y, 5, 3 + y % 2, loaf[2])
        pixel.rect(goods, x, y, 5, 1, loaf[3 + i % 2])
        pixel.rect(goods, x, y + 2 + y % 2, 5, 1, loaf[1])
    wood = RAMP["wood"]
    pixel.rect(goods, 39, 102, 32, 1, wood[4])
    pixel.rect(goods, 39, 103, 32, 3, wood[2])
    pixel.rect(goods, 41, 106, 28, 6, wood[1])
    return f.done([
        f.plaster(6, 34, 68, 78, "wall_mint", 0),
        f.clapboard(f.gable_wall(40, 9, 40, 37), "wall_mint", shade=4, trim=False),
        f.quoins(6, 46, 60), f.quoins(74, 46, 60, True),
        f.gable(40, 9, 40, 39, 11),
        f.round_window(40, 29, 5.6, WHITE, lit=night),
        f.cornice(6, 42, 68, teeth=False),
        f.sash(17, 50, 11, 20, "wall_coral"), f.sash(52, 50, 11, 20, "wall_coral", who="person"),
        f.balcony(12, 60, 21, "coral_pink"), f.balcony(47, 60, 21, "coral_gold"),
        f.layer(goods), f.awning(42, 80, 26, 8, "coral_pink"),
        f.door(door_column(1), 85, 26, 14, "paint_coral"), f.step(13, 22),
        f.lamp(32, 80), f.pot(1, 102, "coral_gold"),
    ], (74, 110, 6, 2))


def house_tall(night: bool) -> np.ndarray:
    """Four floors for one family each. The lowest balcony has the washing, the highest has the cat."""
    f = Town(4, 9, night)
    cat = "k..k.\nkkkk..\nkYkY..\nkkkkkk\n.kkkkk\n.kkkkkk"
    return f.done([
        f.plaster(5, 28, 54, 116, "wall_rose", 5, bare=((46, 64), (9, 118))),
        f.tiles(1, 63, 4, 26),
        f.sash(13, 34, 10, 16, "teal"), f.sash(41, 34, 10, 16, "teal", dark=True),
        f.cornice(4, 58, 56, teeth=False),
        f.sash(13, 64, 10, 18, "teal"), f.sash(41, 64, 10, 18, "teal", who="person"),
        f.balcony(35, 73, 21), f.grid(cat, {"k": RAMP["hair_black"][2], "Y": RAMP["amber"][3]}, 43, 67),
        f.cornice(4, 87, 56, teeth=False),
        f.sash(13, 93, 10, 18, "teal", dark=True), f.sash(41, 93, 10, 18, "teal"),
        f.balcony(8, 102, 48, "coral_pink"),
        f.door(door_column(1), 119, 24, 14, "paint_teal"),
        f.sash(41, 122, 11, 12, box="coral_gold"),
        f.lamp(33, 119), f.step(13, 22),
        f.creeper([(57, 48, 5), (59, 56, 6), (58, 64, 4), (60, 72, 3)], seed=2),
    ], (59, 142, 5, 2))


def house_arcade(night: bool) -> np.ndarray:
    """The coffee house: three arches in the shade, and half the street upstairs at its windows."""
    f = Town(6, 7, night)
    w = RAMP["wood"]
    tables = f.blank()
    for x in (17, 44, 71):
        pixel.rect(tables, x, 95, 10, 2, w[4])
        pixel.rect(tables, x + 4, 97, 2, 10, w[1])
        pixel.rect(tables, x + 2, 93, 3, 2, RAMP[WHITE][3])
        pixel.put(tables, x + 6, 94, RAMP["roof"][2])
    hall = f.arcade(4, 74, 88, 34, 3, "wall_cream")
    layers = [
        f.chimney(16, 2, 8, 14),
        f.plaster(5, 32, 86, 80, "wall_cream", 5),
        f.quoins(5, 34, 34), f.quoins(91, 34, 34, True),
        f.tiles(1, 95, 6, 30),
        f.sash(13, 40, 10, 17, "wall_coral", arch=True), f.sash(33, 40, 10, 17, "wall_coral", arch=True, box="coral_pink"),
        f.sash(53, 40, 10, 17, "wall_coral", arch=True, who="person"), f.sash(73, 40, 10, 17, "wall_coral", arch=True, box="coral_gold", dark=True),
        f.cornice(3, 66, 90), hall, f.layer(tables),
    ]
    if night:
        lamps = f.blank()
        for x in (18, 45, 72):
            pixel.rect(lamps, x + 2, 84, 5, 4, RAMP["amber"][3])
            pixel.rect(lamps, x + 3, 85, 3, 2, RAMP["amber"][4])
        layers.append(f.layer(lamps, line=False))
    layers += [f.creeper([(4, 66, 5), (7, 72, 5), (3, 78, 4), (92, 64, 4), (91, 70, 5)], seed=5), f.pot(28, 102), f.pot(58, 102, "coral_gold"), f.step(8, 80, 2)]
    return f.done(layers, (91, 110, 5, 2))


def house_blue_door(night: bool) -> np.ndarray:
    """White walls and a flat roof full of herbs. The smallest house in the row, and the proudest."""
    f = Town(4, 6, night)
    rail = f.blank()
    w = RAMP[WHITE]
    pixel.rect(rail, 3, 22, 58, 1, w[3])
    pixel.rect(rail, 3, 23, 58, 3, w[2])
    pixel.rect(rail, 3, 26, 58, 1, w[1])
    for x in range(6, 58, 6):
        pixel.rect(rail, x, 27, 3, 5, w[3])
        pixel.rect(rail, x + 2, 27, 1, 5, w[1])
    pixel.rect(rail, 3, 32, 58, 2, w[2])
    return f.done([
        f.creeper([(12, 16, 6), (20, 13, 5), (28, 17, 5), (47, 15, 6), (54, 18, 5)], "coral_gold", seed=3),
        f.plaster(5, 32, 54, 64, "wall_white", 3, bare=((44, 38),)),
        f.layer(rail),
        f.sash(13, 43, 11, 16, "blue", box="coral_pink"), f.sash(40, 43, 11, 16, "blue"),
        f.door(door_column(2), 69, 26, 14, "blue"),
        f.sash(11, 72, 11, 13, "blue", box="coral_gold", curtain="red", who="cat"),
        f.lamp(26, 68), f.step(29, 22),
    ], (59, 94, 5, 2))


# Houses one can enter ------------------------------------------------------------------------------

WING = "....3322\n.3322222\n33222221\n.3322211\n..332211\n...3321."
GEAR = ".3.33.3.\n33333333\n.332233.\n332..222\n332..222\n.322222.\n22222222\n.2.22.2."
DROP = "...3...\n..332..\n..322..\n.33222.\n3322222\n3222221\n.22211."
WHEEL = "...2...\n.33333.\n.3.2.2.\n3322222\n.3.2.2.\n.32222.\n...2..."
HOOK = "..33...\n..22...\n..22...\n3.22..2\n32....2\n322..22\n.22222."


def guild_hall(night: bool) -> np.ndarray:
    """The guild hall: five banners for five guilds, and a clock whose works are on the outside."""
    f = Town(8, 9, night)
    c, w = RAMP["wall_cream"], RAMP[WHITE]
    pillars = f.blank()
    for x in (8, 36, 82, 110):
        pixel.rect(pillars, x, 84, 9, 53, w[2])
        pixel.rect(pillars, x, 84, 3, 53, w[3])
        pixel.rect(pillars, x + 7, 84, 2, 53, w[1])
        pixel.rect(pillars, x - 1, 82, 11, 3, w[3])
        pixel.rect(pillars, x - 1, 137, 11, 4, w[2])
        pixel.rect(pillars, x - 1, 137, 11, 1, w[3])
    layers = [
        f.plaster(6, 44, 116, 100, "wall_cream", 5),
        f.tiles(1, 127, 18, 42, 12),
        f.clapboard(f.gable_wall(64, 14, 41, 29), "wall_cream", shade=2, trim=False),
        f.gable(64, 14, 41, 31, 11),
        f.brass_gear(55, 21, 8, 9, 10), f.brass_gear(75, 23, 7, 8, 4),
    ]
    clock = f.blank()
    pixel.paint(clock, pixel.disc(f.w, f.h, 64, 33, 9), RAMP["brass"][2])
    pixel.paint(clock, pixel.disc(f.w, f.h, 63.4, 32.4, 8.4), RAMP["brass"][3])
    pixel.paint(clock, pixel.disc(f.w, f.h, 64, 33, 7.2), RAMP["amber"][4] if night else w[3])
    for x, y in ((64, 27), (69, 33), (64, 38), (58, 33)):
        pixel.put(clock, x, y, RAMP["wood"][0])
    pixel.paint(clock, f.stroke((63.5, 33), (63.5, 28)) | f.stroke((63.5, 33), (67, 35)), RAMP["wood"][0])
    layers.append(f.layer(clock))
    layers += [f.cornice(4, 44, 120)]
    for x, who, dark in ((14, "", False), (32, "", True), (86, "person", False), (104, "", False)):
        layers.append(f.sash(x, 53, 10, 17, "wall_mint", arch=True, dark=dark, who=who))
    layers += [f.sash(54, 53, 19, 17, "", arch=True), f.cornice(4, 78, 120), f.layer(pillars)]
    # Five banners between the pillars: couriers, cranewrights, dyers, pilots, salvors.
    for x, ramp, icon, ink in ((20, "coral_pink", WING, WHITE), (92, "blue", WHEEL, "brass")):
        layers.append(_banner(f, x, 84, 13, 30, ramp, icon, ink))
    layers.append(_banner(f, 45, 48, 9, 26, "green", GEAR, "brass"))
    layers.append(_banner(f, 74, 48, 9, 26, "plum", DROP, "coral_gold"))
    layers += [
        f.door(49, 96, 47, 30, "red", open=True), _banner(f, 56, 78, 16, 16, "slate", HOOK, "steel"),
        f.sash(21, 119, 11, 13, box="coral_gold"), f.sash(95, 119, 11, 13, box="coral_pink"),
        f.lamp(40, 100), f.lamp(83, 100),
        f.step(45, 38, 5), f.step(49, 30, 2), f.barrel(2, 133), f.barrel(9, 134),
    ]
    return f.done(layers, (122, 141, 6, 3))


def _banner(f: Town, x: int, y: int, w: int, h: int, ramp: str, icon: str, ink: str) -> np.ndarray:
    r, img = RAMP[ramp], f.blank()
    pixel.rect(img, x, y, w, h, r[2])
    pixel.rect(img, x, y, 1, h, r[3])
    pixel.rect(img, x + w - 2, y, 2, h, r[1])
    pixel.rect(img, x, y, w, 1, r[1])
    for k in range(w):  # a swallowtail
        pixel.rect(img, x + k, y + h - 1 - max(0, w // 2 - abs(k - w // 2)) // 2, 1, 9, r[2])
    cut = f.yy >= y + h - max(1, w // 3) + np.abs(f.xx - x - w // 2)
    img[cut & (f.xx >= x) & (f.xx < x + w)] = 0
    pixel.rect(img, x - 1, y - 1, w + 2, 1, RAMP["brass"][2])
    rows = icon.split("\n")
    return f.merge([f.layer(img), f.grid(icon, palette.keys(**{"0123": ink}), x + (w - len(rows[0])) // 2, y + max(2, (h - len(rows)) // 2 - 2), line=False)])


SHAKER = """
...3333...
..322221..
.32020221.
.32222221.
..111111..
..wwwwww..
.wwwwwwwx.
.wwwwwwwx.
.wwSSSwwx.
.wSwwwwwx.
.wwSSwwwx.
.wwwwSwwx.
.wSSSwwwx.
wwwwwwwwxx
"""


def salt_cellar(night: bool) -> np.ndarray:
    """The inn of two brothers. The left half is Salt's, the right half is Lime's, and so are the flowers."""
    f = Town(6, 8, night)
    w = RAMP[WHITE]
    ink = palette.keys(**{"0123": "steel"}) | {"w": w[3], "x": w[1], "S": RAMP["blue"][1]}
    lime = f.blank()
    r = RAMP["olive"]
    pixel.rect(lime, 48, 42, 42, 81, blend(r[3], r[2], 0.15))
    for k, y in ((52, 48), (66, 60), (56, 88), (76, 74), (60, 112)):
        pixel.rect(lime, k, y, 5, 1, blend(r[3], w[3], 0.4))
        pixel.rect(lime, k + 5, y + 7, 4, 1, blend(r[2], r[3], 0.4))
    pixel.rect(lime, 86, 42, 4, 81, blend(r[3], r[2], 0.55))
    pixel.rect(lime, 48, 42, 42, 5, r[2])
    return f.done([
        f.chimney(70, 2, 9, 18),
        f.plaster(6, 42, 84, 86, "wall_white", 5),
        f.layer(lime, line=False),
        f.tiles(1, 95, 8, 40),
        f.sash(14, 50, 11, 18, "blue", arch=True), f.sash(33, 50, 11, 18, "blue", arch=True, who="person"),
        f.sash(54, 50, 11, 18, "leaf", arch=True), f.sash(73, 50, 11, 18, "leaf", arch=True, dark=True),
        f.balcony(9, 60, 38, "blue"), f.balcony(49, 60, 38, "coral_gold"),
        f.cornice(4, 79, 88),
        f.door(door_column(2, 18), 98, 28, 18, "blue", open=True), f.awning(26, 85, 30, 8, "blue"),
        f.board(66, 83, 20, 20, "slate", SHAKER, ink, chains=True),
        f.sash(10, 100, 12, 14, box="blue"), f.sash(70, 108, 12, 12, curtain="olive"),
        f.lamp(26, 101), f.lamp(56, 101), f.step(28, 24), f.pot(1, 118), f.pot(60, 118, "coral_gold"),
    ], (90, 126, 5, 2))


SHIELD_PAW = """
.33333333333.
3bbbbbbbbbbb1
3bb.3.3.3bbb1
3bb.3.3.3bbb1
3b3.....3.bb1
3b3.333.3.bb1
3bb33333bbbb1
3bb33333bbbb1
.3bb333bbbb1.
..3bbbbbbb1..
...3bbbbb1...
....11111....
"""


def armory(night: bool) -> np.ndarray:
    """Brill and Daughter: brick to the first floor, a forge that never goes out, prices in the window."""
    f = Town(5, 7, night)
    b, i, s = RAMP["roof"], RAMP["iron"], RAMP["steel"]
    brick = f.blank()
    pixel.rect(brick, 6, 64, 68, 48, blend(b[2], b[1], 0.35))
    row = f.yy // 4
    area = f.box(6, 64, 68, 48)
    pixel.paint(brick, area & (f.yy % 4 == 3), blend(b[1], b[0], 0.25))
    pixel.paint(brick, area & ((f.xx + row % 2 * 4) % 8 == 0) & (f.yy % 4 < 3), blend(b[1], b[0], 0.25))
    pixel.paint(brick, area & ((f.xx + row % 2 * 4) // 8 * 5 + row * 3 + 2 < 999) & (((f.xx + row % 2 * 4) // 8 * 5 + row * 3) % 7 == 0) & (f.yy % 4 < 3) & ((f.xx + row % 2 * 4) % 8 > 0), b[2])
    window = f.blank()
    pixel.rect(window, 38, 82, 32, 22, RAMP["wood"][3])
    pixel.rect(window, 39, 83, 30, 20, "#33263a" if not night else RAMP["amber"][2])
    if night:
        pixel.rect(window, 41, 84, 26, 8, RAMP["amber"][3])
    ware = [f.limb([(43, 87), (51, 100)], [1.6, 2], "steel"), f.limb([(45, 97), (49, 94)], [1.6, 1.6], "brass"),
            f.cloth([(54, 86), (64, 86), (64, 94), (59, 101), (54, 94)], "steel"), f.grid("33\n32", palette.keys(**{"0123": "brass"}), 58, 90, line=False)]
    bars = f.blank()
    pixel.rect(bars, 53, 83, 1, 20, RAMP["wood"][2])
    pixel.rect(bars, 37, 103, 34, 2, RAMP["wood"][4])
    pixel.rect(bars, 37, 105, 34, 2, RAMP["wood"][1])
    glow = f.blank()
    for k in range(3):
        pixel.rect(glow, 58 + k * 4, 4 - k, 3, 2, RAMP["static"][3])
    return f.done([
        f.chimney(56, 6, 12, 26), glow,
        f.plaster(6, 30, 68, 40, "wall_coral", 5, plinth=0),
        f.tiles(1, 79, 6, 28),
        f.sash(15, 38, 10, 15, "slate"), f.sash(35, 38, 10, 15, "slate", who="person", box="coral_pink"), f.sash(55, 38, 10, 15, "slate", dark=True),
        f.layer(brick), f.cornice(4, 60, 72),
        f.layer(window), *ware, f.layer(bars),
        f.awning(40, 72, 28, 7, "red"),
        f.door(door_column(1, 18), 85, 27, 18, "green", open=True),
        f.board(14, 66, 19, 17, "red", SHIELD_PAW, palette.keys(**{"0123": "brass"}) | {"b": RAMP["blue"][2]}, chains=True),
        f.lamp(33, 88), f.step(13, 22), f.barrel(0, 101),
        f.limb([(76, 111), (74, 88)], [2, 1.6], "wood"), f.cloth([(70, 89), (73, 84), (79, 86), (78, 90)], "steel"),
    ], (73, 110, 6, 2))


def ribbon_shop(night: bool) -> np.ndarray:
    """Odalys's Ribbons. The window is as wide as the shop, because color wants to be seen."""
    f = Town(6, 7, night)
    w, wood = RAMP[WHITE], RAMP["wood"]
    colors = ("coral_pink", "coral_gold", "teal", "bougain", "blue", "leaf", "red", "plum")
    show = f.blank()
    pixel.rect(show, 37, 78, 50, 25, w[3])
    pixel.rect(show, 86, 78, 1, 25, w[1])
    pixel.rect(show, 38, 79, 48, 23, blend(RAMP["wall_rose"][0], RAMP["wall_rose"][1], 0.25) if not night else RAMP["amber"][2])
    if night:
        pixel.rect(show, 41, 80, 40, 9, RAMP["amber"][3])
    for i in range(9):  # ribbons on a rail, and rolls of them on the shelf below
        r = RAMP[colors[i % 8]]
        x = 41 + i * 5
        n = 9 + i * 5 % 4
        pixel.rect(show, x, 81, 3, n, r[2])
        pixel.rect(show, x, 81, 1, n, r[3])
        pixel.put(show, x + (i % 2) * 2, 81 + n, r[2])
        q = RAMP[colors[(i * 3 + 1) % 8]]
        pixel.rect(show, x - 1, 97, 4, 4, q[2])
        pixel.rect(show, x - 1, 97, 4, 1, q[3])
        pixel.rect(show, x + 2, 98, 1, 3, q[1])
    pixel.rect(show, 38, 80, 48, 1, RAMP["brass"][3])
    pixel.rect(show, 38, 101, 48, 1, wood[3])
    for x in (54, 70):
        pixel.rect(show, x, 79, 1, 23, w[2])
    pixel.rect(show, 36, 103, 52, 1, w[3])
    pixel.rect(show, 36, 104, 52, 2, w[1])
    over = []
    for i, x in enumerate(range(8, 34, 4)):  # ribbons over the door, blowing a little
        r = RAMP[colors[(i * 3) % 8]]
        n = (11, 7, 5, 4, 5, 7, 11)[i % 7]
        strip = f.blank()
        for k in range(n):
            pixel.rect(strip, x + (k // 3 + i) % 2, 74 + k, 2, 1, r[3] if k % 5 < 2 else r[2])
        over.append(f.layer(strip))
    roll = "..3333..\n.322221.\n32133221\n32322121\n32321121\n32222221\n.211111.\n....222.\n.....332\n......32"
    return f.done([
        f.plaster(6, 32, 84, 80, "wall_rose", 5),
        f.quoins(6, 34, 34), f.quoins(90, 34, 34, True),
        f.tiles(1, 95, 6, 30),
        f.sash(15, 39, 11, 16, "wall_mint", box="coral_gold"), f.sash(42, 39, 11, 16, "wall_mint"), f.sash(69, 39, 11, 16, "wall_mint", box="coral_pink", who="person"),
        f.washing(27, 38, 42, 39, "r", 2), f.washing(54, 38, 69, 38, "bg", 2),
        f.cornice(4, 63, 88), f.layer(show),
        f.awning(38, 67, 48, 8, "bougain", wide=4),
        f.door(door_column(1, 18), 84, 27, 18, "wall_mint", open=True), *over,
        f.board(27, 66, 14, 15, "wall_cream", roll, palette.keys(**{"0123": "coral_pink"}), chains=True),
        f.step(13, 22), f.pot(1, 102), f.pot(87, 102, "coral_gold"),
    ], (90, 110, 5, 2))


def ferry_office(night: bool) -> np.ndarray:
    """The ferry office: a hatch, a clock that is right, and a list of ferries that are not here."""
    f = Town(5, 6, night)
    w, wood, r = RAMP[WHITE], RAMP["wood"], RAMP["blue"]
    clock = f.blank()
    pixel.paint(clock, pixel.disc(f.w, f.h, 40, 21, 7), RAMP["brass"][2])
    pixel.paint(clock, pixel.disc(f.w, f.h, 40, 21, 5.6), RAMP["amber"][4] if night else w[3])
    pixel.paint(clock, f.stroke((39.5, 21), (39.5, 17)) | f.stroke((39.5, 21), (42, 21)), wood[0])
    hatch = f.blank()
    pixel.rect(hatch, 10, 58, 26, 20, wood[3])
    pixel.rect(hatch, 12, 60, 22, 17, "#33263a" if not night else RAMP["amber"][3])
    pixel.rect(hatch, 22, 60, 1, 12, wood[2])
    for x in range(14, 33, 4):
        pixel.rect(hatch, x, 61, 2, 4, RAMP["canvas"][3])
    pixel.rect(hatch, 9, 77, 28, 1, wood[4])
    pixel.rect(hatch, 9, 78, 28, 2, wood[2])
    pixel.rect(hatch, 26, 74, 4, 3, RAMP["brass"][2])
    pixel.put(hatch, 28, 73, RAMP["brass"][3])
    list_ = f.blank()
    pixel.rect(list_, 57, 56, 17, 24, wood[2])
    pixel.rect(list_, 58, 57, 15, 22, RAMP["hair_black"][1])
    for k in range(6):
        pixel.rect(list_, 60, 59 + k * 3, 6, 1, RAMP["cream"][3])
        pixel.rect(list_, 68, 59 + k * 3, 3, 1, RAMP["coral_pink"][2] if k in (1, 4) else RAMP["cream"][2])
    ring = f.blank()
    far = steady.hypot(f.xx + 0.5 - 47, f.yy + 0.5 - 48)
    pixel.paint(ring, (far < 5.6) & (far > 2.6), w[3])
    pixel.paint(ring, (far < 5.6) & (far > 2.6) & (np.abs(f.xx - 46.5) < 1.6), RAMP["red"][2])
    pixel.paint(ring, (far < 5.6) & (far > 2.6) & (np.abs(f.yy - 47.5) < 1.6), RAMP["red"][2])
    return f.done([
        f.clapboard([(5, 38), (75, 38), (75, 92), (5, 92)], "wall_white", shade=6),
        f.clapboard(f.gable_wall(40, 7, 38, 27), "wall_white", shade=2, trim=False),
        f.slope([(8, 16), (72, 16), (79, 40), (1, 40)], RAMP["blue"]),
        f.clapboard(f.gable_wall(40, 7, 37, 26), "wall_white", shade=2, trim=False),
        f.gable(40, 6, 36, 28, 9, RAMP["blue"], RAMP["blue"]),
        f.layer(clock),
        f.layer(hatch), f.awning(12, 47, 22, 7, "blue", 3, 4),
        f.layer(ring), f.layer(list_),
        f.door(41, 68, 25, 13, "blue", arch=False),
        f.stilts(4, 76, 91, [6, 24, 42, 70], "timber"), f.lamp(67, 45),
    ], (75, 94, 5, 2))


def warehouse(night: bool) -> np.ndarray:
    """A brick store with a beam under its gable to lift things through the upper door."""
    f = Town(6, 8, night)
    b, t = RAMP["roof"], RAMP["timber"]
    dull = [b[0], blend(b[1], b[0], 0.3), blend(b[2], b[1], 0.55), blend(b[2], b[3], 0.25)]
    wall = f.blank()
    area = pixel.poly(f.w, f.h, [(48, 4), (90, 37), (90, 128), (6, 128), (6, 37)])
    row = f.yy // 4
    at = f.xx + row % 2 * 4
    pixel.paint(wall, area, dull[2])
    pixel.paint(wall, area & ((at // 8 * 5 + row * 3) % 9 == 0), blend(b[2], b[1], 0.25))
    pixel.paint(wall, area & ((at // 8 * 5 + row * 3) % 11 == 4), dull[1])
    pixel.paint(wall, area & (f.yy % 4 == 3), blend(dull[2], b[0], 0.35))
    pixel.paint(wall, area & (at % 8 == 0) & (f.yy % 4 < 3), blend(dull[2], b[0], 0.35))
    beam = f.blank()
    pixel.rect(beam, 45, 26, 6, 5, t[2])
    pixel.rect(beam, 45, 26, 6, 1, t[4])
    rope = f.blank()
    pixel.rect(rope, 47, 31, 1, 16, RAMP["canvas"][3])
    pixel.rect(rope, 46, 46, 3, 2, RAMP["iron"][2])
    doors = f.blank()
    for x, y, w, h in ((36, 48, 24, 24), (28, 90, 40, 37)):
        pixel.rect(doors, x - 2, y - 2, w + 4, h + 2, RAMP["terrace"][3])
        pixel.rect(doors, x, y, w, h, RAMP["wall_mint"][1])
        for k in range(x, x + w, 4):
            pixel.rect(doors, k, y, 1, h, RAMP["wall_mint"][2])
            pixel.rect(doors, k + 3, y, 1, h, RAMP["wall_mint"][0])
        pixel.rect(doors, x + w // 2 - 1, y, 2, h, RAMP["wall_mint"][0])
        for k in (y + 3, y + h - 6):
            pixel.rect(doors, x, k, w, 3, RAMP["iron"][1])
            pixel.rect(doors, x, k, w, 1, RAMP["iron"][2])
    return f.done([
        f.layer(wall), f.gable(48, 4, 40, 46, 12), f.layer(beam),
        f.sash(14, 56, 11, 13, dark=True), f.sash(71, 56, 11, 13),
        f.layer(doors), f.layer(rope, line=False),
        f.cornice(5, 78, 86, "terrace", teeth=False),
        f.board(12, 98, 12, 12, "wall_cream", "..3..\n.333.\n..3..\n3.3.3\n.333.", {"3": RAMP["blue"][1]}),
        f.lamp(74, 88), f.step(26, 44, 2), f.barrel(78, 116),
    ], (90, 126, 5, 2))


# The bell tower ------------------------------------------------------------------------------------

def bell_tower(night: bool) -> np.ndarray:
    """White, taller than anything, with a tiled dome. The bells hang dumb until the Undertow turns again."""
    f = Town(6, 15, night)
    w, t = RAMP[WHITE], RAMP["terrace"]

    def shaft(x: int, y: int, wide: int, h: int) -> np.ndarray:
        img = f.blank()
        pixel.rect(img, x, y, wide, h, w[3])
        pixel.rect(img, x + wide * 5 // 8, y, wide - wide * 5 // 8, h, blend(w[3], w[2], 0.6))
        pixel.rect(img, x + wide - 8, y, 8, h, w[2])
        pixel.rect(img, x + wide - 3, y, 3, h, blend(w[2], w[1], 0.5))
        for k in range(y + 5, y + h - 4, 9):
            pixel.rect(img, x + 4 + (k * 7) % (wide - 18), k, 6, 1, blend(w[3], w[2], 0.8))
            pixel.rect(img, x + 4 + (k * 13) % (wide - 14), k + 4, 4, 1, w[2])
        return f.layer(img)

    dome = f.blank()
    round_ = pixel.shape(f.w, f.h, lambda d, s: d.pieslice([26 * s, 12 * s, 70 * s, 60 * s], 180, 360, fill=255))
    r = RAMP["roof"]
    pixel.paint(dome, round_, r[2])
    bend = np.degrees(steady.arcsin(np.clip((f.xx + 0.5 - 48) / (22 * np.sqrt(np.clip(1 - ((36 - f.yy) / 24.0) ** 2, 0.02, 1))), -1, 1)))
    rib = np.floor((bend + 90) / 20)
    pixel.paint(dome, round_ & (bend < -14), blend(r[2], r[3], 0.5))
    pixel.paint(dome, round_ & (bend > 34), blend(r[2], r[1], 0.55))
    pixel.paint(dome, round_ & ((f.yy + rib * 2) % 5 == 1), r[1])
    pixel.paint(dome, round_ & ((f.yy + rib * 2) % 5 == 2) & (bend < 20), r[3])
    pixel.paint(dome, round_ & (rib != np.floor((np.roll(bend, 1, axis=1) + 90) / 20)), r[1])
    pixel.paint(dome, round_ & ~pixel.shift(round_, 1, 1), r[3])
    belfry = f.blank()
    pixel.rect(belfry, 26, 40, 44, 30, w[3])
    pixel.rect(belfry, 58, 40, 12, 30, w[2])
    for cx in (37, 59):
        arch = ((np.abs(f.xx + 0.5 - cx) < 7) & (f.yy >= 51) & (f.yy < 68)) | (steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - 51) < 7) & (f.yy < 51)
        pixel.paint(belfry, arch, RAMP["dusk"][0] if not night else RAMP["amber"][1])
        pixel.paint(belfry, arch & (f.xx < cx - 5), RAMP["hair_black"][0])
    bells = [f.grid("...33...\n..3322..\n.332221.\n.332221.\n.332221.\n33222211\n22222111\n...11...", palette.keys(**{"0123": "brass"}), x, 50) for x in (33, 55)]
    base = f.blank()
    pixel.rect(base, 12, 176, 72, 1, w[3])
    pixel.rect(base, 12, 177, 72, 2, w[2])
    pixel.rect(base, 13, 179, 70, 1, w[1])
    foot = f.blank()
    pixel.rect(foot, 11, 226, 74, 14, t[2])
    for y in (226, 231, 236):
        pixel.rect(foot, 11, y, 74, 1, t[4])
        pixel.rect(foot, 11, y + 4 if y < 236 else 239, 74, 1, t[1])
        for x in range(14 + y % 2 * 5, 84, 12):
            pixel.rect(foot, x, y + 1, 1, 3, t[1])
    dial = f.blank()
    pixel.paint(dial, pixel.disc(f.w, f.h, 48, 98, 14), RAMP["brass"][1])
    pixel.paint(dial, pixel.disc(f.w, f.h, 47.5, 97.5, 13.2), RAMP["brass"][3])
    pixel.paint(dial, pixel.disc(f.w, f.h, 48, 98, 11.6), RAMP["amber"][4] if night else w[3])
    pixel.paint(dial, pixel.disc(f.w, f.h, 48, 98, 11.6) & (f.yy - f.xx > 56), RAMP["amber"][3] if night else w[2])
    for k in range(12):
        a = np.radians(k * 30)
        pixel.rect(dial, int(48 + 9.4 * steady.cos(a)), int(98 + 9.4 * steady.sin(a)), 1 + (k % 3 == 0), 1 + (k % 3 == 0), RAMP["blue"][1])
    pixel.paint(dial, f.stroke((47.5, 98), (47.5, 90)) | f.stroke((48.5, 98), (48.5, 90)) | f.stroke((48, 98), (54, 101)), RAMP["wood"][0])
    pole = f.blank()
    pixel.rect(pole, 47, 2, 2, 12, RAMP["brass"][2])
    pixel.rect(pole, 47, 2, 1, 12, RAMP["brass"][3])
    parrot = f.grid("..33...\n.3322..\n.32022.\n4322222\n.332222\n..32222\n...2221\n....21.\n....1..", palette.keys(**{"01234": "brass"}), 44, 2)
    layers = [f.layer(pole), f.layer(dome), f.layer(belfry), *bells, f.cornice(22, 68, 52), f.cornice(24, 38, 48),
              shaft(24, 73, 48, 105), f.quoins(24, 74, 100), f.quoins(72, 74, 100, True), f.layer(dial), parrot]
    for y in (120, 148):
        layers.append(f.sash(42, y, 12, 18, "wall_mint", arch=True, dark=y == 148))
    layers += [shaft(15, 180, 66, 60), f.layer(base), f.quoins(15, 182, 45), f.quoins(81, 182, 45, True),
               f.sash(23, 192, 9, 14, "wall_mint"), f.sash(64, 192, 9, 14, "wall_mint", who="person"),
               f.layer(foot), f.door(35, 204, 34, 26, "wall_mint", frame="terrace", open=True), f.step(31, 34, 3),
               f.lamp(26, 212), f.lamp(64, 212),
               f.creeper([(17, 222, 5), (15, 212, 4), (18, 230, 6), (24, 233, 4)], seed=1)]
    return f.done(layers, (84, 237, 8, 3))


HOMES = {"house_coral": house_coral, "house_cream": house_cream, "house_mint": house_mint, "house_tall": house_tall,
         "house_arcade": house_arcade, "house_white": house_blue_door}
PUBLIC = {"guild_hall": guild_hall, "salt_cellar": salt_cellar, "armory": armory, "ribbon_shop": ribbon_shop,
          "ferry_office": ferry_office, "warehouse": warehouse, "bell_tower": bell_tower}
