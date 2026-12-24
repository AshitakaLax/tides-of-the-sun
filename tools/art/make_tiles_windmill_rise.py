"""The mills, farms and pumpkins of Windmill Rise. They stand on the ground of `verbena_cay`.

A door one can enter stands open and lies in the column of the map's exit. Other doors are shut.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
from houses import LINE, RAMP, ROOF, House, blend
from make_tiles_verbena import shadow, stones
from tiles import Page

AMBER = RAMP["amber"]
PUMPKIN = {"4": AMBER[3], "3": blend(AMBER[2], AMBER[3], 0.45), "2": AMBER[2], "1": blend(AMBER[2], AMBER[1], 0.6), "a": AMBER[1],
           "g": RAMP["leaf"][1], "G": RAMP["leaf"][2], "L": RAMP["leaf"][3]}
SOIL = [RAMP["road"][0], blend(RAMP["road"][0], RAMP["road"][1], 0.4), RAMP["road"][1]]


SACK = """
..23.23..
...232...
...aaa...
..33322..
.3433322.
344333221
343333221
343333221
333332221
.3322221.
"""
SACK_INK = palette.keys(**{"0123": "canvas"}) | {"3": RAMP["cream"][2], "4": RAMP["cream"][3], "2": blend(RAMP["cream"][2], RAMP["cream"][1], 0.4), "1": RAMP["cream"][1], "a": RAMP["red"][1]}


# The mill --------------------------------------------------------------------------------------------

def sails(f: House, cx: float, cy: float, angle: float) -> np.ndarray:
    """Four lattice sails with patched canvas. All four are alike, so a quarter turn looks like none."""
    img = pixel.new(f.w, f.h)
    w, c = RAMP["wood"], RAMP["cream"]
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - cy
    for k in range(4):
        a = math.radians(angle + 90 * k)
        out = dx * math.cos(a) + dy * math.sin(a)
        over = -dx * math.sin(a) + dy * math.cos(a)
        cloth = (out >= 9) & (out < 36) & (over >= 0.8) & (over < 10.5)
        pixel.paint(img, cloth, c[3])
        pixel.paint(img, cloth & (over > 6.6), c[2])
        pixel.paint(img, cloth & (out > 19) & (out < 26) & (over > 2.6) & (over < 8), RAMP["paint_coral"][2])
        pixel.paint(img, cloth & (out > 19) & (out < 26) & (over > 6.6) & (over < 8), RAMP["paint_coral"][1])
        pixel.paint(img, cloth & ((out - 9) % 6.6 < 1), w[3])
        pixel.paint(img, cloth & ((over > 9.4) | (out > 34.9)), w[2])
        spar = (out >= 0) & (out < 37.4) & (np.abs(over) < 1.15)
        pixel.paint(img, spar, w[2])
        pixel.paint(img, spar & (over < 0), w[3])
    return img


def windmill(angle: float, shut: bool = False) -> np.ndarray:
    """A white tower with an orange cap. The door is in the middle of the bottom row."""
    f = House(5, 8)
    hub = (40, 42)
    layers = [f.tower(40, 44, 124, 14.6, 24)]
    foot = pixel.new(f.w, f.h)
    stones(foot, f.box(13, 118, 54, 9), 4, 7, 5)
    layers.append(f.layer(foot))
    # A worn millstone leans by the door, and sacks wait on the other side.
    stone = pixel.new(f.w, f.h)
    r = RAMP["rock"]
    disc = pixel.disc(f.w, f.h, 23, 119, 7.4)
    pixel.paint(stone, disc, r[2])
    pixel.paint(stone, disc & ~pixel.disc(f.w, f.h, 24, 120, 7.4), r[4])
    pixel.paint(stone, disc & ~pixel.disc(f.w, f.h, 22, 118, 7.4), r[1])
    for k in range(6):
        a = math.radians(k * 60 + 15)
        pixel.paint(stone, f.stroke((23 + math.cos(a) * 3, 119 + math.sin(a) * 3), (23 + math.cos(a) * 6, 119 + math.sin(a) * 6)), r[1])
    pixel.paint(stone, pixel.disc(f.w, f.h, 23, 119, 1.8), r[0])
    layers += [f.window(36, 82, 8, 11, frame="cream"), f.shut_door(33, 100, "paint_teal", 23, 14, "wood") if shut else f.open_door(33, 100, "green", 23), f.steps(31, 121, 18, "rock"), f.lantern(48, 103), f.layer(stone),
               f.grid(SACK, SACK_INK, 57, 115), f.grid(SACK, SACK_INK, 50, 117)]
    # A band of beams under the cap, then the cap with its rows of shingles.
    beams = pixel.new(f.w, f.h)
    pixel.rect(beams, 24, 46, 32, 2, RAMP["wood"][3])
    pixel.rect(beams, 24, 48, 32, 2, RAMP["wood"][1])
    for x in range(26, 55, 6):
        pixel.rect(beams, x, 50, 2, 2, RAMP["wood"][1])
    layers.append(f.layer(beams))
    cap = f.slope([(40, 17), (45, 20), (51, 28), (56, 38), (59, 47), (21, 47), (24, 38), (29, 28), (35, 20)], ridge=False)
    part = (f.xx + 0.5 - 40) / 19
    for light, dark in ((ROOF[3], ROOF[2]), (blend(ROOF[2], ROOF[3], 0.55), blend(ROOF[2], ROOF[1], 0.6)), (ROOF[2], blend(ROOF[2], ROOF[1], 0.6))):
        same = (cap[..., :3] == np.array(pixel.rgb(light))).all(axis=2) & (cap[..., 3] == 255)
        pixel.paint(cap, same & (part > 0.42), dark)
    layers += [cap, f.limb([(40, 17), (40, 12)], [2.4, 1.8], "brass")]
    base = pixel.stack(layers, LINE)
    turning = sails(f, *hub, angle)
    # What the sails throw on the white wall.
    cast = pixel.shift(pixel.shift(turning[..., 3] > 0, 0, 3), 3, 0) & (f.yy > 52)
    white = RAMP["limewash"]
    for color, darker in ((white[2], white[1]), (blend(white[3], white[2], 0.5), white[2]), (white[3], white[2])):
        pixel.paint(base, cast & (base[..., :3] == np.array(pixel.rgb(color))).all(axis=2) & (base[..., 3] > 0), darker)
    base = shadow(base, 62, 124, 17, 3.4)
    top = pixel.stack([f.layer(turning), f.limb([(40, 42), (40, 42)], [7, 7], "wood"), f.dots([(39, 41, RAMP["brass"][3]), (40, 41, RAMP["brass"][2]), (39, 42, RAMP["brass"][2]), (40, 42, RAMP["brass"][1])])], LINE)
    pixel.over(base, top)
    return base


# Houses ----------------------------------------------------------------------------------------------

def farmhouse() -> np.ndarray:
    """Whitewashed stone under a deep roof, a woodshed leaning on it, pumpkins by the door."""
    f = House(4, 4)
    d = RAMP["driftwood"]
    side = pixel.new(f.w, f.h)
    pixel.rect(side, 46, 40, 14, 22, "#3d2b38")
    for i, (x, y) in enumerate(((47, 57), (51, 57), (55, 57), (49, 53), (53, 53), (47, 49), (51, 49), (55, 49))):
        pixel.rect(side, x, y, 4, 4, RAMP["wood"][2])
        pixel.rect(side, x, y, 3, 3, RAMP["wood"][4 if i % 3 else 3])
        pixel.put(side, x + 1, y + 1, RAMP["wood"][2])
    pixel.rect(side, 59, 38, 3, 24, d[2])
    pixel.rect(side, 59, 38, 1, 24, d[3])
    layers = [
        f.chimney(35, 1, 8, 16),
        f.layer(side),
        f.planks([(44, 30), (60, 34), (63, 41), (44, 41)], "driftwood", shade=0, wide=5),
        f.limewashed([(4, 30), (47, 30), (47, 62), (4, 62)], shade=5, seed=4),
    ]
    foot = pixel.new(f.w, f.h)
    stones(foot, f.box(3, 58, 45, 5), 5, 7, 2)
    layers += [
        f.layer(foot),
        f.slope([(10, 7), (41, 7), (51, 34), (1, 34)]),
        f.window(8, 41, 9, 9, "", "red", box=True),
        f.shut_door(21, 41, "green", 21, 12, "wood"),
        f.window(36, 41, 8, 9, "", "red", box=True),
        f.grid(PUMPKIN_MID, PUMPKIN, 3, 55),
        f.grid(PUMPKIN_SMALL, PUMPKIN, 12, 57),
    ]
    return f.done(layers)


CAN = """
..mm......
.m..m..mm.
mssssm.m..
sSssssm...
sSsssss...
.ssssd....
"""
MINT = """
..L.G..
.GLGLG.
GLGGLGg
.GgGgg.
tTTTTTd
.tTttd.
.tTttd.
..ttd..
"""


def garden_shed() -> np.ndarray:
    """Bastian's: everything in its row. Tools by size, pots all alike, a sun panel on the roof."""
    f = House(5, 4)
    w = RAMP["wood"]
    layers = [
        f.planks([(6, 26), (74, 26), (74, 60), (6, 60)], "wood", shade=5, wide=5),
    ]
    trim = pixel.new(f.w, f.h)
    for x in (6, 72):
        pixel.rect(trim, x, 28, 2, 33, RAMP["cream"][3 if x == 6 else 1])
    pixel.rect(trim, 6, 59, 68, 3, RAMP["rock"][2])
    pixel.rect(trim, 6, 59, 68, 1, RAMP["rock"][4])
    layers += [trim, f.slope([(9, 4), (71, 4), (78, 30), (2, 30)])]
    # The panel, tilted to the sun.
    panel = pixel.new(f.w, f.h)
    pixel.paint(panel, pixel.poly(f.w, f.h, [(16, 10), (37, 10), (36, 24), (13, 24)]), RAMP["steel"][3])
    pixel.paint(panel, pixel.poly(f.w, f.h, [(17, 11), (36, 11), (35, 23), (14.4, 23)]), RAMP["blue"][1])
    inside = (panel[..., :3] == np.array(pixel.rgb(RAMP["blue"][1]))).all(axis=2) & (panel[..., 3] > 0)
    pixel.paint(panel, inside & ((f.xx - 15) % 5 == 0) | inside & ((f.yy - 10) % 4 == 0), RAMP["blue"][3])
    pixel.paint(panel, inside & (f.xx + f.yy < 32) & ((f.xx + f.yy) % 9 < 3) & ((f.xx - 15) % 5 != 0) & ((f.yy - 10) % 4 != 0), RAMP["blue"][2])
    layers.append(f.layer(panel))
    # A vane like a shell on the ridge.
    layers += [f.limb([(58, 5), (58, 1)], [1.6, 1.6], "iron"), f.grid(".343.\n34a43\n3a4a3\n.232.", {"3": RAMP["brass"][2], "4": RAMP["brass"][3], "a": RAMP["brass"][1], "2": RAMP["brass"][1]}, 56, 1)]
    # A rail with tools from long to short.
    tools = pixel.new(f.w, f.h)
    pixel.rect(tools, 11, 37, 19, 1, w[4])
    pixel.rect(tools, 11, 38, 19, 1, w[0])
    for x, long, kind in ((13, 18, "rake"), (18, 16, "spade"), (23, 13, "hoe"), (27, 10, "fork")):
        pixel.rect(tools, x, 38, 1, long - 5, RAMP["canvas"][3])
        pixel.rect(tools, x + 1, 38, 1, long - 5, w[0])
        s, y = RAMP["steel"], 38 + long - 5
        if kind == "rake":
            pixel.rect(tools, x - 2, y, 5, 1, s[2])
            for k in (-2, 0, 2):
                pixel.rect(tools, x + k, y + 1, 1, 2, s[3])
        elif kind == "spade":
            pixel.rect(tools, x - 1, y, 3, 4, s[2])
            pixel.rect(tools, x - 1, y, 1, 4, s[3])
        elif kind == "hoe":
            pixel.rect(tools, x - 2, y, 4, 2, s[2])
        else:
            pixel.rect(tools, x - 1, y, 1, 3, s[3])
            pixel.rect(tools, x + 1, y, 1, 3, s[3])
            pixel.rect(tools, x - 1, y, 3, 1, s[2])
    layers += [tools, f.window(54, 38, 14, 11, "", "cream", box=True), f.open_door(33, 38, "green", 22), f.steps(32, 59, 16, "rock"), f.lantern(48, 41)]
    mint = {"t": ROOF[2], "T": ROOF[3], "d": ROOF[1], "L": RAMP["leaf"][4], "G": RAMP["leaf"][3], "g": RAMP["leaf"][2]}
    layers += [f.grid(MINT, mint, x, 55) for x in (52, 60, 68)]
    layers.append(f.grid(CAN, {"m": RAMP["brass"][1], "s": RAMP["brass"][2], "S": RAMP["brass"][3], "d": RAMP["brass"][1]}, 8, 57))
    return f.done(layers)


# The harvest -----------------------------------------------------------------------------------------

PUMPKIN_BIG = """
.....gG....
....Gg.....
..33a322a..
.343a332a1.
3443a332a11
3433a332a11
3433a332a11
3333a332a11
.333a322a1.
..22a221a..
"""
PUMPKIN_MID = """
....gG...
...Gg....
.33a32a1.
344a332a1
343a332a1
343a332a1
333a322a1
.22a22a1.
"""
PUMPKIN_SMALL = """
...G...
..g....
.3a32a.
34a32a1
33a32a1
33a22a1
.2a2a1.
"""
LEAF = """
.LL.L
LGGL.
.GGgg
..g..
"""


def pumpkin_row() -> np.ndarray:
    """Two pumpkins on a ridge of turned earth, with their vine."""
    f = House(1, 1)
    earth = pixel.new(f.w, f.h)
    pixel.paint(earth, f.box(1, 10, 14, 5) | f.box(0, 11, 16, 3), SOIL[1])
    pixel.paint(earth, f.box(1, 13, 14, 2), SOIL[0])
    for x, y in ((2, 13), (6, 12), (11, 13), (14, 11)):
        pixel.rect(earth, x, y, 2, 1, SOIL[2])
    top = pixel.stack([f.grid(LEAF, PUMPKIN, 9, 1), f.grid(PUMPKIN_MID, PUMPKIN, 1, 4), f.grid(PUMPKIN_SMALL, PUMPKIN, 8, 6), f.grid("L.L\nGG.\n.g.", PUMPKIN, 6, 12, line=False)], LINE)
    pixel.over(earth, top)
    return earth


def pumpkins_triangle() -> np.ndarray:
    """Six pumpkins, laid out by somebody who knows geometry."""
    f = House(3, 2)
    out = pixel.new(f.w, f.h)
    for row in range(3):
        for i in range(row + 1):
            x, y = 20 - row * 7 + i * 14, 1 + row * 11
            one = pixel.stack([f.grid(PUMPKIN_MID, PUMPKIN, x, y)], LINE)
            pixel.over(out, shadow(one, x + 6.5, y + 7.4, 6, 1.6))
    return out


def pumpkins_spiral() -> np.ndarray:
    """One unbroken spiral, from the smallest pumpkin in the middle outward."""
    f = House(4, 3)
    cx, cy, turns = 31, 24, 1.85

    def at(t: float) -> tuple[float, float]:
        a = t * turns * 2 * math.pi - 0.9
        r = 1 + 27 * t
        return cx + math.cos(a) * r, cy + math.sin(a) * r * 0.74

    spots, last = [], None
    for i in range(3000):
        t = i / 2999
        x, y = at(t)
        if last is None or math.hypot(x - last[0], (y - last[1]) * 1.15) >= 8.6:
            spots.append((x, y, t))
            last = (x, y)
    layers = []
    for x, y, t in sorted(spots, key=lambda s: s[1]):
        big = t > 0.5
        layers.append(f.grid(PUMPKIN_MID if big else PUMPKIN_SMALL, PUMPKIN, x - (4.5 if big else 3.5), y - (5 if big else 4)))
    out = pixel.stack(layers, LINE)
    for x, y, t in spots:
        shadow(out, x + 1.5, y + 3, 5.5, 1.6)
    return out


def cart() -> np.ndarray:
    """A handcart with the day's pumpkins."""
    f = House(2, 1)
    w = RAMP["wood"]
    box = pixel.new(f.w, f.h)
    pixel.paint(box, pixel.poly(f.w, f.h, [(3, 6), (24, 6), (22, 12), (5, 12)]), w[2])
    pixel.rect(box, 3, 6, 21, 1, w[4])
    pixel.rect(box, 5, 9, 18, 1, w[1])
    pixel.rect(box, 12, 7, 1, 5, w[1])
    layers = [f.grid(PUMPKIN_SMALL, PUMPKIN, 3, 1), f.grid(PUMPKIN_SMALL, PUMPKIN, 16, 1), f.grid(PUMPKIN_MID, PUMPKIN, 9, 0),
              f.limb([(21, 9), (30, 5)], [1.8, 1.6], "wood"), f.limb([(24, 9), (25, 14)], [1.6, 1.6], "wood"), f.layer(box)]
    wheel = pixel.new(f.w, f.h)
    ring = pixel.disc(f.w, f.h, 10, 10.6, 4.7)
    pixel.paint(wheel, ring, w[3])
    pixel.paint(wheel, pixel.disc(f.w, f.h, 10, 10.6, 3.4), w[0])
    pixel.paint(wheel, pixel.disc(f.w, f.h, 10, 10.6, 3.4) & ((f.xx == 9) | (f.yy == 10)), w[3])
    pixel.rect(wheel, 9, 10, 2, 2, RAMP["iron"][3])
    layers.append(f.layer(wheel))
    return f.done(layers, (15, 14.6, 12, 1.6))


BOT = """
....PpPpPs....
...pPpPpPs....
...sssssss....
....444332....
..4433aaa332..
.443aa333a332.
.43a33aa33a321
.43a3a33a3a321
.33a3a3aa3a321
.333a3333a3221
bBBBbbbbbbbbbd
.kEekkEekkkkd.
.kEekkEekkkd..
"""


def shell_bot(frame: int) -> np.ndarray:
    """A terracotta shell with a sun panel, a brass rim and short legs. It shifts its feet and blinks."""
    f = House(1, 1)
    b, blue, cyan = RAMP["brass"], RAMP["blue"], RAMP["cyan"]
    ink = palette.keys(**{"0123": "roof"}) | {"2": ROOF[2], "3": blend(ROOF[2], ROOF[3], 0.5), "4": ROOF[3], "a": ROOF[1], "1": blend(ROOF[2], ROOF[1], 0.5),
                                              "p": blue[2], "P": blue[3], "s": RAMP["steel"][2], "b": b[2], "B": b[3], "d": b[1], "k": b[0]}
    bob = (0, 0, 1, 0)[frame]
    ink |= {"E": cyan[1] if frame == 2 else cyan[3], "e": cyan[1] if frame == 2 else cyan[2]}
    legs = pixel.new(16, 16)
    for i, x in enumerate((3, 6, 9, 12)):
        lift = 1 if (frame == 1 and i % 2) or (frame == 3 and not i % 2) else 0
        pixel.rect(legs, x, 14, 1, 2 - lift, b[3])
    return f.done([f.layer(legs), f.grid(BOT, ink, 1, 1 + bob)])


def build() -> Page:
    page = Page()
    page.thing("windmill", [[windmill(a) for a in (0, 60, 30)]])
    page.new_row()
    page.thing("windmill_shut", [[windmill(a, True) for a in (0, 60, 30)]])
    page.new_row()
    page.thing("windmill_still", windmill(45))
    page.thing("windmill_shut_still", windmill(20, True))
    page.new_row()
    page.thing("garden_shed", garden_shed())
    page.thing("farmhouse", farmhouse())
    page.thing("pumpkins_spiral", pumpkins_spiral())
    page.new_row()
    page.thing("pumpkins_triangle", pumpkins_triangle())
    page.thing("cart", cart())
    page.thing("pumpkins", [[pumpkin_row()]], ["row"])
    page.thing("shell_bot", [[shell_bot(f) for f in range(4)]])
    return page


if __name__ == "__main__":
    build().save("windmill_rise")
