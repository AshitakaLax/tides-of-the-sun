"""Effects of the abilities learned on Mistwood Isle, the Amber Core waking, and a rude puff of dust.

Ellie's magic is green and water blue, Champ is a white streak with a teal scarf, Caelen's light is amber, Tessa's
a ribbon, Corin's wind cyan. What Kate calls is gold: her dinosaurs come from `dinosaurs.py`.
Living Current and the triceratops fill the whole screen: 640x240, enemies near x = 180 to 290, the party near
x = 350 to 460 with their faces between y = 99 and 145.
"""

from __future__ import annotations

import json
import math

import numpy as np

import critters
import make_battle_dogs as dogs
import palette
import pixel
import steady
from dinosaurs import Beast, horned_head, raptor, spline
from effects import (C, FEET, FX, RIG, S, arc, around, burst, crumbs, disc, drop, flat, frame, lay, leaf, light, mote, petals, puff, ribbon, ring, shrink, spokes,
                     stone, streak, swell)
from make_effects_abilities import ROWS
from make_effects_port_brass import COLS, along, gust, runner, silk, sparkle, thread
from make_effects_story import rays
from make_effects_status import letters, picture
from palette import RAMPS
from rig import Point, Rig

FX["memory"] = RAMPS["amber_glow"]
FX["juice"] = RAMPS["coral_gold"] + ["#fff4c4"]
FX["fern"] = RAMPS["fern"]

W, H = 640, 240
FIELD = Rig(W, H)


def bezier(a: Point, b: Point, c: Point, d: Point, count: int = 14) -> list[Point]:
    out = []
    for t in along(0, 1, count):
        s = 1 - t
        out.append(tuple(s * s * s * a[j] + 3 * s * s * t * b[j] + 3 * s * t * t * c[j] + t * t * t * d[j] for j in (0, 1)))
    return out


def stamp(rows: str, x: float, y: float, turn: int = 0, flip: bool = False, w: int = S, h: int = S) -> np.ndarray:
    """A small shape written as text, centered on x and y, in quarter turns."""
    lines = rows.strip("\n").split("\n")
    small = np.array([[ch == "x" for ch in line.ljust(max(map(len, lines)), ".")] for line in lines])
    if flip:
        small = small[:, ::-1]
    small = np.rot90(small, turn)
    mask = np.zeros((h, w), bool)
    x0, y0 = round(x - small.shape[1] / 2), round(y - small.shape[0] / 2)
    for dy, dx in zip(*np.nonzero(small)):
        if 0 <= y0 + dy < h and 0 <= x0 + dx < w:
            mask[y0 + dy, x0 + dx] = True
    return mask


# Ellie: monkeys ------------------------------------------------------------------------------------


MONKEY = """
...fffff.....
.fFFfffffff..
.fmmffmmfff..
efmXmmXmmfee.
efmXmmXmmfpe.
.mmmmmmmmfee.
.mkkkkkmmf...
..mrrrkmf....
...mmmmf.....
"""
FACES = {
    "grin": {},
    "laugh": {3: "efmXmmXmmfee.", 4: "efXmXXmXmfpe."},
    "strain": {3: "efXmmXmmXfee.", 4: "efmXmmXmmfpe.", 6: ".mktktkmmf...", 7: "..mmmmmmf...."},
    "aim": {3: "efmmmmXmmfee.", 4: "efXXmmXmmfpe.", 6: ".mmkkkmmmf...", 7: "..mmmmmmf...."},
}
FUR = {"f": RAMPS["monkey"][2], "F": RAMPS["monkey"][3], "e": RAMPS["monkey"][1], "p": RAMPS["woven"][2], "m": RAMPS["woven"][3],
       "X": RAMPS["eye"][0], "k": RAMPS["hearth"][0], "r": RAMPS["coral_pink"][2], "t": "#ffffff"}
MANGO = """
...gg.
.oyyg.
oyyyoo
oyooor
.ooor.
"""
MANGO_HALF = """
.ggg.
oyyyo
oywyo
.oyo.
"""
MANGO_INK = {"w": RAMPS["cream"][3], "g": RAMPS["leaf"][3], "o": RAMPS["coral_gold"][2], "y": RAMPS["coral_gold"][3], "r": RAMPS["hearth"][2]}


def monkey(img: np.ndarray, x: float, y: float, face: str = "grin", arms: str = "", tail: int = 1) -> None:
    """Sits with its chin on (x, y + 9), 13 wide. `arms` are drawn in front: up, back, thrown or hold."""
    rows = MONKEY.strip("\n").split("\n")
    for k, row in FACES[face].items():
        rows[k] = row
    fur = "monkey"
    layers = []
    if tail:  # it curls away from whatever the monkey does
        hook = [(x + 3, y + 12), (x + 8, y + 12), (x + 10, y + 8), (x + 8, y + 5.4), (x + 6.6, y + 7)]
        layers.append(RIG.limb(hook, [2, 2, 2, 2, 1.6], fur))
    layers.append(RIG.limb([(x, y + 10), (x, y + 13)], [8, 9], fur))
    layers.append(RIG.limb([(x - 0.6, y + 11), (x - 0.6, y + 13)], [4, 5], "woven", line=False))
    layers.append(RIG.grid("\n".join(rows), FUR, x - 6, y))
    joints = {
        "up": [[(x - 4, y + 10), (x - 7, y + 5), (x - 7, y - 1)], [(x + 4, y + 10), (x + 8, y + 5), (x + 8, y - 1)]],
        "back": [[(x + 4, y + 10), (x + 8, y + 7), (x + 7, y - 1)], [(x - 4, y + 10), (x - 9, y + 9)]],
        "thrown": [[(x - 3, y + 10), (x - 9, y + 11), (x - 13, y + 8)]],
        "hold": [[(x - 4, y + 11), (x - 6, y + 14)], [(x + 4, y + 11), (x + 6, y + 14)]],
    }.get(arms, [])
    for arm in joints:
        layers.append(RIG.limb(arm, [3] * (len(arm) - 1) + [2.6], fur))
    lay(img, layers)


def fruit(img: np.ndarray, x: float, y: float) -> None:
    picture(img, MANGO, MANGO_INK, x, y)


def wild_call_monkeys() -> list[np.ndarray]:
    """Four monkeys, one on top of the other, and one mango. The one below has doubts."""
    out = []
    for i in range(6):
        img = frame()
        # How far the tower has risen, and how it leans, from its foot to its top.
        rise, sway, step = ((30, 0, 10), (0, 0.9, 11.4), (0, -1.7, 11.4), (0, -0.6, 11.4), (1, 0.6, 10.6), (31, 0, 10))[i]
        faces = (("aim", "grin", "grin", "grin"), ("aim", "grin", "grin", "strain"), ("grin", "grin", "grin", "strain"),
                 ("laugh", "grin", "laugh", "strain"), ("laugh", "laugh", "laugh", "laugh"), ("laugh", "laugh", "laugh", "grin"))[i]
        arms = (("hold", "hold", "hold", "hold"), ("back", "hold", "hold", "hold"), ("thrown", "hold", "hold", "hold"),
                ("up", "hold", "hold", "hold"), ("up", "hold", "hold", "hold"), ("up", "hold", "hold", "hold"))[i]
        if i == 3:  # splat
            light(img, burst(24, 36, 20, 8, 9, 12, 1, 0.35), "juice")
            for dx, dy, turn in ((-3, -1, 0), (4, 3, 2)):  # two halves of a mango
                half = pixel.new(9, 9)
                pixel.grid(half, 1, 1, MANGO_HALF, MANGO_INK)
                pixel.over(img, np.rot90(pixel.outline(half, palette.LINE_OF), turn), 24 + dx - 4, 36 + dy - 4)
            for k, (x, y) in enumerate(((6, 22), (12, 52), (36, 16), (41, 50), (4, 40))):
                drop(img, x, y, 3 - k % 2, "juice")
        if i == 4:  # and it runs down
            for x, y0, long in ((13, 24, 12), (19, 28, 18), (26, 26, 24), (33, 30, 14)):
                light(img, ribbon([(x, y0), (x, y0 + long * 0.7), (x, y0 + long)], [3, 2.4, 4]), "juice", heart=1)
            light(img, petals(23, 26, 12, 0.3, 7, 10, 0.55), "juice", heart=1)
            for x, y, k in ((6, 48, 0), (40, 44, 1), (20, 12, 2)):
                leaf(img, x, y, k)
        tiers = [((50, 50, 53, 52, 51, 51)[i] + sway * k * (0.5 + k * 0.25), 43 - k * step + rise) for k in range(4)]
        for k in (3, 2, 1, 0):  # the lower one is in front of whoever sits on it
            x, y = tiers[k]
            monkey(img, x, y, faces[3 - k], arms[3 - k], 1 if k in (0, 2) else 0)
        if i == 0:
            fruit(img, tiers[3][0] - 7, tiers[3][1] + 12)
        if i == 1:
            fruit(img, tiers[3][0] + 7, tiers[3][1] - 4)
        if i == 2:
            light(img, streak((33, 20), (20, 33), 5, 0.75), "juice", heart=1)
            fruit(img, 19, 34)
        if i in (0, 5):
            for x, r in ((43, 3.4), (57, 3.6)) if i == 0 else ((40, 3), (47, 4), (58, 4.4)):
                puff(img, x, FEET - (i == 5), r)
        if i == 4:  # a drop of effort
            drop(img, 43, 42, 2)
        if i == 5:
            for x, y, size in ((14, 50, 2), (24, 54, 2), (33, 48, 2), (20, 38, 1)):
                drop(img, x, y, size, "juice")
        out.append(img)
    return out


# Ellie: the wave -----------------------------------------------------------------------------------


GROUND = 172
FISH = """
......xx.....
x...xxxxxx...
xx.xxxxxxxxx.
.xxxxxxxxx.xx
xx.xxxxxxxxx.
x...xxxxxx...
......xx.....
"""
SMALL_FISH = """
x..xxx.
.xxxx.x
x..xxx.
"""
RAY_FISH = """
........xx.........
......xxxxxxx......
....xxxxxxxxxxx....
.xxxxxxxxxxxxxxxxx.
xxxx..xxxxxxxx.xxxx
.......xxxxx.......
.........xx........
..........x........
...........xx......
.............xxx...
"""


def field() -> np.ndarray:
    return pixel.new(W, H)


def big_disc(x: float, y: float, r: float, ry: float | None = None) -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W]
    return ((xx + 0.5 - x) / r) ** 2 + ((yy + 0.5 - y) / (ry or r)) ** 2 <= 1


def comber(x: float, high: float, curl: float, back: float = 1.0) -> tuple[np.ndarray, list[Point]]:
    """A wave that runs to the left with its foot at x. `curl` 0 stands, 1 has its lip far over. Also its crest."""
    top = GROUND - high
    tip = (x - 6 - 52 * curl, top + high * (0.10 + 0.42 * curl * curl))
    rise = bezier((x + 96 * back, GROUND + 4), (x + 74 * back, GROUND - high * 0.30), (x + 52 * back, top + 2), (x + 20, top), 20)
    lip = bezier((x + 20, top), (x + 2 - 10 * curl, top - 1), (tip[0] + 10 * curl, top + high * 0.06), tip, 16)
    inside = bezier(tip, (x - 2 - 14 * curl, top + high * 0.26), (x + 34, top + high * 0.40), (x + 20, GROUND - high * 0.24), 18)
    foot = bezier((x + 20, GROUND - high * 0.24), (x + 12, GROUND - 4), (x - 6, GROUND), (x - 26, GROUND + 4), 10)
    return pixel.poly(W, H, rise + lip[1:] + inside[1:] + foot[1:]), rise[12:] + lip[1:]


def foam(img: np.ndarray, spots: list[tuple[float, float, float]]) -> None:
    """White lumps with a blue underside, painted as one cloud."""
    whole = np.zeros((H, W), bool)
    for x, y, r in spots:
        whole |= big_disc(x, y, r, r * 0.86)
    ramp = FX["water"]
    pixel.paint(img, pixel.grow(whole) & ~whole, ramp[1])
    pixel.paint(img, whole, ramp[4])
    pixel.paint(img, whole & ~pixel.shift(whole, 0, -2) | whole & ~pixel.shift(whole, -1, -1), ramp[3])


def spray(img: np.ndarray, count: int, seed: int, x0: int, x1: int, y0: int, y1: int, largest: int = 4) -> None:
    rng = np.random.default_rng(seed)
    for _ in range(count):
        drop(img, int(rng.integers(x0, x1)), int(rng.integers(y0, y1)), int(rng.integers(1, largest + 1)))


def water_wall(img: np.ndarray, x: float, high: float, curl: float, seed: int, swimmers: tuple = (), back: float = 1.0) -> None:
    mask, crest = comber(x, high, curl, back)
    ramp = FX["water"]
    yy = np.arange(H)[:, None]
    pixel.paint(img, pixel.grow(mask) & ~mask, ramp[0])
    pixel.paint(img, mask, ramp[2])
    deep = mask & (yy > GROUND - high * 0.34)
    pixel.paint(img, deep, ramp[1])
    xx = np.arange(W)[None, :]
    pixel.paint(img, mask & (np.abs(yy - (GROUND - high * 0.34)) < 2) & ((xx + yy) % 2 == 0), ramp[1])
    # Lines of water that climb the back and bend over with the lip.
    for k in range(6):
        t = 0.12 + k * 0.15
        a = (x + 88 * back - 60 * t * back, GROUND - 4 - high * 0.12 * k * t)
        b = (x + 26 - 8 * t, GROUND - high * (0.95 - 0.09 * k))
        c = (x + 8 - (34 - k * 5) * curl, GROUND - high * (0.90 - 0.10 * k) + 6 * curl)
        line = bezier(a, (a[0] - 22 * back, a[1] - high * 0.34), (b[0] + 24, b[1]), b, 16) + bezier(b, (b[0] - 8, b[1] - 1), (c[0] + 8, c[1] - 6), c, 8)[1:]
        band = FIELD.limb_mask(line, [1 + 3.2 * swell(i / (len(line) - 1), 0.7) for i in range(len(line))])
        pixel.paint(img, band & mask, ramp[3])
        if k % 2 == 0:
            pixel.paint(img, shrink(band) & mask, ramp[4])
    for rows, dx, dy, flip in swimmers:  # who lives in it
        shape = stamp(rows, x + dx, GROUND - high * dy, 0, flip, W, H) & shrink(mask)
        pixel.paint(img, pixel.grow(shape) & mask & ~shape, ramp[0])
        pixel.paint(img, shape, ramp[4])
        pixel.paint(img, shape & ~pixel.shift(shape, 0, -1), ramp[3])
    rng = np.random.default_rng(seed)
    lumps = [(px + rng.uniform(-2, 2), py + rng.uniform(-3, 2), rng.uniform(2.4, 5.4)) for px, py in crest[::2]]
    tip = crest[-1]
    lumps += [(tip[0] + rng.uniform(-6, 9), tip[1] + rng.uniform(-3, 7), rng.uniform(2.4, 4.6)) for _ in range(int(3 + curl * 7))]
    at = x - 26  # and along its foot
    while at < x + 98 * back:
        lumps.append((at, GROUND + 2 + rng.uniform(-1.4, 1.4), rng.uniform(1.8, 4.2)))
        at += rng.uniform(4, 9)
    foam(img, lumps)


def puddle(img: np.ndarray, x: float, y: float, rx: float, wide: float, heart: int = 1, broken: float = 0) -> None:
    ry = rx * 0.2
    outer, inner = big_disc(x, y, rx, ry), big_disc(x, y, max(rx - wide * 1.6, 0.5), max(ry - wide * 0.7, 0.3))
    mask = outer & ~inner
    if broken:
        mask &= (np.arange(W)[None, :] // 9 % 3) < 3 * broken
    light(img, mask, "water", rim=not broken, heart=heart)


def living_current() -> list[np.ndarray]:
    """She asks the current, and it comes: water draws together, stands up with fish in it, and goes over them all."""
    out = []
    # 0: it draws breath. Everything on the ground runs to the right.
    img = field()
    for y, x0, x1, w in ((150, 176, 262, 4), (158, 214, 306, 6), (166, 190, 296, 5), (172, 240, 322, 6), (144, 246, 300, 3)):
        path = [(x0 + (x1 - x0) * t, y + steady.sin(t * 6 + y) * 1.6) for t in along(0, 1, 30)]
        light(img, FIELD.limb_mask(path, [0.8 + w * swell(t, 0.8) for t in along(0, 1, 30)]), "water", heart=1)
    hill = pixel.poly(W, H, [(280, GROUND + 4)] + bezier((288, GROUND), (296, GROUND - 30), (318, GROUND - 38), (344, GROUND), 20) + [(354, GROUND + 4)])
    pixel.paint(img, pixel.grow(hill) & ~hill, FX["water"][0])
    pixel.paint(img, hill, FX["water"][2])
    pixel.paint(img, hill & (np.arange(H)[:, None] > GROUND - 9), FX["water"][1])
    for k in range(3):
        line = bezier((344 - k * 9, GROUND), (334 - k * 9, GROUND - 16), (322 - k * 6, GROUND - 27 + k * 5), (306 - k * 4, GROUND - 22 + k * 7), 14)
        pixel.paint(img, FIELD.limb_mask(line, [1 + 1.8 * swell(t, 0.7) for t in along(0, 1, 14)]) & hill, FX["water"][3])
    foam(img, [(300, 152, 3.4), (307, 146, 4), (315, 145, 3.2), (293, 160, 3), (282, 173, 3), (290, 174, 3.6), (302, 174, 2.6), (315, 175, 3.4), (330, 174, 2.6), (344, 174, 3.4), (353, 174, 2.2)])
    spray(img, 6, 21, 288, 330, 122, 146, 3)
    out.append(img)
    # 1: it stands up between the two sides.
    img = field()
    puddle(img, 270, 166, 60, 3)
    water_wall(img, 280, 84, 0.12, 3, ((SMALL_FISH, 44, 0.42, True), (SMALL_FISH, 54, 0.30, True)), 0.66)
    spray(img, 9, 22, 246, 300, 66, 112, 4)
    out.append(img)
    # 2: the crest goes over.
    img = field()
    puddle(img, 214, 166, 66, 3)
    water_wall(img, 228, 108, 0.62, 5, ((RAY_FISH, 37, 0.62, False), (FISH, 38, 0.24, True), (SMALL_FISH, 66, 0.19, True), (SMALL_FISH, 60, 0.36, True)))
    spray(img, 14, 23, 150, 232, 52, 110, 4)
    out.append(img)
    # 3: down it comes, on every one of them.
    img = field()
    water_wall(img, 200, 84, 0.95, 7, ((FISH, 44, 0.24, True), (SMALL_FISH, 72, 0.16, True)), 1.15)
    rng = np.random.default_rng(31)
    lumps = []
    crown = ((-174, 66), (-162, 44), (-151, 82), (-139, 56), (-128, 98), (-116, 66), (-105, 94), (-93, 58), (-81, 86), (-68, 50), (-56, 62))
    for turn, long in crown:  # spray flies up all round
        c, n = steady.cos(math.radians(turn)), steady.sin(math.radians(turn))
        for t in along(0.2, 1, int(long / 6)):
            lumps.append((180 + c * long * t * 1.15 + rng.uniform(-1.6, 1.6), 172 + n * long * t + t * t * 9 + rng.uniform(-1.6, 1.6), 5.4 * (1.15 - 0.85 * t)))
        lumps.append((180 + c * long * 1.36, 180 + n * long * 1.12, 1.7))
    lumps += [(float(rng.uniform(106, 240)), float(rng.uniform(160, 176)), float(rng.uniform(4, 8))) for _ in range(22)]
    foam(img, lumps)
    spray(img, 26, 24, 92, 256, 60, 140, 4)
    out.append(img)
    # 4: it runs on, ankle deep, and takes its foam along.
    img = field()
    sheet = big_disc(212, 160, 94, 15) & ~(big_disc(150, 152, 9, 2.4) | big_disc(238, 166, 11, 2.6) | big_disc(206, 151, 8, 2))
    pixel.paint(img, pixel.grow(sheet) & ~sheet, FX["water"][1])
    pixel.paint(img, sheet, FX["water"][2])
    for y, x0, x1, w in ((150, 134, 262, 3), (156, 106, 236, 4), (163, 112, 288, 5), (170, 140, 260, 3)):
        path = [(x0 + (x1 - x0) * t, y + steady.sin(t * 9 + y) * 1.6) for t in along(0, 1, 44)]
        band = FIELD.limb_mask(path, [1 + w * swell(t, 0.25) for t in along(0, 1, 44)]) & sheet
        pixel.paint(img, band, FX["water"][3])
        pixel.paint(img, shrink(band), FX["water"][4])
    rng = np.random.default_rng(33)
    foam(img, [(120 + (1 - abs(k - 5) / 5) * -6 + rng.uniform(-2, 8), 149 + k * 2.2, rng.uniform(3, 5.6)) for k in range(11)] +
         [(float(rng.uniform(112, 280)), 174 - rng.uniform(0, 3), float(rng.uniform(1.6, 3.4))) for _ in range(12)])
    fish = stamp(FISH, 222, 132, 0, True, W, H)
    light(img, fish, "water", heart=1)
    for x, y0 in ((214, 142), (221, 144), (229, 141)):
        light(img, FIELD.limb_mask([(x, y0), (x + 1, y0 + 9)], [1.4, 3]), "water", heart=1)
    spray(img, 16, 25, 100, 292, 108, 146, 3)
    out.append(img)
    # 5: and leaves rings, and somebody small who jumps after it.
    img = field()
    for x, y, r in ((150, 164, 24), (206, 152, 18), (258, 166, 26), (120, 152, 12)):
        puddle(img, x, y, r, 2, 0, 0.7)
    spray(img, 9, 26, 116, 288, 136, 160, 2)
    light(img, stamp(SMALL_FISH, 148, 146, 0, True, W, H), "water", heart=0)
    return out + [img]


# Champ ---------------------------------------------------------------------------------------------


INK = dogs.ink("brindle", "teal", "canvas", "cyan", True) | {"Y": "#e08a2e", "W": "#fffaf0"}


def ghost(img: np.ndarray, x: float, y: float, flip: bool = False, faint: bool = False) -> None:
    """Champ at full stretch as the eye keeps him: drawn in wind, except for his scarf. Feet on (x, y)."""
    p = dogs.CHAMP
    fnear, ffar, hnear, hfar = p.paws
    leap = dogs.moved(p, -1, -0.6, eyes="fierce", mouth="calm", chest=(10, 15), rump=(22.5, 15), paws=((7, 21), (3.5, 23), (28, 25), (30, 23)),
                      tail=((26, 14), (28.6, 12), (30, 10), (30.4, 7)), fur={"scarf": 4, "pack": False})
    art = dogs.draw(leap, "champ", INK)
    if flip:
        art = pixel.flip(art)
    whole = pixel.new(S, S)
    pixel.over(whole, art, round(x) - 16, round(y) - 31)
    solid = whole[..., 3] > 0
    teal = np.zeros((S, S), bool)
    for shade in RAMPS["teal"]:
        teal |= (whole[..., :3] == pixel.rgb(shade)).all(axis=2) & solid
    teal &= ROWS < y - 9  # the scarf, not the badges on his legs
    if faint:
        edge = solid & ~shrink(solid)
        flat(img, edge & ((ROWS + COLS) % 3 > 0), FX["wind"][2])
        return
    flat(img, pixel.grow(solid) & ~solid, FX["wind"][1])
    glow = whole[..., 0] * 0.3 + whole[..., 1] * 0.59 + whole[..., 2] * 0.11
    for floor, shade in zip((0, 46, 84, 128, 190), FX["wind"]):
        flat(img, solid & (glow >= floor), shade)
    flat(img, teal, RAMPS["teal"][2])
    flat(img, teal & ~pixel.shift(teal, 0, 1), RAMPS["teal"][3])


def trail(img: np.ndarray, a: Point, b: Point, wide: float, thin: bool = False) -> None:
    """Where he ran: a white band between the two cyan lines of his cuffs."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    ox, oy = -dy / n * (wide * 0.5 + 2.4), dx / n * (wide * 0.5 + 2.4)
    light(img, streak(a, b, wide, 0.8), "hit", heart=1 if thin else 2)
    for s in (-1, 1):
        light(img, streak((a[0] + ox * s, a[1] + oy * s), (b[0] - dx * 0.18 + ox * s, b[1] - dy * 0.18 + oy * s), 2.2, 0.7), "wind", rim=not thin, heart=0 if thin else 1)


def double_dash() -> list[np.ndarray]:
    """There, and before anybody has turned round, back again."""
    out = []
    img = frame()
    trail(img, (74, 40), (50, 43), 7)
    puff(img, 57, FEET, 4)
    puff(img, 48, FEET + 1, 2.6)
    out.append(img)
    img = frame()  # low, from the right
    trail(img, (70, 38), (22, 46), 9)
    light(img, burst(36, 42, 17, 7, 8, 10, 1, 0.35), "hit")
    ghost(img, 15, FEET + 1)
    puff(img, 56, FEET - 1, 4.4)
    puff(img, 44, FEET + 1, 3)
    out.append(img)
    img = frame()  # he turns on the spot, in a spray of dust
    for x0, y in ((66, 38), (60, 44), (66, 49)):
        light(img, streak((x0, y), (26, y + 1), 2.6, 0.6), "wind", rim=False, heart=1)
    light(img, arc(8, 44, 14, 11, 150, -40, 5, 0.6), "wind")
    ghost(img, 10, FEET + 1, True, True)
    puff(img, 6, FEET - 1, 5)
    puff(img, 18, FEET + 1, 3.6)
    puff(img, 55, FEET - 6, 3)
    out.append(img)
    img = frame()  # and back, high, the other way
    trail(img, (-6, 50), (44, 25), 9)
    light(img, burst(28, 32, 24, 9, 9, 25, 1, 0.35), "hit")
    ghost(img, 48, 34, True)
    puff(img, 5, FEET - 3, 4.4)
    puff(img, 17, FEET, 3)
    out.append(img)
    img = frame()  # what the eye keeps: two strokes that cross
    trail(img, (62, 38), (2, 48), 4.6, True)
    trail(img, (0, 52), (62, 14), 4.6, True)
    light(img, spokes(31, 36, 14, 25, 8, 22, 4, every=0.35), "hit", heart=1)
    puff(img, 5, FEET - 7, 3)
    leaf(img, 48, 48, 0)
    leaf(img, 16, 20, 1)
    out.append(img)
    img = frame()
    for a, b in (((54, 39), (34, 43)), ((26, 44), (8, 47)), ((8, 47), (24, 37)), ((36, 30), (58, 17))):
        light(img, streak(a, b, 2, 0.5), "wind", rim=False, heart=0)
    leaf(img, 51, 52, 1)
    leaf(img, 12, 27, 2)
    crumbs(img, [(5, 46), (20, 57), (57, 50)])
    out.append(img)
    img = frame()
    for x, y in ((8, 46), (57, 18), (33, 37)):
        mote(img, x, y, 0, "wind")
    leaf(img, 10, 35, 0)
    return out + [img]


# Sophie --------------------------------------------------------------------------------------------


def pillar(img: np.ndarray, x: float, hop: float, wide: int) -> None:
    """A piece of the ground that stands `hop` pixels above the rest, with its broken side to the front."""
    ramp = RAMPS["rock"]
    left, right, top, low = round(x - wide / 2), round(x + wide / 2), round(FEET + 3 - hop), FEET + 7
    layer = pixel.new(S, S)
    side = np.zeros((S, S), bool)
    side[max(top, 0):low, max(left, 0):right] = True
    flat(layer, side, ramp[1])
    flat(layer, side & (COLS >= right - 3), palette.mix(ramp[1], ramp[0], 0.5))
    flat(layer, side & (COLS == left), ramp[2])
    for k, y in enumerate(range(top + 5, low, 6)):  # joints of the rock
        flat(layer, side & (ROWS == y) & (COLS > left + k % 2 * 4) & (COLS < right - 2 - (k + 1) % 2 * 3), ramp[0])
        flat(layer, side & (ROWS == y + 1) & (COLS > left + k % 2 * 4) & (COLS < right - 5), ramp[2])
    lid = pixel.poly(S, S, [(left, top + 0.6), (left + 3, top - 3), (right + 2, top - 3), (right, top + 0.6)])
    flat(layer, lid, ramp[3])
    flat(layer, lid & ~pixel.shift(lid, 0, 1), ramp[4])
    lay(img, [layer])


def ground_shaker() -> list[np.ndarray]:
    """She stamps once, over there. Here the ground learns of it, and jumps, piece after piece."""
    out = []
    spots = (58, 45, 32, 19, 6)  # from her side to the far one
    hops = ((0, 0, 0, 0, 0), (13, 5, 0, 0, 0), (9, 20, 9, 0, 0), (3, 11, 25, 12, 4), (0, 3, 12, 21, 13), (0, 0, 3, 9, 13), (0, 0, 0, 0, 4))
    for i in range(8):
        img = frame()
        if i == 0:  # a tremble comes in from the right
            for k, (x, y) in enumerate(((62, 57), (52, 58), (44, 57))):
                flat(img, RIG.stroke((x, y), (x - 6, y + (-2 if k % 2 else 2))), FX["dust"][0])
                flat(img, RIG.stroke((x, y - 1), (x - 6, y - 1 + (-2 if k % 2 else 2))), FX["light"][3])
            light(img, streak((66, 52), (50, 54), 3.4, 0.7), "light", heart=1)
            for x, y, k in ((58, 47, 2), (49, 50, 1)):
                stone(img, x, y, k)
        elif i < 7:
            best = max(range(5), key=lambda k: hops[i][k])
            if i in (2, 3, 4):  # the blow comes from below
                light(img, burst(spots[best], FEET - hops[i][best] - 4, 21 if i == 3 else 15, 8, 10, -90, 1, 0.35) & (ROWS < FEET - hops[i][best] + 2), "hit")
            for k in range(5):
                if hops[i][k]:
                    pillar(img, spots[k], hops[i][k], 13)
            for k in range(5):
                h = hops[i][k]
                if h > 6:
                    stone(img, spots[k] - 4 + k % 2 * 7, max(FEET - h * 1.9 - 4, 3), k)
                if h and (k == 0 or not hops[i][k - 1]) or h and (k == 4 or not hops[i][k + 1]):
                    puff(img, spots[k] + (7 if k == 0 or not hops[i][k - 1] else -6), FEET + 1, 3.6)
            if i >= 3:
                for k in range(i - 2):  # dust where it has come down again
                    if not hops[i][k]:
                        puff(img, spots[k], FEET - 2 * (i - 3 - k), 4.4 - (i - 3 - k))
        if i >= 6:  # her signature
            paw = disc(C, FEET + 1, 6, 2.6)
            for dx, dy in ((-7, -2), (-2.6, -4), (2.6, -4), (7, -2)):
                paw |= disc(C + dx, FEET + dy, 2.2, 1.5)
            if i == 6:
                light(img, paw, "light", heart=0)
            else:
                flat(img, paw & ~shrink(paw) & ((ROWS + COLS) % 2 == 0), FX["light"][2])
                crumbs(img, [(9, 57), (51, 56), (58, 58)])
        out.append(img)
    return out


# Caelen --------------------------------------------------------------------------------------------


def flags(r0: float, r1: float, count: int, turn: float, keep: float = 0.82) -> np.ndarray:
    """A round of paving stones that lie flat on the ground, seen at a slant."""
    yy, xx = np.mgrid[0:S, 0:S]
    x, y = xx + 0.5 - C, (yy + 0.5 - FEET) / 0.29
    far = steady.hypot(x, y)
    return (far <= r1) & (far >= r0) & ((steady.arctan2(y, x) / (2 * np.pi) * count + turn) % 1 < keep)


def steady_ground() -> list[np.ndarray]:
    """A ring of light comes down, not hard. Where it rests, stone after stone of light lies flat and holds."""
    out = []
    for i in range(8):
        img = frame()
        high, r = ((21, 20), (10, 25), (0, 28), (0, 28), (0, 28), (0, 28), (0, 29), (0, 30))[i]
        y = FEET - high
        laid = (0, 0, 3, 8, 8, 8, 8, 0)[i]
        if i < 2:  # its shadow of light waits below
            flat(img, flags(r - 6, r - 3, 12, 0, 0.5), FX["light"][2])
        if laid:
            flat(img, flags(0, 6.6, 1, 0, 1), FX["light"][3] if i < 6 else FX["light"][2])
            if i in (3, 4):
                flat(img, flags(0, 3.4, 1, 0, 1), FX["light"][4])
            for k in range(8):
                a = (k + 0.5) * 45
                if k * 3 % 8 < laid:
                    yy, xx = np.mgrid[0:S, 0:S]
                    ax, ay = xx + 0.5 - C, (yy + 0.5 - FEET) / 0.29
                    near = (steady.arctan2(ay, ax) * 180 / np.pi - a + 540) % 360 - 180
                    piece = flags(10.4, 21.4, 1, 0, 1) & (np.abs(near) < 18)
                    if i < 6:
                        flat(img, piece, FX["light"][3])
                        flat(img, piece & ~pixel.shift(piece, 0, -1), FX["light"][2])
                    else:
                        flat(img, piece & ((ROWS + COLS) % 2 == 0), FX["light"][2])
        if i < 6:
            edge = ring(C, y, r, r * 0.29, (2, 2.4, 3.4, 3, 3, 2)[i])
            if i < 2:  # while it falls, its far side passes behind them
                light(img, edge & (ROWS < y), "light", rim=False, heart=0)
                light(img, edge & (ROWS >= y), "light", heart=1)
            else:
                light(img, edge, "light", heart=2 if i < 5 else 1)
        else:
            light(img, ring(C, y, r, r * 0.29, 1.3, 7, 0.7 if i == 6 else 0.28, 0.2), "light", rim=False, heart=0)
        if i == 2:  # it rests
            for s in (-1, 1):
                for k in range(3):
                    x0, y0 = C + s * (30 - k * 7), FEET + 1 + k * 3
                    flat(img, RIG.stroke((x0, y0), (x0 + s * 2, y0 + 1 if k else y0)), FX["light"][4])
        if i in (3, 4, 5):  # a few calm lights go up at the rim, and stop
            for k, (x, dy) in enumerate(((6, 0), (17, 6), (47, 6), (58, 0))):
                mote(img, x, FEET + dy - (5, 9, 11)[i - 3] - k % 2 * 2, 1 if i < 5 else 0, "light")
        if i == 7:
            for x, y in ((11, 54), (52, 53), (32, 62)):
                mote(img, x, y, 0, "light")
        out.append(img)
    return out


# Tessa ---------------------------------------------------------------------------------------------


def ribbon_call_star_sprite() -> list[np.ndarray]:
    """A wish with wings. It flies once around somebody and brushes off whatever was sticking to them."""
    out = []
    # In from the upper right, down that side, past the knees, up the other side, behind the head and there.
    way = bezier((68, 0), (54, 2), (57, 30), (52, 38), 16) + bezier((52, 38), (44, 52), (18, 52), (11, 40), 16)[1:] \
        + bezier((11, 40), (5, 28), (4, 12), (12, 4), 16)[1:] + bezier((12, 4), (22, -4), (46, -3), (53, 14), 16)[1:]
    ends, tails = (6, 15, 30, 44, 60, 60, 60, 0), (0, 0, 3, 16, 32, 46, 60, 60)
    stuck = ((22, 26), (43, 30), (25, 40), (40, 44), (45, 18))
    for i in range(8):
        img = frame()
        path = way[tails[i]:ends[i] + 1]
        if len(path) > 3:
            silk(img, path, 5 if i < 5 else 3, 2 + i * 0.4, i * 0.5)
        for k, (x, y) in enumerate(stuck):  # what was sticking to them comes off in chips
            age = i - 1 - k * 0.5
            if 0 <= age < 4:
                x, y = x + (1 if x > C else -1) * age * 4, y + age * age * 1.7
                size, turn = 3.4 - age * 0.6, k * 40 + i * 30
                chip = pixel.poly(S, S, [(x + steady.cos(math.radians(turn + a)) * size * q, y + steady.sin(math.radians(turn + a)) * size * q) for a, q in ((0, 1.2), (100, 0.7), (170, 1), (260, 0.8))])
                light(img, chip, "dream" if k % 2 else "static", heart=1 if age < 2 else 0)
        if i in (4, 5, 6):  # clean light runs down to the feet
            y = (33, 45, 55)[i - 4]
            light(img, ring(C, y, 21, 5.6, 2.2, 0 if i < 6 else 8, 1 if i < 6 else 0.6) & (ROWS > y - 1), "ribbon" if i % 2 else "lilac", heart=1 if i < 6 else 0)
        if i < 7:
            x, y = way[ends[i]]
            x, y = min(max(x, 10), 53), y + 8
            if i == 5:  # there: all is well
                light(img, spokes(x, y - 6, 11, 18, 10, 18, 4, every=0.35), "ribbon", heart=2)
            critters.draw(img, "star", "up" if i % 2 else "down", x, max(18, (y, y - 3, y - 6)[max(i - 4, 0)]))
        spots = {3: [(16, 34, 1), (52, 44, 1)], 4: [(10, 22, 1), (56, 38, 2), (20, 50, 1)], 5: [(9, 34, 2), (55, 48, 2), (14, 50, 1), (12, 14, 1)],
                 6: [(8, 46, 1), (56, 50, 1), (14, 28, 1), (50, 32, 1)], 7: [(53, 9, 2), (12, 54, 0), (52, 56, 0), (44, 15, 0), (61, 14, 0)]}.get(i, [])
        sparkle(img, spots)
        out.append(img)
    return out


# Corin ---------------------------------------------------------------------------------------------


def shade(img: np.ndarray, x: float, y: float, keep: float = 1.0) -> None:
    """Corin as a line of wind, already ahead."""
    body = runner(x, y)
    line = body & ~shrink(body)
    if keep < 1:
        line &= (ROWS + COLS) % 8 < 8 * keep
    else:
        flat(img, pixel.grow(body) & ~body, FX["wind"][1])
    flat(img, line, FX["wind"][3])


def heel(img: np.ndarray, x: float, y: float, step: int) -> None:
    """The air behind a heel that has just left the ground."""
    light(img, arc(x, y - 6, 8 + step, 7, 100, 10, 3.6 - step * 0.5, 0.6), "wind", heart=1)


def keep_up() -> list[np.ndarray]:
    """He is past before he has said it. The wind behind him has a hook in it, and it takes a friend along."""
    out = []
    for i in range(8):
        img = frame()
        if i in (0, 1):  # low, under the feet, from behind
            gust(img, 70, (44, 20)[i], FEET - 3, (4, 6)[i], (4, 7)[i], True, 1.4)
            if i:
                gust(img, 70, 36, FEET - 13, 3.4, 4, True, 1.4)
            puff(img, (54, 40)[i], FEET + 1, 3)
        if 2 <= i <= 5:  # there he is, in front
            x = (12, 10, 7, 3)[i - 2]
            shade(img, x, 33, (1, 1, 0.75, 0.4)[i - 2])
            if i < 5:
                thread(img, [(x + 3 + t * 15, 33 + steady.sin(t * 5 + i * 1.6) * 2.4 - t * 3) for t in along(0, 1, 12)], 2)
        if 2 <= i <= 4:  # a hook of wind reaches back, closes around their hip, and pulls
            pull = (0, 3, 8)[i - 2]
            path = bezier((15 - pull, 38), (24 - pull, 46), (34 - pull, 49), (44 - pull, 47), 16) + bezier((44 - pull, 47), (54 - pull, 45), (55 - pull, 35), (47 - pull, 35), 12)[1:]
            light(img, ribbon(path, [1.6 + (4.4 if i < 4 else 3) * swell(k / (len(path) - 1), 0.62) for k in range(len(path))]), "wind")
        if 3 <= i <= 6:  # everything streams backward
            for k, (y, long) in enumerate(((16, 14), (26, 20), (44, 16), (52, 18), (8, 10))):
                x = 66 - (i - 3) * 2 - k * 3 % 7
                if (k + i) % 4:
                    light(img, streak((x, y), (x - long, y), 2.4 if i < 6 else 1.4, 0.75), "wind", rim=i < 5, heart=1 if i < 5 else 0)
            leaf(img, 50 + (i - 3) * 4, 34 + (i % 2) * 3, i)
        if 3 <= i <= 5:
            heel(img, 30 - (i - 3), FEET + 1, i - 3)
            heel(img, 43 - (i - 3), FEET + 4, i - 3)
        if i in (5, 6):
            for k in range(3):  # come on, come on
                x = 25 - k * 8 - (i - 5) * 4
                mark = ribbon([(x + 4, FEET - 8), (x, FEET - 4), (x + 4, FEET)], [2, 3, 2])
                light(img, mark, "wind", rim=i == 5, heart=1 if i == 5 else 0)
        if i == 7:
            for x0, x1, y in ((48, 56, 30), (12, 18, 52)):
                flat(img, RIG.stroke((x0, y), (x1, y)), FX["wind"][2])
            leaf(img, 60, 30, 1)
        out.append(img)
    return out


# Kate ----------------------------------------------------------------------------------------------


SHARD = """
.......y..
......yz..
.....ygzb.
....yggzbb
...yyggzbb
..yygggzbb
.yyyggzzbo
.yyyggzbbo
.yyggzzbo.
.yyggzbbo.
.yggzzbo..
.yggzbbo..
.ggzzbo...
..gzbo....
...bo.....
"""
SHARD_INK = dict(zip("yzbog", (FX["memory"][3], FX["memory"][3], FX["memory"][2], FX["memory"][1], FX["memory"][4])))


def shard(img: np.ndarray, x: float, y: float) -> None:
    """The crystal in her fist."""
    picture(img, SHARD, SHARD_INK, x, y)


def swirl(img: np.ndarray, x: float, y: float, r: float, turn: float, rounds: float = 1.3, wide: float = 5, squash: float = 1.0, heart: int = 1) -> None:
    """The gold-orange light that turns around everything Kate does."""
    path, n = [], 44
    for t in along(0, 1, n):
        a = math.radians(turn) + t * rounds * 2 * math.pi
        q = r * (1 - t * 0.86)
        path.append((x + steady.cos(a) * q, y + steady.sin(a) * q * squash))
    light(img, ribbon(path, [1 + wide * swell(t, 0.3) for t in along(0, 1, n)]), "memory", heart=heart)


def shell(img: np.ndarray, x: float, y: float, r: float, turn: float, rim: bool = True) -> None:
    """A curled fossil, drawn in fire: something the amber remembers."""
    path, n = [], 60
    for t in along(0, 1, n):
        a = math.radians(turn) + t * 2.3 * 2 * math.pi
        q = r * (1 - t) ** 1.25 + 0.6
        path.append((x + steady.cos(a) * q, y + steady.sin(a) * q))
    mask = ribbon(path, [1.4 + r * 0.24 * (1 - t) for t in along(0, 1, n)])
    light(img, mask, "memory", rim=rim, heart=2 if rim else 0)
    if rim:  # its ribs
        for t in along(0.02, 0.6, 15):
            a = math.radians(turn) + t * 2.3 * 2 * math.pi
            q, w = r * (1 - t) ** 1.25 + 0.6, r * 0.12 * (1 - t) + 0.2
            c, n = steady.cos(a), steady.sin(a)
            flat(img, RIG.stroke((x + c * (q - w), y + n * (q - w)), (x + c * (q + w * 0.8), y + n * (q + w * 0.8))) & mask, FX["memory"][2])


def tongues(cx: float, cy: float, near: float, far: float, count: int, turn: float) -> np.ndarray:
    """Flames that all bend the same way."""
    mask = np.zeros((S, S), bool)
    for k in range(count):
        a = math.radians(turn + 360 * k / count)
        long = far if k % 2 else near + (far - near) * 0.62
        path = [(cx + steady.cos(a + b) * q, cy + steady.sin(a + b) * q) for b, q in ((0, near), (0.16, (near + long) / 2), (0.46, long))]
        mask |= ribbon(path, [6, 4.4, 1])
    return mask


def amber_spark() -> list[np.ndarray]:
    """A little warmth that has been waiting in there for a very long time."""
    out = []
    for i in range(8):
        img = frame()
        if i < 3:
            if i:
                light(img, spokes(53, 13, 10, 15, 8, 22, 3, every=0.3), "memory", heart=1)
            shard(img, 53, 13)
            if i == 0:
                swirl(img, 53, 13, 15, 200, 0.5, 3, heart=0)
                mote(img, 47, 8, 1, "memory")
        if i == 1:
            light(img, burst(41, 20, 6, 2.4, 4, 0), "memory", heart=2)
        if i == 2:  # it cannot go straight
            for a, c, w in (((49, 16), (38, 19), 3), ((44, 14), (39, 27), 3.4), ((45, 25), (28, 34), 5)):
                light(img, streak(a, c, w, 0.6), "memory", heart=2)
            light(img, burst(30, 34, 12, 5, 6, 15), "memory")
        if i == 3:
            light(img, tongues(C, 34, 11, 27, 10, 0), "light", heart=2)
            light(img, disc(C, 34, 13), "memory", heart=0)
            flat(img, disc(C, 34, 11), FX["memory"][3])
            flat(img, disc(C, 34, 8), FX["memory"][4])
        if i == 4:
            light(img, tongues(C, 34, 18, 30, 10, 26), "light", heart=1)
            shell(img, C, 34, 16, 40)
        if i == 5:
            light(img, tongues(C, 32, 24, 32, 10, 48), "light", rim=False, heart=0)
            shell(img, C, 32, 18, 80)
        if i == 6:
            shell(img, C, 29, 19, 116, False)
        if i >= 3:
            for k, (x, y) in enumerate(((10, 40), (20, 52), (47, 50), (56, 36), (15, 24), (50, 20), (33, 12))):
                age = i - 3
                if (k + age) % 3 < 3 - age * 0.6:
                    mote(img, x + (x - C) * 0.08 * age, y - age * 4, max(2 - age // 2 - k % 2, 0), "memory")
        out.append(img)
    return out


CLAWED = """
x..x..x
xx.x.xx
.xxxxx.
..xxx..
..xx...
"""


def dino_call_raptor() -> list[np.ndarray]:
    """Gold light turns, and something with feathers runs out of it that has not run for a very long time."""
    out = []
    gate = 53
    for i in range(7):
        img = frame()
        if i == 0:
            swirl(img, 49, 34, 15, 200, 1.4, 4.4, 1.2)
        if i in (1, 2, 3):  # the way out of the amber: a tall round of light
            rx, ry = ((8, 25), (6, 22), (3, 14))[i - 1]
            door = disc(gate, 34, rx, ry)
            light(img, door, "memory", heart=0)
            for q, shade in ((0.72, 3), (0.42, 4)):
                flat(img, disc(gate, 34, rx * q, ry * q), FX["memory"][shade])
        if i == 2:
            light(img, burst(24, 38, 21, 8, 9, 0, 1, 0.35), "hit")
        if i in (3, 4):  # its light stays behind it
            for y, long, head in ((26, 26, 24), (34, 34, 18), (43, 24, 28)):
                light(img, streak((head + long, y), (head, y + 1), 4 if i == 3 else 2, 0.3), "memory", rim=i == 3, heart=1 if i == 3 else 0)
        if i in (1, 2, 3):
            x, y, step, reach, turn = ((49, 55, 0.15, 0, 0), (32, 50, 0.0, 1, 6), (29, 41, 0.0, 1, -6))[i - 1]
            whole = frame()
            raptor(whole, x, y, 0.92, step, turn, reach)
            if i < 3:  # what has not come out yet cannot be seen
                whole[np.broadcast_to(COLS > gate + 1, (S, S))] = 0
            else:  # and what goes, goes from the tail
                whole[((ROWS + COLS) % 2 == 0) & (COLS > 32)] = 0
                whole[np.broadcast_to(COLS > 50, (S, S))] = 0
            pixel.over(img, whole)
        if i in (3, 4, 5):  # three claws
            for k in range(3):
                claw = arc(50 + k * 9, 20, 38, 38, 172, 112, (6, 5, 2)[i - 3], 0.55)
                if i == 5:
                    claw &= (ROWS // 3) % 2 == 0
                light(img, claw, "memory" if i > 3 else "hit", rim=i < 5, heart=(2, 1, 0)[i - 3])
        if i >= 2:  # and three-toed prints, already fading
            for k, x in enumerate((50, 39, 28, 17)):
                if k < i - 1 and not (i == 6 and k < 2):
                    mask = stamp(CLAWED, x, FEET + (k % 2) * 4, 1)
                    if i > 4:
                        mask &= (ROWS + COLS) % 2 == 0
                    flat(img, mask, FX["memory"][3 if i < 5 else 2])
        for k, (x, y) in enumerate(((40, 14), (22, 10), (50, 22), (10, 22), (58, 44))):
            if 3 <= i <= 5 + k % 2:
                mote(img, x - (i - 3) * 3, y + (i - 3) * 2, 1 if i < 5 else 0, "memory")
        out.append(img)
    return out


def big_swirl(img: np.ndarray, x: float, y: float, r: float, turn: float, rounds: float, wide: float, squash: float = 1.0) -> None:
    path, n = [], 70
    for t in along(0, 1, n):
        a = math.radians(turn) + t * rounds * 2 * math.pi
        q = r * (1 - t * 0.88)
        path.append((x + steady.cos(a) * q, y + steady.sin(a) * q * squash))
    light(img, FIELD.limb_mask(path, [1.2 + wide * swell(t, 0.3) for t in along(0, 1, n)]), "memory")


def big_light(img: np.ndarray, x: float, y: float, near: float, far: float, count: int, turn: float, wide: float, half: bool = False) -> None:
    mask = np.zeros((H, W), bool)
    for k in range(count):
        a = math.radians(turn + 360 * k / count)
        q = near + (far - near) * (0.6 if k % 2 else 1)
        c, n = steady.cos(a), steady.sin(a)
        mask |= FIELD.limb_mask([(x + c * near, y + n * near), (x + c * (near + q) / 2, y + n * (near + q) / 2), (x + c * q, y + n * q)], [wide * 0.6, wide, 1])
    if half:
        mask &= np.arange(H)[:, None] < y
    light(img, mask, "memory")


def dino_call_triceratops() -> list[np.ndarray]:
    """She is so large that the friends stand under her as under a roof. Then the frill comes down before them like a gate."""
    out = []
    size, bx, foot = 1.8, 357, 175
    xx, yy = np.arange(W)[None, :], np.arange(H)[:, None]
    # How far down her side is solid. Below that she is only light, so that nobody's face is hidden.
    edge = np.where(xx < 378, 92, np.where(xx < 432, 108, 114))
    prints = [(x, foot - 4 + k % 2 * 6) for k, x in enumerate((470, 440, 410, 380, 350))]

    def trunk(img: np.ndarray, keep: float) -> None:
        """Her back and tail, which melt away toward the ground, and the front leg that carries the head."""
        whole = field()
        b = Beast(whole, bx, foot, size)
        b.near |= b.shape([(-24, -48), (-6, -55), (14, -57), (32, -50), (46, -40), (62, -36), (86, -44), (62, -28), (46, -20), (30, -16), (10, -13), (-10, -14), (-24, -24), (-28, -38)])
        b.stripes([((-4, -58), (1, -36)), ((9, -60), (13, -38)), ((21, -58), (24, -38)), ((33, -52), (35, -36)), ((44, -42), (44, -28)), ((55, -39), (54, -28)), ((66, -38), (65, -30))], 5)
        b.paint()
        solid = whole[..., 3] > 0
        show = yy < edge
        show |= (yy < edge + 7) & ((xx + yy) % 2 == 0) | (yy < edge + 15) & (xx % 4 == yy % 8 // 2) & (yy % 2 == 0)
        if keep < 1:
            show &= (xx * 3 + yy) % 7 < 7 * keep
        whole[~(solid & show)] = 0
        pixel.over(img, whole)
        if keep == 1:
            limb = field()
            b = Beast(limb, bx, foot, size)
            b.near |= b.limb([(-17, -30), (-19, -14), (-19, -5)], [15, 12, 11]) | b.shape([(-27, 0), (-26, -5), (-19, -8), (-13, -5), (-13, 0)], sharp=True)
            for k in range(3):
                b.lines |= b.line((-24 + k * 3, 0), (-24 + k * 3, -2))
            b.paint()
            pixel.over(img, limb)

    def head(img: np.ndarray, turn: float, glad: bool = False, low: bool = False) -> None:
        b = Beast(img, bx, foot, size)
        pivot = (-24, -29) if low else (-21, -37)
        horned_head(b, turn, glad, pivot)
        x, y = (round(v) for v in b.at((pivot[0] - 15, pivot[1] - 4), pivot, turn))
        if glad:
            for dx, dy in ((-3, 0), (-2, -1), (-1, -2), (0, -2), (1, -1), (2, 0)):
                pixel.rect(img, x + dx, y + dy, 1, 2, FX["memory"][0])
        else:
            pixel.rect(img, x - 2, y - 3, 5, 6, FX["memory"][0])
            pixel.rect(img, x - 1, y - 2, 2, 2, "#ffffff")

    def dome(r: float, wide: float, gaps: int = 0) -> np.ndarray:
        """The roof of light that the frill throws over them."""
        path = [(404 - steady.cos(a) * r, foot - steady.sin(a) * r * 0.98) for a in along(0.18, math.pi - 0.1, 70)]
        mask = FIELD.limb_mask(path, [1 + wide * swell(t, 0.25) for t in along(0, 1, 70)])
        return mask & (xx // 7 % 3 < 3 - gaps) if gaps else mask

    for i in range(6):
        img = field()
        if i == 0:
            big_swirl(img, 300, 112, 46, 160, 1.5, 8, 1.05)
            for x, y in prints[:3]:
                light(img, big_disc(x, y, 7, 2.4), "memory", rim=False, heart=1)
        if i == 1:
            trunk(img, 0.45)
            big_swirl(img, 306, 104, 62, 300, 0.8, 6, 1.0)
            head(img, 14)
        if i in (2, 3, 4):
            trunk(img, 1)
        if i == 2:  # up goes the head
            head(img, 22, True)
            for x, y in ((268, 66), (282, 40), (344, 34), (366, 52)):
                mote2(img, x, y, 2)
        if i == 3:  # and down: horns to the front, frill like a gate
            big_light(img, 276, foot, 14, 58, 11, 180, 7, True)
            head(img, -27, low=True)
            light(img, big_disc(290, foot + 1, 46, 7) & ~big_disc(290, foot + 1, 39, 4.6), "memory", heart=1)
        if i == 4:
            light(img, dome(130, 6), "memory")
            head(img, -25, low=True)
            light(img, big_disc(290, foot + 1, 58, 8) & ~big_disc(290, foot + 1, 53, 6), "memory", rim=False, heart=0)
            for x, y in ((290, 72), (306, 62), (324, 68), (334, 90), (254, 124)):
                mote2(img, x, y, 3)
        if i == 5:
            light(img, dome(132, 3, 1), "memory", rim=False, heart=1)
            trunk(img, 0.3)
            fading = field()
            head(fading, -25, low=True)
            fading[(xx * 3 + yy) % 7 > 1] = 0
            pixel.over(img, fading)
            for k in range(26):
                a, q = k * 2.4, 12 + (k * 17) % 52
                mote2(img, 300 + steady.cos(a) * q, 104 + steady.sin(a) * q, 1 + k % 3 // 2)
        out.append(img)
    return out


def mote2(img: np.ndarray, x: float, y: float, size: int) -> None:
    mote(img, x, y, size, "memory")


# For the map ---------------------------------------------------------------------------------------


PRINTS = ("""
.x.x.
x.x.x
.xxx.
.xxx.
""", """
x.x.x
.xxx.
..x..
""", """
.xx.
xxxx
xxxx
.xx.
....
.xx.
""", """
.x.x.
.x.x.
.xxx.
xxxxx
.xxx.
""", """
x...x
.x.x.
..x..
..x..
""")


WAVE = """
.....ff.......
.ff..ff..ff...
.fff.ff.fff...
..ff.ff.ff..ff
..fffffffff.ff
...gggggggfff.
...ggggggggff.
...gghhhggg...
...gghhhggg...
....ggggg.....
.....ccc......
.....cccc.....
"""
WAVE_INK = {"f": RAMPS["skin"][2], "g": RAMPS["leather"][2], "h": RAMPS["leather"][3], "c": RAMPS["cream"][2]}


def friend_to_everyone() -> list[np.ndarray]:
    """Hi there! A round warm light opens like a flower, everybody's footprints walk into it, and leaves fly up."""
    out = []
    order = around(8, 23, -90, 0.86, C, 34)
    for i in range(8):
        img = frame()
        if i == 0:
            light(img, rays(0, 8, 4, 0, 3), "memory", heart=1)
            for k in (0, 4):
                flat(img, stamp(PRINTS[k // 4], *order[k], 0), FX["memory"][3])
        if i in (1, 2, 3, 4):  # the flower: moss green outside, gold within
            r = (12, 18, 21, 22)[i - 1]
            light(img, petals(C, 34, r, 0.2, 9, i * 6, 0.92) & ~disc(C, 34, r * 0.5, r * 0.46), "fern" if i > 1 else "memory", heart=(1, 1, 1, 0)[i - 1]) if i < 4 else \
                light(img, petals(C, 34, r + 2, 0.2, 9, 24, 0.92) & ~petals(C, 34, r - 1, 0.2, 9, 24, 0.92), "fern", rim=False, heart=0)
            if i < 4:
                light(img, petals(C, 34, r * 0.62, 0.22, 9, 20 - i * 5, 0.92), "memory", heart=0)
                flat(img, petals(C, 34, r * 0.46, 0.22, 9, i * 6, 0.92), FX["memory"][3])
                if i == 1:
                    flat(img, disc(C, 34, r * 0.22), FX["memory"][4])
        if 2 <= i <= 5:  # and she waves
            rows = "\n".join(row[::-1] for row in WAVE.strip("\n").split("\n")) if i % 2 else WAVE
            picture(img, rows, WAVE_INK, C + (1 if i % 2 else 0), 34)
        if 1 <= i <= 6:
            for k, (x, y) in enumerate(order):
                come = min(i * 2, 8) if i < 5 else 8
                if (k * 3) % 8 < come and not (i == 6 and k % 2):
                    near = (0, 0, 0, 2, 5, 6, 6)[i]
                    a = math.radians(-90 + k * 45)
                    mask = stamp(PRINTS[k % 5], x - steady.cos(a) * near, y - steady.sin(a) * near * 0.86, 0, k > 4)
                    if i < 6:
                        flat(img, pixel.grow(mask) & ~mask, FX["memory"][0])
                        flat(img, mask, FX["memory"][4])
                    else:
                        flat(img, mask & ((ROWS + COLS) % 2 == 0), FX["memory"][2])
        if i >= 2:  # leaves and lights go up
            age = i - 2
            for k, (x, y) in enumerate(((14, 26), (50, 24), (22, 16), (43, 13), (8, 42), (57, 40), (32, 9))):
                if age < 5 - k % 2:
                    lx = x + (x - C) * 0.12 * age + steady.sin(age * 1.3 + k) * 2
                    leaf(img, lx, y - age * 3 + age * age * 0.4, k + age, "fern" if k % 2 else "leaf")
            for k, (x, y) in enumerate(((20, 8), (45, 6), (4, 30), (60, 28), (36, 4))):
                if age < 6 - k % 3:
                    mote(img, x, y + 4 - age * 2, 2 if age in (1, 2) else 1 if age < 4 else 0, "memory")
        out.append(img)
    return out


LIVES = ("""
xx...xx
xxx.xxx
.xxxxx.
..xxx..
.xxxxx.
.xx.xx.
""", """
..xx...x
.xxxx.xx
xx.xxxx.
xxxxxxx.
.xxxx.xx
..xx...x
""", """
......xx.
x....xxxx
xx..xxxx.
.xxxxxx..
..xxxxxxx
...xxxx..
....x....
""", """
.x...x.
xxxxxxx
.xxxxx.
.xxxxx.
xx.x.xx
x.....x
""", """
..xxxx....
.xxxxxx.xx
xxxxxxxxxx
xxxxxxxx..
.xx..xx...
""", """
.xxx.....
xx.xx....
x.x.x...x
xx..x..xx
.xxxxxxx.
xxxxxxx..
""", """
x..x...x...
.xxxx.x..xx
xxxxxxxxxx.
.xxxx.x....
x..x...x...
""", """
...x...
.x.x.x.
xx.x.xx
.xxxxx.
...x...
...x...
""")


def core_mistwood() -> list[np.ndarray]:
    """The Amber Core wakes. A spark, a warm gem, and then everything that the amber has not forgotten walks,
    swims and flies out of it in a ring, with leaves in between."""
    out = []

    def gem(img: np.ndarray, r: float, turn: float) -> None:
        """A drop of amber with eight soft sides, and a curled fern asleep in its white middle."""
        light(img, petals(C, C, r, 0.1, 8, turn), "memory", heart=0)
        flat(img, petals(C, C, r * 0.78, 0.12, 8, turn), FX["memory"][3])
        flat(img, petals(C, C, r * 0.52, 0.16, 8, turn + 22.5), FX["memory"][4])
        flat(img, arc(C - r * 0.1, C - r * 0.1, r * 0.72, r * 0.72, 190, 260, r * 0.2, 0.5), "#ffffff")
        if r > 6:
            curl = [(C + steady.cos(t * 9 + turn * 0.02) * (1 - t) * r * 0.42, C + steady.sin(t * 9 + turn * 0.02) * (1 - t) * r * 0.42) for t in along(0, 1, 20)]
            flat(img, ribbon(curl, [1.2] * 20), FX["memory"][1])

    def garland(img: np.ndarray, r: float, turn: float, wide: float, thin: bool = False) -> None:
        """A round stem with leaves on both sides."""
        light(img, ring(C, C, r, r, wide), "fern", rim=not thin, heart=0)
        for k, (x, y) in enumerate(around(12, r - wide / 2, turn)):
            a = math.radians(turn + 30 * k)
            side = 1 if k % 2 else -1
            c, n = steady.cos(a), steady.sin(a)
            tip = (x + c * side * 5 - n * 3, y + n * side * 5 + c * 3)
            light(img, streak((x, y), tip, 3.6, 0.5), "fern", rim=not thin, heart=1)

    def lives(img: np.ndarray, r: float, turn: float, solid: bool = True) -> None:
        for k, (x, y) in enumerate(around(8, r, turn)):
            mask = stamp(LIVES[k], x, y, 0, x > C + 1)
            if solid:
                flat(img, pixel.grow(mask, True) & ~mask, FX["memory"][0])
                flat(img, mask, FX["memory"][4])
                flat(img, mask & ~pixel.shift(mask, 0, -1), FX["memory"][3])
            else:
                flat(img, mask & ((ROWS + COLS) % 2 == 0), FX["memory"][3])

    # 0: something in the dark answers.
    img = frame()
    light(img, rays(0, 9, 4, 0, 4), "memory", heart=1)
    flat(img, disc(C, C, 2), "#ffffff")
    out.append(img)
    # 1: a star with a gem in it.
    img = frame()
    light(img, rays(3, 21, 4, 0, 6), "light", heart=2)
    light(img, rays(3, 14, 4, 45, 5), "light", heart=1)
    gem(img, 7, 0)
    out.append(img)
    # 2: warm rays, and the first leaves.
    img = frame()
    light(img, rays(8, 31, 8, 0, 8, every=0.34), "light", heart=2)
    garland(img, 17, 15, 2)
    gem(img, 10.5, 8)
    out.append(img)
    # 3: they step out of the light.
    img = frame()
    light(img, rays(22, 32, 16, 0, 5, every=0.4), "light", heart=1)
    light(img, ring(C, C, 24, 24, 3), "light", heart=1)
    lives(img, 17, 0)
    gem(img, 9, 16)
    out.append(img)
    # 4: the peak: the round of the living between two garlands.
    img = frame()
    light(img, ring(C, C, 32, 32, 2.4), "light", heart=1)
    lives(img, 24, 14)
    garland(img, 15.5, 0, 1.6)
    gem(img, 9, 24)
    for x, y in ((4, 4), (59, 4), (4, 59), (59, 59)):
        mote(img, x, y, 2, "memory")
    out.append(img)
    # 5: they go out into the forest.
    img = frame()
    light(img, ring(C, C, 32, 32, 1.4, 16, 0.6, 0.1), "light", rim=False, heart=0)
    lives(img, 27, 28)
    light(img, ring(C, C, 18, 18, 1.6, 8, 0.6, 0.2), "fern", rim=False, heart=1)
    gem(img, 8, 32)
    for k, (x, y) in enumerate(around(8, 15, 28 + 22)):
        leaf(img, x, y, k, "fern")
    out.append(img)
    # 6: the light keeps their outlines for a moment.
    img = frame()
    lives(img, 28, 36, False)
    gem(img, 5.8, 40)
    for k, (x, y) in enumerate(((17, 17), (47, 19), (45, 46), (18, 44))):
        leaf(img, x, y, k, "fern")
    for x, y, size in ((32, 10, 2), (55, 31, 1), (9, 30, 1), (33, 53, 1), (24, 22, 1), (41, 40, 0), (43, 24, 0)):
        mote(img, x, y, size, "memory")
    out.append(img)
    # 7: quiet again, but warm.
    img = frame()
    light(img, disc(C, C, 2.2), "memory", heart=1)
    for x, y, size in ((19, 10, 1), (46, 12, 0), (32, 3, 1), (55, 25, 0), (10, 26, 0), (25, 20, 0), (40, 21, 1)):
        mote(img, x, y, size, "memory")
    leaf(img, 49, 49, 0, "fern")
    leaf(img, 15, 51, 1, "fern")
    return out + [img]


CHEEK = """
...x...
..x.x..
.x...x.
"""


def dust_puff() -> list[np.ndarray]:
    """For the map, with somebody's feet at y = 44. The plate says pfft, and the dust that stands there for a
    moment has a face, and the face sticks its tongue out."""
    out = []
    dust = FX["dust"]
    feet = 44
    for i in range(8):
        img = frame()
        if i == 0:  # the plate gives way, with a wheeze from both of its sides
            for s in (-1, 1):
                for k in range(3):
                    x0, y0 = C + s * (10 + k * 1.5), feet + 3 - k * 3
                    flat(img, RIG.stroke((x0, y0), (x0 + s * (3 + k), y0 - k)), dust[4])
                puff(img, C + s * 13, feet + 5, 2.4)
        if i == 1:  # pfft
            for dx, y1, w in ((-6, 18, 5), (6, 17, 5), (0, 9, 8)):
                light(img, streak((C + dx * 0.5, feet + 5), (C + dx * 1.4, y1), w, 0.7), "dust", heart=1)
            for dx, dy, q in ((-6, -21, 3.6), (6, -22, 3.6), (0, -31, 5)):
                puff(img, C + dx, feet + dy, q)
            for s in (-1, 1):
                puff(img, C + s * 12, feet + 4, 3.6)
        if 2 <= i <= 4:
            grow = (0.86, 1.06, 1.1)[i - 2]
            cy = feet - (15, 19, 20)[i - 2]
            cloud = np.zeros((S, S), bool)
            for dx, dy, q in ((0, 0, 13), (-11, 3, 8.4), (11, 3, 8.4), (-7, -8, 8), (7, -8, 8), (0, -11, 7), (-6, 9, 7), (6, 9, 7)):
                wob = steady.sin(i * 2.1 + dx) * 0.8
                cloud |= disc(C + dx * grow, cy + dy * grow, (q + wob) * grow)
            flat(img, pixel.grow(cloud) & ~cloud, dust[0])
            flat(img, cloud, dust[3])
            flat(img, cloud & ~pixel.shift(cloud, -2, -2), dust[2])
            flat(img, cloud & ~pixel.shift(cloud, 0, -1), dust[1])
            flat(img, cloud & ~pixel.shift(cloud, 2, 2) & pixel.shift(cloud, -1, -1), dust[4])
            for dx, dy, q, a in ((-11, 3, 7, 200), (11, 3, 7, 20), (-5, -10, 6, 230), (8, -9, 6, 280)):  # curls in the cloud
                flat(img, arc(C + dx * grow, cy + dy * grow, q * grow * 0.7, q * grow * 0.7, a, a + 110, 1.6, 0.5) & shrink(cloud), dust[2])
            if i in (3, 4):  # the face
                ink = dust[0]
                for s in (-1, 1):
                    flat(img, stamp(CHEEK, C + s * 7, cy - 3 - (i == 4)), ink)
                mouth = arc(C, cy + 2, 10, 5, 172, 8, 2.6, 0.5)
                flat(img, mouth, ink)
                long = (8, 11)[i - 3]
                tongue = ribbon([(C + 1, cy + 8), (C + 2, cy + 7 + long * 0.6), (C + 3 - (i == 4) * 4, cy + 7 + long)], [4.6, 5.4, 4.6])
                flat(img, pixel.grow(tongue) & ~tongue, RAMPS["coral_pink"][0])
                flat(img, tongue, RAMPS["coral_pink"][2])
                flat(img, tongue & ~pixel.shift(tongue, 2, 0), RAMPS["coral_pink"][3])
                flat(img, RIG.stroke((C + 1, cy + 7), (C + 1, cy + 4 + long)), RAMPS["coral_pink"][1])
            for s in (-1, 1):
                puff(img, C + s * (15, 19, 22)[i - 2], feet + 3 - (i - 2) * 2, (4.4, 4, 3)[i - 2])
            for k, (x, y) in enumerate(((7, 14), (56, 12), (4, 28), (60, 27))):
                flat(img, RIG.stroke((x, y), (x + (2 if x < C else -2), y + 1)), dust[4])
        if i == 5:  # and falls to pieces, laughing
            for x, y, q in ((32, 9, 6), (18, 16, 5.4), (46, 15, 5.6), (13, 31, 4.4), (51, 30, 4.6), (25, 30, 5), (39, 27, 5.4)):
                puff(img, x, y, q)
        if i == 6:
            for x, y, q in ((16, 20, 3.4), (46, 17, 3.8), (31, 10, 3), (52, 32, 2.6), (12, 34, 2.4)):
                puff(img, x, y, q)
        if i == 7:
            for x, y in ((13, 13), (50, 10), (32, 4), (56, 26), (9, 28)):
                pixel.rect(img, x, y, 2, 1, dust[3])
                pixel.put(img, x + 1, y + 1, dust[2])
        out.append(img)
    return out


EFFECTS = {
    "wild_call_monkeys": wild_call_monkeys, "living_current": living_current, "double_dash": double_dash, "ground_shaker": ground_shaker,
    "steady_ground": steady_ground, "ribbon_call_star_sprite": ribbon_call_star_sprite, "keep_up": keep_up,
    "amber_spark": amber_spark, "dino_call_raptor": dino_call_raptor, "dino_call_triceratops": dino_call_triceratops,
    "friend_to_everyone": friend_to_everyone, "core_mistwood": core_mistwood, "dust_puff": dust_puff,
}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")
        h, w = frames[0].shape[:2]
        if (w, h) != (S, S):  # says so to the game
            (pixel.ASSETS / f"effects/{name}.json").write_text(json.dumps({"frame": [w, h]}) + "\n")


if __name__ == "__main__":
    main()
