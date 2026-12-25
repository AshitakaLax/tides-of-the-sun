"""Gullrest: houses made from ships turned over, figureheads for street signs, gulls on everything, and the
yard of Mags Bellamy. All of it stands on the ground of `port_brass`.

Wood is bleached grey, and one part of each house is painted very bright. `<name>_lights` is what shines
in its windows at night: it has the size of the house and goes to the same place.
"""

from __future__ import annotations

import math

import numpy as np

import make_tiles_verbena as cay
import palette
import pixel
import steady
from houses import blend
from make_tiles_port_brass import DARK, LINE, OLD, WOOD
from make_tiles_verbena import small
from shipwright import (GULL_CALL, GULL_SIT, GULL_STAND, RAMP, Yard, chance, crown, curve, few_colors, ground_shadow, gull)
from tiles import T, Page

B, TAR, RUST, SIGNAL, CLOTH = (RAMP[n] for n in ("bleached", "tar", "rusty", "signal", "sailcloth"))


def tint(layer: np.ndarray, where: np.ndarray, ramp: str, old: int = 210) -> None:
    """Paints over wood that is already drawn: its light and dark places stay, and some paint is gone."""
    r = RAMP[ramp]
    solid = where & (layer[..., 3] == 255)
    yy, xx = np.mgrid[0:layer.shape[0], 0:layer.shape[1]]
    keep = chance(xx // 2, yy // 2, 77) < old
    light = layer[..., :3].astype(int).sum(axis=2)
    for low, high, shade in ((0, 300, r[0]), (300, 450, r[1]), (450, 590, r[2]), (590, 800, r[3])):
        pixel.paint(layer, solid & keep & (light >= low) & (light < high), shade)


# Houses --------------------------------------------------------------------------------------------

def pipe(f: Yard, x: int, y: int, h: int) -> list[np.ndarray]:
    """A stovepipe with a hat."""
    return [f.limb([(x, y + h), (x, y + 3)], [4, 4], "rusty", dark=2), f.grid(".4444444.\n321111110\n.2222221.", palette.keys(**{"01234": "rusty"}), x - 4, y)]


def house_broad() -> Yard:
    """A fishing boat turned over, seen from the side. Blue door."""
    f = Yard(6, 5)
    hull = f.hull_side([(5, 41), (12, 24), (28, 14), (50, 11), (72, 15), (86, 26), (92, 41)], [(3, 46), (20, 42.5), (48, 41), (76, 42.5), (93, 46)], 6, "bleached", 3)
    f.barnacles(hull, [(24, 22, 6), (66, 20, 8)], 4)
    layers = pipe(f, 70, 2, 16) + [
        f.stilts(10, 86, 69, [12, 28, 66, 81], "bleached"),
        f.planks([(12, 38), (84, 38), (84, 69), (12, 69)], "bleached", 8, 5),
        hull,
        f.beam([(4, 43), (12, 23.5), (28, 13), (50, 10), (72, 14), (86, 25), (93, 43)], 3, "tar"),
        f.beam([(2, 46.4), (20, 43), (48, 41.4), (76, 43), (94, 46.4)], 3.4, "bleached"),
        f.open_door(41, 47, "blue", 23, 14, "bleached"),
        f.porthole(24, 56, 5, "brass"), f.porthole(71, 56, 5, "brass"),
        f.hull_side([(35, 47), (41, 43.6), (48, 42.6), (55, 43.6), (61, 47)], [(34, 49), (48, 46), (62, 49)], 1, "blue", 1),
        f.patch(55, 23, 9, 7, "rusty"),
        f.steps(40, 70, 16, "bleached"),
        f.lamp(57, 48),
    ]
    f.shining(47, 52, 6, 17)
    f.picture = f.done(layers)
    return f


def house_bow() -> Yard:
    """Half a ship standing on her torn end: her bow is the gable, her stem the ridge. Red door."""
    f = Yard(5, 6)
    hull = f.hull_end(40, 6, 86, 35, 6, "bleached", 6, 0.55)
    f.barnacles(hull, [(24, 48, 7), (57, 58, 7)], 9)
    stem = f.beam([(40, 3), (40.6, 24), (40, 44)], 4, "tar")
    door = f.open_door(33, 60, "red", 26, 15, "bleached")
    hood = f.hull_side([(27, 59), (33, 54), (40.5, 52), (48, 54), (54, 59)], [(26, 62), (40, 59), (55, 62)], 2, "red", 1)
    f.lamp(52, 62)
    f.shining(39, 65, 7, 20)
    f.picture = f.done(pipe(f, 58, 14, 34) + [
        f.stilts(4, 76, 85, [6, 22, 56, 71], "bleached"), hull, stem,
        f.porthole(40, 40, 6, "brass"), f.porthole(19, 66, 4.4, "brass"), f.porthole(62, 66, 4.4, "brass"),
        door, hood, f.steps(32, 86, 17, "bleached"), f.lamp(51, 62),
        f.net([(12, 74), (28, 72), (27, 84), (10, 85)], [(13, 78), (20, 81)])])
    return f


STERN_WINDOW = """
.44444444.
.4ggg1ggg4
.4gGg1gGg4
.4Ggg1Ggg4
.41111111.
.4ggg1ggg4
.4gGg1gGg4
.4Ggg1Ggg4
.41111111.
"""


def house_stern() -> Yard:
    """The stern of a galleon, cut off and set down on posts, with a sail for a roof. Its row of cabin
    windows is painted green-blue, and both of its great lanterns still hang."""
    f = Yard(6, 6)
    w, h = f.w, f.h
    body = f.hull_side([(8, 32), (48, 28), (87, 32)], [(17, 80), (48, 83), (78, 80)], 9, "bleached", 8)
    mask = pixel.poly(w, h, [(8, 32), (48, 28), (88, 32), (86, 54), (80, 80), (15, 80), (9, 54)])
    body[~mask] = 0
    body = f.layer(np.where((body[..., 3:] == 255), body, 0).astype(np.uint8))
    roof = f.drape([(12, 14), (48, 7), (84, 14), (92, 33), (74, 31), (62, 34), (48, 30), (33, 34), (20, 31), (4, 33)], "sailcloth", 4, 2)
    seam = f.dots([(x, 20 + abs(x - 48) // 9, CLOTH[1]) for x in range(18, 80, 3)])
    gallery = pixel.new(w, h)
    p = RAMP["paint_teal"]
    band = f.box(12, 38, 72, 16)
    pixel.paint(gallery, band, p[2])
    pixel.paint(gallery, band & (f.yy < 40), p[3])
    pixel.paint(gallery, band & (f.yy > 51), p[1])
    windows = pixel.new(w, h)
    for k in range(5):
        x = 14 + k * 14
        pixel.rect(windows, x, 40, 11, 11, p[0])
        pixel.rect(windows, x + 1, 41, 9, 9, "#2f7a96")
        for i, j in ((2, 6), (3, 5), (4, 4), (6, 7), (7, 6), (8, 5)):
            pixel.put(windows, x + i, 41 + j, "#8fd0d8")
        pixel.rect(windows, x + 5, 41, 1, 9, p[3])
        pixel.rect(windows, x + 1, 45, 9, 1, p[3])
        a = RAMP["amber"]
        for px in range(x + 1, x + 10):
            for py in range(41, 50):
                if px != x + 5 and py != 45:
                    pixel.put(f.glow, px, py, a[4] if (px + py) % 9 == 0 else a[3] if py < 47 else a[2])
    carving = f.dots([(x, 56 + (x // 3) % 2, B[4]) for x in range(16, 82, 3)] + [(x, 57 + (x // 3) % 2, B[1]) for x in range(16, 82, 3)])
    rudder = f.patch(45, 60, 6, 24, "rusty")
    door = f.shut_door(59, 61, "bleached", 19, 12, "wood")
    lights = []
    for x in (3, 85):
        lights += [f.limb([(x + 4, 34), (x + 4, 30)], [2, 2], "iron"), f.lamp(x + 2, 24)]
    f.picture = f.done([f.stilts(14, 82, 80, [16, 34, 58, 77], "bleached"), body, f.layer(gallery), windows, carving, rudder, door,
                        f.porthole(27, 68, 4.4, "brass"), roof, seam] + lights + [f.limb([(48, 8), (48, 2)], [2.6, 2], "wood"), f.cloth([(49, 1), (59, 3), (49, 6)], "paint_teal")])
    return f


def house_small() -> Yard:
    """Walls of hatches and crates under a rowboat painted coral pink."""
    f = Yard(5, 4)
    boat = f.hull_side([(4, 25), (14, 12), (32, 7), (50, 7), (66, 13), (76, 25)], [(2, 29), (20, 27), (40, 26), (60, 27), (78, 29)], 4, "bleached", 12)
    tint(boat, f.yy > 16, "coral_pink", 236)
    wall = f.planks([(10, 24), (70, 24), (70, 53), (10, 53)], "bleached", 6, 6)
    f.picture = f.done(pipe(f, 22, 0, 12) + [
        f.stilts(8, 72, 53, [10, 26, 50, 67], "bleached"), wall, f.patch(12, 33, 15, 12, "driftwood"), f.patch(56, 30, 12, 9, "driftwood"),
        boat, f.beam([(3, 27), (14, 11.5), (32, 6), (50, 6), (66, 12), (77, 27)], 2.6, "bleached"), f.beam([(1, 29.4), (20, 27.6), (40, 26.6), (60, 27.6), (79, 29.4)], 3, "bleached"),
        f.porthole(19, 39, 4.6, "rusty"), f.shut_door(35, 33, "bleached", 20, 13, "wood"), f.porthole(61, 43, 4.6, "brass"),
        f.steps(34, 54, 15, "bleached"), f.pot(4, 54, "coral_pink")])
    return f


def boat_shed() -> Yard:
    """Half a rowboat stood on end: a cupboard for oars, or a very small house. Orange inside."""
    f = Yard(3, 4)
    outer = pixel.poly(48, 64, [(24, 2), (33, 12), (39, 28), (41, 60), (7, 60), (9, 28), (15, 12)])
    inner = pixel.poly(48, 64, [(24, 8), (31, 17), (35, 30), (36.5, 60), (11.5, 60), (13, 30), (17, 17)])
    img = pixel.new(48, 64)
    c = RAMP["amber"]
    pixel.paint(img, outer, B[2])
    pixel.paint(img, outer & (f.xx < 20), B[3])
    pixel.paint(img, outer & (f.xx > 34), B[1])
    pixel.paint(img, outer & ~pixel.shift(outer, 1, 1), B[4])
    pixel.paint(img, inner, c[1])
    pixel.paint(img, inner & (f.xx > 20), c[2])
    pixel.paint(img, inner & (f.xx % 6 == 1), blend(c[1], c[0], 0.5))
    for y in (22, 42):
        pixel.rect(img, 12, y, 25, 3, B[2])
        pixel.rect(img, 12, y, 25, 1, B[4])
        pixel.rect(img, 12, y + 2, 25, 1, B[1])
    img[~outer] = 0
    layers = [f.layer(img), f.limb([(17, 58), (19, 20)], [1.8, 1.8], "wood"), f.limb([(19, 24), (19.4, 14)], [3.6, 3], "wood"), f.limb([(22, 58), (22.6, 26)], [1.8, 1.8], "wood"),
              f.grid(".332.\n3...2\n3...2\n3...2\n.221.", palette.keys(**{"0123": "canvas"}), 28, 28), f.barrel(26, 50), f.grid("33333\n21212\n.111.", palette.keys(**{"0123": "canvas"}), 25, 39)]
    f.picture = ground_shadow(f.done(layers), 27, 60, 18, 2)
    return f


NAME = """
#..#.#...#.#.....###...###
#..#.#...#.#.#..#..#.#...#
#..#.#...#.#.#..#..#.#..##
#..#.#...#.#.#..#..#.#...#
.##..###.#..#....##..#.###
"""


def upside_down() -> Yard:
    """The common house: the largest hull in the village, keel up, with a yellow band where the sea used to
    reach. Its name board hangs upside down too."""
    f = Yard(9, 7)
    keel = [(6, 58), (14, 36), (34, 20), (70, 13), (104, 18), (128, 32), (138, 57)]
    rail = [(4, 63), (36, 58), (72, 56), (108, 58), (140, 63)]
    hull = f.hull_side(keel, rail, 9, "bleached", 15)
    a, b = curve(keel, f.w, 999), curve(rail, f.w, -999)
    share = (f.yy + 0.5 - a) / np.maximum(b - a, 1)
    tint(hull, (share > 0.40) & (share < 0.62), "signal", 226)
    f.barnacles(hull, [(44, 26, 9), (92, 22, 9), (118, 34, 6)], 5)
    wall = f.planks([(13, 55), (131, 55), (131, 95), (13, 95)], "bleached", 8, 5)
    board = f.patch(50, 62, 44, 9, "wood")
    letters = pixel.new(f.w, f.h)
    rows = [row[::-1] for row in NAME.strip("\n").split("\n")][::-1]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                pixel.put(letters, 59 + x, 64 + y, SIGNAL[3])
    chains = [f.dots([(x, y, RAMP["iron"][3 if y % 2 else 1]) for y in range(57, 62)]) for x in (53, 90)]
    door = f.open_door(63, 72, "signal", 25, 18, "wood")
    f.lamp(56, 76), f.lamp(84, 76)
    f.shining(71, 79, 8, 17)
    f.picture = f.done(pipe(f, 108, 1, 24) + pipe(f, 30, 10, 18) + [
        f.stilts(11, 133, 96, [14, 36, 56, 86, 106, 126], "bleached"), wall, hull,
        f.beam([(5, 60), (14, 35), (34, 19), (70, 12), (104, 17), (128, 31), (139, 60)], 4, "tar"),
        f.beam([(3, 63.4), (36, 58.6), (72, 56.6), (108, 58.6), (141, 63.4)], 4, "bleached"),
        f.porthole(34, 46, 5, "brass"), f.porthole(56, 43, 5, "brass"), f.porthole(88, 43, 5, "brass"), f.porthole(110, 46, 5, "brass"),
        f.porthole(27, 79, 6, "brass"), f.porthole(45, 79, 6, "brass"), f.porthole(100, 79, 6, "brass"), f.porthole(118, 79, 6, "brass"),
        door, board, letters] + chains + [f.lamp(56, 76), f.lamp(84, 76), f.steps(62, 97, 20, "bleached"),
        f.barrel(112, 100), f.barrel(124, 101), f.pot(20, 100, "coral_gold"), f.pot(31, 100, "coral_pink")])
    return f


# Signs and saints ----------------------------------------------------------------------------------

MERMAID = """
......2222......
.....233332.....
....23sSS32.....
....2sSkSs2.....
....22sSSs......
...222.ss..s....
..222.2TT2sS....
..22.2sTTsS.....
.22..2sSSs......
..2...sSs.......
.....gGGg.......
....gGgGGg......
....GgGgGg......
....gGgGgG......
.....gGgGg......
......GgGg......
.....gGgG.......
....gGgG........
...GgGg.........
.g.gGg..........
gGggG...........
.gGg............
"""
LION = """
................
....2222222.....
...2333333322...
..233233323332..
..232sSSSs2332..
.2332SkSkS2332..
.232sSSSSSs232..
.2322SkkkS2232..
.233.sSSSs.332..
..23.2sss2.32...
..2332222233....
...2333333332...
....23sSSs332...
....2sSSSSs32...
.....sSSSSs2....
.....sSs.sSs....
.....SSs.sSS....
......ss..ss....
"""
HERON = """
................
......bb........
.....bBBb.......
yyyyyBkBb.......
.....yBBb.......
......BBb.......
......bBb.......
.......BBb......
......bBBb......
.....bBBBBb.....
....bBBwBBBb....
....BBwwBBBBb...
....BwwBBbBBB...
.....BwBbbBBBb..
......BBbbbBBB..
.......y.y..bBb.
.......y.y......
......yy.yy.....
"""


def figurehead(rows: str, ink: dict[str, str], right: bool, board: str) -> np.ndarray:
    """A figurehead on a post, with a board below that says which way: nobody here has street names."""
    f = Yard(2, 4)
    figure = f.grid(rows, ink, 7, 2)
    if right:
        figure = pixel.flip(figure)
    arrow = "..344444444443\n.3222222222221\n32211211121121\n.2222222222221\n..111111111111" if not right else "344444444443..\n1222222222223.\n12112111211223\n1222222222222.\n111111111111.."
    colors = OLD | ({"4": RAMP[board][3], "3": RAMP[board][3], "2": RAMP[board][2], "1": RAMP[board][1]})
    return ground_shadow(f.done([f.limb([(16, 60), (16, 22)], [5, 4.4], "bleached", dark=2), figure, f.grid(arrow, colors, 9, 36), f.limb([(13, 34), (19, 34)], [2.4, 2.4], "canvas")]), 18, 60, 8, 1.8)


def perpetua_shrine(frame: int) -> np.ndarray:
    """The niche of Saint Perpetua: a boat stood on end, blue inside like a night sky, with shells and
    flowers that people leave. She stands in front of it herself."""
    f = Yard(4, 4)
    outer = pixel.poly(64, 64, [(32, 1), (43, 12), (50, 28), (52, 56), (12, 56), (14, 28), (21, 12)])
    inner = pixel.poly(64, 64, [(32, 7), (40, 17), (46, 30), (47.5, 56), (16.5, 56), (18, 30), (24, 17)])
    img = pixel.new(64, 64)
    n = RAMP["blue"]
    pixel.paint(img, outer, B[2])
    pixel.paint(img, outer & (f.xx < 26), B[3])
    pixel.paint(img, outer & (f.xx > 44), B[1])
    pixel.paint(img, outer & ~pixel.shift(outer, 1, 1), B[4])
    pixel.paint(img, inner, n[1])
    pixel.paint(img, inner & (f.xx < 24 + (f.yy - 30) // 12), n[0])
    pixel.paint(img, inner & (f.yy > 44), blend(n[1], n[2], 0.5))
    for i, (x, y) in enumerate(((32, 14), (27, 21), (38, 22), (22, 32), (42, 34), (29, 30), (36, 29), (24, 42), (41, 43))):
        pixel.put(img, x, y, SIGNAL[3 if (i + frame) % 4 else 4])
        if (i + frame) % 4 == 0:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pixel.put(img, x + dx, y + dy, SIGNAL[1])
    step = pixel.new(64, 64)
    pixel.rect(step, 6, 54, 52, 2, B[4])
    pixel.rect(step, 6, 56, 52, 5, B[2])
    pixel.rect(step, 6, 60, 52, 2, B[1])
    for x in range(9, 56, 8):
        pixel.rect(step, x, 56, 1, 5, B[1])
    gifts = pixel.new(64, 64)
    for x, y, color in ((9, 52, "coral_pink"), (12, 51, "coral_gold"), (15, 52, "coral_pink"), (48, 52, "coral_gold"), (51, 51, "coral_pink"), (54, 52, "white")):
        pixel.rect(gifts, x, y, 2, 2, RAMP[color][3])
        pixel.put(gifts, x + 1, y + 1, RAMP[color][2])
        pixel.put(gifts, x, y + 2, RAMP["leaf"][2])
        pixel.put(gifts, x - 1, y + 2, RAMP["leaf"][3])
    garland = f.dots([(x, y, RAMP["leaf"][3 if x % 2 else 2]) for x, y in ((20, 14), (18, 17), (17, 20), (16, 24), (15, 28), (44, 14), (46, 17), (47, 20), (48, 24), (49, 28), (21, 12), (43, 12))]
                     + [(x, y, RAMP["coral_pink"][3]) for x, y in ((19, 16), (16, 22), (15, 26), (45, 16), (48, 22), (49, 26))])
    out = f.done([f.layer(img), garland, f.layer(step), f.layer(gifts)])
    return out


def closing_plank() -> np.ndarray:
    """One plank on two posts, and a note that says it kindly."""
    f = Yard(3, 2)
    plank = f.limb([(2, 15), (46, 14)], [7, 7], "bleached")
    note = f.grid("4444444444444\n4k4kk4k4k4444\n4444444444444\n4kk4k4kk44444\n4444444444444\n4k4kk44444444\n3333333333333", {"4": "#fbf2d8", "3": "#e4d2ad", "k": "#46506f"}, 17, 11)
    heart = f.grid("r.r\nrrr\n.r.", {"r": RAMP["red"][2]}, 26, 13, line=False)
    return ground_shadow(f.done([f.limb([(6, 30), (6, 7)], [5, 4.6], "tar", dark=1), f.limb([(42, 30), (42, 7)], [5, 4.6], "tar", dark=1), plank, f.dots([(6, 14, RAMP["iron"][3]), (42, 14, RAMP["iron"][3])]),
                                note, heart]), 26, 30, 21, 1.6)


# The stall and the boardwalk -----------------------------------------------------------------------

def lettie_stall() -> Yard:
    """Junk laid out like jewelry on black velvet, under an awning sewn from signal flags."""
    f = Yard(5, 5)
    awning = pixel.new(f.w, f.h)
    colors = ("signal", "cream", "red", "cream", "blue", "cream", "signal", "cream", "teal", "cream")
    mask = pixel.poly(f.w, f.h, [(8, 6), (72, 6), (78, 24), (2, 24)])
    lane = np.floor((f.xx + 0.5 - 40) / (32 + (f.yy - 6) * 0.33) * 5 + 5).astype(int)
    for k in range(10):
        r = RAMP[colors[k]]
        part = mask & (lane == k)
        pixel.paint(awning, part, r[2])
        pixel.paint(awning, part & (f.yy < 9), r[3])
        pixel.paint(awning, part & (f.yy > 19), r[1])
        x0 = 2 + k * 7.6
        pixel.paint(awning, ((f.xx + 0.5 - x0 - 3.8) / 3.8) ** 2 + ((f.yy + 0.5 - 24) / 5) ** 2 <= (1 if True else 0) * ((f.yy >= 24) * 1.0), r[1])
    table = pixel.new(f.w, f.h)
    pixel.rect(table, 5, 48, 70, 9, "#332f4a")
    pixel.rect(table, 5, 48, 70, 1, "#4f4b69")
    pixel.rect(table, 5, 57, 70, 15, B[2])
    for x in range(5, 75, 7):
        pixel.rect(table, x, 57, 1, 15, B[3])
        pixel.rect(table, x + 6, 57, 1, 15, B[1])
    pixel.rect(table, 5, 57, 70, 2, B[1])
    pixel.rect(table, 5, 70, 70, 2, B[1])
    b, s, v = RAMP["brass"], RAMP["steel"], RAMP["verdigris"]
    knob = f.grid(".bBb.\nbBWBb\nbBBbb\n.bbd.\n..d..\n.ddd.", {"b": b[2], "B": b[3], "W": b[4], "d": b[1]}, 36, 43)
    teapot = f.grid("....s....\n...sSs...\n.sSSSSs.s\nsSWSSSSs.\nsSSSSSs..\n.sssss...", {"s": s[1], "S": s[2], "W": s[4]}, 9, 44)
    clock = f.grid(".vvvv.\nvwwwwv\nvwkwwv\nvwkkwv\nvwwwwv\n.vvvv.\nv....v", {"v": v[2], "w": "#fbf2d8", "k": "#2f1b2e"}, 22, 43)
    spoons = f.dots([(x, y, s[3]) for x in (31, 33) for y in range(49, 55)] + [(31, 48, s[4]), (33, 48, s[4])])
    glass = f.grid(".c.\ncCc\ncCc\nccc", {"c": RAMP["cyan"][1], "C": RAMP["cyan"][3]}, 47, 46)
    wheel = pixel.new(f.w, f.h)
    far = steady.hypot(f.xx + 0.5 - 62, f.yy + 0.5 - 42)
    pixel.paint(wheel, (far < 8) & (far > 5.4), RAMP["wood"][2])
    pixel.paint(wheel, (far < 8) & (far > 5.4) & (f.xx + f.yy < 100), RAMP["wood"][3])
    for k in range(8):
        for t in np.linspace(0, 10, 21):
            pixel.put(wheel, int(62 + steady.cos(k * math.pi / 4) * t), int(42 + steady.sin(k * math.pi / 4) * t), RAMP["wood"][3 if t > 8 else 1])
    pixel.paint(wheel, far < 2, b[3])
    hang = [f.rope((20, 27), (20, 34)), f.grid("..b..\n.bBb.\n.bBb.\nbBBbb\nbbbbb", {"b": b[2], "B": b[3]}, 18, 34), f.rope((30, 28), (30, 32)),
            f.grid("rRr\nrRr\nrrr\n.r.", {"r": RUST[2], "R": RUST[3]}, 29, 32), f.rope((52, 28), (52, 31))]
    lamp = f.lamp(50, 31)
    tag = f.grid("ccccccccc\nckcckckcc\nccccccccc", {"c": "#fbf2d8", "k": "#d8413f"}, 34, 61)
    posts = [f.limb([(6, 73), (7, 16)], [3.4, 3], "bleached"), f.limb([(74, 73), (73, 16)], [3.4, 3], "bleached")]
    basket = f.grid(".333333333.\n.212121212.\n.323232323.\n..2121212..", palette.keys(**{"0123": "canvas"}), 58, 66)
    pile = f.grid("..m.M...b\n.mMmMmbBb\nmMmmMmmbm", {"m": s[1], "M": s[3], "b": b[2], "B": b[3]}, 59, 63)
    back = pixel.new(f.w, f.h)
    pixel.rect(back, 8, 24, 65, 26, DARK)
    pixel.rect(back, 8, 24, 65, 5, "#1f1a2a")
    shelf = f.dots([(x, 38, B[1]) for x in range(9, 72)])
    f.picture = ground_shadow(f.done([back, shelf] + posts + [f.layer(wheel), f.layer(table), teapot, clock, knob, spoons, glass, tag, pile, basket] + hang + [lamp, f.layer(awning)]), 42, 73, 36, 2)
    return f


def ship_bell(frame: int) -> np.ndarray:
    """The bell of some ship nobody names, in a frame of ribs. Travelers rest their story here."""
    f = Yard(2, 3)
    b = RAMP["brass"]
    lean = (0, 1, 0, -1)[frame]
    bell = "...bb...\n..bBBb..\n.bBWBBd.\n.bBWBBd.\n.bBWBBd.\n.bBBBbd.\nbBWBBBbd\nbbbbbbdd\n...dd..."
    layers = [f.beam([(6, 45), (4, 26), (8, 10), (16, 5)], 4, "bleached"), f.beam([(26, 45), (28, 26), (24, 10), (16, 5)], 4, "bleached"), f.limb([(7, 11), (25, 11)], [3.4, 3.4], "tar"),
              f.limb([(16, 12), (16 + lean * 0.5, 16)], [2, 2], "canvas"), f.grid(bell, {"b": b[2], "B": b[3], "W": b[4], "d": b[1]}, 12 + lean, 16), f.rope((16 + lean, 25), (16 - lean, 34), 0),
              f.limb([(3, 45), (29, 45)], [3.4, 3.4], "bleached")]
    return ground_shadow(f.done(layers), 18, 45.6, 14, 1.8)


def lantern_post() -> Yard:
    f = Yard(2, 4)
    f.picture = ground_shadow(f.done([f.limb([(15, 61), (15.6, 34), (15, 8)], [5, 4, 3.4], "bleached", dark=2), f.limb([(15, 11), (28, 7)], [3, 2.2], "bleached"), f.limb([(15, 21), (24, 9)], [2, 2], "bleached"),
                                      f.rope((27, 8), (27, 13)), f.lamp(25, 13), f.limb([(12.6, 40), (18, 40)], [2.4, 2.4], "canvas"), f.limb([(12.6, 43), (18, 43)], [2.4, 2.4], "canvas")]), 19, 61, 8, 1.8)
    a = RAMP["amber"]
    for x, y in ((27, 11), (23, 16), (31, 16), (24, 13), (30, 13), (24, 20), (30, 20), (27, 22)):
        pixel.put(f.glow, x, y, a[1])
    return f


def gull_roost() -> np.ndarray:
    """An old foremast with its top still on it, and a nest on every yard."""
    f = Yard(5, 7)
    nest = "2.3222232.\n.21322123.\n..222212.."
    straw = palette.keys(**{"0123": "straw"})
    layers = [f.limb([(40, 110), (40, 60), (40, 16)], [7, 6, 4], "bleached", dark=2),
              f.beam([(8, 28), (40, 25), (72, 28)], 3.6, "bleached"), f.beam([(14, 66), (40, 63), (66, 66)], 3.8, "bleached"),
              f.rope((40, 18), (9, 28), -2), f.rope((40, 18), (71, 28), -2), f.rope((12, 66), (30, 109), 2), f.rope((68, 66), (50, 109), 2),
              f.cloth([(28, 42), (52, 42), (50, 53), (30, 53)], "bleached", folds=[((34, 43), (35, 52)), ((40, 43), (40, 52)), ((46, 43), (45, 52))]),
              f.limb([(26, 42), (54, 42)], [3.4, 3.4], "bleached")]
    for x, y in ((12, 22), (56, 22), (35, 37), (18, 60), (50, 60)):
        layers.append(f.grid(nest, straw, x, y))
    out = f.done(layers)
    for x, y, rows, right in ((11, 6, GULL_SIT[0], False), (55, 6, GULL_SIT[0], True), (33, 21, GULL_STAND[0], False), (17, 44, GULL_SIT[2], False), (49, 44, GULL_CALL[2], True), (32, -1, GULL_STAND[3], False)):
        bird = gull(rows, right)
        pixel.over(out, bird, x, y + 1)
    # White traces of many years.
    solid = out[..., 3] == 255
    drip = solid & (chance(f.xx, f.yy // 6, 5) < 20) & (f.yy > 27) & (np.abs(f.xx - 40) < 4)
    pixel.paint(out, drip, B[4])
    return ground_shadow(out, 43, 109.4, 14, 2.4)


def nest_box(eggs: bool) -> np.ndarray:
    """A crate full of straw. Hundreds of gulls watch, and some of them pay rent."""
    f = Yard(1, 1)
    s = palette.keys(**{"0123": "straw"})
    layers = [f.grid("..2.32..3.2.\n.3223232232.\n232323223232", s, 2, 3)]
    if eggs:
        layers.append(f.grid(".w..w.\nwWwwWw", {"w": "#d5d8dc", "W": "#fffaf0"}, 5, 3))
    layers.append(f.grid("33333333333333\n2222122221222l\n11111111111110\n33333333333333\n2221222212222l\n11111111111110".replace("l", "1"), OLD, 1, 6))
    layers.append(f.grid("2..........2", OLD, 2, 12))
    return ground_shadow(f.done(layers), 9, 14, 7, 1.6)


# Things people hang and heap up --------------------------------------------------------------------

def laundry(frame: int) -> np.ndarray:
    """Two coats, one sock and a bedsheet that was a topsail."""
    f = Yard(5, 3)
    lean = (0, 1, 2, 1)[frame]
    posts = [f.limb([(4, 46), (4.6, 8)], [3.4, 3], "bleached"), f.limb([(75, 46), (75, 8)], [3.4, 3], "bleached")]
    line = f.rope((5, 9), (75, 9), 4)
    sheet = f.drape([(12, 11), (32, 13), (31 + lean, 35), (22 + lean, 33), (12 + lean, 36)], "sailcloth", 2, 1 + frame)
    shirt = f.cloth([(37, 13), (49, 13), (53 + lean, 20), (50, 22), (49 + lean, 28), (38 + lean, 28), (37, 22), (33 + lean, 20)], "red", folds=[((43, 15), (43 + lean, 27))])
    sock = f.cloth([(56, 13), (59, 13), (59 + lean, 21), (62 + lean, 23), (61 + lean, 25), (56 + lean, 24)], "signal")
    pants = f.cloth([(64, 12), (72, 11), (72 + lean, 27), (69 + lean, 27), (68 + lean, 18), (67 + lean, 28), (63 + lean, 28)], "dusk")
    return ground_shadow(f.done(posts + [sheet, shirt, sock, pants, line]), 42, 46, 34, 1.4)


def net_rack() -> np.ndarray:
    f = Yard(3, 2)
    return ground_shadow(f.done([f.limb([(4, 30), (4, 5)], [3, 3], "bleached"), f.limb([(44, 30), (44, 5)], [3, 3], "bleached"), f.limb([(2, 6), (46, 6)], [3, 3], "bleached"),
                                 f.net([(6, 7), (42, 7), (39, 22), (30, 27), (22, 21), (12, 26), (7, 18)], [(8, 17), (13, 23), (22, 19), (30, 24), (38, 19)], "tar"),
                                 f.net([(20, 7), (42, 7), (40, 16), (24, 18)], [(25, 15), (35, 14)], "verdigris")]), 26, 30, 21, 1.4)


def anchor() -> np.ndarray:
    f = Yard(2, 2)
    return ground_shadow(f.done([f.beam([(3, 18), (7, 26), (16, 29), (24, 25), (28, 15)], 4, "rusty"), f.limb([(16, 28), (14, 6)], [4, 3.4], "rusty"), f.limb([(8, 10), (21, 8.6)], [3, 3], "bleached"),
                                 f.cloth([(1, 20), (2, 13), (6, 18)], "rusty"), f.cloth([(26, 19), (30, 10), (31, 18)], "rusty"), f.grid(".33.\n3..2\n3..2\n.21.", palette.keys(**{"0123": "rusty"}), 12, 1),
                                 f.rope((14, 2), (27, 30), 5, thick=True)]), 18, 30, 13, 1.6)


FLOAT = "..3443..\n.344433.\n34433332\nwwwwwwww\nWWWWWWWs\n23332221\n.222221.\n..1111.."


def floats() -> np.ndarray:
    """A heap of net floats and buoys, every one from another boat."""
    f = Yard(2, 2)
    layers = [f.rope((3, 26), (28, 27), 3, thick=True)]
    for x, y, ramp in ((12, 10, "signal"), (7, 16, "red"), (16, 16, "paint_teal"), (2, 22, "signal"), (11, 22, "coral_gold"), (20, 22, "red")):
        r = RAMP[ramp]
        layers.append(f.grid(FLOAT, {"1": r[0], "2": r[1], "3": r[2], "4": r[3], "w": "#fffaf0", "W": "#ece5da", "s": "#b4a9b4"}, x, y))
    return ground_shadow(f.done(layers), 17, 30, 14, 1.6)


def rope_coil() -> np.ndarray:
    f = Yard(1, 1)
    img = pixel.new(16, 16)
    for y, r in ((11, "tar"), (9, "tar"), (7, "tar")):
        far = ((f.xx + 0.5 - 8) / 6.6) ** 2 + ((f.yy + 0.5 - y) / 3.4) ** 2
        pixel.paint(img, far <= 1, RAMP[r][1])
        pixel.paint(img, (far <= 1) & ~pixel.shift(far <= 1, 0, 1), RAMP[r][4])
        pixel.paint(img, (far <= 1) & (f.yy > y) & ((f.xx + f.yy) % 3 == 0), RAMP[r][3])
    far = ((f.xx + 0.5 - 8) / 3.2) ** 2 + ((f.yy + 0.5 - 6.6) / 1.5) ** 2
    pixel.paint(img, far <= 1, TAR[0])
    return ground_shadow(pixel.outline(img, LINE), 9, 14, 7, 1.6)


SMOKE = ("....a.....\n...aba....\n....a.....\n..........\n.....a....", "...a......\n..aba.....\n...a..a...\n.....aba..\n......a...", "..a.......\n......a...\n.....aba..\n......a...\n...a......", ".......a..\n....a.....\n...aba....\n....a.....\n......a...")


def tar_pot(frame: int) -> np.ndarray:
    """Tar keeps warm over a small fire."""
    f = Yard(2, 2)
    a = RAMP["amber"]
    layers = [f.limb([(6, 30), (16, 10)], [2, 2], "iron"), f.limb([(27, 30), (16, 10)], [2, 2], "iron"), f.limb([(16, 11), (16, 15)], [1.8, 1.8], "iron"),
              f.grid("..tttttttttt..\n.tTTTttTttttt.\nkkkkkkkkkkkkkk\nkSkkkkkkkkkkkk\nkSkkkkkkkkkkko\n.kSkkkkkkkkko.\n..kkkkkkkkkk..", {"t": TAR[0], "T": TAR[4], "k": RAMP["iron"][1], "S": RAMP["iron"][3], "o": a[1]}, 9, 14),
              f.grid(("..y.Y.y..\n.yYYyYYy.\noyYWYWYyo", ".y.Y.y...\n.yYyYYYy.\noyYWWYYyo", "...y.Y.y.\n.yYYYyYy.\noyYYWWYyo", ".y..Y..y.\n.yYYyYYy.\noyYWYWYyo")[frame], {"o": a[1], "y": a[2], "Y": a[3], "W": a[4]}, 11, 25),
              f.grid("3221.13221\n.211221211", WOOD, 11, 28)]
    out = ground_shadow(f.done(layers), 18, 30, 13, 1.6)
    pixel.grid(out, 12, 5, SMOKE[frame], {"a": "#8a8f98", "b": "#b6babf"})
    return out


def timber_stack() -> np.ndarray:
    """Planks sorted by the ship they came from, with a chalk name on each."""
    f = Yard(4, 2)
    layers = []
    for k, (y, ramp) in enumerate(((25, "bleached"), (20, "wood"), (15, "bleached"), (10, "driftwood"))):
        x = (2, 5, 3, 9)[k]
        w = (59, 53, 55, 42)[k]
        r = RAMP[ramp]
        img = pixel.new(f.w, f.h)
        pixel.rect(img, x, y, w, 5, r[2])
        pixel.rect(img, x, y, w, 1, r[-1])
        pixel.rect(img, x, y + 4, w, 1, r[1])
        for i in range(4 + k, w - 4, 11):
            pixel.rect(img, x + i, y + 2, 5, 1, r[1])
        pixel.rect(img, x + w - 4, y, 4, 5, r[3])
        pixel.rect(img, x + w - 3, y + 2, 2, 1, r[1])
        layers.append(f.layer(img))
    paint = f.dots([(x, y, "#fffaf0") for x, y in ((14, 17), (15, 18), (16, 17), (17, 18), (18, 17), (32, 27), (33, 27), (34, 28), (35, 27))] + [(x, 12, RAMP["paint_teal"][2]) for x in range(20, 30)] + [(x, 13, RAMP["paint_teal"][2]) for x in range(21, 28)])
    return ground_shadow(f.done(layers + [paint, f.limb([(8, 31), (8, 9)], [3, 3], "tar"), f.limb([(54, 31), (54, 9)], [3, 3], "tar")]), 34, 30.4, 29, 1.4)


def sawhorse() -> np.ndarray:
    """A plank on two trestles, half sawn through."""
    f = Yard(3, 2)
    legs = []
    for x in (10, 37):
        legs += [f.limb([(x, 14), (x - 4, 30)], [2.6, 2.4], "wood"), f.limb([(x, 14), (x + 4, 30)], [2.6, 2.4], "wood")]
    saw = f.grid("ssssssssssss.\nSSSSSSSSSSSSs\ns.s.s.s.s.s..", {"s": RAMP["steel"][1], "S": RAMP["steel"][3]}, 17, 8)
    dust = f.dots([(x, y, RAMP["straw"][3]) for x, y in ((21, 28), (23, 29), (25, 28), (26, 30), (22, 30), (24, 27), (28, 29))])
    return ground_shadow(f.done(legs + [saw, f.grid(".33.\n3..3\n3..3\n.33.", WOOD, 13, 6), f.limb([(2, 13), (45, 13)], [6, 6], "bleached"), dust]), 25, 30, 20, 1.6)


# Bellamy's yard ------------------------------------------------------------------------------------

def tool_wall() -> np.ndarray:
    """Mags's wall. Every tool has its shape painted behind it in yellow, so that one sees what is missing.
    One shape has been empty for two years."""
    f = Yard(7, 4)
    w = f.w
    board = f.planks([(4, 12), (107, 12), (107, 58), (4, 58)], "bleached", 4, 6)
    frame = [f.limb([(3, 62), (3, 8)], [4.4, 4.4], "tar"), f.limb([(108, 62), (108, 8)], [4.4, 4.4], "tar"), f.hull_side([(0, 9), (56, 2), (111, 9)], [(0, 13), (56, 9), (111, 13)], 2, "rusty", 3)]
    s, wd = RAMP["steel"], RAMP["wood"]
    ink = {"s": s[1], "S": s[2], "W": s[3], "h": wd[2], "H": wd[3], "d": wd[1], "i": RAMP["iron"][1], "I": RAMP["iron"][2], "b": RAMP["brass"][2]}
    tools = [
        (10, 17, "HHh...............\nh.hSSSSSSSSSSS....\nh.hWWWWWWWWWWWSSS.\nHHhSSSSSSSSSSSSSSS\n...s.s.s.s.s.s.s.."),
        (12, 28, "iIIIi\niIIIi\n..h..\n..h..\n..h..\n..h..\n..d..\n..d.."),
        (22, 28, ".SSSS\nsSS..\n..h..\n..h..\n..h..\n..h..\n..d..\n..d.."),
        (32, 28, "HHHHHHH\nhhhhhhh\ndhhhhhd\n...h...\n...h...\n...h...\n...d...\n...d..."),
        (44, 27, "..h..\n..h..\n.hHh.\n..S..\n..S..\n..W..\n..S..\n..W..\n..S.."),
        (53, 27, "h.h\nh.h\nhih\n.S.\n.S.\n.S.\nSS."),
        (35, 16, "Hh..........hH\n.SSSSSSSSSSSS.\n.sWWWWWWWWWWs."),
        (56, 17, "..bbb..\n.b...b.\nb.....b\nb.....b\nb.....b\n.b...b.\n..bbb.."),
        (92, 17, "..HHHHH..\n.Hd...dH.\nHd.....dH\nH.......H\nHd.....dH\n.Hd...dH.\n..HHHHH.."),
        (92, 30, "iiiiii\nIIIIII\n.i..i.\n.i..i.\n.I..I."),
    ]
    marks = pixel.new(w, f.h)
    drawn = []
    for x, y, rows in tools:
        layer = f.grid(rows, ink, x, y)
        shape = pixel.grow(pixel.grow(layer[..., 3] == 255, True))
        pixel.paint(marks, shape, SIGNAL[2])
        drawn.append(layer)
    # The empty place: a brass spyglass, or the shape of one.
    gone = f.limb_mask([(69, 38), (77, 32), (86, 25)], [7, 6, 5])
    pixel.paint(marks, gone, SIGNAL[2])
    pixel.paint(marks, pixel.shift(gone, 1, 1) & gone & pixel.shift(gone, -1, -1), blend(B[1], B[2], 0.4))
    shelf = pixel.new(w, f.h)
    pixel.rect(shelf, 8, 47, 96, 2, wd[3])
    pixel.rect(shelf, 8, 49, 96, 1, wd[1])
    jars = [f.grid(".ii.\ncCCc\ncCCc\nccCc\ncccc", {"i": RAMP["iron"][2], "c": RAMP[r][2], "C": RAMP[r][3]}, x, 42) for x, r in ((12, "red"), (19, "teal"), (26, "signal"), (33, "coral_gold"), (62, "blue"), (69, "white"))]
    jars.append(f.grid("..k...\n.kkkk.\nkKkkkk\nkKkkkk\n.kkkk.", {"k": TAR[1], "K": TAR[4]}, 44, 42))
    bench = pixel.new(w, f.h)
    pixel.rect(bench, 5, 53, 102, 3, B[3])
    pixel.rect(bench, 5, 53, 102, 1, B[4])
    pixel.rect(bench, 5, 56, 102, 2, B[1])
    pixel.rect(bench, 8, 58, 96, 4, DARK)
    for x in (8, 38, 70, 100):
        pixel.rect(bench, x, 58, 4, 5, B[1])
    vise = f.grid("IIII.\n.II..\n.IIII\n.II.i", {"I": RAMP["iron"][2], "i": RAMP["iron"][3]}, 84, 50)
    mug = f.grid("ccc.\ncCcc\nccc.", {"c": "#ece5da", "C": "#fffaf0"}, 96, 51)
    shavings = f.dots([(x, y, RAMP["straw"][3]) for x, y in ((54, 52), (56, 51), (58, 52), (60, 52), (55, 51), (42, 62), (45, 63), (50, 62), (57, 63), (61, 62))])
    return f.done([board, marks] + drawn + [f.layer(shelf)] + jars + [f.layer(bench), vise, mug, shavings] + frame)


def ferry_back() -> np.ndarray:
    """The far side of the ferry on the slip: her ribs and half of her planks, the stump of her funnel, and
    the frame where the paddle wheel turned. One walks into her through the open near side."""
    f = Yard(12, 6)
    top = [(3, 52), (24, 45), (70, 42), (130, 42), (168, 45), (189, 52)]
    side = f.hull_side(top, [(3, 95), (189, 95)], 8, "bleached", 21)
    c, bl = RAMP["cream"], RAMP["dusk"]
    paint = (f.yy > 47) & (f.yy < 62)
    tint(side, paint, "cream", 200)
    tint(side, (f.yy >= 62) & (f.yy < 66), "dusk", 214)
    # Planks already taken off: sky and water behind, ribs across.
    gaps = f.box(48, 47, 36, 30) | f.box(120, 52, 46, 26) | f.box(96, 44, 14, 20)
    rough = (chance(f.xx // 9, f.yy // 5, 3) < 60)
    side[gaps & ~rough] = 0
    inside = pixel.new(f.w, f.h)
    pixel.paint(inside, f.box(8, 76, 176, 20), DARK)
    ribs = [f.beam([(x, 96), (x + 1, 70), (x - 1, 40)], 3.6, "bleached") for x in range(14, 186, 17)]
    deckhouse = f.clapboard([(66, 14), (108, 14), (108, 44), (66, 44)], "cream", 4)
    house = [deckhouse, f.slope([(64, 8), (110, 8), (113, 16), (61, 16)], RAMP["dusk"], ridge=False), f.window(72, 21, 9, 10, frame="wood"), f.window(88, 21, 9, 10, frame="wood"), f.patch(100, 22, 8, 14, "driftwood")]
    funnel = [f.limb([(136, 44), (136, 12)], [15, 14], "rusty", lit=2, dark=4), f.limb([(128, 12), (143.6, 12)], [4, 4], "tar"), f.limb([(129, 24), (143, 24)], [4, 4], "cream")]
    wheel = pixel.new(f.w, f.h)
    far = steady.hypot(f.xx + 0.5 - 30, f.yy + 0.5 - 58)
    pixel.paint(wheel, (far < 25) & (far > 22), RUST[2])
    pixel.paint(wheel, (far < 25) & (far > 23.6) & (f.xx + f.yy < 88), RUST[3])
    pixel.paint(wheel, (far < 13) & (far > 11), RUST[1])
    for k in range(10):
        a = math.pi * 2 * k / 10 + 0.2
        if k in (3, 7):
            continue
        for t in np.linspace(3, 24, 43):
            pixel.put(wheel, int(30 + steady.cos(a) * t), int(58 + steady.sin(a) * t), RUST[1])
        px, py = 30 + steady.cos(a) * 20, 58 + steady.sin(a) * 20
        for s in np.linspace(-4, 4, 17):
            for off in (0, 1):
                pixel.put(wheel, int(px - steady.sin(a) * s + off), int(py + steady.cos(a) * s), RAMP["red"][2] if off == 0 else RAMP["red"][1])
    pixel.paint(wheel, far < 3.4, RUST[3])
    rail = f.beam([(2, 52), (24, 45), (70, 42), (130, 42), (168, 45), (190, 52)], 3.4, "bleached")
    loose = [f.limb([(150, 40), (172, 20)], [3, 2.6], "bleached"), f.rope((136, 10), (188, 50), 6), f.rope((88, 8), (136, 10), 5)]
    return f.done([inside] + loose[:1] + house + funnel + ribs + [side, rail] + loose[1:] + [f.layer(wheel)])


def ferry_front(part: str) -> np.ndarray:
    """The near side of the ferry, two tiles high, left and right of the gap where one walks in."""
    f = Yard(5, 3)
    if part == "left":
        side = f.hull_side([(2, 12), (30, 17), (62, 18), (79, 18)], [(2, 13), (7, 30), (14, 46), (40, 47), (79, 47)], 6, "bleached", 24)
        cut = pixel.poly(80, 48, [(62, 10), (68, 21), (64, 27), (74, 33), (68, 40), (78, 48), (80, 48), (80, 0), (62, 0)])
        more = [f.beam([(0, 11.6), (30, 16.6), (62, 17.6)], 3.4, "bleached"), f.beam([(2, 12), (8, 32), (14, 46)], 3.4, "tar")]
    else:
        side = f.hull_side([(0, 18), (30, 18), (56, 16), (77, 12)], [(0, 47), (44, 47), (67, 46), (73, 30), (77, 13)], 6, "bleached", 25)
        cut = pixel.poly(80, 48, [(24, 10), (17, 19), (21, 24), (9, 29), (13, 36), (4, 41), (6, 48), (0, 48), (0, 0), (24, 0)])
        more = [f.beam([(17, 17.6), (40, 17.4), (56, 15.6), (79, 11.6)], 3.4, "bleached"), f.beam([(78, 12), (74, 32), (68, 46)], 3.4, "tar")]
    tint(side, (f.yy > 18) & (f.yy < 30), "cream", 180)
    tint(side, (f.yy >= 30) & (f.yy < 33), "dusk", 200)
    side[cut] = 0
    solid = side[..., 3] == 255
    pixel.paint(side, solid & (pixel.shift(~solid, -1, 0) | pixel.shift(~solid, 1, 0)) & (f.xx > 12) & (f.xx < 68), B[4])
    prop = f.limb([(30, 47), (24, 30)], [4, 3.6], "wood", dark=2) if part == "left" else f.limb([(50, 47), (56, 30)], [4, 3.6], "wood", dark=2)
    return ground_shadow(f.done([side] + more + [prop]), 42, 46.4, 34, 1.8)


def ferry_floor() -> np.ndarray:
    """What is left of her lower deck: beams, loose boards, and the ground showing between them."""
    f = Yard(12, 3)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 10, 0, 172, 44, blend(TAR[2], TAR[3], 0.4))
    for y in range(3, 42, 10):
        pixel.rect(img, 10, y, 172, 6, B[1])
        pixel.rect(img, 10, y, 172, 1, B[2])
        pixel.rect(img, 10, y + 5, 172, 1, TAR[1])
    for k in range(27):
        x = 12 + k * 6
        a, b = (chance(k, 1, 4) % 9), 44 - (chance(k, 2, 4) % 8)
        if k in (6, 17, 18):
            a = 26
        r = B if chance(k, 3, 4) < 200 else RAMP["cream"]
        pixel.rect(img, x, a, 5, b - a, blend(r[2], r[1], 0.15 + 0.3 * (k % 3 == 1)))
        pixel.rect(img, x, a, 1, b - a, r[3])
        pixel.rect(img, x + 4, a, 1, b - a, r[1])
        pixel.rect(img, x, b - 1, 5, 1, r[0])
        for y in (6, 16, 26, 36):
            if a < y < b - 1:
                pixel.put(img, x + 2, y, r[0])
    return img


def slipway() -> np.ndarray:
    """Two greased rails and their sleepers, going down into the harbor."""
    f = Yard(6, 9)
    img = pixel.new(f.w, f.h)
    w, sea = RAMP["wood"], RAMP["harbor_shallow"]
    for y in range(0, 144):
        half = 30 - y * 0.02
        left, right = 48 - half, 48 + half
        under = y > 84
        if y % 12 < 5:
            shade = (B[3], B[2], B[2], B[1], B[0])[y % 12]
            pixel.rect(img, int(left) - 9, y, int(right - left) + 18, 1, shade)
        for x in (int(left), int(right) - 6):
            pixel.rect(img, x, y, 7, 1, w[2])
            pixel.put(img, x, y, w[4])
            pixel.put(img, x + 1, y, w[3])
            pixel.put(img, x + 6, y, w[0])
            pixel.put(img, x + 3, y, TAR[2])
            pixel.put(img, x + 4, y, TAR[4] if (y + x) % 9 < 3 else TAR[2])
    # Under water it takes on the color of the sea, and sinks away.
    for y in range(88, 144):
        part = min(0.92, 0.35 + (y - 88) * 0.0125)
        solid = img[y, :, 3] > 0
        for x in np.nonzero(solid)[0]:
            r, g, b = (int(v) for v in img[y, x, :3])
            level = round(part * 8) / 8
            pixel.put(img, int(x), y, palette.mix("#%02x%02x%02x" % (r, g, b), sea[2], level))
            if y > 124 and chance(int(x), y, 3) < (y - 124) * 12:
                img[y, x] = 0
    for x0, y, n in ((6, 86, 16), (30, 87, 20), (60, 86, 24), (14, 98, 12), (52, 101, 14)):
        pixel.rect(img, x0, y, n, 1, sea[4])
        pixel.rect(img, x0 + 2, y + 1, n - 2, 1, sea[3])
    return img


def shear_legs() -> np.ndarray:
    """Two spars tied at the top, with a tackle between them: the village's whole crane."""
    f = Yard(5, 7)
    hook = f.grid("..22..\n.2..2.\n....2.\n2..22.\n.222..", {"2": RAMP["iron"][2]}, 37, 78)
    block = f.grid(".33.\n3223\n3113\n3223\n.22.", WOOD, 38, 26)
    low = f.grid(".33.\n3223\n3113\n3223\n.22.", WOOD, 38, 70)
    return ground_shadow(f.done([f.limb([(8, 110), (42, 6)], [6, 4.4], "wood", dark=2), f.limb([(72, 110), (38, 6)], [6, 4.4], "wood", dark=2), f.limb([(20, 78), (60, 78)], [3, 3], "wood"),
                                 f.limb([(37, 13), (43, 13)], [4, 4], "canvas"), f.limb([(37, 17), (43, 17)], [4, 4], "canvas"), f.rope((39, 20), (39, 70)), f.rope((41, 20), (41, 70)), block, low, hook,
                                 f.rope((41, 28), (68, 104), 6)]), 42, 109, 36, 2)


def stitched(f: Yard, x: int, y: int, w: int, h: int, ramp: str) -> np.ndarray:
    """A square of other cloth, sewn on with long stitches."""
    r = RAMP[ramp]
    img = pixel.new(f.w, f.h)
    pixel.rect(img, x, y, w, h, blend(r[2], r[3], 0.5))
    pixel.rect(img, x, y + h - 2, w, 2, r[2])
    for i in range(0, max(w, h), 3):
        for px, py in ((x + i, y - 1), (x + i, y + h), (x - 1, y + i), (x + w, y + i)):
            if px <= x + w and py <= y + h:
                pixel.put(img, px, py, TAR[3])
    return img


def covered_shape() -> np.ndarray:
    """Something large under sailcloth, tied down with care: a wheelhouse, the arch of a paddle box, a bow.
    Only at the hem shows a hand's width of cream paint with a flower-yellow line. Mags does not talk about it."""
    f = Yard(7, 5)
    c, d = RAMP["cream"], RAMP["coral_gold"]
    peek = pixel.new(f.w, f.h)
    pixel.rect(peek, 8, 64, 96, 12, c[2])
    pixel.rect(peek, 8, 70, 96, 2, d[2])
    pixel.rect(peek, 8, 72, 96, 4, blend(c[2], c[1], 0.4))
    pixel.paint(peek, f.box(8, 64, 96, 12) & (f.xx % 13 == 0), c[1])
    cloth = f.drape([(5, 70), (8, 46), (20, 40), (24, 17), (31, 12), (52, 12), (58, 17), (61, 32), (72, 26), (86, 29), (96, 40), (104, 47), (108, 71), (98, 71), (88, 66), (78, 71), (66, 67), (54, 72), (44, 68), (30, 71), (18, 66)], "sailcloth", 6, 3)
    folds = [f.beam([(24, 18), (30, 40), (24, 70)], 1.6, "sailcloth", False), f.beam([(58, 18), (56, 44), (60, 70)], 1.6, "sailcloth", False)]
    shade = pixel.new(f.w, f.h)
    pixel.paint(shade, pixel.poly(f.w, f.h, [(59, 20), (62, 33), (66, 30), (64, 56), (58, 52)]) & (cloth[..., 3] == 255), CLOTH[1])
    ropes = [f.rope((6, 60), (107, 62), 5, thick=True), f.rope((22, 38), (16, 74)), f.rope((60, 30), (66, 74)), f.rope((94, 39), (99, 75))]
    patches = [stitched(f, 32, 24, 11, 9, "canvas"), stitched(f, 76, 43, 10, 10, "sailcloth")]
    pegs = [f.limb([(x, 78), (x, 74)], [3, 3], "tar") for x in (14, 66, 100)]
    return ground_shadow(f.done([f.layer(peek), cloth, shade] + patches + ropes + pegs), 58, 77.4, 52, 2.2)


def pump(frame: int) -> np.ndarray:
    """The pump that has kept the Windrunner dry, twice a week for two years."""
    f = Yard(2, 2)
    up = (0, 2, 4, 2)[frame]
    return ground_shadow(f.done([f.limb([(11, 29), (11, 13)], [8, 8], "verdigris", lit=2, dark=2), f.limb([(11, 13), (11, 7)], [2.4, 2], "iron"), f.limb([(11, 8), (26, 12 - up)], [2.6, 2.6], "wood"),
                                 f.limb([(15, 18), (20, 19), (20, 22)], [3.4, 3.4, 3], "verdigris"), f.beam([(20, 22), (22, 28), (30, 29)], 3, "tar"), f.limb([(6, 29.6), (17, 29.6)], [3, 3], "bleached"),
                                 f.dots([(9, 16, RAMP["verdigris"][4]), (9, 17, RAMP["verdigris"][4])])]), 15, 30, 12, 1.4)


def potted_plant() -> np.ndarray:
    """A lemon seedling in a tin that once held tar."""
    f = Yard(1, 2)
    head = crown(16, 32, [(8, 9, 4.4), (5, 13, 3.6), (11.4, 13, 3.6), (8, 15, 3.8)], "orange_leaf", 51)
    return ground_shadow(f.done([f.limb([(8, 22), (8, 14)], [1.8, 1.8], "wood"), pixel.inner_line(head, LINE), f.dots([(6, 11, SIGNAL[3]), (11, 13, SIGNAL[3]), (6, 12, SIGNAL[2]), (11, 14, SIGNAL[2])]),
                                 f.grid("SSSSSSSS\nssssssss\nsrrrrrss\nsrRrrrss\nssssssdd\n.sssddd.", {"S": RAMP["steel"][3], "s": RAMP["steel"][2], "d": RAMP["steel"][1], "r": RUST[2], "R": RUST[3]}, 4, 23)]), 9, 29.6, 6, 1.4)


def gangway() -> np.ndarray:
    """The plank from the pier up to a ship, with cleats and a rope to hold on to."""
    f = Yard(3, 4)
    way = pixel.poly(48, 64, [(16, 4), (31, 4), (36, 60), (11, 60)])
    img = pixel.new(48, 64)
    pixel.paint(img, way, B[3])
    side = f.xx + 0.5 - 23.6
    part = side / np.maximum(7.6 + (f.yy - 4) * 0.09, 1)
    pixel.paint(img, way & (np.abs(part) > 0.86), B[1])
    pixel.paint(img, way & (np.abs(part + 0.02) < 0.05), B[1])
    pixel.paint(img, way & (f.yy % 7 == 4), B[4])
    pixel.paint(img, way & (f.yy % 7 == 5), B[1])
    pixel.paint(img, way & (f.yy % 7 == 6), B[0])
    posts = [f.limb([(9, 60), (9, 44)], [3, 3], "wood"), f.limb([(39, 60), (39, 44)], [3, 3], "wood"), f.limb([(14, 12), (14, 1)], [2.4, 2.4], "wood"), f.limb([(33, 12), (33, 1)], [2.4, 2.4], "wood")]
    return f.done([f.layer(img)] + posts + [f.rope((9, 45), (14, 2), 3), f.rope((39, 45), (33, 2), 3)])


def stool() -> np.ndarray:
    """Where Mags sits when she talks to a hull, with her tea."""
    f = Yard(1, 1)
    return ground_shadow(f.done([f.limb([(4, 14), (5, 9)], [2, 2], "wood"), f.limb([(12, 14), (11, 9)], [2, 2], "wood"), f.grid(".4444444444.\n333333333332\n.1111111111.", WOOD, 2, 7), f.grid("cc..\ncCcc\ncccc\nccc.", {"c": RAMP["blue"][2], "C": RAMP["blue"][3]}, 6, 3)]), 9, 14.4, 6, 1.2)


def birds(kind: list[str], right: bool) -> list[np.ndarray]:
    return [ground_shadow(gull(rows, right), 8, 14.6, 4, 1) for rows in kind]


def crab_pots() -> np.ndarray:
    f = Yard(2, 2)
    pot = ".22222222222.\n2.1.1.1.1.1.2\n21.1.1.1.1.12\n2.1.1.1.1.1.2\n21.1.1.1.1.12\n2222222222222\n2.1.1.1.1.1.2\n21.1.1.1.1.12\n2.1.1.1.1.1.2\n1111111111111"
    ink = {"1": RAMP["canvas"][1], "2": B[2]}
    dark = pixel.new(32, 32)
    for x, y in ((9, 5), (2, 18), (17, 19)):
        pixel.rect(dark, x + 1, y + 1, 11, 8, DARK)
    layers = []
    for x, y in ((9, 5), (2, 18), (17, 19)):
        back = pixel.new(32, 32)
        pixel.rect(back, x, y + 1, 13, 9, DARK)
        layers += [f.layer(back), f.grid(pot, ink, x, y)]
    return ground_shadow(f.done(layers + [f.dots([(25, 22, RAMP["red"][2]), (26, 22, RAMP["red"][3]), (24, 21, RAMP["red"][2]), (27, 21, RAMP["red"][2])])]), 18, 30, 14, 1.6)


# The page ------------------------------------------------------------------------------------------

def build() -> Page:
    page = Page()

    def lit(name: str, f: Yard) -> None:
        page.thing(name, f.picture)
        page.thing(name + "_lights", f.glow)
        page.info["objects"][name + "_lights"]["glow"] = True

    page.thing("upside_down", upside_down().picture)
    page.thing("covered_shape", covered_shape())
    page.new_row()
    inn = upside_down()
    page.thing("upside_down_lights", inn.glow)
    page.info["objects"]["upside_down_lights"]["glow"] = True
    page.thing("tool_wall", tool_wall())
    page.new_row()
    lit("house_stern", house_stern())
    page.thing("boat_shed", boat_shed().picture)
    page.new_row()
    lit("house_broad", house_broad())
    page.thing("ship_bell", ship_bell(0))
    page.new_row()
    lit("house_bow", house_bow())
    page.thing("shear_legs", shear_legs())
    page.new_row()
    lit("house_small", house_small())
    page.thing("slipway", slipway())
    page.new_row()
    page.thing("ferry_back", ferry_back())
    page.thing("perpetua_shrine", perpetua_shrine(0))
    page.new_row()
    page.thing("ferry_floor", ferry_floor())
    page.new_row()
    page.thing("ferry_front_left", ferry_front("left"))
    page.thing("ferry_front_right", ferry_front("right"))
    page.thing("gangway", gangway())
    page.new_row()
    lit("lettie_stall", lettie_stall())
    page.thing("gull_roost", gull_roost())
    page.new_row()
    wood = RAMP["bleached"]
    skin = {"s": blend(wood[2], RAMP["skin"][2], 0.4), "S": blend(wood[3], RAMP["skin"][3], 0.4), "k": "#2f1b2e"}
    page.thing("figurehead_mermaid", figurehead(MERMAID, skin | {"2": RAMP["coral_gold"][1], "3": RAMP["coral_gold"][2], "T": RAMP["red"][2], "g": RAMP["teal"][1], "G": RAMP["teal"][2]}, False, "teal"))
    page.thing("figurehead_lion", figurehead(LION, {"2": RAMP["brass"][1], "3": RAMP["brass"][2], "s": wood[2], "S": wood[3], "k": "#2f1b2e"}, True, "red"))
    page.thing("figurehead_heron", figurehead(HERON, {"b": RAMP["blue"][1], "B": RAMP["blue"][2], "w": RAMP["blue"][3], "y": SIGNAL[2], "k": "#fffaf0"}, False, "blue"))
    lit("lantern_post", lantern_post())
    page.thing("closing_plank", closing_plank())
    page.new_row()
    page.thing("laundry", [[laundry(f) for f in range(3)]])
    page.new_row()
    page.info["objects"]["laundry"]["frames"] = 3
    page.thing("timber_stack", timber_stack())
    page.thing("sawhorse", sawhorse())
    page.thing("net_rack", net_rack())
    page.thing("anchor", anchor())
    page.thing("floats", floats())
    page.thing("crab_pots", crab_pots())
    page.new_row()
    page.thing("tar_pot", [[tar_pot(f) for f in range(4)]])
    page.thing("pump", [[pump(f) for f in range(4)]])
    page.new_row()
    page.thing("gull", [[*birds(GULL_STAND, False)]])
    page.thing("gull_b", [[*birds(GULL_CALL, True)]])
    page.thing("gull_sitting", [[*birds(GULL_SIT, False)]])
    page.thing("rope_coil", rope_coil())
    page.thing("nest_box", nest_box(False))
    page.thing("nest_box_eggs", nest_box(True))
    page.thing("stool", stool())
    page.new_row()
    page.thing("potted_plant", potted_plant())
    few_colors(page)
    return page


if __name__ == "__main__":
    build().save("gullrest")
