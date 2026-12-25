"""What stands and hangs in the rooms of Port Brass. `make_tiles_port_brass_interior.py` puts it on a page.

Things on a back wall are two tiles high: the plaster of the city's walls shows from y = 8 to 18.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from rooms import AMBER, BRASS, CANVAS, CREAM, DARK, INK, IRON, LEATHER, RED, ROCK, STEEL, TEAL, WOOD, Room, lamp_light
from tiles import Page

CORAL, LIME, MINT, SALT, BRICK, HULL, DECK = (RAMP[n] for n in ("room_coral", "room_lime", "room_mint", "room_cream", "room_brick", "old_hull", "old_deck"))
PINK, NEON, GLOW = RAMP["room_raspberry"], RAMP["room_neon_cyan"], RAMP["room_neon_pink"]
MAHOGANY, BLUE, PLUM, LEAF, WHITE = RAMP["ship_hull"], RAMP["blue"], RAMP["plum"], RAMP["leaf"], RAMP["white"]
YELLOW = ["#7a4a1e", "#c8922a", "#f3c13a", "#ffe07a"]
# Ribbons of every color the Dyers have.
RIBBONS = (PINK, RAMP["coral_gold"], YELLOW, LIME, RAMP["green"], TEAL, RAMP["cyan"], BLUE, RAMP["violet"], PLUM, GLOW, RED)


# Shared ----------------------------------------------------------------------------------------------

def city_view(f: Room, glass: np.ndarray, sea: int) -> np.ndarray:
    """What a window of the city shows: sky, a roof or two, the harbor."""
    img = pixel.new(f.w, f.h)
    pixel.paint(img, glass, "#a5dce8")
    pixel.paint(img, glass & (f.yy < sea - 6), "#8accde")
    cloud = f.oval(f.w * 0.62, sea - 7, 5, 1.8) | f.oval(f.w * 0.7, sea - 8, 2.6, 2)
    pixel.paint(img, glass & cloud, "#fffaf0")
    pixel.paint(img, glass & (f.yy >= sea), "#2c7da0")
    pixel.paint(img, glass & (f.yy == sea + 2) & (f.xx % 7 < 3), "#79c3d4")
    for x, w, h, color, roof in ((7, 5, 4, SALT[2], RAMP["roof"][2]), (12, 4, 6, CORAL[2], RAMP["roof"][2]), (21, 5, 5, MINT[2], RAMP["roof"][2])):
        pixel.paint(img, glass & f.box(x, sea - h, w, h), color)
        pixel.paint(img, glass & f.box(x, sea - h - 1, w, 2), roof)
        pixel.paint(img, glass & f.box(x + 1, sea - h + 2, 1, 1), "#3c4a72")
    return f.layer(img, line=False)


def window(open_wide: bool = False) -> np.ndarray:
    """A tall arched window with a brass bar and mint shutters folded back."""
    f = Room(2, 2)
    frame = f.oval(16, 13, 9, 9) & (f.yy < 13) | f.box(7, 13, 18, 11)
    glass = f.oval(16, 13, 7, 7) & (f.yy < 13) | f.box(9, 13, 14, 10)
    shutter = lambda x: f.paint((x, 9, 4, 15, MINT[2]), (x, 9, 1, 15, MINT[3]), *[(x + 1, y, 3, 1, MINT[1]) for y in range(11, 23, 2)])
    bars = [] if open_wide else [f.fill((glass & ((f.xx == 15) | (f.yy == 14)), BRASS[2]), (glass & (f.xx == 15) & (f.yy < 12), BRASS[3]), line=False)]
    return f.end([shutter(2), shutter(26), f.fill((frame, SALT[3]), (frame & (f.xx > 22), SALT[1])), city_view(f, glass, 18), *bars,
                  f.paint((5, 23, 22, 2, SALT[2]), (5, 23, 22, 1, SALT[3]), (5, 24, 22, 1, SALT[1]))])


def doormat(columns: int, colors: tuple[list[str], list[str]] = (PINK, PINK)) -> np.ndarray:
    f = Room(columns, 1)
    img = pixel.new(f.w, f.h)
    for k, r in enumerate(colors):
        half = (f.xx < f.w // 2) if k == 0 else (f.xx >= f.w // 2)
        mat = f.box(1, 3, f.w - 2, 10) & half
        pixel.paint(img, mat, r[2])
        pixel.paint(img, mat & ((f.yy == 3) | (f.xx == 1)), r[3])
        pixel.paint(img, mat & ((f.yy == 12) | (f.xx == f.w - 2)), r[1])
        pixel.paint(img, mat & ((f.yy == 5) | (f.yy == 10)) & (f.xx > 2) & (f.xx < f.w - 3), r[0] if r is LIME else BRASS[2])
        pixel.paint(img, mat & (f.yy > 6) & (f.yy < 9) & ((f.xx + f.yy) % 3 == 0) & (f.xx > 2) & (f.xx < f.w - 3), r[1])
    return f.end([f.layer(img)])


def leaf(f: Room, x: float, y: float, angle: float, long: float, wide: float, tone: int) -> np.ndarray:
    """One broad leaf from its stalk to its tip, with a lit half and a midrib."""
    a = math.radians(angle)
    c, n = steady.cos(a), steady.sin(a)
    at = lambda t, side: (x + c * long * t - n * wide * side, y + n * long * t + c * wide * side)
    half = lambda side: [at(0, 0), at(0.25, side * 0.8), at(0.5, side), at(0.78, side * 0.66), at(1, 0)]
    whole, upper = f.shape(half(1) + half(-1)[::-1]), f.shape(half(1 if c < 0 else -1))
    return f.fill((whole, LEAF[tone]), (whole & upper, LEAF[tone + 1]), (whole & f.stroke(at(0.05, 0), at(0.85, 0)), LEAF[tone - 1]))


def palm(ramp: str) -> np.ndarray:
    """A pot with broad leaves, as every hall in the city has."""
    f = Room(1, 2)
    leaves = [leaf(f, 8, 19, angle, long, 2.7, tone) for angle, long, tone in ((-150, 9, 1), (-30, 9, 1), (-122, 14, 1), (-58, 14, 1), (172, 8, 2), (8, 8, 2), (-90, 17.6, 2), (-136, 10, 2), (-44, 10, 2))]
    r = RAMP[ramp]
    pot = f.shape([(3, 20), (13, 20), (11.4, 30), (4.6, 30)])
    return f.end(leaves + [f.fill((pot, r[2]), (pot & (f.xx < 6), r[3]), (pot & (f.xx > 9), r[1])), f.paint((2, 19, 12, 3, r[2]), (2, 19, 12, 1, r[3]), (12, 20, 2, 2, r[1]), (5, 25, 6, 1, r[3]))], (10, 30, 7, 1.8))


def bottle(f: Room, x: int, low: int, tall: int, r: list[str]) -> np.ndarray:
    return f.paint((x, low - tall + 3, 3, tall - 3, r[2]), (x, low - tall + 3, 1, tall - 3, r[3]), (x + 1, low - tall, 1, 3, r[1]), (x, low - 3, 3, 1, CREAM[3]))


MUG = ".www.\nWbbbh\nWbbBh\nWbbB.\n.bbB."


def mug(f: Room, x: int, y: int, r: list[str] = STEEL) -> np.ndarray:
    return f.grid(MUG, {"w": "#fffaf0", "W": r[3], "b": r[2], "B": r[1], "h": r[1]}, x, y)


def stool(ramp: str = "room_raspberry") -> np.ndarray:
    f = Room(1, 1)
    r = RAMP[ramp]
    return f.end([f.paint((4, 8, 2, 7, WOOD[2]), (10, 8, 2, 7, WOOD[1]), (7, 10, 2, 5, WOOD[1])),
                  f.fill((f.oval(8, 6.4, 6, 3.4), WOOD[1]), (f.oval(8, 5.4, 6, 3.2), r[2]), (f.oval(7, 4.8, 3.6, 1.6), r[3]))], (9, 14.4, 7, 1.6))


def fritters(f: Room, x: int, y: int) -> np.ndarray:
    """Something fried, as after every deal."""
    img = pixel.new(f.w, f.h)
    for dx, dy in ((2, 0), (5, 0), (1, 2), (4, 2), (7, 1)):
        pixel.rect(img, x + dx, y + dy, 3, 2, RAMP["coral_gold"][1])
        pixel.rect(img, x + dx, y + dy, 2, 1, RAMP["coral_gold"][3])
    return f.merge([f.paint((x, y + 3, 11, 2, CREAM[3]), (x + 1, y + 4, 9, 1, CREAM[1])), f.layer(img)])


# The Guild Hall --------------------------------------------------------------------------------------

def long_bar() -> np.ndarray:
    """Twelve tiles of mahogany with a brass rail, and everything a bar collects in an evening."""
    f = Room(12, 2)
    taps = pixel.new(f.w, f.h)
    for x, r in ((30, RED), (36, TEAL), (42, YELLOW)):
        pixel.rect(taps, x, 6, 3, 9, BRASS[2])
        pixel.rect(taps, x, 6, 1, 9, BRASS[4])
        pixel.rect(taps, x, 3, 3, 4, r[2])
        pixel.rect(taps, x, 3, 2, 1, r[3])
        pixel.rect(taps, x + 1, 14, 1, 3, BRASS[1])
    front = pixel.new(f.w, f.h)
    m = MAHOGANY
    for x in range(8, 184, 22):
        pixel.rect(front, x, 21, 16, 6, m[1])
        pixel.rect(front, x + 1, 22, 15, 5, m[3])
        pixel.rect(front, x + 1, 22, 14, 4, blend(m[2], m[3], 0.4))
    rail = f.paint((3, 28, 186, 1, BRASS[3]), (3, 29, 186, 1, BRASS[1]), *[(x, 27, 2, 4, BRASS[2]) for x in range(6, 188, 30)])
    limes = pixel.new(f.w, f.h)
    for x, y in ((62, 11), (65, 11), (68, 11), (63, 9), (66, 9)):
        pixel.rect(limes, x, y, 3, 3, LIME[1])
        pixel.rect(limes, x, y, 2, 1, LIME[3])
    return f.end([
        f.bench(1, 12, 190, 6, "wood", "ship_hull"), f.layer(front, line=False), rail,
        f.paint((26, 15, 22, 2, STEEL[2]), (26, 15, 22, 1, STEEL[3])), f.layer(taps),
        mug(f, 12, 11), mug(f, 18, 13), mug(f, 53, 12, BRASS),
        f.layer(limes), f.paint((60, 13, 13, 3, TEAL[2]), (60, 13, 13, 1, TEAL[3]), (62, 15, 9, 1, TEAL[1])),
        f.paper(100, 13, 11, 4, 1), f.paint((112, 8, 1, 7, CREAM[3])),
        fritters(f, 145, 11), mug(f, 158, 11, BRASS),
        f.paint((166, 10, 9, 7, "#bfe0da"), (166, 10, 2, 7, "#eefaf4"), (167, 14, 7, 2, BRASS[2]), (169, 13, 3, 1, BRASS[3]), (166, 9, 9, 1, STEEL[1])),
        bottle(f, 179, 17, 11, RAMP["green"]), bottle(f, 183, 17, 9, RAMP["rust"]),
    ])


def bar_shelf() -> np.ndarray:
    """Bottles in front of a mirror. No two are the same."""
    f = Room(6, 2)
    m = MAHOGANY
    back = f.paint((1, 5, 94, 22, m[2]), (1, 5, 94, 1, m[4]), (3, 7, 90, 18, "#6f9ea6"), (3, 7, 90, 1, "#4d7884"), (1, 26, 94, 1, m[1]), (94, 5, 1, 22, m[1]))
    shine = f.fill((f.box(3, 8, 90, 17) & ((f.xx + f.yy) % 31 < 5), "#8fbcc0"), line=False)
    boards = f.paint((3, 15, 90, 2, m[3]), (3, 15, 90, 1, m[4]), (3, 24, 90, 2, m[3]), (3, 24, 90, 1, m[4]), (46, 6, 3, 20, m[3]), (46, 6, 1, 20, m[4]))
    ramps = (RAMP["green"], RAMP["rust"], RAMP["amber"], BLUE, PLUM, RAMP["coral_gold"], TEAL, RED, WHITE, RAMP["olive"], PINK)
    bottles = []
    for row, low in enumerate((15, 24)):
        x, k = 5, row * 4
        while x < 90:
            if not 42 < x < 50:
                bottles.append(bottle(f, x, low, 6 + (k * 5 + row) % 3, ramps[(k * 7 + row * 3) % len(ramps)]))
            x += 4 + (k * 3 + row) % 3
            k += 1
    return f.end([back, shine, boards, *bottles])


# Eight by nine. `l` light, `m` middle, `k` dark.
EMBLEMS = {
    "couriers": "........\nllllllll\nlkllllkl\nllkllkll\nlllkklll\nllllllll\nmmmmmmmm\n........",
    "cranewrights": "..ll....\n..mm....\nm.mm.m..\n.mmmm...\n...mm.l.\n.l..mm.l\n.ll.mm.l\n..llll..",
    "dyers": "...l....\n..llm...\n..lmm...\n.lmmmm..\n.lmmmk..\n.mmmkk..\n..mkk...\n........",
    "pilots": "...ll...\n.l.mm.l.\n..mllm..\nlmlkklml\nlmlkklml\n..mllm..\n.l.mm.l.\n...ll...",
    "salvors": "k..ll..k\nmk.ll.km\n.mkmmkm.\n..kllk..\n..mllm..\nl.kllk.l\nllmllmll\n.llllll.",
}
GUILDS = {"couriers": ("room_raspberry", "white"), "cranewrights": ("rust", "brass"), "dyers": ("teal", "coral_gold"), "pilots": ("blue", "white"), "salvors": ("hair_black", "brass")}


def banner(guild: str) -> np.ndarray:
    """The banner of a guild, on a brass rod."""
    f = Room(1, 2)
    cloth, sign = (RAMP[n] for n in GUILDS[guild])
    img = pixel.new(f.w, f.h)
    mask = f.shape([(2, 7), (14, 7), (14, 26), (8, 21.6), (2, 26)])
    pixel.paint(img, mask, cloth[2])
    pixel.paint(img, mask & (f.xx < 4), cloth[3])
    pixel.paint(img, mask & (f.xx > 11), cloth[1])
    pixel.paint(img, mask & ((f.yy == 8) | (f.yy == 20)), sign[2])
    hem = mask & ~pixel.shift(mask, 0, -1) & (f.yy > 20)
    pixel.paint(img, hem, sign[2])
    ink = {"l": sign[3], "m": sign[2], "k": sign[0] if guild in ("dyers", "pilots") else cloth[0]}
    if guild == "dyers":
        ink = {"l": YELLOW[3], "m": GLOW[2], "k": RAMP["violet"][1]}
    return f.end([f.layer(img), f.grid(EMBLEMS[guild], ink, 4, 11, line=False), f.paint((0, 5, 16, 2, BRASS[2]), (0, 5, 16, 1, BRASS[4]))])


def notice_board() -> np.ndarray:
    """Offers, races, one lost parrot. Every pin belongs to a guild."""
    f = Room(3, 2)
    w = WOOD
    pins = f.dots([(8, 9, RED[2]), (17, 10, TEAL[2]), (26, 9, YELLOW[2]), (36, 10, BLUE[3]), (11, 18, PINK[2]), (24, 18, RED[2]), (37, 18, TEAL[2])])
    parrot = f.grid(".gg..\ngyGg.\n.gGGg\n..gg.", {"g": RAMP["green"][2], "G": RAMP["green"][3], "y": YELLOW[2]}, 35, 19, line=False)
    return f.end([
        f.paint((1, 5, 46, 23, w[2]), (1, 5, 46, 1, w[4]), (1, 27, 46, 1, w[1]), (3, 7, 42, 19, CANVAS[1])),
        f.fill((f.box(3, 7, 42, 19) & ((f.xx * 3 + f.yy * 5) % 11 == 0), CANVAS[2]), line=False),
        f.paper(5, 9, 7, 7, 2), f.paper(14, 10, 8, 6, 2), f.paper(24, 9, 6, 8, 3), f.paper(33, 10, 9, 5, 2, (YELLOW[3], YELLOW[2], YELLOW[1])),
        f.paper(6, 18, 11, 6, 2), f.paper(20, 18, 9, 7, 3, ("#f8c9cd", PINK[3], PINK[2])), f.paper(33, 17, 9, 8, 0), parrot, pins,
    ])


def contract_desk() -> np.ndarray:
    """Where the city signs: a press for the seal, wax, two pens, and more paper than desk."""
    f = Room(3, 2)
    press = f.paint((36, 6, 2, 9, IRON[2]), (33, 5, 9, 2, IRON[3]), (34, 14, 8, 3, IRON[1]), (35, 11, 5, 3, BRASS[2]), (35, 11, 5, 1, BRASS[4]))
    return f.end([
        f.bench(1, 13, 46, 7, "wood", "ship_hull"),
        f.fill((f.box(18, 21, 12, 8), MAHOGANY[1]), (f.box(19, 22, 10, 6), CREAM[3]), line=False),
        f.paint((23, 23, 1, 4, INK), (24, 22, 2, 2, INK), (21, 26, 5, 1, RED[2]), line=False),
        f.paint((4, 8, 9, 9, "#fff8e4"), *[(4, y, 9, 1, "#e9d9b4") for y in range(10, 17, 2)], (12, 8, 1, 9, "#e9d9b4")), f.scribble(5, 8, 7, 1),
        f.paper(17, 13, 14, 6, 2), f.paint((27, 17, 2, 2, RED[2]), line=False),
        f.paint((14, 6, 1, 9, CREAM[3]), (15, 5, 1, 4, WHITE[2])), f.paint((13, 14, 3, 3, BLUE[1]), (13, 14, 2, 1, BLUE[3])),
        f.paint((31, 11, 2, 5, RED[2]), (31, 11, 1, 5, RED[3]), (31, 10, 1, 1, AMBER[3])), press,
    ])


def round_table(kind: str) -> np.ndarray:
    """A table for four: cards and mugs, or a deal that has just been made."""
    f = Room(2, 2)
    top, w = f.oval(16, 16, 14.6, 7.6), WOOD
    legs = f.paint((14, 22, 5, 8, w[1]), (14, 22, 2, 8, w[2]), (9, 28, 14, 3, w[1]), (9, 28, 14, 1, w[2]))
    plate = f.fill((pixel.shift(top, 0, 2), w[1]), (top, w[3]), (top & ~pixel.shift(top, 0, 1), w[4]), (top & (f.yy % 5 == 1) & (np.abs(f.xx - 15) < 10), blend(w[3], w[2], 0.5)))
    if kind == "cards":
        cards = [f.paint((x, y, 3, 4, "#fffaf0"), (x + 1, y + 1, 1, 1, color)) for x, y, color in ((10, 13, RED[2]), (13, 14, INK), (17, 17, RED[2]), (20, 13, INK))]
        coins = f.paint((15, 11, 3, 2, BRASS[3]), (15, 12, 3, 1, BRASS[1]))
        return f.end([legs, plate, *cards, coins, mug(f, 4, 12), mug(f, 23, 14, BRASS)], (18, 30, 13, 1.8))
    return f.end([legs, plate, f.paper(6, 12, 9, 6, 2), f.paint((12, 16, 2, 2, RED[2]), line=False), fritters(f, 16, 14), f.paint((15, 9, 1, 5, CREAM[3]))], (18, 30, 13, 1.8))


def kegs() -> np.ndarray:
    """Three kegs on a rack, the names of the drinks chalked on."""
    f = Room(2, 2)
    layers = [f.paint((1, 28, 30, 3, WOOD[1]), (1, 28, 30, 1, WOOD[3]))]
    for cx, cy, color in ((9, 21, TEAL[2]), (23, 21, YELLOW[2]), (16, 9, RED[2])):
        rim, face = f.oval(cx, cy, 7, 7), f.oval(cx, cy, 5.4, 5.4)
        layers.append(f.fill((rim, IRON[1]), (rim & (f.xx + f.yy < cx + cy - 4), IRON[3]), (face, WOOD[3]), (face & (f.xx % 3 == 0), WOOD[2]), (face & (f.yy > cy + 2), WOOD[2])))
        layers.append(f.paint((cx - 2, cy - 3, 4, 2, color), line=False))
        layers.append(f.paint((cx - 1, cy + 2, 2, 3, BRASS[2]), (cx - 1, cy + 2, 1, 1, BRASS[4])))
    return f.end(layers)


ANCHOR = """
.......44.......
......3223......
......2..2......
......3221......
...3333222211...
...2222222111...
......3221......
......3221......
......3221......
3.....3221.....2
33....3221....22
232...3221...221
.322..3221..221.
..32233221221...
...3222222211...
.....22211......
"""


def wall_anchor() -> np.ndarray:
    """Captain Fenn's old anchor, with a plate: retired."""
    f = Room(2, 2)
    return f.end([
        f.fill((f.oval(16, 16, 14, 11), WOOD[1]), (f.oval(16, 15.4, 13, 10), WOOD[2])),
        f.grid(ANCHOR, palette.keys(**{"1234": "iron"}) | {"1": IRON[0], "2": IRON[2], "3": IRON[3], "4": STEEL[3]}, 8, 5),
        f.limb([(20, 7), (24, 11), (18, 15), (12, 18), (15, 22)], [1.6] * 5, "canvas"),
        f.paint((10, 24, 13, 4, BRASS[2]), (10, 24, 13, 1, BRASS[4]), (12, 26, 9, 1, BRASS[0])),
    ])


def back_door(opened: bool) -> np.ndarray:
    """A low door in the paneling. Shut, only its seam and a bit of brass give it away."""
    f = Room(1, 2)
    if opened:
        return f.end([f.paint((2, 9, 12, 23, WOOD[2]), (4, 11, 9, 21, "#241a2c"), (4, 11, 9, 1, DARK[0]), (6, 26, 7, 6, "#3a2a35")), f.paint((2, 10, 3, 22, CORAL[1]), (2, 10, 1, 22, CORAL[2]))])
    seam = blend(CORAL[1], CORAL[0], 0.35)
    return f.raw([f.paint((3, 9, 10, 1, seam), (3, 9, 1, 22, seam), (12, 9, 1, 22, seam), (4, 10, 8, 1, CORAL[3]), (4, 10, 1, 9, CORAL[3]), line=False),
                  f.paint((10, 16, 2, 2, BRASS[3]), (10, 17, 2, 1, BRASS[1]), line=False), f.paint((4, 28, 8, 1, WOOD[3]), line=False)])


NOTE_BIRD = """
.....kk.....
....kllk..k.
...klelmkkmk
..ykllmmmmk.
...kmllmmk..
....kmmmk.k.
.....f.fkkmk
..........k.
"""


def note_bird(name: str, frame: int) -> np.ndarray:
    """One of the three notes that flew away: a small bird of light whose tail is a musical note."""
    f = Room(1, 2)
    r = {"one": RAMP["room_neon_cyan"], "two": RAMP["room_neon_pink"], "three": ["#7a4a1e", "#e09a2a", "#ffd050", "#fff0a8", "#fffdf0"]}[name]
    hop = frame % 2
    ink = {"k": r[1], "l": r[4], "m": r[2], "e": r[0], "y": AMBER[2], "f": r[1]}
    return f.raw([f.rays(8, 11 - hop, 6.6, frame * 2, r[2]), f.grid(NOTE_BIRD, ink, 2, 8 - hop, line=False)])


# The Salt Cellar -------------------------------------------------------------------------------------

SIDES = {"salt": (SALT, BLUE), "lime": (LIME, RAMP["green"])}


def split_counter() -> np.ndarray:
    """One counter, two halves, two bells, two books, and a groove where the saw stopped."""
    f = Room(5, 2)
    layers = [f.bench(1, 13, 39, 6, "room_cream", "white"), f.bench(40, 13, 39, 6, "room_lime", "room_mint"), f.paint((39, 11, 2, 21, WOOD[0]))]
    for x, r in ((6, SALT), (62, LIME)):
        layers.append(f.paper(x, 14, 12, 4, 1))
        layers.append(f.paint((x, 13, 12, 1, (BLUE if r is SALT else RAMP["green"])[2])))
    for x in (24, 51):
        layers.append(f.paint((x, 13, 5, 3, BRASS[2]), (x, 13, 2, 2, BRASS[4]), (x + 2, 12, 1, 1, BRASS[3]), (x - 1, 16, 7, 1, BRASS[1])))
    layers.append(f.paint((32, 10, 4, 6, "#dfeef0"), (32, 10, 1, 6, "#ffffff"), (32, 9, 4, 1, STEEL[1]), (33, 12, 2, 4, "#ffffff")))
    limes = pixel.new(f.w, f.h)
    for x, y in ((43, 13), (46, 13), (44, 11)):
        pixel.rect(limes, x, y, 3, 3, LEAF[2])
        pixel.rect(limes, x, y, 2, 1, LIME[3])
    layers.append(f.layer(limes))
    return f.end(layers)


def inn_bed(side: str) -> np.ndarray:
    """White sheets with a blue stripe, or green ones with a yellow stripe. Made to be compared."""
    f = Room(1, 2)
    main, extra = (WHITE, BLUE) if side == "salt" else (LIME, YELLOW)
    quilt = pixel.new(f.w, f.h)
    pixel.rect(quilt, 2, 12, 12, 16, main[2])
    pixel.rect(quilt, 2, 12, 1, 16, main[3])
    pixel.rect(quilt, 13, 12, 1, 16, main[1])
    for y in range(15, 28, 5):
        pixel.rect(quilt, 2, y, 12, 2, extra[2])
        pixel.rect(quilt, 2, y, 11, 1, extra[3])
    pixel.rect(quilt, 2, 11, 12, 2, "#ffffff")
    head = BRASS if side == "salt" else IRON
    return f.end([
        f.paint((1, 1, 14, 1, head[3]), (1, 1, 1, 8, head[3]), (14, 1, 1, 8, head[1]), *[(x, 2, 1, 5, head[2]) for x in (4, 7, 10)]),
        f.paint((2, 6, 12, 22, CREAM[2])), f.paint((3, 6, 10, 5, "#ffffff"), (3, 10, 10, 1, CREAM[1]), (11, 7, 2, 3, CREAM[2])), f.layer(quilt),
        f.paint((1, 28, 14, 1, head[3]), (1, 29, 1, 3, head[2]), (14, 29, 1, 3, head[1])),
    ])


def key_rack(side: str) -> np.ndarray:
    f = Room(2, 2)
    r, extra = SIDES[side]
    keys = pixel.new(f.w, f.h)
    for row in range(2):
        for k in range(4):
            x, y = 5 + k * 6, 10 + row * 7
            if (k, row) != ((2, 1) if side == "salt" else (1, 0)):
                pixel.rect(keys, x, y, 2, 2, BRASS[3])
                pixel.rect(keys, x, y + 2, 1, 3, BRASS[2])
            pixel.rect(keys, x + 2, y + 1, 2, 3, extra[2])
    return f.end([f.paint((2, 7, 28, 17, WOOD[2]), (2, 7, 28, 1, WOOD[4]), (3, 8, 26, 1, r[2]), (2, 23, 28, 1, WOOD[1]), (3, 15, 26, 1, WOOD[1])), f.layer(keys, line=False)])


def inn_clock(side: str, frame: int) -> np.ndarray:
    """The two clocks have not agreed for years. One says ten past eleven, the other five to eleven."""
    f = Room(1, 2)
    r, extra = SIDES[side]
    swing = (-2, 0, 2, 0)[frame] * (1 if side == "salt" else -1)
    face = f.oval(8, 11.5, 5, 5)
    hands = [(8, 11, WOOD[0]), (8, 10, WOOD[0]), (8, 9, WOOD[0])] + ([(9, 12, WOOD[0]), (10, 12, WOOD[0])] if side == "salt" else [(7, 10, WOOD[0]), (6, 9, WOOD[0])])
    return f.end([
        f.paint((6, 16, 5, 9, extra[1]), (6, 16, 1, 9, extra[2]), (7, 17, 3, 7, WOOD[0])),
        f.paint((8, 17, 1, 3, BRASS[1]), (8 + swing // 2, 20, 1, 3, BRASS[3]), line=False),
        f.fill((f.oval(8, 11.5, 6.6, 6.6), extra[2]), (f.oval(7.4, 10.8, 6, 6), extra[3]), (face, "#fffaf0")), f.dots(hands),
        f.dots([(8, 7, BRASS[1]), (12, 11, BRASS[1]), (8, 15, BRASS[1]), (4, 11, BRASS[1])]),
    ])


def portrait(side: str) -> np.ndarray:
    """Each brother has hung a picture of himself, a little larger than the other's."""
    f = Room(1, 2)
    r, extra = SIDES[side]
    coat, hat = (BLUE, SALT) if side == "salt" else (RAMP["green"], LIME)
    man = "bbbbbbbbbb\nbbbhhhhbbb\nbbhhhhhhbb\nbbsssssSbb\nbbsesesSbb\nbbsssssSbb\nbbbmmmmbbb\nbccccccccb\nccccwwcccc"
    if side == "lime":
        man = man.replace("m", "s")
    return f.end([f.paint((2, 6, 12, 15, BRASS[2]), (2, 6, 12, 1, BRASS[4]), (2, 20, 12, 1, BRASS[1]), (13, 6, 1, 15, BRASS[1]), (3, 7, 10, 13, extra[1])),
                  f.grid(man, {"b": extra[1], "h": hat[3], "s": RAMP["skin_tan"][3], "S": RAMP["skin_tan"][2], "e": WOOD[0], "m": RAMP["hair_white"][2], "c": coat[3], "w": "#ffffff"}, 3, 10, line=False)])


def dividing_line(variant: int) -> np.ndarray:
    """The line in the middle of the floor: painted white, and again beside it in green, a little farther over."""
    f = Room(1, 1)
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 7, 0, 2, 16, "#fffaf0")
    pixel.rect(img, 9, 0, 1, 16, LIME[1])
    for y, side in (((3, -1), (11, 1)), ((6, 1), (14, -1)), ((1, 1), (9, -1)))[variant]:
        pixel.rect(img, 6 if side < 0 else 9, y, 1, 3, "#fffaf0" if side < 0 else LIME[2])
    pixel.rect(img, 7, (7, 2, 12)[variant], 1, 2, CREAM[2])
    return img


def house_rules() -> np.ndarray:
    """One slate, two hands, and nearly every line crossed out by the other hand."""
    f = Room(3, 2)
    white, green = "#f4f0e4", LIME[2]
    img = pixel.new(f.w, f.h)
    for k, y in enumerate((9, 13, 17, 21)):
        pixel.rect(img, 6, y, (14, 11, 15, 9)[k], 1, white)
        pixel.rect(img, 6, y + 1, (9, 13, 6, 12)[k], 1, blend(white, "#3a4658", 0.45))
        pixel.rect(img, 27, y, (12, 14, 10, 13)[k], 1, green)
        pixel.rect(img, 27, y + 1, (13, 7, 14, 8)[k], 1, blend(green, "#3a4658", 0.45))
    for x0, y, n, color in ((5, 13, 14, green), (5, 21, 11, green), (26, 9, 15, white), (26, 17, 14, white)):
        for i in range(n):
            pixel.put(img, x0 + i, y + (1 if i % 4 < 2 else 0), color)
    return f.end([f.paint((2, 6, 44, 20, WOOD[2]), (2, 6, 44, 1, WOOD[4]), (2, 25, 44, 1, WOOD[1]), (4, 8, 40, 16, "#2c3a48")), f.paint((23, 8, 1, 16, white), line=False), f.layer(img, line=False),
                  f.paint((9, 25, 4, 1, "#ffffff"), (31, 25, 4, 1, green), line=False)])


def inn_table(side: str) -> np.ndarray:
    """A breakfast table with a cloth in the right color, whichever that is."""
    f = Room(2, 2)
    r, extra = SIDES[side]
    cloth, img = f.box(1, 12, 30, 15), pixel.new(f.w, f.h)
    pixel.paint(img, cloth, r[2])
    pixel.paint(img, cloth & (f.yy < 21), r[3])
    pixel.paint(img, cloth & (f.yy == 21), r[1])
    pixel.paint(img, cloth & (f.yy > 21) & (f.xx % 6 == 4), r[1])
    pixel.paint(img, cloth & ((f.yy == 25) | (f.yy == 13)), extra[2])
    layers = [f.paint((3, 25, 3, 7, WOOD[2]), (26, 25, 3, 7, WOOD[1])), f.layer(img)]
    plate = lambda x: f.fill((f.oval(x, 17, 4, 2.2), "#ffffff"), (f.oval(x, 17, 2.4, 1.2), CREAM[2]))
    if side == "salt":
        middle = [f.paint((14, 11, 4, 6, "#dfeef0"), (14, 11, 1, 6, "#ffffff"), (14, 10, 4, 1, STEEL[1]))]
    else:
        middle = [f.fill((f.oval(16, 15, 3.4, 3), LEAF[2]), (f.oval(15, 14, 1.8, 1.2), LIME[3]))]
    return f.end(layers + [plate(7), plate(25)] + middle)


def dresser(side: str) -> np.ndarray:
    """Drawers, a jug and a basin."""
    f = Room(2, 2)
    r, extra = SIDES[side]
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 1, 13, 30, 18, r[2])
    pixel.rect(img, 1, 13, 30, 4, r[3])
    pixel.rect(img, 1, 17, 30, 1, r[1])
    for y in (19, 25):
        for x in (3, 17):
            pixel.rect(img, x, y, 12, 5, r[1])
            pixel.rect(img, x, y, 11, 4, blend(r[2], r[3], 0.5))
            pixel.rect(img, x + 5, y + 2, 2, 1, BRASS[2])
    jug = f.paint((7, 6, 6, 8, "#ffffff"), (12, 6, 1, 8, CREAM[1]), (7, 9, 6, 2, extra[2]), (13, 8, 2, 1, "#ffffff"), (14, 8, 1, 4, "#ffffff"))
    basin = f.fill((f.oval(23, 14, 6, 2.6), "#ffffff"), (f.oval(23, 13.6, 4.6, 1.6), RAMP["shallow"][3]))
    return f.end([f.layer(img), basin, jug])


# Brill and Daughter ----------------------------------------------------------------------------------

def tag(f: Room, x: int, y: int, wide: int = 5) -> np.ndarray:
    """A price label on a string. Brill writes them large."""
    return f.merge([f.paint((x + wide // 2, y - 2, 1, 2, INK), line=False), f.paint((x, y, wide, 4, "#fffaf0"), (x, y + 3, wide, 1, CREAM[1])), f.paint((x + 1, y + 1, wide - 2, 1, RED[2]), line=False)])


def armory_counter() -> np.ndarray:
    """Whetstone, oil, a helmet that is being argued about, and labels tied to everything."""
    f = Room(5, 2)
    s = STEEL
    helmet = f.fill((f.oval(20, 11, 6.4, 6.4) & (f.yy < 13), s[2]), (f.oval(18, 9, 3, 3), s[3]), (f.box(13, 12, 14, 2), BRASS[2]), (f.box(13, 12, 14, 1), BRASS[4]), (f.box(19, 5, 2, 8), BRASS[2]))
    dagger = f.paint((36, 15, 9, 2, s[2]), (36, 15, 9, 1, s[3]), (45, 14, 1, 4, BRASS[2]), (46, 15, 4, 2, LEATHER[2]))
    return f.end([f.bench(1, 12, 78, 6, "wood", "slate"), helmet, tag(f, 26, 14), dagger, tag(f, 50, 14),
                  f.paint((61, 13, 11, 3, ROCK[1]), (61, 13, 11, 1, ROCK[3])), bottle(f, 73, 17, 8, RAMP["amber"]),
                  f.paint((4, 14, 7, 3, LEATHER[2]), (4, 14, 7, 1, LEATHER[3]))])


def weapon_rack() -> np.ndarray:
    """Cutlass, hook, spear, fangs for a dog. Each has a label, and no label is a lie."""
    f = Room(4, 2)
    s = STEEL
    board = f.paint((1, 6, 62, 19, WOOD[2]), (1, 6, 62, 1, WOOD[4]), (1, 24, 62, 1, WOOD[1]), (1, 12, 62, 1, WOOD[1]), (1, 18, 62, 1, WOOD[1]))
    cutlass = f.merge([f.limb([(6, 21), (11, 15), (18, 11)], [2.6, 3.0, 1.4], "steel"), f.limb([(5, 23), (7, 20)], [2.2, 2.2], "leather"), f.paint((5, 18, 5, 2, BRASS[2]), (5, 18, 5, 1, BRASS[4]))])
    hook = f.merge([f.limb([(27, 22), (27, 13), (30, 9), (33, 12), (32, 15)], [2, 2, 2.2, 2.2, 1.2], "steel"), f.paint((25, 20, 5, 3, LEATHER[2]), (25, 20, 5, 1, LEATHER[3]))])
    spear = f.merge([f.paint((41, 11, 2, 13, WOOD[3]), (42, 11, 1, 13, WOOD[1])), f.fill((f.shape([(42, 4), (45, 10), (42, 13), (39, 10)]), s[2]), (f.shape([(42, 4), (42, 13), (39, 10)]), s[3]))])
    fangs = f.merge([f.limb([(51, 12), (55, 15), (59, 12)], [2, 2, 2], "leather"), f.paint((52, 14, 1, 5, s[3]), (54, 16, 1, 5, s[3]), (56, 16, 1, 5, s[3]), (58, 14, 1, 5, s[3]))])
    return f.end([board, cutlass, hook, spear, fangs, tag(f, 15, 18), tag(f, 33, 19), tag(f, 45, 18), tag(f, 58, 20, 4)])


def shield_wall() -> np.ndarray:
    """Three round shields and a brass sun guard."""
    f = Room(3, 2)
    layers = []
    for cx, cy, r, outer, inner in ((9, 13, 7, TEAL, BRASS), (24, 14, 8, BRASS, RED), (39, 13, 7, RED, STEEL)):
        layers.append(f.fill((f.oval(cx, cy, r, r), outer[2]), (f.oval(cx - 1.4, cy - 1.6, r - 2.4, r - 2.4), outer[3]), (f.oval(cx, cy, r - 2.2, r - 2.2), outer[2]), (f.oval(cx, cy, 2.6, 2.6), inner[2]), (f.oval(cx - 0.6, cy - 0.6, 1.2, 1.2), inner[-1])))
        layers.append(tag(f, cx - 2, cy + r))
    return f.end(layers)


def armor_stand(kind: str) -> np.ndarray:
    """A wooden bust with riveted mail or a quilted vest."""
    f = Room(1, 2)
    r = IRON if kind == "mail" else RAMP["canvas"]
    body = f.shape([(3, 11), (13, 11), (14, 15), (12, 17), (12, 24), (4, 24), (4, 17), (2, 15)])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, body, r[2])
    pixel.paint(img, body & (f.xx < 6), r[3])
    pixel.paint(img, body & (f.xx > 10), r[1])
    if kind == "mail":
        pixel.paint(img, body & ((f.xx + f.yy) % 3 == 0), r[1])
        pixel.paint(img, body & (f.yy == 19), BRASS[2])
        pixel.paint(img, body & ((f.yy == 12) & (f.xx % 3 == 0)), BRASS[3])
    else:
        pixel.paint(img, body & (((f.xx + f.yy) % 5 == 0) | ((f.xx - f.yy) % 5 == 0)), r[1])
        pixel.paint(img, body & (f.xx == 8), LEATHER[1])
    return f.end([f.paint((7, 23, 2, 6, WOOD[2]), (3, 28, 10, 3, WOOD[1]), (3, 28, 10, 1, WOOD[3])), f.fill((f.oval(8, 7, 3, 3.4), WOOD[3]), (f.oval(9, 8, 2, 2.6), WOOD[2])), f.layer(img), tag(f, 9, 25)], (9, 30, 7, 1.6))


def price_board() -> np.ndarray:
    """Brill's slate. The honest word for each thing stands larger than its price."""
    f = Room(3, 2)
    img = pixel.new(f.w, f.h)
    for word, y, price, color in (("GOOD", 8, "250", LIME[2]), ("DEAR", 14, "480", RED[3]), ("OK", 20, "30", YELLOW[2])):
        pixel.over(img, f.words(word, 6, y, color))
        pixel.rect(img, 23, y + 1, 5, 1, "#d9dcd6")
        pixel.rect(img, 23, y + 3, 3, 1, "#9aa3ae")
        pixel.over(img, f.words(price, 30 if len(price) == 3 else 34, y, "#fffaf0"))
    legs = f.paint((6, 26, 3, 6, WOOD[2]), (39, 26, 3, 6, WOOD[1]))
    return f.end([legs, f.paint((2, 5, 44, 23, WOOD[2]), (2, 5, 44, 1, WOOD[4]), (2, 27, 44, 1, WOOD[1]), (4, 7, 40, 19, "#2c3a48")), f.layer(img, line=False)])


def dog_shape(f: Room, dx: int, dy: int, r: list[str], bust: bool = False) -> np.ndarray:
    """A stout dog from the side, looking left, without legs when it is a dress form."""
    p = lambda pts: f.shape([(x + dx, y + dy) for x, y in pts])
    body = p([(9, 9), (24, 9), (27, 12), (27, 17), (23, 20), (12, 20), (8, 16)])
    head = p([(1, 6), (4, 2), (10, 2), (12, 6), (11, 11), (7, 12), (6, 10), (1, 10)])
    ear, tail = p([(8, 1), (12, 3), (12, 8), (9, 7)]), p([(26, 11), (30, 6), (31, 7), (28, 14)])
    whole = body | head | (tail if not bust else tail & False)
    return f.merge([f.fill((whole, r[2]), (whole & ~pixel.shift(whole, 0, 2), r[3]), (whole & ~pixel.shift(whole, 0, -3), r[1])), f.fill((ear, r[1]))])


def dog_form() -> np.ndarray:
    """A dress form in the shape of a dog. Nettie pinned a harness on it, and gave it button eyes."""
    f = Room(2, 2)
    red = RED
    stand = f.paint((16, 20, 2, 9, WOOD[2]), (9, 28, 16, 3, WOOD[1]), (9, 28, 16, 1, WOOD[3]))
    straps = f.merge([f.fill((f.shape([(13, 9), (16, 9), (16, 21), (13, 21)]), red[2]), (f.shape([(13, 9), (14, 9), (14, 21), (13, 21)]), red[3])),
                      f.fill((f.shape([(10, 13), (24, 13), (24, 16), (10, 16)]), red[2]), (f.box(10, 13, 14, 1), red[3])), f.paint((13, 13, 4, 4, BRASS[2]), (13, 13, 3, 1, BRASS[4]))])
    pins = f.dots([(20, 11, STEEL[3]), (22, 18, STEEL[3]), (11, 11, STEEL[3])])
    return f.end([stand, dog_shape(f, 0, 1, CANVAS, bust=True), straps, f.paint((5, 6, 2, 2, WOOD[0]), (5, 6, 1, 1, "#ffffff"), line=False), f.paint((1, 8, 2, 2, WOOD[0]), line=False), pins], (17, 30, 11, 1.6))


def harness_rack() -> np.ndarray:
    """Harnesses in four sizes: small, medium, large, Sophie."""
    f = Room(4, 2)
    layers = [f.paint((1, 6, 62, 2, WOOD[3]), (1, 7, 62, 1, WOOD[1]))]
    for x, w, r in ((4, 8, TEAL), (16, 10, YELLOW), (30, 12, BLUE), (45, 16, RED)):
        low = 13 + w * 5 // 8
        ring = f.oval(x + w / 2, 8 + (low - 8) / 2 + 1, w / 2, (low - 8) / 2 + 1)
        hole = f.oval(x + w / 2, 8 + (low - 8) / 2 + 1, w / 2 - 2.4, (low - 8) / 2 - 1.4)
        layers.append(f.fill((ring & ~hole, r[2]), (ring & ~hole & (f.xx < x + w / 2 - 1), r[3])))
        layers.append(f.paint((x + w // 2 - 1, 8, 3, low - 7, r[1]), (x + w // 2 - 1, low - 3, 3, 3, BRASS[2]), (x + w // 2 - 1, low - 3, 2, 1, BRASS[4])))
    return f.end(layers)


def sewing_table() -> np.ndarray:
    """Nettie's bench: half a harness, a tape measure, and a drawing of Sophie with every number on it."""
    f = Room(3, 2)
    dog = ".kk......\nkkkk....k\nkkkkkkkkk\n.kkkkkkk.\n..kkkkkk.\n..k.k.kk."
    return f.end([
        f.bench(1, 13, 46, 7), f.paper(4, 10, 15, 9), f.grid(dog, {"k": RAMP["redbrown"][2]}, 6, 12, line=False), f.paint((5, 11, 12, 1, RED[2]), (17, 12, 1, 6, RED[2]), line=False),
        f.paint((23, 15, 13, 3, RED[2]), (23, 15, 13, 1, RED[3]), (27, 14, 3, 5, BRASS[2]), (27, 14, 2, 1, BRASS[4])),
        f.limb([(37, 18), (41, 15), (45, 18), (46, 24)], [1.8] * 4, "brass"),
        f.fill((f.oval(41, 13, 3, 2.6), PINK[2]), (f.oval(40, 12, 1.4, 1), PINK[3])), f.paint((41, 9, 1, 3, STEEL[3]), (39, 9, 1, 3, STEEL[3]), line=False),
    ])


def dog_drawings() -> np.ndarray:
    """Every dog that ever came through the door, from the front. The owners are not in the pictures."""
    f = Room(3, 2)
    face = "e...e\neffFe\n.kfk.\n.fnf.\n..F.."
    layers = []
    for x, y, r in ((3, 7, RAMP["brindle"]), (14, 9, WHITE), (25, 6, RAMP["redbrown"]), (36, 9, RAMP["hair_black"]), (8, 18, RAMP["hair_honey"]), (31, 18, RAMP["hair_brown"])):
        layers += [f.paper(x, y, 9, 8), f.grid(face, {"e": r[1], "f": r[2], "F": r[3], "k": WOOD[0], "n": WOOD[0]}, x + 2, y + 1, line=False), f.dots([(x + 4, y, RED[2])])]
    return f.end(layers)


def forge(frame: int) -> np.ndarray:
    """A small brick forge with its hood, and an anvil's worth of heat."""
    f = Room(2, 2)
    img = pixel.new(f.w, f.h)
    r = RAMP["roof"]
    pixel.rect(img, 1, 14, 30, 17, r[1])
    for y in range(14, 31, 4):
        pixel.rect(img, 1, y + 3, 30, 1, r[0])
        for x in range(1 + y // 4 % 2 * 4, 31, 8):
            pixel.rect(img, x, y, 1, 3, r[0])
            pixel.rect(img, x + 1, y, 5, 1, r[2])
    pixel.rect(img, 1, 13, 30, 2, ROCK[2])
    pixel.rect(img, 1, 13, 30, 1, ROCK[4])
    pixel.rect(img, 6, 18, 20, 9, "#3a1722")
    heat = pixel.new(f.w, f.h)
    a = AMBER
    pixel.rect(heat, 7, 24, 18, 3, a[1])
    for k in range(9):
        t = (2, 4, 3, 5, 4, 5, 3, 4, 2)[(k + frame * 2) % 9]
        pixel.rect(heat, 7 + k * 2, 26 - t, 2, t, a[2])
        pixel.rect(heat, 7 + k * 2, 26 - max(1, t - 2), 2, max(1, t - 2), a[3])
        if t > 4:
            pixel.rect(heat, 7 + k * 2, 25, 2, 1, a[4])
    hood = f.cloth([(10, 1), (22, 1), (29, 11), (3, 11)], "iron", folds=[((16, 2), (16, 10))])
    return f.end([f.layer(img), f.layer(heat, line=False), hood, f.paint((3, 11, 26, 2, BRASS[2]), (3, 11, 26, 1, BRASS[4]))])


def anvil() -> np.ndarray:
    f = Room(1, 1)
    return f.end([f.paint((3, 9, 10, 6, WOOD[2]), (3, 9, 10, 1, WOOD[4]), (3, 13, 10, 1, IRON[1])), f.paint((2, 3, 12, 3, IRON[3]), (0, 3, 3, 1, IRON[3]), (2, 5, 12, 1, IRON[1]), (5, 6, 6, 3, IRON[2]), (2, 3, 12, 1, STEEL[3])), f.paint((9, 1, 5, 2, STEEL[1]), (9, 1, 5, 1, STEEL[2]))], (9, 14.6, 7, 1.4))


def dog_scale() -> np.ndarray:
    """A platform with a ruler and four painted paws: stand here. Nettie has asked Sophie twice."""
    f = Room(2, 2)
    ruler = f.paint((25, 1, 5, 26, WOOD[3]), (25, 1, 1, 26, WOOD[4]), *[(27, y, 3 if y % 6 == 2 else 2, 1, WOOD[0]) for y in range(5, 26, 3)], (20, 7, 6, 2, RED[2]), (20, 7, 6, 1, RED[3]))
    paw = "p.p\n.p.\nppp"
    return f.end([f.paint((1, 18, 28, 9, CANVAS[2]), (1, 18, 28, 1, CANVAS[3]), (1, 27, 28, 3, WOOD[2]), (1, 29, 28, 1, WOOD[1])), *[f.grid(paw, {"p": LEATHER[1]}, x, y, line=False) for x, y in ((4, 20), (4, 23), (16, 20), (16, 23))], ruler])


def ingots() -> np.ndarray:
    f = Room(1, 1)
    bar = lambda x, y, r: f.paint((x, y, 7, 3, r[2]), (x, y, 7, 1, r[3]), (x, y + 2, 7, 1, r[1]))
    return f.end([bar(1, 12, IRON), bar(8, 12, IRON), bar(4, 8, BRASS), bar(1, 8, IRON), bar(5, 4, BRASS)], (9, 14.8, 7, 1.2))


# Odalys's Ribbons ------------------------------------------------------------------------------------

DYES = {"raspberry": (GLOW[1], GLOW[2], GLOW[3]), "cyan": ("#1f8fae", "#4fd6e2", "#b8fbf4"), "gold": ("#c8922a", "#f3c13a", "#ffe07a"), "violet": ("#6a55a8", "#9d8bdc", "#d8ceff")}


def dye_vat(color: str, frame: int) -> np.ndarray:
    """A copper vat with a paddle in it. The dye runs over the rim, and it shows how often."""
    f = Room(2, 2)
    dark, mid, light = DYES[color]
    vat = f.drum(16, 14, 14, 6, 12, "roof", mid, (4, 11), "brass")
    drops = f.paint((7, 19, 2, 6, mid), (7, 19, 1, 6, light), (21, 19, 2, 4, mid), (13, 20, 1, 8, mid), line=False)
    paddle = f.limb([(25, 0), (20, 13)], [2.4, 2.4], "wood")
    ripple = pixel.new(f.w, f.h)
    pixel.rect(ripple, 17, 14, 6, 2, mid)
    for x, y, n in (((9, 14, 5), (17, 17, 4)), ((11, 15, 5), (18, 16, 5)), ((13, 16, 5), (16, 14, 4)), ((10, 16, 4), (15, 15, 5)))[frame]:
        pixel.rect(ripple, x, y, n, 1, light)
    pixel.rect(ripple, 6, 12, 5, 1, dark)
    x, y = ((9, 12), (12, 16), (22, 16), (15, 11))[frame]
    pixel.rect(ripple, x, y, 2, 2, light)
    pixel.put(ripple, x + 1, y + 1, dark)
    return f.end([vat, drops, paddle, f.layer(ripple, line=False)], (18, 30, 14, 1.8))


def ribbon_rack(seed: int) -> np.ndarray:
    """Spools in rows, one color next to its neighbor, the ends hanging out."""
    f = Room(4, 2)
    back = f.paint((1, 5, 62, 24, WOOD[1]), (1, 5, 62, 1, WOOD[4]), (1, 5, 1, 24, WOOD[3]), (62, 5, 1, 24, WOOD[1]))
    img = pixel.new(f.w, f.h)
    for row, y in enumerate((7, 15, 22)):
        pixel.rect(img, 2, y + 6, 60, 1, WOOD[3])
        for k in range(10):
            r = RIBBONS[(k + row * 4 + seed) % len(RIBBONS)]
            x = 3 + k * 6
            pixel.rect(img, x, y, 5, 6, r[2])
            pixel.rect(img, x, y, 1, 6, r[3])
            pixel.rect(img, x + 4, y, 1, 6, r[1])
            pixel.rect(img, x + 1, y + 2, 3, 1, r[1])
            pixel.rect(img, x + 1, y, 3, 1, r[3])
            if (k * 5 + row * 3 + seed) % 7 < 2:
                pixel.rect(img, x + 3, y + 5, 1, 4, r[2])
    return f.end([back, f.layer(img, line=False)])


def ribbon_line(seed: int, columns: int = 4) -> np.ndarray:
    """Freshly dyed ribbons over a line, still dripping."""
    f = Room(columns, 2)
    n = (f.w - 4) // 6
    img = pixel.new(f.w, f.h)
    order = (0, 4, 8, 2, 6, 10, 5, 1, 9, 3)
    for k in range(n):
        r = RIBBONS[order[(k + seed) % 10]]
        x, long = 4 + k * 6, (15, 11, 17, 13, 18, 12, 16, 10, 14, 17)[(k + seed * 3) % 10]
        for y in range(7, 7 + long):
            wave = 1 if (y + k * 2) % 6 < 3 else 0
            pixel.rect(img, x + wave, y, 3, 1, r[2])
            pixel.put(img, x + wave, y, r[3])
            pixel.put(img, x + wave + 2, y, r[1])
        pixel.put(img, x + 1, 8 + long + 1, r[2])
    pegs = f.paint(*[(4 + k * 6, 5, 2, 3, CREAM[3]) for k in range(n)], line=False)
    return f.end([f.paint((0, 6, f.w, 1, CANVAS[1])), f.layer(img), pegs])


def ribbon_curtain() -> np.ndarray:
    """A curtain of ends and leftovers, the door of Tessa's room. It has never once hung still."""
    f = Room(1, 3)
    layers = []
    for k, r in enumerate((PINK, YELLOW, TEAL, GLOW, RAMP["violet"], LIME, RED)):
        x, low = 1 + k * 2, (45, 47, 44, 46, 47, 43, 46)[k]
        img = pixel.new(f.w, f.h)
        for y in range(6, low):
            wave = 1 if (y + k * 3) % 11 < 4 else 0
            pixel.rect(img, x + wave, y, 2, 1, r[2] if (y + k) % 7 else r[1])
            pixel.put(img, x + wave, y, r[3])
        layers.append(f.layer(img))
    return f.end(layers + [f.paint((0, 4, 16, 2, BRASS[2]), (0, 4, 16, 1, BRASS[4]))])


SCISSORS = """
.RR......ss
r..rs..sSs.
.rr.sSs....
.RR.sSs....
r..rs..sSs.
.rr......ss
"""


def ribbon_counter() -> np.ndarray:
    """A brass measure is let into the edge of this counter. Scissors, pins, a wish book."""
    f = Room(4, 2)
    front = pixel.new(f.w, f.h)
    for k in range(10):
        r = RIBBONS[(k * 5) % len(RIBBONS)]
        pixel.rect(front, 4 + k * 6, 22, 3, 6, r[2])
        pixel.rect(front, 4 + k * 6, 22, 1, 6, r[3])
    scissors = f.grid(SCISSORS, {"r": RED[2], "R": RED[3], "s": STEEL[2], "S": STEEL[3]}, 36, 12)
    measure = f.paint((2, 18, 60, 1, BRASS[3]), *[(x, 18, 1, 1, BRASS[0]) for x in range(4, 62, 4)], line=False)
    return f.end([f.bench(1, 12, 62, 6, "room_cream", "paint_teal"), f.layer(front, line=False), measure, scissors,
                  f.paper(50, 13, 10, 4, 1), f.fill((f.oval(29, 14.5, 3, 2.2), PINK[2]), (f.oval(28, 13.6, 1.4, 1), PINK[3])), f.dots([(28, 11, STEEL[3]), (30, 11, STEEL[3]), (31, 12, STEEL[3])])])


def ribbon_pile(state: str) -> np.ndarray:
    """The ribbon Odalys folds. `same` is one pink ribbon, squared off again and again into a tower
    far too neat for this shop. `mixed` is a morning's work."""
    f = Room(1, 2)
    layers = []
    if state == "same":
        for k in range(6):
            y = 13 - k * 2
            layers.append(f.paint((3, y, 10, 2, PINK[2]), (3, y, 10, 1, PINK[3]), (12, y, 1, 2, PINK[1])))
        layers.append(f.paint((7, 2, 2, 2, PINK[3])))
    else:
        for k, (x, y, w) in enumerate(((2, 13, 9), (4, 11, 10), (2, 9, 8), (5, 7, 8))):
            r = RIBBONS[(k * 5 + 2) % len(RIBBONS)]
            layers.append(f.paint((x, y, w, 2, r[2]), (x, y, w, 1, r[3]), (x + w - 1, y, 1, 2, r[1])))
        layers.append(f.limb([(11, 8), (14, 11), (12, 15)], [1.6, 1.6, 1.4], "room_raspberry"))
    return f.end(layers)


def family_table() -> np.ndarray:
    """Three chairs. Two plates have been washed and put away. The third is under a brass cover, still warm."""
    f = Room(3, 2)
    chair = lambda x, r: f.merge([f.paint((x, 3, 9, 9, WOOD[2]), (x, 3, 9, 1, WOOD[4]), (x + 2, 5, 5, 5, r[2]), (x + 2, 5, 5, 1, r[3]))])
    cloth = f.paint((14, 11, 20, 11, CREAM[3]), (14, 21, 20, 3, CREAM[2]), (14, 12, 20, 1, PINK[2]), (14, 23, 20, 1, PINK[2]), line=False)
    cover = f.fill((f.oval(24, 17, 7, 2.4), "#ffffff"), (f.oval(24, 15.5, 5.6, 5) & (f.yy < 17), BRASS[2]), (f.oval(22.4, 13.6, 2.4, 2), BRASS[4]), (f.oval(24, 15.5, 5.6, 5) & (f.yy < 17) & (f.xx > 27), BRASS[1]), (f.box(23, 9, 2, 2), BRASS[3]))
    fork = f.paint((33, 14, 1, 5, STEEL[2]), (15, 14, 1, 5, STEEL[2]), line=False)
    flower = f.merge([f.paint((39, 14, 4, 5, TEAL[2]), (39, 14, 1, 5, TEAL[3])), f.paint((40, 9, 1, 5, LEAF[2]), (38, 7, 5, 3, GLOW[2]), (39, 6, 3, 1, GLOW[3]), (40, 8, 1, 1, YELLOW[3]))])
    return f.end([chair(4, TEAL), chair(20, PINK), chair(35, BLUE), f.bench(1, 11, 46, 10), cloth, cover, fork, flower, f.paint((5, 14, 5, 4, "#ffffff"), (10, 15, 1, 2, "#ffffff"), (5, 14, 5, 1, RAMP["rust"][2]))])


def tessa_bed() -> np.ndarray:
    """Made in a hurry. One wing-heeled boot has not come out from under it."""
    f = Room(1, 2)
    quilt = pixel.new(f.w, f.h)
    pixel.rect(quilt, 2, 12, 12, 16, PINK[2])
    for x, y in ((4, 15), (10, 14), (7, 20), (12, 21), (4, 25), (10, 26)):
        pixel.rect(quilt, x - 1, y, 3, 1, YELLOW[3])
        pixel.rect(quilt, x, y - 1, 1, 3, YELLOW[3])
    pixel.rect(quilt, 2, 12, 12, 1, PINK[3])
    fold = f.shape([(2, 11), (14, 11), (14, 14), (8, 17), (2, 13)])
    return f.end([
        f.paint((1, 1, 14, 6, WOOD[2]), (1, 1, 14, 1, WOOD[4]), (7, 3, 2, 2, YELLOW[2])), f.paint((2, 6, 12, 22, CREAM[2])),
        f.paint((3, 6, 10, 5, "#ffffff"), (3, 10, 10, 1, CREAM[1])), f.layer(quilt), f.fill((fold, TEAL[2]), (fold & ~pixel.shift(fold, 0, 1), TEAL[3])),
        f.paint((1, 27, 14, 4, WOOD[2]), (1, 27, 14, 1, WOOD[4]), (1, 30, 14, 1, WOOD[1])), f.paint((10, 28, 4, 4, LEATHER[2]), (10, 28, 2, 1, LEATHER[3]), (13, 26, 2, 3, "#ffffff")),
    ])


def roof_map() -> np.ndarray:
    """Tessa's map of the city, drawn from above. Streets are missing. Awnings are not."""
    f = Room(2, 2)
    img = pixel.new(f.w, f.h)
    for x, y, w, h, color in ((4, 9, 6, 4, CORAL[2]), (12, 8, 7, 4, MINT[2]), (21, 9, 6, 5, SALT[1]), (5, 15, 5, 5, MINT[2]), (13, 15, 5, 5, CORAL[2]), (21, 17, 6, 4, CORAL[2])):
        pixel.rect(img, x, y, w, h, color)
    route = [(5, 11), (9, 13), (13, 10), (18, 13), (16, 17), (22, 19), (25, 12), (28, 9)]
    for a, b in zip(route, route[1:]):
        pixel.paint(img, f.stroke(a, b), RED[2])
    for x, y in route[1:-1]:
        pixel.put(img, x, y, RED[3])
    return f.end([f.paint((2, 6, 28, 18, "#fff8e4"), (2, 23, 28, 1, "#e9d9b4"), (29, 6, 1, 18, "#e9d9b4")), f.layer(img, line=False), f.dots([(3, 7, BRASS[2]), (28, 7, BRASS[2]), (27, 8, YELLOW[2]), (28, 8, YELLOW[3]), (28, 9, YELLOW[2])])])


def parcels() -> np.ndarray:
    """Tomorrow's round, in the order of the round."""
    f = Room(2, 1)
    def one(x: int, y: int, w: int, h: int, string: list[str]) -> np.ndarray:
        r = CANVAS
        return f.merge([f.paint((x, y, w, h, r[2]), (x, y, w, 2, r[3]), (x + w - 1, y, 1, h, r[1])), f.paint((x + w // 2, y, 1, h, string[2]), (x, y + h // 2, w, 1, string[2]), line=False)])
    return f.end([one(1, 7, 10, 8, RED), one(12, 9, 9, 6, TEAL), one(22, 6, 8, 9, PINK), one(3, 2, 7, 6, BLUE), one(13, 5, 6, 5, YELLOW)])


def loft_edge(piece: str) -> np.ndarray:
    """The front of the raised floor, with a rail in front of it."""
    f = Room(1, 1)
    w, p = WOOD, RAMP["parquet"]
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 0, 0, 16, 3, p[2])
    pixel.rect(img, 0, 3, 16, 1, p[3])
    pixel.rect(img, 0, 4, 16, 12, w[1])
    for x in range(0, 16, 4):
        pixel.rect(img, x, 5, 3, 10, w[2])
        pixel.rect(img, x, 5, 1, 10, w[3])
    pixel.rect(img, 0, 4, 16, 1, w[0])
    pixel.rect(img, 0, 15, 16, 1, w[0])
    if piece == "ribbons":
        for k, x in enumerate((2, 6, 10, 14)):
            r = RIBBONS[k * 3]
            pixel.rect(img, x - 1, 6, 2, (7, 5, 8, 6)[k], r[2])
            pixel.rect(img, x - 1, 6, 1, (7, 5, 8, 6)[k], r[3])
    return img


def loft_steps() -> np.ndarray:
    """Three wooden steps. The middle one is worn on the left, where Tessa pushes off."""
    f = Room(1, 1)
    img = pixel.new(f.w, f.h)
    for k in range(3):
        y = k * 5
        pixel.rect(img, 0, y, 16, 3, WOOD[3])
        pixel.rect(img, 0, y, 16, 1, WOOD[4])
        pixel.rect(img, 0, y + 3, 16, 2, WOOD[1])
        pixel.rect(img, 0, y + 4, 16, 1, WOOD[0])
    pixel.rect(img, 3, 5, 4, 2, WOOD[4])
    pixel.rect(img, 0, 15, 16, 1, WOOD[0])
    pixel.rect(img, 0, 0, 1, 16, WOOD[0])
    return img


# The Upside-Down -------------------------------------------------------------------------------------

def rib(side: str) -> np.ndarray:
    """A frame of the hull, bolted to its planks. It bends toward the keel overhead."""
    f = Room(1, 2)
    r = HULL
    mask = f.shape({"mid": [(4, 0), (12, 0), (12, 28), (13, 32), (3, 32), (4, 28)], "left": [(8, 0), (16, 0), (12, 14), (11, 32), (2, 32), (3, 14)], "right": [(0, 0), (8, 0), (13, 14), (14, 32), (5, 32), (4, 14)]}[side])
    img = pixel.new(f.w, f.h)
    pixel.paint(img, mask, r[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 2, 0), r[3])
    pixel.paint(img, mask & ~pixel.shift(mask, -2, 0), r[1])
    bolts = f.dots([(8, y, IRON[3]) for y in (6, 15, 24)] + [(8, y + 1, IRON[0]) for y in (6, 15, 24)])
    return f.end([f.layer(img), bolts])


def porthole(night: bool = False) -> np.ndarray:
    """A brass porthole. It was made to look at the sea, and now it looks at gulls."""
    f = Room(1, 2)
    glass = f.oval(8, 14, 4.4, 4.4)
    gull = f.dots([(6, 13, "#ffffff"), (7, 14, "#ffffff"), (8, 13, "#ffffff"), (10, 11, "#ffffff"), (9, 11, "#ffffff")])
    return f.end([f.fill((f.oval(8, 14, 6.8, 6.8), BRASS[1]), (f.oval(7.6, 13.6, 6.2, 6.2), BRASS[2]), (f.oval(6.6, 12.4, 4.8, 4.8), BRASS[3]), (glass, "#8accde"), (glass & (f.yy > 15), "#5fb0c4"), (glass & (f.xx + f.yy < 19), "#c8ecf0")), gull,
                  f.dots([(3, 9, BRASS[4]), (13, 9, BRASS[0]), (3, 18, BRASS[0]), (13, 18, BRASS[0])])])


def hull_table() -> np.ndarray:
    """A table made of a rudder. Everybody eats at the same one."""
    f = Room(7, 2)
    r = DECK
    img = pixel.new(f.w, f.h)
    top = f.shape([(2, 11), (106, 11), (111, 14), (111, 20), (106, 23), (2, 23)])
    pixel.paint(img, pixel.shift(top, 0, 3) & ~top, r[1])
    pixel.paint(img, top, r[3])
    pixel.paint(img, top & ((f.yy == 15) | (f.yy == 19)), blend(r[2], r[1], 0.5))
    pixel.paint(img, top & (f.yy > 19), r[2])
    for x in (14, 78):
        pixel.paint(img, top & f.box(x, 11, 5, 12), IRON[1])
        pixel.paint(img, top & f.box(x, 11, 1, 12), IRON[2])
    bowl = lambda x, y, color: f.merge([f.fill((f.oval(x, y, 4, 2.2), WOOD[4]), (f.oval(x, y - 0.2, 2.8, 1.2), color)), f.paint((x - 3, y + 2, 6, 1, WOOD[2]), line=False)])
    loaf = f.fill((f.oval(56, 16, 6, 3), RAMP["coral_gold"][1]), (f.oval(55, 15, 5, 2), RAMP["coral_gold"][2]), (f.box(53, 14, 1, 2) | f.box(56, 14, 1, 2) | f.box(59, 14, 1, 2), RAMP["coral_gold"][3]))
    lantern = f.paint((67, 9, 5, 9, IRON[1]), (68, 11, 3, 5, "#e9d6a2"), (67, 9, 5, 1, IRON[3]), (69, 7, 1, 2, IRON[2]))
    legs = f.paint((8, 24, 4, 8, r[1]), (8, 24, 1, 8, r[2]), (54, 24, 4, 8, r[1]), (54, 24, 1, 8, r[2]), (98, 24, 4, 8, r[1]), (98, 24, 1, 8, r[2]))
    return f.end([legs, f.layer(img), bowl(9, 15, AMBER[2]), bowl(27, 18, AMBER[2]), bowl(40, 14, AMBER[1]), bowl(89, 15, AMBER[2]), bowl(101, 18, AMBER[2]), loaf, lantern, mug(f, 32, 11, BRASS), mug(f, 80, 14), f.paint((46, 17, 5, 1, STEEL[2]), line=False)])


def hull_bench() -> np.ndarray:
    f = Room(3, 1)
    r = DECK
    return f.end([f.paint((1, 5, 46, 4, r[3]), (1, 8, 46, 2, r[1]), (5, 10, 3, 5, r[1]), (40, 10, 3, 5, r[1]), (12, 6, 20, 1, r[2]), (1, 5, 46, 1, "#ddd6c6"))])


def galley_stove(frame: int) -> np.ndarray:
    """Dogwatch's stove, made of a ship's boiler. The pot is as large as the welcome."""
    f = Room(3, 2)
    i = IRON
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 2, 15, 44, 14, i[1])
    pixel.rect(img, 2, 15, 44, 2, i[3])
    pixel.rect(img, 2, 17, 2, 12, i[2])
    pixel.rect(img, 4, 28, 3, 4, i[1])
    pixel.rect(img, 41, 28, 3, 4, i[1])
    pixel.rect(img, 8, 20, 14, 7, i[0])
    pixel.rect(img, 9, 21, 12, 5, "#5a2028")
    a = AMBER
    for k in range(6):
        t = (2, 4, 3, 5, 3, 4)[(k + frame * 2) % 6]
        pixel.rect(img, 9 + k * 2, 26 - t, 2, t, a[2])
        pixel.rect(img, 9 + k * 2, 26 - max(1, t - 1), 2, max(1, t - 1), a[3])
    pixel.rect(img, 27, 20, 14, 7, i[0])
    pixel.rect(img, 28, 21, 12, 5, YELLOW[2])
    pixel.rect(img, 28, 21, 12, 1, YELLOW[3])
    pixel.rect(img, 32, 23, 4, 1, YELLOW[0])
    pot = f.drum(14, 8, 9, 3, 6, "iron", AMBER[2])
    stew = f.dots([(10 + frame, 8, CREAM[3]), (16, 9, LEAF[3]), (18 - frame, 8, RED[2]), ((12, 15, 18, 9)[frame], 8, AMBER[3])])
    ladle = f.limb([(17, 8), (21, 1)], [1.6, 1.6], "wood")
    pan = f.paint((29, 12, 9, 3, RAMP["roof"][2]), (29, 12, 9, 1, RAMP["roof"][3]), (38, 12, 5, 1, WOOD[2]))
    pipe = f.paint((41, 0, 4, 15, i[2]), (41, 0, 1, 15, i[3]), (44, 0, 1, 15, i[1]), (40, 6, 6, 2, i[3]))
    return f.end([pipe, f.layer(img), pot, stew, ladle, pan])


def hull_bed(ramp: str) -> np.ndarray:
    """A bunk of old planks. The blanket is patched, and one patch is always very bright."""
    f = Room(1, 2)
    r, d = RAMP[ramp], DECK
    quilt = pixel.new(f.w, f.h)
    pixel.rect(quilt, 2, 12, 12, 16, r[2])
    pixel.rect(quilt, 2, 12, 1, 16, r[3])
    pixel.rect(quilt, 13, 12, 1, 16, r[1])
    pixel.rect(quilt, 2, 12, 12, 1, r[3])
    for x, y, w, h, color in ((4, 15, 4, 4, YELLOW[2]), (9, 21, 4, 4, r[1]), (3, 23, 4, 3, r[3])):
        pixel.rect(quilt, x, y, w, h, color)
        for k in range(0, w, 2):
            pixel.put(quilt, x + k, y - 1, CREAM[2])
    return f.end([f.paint((1, 2, 14, 6, d[2]), (1, 2, 14, 1, d[3]), (1, 5, 14, 1, d[1])), f.paint((2, 7, 12, 21, CREAM[2])), f.paint((3, 7, 10, 4, "#fffaf0"), (3, 10, 10, 1, CREAM[1])), f.layer(quilt),
                  f.paint((1, 28, 14, 3, d[2]), (1, 28, 14, 1, d[3]), (1, 30, 14, 1, d[1]))])


def coin_jar() -> np.ndarray:
    """A pickle jar on a stump: pay what you like. A button lies among the coins, and nobody minds."""
    f = Room(1, 2)
    return f.end([f.paint((3, 23, 10, 8, DECK[1]), (3, 23, 10, 2, DECK[3]), (3, 25, 2, 6, DECK[2])),
                  f.paint((4, 12, 8, 11, "#bfe0da"), (4, 12, 2, 11, "#eefaf4"), (5, 18, 6, 5, BRASS[2]), (5, 18, 4, 1, BRASS[4]), (9, 20, 2, 2, RED[2]), (4, 11, 8, 1, STEEL[2]), (4, 10, 8, 1, STEEL[3]))], (9, 30.4, 7, 1.4))


def name_boards() -> np.ndarray:
    """The name boards of ships that ended here. Under each, somebody has written one good thing."""
    f = Room(4, 2)
    layers = []
    for x, y, w, word, back, ink in ((3, 5, 27, "MARLIN", BLUE[2], "#fffaf0"), (34, 7, 26, "ROSA", CORAL[1], YELLOW[3]), (7, 16, 24, "HOPE", YELLOW[2], INK), (35, 18, 24, "GULL", MINT[1], "#fffaf0")):
        layers += [f.paint((x, y, w, 8, back), (x, y, w, 1, blend(back, "#ffffff", 0.35)), (x, y + 7, w, 1, blend(back, "#2e2730", 0.4))), f.words(word, x + (w - len(word) * 4) // 2 + 1, y + 1 + 1, ink)]
        layers.append(f.dots([(x + 1, y + 3, IRON[3]), (x + w - 2, y + 3, IRON[3])]))
    return f.end(layers)


ACCORDION = """
..kkk.....kkk..
.kRRwkkkkkwRRk.
.kRrwlwlwlwrRk.
.kRrwlwlwlwrRk.
.kRrwlwlwlwrRk.
.kRrwlwlwlwrRk.
.krrwkkkkkwrrk.
..kkk.....kkk..
"""


def accordion() -> np.ndarray:
    """An accordion on a crate, for after the washing up."""
    f = Room(1, 1)
    return f.end([f.paint((2, 9, 12, 6, WOOD[2]), (2, 9, 12, 1, WOOD[4]), (2, 12, 12, 1, WOOD[1])), f.grid(ACCORDION, {"k": WOOD[0], "R": RED[3], "r": RED[2], "w": BRASS[3], "l": "#fffaf0"}, 0, 1, line=False)], (9, 14.6, 7, 1.4))


GULL = """
...ww.....
..wwkw....
.oowww....
...wwwww..
...wwggggk
...wwwggkk
....www...
.....o....
....oo....
"""


def gull(frame: int) -> np.ndarray:
    """A gull that lives here too, whatever Dogwatch says. Now and then it blinks."""
    f = Room(1, 1)
    rows = GULL if frame < 3 else GULL.replace("..wwkw....", "..wwww....")
    return f.end([f.grid(rows, {"w": "#fffaf0", "g": STEEL[2], "k": WOOD[0], "o": YELLOW[2]}, 3, 5)], (9, 14.4, 5, 1.2))


def crab_pots() -> np.ndarray:
    """Two wicker pots and a float, one part of it painted very bright."""
    f = Room(2, 2)
    layers = []
    for x, y, w, h in ((3, 6, 17, 11), (1, 17, 19, 13)):
        box = f.box(x, y, w, h)
        layers.append(f.fill((box, DECK[1]), (box & (((f.xx - x) % 4 == 0) | ((f.yy - y) % 4 == 0)), DECK[3]), (box & ((f.yy == y) | (f.yy == y + h - 1)), DECK[2])))
        layers.append(f.fill((f.oval(x + w / 2, y + h / 2, 3, 2.6), HULL[0]), line=False))
    layers.append(f.fill((f.oval(25, 24, 5.4, 6), YELLOW[2]), (f.oval(24, 22, 3, 3), YELLOW[3]), (f.box(19, 24, 13, 2) & f.oval(25, 24, 5.4, 6), RED[2])))
    layers.append(f.limb([(25, 18), (27, 13), (22, 11)], [1.6, 1.6, 1.4], "canvas"))
    return f.end(layers)


def rope_coil() -> np.ndarray:
    f = Room(1, 1)
    ring = lambda y, rx: f.fill((f.oval(8, y, rx, rx * 0.45), CANVAS[1]), (f.oval(8, y - 0.8, rx, rx * 0.45), CANVAS[2]), (f.oval(8, y - 1.2, rx - 1.6, rx * 0.45 - 0.9), CANVAS[3]), (f.oval(8, y - 0.8, rx - 3, rx * 0.45 - 1.4), CANVAS[0]))
    return f.end([ring(11.4, 6.6), ring(9, 6), ring(6.8, 5.4), f.limb([(13, 12), (15, 14)], [1.6, 1.4], "canvas")])


# The Bell Tower --------------------------------------------------------------------------------------

def bell(f: Room, cx: float, top: float, r: float, lean: float = 0.0) -> np.ndarray:
    """A brass bell of radius `r` at its mouth. `lean` swings it."""
    tall = r * 1.9
    points = []
    for t, w in ((0, 0.30), (0.10, 0.52), (0.30, 0.62), (0.62, 0.70), (0.84, 0.86), (1.0, 1.06)):
        points.append((t, w))
    def at(t: float, side: float) -> tuple[float, float]:
        x, y = side * r, t * tall
        c, s = steady.cos(lean), steady.sin(lean)
        return cx + x * c - y * s, top + x * s + y * c
    mask = f.shape([at(t, -w) for t, w in points] + [at(t, w) for t, w in reversed(points)])
    lit = f.shape([at(t, -w * 0.78) for t, w in points] + [at(t, -w * 0.28) for t, w in reversed(points)])
    dark = f.shape([at(t, w * 0.52) for t, w in points] + [at(t, w * 1.2) for t, w in reversed(points)])
    band = f.shape([at(0.66, -1), at(0.66, 1), at(0.74, 1), at(0.74, -1)])
    lip = f.shape([at(0.88, -1.2), at(0.88, 1.2), at(1.02, 1.2), at(1.02, -1.2)])
    gleam = f.shape([at(0.16, -0.40), at(0.16, -0.22), at(0.5, -0.32), at(0.5, -0.5)])
    clapper = f.oval(*at(1.06, 0.0), max(1.2, r * 0.2), max(1.2, r * 0.2))
    return f.merge([f.fill((clapper, IRON[1])), f.fill((mask, BRASS[2]), (mask & lit, BRASS[3]), (mask & dark, BRASS[1]), (mask & band, BRASS[1]), (mask & lip, BRASS[3]), (mask & lip & dark, BRASS[2]), (mask & gleam, BRASS[4]))])


def hanging_bell(state: str, frame: int) -> np.ndarray:
    """One of the great bells, on its beam in the shaft. `ringing` swings."""
    f = Room(3, 4)
    lean = 0.0 if state == "still" else (0.42, 0.0, -0.42, 0.0)[frame]
    beam = f.paint((0, 7, 48, 6, WOOD[2]), (0, 7, 48, 1, WOOD[4]), (0, 12, 48, 1, WOOD[1]), (18, 6, 3, 9, IRON[2]), (27, 6, 3, 9, IRON[2]))
    wheel = f.fill((f.oval(24, 10, 5, 5), IRON[1]), (f.oval(24, 10, 3.4, 3.4), IRON[2]), (f.oval(24, 10, 1.4, 1.4), BRASS[3]))
    rope = f.limb([(36, 12), (36 + round(lean * 5), 63)], [1.6, 1.6], "canvas")
    return f.end([rope, beam, bell(f, 24, 13, 13, lean), wheel])


def cracked_bell() -> np.ndarray:
    """The bell from before these bells. It cracked on a feast day when everybody rang at once, and nobody could melt it."""
    f = Room(2, 2)
    crack = f.fill((f.stroke((20, 26), (18, 21)) | f.stroke((18, 21), (21, 17)) | f.stroke((21, 17), (19, 13)), BRASS[0]), line=False)
    flowers = f.paint((25, 26, 3, 3, GLOW[2]), (26, 26, 1, 1, YELLOW[3]), (28, 28, 3, 3, YELLOW[2]), (24, 29, 4, 2, LEAF[2]))
    return f.end([f.paint((3, 27, 26, 4, WOOD[2]), (3, 27, 26, 1, WOOD[4])), bell(f, 16, 4, 12.4), f.paint((13, 2, 7, 3, IRON[2]), (13, 2, 7, 1, IRON[3])), crack, flowers])


def register() -> np.ndarray:
    """The visitors' book of the tower. Half of the names are the same small hand."""
    f = Room(1, 2)
    return f.end([f.paint((6, 20, 4, 10, WOOD[2]), (3, 29, 10, 2, WOOD[1])), f.paint((1, 13, 14, 8, WOOD[3]), (1, 13, 14, 1, WOOD[4]), (1, 20, 14, 1, WOOD[1])), f.paper(2, 12, 12, 7, 3),
                  f.paint((8, 12, 1, 7, "#e9d9b4"), (12, 8, 1, 6, CREAM[3]), line=False)], (9, 30, 7, 1.4))


def belfry_arch(kind: str) -> np.ndarray:
    """An arch of the belfry, open to the harbor and the sky. A bell hangs in it."""
    f = Room(4, 2)
    r = BRICK
    hole = f.oval(32, 16, 24, 13) & (f.yy < 16) | f.box(8, 16, 48, 9)
    ring = f.oval(32, 16, 28, 16) & (f.yy < 16) | f.box(4, 16, 56, 11)
    view = pixel.new(f.w, f.h)
    pixel.paint(view, hole, "#8accde")
    pixel.paint(view, hole & (f.yy > 10), "#a5dce8")
    pixel.paint(view, hole & (f.yy > 15), "#cfe9e6")
    cloud = {"harbor": (18, 9), "sea": (44, 10), "hills": (22, 8)}[kind]
    pixel.paint(view, hole & (f.oval(cloud[0], cloud[1], 7, 2.4) | f.oval(cloud[0] + 3, cloud[1] - 2, 4, 2.6)), "#fffaf0")
    pixel.paint(view, hole & (f.yy > 19), "#2c7da0")
    pixel.paint(view, hole & (f.yy == 21) & (f.xx % 9 < 4), "#79c3d4")
    pixel.paint(view, hole & (f.yy == 23) & ((f.xx + 4) % 11 < 4), "#79c3d4")
    if kind == "harbor":
        for x, h, color in ((10, 4, SALT[2]), (15, 6, CORAL[2]), (20, 4, MINT[2]), (40, 5, CORAL[2]), (45, 4, SALT[2]), (50, 6, MINT[2])):
            pixel.paint(view, hole & f.box(x, 21 - h, 5, h), color)
            pixel.paint(view, hole & f.box(x, 20 - h, 5, 2), RAMP["roof"][2])
    elif kind == "hills":
        hill = f.yy > 19 - 5 * steady.sin((f.xx - 8) / 48 * math.pi) + (f.xx % 5 == 2)
        pixel.paint(view, hole & hill & (f.yy < 21), LEAF[1])
        pixel.paint(view, hole & hill & (f.yy < 21) & ((f.xx + f.yy) % 4 == 0), LEAF[2])
    else:
        pixel.paint(view, hole & f.shape([(20, 19), (24, 12), (27, 19)]), "#fff6de")
        pixel.paint(view, hole & f.box(19, 19, 9, 2), WOOD[1])
    stone = f.fill((ring & ~hole, r[3]), (ring & ~hole & (f.xx > 34), r[2]), (ring & ~hole & ((f.xx + f.yy) % 9 == 0), r[1]), (f.box(4, 25, 56, 2), r[3]), (f.box(4, 26, 56, 1), r[1]))
    beam = f.paint((20, 4, 24, 2, WOOD[2]), (20, 4, 24, 1, WOOD[4]))
    return f.end([f.layer(view, line=False), stone, beam, bell(f, 32, 6, 6.4)])


def bell_ropes() -> np.ndarray:
    """Five ropes, one for each guild, with woolen grips in the guild's color."""
    f = Room(3, 2)
    layers = [f.paint((1, 4, 46, 3, WOOD[2]), (1, 4, 46, 1, WOOD[4]), (1, 6, 46, 1, WOOD[1]))]
    for k, r in enumerate((PINK, RAMP["rust"], TEAL, BLUE, RAMP["hair_black"])):
        x = 6 + k * 9
        layers.append(f.paint((x, 5, 1, 24, CANVAS[3]), (x + 1, 5, 1, 24, CANVAS[1])))
        layers.append(f.paint((x - 1, 12, 4, 9, r[2]), (x - 1, 12, 1, 9, r[3]), (x - 1, 14, 4, 1, "#fffaf0"), (x - 1, 18, 4, 1, "#fffaf0")))
        layers.append(f.paint((x - 1, 26, 4, 3, CANVAS[2]), (x - 1, 26, 3, 1, CANVAS[3])))
    return f.end(layers)


def cog(f: Room, cx: float, cy: float, r: float, teeth: int, turn: float, ramp: list[str]) -> np.ndarray:
    """A gear wheel, turned by a part of one tooth."""
    angle = steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx) + turn * 2 * math.pi / teeth
    d = steady.hypot(f.yy + 0.5 - cy, f.xx + 0.5 - cx)
    body = d <= r + 1.8 * (steady.cos(angle * teeth) > 0)
    spokes = (d > r * 0.34) & (d < r * 0.74) & (np.abs(np.mod(angle, math.pi / 2) - math.pi / 4) < 0.45)
    lit = f.xx + f.yy < cx + cy - r * 0.4
    return f.fill((body, ramp[2]), (body & lit, ramp[3]), (body & (f.xx + f.yy > cx + cy + r * 0.8), ramp[1]), (spokes, ramp[0]), (d <= r * 0.2, ramp[-1]))


def clockwork(frame: int) -> np.ndarray:
    """The works of the tower clock. They drive the bells, and nobody has ever wound them."""
    f = Room(4, 2)
    turn = frame / 4
    plate = f.paint((2, 5, 60, 24, IRON[1]), (2, 5, 60, 1, IRON[3]), (2, 28, 60, 1, IRON[0]), (4, 7, 56, 20, "#33344c"))
    swing = (-3, 0, 3, 0)[frame]
    pendulum = f.merge([f.limb([(52, 8), (52 + swing, 20)], [1.2, 1.2], "brass"), f.fill((f.oval(52 + swing, 22, 3.6, 3.6), BRASS[2]), (f.oval(51 + swing, 21, 1.8, 1.8), BRASS[4]))])
    return f.end([plate, cog(f, 17, 17, 9, 10, turn, BRASS), cog(f, 33, 12, 5, 6, -turn, STEEL), cog(f, 38, 22, 5, 6, turn, RAMP["roof"]), pendulum])


PARROT = """
...cccc....
..ccbbbc...
.ybbewbbc..
yybbbbbbb..
.y.bbbbwwb.
...bbbwggwb
...ibbwgwwb
....bbbwwwb
.....iibbbb
......f.fttt
..........tt
"""


def parrots(state: str, frame: int) -> np.ndarray:
    """Clockwork parrots on a perch: red, green, blue, each with a gear for a wing. `mute` they droop and
    their eyes are dark, `singing` they bob by turns."""
    f = Room(4, 2)
    layers = [f.paint((1, 24, 62, 2, BRASS[2]), (1, 24, 62, 1, BRASS[4]), (5, 22, 2, 8, BRASS[1]), (57, 22, 2, 8, BRASS[1]), (1, 6, 62, 2, WOOD[2]), (1, 6, 62, 1, WOOD[4]))]
    for k, r in enumerate((RED, RAMP["green"], BLUE, YELLOW)):
        x, y = 3 + k * 15, 13
        if state == "singing":
            y -= 1 + int((k + frame) % 4 == 0) * 2
        ink = {"c": r[3], "b": r[2], "i": r[1], "y": BRASS[2], "w": BRASS[2], "g": BRASS[4], "e": WOOD[0] if state == "mute" else NEON[4], "t": r[1], "f": IRON[1]}
        layers.append(f.grid(PARROT, ink, x, y))
        if state == "singing" and (k + frame) % 4 == 0:
            layers.append(f.dots([(x - 1, y - 2, NEON[3]), (x - 1, y - 3, NEON[3]), (x, y - 4, NEON[3]), (x - 2, y - 2, NEON[3])]))
    return f.end(layers)


FORK = "l.l\nl.l\nl.l\nl.l\nlll\n.m.\n.m."


OPEN_PARROT = """
...RRr.....
..RrrrR....
.yrkrrrr...
yyrrrkkkk..
y..rkbBbkr.
...rkBkBkrr
....kbBbkrr
....rkkkrrd
.....rrrrdd
......f.fdd
"""


def chime_bench() -> np.ndarray:
    """A parrot in eleven pieces, tuning forks in order of size, a pie nobody finished."""
    f = Room(4, 2)
    forks = [f.grid(FORK, {"l": STEEL[3], "m": STEEL[1]}, 38 + k * 5, 7 + k, line=True) for k in range(4)]
    return f.end([
        f.bench(1, 13, 62, 7), f.paint((36, 13, 23, 4, WOOD[2]), (36, 13, 23, 1, WOOD[4])), *forks,
        f.grid(OPEN_PARROT, {"r": RAMP["violet"][2], "R": RAMP["violet"][3], "d": RAMP["violet"][1], "k": WOOD[0], "b": BRASS[1], "B": BRASS[3], "y": BRASS[2], "f": IRON[1]}, 4, 6),
        cog(f, 19, 15, 2.6, 6, 0, BRASS), f.paint((17, 18, 5, 1, RAMP["violet"][1])),
        f.paper(24, 13, 9, 6, 2), f.fill((f.oval(30, 24, 3, 1), WOOD[1]), line=False),
    ])


def music_stand() -> np.ndarray:
    f = Room(1, 2)
    notes = f.dots([(5, 9, INK), (5, 10, INK), (4, 11, INK), (9, 8, INK), (9, 9, INK), (8, 10, INK), (12, 10, INK), (12, 11, INK), (11, 12, INK)])
    return f.end([f.paint((7, 15, 2, 14, IRON[2]), (7, 15, 1, 14, IRON[3]), (4, 29, 8, 2, IRON[1])), f.paint((1, 5, 14, 11, "#fff8e4"), (7, 5, 1, 11, "#e9d9b4"), (1, 16, 14, 1, IRON[2])), notes], (9, 30, 6, 1.4))


def cot() -> np.ndarray:
    """The Professor's cot. His slippers stand in thirds."""
    f = Room(1, 2)
    b = RAMP["violet"]
    return f.end([f.paint((1, 3, 14, 26, WOOD[2]), (1, 3, 14, 1, WOOD[4])), f.paint((2, 5, 12, 22, CREAM[2])), f.paint((3, 6, 10, 5, "#ffffff"), (3, 10, 10, 1, CREAM[1])),
                  f.paint((2, 13, 12, 14, b[1]), (2, 13, 12, 1, b[3]), (2, 13, 1, 14, b[2]), *[(4 + (y // 4 % 2) * 4, y, 2, 1, YELLOW[3]) for y in range(16, 27, 4)]), f.paint((1, 28, 14, 3, WOOD[2]), (1, 28, 14, 1, WOOD[4]))])


def crystal_stand(state: str) -> np.ndarray:
    """A brass flower on a stone foot. The tuning crystal belongs between its petals."""
    f = Room(2, 2)
    foot = f.paint((9, 22, 14, 9, BRICK[2]), (9, 22, 14, 2, BRICK[3]), (7, 28, 18, 3, BRICK[2]), (7, 28, 18, 1, BRICK[3]), (20, 23, 3, 5, BRICK[1]))
    petals = [f.limb([(16, 23), (10, 17), (8, 10)], [3, 2.4, 1.4], "brass"), f.limb([(16, 23), (22, 17), (24, 10)], [3, 2.4, 1.4], "brass"), f.limb([(16, 23), (13, 18), (12, 13)], [2.4, 2, 1.2], "brass"), f.limb([(16, 23), (19, 18), (20, 13)], [2.4, 2, 1.2], "brass")]
    stone = []
    if state == "tuned":
        mask = f.shape([(16, 2), (20, 8), (18.4, 20), (13.6, 20), (12, 8)])
        stone = [f.fill((mask, NEON[2]), (mask & (f.xx < 15), NEON[3]), (mask & (f.xx > 17), NEON[1]), (mask & (f.xx == 14) & (f.yy < 14), NEON[4]))]
    return f.end([foot, *petals[:2], *stone, *petals[2:], f.paint((12, 20, 8, 3, BRASS[2]), (12, 20, 8, 1, BRASS[4]))], (18, 30, 12, 1.6))


def crystal_light(frame: int) -> np.ndarray:
    f = Room(2, 2)
    mask = f.shape([(16, 3), (19, 8), (17.6, 18), (14.4, 18), (13, 8)])
    return f.raw([f.rays(16, 10, 9.6, frame, NEON[2]), f.fill((mask, NEON[3]), (mask & (f.xx < 16), NEON[4]), line=False)])


def tribute() -> np.ndarray:
    """The town's thanks to the bell tower: a brass parrot on a wheel of bells, under an arch of glass
    tubes. `town_tribute_light` lights the tubes."""
    f = Room(3, 3)
    r = BRICK
    foot = f.paint((8, 38, 32, 9, r[2]), (8, 38, 32, 2, r[3]), (5, 44, 38, 3, r[2]), (5, 44, 38, 1, r[3]), (36, 40, 4, 4, r[1]), (17, 40, 14, 4, BRASS[2]), (17, 40, 14, 1, BRASS[4]))
    big = "\n".join("".join(c * 2 for c in row) for row in PARROT.strip("\n").split("\n") for _ in range(2))
    smooth = f.grid(big, {"c": BRASS[4], "b": BRASS[3], "i": BRASS[1], "y": RAMP["roof"][2], "w": BRASS[2], "g": BRASS[4], "e": WOOD[0], "t": BRASS[1], "f": BRASS[1]}, 13, 13)
    d = steady.hypot(f.xx + 0.5 - 24, (f.yy + 0.5 - 24))
    arch = (d < 20) & (d > 17) & (f.yy < 30) | ((np.abs(np.abs(f.xx + 0.5 - 24) - 18.4) < 1.5) & (f.yy >= 30) & (f.yy < 39))
    return f.end([foot, f.fill((arch, STEEL[2]), (arch & (f.xx < 24), STEEL[3])), smooth], (26, 46, 20, 1.6))


def tribute_light(frame: int) -> np.ndarray:
    f = Room(3, 3)
    d, a = steady.hypot(f.xx + 0.5 - 24, (f.yy + 0.5 - 24)), np.degrees(steady.arctan2(f.yy + 0.5 - 24, f.xx + 0.5 - 24))
    arch = (d < 19.4) & (d > 17.6) & (f.yy < 30) | ((np.abs(np.abs(f.xx + 0.5 - 24) - 18.4) < 0.9) & (f.yy >= 30) & (f.yy < 38))
    lane = np.floor((a + 180) / 24).astype(int)
    img = pixel.new(f.w, f.h)
    for k, r in enumerate((GLOW, NEON, ["", "", "#ffd050", "#fff0a8", ""])):
        pixel.paint(img, arch & (lane % 3 == k), r[2])
        pixel.paint(img, arch & (lane % 3 == k) & ((lane + frame) % 4 == 0), r[3])
    pixel.paint(img, (d > 21) & (d < 22.4) & (f.yy < 26) & (np.mod(a + frame * 6, 24) < 5), NEON[3])
    return img


def initials() -> np.ndarray:
    """C and D, cut into the top step with a knife, by somebody small and somebody tall."""
    f = Room(1, 1)
    cut, light = BRICK[0], BRICK[3]
    letters = [f.words("C", 3, 5, light), f.words("D", 9, 3, light), f.words("C", 3, 4, cut), f.words("D", 9, 2, cut)]
    return f.raw(letters)


def hatch(state: str) -> np.ndarray:
    """The hatch in the cellar. Five guilds sealed it and forgot why. Open, warm air comes up and a stair goes down."""
    f = Room(2, 2)
    i = IRON
    rim = f.paint((1, 2, 30, 28, ROCK[2]), (1, 2, 30, 1, ROCK[4]), (1, 2, 1, 28, ROCK[3]), (30, 2, 1, 28, ROCK[1]), (1, 29, 30, 1, ROCK[1]))
    if state == "open":
        steps = pixel.new(f.w, f.h)
        pixel.rect(steps, 4, 5, 24, 22, "#141528")
        for k in range(5):
            tone = (i[2], blend(i[2], i[1], 0.6), i[1], blend(i[1], "#141528", 0.45), blend(i[1], "#141528", 0.75))[4 - k]
            pixel.rect(steps, 7, 7 + k * 4, 18, 2, tone)
        lid = f.paint((2, 0, 28, 5, i[2]), (2, 0, 28, 1, i[3]), (2, 4, 28, 1, i[1]))
        return f.raw([rim, f.layer(steps, line=False), lid])
    lid = pixel.new(f.w, f.h)
    pixel.rect(lid, 4, 5, 24, 22, i[2])
    pixel.rect(lid, 4, 5, 24, 1, i[3])
    pixel.rect(lid, 4, 5, 1, 22, i[3])
    pixel.rect(lid, 27, 5, 1, 22, i[1])
    pixel.rect(lid, 4, 26, 24, 1, i[1])
    pixel.rect(lid, 15, 5, 2, 22, i[1])
    for x, y in ((6, 7), (13, 7), (18, 7), (25, 7), (6, 24), (13, 24), (18, 24), (25, 24)):
        pixel.put(lid, x, y, i[3])
    chain = [f.limb([(5, 8), (27, 24)], [2.6, 2.6], "steel"), f.limb([(27, 8), (5, 24)], [2.6, 2.6], "steel")]
    seals = [f.fill((f.oval(x, y, 2.4, 2.4), r[2]), (f.oval(x - 0.6, y - 0.6, 1.1, 1.1), r[3])) for x, y, r in ((9, 12, PINK), (23, 12, RAMP["rust"]), (16, 16, BRASS), (9, 20, TEAL), (23, 20, BLUE))]
    return f.raw([rim, f.layer(lid), *chain, *seals])


def cellar_pipes(frame: int) -> np.ndarray:
    """Pipes of the Undertow come up through the cellar. A needle trembles, though nothing is lit."""
    f = Room(4, 2)
    r = RAMP["verdigris"]
    pipe = lambda x, y, w, h: f.paint((x, y, w, h, r[2]), (x, y, w, 1, r[3]), (x, y + h - 1, w, 1, r[1])) if w > h else f.paint((x, y, w, h, r[2]), (x, y, 1, h, r[3]), (x + w - 1, y, 1, h, r[1]))
    dial = f.fill((f.oval(33, 14, 6, 6), BRASS[2]), (f.oval(33, 14, 4.6, 4.6), "#fffaf0"))
    tip = ((36, 11), (37, 12), (36, 11), (35, 10))[frame]
    needle = f.fill((f.stroke((33, 14), tip), RED[2]), line=False)
    return f.end([pipe(4, 5, 5, 27), pipe(12, 10, 52, 4), pipe(12, 5, 5, 27), pipe(9, 20, 55, 5), f.paint((46, 8, 3, 8, BRASS[2]), (46, 8, 1, 8, BRASS[4]), (22, 18, 3, 9, BRASS[2]), (22, 18, 1, 9, BRASS[4])), dial, needle,
                  f.fill((f.oval(54, 22, 5, 5), RED[1]), (f.oval(54, 22, 3.4, 3.4), "#2c2840"), (f.box(53, 18, 2, 9) | f.box(50, 21, 9, 2), RED[2]))])


def old_barrels() -> np.ndarray:
    """What a guild puts in a cellar and forgets."""
    f = Room(2, 2)
    return f.end([f.drum(10, 11, 8, 3.4, 16, "driftwood", "#4b2b38", (4, 13)), f.drum(22, 17, 7.4, 3.2, 11, "wood", "", (3, 9)), f.paint((18, 13, 8, 3, CANVAS[2]), (18, 13, 8, 1, CANVAS[3]))], (17, 30.4, 14, 1.4))


def candle_crate() -> np.ndarray:
    f = Room(1, 1)
    return f.end([f.paint((1, 6, 14, 9, WOOD[2]), (1, 6, 14, 2, WOOD[4]), (1, 10, 14, 1, WOOD[1]), (1, 14, 14, 1, WOOD[1])), f.paint((6, 2, 3, 5, "#fff8e4"), (8, 3, 1, 4, CREAM[1])), f.paint((7, 0, 1, 2, AMBER[3]), line=False)])


def shaft_rope() -> np.ndarray:
    """Ropes and a chain that run the whole height of the tower."""
    f = Room(1, 4)
    img = pixel.new(f.w, f.h)
    for y in range(64):
        pixel.put(img, 4, y, CANVAS[3] if y % 3 else CANVAS[1])
        pixel.put(img, 5, y, CANVAS[1])
        pixel.put(img, 11 + (y % 4 < 2), y, IRON[3] if y % 2 else IRON[2])
    return img


# The page --------------------------------------------------------------------------------------------

def furnish(page: Page) -> None:
    glowing = []

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        """One picture, frames of one state, or states with `frames` pictures each."""
        rows = [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)]
        page.thing(name, rows, states)
        if glow:
            glowing.append(name)

    put("window", window())
    put("window_open", window(True))
    put("doormat", doormat(1))
    put("doormat_wide", doormat(2))
    put("doormat_split", doormat(1, (SALT, LIME)))
    put("palm_salt", palm("blue"))
    put("palm_lime", palm("green"))
    put("palm_city", palm("room_raspberry"))
    page.new_row()

    put("long_bar", long_bar())
    put("round_table_cards", round_table("cards"))
    put("round_table_deal", round_table("deal"))
    page.new_row()
    put("bar_shelf", bar_shelf())
    for guild in GUILDS:
        put("banner_" + guild, banner(guild))
    put("kegs", kegs())
    put("wall_anchor", wall_anchor())
    put("stool", stool())
    page.new_row()
    put("notice_board", notice_board())
    put("contract_desk", contract_desk())
    put("back_door", back_door(False), back_door(True), states=["shut", "open"])
    put("note_birds", *[note_bird(n, k) for n in ("one", "two", "three") for k in range(2)], states=["one", "two", "three"], frames=2, glow=True)
    page.new_row()

    put("inn_counter", split_counter())
    put("house_rules", house_rules())
    for side in ("salt", "lime"):
        put("bed_" + side, inn_bed(side))
        put("portrait_" + side, portrait(side))
    for k in range(3):
        put(f"dividing_line_{'abc'[k]}", dividing_line(k))
    page.new_row()
    for side in ("salt", "lime"):
        put("key_rack_" + side, key_rack(side))
        put("table_" + side, inn_table(side))
        put("dresser_" + side, dresser(side))
    page.new_row()
    for side in ("salt", "lime"):
        put("clock_" + side, *[inn_clock(side, k) for k in range(4)], frames=4)
    put("stool_salt", stool("blue"))
    put("stool_lime", stool("green"))
    page.new_row()

    put("armory_counter", armory_counter())
    put("weapon_rack", weapon_rack())
    put("harness_rack", harness_rack())
    put("shield_wall", shield_wall())
    page.new_row()
    put("price_board", price_board())
    put("sewing_table", sewing_table())
    put("dog_drawings", dog_drawings())
    put("dog_form", dog_form())
    put("armor_mail", armor_stand("mail"))
    put("armor_vest", armor_stand("vest"))
    put("anvil", anvil())
    put("ingots", ingots())
    page.new_row()
    put("forge", *[forge(k) for k in range(4)], frames=4)
    put("dog_scale", dog_scale())
    page.new_row()

    for color in DYES:
        put("vat_" + color, *[dye_vat(color, k) for k in range(4)], frames=4)
    page.new_row()
    for k in range(2):
        put(f"ribbon_rack_{'ab'[k]}", ribbon_rack(k * 5))
        put(f"ribbon_line_{'ab'[k]}", ribbon_line(k * 3))
    page.new_row()
    put("ribbon_line_short", ribbon_line(2, 2))
    put("ribbon_curtain", ribbon_curtain())
    put("table_lantern_light", *[lamp_light(5.5, 13.5, k, half=(1.4, 2.4), reach=5) for k in range(4)], frames=4, glow=True)
    put("doormat_boat", doormat(1, (YELLOW, YELLOW)))
    page.new_row()
    put("ribbon_counter", ribbon_counter())
    put("ribbon_pile", ribbon_pile("same"), ribbon_pile("mixed"), states=["same", "mixed"])
    put("family_table", family_table())
    put("tessa_bed", tessa_bed())
    put("roof_map", roof_map())
    put("parcels", parcels())
    page.new_row()
    put("loft_steps", loft_steps())
    put("loft_edge", loft_edge("plain"))
    put("loft_edge_ribbons", loft_edge("ribbons"))
    page.new_row()

    put("hull_table", hull_table())
    put("name_boards", name_boards())
    put("rib", rib("mid"))
    put("porthole", porthole())
    put("hull_bed_a", hull_bed("rust"))
    put("hull_bed_b", hull_bed("dusk"))
    put("coin_jar", coin_jar())
    page.new_row()
    put("galley_stove", *[galley_stove(k) for k in range(4)], frames=4)
    put("hull_bench", hull_bench())
    put("accordion", accordion())
    page.new_row()
    put("gull", *[gull(k) for k in range(4)], frames=4)
    put("rope_coil", rope_coil())
    put("crab_pots", crab_pots())
    put("cracked_bell", cracked_bell())
    put("register", register())
    page.new_row()

    put("great_bell", *[hanging_bell(s, k) for s in ("still", "ringing") for k in range(4)], states=["still", "ringing"], frames=4)
    put("shaft_rope", shaft_rope())
    page.new_row()
    for kind in ("harbor", "sea", "hills"):
        put("belfry_" + kind, belfry_arch(kind))
    put("bell_ropes", bell_ropes())
    put("music_stand", music_stand())
    page.new_row()
    put("clockwork", *[clockwork(k) for k in range(4)], frames=4)
    page.new_row()
    put("parrots", *[parrots(s, k) for s in ("mute", "singing") for k in range(4)], states=["mute", "singing"], frames=4)
    page.new_row()
    put("chime_bench", chime_bench())
    put("cot", cot())
    put("crystal_stand", crystal_stand("empty"), crystal_stand("tuned"), states=["empty", "tuned"])
    put("hatch", hatch("shut"), hatch("open"), states=["shut", "open"])
    put("old_barrels", old_barrels())
    put("candle_crate", candle_crate())
    put("initials", initials())
    page.new_row()
    put("crystal_light", *[crystal_light(k) for k in range(4)], frames=4, glow=True)
    page.new_row()
    put("town_tribute", tribute())
    put("town_tribute_light", *[tribute_light(k) for k in range(4)], frames=4, glow=True)
    page.new_row()
    put("cellar_pipes", *[cellar_pipes(k) for k in range(4)], frames=4)

    for name in glowing:
        page.info["objects"][name]["glow"] = True
