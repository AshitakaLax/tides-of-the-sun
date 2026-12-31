"""What stands on the rafts of Driftlight: the stage and three of its quartet, stalls, gardens, hens, boats, the crane
of the diving bell, and benches with a view. The houses are in `driftlight_houses.py`, all lanterns in
`driftlight_lanterns.py`.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
import walker
from driftlight_houses import DRIFT, ORDER, GOLD, HEMP, PAPER, PINK, RING, WOOD, YELLOW, by_lamplight, post, ridge, sail_roof, spill
from houses import blend
from make_tiles_gullrest import tint
from shipwright import GULL_CALL, GULL_SIT, GULL_STAND, LINE, RAMP, Yard, chance, crown, ground_shadow, gull
from tiles import T

WATER, GREEN, IRON = RAMP["eye_blue"], RAMP["leaf"], RAMP["iron"]
keys = palette.keys


def ripples(img: np.ndarray, x0: int, x1: int, y: int, frame: int) -> None:
    """Where a hull meets the sea."""
    for x in range(x0, x1):
        if (x + frame * 2) % 7 < 4:
            pixel.put(img, x, y, WATER[4])
        elif (x + frame) % 3:
            pixel.put(img, x, y, WATER[3])


# Stage ---------------------------------------------------------------------------------------------

def stage() -> Yard:
    """A stage with a shell of sailcloth behind it, which throws the waltz across the Eye."""
    f = Yard(9, 7)
    cx, foot = 72, 74
    dx, dy = f.xx + 0.5 - cx, f.yy + 0.5 - foot
    far = steady.hypot(dx / 62, dy / 66)
    turn = steady.arctan2(-dy, dx) / 3.14159265 * 9
    n = np.floor(turn).astype(int)
    q = turn - n
    shell = pixel.new(f.w, f.h)
    mask = (dy < 0) & (far < 1 - 0.06 * (2 * q - 1) ** 2)
    value = 0.75 - far * 0.35 + q * 0.42 - (dx / 62) * 0.22 + (chance(f.xx // 3, f.yy // 2, 4) / 255 - 0.5) * 0.08
    for k in range(9):
        r = PINK if k % 2 else YELLOW
        here = mask & (n == k)
        for low, shade in ((-9.0, r[1]), (0.34, blend(r[2], r[1], 0.5)), (0.48, r[2]), (0.66, blend(r[2], r[3], 0.55)), (0.8, r[3]), (0.95, r[4])):
            pixel.paint(shell, here & (value >= low), shade)
        seam = here & (q * far * 62 * 0.35 < 1) & (k > 0)
        pixel.paint(shell, seam, r[1])
    pixel.paint(shell, mask & (far > 0.93) & (far < 0.97), HEMP[2])
    pixel.paint(shell, mask & (far < 0.2), WOOD[1])
    floor, skirt = f.box(6, 74, 132, 20), f.box(6, 94, 132, 13)
    top, front = pixel.new(f.w, f.h), pixel.new(f.w, f.h)
    pixel.paint(top, floor, DRIFT[3])
    pixel.paint(top, floor & ((f.yy - 74) % 5 == 4), DRIFT[2])
    pixel.paint(top, floor & ((f.xx + (f.yy - 74) // 5 * 31) % 47 == 0), DRIFT[1])
    pixel.paint(top, floor & (f.yy == 74), DRIFT[4])
    pixel.paint(front, skirt, WOOD[1])
    pixel.paint(front, skirt & (f.xx % 8 == 0), WOOD[0])
    pixel.paint(front, skirt & (f.yy == 94), DRIFT[4])
    pixel.paint(front, skirt & (f.yy == 95), DRIFT[2])
    swag = pixel.new(f.w, f.h)
    for i in range(11):
        x = 6 + i * 12
        r = PINK if i % 2 else YELLOW
        half = f.box(x, 96, 12, 8) & (((f.xx + 0.5 - x - 6) / 6) ** 2 + ((f.yy - 96) / 8) ** 2 <= 1)
        pixel.paint(swag, half, r[2])
        pixel.paint(swag, half & (f.xx < x + 5), r[3])
    foots = pixel.new(f.w, f.h)
    for i in range(6):  # paper cups with a light in each
        x = 15 + i * 22
        pixel.rect(foots, x, 90, 5, 4, PAPER[2])
        pixel.rect(foots, x, 90, 1, 4, PAPER[3])
        pixel.rect(foots, x + 1, 93, 4, 1, PAPER[1])
        pixel.rect(f.glow, x, 90, 5, 4, GOLD[2])
        pixel.rect(f.glow, x + 1, 90, 3, 3, GOLD[4])
        pixel.rect(f.glow, x, 89, 5, 1, GOLD[1])
    f.picture = ground_shadow(f.done([f.layer(shell), post(f, 9, 40, 76, 3.4), post(f, 135, 40, 76, 3.4), f.layer(top), f.layer(front), f.layer(swag), f.layer(foots),
                                      f.grid("344443\n222222\n122221\n122221\n.1111.", keys(**{"01234": "star_driftwood"}), 124, 79), f.steps(108, 98, 18, "star_driftwood")]), 74, 109, 66, 2.6)
    # The footlights fall on the boards and high into the shell.
    rank = (ORDER[f.yy % 4, f.xx % 4] + 0.5) / 16
    lit = (f.picture[..., 3] == 255) & (f.glow[..., 3] == 0) & (f.yy < 96) & (f.xx > 11) & (f.xx < 133)
    strong = 1.25 - steady.hypot(dx / 60, (f.yy - 88) / 74)
    for part, pic in ((lit & (strong * 1.9 > rank), by_lamplight(f.picture, (0.58, 0.52, 0.62))), (lit & ((strong - 0.35) * 1.9 > rank), by_lamplight(f.picture, (0.84, 0.68, 0.58)))):
        f.glow[part] = pic[part]
    return f


HAIR = {"down": """
.....eeddee.....
...edeffeeded...
..eeffeeeeeded..
..efeeeeeeeeed..
..eeddddddddee..
..edbbbbbbbbde..
..dbXbbbbbXbad..
..dbXbbbbbXbad..
...bbbbabbbba...
...cbbMMMbbba...
....cbbbbbba....
.....bbbbba.....
""", "left": """
.....eeddee.....
...edeffeeedd...
..eeffeeeeeeed..
..efeeeeeeeeed..
..ddddeeeeeeed..
..bbbbdeeeeeed..
.bbXbbbddeeeed..
.bbXbbbabdeed...
.bbbbbbabeedd...
..MMbbbbbbed....
..bbbbbbbba.....
....bbbbaa......
"""}
HAIR["right"] = "\n".join(row[::-1] for row in HAIR["left"].strip("\n").split("\n"))
HAIR["up"] = HAIR["down"]
BASS = """
.....w.....
.....w.....
.....w.....
.....w.....
...xxwww...
..xwwtwwv..
..xwwtwwv..
...wwtwv...
...wwtwv...
..xwwtwwv..
.xwwvtvwwv.
.xwwwtwwwv.
.xwwwtwwwv.
..wwstsvv..
...vvvvv...
.....s.....
"""
FIDDLE = """
...........
.......wwvv
xww..wwvv..
xwwwwwtt...
wwwwwwv....
.wvvwv.....
"""


def _cousin(facing: str, bob: int, **ramps: str) -> np.ndarray:
    """One of the quartet, without an instrument. They are all cousins, and one can see it."""
    ink = walker.colors(hair="hair_brown", skin="skin", third="blue", **ramps)
    return pixel.stack([walker.part(walker.TROUSERS["front" if facing == "down" else "side"][0], ink, foot=True), walker.part(walker.SHIRT[facing], ink, dy=14, line=True),
                        walker.part(HAIR[facing], ink, dy=2 + bob, line=True)], LINE)


def quartet(playing: bool, frame: int) -> np.ndarray:
    """Three of the four cousins: a bass, a squeezebox and a fiddle. They stand on the boards of the stage, so
    the picture has the height of its front below them."""
    f = Yard(7, 4)
    img = pixel.new(f.w, f.h)
    beat = frame if playing else 0
    late = 1 - frame if playing else 0
    ink = walker.colors(wood="wood", metal="canvas")

    def place(one: np.ndarray, x: int, y: int) -> None:
        pixel.over(img, one, x, y)

    # The bass is taller than the one who plays it.
    place(_cousin("down", beat, main="paint_teal", second="cream"), 12, 23)
    bass = pixel.new(16, 20)
    pixel.grid(bass, 2, 1, BASS, ink)
    place(pixel.outline(bass, LINE), 18, 26)
    bow = pixel.new(f.w, f.h)
    slide = (0, 4)[frame] if playing else 7
    pixel.rect(bow, 14 + slide, 38 if playing else 42, 12, 1, DRIFT[4])
    pixel.rect(bow, 14 + slide, 39 if playing else 43, 12, 1, WOOD[1])
    pixel.over(img, bow, 0, 0)
    # The squeezebox.
    place(_cousin("down", late, main="star_sail_pink", second="cream"), 48, 23)
    open_ = (0, 4)[frame] if playing else 0
    box = pixel.new(26, 9)
    pixel.rect(box, 6 - open_ // 2, 1, 4, 7, RAMP["paint_teal"][2])
    pixel.rect(box, 16 + open_ // 2, 1, 4, 7, RAMP["paint_teal"][1])
    pixel.rect(box, 6 - open_ // 2, 1, 1, 7, RAMP["paint_teal"][3])
    for k in range(10 - open_ // 2, 16 + open_ // 2):
        pixel.rect(box, k, 1, 1, 7, RAMP["cream"][3] if (k + open_) % 2 else RAMP["cream"][1])
    place(pixel.outline(box, LINE), 43, 38)
    # The fiddle, played by the smallest.
    place(_cousin("left", beat, main="coral_gold", second="cream"), 84, 23)
    violin = pixel.new(16, 9)
    pixel.grid(violin, 2, 1, "\n".join(row[::-1] for row in FIDDLE.strip("\n").split("\n")), ink)
    place(pixel.outline(violin, LINE), 74, 34 if playing else 39)
    if playing:
        up = (0, 2)[frame]
        for k in range(11):
            pixel.put(img, 74 + k, 33 + up + k // 3, DRIFT[4])
            pixel.put(img, 74 + k, 34 + up + k // 3, WOOD[1])
    return np.vstack([img[4:], pixel.new(f.w, 4)])


# The bell's crane ----------------------------------------------------------------------------------

def bell_crane() -> np.ndarray:
    """Two spars and a beam that hold the diving bell over the Eye. The bell itself is a picture of its own."""
    f = Yard(7, 7)
    wheel = pixel.disc(f.w, f.h, 96, 26, 5.5)
    pulley = pixel.new(f.w, f.h)
    pixel.paint(pulley, wheel, RAMP["brass"][2])
    pixel.paint(pulley, wheel & (f.xx + f.yy < 120), RAMP["brass"][3])
    pixel.paint(pulley, pixel.disc(f.w, f.h, 96, 26, 2), IRON[1])
    return ground_shadow(f.done([
        f.rope((14, 106), (50, 13), 0, thick=True), f.limb([(48, 107), (48, 12)], [7, 5.4], "star_driftwood", lit=2, dark=2), f.limb([(49, 56), (84, 22)], [3.6, 3.4], "star_driftwood"),
        f.limb([(38, 22), (102, 18)], [5.4, 4.6], "star_driftwood", lit=1, dark=2), *[f.limb([(x, y - 3), (x + 1, y + 3)], [2.6, 2.6], "canvas") for x, y in ((46, 21), (50, 21), (83, 20), (87, 20))],
        f.limb([(44, 84), (52, 84)], [2.4, 2.4], "canvas"), f.limb([(44, 88), (52, 88)], [2.4, 2.4], "canvas"), f.rope((52, 13), (96, 17), 0),
        f.layer(pulley), f.rope((92, 27), (92, 60), 0, thick=True), f.rope((99, 27), (99, 60), 0, thick=True), f.rope((92, 24), (50, 46), 3),
        f.patch(40, 96, 17, 12, "star_driftwood", "iron"), f.cloth([(48, 11), (48, 2), (62, 6)], "star_sail_pink"), post(f, 48, 1, 12, 2)]), 50, 109, 14, 2)


# Stalls --------------------------------------------------------------------------------------------

MUG = "2333.\n12223\n12223\n1222.\n.11.."
KETTLE = "....22....\n..344432..\n.34443221.\n3444322211\n344432221.\n.23322211.\n..111111.."


def stall(kind: str) -> Yard:
    """A stall under a sail: `towels` is always there, the others only on Lantern Night."""
    wide = 5 if kind == "towels" else 4
    f = Yard(wide, 5)
    w = f.w
    ramps = {"towels": ("star_sail_pink", "pearl_shell"), "sweets": ("star_sail_yellow", "star_sail_pink"), "names": ("star_sail_yellow",), "rings": ("star_shallow", "star_sail_yellow")}[kind]
    board = "star_driftwood" if kind != "names" else "raft_brown"
    goods = pixel.new(f.w, f.h)
    parts: list[np.ndarray] = []
    back = pixel.new(f.w, f.h)
    pixel.paint(back, f.box(8, 26, w - 16, 28), WOOD[0])
    area = f.box(9, 32, w - 18, 21)
    far = np.abs((f.xx + 0.5) / w - 0.5) * 2
    for low, shade in ((0.0, GOLD[2]), (0.3, blend(GOLD[2], GOLD[1], 0.5)), (0.55, GOLD[1]), (0.78, blend(GOLD[1], GOLD[0], 0.6))):
        pixel.paint(f.glow, area & (far >= low), shade)
    if kind == "towels":
        for i, ramp in enumerate(("star_sail_pink", "star_shallow", "star_sail_yellow", "star_violet", "cream")):  # folded towels
            r = RAMP[ramp]
            pixel.rect(goods, 10, 52 - i * 4, 17, 4, r[2])
            pixel.rect(goods, 10, 52 - i * 4, 17, 1, r[3])
            pixel.rect(goods, 10, 55 - i * 4, 17, 1, r[1])
        parts += [f.grid(KETTLE, keys(**{"01234": "brass"}), 33, 45)]
        parts += [f.grid(MUG, keys(**{"0123": ramp}), x, 48) for x, ramp in ((47, "cream"), (54, "star_coral"), (61, "star_shallow"))]
        cloth = [f.drape([(56, 58), (70, 58), (71, 73), (55, 73)], "star_shallow", 2, 1)]
    elif kind == "sweets":
        for i in range(12):  # sugared shells and mango on sticks
            r = RAMP[("coral_pink", "coral_gold", "star_glow", "star_violet")[i % 4]]
            x, y = 10 + i % 6 * 8, 51 - i // 6 * 7
            pixel.rect(goods, x, y - 3, 5, 5, r[2])
            pixel.rect(goods, x, y - 3, 4, 1, r[3])
            pixel.rect(goods, x + 2, y + 2, 1, 3, HEMP[3])
        cloth = [f.drape([(12, 58), (52, 58), (52, 68), (12, 68)], "star_sail_yellow", 4, 2)]
    elif kind == "names":
        for i in range(5):  # sheets of paper, brushes and a pot of ink
            r = RAMP[("paper_gold", "paper_pink", "paper_blue", "paper_violet", "paper_green")[i]]
            x, y = 9 + i * 9, 50 - i % 2 * 2
            pixel.rect(goods, x, y, 8, 6, r[3])
            pixel.rect(goods, x, y + 5, 8, 1, r[1])
            pixel.rect(goods, x + 2, y + 2, 4, 1, WOOD[0])
        parts += [f.grid("k..k.k\n.v.v.v\n.v.v.v\n333333\n122221\n.1111.", {"k": WOOD[0], "v": DRIFT[4]} | keys(**{"0123": "star_violet"}), 46, 40)]
        cloth = [f.patch(18, 60, 28, 11, "cream")]
        for k, wide_ in ((63, 18), (66, 22)):
            pixel.rect(cloth[0], 22, k, wide_, 1, WOOD[2])
    else:
        for i in range(3):  # rings to throw over three bottles
            r = RAMP[("star_violet", "star_shallow", "star_coral")[i]]
            x = 14 + i * 14
            pixel.rect(goods, x, 45, 5, 10, r[2])
            pixel.rect(goods, x, 45, 1, 10, r[3])
            pixel.rect(goods, x + 1, 41, 3, 4, r[1])
        parts += [f.grid(RING, keys(**{"0123": "coral_gold"}), 27, 40), f.grid(RING, keys(**{"0123": "coral_pink"}), 49, 49)]
        cloth = [f.drape([(12, 58), (52, 58), (52, 70), (12, 70)], "star_shallow", 4, 3)]
    f.glow[(goods[..., 3] > 0)] = 0
    for one in parts:
        f.glow[one[..., 3] > 0] = 0
    counter = f.patch(6, 55, w - 12, 5, board)
    front = f.planks([(8, 59), (w - 8, 59), (w - 8, 77), (8, 77)], board, 2, 6)
    roof = sail_roof(f, (12, w - 12, 9), (1, w - 1, 29), 6 if wide == 5 else 4, ramps, 3, {"towels": 3, "sweets": 2, "names": 1, "rings": 0}[kind], False)
    f.picture = ground_shadow(f.done([f.layer(back), f.layer(goods), *parts, front, *cloth, counter, post(f, 6, 26, 77, 3), post(f, w - 7, 26, 77, 3), roof, ridge(f, 11, w - 11, 9.5)]), w / 2 + 2, 77.6, w / 2 - 4, 2)
    spill(f, 7)
    return f


def names_line(frame: int) -> np.ndarray:
    """Slips of paper with names on a line between two posts. One can see that something is written, not what."""
    f = Yard(5, 3)
    img = pixel.new(f.w, f.h)
    line = [5 + round(20 * (x / 79) * (1 - x / 79)) for x in range(80)]
    for i, name in enumerate(("gold", "pink", "blue", "gold", "violet", "green", "gold", "pink")):
        x = 9 + i * 8
        p = RAMP["paper_" + name]
        lean = int((frame + i) % 4 in (1, 2))
        for k in range(13):
            dx = lean if k > 5 else 0
            pixel.rect(img, x + dx, line[x] + 1 + k, 4, 1, p[3] if k < 10 else p[2])
            pixel.put(img, x + 4 + dx, line[x] + 1 + k, p[1])
            if k in (3, 5, 7, 9):
                pixel.rect(img, x + 1 + dx, line[x] + 1 + k, 1 + (i * 3 + k) % 3, 1, WOOD[1])
    return ground_shadow(f.done([post(f, 3, 2, 45, 3), post(f, 76, 2, 45, 3), f.rope((3, 5), (76, 5), 5), img]), 42, 46, 36, 1.2)


def garland() -> np.ndarray:
    """Flowers from the raft gardens on a string, from mast to mast."""
    img = pixel.new(8 * T, 2 * T)
    for x in range(128):
        y = 4 + round(40 * (x / 127) * (1 - x / 127))
        pixel.put(img, x, y, GREEN[1])
        pixel.put(img, x, y + 1, GREEN[2] if (x * 7) % 5 < 3 else GREEN[3])
        pixel.put(img, x, y + 2, GREEN[1] if x % 4 else GREEN[2])
        if x % 5 == 2:
            pixel.put(img, x, y - 1, GREEN[2])
        if x % 5 == 4:
            pixel.put(img, x, y + 3, GREEN[2])
    for i, x in enumerate(range(5, 126, 9)):
        y = 4 + round(40 * (x / 127) * (1 - x / 127)) + i % 2
        r = RAMP[("coral_pink", "coral_gold", "star_violet", "pearl_shell")[i % 4]]
        pixel.grid(img, x - 2, y - 1, ".33.\n3223\n2112\n.22.", {"1": YELLOW[1], "2": r[2], "3": r[3]})
    return img


def pennants(frame: int) -> np.ndarray:
    """Little flags cut from old sails, from mast to mast."""
    img = pixel.new(6 * T, 2 * T)
    for x in range(96):
        y = 3 + round(26 * (x / 95) * (1 - x / 95))
        pixel.put(img, x, y, HEMP[2] if x % 3 else HEMP[1])
        k = (x - 3) % 10
        if x > 2 and k < 7 and x < 92:
            r = (PINK, YELLOW, RAMP["star_shallow"], YELLOW)[(x - 3) // 10 % 4]
            deep = 8 - abs(k - 3) * 2 + ((frame + (x - 3) // 10) % 4 == 1)
            for j in range(max(deep, 1)):
                pixel.put(img, x, y + 1 + j, r[3] if k < 2 else r[2] if k < 5 else r[1])
    return img


def name_board() -> np.ndarray:
    """The board where names are collected before the lanterns are folded."""
    f = Yard(3, 3)
    img = pixel.new(f.w, f.h)
    for i in range(14):
        p = RAMP["paper_" + ("gold", "pink", "blue", "violet", "green")[(i * 3) % 5]]
        x, y = 7 + i % 5 * 7 + (i // 5) % 2, 9 + i // 5 * 8 + (i * 5) % 3
        pixel.rect(img, x, y, 6, 6, p[3])
        pixel.rect(img, x, y + 5, 6, 1, p[1])
        pixel.rect(img, x + 1, y + 2, 2 + i % 3, 1, WOOD[1])
        pixel.put(img, x + 2, y, RAMP["star_coral"][1])
    return ground_shadow(f.done([post(f, 8, 32, 46, 3), post(f, 40, 32, 46, 3), f.patch(3, 6, 42, 30, "raft_brown", "brass"), img, f.beam([(1, 6), (24, 3), (47, 6)], 3, "star_driftwood")]), 26, 46, 20, 1.6)


# Gardens and hens ----------------------------------------------------------------------------------

def garden(kind: int) -> np.ndarray:
    """A bed of three by three tiles, on the green of a raft."""
    f = Yard(3, 3)
    img = pixel.new(f.w, f.h)
    soil = RAMP["raft_brown"]
    for row, y in enumerate((16, 29, 42)):
        for x in range(4, 44):
            pixel.rect(img, x, y, 1, 3, soil[1] if (x * 7 + row) % 5 else soil[0])
            pixel.put(img, x, y, soil[2] if x % 3 else soil[1])
        for i in range(5):
            x = 5 + i * 8
            if (kind, row) in ((0, 0), (0, 2)):  # cabbages
                pixel.grid(img, x, y - 5, ".2332.\n233322\n323221\n232211\n.2111.", {"1": GREEN[1], "2": GREEN[2], "3": GREEN[3]})
            elif (kind, row) == (0, 1):  # carrots
                pixel.grid(img, x, y - 6, "3.3.3.\n.323..\n3.2.3.\n.121..\n..o...\n..O...", {"1": GREEN[1], "2": GREEN[2], "3": GREEN[3], "o": RAMP["coral_gold"][2], "O": RAMP["coral_gold"][1]})
            elif (kind, row) in ((1, 0), (1, 1)):  # tomatoes on sticks
                pixel.rect(img, x + 2, y - 12, 1, 14, DRIFT[3])
                pixel.grid(img, x, y - 11, ".232.\n23322\n.2r21\n23221\n.r222\n22121\n.1r1.\n..1..", {"1": GREEN[1], "2": GREEN[2], "3": GREEN[3], "r": RAMP["star_coral"][2]})
            else:  # berries under straw
                pixel.grid(img, x, y - 3, ".23.2.\n2332r2\n1r2121\n.1.1..", {"1": GREEN[1], "2": GREEN[2], "3": GREEN[3], "r": RAMP["coral_pink"][2]})
    return pixel.outline(img, LINE)


def boat_bed() -> np.ndarray:
    """A rowboat full of earth and flowers."""
    f = Yard(3, 2)
    head = crown(f.w, f.h, [(12, 11, 5), (22, 9, 6), (33, 10, 5.4), (28, 13, 5), (17, 13, 5)], "leaf", 17)
    blooms = f.dots([(x, y, RAMP[ramp][k]) for x, y, ramp in ((10, 9, "coral_pink"), (17, 7, "coral_gold"), (23, 5, "star_violet"), (28, 9, "coral_pink"), (34, 7, "coral_gold"), (21, 11, "cream"), (37, 11, "star_violet"), (14, 12, "coral_gold"))
                     for x, y, k in ((x, y, 3), (x + 1, y, 2), (x, y + 1, 2), (x + 1, y + 1, 1))])
    hull = f.hull_side([(2, 13), (12, 17), (24, 18), (36, 17), (46, 12)], [(8, 27), (24, 29), (40, 27)], 3, "star_driftwood", 71)
    tint(hull, f.yy < 21, "paint_teal", 220)
    return ground_shadow(f.done([pixel.inner_line(head, LINE), blooms, hull, f.beam([(1, 13), (12, 17), (24, 18), (36, 17), (47, 12)], 2.4, "bleached")]), 26, 29.6, 19, 1.6)


def tub_tree() -> np.ndarray:
    """A lemon tree in half a barrel. It has never stood on land."""
    f = Yard(3, 4)
    head = crown(f.w, f.h, [(24, 14, 10), (15, 20, 8.4), (33, 20, 8.6), (24, 25, 9)], "leaf", 23)
    fruit = f.dots([(x + a, y + b, YELLOW[k]) for x, y in ((14, 17), (22, 11), (31, 16), (19, 25), (28, 26), (36, 22)) for a, b, k in ((0, 0, 4), (1, 0, 3), (0, 1, 3), (1, 1, 2), (0, 2, 2), (1, 2, 1))])
    return ground_shadow(f.done([f.limb([(24, 50), (24, 30)], [4, 3], "wood"), pixel.inner_line(head, LINE), fruit,
                                 f.grid("33333333333333\n.iiiiiiiiiiii.\n.232222222211.\n.232222222211.\n.IIIIIIIIIIII.\n.232222222211.\n..2222222211..", keys(**{"0123": "raft_brown"}) | {"i": IRON[1], "I": IRON[2]}, 17, 50)]), 26, 60, 12, 2)


HENS = ("""
..r.......
.wwr......
ywkw...ww.
.wwwwwwWw.
.rwWWWWww.
..wwwwws..
...y..y...
""", """
..........
.......ww.
..wwwwwWw.
.wwWWWWww.
rwkwwwws..
.yw.y..y..
..........
""")


def hens(frame: int) -> np.ndarray:
    """Three hens who think a raft is a perfectly good farm."""
    img = pixel.new(3 * T, 2 * T)
    inks = ({"w": "#fffaf0", "W": "#e2dcd6", "s": "#b9b2b4", "r": "#d2604f", "y": "#e8a03a", "k": "#333650"},
            {"w": RAMP["roof"][2], "W": RAMP["roof"][3], "s": RAMP["roof"][1], "r": "#d2604f", "y": "#e8a03a", "k": "#2f1b2e"},
            {"w": WOOD[2], "W": WOOD[3], "s": WOOD[1], "r": "#d2604f", "y": "#e8a03a", "k": "#2f1b2e"})
    for i, (x, y, right) in enumerate(((3, 6, False), (31, 9, True), (17, 19, False))):
        peck = (frame + i) % 4 == 1
        one = pixel.new(16, 12)
        pixel.grid(one, 2, 2, HENS[1 if peck else 0], inks[i])
        one = pixel.outline(one, LINE, "#4d3c3c")
        pixel.over(img, pixel.flip(one) if right else one, x, y)
    return img


def hen_coop() -> np.ndarray:
    """A hen coop in the wheelhouse of a very small boat."""
    f = Yard(3, 3)
    wall = f.planks([(8, 20), (40, 20), (40, 40), (8, 40)], "star_driftwood", 4, 4)
    door = pixel.new(f.w, f.h)
    pixel.rect(door, 13, 27, 10, 13, "#3a2a30")
    pixel.rect(door, 28, 26, 9, 8, "#3a2a30")
    for x in (29, 31, 33, 35):
        pixel.rect(door, x, 26, 1, 8, DRIFT[3])
    ramp = f.limb([(18, 40), (10, 46)], [5, 5], "raft_brown")
    return ground_shadow(f.done([f.stilts(6, 42, 39, [8, 37], "star_driftwood"), wall, door, hen_line(f, ramp), sail_roof(f, (13, 35, 7), (3, 45, 21), 4, ("star_sail_pink", "star_sail_yellow"), 2.4, 1, False), ridge(f, 12, 36, 7.5),
                                 f.grid("33\n33\n22", keys(**{"0123": "canvas"}), 30, 35)]), 26, 46.6, 19, 1.4)


def hen_line(f: Yard, layer: np.ndarray) -> np.ndarray:
    """Slats on the way up, so that nobody slips."""
    solid = layer[..., 3] == 255
    pixel.paint(layer, solid & ((f.xx + f.yy) % 4 == 0), WOOD[1])
    return layer


# Fences, posts and furniture -----------------------------------------------------------------------

BLADES = ("star_sail_pink", "star_sail_yellow", "paint_teal", "star_violet")


def _oar(img: np.ndarray, x: int, foot: int, ramp: str, tall: int = 25) -> None:
    r = RAMP[ramp]
    top = foot - tall
    pixel.rect(img, x + 1, top, 3, 1, r[3])
    for k in range(1, 10):
        pixel.rect(img, x, top + k, 5, 1, r[2])
        pixel.put(img, x, top + k, r[3])
        pixel.put(img, x + 4, top + k, r[1])
    pixel.rect(img, x, top + 4, 5, 2, RAMP["cream"][3])
    pixel.rect(img, x + 1, top + 10, 3, 1, r[1])
    pixel.rect(img, x + 1, top + 11, 2, tall - 11, DRIFT[3])
    pixel.rect(img, x + 3, top + 11, 1, tall - 11, DRIFT[1])


def oar_fence(seed: int) -> np.ndarray:
    """Painted oars and a rope: the fences of Driftlight."""
    f = Yard(3, 2)
    img = pixel.new(f.w, f.h)
    for i in range(6):
        _oar(img, 2 + i * 8, 30, BLADES[(i + seed) % 4], 24 + (i * 3 + seed) % 3)
    return f.done([f.layer(img), f.rope((0, 20), (24, 20), 1, thick=True), f.rope((24, 20), (47, 20), 1, thick=True)])


def oar_fence_side(seed: int) -> np.ndarray:
    """The same, seen from its end: it runs north and south."""
    f = Yard(1, 4)
    layers = []
    for i in range(4):
        one = pixel.new(f.w, f.h)
        _oar(one, 5, 26 + i * 12, BLADES[(i + seed) % 4], 24)
        layers.append(f.layer(one))
    return f.done(layers)


def rope_rail(columns: int) -> np.ndarray:
    """A rail of rope along the edge of a raft."""
    f = Yard(columns, 1)
    img = pixel.new(f.w, f.h)
    for x in range(1, f.w - 1):
        k = (x - 2) % 16 / 16
        y = 4 + round(12 * k * (1 - k))
        pixel.put(img, x, y, HEMP[3] if x % 3 else HEMP[1])
        pixel.put(img, x, y + 1, HEMP[1])
    for x in range(1, f.w, 16):
        pixel.rect(img, x, 2, 3, 13, DRIFT[2])
        pixel.rect(img, x, 2, 1, 13, DRIFT[3])
        pixel.rect(img, x, 2, 3, 1, DRIFT[4])
    return pixel.outline(img, LINE)


def rope_rail_side() -> np.ndarray:
    f = Yard(1, 3)
    layers = []
    for y in (0, 16, 32):
        layers.append(f.rope((8, y - 10), (8, y + 6), 0, thick=False))
        layers.append(post(f, 8, y + 3, y + 13, 3))
    return f.done(layers)


def towel_post() -> np.ndarray:
    """There is one on every raft: a ring to throw, and a dry towel for whoever threw themselves in."""
    f = Yard(2, 3)
    ring_ = pixel.disc(f.w, f.h, 15, 14, 7) & ~pixel.disc(f.w, f.h, 15, 14, 3.4)
    buoy = pixel.new(f.w, f.h)
    pixel.paint(buoy, ring_, RAMP["cream"][3])
    pixel.paint(buoy, ring_ & (np.abs(f.xx - 15) < 3), RAMP["star_coral"][2])
    pixel.paint(buoy, ring_ & (np.abs(f.yy - 14) < 2), RAMP["star_coral"][2])
    pixel.paint(buoy, ring_ & (f.xx + f.yy > 34), RAMP["cream"][1])
    return ground_shadow(f.done([post(f, 15, 3, 45, 4), f.limb([(6, 24), (25, 24)], [2.4, 2.4], "star_driftwood"), f.layer(buoy), f.drape([(17, 24), (26, 24), (27, 38), (18, 38)], "star_shallow", 2, 1)]), 17, 46, 7, 1.5)


def chime_post(frame: int) -> np.ndarray:
    """Net weights on strings. The wind plays them, and it cannot keep time either."""
    f = Yard(2, 3)
    img = pixel.new(f.w, f.h)
    sway = (0, 1, 0, -1)[frame]
    for i, (x, low) in enumerate(((9, 16), (13, 20), (17, 18), (21, 14))):
        push = sway if (i + frame) % 2 else 0
        for y in range(9, low):
            pixel.put(img, x + (push if y > 12 else 0), y, HEMP[1])
        pixel.rect(img, x - 1 + push, low, 3, 4, IRON[2])
        pixel.rect(img, x - 1 + push, low, 1, 4, IRON[3])
        pixel.put(img, x + push, low + 4, IRON[1])
    return ground_shadow(f.done([post(f, 5, 4, 45, 3.4), f.limb([(4, 7), (25, 6)], [2.8, 2.4], "star_driftwood"), f.limb([(5, 14), (12, 8)], [2, 2], "star_driftwood"), pixel.outline(img, LINE)]), 7, 46, 6, 1.4)


def fish_rack() -> np.ndarray:
    """Fish on a rack to dry, all looking the same way."""
    f = Yard(3, 3)
    fish = "..1..\n.323.\n.3k3.\n32221\n32221\n32221\n.221.\n.221.\n..1..\n.323.\n3...1"
    colors = {"k": "#2c2d3a"}
    many = [f.grid(fish, keys(**{"0123": ("star_shallow", "bleached", "star_coral")[i % 3]}) | colors, 7 + i * 7, 9) for i in range(5)]
    low = [f.grid(fish, keys(**{"0123": ("bleached", "star_shallow")[i % 2]}) | colors, 10 + i * 7, 24) for i in range(4)]
    return ground_shadow(f.done([f.limb([(3, 46), (6, 4)], [3, 2.6], "star_driftwood"), f.limb([(44, 46), (41, 4)], [3, 2.6], "star_driftwood"), f.limb([(3, 8), (44, 8)], [2.6, 2.6], "star_driftwood"), *many, f.limb([(3, 23), (44, 23)], [2.4, 2.4], "star_driftwood"), *low]), 26, 46, 20, 1.5)


def towels(frame: int) -> np.ndarray:
    """A line with towels. It is never empty."""
    f = Yard(5, 3)
    img = pixel.new(f.w, f.h)
    line = [5 + round(16 * (x / 79) * (1 - x / 79)) for x in range(80)]
    for i, (x, wide, deep, ramp) in enumerate(((8, 11, 19, "star_sail_pink"), (21, 9, 16, "star_shallow"), (32, 13, 21, "star_sail_yellow"), (47, 10, 17, "star_violet"), (59, 12, 20, "star_coral"))):
        r = RAMP[ramp]
        for k in range(wide):
            y = line[x + k]
            low = deep + ((k + frame * 3 + i) % 8 < 4)
            fold = (k * 5 + i + frame) % 7
            for j in range(low):
                pixel.put(img, x + k, y + j, r[1] if j == low - 1 or k == wide - 1 else r[3] if fold < 2 else r[2])
            pixel.put(img, x + k, y + low - 5, RAMP["cream"][3])
            pixel.put(img, x + k, y + low - 7, RAMP["cream"][3])
    return ground_shadow(f.done([post(f, 4, 2, 45, 3), post(f, 76, 2, 45, 3), f.rope((4, 5), (76, 5), 4), f.layer(img)]), 42, 46, 36, 1.2)


def hammock(asleep: bool) -> np.ndarray:
    """A hammock between two posts, for one, or for one and a book."""
    f = Yard(4, 3)
    bed = pixel.poly(f.w, f.h, [(8, 20), (20, 29), (32, 32), (44, 29), (56, 20), (54, 26), (44, 36), (32, 39), (20, 36), (10, 26)])
    net = pixel.new(f.w, f.h)
    pixel.paint(net, bed, PINK[2])
    pixel.paint(net, bed & (f.xx % 6 < 3), YELLOW[2])
    pixel.paint(net, bed & ~pixel.shift(bed, 0, 2), PINK[4])
    pixel.paint(net, bed & ~pixel.shift(bed, 0, -2), PINK[1])
    layers = [post(f, 5, 8, 45, 4), post(f, 59, 8, 45, 4), f.rope((5, 14), (10, 21), 0, thick=True), f.rope((59, 14), (54, 21), 0, thick=True)]
    if asleep:  # a hat over a face, two bare feet
        layers += [f.limb([(22, 27), (44, 27)], [8, 6], "paint_teal"), f.grid(".bb\nbbb\nbb.", {"b": RAMP["skin"][2]}, 46, 20), f.grid("..3333..\n.333322.\n22222211", keys(**{"0123": "canvas"}), 13, 20), f.grid("rrRRR\nrrRRR\n.WWW.", {"r": RAMP["star_coral"][1], "R": RAMP["star_coral"][2], "W": "#fffaf0"}, 28, 21)]
    return ground_shadow(f.done(layers + [f.layer(net)]), 34, 46, 26, 1.5)


def bench(back: bool) -> np.ndarray:
    """A bench with a view. The one seen from behind looks at the Eye."""
    f = Yard(3, 2)
    legs = [post(f, 7, 18, 30, 3), post(f, 40, 18, 30, 3)]
    seat = f.patch(3, 17, 42, 6, "raft_brown")
    rest = [f.patch(3, 5, 42, 5, "star_driftwood"), f.patch(3, 11, 42, 4, "star_driftwood")]
    ends = [post(f, 6, 4, 20, 2.4), post(f, 41, 4, 20, 2.4)]
    pillow = f.drape([(8, 14), (18, 14), (19, 20), (7, 20)], "star_sail_pink", 2, 1)
    quilt = f.drape([(28, 5), (38, 5), (39, 17), (27, 17)], "star_shallow", 2, 3)
    layers = legs + [seat] + ends + rest + [quilt] if back else legs + ends + rest + [seat, pillow]
    return ground_shadow(f.done(layers), 25, 30.4, 19, 1.4)


def table(frame: int) -> np.ndarray:
    """A barrel for a table, two mugs, and stools made of net floats."""
    f = Yard(3, 2)
    steam = f.dots([(x + (0, 1, 0, -1)[(frame + k) % 4], 8 - k * 2, blend(PAPER[3], PAPER[2], 0.3)) for x in (20, 29) for k in range(3) if (frame + k) % 4])
    stool = "344443\n222221\n.1..1.\n.1..1."
    return ground_shadow(f.done([f.grid(stool, keys(**{"01234": "star_driftwood"}), 3, 22), f.grid(stool, keys(**{"01234": "star_driftwood"}), 39, 22), f.barrel(19, 19), f.patch(13, 15, 23, 5, "star_driftwood"),
                                 f.grid(MUG, keys(**{"0123": "star_coral"}), 18, 10), f.grid(MUG, keys(**{"0123": "star_shallow"}), 27, 10), steam]), 25, 30.4, 20, 1.4)


def signpost() -> np.ndarray:
    """Pictures instead of words: a lantern, a sleeping moon, a fish, a ship."""
    f = Yard(3, 4)
    arrow = "..33333333333333333\n.322222222222222221\n3222222222222222221\n.222222222222222221\n..11111111111111111"
    flip = "\n".join(row[::-1] for row in arrow.split("\n"))
    y, p, g, c = GOLD[2], PINK[3], RAMP["star_glow"][2], RAMP["cream"][3]
    marks = [f.dots([(x + dx, yy + dy, col) for dx, dy in shape]) for x, yy, col, shape in (
        (9, 13, y, [(1, 0), (0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (1, 3)]), (37, 21, c, [(0, 0), (1, 0), (0, 1), (0, 2), (1, 3), (2, 3)]),
        (9, 29, g, [(0, 1), (1, 0), (2, 0), (1, 1), (2, 1), (3, 1), (1, 2), (2, 2), (4, 0), (4, 2)]))]
    return ground_shadow(f.done([post(f, 24, 4, 61, 4.4), f.grid(arrow, keys(**{"0123": "raft_brown"}), 4, 12), f.grid(flip, keys(**{"0123": "raft_brown"}), 26, 20), f.grid(arrow, keys(**{"0123": "raft_brown"}), 4, 28), *marks,
                                 f.limb([(21, 44), (28, 44)], [2.4, 2.4], "canvas"), f.limb([(21, 47), (28, 47)], [2.4, 2.4], "canvas")]), 26, 62, 8, 1.6)


def chalk() -> np.ndarray:
    """What children drew on the boards: a whale, a star, two people who hold hands."""
    img = pixel.new(4 * T, 3 * T)
    c = (blend(DRIFT[3], "#ffffff", 0.5), blend(DRIFT[3], PINK[2], 0.6), blend(DRIFT[3], RAMP["star_shallow"][1], 0.6), blend(DRIFT[3], YELLOW[3], 0.6))
    whale = "....2.2.........\n.....2..........\n..22222222....2.2\n.2........2...22.\n2.2........2222..\n2.............2..\n.2...........2...\n..22222222222....".split("\n")
    star = "....3....\n...3.3...\n333...333\n.3.....3.\n..3...3..\n..3.3.3..\n.33...33.".split("\n")
    pair = ".0.....1.\n0.0...1.1\n.0.....1.\n000000111\n.0.....1.\n.0....111\n0.0...1.1\n0.0...1.1".split("\n")
    for rows, x, y in ((whale, 4, 5), (star, 40, 8), (pair, 25, 28)):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != "." and (i * 7 + j * 5) % 9:
                    pixel.put(img, x + i, y + j, c[int(ch)])
    return img


# Boats and what a dock needs -----------------------------------------------------------------------

def rowboat(ramp: str, seed: int, frame: int) -> np.ndarray:
    """A rowboat on the water, with its oars laid in."""
    f = Yard(3, 2)
    d = (0, 0, 1, 1)[frame]
    inside = pixel.new(f.w, f.h)
    well = ((f.xx + 0.5 - 24) / 20) ** 2 + ((f.yy + 0.5 - 13 - d) / 5) ** 2 <= 1
    pixel.paint(inside, well, WOOD[1])
    pixel.paint(inside, well & (f.yy > 13 + d), WOOD[2])
    for x in (15, 29):
        pixel.rect(inside, x, 10 + d, 4, 7, WOOD[3])
        pixel.rect(inside, x + 3, 10 + d, 1, 7, WOOD[1])
    hull = f.hull_side([(2, 11 + d), (12, 16 + d), (24, 17 + d), (36, 16 + d), (46, 10 + d)], [(9, 25), (24, 27), (39, 25)], 3, "star_driftwood", seed)
    tint(hull, f.yy < 21 + d, ramp, 220)
    img = f.done([f.layer(inside), f.limb([(10, 12 + d), (38, 9 + d)], [2, 2], "bleached"), hull, f.beam([(1, 11 + d), (12, 16 + d), (24, 17 + d), (36, 16 + d), (47, 10 + d)], 2.4, "bleached")])
    ripples(img, 7, 42, 28, frame)
    return img


def sailboat(frame: int) -> np.ndarray:
    """A small boat with her sail rolled up, for the way to the flats."""
    f = Yard(5, 6)
    d = (0, 0, 1, 1)[frame]
    hull = f.hull_side([(4, 66 + d), (20, 71 + d), (42, 72 + d), (62, 70 + d), (77, 63 + d)], [(12, 87), (40, 90), (68, 86)], 4, "star_driftwood", 81)
    tint(hull, (f.yy > 74) & (f.yy < 80), "star_sail_pink", 220)
    img = f.done([f.clapboard([(20, 58 + d), (44, 58 + d), (44, 74 + d), (20, 74 + d)], "limewash", 2, False), f.porthole(28, 65 + d, 3, "brass"), f.porthole(37, 65 + d, 3, "brass"), f.beam([(17, 58 + d), (32, 56 + d), (47, 58 + d)], 3, "bleached"),
                  f.limb([(50, 74 + d), (50, 6 + d)], [4, 2.6], "star_driftwood"), f.limb([(48, 50 + d), (10, 46 + d)], [2.4, 2], "star_driftwood"), f.limb([(47, 46 + d), (12, 42 + d)], [6, 5], "star_sail_yellow"),
                  f.rope((50, 8 + d), (76, 63 + d), 0), f.rope((50, 8 + d), (8, 66 + d), 0), f.cloth([(51, 4 + d), (61, 7 + d), (51, 10 + d)], "star_coral"), hull,
                  f.beam([(3, 66 + d), (20, 71 + d), (42, 72 + d), (62, 70 + d), (78, 63 + d)], 2.6, "bleached")])
    ripples(img, 12, 70, 91, frame)
    return img


def mooring_post(bird: bool, frame: int) -> np.ndarray:
    """A pile in the water with a rope around it. Every second one belongs to a gull."""
    f = Yard(1, 3)
    img = f.done([f.limb([(8, 44), (8, 20)], [6.4, 6], "star_driftwood", dark=2), f.limb([(5, 28), (11, 28)], [2.4, 2.4], "canvas"), f.limb([(5, 31), (11, 31)], [2.4, 2.4], "canvas")])
    ripples(img, 3, 14, 46, frame)
    if bird:
        rows = (GULL_SIT[0], GULL_SIT[0], GULL_STAND[1], GULL_CALL[1])[frame]
        pixel.over(img, gull(rows), 0, 3)
    return img


def bollard() -> np.ndarray:
    f = Yard(1, 2)
    return ground_shadow(f.done([f.limb([(8, 28), (8, 17)], [7, 6.4], "iron", lit=2, dark=2), f.limb([(4, 16), (12, 16)], [4.4, 4.4], "iron"), f.limb([(4, 23), (12, 23)], [2.4, 2.4], "canvas"), f.limb([(4, 26), (12, 26)], [2.4, 2.4], "canvas")]), 9, 29.4, 6, 1.6)


def crates(kind: int) -> np.ndarray:
    f = Yard(2, 2)
    if kind:
        return ground_shadow(f.done([f.barrel(3, 12), f.barrel(17, 11), f.barrel(9, 19)]), 17, 30.2, 13, 1.4)
    box = [f.patch(2, 14, 15, 15, "raft_brown"), f.patch(17, 17, 13, 12, "star_driftwood"), f.patch(6, 3, 13, 12, "star_driftwood")]
    marks = f.dots([(x, y, WOOD[0]) for x, y in [(4 + k, 16 + k) for k in range(11)] + [(19 + k, 27 - k) for k in range(9)]])
    return ground_shadow(f.done([*box, marks, f.drape([(7, 2), (18, 2), (19, 6), (6, 6)], "star_sail_pink", 2, 1)]), 17, 30.2, 14, 1.4)


def rope_coil() -> np.ndarray:
    """A great coil of rope, good to stand beside when one does not know where to put one's hands."""
    f = Yard(2, 2)
    img = pixel.new(f.w, f.h)
    for k, (cy, rx, ry) in enumerate(((23, 13, 5.6), (20, 12.4, 5.4), (17, 11.6, 5), (14, 10.8, 4.6))):
        far = ((f.xx + 0.5 - 16) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1
        hole = ((f.xx + 0.5 - 16) / (rx - 5)) ** 2 + ((f.yy + 0.5 - cy) / max(ry - 2.8, 1)) ** 2 <= 1
        ring_ = far & ~(hole if k == 3 else far & False)
        pixel.paint(img, ring_, HEMP[2])
        pixel.paint(img, ring_ & ((f.xx + f.yy) % 4 < 2), HEMP[3])
        pixel.paint(img, ring_ & (f.xx > 20) & ((f.xx + f.yy) % 4 > 1), HEMP[1])
        rim = ring_ & ~pixel.shift(far, 0, -1)
        pixel.paint(img, rim, HEMP[0])
        if k == 3:
            pixel.paint(img, far & hole, WOOD[0])
    return ground_shadow(f.done([f.layer(img), f.rope((27, 24), (31, 28), 0, thick=True)]), 17, 29, 14, 2)


def fishing_spot(frame: int) -> np.ndarray:
    """A rod that leans on a bucket. Whoever left it is not worried about it."""
    f = Yard(4, 3)
    d = (0, 0, 1, 0)[frame]
    img = f.done([f.grid("3333333\n1.....1\n2322211\n2322211\n.22211.\n.22211.\n..111..", keys(**{"0123": "paint_teal"}), 8, 36), f.limb([(8, 45), (52, 12 + d)], [2.4, 1.6], "wood"), f.grid("222222\n133321\n122211", keys(**{"0123": "star_sail_yellow"}), 17, 42)])
    for y in range(13 + d, 41):
        pixel.put(img, 53, y, PAPER[3] if y % 2 else HEMP[2])
    pixel.rect(img, 52, 41 + d, 3, 2, RAMP["star_coral"][2])
    pixel.rect(img, 52, 43, 3, 1, WATER[4])
    if frame == 2:
        pixel.rect(img, 49, 44, 9, 1, WATER[4])
    return img


def dock_sign() -> np.ndarray:
    """A raft with a lantern on it, painted by somebody who loved both."""
    f = Yard(3, 3)
    art = pixel.new(f.w, f.h)
    pixel.rect(art, 7, 9, 34, 17, RAMP["star_deep"][2])
    pixel.rect(art, 7, 21, 34, 5, RAMP["star_lagoon"][1])
    pixel.rect(art, 14, 20, 20, 2, DRIFT[3])
    pixel.rect(art, 14, 22, 20, 1, DRIFT[1])
    pixel.grid(art, 21, 12, ".223.\n23443\n23443\n.223.\n..1..\n..1..\n..1..", {"1": DRIFT[2], "2": GOLD[1], "3": GOLD[2], "4": GOLD[4]})
    for x, y in ((11, 11), (16, 14), (31, 12), (36, 15), (29, 16)):
        pixel.put(art, x, y, GOLD[3])
    return ground_shadow(f.done([post(f, 9, 24, 46, 3.4), post(f, 39, 24, 46, 3.4), f.patch(4, 6, 40, 23, "star_driftwood"), art, f.beam([(2, 6), (24, 3), (46, 6)], 3, "bleached")]), 26, 46.6, 19, 1.4)


def south_glow(frame: int) -> np.ndarray:
    """Far in the south something is warm. It lies on the last water one can see."""
    w, h = 16 * T, 3 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    r = RAMP["south_light"]
    far = np.abs(xx + 0.5 - w / 2) / (w / 2)
    deep = yy / h
    dice = chance(xx // 5 + frame % 2, yy, 91)
    strong = (1 - far ** 2) * deep
    line = yy % 3 == 2
    for low, few, shade in ((0.12, 90, blend(r[0], WATER[0], 0.45)), (0.4, 110, blend(r[1], WATER[0], 0.5)), (0.68, 120, blend(r[1], WATER[0], 0.15)), (0.86, 70, blend(r[2], r[1], 0.4))):
        pixel.paint(img, line & (strong > low) & (dice < few), shade)
    return img
