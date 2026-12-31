"""What stands in Glasswater's Test Vault. `make_tiles_glasswater_interior.py` puts it on a page.

Everything is tested here on eggs. No egg has ever come to harm, which is why they are not sure of their results.
Things on a back wall are two tiles high: its lower edge is at y = 25, where the skirting begins.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from glass_furniture import (BLUE, BRASS, CRYSTAL, GLASS, GREEN, INK, PANEL, PAPER, ROSE, SEAL, SLATE, TEAL, WALNUT, WHITE, WOOD, dashes, placer, scatter)
from houses import RAMP, blend
from rooms import AMBER, LEATHER, RED, STEEL, Room
from tiles import Page

IRON, PLATE, PAD, STRAW = RAMP["vault_iron"], RAMP["vault_floor"], RAMP["glassroom_pad"], RAMP["straw"]
SOOT = (blend(PLATE[1], IRON[0], 0.55), blend(PLATE[1], IRON[0], 0.2), blend(PLATE[2], PLATE[1], 0.55))
PAINT = (blend(AMBER[2], PLATE[2], 0.25), blend(AMBER[2], PLATE[2], 0.6))
EGG = ("#fffaf0", "#ecdcc4", "#cbb49c")
BURST = """
x..x..x
.x.x.x.
..xxx..
xxxoxxx
..xxx..
.x.x.x.
x..x..x
"""
YOLK = """
.eeE.
eeeeE
eeeeE
eeeEE
.EEE.
"""


# The door that wants to be shut ----------------------------------------------------------------------

def vault_door() -> np.ndarray:
    """What is behind the shutter: a short tunnel, and daylight on its floor."""
    f = Room(5, 4)
    way = f.shape([(21, 26), (59, 26), (64, 64), (16, 64)])
    seams = way & ((f.yy == 36) | (f.yy == 47) | (f.yy == 60))
    dark = f.fill((f.box(16, 12, 48, 52), IRON[1]), (way, PLATE[1]), (seams, IRON[2]), (f.box(16, 12, 48, 14), IRON[0]), line=False)
    far = 0.1 + steady.hypot((f.xx + 0.5 - 40) / 21, (f.yy + 0.5 - 32) / 28)
    light = dashes(f, np.where(way, far, 2), (GLASS[4], GLASS[3], blend(GLASS[2], PLATE[1], 0.3), blend(GLASS[2], PLATE[1], 0.6)))
    return f.raw([dark, light])


def vault_shutter(state: str, frame: int) -> np.ndarray:
    """Four hundredweight of good manners. Under it stands whoever holds it: `half` leaves room for a tall person."""
    f, r, b = Room(5, 4), IRON, BRASS
    low = {"half": 33, "held": (33, 32, 33)[frame], "shut": 63, "open": 26}[state]
    leaf = pixel.new(f.w, f.h)
    pixel.rect(leaf, 16, 12, 48, low - 12, r[2])
    for y in range(low - 6, 12, -4):
        pixel.rect(leaf, 16, y - 3, 48, 1, r[3])
        pixel.rect(leaf, 16, y, 48, 1, r[1])
    pixel.rect(leaf, 16, low - 5, 48, 4, b[2])
    pixel.paint(leaf, f.box(16, low - 5, 48, 4) & ((f.xx + f.yy) % 8 < 4), r[0])
    pixel.rect(leaf, 16, low - 1, 48, 1, r[0])
    grip = f.paint((36, low - 4, 8, 2, r[4]), (36, low - 4, 1, 2, r[2]), (43, low - 4, 1, 2, r[2]))
    posts = []
    for x in (8, 64):
        posts.append(f.paint((x, 10, 8, 54, r[2]), (x, 10, 2, 54, r[3]), (x + 7, 10, 1, 54, r[1]), (x, 60, 8, 4, r[1])))
        posts.append(f.dots([(x + 4, y + k, b[3 - 2 * k]) for y in (22, 34, 46, 56) for k in (0, 1)]))
    drum = f.paint((5, 0, 70, 14, r[2]), (5, 0, 70, 3, r[4]), (5, 3, 70, 1, r[3]), (5, 11, 70, 3, r[1]), (5, 0, 3, 14, b[2]), (72, 0, 3, 14, b[1]))
    sign = f.merge([f.paint((20, 4, 40, 9, PAPER[0]), (20, 12, 40, 1, PAPER[1])), f.words("AFTER YOU", 23, 6, RED[1])])
    shake = [f.dots([(20 + frame * 4, low + 1, r[3]), (58 - frame * 5, low + 2, r[3])])] if state == "held" and frame else []
    return f.end([f.layer(leaf), grip, *posts, drum, sign, *shake])


def door_jack() -> np.ndarray:
    """A post with a screw, which was put here later. Around it is a blue ribbon, and on the ribbon a name."""
    f, r = Room(1, 3), IRON
    post = f.paint((6, 13, 4, 31, r[2]), (6, 13, 1, 31, r[4]), (9, 13, 1, 31, r[1]), (3, 10, 10, 3, r[2]), (3, 10, 10, 1, r[4]), (3, 43, 10, 4, r[2]), (3, 43, 10, 1, r[3]))
    screw = f.dots([(x, y, r[0]) for y in range(15, 26, 2) for x in (7, 8)])
    bow = f.grid("BB...BB\nBbB.BbB\n.BBwBB.\n..BBB..\n.Bb.bB.\n.B...B.", {"B": BLUE[3], "b": BLUE[2], "w": "#ffffff"}, 4, 28)
    return f.end([post, screw, bow], (10, 46, 7, 1.4))


def keypad(done: bool) -> np.ndarray:
    """Eight signs of the old world, four of which go with the other four. It sighs when one is wrong."""
    f, b = Room(1, 2), BRASS
    case = f.paint((2, 6, 12, 18, b[1]), (2, 6, 12, 1, b[3]), (2, 6, 1, 18, b[2]), (3, 8, 10, 3, IRON[0]))
    lamp = f.dots([(x, 9, GREEN[3] if done else RED[2]) for x in range(5, 11)])
    keys, marks = pixel.new(f.w, f.h), pixel.new(f.w, f.h)
    for k in range(8):
        x, y = 4 + k % 2 * 5, 12 + k // 2 * 3
        pixel.rect(keys, x, y, 4, 2, GLASS[3] if done else GLASS[2])
        pixel.put(marks, x + 1 + k % 3 % 2, y, TEAL[0])
        pixel.put(marks, x + (k * 5 + 1) % 4, y + 1, TEAL[0])
    return f.end([case, lamp, f.layer(keys, line=False), f.layer(marks, line=False)])


# On the walls ----------------------------------------------------------------------------------------

def sign(columns: int, *lines: tuple[str, int, int]) -> np.ndarray:
    """White enamel with a red rim. Whoever wrote these had been brought up well."""
    f = Room(columns, 2)
    w = columns * 16
    board = f.paint((2, 6, w - 4, 18, RED[2]), (2, 6, w - 4, 1, RED[3]), (2, 23, w - 4, 1, RED[1]), (3, 8, w - 6, 15, PAPER[0]), (3, 22, w - 6, 1, PAPER[1]))
    return f.end([board, *[f.words(text, x, y, INK) for text, x, y in lines], f.dots([(2, 6, "#ffffff"), (w - 3, 6, "#ffffff")])])


def sign_bang() -> np.ndarray:
    f = Room(3, 2)
    base = sign(3, ("MIND THE", 7, 9), ("BANG", 7, 16))
    pixel.over(base, f.grid(BURST, {"x": RED[2], "o": AMBER[3]}, 31, 15, line=False))
    return base


def sign_sorry() -> np.ndarray:
    f = Room(3, 2)
    base = sign(3, ("SO SORRY", 6, 9), ("THANK YOU", 6, 16))
    pixel.over(base, f.grid(".R.\nRyR\n.R.\n.g.", {"R": ROSE[2], "y": AMBER[3], "g": GREEN[2]}, 39, 8, line=False))
    return base


NOUGHT = """
.kkk.
kk.kk
kk.kk
kk.kk
kk.kk
kk.kk
.kkk.
"""


def day_counter() -> np.ndarray:
    """Days without a bang. The other cards are still in their paper."""
    f, b = Room(3, 2), BRASS
    board = f.paint((1, 4, 46, 21, SLATE[1]), (1, 4, 46, 1, SLATE[3]), (1, 24, 46, 1, SLATE[0]))
    crossed = f.merge([f.grid(BURST, {"x": AMBER[3], "o": "#ffffff"}, 6, 14, line=False), f.fill((f.stroke((4, 22), (14, 12)) | f.stroke((5, 22), (15, 12)), RED[2]), line=False)])
    cards = [f.paint((x, 8, 9, 13, PANEL[3]), (x, 8, 9, 1, "#ffffff"), (x, 14, 9, 1, PANEL[1])) for x in (18, 29)]
    noughts = [f.grid(NOUGHT, {"k": INK}, x, 11, line=False) for x in (20, 31)]
    rings = f.dots([(x, 7, b[3]) for x in (20, 24, 31, 35)])
    packed = f.paint((41, 11, 4, 8, PAPER[1]), (41, 11, 4, 1, PAPER[0]), (41, 14, 4, 1, RED[2]), (42, 11, 1, 8, RED[2]))
    return f.end([board, f.words("DAY", 4, 6, PAPER[0]), crossed, *cards, *noughts, rings, packed])


HELMET = """
..HHhh..
.HHhhhh.
.Hhhhhk.
.Hhhhhk.
kkkkkkkk
"""


def helmet_rack() -> np.ndarray:
    """One for everybody who works here, one for guests, and a very small one for the eggs."""
    f = Room(3, 2)
    board = f.paint((1, 6, 46, 3, WALNUT[2]), (1, 6, 46, 1, WALNUT[3]), (1, 16, 46, 2, WALNUT[2]), (1, 16, 46, 1, WALNUT[3]))
    layers = [board]
    for k, (ramp, x, y) in enumerate(((RED, 3, 9), (AMBER, 14, 9), (TEAL, 25, 9), (WHITE, 36, 9), (BLUE, 3, 19), (ROSE, 14, 19), (STEEL, 27, 21))):
        look = HELMET if k < 6 else ".HH.\nHhhk\nkkkk"
        layers.append(f.grid(look, {"H": ramp[3], "h": ramp[2], "k": ramp[1]}, x, y))
        if k == 1:  # a dent the size of a dinner plate
            layers.append(f.paint((x + 4, y, 3, 1, ramp[1]), (x + 5, y + 1, 1, 1, ramp[1]), line=False))
        if k == 5:
            layers.append(f.grid(".w.\nwyw\n.w.", {"w": "#ffffff", "y": AMBER[3]}, x + 3, y + 1, line=False))
    empty = f.paint((40, 18, 1, 3, IRON[3]), (38, 21, 6, 3, PAPER[0]), (39, 22, 4, 1, INK), line=False)
    return f.end([*layers, empty])


def padded_wall(dent: bool) -> np.ndarray:
    """Buttoned leather, as on a good sofa. `dent` is what was left of a first flight."""
    f, p = Room(3, 2), PAD
    body = f.paint((0, 5, 48, 22, p[2]), (0, 5, 48, 1, p[4]), (0, 26, 48, 1, p[0]), line=False)
    u, v = (f.xx + f.yy) % 12, (f.xx - f.yy) % 12
    inside = f.box(0, 6, 48, 20)
    folds = f.fill((inside & ((u == 0) | (v == 0)), blend(p[2], p[1], 0.75)), (inside & ((u == 1) & (v > 2)), p[3]), (inside & ((u == 0) & (v == 0)), p[0]), line=False)
    layers = [body, folds]
    if dent:
        hull = f.shape([(7, 14), (40, 14), (42, 17), (36, 23), (12, 23), (6, 18)])
        shade = f.shape([(20, 9), (26, 6), (32, 9)]) | f.box(25, 9, 2, 6) | f.box(12, 10, 5, 2) | f.box(13, 11, 2, 4)
        mark = hull | shade
        layers.append(f.fill((mark, blend(p[1], p[0], 0.15)), (mark & ~pixel.shift(mark, 1, 1), p[0]), (mark & ~pixel.shift(mark, -1, -1), p[3]), (f.oval(16, 23, 5, 2) | f.oval(32, 23, 5, 2), p[1]), line=False))
    return f.raw(layers)


def blast_window() -> np.ndarray:
    """Glass as thick as a book. Behind it everything is burnt, except for one boiled egg in its cup."""
    f, r = Room(4, 2), IRON
    frame = f.paint((1, 3, 62, 23, r[2]), (1, 3, 62, 1, r[4]), (1, 25, 62, 1, r[0]), (4, 6, 56, 17, r[0]))
    room = f.box(5, 7, 54, 15)
    a = steady.arctan2((f.yy + 0.5 - 17) * 2.2, f.xx + 0.5 - 32)
    d = steady.hypot((f.xx + 0.5 - 32) / 26, (f.yy + 0.5 - 17) / 11) + 0.16 * steady.sin(a * 9)
    burnt = f.fill((room, "#5a4a4c"), (room & (d < 1), "#463a42"), (room & (d < 0.72), "#332b38"), (room & (d < 0.4), "#251f2e"), (room & (f.yy > 19), "#3b323a"), line=False)
    egg = f.merge([f.grid(YOLK, {"e": EGG[0], "E": EGG[1]}, 30, 11), f.paint((29, 16, 7, 2, BRASS[3]), (31, 18, 3, 1, BRASS[2]), (30, 19, 5, 1, BRASS[2]))])
    spoon = f.paint((38, 19, 6, 1, STEEL[3]), (44, 18, 2, 2, STEEL[3]), line=False)
    shine = f.dots([(8 + k, 13 - k, GLASS[3]) for k in range(6)] + [(11 + k, 13 - k, GLASS[2]) for k in range(6)] + [(52 + k, 20 - k, GLASS[2]) for k in range(5)])
    bolts = f.dots([(x, y, r[4]) for x in (2, 61) for y in (5, 14, 23)])
    return f.end([frame, burnt, egg, spoon, shine, bolts])


def fan_wall(frame: int) -> np.ndarray:
    """It takes the smoke out. It also takes hats."""
    f, r = Room(2, 2), IRON
    ring, hole = f.oval(16, 15, 11.4, 11.4), f.oval(16, 15, 9.4, 9.4)
    a = (np.degrees(steady.arctan2(f.yy + 0.5 - 15, f.xx + 0.5 - 16)) + frame * 22.5) % 90
    d = steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 15)
    blade = hole & (a < 48) & (d > 2)
    wheel = f.fill((ring, r[2]), (ring & (f.xx + f.yy < 24), r[3]), (hole, r[0]), (blade, STEEL[1]), (blade & (a < 14), STEEL[3]), (f.oval(16, 15, 2.6, 2.6), BRASS[2]), (f.oval(15.4, 14.4, 1.2, 1.2), BRASS[4]))
    bars = f.fill(((f.xx == 10) & hole | (f.xx == 21) & hole, r[1]), line=False)
    return f.end([wheel, bars])


def gauge_panel(lit: bool) -> np.ndarray:
    """Three dials: HM, OH, and one whose scale begins at the end."""
    f, r, b = Room(3, 2), IRON, BRASS
    board = f.paint((1, 4, 46, 21, r[1]), (1, 4, 46, 1, r[4]), (1, 24, 46, 1, r[0]), (3, 7, 42, 15, blend(r[1], r[2], 0.6)))
    layers = [board]
    for k, x in enumerate((10, 24, 38)):
        layers.append(f.fill((f.oval(x, 13, 5.6, 5.6), b[2]), (f.oval(x, 13, 4.6, 4.6), PAPER[0] if lit else PAPER[2]), (f.oval(x, 13, 4.6, 4.6) & (f.xx > x + 1) & (f.yy < 13), blend(RED[2], PAPER[0], 0.35) if lit else blend(RED[1], PAPER[2], 0.4))))
        tip = ((x - 0.5, 9.5), (x + 2, 10.5), (x + 3, 12.5))[k] if lit else (x - 3, 14.5)
        layers.append(f.fill((f.stroke((x - 0.5, 13), tip), INK), line=False))
    layers += [f.words("HM", 7, 19, b[4] if lit else b[1]), f.words("OH", 21, 19, b[4] if lit else b[1])]
    layers.append(f.dots([(x, 20, (RED[3], AMBER[3], GREEN[3])[k] if lit else r[0]) for k, x in enumerate((36, 39, 42))]))
    return f.end(layers)


def vault_lamp(lit: bool) -> np.ndarray:
    """A lamp in a cage, in case it should wish to join in."""
    f, r = Room(1, 2), IRON
    glass = f.oval(8, 14, 4, 5)
    body = f.paint((4, 6, 8, 4, r[2]), (4, 6, 8, 1, r[4]), (6, 4, 4, 2, r[1]))
    bulb = f.fill((glass & (f.yy > 9), AMBER[3] if lit else "#8d8f86"), (f.oval(7, 13.4, 2, 2.8), AMBER[4] if lit else "#b5b6a8"))
    cage = f.fill((((f.xx == 4) | (f.xx == 11)) & (f.yy > 9) & (f.yy < 19), r[1]), ((f.yy == 14) & (f.xx > 3) & (f.xx < 12), r[1]), (f.box(4, 19, 8, 1), r[2]), line=False)
    return f.end([body, bulb, cage])


def vault_lamp_light(frame: int) -> np.ndarray:
    f = Room(1, 2)
    glass = f.oval(8, 14, 3, 4.4) & (f.yy != 14) & (f.yy > 9)
    return f.raw([f.rays(8, 14, 6.6, frame, AMBER[3]), f.fill((glass, AMBER[3]), (glass & f.oval(7.6, 13.6, 2.2, 3.2 - (frame == 2) * 0.5), AMBER[4]), line=False)])


def target() -> np.ndarray:
    """Every shot has found the wall beside it."""
    f = Room(2, 2)
    rings = [(f.oval(16, 15, 9.6, 9.6), PAPER[0]), (f.oval(16, 15, 9.6, 9.6) & (f.xx + f.yy > 36), PAPER[1]), (f.oval(16, 15, 7.4, 7.4), RED[2]), (f.oval(16, 15, 5.2, 5.2), PAPER[0]), (f.oval(16, 15, 3, 3), RED[2]), (f.oval(15.4, 14.4, 1, 1), RED[3])]
    holes = f.dots([(x + dx, y + dy, IRON[0] if dx + dy < 2 else IRON[3]) for x, y in ((3, 6), (27, 5), (28, 20), (4, 22), (2, 14), (29, 12)) for dx in (0, 1) for dy in (0, 1)])
    return f.raw([f.end([f.fill(*rings)]), holes])


# On the floor ----------------------------------------------------------------------------------------

def scorch(kind: str) -> np.ndarray:
    """What an experiment leaves behind. `teapot` is the outline of a brave one."""
    f = Room(3, 3) if kind == "star" else Room(2, 2)
    cx, cy = f.w / 2, f.h / 2
    a = steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx)
    d = steady.hypot((f.xx + 0.5 - cx) / (cx - 1), (f.yy + 0.5 - cy) / (cy * 0.86)) * (1.12 if kind == "star" else 1)
    noise = scatter(f.xx, f.yy) / 100.0
    if kind == "ring":
        band = np.abs(d - 0.68)
        return f.raw([f.fill(((band < 0.24) & (noise < 0.55), SOOT[2]), (band < 0.13, SOOT[2]), ((band < 0.09) & (noise < 0.8), SOOT[1]), line=False)])
    if kind == "teapot":
        pot = f.oval(15, 18, 6.4, 5.4) | f.box(12, 11, 6, 2) | f.box(14, 9, 2, 2) | f.shape([(19, 17), (24, 11), (27, 11), (27, 13), (21, 21)])
        handle = f.oval(8.5, 17.5, 4, 4) & ~f.oval(8.5, 17.5, 2.4, 2.4)
        return f.raw([f.fill(((d < 1) & (noise < 0.6), SOOT[2]), (d < 0.88, SOOT[2]), ((d < 0.84) & (noise < 0.8), SOOT[1]), (d < 0.72, SOOT[1]), (pot | handle, PLATE[2]), (pot & (f.yy == 13), PLATE[1]), (f.oval(13, 16, 2, 1.6), PLATE[3]), line=False)])
    d = d + 0.16 * steady.sin(a * 9 + 0.6) + 0.12 * steady.sin(a * 5 + 2)
    return f.raw([f.fill(((d < 0.92) & (noise < 0.6), SOOT[2]), (d < 0.72, SOOT[2]), ((d < 0.62) & (noise < 0.75), SOOT[1]), (d < 0.44, SOOT[1]), ((d < 0.36) & (noise < 0.75), SOOT[0]), (d < 0.24, SOOT[0]), line=False)])


def floor_arrow(way: str) -> np.ndarray:
    """Yellow paint for people who have just heard a bang and would like to know where to."""
    f = Room(1, 1)
    img = pixel.new(16, 16)
    for start in (3, 8):
        for k in range(9):
            reach = 4 - abs(k - 4)
            for thick in range(3):
                pixel.put(img, start + reach + thick - 1, 3 + k, PAINT[0] if (k * 3 + start + thick) % 7 else PAINT[1])
    if way == "left":
        img = img[:, ::-1].copy()
    elif way == "down":
        img = np.transpose(img, (1, 0, 2)).copy()
    return f.raw([img])


def cart_bay() -> np.ndarray:
    """A parking place. The paint was still wet when somebody could not wait."""
    f = Room(5, 3)
    img = pixel.new(f.w, f.h)
    edge = f.box(2, 3, 76, 42) & ~f.box(4, 5, 72, 38)
    keep = (f.xx < 18) | (f.xx > 61)
    pixel.paint(img, edge & keep & (scatter(f.xx, f.yy) < 88), PAINT[0])
    tread = (np.abs(f.xx - 58 - (f.yy - 24) * 0.4) < 1.6) & (f.yy % 4 < 3) & (f.yy > 6)
    pixel.paint(img, tread, PAINT[1])
    return f.raw([img])


def floor_seal() -> np.ndarray:
    """The hourglass of the city in white paint, worn by boots and wheels: the middle of the great test floor."""
    f = Room(6, 5)
    d = steady.hypot((f.xx + 0.5 - 48) / 46, (f.yy + 0.5 - 40) / 37)
    pale, thin = blend(PLATE[2], PLATE[4], 0.55), blend(PLATE[2], PLATE[4], 0.25)
    ring = ((d < 1) & (d > 0.93)) | ((d < 0.86) & (d > 0.83))
    upper, lower = f.shape([(30, 20), (66, 20), (49, 40), (47, 40)]), f.shape([(47, 40), (49, 40), (66, 60), (30, 60)])
    inner = f.shape([(35, 23), (61, 23), (49, 38), (47, 38)]) | f.shape([(48, 42), (59, 57), (37, 57)])
    glass = (upper | lower) & ~inner
    sand = f.shape([(41, 30), (55, 30), (48.6, 38), (47.4, 38)]) | f.shape([(48, 49), (57, 57), (39, 57)])
    plates = f.box(27, 17, 42, 2) | f.box(27, 61, 42, 2)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, ring | glass | plates, pale)
    pixel.paint(img, sand, thin)
    worn = scatter(f.xx // 2, f.yy // 2, 3) < 16
    img[worn] = 0
    return f.raw([img])


def shaft_bed() -> np.ndarray:
    """Far down in the drop shaft lies a mattress, and on it eleven eggs. They have been counted twice."""
    f = Room(4, 2)
    deep = blend(IRON[0], PAD[1], 0.3)
    bed = f.fill((f.box(12, 8, 40, 17), blend(IRON[0], PAD[0], 0.3)), (f.box(12, 8, 40, 14), deep), (f.box(12, 8, 40, 1), blend(IRON[0], PAD[2], 0.4)), line=False)
    eggs = f.dots([(x + dx, y + dy, blend(IRON[0], EGG[dy], 0.62)) for x, y in ((16, 11), (21, 15), (25, 10), (30, 17), (34, 12), (39, 16), (44, 11), (18, 18), (27, 14), (42, 19), (47, 15)) for dx in (0, 1) for dy in (0, 1)])
    return f.raw([bed, eggs])


# The track -------------------------------------------------------------------------------------------

def track() -> np.ndarray:
    f, w = Room(4, 1), WALNUT
    img = pixel.new(f.w, f.h)
    for x in range(1, 64, 8):
        pixel.rect(img, x, 2, 4, 13, w[1])
        pixel.rect(img, x, 2, 4, 1, w[2])
        pixel.rect(img, x + 3, 3, 1, 12, w[0])
    for y in (4, 11):
        pixel.rect(img, 0, y, 64, 1, STEEL[4])
        pixel.rect(img, 0, y + 1, 64, 1, STEEL[2])
        pixel.rect(img, 0, y + 2, 64, 1, IRON[0])
    return f.raw([img])


def track_house() -> np.ndarray:
    """Where the sled comes from and where it goes. What happens inside is between it and the springs."""
    f, r = Room(2, 3), IRON
    case = f.paint((0, 9, 32, 38, r[2]), (0, 9, 32, 5, r[3]), (0, 9, 32, 1, r[4]), (0, 14, 32, 1, r[1]), (31, 15, 1, 32, r[1]), (0, 45, 32, 2, r[0]))
    mat = f.paint((4, 17, 24, 27, r[0]), *[(5 + k * 6, 18, 5, 26, r[1]) for k in range(4)], *[(5 + k * 6, 18, 1, 26, r[2]) for k in range(4)])
    lamp = f.paint((13, 10, 6, 3, AMBER[2]), (13, 10, 3, 1, AMBER[4]))
    stripes = f.fill((f.box(0, 41, 32, 3), BRASS[2]), (f.box(0, 41, 32, 3) & ((f.xx + f.yy) % 8 < 4), r[0]), line=False)
    return f.end([case, mat, lamp, stripes])


DUMMY_HEAD = """
.rrrrr.
rrRrrrr
rRrrrrr
rrrrrrr
.ssssS.
.skskS.
.ssssS.
.sKKsS.
..sSS..
"""


def test_sled(frame: int) -> np.ndarray:
    """A sled on rails. Its passenger is straw, has been to the wall four hundred times, and smiles."""
    f, b = Room(2, 2), BRASS
    sled = f.paint((3, 23, 26, 4, RED[2]), (3, 23, 26, 1, RED[3]), (3, 26, 26, 1, RED[1]), (5, 27, 5, 3, IRON[1]), (21, 27, 5, 3, IRON[1]), (6, 15, 3, 8, RED[2]), (6, 15, 1, 8, RED[3]))
    body = f.paint((10, 15, 7, 8, PANEL[3]), (10, 15, 2, 8, PANEL[4]), (16, 15, 1, 8, PANEL[1]), (13, 16, 1, 6, PANEL[1]), (16, 20, 6, 3, SLATE[1]), (21, 20, 2, 4, LEATHER[1]))
    arm = f.limb([(15, 17), (19, 16), (22, 13 - frame)], [2.4, 2.2, 2], "glassroom_panel")
    head = f.grid(DUMMY_HEAD, {"r": AMBER[2], "R": AMBER[4], "s": STRAW[3], "S": STRAW[2], "k": INK, "K": RED[2]}, 10, 5)
    scarf = f.grid("TTT\nTT." if frame else ".TT\nTTT", {"T": TEAL[2]}, 6, 14 - frame)
    wheel = f.dots([(7 + frame, 28, b[3]), (23 + frame, 28, b[3])])
    return f.end([sled, body, arm, scarf, head, wheel])


def glass_fence() -> np.ndarray:
    """Three fingers of glass between the track and everybody else."""
    f, r = Room(3, 2), IRON
    posts = [f.paint((x, 9, 3, 22, r[2]), (x, 9, 1, 22, r[4]), (x, 8, 3, 1, BRASS[3])) for x in (0, 45)]
    rails = f.paint((0, 11, 48, 2, r[3]), (0, 11, 48, 1, r[4]), (0, 27, 48, 4, r[2]), (0, 27, 48, 1, r[4]), (0, 30, 48, 1, r[0]))
    pane = f.box(3, 13, 42, 14)
    shine = pane & (((f.xx + f.yy) % 21 < 2) | ((f.xx + f.yy) % 21 == 4)) & (f.yy % 7 != 3)
    glass = f.fill((shine, GLASS[3]), (pane & (f.yy == 13), GLASS[2]), line=False)
    return f.raw([glass, f.end([rails, *posts])])


# Things to walk around -------------------------------------------------------------------------------

def dummy() -> np.ndarray:
    """Straw in a white coat. According to its clipboard it feels fine."""
    f = Room(1, 2)
    pole = f.paint((7, 24, 2, 6, WALNUT[2]), (4, 29, 8, 2, WALNUT[1]))
    coat = f.paint((3, 14, 10, 11, PANEL[3]), (3, 14, 3, 11, PANEL[4]), (12, 14, 1, 11, PANEL[1]), (7, 15, 1, 10, PANEL[1]), (9, 20, 3, 3, SOOT[1]), (4, 24, 2, 1, SOOT[1]))
    straw = f.dots([(4, 25, STRAW[3]), (6, 26, STRAW[2]), (10, 25, STRAW[3]), (12, 26, STRAW[2]), (9, 26, STRAW[3])])
    head = f.grid(DUMMY_HEAD, {"r": TEAL[2], "R": TEAL[3], "s": STRAW[3], "S": STRAW[2], "k": INK, "K": RED[2]}, 5, 4)
    board = f.paint((1, 17, 6, 7, WOOD[1]), (2, 18, 4, 5, PAPER[0]), (3, 20, 1, 1, GREEN[2]), (4, 21, 1, 1, GREEN[2]), (5, 19, 1, 1, GREEN[2]))
    return f.end([pole, straw, coat, head, board], (10, 30, 7, 1.4))


def plate_launcher() -> np.ndarray:
    """It throws plates. The plates have a blue rim, and Osei has been looking for them since spring."""
    f, r, b = Room(2, 2), IRON, BRASS
    legs = f.paint((6, 24, 3, 7, r[1]), (20, 24, 3, 7, r[1]), (4, 29, 22, 2, r[2]), (4, 29, 22, 1, r[3]))
    drum = f.fill((f.box(7, 14, 15, 11), r[2]), (f.box(7, 14, 3, 11), r[3]), (f.box(19, 14, 3, 11), r[1]), (f.box(7, 18, 15, 1), b[2]), (f.oval(14.5, 14, 7.5, 2.6), r[0]))
    barrel = f.merge([f.limb([(18, 19), (24, 17), (29, 15)], [7, 6, 5.4], "iron"), f.fill((f.oval(29.4, 14.6, 1.6, 3), IRON[0]))])
    pile = [f.fill((f.oval(14.5, 13 - k * 2, 6.2, 2.2), PANEL[1]), (f.oval(14.5, 12.4 - k * 2, 6, 1.9), PANEL[4]), (f.oval(14.5, 12.4 - k * 2, 4.4, 1.2) & ~f.oval(14.5, 12.4 - k * 2, 3.4, 0.8), BLUE[3])) for k in range(4)]
    crank = f.paint((3, 18, 4, 2, b[2]), (2, 14, 2, 5, b[3]), (1, 12, 4, 3, RED[2]))
    return f.end([legs, drum, *pile, barrel, crank], (17, 31, 14, 1.2))


def shards() -> np.ndarray:
    """Seven plates, or a good deal more than seven, depending on how one counts."""
    f = Room(2, 1)
    bits = f.fill(*[(f.shape([(x, y), (x + w, y + 1), (x + w - 1, y + h), (x + 1, y + h - 1)]), PANEL[3 + (x % 2)]) for x, y, w, h in ((3, 5, 5, 4), (10, 8, 4, 4), (16, 4, 6, 4), (24, 7, 5, 4), (7, 11, 4, 3), (20, 11, 4, 3))])
    return f.raw([bits, f.dots([(4, 7, BLUE[3]), (6, 7, BLUE[3]), (18, 6, BLUE[3]), (20, 6, BLUE[3]), (26, 9, BLUE[3]), (12, 10, BLUE[3])])])


def sorry_cake(frame: int) -> np.ndarray:
    """There is cake for every experiment that fails. This one was an experiment too."""
    f, p = Room(2, 2), PANEL
    cloth = f.fill((f.oval(16, 17, 14, 5.6) | f.box(2, 17, 28, 11), p[2]), (f.oval(16, 17, 14, 5.6), p[4]), (f.box(2, 20, 28, 8) & (f.xx % 5 == 1) & (f.yy > 21), p[1]), (f.box(2, 27, 28, 1), ROSE[2]))
    stand = f.paint((13, 15, 6, 3, BRASS[2]), (7, 13, 18, 2, BRASS[3]))
    side = f.oval(16, 7, 8, 2.6) | f.box(8, 7, 16, 6)
    cake = f.fill((side, WOOD[2]), (side & (f.yy > 9) & (f.yy < 11), ROSE[2]), (f.oval(16, 7, 8, 2.6), ROSE[3]), (side & (f.xx > 18), "#4a3a3c"), (f.oval(16, 7, 8, 2.6) & (f.xx > 18), "#6a5450"))
    candle = f.paint((12, 2, 1, 5, BLUE[3]), (16, 3, 1, 4, GREEN[3]), line=False)
    flame = f.dots([(12, 1 - frame % 2, AMBER[3]), (12, 1, AMBER[4]), (16, 2, AMBER[4])])
    smoke = f.dots([(21 + (k + frame) % 3 - 1, 5 - (frame + k * 2) % 5, PANEL[1]) for k in range(3)])
    return f.end([cloth, stand, cake, candle, f.layer(flame, line=False), f.layer(smoke, line=False)], (18, 28.4, 14, 1.4))


def fire_buckets() -> np.ndarray:
    """Sand, water, and confetti for when it works."""
    f = Room(2, 2)
    rail = f.paint((1, 11, 30, 2, WALNUT[2]), (1, 11, 30, 1, WALNUT[3]), (2, 13, 2, 17, WALNUT[2]), (28, 13, 2, 17, WALNUT[1]))
    layers = [rail]
    for k, x in enumerate((8, 16, 24)):
        pail = f.shape([(x - 4, 18), (x + 4, 18), (x + 3, 27), (x - 3, 27)])
        layers.append(f.paint((x - 3, 13, 1, 5, STEEL[2]), (x + 2, 13, 1, 5, STEEL[2]), line=False))
        layers.append(f.fill((pail, RED[2]), (pail & (f.xx < x - 1), RED[3]), (pail & (f.xx > x + 1), RED[1]), (f.oval(x, 18, 4, 1.8), RED[1]), (f.oval(x, 18, 3, 1.2), (WOOD[2], CRYSTAL[2], PANEL[3])[k])))
    party = f.dots([(22, 17, ROSE[2]), (24, 16, AMBER[2]), (25, 18, TEAL[2]), (23, 18, BLUE[3]), (26, 16, GREEN[3]), (21, 24, AMBER[2]), (27, 29, ROSE[2]), (20, 29, TEAL[2])])
    return f.end([*layers, party], (17, 30, 13, 1.2))


def oil_drum() -> np.ndarray:
    f = Room(1, 2)
    return f.end([f.drum(8, 11, 6, 2.6, 17, "harbor_teal", hoops=(6, 12)), f.paint((5, 10, 2, 1, IRON[0]), line=False), f.grid(".x.\nxxx\nxxx\n.x.", {"x": AMBER[3]}, 6, 18, line=False)], (10, 29.6, 7, 1.4))


def parts_bench() -> np.ndarray:
    """What came back from the tests, in the order in which it came down."""
    f, r, b = Room(3, 2), IRON, BRASS
    top = f.bench(1, 14, 46, 8, "iron")
    pot = f.merge([f.fill((f.oval(9, 14, 5, 4.4), TEAL[2]), (f.oval(7.6, 12.6, 2.4, 2), TEAL[3]), (f.oval(12, 15, 1.6, 2), TEAL[1])), f.paint((7, 8, 4, 2, TEAL[3]), (14, 11, 3, 2, TEAL[2]))])
    spring = f.fill((((f.xx + f.yy) % 4 < 2) & f.box(20, 8, 5, 10), STEEL[3]))
    wheel = f.fill((f.oval(32, 14, 5, 5) & ~f.oval(32, 14, 3, 3), b[2]), (((f.xx == 31) | (f.yy == 13)) & f.oval(32, 14, 4, 4), b[1]))
    egg = f.merge([f.grid(YOLK, {"e": EGG[0], "E": EGG[1]}, 40, 12), f.grid("wbw\nbwb", {"w": PANEL[4], "b": RED[2]}, 41, 10, line=False)])
    return f.end([top, pot, spring, wheel, egg], (25, 30.4, 22, 1.4))


def heavy_crate() -> np.ndarray:
    """What it says."""
    f, w, r = Room(2, 2), WOOD, IRON
    top = f.paint((1, 2, 30, 9, w[2]), (1, 2, 30, 1, w[4]), (1, 6, 30, 1, w[1]), (1, 10, 30, 1, w[1]))
    front = f.paint((1, 11, 30, 20, w[1]), (3, 13, 26, 16, blend(w[2], w[1], 0.35)), (3, 21, 26, 1, w[1]), (1, 30, 30, 1, WALNUT[1]))
    straps = f.paint((5, 2, 3, 29, r[2]), (5, 2, 1, 29, r[4]), (24, 2, 3, 29, r[2]), (24, 2, 1, 29, r[4]), line=False)
    label = f.merge([f.paint((5, 15, 22, 9, PAPER[0]), (5, 23, 22, 1, PAPER[1])), f.words("HEAVY", 6, 17, RED[1])])
    return f.end([front, top, straps, label], (18, 31, 14, 1))


def lunch_box() -> np.ndarray:
    f = Room(1, 1)
    tin = f.paint((3, 6, 10, 7, RED[2]), (3, 6, 10, 2, RED[3]), (12, 7, 1, 6, RED[1]), (6, 4, 4, 2, STEEL[2]), (7, 9, 3, 2, BRASS[3]))
    return f.end([tin, f.paint((10, 10, 5, 4, PAPER[0]), (11, 11, 3, 1, ROSE[2]))], (9, 13.6, 6, 1.4))


def blueprint_roll() -> np.ndarray:
    f = Room(1, 1)
    roll = f.paint((2, 8, 12, 4, "#2f5f9a"), (2, 8, 12, 1, "#cfe6f4"), (2, 11, 12, 1, "#1b3a68"), (1, 8, 1, 4, "#cfe6f4"), (7, 8, 2, 4, RED[2]))
    return f.end([roll, f.paint((9, 12, 1, 2, RED[2]), line=False)], (9, 12.6, 7, 1.2))


def egg_crane(frame: int) -> np.ndarray:
    """The next one, over the shaft, in a harness, with a parachute that somebody has embroidered."""
    f, r, b = Room(3, 3), IRON, BRASS
    sway = (0, 1, 0, -1)[frame]
    foot = f.paint((1, 42, 14, 5, r[2]), (1, 42, 14, 1, r[4]), (1, 46, 14, 1, r[0]), (6, 6, 4, 37, r[2]), (6, 6, 1, 37, r[4]), (9, 6, 1, 37, r[1]))
    arm = f.paint((3, 3, 36, 4, r[2]), (3, 3, 36, 1, r[4]), (3, 6, 36, 1, r[1]), (2, 2, 7, 7, b[2]), (2, 2, 7, 1, b[4]))
    brace = f.limb([(9, 16), (18, 7)], [2, 2], "iron", lit=0)
    x = 34 + sway
    rope = f.fill((f.stroke((35, 7), (x + 0.5, 15)), PANEL[1]), line=False)
    cloth = f.oval(x + 1, 22, 9, 7) & (f.yy < 22)
    chute = f.fill((cloth, PANEL[4]), (cloth & (np.abs(f.xx - x) % 6 < 3), ROSE[3]), (cloth & (f.yy > 20), ROSE[2]))
    cords = f.fill((f.stroke((x - 7, 22), (x, 31)) | f.stroke((x + 8, 22), (x + 1, 31)) | f.stroke((x + 0.5, 22), (x + 0.5, 31)), PANEL[1]), line=False)
    egg = f.merge([f.grid(YOLK, {"e": EGG[0], "E": EGG[1]}, x - 2, 31), f.paint((x - 2, 33, 5, 1, TEAL[2]), line=False)])
    return f.end([brace, foot, arm, rope, cords, chute, egg])


def furnish_vault(page: Page) -> None:
    put = placer(page)
    states = ["half", "held", "shut", "open"]
    put("vault_shutter", *[vault_shutter(s, k) for s in states for k in range(3)], states=states, frames=3)
    page.new_row()
    put("vault_door", vault_door())
    put("door_jack", door_jack())
    put("vault_keypad", keypad(False), keypad(True), states=["waiting", "done"])
    put("vault_lamp", vault_lamp(False), vault_lamp(True), states=["dark", "lit"])
    put("vault_lamp_light", *[vault_lamp_light(k) for k in range(4)], frames=4, glow=True)
    put("target", target())
    put("sign_duck", sign(2, ("PLEASE", 5, 9), ("DUCK", 8, 16)))
    page.new_row()
    put("sign_almost", sign(2, ("ALMOST", 5, 9), ("SAFE", 8, 16)))
    put("sign_bang", sign_bang())
    put("sign_sorry", sign_sorry())
    put("day_counter", day_counter())
    put("helmet_rack", helmet_rack())
    page.new_row()
    put("padded_wall", padded_wall(False))
    put("padded_dent", padded_wall(True))
    put("blast_window", blast_window())
    put("gauge_panel", gauge_panel(False), gauge_panel(True), states=["dark", "lit"])
    put("dummy", dummy())
    page.new_row()
    put("fan_wall", *[fan_wall(k * turns) for turns in (0, 1) for k in range(4)], states=["still", "turning"], frames=4)
    put("sorry_cake", *[sorry_cake(k) for k in range(4)], frames=4)
    page.new_row()
    put("egg_crane", *[egg_crane(k) for k in range(4)], frames=4)
    put("track", track())
    page.new_row()
    put("scorch_star", scorch("star"))
    put("scorch_ring", scorch("ring"))
    put("scorch_teapot", scorch("teapot"))
    put("cart_bay", cart_bay())
    put("floor_arrow", *[floor_arrow(way) for way in ("right", "down", "left")], states=["right", "down", "left"])
    put("lunch_box", lunch_box())
    put("blueprint_roll", blueprint_roll())
    page.new_row()
    put("floor_seal", floor_seal())
    put("track_house", track_house())
    put("test_sled", test_sled(0), test_sled(1), frames=2)
    put("shaft_bed", shaft_bed())
    page.new_row()
    put("glass_fence", glass_fence())
    put("plate_launcher", plate_launcher())
    put("fire_buckets", fire_buckets())
    put("oil_drum", oil_drum())
    put("parts_bench", parts_bench())
    put("heavy_crate", heavy_crate())
    put("shards", shards())
    page.new_row()
