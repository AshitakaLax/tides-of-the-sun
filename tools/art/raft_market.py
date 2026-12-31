"""Two shops under one sail: armor made of shells on the left, and the market with its broth on the right.

`make_tiles_shoals_interior.py` puts everything on a page. Coraline Day works in shell because iron rusts and shell
only gets prettier. The arm-wrestling table stands where every customer has to pass it.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from raft_furniture import BAMBOO, BLUE, BOARD, BRASS, DARK, DECK, GLOW, GOLD, INK, LAGOON, MANGO, MINT, PAINT, PAPER, PEARL, PINK, ROPE, ROSE, SAIL, SHALLOW, SWING, TAR, VIOLET, WOOD, sway
from rooms import IRON, STEEL, Room
from tiles import Page

CORAL = RAMP["star_coral"]
LEATHER = RAMP["leather"]
LEAF = RAMP["cay_grass"]


# The sail over both ----------------------------------------------------------------------------------

def swag(kind: str, frame: int) -> np.ndarray:
    """One belly of the great sail, let down along the wall. The wind gets in under it."""
    f = Room(4, 2)
    r = PINK if kind == "pink" else SAIL
    other = SAIL if kind == "pink" else PINK
    img = pixel.new(f.w, f.h)
    breath = (0.0, 0.8, 1.4, 0.7)[frame]
    for x in range(f.w):
        t = (x + 0.5) / f.w
        low = 8 + (13 + breath) * steady.sin(np.pi * t)
        stripe = (x // 8) % 4
        ramp = other if stripe == 1 else r
        for y in range(3, round(float(low))):
            part = (y - 3) / max(1.0, float(low) - 3)
            color = ramp[3] if part < 0.35 else ramp[2] if part < 0.8 else blend(ramp[2], ramp[1], 0.55)
            if x % 8 == 7:
                color = blend(color, ramp[1], 0.45)
            pixel.put(img, x, y, color)
        pixel.put(img, x, round(float(low)) - 1, PAPER[3])
        pixel.put(img, x, round(float(low)), r[1])
    spar = f.paint((0, 0, 64, 3, WOOD[3]), (0, 0, 64, 1, WOOD[4]), (0, 2, 64, 1, WOOD[1]), line=False)
    ties = f.paint(*[(x, 0, 2, 4, ROPE[3]) for x in (0, 15, 31, 47, 62)], *[(x + 1, 1, 1, 3, ROPE[1]) for x in (0, 15, 31, 47, 62)], line=False)
    return f.raw([f.layer(img, line=False), spar, ties])


def mast() -> np.ndarray:
    """The mast that carries the roof. Children were measured on it, and so were some catches."""
    f = Room(2, 5)
    w = WOOD
    pole = f.box(11, 0, 10, 76)
    wood = f.fill((pole, w[2]), (pole & (f.xx < 13), w[4]), (pole & (f.xx >= 13) & (f.xx < 15), w[3]), (pole & (f.xx > 18), w[1]))
    hoops = [f.paint((10, y, 12, 3, IRON[2]), (10, y, 12, 1, IRON[3]), (10, y + 2, 12, 1, IRON[1])) for y in (14, 58)]
    foot = f.merge([f.paint((7, 70, 18, 7, w[2]), (7, 70, 18, 1, w[4]), (7, 76, 18, 1, w[1])), f.paint((9, 66, 14, 5, ROPE[3]), (9, 67, 14, 1, ROPE[1]), (9, 69, 14, 1, ROPE[1]), (9, 66, 14, 1, ROPE[4]))])
    marks = f.paint(*[(15, y, n, 1, c) for y, n, c in ((30, 4, BLUE[1]), (34, 3, PINK[1]), (38, 4, BLUE[1]), (43, 3, PINK[1]), (49, 5, BLUE[1]))], line=False)
    cleat = f.merge([f.paint((8, 24, 16, 2, w[1])), f.fill((f.oval(16, 27, 5, 4) & ~f.oval(16, 27, 3, 2), ROPE[3]), (f.box(13, 22, 6, 5), ROPE[3]), (f.box(13, 23, 6, 1) | f.box(13, 25, 6, 1), ROPE[1]))])
    return f.end([wood, *hoops, foot, marks, cleat], (18, 78, 11, 1.6))


# Coraline Day ----------------------------------------------------------------------------------------

def shell(f: Room, cx: float, cy: float, rx: float, ry: float, r: list[str], ribs: int = 5) -> np.ndarray:
    """A scallop, hinge down."""
    fan = f.oval(cx, cy, rx, ry) & (f.yy < cy + ry * 0.55)
    foot = f.box(round(cx - rx * 0.4), round(cy + ry * 0.4), max(2, round(rx * 0.8)), 2)
    lines = np.zeros_like(fan)
    for k in range(1, ribs):
        lines |= f.stroke((cx, cy + ry * 0.6), (cx - rx + 2 * rx * k / ribs, cy - ry))
    rim = fan & ~f.oval(cx, cy + 1, rx - 1, ry - 0.6)
    return f.fill((foot, r[1]), (fan, r[2]), (fan & (f.xx < cx) & (f.yy < cy + 1), r[3]), (lines & fan, r[1]), (rim, r[4] if len(r) > 4 else r[3]))


def shell_counter() -> np.ndarray:
    """Half a wreck's stern, inlaid by somebody who cannot leave a plain surface alone."""
    f = Room(5, 2)
    p, w = PAINT, WOOD
    front = f.paint((2, 17, 76, 14, p[2]), (2, 17, 76, 2, p[1]), (2, 29, 76, 2, p[1]))
    shells = [shell(f, x, 25, 5, 5, r, 5) for x, r in ((10, ROSE), (24, PEARL), (40, CORAL), (56, PEARL), (70, ROSE))]
    top = f.paint((0, 9, 80, 7, PEARL[2]), (0, 9, 80, 1, PEARL[4]), (0, 15, 80, 1, PEARL[1]), (0, 16, 80, 2, w[1]))
    glint = f.dots([(x, y, c) for x, y, c in ((6, 12, ROSE[2]), (7, 12, ROSE[2]), (18, 11, SHALLOW[2]), (19, 11, SHALLOW[2]), (31, 13, VIOLET[3]), (32, 13, VIOLET[3]), (47, 11, ROSE[2]), (60, 13, SHALLOW[2]), (61, 13, SHALLOW[2]), (74, 12, VIOLET[3]))])
    # A breastplate half done, a mallet as large as a loaf, a pot of rivets.
    plate = f.fill((f.shape([(12, 4), (17, 6), (22, 6), (27, 4), (28, 9), (25, 15), (14, 15), (11, 9)]), LAGOON[2]), (f.shape([(12, 4), (17, 6), (18, 14), (14, 14), (11, 9)]), LAGOON[3]), (f.box(13, 10, 13, 1), LAGOON[1]), (f.box(19, 6, 1, 9), LAGOON[1]))
    mallet = f.merge([f.fill((f.stroke((40, 13), (50, 9)) | f.stroke((40, 14), (50, 10)), w[3])), f.paint((49, 4, 8, 11, w[2]), (49, 4, 8, 2, w[4]), (49, 4, 2, 11, w[3]), (49, 13, 8, 2, w[1]), (49, 7, 8, 1, BRASS[2]))])
    pot = f.drum(67, 6, 4.4, 1.8, 8, "brass", BRASS[4], (4,), "brass")
    return f.end([front, *shells, top, glint, plate, mallet, pot], (41, 31, 38, 1))


def stand_pole(f: Room, cx: int, top: int) -> np.ndarray:
    w = WOOD
    return f.merge([f.paint((cx - 1, top, 3, 44 - top, w[2]), (cx - 1, top, 1, 44 - top, w[4])), f.paint((cx - 6, 43, 13, 3, w[2]), (cx - 6, 43, 13, 1, w[4]), (cx - 6, 45, 13, 1, w[1]))])


def armor(kind: str) -> np.ndarray:
    f = Room(2, 3)
    cx = 16
    if kind == "plate":  # lagoon_plate: large overlapping shells, made for somebody with shoulders
        r = LAGOON
        chest = f.shape([(6, 14), (12, 11), (20, 11), (26, 14), (25, 25), (21, 31), (11, 31), (7, 25)])
        body = f.fill((chest, r[2]), (chest & (f.xx < 14), r[3]), (chest & (f.xx > 23), r[1]))
        rows = f.fill(*[(chest & (f.yy == y), r[1]) for y in (19, 24, 29)], *[(chest & (f.yy == y + 1), r[3]) for y in (19, 24)], line=False)
        sun = f.fill((f.oval(16, 19, 4, 4), BRASS[3]), (f.oval(16, 19, 2.4, 2.4), CORAL[2]), (f.oval(15, 18, 1, 1), CORAL[4]))
        pads = [shell(f, 5.5, 13, 5.4, 5.4, PEARL, 5), shell(f, 26.5, 13, 5.4, 5.4, PEARL, 5)]
        skirt = f.merge([f.paint((x, 31, 6, 7, r[2]), (x, 31, 1, 7, r[3]), (x, 37, 6, 1, r[1])) for x in (10, 16)])
        neck = f.paint((12, 8, 8, 3, LEATHER[2]), (12, 8, 8, 1, LEATHER[3]))
        return f.end([stand_pole(f, cx, 6), skirt, body, rows, sun, *pads, neck], (17, 46, 9, 1.4))
    if kind == "weave":  # pearlweave: threads and small pearls, and a little of the last light in it
        r = PEARL
        coat = f.shape([(10, 11), (22, 11), (26, 17), (22, 20), (22, 26), (25, 39), (7, 39), (10, 26), (10, 20), (6, 17)])
        body = f.fill((coat, r[3]), (coat & (f.xx > 19), r[2]), (coat & (f.xx < 11), r[4]), (coat & ((f.xx + f.yy) % 4 == 0) & (f.yy > 20), blend(r[2], ROSE[2], 0.4)), (coat & ((f.xx - f.yy) % 4 == 0) & (f.yy > 20), blend(r[2], VIOLET[3], 0.5)))
        beads = f.dots([(x, y, "#ffffff") for x, y in ((11, 27), (15, 27), (19, 27), (10, 33), (14, 33), (18, 33), (22, 33), (9, 38), (13, 38), (17, 38), (21, 38))] + [(x + 1, y, ROSE[1]) for x, y in ((11, 27), (15, 27), (19, 27), (10, 33), (14, 33), (18, 33), (22, 33))])
        belt = f.paint((10, 22, 12, 3, SHALLOW[1]), (10, 22, 12, 1, SHALLOW[3]), (15, 22, 3, 3, BRASS[3]))
        neck = f.paint((13, 9, 6, 2, ROSE[2]), (13, 9, 6, 1, ROSE[3]))
        return f.end([stand_pole(f, cx, 5), body, beads, belt, neck], (17, 46, 9, 1.4))
    # lagoon_sunguard: a shield like a small sun that came up out of water
    disc = f.oval(16, 22, 14, 14)
    ring = disc & ~f.oval(16, 22, 11, 11)
    rays = np.zeros_like(disc)
    for k in range(12):
        a = k * np.pi / 6
        rays |= f.stroke((16 + 5 * steady.cos(a), 22 + 5 * steady.sin(a)), (16 + 10 * steady.cos(a), 22 + 10 * steady.sin(a)))
    face = f.fill((disc, BRASS[2]), (ring & (f.xx + f.yy < 34), BRASS[4]), (ring & (f.xx + f.yy > 46), BRASS[1]), (f.oval(16, 22, 11, 11), LAGOON[2]), (f.oval(14, 20, 8, 8), LAGOON[3]), (rays & f.oval(16, 22, 11, 11), BRASS[3]), (f.oval(16, 22, 5, 5), PEARL[3]), (f.oval(15, 21, 3, 3), PEARL[4]))
    easel = f.merge([f.fill((f.stroke((10, 8), (4, 45)) | f.stroke((11, 8), (5, 45)) | f.stroke((21, 8), (27, 45)) | f.stroke((22, 8), (28, 45)), WOOD[2]))])
    ledge = f.paint((5, 36, 22, 3, WOOD[3]), (5, 38, 22, 1, WOOD[1]))
    return f.end([easel, ledge, face], (17, 46, 12, 1.4))


def helmet_shelf() -> np.ndarray:
    """Three helmets. One is taken: the crab was here first and has not been asked to leave."""
    f = Room(3, 2)
    w = WOOD
    shelf = f.paint((1, 21, 46, 3, w[3]), (1, 21, 46, 1, w[4]), (1, 24, 46, 1, w[1]), (5, 25, 2, 4, w[1]), (41, 25, 2, 4, w[1]))
    nautilus = f.fill((f.oval(9, 14, 7, 6.6), ROSE[3]), (f.oval(9, 14, 7, 6.6) & (f.yy > 17), ROSE[2]), (f.oval(6, 12, 2.6, 2.6), ROSE[4]),
                      (f.stroke((10, 8), (8, 20)) | f.stroke((13, 9), (13, 19)) | f.stroke((6, 9), (4, 18)), CORAL[2]), (f.box(9, 16, 8, 5), DARK[1]), (f.box(9, 15, 8, 1), BRASS[3]))
    crab_home = f.fill((f.oval(24, 14, 7.4, 7) & (f.yy < 21), LAGOON[2]), (f.oval(21.6, 11.6, 3, 3), LAGOON[3]), (f.box(18, 13, 12, 5), DARK[0]), (f.box(17, 12, 14, 1), BRASS[3]), (f.box(23, 5, 2, 8), BRASS[2]))
    crab = f.grid(".o...o.\n.k...k.\nooooooo\noOOoooo\n.o.o.o.", {"o": CORAL[1], "O": CORAL[3], "k": "#ffffff"}, 20, 13)
    claw = f.grid("oo.\n.oo\noo.", {"o": CORAL[2]}, 30, 11)
    crest = f.fill((f.oval(39, 15, 6.4, 6), PEARL[2]), (f.oval(37, 13, 3, 3), PEARL[4]), (f.box(37, 15, 9, 6), DARK[1]), (f.box(40, 14, 2, 7), PEARL[3]), (f.box(33, 14, 13, 1), BRASS[3]))
    plume = f.fill((f.oval(38, 6, 5, 3) | f.oval(43, 9, 3, 4), PINK[2]), (f.oval(37, 5, 3, 1.6), PINK[3]))
    return f.end([shelf, nautilus, crab_home, crab, claw, plume, crest])


def giant_clam() -> np.ndarray:
    """It is the till. It closes when a hand is in it that is not hers."""
    f = Room(2, 2)
    inside = f.oval(16, 17, 13, 6)
    lower = f.shape([(3, 18), (29, 18), (28, 25), (22, 30), (10, 30), (4, 25)])
    upper = f.shape([(3, 15), (4, 7), (8, 9), (11, 3), (15, 7), (18, 3), (22, 8), (26, 5), (29, 15)])
    return f.end([f.fill((upper, ROSE[2]), (upper & (f.xx < 13), ROSE[3]), (f.shape([(6, 15), (8, 11), (11, 8), (15, 11), (19, 8), (22, 12), (25, 10), (26, 15)]), PEARL[3])),
                  f.fill((inside, VIOLET[1]), (f.oval(16, 16, 11, 4), VIOLET[2])), f.fill((f.oval(12, 17, 2.4, 1.6), BRASS[3]), (f.oval(17, 18, 2.6, 1.6), BRASS[4]), (f.oval(21, 16.6, 2, 1.4), BRASS[2]), (f.oval(16, 15, 2, 2), PEARL[4])),
                  f.fill((lower, ROSE[2]), (lower & (f.xx < 12), ROSE[3]), (lower & (f.xx > 25), ROSE[1]), (lower & ((f.xx + 1) % 6 == 0), ROSE[1]), (lower & (f.yy < 20), ROSE[4]))], (17, 30, 13, 1.4))


def arm_table() -> np.ndarray:
    """A barrel top on a stump of mast. Two elbows have worn two hollows, one of them much deeper."""
    f = Room(3, 2)
    w = WOOD
    stump = f.paint((18, 17, 12, 13, w[2]), (18, 17, 3, 13, w[3]), (27, 17, 3, 13, w[1]), (17, 24, 14, 2, IRON[2]), (17, 24, 14, 1, IRON[3]))
    top, low = f.oval(24, 11, 21, 8), f.oval(24, 14, 21, 8)
    disc = f.fill((low, w[1]), (low & (f.yy > 19), w[0]), (top, w[3]), (top & (f.yy < 5), w[4]), (top & ((f.yy == 7) | (f.yy == 11) | (f.yy == 15)), w[2]))
    line = f.paint((24, 4, 1, 15, PAPER[4]), line=False)
    pads = f.fill((f.oval(13, 11, 5, 3.4), PINK[1]), (f.oval(13, 10.6, 4.2, 2.6), PINK[2]), (f.oval(36, 11, 5, 3.4), BLUE[1]), (f.oval(36, 10.6, 4.2, 2.6), BLUE[2]), (f.oval(36, 11.4, 2.8, 1.6), blend(BLUE[1], BLUE[0], 0.5)))
    pegs = f.paint((22, 1, 1, 6, BRASS[3]), (26, 1, 1, 6, BRASS[2]), (21, 0, 3, 2, BRASS[4]), (25, 0, 3, 2, BRASS[3]))
    return f.end([stump, disc, line, pads, pegs], (25, 30, 15, 1.6))


def tally_board() -> np.ndarray:
    """CORALINE on the left, and on the right everybody else."""
    f = Room(3, 2)
    slate = "#3a4254"
    board = f.paint((2, 3, 44, 23, WOOD[2]), (2, 3, 44, 1, WOOD[4]), (2, 25, 44, 1, WOOD[1]), (4, 5, 40, 19, slate))
    chalk = "#e9ecec"
    marks = pixel.new(f.w, f.h)
    for row in range(3):
        for group in range(3 if row < 2 else 2):
            x, y = 6 + group * 8, 12 + row * 4
            for k in range(3):
                pixel.rect(marks, x + k * 2, y, 1, 3, chalk)
            for k in range(6):
                pixel.put(marks, x - 1 + k, y + 2 - k // 2, chalk)
    pixel.rect(marks, 32, 6, 1, 17, blend(slate, chalk, 0.5))
    pixel.rect(marks, 37, 13, 4, 3, blend(slate, chalk, 0.12))  # a stroke that was wiped off again
    flex = f.grid("..xx...\n.x..x..\n.x.xxx.\n.xx...x\n.x....x\n..xxxx.", {"x": SAIL[3]}, 7, 5, line=False)
    zero = f.words("0", 36, 18, chalk)
    return f.end([board, f.layer(marks, line=False), flex, zero, f.paint((35, 7, 6, 1, PINK[3]), (35, 9, 4, 1, PINK[3]), line=False)])


# The Tide Market -------------------------------------------------------------------------------------

def basket(f: Room, cx: float, top: int, wide: float, tall: int) -> np.ndarray:
    r = BAMBOO
    body = f.shape([(cx - wide, top), (cx + wide, top), (cx + wide * 0.8, top + tall), (cx - wide * 0.8, top + tall)])
    weave = body & ((((f.xx // 2) + (f.yy // 2)) % 2) == 0)
    return f.fill((body, r[2]), (weave, r[3]), (body & (f.xx > cx + wide * 0.55), r[1]), (body & (f.yy >= top + tall - 1), r[1]), (f.box(round(cx - wide), top, round(wide * 2), 2), r[3]), (f.box(round(cx - wide), top, round(wide * 2), 1), r[4]))


def mangoes(f: Room, spots: tuple[tuple[float, float], ...]) -> list[np.ndarray]:
    out = []
    for k, (x, y) in enumerate(spots):
        body = f.oval(x, y, 3.2, 2.7)
        out.append(f.fill((body, MANGO[2]), (body & (f.xx + f.yy > x + y + 2), MANGO[1]), (body & (f.xx > x) & (f.yy < y), CORAL[2] if k % 2 else MANGO[2]), (f.oval(x - 1, y - 1, 1.2, 0.9), MANGO[4])))
    return out


def driftglass(f: Room, spots: tuple[tuple[float, float, int], ...]) -> list[np.ndarray]:
    colors = (SHALLOW, MINT, BLUE, VIOLET)
    out = []
    for x, y, k in spots:
        r = colors[k % 4]
        body = f.shape([(x - 2.4, y + 1), (x - 1, y - 2), (x + 2, y - 1.6), (x + 2.6, y + 1.4), (x, y + 2.4)])
        out.append(f.fill((body, r[2]), (body & (f.yy < y), r[3]), (f.box(int(x) - 1, int(y) - 1, 1, 1), "#ffffff")))
    return out


def market_counter() -> np.ndarray:
    """Mangoes, driftglass, sun peppers, and at the end the pot. All of it was in the sea or over it this morning."""
    f = Room(6, 2)
    w = WOOD
    front = f.paint((2, 17, 92, 14, blend(DECK[2], DECK[1], 0.35)), (2, 17, 92, 2, w[1]), (2, 30, 92, 1, w[0]))
    crate = [f.paint((x, 18, 21, 11, w[2]), (x, 18, 21, 1, w[3]), (x, 22, 21, 1, w[1]), (x, 26, 21, 1, w[1]), (x, 18, 2, 11, w[3]), (x + 19, 18, 2, 11, w[1])) for x in (4, 27, 50)]
    cloth = pixel.new(f.w, f.h)
    for x in range(73, 93):
        low = 26 + (0, 1, 2, 2, 1, 0)[x % 6]
        for y in range(17, low):
            pixel.put(cloth, x, y, (PINK[2], SAIL[2])[(x // 4) % 2] if y > 18 else PINK[1])
    top = f.paint((0, 9, 96, 7, w[3]), (0, 9, 96, 1, w[4]), (0, 15, 96, 1, w[2]), (0, 16, 96, 2, w[1]))
    one = [basket(f, 13, 8, 10, 8), *mangoes(f, ((6, 7), (12.5, 7.5), (19, 7), (9, 3.6), (16, 3.6)))]
    two = [basket(f, 36, 9, 10, 7), *driftglass(f, ((29, 8, 0), (34, 8.4, 1), (39, 8, 2), (43.6, 8.4, 3), (31.6, 5, 2), (36.6, 4.6, 0), (41, 5, 1)))]
    peppers = []
    for k, x in enumerate((52, 55, 58, 61, 64)):
        peppers.append(f.fill((f.stroke((x, 6), (x - 1, 13)) | f.stroke((x + 1, 6), (x, 12)), (GOLD[2], MANGO[2])[k % 2]), (f.box(x, 5, 2, 1), LEAF[1]), (f.box(x, 7, 1, 3), GOLD[3])))
    tray = f.paint((49, 12, 19, 3, BLUE[2]), (49, 12, 19, 1, BLUE[4]), (49, 14, 19, 1, BLUE[1]))
    pot = f.drum(82, 3, 9, 2.8, 9, "steel", MANGO[2], (7,), "iron")
    broth = f.dots([(78, 3, LEAF[2]), (79, 3, LEAF[2]), (84, 2, MANGO[4]), (86, 4, PAPER[4]), (87, 4, PAPER[4]), (81, 4, MANGO[4])])
    ladle = f.fill((f.stroke((85, 3), (92, -3)), WOOD[4]), (f.stroke((86, 3), (93, -3)), WOOD[2]))
    return f.end([front, *crate, f.layer(cloth, line=False), top, *one, *two, *peppers, tray, pot, broth, ladle], (49, 31, 46, 1))


def broth_steam(frame: int) -> np.ndarray:
    """Storm broth: a whole island comes when the lid is off."""
    f = Room(2, 3)
    img = pixel.new(f.w, f.h)
    bend = (0, 1, 2, 2, 1, 0, -1, -2, -2, -1)
    for k, (x, top) in enumerate(((10, 14), (16, 4), (22, 11))):
        for y in range(46, top, -1):
            age = 46 - y
            if (age + frame * 3 + k * 4) % 12 > 6:
                continue
            dx = bend[((age - frame * 3) // 3 + k * 3) % 10]
            pixel.rect(img, x + dx, y, 2 if y > top + 7 else 1, 1, "#fbf3e2" if age < 20 else "#e4d9cc")
    return img


def mango_baskets() -> np.ndarray:
    f = Room(2, 2)
    back = [basket(f, 22, 12, 8.4, 9), *mangoes(f, ((16.6, 11), (22.4, 11.6), (28, 11), (19.6, 7.6), (25, 7.6)))]
    front = [basket(f, 10, 20, 8.4, 9), *driftglass(f, ((4, 19, 1), (8.6, 19.4, 0), (13, 19, 3), (16.4, 19.4, 2), (6.6, 16, 2), (11, 15.6, 1)))]
    return f.end([*back, *front], (17, 30, 13, 1.4))


def melon_crate() -> np.ndarray:
    """Round things for a floor that is never level: hence the crate."""
    f = Room(2, 2)
    w = WOOD
    balls = []
    for x, y in ((8, 14), (17, 13), (25, 14.4), (12.6, 9), (21, 8.6)):
        b = f.oval(x, y, 4.8, 4.6)
        balls.append(f.fill((b, LEAF[2]), (b & (f.xx > x + 1), LEAF[1]), (b & (((f.xx - int(x)) % 4) == 0), LEAF[3])))
    box = f.paint((3, 17, 27, 13, w[2]), (3, 17, 27, 1, w[4]), (3, 21, 27, 1, w[1]), (3, 25, 27, 1, w[1]), (3, 17, 3, 13, w[3]), (27, 17, 3, 13, w[1]))
    return f.end([*balls, box, f.paint((12, 18, 9, 7, PAPER[3]), (14, 20, 5, 1, INK), (14, 22, 3, 1, INK), (12, 24, 9, 1, PAPER[1]))], (17, 30, 14, 1.4))


def net_floats(frame: int) -> np.ndarray:
    """Floats of blown glass from nets that broke long ago. They clink when a boat comes in."""
    f = Room(3, 3)
    layers = []
    rope = pixel.new(f.w, f.h)
    for k, (x, y, size, r) in enumerate(((8, 15, 6, SHALLOW), (22, 24, 7.4, BLUE), (37, 13, 6, MINT), (33, 34, 4.4, VIOLET), (11, 34, 5, SAIL))):
        dx = SWING[(frame + k) % 4]
        for sy in range(0, int(y - size)):
            pixel.put(rope, x + (dx if sy > (y - size) / 2 else 0), sy, ROPE[2])
        x += dx
        ball = f.oval(x + 0.5, y, size, size)
        layers.append(f.fill((ball, r[2]), (ball & ~f.oval(x - 0.5, y - 1, size - 1, size - 1), r[1]), (f.oval(x - size * 0.3, y - size * 0.3, size * 0.4, size * 0.36), r[4]), (f.oval(x + size * 0.3, y + size * 0.4, size * 0.3, size * 0.24), r[3]),
                             (ball & (((f.xx + f.yy - int(x) - int(y)) % 7 == 0) | ((f.xx - f.yy - int(x) + int(y)) % 7 == 0)), blend(ROPE[2], r[2], 0.35))))
        layers.append(f.paint((int(x) - 1, round(y - size) - 1, 3, 2, ROPE[3])))
    return f.raw([f.layer(rope, line=False), f.end(layers)])


def fish_line(frame: int) -> np.ndarray:
    """Dried fish, sorted by the expression on their faces."""
    f = Room(3, 2)
    layers = [f.paint((1, 4, 46, 2, WOOD[3]), (1, 4, 46, 1, WOOD[4]))]
    for k, x in enumerate((3, 12, 21, 30, 39)):
        r = (BLUE, SAIL, PINK, BLUE, SAIL)[k]
        dx = SWING[(frame + k) % 4]
        body = f.oval(x + 2.5 + dx, 16, 2.8, 5.6)
        tail = f.shape([(x + dx, 8), (x + 5 + dx, 8), (x + 2.5 + dx, 12)])
        layers.append(f.paint((x + 2, 5, 1, 3, ROPE[2]), line=False))
        layers.append(f.fill((tail, r[1]), (body, r[2]), (body & (f.xx < x + 2 + dx), r[3]), (f.box(x + 1 + dx, 18, 1, 1) | f.box(x + 3 + dx, 18, 1, 1), INK), (f.box(x + 2 + dx, 20 + (k == 2), 1, 1), r[0])))
        if k == 3:  # one looks as if it had just been told something
            layers.append(f.dots([(x + dx, 17, INK), (x + 4 + dx, 17, INK)]))
    return f.end(layers)


def scale(frame: int) -> np.ndarray:
    """The weights are stones. Everybody agreed on them once, on one afternoon, and nobody has moved since."""
    f = Room(2, 3)
    b = BRASS
    tip = (0, 1, 0, 0)[frame]
    table = f.merge([f.paint((3, 31, 26, 4, WOOD[3]), (3, 31, 26, 1, WOOD[4]), (3, 34, 26, 1, WOOD[1]), (5, 35, 3, 11, WOOD[2]), (24, 35, 3, 11, WOOD[1]), (5, 41, 22, 2, WOOD[1]))])
    post = f.paint((15, 9, 2, 21, b[3]), (16, 9, 1, 21, b[1]), (11, 28, 10, 3, b[2]), (11, 28, 10, 1, b[4]), (14, 6, 4, 4, b[4]))
    arm = f.fill((f.stroke((4, 10 + tip), (28, 10 - tip)), b[2]), (f.stroke((4, 9 + tip), (28, 9 - tip)), b[4]))
    pans = []
    for x, y in ((5, 21 + tip), (27, 21 - tip)):
        pans.append(f.fill((f.stroke((x, y - 11), (x - 4, y)) | f.stroke((x, y - 11), (x + 4, y)), b[1]), line=False))
        pans.append(f.paint((x - 5, y, 10, 2, b[3]), (x - 4, y + 2, 8, 1, b[1])))
    stones = f.fill((f.oval(27, 18.6 - tip, 3.4, 2.4), IRON[3]), (f.oval(26, 17.8 - tip, 1.4, 1), PEARL[1]))
    fruit = mangoes(f, ((5, 18.6 + tip),))
    more = f.fill((f.oval(9, 29.6, 2.6, 1.8), IRON[2]), (f.oval(23, 29.4, 3, 2), IRON[2]), (f.oval(22, 28.6, 1.4, 0.9), IRON[3]))
    return f.end([table, post, arm, *pans, stones, *fruit, more], (17, 46, 13, 1.4))


def bowls_shelf() -> np.ndarray:
    """Bowls for the broth. Come back with it when it is empty, says the sign; or come back anyway."""
    f = Room(3, 2)
    w = WOOD
    shelf = f.paint((1, 11, 46, 2, w[3]), (1, 11, 46, 1, w[4]), (1, 24, 46, 2, w[3]), (1, 24, 46, 1, w[4]), (2, 5, 2, 23, w[2]), (44, 5, 2, 23, w[1]))
    bowls = []
    for k, (x, y, n, r) in enumerate(((6, 11, 3, BLUE), (16, 11, 2, PINK), (26, 11, 3, MINT), (6, 24, 2, SAIL), (16, 24, 4, BLUE))):
        for j in range(n):
            bowls.append(f.paint((x, y - 3 - j * 2, 8, 2, r[2]), (x + 1, y - 1 - j * 2, 6, 1, r[1]), (x, y - 3 - j * 2, 8, 1, r[4])))
    jars = [f.paint((x, 16, 6, 8, r[2]), (x, 16, 2, 8, r[3]), (x + 5, 16, 1, 8, r[1]), (x, 14, 6, 2, w[1])) for x, r in ((28, MANGO), (36, LEAF))]
    duck = f.grid("..yy...\n.oyky..\n..yy..y\n.yyyyyy\n.yyyyy.", {"y": GOLD[2], "o": MANGO[1], "k": INK}, 36, 6)
    return f.end([shelf, *bowls, *jars, duck])


def furnish(page: Page) -> None:
    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1) -> None:
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)

    put("sail_swag", *[swag(c, k) for c in ("pink", "yellow") for k in range(4)], states=["pink", "yellow"], frames=4)
    page.new_row()
    put("mast", mast())
    put("lagoon_plate", armor("plate"))
    put("pearlweave", armor("weave"))
    put("sunguard", armor("shield"))
    put("giant_clam", giant_clam())
    put("arm_table", arm_table())
    put("tally_board", tally_board())
    page.new_row()
    put("helmet_shelf", helmet_shelf())
    put("shell_counter", shell_counter())
    put("market_counter", market_counter())
    page.new_row()
    put("broth_steam", *[broth_steam(k) for k in range(4)], frames=4)
    put("mango_baskets", mango_baskets())
    put("melon_crate", melon_crate())
    page.new_row()
    put("net_floats", *[net_floats(k) for k in range(4)], frames=4)
    page.new_row()
    put("fish_line", *[fish_line(k) for k in range(4)], frames=4)
    page.new_row()
    put("market_scale", *[scale(k) for k in range(4)], frames=4)
    put("bowls_shelf", bowls_shelf())
