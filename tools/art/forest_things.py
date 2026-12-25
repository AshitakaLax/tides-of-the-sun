"""Made things and moving water in the woods of Mistwood Isle: solar cables that hang like vines, bridges, signs,
lanterns, boats, the basket lift's upper station, waterfalls, steam and banks of mist. Used by make_tiles_mistwood.py.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from forest_ground import MIST, POOL
from forest_stone import GLOW, block, hang
from forest_trees import liana, moss_on
from houses import blend
from rig import Rig
from shipwright import chance, ground_shadow

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
MOSSY, ORCHID, BARK, FERN, CYAN, STONE, WOVEN = (RAMP[n] for n in ("mossy", "orchid", "jungle_bark", "fern_leaf", "cable_cyan", "temple_stone", "woven"))
AMBER = RAMP["amber_glow"]
WOOD = palette.keys(**{"01234": "jungle_bark"})
SPARK = {"y": "#fff4d0", "s": CYAN[3], "S": CYAN[4], "c": CYAN[2]}


def put_all(img: np.ndarray, spots: list[tuple[int, int, str]]) -> None:
    for x, y, shade in spots:
        pixel.put(img, x, y, shade)


# Solar cables --------------------------------------------------------------------------------------

def cable_line(w: int, a: tuple[float, float], b: tuple[float, float], sag: float) -> list[tuple[int, int]]:
    out = []
    n = int(abs(b[0] - a[0])) or 1
    for i in range(n + 1):
        t = i / n
        out.append((round(a[0] + (b[0] - a[0]) * t), round(a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t))))
    return out


def draw_cable(img: np.ndarray, line: list[tuple[int, int]], seed: int, leafy: bool = True, thick: int = 1) -> None:
    """A cord as thick as a thumb, with tendrils around it: machine and plant have grown together."""
    dark, base, light = BARK[0], RAMP["verdigris"][1], RAMP["verdigris"][3]
    last = line[0][1]
    for i, (x, y) in enumerate(line):
        lo, hi = min(y, last), max(y, last)
        for k in range(lo, hi + 1):
            pixel.put(img, x, k - 1, light if i % 5 else base)
            pixel.rect(img, x, k, 1, thick, base if i % 5 or thick == 1 else mix(base, dark, 0.4))
            pixel.put(img, x, k + thick, dark)
        last = y
        if leafy and i % 6 == seed % 6:
            pixel.grid(img, x - 1, y + 1, ".b.\nab.\n.ab\n.a." if i % 12 < 6 else ".b.\n.ba\nab.\n.b.\n.a.", {"a": FERN[1], "b": FERN[3]})
        elif leafy and i % 9 == 4:
            pixel.put(img, x, y - 2, FERN[3])
            pixel.put(img, x + 1, y - 2, FERN[2])


def cable_lamps(line: list[tuple[int, int]], frame: int, sparking: bool) -> list[tuple[int, int, int]]:
    """Where the small lights are and how bright, 0 to 2. Sick ones stutter, healthy ones breathe in turn."""
    out = []
    for i, k in enumerate(range(7, len(line) - 4, 11)):
        x, y = line[k]
        level = ((2, 0, 1, 0), (0, 2, 0, 0), (0, 0, 2, 1))[i % 3][frame] if sparking else (0, 1, 2, 1)[(frame + i) % 4]
        out.append((x, y, level))
    return out


def cable_span(state: str, frame: int, light: bool, wide: int = 4) -> np.ndarray:
    """A cable between two posts. `light` draws only what glows."""
    w = wide * 16
    img = pixel.new(w, 32)
    line = cable_line(w, (0, 5), (w - 1, 5), 14)
    second = cable_line(w, (0, 9), (w - 1, 8), 19)
    if not light:
        draw_cable(img, second, 3, True)
        draw_cable(img, line, 1, True)
    sick = state == "sparking"
    for run in (line, second):
        for x, y, level in cable_lamps(run, frame, sick):
            if not light:
                pixel.grid(img, x - 1, y - 1, "nnn\nndn\nnnn", {"n": CYAN[0], "d": CYAN[1]})
            else:
                pixel.grid(img, x - 1, y - 1, (".d.\ndcd\n.d.", ".c.\ncCc\n.c.", "cCc\nCWC\ncCc")[level], GLOW)
    if sick and light:
        x, y = line[len(line) * 3 // 5]
        burst(img, x, y, frame)
    return img


BURSTS = ("""
....s....
.s..S..c.
..s.S.s..
...yyS...
sSSyyySSs
...Syy...
..s.S.s..
.c..s..s.
....c....
""", """
.........
..s...s..
...S.S...
....y....
..Syyys..
....y....
...S.S...
..s...c..
.........
""", """
.c.....s.
.........
...s.s...
....S....
...SyS...
....S....
...s.....
.......c.
.s.......
""", """
.........
.........
....c....
...s.....
....S.s..
.....s...
...c.....
.........
.........
""")


def burst(img: np.ndarray, x: int, y: int, frame: int) -> None:
    pixel.grid(img, x - 4, y - 4, BURSTS[frame % 4], SPARK)


def cable_post(light: bool, frame: int = 0) -> np.ndarray:
    """A slim carved post with three glass rings. Cables end here, or go on."""
    img = pixel.new(16, 64)
    if not light:
        block(img, 2, 53, 12, 9, 3, 61)
        block(img, 5, 10, 6, 44, 2, 62)
        for y in (13, 18, 23):
            pixel.rect(img, 3, y, 10, 3, RAMP["verdigris"][2])
            pixel.rect(img, 3, y, 10, 1, RAMP["verdigris"][4])
            pixel.rect(img, 3, y + 2, 10, 1, RAMP["verdigris"][0])
        pixel.rect(img, 6, 4, 4, 6, CYAN[1])
        pixel.rect(img, 6, 4, 1, 5, CYAN[2])
        moss_on(img, [(5, 55, 5, 2), (10, 40, 3, 5)], 7)
        img = pixel.outline(img, LINE)
        hang(img, [(6, 27, 14)])
        return ground_shadow(img, 9, 61.4, 8, 1.8)
    step = (0, 1, 2, 1)[frame]
    pixel.rect(img, 6, 4, 4, 5, CYAN[2])
    pixel.rect(img, 7, 4 + (step == 0), 2, 4 - (step == 0), CYAN[3])
    if step == 2:
        pixel.rect(img, 7, 5, 2, 2, CYAN[4])
    return img


def cable_down(light: bool, frame: int = 0) -> np.ndarray:
    """A cable that comes down a rock face among the ferns."""
    img = pixel.new(16, 48)
    path = [(8 + round(2.4 * steady.sin(y / 7)), y) for y in range(48)]
    if not light:
        for i, (x, y) in enumerate(path):
            pixel.put(img, x - 1, y, RAMP["verdigris"][3])
            pixel.put(img, x, y, RAMP["verdigris"][1])
            pixel.put(img, x + 1, y, BARK[0])
            if i % 7 == 3:
                pixel.grid(img, x - 3 if i % 2 else x + 1, y, "ab.\n.ab", {"a": FERN[3], "b": FERN[2]})
    for i, k in enumerate((8, 21, 34)):
        x, y = path[k]
        if not light:
            pixel.grid(img, x - 1, y - 1, "nnn\nndn\nnnn", {"n": CYAN[0], "d": CYAN[1]})
        else:
            pixel.grid(img, x - 1, y - 1, (".d.\ndcd\n.d.", ".c.\ncCc\n.c.", "cCc\nCWC\ncCc")[(0, 1, 2, 1)[(frame + i) % 4]], GLOW)
    return img


def torn_cable(frame: int, light: bool) -> np.ndarray:
    """A torn cable across the way. Its two ends jump at each other, and nobody should be between them."""
    img = pixel.new(80, 32)
    left = [(x, round(19 + 5 * steady.sin(x / 6))) for x in range(0, 34)]
    right = [(x, round(20 + 5 * steady.sin(x / 7 + 2))) for x in range(47, 80)]
    more = ([(x, round(21 - 4 * steady.sin(x / 5.4))) for x in range(0, 27)], [(x, round(20 - 5 * steady.sin(x / 6 + 2))) for x in range(55, 80)])
    if not light:
        for i, run in enumerate(more):
            draw_cable(img, run, 3 + i)
        draw_cable(img, left, 2, True, 3)
        draw_cable(img, right, 5, True, 3)
        for x, y, side in ((left[-1][0], left[-1][1], 1), (right[0][0], right[0][1], -1)):
            for k, (dx, dy) in enumerate(((2, -2), (3, 0), (2, 2))):
                put_all(img, [(x + side * i * dx // 2, y + dy * i // 2, RAMP["old_copper"][3 if i < 2 else 2]) for i in range(3)])
        for x, y in ((12, 28), (39, 27), (43, 24), (66, 28)):
            pixel.rect(img, x, y, 2, 1, BARK[0])
        for run in (left, right):
            for x, y, _ in cable_lamps(run, 0, True):
                pixel.grid(img, x - 1, y - 1, "nnn\nndn\nnnn", {"n": CYAN[0], "d": CYAN[1]})
        return img
    a, b = left[-1], right[0]
    if frame % 2 == 0:  # the arc
        high = (9, 13)[frame // 2]
        for i in range(a[0] + 3, b[0] - 2):
            t = (i - a[0]) / (b[0] - a[0])
            y = round(a[1] + (b[1] - a[1]) * t - high * 4 * t * (1 - t) * 0.6 + (chance(i, frame, 4) % 5 - 2))
            put_all(img, [(i, y, CYAN[4]), (i, y + 1, CYAN[3]), (i, y - 1, CYAN[2])])
    burst(img, a[0] + 3, a[1] - 1, frame)
    burst(img, b[0] - 3, b[1] - 1, frame + 1)
    for run in (left, right):
        for x, y, level in cable_lamps(run, frame, True):
            pixel.grid(img, x - 1, y - 1, (".d.\ndcd\n.d.", ".c.\ncCc\n.c.", "cCc\nCWC\ncCc")[level], GLOW)
    return img


# Wood ----------------------------------------------------------------------------------------------

def bridge_post(left: bool) -> np.ndarray:
    """The post that holds a rope bridge: wound with rope, a rag of orange cloth on top so that one finds it in
    the mist."""
    f = Rig(16, 32)
    post = f.limb([(8, 30), (8, 6)], [6, 5], "jungle_bark", dark=2)
    out = pixel.stack([post], LINE)
    for y in (12, 15, 18):
        pixel.rect(out, 5, y, 6, 2, WOVEN[2])
        pixel.rect(out, 5, y, 6, 1, WOVEN[3])
        pixel.rect(out, 5, y + 2, 6, 1, WOVEN[0])
    pixel.grid(out, 9, 5, "aab.\n.aab\n.abb\n..ab", {"a": RAMP["hearth"][2], "b": RAMP["hearth"][1]})
    moss_on(out, [(7, 27, 4, 3)], 3)
    out = out if left else pixel.flip(out)
    return ground_shadow(out, 9, 29.6, 6, 1.6)


SIGN = """
......0000......
......0320......
.00000000000000.
0333333333333330
03222222222222200
032112111211122220
03222222222222200
0111111111111110
.00000000000000.
......0320......
.0000000000000..
00333333333333330
.0322222222222220
..03211121112220.
..0322222222222220
..0111111111111110
..00000000000000.
......0320......
......0320......
......0210......
.....g0310g.....
....gg0210gg....
"""


def signpost() -> np.ndarray:
    img = pixel.new(32, 32)
    pixel.grid(img, 7, 9, SIGN, WOOD | {"g": FERN[2]})
    moss_on(img, [(14, 12, 5, 1.6)], 2)
    return ground_shadow(img, 17, 30, 8, 1.8)


def log_bridge() -> np.ndarray:
    """A giant that fell across the water long ago. Its top is worn flat by feet."""
    r = BARK
    img = pixel.new(96, 32)
    yy, xx = np.mgrid[0:32, 0:96]
    body = (yy >= 3) & (yy < 27)
    pixel.paint(img, body, r[2])
    pixel.paint(img, body & (yy < 18), r[3])
    pixel.paint(img, body & (yy < 5), mix(r[3], r[4], 0.6))
    pixel.paint(img, body & (yy >= 23), r[1])
    pixel.paint(img, body & (yy >= 5) & (yy < 18) & (chance(xx // 9, yy, 3) < 40), mix(r[2], r[3], 0.4))
    pixel.paint(img, body & (yy >= 18) & (chance(xx // 7, yy, 4) < 60), r[1])
    pixel.paint(img, body & (yy == 18), mix(r[1], r[2], 0.5))
    ends = ((xx < 3) & (chance(yy // 3, 1, 5) < 150)) | ((xx > 92) & (chance(yy // 3, 2, 5) < 150))
    img[ends] = 0
    moss_on(img, [(16, 4, 12, 3), (52, 24, 14, 4), (78, 4, 11, 3), (34, 22, 8, 3)], 8)
    img = pixel.outline(img, LINE)
    hang(img, [(20, 20, 9), (47, 24, 7), (70, 22, 8)])
    for x, y in ((62, 2), (30, 3)):
        pixel.grid(img, x, y, ".aaa.\nabbba\n.c.c.", {"a": "#e9c48a", "b": "#c98a56", "c": "#6b4238"})
    return img


def lantern() -> np.ndarray:
    """A lantern of woven reed on a crooked pole."""
    f = Rig(32, 48)
    pole = f.limb([(12, 46), (13, 26), (12, 10), (19, 6)], [4, 3.4, 3, 2.4], "jungle_bark", dark=1)
    out = pixel.stack([pole], LINE)
    pixel.rect(out, 21, 7, 1, 4, WOVEN[1])
    a = {"w": WOVEN[1], "W": WOVEN[3], "l": WOVEN[0], "o": AMBER[1], "O": AMBER[2], "Y": AMBER[3]}
    pixel.grid(out, 17, 11, "..lwwwl..\n.lWWWWWl.\nloooooool\nlOwOYOwOl\nlOwYYYwOl\nlOwOYOwOl\n.looooll.\n..lwwwl..\n....w....", a)
    moss_on(out, [(12, 43, 4, 3)], 2)
    return ground_shadow(out, 14, 45.6, 7, 1.8)


def lantern_light() -> np.ndarray:
    img = pixel.new(32, 48)
    pixel.grid(img, 17, 13, ".ooooooo.\n.OwOYOwO.\n.OwYYYwO.\n.OwOYOwO.\n..ooooo..", {"o": AMBER[2], "O": AMBER[3], "Y": AMBER[4], "w": WOVEN[2]})
    return img


def lantern_shine() -> np.ndarray:
    """A small pool of warm light: only the tips of grass and stone catch it, fewer toward the rim."""
    img = pixel.new(48, 32)
    for row in range(10):
        for col in range(9):
            x, y = 1 + col * 6 + (0, 3, 1, 4)[row % 4], 1 + row * 3
            d = ((x + 1 - 24) / 23) ** 2 + ((y + 0.5 - 16) / 14) ** 2
            if d > 0.55 and (row * 5 + col * 3) % 4 != 0 or d > 1:
                continue
            tone = blend(AMBER[2], "#6f9a4a", 0.7 if d > 0.55 else 0.5 if d > 0.2 else 0.3)
            pixel.rect(img, x, y, 2 if d > 0.3 else 3, 1, tone)
    return img


def rowboat(frame: int) -> np.ndarray:
    """A rowing boat in the shallows, with a line to a stake."""
    f = Rig(64, 32)
    bob = (0, 0, 1, 1)[frame]
    r = RAMP["paint_teal"]
    img = pixel.new(64, 32)
    yy, xx = np.mgrid[0:32, 0:64]
    top = np.round(12 + 5 * steady.power(abs((xx[0] + 0.5 - 30) / 27), 2) * -1).astype(int) + bob
    inside = np.abs(xx + 0.5 - 30) < 26
    low = np.round(26 - 7 * steady.power(np.abs((xx[0] + 0.5 - 30) / 26).clip(0, 1), 3)).astype(int) + bob
    hull = inside & (yy >= top + 5) & (yy < low)
    bowl = inside & (yy >= top + 1) & (yy < top + 6)
    pixel.paint(img, bowl, BARK[1])
    pixel.paint(img, bowl & (yy < top + 4), BARK[0])
    pixel.paint(img, inside & (yy >= top) & (yy < top + 2), WOVEN[2])
    pixel.paint(img, inside & (yy == top), WOVEN[3])
    pixel.paint(img, hull, r[2])
    pixel.paint(img, hull & (yy >= low - 3), r[1])
    pixel.paint(img, hull & ((yy - top) == 9), r[1])
    pixel.paint(img, hull & ((yy - top) == 10), r[3])
    pixel.paint(img, inside & (yy >= top + 5) & (yy < top + 7), WOVEN[3])
    pixel.paint(img, inside & (yy == top + 7), WOVEN[0])
    for x in (18, 34):  # seats
        pixel.rect(img, x, 13 + bob - 1, 7, 2, WOVEN[2])
        pixel.rect(img, x, 14 + bob, 7, 1, WOVEN[0])
    img = pixel.outline(img, LINE)
    oar = f.limb([(9, 7 + bob), (30, 12 + bob), (52, 17 + bob)], [4.4, 1.8, 1.8], "woven")
    pixel.over(img, pixel.outline(oar, LINE) * (oar[..., 3:4] == 255))
    pixel.over(img, pixel.outline(np.where(oar[..., 3:4] == 255, oar, 0).astype(np.uint8), LINE))
    sea = RAMP["mist_shallow"]
    for x in range(6, 40, 4):
        pixel.rect(img, x + bob, low[x] if low[x] < 31 else 30, 3, 1, sea[4 if x % 8 else 3])
    stake = f.limb([(59, 30), (60, 18)], [3.4, 3], "jungle_bark")
    line = liana(f, (54, 13 + bob), (60, 20), 0, WOVEN)
    pixel.over(img, line)
    pixel.over(img, pixel.outline(np.where(stake[..., 3:4] == 255, stake, 0).astype(np.uint8), LINE))
    pixel.rect(img, 58, 20, 4, 2, WOVEN[3])
    return img


def driftwood(variant: int) -> np.ndarray:
    f = Rig(48, 32) if variant == 0 else Rig(32, 16)
    if variant == 0:  # like a deer that looks out to sea
        layers = [f.limb([(6, 28), (20, 23), (38, 26)], [4, 7, 4], "bleached", dark=2), f.limb([(18, 22), (16, 14), (22, 8)], [5, 3.4, 2.4], "bleached"),
                  f.limb([(17, 14), (9, 9), (8, 3)], [3, 2, 1.4], "bleached"), f.limb([(21, 9), (30, 6), (32, 2)], [2.4, 1.8, 1.2], "bleached"), f.limb([(33, 24), (40, 17)], [3, 1.6], "bleached")]
        shade = (24, 29.6, 20, 2)
    else:
        layers = [f.limb([(3, 11), (14, 9), (28, 12)], [3, 5, 2.6], "bleached", dark=2), f.limb([(18, 9), (23, 3)], [2.4, 1.4], "bleached")]
        shade = (17, 13.6, 14, 1.8)
    out = pixel.stack(layers, LINE)
    grey = RAMP["bleached"]
    solid = (out[..., :3] == np.array(pixel.rgb(grey[2]))).all(axis=2) & (out[..., 3] > 0)
    yy, xx = np.mgrid[0:out.shape[0], 0:out.shape[1]]
    pixel.paint(out, solid & (chance(xx // 4, yy, 5) < 60), grey[1])
    return ground_shadow(out, *shade)


def stump_seat() -> np.ndarray:
    """A stump with a cushion of moss: a seat for one, or for one and a very small dinosaur."""
    f = Rig(32, 32)
    out = pixel.stack([f.limb([(16, 28), (16, 17)], [19, 17], "jungle_bark", dark=3), f.limb([(9, 26), (4, 29)], [5, 2.6], "jungle_bark"), f.limb([(23, 26), (28, 29)], [5, 2.6], "jungle_bark")], LINE)
    yy, xx = np.mgrid[0:32, 0:32]
    top = ((xx + 0.5 - 16) / 9) ** 2 + ((yy + 0.5 - 13) / 4.4) ** 2
    pixel.paint(out, top <= 1.35, BARK[0])
    pixel.paint(out, top <= 1.0, WOVEN[3])
    pixel.paint(out, (top <= 0.62) & (top > 0.4), WOVEN[2])
    pixel.paint(out, top <= 0.12, WOVEN[1])
    moss_on(out, [(12, 11, 6, 2.6), (22, 25, 4, 4)], 4)
    return ground_shadow(out, 18, 29, 13, 1.8)


def berry_table() -> np.ndarray:
    """A flat stone on two others, laid for guests of any size: berries in half a coconut, leaves for plates."""
    img = pixel.new(48, 32)
    block(img, 9, 18, 8, 11, 2, 71)
    block(img, 31, 18, 8, 11, 2, 72)
    block(img, 4, 11, 40, 10, 6, 73)
    img = pixel.outline(img, LINE)
    pixel.grid(img, 18, 7, "..r.br...\n.rbrrbrr.\nwwwwwwwww\n0322222210\n.03222210.\n..000000..", WOOD | {"r": "#d93a4c", "b": "#5b56b8", "w": "#f6e6b8"})
    for x in (8, 33):
        pixel.grid(img, x, 12, "..aaaa.\naabbbba\nabbcbaa\n.aaaa..", {"a": FERN[1], "b": FERN[3], "c": "#d93a4c"})
    moss_on(img, [(7, 12, 4, 1.6), (42, 14, 3, 2)], 5)
    return ground_shadow(img, 26, 29.4, 19, 1.8)


# The basket lift -----------------------------------------------------------------------------------

def lift_station(turning: int) -> np.ndarray:
    """The upper station: a deck of planks over the edge, a gallows with a big wheel, and a rope that goes down
    into the mist. The basket hangs in front and is a prop of its own."""
    f = Rig(96, 112)
    w = WOVEN
    deck = pixel.new(96, 112)
    for i in range(11):
        x = 6 + i * 6
        pixel.rect(deck, x, 88, 6, 14, (mix(w[2], BARK[3], 0.5), mix(w[2], BARK[3], 0.7), mix(w[2], BARK[3], 0.35))[i % 3])
        pixel.rect(deck, x, 88, 1, 14, w[3])
        pixel.rect(deck, x + 5, 88, 1, 14, BARK[1])
    pixel.rect(deck, 6, 88, 66, 1, w[3])
    pixel.rect(deck, 6, 102, 66, 5, BARK[1])
    pixel.rect(deck, 6, 102, 66, 1, BARK[0])
    pixel.rect(deck, 6, 106, 66, 1, BARK[0])
    for x in (10, 32, 60):
        pixel.rect(deck, x, 103, 3, 9, BARK[2])
        pixel.rect(deck, x + 2, 103, 1, 9, BARK[0])
    deck = pixel.inner_line(deck, LINE)
    posts = [f.limb([(16, 90), (18, 22)], [6.6, 5.6], "jungle_bark", dark=2), f.limb([(54, 90), (52, 22)], [6.6, 5.6], "jungle_bark", dark=2),
             f.limb([(18, 52), (30, 26)], [4, 3.6], "jungle_bark", dark=1), f.limb([(52, 52), (66, 26)], [4, 3.6], "jungle_bark", dark=1),
             f.limb([(8, 21), (88, 21)], [6.6, 6], "jungle_bark", dark=2)]
    roof = f.cloth([(1, 20), (10, 8), (34, 2), (58, 8), (72, 20), (66, 17), (58, 22), (48, 17), (38, 22), (28, 17), (18, 22), (9, 17)], "thatch", folds=[((34, 3), (28, 16)), ((40, 4), (48, 16)), ((22, 6), (13, 16)), ((52, 7), (62, 17))],
                   lights=[((30, 4), (20, 16)), ((45, 5), (55, 17))])
    # The wheel, seen from its side, at the end of the beam.
    wheel = pixel.new(96, 112)
    yy, xx = np.mgrid[0:112, 0:96]
    cx, cy = 80, 34
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    b = RAMP["brass"]
    pixel.paint(wheel, far <= 13.4, BARK[0])
    pixel.paint(wheel, far <= 12.4, b[2])
    pixel.paint(wheel, (far <= 12.4) & (xx + yy < cx + cy - 9), b[3])
    pixel.paint(wheel, (far <= 12.4) & (xx + yy > cx + cy + 9), b[1])
    hole = far <= 9
    pixel.paint(wheel, far <= 9.8, b[0])
    wheel[hole] = 0
    angle = turning * math.pi / 16
    for k in range(4):
        a = angle + k * math.pi / 4
        dx, dy = steady.cos(a) * 10, steady.sin(a) * 10
        spoke = f.stroke((cx - dx, cy - dy), (cx + dx, cy + dy))
        pixel.paint(wheel, (spoke | pixel.shift(spoke, 1, 0)) & (far <= 9.6), b[1])
        pixel.paint(wheel, spoke & (far <= 9.6), b[3])
    pixel.paint(wheel, far <= 3.2, b[0])
    pixel.paint(wheel, far <= 2.4, b[4])
    rope = pixel.new(96, 112)
    step = turning
    for y in range(34, 112):
        for x in (68, 92):
            pixel.put(rope, x, y, w[3] if (y + (step if x == 68 else -step)) % 4 < 2 else w[1])
            pixel.put(rope, x + 1, y, w[0])
    for y in range(104, 112):
        for x in (68, 69, 92, 93):
            if (x + y) % 2:
                pixel.put(rope, x, y, MIST[3])
    crank = pixel.new(96, 112)
    pixel.grid(crank, 46, 56, "...aaaaa...\n..a33333a..\n.a3aaaaa2a.\n.a3a...a2a.\n.a3a.b.a2a.\n.a3a...a2a.\n.a2aaaaa1a.\n..a22111a..\n...aaaaaww.\n.......awwa\n........aa.", {"a": b[0], "1": b[1], "2": b[2], "3": b[3], "b": b[4], "w": BARK[3]})
    axle = f.limb([(80, 34), (80, 22)], [4, 4], "jungle_bark")
    out = pixel.stack([rope, deck, axle] + posts + [pixel.inner_line(wheel, LINE), crank, roof], LINE)
    moss_on(out, [(24, 8, 10, 3), (54, 11, 8, 3), (17, 84, 4, 5), (34, 103, 9, 2)], 6)
    hang(out, [(20, 24, 16), (49, 24, 12), (8, 18, 8)])
    pixel.rect(out, 29, 25, 1, 9, WOVEN[1])
    pixel.rect(out, 34, 25, 1, 9, WOVEN[1])
    pixel.grid(out, 27, 33, "0000000000\n0333333330\n0311121130\n0322222220\n0312111220\n0111111110\n0000000000", WOOD)
    return out


def lift_wheel(frame: int) -> np.ndarray:
    """The right side of the station with the wheel turned a little further: laid over it while the lift runs."""
    return lift_station(frame)[16:112, 64:96]


# Water ---------------------------------------------------------------------------------------------

def waterfall(columns: int, rows: int, frame: int, foam: bool = True) -> np.ndarray:
    """Water that falls. It runs four pixels in each frame, and its pattern repeats after sixteen."""
    w, h = columns * 16, rows * 16
    img = pixel.new(w, h)
    c = [POOL[1], POOL[2], POOL[3], "#a8dcd0", POOL[4]]
    yy, xx = np.mgrid[0:h, 0:w]
    ragged = np.array([1, 0, 0, 1, 2, 1, 0, 0, 1, 1, 0, 1, 2, 2, 1, 0])[((yy - frame * 4) % 16)]
    body = (xx >= 2 + ragged) & (xx < w - 2 - np.roll(ragged, 5, axis=0))
    if foam:
        body &= yy < h - 5
    strand = chance(xx // 2, np.zeros_like(xx), columns * 7 + 1)
    flow = (yy - frame * 4 + strand % 16) % 16
    pixel.paint(img, body, c[1])
    pixel.paint(img, body & (strand < 90), c[0])
    pixel.paint(img, body & (strand > 150), c[2])
    pixel.paint(img, body & (strand > 150) & (flow < 7), c[3])
    pixel.paint(img, body & (strand > 200) & (flow < 5), c[4])
    pixel.paint(img, body & (strand < 90) & (flow > 11), c[1])
    pixel.paint(img, body & (strand >= 90) & (strand <= 150) & (flow < 4), c[2])
    edge = body & ~(pixel.shift(body, 1, 0) & pixel.shift(body, -1, 0))
    pixel.paint(img, edge, c[2])
    pixel.paint(img, body & (yy < 3), c[2])  # it bends over the brink
    pixel.paint(img, body & (yy < 2), c[4])
    pixel.paint(img, body & (yy == 0) & (xx % 5 < 2), c[2])
    if foam:
        puff = np.zeros_like(body)
        for i in range(columns * 2 + 1):
            cx = 5 + i * (w - 10) / (columns * 2)
            r = (4.4, 6.2, 3.6, 5.4)[(i * 3 + columns) % 4] + (0, 0.5, 0.9, 0.4)[(frame + i) % 4]
            puff |= steady.hypot(xx + 0.5 - cx, (yy + 0.5 - h + 2.6) * 1.1) <= r
        pixel.paint(img, puff, c[3])
        pixel.paint(img, puff & pixel.shift(puff, 1, 1) & pixel.shift(puff, 0, 2) & (chance(xx, yy, frame) < 150), c[4])
        pixel.paint(img, puff & ~pixel.shift(puff, 0, -1) & (yy < h - 1), c[2])
    return img


def ripples(columns: int, frame: int) -> np.ndarray:
    """Rings on the pool below a waterfall."""
    w, h = columns * 16, 16
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    far = steady.hypot((xx + 0.5 - w / 2) / (w / 2), (yy + 0.5) / 14)
    ring = (far * 4 - frame * 0.25) % 1
    pixel.paint(img, (far < 1) & (ring < 0.2) & (chance(xx // 3, yy, 2) < 170), POOL[3])
    pixel.paint(img, (far < 0.7) & (ring < 0.12) & (chance(xx // 3, yy, 3) < 170), POOL[4])
    return img


def steam(frame: int) -> np.ndarray:
    """Three wisps over a warm spring, thick below and torn above."""
    img = pixel.new(32, 32)
    for i, (x, y0, tall) in enumerate(((7, 30, 19), (16, 31, 26), (25, 29, 17))):
        for k in range(tall):
            if k > tall * 0.55 and (k + frame + i * 3) % 5 < 2:
                continue
            px = x + round(2.2 * steady.sin(k / 3.6 + i * 2 - frame * math.pi / 2))
            for j in range(3 if k < tall * 0.35 else 2 if k < tall * 0.7 else 1):
                if k < tall * 0.5 or (px + j + k) % 2:
                    pixel.put(img, px + j - 1, y0 - k, RAMP["mist"][3] if j == 0 else RAMP["mist"][2])
    return img


# The depth -----------------------------------------------------------------------------------------

def mist_bank(variant: int, frame: int) -> np.ndarray:
    """A bank of mist in the depth: round heads on top, and a lower side that frays out."""
    w, h = ((96, 32), (64, 32), (48, 16))[variant]
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    puffs = (((14, 20, 9, 6), (28, 14, 12, 9), (46, 12, 14, 10), (64, 15, 12, 8), (80, 20, 11, 6), (50, 21, 34, 6)),
             ((12, 19, 9, 6), (26, 13, 12, 9), (42, 16, 11, 8), (52, 21, 9, 5), (32, 21, 24, 6)), ((12, 9, 9, 5), (25, 7, 11, 6), (37, 10, 9, 4)))[variant]
    drift = (0, 0, 1, 1)[frame]
    whole = np.zeros((h, w), bool)
    for i, (cx, cy, rx, ry) in enumerate(puffs):
        dx = drift if i % 2 else 0
        whole |= ((xx + 0.5 - cx - dx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1
    grainy = (xx + yy) % 2 == 0
    low = h * 0.72
    pixel.paint(img, whole & ((yy < low) | grainy), MIST[3])
    for i, (cx, cy, rx, ry) in enumerate(puffs[:5 - (variant == 2)]):
        dx = drift if i % 2 else 0
        top = ((xx + 0.5 - cx - dx) / (rx * 0.74)) ** 2 + ((yy + 0.5 - cy + ry * 0.24) / (ry * 0.6)) ** 2 <= 1
        pixel.paint(img, top & whole & (yy < low - 3), MIST[4])
        pixel.paint(img, top & whole & (yy >= cy - 1) & grainy & (yy < low), MIST[3])
    return img


def far_trees(variant: int) -> np.ndarray:
    """Treetops far below, pale with distance."""
    w, h = ((64, 48), (48, 32))[variant]
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    tones = [mix(MIST[1], RAMP["treetops"][2], 0.32), mix(MIST[1], RAMP["treetops"][3], 0.18), mix(MIST[2], MIST[1], 0.5)]
    rounds = (((20, 16, 11), (42, 14, 10), (11, 28, 8), (32, 27, 12), (52, 28, 9), (24, 38, 7), (43, 38, 7)), ((14, 13, 9), (32, 12, 9), (24, 21, 9), (39, 21, 6)))[variant]
    leaf = chance(xx // 2, yy // 2, 5) / 255 - 0.5
    for cx, cy, r in rounds:
        far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy) + leaf * 2.4
        lit = -((xx + 0.5 - cx) * 0.55 + (yy + 0.5 - cy) * 0.95) / r + leaf * 0.6
        pixel.paint(img, far <= r, tones[1])
        pixel.paint(img, (far <= r) & (lit < -0.2), tones[0])
        pixel.paint(img, (far <= r) & (lit > 0.5), tones[2])
    solid = img[..., 3] > 0
    rim = solid & ~(pixel.shift(solid, 1, 0) & pixel.shift(solid, -1, 0) & pixel.shift(solid, 0, 1) & pixel.shift(solid, 0, -1))
    img[rim & ((xx + yy) % 2 == 0)] = 0
    fade = (yy > h * 0.7) & ((xx + yy) % 2 == 0)
    img[fade] = 0
    return img


def gangplank() -> np.ndarray:
    """A broad board with cleats from the jetty up to the ship, with a rope to hold on to."""
    img = pixel.new(32, 32)
    w = RAMP["ship_deck"]
    for y in range(2, 31):
        inset = (30 - y) // 9
        pixel.rect(img, 7 + inset, y, 18 - 2 * inset, 1, w[2])
        pixel.rect(img, 7 + inset, y, 1, 1, w[3])
        pixel.rect(img, 24 - inset, y, 1, 1, w[1])
        if y % 5 == 0:
            pixel.rect(img, 8 + inset, y, 16 - 2 * inset, 1, w[3])
            pixel.rect(img, 8 + inset, y + 1, 16 - 2 * inset, 1, w[0])
        pixel.put(img, 15, y, w[1]) if y % 5 > 1 else None
    img = pixel.outline(img, LINE)
    for x in (5, 25):
        pixel.rect(img, x, 18, 2, 13, WOVEN[1])
        pixel.rect(img, x, 18, 1, 13, WOVEN[3])
    for x in (7, 23):
        pixel.rect(img, x, 3, 2, 8, WOVEN[1])
        pixel.rect(img, x, 3, 1, 8, WOVEN[3])
    for k in range(11):
        pixel.put(img, 6 + k // 5, 19 - k, WOVEN[3] if k % 3 else WOVEN[1])
        pixel.put(img, 25 - k // 5, 19 - k, WOVEN[3] if k % 3 else WOVEN[1])
    return img

