"""What stands and hangs in the Royal Museum, The Crossed Anchors and the Royal Outfitters.

`make_tiles_crownhaven_interior.py` puts it on a page. Things on a back wall are two tiles high.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from palace_furniture import (BLUE, BRASS, CARPET, CLAY, CRYSTAL, DARK, GARDEN, HAIR_BROWN, HAIR_WHITE, MAHOGANY, MARBLE, OAK, PANEL, PETAL,
                              SHEET, STONE, VELVET, WHITE, framed, leaves, spectacles)
from rooms import AMBER, CREAM, INK, IRON, LEATHER, RED, STEEL, TEAL, WOOD, Room
from tiles import Page

GLASS, STRAW, HEARTH, WASH, RIB, FLAGS, CANVAS, ROSE = (RAMP[n] for n in ("case_glass", "straw", "hearth", "whitewash", "ship_rib", "inn_flags", "canvas", "rose"))


# Museum: the lobby -----------------------------------------------------------------------------------

def museum_desk() -> np.ndarray:
    """Pell's desk. Tickets, a bell under its own small glass, and a sign that asks you not to ring it."""
    f = Room(3, 2)
    m = MAHOGANY
    front = [f.paint((x, 21, 11, 7, m[3]), (x, 21, 11, 1, m[4]), (x, 27, 11, 1, m[1])) for x in (4, 18, 32)]
    tickets = f.merge([f.paint((5, 9, 8, 5, BLUE[3]), (5, 9, 8, 1, BLUE[4]), (5, 12, 8, 1, BLUE[1]), (13, 11, 3, 3, SHEET[0]), (16, 12, 2, 2, SHEET[1]))])
    dome = f.oval(24, 11, 5, 6) & (f.yy < 14)
    bell = f.merge([f.fill((dome, GLASS[2]), (dome & (f.xx < 21), GLASS[3]), (dome & (f.xx > 26), GLASS[1])), f.fill((f.oval(24, 12, 3, 3) & (f.yy < 13), BRASS[3]), (f.box(24, 8, 1, 1), BRASS[1]), line=False), f.paint((18, 14, 12, 2, WOOD[3]))])
    sign = f.merge([f.paint((33, 5, 10, 9, SHEET[0]), (33, 13, 10, 1, SHEET[2])), f.fill((f.oval(38, 10, 2.2, 2) & (f.yy < 11), BRASS[2]), line=False), f.fill((f.stroke((35, 12), (41, 6)), RED[2]), line=False)])
    return f.end([f.bench(1, 12, 46, 7, "ship_hull", "ship_hull"), *front, tickets, bell, sign], (25, 31, 22, 1.4))


def guest_book() -> np.ndarray:
    """An open book on a stand. The last forty entries are by the same person."""
    f = Room(1, 2)
    m = MAHOGANY
    book = f.shape([(1, 9), (8, 11), (15, 9), (15, 16), (8, 18), (1, 16)])
    return f.end([f.paint((7, 17, 3, 12, m[2]), (7, 17, 1, 12, m[4]), (3, 28, 10, 3, m[1]), (3, 28, 10, 1, m[3])), f.paint((2, 16, 12, 3, m[3]), (2, 18, 12, 1, m[1])),
                  f.fill((book, SHEET[0]), (book & (f.xx == 8), SHEET[2]), (book & (f.yy % 2 == 1) & (f.xx % 8 > 1) & (f.xx % 8 < 6) & (f.yy > 10) & (f.yy < 16), INK)),
                  f.fill((f.stroke((12, 9), (14, 3)), BLUE[3]))], (10, 30, 6, 1.4))


def bath_ship() -> np.ndarray:
    """The museum's largest display: the bath tub in which the first Alaric put to sea. Four men carried the glass in."""
    f = Room(4, 4)
    glass = f.box(3, 4, 58, 42)
    b = BRASS
    mast = f.paint((31, 7, 2, 24, WOOD[3]), (32, 7, 1, 24, WOOD[2]))
    sail = f.shape([(33, 9), (52, 25), (33, 27)])
    flag = f.shape([(31, 7), (24, 9), (31, 12)])
    tub = f.shape([(9, 27), (54, 27), (52, 35), (46, 41), (17, 41), (11, 35)])
    feet = [f.fill((f.oval(x, 42, 3, 2.4), b[2]), (f.oval(x - 0.6, 41.4, 1.6, 1.2), b[4])) for x in (18, 45)]
    rim = f.paint((7, 25, 49, 3, "#ffffff"), (7, 27, 49, 1, WHITE[2]))
    tap = f.merge([f.paint((7, 19, 2, 7, b[2]), (7, 19, 5, 2, b[3]), (11, 21, 1, 2, b[2]), (5, 18, 3, 1, b[3]))])
    duck = f.grid("..yy..\n..ykoo\nyyyy..\nyyyyy.\n.yyy..", {"y": RAMP["oilskin"][2], "k": INK, "o": RED[2]}, 41, 20)
    oar = f.fill((f.stroke((50, 30), (57, 40)) | f.stroke((51, 30), (58, 40)), WOOD[3]))
    img = pixel.new(f.w, f.h)
    pixel.paint(img, glass, GLASS[2])
    pixel.paint(img, glass & (f.yy > 38), GLASS[1])
    shine = np.zeros((f.h, f.w), bool)
    for x in (12, 14, 15, 44):
        shine |= f.stroke((x, 7), (x - 7, 21))
    base = f.paint((1, 46, 62, 16, MAHOGANY[2]), (1, 46, 62, 2, MAHOGANY[4]), (1, 61, 62, 1, MAHOGANY[1]), (4, 50, 56, 9, MAHOGANY[1]), (5, 51, 55, 8, MAHOGANY[3]))
    plate = f.merge([f.paint((20, 51, 24, 7, b[3]), (20, 51, 24, 1, b[4]), (20, 57, 24, 1, b[1])), f.scribble(23, 53, 18, 2, b[0])])
    frame = f.paint((2, 2, 60, 2, b[3]), (2, 3, 60, 1, b[1]), (2, 2, 2, 44, b[3]), (60, 2, 2, 44, b[1]), (2, 44, 60, 2, b[2]))
    return f.end([base, plate, f.layer(img), mast, f.fill((sail, CREAM[3]), (sail & ((f.xx + f.yy) % 9 == 0), CREAM[2]), (sail & (f.yy > 24), CREAM[1])), f.fill((flag, BLUE[2])),
                  oar, f.fill((tub, "#fffdf6"), (tub & (f.yy > 33), WHITE[2]), (tub & (f.yy > 38), WHITE[1]), (tub & (f.xx < 14), "#ffffff")), rim, *feet, tap, duck, f.fill((shine & glass, GLASS[3]), line=False), frame], (34, 61, 30, 2))


def postcards() -> np.ndarray:
    """A stand that turns. There are sixty cards of the harbor, and one of Pell, which nobody has bought yet."""
    f = Room(1, 2)
    cards = []
    ink = ("#8fcbe2", STONE[2], PETAL[2], GARDEN[2], CLAY[2], BLUE[3])
    for k, (x, y) in enumerate(((2, 5), (9, 5), (2, 11), (9, 11), (2, 17), (9, 17))):
        cards.append(f.paint((x, y, 5, 5, SHEET[0]), (x + 1, y + 1, 3, 2, ink[k]), (x + 1, y + 3, 3, 1, ink[(k + 2) % 6])))
    return f.end([f.paint((7, 2, 2, 27, IRON[2]), (7, 2, 1, 27, IRON[3]), (4, 28, 8, 2, IRON[1]), (4, 28, 8, 1, IRON[3])), *cards], (10, 30, 6, 1.4))


def velvet_rope() -> np.ndarray:
    """Two brass posts and a red rope. It has never stopped anybody, but it looks hurt when you climb over it."""
    f = Room(2, 2)
    b = BRASS
    rope = f.fill((f.stroke((4, 15), (10, 21)) | f.stroke((10, 21), (21, 21)) | f.stroke((21, 21), (27, 15)) | f.stroke((4, 16), (10, 22)) | f.stroke((10, 22), (21, 22)) | f.stroke((21, 22), (27, 16)), VELVET[2]),
                  (f.stroke((4, 15), (10, 21)) | f.stroke((10, 21), (21, 21)), VELVET[3]))
    posts = [f.paint((x, 13, 3, 16, b[2]), (x, 13, 1, 16, b[4]), (x - 1, 11, 5, 3, b[3]), (x - 1, 11, 2, 1, b[4]), (x - 2, 28, 7, 2, b[1]), (x - 2, 28, 7, 1, b[3])) for x in (2, 27)]
    return f.end([rope, *posts], (17, 30, 14, 1.2))


def no_touch() -> np.ndarray:
    """A hand with a line through it. Under it somebody has drawn a smaller hand, waving."""
    f = Room(1, 2)
    hand = f.grid(".o.o.\n.o.oo\no.o.o\nooooo\n.ooo.", {"o": SKIN}, 5, 6, line=False)
    small = f.grid("o.o\nooo\n.o.", {"o": BLUE[3]}, 6, 13, line=False)
    return f.end([f.paint((7, 17, 2, 12, WOOD[2]), (7, 17, 1, 12, WOOD[3]), (4, 28, 8, 3, WOOD[1]), (4, 28, 8, 1, WOOD[3])), f.paint((2, 3, 12, 15, SHEET[0]), (2, 17, 12, 1, SHEET[2]), (2, 3, 12, 1, BRASS[3])), hand, f.fill((f.stroke((4, 12), (11, 5)), RED[2]), line=False), small], (9, 30, 6, 1.2))


SKIN = RAMP["skin"][1]


def founders_tapestry() -> np.ndarray:
    """How the two cities began, in wool: a man on the left with a stone, a woman on the right with a lens, and a very worried fish."""
    f = Room(3, 2)
    cloth = f.box(2, 4, 44, 20)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, cloth, "#c9b88a")
    pixel.paint(img, cloth & ((f.xx + f.yy) % 4 == 0), "#bfae80")
    pixel.paint(img, cloth & (f.yy > 17), "#4f94a4")
    pixel.paint(img, cloth & (f.yy > 17) & ((f.xx // 3 + f.yy) % 3 == 0), "#7db6bd")
    pixel.paint(img, f.box(6, 13, 9, 5) | f.box(8, 10, 3, 4) | f.box(12, 11, 2, 3), STONE[3])
    pixel.paint(img, f.box(8, 9, 3, 1) | f.box(12, 10, 2, 1), CLAY[2])
    pixel.paint(img, f.oval(38, 14, 5, 4) & (f.yy < 15) | f.box(33, 15, 10, 3), RAMP["dome_glass"][2])
    pixel.paint(img, f.box(38, 8, 1, 3), BRASS[2])
    for x, coat, hair in ((18, BLUE[2], HAIR_BROWN[1]), (27, GARDEN[1], HAIR_WHITE[2])):
        pixel.grid(img, x, 8, ".hh.\n.ss.\ncccc\ncccc\n.cc.\n.kk.", {"h": hair, "s": SKIN, "c": coat, "k": INK})
    pixel.rect(img, 16, 10, 3, 2, STONE[1])
    pixel.rect(img, 31, 9, 2, 2, CRYSTAL[2])
    pixel.grid(img, 21, 19, "oo.o\nokoo\noo.o", {"o": HEARTH[2], "k": INK})
    pixel.paint(img, cloth & ((f.yy == 5) | (f.yy == 22) | (f.xx == 3) | (f.xx == 44)), VELVET[1])
    fringe = f.paint(*[(x, 24, 2, 2, BRASS[2]) for x in range(3, 45, 4)], line=False)
    return f.end([f.layer(img), fringe, f.paint((1, 2, 46, 2, BRASS[2]), (1, 2, 46, 1, BRASS[4]), (0, 1, 2, 4, BRASS[3]), (46, 1, 2, 4, BRASS[1]))])


def anchor_banner() -> np.ndarray:
    """A long blue banner with the sign of the house."""
    f = Room(2, 2)
    b = BLUE
    cloth = f.shape([(5, 5), (27, 5), (27, 26), (16, 30), (5, 26)])
    small = "..o.o.x..\n..ooxxx..\n..ororx..\n....o....\n...o.x...\n....o....\n.ooooxxx.\n....ox...\n....ox...\no...ox..x\noo..ox.xx\n.oo.ox.x.\n..ooxxx..\n....x...."
    return f.end([f.fill((cloth, b[2]), (cloth & (f.xx % 8 == 1), b[1]), (cloth & ~(pixel.shift(cloth, 1, 0) & pixel.shift(cloth, -1, 0) & pixel.shift(cloth, 0, -1)), BRASS[2])),
                  f.grid(small, {"o": BRASS[3], "x": BRASS[2], "r": CRYSTAL[2]}, 12, 9), f.paint((3, 3, 26, 2, BRASS[3]), (3, 4, 26, 1, BRASS[1]))])


# Doors. The upper tile is the top of the wall that a doorway cuts through -----------------------------

def double_door(kind: str) -> np.ndarray:
    f = Room(2, 3)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 0, 0, 32, 16, DARK[1])
    if kind == "gallery":
        m, line = MAHOGANY, MAHOGANY[0]
        pixel.rect(img, 0, 16, 32, 32, m[2])
        for x in (0, 16):
            pixel.rect(img, x, 16, 1, 32, m[4])
            pixel.rect(img, x + 15, 16, 1, 32, line)
            for y, h in ((21, 9), (33, 11)):
                pixel.rect(img, x + 3, y, 10, h, m[1])
                pixel.rect(img, x + 4, y + 1, 9, h - 1, m[3])
                pixel.rect(img, x + 4, y + 1, 9, 1, m[4])
            pixel.rect(img, 13 if x == 0 else 17, 30, 2, 3, BRASS[3])
        chain = f.fill((f.stroke((8, 28), (15, 34)) | f.stroke((15, 34), (24, 28)), STEEL[2]), line=True)
        note = f.merge([f.paint((10, 33, 12, 9, SHEET[0]), (10, 41, 12, 1, SHEET[2])), f.scribble(12, 35, 8, 3, RED[1])])
        extra = [chain, note]
    else:  # padded, so that eleven speeches stay inside
        b = BLUE
        pixel.rect(img, 0, 16, 32, 32, b[1])
        for y in range(18, 46, 7):
            for x in range(1, 31, 7):
                pixel.rect(img, x, y, 6, 6, b[2])
                pixel.rect(img, x, y, 6, 1, b[3])
                pixel.rect(img, x, y, 1, 5, blend(b[2], b[3], 0.5))
        for y in range(17, 48, 7):
            for x in range(0, 32, 7):
                pixel.put(img, x, y, BRASS[3])
        pixel.rect(img, 15, 16, 2, 32, b[0])
        extra = [f.paint((6, 23, 20, 9, BRASS[1]), (6, 23, 20, 1, BRASS[3])), f.words("HUSH", 9, 25, BRASS[4]), f.paint((13, 36, 2, 3, BRASS[3]), (17, 36, 2, 3, BRASS[3]))]
    pixel.rect(img, 0, 16, 32, 1, STONE[4])
    pixel.rect(img, 0, 17, 32, 1, STONE[1])
    pixel.rect(img, 0, 47, 32, 1, DARK[0])
    out = f.merge([f.layer(img, line=False), *extra])
    out[out[..., 3] > 0, 3] = 255
    return out


def staff_door() -> np.ndarray:
    """A door in a wall that one sees from its edge: only its top and the brass on it."""
    f = Room(1, 2)
    m = MAHOGANY
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 0, 0, 16, 32, m[2])
    pixel.rect(img, 0, 0, 2, 32, m[4])
    pixel.rect(img, 14, 0, 2, 32, m[1])
    pixel.rect(img, 6, 0, 4, 32, m[3])
    for y in (4, 26):
        pixel.rect(img, 1, y, 14, 2, BRASS[2])
        pixel.rect(img, 1, y, 6, 1, BRASS[4])
    pixel.rect(img, 0, 0, 16, 1, m[0])
    pixel.rect(img, 0, 31, 16, 1, m[0])
    return img


def dark_cover() -> np.ndarray:
    """Nothing to see: lies over the rooms behind a shut door, in the color of the tops of the walls."""
    f = Room(9, 7)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 0, 0, f.w, f.h, DARK[1])
    return img


# Museum: glass cases ---------------------------------------------------------------------------------

TREASURES = {
    # A ship in a bottle. It took nine years, and the cork is stuck.
    "1a": """
........................
.....gggggggggggg.......
...ggWWwwwwWwwwwwgg.....
..gWwwwSSwwSSSwwwwggggcc
..gWwwSSSkwSSSkwwwwwwwcC
..gwwwSSSkwSSSkwSwwwwwcC
..gwwhhhhhhhhhhhhwggggcc
..ggwwhhhhhhhhhhwgg.....
...gggggggggggggg.......
....bb........bb........
...bbb........bbb.......
""",
    # A bottle in a ship. The maker had misheard.
    "1b": """
...........cc...........
...........cC...........
...........gg...........
..........gWwg..........
.........gWwwwg.........
.........gWwwGg.........
.........gWwwGg.........
...hh....gwwwGg....hh...
...hhhhhhhhhhhhhhhhhh...
....HhhhohhhohhhohhH....
.....HHhhhhhhhhhhHH.....
""",
    # Made for a coronation by a goldsmith who had been told "small ceremony".
    "2a": """
........................
...........y............
.........y.y.y..........
.........yryry..........
.........YYYYY..........
.....vvvvvvvvvvvvvv.....
...vVVVVVVVVVVVVVVVvv...
..tvvvvvvvvvvvvvvvvvvt..
..tvvvvvvvvvvvvvvvvvvt..
....vvvvvvvvvvvvvvvv....
........................
""",
    # Very tall and three fingers wide. It has been worn once, indoors, by somebody who did not move.
    "2b": """
...........y............
..........yry...........
..........yYy...........
..........yry...........
.........yyYyy..........
.........yryry..........
.........yyyyy..........
.........yryry..........
.........YYYYY..........
......vvvvvvvvvvvv......
.....vvvvvvvvvvvvvv.....
""",
    # Boots with wings. They fly very well. Nobody has ever been in them at the time.
    "3a": """
..ww.........ww.........
.wWWw..bbb..wWWw..bbb...
.wWWWw.bbb..wWWWw.bbb...
..wWWWwbbb...wWWWwbbb...
...wWWWbBb....wWWWbBb...
....wwwbbb.....wwwbbb...
.......bbbbb......bbbbb.
.......bbbbbb.....bbbbbb
.......BBBBBB.....BBBBBB
........................
........................
""",
    # A helmet with a propeller. The propeller works. The neck was the difficulty.
    "3b": """
..pppppp....pppppp......
.pPPPPPPpppPPPPPPPp.....
..pppppp.kk.pppppp......
.........kk.............
.......ssSSss...........
.....ssSSSssssd.........
....ssSSSsssssdd........
....sSSSssssssdd........
....yyyyyyyyyyyy........
....l..........l........
.....l........l.........
""",
}
TREASURE_INK = {
    "g": RAMP["dome_glass"][1], "w": RAMP["dome_glass"][3], "W": RAMP["dome_glass"][4], "G": RAMP["dome_glass"][2], "S": CREAM[3], "k": WOOD[1], "h": CLAY[2], "H": CLAY[1], "o": BRASS[3],
    "b": LEATHER[2], "B": LEATHER[1], "c": CANVAS[2], "C": CANVAS[1], "y": BRASS[3], "Y": BRASS[1], "r": CRYSTAL[2], "v": VELVET[2], "V": VELVET[3], "t": BRASS[2],
    "p": WOOD[2], "P": WOOD[4], "s": STEEL[2], "d": STEEL[1], "l": LEATHER[1],
}
# The bottles and the boots have wood and leather where the others have none.
OWN_INK = {"1a": {"b": WOOD[3]}, "3a": {"w": WHITE[1], "W": "#ffffff"}, "3b": {"S": STEEL[3]}}


def glass_case(which: str, state: str) -> np.ndarray:
    """A treasure under glass on an oak stand, two tiles wide and two high."""
    f = Room(2, 2)
    m = OAK
    stand = f.paint((2, 19, 28, 10, m[2]), (2, 19, 28, 2, m[4]), (2, 28, 28, 1, m[1]), (4, 23, 24, 4, m[1]), (5, 24, 23, 3, m[3]), (3, 29, 4, 2, m[1]), (25, 29, 4, 2, m[1]),
                    (11, 23, 10, 4, BRASS[3]), (12, 25, 8, 1, BRASS[0]))
    treasure = f.grid(TREASURES[which], TREASURE_INK | OWN_INK.get(which, {}), 4, 7)
    shade = (18, 30, 15, 1.4)
    if state == "whole":
        glass = f.box(2, 2, 28, 17)
        shine = np.zeros((f.h, f.w), bool)
        for x in (8, 9, 12, 27):
            shine |= f.stroke((x, 4), (x - 6, 16))
        back = f.fill((glass, GLASS[2]), (glass & (f.yy > 15), GLASS[1]))
        edge = f.fill((glass & ~(pixel.shift(glass, 1, 0) & pixel.shift(glass, 0, 1)), "#ffffff"), (glass & ~(pixel.shift(glass, -1, 0)), GLASS[1]), line=False)
        few = f.fill((shine & glass & ((f.xx + f.yy) % 2 == 0), GLASS[3]), line=False)
        return f.end([stand, back, treasure, few, edge], shade)
    # In pieces: a jagged rim of glass, splinters on the floor, and the treasure has slipped to one side.
    tooth = f.box(2, 9, 28, 10) & (f.yy > 17 - np.abs((f.xx * 3) % 11 - 5) * ((f.xx < 9) | (f.xx > 24)))
    slipped = f.end([treasure])
    tilted = pixel.new(f.w, f.h)
    for x in range(f.w):  # one end lies lower than the other
        drop = max(0, x - 4) // 7
        column = slipped[:, x:x + 1]
        pixel.over(tilted, column, x, drop)
    tilted[19:] = 0
    splinters = f.fill((f.shape([(1, 31), (4, 27), (5, 31)]) | f.shape([(27, 31), (30, 28), (31, 31)]) | f.shape([(13, 31), (15, 29), (18, 31)]) | f.shape([(8, 24), (11, 22), (10, 26)]), GLASS[3]))
    bits = f.dots([(7, 31, GLASS[2]), (10, 30, GLASS[3]), (21, 30, GLASS[2]), (24, 31, GLASS[3]), (22, 22, GLASS[3])])
    return f.end([stand, f.layer(tilted, line=False), f.fill((tooth, GLASS[2]), (tooth & ~pixel.shift(tooth, 0, 1), "#ffffff")), splinters, bits], shade)


def safe_spot() -> np.ndarray:
    """A red cloth in an alcove, with chalk marks for the four corners of a display case. No doormat is red here."""
    f = Room(2, 1)
    cloth = f.box(1, 2, 30, 13)
    frame = f.box(5, 4, 22, 9)
    corners = frame & ~f.box(6, 5, 20, 7) & ((f.xx < 9) | (f.xx > 22)) & ((f.yy < 7) | (f.yy > 9))
    return f.raw([f.fill((cloth, VELVET[1]), (f.box(2, 3, 28, 11), VELVET[2]), (f.box(1, 2, 30, 1), VELVET[3]), (corners, CREAM[-1]))])


# Museum: ships in bottles ----------------------------------------------------------------------------

def bottle_ship(f: Room, x: int, low: int, w: int, h: int, glass: list[str], hull: str, sails: int) -> np.ndarray:
    """A bottle lying on its side with its neck to the right, and a ship in it."""
    body = f.oval(x + w * 0.42, low - h / 2, w * 0.42, h / 2) | f.box(x + int(w * 0.2), low - h, int(w * 0.44), h)
    neck = f.box(x + int(w * 0.75), low - h // 2 - 1, w - int(w * 0.75), 3)
    layers = [f.fill((body | neck, glass[2]), (body & (f.yy < low - h * 0.7), glass[3]), (body & (f.yy >= low - 2), glass[1])), f.paint((x + w - 1, low - h // 2 - 1, 2, 3, CANVAS[1]), line=False)]
    cx, wide = x + int(w * 0.42), max(4, int(w * 0.44))
    ship = pixel.new(f.w, f.h)
    pixel.rect(ship, cx - wide // 2 - 1, low - 3, wide + 2, 1, hull)
    pixel.rect(ship, cx - wide // 2, low - 2, wide, 1, hull)
    for k in range(sails):  # a mast, and beside it a sail like a small stair
        sx, tall = cx - wide // 2 + 1 + k * 4, h - 5 - (k == 2)
        pixel.rect(ship, sx, low - 3 - tall, 1, tall, WOOD[1])
        for y in range(1, tall):
            pixel.rect(ship, sx + 1, low - 3 - y, min(3, 1 + (tall - y)), 1, CREAM[3 if y % 3 else 2])
    return f.merge([*layers, f.layer(ship, line=False)])


def bottle_shelf(kind: int) -> np.ndarray:
    """Forty years of evenings."""
    f = Room(3, 2)
    w, G = WOOD, RAMP["dome_glass"]
    tint = (G, GLASS + ["#ffffff"], [AMBER[0], AMBER[1], AMBER[2], AMBER[3]], BLUE)
    layers = [f.paint((2, 14, 44, 2, w[3]), (2, 14, 44, 1, w[4]), (2, 25, 44, 2, w[3]), (2, 25, 44, 1, w[4]), (5, 16, 2, 2, w[1]), (41, 16, 2, 2, w[1]), (5, 27, 2, 2, w[1]), (41, 27, 2, 2, w[1]))]
    plan = (((3, 14, 17, 9, 0, CLAY[2], 2), (24, 14, 12, 7, 1, BLUE[1], 2), (38, 14, 7, 5, 2, WOOD[1], 1), (3, 25, 9, 6, 3, CREAM[2], 1), (14, 25, 20, 8, 1, WOOD[1], 3), (37, 25, 8, 6, 0, CLAY[1], 1)),
            ((3, 14, 9, 6, 2, WOOD[1], 1), (14, 14, 14, 8, 1, CLAY[2], 2), (31, 14, 13, 9, 0, BLUE[1], 2), (3, 25, 19, 8, 0, WOOD[1], 3), (25, 25, 10, 6, 3, CREAM[2], 1), (37, 25, 8, 7, 1, CLAY[1], 1)))[kind]
    for x, low, wide, tall, t, hull, sails in plan:
        layers.append(bottle_ship(f, x, low, wide, tall, tint[t], hull, sails))
    return f.end(layers)


def bottle_giant() -> np.ndarray:
    """The largest bottle in the kingdom. The ship in it is real. The crew got out before the cork went in, by two votes to one."""
    f = Room(5, 4)
    G = RAMP["dome_glass"]
    body = f.oval(20, 30, 17, 20) | f.oval(42, 30, 17, 20) | f.box(20, 10, 22, 40)
    neck = f.shape([(55, 20), (62, 25), (71, 25), (71, 36), (62, 36), (55, 41)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, body | neck, G[3])
    pixel.paint(img, (body | neck) & (f.yy < 16), G[4])
    sea = body & (f.yy > 38 + np.floor(steady.sin(f.xx * 0.55) * 1.3 + 0.5))
    pixel.paint(img, sea, "#35b8c6")
    pixel.paint(img, sea & ((f.xx + f.yy * 3) % 11 < 3), "#7fdcda")
    pixel.paint(img, sea & (f.yy > 44), "#1f8aa0")
    hull = f.shape([(13, 32), (50, 32), (46, 41), (18, 41)])
    masts = f.paint((22, 13, 2, 20, WOOD[2]), (33, 12, 2, 21, WOOD[2]), (43, 17, 2, 16, WOOD[2]), (50, 29, 6, 1, WOOD[2]))
    sails = []
    for x, y, w, h in ((17, 14, 12, 7), (16, 22, 14, 8), (28, 13, 12, 8), (27, 22, 14, 8), (39, 18, 10, 6), (39, 25, 10, 6)):
        s = f.shape([(x + 1, y), (x + w - 1, y), (x + w, y + h), (x, y + h)])
        sails.append(f.fill((s, CREAM[3]), (s & (f.xx > x + w - 4), CREAM[2]), (s & (f.yy > y + h - 2), CREAM[1])))
    ship = [masts, *sails, f.fill((hull, CLAY[1]), (hull & (f.yy < 34), BRASS[3]), (hull & (f.yy > 38), CLAY[0]), (hull & (f.yy == 36) & (f.xx % 5 == 0), CREAM[3]))]
    shine = (f.stroke((12, 18), (8, 28)) | f.stroke((13, 17), (9, 27)) | f.stroke((16, 13), (14, 16))) & body
    cork = f.paint((71, 26, 7, 10, CANVAS[2]), (71, 26, 7, 2, CANVAS[3]), (71, 34, 7, 2, CANVAS[1]), (74, 29, 1, 2, CANVAS[1]))
    cradle = [f.fill((f.shape([(x - 7, 61), (x - 5, 47), (x, 51), (x + 5, 47), (x + 7, 61)]), WOOD[2]), (f.shape([(x - 7, 61), (x - 5, 47), (x - 3, 49), (x - 4, 61)]), WOOD[4])) for x in (18, 46)]
    rail = f.paint((8, 58, 50, 4, WOOD[3]), (8, 58, 50, 1, WOOD[4]), (8, 61, 50, 1, WOOD[1]), (26, 57, 14, 5, BRASS[3]), (28, 59, 10, 1, BRASS[0]))
    return f.end([f.layer(img), *ship, f.fill((shine, "#ffffff"), line=False), cork, *cradle, rail], (36, 62, 30, 1.6))


def bottle_plan() -> np.ndarray:
    """How it is done, in four pictures. The third one only says "patience"."""
    f = Room(2, 2)
    img = pixel.new(f.w, f.h)
    for k, (x, y) in enumerate(((5, 6), (17, 6), (5, 15), (17, 15))):
        pixel.rect(img, x, y, 10, 7, "#e8f0e6")
        pixel.rect(img, x + 2, y + 5, 5, 1, CLAY[1])
        if k == 0:
            pixel.rect(img, x + 2, y + 4, 5, 1, CREAM[1])
        elif k == 1:
            pixel.rect(img, x + 4, y + 1, 1, 4, WOOD[1])
        elif k == 2:
            pixel.rect(img, x + 2, y + 2, 6, 1, INK)
            pixel.rect(img, x + 2, y + 5, 5, 1, "#e8f0e6")
        else:
            pixel.rect(img, x + 2, y + 1, 5, 4, CREAM[3])
            pixel.rect(img, x + 1, y, 7, 1, RAMP["dome_glass"][1])
    return f.end([framed(f, 2, 4, 28, 20, SHEET[1]), f.layer(img, line=False)])


# Museum: crowns --------------------------------------------------------------------------------------

def crowned_bust(kind: int) -> np.ndarray:
    """A marble head on a post, and a crown that does not fit: on top of it, on one ear, or on the nose."""
    f = Room(1, 2)
    m = MARBLE
    head = f.oval(8, 11, 4, 5)
    neck = f.box(6, 14, 4, 4) | f.shape([(3, 20), (5, 17), (11, 17), (13, 20)])
    hair = f.oval(8, 8.4, 4.4, 3.4) & (f.yy < 9)
    face = f.dots([(6, 11, m[0]), (9, 11, m[0]), (7, 14, m[1]), (8, 14, m[1])])
    crown = f.grid("y.y.y\nyryry\nYYYYY", {"y": BRASS[3], "r": (CRYSTAL[2], RED[2], GARDEN[3])[kind], "Y": BRASS[1]}, *((5, 3), (1, 7), (7, 9))[kind])
    if kind == 0:
        crown = f.grid("y.y\nyry\nYYY", {"y": BRASS[3], "r": CRYSTAL[2], "Y": BRASS[1]}, 7, 3)
    post = f.paint((3, 20, 10, 9, STONE[2]), (3, 20, 10, 1, STONE[4]), (3, 20, 2, 9, STONE[3]), (11, 20, 2, 9, STONE[1]), (2, 28, 12, 3, STONE[2]), (2, 28, 12, 1, STONE[4]), (5, 24, 6, 2, BRASS[2]))
    return f.end([post, f.fill((neck, m[2]), (neck & (f.xx > 9), m[1])), f.fill((head, m[3]), (head & (f.xx > 9), m[1]), (head & (f.xx < 6), m[4])), f.fill((hair, m[2]), (hair & (f.xx < 7), m[4])), face, crown], (9, 30, 7, 1.2))


def old_throne(side: int) -> np.ndarray:
    """One of the two thrones of the first kings. Gold, very high, and as comfortable as it looks."""
    f = Room(2, 3)
    b, v = BRASS, VELVET if side else BLUE
    back = f.shape([(6, 33), (6, 8), (10, 6), (13, 9), (16, 2), (19, 9), (22, 6), (26, 8), (26, 33)])
    pad = f.box(10, 13, 12, 19)
    arms = [f.paint((x, 24, 5, 15, b[2]), (x, 24, 5, 2, b[4]), (x + 4, 26, 1, 13, b[1])) for x in (3, 24)]
    seat = f.paint((6, 31, 20, 5, v[2]), (6, 31, 20, 1, v[3]), (6, 35, 20, 1, v[1]), (5, 36, 22, 5, b[2]), (5, 36, 22, 1, b[4]), (5, 40, 22, 1, b[1]))
    legs = f.paint((4, 41, 5, 5, b[2]), (4, 41, 1, 5, b[4]), (23, 41, 5, 5, b[1]), (3, 45, 7, 1, b[1]), (22, 45, 7, 1, b[1]))
    studs = f.dots([(x, y, v[1]) for x in (12, 16, 20) for y in (16, 21, 26)] + [(16, 5, CRYSTAL[2]), (16, 6, CRYSTAL[2]), (10, 9, RED[2]), (22, 9, RED[2])])
    return f.end([f.fill((back, b[2]), (back & (f.xx < 9), b[3]), (back & (f.xx > 23), b[1]), (back & ~pixel.shift(back, 0, 1), b[4])), f.fill((pad, v[2]), (pad & (f.yy < 15), v[3]), (pad & (f.xx > 19), v[1])), studs, legs, seat, *arms], (18, 45, 14, 1.6))


def crown_chart() -> np.ndarray:
    """Heads of kings, measured. A dotted line shows what the goldsmith was told, a solid one what was true."""
    f = Room(3, 2)
    img = pixel.new(f.w, f.h)
    for k, (w, h) in enumerate(((3.4, 4.4), (4.4, 5), (3.8, 5.6), (5, 4.6))):
        cx = 9 + k * 10
        head = f.oval(cx, 17, w, h)
        pixel.paint(img, head, SHEET[2])
        pixel.paint(img, head & f.oval(cx, 17, w - 1, h - 1), SHEET[0])
        pixel.rect(img, int(cx - w), 14, int(w * 2), 1, RED[2])
        for x in (int(cx) - 2, int(cx) + 1):
            pixel.rect(img, x, 17, 1, 2, INK)
        pixel.rect(img, int(cx) - 1, 20, 2, 1, INK)
        small = int(w) - 1
        for x in range(int(cx) - small, int(cx) + small + 1, 2):
            pixel.put(img, x, 10, BLUE[2])
        pixel.rect(img, int(cx) - 1, 11, 3, 2, BRASS[2])
        pixel.put(img, int(cx) - 1, 10, BRASS[2])
        pixel.put(img, int(cx) + 1, 10, BRASS[2])
    return f.end([f.paint((2, 5, 44, 20, SHEET[1]), (2, 5, 44, 1, SHEET[0]), (2, 24, 44, 1, SHEET[2])), f.layer(img, line=False), f.paint((1, 3, 46, 2, WOOD[3]), (1, 3, 46, 1, WOOD[4]))])


def crown_box() -> np.ndarray:
    """An open drawer full of spare crowns, by size: small, smaller, thimble."""
    f = Room(2, 1)
    crowns = [f.grid(rows, {"y": BRASS[3], "Y": BRASS[1], "r": gem}, x, y) for rows, gem, x, y in (("y.y.y\nyryry\nYYYYY", RED[2], 4, 4), ("y.y.y\nyryry\nYYYYY", CRYSTAL[2], 11, 3), ("y.y\nyry\nYYY", GARDEN[3], 18, 5), ("y.y\nYYY", RED[2], 23, 6))]
    return f.end([f.paint((1, 6, 30, 9, OAK[2]), (1, 6, 30, 1, OAK[4]), (2, 7, 28, 4, VELVET[1]), (1, 14, 30, 1, OAK[1]), (14, 12, 4, 1, BRASS[3])), *crowns], (18, 14, 14, 1.2))


# Museum: flying machines that did not ----------------------------------------------------------------

def flyer_wings() -> np.ndarray:
    """A man was to lie in the middle and flap. It has flown once: down."""
    f = Room(6, 3)
    layers = []
    for s in (-1, 1):
        at = lambda x, y: (48 + s * x, y)
        wing = f.shape([at(5, 15), at(20, 4), at(40, 7), at(46, 18), at(37, 17), at(30, 25), at(22, 20), at(14, 27), at(5, 23)])
        broken = s == 1
        layers.append(f.fill((wing, CREAM[2]), (wing & (f.yy < 13), CREAM[3]), (wing & (f.yy > 20), CREAM[1])))
        bones = np.zeros((f.h, f.w), bool)
        for a, b in (((4, 18), (20, 5)), ((20, 5), (45, 17)), ((12, 11), (14, 26)), ((20, 5), (30, 24)), ((20, 5), (37, 16))):
            bones |= f.stroke(at(*a), at(*b))
        layers.append(f.fill((bones, WOOD[2]), (pixel.shift(bones, 0, 1) & wing & ~bones, WOOD[3]), line=False))
        if broken:
            layers.append(f.paint((78, 10, 7, 6, BLUE[3]), (78, 10, 7, 1, CREAM[1]), (78, 15, 7, 1, CREAM[1]), line=False))
            layers.append(f.fill((f.stroke((86, 16), (91, 25)) | f.stroke((87, 16), (92, 25)), CREAM[2])))
    body = f.paint((44, 11, 8, 18, WOOD[2]), (44, 11, 2, 18, WOOD[4]), (50, 11, 2, 18, WOOD[1]), (42, 15, 12, 2, LEATHER[2]), (42, 22, 12, 2, LEATHER[2]))
    tail = f.fill((f.shape([(44, 28), (52, 28), (56, 39), (48, 36), (40, 39)]), CREAM[2]))
    stand = f.merge([f.paint((46, 30, 4, 14, IRON[2]), (46, 30, 1, 14, IRON[3]), (36, 43, 24, 3, WOOD[2]), (36, 43, 24, 1, WOOD[4])), f.paint((41, 38, 14, 5, BRASS[3]), (43, 40, 10, 1, BRASS[0]))])
    return f.end([tail, *layers, body, stand], (50, 45, 14, 1.6))


def flyer_chair() -> np.ndarray:
    """An armchair with five umbrellas. The inventor asked for a sixth, on the way down."""
    f = Room(3, 4)
    layers = []
    tops = ((8, 15, 7, PETAL), (38, 14, 7, GARDEN), (16, 8, 8, BLUE), (32, 7, 8, CLAY), (24, 13, 9, BRASS))
    for x, y, r, ramp in tops:
        layers.append(f.fill((f.stroke((x, y), (24, 40)), IRON[2])))
        dome = f.oval(x, y, r, r * 0.8) & (f.yy < y)
        rib = f.stroke((x, y - r * 0.8), (x - r * 0.4, y - 1)) | f.stroke((x, y - r * 0.8), (x + r * 0.4, y - 1))
        layers.append(f.fill((dome, ramp[2]), (dome & (f.xx < x - r * 0.4), ramp[3]), (dome & (f.xx > x + r * 0.45), ramp[1]), (dome & rib, ramp[1])))
    v = GARDEN
    chair = [f.paint((13, 36, 22, 12, v[1]), (13, 36, 22, 2, v[3]), (15, 38, 18, 9, v[2])), f.paint((10, 44, 6, 13, v[2]), (10, 44, 6, 2, v[3]), (32, 44, 6, 13, v[1]), (32, 44, 6, 2, v[3])), f.paint((15, 47, 18, 5, v[3]), (15, 52, 18, 5, v[2]), (15, 56, 18, 1, v[1])),
             f.paint((11, 57, 3, 4, WOOD[1]), (34, 57, 3, 4, WOOD[1])), f.paint((15, 48, 18, 2, LEATHER[2]), (23, 47, 3, 4, BRASS[3]))]
    return f.end([*layers, *chair], (26, 61, 18, 1.6))


def flyer_kite() -> np.ndarray:
    """A kite the size of a barn door, folded for the wall. Tied to its tail is one shoe."""
    f = Room(3, 2)
    kite = f.shape([(20, 2), (36, 11), (20, 25), (4, 11)])
    parts = [(kite, VELVET[2]), (kite & (f.xx >= 20) & (f.yy < 11), BRASS[3]), (kite & (f.xx < 20) & (f.yy >= 11), BRASS[3]), (kite & (f.xx >= 20) & (f.yy >= 11), VELVET[1]), (kite & ((f.xx == 20) | (f.yy == 11)), WOOD[1])]
    tail = f.fill((f.stroke((21, 24), (28, 22)) | f.stroke((28, 22), (34, 25)) | f.stroke((34, 25), (41, 20)), CREAM[2]))
    bows = [f.grid("o.o\n.o.\no.o", {"o": c}, x, y, line=False) for x, y, c in ((26, 21, PETAL[2]), (32, 23, BLUE[3]))]
    shoe = f.fill((f.shape([(39, 15), (42, 15), (42, 18), (46, 20), (46, 23), (39, 23)]), LEATHER[2]), (f.box(39, 22, 7, 1), LEATHER[0]))
    return f.end([f.fill(*parts), tail, *bows, shoe])


def flyer_plan() -> np.ndarray:
    """White lines on blue. Somebody has written "why not?" on it, and somebody else has written why not."""
    f = Room(2, 2)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 3, 5, 26, 19, BLUE[2])
    pixel.rect(img, 3, 5, 26, 1, BLUE[3])
    for x in range(7, 29, 5):
        pixel.rect(img, x, 6, 1, 18, blend(BLUE[2], BLUE[3], 0.35))
    for y in (10, 15, 20):
        pixel.rect(img, 3, y, 26, 1, blend(BLUE[2], BLUE[3], 0.35))
    lines = f.stroke((6, 14), (14, 9)) | f.stroke((14, 9), (16, 14)) | f.stroke((16, 14), (18, 9)) | f.stroke((18, 9), (26, 14)) | f.stroke((14, 17), (18, 17)) | f.stroke((16, 9), (16, 19))
    pixel.paint(img, lines, "#ffffff")
    pixel.rect(img, 5, 21, 7, 1, "#ffffff")
    pixel.rect(img, 15, 21, 12, 1, RED[3])
    pixel.rect(img, 15, 19, 9, 1, RED[3])
    return f.end([f.layer(img), f.paint((2, 3, 3, 3, BRASS[3]), (27, 3, 3, 3, BRASS[3]), line=False)])


# Museum: the sound archive ---------------------------------------------------------------------------

# Color of the cylinder, of its band, of the horn. The first six are wax, the others glass.
CYLINDERS = (("#7a4a2c", CREAM[3], BRASS), ("#d8b277", BLUE[2], BRASS), ("#4a3a3c", RED[2], CLAY), ("#b8763f", GARDEN[2], BRASS), ("#efdfb4", VELVET[1], BLUE), ("#96573a", CREAM[2], GARDEN),
             ("#6cc7b0", BRASS[3], BRASS), ("#7debff", BLUE[1], ROSE), ("#b9a2dc", BRASS[3], BRASS), ("#e79ab4", CREAM[3], CLAY), ("#9fd48a", BRASS[2], BLUE), ("#f0b45a", RED[1], GARDEN))


def cylinder_stand(which: int) -> np.ndarray:
    """A cylinder on its spindle and the horn that listens for it. Every one has another color and a number nobody has written down."""
    f = Room(2, 2)
    color, band, horn = CYLINDERS[which]
    m = MAHOGANY
    dark, lit = blend(color, DARK[1], 0.35), blend(color, "#ffffff", 0.45)
    post = f.paint((4, 19, 24, 3, m[4]), (4, 21, 24, 2, m[2]), (7, 23, 3, 7, m[2]), (7, 23, 1, 7, m[3]), (22, 23, 3, 7, m[1]), (9, 26, 13, 1, m[1]))
    roll = f.paint((6, 8, 7, 11, color), (6, 8, 2, 11, lit), (11, 8, 2, 11, dark), (6, 11, 7, 1, band), (6, 15, 7, 1, band), (8, 6, 3, 2, BRASS[3]), (5, 18, 9, 1, BRASS[2]))
    grooves = f.dots([(x, y, dark) for y in (9, 13, 17) for x in (8, 10)])
    bell = f.shape([(17, 14), (22, 4), (29, 3), (30, 13), (24, 15)])
    mouth = f.oval(26, 8, 4.4, 5.4)
    neck = f.fill((f.stroke((14, 17), (18, 14)) | f.stroke((14, 18), (19, 14)), BRASS[2]))
    return f.end([post, neck, f.fill((bell, horn[2]), (bell & (f.xx < 21), horn[1])), f.fill((mouth, horn[3]), (f.oval(26.4, 8.4, 3, 4), horn[1]), (f.oval(26.8, 9, 1.6, 2.4), horn[0])), roll, grooves], (18, 30, 14, 1.4))


def archive_shelf(kind: int) -> np.ndarray:
    """Speeches. Four hundred of them, and every one goes on a little longer than the one before."""
    f = Room(3, 2)
    w = MAHOGANY
    layers = [f.paint((1, 2, 46, 25, w[1]), (1, 2, 46, 2, w[4]), (1, 2, 2, 25, w[3]), (45, 2, 2, 25, w[2]), (1, 25, 46, 2, w[2]))]
    img = pixel.new(f.w, f.h)
    colors = ("#7a4a2c", "#d8b277", "#efdfb4", "#96573a", "#b8763f", "#6cc7b0", "#4a3a3c", "#b9a2dc")
    for j in range(3):
        for i in range(8):
            x, y, n = 4 + i * 5 + i // 4, 5 + j * 7, i * 5 + j * 3 + kind * 7
            if n % 11 == 4:
                continue
            c = colors[n % 8]
            pixel.rect(img, x, y, 4, 5, blend(c, DARK[1], 0.35))
            pixel.rect(img, x, y, 3, 4, c)
            pixel.rect(img, x + 1, y + 1, 1, 2, DARK[0])
    boards = f.paint((3, 10, 42, 2, w[3]), (3, 17, 42, 2, w[3]), line=False)
    return f.end([*layers, boards, f.layer(img, line=False)])


def index_drawers() -> np.ndarray:
    """The catalogue. Under S for "shanty" there is a card that says "ask him"."""
    f = Room(2, 2)
    m = OAK
    layers = [f.paint((2, 6, 28, 25, m[2]), (2, 6, 28, 3, m[4]), (2, 6, 1, 25, m[3]), (29, 9, 1, 22, m[1]), (2, 30, 28, 1, m[1]))]
    for j in range(3):
        for i in range(3):
            x, y = 4 + i * 9, 11 + j * 6
            layers.append(f.paint((x, y, 7, 5, m[3]), (x, y, 7, 1, m[4]), (x, y + 4, 7, 1, m[1]), (x + 2, y + 2, 3, 1, SHEET[0]), line=False))
    layers.append(f.paint((22, 18, 8, 6, m[3]), (22, 18, 8, 1, m[4]), (23, 14, 6, 4, SHEET[0]), (23, 16, 6, 1, SHEET[2])))
    layers.append(f.merge([f.paint((4, 2, 8, 4, SHEET[1]), (4, 2, 8, 1, SHEET[0]))]))
    layers.append(spectacles(f, 14, 2))
    return f.end(layers, (18, 31, 14, 1.2))


def listening_chair() -> np.ndarray:
    """A deep chair with ears. The left ear is worn, so he always sat on the same side of her."""
    f = Room(2, 2)
    r = CLAY
    back = f.oval(16, 10, 10, 9) | f.box(6, 10, 20, 13)
    ears = f.box(3, 6, 5, 12) | f.box(24, 6, 5, 12)
    horn = [f.fill((f.shape([(8, 8), (2, 2), (0, 6)]), BRASS[3])), f.fill((f.shape([(24, 8), (30, 2), (32, 6)]), BRASS[2]))]
    return f.end([f.paint((5, 27, 3, 4, WOOD[1]), (24, 27, 3, 4, WOOD[1])), f.fill((back, r[2]), (back & (f.yy < 5), r[3]), (back & ((f.xx - 16) % 5 == 0) & (f.yy % 5 == 2) & (f.yy < 17), r[1])), *horn,
                  f.fill((ears, r[2]), (ears & (f.yy < 8), r[3]), (ears & ((f.xx == 7) | (f.xx == 28)), r[1])), f.paint((7, 18, 18, 5, r[3]), (7, 23, 18, 4, r[2]), (7, 27, 18, 1, r[1])), f.paint((3, 17, 5, 10, r[2]), (3, 17, 5, 2, r[3]), (24, 17, 5, 10, r[1]), (24, 17, 5, 2, r[3]))], (18, 30, 14, 1.6))


# The Crossed Anchors ---------------------------------------------------------------------------------

def egg(f: Room, x: int, y: int) -> np.ndarray:
    """A fried egg on a plate, four pixels of comfort."""
    return f.merge([f.fill((f.oval(x + 4, y + 2.4, 4.4, 2.6), "#fffaf0"), (f.oval(x + 4, y + 3, 4.4, 2) & (f.yy > y + 3), CREAM[1])), f.paint((x + 2, y + 1, 4, 2, "#ffffff"), (x + 3, y + 1, 2, 2, AMBER[3]), (x + 3, y + 1, 1, 1, AMBER[4]), line=False)])


def inn_counter() -> np.ndarray:
    """Built from the rail of a ship that came home. Breakfast is on it, whatever the hour."""
    f = Room(7, 2)
    w, r = WOOD, RIB
    front = pixel.new(f.w, f.h)
    for x in range(4, 108, 13):
        pixel.rect(front, x, 20, 11, 8, r[1])
        pixel.rect(front, x + 1, 21, 10, 7, r[3])
        pixel.rect(front, x + 1, 21, 9, 6, r[2])
    rope = pixel.new(f.w, f.h)
    for x in range(3, 109):
        y = 19 + abs((x - 3) % 26 - 13) * -3 // 13 + 5
        pixel.rect(rope, x, y, 1, 2, CANVAS[3] if (x // 2) % 2 else CANVAS[2])
    plates = f.merge([f.paint((4, 13 - k * 2, 10, 2, "#fffaf0"), (4, 14 - k * 2, 10, 1, CREAM[1]), line=k == 0) for k in range(4)])
    basket = f.merge([f.fill((f.oval(26, 13, 8, 4) & (f.yy > 11), STRAW[2]), (f.oval(26, 13, 8, 4) & (f.yy > 11) & ((f.xx + f.yy) % 2 == 0), STRAW[3])), *[f.fill((f.oval(x, y, 2.2, 2.4), c), line=True) for x, y, c in ((22, 9, "#fff3df"), (27, 8, HEARTH[3]), (31, 10, "#fff3df"), (24, 11, HEARTH[3]), (28, 11, "#fff3df"))]])
    loaf = f.fill((f.shape([(40, 16), (39, 11), (43, 8), (54, 8), (57, 12), (56, 16)]), HEARTH[2]), (f.shape([(41, 11), (44, 9), (53, 9), (55, 11)]), HEARTH[3]), (f.stroke((45, 9), (43, 13)) | f.stroke((49, 9), (47, 13)) | f.stroke((53, 9), (51, 13)), HEARTH[1]))
    pot = f.merge([f.fill((f.oval(69, 11, 6, 5), BLUE[2]), (f.oval(67, 9, 3, 2.6), BLUE[3]), (f.oval(69, 6.6, 3, 1.6), BLUE[1])), f.fill((f.stroke((74, 10), (78, 6)) | f.stroke((74, 11), (79, 7)), BLUE[2])), f.dots([(69, 4, BRASS[3])])])
    jar = f.merge([f.paint((85, 6, 8, 11, GLASS[2]), (85, 6, 2, 11, GLASS[3]), (86, 10, 6, 6, HEARTH[1]), (84, 4, 10, 2, BRASS[2]), (84, 4, 10, 1, BRASS[4]))])
    return f.end([f.bench(1, 12, 110, 6, "wood", "ship_rib"), f.layer(front, line=False), f.layer(rope), plates, basket, loaf, pot, jar, egg(f, 97, 11)], (57, 31, 54, 1.4))


def galley_stove(frame: int) -> np.ndarray:
    """From the flagship of a fleet, with the rail that keeps the pots on it in a storm."""
    f = Room(3, 3)
    r = IRON
    h = RAMP["hearth"]
    layers = [f.paint((34, 0, 6, 20, r[2]), (34, 0, 2, 20, r[3]), (39, 0, 1, 20, r[1]), (33, 14, 8, 2, r[3])), f.paint((3, 24, 42, 21, r[2]), (3, 24, 42, 2, r[3]), (3, 24, 2, 21, r[3]), (43, 26, 2, 19, r[1]), (5, 45, 4, 2, r[1]), (39, 45, 4, 2, r[1])),
              f.paint((7, 30, 15, 11, r[1]), (8, 31, 13, 9, r[2]), (26, 30, 15, 11, r[1]), (27, 31, 13, 9, r[2]), (12, 33, 6, 1, BRASS[3]), (31, 33, 6, 1, BRASS[3]), line=False),
              f.paint((9, 36, 11, 4, "#3a2430"), *[(10 + k * 3, 37 - (k + frame) % 2, 2, 3, h[2 + (k + frame) % 2]) for k in range(3)], line=False),
              f.paint((2, 21, 44, 1, BRASS[3]), (4, 21, 1, 4, BRASS[2]), (24, 21, 1, 4, BRASS[2]), (43, 21, 1, 4, BRASS[2]))]
    pan = f.merge([f.paint((6, 20, 14, 3, r[1]), (6, 20, 14, 1, r[3]), (20, 20, 6, 1, WOOD[2])), f.paint((8, 19, 4, 1, "#ffffff"), (9, 18, 2, 1, AMBER[3]), (14, 19, 4, 1, "#ffffff"), (15, 18, 2, 1, AMBER[3]), line=False)])
    kettle = f.merge([f.fill((f.oval(35, 18, 6, 5), RAMP["copper"][2]), (f.oval(33, 16, 2.6, 2.4), RAMP["copper"][4])), f.fill((f.stroke((41, 17), (45, 13)), RAMP["copper"][1])), f.dots([(35, 12, r[1]), (34, 12, r[1])])])
    puff = [[(45, 10), (46, 9)], [(44, 7), (45, 6), (46, 6)], [(45, 4), (44, 3), (43, 4)], [(46, 1), (45, 2)]][frame]
    return f.raw([f.end([*layers, pan, kettle], (26, 46, 22, 1.4)), f.dots([(x, y, "#fffaf0") for x, y in puff])])


def pans_rack() -> np.ndarray:
    f = Room(2, 2)
    pans = []
    for x, y, rx, r in ((7, 15, 4.6, RAMP["copper"]), (17, 17, 5.4, IRON), (26, 14, 3.6, RAMP["copper"])):
        pans.append(f.merge([f.paint((x, 6, 1, int(y - rx) - 4, r[1]), line=True), f.fill((f.oval(x, y, rx, rx), r[2]), (f.oval(x - 1, y - 1, rx - 2, rx - 2), r[3]), (f.oval(x, y, rx, rx) & (f.xx + f.yy > x + y + rx), r[1]))]))
    return f.end([f.paint((1, 5, 30, 2, RIB[3]), (1, 5, 30, 1, RIB[4])), *pans])


def ships_bell() -> np.ndarray:
    """Rung at six for breakfast, and once a year for longer."""
    f = Room(2, 2)
    b = RAMP["bellmetal"]
    bell = f.shape([(12, 11), (20, 11), (21, 17), (25, 22), (7, 22), (11, 17)])
    return f.end([f.paint((3, 5, 26, 3, RIB[2]), (3, 5, 26, 1, RIB[4]), (4, 8, 3, 6, RIB[2]), (25, 8, 3, 6, RIB[1])), f.paint((14, 8, 4, 4, IRON[2])), f.fill((bell, b[2]), (bell & (f.xx < 13), b[4]), (bell & (f.xx > 19), b[1]), (bell & (f.yy == 20), b[1]), (bell & (f.yy == 13), b[3])),
                  f.paint((15, 22, 3, 2, IRON[1])), f.fill((f.stroke((16, 24), (16, 30)), CREAM[2])), f.paint((15, 28, 3, 3, RED[2]))])


SHIPS = (("TERN", 0), ("OLD KIT", 0), ("MARIGOLD", 1), ("LARK", 1))


def ship_names() -> np.ndarray:
    """Name boards of ships that did not come home. No two are painted alike. There is a light under every one."""
    f = Room(5, 2)
    paint = (BLUE, CLAY, GARDEN, VELVET)
    layers = []
    for k, (name, row) in enumerate(SHIPS):
        x, y = (2, 32, 2, 50)[k], (5, 5, 16, 16)[k]
        w, r = len(name) * 4 + (8 if k != 1 else 14), paint[k]
        layers.append(f.merge([f.paint((x, y, w, 9, r[2]), (x, y, w, 1, r[3]), (x, y + 8, w, 1, r[1]), (x + 1, y + 1, 1, 1, BRASS[3]), (x + w - 2, y + 1, 1, 1, BRASS[3])), f.words(name, x + (w - len(name) * 4 + 1) // 2, y + 2, CREAM[3])]))
    layers.append(f.fill((f.stroke((70, 10), (76, 12)) | f.stroke((70, 11), (76, 13)), CANVAS[2])))
    for x in (24, 44, 74):
        layers.append(f.merge([f.paint((x, 26, 3, 3, CREAM[3]), (x + 2, 26, 1, 3, CREAM[1])), f.dots([(x + 1, 25, AMBER[3]), (x + 1, 24, AMBER[4])])]))
    layers.append(f.paint((1, 28, 78, 2, RIB[3]), (1, 28, 78, 1, RIB[4])))
    return f.end(layers)


def truth_board() -> np.ndarray:
    """What there is for breakfast."""
    f = Room(3, 2)
    egg_sign = f.grid(".www..\nwwyyw.\nwwyyww\n.wwww.", {"w": "#ffffff", "y": AMBER[2]}, 35, 6, line=False)
    return f.end([f.paint((2, 3, 44, 25, RIB[3]), (2, 3, 44, 1, RIB[4]), (2, 27, 44, 1, RIB[1])), f.paint((4, 5, 40, 21, "#33414a"), line=False), f.words("EGGS", 8, 7, "#ffffff"), f.words("TOAST", 8, 13, "#d3dcd8"), f.words("TRUTH", 8, 19, AMBER[3]), egg_sign, f.paint((30, 15, 11, 1, "#8fa0a0"), (30, 21, 8, 1, "#8fa0a0"), line=False)])


def crossed_anchors() -> np.ndarray:
    """The sign of the house: two real anchors, one from each side of an old quarrel. They cross high up."""
    f = Room(3, 2)
    layers = []
    for side, r in ((1, BRASS), (-1, IRON)):
        c, n = float(steady.cos(np.radians(52))), float(steady.sin(np.radians(52)))
        x, y = np.round((f.xx + 0.5 - 24) * side / 1.22, 6), np.round((f.yy + 0.5 - 11) / 1.22, 6)
        v, u = x * n + y * c + 8, y * n - x * c  # along the shank from its ring, and across it
        wide = np.abs(u)
        ring = (u * u + v * v <= 3.1 ** 2) & (u * u + v * v >= 1.2 ** 2)
        shank, stock = (wide <= 1.3) & (v > 2) & (v < 26.5), (np.abs(v - 5.6) <= 1.1) & (wide <= 5.2)
        reach = u * u + (v - 19.5) ** 2
        arms = (reach <= 7.9 ** 2) & (reach >= 5.4 ** 2) & (v > 20)
        flukes = (v > 15) & (v < 21) & (np.abs(wide - 6.8) <= (v - 15) * 0.42)
        lit = u * side < -0.2 if side > 0 else u < -0.2
        layers.append(f.fill((ring | shank | stock | arms | flukes, r[2]), ((shank | arms | flukes) & lit & (wide < 1.3), r[3]), (flukes & (u < 0), r[3]), (arms & (u > 1), r[1])))
    return f.end(layers)


def old_anchor() -> np.ndarray:
    """The sign of the house: a real anchor, scrubbed every spring, with its rope still round it."""
    f = Room(2, 2)
    ring = f.oval(16, 4.6, 3.6, 3.4) & ~f.oval(16, 4.6, 1.8, 1.7)
    shank, stock = f.box(14, 7, 4, 21), f.box(9, 9, 14, 3)
    arms = f.oval(16, 18.5, 12, 11) & ~f.oval(16, 15.5, 9.6, 9.6) & (f.yy > 19)
    flukes = f.shape([(2, 21), (5, 14), (9, 21), (6, 23)]) | f.shape([(29, 21), (26, 14), (22, 21), (25, 23)])
    iron = f.fill((arms | flukes | shank | stock | ring, IRON[2]), (f.box(14, 7, 1, 20) | f.box(9, 9, 14, 1), IRON[3]), (f.box(17, 8, 1, 20) | f.box(9, 11, 14, 1), IRON[1]),
                  (flukes & (f.xx < 5) | f.shape([(26, 14), (22, 21), (24, 21)]), IRON[3]), (arms & (f.yy > 27), IRON[1]))
    turns = f.shape([(12, 13), (20, 16), (20, 19), (12, 16)]) | f.shape([(12, 18), (20, 21), (20, 24), (12, 21)])
    rope = f.fill((turns, CANVAS[3]), (turns & ((f.xx + f.yy) % 3 == 0), CANVAS[1]))
    return f.end([iron, rope])


def porthole() -> np.ndarray:
    f = Room(2, 2)
    ring, hole = f.oval(16, 16, 10, 9.4), f.oval(16, 16, 7.4, 7)
    return f.end([f.fill((ring, BRASS[2]), (ring & (f.xx + f.yy < 27), BRASS[4]), (ring & (f.xx + f.yy > 38), BRASS[1])), f.fill((hole, "#a9dcea"), (hole & (f.oval(13, 13, 4, 1.8) | f.oval(18, 12, 3, 1.6)), "#fffaf0"), (hole & (f.yy > 17), "#35b8c6"), (hole & (f.yy == 19) & (f.xx % 5 < 3), "#7fdcda"), line=False),
                  f.dots([(x, y, BRASS[0]) for x, y in ((16, 7), (7, 16), (24, 16), (16, 24), (10, 10), (22, 10), (10, 22), (22, 22))])])


def coat_pegs() -> np.ndarray:
    """Oilskins, a sailor's cap, and one small coat that has hung there for a long time and is brushed every week."""
    f = Room(3, 2)
    y, b = RAMP["oilskin"], BLUE
    def coat(cx: int, half: int, low: int, r: list[str]) -> np.ndarray:
        """Hung by its collar: shoulders, two empty sleeves, a row of buttons."""
        cuff = low - 5
        body = f.shape([(cx - 2, 8), (cx + 2, 8), (cx + half - 1, 11), (cx + half - 1, low), (cx - half + 1, low), (cx - half + 1, 11)])
        arms = f.box(cx - half - 1, 12, 3, cuff - 12) | f.box(cx + half - 1, 12, 3, cuff - 12) | f.box(cx - half, 11, half * 2 + 1, 2)
        seams = f.box(cx - half + 2, 14, 1, low - 14) | f.box(cx + half - 2, 14, 1, low - 14)
        cuffs = f.box(cx - half - 1, cuff - 2, 3, 1) | f.box(cx + half - 1, cuff - 2, 3, 1)
        return f.fill((body | arms, r[2]), (f.box(cx - half + 3, 11, max(half - 4, 1), low - 11), r[3]), (seams | cuffs | f.box(cx, 11, 1, low - 11), r[0]), (f.box(cx + half - 1, 12, 3, cuff - 14), r[1]),
                      (f.box(cx - half - 1, 12, 1, cuff - 14), r[3]), (f.box(cx - 2, 8, 5, 2), r[1]), (f.box(cx + 2, 13, 1, low - 14) & (f.yy % 4 == 0), BRASS[4]))

    cap = f.merge([f.fill((f.oval(40, 7, 5, 3), "#fffaf0"), (f.box(36, 8, 8, 2), b[1])), f.dots([(39, 8, BRASS[3]), (40, 8, BRASS[3])])])
    return f.end([f.paint((1, 4, 46, 3, RIB[2]), (1, 4, 46, 1, RIB[4]), *[(x, 6, 1, 2, BRASS[3]) for x in (9, 25, 40)]), coat(9, 6, 28, y), coat(25, 6, 27, b), coat(40, 4, 20, RED), cap])


def breakfast_table(kind: int) -> np.ndarray:
    """Eggs, toast, and a place for whoever looks as if they need one."""
    f = Room(3, 2)
    table = f.bench(1, 10, 46, 9, "wood")
    toast = f.fill((f.box(20, 11, 5, 4) | f.box(21, 10, 3, 1), HEARTH[3]), (f.box(20, 14, 5, 1), HEARTH[1]))
    x = 35 if kind else 4
    mug = f.paint((x, 9, 4, 5, BLUE[2]), (x, 9, 4, 1, LEATHER[1]), (x, 10, 1, 4, BLUE[3]), (x + 4, 10, 1, 3, BLUE[1]))
    if kind == 0:
        vase = f.merge([leaves(f, [(40, 12, -110, 6), (41, 12, -70, 6)]), f.grid(".p.\npyp\n.p.", {"p": PETAL[3], "y": AMBER[3]}, 39, 4), f.paint((39, 10, 4, 5, GLASS[1]), (39, 10, 1, 5, GLASS[3]))])
        rest = [egg(f, 27, 13), vase, egg(f, 10, 12)]
    else:  # an empty plate, a fork, and a letter that somebody will finish after breakfast
        plate = f.merge([f.fill((f.oval(11, 14, 5.6, 2.6), "#fffaf0"), (f.oval(11, 14, 3.4, 1.4), CREAM[2])), f.dots([(10, 14, HEARTH[1]), (12, 13, HEARTH[1])]), f.fill((f.stroke((13, 12), (19, 15)), STEEL[3]))])
        letter = f.merge([f.paint((28, 12, 8, 5, SHEET[0]), (28, 16, 8, 1, SHEET[2])), f.scribble(29, 13, 6, 2)])
        rest = [plate, letter]
    return f.end([table, *rest, toast, mug], (25, 30, 22, 1.6))


def keg_stool() -> np.ndarray:
    f = Room(1, 1)
    w = WOOD
    return f.end([f.paint((3, 6, 10, 9, w[2]), (3, 6, 2, 9, w[3]), (11, 6, 2, 9, w[1]), (3, 9, 10, 1, IRON[2]), (3, 13, 10, 1, IRON[2])), f.fill((f.oval(8, 5, 5.6, 2.8), w[1]), (f.oval(8, 4.4, 5.6, 2.6), BLUE[2]), (f.oval(7, 4, 3, 1.2), BLUE[3]))], (9, 14.4, 7, 1.4))


def inn_bunk(ramp: list[str], tidy: bool) -> np.ndarray:
    """Two beds, one above the other, as at sea. The upper one has a rail, for the first night ashore."""
    f = Room(2, 3)
    r = RIB
    layers = [f.paint((1, 3, 3, 44, r[2]), (1, 3, 1, 44, r[4]), (28, 3, 3, 44, r[2]), (30, 3, 1, 44, r[1]))]
    for y in (8, 29):
        fold = 14 if tidy else 18
        layers.append(f.paint((3, y, 26, 10, ramp[2]), (3, y, 26, 1, ramp[3]), (4, y - 2, 8, 6, "#fffaf0"), (4, y + 3, 8, 1, CREAM[1]), (fold, y, 1, 10, ramp[1]), (12, y, 3, 10, CREAM[3]), (3, y + 10, 26, 4, r[2]), (3, y + 10, 26, 1, r[4]), (3, y + 13, 26, 1, r[1])))
        layers.append(f.paint(*[(x, y + 3 + (x // 4) % 2 * 3, 2, 1, ramp[3]) for x in range(17, 28, 4)], line=False))
    layers.append(f.paint((14, 5, 15, 2, r[3]), (14, 5, 15, 1, r[4]), (20, 6, 1, 4, r[2])))
    layers.append(f.paint((25, 22, 1, 24, r[3]), (20, 22, 1, 24, r[3]), *[(20, y, 6, 1, r[4]) for y in range(25, 46, 5)]))
    return f.end(layers, (18, 46, 14, 1.4))


def sea_chest() -> np.ndarray:
    f = Room(1, 1)
    c = CLAY
    return f.end([f.paint((1, 6, 14, 9, c[1]), (1, 6, 14, 1, c[3]), (1, 3, 14, 4, c[2]), (1, 3, 14, 1, c[3]), (1, 14, 14, 1, c[0]), (3, 3, 1, 12, BRASS[2]), (12, 3, 1, 12, BRASS[2]), (7, 6, 2, 3, BRASS[3])), f.dots([(5, 10, CREAM[2]), (6, 11, CREAM[2]), (7, 11, CREAM[2]), (9, 11, CREAM[2]), (10, 10, CREAM[2])])], (9, 14, 7, 1.2))


# Royal Outfitters ------------------------------------------------------------------------------------

def bow(f: Room, x: int, y: int, r: list[str]) -> np.ndarray:
    """A ribbon tied in a bow, seven pixels wide and five high, from its top left corner."""
    return f.grid("BB...Bb\nBbb.bbb\n.bbkbb.\nbb.k.bb\n.b...b.", {"b": r[2], "B": r[3], "k": r[1]}, x, y)


def shop_counter() -> np.ndarray:
    """Spools, a tape measure, a cushion with one piece of amber on it, and a bell shaped like a small helmet."""
    f = Room(5, 2)
    p = PANEL
    front = []
    for x in range(4, 74, 15):
        front.append(f.paint((x, 21, 12, 7, p[1]), (x + 1, 22, 11, 6, p[3]), (x + 1, 22, 10, 5, blend(p[2], p[3], 0.4)), line=False))
        front.append(f.fill((f.stroke((x, 20), (x + 6, 23)) | f.stroke((x + 6, 23), (x + 14, 20)), PETAL[2]), line=False))
    spools = [f.paint((x, 9, 6, 7, r[2]), (x, 9, 2, 7, r[3]), (x, 8, 6, 1, OAK[4]), (x, 15, 6, 1, OAK[2]), (x + 6, 15, 4, 1, r[2])) for x, r in ((4, PETAL), (13, BLUE), (22, GARDEN))]
    tape = f.fill((f.stroke((34, 14), (46, 15)) | f.stroke((34, 15), (46, 16)), AMBER[3]), (f.stroke((34, 15), (46, 16)) & (f.xx % 3 == 0), INK), (f.oval(34, 13, 3, 2.6), AMBER[2]))
    amber = f.merge([f.fill((f.oval(56, 14, 6, 3), VELVET[2]), (f.oval(55, 13, 4, 1.4), VELVET[3])), f.fill((f.shape([(56, 5), (60, 9), (57, 13), (53, 10)]), AMBER[2]), (f.shape([(56, 5), (56, 12), (53, 10)]), AMBER[3]))])
    helm = f.merge([f.fill((f.oval(70, 12, 4.6, 4.6) & (f.yy < 13), BRASS[3]), (f.oval(70, 12, 4.6, 4.6) & (f.yy < 13) & (f.xx > 71), BRASS[1])), f.paint((65, 13, 10, 2, BRASS[2])), f.fill((f.stroke((70, 7), (74, 3)) | f.stroke((70, 6), (73, 3)), PETAL[2]))])
    return f.end([f.bench(1, 12, 78, 6, "royal_oak", "panelling"), *front, *spools, tape, amber, helm], (41, 31, 38, 1.4))


def armor_stand(kind: str) -> np.ndarray:
    """Steel on a wooden cross. No order leaves the shop without a ribbon."""
    f = Room(2, 3)
    s = {"cuirass": STEEL, "mail": IRON, "parade": BRASS}[kind]
    pole = f.paint((15, 6, 2, 38, WOOD[2]), (15, 6, 1, 38, WOOD[4]), (9, 43, 14, 3, WOOD[1]), (9, 43, 14, 1, WOOD[3]))
    helm = f.oval(16, 9, 5, 6)
    head = [f.fill((helm, s[2]), (helm & (f.xx < 14), s[3]), (helm & (f.xx > 18), s[1]), (helm & f.box(12, 9, 8, 1), s[0]), (helm & f.box(15, 9, 1, 5), s[0]))]
    chest = f.shape([(8, 17), (24, 17), (25, 22), (22, 33), (10, 33), (7, 22)])
    body = [(chest, s[2]), (chest & (f.xx < 12), s[3]), (chest & (f.xx > 20), s[1]), (chest & (f.yy < 19), s[3])]
    if kind == "mail":
        body += [(chest & ((f.xx + f.yy) % 2 == 0), s[1]), (chest & ((f.xx + f.yy) % 2 == 1) & (f.xx < 14), s[3])]
    else:
        body += [(chest & (f.stroke((16, 19), (16, 32)) | f.stroke((9, 24), (16, 27)) | f.stroke((16, 27), (23, 24))), s[1])]
    arms = [f.fill((f.oval(x, 19, 4, 3.6), s[2]), (f.oval(x - 1, 18, 2, 1.6), s[3])) for x in (6, 26)]
    skirt = f.shape([(10, 33), (22, 33), (24, 40), (8, 40)])
    low = [f.fill((skirt, {"cuirass": BLUE, "mail": GARDEN, "parade": VELVET}[kind][2]), (skirt & (f.xx % 4 == 0), {"cuirass": BLUE, "mail": GARDEN, "parade": VELVET}[kind][1]), (skirt & (f.yy > 38), BRASS[3]))]
    extra = {"cuirass": [f.grid("..o..\n.ooo.\n..o..\no.o.o\n.ooo.", {"o": BRASS[3]}, 14, 21, line=False), bow(f, 20, 14, PETAL)],
             "mail": [f.fill((f.stroke((9, 18), (22, 32)) | f.stroke((10, 18), (23, 32)) | f.stroke((11, 18), (23, 31)), BLUE[3])), bow(f, 19, 29, BLUE)],
             "parade": [f.fill((f.shape([(16, 4), (18, 0), (24, 0), (28, 4), (28, 11), (25, 7), (20, 5)]), PETAL[2]), (f.stroke((18, 1), (25, 3)), PETAL[3])), bow(f, 13, 26, PETAL), f.dots([(12, 22, CRYSTAL[2]), (20, 22, CRYSTAL[2])])]}[kind]
    return f.end([pole, *low, *arms, f.fill(*body), *head, *extra], (18, 45, 10, 1.4))


def ribbon_wall() -> np.ndarray:
    """Every color, and between them, on the same nails, the good steel."""
    f = Room(4, 2)
    layers = [f.paint((1, 4, 62, 3, OAK[2]), (1, 4, 62, 1, OAK[4]))]
    ramps = (PETAL, BLUE, GARDEN, BRASS, VELVET, TEAL, CLAY, ROSE)
    for k, r in enumerate(ramps):
        x, tall = 3 + k * 5 + (k // 4) * 20, (15, 12, 17, 13, 16, 12, 15, 13)[k]
        layers.append(f.paint((x, 6, 3, tall, r[2]), (x, 6, 1, tall, r[3]), (x + 1, 6 + tall, 1, 2, r[1])))
        layers.append(f.paint((x - 1, 4, 5, 4, r[2]), (x - 1, 4, 5, 1, r[3]), line=False))
    # A breastplate hangs in the middle.
    chest = f.shape([(25, 7), (29, 7), (31, 9), (33, 7), (37, 7), (39, 12), (36, 22), (26, 22), (23, 12)])
    layers += [f.fill((chest, STEEL[2]), (chest & (f.xx < 28), STEEL[3]), (chest & (f.xx > 34), STEEL[1]), (chest & (f.stroke((31, 9), (31, 21)) | f.stroke((25, 14), (31, 16)) | f.stroke((31, 16), (37, 14))), STEEL[1])), bow(f, 28, 11, PETAL)]
    return f.end(layers)


def hook_wall() -> np.ndarray:
    """Two pairs of hooks for the rigging, or for whatever comes over the rail. The bows are not for sale separately."""
    f = Room(3, 2)
    layers = [f.fill((f.box(2, 5, 44, 19), VELVET[1]), (f.box(3, 6, 42, 17), VELVET[2]), (f.box(3, 6, 42, 17) & ((f.xx + f.yy) % 6 == 0), blend(VELVET[2], VELVET[3], 0.35)))]
    for cx, r in ((13, STEEL), (35, BRASS)):
        for s in (-1, 1):
            at = lambda x, y: (cx + s * x, y)
            layers.append(f.fill((f.limb_mask([at(-6, 21), at(2, 13)], [2.6, 2.6]), LEATHER[2])))
            layers.append(f.fill((f.limb_mask([at(2, 13), at(8, 11), at(9, 8), at(6, 7)], [2, 2.4, 2, 1.4]), r[3])))
        layers.append(bow(f, cx - 3, 13, PETAL if cx < 20 else BLUE))
    return f.end([*layers, f.paint((1, 4, 46, 2, BRASS[2]), (1, 4, 46, 1, BRASS[4]), (1, 23, 46, 2, BRASS[2]), (1, 24, 46, 1, BRASS[1]))])


def plume_shelf() -> np.ndarray:
    """Helmets, each with a feather. The feathers are guaranteed. The helmets are "believed to be sound"."""
    f = Room(3, 2)
    layers = [f.paint((1, 21, 46, 3, OAK[3]), (1, 21, 46, 1, OAK[4]), (1, 23, 46, 1, OAK[1]), (5, 24, 2, 3, OAK[1]), (41, 24, 2, 3, OAK[1]))]
    for x, s, r in ((9, STEEL, PETAL), (24, BRASS, BLUE), (39, STEEL, GARDEN)):
        plume = f.shape([(x, 13), (x + 1, 7), (x + 5, 4), (x + 8, 7), (x + 7, 13), (x + 5, 9)])
        dome = f.oval(x, 18, 5.4, 6) & (f.yy < 21)
        layers += [f.fill((plume, r[2]), (plume & (f.xx + f.yy < x + 12), r[3])), f.fill((dome, s[2]), (dome & (f.xx < x - 1), s[3]), (dome & (f.xx > x + 2), s[1]), (dome & (f.yy == 17) & (f.xx > x - 4), s[0]))]
    return f.end(layers)


def triple_mirror(frame: int = 0) -> np.ndarray:
    """Three mirrors in a gilded frame. It is a kind one."""
    f = Room(3, 3)
    layers = []
    for x, w, top in ((2, 12, 11), (34, 12, 11), (13, 22, 4)):
        glass = f.box(x + 2, top + 2, w - 4, 40 - top)
        layers.append(f.fill((f.box(x, top, w, 44 - top), BRASS[2]), (f.box(x, top, w, 1), BRASS[4]), (f.box(x, top, 1, 44 - top), BRASS[3]), (glass, GLASS[2]), (glass & (f.yy > 30), GLASS[1]), (glass & ((f.xx - x + f.yy) % 17 < 3) & (f.yy < 30), GLASS[3]), (glass & (f.yy > 37), OAK[2])))
    top = f.merge([f.fill((f.shape([(18, 4), (24, 0), (30, 4)]), BRASS[3])), bow(f, 21, 0, PETAL)])
    # What the mirror sees: a room full of ribbons.
    ghosts = f.paint((18, 12, 2, 7, blend(PETAL[3], GLASS[2], 0.5)), (22, 10, 2, 9, blend(BLUE[3], GLASS[2], 0.5)), (26, 11, 2, 6, blend(GARDEN[3], GLASS[2], 0.5)), line=False)
    return f.end([f.paint((8, 43, 32, 3, BRASS[1]), (8, 43, 32, 1, BRASS[3])), *layers, ghosts, top], (26, 46, 20, 1.4))


def dog_mannequin() -> np.ndarray:
    """A dog of straw and canvas in a harness with glass clasps. It has been petted so often that one ear is new."""
    f = Room(2, 2)
    c = CANVAS
    body = f.oval(17, 16, 9.6, 5.4)
    legs = f.box(9, 18, 4, 11) | f.box(21, 18, 4, 11)
    head = f.oval(7, 9, 5, 4.6) | f.box(1, 9, 5, 4)
    ear = f.shape([(8, 5), (12, 4), (12, 11), (9, 10)])
    seams = f.fill(((f.xx == 17) & body & (f.yy % 3 == 0), c[0]), ((f.yy == 24) & legs & (f.xx % 2 == 0), c[0]), line=False)
    harness = f.fill((body & (((f.xx >= 11) & (f.xx < 14)) | ((f.xx >= 20) & (f.xx < 23)) | ((f.yy >= 11) & (f.yy < 13))), BLUE[2]), (body & (f.xx == 11), BLUE[3]))
    clasps = f.merge([f.fill((f.oval(x, 15, 1.8, 1.8), CRYSTAL[2]), (f.oval(x - 0.5, 14.5, 0.8, 0.8), CRYSTAL[4])) for x in (12.5, 21.5)])
    tail = f.limb([(26, 14), (29, 9), (28, 5)], [3, 2.6, 2], "canvas")
    return f.end([f.paint((4, 28, 26, 3, WOOD[2]), (4, 28, 26, 1, WOOD[4])), tail, f.fill((legs, c[2]), (legs & (f.xx % 12 > 10), c[1])), f.fill((body, c[2]), (body & (f.yy < 13), c[3]), (body & (f.yy > 18), c[1])), f.fill((head, c[2]), (head & (f.yy < 7), c[3])), f.fill((ear, LEATHER[3])),
                  f.dots([(5, 9, INK), (1, 10, INK), (2, 10, INK)]), seams, harness, clasps, bow(f, 24, 2, PETAL)], (18, 31, 14, 1.2))


def tailor_table() -> np.ndarray:
    """A breastplate on its back. Somebody is putting roses on it, with a hammer and great tenderness."""
    f = Room(3, 2)
    plate = f.shape([(9, 7), (24, 6), (27, 11), (24, 16), (9, 16), (6, 11)])
    rose = [f.grid(".p.\npqp\n.p.", {"p": PETAL[2], "q": PETAL[4]}, x, y, line=False) for x, y in ((11, 9), (17, 10))]
    outline = f.grid(".k.\nk.k\n.k.", {"k": STEEL[1]}, 22, 9, line=False)
    hammer = f.merge([f.fill((f.stroke((31, 15), (38, 9)) | f.stroke((31, 16), (38, 10)), WOOD[3])), f.paint((36, 6, 7, 4, IRON[2]), (36, 6, 7, 1, IRON[3]))])
    pins = f.merge([f.fill((f.oval(42, 15, 3, 2.4), RED[2])), f.dots([(41, 12, STEEL[3]), (43, 12, STEEL[4]), (42, 11, BLUE[3])])])
    cloth = f.fill((f.shape([(30, 20), (46, 20), (46, 28), (40, 25), (33, 28)]), PETAL[3]), (f.shape([(30, 20), (46, 20), (46, 28), (40, 25), (33, 28)]) & (f.xx % 5 == 0), PETAL[2]))
    return f.end([f.bench(1, 11, 46, 9, "wood"), cloth, f.fill((plate, STEEL[2]), (plate & (f.yy < 9), STEEL[3]), (plate & (f.yy > 13), STEEL[1])), *rose, outline, hammer, pins], (25, 30, 22, 1.8))


def changing_screen() -> np.ndarray:
    """Three panels with herons. A pair of armored feet can be seen below it, waiting for an opinion."""
    f = Room(3, 3)
    layers = [f.paint((17, 40, 6, 6, STEEL[2]), (17, 40, 6, 1, STEEL[3]), (16, 44, 8, 2, STEEL[1]), (26, 40, 6, 6, STEEL[2]), (26, 40, 6, 1, STEEL[3]), (25, 44, 8, 2, STEEL[1]))]
    for k, x in enumerate((1, 16, 31)):
        y = 6 + k % 2
        layers.append(f.paint((x, y, 16, 34, OAK[2]), (x, y, 16, 1, OAK[4]), (x, y, 1, 34, OAK[3]), (x + 2, y + 2, 12, 28, "#dfe9dc"), (x + 13, y + 2, 1, 28, "#b9cdbf"), (x + 1, y + 34, 2, 5, OAK[1]), (x + 13, y + 34, 2, 5, OAK[1])))
        heron = "...ww.\n..wko.\n..w...\n...w..\n.www..\nwwww..\n.ww...\n..k...\n..k...\n.kk..." if k != 1 else ".ww...\n.okw..\n...w..\n..w...\n..www.\n..wwww\n...ww.\n...k..\n...k..\n...kk."
        layers.append(f.grid(heron, {"w": "#ffffff", "k": INK, "o": AMBER[2]}, x + 5, y + 12, line=False))
        layers.append(leaves(f, [(x + 4, y + 29, -100, 9), (x + 11, y + 29, -80, 7)]))
    sash = f.fill((f.shape([(33, 4), (41, 4), (42, 20), (38, 17), (34, 21)]), BLUE[2]), (f.shape([(33, 4), (36, 4), (35, 19), (34, 21)]), BLUE[3]))
    return f.end([*layers, sash], (26, 46, 20, 1.4))


# ---------------------------------------------------------------------------------------------------

def furnish(page: Page) -> list[str]:
    """Puts everything on the page. Returns the names of what glows: nothing here does by itself."""

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1) -> None:
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)

    put("museum_desk", museum_desk())
    put("guest_book", guest_book())
    put("postcards", postcards())
    put("velvet_rope", velvet_rope())
    put("no_touch", no_touch())
    put("founders_tapestry", founders_tapestry())
    put("anchor_banner", anchor_banner())
    page.new_row()
    put("bath_ship", bath_ship())
    put("bottle_giant", bottle_giant())
    put("flyer_chair", flyer_chair())
    put("gallery_door", double_door("gallery"))
    put("archive_door", double_door("archive"))
    page.new_row()
    for which in TREASURES:
        put("case_" + which, glass_case(which, "whole"), glass_case(which, "broken"), states=["whole", "broken"])
    put("safe_spot", safe_spot())
    put("staff_door", staff_door())
    page.new_row()
    put("bottle_shelf_a", bottle_shelf(0))
    put("bottle_shelf_b", bottle_shelf(1))
    put("bottle_plan", bottle_plan())
    put("crown_chart", crown_chart())
    for k in range(3):
        put(f"crowned_bust_{'abc'[k]}", crowned_bust(k))
    put("crown_box", crown_box())
    page.new_row()
    put("old_throne_king", old_throne(0))
    put("old_throne_queen", old_throne(1))
    put("flyer_wings", flyer_wings())
    put("flyer_kite", flyer_kite())
    put("flyer_plan", flyer_plan())
    page.new_row()
    for k in range(12):
        put(f"cylinder_{k + 1}", cylinder_stand(k))
    put("archive_shelf_a", archive_shelf(0))
    put("index_drawers", index_drawers())
    put("archive_shelf_b", archive_shelf(1))
    page.new_row()
    put("dark_cover", dark_cover())
    put("listening_chair", listening_chair())
    put("keg_stool", keg_stool())
    put("sea_chest", sea_chest())
    page.new_row()

    put("inn_counter", inn_counter())
    put("pans_rack", pans_rack())
    put("ships_bell", ships_bell())
    put("ship_names", ship_names())
    page.new_row()
    put("galley_stove", *[galley_stove(k) for k in range(4)], frames=4)
    put("inn_bunk_blue", inn_bunk(BLUE, True))
    put("inn_bunk_rose", inn_bunk(CLAY, False))
    page.new_row()
    put("truth_board", truth_board())
    put("crossed_anchors", crossed_anchors())
    put("old_anchor", old_anchor())
    put("porthole", porthole())
    put("coat_pegs", coat_pegs())
    put("breakfast_a", breakfast_table(0))
    page.new_row()
    put("breakfast_b", breakfast_table(1))
    put("shop_counter", shop_counter())
    put("ribbon_wall", ribbon_wall())
    put("dog_mannequin", dog_mannequin())
    page.new_row()
    for kind in ("cuirass", "mail", "parade"):
        put("armor_" + kind, armor_stand(kind))
    put("triple_mirror", triple_mirror())
    put("changing_screen", changing_screen())
    put("tailor_table", tailor_table())
    page.new_row()
    put("hook_wall", hook_wall())
    put("plume_shelf", plume_shelf())
    page.new_row()
    return []
