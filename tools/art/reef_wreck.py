"""Levi's lost ship on Crown Reef, and what the sea has carried away from her. Everybody got off in time.
Used by make_tiles_crownhaven.py. She was a proud ship: warm timber, a royal blue strake, brass, and the crowned anchor.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_tiles_verbena import small
from reef_coral import FOUR, colony, tint, under, waterline
from reef_ground import DEEP_SEA, LAGOON, SAND_RAMP
from shipwright import Yard, chance, curve, sand_drift
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
BLUE, BRASS, WOOD, STONE = RAMP["royal_blue"], RAMP["crown_brass"], RAMP["wood"], RAMP["bridge_stone"]
DARK = "#1d1a30"
LINE.setdefault(pixel.rgb(DARK), DARK)

# The sign of the house of Kingsreach.
CROWNED_ANCHOR = """
...y...y...y...
...yy.yyy.yy...
...yyyyyyyyy...
...yoyoyoyoy...
......www......
.....w...w.....
......www......
..wwwwwwwwwww..
.......ws......
.......ws......
.......ws......
.w.....ws....w.
www....ws...www
.sw....ws...ws.
..ww...ws..ww..
...swwwwwwws...
.....sswss.....
"""
SMALL_ANCHOR = """
.y.y.y.
.yyyyy.
...w...
..w.w..
.wwwww.
...w...
w..w..w
ww.w.ww
.swwws.
"""


def sign(small_one: bool = False, ramp: str = "crown_brass") -> tuple[str, dict[str, str]]:
    c = RAMP[ramp]
    return (SMALL_ANCHOR if small_one else CROWNED_ANCHOR), {"y": BRASS[3], "o": BRASS[1], "w": c[3] if ramp != "white" else c[3], "s": c[1]}


def _broken(mask: np.ndarray, right: bool, at: int, seed: int) -> np.ndarray:
    """Cuts a hull off along snapped boards."""
    yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
    edge = at + chance(yy // 4, yy * 0, seed) // 22 - 5 + (yy % 4 == 0) * 2
    return mask & ((xx < edge) if right else (xx > edge))


def _wet(img: np.ndarray, sea: int, x0: int, x1: int, frame: int, seed: int) -> np.ndarray:
    """Weed at the waterline, the foot of the hull under water, its shadow, and a bright ring around it."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    solid = img[..., 3] > 0
    weed = solid & (yy > sea - 9 + chance(xx // 2, xx * 0, seed) // 40) & (chance(xx, yy // 2, seed) < 120)
    pixel.paint(img, weed & (yy < sea), mix(RAMP["palace_garden"][1], WOOD[0], 0.35))
    out = tint(img, sea - 1, img.shape[0] - 1)
    under(out, (x0 + x1) / 2 + 3, sea + 1, (x1 - x0) / 2 + 5, 6)
    waterline(out, sea, x0, x1, frame)
    return out


def bow(frame: int) -> np.ndarray:
    """The fore half, thrown up on the coral with her nose in the air. The crowned anchor still leads the way."""
    f = Yard(7, 6)
    top = [(12, 30), (30, 40), (62, 49), (108, 53)]
    low = [(12, 33), (17, 52), (27, 70), (44, 82), (108, 93)]
    far_rail = [(14, 27), (34, 34), (66, 42), (108, 46)]
    a, b = curve(far_rail, f.w, 999), curve(top, f.w, 0)
    deck = _broken((f.yy >= a) & (f.yy <= b + 1), True, 96, 5)
    floor = pixel.new(f.w, f.h)
    pixel.paint(floor, deck, RAMP["boards"][2])
    pixel.paint(floor, deck & ((f.yy * 2 - f.xx // 2) % 5 == 0), RAMP["boards"][1])
    pixel.paint(floor, deck & (f.yy < a + 2), RAMP["boards"][0])
    hull = f.hull_side(top, low, 8, "leather", 3, wear=34)
    solid = _broken(hull[..., 3] == 255, True, 100, 9)
    hull[~solid] = 0
    share = curve(top, f.w, 0)
    band = solid & (f.yy >= share + 4) & (f.yy < share + 13)
    pixel.paint(hull, band, BLUE[2])
    pixel.paint(hull, band & (f.yy < share + 6), BLUE[3])
    pixel.paint(hull, band & (f.yy >= share + 11), BLUE[1])
    pixel.paint(hull, band & (chance(f.xx // 3, f.yy // 2, 4) < 22), RAMP["leather"][3])
    for line, shade in ((3, BRASS[3]), (13, BRASS[2])):
        pixel.paint(hull, solid & (f.yy == np.round(share) + line), shade)
    pixel.paint(hull, solid & ~pixel.shift(solid, -1, 0) & (f.xx > 80), RAMP["wood"][4])
    # The hole that the reef made, low in her side.
    hole = pixel.poly(f.w, f.h, [(56, 70), (62, 65), (69, 68), (76, 64), (84, 69), (82, 77), (86, 84), (72, 86), (60, 81), (62, 75)]) & solid
    pixel.paint(hull, pixel.grow(hole) & solid & ~hole, RAMP["wood"][4])
    pixel.paint(hull, hole, DARK)
    pixel.paint(hull, hole & (f.xx % 9 < 2), "#3d2d42")
    ribs = [f.beam([(x, 90), (x + 3, 70), (x + 1, 50), (x - 3, y)], 3.4, "wood") for x, y in ((104, 34), (97, 38))]
    rail = f.beam([(11, 28), (30, 38), (62, 47), (98, 51.4)], 3.2, "wood")
    posts = [f.limb([(x, y), (x, y - 6)], [2, 2], "wood") for x, y in ((30, 34), (44, 38), (58, 41), (72, 43), (86, 45))]
    back = f.beam([(16, 21), (34, 27), (66, 35), (90, 38)], 2.2, "wood")
    stem = f.beam([(11, 27), (13, 42), (20, 60), (31, 74), (44, 83)], 3.8, "dark_brass")
    sprit = f.limb([(30, 35), (3, 9)], [4.4, 2.6], "wood", dark=2)
    gold = f.beam([(12, 31), (6, 36), (3, 32)], 2.4, "crown_brass")
    rows, ink = sign(True)
    head = f.grid(rows, ink, 1, 24)
    holes = [f.porthole(x, y, 3.2, "crown_brass", lit=False) for x, y in ((38, 62), (52, 65))]
    f.barnacles(hull, [(40, 76, 8), (90, 82, 9)], 3)
    img = pixel.stack([floor, back, *posts, *ribs, sprit, hull, *holes, stem, rail, gold, head, f.rope((5, 11), (13, 28), 2), f.rope((20, 24), (28, 6), 1)], LINE)
    out = _wet(img, 86, 22, 104, frame, 2)
    colony(out, 24, 86, 5.2, "horn", "polyp_pink", False)
    colony(out, 33, 90, 4.0, "brain", "polyp_gold", False)
    return out


def stern(frame: int) -> np.ndarray:
    """The after half: her cabin windows, a board with her name, and the lantern at the taffrail."""
    f = Yard(6, 6)
    top = [(4, 47), (34, 44), (52, 33), (72, 24), (90, 14)]
    low = [(4, 92), (50, 92), (74, 84), (84, 62), (91, 16)]
    hull = f.hull_side(top, low, 10, "leather", 7, wear=34)
    solid = _broken(hull[..., 3] == 255, False, 10, 3)
    hull[~solid] = 0
    share = curve(top, f.w, 0)
    band = solid & (f.yy >= share + 4) & (f.yy < share + 11)
    pixel.paint(hull, band, BLUE[2])
    pixel.paint(hull, band & (f.yy < share + 6), BLUE[3])
    pixel.paint(hull, band & (f.yy >= share + 9), BLUE[1])
    for line, shade in ((3, BRASS[3]), (11, BRASS[2])):
        pixel.paint(hull, solid & (f.yy == np.round(share) + line), shade)
    pixel.paint(hull, solid & ~pixel.shift(solid, 1, 0) & (f.xx < 30), RAMP["wood"][4])
    windows = pixel.new(f.w, f.h)
    for x, y in ((50, 50), (61, 45), (72, 40)):  # the great cabin: somebody has shut the curtains neatly
        for row in range(11):
            dy = y + row
            pixel.rect(windows, x, dy, 8, 1, BRASS[2] if row in (0, 10) else "#2f7a96")
        pixel.rect(windows, x, y, 1, 11, BRASS[3])
        pixel.rect(windows, x + 7, y, 1, 11, BRASS[1])
        pixel.rect(windows, x + 4, y + 1, 1, 9, BRASS[1])
        pixel.rect(windows, x + 1, y + 1, 2, 5, BLUE[3])
        pixel.rect(windows, x + 5, y + 1, 1, 5, BLUE[3])
        pixel.put(windows, x + 2, y + 7, "#8fd0d8")
    board = f.cloth([(24, 57), (46, 54), (46, 62), (24, 65)], "royal_blue")
    name = f.dots([(x, 60 - (x - 26) // 7 + dy, BRASS[4]) for x, dy in ((27, 0), (27, 1), (27, 2), (29, 0), (30, 1), (32, 0), (32, 1), (32, 2), (34, 1), (36, 0), (36, 2), (38, 0), (38, 1), (40, 1), (41, 0), (43, 0), (43, 1), (43, 2))])
    ribs = [f.beam([(x, 90), (x - 3, 70), (x - 2, 52), (x + 2, y)], 3.4, "wood") for x, y in ((6, 38), (14, 33))]
    rail = f.beam([(12, 45), (34, 42), (52, 31), (72, 22), (91, 11)], 3.2, "wood")
    posts = [f.limb([(x, y), (x, y - 7)], [2, 2], "wood") for x, y in ((40, 38), (52, 30), (64, 24), (76, 19))]
    above = f.beam([(38, 32), (52, 23), (72, 13), (88, 5)], 2.4, "wood")
    lamp = f.grid("..y..\n.yyy.\nycccy\nycwcy\nycccy\n.yyy.\n..k..\n..k..", {"y": BRASS[3], "c": RAMP["crystal"][1], "w": RAMP["crystal"][3], "k": BRASS[1]}, 86, 0)
    rudder = f.patch(83, 62, 8, 24, "dark_brass")
    f.barnacles(hull, [(30, 80, 9), (66, 74, 9)], 6)
    img = pixel.stack([rudder, *ribs, above, *posts, lamp, hull, windows, board, name, rail], LINE)
    out = _wet(img, 86, 8, 88, frame, 6)
    colony(out, 14, 88, 4.4, "tube", "polyp_orange", False)
    colony(out, 72, 90, 5.0, "table", "polyp_violet", False)
    return out


def mast(frame: int) -> np.ndarray:
    """The mainmast, still upright between the two halves, and on it the torn royal blue sail with the crowned anchor."""
    f = Yard(8, 7)
    puff = (0, 3)[frame]
    pole = f.limb([(60, 107), (64, 50), (68, 2)], [6, 5, 3.4], "wood", dark=2)
    yard = f.beam([(16, 25), (66, 19), (118, 28)], 3.4, "wood")
    sail_points = [(19, 26), (66, 21), (115, 29), (113, 46), (117, 60 + puff), (108, 71 + puff), (103, 62), (97, 78 + puff), (91, 66), (84, 84 + puff), (74, 80), (64, 88 - puff),
                   (54, 80), (47, 84 + puff), (41, 70), (36, 78 + puff), (31, 58), (24, 63 + puff), (22, 44)]
    sail = f.drape(sail_points, "royal_blue", 4, 2 + frame)
    rows, _ = sign()
    crest = pixel.new(f.w, f.h)
    pixel.grid(crest, 58, 33, rows, {"y": BRASS[3], "o": BRASS[2], "w": RAMP["white"][3], "s": RAMP["white"][1]})
    big = pixel.new(f.w, f.h)
    for y in range(17):  # a sail wants a sign half again as large
        for x in range(15):
            if crest[33 + y, 58 + x, 3]:
                for yy in range(int(y * 1.7), int((y + 1) * 1.7)):
                    for xx in range(int(x * 1.7), int((x + 1) * 1.7)):
                        big[35 + yy + (xx // 9), 52 + xx + (frame if yy > 14 else 0)] = crest[33 + y, 58 + x]
    big[sail[..., 3] == 0] = 0
    tear = pixel.poly(f.w, f.h, [(92, 30), (95, 40), (91, 47), (96, 58), (89, 49), (88, 40)]) | pixel.poly(f.w, f.h, [(38, 40), (43, 46), (39, 54), (36, 46)])
    sail[tear] = 0
    img = pixel.stack([pole, sail, big, yard, f.limb([(61, 24), (71, 24)], [3, 3], "canvas"), f.rope((68, 4), (20, 25), -2), f.rope((68, 4), (114, 28), -2),
                       f.rope((70, 6), (124, 100), 3), f.rope((66, 6), (4, 98), 3)], LINE)
    pennant = pixel.new(f.w, f.h)
    for x in range(18):
        y = 2 + round(x * 0.12) + (0, 1)[(x // 5 + frame) % 2]
        pixel.rect(pennant, 70 + x, y, 1, max(1, 6 - x // 3), BLUE[3] if (x // 5 + frame) % 2 else BLUE[2])
    pixel.over(img, pixel.outline(pennant, LINE, BLUE[0]))
    out = _wet(img, 104, 55, 67, frame * 2, 4)
    return out


def ribs(frame: int) -> np.ndarray:
    """Her middle: only frames and keel are left, and the fish have moved in."""
    f = Yard(5, 4)
    back = [f.beam([(x, 52), (x - 2, 36), (x, 24), (x + 5, y)], 3.2, "leather") for x, y in ((14, 11), (29, 5), (44, 7), (59, 13))]
    front = [f.beam([(x, 57), (x - 3, 42), (x - 2, 30), (x + 4, y)], 4.0, "wood") for x, y in ((22, 21), (37, 15), (52, 18), (67, 26))]
    keel = f.beam([(4, 54), (24, 57), (54, 57), (76, 52)], 5, "leather")
    plank = f.limb([(18, 38), (54, 34)], [3, 3], "leather")
    out = _wet(pixel.stack(back + [plank, keel] + front, LINE), 54, 6, 75, frame, 8)
    colony(out, 44, 56, 4.4, "horn", "polyp_cream", False)
    return out


# Flotsam -------------------------------------------------------------------------------------------

def barrel(floating: bool, frame: int = 0) -> np.ndarray:
    f = Yard(1, 2)
    w = RAMP["wood"]
    img = pixel.new(16, 32)
    if floating:
        bob = (0, 1, 1, 0)[frame]
        for y in range(17, 28):
            half = 5.6 + (1 if 20 <= y <= 25 else 0)
            pixel.rect(img, 8 - int(half), y + bob, int(half * 2) + 1, 1, w[2] if y < 25 else w[1])
        for x in (4, 8, 12):
            pixel.rect(img, x, 18 + bob, 1, 9, w[1])
        pixel.rect(img, 3, 18 + bob, 3, 8, w[3])
        for y in (19, 24):
            pixel.rect(img, 2, y + bob, 13, 1, RAMP["iron"][2])
        img = tint(pixel.outline(img, LINE), 25, 30)
        waterline(img, 27, 2, 15, frame)
        return img
    for y in range(13, 30):
        half = 5 + (1 if 16 <= y <= 27 else 0)
        pixel.rect(img, 8 - half, y, half * 2, 1, w[2])
        pixel.rect(img, 8 - half, y, 3, 1, w[3])
        pixel.rect(img, 8 + half - 3, y, 3, 1, w[1])
    pixel.rect(img, 4, 12, 8, 2, w[4])
    pixel.rect(img, 4, 14, 8, 1, w[1])
    for y in (16, 22, 27):
        pixel.rect(img, 2, y, 12, 1, RAMP["iron"][2])
        pixel.rect(img, 2, y, 3, 1, RAMP["iron"][3])
    rows, ink = "b.b\nbbb", {"b": BLUE[2]}
    pixel.grid(img, 7, 18, rows, ink)
    return sand_foot(pixel.outline(img, LINE), 8, 30, 7)


def sand_foot(img: np.ndarray, cx: float, cy: float, reach: float) -> np.ndarray:
    """A small drift of sand and a shadow at the foot of something that has lain here for a while."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = ((xx + 0.5 - cx - 1.5) / reach) ** 2 + ((yy + 0.5 - cy) / 1.8) ** 2 <= 1
    pixel.paint(img, m & (img[..., 3] == 0), SAND_RAMP[1])
    grain = (yy >= int(cy) - 1) & (abs(xx + 0.5 - cx) < reach - 1) & (chance(xx, yy, 5) < 120)
    pixel.paint(img, grain & (img[..., 3] > 0), SAND_RAMP[2])
    return img


def planks(frame: int) -> np.ndarray:
    """Boards on the water, turning a little."""
    f = Yard(3, 1)
    bob = (0, 0, 1, 1)[frame]
    img = pixel.stack([f.limb([(4, 6 + bob), (30, 9 + bob)], [3.4, 3.4], "leather"), f.limb([(20, 12), (43, 6 + bob)], [3, 3], "wood"), f.limb([(9, 12 - bob), (17, 11 - bob)], [3, 3], "wood")], LINE)
    for x, y in ((8, 7), (26, 9), (38, 8)):
        pixel.put(img, x, y + bob, BLUE[2])
        pixel.put(img, x + 1, y + bob, BLUE[2])
    for x, y, n in ((2, 9, 6), (22, 14, 9), (36, 10, 8)):
        x += (0, 1, 2, 1)[frame]
        for k in range(n):
            if 0 <= x + k < 48 and not img[y, x + k, 3]:
                pixel.put(img, x + k, y, LAGOON[4] if k % 4 else LAGOON[3])
    return img


def ship_wheel() -> np.ndarray:
    """Her wheel, half buried, with one spoke worn smooth: the one that points home."""
    f = Yard(2, 2)
    layers = []
    for k in range(8):
        a = math.radians(k * 45 + 14)
        layers.append(f.limb([(16, 17), (16 + steady.cos(a) * 14, 17 + steady.sin(a) * 14)], [2.2, 2.6], "wood"))
    far = steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 17)
    ring = pixel.new(32, 32)
    on = (far < 11) & (far > 7.6)
    pixel.paint(ring, on, WOOD[2])
    pixel.paint(ring, on & (f.xx + f.yy < 30), WOOD[3])
    pixel.paint(ring, on & (f.xx + f.yy > 38), WOOD[1])
    pixel.paint(ring, on & (far > 9) & (far < 9.8), BRASS[3])
    hub = pixel.new(32, 32)
    pixel.paint(hub, far < 3.4, BRASS[2])
    pixel.paint(hub, (far < 3.4) & (f.xx + f.yy < 32), BRASS[3])
    out = pixel.stack([*layers, f.layer(ring), f.layer(hub)], LINE)
    sand_drift(out, curve([(0, 31), (6, 27), (14, 24), (22, 25), (31, 30)], 32), "atoll_sand")
    out[29:, :3] = 0
    return out


def knotted_rope() -> np.ndarray:
    """A long rope laid out on the sand in loose bends, with thirty knots in it."""
    img = pixel.new(64, 32)
    c = RAMP["canvas"]
    path: list[tuple[int, int]] = []
    for row, y in enumerate((5, 13, 21, 28)):
        for i in range(48):
            x = 8 + i if row % 2 == 0 else 55 - i
            path.append((x, round(y + 1.6 * steady.sin((i + row * 9) * 0.17))))
        if row < 3:  # the bend at the end of a row
            side, mid, reach = (1, 55, 5) if row % 2 == 0 else (-1, 8, 5)
            for k in range(1, 12):
                a = math.pi * k / 12
                path.append((round(mid + side * steady.sin(a) * reach), round(y + 4 - steady.cos(a) * 4 + 0.3)))
    for x, y in path:
        pixel.put(img, x, y + 1, SAND_RAMP[1])
    for i, (x, y) in enumerate(path):
        pixel.put(img, x, y, c[2] if i % 3 else c[1])
    for k in range(30):
        x, y = path[round((k + 0.5) * len(path) / 30)]
        pixel.grid(img, x - 1, y - 1, "aab\nabb\nbbd", {"a": c[3], "b": c[2], "d": c[0]})
        pixel.put(img, x - 2, y, c[0])
        pixel.put(img, x + 2, y, c[0])
    return img


CHEST = """
...yyyyyyyyyy...
..yBbbbYYbbbby..
.ybBbbbYYbbbbby.
.ybBbbbYYbbbbcy.
.yBBbbbYYbbbbcy.
.yyyyyyYYyyyyyy.
.yokkkkYYkkkkoy.
.ywwwwwyyywwwvy.
.yWwwwwymywwwvy.
.ywwwwwyyywwwvy.
.yWwwwwwwwwwwvy.
.ywwwwwwwwwwwvy.
.yyyyyyyyyyyyyy.
..kk........kk..
"""
CHEST_OPEN = """
...yyyyyyyyyy...
..ykkkkkkkkkky..
.ykkkkkkkkkkkky.
.yBbbbbbbbbbbcy.
.yyyyyyyyyyyyyy.
.ykkgkGkkgkGkky.
.ykGgkkgGkkgkky.
.ywwwwwyyywwwvy.
.yWwwwwymywwwvy.
.ywwwwwyyywwwvy.
.yWwwwwwwwwwwvy.
.ywwwwwwwwwwwvy.
.yyyyyyyyyyyyyy.
..kk........kk..
"""


def chest(open_one: bool) -> np.ndarray:
    """A sea chest of the royal fleet: blue lid, brass bands, feet of oak."""
    ink = {"y": BRASS[2], "Y": BRASS[3], "m": BRASS[0], "b": BLUE[2], "B": BLUE[3], "c": BLUE[1], "k": WOOD[0], "o": WOOD[1], "w": WOOD[2], "W": WOOD[3], "v": WOOD[1], "g": BRASS[2], "G": BRASS[4]}
    img = small(CHEST_OPEN if open_one else CHEST, ink, dy=1, line=False)
    return pixel.outline(img, LINE, WOOD[0])


def big_anchor(frame: int) -> np.ndarray:
    """An anchor taller than a man, older than Levi's ship. Coral has grown over its arms."""
    f = Yard(3, 4)
    iron = "rusty"
    layers = [f.limb([(24, 58), (24, 14)], [6, 5], iron, dark=2), f.limb([(12, 18), (36, 18)], [5, 4.6], "driftwood", dark=2),
              f.beam([(5, 38), (9, 50), (24, 58), (39, 50), (43, 38)], 5.4, iron), f.cloth([(1, 40), (5, 31), (11, 41)], iron), f.cloth([(37, 41), (43, 31), (47, 40)], iron)]
    far = steady.hypot(f.xx + 0.5 - 24, f.yy + 0.5 - 9)
    ring = pixel.new(48, 64)
    pixel.paint(ring, (far < 6.4) & (far > 3.6), RAMP[iron][2])
    pixel.paint(ring, (far < 6.4) & (far > 3.6) & (f.xx + f.yy < 32), RAMP[iron][3])
    out = _wet(pixel.stack([f.layer(ring), *layers], LINE), 55, 8, 41, frame, 12)
    colony(out, 9, 49, 4.2, "horn", "polyp_pink", False)
    colony(out, 38, 52, 4.4, "brain", "polyp_teal", False)
    colony(out, 27, 37, 3.0, "tube", "polyp_gold", False)
    return out


def add_to(page) -> None:
    page.thing("wreck_bow", [[bow(f) for f in (0, 2)]])
    page.thing("wreck_stern", [[stern(f) for f in (0, 2)]])
    page.thing("wreck_mast", [[mast(f) for f in (0, 1)]])
    page.thing("wreck_ribs", [[ribs(f) for f in (0, 1, 2)]])
    page.thing("barrel", barrel(False))
    page.thing("barrel_float", [[barrel(True, f) for f in FOUR]])
    page.thing("planks", [[planks(f) for f in FOUR]])
    page.thing("ship_wheel", ship_wheel())
    page.thing("knotted_rope", knotted_rope())
    page.thing("chest", [[chest(False)], [chest(True)]], ["closed", "open"])
    page.thing("big_anchor", [[big_anchor(f) for f in FOUR]])
