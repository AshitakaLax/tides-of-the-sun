"""The Easy Mooring: an old ferry that has had one stop for sixty years. Its landlord is twelve.

`make_tiles_shoals_interior.py` puts everything on a page. The beds hang from the roof and never lie quite still, and
the sea in the windows goes up and down.
"""

from __future__ import annotations

import numpy as np

import pixel
from houses import RAMP, blend
from raft_furniture import BLUE, BRASS, DARK, DECK, DEEP, GLOW, GOLD, INK, LAGOON, MANGO, MINT, PAINT, PAPER, PINK, ROPE, ROSE, SAIL, SHALLOW, SKY, SWING, VIOLET, WOOD, sway
from rooms import IRON, STEEL, Room
from tiles import Page

HAIR = RAMP["hair_brown"]
SKIN = RAMP["skin_tan"]


def ferry_window(look: str, frame: int) -> np.ndarray:
    """A wide window with round corners, as ferries have. The horizon moves, because the inn does."""
    f = Room(4, 2)
    level = 14 + SWING[frame]
    glass = f.box(4, 4, 56, 19) & ~(((f.xx < 6) | (f.xx > 57)) & ((f.yy < 6) | (f.yy > 20)))
    if look == "day":
        parts = [(glass, SKY[2]), (glass & (f.yy > 9), SKY[3]), (glass & (f.oval(17, 9, 8, 2) | f.oval(46, 7, 7, 1.8)), SKY[4]), (glass & (f.yy >= level), LAGOON[2]), (glass & (f.yy >= level + 4), SHALLOW[2]), (glass & (f.yy == level), LAGOON[1])]
    else:
        parts = [(glass, DEEP[1]), (glass & (f.yy > 8), DEEP[2]), (glass & (f.yy >= level - 3), blend(DEEP[2], VIOLET[1], 0.5)), (glass & (f.yy >= level), DEEP[1]), (glass & (f.yy >= level + 4), DEEP[2])]
    spots = pixel.new(f.w, f.h)
    if look != "day":
        for k, (x, y) in enumerate(((7, 6), (13, 9), (19, 5), (24, 8), (35, 6), (39, 10), (44, 5), (51, 8), (56, 6), (29, 6))):
            pixel.put(spots, x, y, VIOLET[4] if (k + frame) % 5 else VIOLET[1])
        if look == "festival":
            for k, (x, y) in enumerate(((10, 10), (17, 7), (22, 11), (37, 8), (42, 11), (49, 6), (54, 10))):
                pixel.rect(spots, x, y - (frame + k) % 4 // 2, 2, 2, (GOLD[2], PINK[3], GOLD[3], MINT[3])[k % 4])
    for k, (x, y, n) in enumerate(((8, 3, 5), (20, 6, 6), (36, 2, 4), (46, 6, 7), (52, 3, 4), (27, 8, 5))):
        pixel.rect(spots, x + (frame + k) % 2, level + y, n, 1, SHALLOW[4] if look == "day" else GLOW[1] if look != "dark" else DEEP[3])
    # One neighbor, who also has to go up and down.
    dark = look != "day"
    pixel.rect(spots, 40, level - 1, 13, 2, blend(WOOD[1], DEEP[0], 0.5) if dark else WOOD[2])
    for k in range(4):
        pixel.rect(spots, 41 + k, level - 2 - k, 11 - 2 * k, 1, blend(PINK[1], DEEP[1], 0.55) if dark else PINK[2])
    if look in ("festival", "fading"):
        for x in (43, 48) if look == "festival" else (45,):
            pixel.rect(spots, x, level - 1, 2, 1, GOLD[3])
            pixel.rect(spots, x, level + 3, 2, 1, blend(GOLD[2], DEEP[2], 0.35))
            pixel.rect(spots, x + 1, level + 5, 2, 1, blend(GOLD[2], DEEP[2], 0.55))
    spots[~glass] = 0
    frame_wood = f.box(1, 1, 62, 25) & ~(((f.xx == 1) | (f.xx == 62)) & ((f.yy == 1) | (f.yy == 25))) & ~glass
    bar = glass & ((f.xx == 31) | (f.xx == 32))
    wood = f.fill((frame_wood, PAINT[2]), (frame_wood & ((f.yy < 3) | (f.xx < 2)), PAINT[3]), (frame_wood & ((f.yy > 24) | (f.xx > 61)), PAINT[1]), (bar, PAINT[2]), (bar & (f.xx == 31), PAINT[3]))
    strap = f.paint((20, 1, 3, 25, RAMP["leather"][2]), (20, 1, 1, 25, RAMP["leather"][3]), (20, 23, 3, 2, BRASS[3]), line=False)
    return f.end([f.fill(*parts, line=False), f.layer(spots, line=False), wood, strap, f.paint((2, 25, 60, 3, WOOD[3]), (2, 25, 60, 1, WOOD[4]), (2, 27, 60, 1, WOOD[1]))])


def name_board() -> np.ndarray:
    """The board from the ferry's bow. EASY is older than MOORING."""
    f = Room(4, 2)
    board = f.shape([(2, 6), (6, 4), (58, 4), (62, 6), (62, 23), (58, 25), (6, 25), (2, 23)])
    b = PAINT
    sign = f.fill((board, b[1]), (board & (f.yy < 5), b[2]), (board & (f.yy > 23), b[0]), (board & ((f.yy == 6) | (f.yy == 22)) & (f.xx > 5) & (f.xx < 58), SAIL[2]))
    ring = f.oval(9, 14.5, 5, 5) & ~f.oval(9, 14.5, 2.2, 2.2)
    buoy = f.fill((ring, PAPER[3]), (ring & (((f.xx < 7) & (f.yy < 13)) | ((f.xx > 10) & (f.yy > 15)) | ((f.xx > 10) & (f.yy < 13)) | ((f.xx < 7) & (f.yy > 15))), PINK[2]), (ring & (f.yy > 17), PAPER[2]))
    nails = f.dots([(4, 8, BRASS[3]), (59, 8, BRASS[3]), (4, 20, BRASS[3]), (59, 20, BRASS[3])])
    return f.end([sign, f.words("THE", 18, 8, SAIL[3]), f.words("EASY", 33, 8, PAPER[4]), f.words("MOORING", 23, 15, SAIL[3]), buoy, nails, f.paint((52, 9, 3, 1, PINK[2]), (53, 8, 1, 3, PINK[2]), line=False)])


def rules_board() -> np.ndarray:
    """His aunt's rules, in a hand that expects to be read. Rule 4 has been underlined since last week."""
    f = Room(3, 2)
    slate = f.box(3, 4, 42, 21)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, slate, PAPER[3])
    pixel.paint(img, slate & (f.yy > 23), PAPER[1])
    pixel.paint(img, slate & (f.xx > 43), PAPER[2])
    ink = blend(PAPER[3], INK, 0.75)
    for k, wide in enumerate((12, 14, 9)):
        pixel.rect(img, 6, 12 + k * 4, 1, 2, PINK[1])
        pixel.rect(img, 8, 12 + k * 4, wide, 1, ink)
        pixel.rect(img, 8, 13 + k * 4, wide - 4, 1, blend(PAPER[3], INK, 0.35))
    # In pictures, for those who cannot read: no swinging, no wet hats on beds, no fire.
    pixel.grid(img, 25, 11, "o...o.\no...o.\no.x.o.\n.oxo..\n..x...\n.x.x..", {"o": ROPE[1], "x": BLUE[0]})
    pixel.grid(img, 35, 11, "..oo...\n.oooo..\noooooo.\n.......\nwwwwwww\nw.....w", {"o": MANGO[2], "w": WOOD[1]})
    for x0 in (25, 35):
        for k in range(7):
            pixel.put(img, x0 + k, 17 - k, PINK[1])
    pixel.rect(img, 25, 21, 16, 1, ink)
    pixel.rect(img, 25, 22, 16, 1, PINK[1])
    wood = f.paint((1, 2, 46, 25, WOOD[2]), (1, 2, 46, 1, WOOD[4]), (1, 2, 1, 25, WOOD[3]), (1, 26, 46, 1, WOOD[1]))
    string = f.fill((f.stroke((10, 2), (23, -2)) | f.stroke((24, -2), (37, 2)), ROPE[3]), line=False)
    return f.end([string, wood, f.layer(img, line=False), f.words("RULES", 14, 5, PINK[0]), f.dots([(4, 5, BRASS[3]), (43, 5, BRASS[3])])])


def timetable() -> np.ndarray:
    """The ferry's own. Every line of it says the same thing by now: here."""
    f = Room(2, 2)
    board = f.paint((3, 3, 26, 22, DEEP[1]), (3, 3, 26, 1, DEEP[3]), (1, 1, 30, 2, WOOD[3]), (1, 25, 30, 2, WOOD[1]), (1, 1, 2, 26, WOOD[3]), (29, 1, 2, 26, WOOD[2]))
    rows = []
    for k in range(3):
        y = 12 + k * 4
        rows.append(f.paint((5, y, 8, 1, PAPER[2]), (5, y + 1, 5, 1, blend(DEEP[1], PAPER[2], 0.4)), (17, y, 3, 1, SAIL[2]), (21, y, 1, 1, SAIL[2]), (23, y, 3, 1, SAIL[2]), line=False))
    clock = f.merge([f.fill((f.oval(25, 6, 4, 4), BRASS[2]), (f.oval(25, 6, 3, 3), PAPER[3])), f.fill((f.stroke((25, 6), (25, 4)) | f.stroke((25, 6), (26, 6)), INK), line=False)])
    return f.end([board, f.words("DEP", 5, 5, PAPER[4]), *[r for r in rows], clock])


def key_rack() -> np.ndarray:
    """A hook for every bed. A key that is tied to a float comes back by itself."""
    f = Room(3, 2)
    w = WOOD
    layers = [f.paint((2, 5, 44, 6, w[2]), (2, 5, 44, 1, w[4]), (2, 10, 44, 1, w[1]))]
    for k, (x, r) in enumerate(((6, PINK), (15, SAIL), (24, MINT), (33, BLUE), (41, VIOLET))):
        layers.append(f.paint((x, 8, 1, 3, BRASS[3])))
        if k == 3:
            continue  # somebody is asleep in number four
        layers.append(f.paint((x, 11, 1, 5, ROPE[2]), line=False))
        layers.append(f.fill((f.oval(x + 0.5, 18.5, 2.6, 3.2), r[2]), (f.oval(x, 17.4, 1.2, 1.6), r[3]), (f.box(x - 2, 18, 5, 1), PAPER[4])))
        layers.append(f.paint((x + 2, 12, 1, 5, BRASS[2]), (x + 3, 15, 1, 1, BRASS[2]), (x + 2, 11, 2, 1, BRASS[3]), line=False))
    return f.end(layers)


def telegraph() -> np.ndarray:
    """The order to the engine room has stood at DEAD SLOW since the last day. Nobody has the heart."""
    f = Room(1, 3)
    b = BRASS
    post = f.paint((6, 21, 4, 22, b[2]), (6, 21, 1, 22, b[4]), (9, 21, 1, 22, b[1]), (5, 28, 6, 2, b[3]), (3, 43, 10, 3, b[2]), (3, 43, 10, 1, b[3]), (2, 45, 12, 2, b[1]))
    drum = f.oval(8, 14, 7, 7.4)
    dial = f.oval(8, 14, 5.4, 5.8)
    head = f.fill((drum, b[2]), (drum & (f.xx < 5), b[3]), (dial, PAPER[4]), (dial & (f.yy > 15), PAPER[2]), (dial & (f.xx > 7) & (f.xx < 11) & (f.yy < 12), MINT[2]), (dial & (f.xx <= 4) & (f.yy < 14), PINK[2]), (dial & ((f.xx == 7) | (f.yy == 14)), blend(PAPER[2], INK, 0.4)))
    lever = f.fill((f.stroke((8, 14), (11, 4)) | f.stroke((9, 14), (12, 4)), b[1]), (f.box(10, 1, 4, 3), RAMP["leather"][2]), (f.box(10, 1, 3, 1), RAMP["leather"][3]))
    return f.end([post, head, lever], (9, 46, 6, 1.2))


def ticket_counter() -> np.ndarray:
    """Where tickets were sold. A bell, a cash box, a jar of shells for guests who paid in shells."""
    f = Room(6, 2)
    p, w = PINK, WOOD
    front = f.paint((2, 17, 92, 14, p[2]), (2, 17, 92, 2, p[1]), (2, 30, 92, 1, p[0]))
    boards = f.paint(*[(x, 19, 1, 11, p[1]) for x in range(9, 94, 8)], *[(x + 1, 19, 1, 11, p[3]) for x in range(9, 92, 8)], line=False)
    stripe = f.paint((2, 24, 92, 3, PAPER[3]), (2, 26, 92, 1, PAPER[1]), line=False)
    sign = f.merge([f.paint((34, 20, 28, 9, SAIL[3]), (34, 20, 28, 1, SAIL[4]), (34, 28, 28, 1, SAIL[1])), f.words("BEDS", 41, 22, PINK[0])])
    top = f.paint((0, 9, 96, 7, w[3]), (0, 9, 96, 1, w[4]), (0, 16, 96, 2, w[1]), (0, 15, 96, 1, w[2]), (14, 12, 10, 1, w[2]), (60, 13, 8, 1, w[2]))
    bell = f.merge([f.fill((f.oval(27, 12, 4, 4) & (f.yy < 12), BRASS[3]), (f.oval(26, 10.6, 1.6, 1.6), BRASS[4])), f.paint((22, 12, 10, 2, BRASS[1]), (22, 12, 10, 1, BRASS[2]), (26, 7, 2, 1, BRASS[4]))])
    box = f.merge([f.paint((8, 6, 11, 8, RAMP["leather"][2]), (8, 6, 11, 2, RAMP["leather"][3]), (12, 9, 3, 2, BRASS[3]), (8, 13, 11, 1, RAMP["leather"][1]))])
    jar = f.merge([f.fill((f.box(74, 3, 9, 11), "#cfe9ea"), (f.box(75, 7, 7, 6), ROSE[2]), (f.box(75, 7, 7, 6) & ((f.xx + f.yy) % 3 == 0), ROSE[4]), (f.box(75, 7, 7, 6) & ((f.xx * 2 + f.yy) % 5 == 0), ROSE[1]), (f.box(74, 3, 1, 11), "#f4ffff")), f.paint((74, 2, 9, 2, w[1]))])
    ribbon = f.merge([f.fill((f.oval(63, 10, 4.4, 4), PAPER[3]), (f.oval(63, 10, 1.6, 1.4), PINK[1]), (f.oval(63, 10, 4.4, 4) & (f.xx > 65), PAPER[1])), f.paint((66, 12, 6, 2, PAPER[4]), (68, 12, 1, 2, PINK[2]), (71, 12, 1, 2, PINK[2]))])
    return f.end([front, boards, stripe, sign, top, box, bell, ribbon, jar], (49, 31, 46, 1))


def step_crate() -> np.ndarray:
    """Lets one look a guest in the eye. It lies under whoever stands on it."""
    f = Room(1, 2)
    w = WOOD
    top = f.paint((1, 9, 14, 9, w[3]), (1, 9, 14, 1, w[4]), (1, 13, 14, 1, w[2]))
    return f.end([f.paint((1, 18, 14, 13, w[2]), (1, 22, 14, 1, w[1]), (1, 27, 14, 1, w[1]), (1, 18, 2, 13, w[3]), (13, 18, 2, 13, w[1])), top, f.paint((5, 19, 6, 2, PINK[2]), line=False)])


def guest_book() -> np.ndarray:
    """A desk of its own for the register, and a pen on a string, because pens went to sea."""
    f = Room(2, 2)
    w = WOOD
    desk = f.merge([f.paint((5, 17, 3, 14, w[2]), (24, 17, 3, 14, w[1]), (5, 26, 22, 2, w[1])), f.fill((f.shape([(3, 10), (29, 10), (31, 19), (1, 19)]), w[2]), (f.shape([(3, 10), (29, 10), (29.6, 12), (2.4, 12)]), w[3]), (f.box(1, 18, 30, 2), w[1]))])
    left, right = f.shape([(6, 8), (16, 9), (16, 17), (4, 16)]), f.shape([(16, 9), (26, 8), (28, 16), (16, 17)])
    book = f.fill((pixel.shift(left | right, 0, 1), BLUE[0]), (left, PAPER[3]), (right, PAPER[4]), (left & (f.xx > 14), PAPER[1]))
    lines = f.merge([f.scribble(7, 10, 6, 3), f.scribble(18, 10, 7, 2)])
    drop = f.dots([(20, 14, BLUE[1]), (21, 14, BLUE[1])])
    pen = f.fill((f.stroke((24, 13), (29, 5)), PAPER[4]), (f.stroke((23, 14), (24, 13)), INK))
    string = f.fill((f.stroke((29, 6), (30, 12)) | f.stroke((30, 12), (29, 18)), ROPE[3]), line=False)
    return f.end([desk, book, lines, drop, string, pen], (17, 30, 13, 1.4))


QUILTS = {"pink": (PINK, SAIL), "yellow": (SAIL, MINT), "blue": (BLUE, PINK), "taken": (MINT, BLUE)}


def hanging_bed(kind: str, frame: int) -> np.ndarray:
    """A bunk on four ropes. One sleeps in it as in the arm of somebody who is thinking of something else."""
    f = Room(3, 4)
    w = WOOD
    main, other = QUILTS[kind]
    ropes = f.fill((f.stroke((4, 0), (4, 36)) | f.stroke((43, 0), (43, 36)), ROPE[2]), (f.stroke((9, 0), (9, 30)) | f.stroke((38, 0), (38, 30)), ROPE[1]), line=False)
    knots = f.paint((3, 32, 3, 4, ROPE[3]), (42, 32, 3, 4, ROPE[3]), (3, 34, 3, 1, ROPE[1]), (42, 34, 3, 1, ROPE[1]))
    back = f.paint((3, 27, 42, 4, w[2]), (3, 27, 42, 1, w[4]))
    quilt = pixel.new(f.w, f.h)
    pixel.rect(quilt, 5, 30, 38, 13, main[2])
    for j in range(2):
        for i in range(4):
            tone = (main[2], other[2], main[3], blend(main[2], main[1], 0.4))[(i + j * 2) % 4]
            pixel.rect(quilt, 15 + i * 7, 30 + j * 6, 7, 6, tone)
            pixel.rect(quilt, 15 + i * 7, 35 + j * 6, 7, 1, blend(tone, main[1], 0.5))
            pixel.rect(quilt, 21 + i * 7, 30 + j * 6, 1, 6, blend(tone, main[1], 0.35))
            pixel.put(quilt, 18 + i * 7, 32 + j * 6, other[4])
    sheet = f.paint((5, 30, 10, 13, PAPER[3]), (13, 30, 3, 13, PAPER[4]), (15, 30, 1, 13, PAPER[1]))
    pillow = f.paint((6, 31, 8, 7, PAPER[4]), (6, 37, 8, 1, PAPER[1]), (7, 33, 3, 1, PAPER[2]))
    layers = [f.layer(quilt), sheet, pillow]
    if kind == "taken":  # a sailor who is longer than the bed, by two feet
        layers = [f.layer(quilt), sheet, pillow]
        body = f.oval(29, 34, 15, 6.4)
        layers.append(f.fill((body, main[2]), (body & (f.yy < 31), main[3]), (body & (f.xx % 7 == 1), main[1]), (body & (f.yy > 37), blend(main[2], main[1], 0.5))))
        layers.append(f.grid("..hhhh..\n.hhhhhh.\nhhhsssss\nhhsssksk\nhhsssssn\n.hbbbbs.\n..bbmbb.\n..bbbbb.", {"h": HAIR[1], "s": SKIN[2], "k": SKIN[0], "n": SKIN[3], "b": HAIR[2], "m": SKIN[0]}, 6, 28))
        layers.append(f.merge([f.paint((44, 31, 4, 5, SKIN[2]), (44, 31, 4, 1, SKIN[3]), (46, 29, 2, 3, SKIN[2])), f.paint((44, 37, 4, 4, SKIN[2]), (46, 35, 2, 3, SKIN[2]), (44, 40, 4, 1, SKIN[1]))]))
    side = f.paint((2, 42, 44, 7, w[2]), (2, 42, 44, 1, w[4]), (2, 43, 44, 1, w[3]), (2, 48, 44, 1, w[1]), (12, 45, 8, 1, w[1]), (30, 46, 7, 1, w[1]))
    number = f.paint((21, 44, 6, 4, main[1]), (23, 45, 2, 2, PAPER[4]))
    if kind == "taken":
        layers = layers[:-1] + [side, number, layers[-1]]
    else:
        layers += [side, number]
    whole = sway(f.merge([ropes, f.end([back, *layers, knots])]), frame, 16)
    shade = pixel.new(f.w, f.h)
    dx = SWING[frame]
    pixel.paint(shade, f.oval(24 + dx, 60, 20, 3) & ((f.xx + f.yy) % 2 == 0), RAMP["boards"][0])
    pixel.over(shade, whole)
    shade[shade[..., 3] > 0, 3] = 255
    return shade


def galley(frame: int) -> np.ndarray:
    """The ferry's galley. There is a towel over the pot. Under the towel there was rice."""
    f = Room(2, 3)
    i = IRON
    stove = f.merge([f.paint((2, 24, 28, 20, i[1]), (2, 22, 28, 3, i[2]), (2, 22, 28, 1, i[3]), (2, 25, 2, 19, i[2]), (28, 25, 2, 19, i[0]), (3, 44, 3, 2, i[0]), (26, 44, 3, 2, i[0])),
                     f.paint((6, 29, 11, 9, i[0]), (7, 30, 9, 7, MANGO[1]), (8, 33, 7, 4, MANGO[2]), (9 + frame % 2, 34, 4, 3, MANGO[3]), (10, 30, 1, 7, i[0]), (13, 30, 1, 7, i[0])),
                     f.paint((20, 30, 7, 5, i[2]), (20, 30, 7, 1, i[3]), (22, 32, 3, 1, i[0]))])
    pot = f.drum(15, 15, 9, 2.4, 7, "steel", "", (6,), "iron")
    black = f.paint((9, 19, 4, 3, i[0]), (16, 20, 6, 2, i[0]), line=False)
    cloth = f.shape([(5, 13), (9, 10), (22, 10), (26, 13), (26, 20), (22, 18), (19, 21), (14, 18), (9, 20), (5, 18)])
    towel = f.fill((cloth, PAPER[3]), (cloth & (f.yy < 12), PAPER[4]), (cloth & (f.xx % 6 == 2), BLUE[2]), (cloth & (f.yy == 15), BLUE[2]), (cloth & (f.xx > 23), PAPER[2]))
    spoon = f.fill((f.stroke((24, 14), (30, 7)), WOOD[3]), (f.box(29, 5, 2, 3), WOOD[4]))
    return f.end([stove, pot, black, towel, spoon], (17, 46, 14, 1.4))


def rice_smoke(frame: int) -> np.ndarray:
    """It gets out on both sides of the towel, and goes to look at the rules."""
    f = Room(2, 4)
    s = RAMP["smoke"]
    img = pixel.new(f.w, f.h)
    bend = (0, 1, 2, 2, 1, 0, -1, -2, -2, -1)
    for k, (x, top) in enumerate(((7, 12), (24, 5), (15, 20))):
        for y in range(47, top, -1):
            age = 47 - y
            if (age + frame * 3 + k * 5) % 12 > 8 and age > 5:
                continue  # a gap in the ribbon, which travels upwards
            dx = bend[((age - frame * 3) // 3 + k * 4) % 10] * min(1, age / 12)
            wide = 2 if age < 6 or y < top + 8 else 3 if age < 20 else 4
            left = round(x + dx - wide / 2)
            pixel.rect(img, left, y, wide, 1, s[2] if age < 10 else s[3])
            if wide > 2:
                pixel.put(img, left + wide - 1, y, s[1] if age < 10 else s[2])
    return img


def ferry_bench() -> np.ndarray:
    """A seat for four, screwed to the deck. The slats remember everybody."""
    f = Room(3, 2)
    w = WOOD
    back = f.paint(*[(3, 9 + k * 4, 42, 3, (PINK, SAIL, PINK)[k][2]) for k in range(2)], *[(3, 9 + k * 4, 42, 1, (PINK, SAIL)[k][3]) for k in range(2)])
    seat = f.paint((2, 19, 44, 2, SAIL[2]), (2, 19, 44, 1, SAIL[3]), (2, 22, 44, 3, PINK[2]), (2, 22, 44, 1, PINK[3]), (2, 25, 44, 1, w[1]))
    iron = [f.paint((x, 7, 2, 24, IRON[2]), (x, 7, 1, 24, IRON[3]), (x - 1, 30, 4, 1, IRON[1])) for x in (6, 40)]
    bag = f.merge([f.fill((f.oval(33, 16, 5.4, 4.6), RAMP["leather"][2]), (f.oval(31.4, 14.6, 2.6, 2), RAMP["leather"][3])), f.paint((29, 15, 9, 1, RAMP["leather"][1]), (32, 9, 3, 2, ROPE[3]))])
    return f.end([*iron, back, seat, bag], (25, 30, 22, 1.4))


def sea_bags() -> np.ndarray:
    f = Room(1, 2)
    a, b = f.oval(6, 22, 5, 8), f.oval(11, 25, 4, 5.6)
    return f.end([f.fill((a, SAIL[2]), (a & (f.xx < 4), SAIL[3]), (a & (f.xx > 8), SAIL[1]), (f.box(3, 14, 6, 2), ROPE[1]), (f.box(4, 11, 4, 3), SAIL[3]), (a & (f.yy == 23), BLUE[1])),
                  f.fill((b, BLUE[1]), (b & (f.xx < 10), BLUE[2]), (f.box(9, 19, 4, 2), ROPE[2]), (f.box(9, 17, 4, 2), BLUE[2]))], (9, 30, 6, 1.4))


def mug_line(frame: int) -> np.ndarray:
    """Mugs on hooks. They keep time."""
    f = Room(3, 2)
    w = WOOD
    dx = SWING[frame]
    layers = [f.paint((2, 6, 44, 3, w[3]), (2, 6, 44, 1, w[4]), (2, 8, 44, 1, w[1]))]
    for k, r in enumerate((PINK, MINT, SAIL, BLUE, PAPER)):
        x = 5 + k * 8 + dx
        layers.append(f.paint((5 + k * 8 + 2, 9, 1, 2, BRASS[2]), line=False))
        layers.append(f.merge([f.paint((x, 12, 6, 6, r[2]), (x, 12, 6, 1, r[3]), (x, 12, 1, 6, r[3]), (x + 5, 13, 1, 5, r[1])), f.paint((x + 1, 10, 4, 1, r[2]), (x + 1, 11, 1, 1, r[1]), (x + 4, 11, 1, 1, r[1]), line=False)]))
    return f.end(layers)


def bucket_mop() -> np.ndarray:
    """For the days when the horizon is higher."""
    f = Room(1, 3)
    pail = f.drum(8, 33, 6, 2.2, 10, "steel", BLUE[2], (7,), "steel")
    mop = f.fill((f.stroke((9, 33), (12, 4)) | f.stroke((10, 33), (13, 4)), WOOD[3]), (f.stroke((10, 33), (13, 4)), WOOD[1]))
    return f.end([pail, mop], (9, 45, 7, 1.4))


def furnish(page: Page) -> None:
    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1) -> None:
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)

    looks = ["fading", "festival", "dark", "day"]
    put("ferry_window", *[ferry_window(look, k) for look in looks for k in range(4)], states=looks, frames=4)
    page.new_row()
    kinds = list(QUILTS)
    put("hanging_bed", *[hanging_bed(kind, k) for kind in kinds for k in range(4)], states=kinds, frames=4)
    put("name_board", name_board())
    page.new_row()
    put("rules_board", rules_board())
    put("timetable", timetable())
    put("key_rack", key_rack())
    put("ferry_bench", ferry_bench())
    put("guest_book", guest_book())
    put("step_crate", step_crate())
    put("sea_bags", sea_bags())
    page.new_row()
    put("ticket_counter", ticket_counter())
    put("galley_stove", *[galley(k) for k in range(4)], frames=4)
    put("telegraph", telegraph())
    put("bucket_mop", bucket_mop())
    page.new_row()
    put("rice_smoke", *[rice_smoke(k) for k in range(4)], frames=4)
    page.new_row()
    put("mug_line", *[mug_line(k) for k in range(4)], frames=4)
