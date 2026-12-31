"""What stands and hangs in the throne room and the royal rooms of Kingsreach, and what every room there shares.

`make_tiles_crownhaven_interior.py` puts it on a page. Things on a back wall are two tiles high. In the throne room
the back wall is four tiles high and made of bays, each an object with its own piece of wall.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from houses import LINE, RAMP, blend
from rooms import AMBER, CREAM, INK, IRON, LEATHER, STEEL, WOOD, Room
from tiles import Page

STONE, BLUE, BRASS, MARBLE, DARK, OAK = (RAMP[n] for n in ("palace_stone", "royal_blue", "crown_brass", "hall_marble", "palace_dark", "royal_oak"))
PETAL, GARDEN, CRYSTAL, PAPER, PANEL, VELVET = (RAMP[n] for n in ("bougainvillea", "palace_garden", "crystal", "papered", "panelling", "velvet"))
MAHOGANY, ROSE, TEAL, RED, WHITE, CLAY = (RAMP[n] for n in ("ship_hull", "rose", "teal", "red", "white", "palace_roof"))
SKIN, SKIN_TAN, SKIN_BROWN, SKIN_DEEP = (RAMP[n] for n in ("skin", "skin_tan", "skin_brown", "skin_deep"))
HAIR_WHITE, HAIR_BROWN, HAIR_HONEY, HAIR_BLACK = (RAMP[n] for n in ("hair_white", "hair_brown", "hair_honey", "hair_black"))
SHEET = ("#fff8e4", "#ecdcb8", "#bda488")
CARPET = [BLUE[0], blend(BLUE[1], BLUE[2], 0.45), blend(BLUE[2], BLUE[3], 0.35), BLUE[3]]
# A crystal that has no power: the color of deep water in a glass.
DIM = ("#2b5468", "#467a8c", "#6fa3b0")
for _shade in DIM:
    LINE.setdefault(pixel.rgb(_shade), CRYSTAL[0])

ANCHOR = """
...o...
..o.o..
...o...
.ooooo.
...o...
...o...
o..o..o
oo.o.oo
.ooooo.
...o...
"""
# The sign of the house. `o` is lit, `x` in the shade, `r` a stone in the crown.
CROWNED_ANCHOR = """
.....o...oo...x....
.....oo.oooo.xx....
.....ooooooxxxx....
.....oroorooxrx....
.....oooooxxxxx....
.........oo........
........o..x.......
........o..x.......
.........ox........
....oooooooxxxx....
.....ooooooxxx.....
.........ox........
.........ox........
.........ox........
o........ox.......x
oo.......ox......xx
ooo......ox.....xxx
.oo......ox.....xx.
.ooo.....ox....xxx.
..ooo....ox...xxx..
...oooo..ox.xxxx...
.....ooooooxxx.....
.......ooxxx.......
.........x.........
"""


# Shared ----------------------------------------------------------------------------------------------

def crystal_lamp(state: str) -> np.ndarray:
    """An iron basket made for a torch. Somebody has set a crystal in it, and packed it round with old cloth."""
    f = Room(1, 2)
    c = CRYSTAL if state == "lit" else ("", DIM[0], DIM[1], DIM[2], DIM[2])
    gem, chip = f.shape([(8, 1), (11, 7), (10.4, 15), (5.6, 15), (5, 7)]), f.shape([(12, 7), (13.6, 10), (12, 15), (10, 15)])
    layers = [f.fill((gem, c[2]), (gem & (f.xx < 8), c[3]), (gem & (f.xx > 9), c[1]), (gem & (f.stroke((8, 1), (7, 8)) | f.stroke((7, 8), (7, 14))), c[4]), (gem & f.stroke((5, 7), (10, 7)), c[4])),
              f.fill((chip, c[2]), (chip & (f.xx > 12), c[1])),
              f.paint((4, 14, 8, 2, CREAM[1]), (4, 14, 6, 1, CREAM[2]), line=False),
              f.paint((3, 12, 1, 6, IRON[2]), (12, 12, 1, 6, IRON[1]), (3, 16, 10, 2, IRON[2]), (3, 16, 10, 1, IRON[3]), (5, 18, 6, 2, IRON[1])),
              f.paint((7, 19, 2, 6, IRON[2]), (7, 19, 1, 6, IRON[3]), (6, 24, 4, 2, IRON[1]))]
    return f.end(layers)


def crystal_light(frame: int, cy: float = 9.0, columns: int = 1, rows: int = 2) -> np.ndarray:
    """What a crystal gives off: its lit heart, and points of light that come and go around it."""
    f = Room(columns, rows)
    cx = f.w / 2
    grow = (0.0, 0.5, 0.0, -0.4)[frame]
    heart = f.shape([(cx, cy - 5 - grow), (cx + 2 + grow, cy - 1), (cx + 1.4 + grow, cy + 5), (cx - 1.4 - grow, cy + 5), (cx - 2 - grow, cy - 1)])
    return f.raw([f.rays(cx, cy, 6.6, frame, CRYSTAL[2]), f.fill((heart, CRYSTAL[3]), (heart & (f.xx < cx), CRYSTAL[4]), line=False)])


def crystal_stand(state: str) -> np.ndarray:
    """The same on a tall iron stand, as they once lit the hall for feasts."""
    f = Room(1, 3)
    lamp = pixel.new(f.w, f.h)
    pixel.over(lamp, crystal_lamp(state)[:20], 0, 1)
    pole = f.paint((7, 20, 2, 22, IRON[2]), (7, 20, 1, 22, IRON[3]), (6, 28, 4, 2, IRON[2]), (6, 28, 3, 1, IRON[3]))
    feet = f.fill((f.stroke((8, 40), (3, 45)) | f.stroke((8, 40), (13, 45)) | f.box(7, 40, 2, 6), IRON[1]), (f.stroke((7, 40), (2, 45)), IRON[3]))
    return f.end([pole, feet, f.layer(lamp, line=False)], (9, 45, 7, 1.6))


def blossoms(f: Room, spots: list[tuple[float, float]], ramp: list[str] = PETAL, middle: str = CREAM[3]) -> np.ndarray:
    """Heads of flowers, each with a lit side and an eye."""
    layers = []
    for x, y in spots:
        head = f.oval(x, y, 2.6, 2.4)
        layers.append(f.fill((head, ramp[2]), (head & (f.xx + f.yy < x + y - 1), ramp[3]), (head & (f.yy > y + 1), ramp[1])))
        layers.append(f.dots([(math.floor(x), math.floor(y), middle)]))
    return f.merge(layers)


def leaves(f: Room, spots: list[tuple[float, float, float, float]]) -> np.ndarray:
    """Long leaves: from (x, y), at an angle, so many pixels long."""
    layers = []
    for x, y, angle, long in spots:
        a = math.radians(angle)
        c, n = steady.cos(a), steady.sin(a)
        at = lambda t, side: (x + c * long * t - n * 1.7 * side, y + n * long * t + c * 1.7 * side)
        whole = f.shape([at(0, 0), at(0.4, 1), at(1, 0), at(0.4, -1)])
        layers.append(f.fill((whole, GARDEN[2]), (whole & f.stroke(at(0, 0), at(0.9, 0)), GARDEN[3])))
    return f.merge(layers)


def urn(f: Room, cx: float, top: int, low: int, ramp: list[str] = BLUE, band: str = BRASS[3]) -> np.ndarray:
    """A tall vase on a foot, glazed blue, with a line of gold."""
    body = f.shape([(cx - 3, top), (cx + 3, top), (cx + 5.4, top + 4), (cx + 4, low - 3), (cx + 3, low), (cx - 3, low), (cx - 4, low - 3), (cx - 5.4, top + 4)])
    return f.fill((body, ramp[2]), (body & (f.xx < cx - 2), ramp[3]), (body & (f.xx > cx + 2), ramp[1]), (body & (f.yy == top + 4), band), (body & (f.yy == top), ramp[3]), (body & (f.yy >= low - 1), BRASS[1]))


def flower_urn(kind: str) -> np.ndarray:
    """Flowers from the palace garden. Somebody changes them every morning, unless she is having a blank day."""
    f = Room(1, 2)
    shade = (10, 30, 7, 1.8)
    if kind == "bright":
        return f.end([leaves(f, [(8, 18, a, n) for a, n in ((-165, 8), (-130, 11), (-90, 13), (-50, 11), (-15, 8))]),
                      blossoms(f, [(4, 9), (12, 8), (8, 4.4)]), blossoms(f, [(8, 11), (3.4, 14)], WHITE, AMBER[3]), blossoms(f, [(12.4, 13.4)]), urn(f, 8, 17, 30)], shade)
    if kind == "tired":
        droop = f.fill((f.stroke((8, 17), (4, 10)) | f.stroke((4, 10), (2, 14)) | f.stroke((8, 17), (12, 11)) | f.stroke((12, 11), (14, 16)) | f.stroke((8, 17), (8, 9)), GARDEN[1]))
        return f.end([droop, blossoms(f, [(3, 16), (13, 18)], ROSE, CREAM[2]), blossoms(f, [(8, 8)], ROSE, CREAM[2]), urn(f, 8, 17, 30), f.dots([(1, 30, PETAL[3]), (14, 31, PETAL[2]), (3, 31, PETAL[3])])], shade)
    raise ValueError(kind)


def bay_tree() -> np.ndarray:
    """A bay tree cut to a ball, in a white tub. It has seen eleven coronations."""
    f = Room(1, 2)
    ball = f.oval(8, 9, 6.6, 7)
    crown = f.fill((ball, GARDEN[2]), (ball & f.oval(6, 7, 4.4, 4.6), GARDEN[3]), (ball & ((f.xx * 3 + f.yy * 5) % 7 == 0), GARDEN[1]), (ball & ((f.xx * 5 + f.yy * 3) % 11 == 0) & (f.yy < 11), GARDEN[4]), (ball & ~f.oval(7, 8, 6.4, 6.6), GARDEN[1]))
    tub = f.paint((3, 20, 10, 10, PANEL[2]), (3, 20, 2, 10, PANEL[3]), (11, 20, 2, 10, PANEL[1]), (3, 20, 10, 1, PANEL[3]), (3, 23, 10, 1, BRASS[2]), (3, 28, 10, 1, BRASS[2]), (4, 30, 2, 1, PANEL[1]), (10, 30, 2, 1, PANEL[1]))
    return f.end([f.paint((7, 15, 2, 6, WOOD[2]), (7, 15, 1, 6, WOOD[3])), crown, tub], (10, 30, 7, 1.6))


def door_frame(columns: int, ramp: list[str]) -> np.ndarray:
    """The two jambs beside a way out, seen from inside, and the threshold between them."""
    f = Room(columns + 2, 1)
    layers = [f.paint((16, 13, columns * 16, 3, ramp[1]), (16, 13, columns * 16, 1, ramp[3]))]
    for x in (10, f.w - 16):
        layers.append(f.paint((x, 0, 6, 16, ramp[2]), (x, 0, 2, 16, ramp[3]), (x + 5, 0, 1, 16, ramp[1]), (x - 1, 0, 8, 3, ramp[3]), (x - 1, 2, 8, 1, ramp[1])))
    return f.end(layers)


def doormat(columns: int, ramp: list[str], mark: str) -> np.ndarray:
    f = Room(columns, 1)
    mat = f.box(1, 3, f.w - 2, 10)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, mat, ramp[2])
    pixel.paint(img, mat & ((f.xx + f.yy) % 2 == 0), blend(ramp[2], ramp[1], 0.4))
    pixel.paint(img, mat & ((f.yy == 4) | (f.yy == 11) | (f.xx == 2) | (f.xx == f.w - 3)), BRASS[3])
    small = f.grid("..o..\n.ooo.\n..o..\no.o.o\n.ooo.", {"o": mark}, f.w // 2 - 3, 5, line=False)
    return f.end([f.layer(img), small])


# The high wall of the throne room --------------------------------------------------------------------

def hall(columns: int) -> tuple[Room, np.ndarray]:
    """A piece of wall four tiles high: cornice and frieze as on the low walls, blocks, the same plinth."""
    f = Room(columns, 4)
    r, img = STONE, pixel.new(f.w, f.h)
    joint = blend(r[2], r[1], 0.6)
    pixel.rect(img, 0, 0, f.w, f.h, r[2])
    for y in range(18, 58, 10):
        pixel.rect(img, 0, y, f.w, 1, joint)
        pixel.rect(img, 0, y + 1, f.w, 1, blend(r[2], r[3], 0.45))
        for x in range(4 + (y // 10) % 2 * 9, f.w, 18):
            pixel.rect(img, x, y + 1, 1, 9, joint)
    for y, color in enumerate((DARK[0], r[4], r[3], r[1], BRASS[3], BLUE[2], BLUE[2], BLUE[2], BRASS[1], r[1])):
        pixel.rect(img, 0, y, f.w, 1, color)
    for x in range(3, f.w, 8):
        pixel.grid(img, x - 1, 5, ".b.\nbgb\n.b.", {"b": BLUE[3], "g": BRASS[3]})
    for y, color in enumerate((r[4], r[3], r[1], blend(r[1], r[2], 0.3), r[1], r[0]), 58):
        pixel.rect(img, 0, y, f.w, 1, color)
    return f, img


def finish(f: Room, wall: np.ndarray, layers: list[np.ndarray]) -> np.ndarray:
    """Puts layers on a wall. Their lines are drawn, the wall gets none around it."""
    out = wall.copy()
    for layer in layers:
        show = layer[..., 3] > 0
        out[show] = layer[show]
        out[show, 3] = 255
    return out


def bay(f: Room, wall: np.ndarray) -> list[np.ndarray]:
    """One arch of the arcade: half a column on either side and a shallow niche between them."""
    r = STONE
    niche = f.oval(24, 28, 17, 15) & (f.yy < 28) | f.box(7, 28, 34, 30)
    ring = (f.oval(24, 28, 20, 18) & (f.yy < 28) | f.box(4, 28, 40, 30)) & ~niche
    inside = blend(r[2], r[1], 0.55)
    back = f.fill((ring, r[3]), (ring & (f.xx > 24), blend(r[2], r[1], 0.25)), (niche, inside), (niche & ~pixel.shift(niche, 2, 2), r[1]), (niche & (f.yy > 55), blend(r[1], r[2], 0.25)))
    halves = []
    for x, lit in ((0, 1), (44, 0)):
        halves.append(f.paint((x, 27, 4, 31, r[3] if lit else blend(r[2], r[1], 0.35)), (x, 24, 4, 3, r[4] if lit else r[3]), (x, 27, 4, 1, BRASS[2]), (x, 55, 4, 3, r[3])))
    return [back, *halves]


PORTRAITS = {
    # The first Alaric. He put to sea in a bath tub, and it went well.
    "king": """
......y..y..y.....
......yyyyyyy.....
.....yyryyryyy....
.....hssssssh.....
....hhsesseshh....
....hhssnsshhh....
....hhbbbbbbhh....
....hbbbmmbbbh....
.....bbbbbbbb.....
...wwwbbbbbbwww...
..vwwwwbbbbwwwwv..
.vvvwwwwbbwwwwvvv.
.vvvvyyyyyyyyvvvv.
.vvvvvvvyyvvvvvvv.
""",
    # An admiral, and the bird that would not leave.
    "admiral": """
....kkkkkkkkkk....
...kkkkyyykkkkk...
..kkkyyyyyyykkkk..
....hhssssshh.....
...hhsessesshh.gg.
...hhssnssshh.gGgy
...hhhsmmsshh.gggy
....hhssssh...gGG.
.....yssssy...gG..
...vvvyssyvvvvgv..
..vvvvvyyvvvvvvv..
.vvyvvvvyvvvvvvvv.
.vvyvvvvyvvvvvvvv.
.vvvvvvvyvvvvvvvv.
""",
    # A king at six, under the crown of his father.
    "boy": """
.....y...y...y....
.....yy.yyy.yy....
.....yyyyyyyyy....
.....yryyryyry....
.....yyyyyyyyy....
......ssesses.....
.....hsssnsssh....
......sssmsss.....
.......sssss......
.....wwwwwwww.....
....wwvvwwvvww....
...wwvvvvvvvvww...
...wvvvvyvvvvvw...
...wvvvvvvvvvvw...
""",
    # The queen who had the harbor dug. She kept the shovel.
    "digger": """
......yyyyyy......
.....yyryyryy.....
....hhhhhhhhhh....
...hhhssssshhh.t..
...hhsesseshh.ttt.
...hhssnssshh.ttt.
...hhssmmsshh.ttt.
....hhssssh....w..
......sssh.....w..
....vvssssvv...w..
...vvvvssvvvv..s..
..vvvvvyyvvvvvss..
..vvvvvvvvvvvvvw..
..vvvvvvvvvvvv.w..
""",
}
SITTERS = {
    "king": {"h": HAIR_WHITE[2], "b": HAIR_WHITE[3], "s": SKIN[2], "e": INK, "n": SKIN[1], "m": SKIN[1], "v": BLUE[2], "w": CREAM[3], "r": RED[2], "back": "#6b4438"},
    "admiral": {"h": HAIR_WHITE[1], "s": SKIN_BROWN[2], "e": SKIN_BROWN[0], "n": SKIN_BROWN[1], "m": SKIN_BROWN[0], "v": BLUE[1], "k": BLUE[1], "g": GARDEN[3], "G": GARDEN[2], "back": "#7d7466"},
    "boy": {"h": HAIR_BROWN[2], "s": SKIN_TAN[2], "e": SKIN_TAN[0], "n": SKIN_TAN[1], "m": SKIN_TAN[1], "v": RED[1], "w": CREAM[3], "r": TEAL[2], "back": "#4f6a5e"},
    "digger": {"h": HAIR_BROWN[1], "s": SKIN[2], "e": INK, "n": SKIN[1], "m": RED[1], "v": GARDEN[1], "r": RED[2], "t": STEEL[2], "w": WOOD[3], "back": "#55506e"},
}


def framed(f: Room, x: int, y: int, w: int, h: int, back: str) -> np.ndarray:
    """A brass frame with a dark picture in it. The painter's corners are darker than the middle."""
    img = pixel.new(f.w, f.h)
    for k, color in enumerate((BRASS[3], BRASS[2], BRASS[1])):
        pixel.rect(img, x + k, y + k, w - 2 * k, h - 2 * k, color)
    pixel.rect(img, x + 1, y + h - 2, w - 2, 1, BRASS[1])
    pixel.rect(img, x + w - 1, y + 1, 1, h - 1, BRASS[1])
    pixel.rect(img, x, y + h - 1, w, 1, BRASS[1])
    for cx, cy in ((x, y), (x + w - 2, y), (x, y + h - 2), (x + w - 2, y + h - 2)):
        pixel.rect(img, cx, cy, 2, 2, BRASS[4])
    pixel.rect(img, x + 3, y + 3, w - 6, h - 6, back)
    return f.layer(img)


def plate(f: Room, x: int, y: int, w: int) -> np.ndarray:
    """A brass label with a name nobody can read from down here."""
    return f.merge([f.paint((x, y, w, 4, BRASS[2]), (x, y, w, 1, BRASS[3])), f.paint((x + 2, y + 2, w - 5, 1, BRASS[0]), line=False)])


def arcade(who: str) -> np.ndarray:
    f, wall = hall(3)
    layers = bay(f, wall)
    if who in PORTRAITS:
        ink = {"y": BRASS[3]} | {k: v for k, v in SITTERS[who].items() if k != "back"}
        layers += [framed(f, 12, 21, 24, 28, SITTERS[who]["back"]), plate(f, 17, 51, 14)]
        face = f.grid(PORTRAITS[who], ink, 15, 32, line=False)
        glow = f.oval(24, 34, 7.5, 7) & f.box(15, 24, 18, 22)
        return finish(f, wall, [*layers, f.fill((glow, blend(SITTERS[who]["back"], CREAM[2], 0.18)), line=False), face])
    # An empty frame. The wall behind it is paler than the rest: a picture hung here for years.
    pale = blend(STONE[2], STONE[3], 0.7)
    layers.append(framed(f, 12, 21, 24, 28, pale))
    layers.append(f.paint((15, 24, 18, 1, STONE[1]), (15, 24, 1, 22, STONE[1]), (15, 25, 18, 1, blend(STONE[2], STONE[1], 0.3)), line=False))
    layers.append(f.dots([(23, 27, IRON[1]), (24, 27, IRON[1]), (24, 28, IRON[0])]))
    if who == "label":
        layers.append(plate(f, 16, 51, 16))
        layers.append(f.dots([(16, 51, BRASS[4]), (31, 51, BRASS[4]), (16, 54, BRASS[4]), (31, 54, BRASS[4])]))
    else:
        layers.append(f.paint((16, 51, 16, 4, blend(STONE[2], STONE[1], 0.2)), line=False))
        layers.append(f.dots([(16, 51, STONE[0]), (31, 51, STONE[0]), (16, 54, STONE[0]), (31, 54, STONE[0])]))
    return finish(f, wall, layers)


def rooms_door() -> np.ndarray:
    """The last arch leads to where they live. The door is never quite shut, and it is warm behind it."""
    f, wall = hall(3)
    layers = bay(f, wall)
    way = f.oval(24, 33, 12, 11) & (f.yy < 33) | f.box(12, 33, 24, 31)
    layers.append(f.fill((way, "#5b3c3a"), (way & (f.yy > 50), OAK[1]), (way & (f.yy > 55), OAK[2]), (way & (f.yy % 6 == 1) & (f.yy > 50), OAK[1])))
    glow = way & (f.xx < 24) & (f.yy < 52)
    layers.append(f.fill((glow, "#8a5a44"), (glow & (f.xx < 20), "#b57e52"), (glow & (f.xx < 17) & (f.yy > 28), "#dba566"), line=False))
    leaf = way & (f.xx > 23) & (f.yy < 60)
    m = MAHOGANY
    layers.append(f.fill((leaf, m[2]), (leaf & (f.xx == 24), m[4]), (leaf & (f.xx > 33), m[1]), (leaf & f.box(27, 28, 6, 10), m[1]), (leaf & f.box(28, 29, 5, 9), m[3]), (leaf & f.box(27, 42, 6, 13), m[1]), (leaf & f.box(28, 43, 5, 12), m[3]), (f.box(25, 41, 2, 2), BRASS[3])))
    layers.append(f.paint((12, 60, 24, 4, OAK[2]), (12, 60, 24, 1, OAK[3]), line=False))
    return finish(f, wall, layers)


def high_window() -> np.ndarray:
    """Tall enough for a mast. The colored glass is older than the city, and one pane does not match."""
    f, wall = hall(2)
    r = STONE
    ring = f.oval(16, 24, 12, 12) & (f.yy < 24) | f.box(4, 24, 24, 28)
    glass = f.oval(16, 24, 9, 9) & (f.yy < 24) | f.box(7, 24, 18, 25)
    sky = [(glass, "#a9dcea"), (glass & (f.yy < 26), "#8fcbe2"), (glass & (f.yy > 44), CRYSTAL[1])]
    sky += [(glass & (f.oval(13, 38, 6, 2.6) | f.oval(18, 36, 4, 3)), "#f7fbf4"), (glass & (f.yy > 46), "#1f8aa0")]
    pane = [(glass & (f.yy < 22) & (abs(f.xx - 15.5) > 3), BLUE[3]), (glass & (f.yy < 22) & (abs(f.xx - 15.5) <= 3), BRASS[3]), (glass & f.box(18, 40, 6, 5), "#c9e6b8")]
    bars = glass & ((f.xx == 12) | (f.xx == 19) | (f.yy == 22) | (f.yy == 30) | (f.yy == 38) | (f.yy == 46))
    return finish(f, wall, [f.fill((ring, r[3]), (ring & (f.xx > 24), r[1]), (ring & (f.yy < 14), r[4])), f.fill(*sky, *pane, (bars, BRASS[1])),
                            f.paint((3, 49, 26, 4, r[3]), (3, 49, 26, 1, r[4]), (3, 52, 26, 1, r[1]))])


def crest() -> np.ndarray:
    """The banner behind the chairs: a crowned anchor. The sun has eaten one corner, and somebody has darned it."""
    f, wall = hall(4)
    b = BLUE
    cloth = f.shape([(8, 13), (56, 13), (56, 50), (44, 57), (32, 51), (20, 57), (8, 50)])
    fade = blend(b[2], b[3], 0.45)
    layers = [f.fill((cloth, b[2]), (cloth & (f.xx % 12 < 2), b[1]), (cloth & (f.xx % 12 == 4), blend(b[2], b[3], 0.5)), (cloth & (f.xx > 44) & (f.yy + f.xx < 72), fade),
                     (cloth & ~pixel.shift(cloth, 0, -2), BRASS[2]), (cloth & ~(pixel.shift(cloth, 2, 0) & pixel.shift(cloth, -2, 0)), BRASS[2]), (cloth & ~pixel.shift(cloth, 1, 0), BRASS[3])),
              f.grid(CROWNED_ANCHOR, {"o": BRASS[3], "x": BRASS[2], "r": CRYSTAL[2]}, 23, 21),
              f.paint((44, 42, 7, 6, b[3]), (44, 42, 7, 1, CREAM[2]), (44, 47, 7, 1, CREAM[2]), (44, 43, 1, 4, CREAM[2]), (50, 43, 1, 4, CREAM[2]), line=False),
              f.paint((5, 11, 54, 3, BRASS[2]), (5, 11, 54, 1, BRASS[4]), (3, 10, 3, 5, BRASS[3]), (58, 10, 3, 5, BRASS[1]))]
    return finish(f, wall, layers)


def tall_wall() -> np.ndarray:
    return hall(1)[1]


# Pillars ---------------------------------------------------------------------------------------------

LONG = 66  # the piece of a pillar that falls: shaft and capital


def column(f: Room, foot: tuple[float, float], lean: float, start: float = 0.0, long: float = LONG, broken: bool = True, head: bool = True) -> np.ndarray:
    """A shaft with its capital, from its lower end at `foot`, leaning to the left by so many degrees.
    `start` leaves out its lower part. Shade follows the lean, because the light stays where it is."""
    a = math.radians(lean)
    c, n = float(steady.cos(a)), float(steady.sin(a))
    dx, dy = f.xx + 0.5 - foot[0], f.yy + 0.5 - foot[1]
    s = np.round(-dx * n - dy * c, 6)  # along the shaft, from the foot up
    t = np.round(dx * c - dy * n, 6)  # across it
    half = 10.4 - s * 0.016
    rough = np.abs((t + 40) % 7 - 3.5) * 1.1 if broken else 0
    top = long - 14 if head else long
    shaft = (np.abs(t) <= half) & (s >= start + rough) & (s < top)
    if not head and broken:
        shaft &= s < top - np.abs((t + 43) % 6 - 3)
    u = t / half
    toward = u * (0.75 * -c + 0.55 * n) + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.75
    r = STONE
    img = pixel.new(f.w, f.h)
    flute = np.floor(t + 40.5).astype(int) % 4 == 0
    pixel.paint(img, shaft, r[2])
    pixel.paint(img, shaft & (toward > 0.86), r[3])
    pixel.paint(img, shaft & (toward < 0.3), blend(r[2], r[1], 0.55))
    pixel.paint(img, shaft & (toward < 0.02), r[1])
    pixel.paint(img, shaft & flute, blend(r[2], r[1], 0.5))
    pixel.paint(img, shaft & flute & (toward < 0.3), r[1])
    if broken and start == 0:
        pixel.paint(img, shaft & (s < rough + 2.4), r[4])
    layers = [f.layer(img)]
    if head:
        parts = []
        for low, high, wide, wide2, color, dark in ((0, 2.4, 11.4, 11.4, BRASS[3], BRASS[1]), (2.4, 5, 10.4, 11, BLUE[2], BLUE[1]), (5, 10, 11, 14.2, r[3], r[1]), (10, 14, 14.4, 14.4, r[4], r[1])):
            k = (s - top - low) / (high - low)
            part = (k >= 0) & (k < 1) & (np.abs(t) <= wide + (wide2 - wide) * np.clip(k, 0, 1))
            parts += [(part, color), (part & (toward < 0.2), dark), (part & (toward >= 0.2) & (toward < 0.5), blend(color, dark, 0.4))]
        img = pixel.new(f.w, f.h)
        for mask, color in parts:
            pixel.paint(img, mask, color)
        k = s - top
        pixel.paint(img, (k >= 5.4) & (k < 9) & (np.floor(t + 40.5).astype(int) % 6 < 2) & (np.abs(t) < 11), BRASS[2])
        pixel.paint(img, (k >= 10) & (k < 11) & (np.abs(t) <= 14.4), r[1])
        layers.append(f.layer(img))
    return f.merge(layers)


def local(foot: tuple[float, float], lean: float, s: float, t: float) -> tuple[float, float]:
    """A point on a leaning shaft, `s` pixels up and `t` to the right of its middle."""
    a = math.radians(lean)
    c, n = float(steady.cos(a)), float(steady.sin(a))
    return foot[0] - n * s + c * t, foot[1] - c * s - n * t


CRACKS = (((8, -10), (13, -5), (11, 0), (17, 4), (15, 9)), ((17, 4), (25, 6), (31, 3)), ((13, -5), (21, -7), (27, -4)), ((44, 9), (40, 5), (43, 1)))


def cracks(f: Room, foot: tuple[float, float], lean: float) -> np.ndarray:
    line, light = np.zeros((f.h, f.w), bool), np.zeros((f.h, f.w), bool)
    for crack in CRACKS:
        for a, b in zip(crack, crack[1:]):
            line |= f.stroke(local(foot, lean, *a), local(foot, lean, *b))
    light = pixel.shift(line, 1, 1) & ~line
    return f.fill((light, STONE[4]), (line, STONE[0]), line=False)


def pillar_foot(f: Room, stump: bool = False) -> np.ndarray:
    """Plinth and ring: everything that stays where it is."""
    r = STONE
    ring = f.box(19, 86, 26, 4) | f.box(20, 85, 24, 6)
    parts = [f.paint((16, 90, 32, 6, r[2]), (16, 90, 32, 1, r[4]), (16, 91, 2, 5, r[3]), (45, 91, 3, 5, r[1]), (16, 95, 32, 1, r[1])),
             f.fill((ring, r[2]), (ring & (f.yy < 87), r[3]), (ring & (f.xx > 38), r[1]), (ring & (f.yy == 89), r[1]), (f.box(20, 90, 24, 1), BRASS[2]))]
    if stump:
        broken = f.box(22, 74, 20, 11) & (f.yy >= 78 + np.abs((f.xx + 2) % 9 - 4))
        parts.append(f.fill((broken, r[2]), (broken & (f.xx < 26), r[3]), (broken & (f.xx > 36), r[1]), (broken & ~pixel.shift(broken, 0, 2), r[4]), (broken & (f.xx % 4 == 1), blend(r[2], r[1], 0.5))))
    return f.merge(parts)


def rubble(f: Room, stones: tuple[tuple[int, int, int], ...]) -> np.ndarray:
    """Pieces of stone: x, y and size from 1 to 4."""
    r, layers = STONE, []
    for x, y, size in stones:
        if size == 1:
            layers.append(f.dots([(x, y, r[2]), (x + 1, y, r[1])]))
            continue
        chunk = f.shape([(x, y + size), (x + size * 0.4, y), (x + size * 1.5, y - 0.4), (x + size * 2, y + size * 0.7), (x + size * 1.6, y + size + 1), (x + size * 0.4, y + size + 1)])
        layers.append(f.fill((chunk, r[2]), (chunk & (f.yy <= y + size * 0.3), r[4]), (chunk & (f.xx > x + size * 1.3), r[1])))
    return f.merge(layers)


PAD_FOOT = (32, 85)


def pillar(state: str) -> np.ndarray:
    """One pillar of the throne room, 64x96, its foot two tiles wide."""
    f = Room(4, 6)
    shade = (36, 94, 20, 2.4)
    whole = [pillar_foot(f), column(f, PAD_FOOT, 0, long=77, broken=False)]
    if state == "whole":
        return f.end(whole, shade)
    if state == "cracked":
        chip = f.fill((f.shape([(43, 60), (40, 63), (41, 67), (43, 69)]) | f.shape([(18, 13), (22, 13), (18, 18)]), STONE[1]))
        return f.end([*whole, cracks(f, PAD_FOOT, 0), chip, rubble(f, ((12, 91, 2), (50, 92, 2), (9, 94, 1), (47, 89, 1)))], shade)
    if state == "braced":  # timber and rope, and a wedge at the foot
        w = WOOD
        posts = [f.paint((x, 14, 5, 80, w[2]), (x, 14, 1, 80, w[4]), (x + 4, 14, 1, 80, w[1]), (x + 2, 30, 1, 9, w[1]), (x + 1, 62, 1, 7, w[1]), (x, 14, 5, 1, w[4])) for x in (14, 45)]
        ropes = []
        for y in (24, 46, 68):
            beam = f.paint((11, y, 42, 5, w[3]), (11, y, 42, 1, w[4]), (11, y + 4, 42, 1, w[1]), (28, y + 2, 7, 1, w[2]))
            turns = [f.paint((x, y - 2, 6, 9, CREAM[2]), *[(x, y - 2 + k, 6, 1, CREAM[1]) for k in (1, 3, 5, 7)], (x, y - 2, 2, 9, CREAM[3])) for x in (13, 44)]
            ropes += [beam, *turns]
        tail = f.fill((f.stroke((50, 54), (53, 60)) | f.stroke((53, 60), (52, 64)), CREAM[2]))
        wedge = f.fill((f.shape([(49, 95), (58, 95), (49, 86)]) | f.shape([(15, 95), (6, 95), (15, 86)]), w[3]))
        return f.end([*whole, cracks(f, PAD_FOOT, 0), wedge, *posts, *ropes, tail], shade)
    raise ValueError(state)


# Furniture of the throne room ------------------------------------------------------------------------

def dais() -> np.ndarray:
    """Two low steps of marble under the chairs, just high enough to sit on. The carpet runs over them."""
    f = Room(12, 3)
    m = MARBLE
    img = pixel.new(f.w, f.h)
    # The lower step shows on three sides, the upper one lies on it.
    for x, y, w, h, step in ((0, 0, 192, 48, 5), (8, 0, 176, 37, 5)):
        pixel.rect(img, x, y, w, h, m[3])
        pixel.rect(img, x, y + h - step, w, step, m[1])
        pixel.rect(img, x, y + h - step, w, 1, m[4])
        pixel.rect(img, x, y + h - step + 1, w, 1, m[2])
        pixel.rect(img, x, y + h - 1, w, 1, m[0])
        pixel.rect(img, x, y, 1, h - step, m[4])
        pixel.rect(img, x + w - 1, y, 1, h, m[1])
    for x in range(8 + 22, 184, 22):
        pixel.rect(img, x, 0, 1, 32, blend(m[3], m[1], 0.4))
    pixel.rect(img, 9, 15, 174, 1, blend(m[3], m[1], 0.4))
    cloth = f.box(65, 0, 62, 48)
    front = (f.yy >= 32) & (f.yy < 37) | (f.yy >= 43)
    pixel.paint(img, cloth, CARPET[1])
    for x in (84, 100):  # in line with the anchors of the rug below
        for y in (3, 19):
            pixel.grid(img, x, y, ANCHOR, {"o": CARPET[2]})
    side = np.minimum(f.xx - 65, 126 - f.xx)
    pixel.paint(img, cloth & (side < 5), CARPET[0])
    pixel.paint(img, cloth & (side < 5) & (side >= 2) & ((f.xx + f.yy) % 8 < 2), BLUE[3])
    pixel.paint(img, cloth & (side < 4) & (side >= 3) & ((f.xx + f.yy) % 8 == 5), PETAL[3])
    pixel.paint(img, cloth & (side == 6), BRASS[2])
    pixel.paint(img, cloth & (side < 2), BRASS[3])
    pixel.paint(img, cloth & (side < 1), BRASS[1])
    pixel.paint(img, cloth & front & (side >= 1), CARPET[0])
    pixel.paint(img, cloth & front & ((f.yy == 33) | (f.yy == 44)), BRASS[2])
    return img


def plain_chair(cushion: bool) -> np.ndarray:
    """A kitchen chair. They sent the thrones to the museum in the first year, because of their backs."""
    f = Room(1, 2)
    w = WOOD
    back = f.paint((3, 5, 2, 25, w[2]), (3, 5, 1, 25, w[4]), (11, 5, 2, 25, w[2]), (12, 5, 1, 25, w[1]), (4, 7, 8, 3, w[3]), (4, 7, 8, 1, w[4]), (4, 12, 8, 2, w[3]), (4, 12, 8, 1, w[4]))
    seat = f.paint((2, 18, 12, 5, RAMP["straw"][3]), (2, 18, 12, 1, RAMP["straw"][4]), (2, 21, 12, 2, w[2]), (4, 19, 3, 1, RAMP["straw"][2]), (9, 20, 3, 1, RAMP["straw"][2]))
    legs = f.paint((2, 23, 2, 8, w[2]), (2, 23, 1, 8, w[3]), (12, 23, 2, 8, w[1]), (4, 26, 8, 1, w[1]))
    layers = [back, legs, seat]
    if cushion:
        layers.append(f.paint((3, 16, 10, 5, PETAL[2]), (3, 16, 10, 1, PETAL[3]), (3, 20, 10, 1, PETAL[1]), (6, 18, 1, 1, PETAL[4]), (9, 18, 1, 1, PETAL[4])))
    return f.end(layers, (9, 30, 7, 1.6))


def writing_table() -> np.ndarray:
    """The adviser's. Everything on it lies at a right angle to everything else, except one pressed flower."""
    f = Room(2, 2)
    book = f.merge([f.paint((10, 12, 13, 7, SHEET[0]), (16, 12, 1, 7, SHEET[2]), (10, 19, 13, 1, TEAL[1])), f.scribble(11, 13, 5, 3), f.scribble(18, 13, 4, 2)])
    letters = f.merge([f.paint((2, 13, 6, 5, SHEET[1]), (2, 13, 6, 1, SHEET[0]), (3, 12, 6, 5, SHEET[0]), (8, 13, 1, 4, SHEET[2])), f.paint((3, 14, 6, 1, BLUE[3]), (5, 12, 1, 5, BLUE[3]), line=False)])
    ink = f.merge([f.paint((25, 12, 4, 5, TEAL[1]), (25, 12, 2, 2, TEAL[3])), f.fill((f.stroke((27, 11), (30, 4)), CREAM[3]), (f.stroke((28, 9), (30, 5)), "#ffffff"))])
    flower = f.grid(".p.\npyp\n.pg", {"p": PETAL[3], "y": AMBER[3], "g": GARDEN[2]}, 23, 17, line=False)
    return f.end([f.bench(1, 11, 30, 9, "wood"), f.paint((6, 21, 9, 4, WOOD[2]), (6, 21, 9, 1, WOOD[3]), (10, 22, 1, 1, BRASS[3])), letters, book, ink, flower], (18, 30, 15, 1.8))


def core_stand(state: str) -> np.ndarray:
    """A brass tripod with a blue cushion. On it the core of Crownhaven: a clear cyan stone like held breath."""
    f = Room(1, 2)
    legs = f.fill((f.stroke((5, 20), (2, 30)) | f.stroke((6, 20), (3, 30)) | f.stroke((11, 20), (14, 30)) | f.box(7, 20, 2, 10), BRASS[2]), (f.stroke((5, 20), (2, 30)), BRASS[3]))
    tray = f.paint((2, 17, 12, 4, BRASS[2]), (2, 17, 12, 1, BRASS[4]), (2, 20, 12, 1, BRASS[1]))
    pad = f.fill((f.oval(8, 16, 5.6, 2.6), BLUE[2]), (f.oval(7, 15.2, 3.6, 1.2), BLUE[3]))
    layers = [legs, tray, pad, f.dots([(2, 21, BRASS[3]), (13, 21, BRASS[2])])]
    if state == "core":
        c = CRYSTAL
        gem = f.shape([(8, 2), (12.6, 6.4), (11.4, 13), (8, 16), (4.6, 13), (3.4, 6.4)])
        layers.append(f.fill((gem, c[2]), (gem & (f.xx < 7), c[3]), (gem & (f.xx > 10), c[1]), (gem & (f.yy > 12), c[1]), (gem & (f.stroke((8, 2), (6, 7)) | f.stroke((6, 7), (8, 15)) | f.stroke((4, 6), (12, 6))), c[4])))
    return f.end(layers, (9, 30, 7, 1.6))


def core_light(frame: int) -> np.ndarray:
    f = Room(1, 2)
    grow = (0.0, 0.5, 0.9, 0.4)[frame]
    heart = f.oval(8, 9, 2 + grow, 3 + grow)
    return f.raw([f.rays(8, 9, 7, frame, CRYSTAL[2]), f.fill((heart, CRYSTAL[3]), (f.oval(8, 9, 1.2 + grow / 2, 2 + grow / 2), CRYSTAL[4]), line=False)])


def turns_board() -> np.ndarray:
    """A slate with two rows of hours, his and hers. Sun: clear. Cloud: blank. She has ruled the lines herself."""
    f = Room(2, 2)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 4, 4, 24, 18, "#33414a")
    pixel.rect(img, 4, 4, 24, 1, "#26323a")
    for x in range(10, 28, 6):
        pixel.rect(img, x - 1, 5, 1, 16, "#5d6e74")
    pixel.rect(img, 5, 12, 22, 1, "#5d6e74")
    crown, hair = ".y.y.\n.yyy.\n.yyy.", "y...y\nyy.yy\nyyyyy"
    pixel.grid(img, 4, 7, crown, {"y": BRASS[3]})
    pixel.grid(img, 4, 15, hair, {"y": PETAL[3]})
    sun, cloud = "y.y\n.y.\ny.y", ".cc\nccc\n..."
    for k, (his, hers) in enumerate(((sun, cloud), (cloud, sun), (sun, cloud))):
        for sign, y in ((his, 7), (hers, 15)):
            pixel.grid(img, 11 + k * 6, y, sign, {"y": AMBER[3], "c": "#c3ccd0"})
    chalk = f.paint((8, 24, 4, 1, "#ffffff"), line=False)
    legs = f.paint((5, 24, 2, 7, WOOD[2]), (25, 24, 2, 7, WOOD[1]))
    return f.end([legs, f.paint((2, 2, 28, 22, WOOD[3]), (2, 2, 28, 1, WOOD[4]), (2, 23, 28, 1, WOOD[1])), f.layer(img, line=False), chalk], (17, 30, 14, 1.6))


def petitions() -> np.ndarray:
    """What people want from a king: a basket of letters, a pie, and one shoe with a note in it."""
    f = Room(3, 2)
    basket = f.fill((f.shape([(5, 11), (20, 11), (18, 19), (7, 19)]), RAMP["straw"][2]))
    weave = f.fill((f.shape([(5, 11), (20, 11), (18, 19), (7, 19)]) & ((f.xx // 2 + f.yy) % 2 == 0), RAMP["straw"][3]), line=False)
    post = [f.paint((x, y, 7, 6, SHEET[k % 2]), (x, y + 5, 7, 1, SHEET[2]), (x + 3, y + 2, 1, 1, RED[2])) for k, (x, y) in enumerate(((5, 5), (12, 6), (8, 3)))]
    pie = f.merge([f.fill((f.oval(29, 15, 5.6, 3), RAMP["hearth"][2]), (f.oval(28.4, 14.2, 4, 1.8), RAMP["hearth"][3])), f.dots([(27, 14, RAMP["hearth"][1]), (29, 13, RAMP["hearth"][1]), (31, 14, RAMP["hearth"][1])])])
    shoe = f.merge([f.fill((f.shape([(36, 9), (39, 9), (39.6, 13), (45, 15), (45, 18), (36, 18)]), LEATHER[2])), f.paint((36, 17, 9, 1, LEATHER[1]), (37, 5, 5, 5, SHEET[0]), (38, 7, 3, 1, INK), line=False)])
    return f.end([f.bench(1, 12, 46, 8, "wood"), *post, basket, weave, pie, shoe, f.paint((14, 23, 18, 5, SHEET[0]), (14, 27, 18, 1, SHEET[2])), f.scribble(16, 24, 14, 2, INK)], (25, 30, 22, 1.8))


def marble_bench() -> np.ndarray:
    f = Room(2, 1)
    m = MARBLE
    return f.end([f.paint((4, 9, 5, 6, m[2]), (4, 9, 1, 6, m[3]), (23, 9, 5, 6, m[2]), (27, 9, 1, 6, m[1])),
                  f.paint((1, 3, 30, 4, m[3]), (1, 3, 30, 1, m[4]), (1, 7, 30, 2, m[1])),
                  f.paint((5, 2, 22, 4, BLUE[2]), (5, 2, 22, 1, BLUE[3]), (5, 5, 22, 1, BLUE[1]))], (18, 14, 14, 1.4))


def leak_bucket(frame: int) -> np.ndarray:
    """One drop every now and then, from a roof that is on the list."""
    f = Room(1, 2)
    drop = [f.dots([(8, y, CRYSTAL[3]), (8, y + 1, CRYSTAL[2])]) for y in ((2, 9, 16)[frame],)] if frame < 3 else [f.dots([(5, 18, CRYSTAL[3]), (11, 18, CRYSTAL[3]), (8, 17, CRYSTAL[4])])]
    return f.raw([f.end([f.drum(8, 21, 6, 2.6, 8, "steel", "#5fb3c0", (6,), "steel"), f.fill((f.stroke((2, 21), (4, 27)) | f.stroke((4, 27), (11, 27)) | f.stroke((11, 27), (13, 21)), STEEL[1]), line=False)], (10, 30, 7, 1.4)), *drop])


# The royal rooms -------------------------------------------------------------------------------------

def parlor_window() -> np.ndarray:
    """Net curtains, and bougainvillea that has decided to come in."""
    f = Room(2, 2)
    glass = f.box(8, 6, 16, 13)
    view = f.fill((glass, "#a9dcea"), (glass & (f.yy > 14), "#35b8c6"), (glass & (f.oval(13, 10, 4, 1.8) | f.oval(16, 9, 2.4, 1.6)), "#fffaf0"), (glass & f.box(19, 11, 4, 4), STONE[2]), (glass & f.box(18, 10, 6, 1), CLAY[2]), line=False)
    frame = f.paint((6, 4, 20, 17, PANEL[3]), (6, 20, 20, 1, PANEL[1]), (25, 4, 1, 17, PANEL[1]))
    bars = f.paint((15, 6, 2, 13, PANEL[3]), (8, 12, 16, 1, PANEL[3]), line=False)
    curtain = [f.fill((f.shape(p), PETAL[3]), (f.shape(p) & (f.xx % 3 == 0), blend(PETAL[3], PETAL[2], 0.5))) for p in ([(3, 4), (10, 4), (7, 13), (6, 22), (3, 22)], [(22, 4), (29, 4), (29, 22), (26, 22), (25, 13)])]
    vine = f.merge([leaves(f, [(20, 19, 200, 6), (22, 20, 30, 5)]), f.grid("pP.\nPqP\n.P.", {"p": PETAL[3], "P": PETAL[2], "q": PETAL[4]}, 17, 17), f.grid("P.\nqP", {"P": PETAL[2], "q": PETAL[4]}, 22, 16)])
    return f.end([frame, view, bars, f.paint((4, 20, 24, 3, PANEL[2]), (4, 20, 24, 1, PANEL[3]), (4, 22, 24, 1, PANEL[1])), *curtain, f.paint((2, 3, 28, 2, BRASS[2]), (2, 3, 28, 1, BRASS[4])), vine])


def letters_shelf() -> np.ndarray:
    """A year of letters, by month, tied with blue ribbon. The bundle for June lies on top, untied."""
    f = Room(3, 2)
    w = MAHOGANY
    layers = [f.paint((2, 3, 44, 22, w[1]), (2, 3, 44, 2, w[4]), (2, 3, 2, 22, w[3]), (44, 3, 2, 22, w[2]), (4, 13, 40, 2, w[3]), (4, 13, 40, 1, w[4]), (2, 23, 44, 2, w[2]))]
    for k in range(12):
        x, low = 5 + k % 6 * 6 + k % 6 // 2, 13 if k < 6 else 23
        tall = (6, 5, 7, 6, 4, 7, 5, 6, 3, 6, 7, 5)[k]
        layers.append(f.paint((x, low - tall, 5, tall, SHEET[1]), *[(x, low - y, 5, 1, SHEET[2 if y % 2 else 0]) for y in range(1, tall + 1)], (x + 2, low - tall, 1, tall, BLUE[3]), (x + 1, low - tall // 2 - 1, 3, 1, BLUE[2])))
    layers.append(f.merge([f.paint((36, 2, 9, 4, SHEET[0]), (36, 5, 9, 1, SHEET[2]), (32, 4, 6, 3, SHEET[0]), (32, 6, 6, 1, SHEET[2])), f.scribble(38, 3, 5, 1), f.fill((f.stroke((37, 6), (41, 9)) | f.stroke((41, 9), (39, 11)), BLUE[3]))]))
    layers.append(f.fill((f.shape([(41, 19), (43, 16), (44, 20), (43, 23), (40, 23)]), PETAL[3])))
    return f.end(layers)


def voyage_map() -> np.ndarray:
    """The sea, with a pin for every letter and one blue thread between them. The last pin has a question mark."""
    f = Room(3, 2)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 4, 3, 40, 17, SHEET[0])
    pixel.rect(img, 5, 4, 38, 15, "#bfdedb")
    for x, y, w, h in ((8, 13, 5, 3), (9, 12, 3, 1), (18, 6, 6, 3), (19, 9, 4, 1), (29, 13, 5, 3), (31, 12, 3, 1), (37, 5, 4, 3), (15, 15, 3, 1), (26, 9, 2, 1)):
        pixel.rect(img, x, y, w, h, GARDEN[3])
        pixel.rect(img, x, y + h - 1, w, 1, GARDEN[2])
    pins = ((10, 13), (16, 11), (21, 7), (27, 10), (32, 14), (36, 9))
    thread = np.zeros((f.h, f.w), bool)
    for a, b in zip(pins, pins[1:]):
        thread |= f.stroke(a, b)
    pixel.paint(img, thread, BLUE[2])
    for x, y in pins:
        pixel.put(img, x, y, RED[2])
        pixel.put(img, x, y - 1, RED[3])
    pixel.grid(img, 38, 9, ".r.\nr.r\n..r\n.r.\n...\n.r.", {"r": RED[1]})
    roll = f.paint((2, 1, 44, 3, OAK[2]), (2, 1, 44, 1, OAK[4]), (2, 19, 44, 3, OAK[2]), (2, 19, 44, 1, OAK[3]), (1, 1, 2, 3, BRASS[3]), (45, 1, 2, 3, BRASS[2]), (1, 19, 2, 3, BRASS[3]), (45, 19, 2, 3, BRASS[2]))
    return f.end([f.layer(img), roll])


GLASSES = "sSSs.sSSs\nsccsssccs\nscCs.scCs\n.ss...ss."


def spectacles(f: Room, x: int, y: int, ramp: list[str] = BRASS) -> np.ndarray:
    return f.grid(GLASSES, {"s": ramp[2], "S": ramp[3], "c": "#d4f0f2", "C": "#a7d3dc"}, x, y)


def spectacles_rack() -> np.ndarray:
    """Seven hooks for seven pairs of spectacles, one for each day. Six of them are somewhere."""
    f = Room(2, 2)
    board = f.paint((1, 4, 30, 9, OAK[2]), (1, 4, 30, 1, OAK[4]), (1, 12, 30, 1, OAK[1]))
    hooks = pixel.new(f.w, f.h)
    for k in range(7):
        pixel.grid(hooks, 3 + k * 4, 6, "ww\n..\ng.\ng.\ngG", {"w": SHEET[0], "g": BRASS[4], "G": BRASS[1]})
    string = f.fill((f.stroke((16, 10), (13, 15)) | f.stroke((16, 10), (19, 15)), BRASS[1]), line=False)
    return f.end([board, f.layer(hooks, line=False), string, spectacles(f, 12, 15)])


def hearth(frame: int = 0) -> np.ndarray:
    """A small fire even in summer: his hands are always cold. On the mantel a clock, candles, and somebody's first tooth in a frame."""
    f = Room(3, 3)
    m = MARBLE
    body = f.paint((4, 18, 40, 29, m[2]), (4, 18, 3, 29, m[3]), (41, 18, 3, 29, m[1]), (10, 22, 28, 1, m[1]))
    hole = f.oval(24, 34, 11, 8) & (f.yy < 34) | f.box(13, 34, 22, 13)
    fire = f.fill((hole, "#3a2430"), (hole & (f.yy > 43), "#58323a"), line=True)
    logs = f.paint((16, 42, 16, 3, WOOD[2]), (16, 42, 16, 1, WOOD[3]), (19, 40, 11, 3, WOOD[1]))
    h = RAMP["hearth"]
    flame = []
    for x, tall, k in ((19, 6, 0), (23, 9, 1), (28, 7, 2)):
        top = 41 - tall - ((frame + k) % 4 in (1, 2)) * 2
        shape = f.shape([(x - 3, 42), (x - 2, 38), (x + (frame + k) % 3 - 1, top), (x + 3, 38), (x + 3, 42)])
        flame.append(f.fill((shape, h[2]), (shape & (f.yy > top + 4), h[3]), (shape & (f.yy > 39) & (abs(f.xx - x) < 2), h[4]), line=False))
    shelf = f.paint((1, 14, 46, 5, m[3]), (1, 14, 46, 1, m[4]), (1, 18, 46, 1, m[1]), (2, 19, 44, 1, m[1]))
    clock = f.merge([f.fill((f.shape([(18, 14), (19, 6), (24, 2), (29, 6), (30, 14)]), MAHOGANY[2]), (f.oval(24, 8, 3.6, 3.6), BRASS[3]), (f.oval(24, 8, 2.6, 2.6), SHEET[0])), f.dots([(24, 7, INK), (24, 8, INK), (25, 8, INK)])])
    candles = [f.paint((x, 7, 2, 6, CREAM[3]), (x + 1, 7, 1, 6, CREAM[2]), (x - 1, 12, 4, 2, BRASS[2]), (x - 1, 12, 4, 1, BRASS[3])) for x in (6, 40)]
    tooth = f.merge([f.paint((32, 7, 6, 7, BRASS[2]), (32, 7, 6, 1, BRASS[4]), (33, 8, 4, 5, BLUE[1])), f.dots([(34, 10, "#ffffff"), (35, 10, "#ffffff"), (34, 11, "#ffffff")])])
    fender = f.paint((10, 45, 28, 2, BRASS[2]), (10, 45, 28, 1, BRASS[4]))
    return f.end([body, fire, logs, *flame, f.paint((12, 22, 3, 3, BRASS[2]), (33, 22, 3, 3, BRASS[2]), line=False), shelf, clock, *candles, tooth, fender], (26, 46, 22, 1.4))


def hearth_light(frame: int) -> np.ndarray:
    f = Room(3, 3)
    whole = hearth(frame)
    h = RAMP["hearth"]
    img = pixel.new(f.w, f.h)
    for color in h[2:]:
        same = (whole[..., :3] == np.array(pixel.rgb(color))).all(axis=2) & (whole[..., 3] == 255)
        img[same] = whole[same]
    sparks = ((20, 30), (27, 29), (24, 27), (29, 32))
    pixel.put(img, *sparks[frame], h[3])
    return img


def toy_boat() -> np.ndarray:
    """He built it at six. It has too many nails, a mast that leans, and it floats, a little."""
    f = Room(2, 2)
    table = f.merge([f.paint((14, 25, 4, 5, WOOD[2]), (14, 25, 1, 5, WOOD[3]), (10, 29, 12, 2, WOOD[1])), f.fill((f.oval(16, 23, 13, 3.4), WOOD[1]), (f.oval(16, 22, 13, 3.4), WOOD[3]), (f.oval(14, 21.4, 9, 1.8), WOOD[4]))])
    hull = f.shape([(4, 14), (28, 13), (24, 20), (9, 21)])
    nails = f.dots([(x, y, IRON[2]) for x, y in ((9, 16), (12, 18), (15, 15), (18, 18), (20, 16), (23, 15), (14, 19), (21, 18))])
    sail = f.shape([(17, 1), (27, 9), (17, 11)])
    letters = f.words("LEVI", 8, 15, CREAM[3])
    # The first letter stands the wrong way round, as he wrote it.
    turned = letters.copy()
    turned[15:20, 8:11] = letters[15:20, 8:11][:, ::-1]
    return f.end([table, f.paint((15, 0, 2, 14, WOOD[3]), (16, 4, 1, 10, WOOD[2])), f.fill((sail, SHEET[0]), (sail & (f.yy > 8), SHEET[1]), (sail & ((f.xx + f.yy) % 5 == 0), RED[3])),
                  f.fill((hull, CLAY[2]), (hull & (f.yy < 15), CLAY[3]), (hull & (f.yy > 18), CLAY[1])), nails, turned, f.paint((4, 13, 3, 2, WOOD[3]), line=False)], (18, 30, 9, 1.4))


def ledger_desk() -> np.ndarray:
    """Hers. The kingdom fits in forty ledgers. The one on top is about roof tiles."""
    f = Room(3, 2)
    piles = []
    for x, books in ((2, ((BLUE, 11), (CLAY, 10), (GARDEN, 11), (LEATHER, 9), (BLUE, 10))), (34, ((GARDEN, 11), (VELVET, 11), (BLUE, 10), (LEATHER, 11)))):
        for k, (r, w) in enumerate(books):
            y = 13 - k * 3
            piles.append(f.paint((x + k % 2, y, w, 3, r[2]), (x + k % 2, y, w, 1, r[3]), (x + k % 2 + w - 2, y + 1, 2, 1, SHEET[0])))
    book = f.merge([f.paint((15, 10, 17, 7, SHEET[0]), (23, 10, 1, 7, SHEET[2]), (15, 17, 17, 1, BLUE[1])), f.scribble(16, 11, 6, 3), f.scribble(25, 11, 5, 3, RED[2])])
    tea = f.merge([f.paint((29, 6, 5, 4, "#fffaf0"), (29, 6, 5, 1, RAMP["leather"][2]), (34, 7, 1, 2, "#fffaf0")), f.paint((28, 10, 7, 1, BLUE[3]), line=False)])
    quill = f.fill((f.stroke((22, 9), (17, 2)), CREAM[3]), (f.stroke((19, 5), (17, 2)), BLUE[3]))
    front = f.paint((5, 21, 12, 7, MAHOGANY[3]), (5, 21, 12, 1, MAHOGANY[4]), (31, 21, 12, 7, MAHOGANY[3]), (31, 21, 12, 1, MAHOGANY[4]), (10, 24, 2, 1, BRASS[3]), (36, 24, 2, 1, BRASS[3]))
    return f.end([f.bench(1, 13, 46, 6, "ship_hull", "ship_hull"), front, *piles, tea, book, quill], (25, 31, 22, 1.4))


def armchair(ramp: list[str], kind: str) -> np.ndarray:
    """Two chairs that have turned toward each other over the years."""
    f = Room(2, 2)
    back = f.oval(16, 9, 11, 8) | f.box(5, 9, 22, 12)
    arms = f.box(2, 13, 6, 14) | f.box(24, 13, 6, 14)
    layers = [f.paint((4, 27, 3, 4, WOOD[1]), (25, 27, 3, 4, WOOD[1])),
              f.fill((back, ramp[2]), (back & (f.yy < 5), ramp[3]), (back & (f.xx > 23), ramp[1]), (back & ((f.xx - 16) % 6 == 0) & (f.yy % 5 == 1) & (f.yy < 16), ramp[1])),
              f.paint((7, 17, 18, 7, ramp[3]), (7, 23, 18, 1, ramp[1]), (7, 24, 18, 4, ramp[2]), (7, 27, 18, 1, ramp[1])),
              f.fill((arms, ramp[2]), (arms & (f.yy < 15), ramp[3]), (arms & ((f.xx == 7) | (f.xx == 29)), ramp[1]))]
    if kind == "his":  # a blanket, and the spectacles for Tuesday between the cushions
        rug = f.box(18, 12, 9, 13)
        layers += [f.fill((rug, CREAM[2]), (rug & ((f.xx % 4 == 0) | (f.yy % 4 == 0)), GARDEN[2])), spectacles(f, 8, 16)]
    else:  # a cushion that says something, and a dent the size of a cat
        layers += [f.paint((11, 11, 11, 8, CREAM[3]), (11, 18, 11, 1, CREAM[1]), (12, 13, 9, 1, PETAL[2]), (13, 15, 7, 1, PETAL[2]))]
    return f.end(layers, (18, 30, 14, 1.6))


def footstool() -> np.ndarray:
    """One for both. Four slippers."""
    f = Room(2, 1)
    top = f.oval(16, 7, 12, 5)
    slippers = [f.paint((x, 3, 3, 5, r[2]), (x, 3, 3, 2, r[3]), (x, 6, 3, 1, r[0])) for x, r in ((8, BLUE), (12, BLUE), (17, PETAL), (21, PETAL))]
    return f.end([f.paint((7, 10, 2, 5, WOOD[1]), (23, 10, 2, 5, WOOD[1])), f.fill((pixel.shift(top, 0, 2) | top, VELVET[1]), (top, VELVET[2]), (f.oval(14, 6, 8, 3), VELVET[3])), *slippers], (18, 14, 12, 1.4))


def knitting() -> np.ndarray:
    """A scarf for a prince. It was as wide as a hand at first, then as wide as a door, and now there is a sleeve in it."""
    f = Room(3, 1)
    scarf = f.shape([(12, 6), (20, 5), (27, 1), (35, 2), (38, 7), (45, 6), (46, 12), (38, 13), (33, 14), (26, 13), (20, 10), (13, 10)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, scarf, BLUE[3])
    pixel.paint(img, scarf & (f.xx % 9 < 4), CREAM[3])
    pixel.paint(img, scarf & ((f.xx + f.yy) % 3 == 0), BLUE[2])
    for x, y, w, h in ((29, 6, 3, 3), (22, 7, 2, 2), (40, 9, 2, 2)):
        pixel.rect(img, x, y, w, h, OAK[1])
    needles = f.fill((f.stroke((11, 9), (17, 1)) | f.stroke((13, 9), (20, 2)), STEEL[2]), (f.dots([(17, 1, RED[2])])[..., 3] > 0, RED[2]))
    ball = [f.fill((f.oval(x, y, 4.4, 4), r[2]), (f.oval(x - 1, y - 1, 2.4, 2), r[3]), (f.oval(x, y, 4.4, 4) & ((f.xx + f.yy) % 4 == 0), r[1])) for x, y, r in ((5, 10, BLUE), (9, 5, WHITE))]
    return f.end([f.layer(img), needles, *ball], (26, 14, 20, 1.2))


def tea_table() -> np.ndarray:
    """Two cups, one plate, and a board game that has gone on since the wedding. She is winning."""
    f = Room(2, 2)
    top = f.oval(16, 16, 14, 6.6)
    table = f.merge([f.paint((14, 22, 4, 7, MAHOGANY[2]), (14, 22, 1, 7, MAHOGANY[3]), (9, 28, 14, 3, MAHOGANY[1]), (9, 28, 14, 1, MAHOGANY[3])), f.fill((pixel.shift(top, 0, 2) | top, MAHOGANY[1]), (top, MAHOGANY[3]), (f.oval(14, 15, 9, 4), MAHOGANY[4]))])
    board = f.box(10, 11, 12, 9)
    squares = f.fill((board, CREAM[3]), (board & ((f.xx // 3 + (f.yy + 1) // 3) % 2 == 0), OAK[1]))
    men = f.merge([f.paint((x, y, 2, 2, r[2]), (x, y, 1, 1, r[3]), line=False) for x, y, r in ((10, 9, PETAL), (14, 10, PETAL), (18, 9, PETAL), (13, 13, PETAL), (19, 13, PETAL), (17, 16, PETAL), (11, 17, BLUE), (20, 18, BLUE))])
    cups = [f.paint((x, y, 4, 3, "#fffaf0"), (x, y, 4, 1, LEATHER[2]), (x - 1, y + 3, 6, 1, r[3])) for x, y, r in ((4, 13, BLUE), (24, 13, PETAL))]
    return f.end([table, squares, men, *cups], (18, 30, 12, 1.4))


def hat_stand() -> np.ndarray:
    """Two crowns, a sun hat, a sou'wester and an umbrella: for all weathers."""
    f = Room(1, 3)
    pole = f.paint((7, 6, 2, 36, MAHOGANY[3]), (7, 6, 1, 36, MAHOGANY[4]), (4, 43, 8, 3, MAHOGANY[2]), (4, 43, 8, 1, MAHOGANY[3]), (3, 10, 10, 1, MAHOGANY[3]), (2, 19, 12, 1, MAHOGANY[2]))
    crown = "y.y.y\nyyyyy\nyryry\nYYYYY"
    ink = {"y": BRASS[3], "Y": BRASS[1], "r": CRYSTAL[2]}
    hat = f.fill((f.oval(11.6, 17, 4, 1.8), RAMP["straw"][3]), (f.oval(11.6, 15.6, 2.2, 2), RAMP["straw"][4]), (f.box(10, 16, 4, 1), PETAL[2]))
    wester = f.fill((f.shape([(1, 21), (3, 15), (6, 15), (8, 21)]), RAMP["oilskin"][2]), (f.shape([(1, 21), (3, 15), (4, 15), (3, 21)]), RAMP["oilskin"][3]))
    umbrella = f.fill((f.shape([(10, 24), (13, 24), (12.4, 41), (11, 41)]), BLUE[2]), (f.stroke((10, 25), (11, 40)), BLUE[3]), (f.box(11, 21, 1, 3), BRASS[2]))
    return f.end([pole, umbrella, f.grid(crown, ink, 0, 6), f.grid(crown, ink, 10, 5), f.paint((7, 4, 2, 2, BRASS[3])), hat, wester], (9, 45, 7, 1.4))


def tall_clock(frame: int) -> np.ndarray:
    """It is right twice a day, and they know when."""
    f = Room(1, 3)
    m = MAHOGANY
    swing = (0, 1, 0, -1)[frame]
    return f.end([f.paint((2, 8, 12, 38, m[2]), (2, 8, 1, 38, m[4]), (13, 8, 1, 38, m[1]), (1, 42, 14, 4, m[2]), (1, 42, 14, 1, m[4])), f.fill((f.shape([(1, 9), (3, 4), (8, 1), (13, 4), (15, 9)]), m[3])),
                  f.fill((f.oval(8, 14, 5, 5), BRASS[3]), (f.oval(8, 14, 3.8, 3.8), SHEET[0]), (f.stroke((8, 14), (8, 11)) | f.stroke((8, 14), (10, 15)), INK)),
                  f.paint((4, 22, 8, 17, m[0]), (4, 22, 8, 1, m[1])), f.fill((f.stroke((8, 22), (8 + swing, 33)), BRASS[1]), (f.oval(8.5 + swing, 34.5, 2, 2), BRASS[3]), line=False)], (10, 45, 7, 1.4))


def book_pile(kind: int) -> np.ndarray:
    f = Room(1, 1)
    layers = [f.paint((2 + dx, 11 - k * 3, 11 - k, 3, r[2]), (2 + dx, 11 - k * 3, 11 - k, 1, r[3]), (11 + dx - k, 12 - k * 3, 2, 1, SHEET[0])) for k, (dx, r) in enumerate(((0, CLAY), (1, GARDEN), (0, BLUE)) if kind else ((1, BLUE), (0, VELVET)))]
    return f.end([*layers, spectacles(f, 3, 1 if kind else 4)] if kind else layers, (9, 14, 7, 1.2))


def family_portrait() -> np.ndarray:
    """Three people. The smallest one would not stop flexing, so the painter gave up and painted that."""
    f = Room(2, 2)
    grid = """
...hhhh.........www...
..hhhhhh.......wwwww..
..hssssh......wwsssww.
..gegegs......wsesesw.
..ssnsss.hhhh.wssnssw.
...bbbb.hhsshh..sms...
..vbbbbvseseses.yyy...
.vvvbbvvasssssavvvvv..
vvvvyvvvsasmsasvvvvvv.
vvvvvvvvsaaaaasvvyvvvv
vvvvyvvvv.aaa.vvvvvvvv
vvvvvvvvv.aaa.vvvyvvvv
"""
    ink = {"h": HAIR_BROWN[2], "s": SKIN[2], "g": STEEL[4], "e": SKIN[0], "n": SKIN[1], "m": RED[1], "b": HAIR_BROWN[1], "w": HAIR_HONEY[3], "v": BLUE[2], "y": BRASS[3], "a": CREAM[3]}
    return f.end([framed(f, 1, 2, 30, 18, "#7d6a58"), f.grid(grid, ink, 5, 5, line=False)])


def door_ajar() -> np.ndarray:
    """The door to her study, seen from its edge: a hand's breadth open. It is never shut when he is up to something."""
    f = Room(2, 3)
    m = PANEL
    leaf = f.box(17, 8, 13, 32)
    return f.end([f.fill((leaf, m[2]), (leaf & (f.xx < 19), m[3]), (leaf & (f.xx > 27), m[1]), (leaf & f.box(20, 12, 7, 10), m[1]), (leaf & f.box(21, 13, 6, 9), m[3]), (leaf & f.box(20, 25, 7, 11), m[1]), (leaf & f.box(21, 26, 6, 10), m[3]), (f.box(26, 23, 2, 2), BRASS[3]))], (23, 40, 8, 1.2))


def reading_lamp(frame: int, lit: bool) -> np.ndarray:
    """A crystal under a shade of pleated paper, beside her chair."""
    f = Room(1, 3)
    shade = f.shape([(4, 6), (12, 6), (15, 15), (1, 15)])
    if lit:
        dust = f.dots([((3, 12, 6, 9)[frame], 18, AMBER[4]), ((13, 3, 10, 6)[frame], 21, AMBER[4])])
        return f.raw([f.fill((shade, "#fff0c0"), (shade & (f.xx % 3 == 0), "#f3d79a"), (shade & (f.yy > 13), "#ffffff"), line=False), dust])
    return f.end([f.paint((7, 15, 2, 28, BRASS[2]), (7, 15, 1, 28, BRASS[3]), (3, 43, 10, 3, BRASS[1]), (3, 43, 10, 1, BRASS[3])), f.fill((shade, SHEET[1]), (shade & (f.xx % 3 == 0), SHEET[2]), (shade & (f.yy > 13), PETAL[2]))], (9, 45, 6, 1.4))


def small_table() -> np.ndarray:
    """A low cupboard for the phonograph, with a cloth on it, and the spectacles for Friday."""
    f = Room(2, 2)
    m = MAHOGANY
    return f.end([f.paint((2, 14, 28, 17, m[2]), (2, 14, 28, 6, m[4]), (2, 20, 28, 1, m[1]), (4, 22, 11, 7, m[3]), (17, 22, 11, 7, m[3]), (13, 25, 1, 2, BRASS[3]), (18, 25, 1, 2, BRASS[3])),
                  f.paint((6, 13, 20, 7, CREAM[3]), (6, 19, 20, 2, CREAM[2]), *[(x, 21, 2, 1, CREAM[2]) for x in range(6, 26, 4)], line=False)], (18, 31, 14, 1.2))


def sunbeam(f: Room, panes: list[list[tuple[float, float]]], color: str = "#fffaf0") -> np.ndarray:
    """Sun on a floor: every other pixel, so that the pattern of the floor stays to be seen."""
    img = pixel.new(f.w, f.h)
    for pane in panes:
        pixel.paint(img, f.shape(pane) & ((f.xx + f.yy) % 2 == 0), color)
    return img


def floor_light() -> np.ndarray:
    """The shape of a high window, laid askew on the floor. The bars between its panes are shadow."""
    f = Room(3, 2)
    panes = []
    for row in range(2):
        top, low = 1 + row * 15, 13 + row * 15
        for col in range(2):
            left = 3 + col * 14
            panes.append([(left + top * 0.45, top), (left + 11 + top * 0.45, top), (left + 11 + low * 0.45, low), (left + low * 0.45, low)])
    return sunbeam(f, panes)


def door_light(columns: int) -> np.ndarray:
    """Daylight that comes in at a door and lies on the floor like a second doormat: at a double door on marble, at a
    single one on wood."""
    if columns == 2:
        return sunbeam(Room(4, 2), [[(15, 32), (31, 32), (30, 17), (10, 17)], [(33, 32), (49, 32), (54, 17), (34, 17)]])
    return sunbeam(Room(3, 2), [[(16, 32), (32, 32), (38, 15), (10, 15)]], RAMP["royal_oak"][4])


def furnish(page: Page) -> list[str]:
    """Puts everything on the page. Returns the names of what glows."""
    glowing: list[str] = []

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        """One picture, frames of one state, or states with `frames` pictures each."""
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)
        if glow:
            glowing.append(name)

    for who in PORTRAITS:
        put("arcade_" + who, arcade(who))
    put("frame_gap", arcade("gap"))
    page.new_row()
    put("frame_label", arcade("label"))
    put("rooms_door", rooms_door())
    put("high_window", high_window())
    put("crest", crest())
    put("tall_wall", tall_wall())
    put("crystal_lamp", crystal_lamp("dark"), crystal_lamp("lit"), states=["dark", "lit"])
    page.new_row()
    put("crystal_light", *[crystal_light(k) for k in range(4)], frames=4, glow=True)
    put("flower_urn", flower_urn("bright"))
    put("flower_urn_tired", flower_urn("tired"))
    put("bay_tree", bay_tree())
    put("plain_chair", plain_chair(False))
    put("plain_chair_cushion", plain_chair(True))
    put("writing_table", writing_table())
    put("turns_board", turns_board())
    page.new_row()
    put("crystal_stand", crystal_stand("dark"), crystal_stand("lit"), states=["dark", "lit"])
    put("crystal_stand_light", *[crystal_light(k, 10, 1, 3) for k in range(4)], frames=4, glow=True)
    put("hat_stand", hat_stand())
    put("tall_clock", *[tall_clock(k) for k in range(4)], frames=4)
    put("reading_lamp", reading_lamp(0, False))
    put("reading_lamp_light", *[reading_lamp(k, True) for k in range(4)], frames=4, glow=True)
    page.new_row()
    put("dais", dais())
    put("petitions", petitions())
    put("book_pile", book_pile(0))
    put("book_pile_high", book_pile(1))
    page.new_row()
    for state in ("whole", "cracked", "braced"):
        put("pillar_" + state, pillar(state))
    put("core_stand", core_stand("empty"), core_stand("core"), states=["empty", "core"])
    page.new_row()
    put("core_light", *[core_light(k) for k in range(4)], frames=4, glow=True)
    put("leak_bucket", *[leak_bucket(k) for k in range(4)], frames=4)
    put("floor_light", floor_light())
    put("door_light", door_light(2))
    put("door_light_wood", door_light(1))
    page.new_row()
    put("door_frame", door_frame(1, STONE))
    put("door_frame_wide", door_frame(2, STONE))
    put("door_frame_white", door_frame(1, PANEL))
    put("doormat", doormat(1, BLUE, BRASS[3]))
    put("doormat_wide", doormat(2, BLUE, BRASS[3]))
    page.new_row()
    put("letters_shelf", letters_shelf())
    put("voyage_map", voyage_map())
    put("parlor_window", parlor_window())
    put("spectacles_rack", spectacles_rack())
    put("family_portrait", family_portrait())
    put("toy_boat", toy_boat())
    put("tea_table", tea_table())
    page.new_row()
    put("hearth", *[hearth(k) for k in range(4)], frames=4)
    page.new_row()
    put("hearth_light", *[hearth_light(k) for k in range(4)], frames=4, glow=True)
    put("door_ajar", door_ajar())
    page.new_row()
    put("ledger_desk", ledger_desk())
    put("armchair_his", armchair(BLUE, "his"))
    put("armchair_hers", armchair(ROSE, "hers"))
    put("small_table", small_table())
    put("footstool", footstool())
    put("knitting", knitting())
    put("marble_bench", marble_bench())
    page.new_row()
    return glowing
