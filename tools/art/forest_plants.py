"""Plants of Mistwood Isle that are lower than a tree: ferns, bushes, orchids, grass, giant mushrooms, berries,
the curtain of ferns in the Mossy Valley, and the living gate of the Cloud Stair. Used by make_tiles_mistwood.py.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from forest_trees import frond, liana, moss_on, shine
from ground import stamp
from rig import Rig
from shipwright import chance, crown, ground_shadow

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
MOSSY, ORCHID, BARK, FERN = RAMP["mossy"], RAMP["orchid"], RAMP["jungle_bark"], RAMP["fern_leaf"]


# Low plants: the letters of the maps ---------------------------------------------------------------

def fern(variant: int) -> np.ndarray:
    """A fern to the knee. People wade through it."""
    w = (32, 16, 32)[variant]
    f = Rig(w, 16)
    cx = w / 2
    fans = (((200, 13, 5), (-20, 13, 5), (225, 12, 1), (-45, 12, 1), (-90, 9, 0), (170, 10, 5), (10, 10, 5)),
            ((205, 7, 4), (-25, 7, 4), (240, 8, 1), (-60, 8, 1), (-95, 9, 0)),
            ((198, 14, 4), (-16, 12, 5), (228, 13, 1), (-38, 14, 0), (-80, 9, 0), (165, 9, 4), (20, 9, 4)))[variant]
    leaves = [frond(f, (cx, 13), a, n, d, "fern_leaf", i > 1, 2.6) for i, (a, n, d) in enumerate(fans)]
    return pixel.stack(leaves, LINE)


def bush(variant: int) -> np.ndarray:
    if variant == 0:
        head = crown(32, 32, [(16, 14, 7.6), (8.5, 20, 6.6), (24, 20, 6.8), (16, 23, 7)], "ceiba_leaf", 71)
        shine(head, "ceiba_leaf", 2)
    elif variant == 1:  # with hibiscus
        head = crown(32, 32, [(17, 13, 8), (9, 20, 6.8), (24, 21, 6.4), (16, 23, 7)], "fig_leaf", 72)
        for x, y in ((8, 16), (18, 9), (22, 18), (13, 22)):
            pixel.grid(head, x, y, ".a.\naba\n.ac\n", {"a": "#f0745a", "b": "#ffd57c", "c": "#a93f4a"})
    else:  # broad leaves
        f = Rig(32, 32)
        r = RAMP["fig_leaf"]
        layers = []
        for i, (a, n) in enumerate(((200, 14), (-20, 14), (235, 14), (-55, 14), (-90, 15), (180, 11), (0, 11), (215, 9), (-35, 9))):
            t = math.radians(a)
            tip = (16 + steady.cos(t) * n, 26 + steady.sin(t) * n)
            mid = (16 + steady.cos(t) * n * 0.55, 26 + steady.sin(t) * n * 0.62)
            img = pixel.new(32, 32)
            mask = f.limb_mask([(16, 27), mid, tip], [1.6, 7, 1.4])
            pixel.paint(img, mask, r[2] if i < 5 else r[3])
            pixel.paint(img, mask & pixel.shift(~mask, 0, -1), r[1])
            pixel.paint(img, f.stroke((16, 27), mid) | (f.stroke(mid, tip) & mask), r[3] if i < 5 else r[4])
            layers.append(pixel.inner_line(img, LINE))
        head = pixel.stack(layers, LINE)
        return ground_shadow(head, 18, 28.6, 12, 2.4)
    return ground_shadow(pixel.outline(head, LINE), 18, 29, 12, 2.2)


BLOOM = {"a": ORCHID[3], "b": ORCHID[2], "c": ORCHID[4], "d": ORCHID[1], "g": FERN[2], "G": FERN[3], "s": FERN[1], "y": "#ffd57c"}
ORCHIDS = ("""
................
.....aa.........
....acba.aa.....
.....bda.aca....
......s..bbd....
..aa..s...s.....
.acba.s..s......
..bd..s..s..aa..
...s..s.s..acba.
....s.s.s...bd..
.gg..sss...s..g.
.GGg..ss..s..gG.
..GGg.ss.sggGG..
...gGGgsgGGGg...
....gggGGggg....
................
""", """
................
..........aa....
...aa....acba...
..acba....bd....
...bd.....s.....
....s...s.s.aa..
.aa..s..s..acya.
acya.s..s...bd..
.bd...s.s..s....
..s...s.s.s.....
...s..sss...gg..
.gg.s..s..ggG...
..GGgs.sgGGg....
...gGGgsGGg.....
....ggGGgg......
................
""", """
................
.......aa.......
......acba......
.......bd..aa...
.aa.....s.acba..
acba....s..bd...
.bd.....s..s....
..s...aa.s.s....
..s..acba.ss....
...s..bd..s.....
...s...s.ss..gg.
.gg.s..s.s.gGG..
..GGgs.sssGGg...
...gGGgsgGGg....
....gggGGgg.....
................
""")
FLOWERS = ("""
................
......w.........
.....wyw....w...
..w...w....wyw..
.wyw..g.....w...
..w...g..r..g...
..g.g.g.rRr.g...
..g.g.g..r..g.w.
.gg.gg.g.g.g.wyw
..g..g.g.gg...w.
r..g.gg.g.g.g.g.
Rr.gg.g.gg.gg.g.
r...gg.gg..g.gg.
.gg..g..g.gg.g..
...gg..gg...g...
................
""", """
................
...p............
..pPp.....p.....
...p.....pPp....
...g..p...p..v..
.v.g.pPp..g.vVv.
vVvg..p.g.g..v..
.v.gg.g.g.g..g..
.g..g.g.gg..g...
.gg..g.g.g.gg.v.
..g..gg..gg..vVv
p.gg..g.gg.g..v.
Pp.gg.gg..gg.g..
p...g..g.gg.gg..
.gg.gg.gg..g....
................
""", """
................
................
.........w......
....w...wyw.....
...wyw...w...w..
....w....g..wyw.
.w..g..g.g...w..
wyw.gg.g.g..g...
.w...g.g.gg.g.w.
.g.g.g..g.g.gwyw
.gg.gg.gg.g.g.w.
..g..g.g..gg.g..
.w.gg..gg.g..gg.
wyw.gg..gg..g...
.w....g...gg....
................
""")
PETALS = {"w": "#fffaf0", "y": "#ffc14d", "r": "#e8583f", "R": "#ffd57c", "p": ORCHID[2], "P": ORCHID[4], "v": "#8f7fd6", "V": "#ffe9a0", "g": FERN[2]}


def rows(text: str, ink: dict[str, str], line: bool = False) -> np.ndarray:
    lines = text.strip("\n").split("\n")
    img = pixel.new(max(len(r) for r in lines), len(lines))
    pixel.grid(img, 0, 0, text, ink)
    return pixel.outline(img, LINE) if line else img


def orchid(variant: int) -> np.ndarray:
    img = rows(ORCHIDS[variant], BLOOM)
    solid = img[..., 3] > 0
    low = (pixel.shift(solid, 0, 1) | pixel.shift(solid, 1, 0)) & ~solid & (np.arange(16)[:, None] > 9)
    pixel.paint(img, low, FERN[0])
    return img


def flowers(variant: int) -> np.ndarray:
    img = rows(FLOWERS[variant], PETALS)
    green = (img[..., :3] == np.array(pixel.rgb(FERN[2]))).all(axis=2) & (img[..., 3] > 0)
    pixel.paint(img, green & (np.arange(16)[:, None] > 10), FERN[1])
    return img


def tall_grass(variant: int, frame: int) -> np.ndarray:
    """Knee-high reeds and grass. The tips lean with the wind."""
    img = pixel.new(16, 16)
    g = FERN if variant != 1 else RAMP["moss_top"]
    lean = (0, 1, 2, 1)[frame]
    blades = (((1, 8, 1), (4, 11, 2), (6, 9, 1), (8, 13, 2), (11, 10, 1), (13, 11, 2), (3, 7, 2), (9, 7, 3), (14, 6, 3)),
              ((2, 9, 1), (4, 12, 2), (7, 10, 1), (9, 11, 2), (12, 12, 1), (14, 8, 2), (1, 6, 3), (6, 7, 2), (11, 6, 3)),
              ((2, 10, 2), (5, 14, 1), (7, 11, 2), (10, 13, 2), (13, 10, 1), (4, 6, 3), (12, 6, 3)))[variant]
    for i, (x, tall, tone) in enumerate(blades):
        for k in range(tall):
            t = k / tall
            px = x + round((lean + (i % 3 - 1)) * t * t * 1.3)
            shade = g[1] if t < 0.3 else g[tone] if t < 0.8 else g[min(tone + 1, 4)]
            pixel.put(img, px, 15 - k, shade)
            if t < 0.55:
                pixel.put(img, px + 1, 15 - k, g[max(tone - 1, 1)])
        if variant == 2 and tall > 10:  # reeds with brown heads
            tip = x + round((lean + (i % 3 - 1)) * 1.3)
            for k in range(4):
                pixel.put(img, tip, 15 - tall + k, BARK[3] if k < 2 else BARK[2])
    pixel.paint(img, (img[..., 3] == 0) & pixel.shift(img[..., 3] > 0, 0, -1) & (np.arange(16)[:, None] > 10), g[0])
    return img


# Big plants ----------------------------------------------------------------------------------------

def giant_fern(variant: int) -> np.ndarray:
    """A fern that a grown-up could sit under."""
    f = Rig(64, 48)
    fans = (((200, 29, 20), (-20, 29, 20), (-90, 26, 0), (222, 30, 10), (-42, 30, 10), (245, 28, 3), (-65, 28, 3), (180, 22, 18), (0, 22, 18), (210, 18, 12), (-30, 18, 12)),
            ((195, 30, 19), (-28, 28, 18), (-100, 27, 1), (218, 29, 9), (-50, 30, 8), (238, 27, 4), (-72, 27, 2), (170, 20, 17), (8, 23, 18), (-36, 17, 12)))[variant]
    leaves = [frond(f, (32, 42), a, n, d, "fern_leaf", i > 3, 4.4) for i, (a, n, d) in enumerate(fans)]
    curls = [f.grid(".aa.\na..a\n.b.a\n..aa\n..a.\n..a.\n..a.", {"a": FERN[3], "b": FERN[4]}, x, y) for x, y in ((29, 24), (36, 27))]
    out = pixel.stack(leaves[:5] + curls + leaves[5:], LINE)
    return ground_shadow(out, 34, 45, 20, 2.4)


def fern_curtain(parted: bool) -> np.ndarray:
    """Hanging ferns that close a way like a green curtain, on a branch between two mossy trunks. Parted, the
    middle is open and people walk through."""
    f = Rig(80, 64)
    posts = [f.limb([(7, 62), (8, 40), (6, 14)], [9, 7, 6.4], "jungle_bark", dark=2), f.limb([(73, 62), (72, 40), (74, 14)], [9, 7, 6.4], "jungle_bark", dark=2)]
    beam = f.limb([(4, 16), (24, 11), (56, 11), (76, 16)], [6, 6.4, 6.4, 6], "jungle_bark", dark=2)
    moss_on(beam, [(22, 9, 9, 3), (54, 9, 10, 3)], 3)
    for post in posts:
        moss_on(post, [(7, 34, 4, 6), (72, 40, 4, 7), (8, 58, 5, 4), (73, 58, 5, 4)], 4)
    layers = posts
    spots = [(12, 14, 40), (19, 13, 45), (27, 12, 47), (35, 12, 48), (43, 12, 48), (51, 12, 47), (59, 13, 45), (67, 14, 40)]
    for depth in range(2):
        for i, (x, y, n) in enumerate(spots):
            if parted:
                n = n if i in (0, 7) else 12 - depth * 3 if i in (1, 6) else 7
            x += 3 * depth - 2
            img = pixel.new(f.w, f.h)
            r = FERN if depth else RAMP["fig_leaf"]
            for k in range(n):
                px = x + round(1.4 * steady.sin(k / 9 + i * 1.7))
                reach = 4 if 4 < k < n - 8 else 3 if k < n - 4 else 1
                if k % 3:
                    for j in range(1, reach + 1):
                        pixel.put(img, px - j, y + k + j // 2, r[2] if j < 3 else r[1])
                        pixel.put(img, px + j, y + k + j // 2, r[2] if j < 2 else r[1])
                pixel.put(img, px, y + k, r[3] if depth else r[2])
            layers.append(pixel.inner_line(img, LINE))
    out = pixel.stack(layers + [beam], LINE)
    for x, y in ((16, 8), (47, 5), (62, 9)):
        pixel.grid(out, x, y, "a.a.\nabca\n.ab.\ng.gg", {"a": ORCHID[3], "b": ORCHID[2], "c": ORCHID[4], "g": MOSSY[1]})
    return ground_shadow(out, 42, 61.6, 38, 2)


MUSHROOM = {"orchid": tuple(ORCHID), "blue": ("#1f3a5c", "#2f7f9c", "#52bcc0", "#a6ecdc", "#f1ffff"), "gold": ("#5a3420", "#b4722e", "#e2a548", "#f8d584", "#fff6d8")}


def _cap(f: Rig, cx: float, cy: float, rx: float, ry: float, foot: float, ramp: tuple[str, ...], lean: float = 0) -> list[np.ndarray]:
    yy, xx = np.mgrid[0:f.h, 0:f.w]
    stem = f.limb([(cx + lean, foot), (cx + lean * 0.2, (foot + cy) / 2), (cx, cy)], [max(4.0, rx * 0.5), rx * 0.36, rx * 0.42], "cream", dark=1)
    img = pixel.new(f.w, f.h)
    far = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2
    dome = (far <= 1) & (yy < cy)
    under = (((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / (ry * 0.42)) ** 2 <= 1) & (yy >= cy)
    pixel.paint(img, under, "#cdb08c")
    pixel.paint(img, under & (xx % 3 == 0), "#8f6f62")
    pixel.paint(img, dome, ramp[2])
    lit = -((xx + 0.5 - cx) / rx * 0.6 + (yy + 0.5 - cy + ry * 0.45) / ry * 0.9)
    pixel.paint(img, dome & (lit < -0.32), ramp[1])
    pixel.paint(img, dome & (lit > 0.42), ramp[3])
    for dx, dy, r in ((-0.35, -0.5, 1.9), (0.25, -0.62, 1.5), (0.55, -0.25, 1.7), (-0.7, -0.16, 1.4), (0.02, -0.24, 1.8)):
        spot = np.hypot(xx + 0.5 - cx - dx * rx, (yy + 0.5 - cy - dy * ry) * 1.25) < r * rx / 11
        pixel.paint(img, spot & dome, ramp[4])
    return [stem, pixel.inner_line(img, LINE | {pixel.rgb(c): ramp[0] for c in ramp} | {pixel.rgb("#cdb08c"): ramp[0], pixel.rgb("#8f6f62"): ramp[0]})]


def mushrooms(variant: int) -> np.ndarray:
    """Mushrooms that a dog could shelter under."""
    if variant == 0:
        f = Rig(48, 48)
        layers = _cap(f, 30, 19, 14, 14, 44, MUSHROOM["orchid"], 1) + _cap(f, 12, 31, 9, 8.6, 45, MUSHROOM["orchid"], -1) + _cap(f, 38, 37, 5.6, 5, 46, MUSHROOM["orchid"])
        shade = (28, 45.4, 18, 2.2)
    elif variant == 1:
        f = Rig(32, 32)
        layers = _cap(f, 12, 13, 9.6, 9, 29, MUSHROOM["gold"], 1) + _cap(f, 23, 21, 7, 6.4, 30, MUSHROOM["gold"], -1)
        shade = (18, 29.6, 12, 2)
    else:
        f = Rig(32, 32)
        layers = _cap(f, 19, 12, 10, 9, 29, MUSHROOM["blue"], -1) + _cap(f, 7.5, 21, 6, 5.6, 30, MUSHROOM["blue"], 1)
        shade = (17, 29.6, 12, 2)
    ink = {pixel.rgb(c): m[0] for m in MUSHROOM.values() for c in m} | {pixel.rgb("#cdb08c"): "#64505a", pixel.rgb("#8f6f62"): "#64505a"}
    return ground_shadow(pixel.stack(layers, LINE | ink), *shade)


def mushroom_glow() -> np.ndarray:
    """The spots of the blue mushrooms shine by themselves in the mist."""
    lamp = mushrooms(2)
    out = pixel.new(32, 32)
    for shade in (MUSHROOM["blue"][3], MUSHROOM["blue"][4]):
        same = (lamp[..., :3] == np.array(pixel.rgb(shade))).all(axis=2) & (lamp[..., 3] > 0)
        pixel.paint(out, same, shade)
    return out


BERRY = {"red": ("#7a1f3c", "#d93a4c", "#ff9a94"), "blue": ("#2a2560", "#5b56b8", "#b4b2f4"), "gold": ("#8a4a1c", "#f0a030", "#ffe08c")}


def berry_bush(kind: str) -> np.ndarray:
    head = crown(32, 32, [(16, 13, 8.4), (8, 19, 6.8), (24.5, 19, 7), (16, 22, 8)], "ceiba_leaf" if kind != "gold" else "fern_leaf", 81)
    dark, base, light = BERRY[kind]
    for x, y in ((6, 15), (12, 8), (18, 12), (24, 15), (9, 21), (15, 18), (21, 22), (27, 20), (13, 25), (20, 7)):
        pixel.grid(head, x, y, ".aa.\nabca\nabba\n.aa.", {"a": dark, "b": base, "c": light})
    return ground_shadow(pixel.outline(head, LINE | {pixel.rgb(c): dark for c in BERRY[kind]}), 18, 29, 12, 2.2)


def berry_arch() -> np.ndarray:
    """Two berry canes that have grown together over the way into the grove."""
    f = Rig(80, 64)
    canes = [f.limb([(6, 62), (7, 40), (16, 20), (40, 9), (64, 20), (73, 40), (74, 62)], [6, 5, 4.6, 4.4, 4.6, 5, 6], "jungle_bark", dark=1),
             f.limb([(12, 62), (11, 42), (20, 26), (40, 15), (60, 26), (69, 42), (68, 62)], [3, 3, 3, 3, 3, 3, 3], "jungle_bark", dark=1)]
    head = crown(80, 64, [(8, 44, 6), (72, 44, 6), (9, 32, 7), (71, 32, 7), (15, 21, 7.4), (65, 21, 7.4), (26, 13, 7.6), (54, 13, 7.6), (40, 10, 8.4)], "ceiba_leaf", 85)
    for i, (x, y) in enumerate(((7, 28), (12, 40), (16, 16), (24, 9), (32, 15), (40, 6), (46, 13), (56, 9), (62, 18), (68, 28), (73, 38), (69, 46), (5, 46))):
        dark, base, light = BERRY[("red", "blue", "gold")[i % 3]]
        pixel.grid(head, x, y, ".aa.\nabca\nabba\n.aa.", {"a": dark, "b": base, "c": light})
    out = pixel.stack(canes + [pixel.inner_line(head, LINE)], LINE)
    return ground_shadow(out, 42, 61.6, 38, 2)


# The gate of the Cloud Stair -----------------------------------------------------------------------

def vine_gate(frame: int) -> np.ndarray:
    """Vines as thick as arms, woven across the last step. They never lie quite still."""
    f = Rig(80, 64)
    layers = []
    for i in range(9):
        x = 6 + i * 8.5
        sway = 1.6 * steady.sin(math.pi * (frame / 2 + i * 0.7))
        lean = (7 if i % 2 else -7)
        points = [(x, 63), (x + lean * 0.7 + sway * 0.5, 48), (x - lean * 0.5 + sway, 33), (x + lean * 0.6 - sway, 18), (x - lean * 0.2 + sway, 3 + (i * 5) % 7)]
        points = [(min(max(px, 3), 77), py) for px, py in points]
        ramp = ("vine", "jungle_bark", "vine")[i % 3]
        limb = f.limb(points, [5.6, 5, 4.6, 4, 2.6], ramp, dark=2)
        layers.append(limb)
    r = RAMP["fig_leaf"]
    for i, (x, y) in enumerate(((10, 14), (20, 30), (31, 12), (40, 26), (50, 9), (61, 24), (70, 12), (14, 46), (27, 50), (46, 44), (58, 50), (69, 42))):
        s = round(steady.sin(math.pi * (frame / 2 + i * 0.5)))
        leaf = f.grid(".aa...\nabbba.\nabcbba\n.acbb.\n..aa.." if i % 2 else "...aa.\n.abbba\nabbcba\n.bbca.\n..aa..", {"a": r[1], "b": r[2], "c": r[4]}, x - 3 + s, y)
        layers.append(leaf)
    gate = pixel.stack(layers, LINE)
    thorn = RAMP["orchid"]
    for i, (x, y) in enumerate(((22, 20), (57, 34), (38, 40))):  # closed buds: they open when the core wakes
        pixel.grid(gate, x, y, ".a.\nabc\nabb\n.a.", {"a": thorn[1], "b": thorn[2], "c": thorn[3]})
    return gate


def vine_gate_open() -> np.ndarray:
    """What is left of the gate afterwards: an arch of the same vines, in flower."""
    f = Rig(80, 64)
    layers = [f.limb([(5, 63), (4, 40), (10, 20), (26, 9), (44, 7)], [7, 6, 5, 4, 2.6], "vine", dark=2), f.limb([(75, 63), (76, 40), (70, 20), (54, 9), (36, 7)], [7, 6, 5, 4, 2.6], "vine", dark=2),
              f.limb([(10, 63), (9, 44), (16, 26), (33, 13)], [4, 4, 3.4, 2.4], "jungle_bark"), f.limb([(70, 63), (71, 44), (64, 26), (47, 13)], [4, 4, 3.4, 2.4], "jungle_bark")]
    r = RAMP["fig_leaf"]
    for i, (x, y) in enumerate(((3, 30), (8, 14), (20, 5), (34, 2), (48, 3), (60, 8), (70, 18), (74, 34), (2, 48), (73, 50))):
        layers.append(f.grid(".aa...\nabbba.\nabcbba\n.acbb.\n..aa.." if i % 2 else "...aa.\n.abbba\nabbcba\n.bbca.\n..aa..", {"a": r[1], "b": r[2], "c": r[4]}, x - 2, y))
    out = pixel.stack(layers, LINE)
    for x, y in ((14, 9), (29, 6), (42, 9), (56, 4), (66, 12), (4, 22), (72, 26), (6, 40), (71, 44)):
        pixel.grid(out, x, y, "a.a.\nabca\n.ab.", {"a": ORCHID[3], "b": ORCHID[2], "c": ORCHID[4]})
    return out


# Flat on the ground --------------------------------------------------------------------------------

def moss_patch(variant: int) -> np.ndarray:
    """A soft cushion of paler moss. It lies flat, and small feet love it."""
    w, h = ((64, 32), (48, 32), (32, 16))[variant]
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    m = RAMP["moss_top"]
    rough = chance(xx // 2, yy // 2, 40 + variant) / 255 * 0.26
    far = np.full((h, w), 9.0)
    for cx, cy, rx, ry in (((22, 15, 19, 12), (43, 17, 19, 11)), ((17, 17, 15, 11), (32, 14, 14, 11)), ((15, 8, 13, 6),))[variant]:
        far = np.minimum(far, ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2)
    far = far + rough
    pixel.paint(img, (far < 1.06) & ((xx + yy) % 2 == 0), mix(RAMP["jungle_floor"][3], m[2], 0.5))
    pixel.paint(img, far < 0.94, mix(RAMP["jungle_floor"][3], m[2], 0.6))
    pixel.paint(img, far < 0.68, m[2])
    pixel.paint(img, (far < 0.68) & (chance(xx, yy, 3) < 10), m[3])
    for i, (x, y) in enumerate(((0.3, 0.4), (0.62, 0.55), (0.45, 0.7), (0.72, 0.35))[:4 if variant < 2 else 2]):
        stamp_at = (int(x * w), int(y * h))
        pixel.grid(img, *stamp_at, "3.\n43", {"3": m[3], "4": m[4]})
    return img


def lily_pads(frame: int) -> np.ndarray:
    """Leaves on still water, one with a flower."""
    img = pixel.new(48, 32)
    g = RAMP["fern_leaf"]
    yy, xx = np.mgrid[0:32, 0:48]
    bob = (0, 0, 1, 1)[frame]
    for i, (cx, cy, r) in enumerate(((12, 10, 7), (30, 8, 5), (36, 21, 8), (17, 24, 5))):
        cx += bob if i % 2 else 0
        disc = ((xx + 0.5 - cx) / r) ** 2 + ((yy + 0.5 - cy) / (r * 0.62)) ** 2
        cut = (xx + 0.5 > cx) & (abs(yy + 0.5 - cy) < (xx + 0.5 - cx) * 0.35)
        leaf = (disc <= 1) & ~cut
        pixel.paint(img, pixel.shift(leaf, 1, 1) & ~leaf, RAMP["mist_shallow"][1])
        pixel.paint(img, leaf, g[2])
        pixel.paint(img, leaf & (disc > 0.62), g[1])
        pixel.paint(img, leaf & (xx + yy * 1.6 < cx + cy * 1.6 - r * 0.7), g[3])
    pixel.grid(img, 33, 14, "..a..\na.a.a\nababa\n.bcb.", {"a": "#ffffff", "b": ORCHID[3], "c": "#ffd57c"})
    return img
