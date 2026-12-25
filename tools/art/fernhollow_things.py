"""What stands about in Fernhollow: the fire and the tables of the cooking green, the story stump, cables and
their masts, lamps, beds of labelled plants, and all that people have put down and mean to fetch later.

A light is a picture of its own, drawn exactly where its dark lamp is.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from fernhollow_ground import SHALLOW_BASE, SLAB, WATER
from fernhollow_houses import Hut
from fernhollow_leaves import (AMBER, BARK, CYAN, DEEP_LEAF, EARTH, FERN, FRESH_LEAF, GOLD_LEAF, HEARTH, JUNGLE, LINE, MID_LEAF, MOSSY, ORCHID, STONE,
                               WET, WOVEN, Garden, mix, tones)

RAMP = palette.RAMPS
SAIL, IRON, RED, SLATE = RAMP["sailcloth"], RAMP["iron"], RAMP["red"], RAMP["slate"]
OLD_WOOD = tones(BARK[0], mix(BARK[1], WOVEN[1], 0.35), mix(BARK[2], WOVEN[2], 0.4), mix(BARK[3], WOVEN[2], 0.6), WOVEN[3])


# The cooking green --------------------------------------------------------------------------------

FLAMES = ("""
.......r........
......rr....r...
..r...ror..rr...
..rr.roor..ror..
.rorrrooorroor..
.roorooyoorooor.
rooooyyyyoooyoor
rooyyyWWyyyyyoor
.royyWWWWyyyoor.
""", """
.....r..........
.....rr...r.....
...r.ror..rr....
..rr.roor.ror...
..rorooorroorr..
.rooroyyooroyor.
rooyoyyyyooyyoor
royyyyWWyyyWyyor
.royyWWWWWWyyor.
""", """
.........r......
...r....rr......
...rr..rror..r..
..ror..rooor.rr.
.rroorroooorror.
.rooorooyyoorooo
rooyoooyyyyoyoor
rooyyyyyWWyyyyor
.rooyyWWWWWyyor.
""", """
......r.........
......rr..r.....
.r...ror..rr....
.rr..rooorror...
.rorroooooroorr.
rooooooyyoooyoor
roooyyyyyyoyyoor
royyyyWWWyyyyoor
.royyyWWWWyyoor.
""")
FIRE = {"r": HEARTH[1], "o": HEARTH[2], "y": AMBER[2], "W": AMBER[4]}


def fire_pit(frame: int) -> np.ndarray:
    """A ring of river stones, a fire that has not gone out in years, and a cauldron big enough to bathe in."""
    f = Garden(4, 4, seed=3)
    img = f.blank()
    ring = ((f.xx + 0.5 - 32) / 27) ** 2 + ((f.yy + 0.5 - 50) / 11.5) ** 2
    pixel.paint(img, ring < 1, EARTH[0])
    pixel.paint(img, ring < 0.62, "#2a1f24")
    layers = [img]
    ash = f.blank()
    for x, y in ((20, 48), (43, 50), (28, 55), (37, 45), (24, 52), (40, 54)):
        pixel.rect(ash, x, y, 3, 1, HEARTH[1] if (x + frame) % 3 else HEARTH[2])
    layers.append(ash)
    stones = f.blank()
    for k in range(18):
        a = k * 2 * np.pi / 18
        x, y = 32 + 25 * float(steady.cos(a)), 50 + 10 * float(steady.sin(a))
        if 0 < k < 9 or k in (0, 9):
            continue
        _stone(stones, x, y, k)
    layers.append(stones)
    logs = [f.limb([(17, 54), (41, 46)], [4.6, 4], "jungle_bark"), f.limb([(47, 54), (24, 46)], [4.6, 4], "jungle_bark")]
    layers += logs
    flames = f.blank()
    pixel.grid(flames, 24, 43, FLAMES[frame], FIRE)
    pixel.grid(flames, 14, 45, "\n".join(row[3:11] for row in FLAMES[(frame + 1) % 4].strip("\n").split("\n")), FIRE)
    pixel.grid(flames, 41, 45, "\n".join(row[2:11] for row in FLAMES[(frame + 2) % 4].strip("\n").split("\n")), FIRE)
    layers.append(flames)
    # Three poles carry the cauldron.
    layers += [f.limb([(9, 53), (33, 5)], [3.4, 3], "jungle_bark"), f.limb([(56, 53), (31, 5)], [3.4, 3], "jungle_bark")]
    layers.append(f.limb([(32, 9), (32, 23)], [1.4, 1.4], "iron"))
    pot = f.blank()
    belly = ((f.xx + 0.5 - 32) / 14.5) ** 2 + ((f.yy + 0.5 - 32) / 11) ** 2 < 1
    belly &= f.yy > 24
    c = IRON
    pixel.paint(pot, belly, mix(c[1], c[0], 0.35))
    pixel.paint(pot, belly & (f.xx < 24), c[1])
    pixel.paint(pot, belly & (f.xx < 21), c[2])
    pixel.paint(pot, belly & (f.yy > 39), mix(HEARTH[1], c[0], 0.35))
    pixel.paint(pot, belly & (f.yy > 41), HEARTH[1])
    pixel.paint(pot, belly & (f.xx > 41), c[0])
    pixel.rect(pot, 17, 22, 30, 4, c[2])
    pixel.rect(pot, 17, 22, 30, 1, c[3])
    pixel.rect(pot, 17, 25, 30, 1, c[0])
    # Stew: mango, pepper and something green.
    pixel.rect(pot, 19, 23, 26, 2, HEARTH[2])
    for k, color in enumerate((AMBER[3], FERN[3], RED[3], AMBER[3], HEARTH[4], FERN[3])):
        pixel.rect(pot, 20 + (k * 5 + frame) % 24, 23 + k % 2, 2, 1, color)
    pixel.rect(pot, 15, 26, 2, 4, c[3])
    pixel.rect(pot, 47, 26, 2, 4, c[1])
    layers.append(f.layer(pot))
    ladle = f.blank()
    pixel.paint(ladle, f.stroke((40, 23), (47, 12)), WOVEN[3])
    pixel.paint(ladle, f.stroke((41, 23), (48, 12)), WOVEN[1])
    layers.append(f.layer(ladle))
    steam = f.blank()
    m = RAMP["mist"]
    for k, x in enumerate((24, 31, 38)):
        for i in range(8):
            t = (i + frame * 2 + k * 3) % 8
            if t < 5:
                pixel.rect(steam, x + (0, 1, 1, 0, -1, -1, 0, 0)[(i + frame) % 8], 19 - i * 2, 2, 1, m[2] if t < 3 else m[1])
    front = f.blank()
    for k in range(1, 9):
        a = k * 2 * np.pi / 18
        _stone(front, 32 + 25 * float(steady.cos(a)), 50 + 10 * float(steady.sin(a)), k)
    for k in (0, 9):
        a = k * 2 * np.pi / 18
        _stone(front, 32 + 25 * float(steady.cos(a)), 50 + 10 * float(steady.sin(a)), k)
    layers += [steam, front]
    return f.done(layers, (34, 61, 29, 2.5))


def _stone(img: np.ndarray, x: float, y: float, k: int) -> None:
    rows = (".3443.\n344322\n332221\n222211\n.2111.", ".344..\n34332.\n333221\n322211\n.2211.", "..33..\n.3443.\n333221\n222211\n.1111.")[k % 3]
    ink = {str(i): c for i, c in enumerate(WET)}
    x, y = round(x) - 3, round(y) - 3
    for dy, row in enumerate(rows.split("\n")):
        for dx, ch in enumerate(row):
            for ox, oy in ((0, 1), (1, 0), (-1, 0), (0, -1)):
                if ch != "." and 0 <= y + dy + oy < img.shape[0] and 0 <= x + dx + ox < img.shape[1] and img[y + dy + oy, x + dx + ox, 3] == 0:
                    pixel.put(img, x + dx + ox, y + dy + oy, WET[0])
    pixel.grid(img, x, y, rows, ink)


def _mushroom(f: Garden, x: int, y: int) -> np.ndarray:
    return f.grid(".oo.\noOOo\n.cd.\n.cd.", {"o": HEARTH[2], "O": HEARTH[3], "c": RAMP["cream"][2], "d": RAMP["cream"][1]}, x, y)


def fire_light(frame: int) -> np.ndarray:
    """The flames alone, and their light on the pot and on the stones."""
    f = Garden(4, 4)
    img = f.blank()
    pixel.grid(img, 24, 43, FLAMES[frame], FIRE)
    pixel.grid(img, 14, 45, "\n".join(row[3:11] for row in FLAMES[(frame + 1) % 4].strip("\n").split("\n")), FIRE)
    pixel.grid(img, 41, 45, "\n".join(row[2:11] for row in FLAMES[(frame + 2) % 4].strip("\n").split("\n")), FIRE)
    for x in range(22, 43):
        pixel.put(img, x, 42 - (abs(x - 32) > 6), HEARTH[2 if (x + frame) % 4 else 3])
    front = np.zeros((f.h, f.w), bool)
    for k in range(0, 10):
        a = k * 2 * np.pi / 18
        x, y = round(32 + 25 * float(steady.cos(a))), round(50 + 10 * float(steady.sin(a)))
        front[y - 4:y + 4, max(x - 4, 0):x + 5] = True
        if 1 < k < 8:
            pixel.rect(img, x - 2, y - 3, 4, 1, HEARTH[3] if (k + frame) % 3 else HEARTH[2])
    img[front & (f.yy > 50) & ~((img[..., :3] == pixel.rgb(HEARTH[3])).all(axis=2) | (img[..., :3] == pixel.rgb(HEARTH[2])).all(axis=2))] = 0
    return img


SUPPER = (("bowl", 6, 5), ("bowl", 21, 6), ("mango", 32, 2), ("bowl", 46, 5), ("jug", 57, 0), ("bread", 13, 11), ("bowl", 31, 11), ("cup", 41, 10), ("candle", 26, 1), ("bowl", 55, 11), ("cup", 5, 11), ("candle", 50, 1))
DISHES = {
    "bowl": ".wwwww.\nwooyoow\nWwwwwwd\n.Wwwwd.",
    "mango": "....g......\n..mM.rR....\n.mMmRrrmM..\n.mmmrrmmmm.\nbBbBbBbBbBb\n.bbbbbbbbb.",
    "jug": ".tt..\n.TTt.\nTttttt\nTttt.t\nTttttt\nTttt.\n.ttd.",
    "bread": "..nnnn..\n.nNnNnn.\nnnnnnnnd\n.dddddd.",
    "cup": "TTt\ntad\ntdd",
    "candle": ".y.\n.W.\n.c.\n.c.\n.c.\nccd",
}


def long_table(set_: bool) -> np.ndarray:
    """A split trunk on trestles, with a bench on either side. With `set_` it is laid for supper."""
    f = Garden(5, 2, seed=2)
    w = OLD_WOOD
    img = f.blank()
    # The far bench, the top, the near bench.
    pixel.rect(img, 6, 2, 68, 1, w[4])
    pixel.rect(img, 6, 3, 68, 3, w[2])
    pixel.rect(img, 6, 5, 68, 1, w[1])
    layers = [f.layer(img)]
    top = f.blank()
    pixel.rect(top, 2, 7, 76, 12, w[3])
    pixel.rect(top, 2, 7, 76, 1, w[4])
    pixel.rect(top, 2, 12, 76, 1, w[2])
    pixel.rect(top, 2, 18, 76, 1, w[2])
    pixel.rect(top, 2, 19, 76, 3, w[1])
    for k in range(7):
        pixel.rect(top, 6 + k * 11, 9 + (k * 5) % 9, 6, 1, w[2])
    pixel.rect(top, 0, 9, 2, 11, w[3])
    pixel.rect(top, 78, 9, 2, 11, w[1])
    for x in (9, 66):
        pixel.rect(top, x, 22, 4, 4, w[1])
    layers.append(f.layer(top))
    bench = f.blank()
    pixel.rect(bench, 5, 24, 70, 1, w[4])
    pixel.rect(bench, 5, 25, 70, 2, w[3])
    pixel.rect(bench, 5, 27, 70, 1, w[1])
    for x in (10, 38, 66):
        pixel.rect(bench, x, 28, 4, 3, w[1])
    layers.append(f.layer(bench))
    if set_:
        cloth = f.blank()
        pixel.rect(cloth, 22, 7, 36, 12, SAIL[3])
        pixel.rect(cloth, 22, 19, 36, 2, SAIL[2])
        for x in range(22, 58, 6):
            pixel.rect(cloth, x, 7, 2, 12, HEARTH[3])
            pixel.rect(cloth, x, 19, 2, 2, HEARTH[2])
        layers.append(cloth)
        ink = {"w": RAMP["verdigris"][2], "W": RAMP["verdigris"][3], "d": RAMP["verdigris"][1], "o": HEARTH[2], "y": AMBER[3], "g": FERN[3], "m": AMBER[2], "M": AMBER[3], "r": RED[2], "R": RED[3],
               "b": WOVEN[1], "B": WOVEN[3], "t": HEARTH[2], "T": HEARTH[3], "n": WOVEN[2], "N": WOVEN[4], "a": AMBER[3], "c": SAIL[3]}
        for name, x, y in SUPPER:
            layers.append(f.grid(DISHES[name], ink, x + 6 if name != "jug" else x + 8, y + 5))
    return f.done(layers, (42, 30, 38, 2))


def candle_light() -> np.ndarray:
    """The candles of a laid table."""
    f = Garden(5, 2)
    img = f.blank()
    for x in (32, 56):
        pixel.grid(img, x, 5, ".Y.\nYWY\n.W.", {"Y": AMBER[3], "W": AMBER[4]})
    return img


def stool(look: int) -> np.ndarray:
    f = Garden(1, 1)
    cloth = palette.keys(**{"0123": ("red", "teal")[look]})
    img = f.blank()
    pixel.grid(img, 2, 3, "..33333333..\n.3322222233.\n332222222221\n122222222211\n.1111111111.", cloth)
    seat = f.layer(img)
    return f.done([f.limb([(8, 9), (8, 13)], [8.6, 7.6], "jungle_bark"), seat], (9, 14, 7, 1.6))


POD = {"hearth": HEARTH, "amber": AMBER, "orchid": ORCHID, "mist": [WOVEN[1], WOVEN[2], RAMP["sailcloth"][2], RAMP["sailcloth"][3], "#ffffff"]}
PAPER_POD = "...s...\n..122..\n.12332.\n.12332.\n1233321\n1233321\n1233321\n.12321.\n..121..\n...s..."
STRING = ((7, "hearth"), (21, "mist"), (35, "orchid"), (49, "amber"), (63, "hearth"), (77, "mist"))


def _sag(x: int, w: int) -> int:
    t = (x + 0.5) / w
    return round(9 * 4 * t * (1 - t))


def paper_lanterns(lit: bool) -> np.ndarray:
    """Paper lanterns folded like seeds, on a string between two poles."""
    f = Garden(6, 2)
    img = f.blank()
    if not lit:
        for x in range(f.w):
            y = 1 + _sag(x, f.w)
            pixel.put(img, x, y, WOVEN[3] if x % 4 else WOVEN[1])
            pixel.put(img, x, y + 1, BARK[0])
    for x, name in STRING:
        r = POD[name]
        y = 2 + _sag(x + 3, f.w)
        pale = [mix(c, SAIL[1], 0.28) for c in r]
        ink = {"s": BARK[0], "1": r[2], "2": r[3], "3": r[4]} if lit else {"s": BARK[1], "1": pale[1], "2": pale[2], "3": pale[3]}
        pixel.grid(img, x, y, PAPER_POD, ink)
    if lit:
        img[(img[..., :3] == pixel.rgb(BARK[0])).all(axis=2)] = 0
        return img
    return pixel.outline(img, LINE)


def string_pole() -> np.ndarray:
    """The pole that holds a string of lanterns. A creeper has found it."""
    f = Garden(1, 3)
    layers = [f.trunk([(8, 45), (8, 3)], [4, 3], moss=False)]
    img = f.blank()
    for k in range(22):
        x = 8 + round(3 * float(steady.sin(k * 0.7)))
        pixel.put(img, x, 44 - k * 2 + 4, FERN[2] if k % 2 else FERN[3])
        pixel.put(img, x + 1, 44 - k * 2 + 5, FERN[1])
    layers.append(f.layer(img))
    return f.done(layers, (9, 46, 6, 1.6))


# The story stump -----------------------------------------------------------------------------------

def story_stump() -> np.ndarray:
    """The stump of a tree older than the town. Somebody carved a seat into it, and everybody since has carved a story."""
    f = Garden(5, 4, seed=9)
    bark, heart = BARK, tones(WOVEN[0], WOVEN[1], WOVEN[2], WOVEN[3], WOVEN[4])
    body = f.trunk([(41, 52), (41, 24)], [56, 50], roots=[([(18, 48), (9, 57), (3, 59)], [14, 8, 4]), ([(62, 48), (71, 57), (77, 59)], [14, 8, 4]), ([(32, 54), (28, 61)], [12, 6]), ([(50, 54), (55, 61)], [12, 6])])
    layers = [body]
    # The back of the seat: a tall splinter of the old trunk, worn smooth, with a carved sun.
    back = f.blank()
    shape = pixel.poly(f.w, f.h, [(16, 34), (17, 13), (22, 7), (30, 9), (37, 2), (45, 5), (52, 3), (59, 10), (65, 12), (66, 34)])
    pixel.paint(back, shape, bark[2])
    pixel.paint(back, shape & (f.xx % 6 == 1) & ((f.yy * 3 + f.xx) % 13 < 9), bark[1])
    pixel.paint(back, shape & ~pixel.shift(shape, 1, 1), bark[4])
    pixel.paint(back, shape & ~pixel.shift(shape, -2, 0), bark[1])
    inner = pixel.poly(f.w, f.h, [(22, 34), (23, 16), (31, 14), (41, 9), (51, 13), (59, 16), (60, 34)])
    pixel.paint(back, pixel.grow(inner) & ~inner & shape, bark[0])
    pixel.paint(back, inner, heart[2])
    pixel.paint(back, inner & (f.xx % 5 == 2) & ((f.yy * 5 + f.xx) % 11 < 7), mix(heart[2], heart[1], 0.6))
    pixel.paint(back, inner & (f.xx < 27), heart[3])
    layers.append(f.layer(back))
    sun = f.blank()
    pixel.paint(sun, (f.xx + 0.5 - 41) ** 2 + (f.yy + 0.5 - 20) ** 2 < 12, HEARTH[2])
    pixel.paint(sun, (f.xx + 0.5 - 40.4) ** 2 + (f.yy + 0.5 - 19.4) ** 2 < 5, AMBER[3])
    for k in range(10):
        a = k * np.pi / 5
        pixel.rect(sun, round(40.5 + 6 * float(steady.cos(a))), round(19.5 + 6 * float(steady.sin(a))), 1, 1, heart[0])
        pixel.rect(sun, round(40.5 + 5 * float(steady.cos(a))), round(19.5 + 5 * float(steady.sin(a))), 1, 1, heart[0])
    layers.append(sun)
    # The seat: rings of the years, and a cushion.
    seat = f.blank()
    oval = ((f.xx + 0.5 - 41) / 26) ** 2 + ((f.yy + 0.5 - 34) / 8.5) ** 2
    pixel.paint(seat, oval < 1, heart[3])
    pixel.paint(seat, (oval > 0.86) & (oval < 1), bark[3])
    for a, b in ((0.62, 0.7), (0.38, 0.45), (0.2, 0.26)):
        pixel.paint(seat, (oval > a) & (oval < b), heart[1])
    pixel.paint(seat, (oval < 0.86) & (f.yy < 29), heart[1])
    layers.append(f.layer(seat))
    cushion = palette.keys(**{"0123": "red"}) | {"y": AMBER[2]}
    layers.append(f.grid("...3333333333333...\n.33322222222222233.\n3322y22222222y22221\n3222222222222222211\n.12222y222222y2211.\n..111111111111111..", cushion, 32, 30))
    # Carvings: a wave, a hand, a leaf, a wheel, a bird. Each is a story.
    cut = f.blank()
    carved = {"#": bark[0], "o": heart[3]}
    for x, y, rows in ((16, 44, ".##...\n#..#..\n#.##.#\n#...#.\n.###.."), (25, 46, "#.#.#\n#.#.#\n#####\n.####\n..##."), (35, 47, "...##\n.##o#\n#o#o#\n#oo#.\n.##.."), (45, 47, ".###.\n#.#.#\n#####\n#.#.#\n.###."), (55, 45, "#...#\n.#.#.\n#####\n..#..\n.#.#.")):
        pixel.grid(cut, x, y, rows, carved)
    layers.append(cut)
    # A lamp of old glass, and offerings: a feather, a shell, a mango.
    layers += [f.grid(".cc.\ncCWc\ncCCc\n.cc.", {"c": CYAN[1], "C": CYAN[2], "W": CYAN[4]}, 18, 27), f.grid(".oo.\noOor\noorr\n.rr.", {"o": AMBER[2], "O": AMBER[3], "r": HEARTH[2]}, 60, 28),
               _mushroom(f, 8, 50), _mushroom(f, 68, 49)]
    return f.done(layers, (44, 60, 37, 3.4))


def stump_light() -> np.ndarray:
    f = Garden(5, 4)
    img = f.blank()
    pixel.grid(img, 18, 27, ".cc.\ncCWc\ncCCc\n.cc.", {"c": CYAN[2], "C": CYAN[3], "W": CYAN[4]})
    return img


# Cables ----------------------------------------------------------------------------------------------

ZAP = (((21, 14), (18, 17), (22, 19), (17, 23)), ((38, 12), (41, 16), (37, 18), (43, 22)), ((12, 25), (9, 29), (13, 31)), ((33, 24), (37, 28), (33, 31), (38, 35)))


def cable_mast(state: str, frame: int) -> np.ndarray:
    """A pole with a flower of sun leaves on top and glass pods on its arms. Cables run down to the box at its foot."""
    f = Garden(3, 5, seed=4)
    live = state == "steady" or (state == "sparking" and frame in (0, 2)) or (state == "chewed" and frame == 1)
    c = CYAN if live else [CYAN[0], mix(CYAN[0], CYAN[1], 0.3), mix(CYAN[0], CYAN[1], 0.7), CYAN[1], CYAN[2]]
    layers = [f.trunk([(24, 76), (24, 15)], [6, 4.4], roots=[([(22, 72), (17, 78)], [4, 3]), ([(26, 72), (31, 78)], [4, 3])]), f.limb([(8, 24), (40, 21)], [3.4, 3.4], "jungle_bark"), f.limb([(24, 34), (12, 24)], [2.4, 2.2], "jungle_bark"), f.limb([(24, 34), (36, 22)], [2.4, 2.2], "jungle_bark")]
    # Leaves of dark glass that turn to the sun.
    sun = f.blank()
    glass = tones(RAMP["blue"][0], mix(RAMP["blue"][1], CYAN[0], 0.4), mix(RAMP["blue"][2], CYAN[1], 0.45), mix(CYAN[1], CYAN[2], 0.5), CYAN[3])
    for angle in (-172, -8, -146, -34, -118, -62, -90):
        f.leaf(sun, 24, 16, angle, 15, 7, glass)
    pixel.rect(sun, 22, 15, 4, 3, AMBER[2])
    pixel.rect(sun, 22, 15, 3, 1, AMBER[3])
    layers.append(f.layer(sun))
    for x, y in ((8, 25), (40, 22)):
        layers.append(_pod(f, x - 3, y, c))
    # Cables: from the arms to the pole, then down to the box.
    lines = f.blank()
    cuts = {"steady": (), "sparking": (), "chewed": ("right",)}[state]
    for name, points in (("left", ((9, 33), (13, 41), (20, 47), (20, 64))), ("right", ((39, 30), (36, 40), (28, 46), (28, 64)))):
        for a, b in zip(points, points[1:]):
            if name in cuts and a[1] >= 40:
                continue
            stroke = f.stroke(a, b)
            pixel.paint(lines, pixel.shift(stroke, 1, 0), BARK[0])
            pixel.paint(lines, stroke, c[2] if live else CYAN[1])
            pixel.paint(lines, stroke & (f.yy % 7 == 0), AMBER[2])
    layers.append(f.layer(lines))
    if cuts:
        # Three sets of very small teeth.
        layers.append(f.grid("c...\n.c.c\nc.cc\n.cc.\n.cc.", {"c": AMBER[2]}, 34, 38))
        layers.append(f.grid(".cc.\n.cc.\ncc.c\n.c.c", {"c": AMBER[2]}, 26, 53))
    box = f.blank()
    pixel.rect(box, 16, 63, 16, 11, STONE[2])
    pixel.rect(box, 16, 63, 16, 1, STONE[4])
    pixel.rect(box, 16, 64, 1, 10, STONE[3])
    pixel.rect(box, 30, 64, 2, 10, STONE[1])
    pixel.rect(box, 16, 73, 16, 1, STONE[1])
    pixel.grid(box, 19, 66, ".####.\n#...#.\n#.#.#.\n#.###.\n#.....", {"#": c[2]})
    pixel.rect(box, 27, 66, 2, 4, c[3])
    layers.append(f.layer(box))
    layers.append(f.grid("mmm..\n.Mmm.\n..m..", {"m": FERN[2], "M": MOSSY[2]}, 16, 61))
    out = f.done(layers, (27, 77, 14, 2.4))
    if state == "sparking":
        _zap(out, ZAP[frame])
        _zap(out, ZAP[(frame + 2) % 4][:3])
    elif state == "chewed":
        _zap(out, ((35, 43), (38, 46), (35, 48)) if frame % 2 else ((28, 50), (25, 48), (29, 45)))
    return out


def mast_light(state: str, frame: int) -> np.ndarray:
    """Only what shines on a mast."""
    f = Garden(3, 5)
    img = f.blank()
    live = state == "steady" or (state == "sparking" and frame in (0, 2)) or (state == "chewed" and frame == 1)
    if live:
        for x, y in ((8, 25), (40, 22)):
            pixel.over(img, _pod_core(f, x - 3, y))
        for a, b in (((20, 47), (20, 60)),) + ((((28, 46), (28, 60)),) if state != "chewed" else ()):
            pixel.paint(img, f.stroke(a, b), CYAN[3 if state == "steady" and (frame % 4) == 1 else 2])
        pixel.rect(img, 27, 66, 2, 4, CYAN[3])
    if state == "sparking":
        _zap(img, ZAP[frame])
        _zap(img, ZAP[(frame + 2) % 4][:3])
    elif state == "chewed":
        _zap(img, ((35, 43), (38, 46), (35, 48)) if frame % 2 else ((28, 50), (25, 48), (29, 45)))
    return img


def _zap(img: np.ndarray, points: tuple) -> None:
    """A small jagged spark."""
    f = Garden(img.shape[1] // 16, img.shape[0] // 16)
    for a, b in zip(points, points[1:]):
        stroke = f.stroke(a, b)
        pixel.paint(img, pixel.shift(stroke, 0, 1), AMBER[2])
        pixel.paint(img, stroke, AMBER[4])
    x, y = points[0]
    for dx, dy in ((-2, -1), (2, -2), (1, 2)):
        pixel.put(img, x + dx, y + dy, AMBER[3])


def _pod(f: Garden, x: int, y: int, c: list[str]) -> np.ndarray:
    """A lamp like a seed pod: a green cap, and glass that ends in a point."""
    return f.grid("...g...\n..gGg..\n.gGGgg.\n.cCCcc.\ncCWCCcd\ncCWCCcd\ncCCCccd\n.cCccd.\n..ccd..\n...d...", {"g": FERN[1], "G": FERN[3], "c": c[2], "C": c[3], "W": c[4], "d": c[1]}, x, y)


def _pod_core(f: Garden, x: int, y: int) -> np.ndarray:
    return f.grid(".......\n.......\n.......\n.cCCcc.\ncCWCCcd\ncCWCCcd\ncCCCccd\n.cCccd.\n..ccd..\n...d...", {"c": CYAN[2], "C": CYAN[3], "W": CYAN[4], "d": mix(CYAN[1], CYAN[2], 0.6)}, x, y, line=False)


def porch_lamp() -> np.ndarray:
    """A bent sapling with a seed pod of glass. By day, or without current, the glass is only blue."""
    f = Garden(1, 3)
    dim = [CYAN[0], mix(CYAN[0], CYAN[1], 0.45), mix(CYAN[1], WET[2], 0.35), mix(CYAN[1], CYAN[2], 0.5), CYAN[3]]
    layers = [f.limb([(5, 45), (5, 24), (6, 17), (10, 14)], [3.4, 2.8, 2.4, 2], "jungle_bark"), _pod(f, 7, 15, dim)]
    img = f.blank()
    f.leaf(img, 5, 26, -150, 6, 3.4, FRESH_LEAF)
    f.leaf(img, 6, 17, -110, 7, 3.6, FRESH_LEAF)
    for y in range(28, 44, 5):
        pixel.put(img, 4 + y % 2, y, CYAN[1])
    layers.append(f.layer(img))
    return f.done(layers, (7, 45.5, 6, 1.6))


def porch_light(state: str, frame: int) -> np.ndarray:
    """The light in the pod: it flickers while the cables spark, and breathes when all is well."""
    f = Garden(1, 3)
    img = f.blank()
    if state == "flicker" and frame in (1, 3):
        if frame == 1:
            pixel.grid(img, 7, 20, "..c..\n.c.c.\n..c..", {"c": CYAN[2]})
        return img
    img = _pod_core(f, 7, 15)
    if state == "lit":
        ring = ((f.xx + 0.5 - 10.5) ** 2 + (f.yy + 0.5 - 20.5) ** 2) ** 0.5
        halo = (ring > 5.4) & (ring < 7.0 + (frame % 3 == 1)) & ((f.xx * 3 + f.yy * 5 + frame) % 6 < 2)
        pixel.paint(img, halo & (img[..., 3] == 0), CYAN[2])
    return img


def light_pool(color: str) -> np.ndarray:
    """Loose pixels of light on the ground, thicker toward the lamp."""
    f = Garden(5, 3)
    r = {"cyan": CYAN, "hearth": HEARTH}[color]
    img = f.blank()
    d = ((f.xx + 0.5 - 40) / 40) ** 2 + ((f.yy + 0.5 - 24) / 23) ** 2
    dither = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[f.yy % 4, (f.xx + f.yy // 4 % 2 * 2) % 4]
    pixel.paint(img, (d < 1) & (dither < 1) & (f.yy % 8 < 4), r[1])
    pixel.paint(img, (d < 0.66) & (dither < 1), r[1])
    pixel.paint(img, (d < 0.36) & (dither < 2), r[2 if color == "hearth" else 1])
    pixel.paint(img, (d < 0.14) & (dither < 4), r[2])
    return img


def cable(kind: str) -> np.ndarray:
    """A cable on the ground, pegged down, with a cuff of light every few steps."""
    w, h = {"across": (3, 1), "down": (1, 3), "bend_se": (1, 1), "bend_sw": (1, 1), "bend_ne": (1, 1), "bend_nw": (1, 1)}[kind]
    f = Garden(w, h)
    img = f.blank()

    def lay(points: list[tuple[int, int]]) -> None:
        for x, y in points:
            pixel.put(img, x, y + 1, TURF_SHADE)
            pixel.put(img, x + 1, y + 1, TURF_SHADE)
        for x, y in points:
            pixel.put(img, x, y - 1, IRON[2])
            pixel.put(img, x, y, IRON[1])

    if kind == "across":
        lay([(x, 8 + (0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0)[x // 2 % 12]) for x in range(f.w)])
        cuffs = [(12, 7), (36, 7)]
    elif kind == "down":
        for y in range(f.h):
            x = 8 + (0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0)[y // 2 % 12]
            pixel.put(img, x - 1, y, IRON[2])
            pixel.put(img, x, y, IRON[1])
            pixel.put(img, x + 1, y, TURF_SHADE)
        cuffs = [(7, 12), (7, 36)]
    else:
        south, east = kind[5] == "s", kind[6] == "e"
        for y in range(16):
            if (y >= 8) == south or y == 8:
                pixel.put(img, 7, y, IRON[2])
                pixel.put(img, 8, y, IRON[1])
                pixel.put(img, 9, y, TURF_SHADE)
        lay([(x, 8) for x in range(16) if (x >= 8) == east or x == 8])
        cuffs = [(7, 7)]
    for x, y in cuffs:
        pixel.rect(img, x - 1, y - 1, 4, 4, BARK[0])
        pixel.rect(img, x, y, 2, 2, CYAN[2])
        pixel.put(img, x, y, CYAN[3])
    return img


TURF_SHADE = JUNGLE[2]


def cable_spark(frame: int) -> np.ndarray:
    f = Garden(1, 1)
    img = f.blank()
    if frame != 3:
        _zap(img, (((5, 9), (8, 5), (7, 9), (12, 6)), ((8, 10), (4, 6), (9, 6)), ((7, 8), (11, 4), (11, 9)))[frame])
    return img


def overhead(state: str) -> np.ndarray:
    """A cable that hangs between two high places, six tiles long, with leaves on it and small lights in it."""
    f = Garden(6, 2)
    img = f.blank()
    for x in range(f.w):
        y = 3 + round(16 * 4 * ((x + 0.5) / f.w) * (1 - (x + 0.5) / f.w))
        pixel.put(img, x, y, IRON[2])
        pixel.put(img, x, y + 1, IRON[0])
        if x % 16 == 8:
            pixel.rect(img, x - 1, y - 1, 3, 4, IRON[0])
            pixel.rect(img, x, y, 1, 2, CYAN[2 if state == "live" else 1])
        elif x % 16 in (2, 13):
            pixel.put(img, x, y + 2, FERN[2])
            pixel.put(img, x + 1, y + 2, FERN[1])
            pixel.put(img, x, y + 3, FERN[1])
    return img


# Plants with labels --------------------------------------------------------------------------------

def plant_bed(look: int) -> np.ndarray:
    """A bed edged with stones. Every plant wears a label, and some labels are longer than the plant."""
    f = Hut(4, 3, seed=20 + look)
    img = f.blank()
    soil = f.box(2, 28, 60, 18)
    pixel.paint(img, soil, EARTH[0])
    pixel.paint(img, soil & ((f.xx * 3 + f.yy * 5) % 11 < 2), EARTH[1])
    layers = [f.layer(img)]
    spots = ((10, 34), (24, 34), (39, 34), (54, 34), (16, 43), (32, 43), (48, 43))
    for k, (x, y) in enumerate(spots):
        plant = f.blank()
        kind = (k * 3 + look * 2) % 6
        if kind == 0:  # a rosette
            for angle in (-160, -20, -130, -50, -90):
                f.leaf(plant, x, y, angle, 9, 4.6, GOLD_LEAF)
        elif kind == 1:  # a tall flower
            pixel.paint(plant, f.stroke((x, y), (x + 1, y - 15)), FERN[2])
            f.leaf(plant, x, y - 4, -150, 7, 4, FRESH_LEAF)
            f.leaf(plant, x, y - 6, -30, 7, 4, FRESH_LEAF)
            pixel.grid(plant, x - 2, y - 20, ".pPp.\npPyPp\nPyWyP\npPyPp\n.pPp.", {"p": RAMP["coral_pink"][2], "P": RAMP["coral_pink"][3], "y": AMBER[3], "W": AMBER[4]})
        elif kind == 2:  # a fern
            for angle, bend in ((205, -5), (-25, 5), (235, -4), (-55, 4), (-90, 0)):
                f.frond(plant, x, y, angle, 11, 5, FRESH_LEAF, bend)
        elif kind == 3:  # peppers
            for angle in (-140, -40, -100, -75):
                f.leaf(plant, x, y - 3, angle, 9, 4.4, MID_LEAF)
            for dx, dy in ((-5, -6), (3, -9), (0, -4), (5, -5)):
                pixel.rect(plant, x + dx, y + dy, 2, 3, RED[2])
                pixel.put(plant, x + dx, y + dy, RED[3])
        elif kind == 4:  # something that glows a little
            for angle in (-120, -60, -90):
                f.leaf(plant, x, y, angle, 12, 3.4, DEEP_LEAF)
            for dx, dy in ((-6, -10), (0, -13), (6, -10)):
                pixel.grid(plant, x + dx - 1, y + dy - 1, ".c.\ncWc\n.c.", {"c": CYAN[2], "W": CYAN[4]})
        else:  # orchids
            for angle in (-165, -15, -140, -40):
                f.leaf(plant, x, y, angle, 7, 4, FRESH_LEAF)
            pixel.paint(plant, f.stroke((x, y - 1), (x + 2, y - 12)), FERN[1])
            pixel.grid(plant, x - 1, y - 14, ".oO.oO.\noOWoOWo\n.o.P.P.", {"o": ORCHID[2], "O": ORCHID[3], "W": ORCHID[4], "P": ORCHID[1]})
        layers.append(f.layer(plant))
        layers.append(f.label(x + 3, y - 3, 6 if k % 3 else 8))
    rim = f.blank()
    for k in range(10):
        _stone(rim, 4 + k * 6, 46 - (k in (0, 9)), k)
    layers.append(rim)
    return f.done(layers, (34, 47, 30, 1.6))


def height_chart() -> np.ndarray:
    """A post with a notch for every month of Kate, each with a label. The highest is above everybody's guess."""
    f = Hut(2, 4)
    layers = [f.trunk([(12, 61), (12, 4)], [9, 8], moss=False)]
    img = f.blank()
    for k, y in enumerate((54, 51, 48, 44, 41, 37, 34, 30, 26, 22, 18, 13)):
        pixel.rect(img, 9, y, 6 if k % 3 else 8, 1, WOVEN[4])
        pixel.rect(img, 9, y + 1, 6 if k % 3 else 8, 1, BARK[0])
    layers.append(f.layer(img))
    for x, y in ((18, 49), (18, 39), (18, 29), (18, 19), (17, 10)):
        layers.append(f.label(x, y, 8))
    layers.append(f.grid("..r..\n.rRr.\nrRRRr", {"r": HEARTH[1], "R": HEARTH[2]}, 10, 2))
    return f.done(layers, (14, 62, 8, 1.8))


def hat_rack() -> np.ndarray:
    """Hats, all labelled, because they were mixed up once and it took a week."""
    f = Hut(3, 3)
    layers = [f.limb([(6, 45), (6, 10)], [3, 3], "jungle_bark"), f.limb([(42, 45), (42, 10)], [3, 3], "jungle_bark"), f.limb([(3, 14), (45, 14)], [3, 3], "jungle_bark"), f.limb([(5, 30), (43, 30)], [3, 3], "jungle_bark")]
    hat = "...hhhhh...\n..hHHhhhh..\n..hHhhhhd..\n..bbbbbbb..\nhhHhhhhhhdd\n.ddddddddd."
    for k, (x, y, ramp, band) in enumerate(((2, 9, "straw", "red"), (18, 9, "verdigris", "coral_gold"), (34, 8, "straw", "teal"), (10, 25, "rust", "cream"), (27, 25, "straw", "plum"))):
        r = RAMP[ramp]
        layers.append(f.grid(hat, {"h": r[2], "H": r[3], "d": r[1], "b": RAMP[band][2]}, x, y))
        layers.append(f.label(x + 7, y + 6, 6))
    return f.done(layers, (26, 46, 21, 1.6))


# Everything else -----------------------------------------------------------------------------------

def mango_baskets() -> np.ndarray:
    f = Garden(2, 2)
    b = palette.keys(**{"0123": "woven"})
    ink = {"g": FERN[2], "G": FERN[3], "y": AMBER[2], "Y": AMBER[3], "r": RED[2], "R": RED[3]} | b
    one = "...yY.gG....\n.yYyygGgrR..\nyYyyrRgyYrr.\n331313131331\n323232323231\n.21212121211\n.32323232321\n.21212121211\n..222222221.."
    two = "..gG.gG...\n.gGggGgyY.\n3131313133\n2323232321\n1212121211\n2323232321\n.12222211."
    return f.done([f.grid(two, ink, 18, 14), f.grid(one, ink, 3, 19)], (17, 29, 14, 2.4))


def drums() -> np.ndarray:
    """The log drum that sets the time for clapping, and a small one for whoever is smallest."""
    f = Garden(3, 2, seed=6)
    skin = {"s": SAIL[2], "S": SAIL[3], "d": SAIL[1]}
    layers = [f.limb([(14, 27), (14, 14)], [18, 20], "rust", dark=2)]
    img = f.blank()
    pixel.paint(img, ((f.xx + 0.5 - 14) / 10) ** 2 + ((f.yy + 0.5 - 11) / 4.4) ** 2 < 1, SAIL[2])
    pixel.paint(img, ((f.xx + 0.5 - 13) / 8) ** 2 + ((f.yy + 0.5 - 10.4) / 3) ** 2 < 1, SAIL[3])
    for x in range(5, 24, 4):
        pixel.paint(img, f.stroke((x, 15), (x + 2, 21)) | f.stroke((x + 2, 21), (x + 4, 15)), WOVEN[3])
    pixel.rect(img, 5, 22, 18, 2, HEARTH[2])
    pixel.rect(img, 5, 23, 18, 1, HEARTH[1])
    layers.append(f.layer(img))
    layers.append(f.limb([(36, 28), (36, 20)], [12, 13], "teal", dark=2))
    layers.append(f.grid("..SSSSSSS..\n.SSSSSSSSs.\nsSSSSSSSssd\n.sssssssdd.", skin, 31, 14))
    layers.append(f.grid("w.w.w.w.w\n.w.w.w.w.", {"w": AMBER[2]}, 32, 23))
    layers += [f.limb([(24, 27), (30, 12)], [1.8, 1.8], "woven"), f.dots([(30, 11, HEARTH[2]), (31, 11, HEARTH[1])])]
    return f.done(layers, (26, 30, 21, 2))


def firewood() -> np.ndarray:
    f = Garden(2, 2)
    end = ".3333.\n344443\n341143\n344443\n.3333."
    ink = {"3": BARK[3], "4": WOVEN[3], "1": WOVEN[1]}
    layers = [f.grid(end, ink, x, y) for x, y in ((2, 25), (8, 25), (14, 25), (20, 25), (26, 25), (5, 20), (11, 20), (17, 20), (23, 20), (8, 15), (14, 15), (20, 15))]
    axe = [f.limb([(26, 19), (18, 9)], [2, 2], "woven"), f.grid("..22.\n.2333\n23333\n.223.", {"2": IRON[2], "3": IRON[3]}, 14, 6)]
    return f.done(layers + axe, (18, 30, 15, 1.8))


def mail_box() -> np.ndarray:
    """A hollow gourd with a door. The flag is up, and it is full."""
    f = Garden(1, 3)
    layers = [f.limb([(8, 45), (8, 24)], [3.4, 3], "jungle_bark"), f.limb([(8, 21), (8, 12)], [12, 8], "rust")]
    layers.append(f.grid(".ddddd.\nddDDDdd\ndWWwwWd\nd.WWw.d\nddddddd", {"d": BARK[1], "D": BARK[0], "W": SAIL[3], "w": SAIL[2], ".": BARK[0]}, 4, 17))
    layers.append(f.grid("WWWW\nWrWw\n.www", {"W": SAIL[3], "w": SAIL[2], "r": RED[2]}, 10, 15))
    layers.append(f.grid("rrr\nrRr\ns..\ns..\ns..", {"r": RED[2], "R": RED[3], "s": BARK[3]}, 1, 7))
    img = f.blank()
    f.leaf(img, 8, 9, -130, 8, 4, FRESH_LEAF)
    f.leaf(img, 8, 9, -50, 8, 4, FRESH_LEAF)
    layers.append(f.layer(img))
    return f.done(layers, (10, 45.5, 6, 1.6))


def bram_net() -> np.ndarray:
    """Bram's net on its pole. It has never caught anything. It is mended in eleven places."""
    f = Garden(2, 3)
    layers = [f.limb([(8, 45), (18, 14)], [2.6, 2.4], "woven")]
    hoop = f.blank()
    ring = ((f.xx + 0.5 - 21) / 8) ** 2 + ((f.yy + 0.5 - 10) / 6) ** 2
    pixel.paint(hoop, (ring < 1) & (ring > 0.62), BARK[3])
    bag = pixel.poly(f.w, f.h, [(13, 11), (29, 11), (30, 22), (26, 32), (22, 34), (17, 24)])
    layers.append(f.net([(13, 11), (29, 11), (30, 22), (26, 32), (22, 34), (17, 24)], [], "sailcloth"))
    patch = f.blank()
    for x, y, ramp in ((19, 17, "red"), (25, 21, "teal"), (22, 27, "coral_gold")):
        pixel.rect(patch, x, y, 3, 3, RAMP[ramp][2])
    pixel.paint(patch, ~bag, "#000000")
    patch[~bag] = 0
    layers += [patch, f.layer(hoop)]
    return f.done(layers, (11, 45.6, 7, 1.6))


def washing() -> np.ndarray:
    """A line between two poles. One small coat is mostly pockets."""
    f = Garden(5, 3)
    layers = [f.limb([(3, 46), (3, 10)], [3.4, 3], "jungle_bark"), f.limb([(77, 46), (77, 10)], [3.4, 3], "jungle_bark")]
    line = f.blank()
    for x in range(3, 78):
        pixel.put(line, x, 12 + (abs(x - 40) < 26) + (abs(x - 40) < 14), WOVEN[4])
    layers.append(f.layer(line))
    coat = {"o": RAMP["rust"][3], "O": RAMP["rust"][4], "d": RAMP["rust"][1], "t": RAMP["canvas"][2], "c": SAIL[3], "p": RAMP["olive"][2], "b": AMBER[2]}
    layers.append(f.grid("..Oo.cc.oo..\n.OoooccooodO\nOooootcooodd\ntoppocoppodt\ntoppocoppodt\n.ooooboooo..\n.opppopppd..\n.opppopppd..\n.ooooboood..\n.oooo.oood..\n.ddd...ddd..", coat, 9, 13))
    shirt = ".ss...ss.\nsSsssssss\nsSsssssdd\n.Ssssssd.\n.Ssssssd.\n.Ssssssd.\n.Ssssssd.\n.ddddddd."
    for x, y, ramp in ((26, 14, "teal"), (57, 14, "ribbon_lilac")):
        r = RAMP[ramp]
        layers.append(f.grid(shirt, {"s": r[2], "S": r[3], "d": r[1]}, x, y))
    sock = "ss.\nsS.\nss.\nsSs\n.ss"
    for x, ramp in ((39, "red"), (44, "coral_gold"), (49, "mist")):
        r = RAMP[ramp]
        layers.append(f.grid(sock, {"s": r[2], "S": r[3]}, x, 14))
    layers.append(f.grid("cccc\nccck", {"c": SAIL[3], "k": SLATE[1]}, 14, 24))
    return f.done(layers)


def sign_post() -> np.ndarray:
    """The town sign. Children have added to it."""
    f = Garden(4, 3)
    layers = [f.trunk([(10, 46), (10, 6)], [5, 5]), f.trunk([(54, 46), (54, 6)], [5, 5])]
    board = f.blank()
    pixel.rect(board, 4, 11, 56, 18, WOVEN[2])
    pixel.rect(board, 4, 11, 56, 1, WOVEN[4])
    pixel.rect(board, 4, 28, 56, 1, WOVEN[1])
    pixel.rect(board, 4, 19, 56, 1, WOVEN[1])
    ink = {"#": BARK[0]}
    word = {"F": "###\n#..\n##.\n#..\n#..", "E": "###\n#..\n##.\n#..\n###", "R": "##.\n#.#\n##.\n#.#\n#.#", "N": "#..#\n##.#\n#.##\n#..#\n#..#", "H": "#.#\n#.#\n###\n#.#\n#.#", "O": ".#.\n#.#\n#.#\n#.#\n.#.", "L": "#..\n#..\n#..\n#..\n###", "W": "#.#\n#.#\n###\n###\n#.#"}
    x = 11
    for letter in "FERNHOLLOW":
        pixel.grid(board, x, 13, word[letter], ink)
        x += word[letter].index("\n") + 1
    pixel.grid(board, 10, 22, "r.r...rr..\nrrr..r..r.\n.r...rr.r.", {"r": RED[2]})
    pixel.grid(board, 26, 21, "...o....\n..hrh...\n.hhrhh..\nhhhrhhh.\nhhhrrhhh", {"o": AMBER[2], "h": SLATE[1], "r": RED[2]})
    pixel.grid(board, 42, 22, ".g..g..\ngGggGg.\n.g.sg..\n..ss...", {"g": FERN[1], "G": FERN[2], "s": FERN[1]})
    layers.append(f.layer(board))
    img = f.blank()
    for x, y, angle in ((10, 8, -140), (10, 8, -50), (54, 8, -130), (54, 8, -40), (10, 7, -92), (54, 7, -88)):
        f.leaf(img, x, y, angle, 9, 5, FRESH_LEAF)
    layers.append(f.layer(img))
    return f.done(layers, (34, 46, 28, 1.8))


def notice_board() -> np.ndarray:
    f = Hut(3, 3, seed=8)
    layers = [f.trunk([(8, 46), (8, 14)], [4, 4]), f.trunk([(40, 46), (40, 14)], [4, 4])]
    board = f.blank()
    pixel.rect(board, 4, 16, 40, 21, WOVEN[1])
    pixel.rect(board, 5, 17, 38, 19, WOVEN[2])
    for x, y, w, h, color in ((7, 19, 9, 10, SAIL[3]), (18, 18, 8, 7, RAMP["ribbon_pink"][3]), (28, 20, 12, 8, SAIL[3]), (18, 27, 9, 8, HEARTH[4]), (30, 30, 10, 5, SAIL[2]), (8, 31, 8, 4, RAMP["mist"][2])):
        pixel.rect(board, x, y, w, h, color)
        for k in range(y + 2, y + h - 1, 2):
            pixel.rect(board, x + 1, k, w - 3 - (k % 3), 1, SLATE[2])
        pixel.put(board, x + w // 2, y, RED[2])
    layers.append(f.layer(board))
    roof = f.blank()
    for x in (2, 9, 16, 23, 30, 37, 44):
        f.leaf(roof, x + 1, 5, 90 + (x - 23) * 0.9, 13, 9, GOLD_LEAF if x % 2 else FRESH_LEAF, blunt=True)
    pixel.rect(roof, 3, 4, 42, 2, BARK[3])
    pixel.rect(roof, 3, 5, 42, 1, BARK[1])
    layers.append(f.layer(roof))
    return f.done(layers, (26, 46, 20, 1.6))


def hammock() -> np.ndarray:
    """A hammock between two posts, on a deck without a railing. It is always still warm."""
    f = Garden(4, 2)
    layers = [f.limb([(4, 30), (4, 3)], [3.6, 3.2], "jungle_bark"), f.limb([(60, 30), (60, 3)], [3.6, 3.2], "jungle_bark")]
    img = f.blank()
    teal, red = RAMP["teal"], RAMP["coral_gold"]
    for x in range(12, 53):
        t = (x - 32) / 21
        y = 23 - round(12 * t * t)
        tall = 7 - round(3 * abs(t))
        stripe = (x // 3) % 3
        color = (teal[2], red[2], SAIL[3])[stripe]
        pixel.rect(img, x, y - tall + 1, 1, tall, color)
        pixel.put(img, x, y - tall + 1, (teal[3], red[3], SAIL[3])[stripe])
        pixel.put(img, x, y, (teal[1], red[1], SAIL[1])[stripe])
    for a, b in (((5, 7), (13, 10)), ((5, 7), (13, 13)), ((59, 7), (51, 10)), ((59, 7), (51, 13))):
        pixel.paint(img, f.stroke(a, b), WOVEN[4])
    layers.append(f.layer(img))
    layers.append(f.grid(".cccc.\ncCCCcc\ncccccd\n.dddd.", {"c": SAIL[2], "C": SAIL[3], "d": SAIL[1]}, 14, 9))
    return f.done(layers, (33, 29.6, 24, 1.8))


def puddle(frame: int) -> np.ndarray:
    """A puddle with a paper boat in it, and small wet footprints that lead away from it."""
    f = Garden(3, 1)
    img = f.blank()
    d = ((f.xx + 0.5 - 17) / 15) ** 2 + ((f.yy + 0.5 - 8.5) / 6) ** 2 + ((f.xx * 7 // 5 + f.yy) % 9 == 0) * 0.05
    pixel.paint(img, d < 1.12, EARTH[1])
    pixel.paint(img, d < 0.92, WATER[2])
    pixel.paint(img, d < 0.62, SHALLOW_BASE)
    pixel.paint(img, (d < 0.92) & (f.yy < 5), WATER[1])
    ring = (0.16, 0.3, 0.44, 0.58)[frame]
    pixel.paint(img, (np.abs(d - ring) < 0.05) & (d < 0.8), WATER[3])
    x = 15 + (0, 1, 1, 0)[frame]
    pixel.grid(img, x, 4, "..W...\n..Ww..\n..Www.\nWWWwww\n.Www..", {"W": SAIL[3], "w": SAIL[2]})
    for px, py in ((33, 10), (37, 6), (41, 10), (45, 6)):
        pixel.rect(img, px, py, 2, 2, WATER[1])
    return img


def stepping_stones() -> np.ndarray:
    f = Garden(2, 1)
    img = f.blank()
    for x, y in ((8, 8), (24, 9)):
        d = ((f.xx + 0.5 - x) / 6.5) ** 2 + ((f.yy + 0.5 - y) / 4.6) ** 2
        pixel.paint(img, (((f.xx + 0.5 - x) / 7.6) ** 2 + ((f.yy + 0.5 - y - 1.4) / 5.4) ** 2) < 1, WATER[3])
        pixel.paint(img, pixel.shift(d < 1, 0, 1), WET[0])
        pixel.paint(img, d < 1, SLAB[2])
        pixel.paint(img, (d < 1) & ~pixel.shift(d < 1, 1, 1), SLAB[4])
        pixel.paint(img, (d < 1) & ~pixel.shift(d < 1, -1, -1), SLAB[1])
        pixel.grid(img, x - 4, y - 2, "mM\n.m", {"m": FERN[1], "M": MOSSY[2]})
    return img


def waterfall(frame: int) -> np.ndarray:
    """The brook comes over the ledge: two tiles wide, two of fall and one of foam."""
    f = Garden(4, 3)
    img = f.blank()
    w = [WATER[1], WATER[2], mix(WATER[2], WATER[3], 0.5), WATER[3], WATER[4]]
    for x in range(16, 48):
        lane = (x * 5) % 7
        for y in range(0, 36):
            v = (y - frame * 4 + (x * 11) % 16) % 16
            color = w[3] if v < 3 + lane % 3 else w[2] if v < 10 else w[1]
            if lane == 0:
                color = w[4] if v < 8 else w[3]
            if x in (16, 47):
                color = w[0]
            pixel.put(img, x, y, color)
    for k in range(9):
        cx, r = 13 + k * 4.8, 3 + (k * 3 + frame) % 3
        pixel.paint(img, ((f.xx + 0.5 - cx) / (r + 1.4)) ** 2 + ((f.yy + 0.5 - 38 - (k % 2) * 2) / r) ** 2 < 1, WATER[3])
    for k in range(9):
        cx, r = 13 + k * 4.8, 2 + (k * 3 + frame) % 3
        pixel.paint(img, ((f.xx + 0.5 - cx) / (r + 1)) ** 2 + ((f.yy + 0.5 - 37 - (k % 2) * 2) / r) ** 2 < 1, WATER[4])
    # Stones on either side hold it together.
    layers = [img]
    stone = f.blank()
    for x, y, k in ((13, 5, 0), (12, 13, 1), (14, 22, 2), (13, 31, 0), (51, 6, 1), (52, 15, 0), (50, 24, 2), (52, 32, 1)):
        _stone(stone, x, y, k)
    layers.append(stone)
    layers.append(f.grid("mM.\nmmM\n.m.", {"m": FERN[1], "M": MOSSY[2]}, 10, 1))
    layers.append(f.grid(".mM\nMmm\n.mm", {"m": FERN[1], "M": MOSSY[2]}, 51, 10))
    return f.done(layers[:1] + layers[1:])


CHEST_SHUT = "....bbbbbbbb....\n..bb33333333bb..\n.b332222222233b.\n.bbbbbbTTbbbbbb.\n.332222tM222221.\n.322g22tt22g221.\n.32gGg2222gGg21.\n.322g222222g221.\n.bbbbbbbbbbbbbb.\n.211111111111 1.".replace(" ", "1")
CHEST_OPEN = "..bbbbbbbbbbbb..\n.b333333333333b.\n.b322222222223b.\n.b222222222222b.\n.bbbbbbbbbbbbbb.\n.00000000000000.\n.0k0000kk0000k0.\n.bbbbbbTTbbbbbb.\n.332222tM222221.\n.322g22tt22g221.\n.32gGg2222gGg21.\n.322g222222g221.\n.bbbbbbbbbbbbbb.\n.21111111111111."


def chest(open_: bool) -> np.ndarray:
    """A chest lacquered red, so that it stands out on planks, with a leaf on either side of the lock."""
    f = Garden(1, 1)
    rows = CHEST_OPEN if open_ else CHEST_SHUT
    ink = {str(i): c for i, c in enumerate(RAMP["red"])} | {"b": BARK[1], "t": AMBER[2], "T": AMBER[3], "M": BARK[0], "g": AMBER[2], "G": AMBER[3], "k": AMBER[2], "0": BARK[0]}
    return f.done([f.grid(rows, ink, 0, 15 - len(rows.split("\n")))], (9, 15, 8, 1))


def lift_station(turning: bool, frame: int) -> np.ndarray:
    """The basket lift: a frame of whole trunks, a wheel as high as two people, and a rope that goes up into the mist."""
    f = Garden(4, 6, seed=14)
    layers = [f.trunk([(12, 95), (22, 24)], [7, 6]), f.trunk([(54, 95), (44, 24)], [7, 6]), f.limb([(14, 74), (52, 74)], [4, 4], "jungle_bark"), f.trunk([(14, 26), (52, 24)], [6, 6], moss=False)]
    ropes = f.blank()
    for (x0, y0), (x1, y1) in (((21, 38), (10, -1)), ((45, 38), (62, 2))):
        stroke = f.stroke((x0, y0), (x1, y1))
        pixel.paint(ropes, stroke, WOVEN[4])
        pixel.paint(ropes, stroke & (f.yy % 3 == 0), WOVEN[2])
        pixel.paint(ropes, pixel.shift(stroke, 1, 0) & ~stroke, BARK[0])
    layers.append(ropes)
    wheel = f.blank()
    cx, cy = 33, 40
    d = ((f.xx + 0.5 - cx) ** 2 + (f.yy + 0.5 - cy) ** 2) ** 0.5
    pixel.paint(wheel, (d < 16) & (d > 11.5), WOVEN[2])
    pixel.paint(wheel, (d < 16) & (d > 14.6), WOVEN[1])
    pixel.paint(wheel, (d < 14.6) & (d > 13.4), WOVEN[4])
    pixel.paint(wheel, (d < 16) & (d > 11.5) & (f.xx + f.yy > cx + cy + 12), WOVEN[1])
    turn = frame * np.pi / 16 if turning else 0
    for k in range(4):
        a = turn + k * np.pi / 4
        c, s = float(steady.cos(a)), float(steady.sin(a))
        spoke = pixel.poly(f.w, f.h, [(cx + c * 12 - s * 1.4, cy + s * 12 + c * 1.4), (cx - c * 12 - s * 1.4, cy - s * 12 + c * 1.4), (cx - c * 12 + s * 1.4, cy - s * 12 - c * 1.4), (cx + c * 12 + s * 1.4, cy + s * 12 - c * 1.4)])
        pixel.paint(wheel, spoke, WOVEN[3])
    pixel.paint(wheel, d < 4.4, BARK[2])
    pixel.paint(wheel, d < 2.8, AMBER[2])
    pixel.paint(wheel, d < 1.4, AMBER[4])
    layers.append(f.layer(wheel))
    # A bell, a lever, and a label that says how to use them.
    layers.append(f.grid("..b..\n.bBb.\n.bBb.\nbBBbb\n..k..", {"b": AMBER[2], "B": AMBER[3], "k": BARK[0]}, 51, 28))
    layers += [f.limb([(24, 86), (18, 66)], [3, 2.4], "iron"), f.dots([(17, 64, RED[2]), (18, 64, RED[2]), (17, 65, RED[1]), (18, 65, RED[2])])]
    layers.append(f.grid("cccccccc\ncskskssc\ncccccccc\ncsksskcc\ncccccccc", {"c": SAIL[3], "s": SLATE[2], "k": SLATE[1]}, 36, 70))
    pool = f.blank()
    for x, y, angle in ((22, 23, -150), (44, 22, -30), (22, 23, -110), (44, 22, -80)):
        f.leaf(pool, x, y, angle, 10, 5, FRESH_LEAF)
    layers.append(f.layer(pool))
    return f.done(layers)


def old_stone() -> np.ndarray:
    """A carved block of the Tidewrights, older than the town, where the cable from the temple comes in."""
    f = Garden(3, 3, seed=2)
    img = f.blank()
    top = pixel.poly(f.w, f.h, [(6, 12), (14, 6), (42, 6), (42, 12)])
    front = f.box(6, 12, 34, 33)
    side = pixel.poly(f.w, f.h, [(40, 12), (43, 7), (43, 40), (40, 45)])
    pixel.paint(img, side, STONE[1])
    pixel.paint(img, front, STONE[2])
    pixel.paint(img, top, STONE[3])
    pixel.rect(img, 6, 12, 34, 1, STONE[4])
    pixel.rect(img, 6, 12, 1, 33, STONE[3])
    for x, y in ((9, 17), (30, 38), (22, 41), (34, 20), (11, 36)):
        pixel.rect(img, x, y, 3, 1, STONE[1])
    layers = [f.layer(img)]
    groove = f.blank()
    # Waves below, a wheel of leaves above: a new carving, not a copy of any people's signs.
    for k in range(6):
        f.leaf(groove, 23, 24, k * 60 - 90, 9, 4, [STONE[0], STONE[1], STONE[1], STONE[3], STONE[4]], line=False, veins=False)
    pixel.paint(groove, (f.xx + 0.5 - 23) ** 2 + (f.yy + 0.5 - 24) ** 2 < 5, CYAN[2])
    pixel.paint(groove, (f.xx + 0.5 - 22.5) ** 2 + (f.yy + 0.5 - 23.5) ** 2 < 2, CYAN[4])
    for x in range(9, 38):
        y = 38 + (0, -1, -2, -2, -1, 0, 1, 1)[x % 8]
        pixel.put(groove, x, y, CYAN[2])
        pixel.put(groove, x, y + 1, STONE[1])
    layers.append(groove)
    layers.append(f.grid("mmmMmmmm....\n.mmmmm.mmm..\n..m.m...m...\n....d.......", {"m": FERN[1], "M": MOSSY[2], "d": FERN[0]}, 5, 10))
    img = f.blank()
    f.vine(img, 37, 8, 20, MID_LEAF, True)
    layers.append(f.layer(img))
    return f.done(layers, (26, 45, 21, 2.4))


def old_stone_light() -> np.ndarray:
    f = Garden(3, 3)
    img = f.blank()
    pixel.paint(img, (f.xx + 0.5 - 23) ** 2 + (f.yy + 0.5 - 24) ** 2 < 5, CYAN[3])
    pixel.paint(img, (f.xx + 0.5 - 22.5) ** 2 + (f.yy + 0.5 - 23.5) ** 2 < 2, CYAN[4])
    for x in range(9, 36):
        pixel.put(img, x, 38 + (0, -1, -2, -2, -1, 0, 1, 1)[x % 8], CYAN[2 if x % 5 else 3])
    return img


FROG = ("""
................
................
................
................
...gG....gG.....
...gkGGGGgk.....
..gGGGGGGGGg....
..gGlllllGgg....
.gGGGGGGGGGgg...
.ggGgGGGggGgg...
..gg.gggg.gg....
""", """
................
................
................
................
...gG....gG.....
...gkGGGGgk.....
..gGGGGGGGGg....
..gwwwwwwwgg....
.gGwwwwwwwGgg...
.gggwwwwwgGgg...
..gg.www..gg....
""")


def frog(frame: int) -> np.ndarray:
    """A frog who keeps time."""
    f = Garden(1, 1)
    ink = {"g": FERN[1], "G": FERN[3], "k": BARK[0], "l": FERN[0], "w": GOLD_LEAF[4]}
    return f.done([f.grid(FROG[frame], ink, 1, 3)], (8, 14.6, 6, 1.2))


def porch_mat(look: int) -> np.ndarray:
    """A mat at the door. One of them says something, in reeds: COME IN."""
    f = Garden(2, 1)
    r = RAMP[("rust", "verdigris")[look]]
    img = f.blank()
    pixel.rect(img, 3, 3, 26, 10, r[2])
    pixel.rect(img, 3, 3, 26, 1, r[3])
    pixel.rect(img, 3, 12, 26, 1, r[1])
    pixel.rect(img, 5, 5, 22, 1, WOVEN[4])
    pixel.rect(img, 5, 10, 22, 1, WOVEN[4])
    for x in range(6, 26, 4):
        pixel.grid(img, x, 7, ".y.\nyyy", {"y": AMBER[2]})
    return f.done([img])


def bunting() -> np.ndarray:
    """Seed packets on a string, four tiles long."""
    f = Garden(4, 1)
    img = f.blank()
    for x in range(f.w):
        y = 1 + round(5 * 4 * ((x + 0.5) / f.w) * (1 - (x + 0.5) / f.w))
        pixel.put(img, x, y, WOVEN[3])
        if x % 9 == 4 and x < f.w - 3:
            color = (HEARTH, AMBER, CYAN, ORCHID, MOSSY)[x // 9 % 5]
            pixel.grid(img, x - 2, y + 1, "aabbb\naabbb\n.abb.\n..b..", {"a": color[3], "b": color[2]})
    return pixel.outline(img, LINE)
