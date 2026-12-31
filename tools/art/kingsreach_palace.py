"""The great buildings of Kingsreach: the palace, the museum, the harbor gate, and the gallery around the garden.

The palace is wide and noble and a little faded: two tiles are missing, one shutter hangs, somebody has mended a
curtain. Its door always stands open. There is no lock on it, and there is a flower pot in front of one leaf.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from kingsreach_kit import BRASS, BRASS_INK, CLOTH, CREST_BIG, CRYSTAL, INSIDE, IRON, LEAF, PROOF, STONE, TRIM, Stone

WALL = RAMP["honey_wall"]


def _pediment(f: Stone, cx: int, peak: int, foot: int, reach: int) -> list[np.ndarray]:
    """A flat gable of pale stone with a red edge of tiles behind it."""
    back = f.slope([(cx - 2, peak - 5), (cx + 2, peak - 5), (cx + reach + 5, foot), (cx - reach - 5, foot)], PROOF, ridge=False)
    img = f.blank()
    whole = pixel.poly(f.w, f.h, [(cx, peak), (cx + reach, foot), (cx - reach, foot)])
    field = pixel.poly(f.w, f.h, [(cx, peak + 5), (cx + reach - 9, foot - 3), (cx - reach + 9, foot - 3)])
    pixel.paint(img, whole, TRIM[2])
    pixel.paint(img, whole & (f.xx < cx) & ~pixel.shift(whole, 1, 1), TRIM[3])
    pixel.paint(img, whole & (f.xx >= cx) & ~pixel.shift(whole, -1, 1), TRIM[1])
    pixel.paint(img, field, blend(STONE[2], STONE[1], 0.2))
    pixel.paint(img, field & ~pixel.shift(field, 0, 1), STONE[1])
    pixel.rect(img, cx - reach, foot - 2, reach * 2, 1, TRIM[3])
    pixel.rect(img, cx - reach, foot - 1, reach * 2, 1, TRIM[1])
    return [back, f.layer(img)]


def _column(f: Stone, x: int, y: int, h: int, w: int = 7) -> np.ndarray:
    """A round column with a capital and a foot."""
    img = f.blank()
    pixel.rect(img, x, y, w, h, TRIM[2])
    pixel.rect(img, x + 1, y, 2, h, TRIM[3])
    pixel.rect(img, x + w - 2, y, 2, h, TRIM[1])
    for k, grow in ((0, 2), (1, 2), (2, 1), (h - 4, 1), (h - 3, 2), (h - 2, 2), (h - 1, 2)):
        pixel.rect(img, x - grow, y + k, w + 2 * grow, 1, TRIM[3] if k in (0, h - 4) else TRIM[2] if k != h - 1 else TRIM[1])
    return f.layer(img)


def palace_center() -> np.ndarray:
    """The middle of the palace, eleven tiles wide, with the door that is never locked."""
    f = Stone(11, 9)
    d = 16  # what stands on the roof: a pole with the flag of the house
    flag = f.blank()
    for k in range(20):
        y = 4 + round(1.4 * steady.sin(k / 3.2)) + k // 9
        pixel.rect(flag, 90 + k, y, 1, 11 - k // 7, CLOTH[2] if k % 7 < 4 else CLOTH[3])
        pixel.put(flag, 90 + k, y + 10 - k // 7, BRASS[2])
    pixel.grid(flag, 94, 7, "3.3.3\n33333\n.222.", BRASS_INK)
    seal = f.blank()
    pixel.paint(seal, pixel.disc(f.w, f.h, 88, 28 + d, 11), BRASS[2])
    pixel.paint(seal, pixel.disc(f.w, f.h, 87.6, 27.6 + d, 10), CLOTH[2])
    layers = [
        f.limb([(88, 24), (88, 2)], [2, 2], "crown_brass"), f.layer(flag),
        f.ashlar(8, 34 + d, 160, 94, seed=3),
        *_pediment(f, 88, 9 + d, 40 + d, 58),
        f.roof(-10, 36, 22 + d, 38 + d, 6, (12, 27 + d)), f.roof(140, 186, 22 + d, 38 + d, 6),
        f.layer(seal), f.grid(CREST_BIG, BRASS_INK, 82, 19 + d, line=False),
        f.band(4, 40 + d, 168),
        f.window_(17, 50 + d, 12, 20, "royal_cloth"), f.window_(147, 50 + d, 12, 20, "royal_cloth", curtain="cream"),
        f.window_(44, 50 + d, 11, 20, "", curtain="royal_blue"), f.window_(121, 50 + d, 11, 20, "", curtain="royal_blue"),
    ]
    # Three tall windows over the door, and the balcony from which kings say very little.
    layers += [f.gate(66, 48 + d, 12, 24, "royal_cloth"), f.gate(98, 48 + d, 12, 24, "royal_cloth"), f.gate(81, 46 + d, 14, 26, "royal_cloth", open=True)]
    layers += [f.stone_balcony(60, 62 + d, 56), f.band(4, 76 + d, 168, False)]
    layers += [f.gate(68, 82 + d, 40, 45, "royal_cloth", open=True)]  # the door: three tiles wide
    steps = f.blank()
    pixel.rect(steps, 60, 125 + d, 56, 3, TRIM[2])
    pixel.rect(steps, 60, 125 + d, 56, 1, TRIM[3])
    pixel.rect(steps, 60, 127 + d, 56, 1, TRIM[1])
    layers.append(f.layer(steps))
    layers += [f.arches(8, 86 + d, 25, 42, 2, 7), f.arches(118, 86 + d, 25, 42, 2, 7)]
    layers += [f.window_(16, 97 + d, 10, 18, "", curtain="cream"), f.window_(41, 97 + d, 10, 18, "", who="cat"),
               f.window_(126, 97 + d, 10, 18, ""), f.window_(151, 97 + d, 10, 18, "", curtain="cream")]
    layers += [_column(f, x, 80 + d, 48, 7) for x in (57, 112)]
    layers += [f.banner(35, 49 + d, 7, 21, "small", 3), f.banner(134, 49 + d, 7, 21, "small", 3)]
    layers += [f.stain([(34, 80 + d, 10), (100, 40 + d, 6), (142, 44 + d, 14), (64, 77 + d, 5), (164, 80 + d, 16)]),
               f.cleft([(161, 44 + d), (164, 52 + d), (162, 60 + d), (166, 68 + d)], STONE[1]),
               f.bloom([(6, 76, 6), (4, 86, 6), (10, 93, 6), (5, 102, 6), (3, 112, 5), (8, 120, 4), (17, 96, 4)], 3),
               f.bloom([(170, 94, 6), (173, 104, 6), (168, 111, 4), (172, 120, 4)], 6),
               f.pot(66, 119 + d, "coral_gold"), f.pot(103, 119 + d)]
    return f.done(layers)


def palace_wing(right: bool) -> np.ndarray:
    """One wing of the palace: an arcade below, tall windows above, and a square tower at its outer end."""
    f = Stone(6, 9)
    at = (lambda x, w=0: 96 - x - w) if right else (lambda x, w=0: x)
    top = 16  # the wing's ground line is the same as the middle's
    layers = [
        f.ashlar(at(38, 62), 34 + top, 62, 94, seed=5 if right else 8),
        f.roof(at(38, 98) - 4, at(38, 98) + 104, 17 + top, 33 + top, 0, (at(66, 10), 22 + top)),
        f.band(at(38, 60), 39 + top, 60),
    ]
    looks = [{"curtain": "cream"}, {"who": "person"}] if right else [{"box": "bougainvillea"}, {"curtain": "royal_blue"}]
    for k, x in enumerate((50, 77)):
        layers.append(f.window_(at(x, 12), 50 + top, 12, 20, "royal_cloth", **looks[k]))
    layers += [f.band(at(38, 60), 76 + top, 60, False), f.arches(at(41, 56), 86 + top, 28, 42, 2, 7)]
    for k, x in enumerate((50, 78)):
        if k == 1 and not right:
            layers.append(f.gate(at(x, 11), 99 + top, 11, 28, "sea_shutter"))
        else:
            layers.append(f.window_(at(x, 11), 97 + top, 11, 17, "", curtain="cream" if k else ""))
    # The tower.
    x0 = at(3, 40)
    layers += [
        f.ashlar(x0, 32, 40, 112, seed=2 if right else 6), f.corners(x0, 58, 80), f.corners(x0 + 40, 58, 80, True),
        f.slope([(x0 + 18, 6), (x0 + 22, 6), (x0 + 45, 24), (x0 - 5, 24)], PROOF, ridge=False), f.finial(x0 + 20, 9),
        f.band(x0 - 1, 25, 42), f.loggia(x0 + 3, 29, 34, 21, 3), f.band(x0 - 1, 50, 42),
        f.window_(x0 + 14, 60, 12, 19, "royal_cloth", curtain="" if right else "cream"),
        f.banner(x0 + 12, 88, 16, 38, "big", 5),
        f.stain([(x0 + 32, 54, 18), (x0 + 8, 84, 22)]),
    ]
    blooms = [(6, 138, 6), (4, 128, 6), (7, 118, 6), (3, 108, 6), (6, 98, 4), (14, 141, 5), (22, 143, 4)]
    layers.append(f.bloom([(at(x), y, r) for x, y, r in blooms], 4 if right else 7))
    layers.append(f.bloom([(at(x), y, r) for x, y, r in ((67, 93, 5), (75, 92, 5), (60, 94, 4), (83, 94, 4))], 5))
    layers += [f.pot(at(65, 8), 135, "coral_gold")]
    return f.done(layers)


def garden_gallery() -> np.ndarray:
    """The low gallery behind the garden: arches one could sit under, and roses that climb over them. It goes on and on."""
    f = Stone(8, 4)
    benches = f.blank()
    for x in (10, 74):
        pixel.rect(benches, x, 53, 12, 2, RAMP["wood"][3])
        pixel.rect(benches, x, 55, 12, 1, RAMP["wood"][1])
        pixel.rect(benches, x + 1, 56, 2, 4, RAMP["wood"][1])
        pixel.rect(benches, x + 9, 56, 2, 4, RAMP["wood"][1])
    layers = [f.ashlar(-4, 20, 136, 44, seed=1, shade=3), f.roof(-16, 144, 4, 17, 0), f.arches(0, 27, 32, 37, 4, 8), f.layer(benches),
              f.window_(43, 40, 10, 13, "", curtain="cream"), f.gate(106, 38, 12, 26, "sea_shutter"),
              f.bloom([(64, 24, 6), (56, 21, 5), (72, 20, 6), (80, 24, 4), (63, 33, 4), (65, 41, 4), (50, 23, 4)], 2),
              f.bloom([(0, 24, 6), (128, 24, 6), (7, 21, 4), (121, 21, 4), (1, 33, 4), (127, 33, 4)], 2)]
    return f.done(layers)


def museum() -> np.ndarray:
    """The Royal Museum: six columns, a dome of green copper, and a banner for an exhibition that closed last year."""
    f = Stone(12, 9)
    v = RAMP["verdigris"]
    dome = f.blank()
    round_ = (((f.xx + 0.5 - 96) / 25) ** 2 + ((f.yy + 0.5 - 28) / 21) ** 2 <= 1) & (f.yy < 28)
    pixel.paint(dome, round_, v[2])
    part = (f.xx + 0.5 - 96) / np.maximum(1, 25 * (1 - ((f.yy + 0.5 - 28) / 21) ** 2).clip(0) ** 0.5)
    for rib in (-0.72, -0.3, 0.14, 0.55, 0.86):
        pixel.paint(dome, round_ & (np.abs(part - rib) < 0.05), v[1])
    pixel.paint(dome, round_ & (part < -0.35) & (part > -0.62), v[3])
    pixel.paint(dome, round_ & (part > 0.6), blend(v[2], v[1], 0.6))
    drum = f.blank()
    pixel.rect(drum, 72, 28, 48, 12, STONE[2])
    pixel.rect(drum, 72, 28, 48, 2, TRIM[3])
    pixel.rect(drum, 72, 30, 48, 1, TRIM[1])
    for x in range(76, 118, 8):
        pixel.rect(drum, x, 32, 4, 6, INSIDE)
        pixel.rect(drum, x, 32, 4, 1, STONE[1])
    layers = [
        f.grid(".3.\n333\n332\n.2.\n.2.\n222", BRASS_INK, 95, 1), f.layer(dome), f.layer(drum),
        f.ashlar(6, 52, 180, 92, seed=11),
        f.roof(1, 191, 36, 52, 12),
        *_pediment(f, 96, 37, 62, 56),
        f.grid("...33333...\n.333222333.\n33.......22\n3..33.33..2\n3..32.32..2\n3..33333..2\n33.......22\n.333222222.\n...22222...", BRASS_INK, 91, 49, line=False),
        f.band(4, 62, 184),
    ]
    hall = f.blank()  # the porch behind the columns
    pixel.rect(hall, 42, 68, 108, 70, blend(STONE[1], STONE[0], 0.42))
    pixel.rect(hall, 42, 68, 108, 5, blend(STONE[0], RAMP["umber"][0], 0.3))
    layers += [f.layer(hall), f.gate(82, 82, 28, 56, "leather", open=True)]
    layers += [f.window_(56, 86, 12, 26, "", dark=True), f.window_(124, 86, 12, 26, "", dark=True)]
    for x in (43, 63, 116, 142):
        layers.append(_column(f, x, 67, 72, 8))
    steps = f.blank()
    for k, (x, w) in enumerate(((38, 116), (35, 122))):
        pixel.rect(steps, x, 138 + k * 3, w, 3, TRIM[2])
        pixel.rect(steps, x, 138 + k * 3, w, 1, TRIM[3])
        pixel.rect(steps, x, 140 + k * 3, w, 1, TRIM[1])
    layers.append(f.layer(steps))
    layers += [f.window_(14, 74, 12, 22, "", curtain="cream"), f.window_(166, 74, 12, 22, "")]
    layers += [f.banner(12, 104, 16, 36, "big", 5), f.banner(164, 104, 16, 36, "big", 5)]
    show = f.blank()  # the exhibition: small crowns through the ages
    pixel.rect(show, 71, 67, 50, 11, TRIM[3])
    pixel.rect(show, 71, 77, 50, 1, TRIM[1])
    layers += [f.layer(show), f.grid("3.3.3\n33333\n22222", BRASS_INK, 75, 71, line=False), f.lettering(83, 70, 26, CLOTH[2]), f.lettering(85, 74, 20, STONE[1]), f.grid("3.3.3\n33333\n22222", BRASS_INK, 112, 71, line=False),
               f.stain([(34, 66, 20), (156, 66, 14), (180, 80, 26)]),
               f.bloom([(6, 58, 6), (4, 68, 6), (8, 76, 5), (3, 86, 5), (6, 94, 4)], 3),
               f.pot(30, 135), f.pot(154, 135, "coral_gold")]
    return f.done(layers, (184, 142, 7, 2))


def harbor_gate() -> np.ndarray:
    """The gate from the harbor to the city: a square tower over an arch, four tiles wide, that has never been shut."""
    f = Stone(10, 7)
    layers = [f.ashlar(4, 58, 152, 54, seed=2, plinth=6), f.balusters(2, 51, 156),
              f.ashlar(38, 24, 84, 88, seed=9, plinth=6), f.corners(38, 30, 78), f.corners(122, 30, 78, True),
              f.slope([(68, 1), (92, 1), (128, 17), (32, 17)], PROOF), f.band(36, 18, 88),
              f.loggia(46, 22, 68, 22, 5), f.band(36, 45, 88)]
    way = f.blank()
    ring, hole = f.arch_mask(44, 52, 72, 60), f.arch_mask(48, 56, 64, 56)
    pixel.paint(way, ring, TRIM[3])
    pixel.paint(way, ring & (f.xx >= 80), TRIM[2])
    pixel.paint(way, ring & ~hole & ((f.xx + f.yy * 2) % 9 == 0), TRIM[1])
    pixel.paint(way, hole, blend(STONE[1], STONE[0], 0.5))
    inner = f.arch_mask(56, 66, 48, 46)
    pixel.paint(way, hole & ~inner & (f.xx < 60), blend(STONE[1], STONE[0], 0.8))
    pixel.paint(way, hole & ~inner & (f.yy < 80) & ((f.yy + f.xx // 3) % 5 == 0), blend(STONE[1], STONE[0], 0.75))
    pixel.paint(way, inner, RAMP["honey_flag"][2])  # the way up, in the light behind the gate
    for y in range(66, 112, 4):
        pixel.paint(way, inner & (f.yy == y), RAMP["honey_flag"][4])
        pixel.paint(way, inner & (f.yy == y + 3), RAMP["honey_flag"][1])
    pixel.paint(way, inner & (f.yy < 74), RAMP["royal_blue"][4])
    layers += [f.layer(way)]
    crest = f.blank()
    pixel.paint(crest, pixel.disc(f.w, f.h, 80, 54, 10), CLOTH[2])
    pixel.paint(crest, pixel.disc(f.w, f.h, 80, 54, 10) & ~pixel.disc(f.w, f.h, 80, 54, 8.8), BRASS[2])
    layers += [f.layer(crest), f.grid("..3.3.3..\n..33333..\n....2....\n..33332..\n....2....\n....2....\n3...2...2\n33..2..22\n.3332222.\n...222...", BRASS_INK, 76, 49, line=False)]
    layers += [f.banner(12, 66, 14, 34, "small"), f.banner(134, 66, 14, 34, "small"),
               f.stain([(42, 48, 20), (118, 48, 16), (30, 60, 20)]),
               f.bloom([(6, 60, 6), (16, 57, 6), (26, 59, 5), (4, 70, 5), (3, 79, 4)], 4),
               f.bloom([(154, 58, 6), (145, 56, 5), (156, 68, 6), (153, 78, 5), (156, 87, 4)], 7)]
    return f.done(layers)


# Around the harbor ---------------------------------------------------------------------------------

def harbor_office() -> np.ndarray:
    """Where the harbor master writes down every ship that comes, and every ship that does not."""
    f = Stone(6, 7)
    w = RAMP["wood"]
    clock = f.blank()
    pixel.paint(clock, pixel.disc(f.w, f.h, 48, 27, 8), BRASS[2])
    pixel.paint(clock, pixel.disc(f.w, f.h, 48, 27, 6.6), TRIM[3])
    pixel.paint(clock, f.stroke((47, 27), (47, 22)) | f.stroke((47, 27), (51, 29)), "#2b2233")
    board = f.blank()
    pixel.rect(board, 62, 84, 24, 18, w[2])
    pixel.rect(board, 63, 85, 22, 16, "#2f4a4c")
    for k in range(4):
        pixel.rect(board, 65, 87 + k * 4, (14, 10, 16, 12)[k], 1, "#cfd8cc")
        pixel.rect(board, 82, 87 + k * 4, 2, 1, "#cfd8cc" if k != 2 else RAMP["coral_pink"][2])
    return f.done([
        f.ashlar(6, 40, 84, 71, seed=8),
        *_pediment(f, 48, 12, 42, 42), f.finial(48, 10), f.layer(clock),
        f.band(4, 42, 88),
        f.window_(16, 50, 10, 17, "sea_shutter"), f.window_(43, 50, 10, 17, "sea_shutter", who="person"), f.window_(70, 50, 10, 17, "sea_shutter", curtain="cream"),
        f.band(5, 73, 86, False),
        f.gate(39, 82, 16, 29, "sea_shutter"), f.window_(15, 84, 12, 15, "sea_shutter", box="coral_gold"), f.layer(board),
        f.stain([(34, 46, 14), (64, 76, 6)]), f.step(36, 22), f.pot(29, 102),
        f.bloom([(90, 44, 5), (92, 52, 5), (89, 60, 4), (92, 68, 3)], 3),
    ], (90, 110, 5, 2))


def sail_loft() -> np.ndarray:
    """The sail loft: wide doors, a hoist, and a royal blue sail that somebody is patching for the Prince's next ship."""
    f = Stone(8, 7)
    w, c, s = RAMP["wood"], RAMP["quay_plank"], RAMP["sailcloth"]
    doors = f.blank()
    pixel.rect(doors, 14, 66, 48, 45, "#33263a")
    pixel.rect(doors, 14, 106, 48, 5, RAMP["leather"][1])
    b = CLOTH
    cloth = pixel.poly(f.w, f.h, [(18, 72), (57, 68), (56, 84), (59, 104), (20, 106), (24, 90)])
    pixel.paint(doors, cloth, b[2])
    for x in (29, 41, 50):
        pixel.paint(doors, cloth & (np.abs(f.xx - x - (f.yy - 88) // 8) < 1), b[1])
    pixel.paint(doors, cloth & ~pixel.shift(cloth, 0, 1), b[3])
    pixel.rect(doors, 34, 84, 9, 7, s[2])
    pixel.rect(doors, 34, 84, 9, 1, s[3])
    for x in range(33, 44, 2):
        pixel.put(doors, x, 83, s[0])
        pixel.put(doors, x, 91, s[0])
    leaf = f.blank()
    for x in (8, 62):
        pixel.rect(leaf, x, 64, 8, 47, RAMP["sea_shutter"][2])
        pixel.rect(leaf, x, 64, 1, 47, RAMP["sea_shutter"][3])
        pixel.rect(leaf, x + 4, 64, 1, 47, RAMP["sea_shutter"][1])
        pixel.rect(leaf, x, 72, 8, 1, IRON[1])
        pixel.rect(leaf, x, 100, 8, 1, IRON[1])
    beam = f.blank()
    pixel.rect(beam, 58, 14, 6, 4, w[2])
    pixel.rect(beam, 58, 14, 6, 1, w[4])
    pixel.rect(beam, 60, 18, 1, 14, RAMP["canvas"][3])
    pixel.rect(beam, 59, 32, 3, 3, IRON[2])
    roll = f.blank()
    pixel.rect(roll, 53, 35, 16, 5, s[2])
    pixel.rect(roll, 53, 35, 16, 1, s[4])
    pixel.rect(roll, 53, 39, 16, 1, s[1])
    pixel.rect(roll, 60, 34, 1, 7, RAMP["canvas"][1])
    return f.done([
        f.painted(6, 40, 116, 71, "sun_plaster", 5), f.corners(6, 46, 60), f.corners(122, 46, 60, True),
        f.roof(1, 127, 14, 38, 12, (92, 22)),
        f.layer(beam), f.layer(roll),
        f.window_(20, 45, 10, 13, "sea_shutter", arch=False), f.window_(88, 45, 10, 13, "sea_shutter", arch=False, who="cat"),
        f.layer(doors), f.layer(leaf),
        f.gate(84, 82, 14, 29, "sea_shutter"), f.window_(104, 86, 10, 13, "", box="coral_gold"),
        f.stain([(74, 44, 16), (110, 60, 12)], "sun_plaster"),
        f.barrel(72, 101), f.step(81, 20),
        f.bloom([(4, 48, 5), (6, 57, 5), (3, 66, 4), (6, 40, 4)], 12),
    ], (122, 110, 5, 2))


GREAT = {"palace_center": palace_center, "palace_wing_west": lambda: palace_wing(False), "palace_wing_east": lambda: palace_wing(True), "garden_gallery": garden_gallery,
         "museum": museum, "harbor_gate": harbor_gate, "harbor_office": harbor_office, "sail_loft": sail_loft}
