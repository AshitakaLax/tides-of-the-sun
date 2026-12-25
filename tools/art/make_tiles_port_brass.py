"""Tiles and objects for Port Brass outside the city: the Long Spit and Copperback Hills. Gullrest stands
on the same ground. The layout is in docs/ASSET_LAYOUT.md, the colors of the ground in coast_ground.py.
"""

from __future__ import annotations

import math

import numpy as np

import coast_ground as coast
import make_tiles_verbena as cay
import palette
import pixel
import steady
from coast_ground import land
from houses import House, blend
from make_tiles_verbena import small, stones
from rig import Rig
from shipwright import GULL_CALL, GULL_STAND, RAMP, Yard, chance, crown, curve, few_colors, ground_shadow, gull, other_ramps, sand_drift
from tiles import T, Page

LINE = palette.LINE_OF
DARK = "#2b2233"
WOOD = palette.keys(**{"01234": "wood"})
OLD = palette.keys(**{"01234": "bleached"})


# Trees and plants ----------------------------------------------------------------------------------

def _tree(img: np.ndarray, trunk: list[np.ndarray], head: np.ndarray, shade: tuple[float, float, float, float]) -> np.ndarray:
    out = pixel.stack(trunk + [pixel.inner_line(head, LINE)], LINE)
    return ground_shadow(out, *shade)


ORANGE = ".oO.\nooOY\ndooo\n.dd."
BLOSSOM = "w.\nww"


def orange_tree(blossoms: bool) -> np.ndarray:
    """A round, dark, glossy tree on a whitewashed trunk, as growers paint them against the sun."""
    f = Rig(48, 48)
    trunk = [f.limb([(24, 45), (23.5, 38), (24.5, 30)], [7.4, 5.6, 5.2], "wood", dark=2),
             f.limb([(24, 36), (17, 28)], [3.4, 2.4], "wood"), f.limb([(24.4, 36), (31, 28)], [3.4, 2.4], "wood")]
    lime = f.limb_mask([(24, 45), (23.5, 40)], [7.4, 5.8])
    pixel.paint(trunk[0], lime & (trunk[0][..., 3] == 255), RAMP["limewash"][2])
    pixel.paint(trunk[0], lime & pixel.shift(~lime, 1, 0) & (trunk[0][..., 3] == 255), RAMP["limewash"][3])
    pixel.paint(trunk[0], lime & pixel.shift(~lime, -2, 0) & (trunk[0][..., 3] == 255), RAMP["limewash"][1])
    head = crown(48, 48, [(24, 11, 9.5), (13.5, 16, 9), (34.5, 16, 9), (24, 18, 11), (15, 24, 8.6), (33, 24.5, 8.6), (24, 27, 8.4)] if not blossoms else
                 [(25, 12, 10), (15, 17.5, 9), (34, 19, 8.6), (24, 20, 10), (17, 26, 7.8), (31, 27, 7.8)], "orange_leaf", 3 + blossoms)
    a = RAMP["amber"]
    fruit = {"o": a[2], "O": a[3], "Y": a[2], "d": a[1]}
    spots = ((12, 13), (22, 8), (32, 13), (17, 21), (27, 18), (37, 21), (10, 23), (22, 28), (31, 27), (40, 14)) if not blossoms else ((20, 16), (33, 24), (13, 24))
    solid = head[..., 3] == 255
    for x, y in spots:
        layer = f.grid(ORANGE, fruit, x, y, line=False)
        dark = pixel.grow(layer[..., 3] > 0) & (layer[..., 3] == 0) & solid
        pixel.paint(head, dark, RAMP["orange_leaf"][0])
        pixel.over(head, layer)
    if blossoms:
        for x, y in ((11, 14), (18, 9), (25, 6), (30, 11), (38, 16), (26, 15), (14, 20), (28, 21), (22, 24), (38, 23), (18, 29), (31, 30)):
            pixel.grid(head, x, y, BLOSSOM, {"w": "#fffaf0"})
    return _tree(head, trunk, head, (27, 44.6, 14, 2.6))


def olive_tree(variant: int) -> np.ndarray:
    """An old olive: a trunk like twisted rope, split in two, under a thin silver head."""
    f = Rig(48, 48)
    w = "driftwood"
    if variant == 0:
        trunk = [f.limb([(26, 45), (29, 37), (27, 30), (33, 22)], [6, 5, 4.4, 2.6], w, dark=2),
                 f.limb([(21, 45), (19, 37), (22, 30), (15, 21)], [8, 6.4, 4.8, 2.6], w, dark=2), f.limb([(22, 33), (24, 22)], [3.4, 2.2], w)]
        rounds = [(24, 11, 8.6), (11, 17, 8), (36.5, 16.5, 8.4), (19, 17, 8), (29, 19, 7.6), (9.5, 23, 5.6), (38, 23.5, 5.6), (23, 24, 5.4)]
    else:
        trunk = [f.limb([(24, 45), (27, 37), (22, 30), (27, 20)], [9, 6.6, 5.4, 3], w, dark=2), f.limb([(23, 32), (12, 24)], [3.6, 2.2], w),
                 f.limb([(25, 34), (35, 27)], [3.4, 2.2], w)]
        rounds = [(27, 11, 9), (16, 13, 7.6), (36, 18, 7.4), (24, 19, 8), (11, 21, 6.8), (36, 25, 5.2), (18, 25, 4.8)]
    bark = RAMP[w]
    for layer in trunk:
        solid = layer[..., 3] == 255
        yy, xx = np.mgrid[0:48, 0:48]
        pixel.paint(layer, solid & ((xx * 2 + yy) % 7 == 0) & (yy > 28), bark[1])
        pixel.paint(layer, solid & ((xx * 2 + yy) % 11 == 4) & (yy > 32), bark[0])
    head = crown(48, 48, rounds, "olive_leaf", 11 + variant, sparse=16)
    for i, (x, y) in enumerate(((14, 20), (22, 13), (31, 21), (37, 15), (26, 26), (9, 24))):
        if head[y, x, 3]:
            pixel.put(head, x, y, "#4d3b55" if i % 2 else RAMP["olive"][1])
            pixel.put(head, x, y + 1, "#4d3b55")
    return _tree(head, trunk, head, (26, 44.6, 13, 2.4))


def cypress() -> np.ndarray:
    """A dark flame of a tree. A row of them keeps the wind off the orchard."""
    f = Rig(16, 64)
    trunk = [f.limb([(8, 62), (8, 54)], [3.6, 3], "wood")]
    r = RAMP["cypress"]
    yy, xx = np.mgrid[0:64, 0:16]
    t = ((yy + 0.5 - 2) / 56).clip(0, 1)
    half = 6.6 * steady.power(steady.sin(math.pi * steady.power(t, 0.62)), 0.8) + 0.3
    leaf = chance(xx, yy // 3, 21) / 255 - 0.5
    side = xx + 0.5 - 8
    head = pixel.new(16, 64)
    mask = (np.abs(side) <= half + leaf * 1.3) & (yy >= 2) & (yy < 58)
    lit = -side / 6.6 + leaf * 0.9
    pixel.paint(head, mask, r[2])
    pixel.paint(head, mask & (lit < -0.2), r[1])
    pixel.paint(head, mask & (lit > 0.5), r[3])
    pixel.paint(head, mask & ((xx * 5 + yy) % 13 == 0), r[0])
    return _tree(head, trunk, head, (10, 61.4, 6, 2.2))


def palm(frame: int) -> np.ndarray:
    with other_ramps(leaf="macchia", wood="bleached"):
        return cay.palm(frame)


def broom() -> np.ndarray:
    """A bush of yellow broom."""
    head = crown(32, 32, [(16, 15, 8), (9, 21, 7), (23, 21, 7.4), (16, 24, 6.6)], "macchia", 31)
    y = RAMP["signal"]
    yy, xx = np.mgrid[0:32, 0:32]
    solid = head[..., 3] == 255
    bloom = solid & (chance(xx // 2, yy // 2, 4) < 74) & (yy < 24)
    pixel.paint(head, bloom, y[2])
    pixel.paint(head, bloom & ~pixel.shift(bloom, 0, 1), y[3])
    pixel.paint(head, pixel.shift(bloom, 0, 1) & ~bloom & solid, RAMP["macchia"][0])
    return ground_shadow(pixel.outline(head, LINE), 18, 29.4, 12, 2.2)


POPPIES = """
................
.....r..........
....rRr......r..
..r.rkr.....rRr.
.rRr.g..r...rkr.
.rkr.g.rRr...g..
..g..g.rkr...g..
..g.gg..g...gg..
..gg.g..g.y.g...
...g.gg.gyYyg...
.r..g.g.g.y.g.r.
rRr.g.g.gg.g.rRr
rkr..gg.g..g.rkr
.gg..g.gg.gg..g.
..gg.g.g..g.gg..
................
"""
THISTLE = """
................
....p...........
...pPp....p.....
....p....pPp....
....g..w..p..p..
.w..g.wyw.g.pPp.
wyw.g..w..g..p..
.w..gg.g..g..g..
.g...g.g.gg.gg..
.gg..g.gg.g.g...
..g.gg.g..gg..w.
..gg.g.gg.g..wyw
...g.gg.g.gg..w.
...gg.g.gg.g.gg.
....g.gg.g.gg...
................
"""


def dune_grass(frame: int) -> np.ndarray:
    with other_ramps(leaf="straw"):
        return cay.grass_blades(frame)


def rock(rows: str) -> np.ndarray:
    return ground_shadow(small(rows, palette.keys(**{"01234": "copper_rock"}), dy=2), 9, 14, 8, 2)


def boulder() -> np.ndarray:
    """Two leaning blocks of copper rock, green where the rain has run."""
    r = RAMP["copper_rock"]
    img = pixel.new(32, 32)
    yy, xx = np.mgrid[0:32, 0:32]
    for points, x0 in ((((12, 8), (20, 3), (28, 9), (30, 27), (13, 29)), 13), (((2, 18), (8, 11), (16, 15), (19, 29), (3, 30)), 3)):
        m = pixel.poly(32, 32, list(points))
        pixel.paint(img, pixel.grow(m) & ~m & (img[..., 3] > 0), r[0])
        pixel.paint(img, m, r[2])
        pixel.paint(img, m & (xx - x0 + yy * 0.3 < 9), r[3])
        pixel.paint(img, m & (xx - x0 - yy * 0.2 > 8), blend(r[2], r[1], 0.6))
        pixel.paint(img, m & (yy % 7 == 5) & (xx % 11 < 8), r[1])
        pixel.paint(img, m & (yy % 7 == 6) & (xx % 11 < 7), r[3])
        pixel.paint(img, m & ~pixel.shift(m, 1, 1), r[4])
        pixel.paint(img, m & ~pixel.shift(m, -1, -1), r[1])
    v = RAMP["verdigris"]
    for x, y, n in ((23, 9, 7), (24, 9, 5), (10, 16, 6)):
        for k in range(n):
            pixel.put(img, x, y + k, v[2] if k % 3 else v[3])
    return ground_shadow(pixel.outline(img, LINE), 18, 29.6, 15, 2)


# Wood along the shore ------------------------------------------------------------------------------

def driftwood(variant: int) -> np.ndarray:
    f = Rig(32, 16)
    if variant == 0:
        layers = [f.limb([(20, 9), (25, 3), (24, 1)], [3, 2, 1.4], "bleached"), f.limb([(3, 12), (12, 10), (28, 12)], [3, 5, 3], "bleached", dark=2),
                  f.limb([(11, 9), (8, 4)], [2.4, 1.4], "bleached")]
    else:
        layers = [f.limb([(5, 6), (17, 9), (29, 8)], [2.4, 4, 2], "bleached"), f.limb([(2, 12), (14, 11), (24, 13)], [2, 4.4, 2.6], "driftwood", dark=2),
                  f.limb([(15, 10), (19, 4)], [2.2, 1.4], "bleached")]
    out = pixel.stack(layers, LINE)
    b = RAMP["bleached"]
    for x, y in ((8, 11), (9, 11), (15, 11), (16, 11), (21, 12)):
        if out[y, x, 3]:
            pixel.put(out, x, y, b[1])
    return ground_shadow(out, 17, 14, 14, 1.8)


# Wrecks --------------------------------------------------------------------------------------------

def _ribs(f: Yard, spots: list[tuple[float, float, float, float]], ramp: str = "bleached", thick: float = 4.0) -> list[np.ndarray]:
    """Curved timbers standing out of the sand: foot x, foot y, height, how far the tip bends in."""
    return [f.beam([(x, y), (x - bend * 0.35, y - tall * 0.5), (x + bend * 0.2, y - tall * 0.85), (x + bend, y - tall)], thick, ramp) for x, y, tall, bend in spots]


def wreck_big() -> np.ndarray:
    """The largest wreck: a trader on her keel, her bow still up in the air and her side torn open."""
    f = Yard(8, 5)
    top = [(3, 57), (22, 47), (52, 41), (88, 34), (112, 21), (123, 10)]
    low = [(3, 86), (60, 88), (98, 76), (113, 52), (123, 12)]
    far = _ribs(f, [(15, 60, 28, 5), (28, 58, 33, 5), (41, 54, 30, 4)], "driftwood", 3.4)
    mast = [f.limb([(66, 60), (54, 14), (52.4, 6)], [5, 4, 3], "wood", dark=2), f.beam([(38, 23), (57, 17), (78, 20)], 2.6, "wood"),
            f.drape([(41, 23), (56, 19), (57, 32), (52, 30), (50, 40), (46, 31), (42, 33)], "sailcloth", 2, 1),
            f.rope((52, 7), (116, 17), 7), f.rope((53, 9), (22, 47), 4)]
    hull = f.hull_side(top, low, 8, "bleached", 2, wear=40)
    r, w = RAMP["bleached"], RAMP["rusty"]
    solid = hull[..., 3] == 255
    share = curve(top, f.w, 0)
    band = solid & (f.yy >= share + 9) & (f.yy < share + 13)
    pixel.paint(hull, band & (chance(f.xx // 2, f.yy, 8) < 190), w[2])
    pixel.paint(hull, band & (f.yy < share + 10) & (chance(f.xx // 2, f.yy, 8) < 150), w[3])
    # Where the sea came in.
    hole = pixel.poly(f.w, f.h, [(34, 54), (39, 49), (45, 52), (52, 47), (60, 50), (63, 46), (69, 54), (66, 62), (69, 70), (58, 74), (44, 76), (35, 72), (38, 63)])
    pixel.paint(hull, pixel.grow(hole) & solid & ~hole, r[4])
    pixel.paint(hull, pixel.shift(pixel.grow(hole) & solid, -1, -1) & solid & ~hole & (f.yy > 60), r[0])
    pixel.paint(hull, hole, DARK)
    pixel.paint(hull, hole & (f.yy < 58) & (f.xx > 40), "#3a2f42")
    inside = _ribs(f, [(42, 76, 26, 2), (52, 76, 28, 2), (62, 74, 27, 2)], "driftwood", 3)
    for one in inside:
        one[~hole] = 0
    rail = f.beam([(2, 56.5), (22, 46.5), (52, 40.5), (88, 33.5), (112, 20.5), (124, 8)], 3, "bleached")
    f.barnacles(hull, [(20, 66, 8), (84, 60, 9), (100, 56, 7)], 3)
    stem = f.beam([(122, 9), (113, 52), (106, 70)], 3.4, "tar")
    sprit = f.limb([(112, 19), (126, 2)], [3.6, 2.6], "wood")
    name = f.dots([(x, y, r[4]) for x, y in ((98, 38), (98, 39), (98, 40), (99, 39), (101, 37), (101, 38), (101, 39), (103, 36), (104, 36), (103, 38), (106, 34), (106, 35), (106, 36), (107, 35))])
    out = f.done(far + mast + [sprit, hull] + inside + [rail, stem, name])
    sand_drift(out, curve([(0, 65), (18, 66), (40, 73), (70, 71), (96, 74), (127, 76)], f.w))
    for x, y in ((25, 71), (77, 74)):
        pixel.over(out, pixel.outline(f.grid("3333333\n2222221", OLD, x, y, line=False), LINE))
    return out


def wreck_hollow() -> np.ndarray:
    """The after half of a ship, broken off and open toward the viewer like a cave with ribs. The dark
    middle of its bottom row is the way in."""
    f = Yard(6, 4)
    r = RAMP["bleached"]
    # The side going back to the right, to the stern post.
    side = f.hull_side([(40, 9), (62, 11), (82, 19), (93, 30)], [(40, 66), (70, 66), (88, 60), (93, 48)], 7, "bleached", 5, wear=40)
    pixel.paint(side, (side[..., 3] == 255) & (f.xx > 78) & (f.yy > 40) & (f.yy % 3 == 0), r[1])
    rudder = f.patch(88, 34, 6, 22, "rusty")
    keel = f.beam([(39, 7.5), (62, 9.5), (82, 17.5), (92, 28)], 3.4, "tar")
    cx, layers = 36, []
    # The mouth: rings of timber, each deeper one smaller and darker.
    yy, xx = f.yy, f.xx
    mouth = pixel.new(f.w, f.h)
    shades = [(31, 57, r[0]), (30, 56, r[3]), (28, 54, r[2]), (26, 52, DARK), (23, 46, "#6b5f62"), (21.4, 44, "#262031"), (17, 37, "#4b4250"), (15.6, 35.4, "#1f1a2a"), (10, 26, "#332c3d"), (9, 24.6, "#181522")]
    for reach, tall, shade in shades:
        t = ((yy + 0.5 - (64 - tall)) / tall).clip(0, 1)
        pixel.paint(mouth, (np.abs(xx + 0.5 - cx) <= reach * steady.power(t, 0.42)) & (yy >= 64 - tall), shade)
    ring = (mouth[..., :3] == np.array(pixel.rgb(r[2]))).all(axis=2) | (mouth[..., :3] == np.array(pixel.rgb(r[3]))).all(axis=2)
    angle = np.degrees(steady.arctan2(64 - yy, xx + 0.5 - cx))
    pixel.paint(mouth, ring & (angle % 15 < 1.8), r[1])
    pixel.paint(mouth, ring & (xx > cx + 6) & (angle % 15 >= 1.8), blend(r[2], r[1], 0.45))
    # Snapped board ends stand out around the mouth.
    snapped = [f.limb([(cx - 24, 34), (cx - 33, 25)], [3.4, 1.6], "bleached"), f.limb([(cx - 14, 18), (cx - 23, 7)], [3.4, 1.6], "bleached"),
               f.limb([(cx + 6, 8), (cx + 8, 1)], [3, 1.6], "bleached")]
    pixel.paint(mouth, (yy >= 60) & (np.abs(xx + 0.5 - cx) < 20), RAMP["gold_sand"][1])
    pixel.paint(mouth, (yy >= 61) & (np.abs(xx + 0.5 - cx) < 17), RAMP["gold_sand"][2])
    pixel.paint(mouth, (yy == 59) & (np.abs(xx + 0.5 - cx) < 16) & (xx % 3 == 0), RAMP["gold_sand"][1])
    f.barnacles(side, [(66, 20, 8), (74, 46, 9)], 7)
    layers = [rudder, side, keel] + snapped + [mouth, f.patch(60, 30, 9, 8, "rusty")]
    out = f.done(layers)
    pile = curve([(0, 58), (10, 55), (18, 62), (24, 70), (46, 70), (56, 61), (70, 58), (95, 60)], f.w)
    sand_drift(out, pile)
    return out


def wreck_hollow_front() -> np.ndarray:
    """What lies before the mouth of the hollow wreck: sand and boards to the left and right of the way in."""
    f = Yard(6, 1)
    out = f.done([f.limb([(3, 10), (17, 6)], [3.4, 3], "bleached"), f.limb([(60, 8), (82, 11)], [3.4, 3], "bleached"), f.limb([(64, 11), (72, 2)], [3, 2.6], "driftwood")])
    sand_drift(out, curve([(0, 9), (8, 11), (18, 9), (23, 30), (51, 30), (56, 9), (74, 11), (95, 10)], f.w))
    return out


def wreck_ribs() -> np.ndarray:
    """Only the keel and the ribs are left, like a stranded whale."""
    f = Yard(5, 3)
    back = _ribs(f, [(14, 36, 24, 7), (28, 34, 29, 7), (42, 34, 30, 7), (56, 35, 26, 7)], "driftwood", 3.6)
    front = _ribs(f, [(20, 44, 25, -7), (34, 44, 31, -7), (48, 44, 31, -7), (62, 44, 25, -7)], "bleached", 4.4)
    keel = f.beam([(3, 34), (20, 39), (46, 39), (68, 37), (77, 28)], 4.6, "bleached")
    out = f.done(back + [keel] + front)
    sand_drift(out, curve([(0, 38), (12, 42), (30, 41), (52, 43), (79, 39)], f.w))
    return out


def wreck_bow() -> np.ndarray:
    """A small ship that went down by the stern: only her bow stands out of the sand, a gull's favorite seat."""
    f = Yard(4, 4)
    r, p = RAMP["bleached"], RAMP["paint_coral"]
    mask = pixel.poly(64, 64, [(9, 60), (12, 34), (22, 14), (34, 7), (48, 30), (56, 60)])
    img = pixel.new(64, 64)
    # Boards run up to the stem, which leans to the right.
    line = 34 - (f.yy - 7) * 0.12
    side = f.xx + 0.5 - line
    number = np.where(mask, np.floor(np.abs(side) / np.maximum((f.yy - 2) * 0.075, 0.8)), -50).astype(int)
    number = np.where(number > 5, 5, number)
    left = f._boarded(mask & (side < 0), number, 6, f.yy, r, 4, (-1, 0), 40)
    dim = [r[0], blend(r[1], r[0], 0.2), blend(r[2], r[1], 0.55), blend(r[3], r[2], 0.8), r[3]]
    right = f._boarded(mask & (side >= 0), number, 6, f.yy, dim, 5, (1, 0), 40)
    pixel.over(img, left)
    pixel.over(img, right)
    paint = mask & (f.yy + np.abs(side) * 0.5 > 26) & (f.yy + np.abs(side) * 0.5 < 34)
    pixel.paint(img, paint & (side < 0) & (chance(f.xx // 2, f.yy // 2, 6) < 200), p[2])
    pixel.paint(img, paint & (side >= 0) & (chance(f.xx // 2, f.yy // 2, 6) < 200), p[1])
    f.barnacles(img, [(20, 46, 7), (44, 48, 6)], 2)
    out = f.done([f.limb([(30, 14), (16, 3)], [4, 3], "wood"), f.layer(img), f.beam([(33.6, 6), (31, 30), (28, 58)], 3.4, "tar"),
                  f.porthole(20, 38, 3.4, "verdigris", lit=False), f.rope((17, 4), (12, 40), -2)])
    pixel.over(out, gull(GULL_STAND[0], w=64, h=64, dx=27)[6:], 0, -50 + 0)
    sand_drift(out, curve([(0, 57), (14, 52), (30, 56), (46, 52), (63, 57)], f.w))
    return out


# Of people -----------------------------------------------------------------------------------------

FENCE = """
................
.33.........33..
.321........321.
.321........321.
3332333333333233
2222222222222222
1111111111111111
.321........321.
.321........321.
3332333333333233
2222222222222222
1111111111111111
.321........321.
.221........221.
.110........110.
"""


def fence() -> np.ndarray:
    return small(FENCE, OLD)


def stone_wall(ends: str) -> np.ndarray:
    """Field stones laid without mortar, three tiles long. `ends` says which side has an end of its own."""
    w = 48
    img = pixel.new(w, 16)
    r, c = RAMP["rock"], RAMP["copper_rock"]
    yy, xx = np.mgrid[0:16, 0:w]
    pixel.rect(img, 0, 3, w, 12, r[0])
    # center, half width, half height of every stone; those that cross an end come back on the other side
    stones_ = [(4, 11.6, 4.6, 3.2), (13, 12.2, 4.8, 2.6), (22, 11.4, 4.4, 3.4), (31, 12.2, 5, 2.6), (40, 11.6, 4.4, 3.2),
               (0, 7, 4.2, 2.6), (9, 7.2, 4.6, 2.4), (18, 6.8, 4.4, 2.6), (27, 7.4, 4.6, 2.2), (36, 7, 4.6, 2.6), (44.6, 7.6, 3.6, 2.2),
               (5, 3.6, 4.8, 2.2), (14, 3.2, 4.4, 2.2), (22.6, 3.8, 4.4, 2), (32, 3.4, 5.2, 2.2), (41.4, 3.6, 4.6, 2.2)]
    for i, (cx, cy, rx, ry) in enumerate(stones_):
        tone = [r[2], r[3], blend(r[2], c[2], 0.55), r[2], blend(r[3], c[3], 0.5)][i * 7 % 5]
        for off in (-w, 0, w):
            dx, dy = (xx + 0.5 - cx - off) / rx, (yy + 0.5 - cy) / ry
            m = np.abs(dx) ** 2.6 + np.abs(dy) ** 2.6 <= 1
            pixel.paint(img, m, tone)
            pixel.paint(img, m & ~pixel.shift(m, 1, 1), blend(tone, r[4], 0.6))
            pixel.paint(img, m & ~pixel.shift(m, -1, -1), blend(tone, r[1], 0.6))
    for x, y in ((9, 9), (10, 9), (17, 10), (30, 9), (31, 10), (32, 9), (45, 10), (3, 14), (4, 14), (26, 14), (27, 14), (28, 14)):
        pixel.put(img, x, y, RAMP["macchia"][3 if x % 2 else 2])
    solid = img[..., 3] > 0
    pixel.paint(img, ~solid & pixel.shift(solid, 0, -1), r[0])
    for side, x in (("l", 0), ("r", w - 1)):
        if side in ends:
            step = 1 if x == 0 else -1
            img[:, x] = 0
            img[:4, x + step] = 0
            pixel.paint(img, (xx == x + step) & (img[..., 3] > 0), r[0])
    return img


SIGNPOST = """
.......33.......
.......21.......
...4444444444...
..34333333332221
.332222222222110
..32111121112221
...1111111111...
.......21.......
..4444444444....
12333333333343..
01222222222233..
12221112111123..
..1111111111....
.......21.......
.......21.......
.......21.......
.......21.......
.......21.......
.......21.......
.......21.......
......3211......
.....g3211g.....
....g.2110.gg...
"""
SIGN = """
.33333333333333.
3444444444444431
3411411141141431
3444444444444431
3411141141114431
3444444444444431
2222222222222221
.11111111111111.
......3221......
......3221......
......3221......
......3211......
.....g3211g.....
....g.2110.g....
"""
CRATE = """
.33333333333333.
3222222222222221
3111111111111111
3322222222222211
3212333333333211
3221233333332121
3222123333321221
3222212333212221
3222221232122221
3222212321212221
3222123222321221
3221232222232121
3212322222223211
1111111111111111
1222222222222221
.11111111111111.
"""


def crate() -> np.ndarray:
    return pixel.outline(small(CRATE, WOOD, line=False), LINE)


def crates() -> np.ndarray:
    f = Yard(2, 2)
    canvas = f.cloth([(1, 15), (16, 14), (17, 20), (12, 18), (8, 22), (4, 18), (1, 21)], "sailcloth")
    return ground_shadow(f.done([f.grid(CRATE, WOOD, 8, 0), f.grid(CRATE, OLD, 0, 15), canvas, f.grid(CRATE, WOOD, 16, 16)]), 18, 30.6, 15, 1.6)


def barrels() -> np.ndarray:
    f = Yard(2, 2)
    return ground_shadow(f.done([f.barrel(11, 9), f.barrel(2, 20), f.barrel(17, 21)]), 18, 30.4, 15, 1.8)


def orange_basket() -> np.ndarray:
    f = Yard(1, 1)
    a = RAMP["amber"]
    fruit = {"o": a[2], "O": a[3], "Y": a[2], "d": a[1]}
    layers = [f.grid(ORANGE, fruit, x, y) for x, y in ((2, 3), (6, 1), (10, 3), (4, 5), (8, 5))]
    basket = ".333333333333.\n.212121212121.\n.323232323231.\n.212121212121.\n..3232323231..\n..2121212121..\n...11111111..."
    layers.append(f.grid(basket, palette.keys(**{"0123": "canvas"}), 1, 8))
    return ground_shadow(f.done(layers), 9, 14.4, 7, 1.4)


def orange_cart() -> np.ndarray:
    """A two-wheeled cart, loaded for the city."""
    f = Yard(3, 2)
    a = RAMP["amber"]
    fruit = {"o": a[2], "O": a[3], "Y": a[2], "d": a[1]}
    load = [f.grid(ORANGE, fruit, x, y) for x, y in ((13, 6), (18, 4), (23, 5), (28, 6), (32, 8), (9, 9), (15, 9), (21, 8), (27, 9), (33, 11), (12, 11), (18, 11), (24, 11), (30, 12))]
    box = f.planks([(6, 14), (40, 14), (38, 24), (8, 24)], "paint_teal", 0, 5)
    rim = f.limb([(5, 13.6), (41, 13.6)], [2, 2], "wood")
    shaft = f.limb([(38, 22), (47, 28)], [2.6, 2], "wood")
    wheel = pixel.new(f.w, f.h)
    w = RAMP["wood"]
    cx, cy = 21, 23
    far = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
    pixel.paint(wheel, far < 8, w[1])
    pixel.paint(wheel, (far < 8) & (f.xx + f.yy < cx + cy - 4), w[3])
    pixel.paint(wheel, far < 6, DARK)
    for k in range(4):
        d = math.pi * k / 4 + 0.3
        for t in np.linspace(-6, 6, 25):
            pixel.put(wheel, int(cx + steady.cos(d) * t), int(cy + steady.sin(d) * t), w[3])
    pixel.paint(wheel, far < 2.2, RAMP["brass"][2])
    return ground_shadow(f.done(load[:5] + load[5:9] + load[9:] + [box, rim, shaft, f.layer(wheel)]), 24, 30.4, 20, 1.8)


HIVE = """
...44444444.....
..3333333333....
..22222222221...
...bbbbbbbb.....
...accccccb.....
...accccccb.....
...bbbbbbbb.....
...accccccb.....
...accccccb.....
...acckkccb.....
..3333333333....
..22222222221...
...1......1.....
...1......1.....
"""


def beehive(ramp: str, frame: int) -> np.ndarray:
    """A painted box hive with a flat lid, and a bee or two."""
    r = RAMP[ramp]
    img = small(HIVE, WOOD | {"a": r[3], "c": r[2], "b": r[1], "k": r[0]}, dx=1, dy=1)
    ground_shadow(img, 9, 14.6, 6, 1.4)
    for x, y in (((14, 4), (1, 9)), ((15, 3), (2, 10)), ((14, 2), (1, 11)), ((13, 3), (0, 10)))[frame]:
        pixel.put(img, x, y, RAMP["signal"][2])
        pixel.put(img, min(x + 1, 15), y, "#4a3020")
    return img


def ladder() -> np.ndarray:
    f = Yard(1, 3)
    a, b = f.limb([(3, 46), (6.6, 4)], [2.4, 2], "wood"), f.limb([(12.4, 46), (9.4, 4)], [2.4, 2], "wood")
    rungs = [f.limb([(6.3 - k * 0.42, 8 + k * 5), (9.7 + k * 0.36, 8 + k * 5)], [1.8, 1.8], "wood") for k in range(8)]
    return f.done(rungs + [a, b])


def bench() -> np.ndarray:
    """A bench for looking at the sea, its back toward the viewer's left."""
    f = Yard(2, 1)
    b = RAMP["bleached"]
    img = pixel.new(32, 16)
    for x in (3, 26):
        pixel.rect(img, x, 9, 3, 6, b[1])
        pixel.rect(img, x, 9, 1, 6, b[2])
    pixel.rect(img, 1, 1, 30, 3, b[2])
    pixel.rect(img, 1, 1, 30, 1, b[4])
    for x in (4, 26):
        pixel.rect(img, x, 3, 2, 4, b[1])
    pixel.rect(img, 1, 6, 30, 4, b[3])
    pixel.rect(img, 1, 6, 30, 1, b[4])
    pixel.rect(img, 1, 8, 30, 1, b[1])
    pixel.rect(img, 1, 9, 30, 1, b[2])
    return ground_shadow(pixel.outline(img, LINE), 17, 14.6, 15, 1.6)


def telescope() -> np.ndarray:
    """A brass spyglass on three legs. Somebody from the Pilots' guild oils it every spring."""
    f = Yard(2, 2)
    legs = [f.limb([(15, 16), (15, 24)], [2, 1.8], "wood"), f.limb([(15, 16), (8, 30)], [2.2, 1.8], "wood"), f.limb([(15, 16), (22, 30)], [2.2, 1.8], "wood")]
    tube = [f.limb([(20, 16.6), (24, 18.6)], [3, 3], "brass"), f.limb([(12, 12), (20, 16.6)], [4.6, 4], "brass"), f.limb([(5, 8), (12, 12)], [6, 5.4], "brass")]
    glint = f.dots([(3, 6, "#ffffff"), (3, 7, RAMP["cyan"][3]), (2, 8, RAMP["cyan"][2]), (13, 11, "#fff6c4")])
    return ground_shadow(f.done(legs + tube + [glint, f.grid("33\n22", palette.keys(**{"0123": "brass"}), 14, 16)]), 16, 30, 10, 1.6)


def cannon() -> np.ndarray:
    """The old gun of the harbor watch, green with age. Somebody has planted a poppy in its mouth."""
    f = Yard(4, 3)
    v = "verdigris"
    carriage = [f.cloth([(20, 26), (52, 30), (58, 42), (54, 45), (20, 42)], "wood", folds=[((22, 33), (54, 37))]),
                f.patch(26, 29, 3, 13, "iron"), f.patch(42, 31, 3, 13, "iron")]
    barrel = [f.limb([(9, 14), (30, 23), (50, 30)], [9, 11, 13], v, lit=2, dark=3), f.limb([(54, 31.4), (58, 32.8)], [5, 5.4], v), f.limb([(6.6, 13), (9, 14)], [11, 11], v, lit=2, dark=2)]
    r = RAMP[v]
    bands = []
    for (x, y, w) in ((19, 18.3, 11), (35, 24.8, 12.6), (46, 28.8, 13.6)):
        bands.append(f.limb([(x + 1.6, y - w / 2 + 0.6), (x - 2.4, y + w / 2 - 0.8)], [2.6, 2.6], v))
    img = pixel.new(f.w, f.h)
    mouth = ((f.xx + 0.5 - 4.4) / 2.8) ** 2 + ((f.yy + 0.5 - 12) / 4) ** 2 <= 1
    pixel.paint(img, mouth, "#173036")
    wheels = []
    for cx, cy, rad in ((46, 39, 7.4), (24, 38, 8.4)):
        wheel = pixel.new(f.w, f.h)
        w = RAMP["wood"]
        far = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
        pixel.paint(wheel, far < rad, w[2])
        pixel.paint(wheel, (far < rad) & (f.xx + f.yy < cx + cy - rad * 0.8), w[4])
        pixel.paint(wheel, (far < rad) & (f.xx + f.yy > cx + cy + rad * 0.7), w[1])
        pixel.paint(wheel, (far < rad - 2) & (far >= rad - 3), w[0])
        pixel.paint(wheel, (np.abs(f.xx + 0.5 - cx) < 1) & (far < rad - 2), w[1])
        pixel.paint(wheel, (np.abs(f.yy + 0.5 - cy) < 1) & (far < rad - 2), w[1])
        pixel.paint(wheel, far < 2.4, RAMP["iron"][2])
        pixel.paint(wheel, far < 1.2, RAMP["iron"][3])
        wheels.append(f.layer(wheel))
    poppy = f.dots([(4, 11, RAMP["macchia"][3]), (3, 10, RAMP["macchia"][3]), (3, 9, RAMP["macchia"][2]), (2, 8, RAMP["macchia"][3])])
    bloom = f.grid(".r.\nrRr\n.k.", {"r": "#d8413f", "R": "#f58561", "k": "#4d1630"}, 1, 5)
    out = f.done(carriage + [wheels[0]] + barrel + bands + [img, wheels[1], poppy, bloom])
    pixel.paint(out, (out[..., :3] == np.array(pixel.rgb(r[2]))).all(axis=2) & (chance(f.xx // 2, f.yy, 5) < 26), r[4])
    for x in (12, 13, 14, 25, 26):
        pixel.put(out, x, (45 if x < 20 else 46), RAMP["macchia"][2])
    return ground_shadow(out, 34, 45, 28, 3)


def platform() -> np.ndarray:
    """The floor of the gun platform: big worn slabs with grass in the joints. People walk over it."""
    w, h = 7 * T, 4 * T
    img = pixel.new(w, h)
    r, g = RAMP["rock"], RAMP["dry_grass"]
    yy, xx = np.mgrid[0:h, 0:w]
    rows = ((1, 13), (14, 15), (29, 16), (45, 18))
    for k, (y, tall) in enumerate(rows):
        x, n = (2, -9, -4, -12)[k], 0
        while x < w - 2:
            wide = (19, 24, 16, 22, 18)[(n + k * 2) % 5]
            a, b = max(x, 2), min(x + wide, w - 2)
            if b - a > 1:
                tone = (r[3], blend(r[3], r[2], 0.3), blend(r[3], r[2], 0.55), r[3])[(n * 3 + k) % 4]
                pixel.rect(img, a, y, b - a, tall - 1, tone)
                pixel.rect(img, a, y, b - a - 1, 1, r[4])
                pixel.rect(img, a, y, 1, tall - 1, r[4])
                pixel.rect(img, a, y + tall - 2, b - a, 1, r[2])
                pixel.rect(img, b - 1, y, 1, tall, r[1])
                pixel.rect(img, a, y + tall - 1, b - a, 1, r[1])
                if (n + k) % 3 == 0:
                    for i in range(5):
                        pixel.put(img, a + 5 + i, y + 4 + (i + 1) // 2, r[2])
            x += wide
            n += 1
    seams = (img[..., :3] == np.array(pixel.rgb(r[1]))).all(axis=2) & (img[..., 3] > 0)
    tuft = seams & (chance(xx // 2, yy, 13) < 60)
    pixel.paint(img, tuft, g[1])
    pixel.paint(img, pixel.shift(tuft, 0, -1) & (img[..., 3] > 0) & (chance(xx, yy, 2) < 130), g[3])
    # A ragged rim: stones missing at the corners.
    for x, y, n in ((0, 0, 6), (w - 7, 0, 7), (0, h - 5, 5), (w - 9, h - 4, 9)):
        img[y:y + 4, x:x + n] = 0
    pixel.paint(img, (img[..., 3] == 0) & pixel.shift(img[..., 3] > 0, 0, 1), g[0])
    return img


def parapet() -> np.ndarray:
    """A piece of the breastwork around the gun, two tiles long."""
    f = Yard(2, 2)
    img = pixel.new(32, 32)
    stones(img, f.box(1, 10, 30, 21), 7, 10, 2)
    r = RAMP["rock"]
    pixel.rect(img, 1, 6, 30, 1, r[4])
    pixel.rect(img, 1, 7, 30, 3, r[3])
    pixel.rect(img, 1, 10, 30, 1, r[1])
    for x in (10, 21):
        pixel.rect(img, x, 7, 1, 3, r[1])
    for x, y in ((3, 30), (4, 30), (5, 29), (24, 30), (25, 30), (26, 29), (27, 30)):
        pixel.put(img, x, y, RAMP["macchia"][3])
        pixel.put(img, x, y + 1, RAMP["macchia"][2])
    return ground_shadow(pixel.outline(img, LINE), 18, 30.6, 15, 1.2)


def orchard_hut() -> np.ndarray:
    """Where the pickers keep their baskets: rough stone, washed ocher, vines on the wall. Shut."""
    f = House(5, 5)
    vine = pixel.new(f.w, f.h)
    g = RAMP["orange_leaf"]
    for x, y, n in ((61, 42, 26), (64, 44, 20), (57, 42, 12), (67, 45, 14), (52, 41, 6)):
        for k in range(n):
            px = x + (k // 3) % 2
            pixel.put(vine, px, y + k, g[2] if k % 3 else g[3])
            pixel.put(vine, px + 1, y + k, g[1])
            if k % 4 == 1:
                pixel.put(vine, px - 1, y + k, g[3])
            if k % 7 == 5:
                pixel.put(vine, px, y + k, RAMP["coral_pink"][2])
    a = RAMP["amber"]
    fruit = {"o": a[2], "O": a[3], "Y": a[2], "d": a[1]}
    return f.done([
        f.chimney(56, 4, 9, 20),
        f.limewashed([(9, 40), (71, 40), (71, 77), (9, 77)], 5, "plaster", 2),
        f.slope([(13, 14), (67, 14), (76, 43), (4, 43)]),
        f.shut_door(33, 55, "paint_teal", 22, 14, "wood"),
        f.window(16, 52, 10, 10, "paint_teal", frame="wood"),
        vine,
        f.barrel(58, 68),
        f.grid(ORANGE, fruit, 16, 73), f.grid(ORANGE, fruit, 21, 74), f.grid(ORANGE, fruit, 18, 70),
    ], (44, 77.4, 36, 2.4))


def tent(ramp: str, stripes: bool) -> np.ndarray:
    """A bandit's tent, sewn from whatever sails blew ashore."""
    f = Yard(4, 3)
    r = RAMP[ramp]
    c = RAMP["sailcloth"]
    left = pixel.poly(64, 48, [(31, 8), (33, 8), (25, 45), (3, 45)])
    right = pixel.poly(64, 48, [(31, 8), (34, 8), (61, 45), (25, 45)])
    img = pixel.new(64, 48)
    pixel.paint(img, right, c[2])
    along = (f.xx + 0.5 - 32 - (f.yy - 8) * 0.2) / np.maximum(f.yy - 7, 1)
    if stripes:
        pixel.paint(img, right & (np.floor((along + 2) * 5) % 2 == 0), r[2])
        pixel.paint(img, right & (np.floor((along + 2) * 5) % 2 == 0) & (f.yy % 9 == 4), r[1])
    pixel.paint(img, right & (np.floor((along + 2) * 5) != np.floor((np.roll(along, -1, axis=1) + 2) * 5)), c[1] if not stripes else r[1])
    pixel.paint(img, right & (f.yy > 41), c[1])
    opening = pixel.poly(64, 48, [(32, 11), (33, 11), (38, 45), (17, 45)])
    pixel.paint(img, left, r[2] if not stripes else c[3])
    pixel.paint(img, opening, DARK)
    pixel.paint(img, opening & (f.yy > 38) & (f.xx > 20), "#4a3a40")
    flap = pixel.poly(64, 48, [(32, 9), (24, 45), (14, 45), (20, 30)])
    pixel.paint(img, flap, c[3] if stripes else r[3])
    pixel.paint(img, flap & (f.xx + f.yy * 0.4 > 38), c[2] if stripes else r[2])
    pixel.paint(img, right & ~pixel.shift(right, -1, 0), c[1])
    layers = [f.limb([(32.5, 12), (32.5, 1)], [2.4, 2], "wood"), f.rope((32, 8), (1, 46), 0), f.rope((33, 8), (63, 46), 0), f.layer(img),
              f.patch(44, 26, 7, 6, "slate" if stripes else "paint_teal"), f.dots([(45, 25, c[4]), (47, 25, c[4]), (49, 25, c[4]), (43, 28, c[4]), (43, 30, c[4])])]
    return ground_shadow(f.done(layers), 34, 45.4, 30, 2.4)


FIRES = ["""
.......y........
......yY........
.....yYYy.......
.....oYYyo......
....oyYWYo......
....oyWWYyo.....
....ooyYyoo.....
""", """
........y.......
.....y..Yy......
.....yyYYy......
.....oYYYo......
....oyWYYyo.....
....oyWWYyo.....
.....oyYyoo.....
""", """
......y.........
......Yy........
.....yYY.y......
....oyYYyo......
....oYYWYo......
...ooyWWYyo.....
....ooyYyo......
""", """
.......yy.......
.....y.Yy.......
.....yYYy.......
....oyYYYo......
....oyYWYyo.....
....oYWWYyo.....
.....oyYyo......
"""]
EMBERS = "..3221.3221.....\n.s32212221221s..\nsS.21111121.sSs.\n.sSssSSssSSss...\n..ssss.ssss....."


def campfire() -> np.ndarray:
    return small(EMBERS, WOOD | {"s": RAMP["iron"][1], "S": RAMP["iron"][3]}, dy=10)


def flames(frame: int) -> np.ndarray:
    a = RAMP["amber"]
    rows = FIRES[frame].strip("\n")
    return small(rows, {"o": a[1], "y": a[2], "Y": a[3], "W": a[4]}, dy=5, line=False)


def fire_shine(frame: int) -> np.ndarray:
    """What a fire or a lamp throws on the ground at night: loose grains of warm light."""
    w, h = 48, 32
    yy, xx = np.mgrid[0:h, 0:w]
    far = steady.hypot((xx + 0.5 - 24) / 23, (yy + 0.5 - 16) / 15) + (0, 0.03, 0.0, -0.03)[frame]
    a = RAMP["amber"]
    img = pixel.new(w, h)
    wide = (xx % 4 == 0) & (yy % 4 == 0) | (xx % 4 == 2) & (yy % 4 == 2)
    pixel.paint(img, (far < 1) & wide, blend(a[0], RAMP["umber"][2], 0.4))
    pixel.paint(img, (far < 0.76) & (xx % 2 == 0) & (yy % 2 == 0), blend(a[0], a[1], 0.45))
    pixel.paint(img, (far < 0.5) & ((xx + yy) % 2 == 0) & (yy % 2 == 0), a[1])
    pixel.paint(img, (far < 0.3) & ((xx + yy) % 2 == 0), blend(a[1], a[2], 0.4))
    return img


BAR_SIGN = """
..44444444444444444444444...
.4333333333333333333333333..
.43rrr3rrrr3r333r3333yyy33..
.433r33r33r3r333r333yYYYy3..
.433r33r33r3r333r333yYkYy31.
.433r33r33r3r333r333yYYYy31.
.433r33rrrr3rrr3rrr33yyy331.
.4333333333333333333333333..
..1111111111111111111111111.
"""


def toll_sign() -> np.ndarray:
    """The bandits' sign: TOLL and a coin, painted by somebody who ran out of patience."""
    f = Yard(2, 3)
    ink = OLD | {"r": RAMP["red"][2], "y": RAMP["brass"][1], "Y": RAMP["brass"][3], "k": RAMP["brass"][1]}
    drips = f.dots([(6, 24, RAMP["red"][2]), (6, 25, RAMP["red"][2]), (14, 24, RAMP["red"][1])])
    tag = f.grid("333333333333333333\n322322322223223222\n211111111111111111", WOOD, 8, 28)
    return ground_shadow(f.done([f.limb([(15, 46), (15.6, 10)], [4.4, 4], "wood", dark=2), f.grid(BAR_SIGN, ink, 2, 14), drips, tag]), 17, 45.6, 7, 1.6)


def toll_bar(shut: bool) -> np.ndarray:
    """Two posts and a striped plank across the road, with a tin can for a bell."""
    f = Yard(3, 3)
    r, c = RAMP["red"], RAMP["cream"]
    posts = [f.limb([(5, 46), (5, 24)], [5, 4.6], "wood", dark=2), f.limb([(43, 46), (43, 26)], [5, 4.6], "wood", dark=2)]
    a, b = ((3, 31), (45, 30)) if shut else ((5, 33), (15, 2))
    plank = f.limb([a, b], [6, 6], "cream", dark=0)
    solid = plank[..., 3] == 255
    along = (f.xx - f.yy) if shut else (f.yy + f.xx)
    pixel.paint(plank, solid & (along % 14 < 7), r[2])
    pixel.paint(plank, solid & (along % 14 < 7) & ~pixel.shift(solid, 0, 1), r[3])
    pixel.paint(plank, solid & ~pixel.shift(solid, 0, -1), r[1])
    pixel.paint(plank, solid & (along % 14 >= 7) & ~pixel.shift(solid, 0, -1), c[1])
    can = f.grid("..k..\n.kkk.\n.SSs.\n.Sss.\n.sss.", {"k": RAMP["iron"][1], "S": RAMP["steel"][3], "s": RAMP["steel"][1]}, 24 if shut else 8, 33 if shut else 18)
    rope = f.limb([(2.6, 32), (7.6, 33)], [3, 3], "canvas")
    return ground_shadow(f.done(posts + [plank, can, rope]), 25, 45.6, 22, 1.4)


def loot() -> np.ndarray:
    """A bandit's idea of savings: an open chest of other people's spoons."""
    f = Yard(2, 1)
    b = RAMP["brass"]
    pile = f.grid("...Y..Y....\n..yYyyYyY..\n.yYyYyyYyY.\nyyYyyYyyYyy", {"y": b[2], "Y": b[3]}, 15, 9)
    sack = f.cloth([(3, 14), (2, 8), (6, 4), (5, 1), (10, 1), (9, 4), (14, 8), (13, 14)], "canvas", folds=[((5, 6), (4, 12))])
    return ground_shadow(f.done([pile, sack, f.dots([(27, 13, b[3]), (29, 14, b[2]), (6, 3, RAMP["red"][2]), (7, 3, RAMP["red"][2]), (8, 3, RAMP["red"][2]), (9, 3, RAMP["red"][2])])]), 16, 14.6, 14, 1.4)


# On the water --------------------------------------------------------------------------------------

def buoy(ramp: str, frame: int) -> np.ndarray:
    r = RAMP[ramp]
    bob = (0, 1, 1, 0)[frame]
    rows = "......k.....\n.....kkk....\n......k.....\n....aabb....\n...aabbbc...\n...cwwwwd...\n...aabbbc...\n....abbc...."
    img = small(rows, {"a": r[3], "b": r[2], "c": r[1], "k": RAMP["iron"][1], "w": "#fffaf0", "d": "#b4a9b4"}, dx=2, dy=3 + bob)
    w = RAMP["harbor_shallow"]
    x, n = (3, 11) if bob else (4, 9)
    pixel.rect(img, x, 13, n, 1, w[4])
    pixel.rect(img, x + 2, 14, n - 3, 1, w[3])
    return img


def rowboat(frame: int) -> np.ndarray:
    """A rowboat tied up beside the boardwalk. It moves with the water."""
    f = Yard(3, 2)
    w = RAMP["harbor_shallow"]
    outer = pixel.poly(48, 32, [(2, 11), (8, 8), (38, 8), (46, 12), (42, 20), (34, 24), (12, 24), (5, 19)])
    inner = pixel.poly(48, 32, [(6, 12), (10, 10), (37, 10), (42, 13), (39, 17), (32, 19), (13, 19), (8, 17)])
    img = pixel.new(48, 32)
    t, c = RAMP["paint_teal"], RAMP["bleached"]
    pixel.paint(img, outer, t[2])
    pixel.paint(img, outer & (f.yy > 21), t[1])
    pixel.paint(img, outer & ~pixel.shift(outer, 0, 1), c[4])
    pixel.paint(img, pixel.grow(inner) & outer, c[3])
    pixel.paint(img, inner, RAMP["wood"][1])
    pixel.paint(img, inner & (f.yy > 15), RAMP["wood"][2])
    for x in (14, 25, 34):
        pixel.paint(img, inner & (f.xx >= x) & (f.xx < x + 4), c[3])
        pixel.paint(img, inner & (f.xx == x + 3), c[1])
    layers = [f.layer(img), f.limb([(8, 14), (41, 16)], [1.8, 1.8], "wood"), f.limb([(39, 15.6), (45, 17)], [3.6, 3], "wood")]
    out = pixel.move(f.done(layers), 0, (0, 1, 1, 0)[frame])
    for x, n in ((3, 9), (15, 14), (33, 10)):
        x += (0, 1, 2, 1)[frame]
        pixel.rect(out, x, 26, n, 1, w[4])
        pixel.rect(out, x + 2, 27, n - 2, 1, w[3])
    return out


def mooring_post(bird: int | None) -> np.ndarray:
    """A thick post for ropes. With `bird` a gull sits on it."""
    f = Yard(1, 2)
    layers = [f.limb([(8, 29), (8, 18)], [6.4, 6], "bleached", dark=2), f.limb([(5, 24), (11, 24)], [2.6, 2.6], "canvas"), f.limb([(5, 21.6), (11, 21.6)], [2.4, 2.4], "canvas")]
    out = f.done(layers)
    pixel.paint(out, pixel.disc(16, 32, 8, 17, 3) & (f.yy < 19), RAMP["bleached"][4])
    w = RAMP["harbor_shallow"]
    pixel.rect(out, 3, 30, 10, 1, w[4])
    pixel.rect(out, 5, 31, 8, 1, w[3])
    if bird is not None:
        pixel.over(out, gull(GULL_CALL[bird], w=16, h=32, dx=2)[13:], 0, 0)
    return out


# Lamps ---------------------------------------------------------------------------------------------

def lamp_post() -> np.ndarray:
    f = Yard(1, 2)
    return ground_shadow(f.done([f.limb([(5, 30), (5, 6)], [3.4, 2.8], "bleached"), f.limb([(5, 7), (11, 6.4)], [2, 2], "iron"), f.lamp(8, 8)]), 7, 30, 6, 1.4)


def lamp_light() -> np.ndarray:
    """Only the flame and the glass of `lamp_post`, for the night."""
    f = Yard(1, 2)
    f.lamp(8, 8)
    out = f.glow.copy()
    a = RAMP["amber"]
    for x, y in ((10, 7), (8, 9), (12, 9), (7, 11), (13, 11), (10, 14)):
        if not out[y, x, 3]:
            pixel.put(out, x, y, a[1])
    return out


def horizon() -> np.ndarray:
    """What one sees from the edge of the hills: the open sea, small sails, and on the clear side the
    green back of Mistwood under its own cloud. 640 pixels wide, cut into three objects."""
    w, h = 640, 80
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    sky = ["#6fb4cf", "#8fc8d8", "#b4dbde", "#d9ebdc", "#f3f0d8"]
    sea = RAMP["harbor_deep"]
    for i, (color, y) in enumerate(zip(sky, (0, 9, 18, 26, 33))):
        pixel.rect(img, 0, y, w, h - y, color)
        if i:
            pixel.paint(img, (yy == y - 2) & (xx % 4 == 0), color)
            pixel.paint(img, (yy == y - 1) & (xx % 2 == 1), color)
    # Long low clouds.
    for cx, cy, rx, ry in ((60, 25, 46, 3), (96, 22, 30, 4), (210, 29, 38, 2.4), (352, 13, 60, 4), (392, 10, 34, 5), (520, 24, 54, 3), (560, 21, 30, 4), (612, 28, 36, 2)):
        m = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 + (chance(xx // 4, yy // 2, 6) / 255 - 0.5) * 0.35 <= 1
        pixel.paint(img, m, "#fbf4e2")
        pixel.paint(img, m & (yy > cy + 0.5), "#e6e6dc")
    line = 38
    # Mistwood: two soft mountains with trees along their edge, its foot lost in mist.
    peaks = curve([(300, 42), (322, 35), (344, 24), (362, 17), (378, 21), (396, 15), (414, 22), (440, 31), (470, 36), (492, 42)], w, 99)
    jag = np.array([0, 1, 0, 2, 1, 0, 1, 2, 0, 1, 1, 0, 2, 1])[np.arange(w) % 14]
    far, near = "#7fa7a0", "#5f9183"
    top = np.round(peaks) + jag
    pixel.paint(img, (yy >= top) & (yy < line + 1), far)
    pixel.paint(img, (yy >= top + 3 + ((xx * 7) % 5)) & (yy < line + 1), near)
    front = curve([(330, 42), (352, 34), (380, 30), (404, 33), (430, 36), (456, 42)], w, 99)
    pixel.paint(img, (yy >= np.round(front) + jag) & (yy < line + 1), "#4c7d70")
    for y, n in ((36, 3), (33, 6), (29, 9)):
        pixel.paint(img, (np.abs(yy - y) < 1) & (yy < line + 1) & (yy >= top) & ((xx // 9 + y) % n < 2), "#d9e6da")
    pixel.paint(img, (yy >= line - 2) & (yy < line + 1) & (xx > 292) & (xx < 500) & (chance(xx // 3, yy, 8) < 200), "#d3e3da")
    # The Sun-bird's cloud: mist that never leaves the island.
    for cx, cy, rx, ry in ((372, 14, 30, 2.4), (402, 11, 22, 2.4), (350, 20, 18, 1.6)):
        m = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1
        pixel.paint(img, m & ((xx + yy) % 5 > 0), "#eef1e2")
    # The sea, darker toward the viewer, with a path of light on it.
    for i, (color, y) in enumerate((("#9fcfd6", line + 1), (sea[3], line + 4), (blend(sea[2], sea[3], 0.5), line + 10), (sea[2], line + 18), (blend(sea[2], sea[1], 0.4), line + 28))):
        pixel.rect(img, 0, y, w, h - y, color)
        if i:
            pixel.paint(img, (yy == y - 1) & (xx % 3 == 0), color)
    water = yy > line + 3
    dash = chance((xx + yy * 5) // (3 + (yy - line).clip(0) // 9), yy, 12)
    pixel.paint(img, water & (dash < 14) & (yy % 2 == 0), sea[4])
    pixel.paint(img, water & (dash > 246) & (yy % 2 == 0), sea[1])
    pixel.paint(img, water & (np.abs(xx - 150 - (yy - line) * 0.3) < 3 + (yy - line) * 0.7) & (dash < 90) & (yy % 2 == 1), "#f6efc9")
    # Sails.
    for x, y, tall, color in ((92, 44, 7, "#fffaf0"), (102, 43, 5, "#fbe17c"), (232, 47, 9, "#f5a37c"), (546, 46, 8, "#fffaf0"), (566, 43, 5, "#fffaf0"), (28, 52, 11, "#fffaf0")):
        for k in range(tall):
            pixel.rect(img, x, y - tall + k, 1 + k * 2 // 3, 1, color)
        pixel.rect(img, x - 2, y, tall // 2 + 5, 1, "#4d3b45")
        pixel.rect(img, x - 1, y + 1, tall // 2 + 3, 1, "#d8efe8")
    # The brink: rock lip and grass, over which one looks.
    r, g = RAMP["copper_rock"], RAMP["dry_grass"]
    lip = 71 + np.round(1.6 * steady.sin(xx * 0.05) + 1.2 * steady.sin(xx * 0.13 + 1) + (chance(xx // 6, 0 * yy, 4) / 255) * 2)
    pixel.paint(img, yy >= lip - 1, r[0])
    pixel.paint(img, yy >= lip, r[3])
    pixel.paint(img, yy == lip, r[4])
    pixel.paint(img, (yy >= lip + 2) & (chance(xx // 7, 0 * yy, 9) < 120), r[2])
    blade = lip + 3 - (chance(xx, 0 * yy, 14) % 4)
    pixel.paint(img, yy >= blade + 1, g[1])
    pixel.paint(img, yy >= blade + 2, g[3])
    return img


# The page ------------------------------------------------------------------------------------------

def build() -> Page:
    page = Page()
    page.animated("deep", land.DEEP)
    page.animated("shallow", land.SHALLOW)
    page.new_row()
    page.ground("sand", land.SAND)
    page.ground("grass", coast.GRASS)
    page.ground("road", coast.ROAD)
    page.new_row()
    page.ground("pier", [coast.boards(v) for v in (0, 0, 3, 0, 1, 0, 2, 3, 0, 0, 4, 0)])
    page.new_row()
    page.ground("cliff", [coast.copper(v) for v in (0, 1, 2, 3, 4, 0, 1, 5)])
    page.ground("cliff_top", coast.CLIFF_TOP)
    page.ground("stairs", [land.steps()])
    page.ground("thicket", land.THICKET)
    page.edge("shallow/deep", land.reef_edge, 4)
    page.edge("sand/shallow", land.sand_by_water, 4)
    page.edge("grass/sand", land.grass_on_sand)
    page.edge("road/grass", land.road_in_grass)
    page.edge("road/sand", land.road_on_sand)
    page.edge("cliff_top/grass", land.cliff_rim)
    page.same_edge("cliff_top/cliff", "cliff_top/grass")
    page.edge("thicket/grass", land.hedge)
    page.edge("cliff/grass", land.cliff_foot("grass"))
    page.edge("cliff/sand", land.cliff_foot("sand"))
    page.edge("pier/shallow", coast.boardwalk_side)
    for other in ("deep", "sand", "grass", "road"):
        page.same_edge("pier/" + other, "pier/shallow")
    page.edge("shallow/pier", coast.under_boards("shallow"), 4)
    page.edge("deep/pier", coast.under_boards("deep"), 4)

    page.thing("palm", [[palm(f) for f in range(4)]])
    page.new_row()
    page.thing("orange_tree", orange_tree(False))
    page.thing("orange_tree_b", orange_tree(True))
    page.thing("olive_tree", olive_tree(0))
    page.thing("olive_tree_b", olive_tree(1))
    page.thing("cypress", cypress())
    page.thing("ladder", ladder())
    page.thing("broom", broom())
    page.new_row()
    page.thing("wreck_big", wreck_big())
    page.thing("wreck_ribs", wreck_ribs())
    page.new_row()
    page.thing("wreck_hollow", wreck_hollow())
    page.thing("wreck_bow", wreck_bow())
    page.thing("toll_sign", toll_sign())
    page.thing("boulder", boulder())
    page.new_row()
    page.thing("wreck_hollow_front", wreck_hollow_front())
    page.thing("stone_wall", stone_wall(""))
    page.thing("stone_wall_left", stone_wall("l"))
    page.thing("stone_wall_right", stone_wall("r"))
    page.new_row()
    page.thing("tent", tent("red", True))
    page.thing("tent_b", tent("dusk", False))
    page.thing("cannon", cannon())
    page.new_row()
    page.thing("toll_bar", [[toll_bar(True)], [toll_bar(False)]], ["shut", "open"])
    page.thing("orchard_hut", orchard_hut())
    page.thing("cannon_platform", platform())
    page.new_row()
    page.thing("orange_cart", orange_cart())
    page.thing("crates", crates())
    page.thing("barrels", barrels())
    page.thing("telescope", telescope())
    page.thing("parapet", parapet())
    page.thing("lamp_post", lamp_post())
    page.thing("lamp_light", lamp_light())
    page.info["objects"]["lamp_light"]["glow"] = True
    page.thing("signpost", small(SIGNPOST, OLD | {"g": RAMP["macchia"][3]}, 1, 2, 0, 9))
    page.thing("sign", small(SIGN, OLD | {"g": RAMP["macchia"][3]}, 1, 2, 0, 18))
    page.new_row()
    page.thing("fire_shine", [[fire_shine(f) for f in range(4)]])
    page.info["objects"]["fire_shine"]["glow"] = True
    page.new_row()
    page.thing("rowboat", [[rowboat(f) for f in range(4)]])
    page.thing("mooring_gull", [[mooring_post(f) for f in range(4)]])
    page.new_row()
    page.thing("rock", rock(cay.ROCK))
    page.thing("rock_b", rock(cay.ROCK_B))
    page.thing("fence", fence())
    page.thing("flowers", small(POPPIES, {"r": "#d8413f", "R": "#f58561", "k": "#4d1630", "g": RAMP["macchia"][2], "y": RAMP["signal"][2], "Y": RAMP["signal"][3]}, line=False))
    page.thing("flowers_b", small(THISTLE, {"p": "#955390", "P": "#c78abb", "g": RAMP["macchia"][2], "w": "#fffaf0", "y": RAMP["signal"][2]}, line=False))
    page.thing("crate", crate())
    page.thing("orange_basket", orange_basket())
    page.thing("bench", bench())
    page.thing("driftwood", driftwood(0))
    page.thing("driftwood_b", driftwood(1))
    page.thing("loot", loot())
    page.new_row()
    page.thing("tall_grass", [[dune_grass(f) for f in range(4)]])
    page.thing("campfire", campfire())
    page.thing("campfire_flames", [[flames(f) for f in range(4)]])
    page.info["objects"]["campfire_flames"]["glow"] = True
    page.thing("mooring_post", mooring_post(None))
    page.new_row()
    for name, ramp in (("beehive", "signal"), ("beehive_b", "paint_coral"), ("beehive_c", "paint_teal")):
        page.thing(name, [[beehive(ramp, f) for f in range(4)]])
    page.new_row()
    page.thing("buoy", [[buoy("red", f) for f in range(4)]])
    page.thing("buoy_b", [[buoy("signal", f) for f in range(4)]])
    with other_ramps(shallow="harbor_shallow"):
        page.thing("coral", [[cay.coral(cay.CORAL, "coral_pink", f) for f in range(4)]])
        page.thing("coral_b", [[cay.coral(cay.CORAL_B, "coral_gold", f) for f in range(4)]])
        page.new_row()
        page.thing("grey_coral", cay.coral(cay.CORAL, "static"))
    page.thing("chest", [[cay.chest(cay.CHEST_CLOSED)], [cay.chest(cay.CHEST_OPEN)]], ["closed", "open"])
    s = RAMP["gold_sand"]
    sand = {"0": s[0], "1": s[1], "2": s[2], "3": s[4]}
    page.thing("dig_spot", [[small(cay.DIG_COVERED, sand, dy=2, line=False)], [small(cay.DIG_DUG, sand, dy=2, line=False)]], ["covered", "dug"])
    page.thing("sparkle", [[cay.sparkle(f) for f in range(4)]])
    page.new_row()
    view = horizon()
    page.thing("horizon_west", view[:, :256])
    page.thing("horizon_mistwood", view[:, 256:512])
    page.thing("horizon_east", view[:, 512:])
    few_colors(page)
    return page


if __name__ == "__main__":
    build().save("port_brass")
