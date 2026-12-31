"""The houses of Kingsreach. Nobody here has painted a house in a new color for a hundred years, but no two have
the same balcony.

A door one can enter stands open and lies in the column of the map's exit. Other doors are shut.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from houses import RAMP, blend
from kingsreach_kit import BRASS, BRASS_INK, CROSSED, INSIDE, IRON, LEAF, PROOF, STONE, TRIM, Stone

WOOD = RAMP["wood"]


# Homes ---------------------------------------------------------------------------------------------

def house_arcade() -> np.ndarray:
    """Three arches in the shade, a long balcony, and more flowers than one family can water."""
    f = Stone(7, 7)
    things = f.blank()  # what stands under the arches
    pixel.rect(things, 14, 96, 12, 2, WOOD[3])
    pixel.rect(things, 15, 98, 2, 8, WOOD[1])
    pixel.rect(things, 23, 98, 2, 8, WOOD[1])
    pixel.rect(things, 17, 92, 4, 4, RAMP["royal_blue"][3])
    return f.done([
        f.chimney_pot(20, 4, 16),
        f.ashlar(5, 30, 102, 81, seed=2),
        f.corners(5, 34, 35), f.corners(107, 34, 35, True),
        f.roof(1, 111, 8, 28, 9),
        f.window_(15, 39, 10, 18), f.window_(33, 39, 10, 18, who="person"), f.window_(69, 39, 10, 18, curtain="cream"), f.window_(87, 39, 10, 18),
        f.gate(51, 38, 11, 24, "royal_cloth"),
        f.stone_balcony(28, 54, 56),
        f.arches(5, 78, 34, 33, 3), f.layer(things),
        f.gate(49, 88, 14, 23, "sea_shutter"), f.window_(82, 90, 11, 13, "", curtain="cream"),
        f.stain([(26, 62, 9), (92, 60, 12)]),
        f.bloom([(9, 60, 6), (6, 68, 6), (12, 69, 5), (20, 71, 5), (8, 77, 5), (5, 86, 4), (7, 94, 3)], 3),
        f.bloom([(33, 53, 4), (39, 55, 4), (77, 53, 4), (81, 57, 4), (72, 55, 3)], 5),
        f.pot(40, 102), f.pot(66, 102, "coral_gold"),
    ], (106, 110, 6, 2))


def house_bloom() -> np.ndarray:
    """Sun-bleached plaster. The bougainvillea was here before the house, and it will be here after it."""
    f = Stone(5, 7)
    return f.done([
        f.painted(6, 32, 68, 79, "sun_plaster"),
        f.corners(74, 38, 66, True),
        f.roof(1, 79, 10, 30, 8, (52, 16)),
        f.window_(38, 41, 11, 18, "sea_shutter", who="cat"), f.window_(58, 41, 10, 18, "sea_shutter"),
        f.balcony(35, 52, 36, "coral_gold"),
        f.gate(49, 84, 14, 27, "sea_shutter"),
        f.window_(29, 86, 10, 14, "sea_shutter"),
        f.stain([(66, 68, 12)], "sun_plaster"),
        f.limb([(9, 110), (12, 92), (8, 74), (13, 58), (10, 44)], [4, 3.6, 3, 2.6, 2], "leather"),
        f.bloom([(10, 34, 8), (20, 30, 8), (31, 33, 7), (8, 44, 8), (18, 42, 7), (28, 40, 5), (7, 55, 7), (16, 53, 6), (12, 64, 7), (8, 74, 6), (19, 66, 5), (13, 83, 5), (24, 74, 4)], 1),
        f.step(46, 20), f.pot(66, 102), f.pot(20, 102, "coral_gold"),
    ], (74, 110, 5, 2))


def house_tower() -> np.ndarray:
    """A family that once watched for ships still lives in the tower it built for that."""
    f = Stone(4, 8)
    return f.done([
        f.ashlar(9, 26, 46, 101, seed=5),
        f.ashlar(7, 18, 50, 24, shade=3, plinth=0, seed=1),
        f.slope([(31, 3), (33, 3), (62, 19), (2, 19)], PROOF, ridge=False), f.finial(32, 6),
        f.band(6, 20, 52), f.loggia(12, 23, 40, 20, 3), f.band(7, 43, 50),
        f.window_(27, 51, 11, 18, "royal_cloth", who="person"), f.stone_balcony(20, 63, 25),
        f.band(8, 80, 48, False),
        f.window_(16, 90, 10, 14, "royal_cloth", box="bougainvillea"),
        f.gate(35, 99, 14, 28, "royal_cloth"),
        f.stain([(13, 47, 14), (49, 47, 20)]),
        f.bloom([(54, 80, 5), (57, 88, 5), (52, 74, 4), (56, 97, 4)], 8),
        f.step(32, 20), f.pot(52, 118, "coral_gold"),
    ], (55, 126, 5, 2))


def house_loggia() -> np.ndarray:
    """The whole top floor is an open gallery. From spring to autumn the family sleeps there."""
    f = Stone(6, 7)
    bed = f.blank()
    for x, ramp in ((20, "coral_pink"), (44, "royal_blue"), (68, "coral_gold")):
        r = RAMP[ramp]
        pixel.rect(bed, x, 44, 9, 6, r[2])
        pixel.rect(bed, x, 44, 9, 1, r[3])
        pixel.rect(bed, x + 7, 45, 2, 5, r[1])
    return f.done([
        f.ashlar(6, 32, 84, 79, "shell_plaster", seed=3),
        f.roof(1, 95, 8, 28, 9), f.chimney_pot(70, 2, 16),
        f.loggia(10, 33, 76, 25, 4), f.layer(bed),
        f.band(5, 58, 86),
        f.window_(15, 66, 10, 15, "sea_shutter", box="bougainvillea"), f.window_(72, 66, 10, 15, "sea_shutter", box="bougainvillea"),
        f.window_(43, 66, 10, 15, "sea_shutter", curtain="cream"),
        f.gate(41, 87, 14, 24, "sea_shutter"),
        f.window_(14, 91, 10, 13, "", curtain="red"), f.window_(72, 91, 10, 13, ""),
        f.shade_cloth(12, 84, 14, 5), f.shade_cloth(70, 84, 14, 5),
        f.bloom([(88, 40, 5), (91, 48, 5), (88, 56, 5), (92, 63, 4)], 6),
        f.step(38, 20), f.pot(31, 102), f.pot(58, 102),
    ], (90, 110, 5, 2))


def house_shell() -> np.ndarray:
    """A low house with a flat roof. Under the pergola up there somebody practises the tuba, badly."""
    f = Stone(5, 6)
    pergola = f.blank()
    for x in (12, 38, 64):
        pixel.rect(pergola, x, 9, 3, 24, WOOD[2])
        pixel.rect(pergola, x, 9, 1, 24, WOOD[3])
    pixel.rect(pergola, 7, 8, 66, 3, WOOD[2])
    pixel.rect(pergola, 7, 8, 66, 1, WOOD[4])
    for x in range(9, 72, 6):
        pixel.rect(pergola, x, 5, 2, 4, WOOD[1])
        pixel.put(pergola, x, 5, WOOD[3])
    tuba = f.grid("...333333\n....3221.\n.....21..\n3....21..\n23333213.\n.3....23.\n.3.333.2.\n.3.3.3.2.\n.23...22.\n..22222..", BRASS_INK, 46, 21)
    return f.done([
        f.layer(pergola), tuba,
        f.bloom([(12, 9, 6), (22, 7, 6), (32, 9, 5), (52, 7, 6), (62, 9, 6), (70, 12, 5), (10, 18, 4), (71, 21, 4)], 4),
        f.painted(6, 36, 68, 59, "shell_plaster", 3),
        f.balusters(4, 29, 72),
        f.corners(6, 42, 46), f.corners(74, 42, 46, True),
        f.window_(16, 47, 11, 17, "royal_cloth", box="coral_gold"), f.window_(53, 47, 11, 17, "royal_cloth", curtain="cream"),
        f.gate(33, 67, 14, 28, "royal_cloth"),
        f.window_(15, 73, 11, 13, "", who="cat"), f.window_(55, 73, 11, 13, ""),
        f.stain([(44, 38, 14)], "shell_plaster"),
        f.step(30, 20), f.pot(24, 86), f.pot(49, 86, "coral_gold"),
    ], (74, 94, 5, 2))


def house_stair() -> np.ndarray:
    """The front door is on the first floor, up a stair, because the ground floor belongs to a donkey."""
    f = Stone(6, 7)
    steps = f.blank()
    w = RAMP["honey_wall"]
    for k in range(10):  # an outside stair that climbs from the left to the door
        x, y = 8 + k * 4, 107 - k * 4
        pixel.rect(steps, x, y, 52 - k * 4, 4, w[2])
        pixel.rect(steps, x, y, 5, 1, w[4])
        pixel.rect(steps, x, y + 1, 1, 3, w[1])
    pixel.rect(steps, 48, 67, 24, 4, w[2])
    pixel.rect(steps, 48, 67, 24, 1, w[4])
    pixel.rect(steps, 48, 70, 24, 1, w[1])
    rail = f.blank()
    pixel.paint(rail, f.stroke((8, 98), (48, 58)) | f.stroke((48, 58), (71, 58)), IRON[2])
    for k in range(0, 41, 5):
        pixel.rect(rail, 8 + k, 98 - k, 1, 10, IRON[1])
    for x in range(51, 72, 5):
        pixel.rect(rail, x, 58, 1, 9, IRON[1])
    stable = f.gate(60, 80, 24, 31, "leather")
    donkey = f.grid("..33.....33.\n..32.....32.\n..322...322.\n...3222223..\n...2222222..\n...2k222k2..\n...2222222..\n....22222...\n....wwwww...\n...wwkwkww..\n...wwwwwww..", {"3": RAMP["iron"][3], "2": RAMP["iron"][2], "k": RAMP["iron"][0], "w": RAMP["cream"][3]}, 66, 88)
    half = f.blank()  # the lower half of the stable door is shut
    pixel.rect(half, 60, 98, 24, 13, WOOD[2])
    for x in range(63, 84, 4):
        pixel.rect(half, x, 98, 1, 13, WOOD[1])
    pixel.rect(half, 60, 98, 24, 1, WOOD[4])
    pixel.rect(half, 60, 104, 24, 1, IRON[1])
    dark = f.blank()
    pixel.paint(dark, f.arch_mask(60, 80, 24, 31), INSIDE)
    return f.done([
        f.ashlar(6, 32, 84, 79, seed=7),
        f.roof(1, 95, 10, 30, 9, (22, 17)),
        f.corners(6, 36, 60), f.corners(90, 36, 60, True),
        f.window_(17, 41, 10, 17, "royal_cloth", box="bougainvillea"), f.window_(38, 38, 9, 13, "royal_cloth"),
        f.gate(53, 41, 13, 26, "royal_cloth"), f.window_(75, 41, 10, 17, "royal_cloth", who="person"),
        stable, f.layer(dark, line=False), donkey, f.layer(half),
        f.layer(steps), f.layer(rail, line=False),
        f.bloom([(10, 62, 5), (13, 70, 5), (9, 78, 5), (12, 86, 4), (18, 66, 4)], 9),
        f.pot(20, 77, "coral_gold"), f.pot(86, 102), f.pot(43, 57, "coral_pink"),
    ], (90, 110, 5, 2))


# Shops ---------------------------------------------------------------------------------------------

def chandlery() -> np.ndarray:
    """Marl and Sons, for everything a ship can lose: rope, lamps, buckets, and a parrot that is not for sale."""
    f = Stone(6, 7)
    shop = f.blank()
    pixel.rect(shop, 10, 78, 45, 25, WOOD[2])
    pixel.rect(shop, 12, 80, 41, 21, "#33263a")
    pixel.rect(shop, 9, 101, 47, 2, WOOD[4])
    pixel.rect(shop, 9, 103, 47, 8, WOOD[2])
    for x in range(12, 56, 6):
        pixel.rect(shop, x, 104, 1, 7, WOOD[1])
    c, s, b = RAMP["canvas"], RAMP["steel"], BRASS
    goods = f.blank()
    for x in (16, 28):  # coils of rope on pegs
        pixel.paint(goods, pixel.disc(f.w, f.h, x, 88, 5.4) & ~pixel.disc(f.w, f.h, x, 88, 2.4), c[2])
        pixel.paint(goods, pixel.disc(f.w, f.h, x, 88, 5.4) & ~pixel.disc(f.w, f.h, x - 1, 87, 4.8), c[1])
        pixel.rect(goods, x, 81, 1, 3, c[3])
    pixel.grid(goods, 35, 82, "..b..\n.bBb.\n.yYy.\n.yYy.\n.bBb.\nbbbbb", {"b": b[1], "B": b[3], "y": RAMP["amber"][2], "Y": RAMP["amber"][3]})
    pixel.grid(goods, 44, 82, "..g..\n.grr.\n.krg.\n.rgg.\n.rgb.\n..gb.\n..b..\nyyyyy", {"g": RAMP["green"][3], "r": RAMP["red"][2], "k": "#2b2233", "b": RAMP["blue"][2], "y": WOOD[3]})
    pixel.rect(goods, 14, 97, 7, 4, s[1])
    pixel.rect(goods, 14, 97, 2, 4, s[3])
    pixel.rect(goods, 24, 97, 7, 4, s[1])
    pixel.rect(goods, 24, 97, 2, 4, s[3])
    pixel.rect(goods, 34, 98, 8, 3, RAMP["sailcloth"][2])
    pixel.rect(goods, 34, 98, 8, 1, RAMP["sailcloth"][3])
    wheel = f.grid("....3....\n.3..3..3.\n..32322..\n..3...2..\n3332.2222\n..3...2..\n..22222..\n.2..2..2.\n....2....", BRASS_INK, 73, 58)
    return f.done([
        f.ashlar(6, 32, 84, 79, seed=4),
        f.roof(1, 95, 8, 28, 9, (60, 14)), f.chimney_pot(12, 2, 16),
        f.window_(17, 39, 10, 17, "sea_shutter"), f.window_(43, 39, 10, 17, "sea_shutter", who="cat"), f.window_(69, 39, 10, 17, "sea_shutter", dark=True),
        f.band(5, 62, 86),
        f.board(66, 56, 24, 14, "royal_cloth"), wheel,
        f.layer(shop), f.layer(goods, line=False), f.shade_cloth(11, 69, 43, 7),
        f.gate(65, 84, 14, 27, "sea_shutter"),
        f.stain([(34, 58, 6)]),
        f.barrel(82, 100), f.step(62, 20),
        f.limb([(58, 109), (58, 82)], [2.4, 2.4], "wood"), f.net([(56, 80), (62, 80), (63, 100), (57, 102)], [(57, 86), (60, 94)]),
    ], (90, 110, 6, 2))


def crossed_anchors() -> np.ndarray:
    """The inn of Dame Orla. The sign is older than the house, the smell of eggs is from this morning."""
    f = Stone(8, 7)
    sign = f.blank()
    pixel.rect(sign, 8, 62, 27, 2, IRON[1])
    pixel.rect(sign, 8, 62, 27, 1, IRON[2])
    for x in (13, 30):
        pixel.rect(sign, x, 64, 1, 4, IRON[2])
    return f.done([
        f.chimney_pot(98, 2, 18), f.chimney_pot(18, 6, 14),
        f.ashlar(5, 32, 118, 79, seed=6),
        f.roof(1, 127, 8, 28, 10),
        f.window_(17, 37, 10, 16, "royal_cloth", box="coral_gold"), f.window_(39, 37, 10, 16, "royal_cloth", who="person"),
        f.window_(80, 37, 10, 16, "royal_cloth", curtain="cream"), f.window_(102, 37, 10, 16, "royal_cloth", box="coral_gold"),
        f.gate(58, 36, 12, 23, "royal_cloth"), f.stone_balcony(52, 50, 24),
        f.band(4, 70, 120),
        f.arches(73, 82, 25, 29, 2),
        f.window_(80, 90, 10, 13, "", curtain="red"), f.window_(105, 90, 10, 13, "", curtain="red"),
        f.gate(54, 79, 20, 32, "leather", open=True), f.shade_cloth(51, 71, 26, 6),
        f.window_(37, 86, 11, 15, "royal_cloth"),
        f.layer(sign), f.board(9, 67, 27, 20, "royal_cloth", CROSSED, BRASS_INK),
        f.bloom([(5, 38, 5), (4, 47, 5), (7, 55, 4), (3, 62, 3)], 2), f.bloom([(120, 62, 5), (123, 71, 5), (118, 70, 5), (122, 80, 4), (112, 67, 4)], 11),
        f.barrel(8, 101), f.barrel(18, 101), f.pot(78, 102), f.step(50, 28, 3),
    ], (122, 110, 5, 2))


HAMMER = """
.333333.
33333222
33222222
.2222221
...ww...
...ww...
...ww...
...ww...
...wx...
...wx...
"""


def outfitters() -> np.ndarray:
    """Royal Outfitters. The cuirass in the window has been polished so often that it is a size smaller."""
    f = Stone(7, 7)
    s, c = RAMP["steel"], RAMP["royal_cloth"]
    window = f.blank()
    pixel.rect(window, 57, 81, 42, 26, TRIM[3])
    pixel.rect(window, 97, 81, 2, 26, TRIM[1])
    pixel.rect(window, 59, 83, 38, 22, "#33304a")
    pixel.rect(window, 59, 101, 38, 4, c[2])
    pixel.rect(window, 59, 101, 38, 1, c[3])
    pixel.rect(window, 56, 107, 44, 4, TRIM[2])
    pixel.rect(window, 56, 107, 44, 1, TRIM[3])
    ware = [f.grid(".33..33.\n33333332\n32222221\n32322121\n.322221.\n.322121.\n.333221.\n..2222..", {"1": s[1], "2": s[2], "3": s[3]}, 62, 89),
            f.limb([(82, 86), (76, 102)], [2, 2.4], "steel"), f.limb([(75, 97), (81, 99)], [2, 2], "crown_brass"),
            f.grid(".222.\n23332\n23.32\n23332\n.222.\n..2..", BRASS_INK, 87, 93)]
    return f.done([
        f.chimney_pot(84, 2, 18),
        f.ashlar(5, 32, 102, 79, seed=9),
        f.corners(5, 36, 30), f.corners(107, 36, 30, True),
        f.roof(1, 111, 8, 28, 10),
        f.window_(16, 38, 11, 18, "royal_cloth", curtain="cream"), f.window_(85, 38, 11, 18, "royal_cloth", curtain="cream"),
        f.loggia(38, 36, 36, 24, 3),
        f.band(4, 66, 104),
        f.banner(12, 73, 13, 32),
        f.gate(33, 80, 16, 31, "royal_cloth", open=True),
        f.layer(window), *ware, f.shade_cloth(58, 72, 40, 7),
        f.board(29, 60, 24, 17, "trim_stone", HAMMER, {"1": IRON[1], "2": IRON[2], "3": IRON[3], "w": WOOD[2], "x": WOOD[1]}),
        f.stain([(77, 62, 8)]),
        f.pot(51, 102), f.step(30, 22, 3),
        f.bloom([(107, 70, 5), (109, 79, 5), (106, 86, 4), (109, 93, 3)], 13),
    ], (106, 110, 5, 2))


# A roof somebody light can get to --------------------------------------------------------------------

def roof_deck() -> np.ndarray:
    """A flat roof of red tiles behind a low stone rim, six by two tiles, somebody's favorite place."""
    f = Stone(6, 2)
    img, r = f.blank(), PROOF
    base, seam = blend(r[2], RAMP["sun_plaster"][2], 0.4), blend(r[2], r[1], 0.4)
    pixel.rect(img, 0, 0, f.w, f.h, base)
    for y in range(0, 32, 8):
        pixel.rect(img, 0, y + 7, f.w, 1, seam)
        for x in range(y // 8 % 2 * 4, f.w, 8):
            pixel.rect(img, x + 7, y, 1, 8, seam)
            if (x * 3 + y * 5) % 11 == 0:
                pixel.rect(img, x, y, 7, 7, blend(base, r[3], 0.5))
    for x, tones in ((0, (TRIM[0], TRIM[3], TRIM[2], TRIM[1])), (f.w - 4, (TRIM[1], TRIM[3], TRIM[2], TRIM[0]))):
        for k, tone in enumerate(tones):
            pixel.rect(img, x + k, 0, 1, f.h, tone)
    for y, tone in enumerate((TRIM[0], TRIM[3], TRIM[2], TRIM[1])):
        pixel.rect(img, 1, y, f.w - 2, 1, tone)
    return img


def roof_front() -> np.ndarray:
    """The house under that roof, three tiles high."""
    f = Stone(6, 4)
    rim = f.blank()
    for y, tone in enumerate((TRIM[0], TRIM[3], TRIM[3], TRIM[3], TRIM[2], TRIM[1])):
        pixel.rect(rim, 0, y, f.w, 1, tone)
    for x in range(7, f.w - 4, 8):
        pixel.rect(rim, x, 2, 1, 2, TRIM[1])
    return f.done([
        f.painted(1, 3, f.w - 2, 60, "sun_plaster", 8), f.layer(rim),
        f.window_(12, 14, 11, 16, "sea_shutter", box="bougainvillea"), f.window_(72, 14, 11, 16, "sea_shutter", curtain="cream"),
        f.gate(41, 33, 14, 30, "sea_shutter"), f.shade_cloth(38, 25, 20, 5),
        f.stain([(60, 12, 14)], "sun_plaster"),
        f.bloom([(90, 8, 5), (93, 17, 4), (89, 24, 3), (84, 6, 4)], 5),
        f.step(38, 20), f.pot(28, 54, "coral_gold"), f.pot(64, 54),
    ])


HOMES = {"house_arcade": house_arcade, "house_bloom": house_bloom, "house_tower": house_tower, "house_loggia": house_loggia, "house_shell": house_shell, "house_stair": house_stair,
         "chandlery": chandlery, "crossed_anchors": crossed_anchors, "outfitters": outfitters, "roof_deck": roof_deck, "roof_front": roof_front}
