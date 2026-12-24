"""The houses, boats and lanterns of Lantern Cove. They stand on the ground of `verbena_cay`.

A door one can enter stands open and lies in the column of the map's exit. Other doors are shut.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from houses import RAMP, House, blend
from make_tiles_verbena import stones
from tiles import Page

WOOD = palette.keys(**{"0123": "wood"})


# Houses --------------------------------------------------------------------------------------------

def cottage() -> np.ndarray:
    """Gran Odile's: cream boards, green shutters, Ellie's loft under the gable, flowers everywhere."""
    f = House(5, 5)
    layers = [
        f.chimney(60, 1, 9, 24),
        f.stilts(7, 73, 69, [10, 24, 53, 67]),
        f.clapboard([(8, 40), (72, 40), (72, 69), (8, 69)], "cream", shade=6),
        f.slope([(9, 12), (71, 12), (78, 44), (2, 44)]),
        f.clapboard(f.gable_wall(40, 17, 45, 21), "cream", shade=3, trim=False),
        f.gable(40, 17, 45, 22, 10),
        f.round_window(40, 35, 5.6, "wood", lit=True),
        f.window(14, 52, 11, 11, "green", "red", box=True),
        f.window(56, 52, 11, 11, "green", "red", box=True),
        f.open_door(33, 48, "green"),
        f.steps(32, 70, 16),
        f.lantern(28, 49),
        f.pot(1, 70),
        f.pot(71, 70, "coral_gold"),
    ]
    return f.done(layers)


HAMMOCK_SIGN = """
..0........0..
..0........0..
22222222222222
2cccccccccccc1
2cwcccccccwcc1
2cwrcccccrwcc1
2cwcrrrrrcwcc1
2cwccrrrccwcc1
2cccccccccccc1
21111111111111
"""
HAMMOCK = """
r....................r
.r..................r.
..rw..............wr..
...bwb..........wbw...
...bwwbb......bbwwb...
....wwbbwwbbwwbbwww...
....wbbwwbbwwbbwwb....
.....bwwbbwwbbwwb.....
......wbbwwbbww.......
.........tt..t........
"""
GUITAR = """
.kk.
.kk.
.22.
.22.
.22.
.32.
3322
3k02
.32.
3322
32k2
3222
.22.
"""


def hammock_house() -> np.ndarray:
    """The inn: coral boards behind a deep veranda, a hammock between its posts, stew on the fire."""
    f = House(5, 5)
    c, t = RAMP["cream"], RAMP["paint_teal"]
    front = pixel.new(f.w, f.h)
    for x in (4, 27, 50, 73):
        pixel.rect(front, x, 41, 3, 28, c[3])
        pixel.rect(front, x + 2, 41, 1, 28, c[1])
        pixel.rect(front, x - 1, 42, 5, 1, c[2])
    rail = pixel.new(f.w, f.h)
    pixel.rect(rail, 53, 62, 20, 1, c[3])
    pixel.rect(rail, 53, 63, 20, 1, c[1])
    for x in range(54, 72, 4):
        pixel.rect(rail, x, 64, 1, 4, c[2])
    return f.done([
        f.limb([(17, 14), (17, 3)], [5, 5], "iron", dark=2),
        f.grid("222222222\n.1111111.", palette.keys(**{"0123": "iron"}), 13, 1),
        f.stilts(3, 77, 68, [4, 22, 53, 72]),
        f.clapboard([(6, 40), (74, 40), (74, 68), (6, 68)], "paint_coral", shade=8),
        f.slope([(13, 5), (67, 5), (75, 27), (5, 27)]),
        f.slope([(5, 27), (75, 27), (79, 41), (1, 41)], ridge=False),
        f.open_door(33, 46, "paint_teal"),
        f.layer(front),
        f.grid(HAMMOCK, {"r": RAMP["canvas"][3], "b": t[1], "w": c[3], "t": c[2]}, 6, 50),
        f.grid(GUITAR, palette.keys(**{"0123": "coral_gold"}) | {"k": RAMP["wood"][0]}, 67, 55),
        rail,
        f.steps(31, 69, 18),
        f.grid(HAMMOCK_SIGN, {"0": RAMP["wood"][0], "1": RAMP["wood"][1], "2": RAMP["wood"][3], "c": c[3], "r": t[1], "w": RAMP["wood"][2]}, 54, 43),
        f.lantern(29, 47),
        f.pot(20, 70),
    ])


NEEDLE = """
.........aa..
........a.br.
........aab.r
.......aab..r
.rr...aab...r
r..r.aab...r.
r...aab.rrr..
.r.aabrr.....
..aabr.......
.aab.........
.ab..........
a............
"""


def net_and_needle() -> np.ndarray:
    """The shop: teal boards, one broad gable with a needle and thread on it, a striped awning over the goods."""
    f = House(5, 5)
    c, coral = RAMP["cream"], RAMP["coral_pink"]
    layers = [
        f.stilts(6, 74, 69, [8, 24, 53, 69]),
        f.clapboard([(7, 40), (73, 40), (73, 69), (7, 69)], "paint_teal", shade=5),
        f.clapboard(f.gable_wall(40, 12, 44, 36), "paint_teal", shade=4, trim=False),
        f.gable(40, 12, 44, 38, 12),
    ]
    sign = pixel.new(f.w, f.h)
    pixel.paint(sign, pixel.disc(f.w, f.h, 40, 31, 8.2), RAMP["wood"][2])
    pixel.paint(sign, pixel.disc(f.w, f.h, 40, 31, 7.2), c[3])
    pixel.paint(sign, pixel.disc(f.w, f.h, 40, 31, 7.2) & ~pixel.disc(f.w, f.h, 39.3, 30.3, 7), c[2])
    layers += [f.layer(sign), f.grid(NEEDLE, {"a": RAMP["steel"][1], "b": RAMP["steel"][0], "r": RAMP["red"][2]}, 34, 25, line=False)]
    # Nets for sale on the left, with cork floats.
    layers.append(f.net([(11, 50), (18, 52), (27, 49), (28, 60), (24, 67), (19, 62), (14, 67), (10, 60)], [(11, 50), (17, 52), (24, 50)]))
    layers.append(f.open_door(33, 48, "paint_coral"))
    # The counter window under its awning.
    stall = pixel.new(f.w, f.h)
    pixel.rect(stall, 51, 53, 19, 9, "#3a2530")
    pixel.rect(stall, 51, 57, 19, 1, RAMP["wood"][1])
    for x, ramp in ((52, "coral_gold"), (56, "leaf"), (60, "coral_gold"), (65, "canvas")):
        pixel.rect(stall, x, 54, 3, 3, RAMP[ramp][2])
        pixel.rect(stall, x, 54, 2, 1, RAMP[ramp][3])
    for x in range(52, 69, 4):
        pixel.rect(stall, x, 59, 3, 3, RAMP["amber"][2])
        pixel.put(stall, x, 59, RAMP["amber"][3])
        pixel.put(stall, x + 1, 58, RAMP["leaf"][2])
    pixel.rect(stall, 50, 62, 21, 1, RAMP["wood"][4])
    pixel.rect(stall, 50, 63, 21, 2, RAMP["wood"][2])
    layers.append(f.layer(stall))
    awning = pixel.new(f.w, f.h)
    for y in range(7):
        grow = y // 2
        for x in range(51 - grow, 70 + grow):
            stripe = (x - 49) // 4 % 2
            pixel.put(awning, x, 45 + y, (coral[3] if y == 0 else coral[2]) if stripe else c[3])
    for x in range(48, 73):
        stripe = (x - 49) // 4 % 2
        if (x - 49) % 4 != 3 or x == 72:
            pixel.put(awning, x, 52, coral[1] if stripe else c[2])
    layers += [f.layer(awning), f.steps(32, 70, 16), f.barrel(2, 69), f.lantern(28, 45), f.grid(SMALL_CRATE, WOOD, 64, 71)]
    return f.done(layers)


SMALL_CRATE = """
333333333333
321221221221
321221221221
211111111111
321221221221
321221221221
222222222221
111111111111
"""


def house_teal() -> np.ndarray:
    """A family house: long roof, a patch of new tiles, washing on the porch."""
    f = House(4, 4)
    layers = [
        f.chimney(12, 1, 7, 14),
        f.stilts(4, 58, 54, [6, 20, 38, 52]),
        f.clapboard([(5, 30), (57, 30), (57, 54), (5, 54)], "paint_teal", shade=5),
        f.slope([(8, 7), (54, 7), (60, 33), (1, 33)]),
        f.window(9, 39, 9, 9, "paint_coral", "cream", box=True),
        f.shut_door(26, 35, "paint_coral", 19),
        f.window(44, 39, 9, 9, "paint_coral", "cream", box=True),
        f.steps(25, 55, 14),
        f.lantern(39, 36, "blue"),
    ]
    return f.done(layers, (56, 61, 8, 3))


def house_coral() -> np.ndarray:
    """A narrow house with its gable to the sea and a fish drying under the eave."""
    f = House(4, 4)
    layers = [
        f.stilts(5, 57, 54, [7, 24, 36, 51]),
        f.clapboard([(6, 32), (56, 32), (56, 54), (6, 54)], "paint_coral", shade=4),
        f.clapboard(f.gable_wall(31, 11, 34, 27), "paint_coral", shade=3, trim=False),
        f.gable(31, 11, 34, 29, 10),
        f.round_window(31, 26, 4.6),
        f.shut_door(37, 35, "paint_teal", 19),
        f.window(13, 39, 14, 9, "", "cream", box=True),
        f.steps(36, 55, 14),
        f.lantern(51, 37),
        f.pot(2, 54, "coral_gold"),
    ]
    return f.done(layers, (56, 61, 8, 3))


def lighthouse(frame: int) -> np.ndarray:
    """White stone with two terracotta bands. The door is in the tower, Bastian's kitchen leans on its right side."""
    f = House(4, 10)
    amber = RAMP["amber"]
    layers = [
        f.limewashed([(38, 128), (60, 128), (60, 157), (38, 157)], shade=5, seed=3),
        f.slope([(36, 113), (56, 113), (63, 130), (36, 130)]),
        f.window(48, 136, 8, 9, "green", "cream", box=True),
        f.chimney(50, 103, 7, 14),
    ]
    layers.append(f.tower(24, 42, 158, 12.8, 20, (10, 11, 19, 20)))
    # A rock footing.
    foot = pixel.new(f.w, f.h)
    stones(foot, f.box(3, 151, 43, 8), 4, 7, 1)
    layers.append(f.layer(foot))
    for y in (70, 98):
        layers.append(f.window(20, y, 8, 11, frame="cream"))
    # Gallery: brackets, floor, railing.
    g = pixel.new(f.w, f.h)
    pixel.rect(g, 8, 42, 33, 2, RAMP["driftwood"][3])
    pixel.rect(g, 8, 44, 33, 2, RAMP["driftwood"][1])
    for x in (11, 18, 28, 35):
        pixel.rect(g, x, 46, 2, 3, RAMP["wood"][1])
    layers.append(f.layer(g))
    # Lamp room: panes around a lamp that turns, so the bright pane wanders.
    lamp = pixel.new(f.w, f.h)
    pixel.rect(lamp, 14, 22, 20, 20, amber[2])
    where = (0, 1, 2, 3)[frame]
    for i in range(4):
        tone = (4, 3, 2, 3)[(i - where) % 4]
        pixel.rect(lamp, 14 + i * 5, 22, 5, 20, amber[tone])
        if tone == 4:
            pixel.rect(lamp, 14 + i * 5, 22, 5, 3, amber[3])
            pixel.rect(lamp, 14 + i * 5, 39, 5, 3, amber[3])
    pixel.rect(lamp, 21, 29, 6, 13, RAMP["brass"][2])
    pixel.rect(lamp, 21, 29, 2, 13, RAMP["brass"][3])
    pixel.rect(lamp, 22, 31, 4, 5, RAMP["amber"][4])
    for x in (14, 19, 24, 29, 33):
        pixel.rect(lamp, x, 22, 1, 20, RAMP["wood"][1])
    pixel.rect(lamp, 14, 31, 20, 1, RAMP["wood"][1])
    layers.append(f.layer(lamp))
    rail = pixel.new(f.w, f.h)
    pixel.rect(rail, 8, 35, 33, 1, RAMP["cream"][3])
    for x in range(8, 41, 4):
        pixel.rect(rail, x, 36, 1, 6, RAMP["cream"][2])
    layers.append(f.layer(rail))
    # Cap: a small terracotta cone with a brass vane.
    layers += [f.limb([(24, 8), (24, 2)], [1.6, 1.6], "brass"), f.grid("4..\n343\n4..", palette.keys(**{"01234": "brass"}), 25, 1),
               f.cloth([(24, 6), (30, 11), (38, 22), (10, 22), (18, 11)], "roof", lit=2, dark=3, folds=[((20, 11), (15, 21)), ((24, 8), (24, 21)), ((28, 11), (33, 21))])]
    layers += [f.open_door(17, 134, "paint_teal", 22, 14, "rock"), f.steps(15, 155, 18, "rock"), f.lantern(33, 138)]
    return f.done(layers, (58, 157, 8, 3))


def net_shed() -> np.ndarray:
    """Driftwood on four posts, open to the sea, full of nets and oars."""
    f = House(3, 3)
    d = RAMP["driftwood"]
    inside = pixel.new(f.w, f.h)
    pixel.rect(inside, 5, 18, 38, 27, "#43303c")
    for x in range(5, 43, 5):
        pixel.rect(inside, x, 18, 1, 27, "#2f2132")
    pixel.rect(inside, 5, 42, 38, 4, blend(d[1], d[0], 0.3))
    layers = [f.layer(inside),
              f.net([(8, 20), (15, 23), (24, 20), (23, 35), (19, 41), (15, 36), (10, 41), (8, 34)], [(8, 21), (14, 23), (20, 21)]),
              f.limb([(27, 21), (28, 45)], [2, 2], "wood"), f.cloth([(25, 34), (30, 34), (30, 45), (26, 45)], "paint_teal"),
              f.limb([(35, 21), (34, 45)], [2, 2], "wood"), f.cloth([(32, 34), (37, 34), (36, 45), (32, 45)], "paint_teal")]
    posts = pixel.new(f.w, f.h)
    for x in (3, 41):
        pixel.rect(posts, x, 16, 4, 31, d[2])
        pixel.rect(posts, x, 16, 1, 31, d[3])
        pixel.rect(posts, x + 3, 16, 1, 31, d[1])
    layers.append(f.layer(posts))
    # The roof: boards laid down the slope, two of them new.
    mask = pixel.poly(f.w, f.h, [(6, 2), (42, 2), (47, 19), (1, 19)])
    roof = pixel.new(f.w, f.h)
    lean = np.floor((f.xx - 24) * 40 / (36 + (f.yy - 2) * 10 / 17) + 20.5).astype(int)
    board = lean // 5
    pixel.paint(roof, mask, d[2])
    pixel.paint(roof, mask & (board % 3 == 1), blend(d[2], d[3], 0.5))
    pixel.paint(roof, mask & (board == 5), RAMP["wood"][3])
    pixel.paint(roof, mask & (board == 1), blend(d[2], d[1], 0.4))
    pixel.paint(roof, mask & (lean % 5 == 4), d[1])
    pixel.paint(roof, mask & (lean % 5 == 0), d[3])
    pixel.paint(roof, mask & (f.yy == 10) & (board % 2 == 0), d[1])
    pixel.paint(roof, mask & (f.yy < 4), d[3])
    pixel.paint(roof, mask & (f.yy == 4), d[1])
    pixel.paint(roof, mask & (f.yy > 17), d[1])
    layers += [f.layer(roof), f.barrel(36, 37)]
    return f.done(layers)


# Boats and lanterns ----------------------------------------------------------------------------------

def boat() -> np.ndarray:
    """A rowing boat pulled up on the sand, seen from the side and a little from above."""
    f = House(3, 2)
    w, t = RAMP["wood"], RAMP["paint_teal"]
    rim = [(1, 8), (9, 7), (26, 6), (43, 8), (46, 11), (42, 15.4), (26, 17), (10, 15)]
    hull = pixel.poly(f.w, f.h, [(1, 8), (10, 15), (26, 17), (42, 15.4), (46, 11), (45, 22), (42, 28), (14, 28), (7, 23), (3, 15)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, hull, t[2])
    top = pixel.poly(f.w, f.h, rim)
    for k, color in ((1, w[4]), (2, w[2]), (3, RAMP["cream"][3]), (4, RAMP["cream"][3]), (5, t[0])):
        pixel.paint(img, pixel.shift(top, 0, k) & hull & ~top, color) if k == 1 else pixel.paint(img, pixel.shift(top, 0, k) & ~pixel.shift(top, 0, k - 1) & hull & ~top, color)
    low = hull & ~pixel.shift(hull, 0, -4)
    pixel.paint(img, low, t[1])
    for y in (21, 25):
        pixel.paint(img, hull & (f.yy == y + ((f.xx - 24) ** 2 < 200)) & (f.xx % 13 != 5), t[1])
    pixel.paint(img, hull & (f.yy == 23) & (f.xx > 9) & (f.xx < 20), t[3])
    pixel.paint(img, top, w[1])
    inner = pixel.poly(f.w, f.h, [(4, 9), (10, 8.6), (26, 7.6), (42, 9.4), (44, 11), (41, 14), (26, 15.4), (11, 13.4)])
    pixel.paint(img, top & ~inner, w[3])
    pixel.paint(img, inner, "#53302f")
    pixel.paint(img, inner & (f.yy > 11), w[1])
    layers = [f.layer(img)]
    seats = pixel.new(f.w, f.h)
    for x in (13, 31):
        pixel.rect(seats, x, 8, 4, 7, w[3])
        pixel.rect(seats, x + 3, 8, 1, 7, w[1])
    layers += [f.layer(seats), f.limb([(8, 12), (38, 5)], [1.8, 1.8], "wood"), f.cloth([(37, 3), (44, 1.6), (45, 5), (38, 7)], "paint_coral")]
    return f.done(layers, (28, 28.6, 20, 3))


def lantern_post(frame: int) -> np.ndarray:
    """A mooring post with a lantern on a crook."""
    f = House(1, 1)
    layers = [f.limb([(5, 14.4), (5, 3)], [3, 2.4], "wood"), f.limb([(5, 2.5), (11, 2.5)], [1.6, 1.4], "wood")]
    lamp = f.lantern(8, 4)
    glow(f, lamp, frame, "amber")
    return f.done(layers + [lamp], (7, 14.6, 6, 1.4))


def glow(f: House, img: np.ndarray, frame: int, color: str) -> None:
    """The flame breathes: bright, middle, small, middle."""
    a = RAMP["amber" if color == "amber" else "lantern_blue"]
    hot, mid, low = (a[4], a[3], a[2]) if color == "amber" else (a[3], a[2], a[1])
    is_hot = (img[..., :3] == np.array(pixel.rgb(hot))).all(axis=2)
    is_mid = (img[..., :3] == np.array(pixel.rgb(mid))).all(axis=2)
    is_low = (img[..., :3] == np.array(pixel.rgb(low))).all(axis=2)
    if frame % 2 == 0:
        near = pixel.grow(is_hot)
        pixel.paint(img, near & is_mid, hot) if frame == 0 else pixel.paint(img, is_hot, mid)
        if frame == 0:
            pixel.paint(img, is_low, mid)


def home_lanterns(frame: int) -> np.ndarray:
    """Two blue lanterns on one stand, for two people at sea."""
    f = House(1, 1)
    layers = [f.limb([(8, 14.4), (8, 2)], [2.6, 2], "wood"), f.limb([(3, 2.6), (13, 2.6)], [1.6, 1.6], "wood")]
    for i, x in enumerate((1, 10)):
        lamp = f.lantern(x, 4 + i, "blue")
        glow(f, lamp, (frame + 2 * i) % 4, "blue")
        layers.append(lamp)
    return f.done(layers, (8, 14.6, 6, 1.4))


def crew_lanterns(frame: int) -> np.ndarray:
    """One blue lantern for each of the crew: four on a long bar, and two where a dog can see them."""
    f = House(4, 1)
    layers = [f.limb([(x, 14.4), (x, 2)], [2.6, 2], "wood") for x in (4, 38)]
    layers.append(f.limb([(2, 2.6), (41, 2.6)], [1.6, 1.6], "wood"))
    layers += [f.limb([(x, 14.4), (x, 8)], [2.2, 1.8], "wood") for x in (47, 60)]
    layers.append(f.limb([(46, 7.6), (61, 7.6)], [1.5, 1.5], "wood"))
    for i, (x, y) in enumerate(CREW):
        lamp = f.lantern(x, y, "blue")
        glow(f, lamp, (frame + i) % 4, "blue")
        layers.append(lamp)
    return f.done(layers, (32, 14.6, 30, 1.2))


CREW = ((7, 4), (15, 4), (22, 4), (30, 4), (48, 8), (55, 8))


def night_lights(width: int, spots: tuple, color: str = "blue"):
    """Only the lamps, with a scatter of light around each: laid over the dark ones at night."""
    ramp = RAMP["lantern_blue"]

    def draw(frame: int) -> np.ndarray:
        f = House(width, 1)
        out = pixel.new(f.w, f.h)
        lamps = []
        for i, (x, y) in enumerate(spots):
            lamp = f.lantern(x, y, color)
            glow(f, lamp, (frame + i) % 4, color)
            lamps.append(lamp)
            far = (f.xx - x - 2) ** 2 + (f.yy - y - 3.5) ** 2
            reach = 4.6 if (frame + i) % 4 else 5.4
            pixel.paint(out, (far < reach ** 2) & ((f.xx + f.yy) % 2 == 0), ramp[1])
        for lamp in lamps:
            seen = lamp[..., 3] == 255
            out[seen] = lamp[seen]
        return out

    return draw


def lantern_line(frame: int) -> np.ndarray:
    """Glass lanterns on a line between two posts in the bay: amber for people at home, blue for people at sea."""
    f = House(5, 2)
    layers = []
    sag = lambda x: 5 + round(7 * (1 - ((x - 40) / 36) ** 2))
    for x in (3, 76):
        layers.append(f.limb([(x, 28), (x, 3)], [3.4, 2.8], "driftwood", dark=1))
    rope = pixel.new(f.w, f.h)
    for x in range(4, 76):
        pixel.put(rope, x, sag(x), RAMP["canvas"][1])
        pixel.put(rope, x, sag(x) - 1, RAMP["canvas"][3])
    layers.append(rope)
    spots = ((11, "amber"), (22, "amber"), (33, "blue"), (44, "amber"), (55, "blue"), (65, "amber"))
    for i, (x, color) in enumerate(spots):
        lamp = f.lantern(x - 1, sag(x + 2), color)
        glow(f, lamp, (0, 1, 2)[(frame + i) % 3], color)
        layers.append(lamp)
    out = f.done(layers)
    # Light on the water: broken dashes, and rings where the posts stand.
    for i, (x, color) in enumerate(spots):
        a = RAMP["amber" if color == "amber" else "lantern_blue"]
        for k in range(3):
            shift = (0, 1, -1)[(frame + k + i) % 3]
            wide = (4, 3, 2)[k]
            pixel.rect(out, x + shift + k // 2, 24 + k * 3, wide, 1, (a[3], a[3] if color == "amber" else a[2], a[2])[k])
    s = RAMP["shallow"]
    for x in (3, 76):
        for dx in (-3, -2, 2, 3):
            if 0 <= x + dx < f.w:
                pixel.put(out, x + dx, 28 + (abs(dx) == 2), s[4])
        pixel.rect(out, x - 2, 30, 4, 1, s[3])
    return out


BELL = """
....yyy.....
...y43y2....
...4332.....
...43321....
..443321....
..4333211...
.443332211..
.222222221..
....11......
"""


def harbor_bell(frame: int) -> np.ndarray:
    """The bell on the pier, where the game is saved. Light runs over the brass."""
    f = House(1, 1)
    w = RAMP["wood"]
    img = pixel.new(16, 16)
    for x in (1, 13):
        pixel.rect(img, x, 2, 2, 13, w[2])
        pixel.rect(img, x, 2, 1, 13, w[3])
    pixel.rect(img, 1, 1, 14, 2, w[3])
    pixel.rect(img, 1, 2, 14, 1, w[1])
    ink = palette.keys(**{"01234": "brass"}) | {"y": RAMP["brass"][1]}
    bell = f.grid(BELL, ink, 3, 3)
    light = np.array(pixel.rgb(RAMP["brass"][0]))
    solid = (bell[..., 3] == 255) & (bell[..., :3] != light).any(axis=2) & (f.yy > 4) & (f.yy < 11)
    band = (f.xx + f.yy // 2) - (4, 7, 10, 99)[frame]
    pixel.paint(bell, solid & (band == 3), RAMP["brass"][4])
    return f.done([f.layer(img), bell])


# The long table and the nets ---------------------------------------------------------------------------

def long_table(supper: bool) -> np.ndarray:
    f = House(3, 2)
    w = RAMP["wood"]
    layers = []
    for y in (5, 25):  # benches behind and in front
        bench = pixel.new(f.w, f.h)
        pixel.rect(bench, 4, y, 40, 2, w[3] if y < 10 else w[4])
        pixel.rect(bench, 4, y + 2, 40, 1, w[1])
        for x in (7, 37):
            pixel.rect(bench, x, y + 3, 3, 3 if y > 20 else 6, w[1])
        layers.append(f.layer(bench))
    table = pixel.new(f.w, f.h)
    for x in (4, 40):
        pixel.rect(table, x, 21, 3, 7, w[2])
        pixel.rect(table, x + 2, 21, 1, 7, w[1])
    pixel.rect(table, 1, 9, 46, 10, w[3])
    for y, x0 in ((12, 6), (15, 24)):
        pixel.rect(table, 1, y, 46, 1, blend(w[3], w[2], 0.6))
        pixel.rect(table, x0, y, 6, 1, w[2])
    pixel.rect(table, 1, 9, 46, 1, w[4])
    pixel.rect(table, 1, 19, 46, 2, w[2])
    pixel.rect(table, 1, 20, 46, 1, w[1])
    layers = [layers[0], f.layer(table), layers[1]]
    if supper:
        c, red = RAMP["cream"], RAMP["red"]
        cloth = pixel.new(f.w, f.h)
        pixel.rect(cloth, 5, 8, 38, 11, c[3])
        pixel.rect(cloth, 5, 19, 38, 3, c[2])
        for x in range(5, 43, 4):
            pixel.rect(cloth, x, 19, 2, 3, red[2])
        pixel.rect(cloth, 5, 9, 38, 1, red[3])
        pixel.rect(cloth, 5, 17, 38, 1, red[3])
        layers.insert(2, f.layer(cloth))
        food = [
            f.grid(FISH, {"s": RAMP["steel"][3], "S": RAMP["steel"][2], "d": RAMP["steel"][1], "0": RAMP["steel"][0], "l": RAMP["leaf"][3], "c": RAMP["coral_gold"][3]}, 17, 9),
            f.grid(LOAF, {"a": RAMP["hair_honey"][3], "b": RAMP["hair_honey"][2], "c": RAMP["hair_honey"][1]}, 6, 10),
            f.grid(STEW, {"i": RAMP["iron"][2], "I": RAMP["iron"][1], "s": RAMP["amber"][2], "S": RAMP["amber"][3], "g": RAMP["leaf"][3]}, 33, 9),
            f.grid(MANGO, {"o": RAMP["amber"][2], "O": RAMP["amber"][3], "r": RAMP["coral_pink"][2], "g": RAMP["leaf"][2]}, 27, 12),
        ]
        bowls = pixel.new(f.w, f.h)
        for x, y in ((8, 7), (19, 7), (30, 7), (12, 16), (23, 16), (36, 16)):
            pixel.rect(bowls, x, y, 4, 2, RAMP["paint_teal"][3])
            pixel.rect(bowls, x + 1, y, 2, 1, RAMP["amber"][3])
            pixel.rect(bowls, x + 1, y + 2, 2, 1, RAMP["paint_teal"][1])
        layers[3:3] = food + [f.layer(bowls)]
    return f.done(layers, (25, 30, 22, 2))


FISH = """
.lcssssl..
0sSSSSss.S
sssssSSSSS
.dSSSSd..S
.l.cc.l...
"""
LOAF = """
.aaaab..
aabaabb.
abbabbbc
.ccccc..
"""
STEW = """
.SsSgs.
isssSsI
iiiiiII
iiiIIII
.IIIII.
"""
MANGO = """
..g..
.Oo..
OorOo
oooor
"""


def net_rack() -> np.ndarray:
    """A net drying over a rail, half mended."""
    f = House(2, 1)
    layers = [f.limb([(3, 14.4), (3, 1.6)], [2.6, 2.4], "wood"), f.limb([(29, 14.4), (29, 1.6)], [2.6, 2.4], "wood"),
              f.limb([(2, 2.6), (30, 2.6)], [2, 2], "wood"),
              f.net([(5, 2), (27, 2), (26, 11), (22, 14), (17, 10), (11, 14), (6, 10)], [(6, 2), (12, 2), (18, 2), (24, 2)])]
    return f.done(layers, (17, 14.8, 15, 1.4))


def build() -> Page:
    page = Page()
    page.thing("cottage", cottage())
    page.thing("hammock_house", hammock_house())
    page.thing("net_and_needle", net_and_needle())
    page.new_row()
    page.thing("house_teal", house_teal())
    page.thing("house_coral", house_coral())
    page.thing("net_shed", net_shed())
    page.thing("boat", boat())
    page.new_row()
    page.thing("lighthouse", [[lighthouse(f) for f in range(4)]])
    page.new_row()
    page.thing("lantern_line", [[lantern_line(f) for f in range(3)]])
    page.new_row()
    page.thing("long_table", [[long_table(False)], [long_table(True)]], ["bare", "supper"])
    page.thing("net_rack", net_rack())
    page.thing("harbor_bell", [[harbor_bell(f) for f in range(4)]])
    page.new_row()
    page.thing("lantern_post", [[lantern_post(f) for f in range(4)]])
    page.thing("home_lanterns", [[home_lanterns(f) for f in range(4)]])
    page.new_row()
    page.thing("crew_lanterns", [[crew_lanterns(f) for f in range(4)]])
    page.new_row()
    for name, width, spots in (("crew_lights", 4, CREW), ("home_lights", 1, ((1, 4), (10, 5)))):
        draw = night_lights(width, spots)
        page.thing(name, [[draw(f) for f in range(4)]])
        page.info["objects"][name]["glow"] = True
    return page


if __name__ == "__main__":
    build().save("lantern_cove")
