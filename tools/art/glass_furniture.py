"""What stands and hangs in Jen's study, the Warm Beaker and the Empty Workshop.
`make_tiles_glasswater_interior.py` puts it on a page. The Test Vault's things are in `glass_vault_things.py`.

Things on a back wall are two tiles high: its lower edge is at y = 25, where the rail begins.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from make_props_glasswater import PLACES, relay
from rooms import AMBER, CREAM, INK, LEATHER, RED, STEEL, Room, lamp_light
from tiles import Page

TOP, WOOD, PANEL, VIOLET, DUST, WATER = (RAMP["glassroom_" + n] for n in ("top", "wood", "panel", "violet", "dust", "water"))
BRASS, GLASS, CRYSTAL, BLUE, EMBER = (RAMP[n] for n in ("crown_brass", "dome_glass", "crystal", "royal_blue", "beacon_red"))
WALNUT, TEAL, COPPER, ROSE, WHITE, IRON = (RAMP[n] for n in ("umber", "harbor_teal", "copper", "rose", "white", "iron"))
GREEN, SKIN, SKIN_BROWN, HAIR, SLATE, LAGOON = (RAMP[n] for n in ("green", "skin", "skin_brown", "hair_brown", "slate", "lagoon"))
PAPER = ("#fff8e4", "#e9d9b4", "#b59c86")
PLAN = ("#2f5f9a", "#254c82", "#1b3a68", "#cfe6f4")  # paper for plans: lit, in the shade, its edge, its lines
BOARD = ("#26474a", "#1d393d", "#2f5759")  # a blackboard, which in Glasswater is green


# Chalk -----------------------------------------------------------------------------------------------

SIGNS = {
    "0": ".x.x.xx.xx.x.x.", "1": ".x.xx..x..x..x.", "2": "xx...x.x.x..xxx", "3": "xx...x.x...xxx.", "4": "x.xx.xxxx..x..x", "7": "xxx..x.x..x..x.", "8": ".x.x.x.x.x.x.x.",
    "=": "...xxx...xxx...", "+": "....x.xxx.x....", "-": "......xxx......", "x": "...x.x.x.x.x...", "(": "..x.x..x..x...x", ")": "x...x..x..x.x..", "/": "..x..x.x.x..x..",
    "s": ".xxx.x.x.x.xxx.", "S": "xxxx...x.x..xxx", "p": "...xxxx.xx.xx.x", "d": "...  .x.x.xxxxx".replace(" ", "."), "t": "xxx.x..x..x..x.", "f": ".xx.x.xxx.x.x..", "v": "..x..x..xx.x.x.",
    "y": "...x.x.x..x.x..", "?": "xx...x.x.....x.", "!": ".x..x..x.....x.", ">": "x...x...x.x.x..", "o": "...xxxx.xxxx...", "h": "xxx.x..x..x.xxx", " ": "." * 15,
}


def chalk(f: Room, text: str, x: int, y: int, color: str) -> np.ndarray:
    """A line of working out. The signs are three by five and mean what one wants them to mean."""
    img = pixel.new(f.w, f.h)
    for i, sign in enumerate(text):
        for k, dot in enumerate(SIGNS[sign]):
            if dot == "x":
                pixel.put(img, x + i * 4 + k % 3, y + k // 3, color)
    return img


def curve(f: Room, points: list[tuple[float, float]], color: str) -> np.ndarray:
    mask = np.zeros((f.h, f.w), bool)
    for a, b in zip(points, points[1:]):
        mask |= f.stroke(a, b)
    return f.fill((mask, color), line=False)


def chalk_wall(kind: str) -> np.ndarray:
    """Chalk that ran off a blackboard and went on over the wall."""
    f = Room(3 if kind == "c" else 2, 2)
    b, r, g = blend(RAMP["blue"][2], PANEL[2], 0.25), blend(ROSE[2], PANEL[2], 0.1), blend(TEAL[2], PANEL[2], 0.15)
    if kind == "a":
        return f.raw([chalk(f, "S(x+t)", 3, 7, b), chalk(f, "=v7-p", 7, 13, b), curve(f, [(4, 23), (9, 22), (14, 20), (19, 19), (24, 21), (29, 21)], r), chalk(f, "?", 27, 13, r)])
    if kind == "b":
        ring = f.oval(11, 14, 6.6, 6.6) & ~f.oval(11, 14, 5.6, 5.6)
        return f.raw([f.fill((ring, g), line=False), curve(f, [(11, 14), (16, 10)], g), chalk(f, "s", 9, 15, g), chalk(f, "2x", 20, 8, b), chalk(f, "=h", 21, 15, b), curve(f, [(19, 21), (29, 21)], r)])
    if kind == "white":  # the same on glass
        w = blend(GLASS[4], "#ffffff", 0.5)
        return f.raw([chalk(f, "f(d)=", 5, 8, w), chalk(f, "x7+S", 9, 14, w), curve(f, [(5, 21), (24, 21), (24, 22), (6, 22)], w)])
    path = [(3, 21), (8, 20), (12, 14), (16, 9), (20, 14), (24, 20), (29, 21), (45, 21)]
    return f.raw([curve(f, [(2, 6), (2, 22), (46, 22)], b), curve(f, path, r), chalk(f, "d=4", 28, 8, b), chalk(f, "not"[2] + "/2", 32, 14, g), chalk(f, "!", 15, 1 + 1, r)])


def chalk_floor() -> np.ndarray:
    """The wall was full, so the thought went on over the floor. One steps around the result."""
    f = Room(4, 1)
    c = blend(RAMP["blue"][2], RAMP["glassroom_tile"][2], 0.35)
    return f.raw([chalk(f, "=S(v7+p)/t", 2, 5, c), curve(f, [(43, 7), (50, 7)], c), curve(f, [(48, 5), (50, 7), (48, 9)], c), f.fill((f.oval(56, 7, 5.6, 5) & ~f.oval(56, 7, 4.6, 4), blend(ROSE[2], RAMP["glassroom_tile"][2], 0.2)), line=False), chalk(f, "4", 55, 5, c)])


# Light, doors, lamps ---------------------------------------------------------------------------------

def scatter(xx: np.ndarray, yy: np.ndarray, seed: int = 0) -> np.ndarray:
    """A number from 0 to 99 for every pixel, always the same one, that follows no line."""
    n = (xx.astype(np.int64) * 374761 + yy.astype(np.int64) * 668265 + seed * 1274126 + 777) & 0xFFFFFF
    n = ((n ^ (n >> 7)) * 45673) & 0xFFFFFF
    return ((n ^ (n >> 11)) * 9973 & 0xFFFFFF) // 256 % 100


def dashes(f: Room, far: np.ndarray, colors: tuple[str, ...]) -> np.ndarray:
    """Light that lies on something: short dashes, close together where `far` is 0 and rare where it is 1. The first
    color is the innermost."""
    img = pixel.new(f.w, f.h)
    row = f.yy // 2
    cell = (f.xx + row * 2) // 4
    here = (f.yy % 2 == 0) & ((f.xx + row * 2) % 4 < 3)
    mid = far[:, :]
    on = here & (mid < 1) & (scatter(cell, row) < 74 - mid * 60)
    for k, color in enumerate(colors):
        pixel.paint(img, on & (mid >= k / len(colors)), color)
    return img


def spill(f: Room, points: list[tuple[float, float]], heart: tuple[float, float], r: list[str]) -> np.ndarray:
    """Light on a floor: loose pixels that lie closer together near its `heart`."""
    patch = f.shape(points)
    far = steady.hypot(f.xx + 0.5 - heart[0], f.yy + 0.5 - heart[1])
    number = (f.xx * 5 + f.yy * 9) % 17
    img = pixel.new(f.w, f.h)
    pixel.paint(img, patch & (number == 0), r[3])
    pixel.paint(img, patch & (number == 7) & (far < 16), r[4])
    pixel.paint(img, patch & (number == 12) & (far < 9), r[4])
    return img


def door_light() -> np.ndarray:
    return spill(Room(3, 2), [(17, 32), (31, 32), (43, 4), (5, 4)], (24, 28), PANEL)


def door_posts() -> np.ndarray:
    """Two posts of brass with a pane of green glass in each, seen from inside."""
    f, b = Room(3, 1), BRASS
    layers = []
    for x in (9, 33):
        layers.append(f.paint((x, 0, 6, 16, b[2]), (x, 0, 1, 16, b[4]), (x + 5, 0, 1, 16, b[1]), (x + 2, 3, 2, 9, GLASS[2]), (x + 2, 3, 1, 4, GLASS[4]), (x, 0, 6, 1, b[3]), (x, 14, 6, 1, b[0])))
    return f.end(layers)


SEAL = """
..bbbbb..
.b.....b.
b.wwwww.b
b..wsw..b
b...w...b
b..wsw..b
b.wsssw.b
.b.....b.
..bbbbb..
"""


def doormat() -> np.ndarray:
    """The hourglass in a ring, the sign of the city. It has been stepped on by everybody who was late."""
    f = Room(1, 1)
    return f.end([f.paint((1, 2, 14, 12, TEAL[1]), (1, 2, 14, 1, TEAL[2]), (2, 3, 12, 1, TEAL[0]), (2, 12, 12, 1, TEAL[0])), f.grid(SEAL, {"b": BRASS[2], "w": CREAM[3], "s": BRASS[3]}, 4, 3, line=False)])


def globe_lamp(lit: bool) -> np.ndarray:
    """A globe of glass on a brass arm. It runs from the core, or it does not run at all."""
    f, b = Room(1, 2), BRASS
    ball = f.oval(8, 13, 4.6, 4.6)
    glass = f.fill((ball, CRYSTAL[3] if lit else GLASS[1]), (ball & f.oval(7, 12, 3.2, 3.2), CRYSTAL[4] if lit else GLASS[2]), (f.oval(6.6, 11.4, 1.3, 1.3), "#ffffff" if lit else GLASS[4]))
    return f.end([f.paint((7, 17, 2, 7, b[2]), (7, 17, 1, 7, b[4]), (4, 22, 8, 3, b[2]), (4, 22, 8, 1, b[4]), (5, 17, 6, 2, b[2]), (5, 17, 6, 1, b[3])), glass, f.paint((7, 7, 2, 2, b[3]))])


def globe_light(frame: int) -> np.ndarray:
    f = Room(1, 2)
    return f.raw([f.rays(8, 13, 6.8, frame, CRYSTAL[2]), f.fill((f.oval(8, 13, 4.6, 4.6), CRYSTAL[3]), (f.oval(7.4, 12.6, 3.4 - (frame == 2) * 0.4, 3.4), CRYSTAL[4]), line=False)])


def relay_light(frame: int) -> np.ndarray:
    """The heart of the running relay and its four lights, for the hours in which everything else is dark."""
    f = Room(2, 2)
    heart = f.oval(16, 19.5, 4.6, 4.6)
    for x, y in PLACES[1:]:
        heart |= f.oval(x + 4, y + 8.5, 1.6, 1.6)
    whole = pixel.new(f.w, f.h)
    whole[8:32, 4:28] = relay("running", frame)
    img = pixel.new(f.w, f.h)
    img[heart] = whole[heart]
    r = steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 19.5)
    pixel.paint(img, (r > 12) & (r < (14, 15, 16, 15)[frame]) & (scatter(f.xx, f.yy, 5) < 12), CRYSTAL[3])
    return img


def standing_lamp(lit: bool) -> np.ndarray:
    """Taller than its owner: a crystal in a cage of three rings, like the head of her staff."""
    f, b = Room(1, 3), BRASS
    gem = f.shape([(8, 4), (12, 9), (8, 14), (4, 9)])
    c = CRYSTAL if lit else GLASS
    cage = f.oval(8, 10, 7, 7) & ~f.oval(8, 10, 6, 6)
    band = f.oval(8, 11, 7, 3.6) & ~f.oval(8, 10.4, 6.4, 3) & (f.yy >= 11)
    return f.end([f.paint((7, 17, 2, 26, b[2]), (7, 17, 1, 26, b[4]), (6, 24, 4, 2, b[3]), (6, 36, 4, 2, b[3]), (3, 43, 10, 3, b[2]), (3, 43, 10, 1, b[4]), (3, 45, 10, 1, b[1])),
                  f.fill((cage, b[2]), (cage & (f.xx + f.yy < 16), b[4]), (cage & (f.xx + f.yy > 21), b[1])), f.fill((gem, c[2]), (gem & (f.xx < 8) & (f.yy < 9), c[4]), (gem & (f.xx > 8) & (f.yy > 8), c[1])),
                  f.fill((band, b[3])), f.paint((7, 1, 2, 2, b[3]))], (10, 46, 7, 1.6))


def standing_light(frame: int) -> np.ndarray:
    f = Room(1, 3)
    gem = f.shape([(8, 4), (12, 9), (8, 14), (4, 9)])
    ray = f.dots([(x, y, CRYSTAL[3 if (k + frame) % 2 else 2]) for k, (x, y) in enumerate(((1, 2), (14, 2), (1, 18), (14, 18), (0, 10), (15, 10)))])
    return f.raw([f.fill((gem, CRYSTAL[3]), (gem & f.oval(7.6, 8.6, 2.4 + frame % 2 * 0.4, 3.6), CRYSTAL[4]), line=False), ray])


def oil_lamp(f: Room, x: int, y: int) -> np.ndarray:
    """What one uses when the globes are dark. Ten pixels high, foot at `y`."""
    b = BRASS
    return f.merge([f.paint((x, y - 2, 6, 2, b[2]), (x, y - 2, 6, 1, b[4]), (x + 1, y - 4, 4, 2, b[2]), (x + 1, y - 4, 1, 2, b[4])),
                    f.paint((x + 1, y - 10, 4, 6, "#f4dfae"), (x + 1, y - 10, 1, 6, "#fff6da"), (x + 2, y - 7, 2, 3, AMBER[3]), (x + 2, y - 6, 1, 2, AMBER[4]))])


def oil_light(frame: int) -> np.ndarray:
    """The glow round a lamp on a desk, and what falls on the paper beside it."""
    f = Room(2, 2)
    r = steady.hypot(f.xx + 0.5 - 16, f.yy + 0.5 - 12)
    reach = (12, 13, 14, 13)[frame]
    img = pixel.new(f.w, f.h)
    pixel.paint(img, (r < reach) & (r > 5) & (scatter(f.xx, f.yy) < 9), AMBER[3])
    return f.raw([img, f.fill((f.oval(16, 12, 1.9, 2.8 - (frame == 2) * 0.5), AMBER[3]), (f.oval(16, 12.8, 1.2, 1.6), AMBER[4]), line=False)])


# Windows ---------------------------------------------------------------------------------------------

def domes(f: Room, hole: np.ndarray, sea: int, night: bool, few: bool = False) -> np.ndarray:
    """What a window of the city shows: the lagoon, and the domes that stand in it."""
    img = pixel.new(f.w, f.h)
    sky = (WATER[2], WATER[1]) if night else ("#a5dce8", "#c8ecec")
    pixel.paint(img, hole, sky[0])
    pixel.paint(img, hole & (f.yy > sea - 6), sky[1] if not night else blend(WATER[2], WATER[3], 0.35))
    pixel.paint(img, hole & (f.yy >= sea), WATER[1] if night else LAGOON[2])
    if night:
        for x, y in ((9, 8), (14, 11), (20, 7), (26, 9), (31, 7), (37, 10), (17, 14), (34, 13), (11, 15)):
            pixel.paint(img, hole & (f.xx == x) & (f.yy == y), "#e6f4ff" if x % 3 else CRYSTAL[2])
        moon = f.oval(29, 11, 2.6, 2.6) & ~f.oval(30.4, 10, 2.2, 2.2)
        if not few:
            pixel.paint(img, hole & moon, "#fff6d8")
    else:
        pixel.paint(img, hole & (f.oval(33, 9, 6, 1.6) | f.oval(35, 8, 3, 1.8) | f.oval(12, 12, 4, 1.2)), "#fffaf0")
    for cx, r, base in ((12, 5, sea), (35, 6, sea), (24, 3.6, sea)):
        dome = f.oval(cx, base, r, r) & (f.yy < base)
        wall = GLASS if not night else [WATER[0], WATER[1], blend(GLASS[0], WATER[2], 0.4), GLASS[1]]
        pixel.paint(img, hole & dome, wall[2])
        pixel.paint(img, hole & dome & (f.xx < cx - r * 0.3), wall[3])
        pixel.paint(img, hole & dome & (f.xx == int(cx)), wall[1])
    dash = AMBER[3] if night else LAGOON[3]
    if night:
        lights = ((36, sea - 1), (22, sea - 1)) if few else ((10, sea - 1), (13, sea - 1), (14, sea - 1), (33, sea - 1), (36, sea - 1), (37, sea - 3), (24, sea - 1))
        for x, y in lights:
            pixel.paint(img, hole & (f.xx == x) & (f.yy == y), AMBER[3])
            pixel.paint(img, hole & (f.xx == x) & (f.yy == sea + 1), AMBER[2])
            pixel.paint(img, hole & (f.xx == x + 1) & (f.yy == sea + 3), blend(AMBER[1], WATER[2], 0.3))
        dash = WATER[3]
    pixel.paint(img, hole & (f.yy == sea + 2) & (f.xx % 9 < 4), dash)
    pixel.paint(img, hole & (f.yy == sea + 4) & ((f.xx + 4) % 11 < 3), dash)
    return f.layer(img, line=False)


def window(night: bool, bare: bool = False) -> np.ndarray:
    """Three tiles of window with an arch, and ribs of brass. The empty workshop's is plain and has a cracked pane."""
    f, b = Room(3, 2), BRASS
    if bare:
        b = [IRON[0], IRON[1], IRON[2], IRON[3], IRON[3]]
        frame, hole = f.box(3, 5, 42, 20), f.box(5, 7, 38, 16)
        bars = hole & ((f.xx == 17) | (f.xx == 30) | (f.yy == 14))
    else:
        frame = f.oval(24, 15, 20.6, 11) & (f.yy < 15) | f.box(4, 15, 40, 10)
        hole = f.oval(24, 15, 18.6, 9) & (f.yy < 15) | f.box(6, 15, 36, 8)
        bars = hole & ((f.xx == 16) | (f.xx == 31) | (f.yy == 14))
    layers = [f.fill((frame, b[2]), (frame & (f.xx + f.yy < 24), b[4]), (frame & (f.xx > 42), b[1])), domes(f, hole, 18, night, bare), f.fill((bars, b[2]), (bars & (f.yy < 13), b[3]), line=False),
              f.paint((2, 23, 44, 3, b[2]), (2, 23, 44, 1, b[4]), (2, 25, 44, 1, b[1]))]
    if bare:
        layers.append(f.fill((f.stroke((31, 8), (35, 11)) | f.stroke((35, 11), (34, 13)) | f.stroke((35, 11), (40, 12)), blend(WATER[4] if night else "#ffffff", WATER[2], 0.3)), line=False))
        layers.append(f.paint((36, 9, 5, 2, PAPER[1]), line=False))
    return f.end(layers)


# Jen's study -----------------------------------------------------------------------------------------

SPECTRUM = ("red", "rust", "amber", "coral_gold", "brass", "olive", "leaf", "green", "teal", "blue", "dusk", "violet", "plum", "rose")


def book_wall(first: int) -> np.ndarray:
    """Books by color, and within a color by height. A gap is exactly as wide as the book that is being read."""
    f = Room(4, 2)
    w = WALNUT
    case = f.paint((1, 3, 62, 24, w[2]), (1, 3, 62, 1, w[3]), (1, 3, 1, 24, w[3]), (62, 3, 1, 24, w[1]), (3, 5, 58, 21, w[0]))
    img = pixel.new(f.w, f.h)
    total = 3 * 3 * 9
    for shelf in range(3):
        low = 11 + shelf * 7
        for bay in range(3):
            for k in range(9):
                number = shelf * 27 + bay * 9 + k
                if (number + first * 3) % 80 == 31:
                    continue
                spot = (first + number / total) * 7
                r = RAMP[SPECTRUM[int(spot) % len(SPECTRUM)]]
                tall = 6 - k * 3 // 9
                x = 4 + bay * 20 + k * 2
                pixel.rect(img, x, low - tall, 2, tall, r[2])
                pixel.rect(img, x + 1, low - tall, 1, tall, r[1])
                pixel.put(img, x, low - tall, r[3])
                if k % 3 == 1:
                    pixel.put(img, x, low - 3, BRASS[3])
        pixel.rect(img, 3, low, 58, 1, w[3])
        for x in (22, 42):
            pixel.rect(img, x, low - 6, 1, 6, w[2])
            pixel.rect(img, x + 1, low - 6, 1, 6, w[1])
        for bay in range(3):
            pixel.rect(img, 11 + bay * 20, low, 4, 1, BRASS[3])
    return f.end([case, f.layer(img, line=False), f.paint((0, 2, 64, 2, w[2]), (0, 2, 64, 1, BRASS[2]), (1, 26, 62, 1, w[1]))])


def ellipse(cx: float, cy: float, rx: float, ry: float, turn: float) -> list[tuple[float, float]]:
    c, s = steady.cos(turn), steady.sin(turn)
    out = []
    for k in range(41):
        a = k * math.pi / 20
        x, y = rx * steady.cos(a), ry * steady.sin(a)
        out.append((float(cx + x * c - y * s), float(cy + x * s + y * c)))
    return out


def orrery(frame: int) -> np.ndarray:
    """Three rings of brass round a pale crystal, and six worlds that are never late."""
    f, b = Room(2, 3), BRASS
    cx, cy = 16, 16
    foot = [f.limb([(16, 38), (7, 45)], [2.6, 2.2], "crown_brass"), f.limb([(16, 38), (25, 45)], [2.6, 2.2], "crown_brass"), f.paint((15, 28, 3, 18, b[2]), (15, 28, 1, 18, b[4]), (17, 28, 1, 18, b[1]), (13, 31, 7, 2, b[3]), (13, 32, 7, 1, b[1]), (14, 38, 5, 2, b[3]))]
    outer = curve(f, ellipse(cx, cy, 13.4, 13.4, 0), b[2])
    shine = curve(f, ellipse(cx, cy, 13.4, 13.4, 0)[20:30], b[4])
    dark = curve(f, ellipse(cx, cy, 13.4, 13.4, 0)[0:10], b[1])
    lean = (0, 1, 2, 1)[frame]
    flat = ellipse(cx, cy, 13, 4.4, -0.42 + lean * math.pi / 24)
    steep = ellipse(cx, cy, 10, 3.4 + lean, math.pi / 2 + 0.5 - lean * math.pi / 16)
    gem = f.shape([(16.5, 9), (20, 16), (16.5, 23), (13, 16)])
    crystal = f.fill((gem, CRYSTAL[2]), (gem & (f.xx < 16) & (f.yy < 17), CRYSTAL[4]), (gem & (f.xx > 16) & (f.yy > 15), CRYSTAL[1]))
    ball = lambda p, r: f.fill((f.oval(p[0] + 0.5, p[1] + 0.5, 1.9, 1.9), r[2]), (f.oval(p[0], p[1], 0.9, 0.9), r[3]))
    k = frame * 5  # two worlds of a kind on every ring, so that four pictures are enough for ever
    worlds = [ball(ring[(k * way + at + half) % 40], r) for ring, at, way, r in ((flat, 4, 1, RAMP["leaf"]), (steep, 13, -1, RAMP["rust"]), (ellipse(cx, cy, 13.4, 13.4, 0), 18, 1, LAGOON)) for half in (0, 20)]
    back = f.merge([f.layer(curve(f, flat[20:41], b[1])), f.layer(curve(f, steep[20:41], b[1]))])
    front = f.merge([f.layer(curve(f, flat[:21], b[3])), f.layer(curve(f, steep[:21], b[3]))])
    return f.end([*foot, f.layer(f.merge([outer, shine, dark])), back, crystal, front, *worlds, f.paint((15, 1, 3, 2, b[3]))], (18, 45.6, 13, 1.8))


def globe_stand() -> np.ndarray:
    """The whole archipelago, twenty years of corrections included. The sea has been polished by a thumb."""
    f, b = Room(2, 2), BRASS
    ball = f.oval(16, 13, 9.4, 9.4)
    img = pixel.new(f.w, f.h)
    pixel.paint(img, ball, LAGOON[2])
    pixel.paint(img, ball & ~f.oval(14, 11, 9.4, 9.4), LAGOON[1])
    pixel.paint(img, f.oval(12, 9, 3, 2.4), LAGOON[3])
    for y in (8, 13, 18):
        pixel.paint(img, ball & (f.yy == y) & (f.xx % 3 == 0), LAGOON[1])
    for x, y, w, h, color in ((9, 10, 3, 2, GREEN[2]), (13, 15, 4, 3, GREEN[2]), (18, 8, 3, 3, GREEN[2]), (21, 13, 3, 2, WOOD[2]), (15, 6, 2, 2, WOOD[2]), (10, 17, 2, 2, WOOD[2]), (19, 18, 2, 2, RED[1])):
        pixel.rect(img, x, y, w, h, color)
        pixel.rect(img, x, y, w - 1, 1, blend(color, "#ffffff", 0.35))
    ring = f.oval(16, 13, 12, 12) & ~f.oval(16, 13, 10.6, 10.6) & (f.xx + f.yy * 0.4 > 14)
    legs = f.paint((8, 24, 17, 3, WALNUT[2]), (8, 24, 17, 1, WALNUT[3]), (10, 27, 2, 4, WALNUT[2]), (21, 27, 2, 4, WALNUT[1]), (15, 27, 3, 3, WALNUT[1]))
    return f.end([legs, f.layer(img), f.fill((ring, b[2]), (ring & (f.xx > 24), b[1]), (ring & (f.yy < 5), b[4])), f.paint((15, 0, 3, 2, b[3]))], (18, 30.4, 11, 1.4))


def untidy_drawers() -> np.ndarray:
    """Nineteen drawers with nineteen labels. The twentieth has been asked to close, and it has said no."""
    f = Room(2, 2)
    w = WALNUT
    body = f.paint((1, 6, 30, 25, w[2]), (1, 1, 30, 6, w[3]), (1, 1, 30, 1, blend(w[3], WOOD[2], 0.5)), (1, 7, 30, 1, w[1]), (30, 7, 1, 24, w[1]), (1, 30, 30, 1, w[1]))
    img = pixel.new(f.w, f.h)
    for row in range(5):
        for col in range(4):
            x, y = 3 + col * 7, 9 + row * 4
            pixel.rect(img, x, y, 6, 3, blend(w[2], w[3], 0.55))
            pixel.rect(img, x, y + 3, 6, 1, w[1])
            pixel.rect(img, x + 1, y + 1, 3, 1, PAPER[0])
            pixel.put(img, x + 5, y + 1, BRASS[3])
    out = f.merge([
        f.paint((9, 17, 14, 7, w[1]), (9, 17, 14, 2, w[0])),
        f.paint((10, 13, 6, 6, PAPER[0]), (15, 13, 1, 6, PAPER[1]), (11, 15, 3, 1, INK)), f.paint((14, 11, 7, 7, BLUE[3]), (14, 11, 7, 1, BLUE[4]), (17, 14, 2, 2, RED[2])),
        f.paint((19, 14, 4, 4, PAPER[1]), (19, 14, 4, 1, PAPER[0])), f.limb([(12, 18), (8, 20), (8, 25), (6, 27)], [2, 1.8, 1.8, 1.4], "rose"), f.fill((f.stroke((21, 17), (24, 11)), "#fffaf0"), (f.stroke((22, 17), (25, 12)), WHITE[1])),
        f.paint((9, 20, 14, 5, blend(w[2], w[3], 0.75)), (9, 20, 14, 1, WOOD[2]), (9, 24, 14, 1, w[1]), (13, 22, 6, 1, PAPER[0]), (15, 24, 2, 1, BRASS[4])),
    ])
    return f.end([body, f.layer(img, line=False), out], (18, 30.6, 14, 1.2))


def work_table() -> np.ndarray:
    """Three by two tiles of table. What lies on it lies square: the plan for something with five sockets, four
    tools in order of size, and coffee that was hot when the page was white."""
    f = Room(3, 2)
    w = WOOD
    top = f.paint((0, 0, 48, 21, w[2]), (0, 0, 48, 1, w[4]), (0, 1, 1, 20, w[3]), (47, 1, 1, 20, w[1]), (0, 20, 48, 1, w[1]))
    front = f.paint((1, 21, 46, 5, blend(w[2], w[1], 0.6)), (1, 21, 46, 1, w[0]), (17, 22, 14, 3, blend(w[2], w[1], 0.25)), (23, 23, 2, 1, BRASS[3]), (2, 26, 4, 6, w[1]), (2, 26, 1, 6, w[2]), (42, 26, 4, 6, w[1]), (42, 26, 1, 6, w[2]))
    plan = pixel.new(f.w, f.h)
    pixel.rect(plan, 13, 3, 22, 16, PLAN[0])
    pixel.rect(plan, 13, 18, 22, 1, PLAN[1])
    ring = f.oval(24, 11, 7, 6.2) & ~f.oval(24, 11, 6, 5.2)
    pixel.paint(plan, ring | (f.oval(24, 11, 2.4, 2.4) & ~f.oval(24, 11, 1.4, 1.4)), PLAN[3])
    for a in range(5):
        t = -math.pi / 2 + a * 2 * math.pi / 5
        pixel.rect(plan, int(24 + 6.4 * steady.cos(t)) - 0, int(11 + 5.6 * steady.sin(t)), 2, 2, "#ffffff")
    for x, y, n in ((14, 4, 3), (14, 6, 2), (31, 15, 3), (30, 17, 4)):
        pixel.rect(plan, x, y, n, 1, PLAN[3])
    tools = f.merge([f.paint((3 + k * 2, 8 + k, 1, 11 - k * 2, STEEL[2] if k % 2 else STEEL[3]), (3 + k * 2, 14 - k // 2, 1, 5 - k + k // 2, (RED, BLUE, GREEN, BRASS)[k][2]), line=False) for k in range(4)])
    cloth = f.paint((2, 6, 9, 14, PANEL[3]), (2, 19, 9, 1, PANEL[1]), line=False)
    parts = f.merge([f.paint((38 + k * 3, 4, 2, 2, BRASS[3]), (38 + k * 3, 5, 2, 1, BRASS[1]), line=False) for k in range(3)] + [f.paint((38, 8, 8, 5, PAPER[0]), (38, 12, 8, 1, PAPER[1]), (39, 9, 5, 1, INK), (39, 11, 4, 1, INK), line=False)])
    return f.end([front, top, f.layer(plan), cloth, tools, parts, cup(f, 39, 14)])


CUP = ".www.\nwkkkw\nWcccHh\nWccc.h\nWccCH.\n.ccC.."


def cup(f: Room, x: int, y: int, r: list[str] = PANEL) -> np.ndarray:
    return f.grid(CUP, {"w": r[4], "k": "#5a3a2e", "W": r[4], "c": r[2], "C": r[1], "H": r[1], "h": r[1]}, x, y)


def cup_sideboard() -> np.ndarray:
    """Seven cups of coffee with a label before each: the day on which it went cold. The last one is still full."""
    f = Room(3, 2)
    layers = [f.bench(1, 14, 46, 7, "umber", "umber")]
    for k in range(7):
        layers.append(f.paint((4 + k * 6, 25, 5, 3, blend(WALNUT[2], WALNUT[3], 0.5)), (6 + k * 6, 26, 1, 1, BRASS[3]), line=False))
        layers.append(cup(f, 2 + k * 6, 11, (PANEL, [*GLASS[:3], GLASS[3], GLASS[4]], PANEL, [*ROSE, "#fbe6e2"], PANEL, [*BLUE], PANEL)[k]))
        layers.append(f.paint((3 + k * 6, 18, 3, 2, PAPER[0]), line=False))
    return f.end(layers, (25, 30.4, 22, 1.4))


def map_easel() -> np.ndarray:
    """The official chart of the archipelago, with everything that is wrong with it, in red, in a very neat hand."""
    f = Room(2, 3)
    w = WALNUT
    legs = [f.limb([(9, 28), (5, 46)], [2.4, 2], "umber"), f.limb([(23, 28), (27, 46)], [2.4, 2], "umber"), f.paint((15, 3, 2, 34, w[2]), (15, 3, 1, 34, w[3]), (3, 33, 26, 3, w[2]), (3, 33, 26, 1, w[3]))]
    sheet = f.paint((1, 8, 30, 25, PAPER[0]), (30, 8, 1, 25, PAPER[1]), (1, 32, 30, 1, PAPER[1]))
    img = pixel.new(f.w, f.h)
    pixel.rect(img, 5, 11, 22, 17, "#a9d6d4")
    pixel.rect(img, 5, 11, 22, 1, "#8cc2c4")
    for x, y, wide, tall, color in ((7, 22, 5, 3, GREEN[3]), (14, 23, 4, 3, WOOD[1]), (10, 15, 5, 4, GREEN[2]), (18, 14, 4, 3, WOOD[1]), (23, 17, 3, 5, GLASS[1]), (19, 21, 3, 3, RED[1])):
        pixel.rect(img, x + 1, y, wide - 2, tall, color)
        pixel.rect(img, x, y + 1, wide, tall - 2, color)
    ring = f.oval(20, 15.5, 4, 3.6) & ~f.oval(20, 15.5, 3, 2.6)
    red = RED[2]
    marks = f.merge([f.fill((ring, red), line=False), curve(f, [(23, 13), (26, 9)], red), f.scribble(20, 9, 6, 1, red), f.scribble(3, 30, 10, 1, red), f.scribble(16, 30, 8, 1, red), curve(f, [(7, 27), (11, 27)], red),
                     f.dots([(3, 13, red), (3, 14, red), (3, 16, red), (28, 19, red), (28, 20, red), (28, 22, red), (16, 19, red), (17, 18, red), (15, 18, red), (17, 20, red), (15, 20, red)])])
    return f.end([*legs, sheet, f.layer(img, line=False), marks, f.paint((13, 6, 6, 3, BRASS[2]), (13, 6, 6, 1, BRASS[4]))], (18, 46.6, 13, 1.4))


def tide_clock(frame: int) -> np.ndarray:
    """It shows the hour and the height of the water. The pendulum is an hourglass, which she finds excessive."""
    f, b, w = Room(1, 3), BRASS, WALNUT
    case = f.paint((2, 8, 12, 37, w[2]), (2, 8, 1, 37, w[3]), (13, 8, 1, 37, w[1]), (1, 6, 14, 3, w[2]), (1, 6, 14, 1, w[3]), (1, 42, 14, 4, w[2]), (1, 42, 14, 1, w[3]), (1, 45, 14, 1, w[1]), (4, 22, 8, 18, w[0]))
    dial = f.oval(8, 14, 5, 5)
    face = f.fill((dial, b[2]), (dial & (f.xx + f.yy < 20), b[4]), (f.oval(8, 14, 3.9, 3.9), "#fff8e4"))
    hands = f.fill((f.stroke((8, 14), (8, 11)) | f.stroke((8, 14), (10, 15)), INK), line=False)
    dx = (-1, 0, 1, 0)[frame]
    swing = f.merge([f.fill((f.stroke((8, 22), (8 + dx, 31)), b[2]), line=False), f.grid("bbb\n.s.\nbsb", {"b": b[3], "s": CRYSTAL[2]}, 7 + dx, 32, line=False)])
    top = f.grid("..b..\n.bBb.\nbB.bb\n.bbb.", {"b": b[2], "B": b[4]}, 5, 2)
    return f.end([case, top, face, hands, swing], (10, 45.6, 7, 1.4))


def glyph_case() -> np.ndarray:
    """Two broken pieces of old writing. Between them runs the thread with which a girl taught herself to read it."""
    f, s, b = Room(2, 2), RAMP["bridge_stone"], BRASS
    case = f.paint((1, 3, 30, 21, b[2]), (1, 3, 30, 1, b[4]), (1, 3, 1, 21, b[3]), (30, 3, 1, 21, b[1]), (3, 5, 26, 17, "#24454c"), (3, 24, 3, 7, b[1]), (26, 24, 3, 7, b[1]), (3, 27, 26, 1, b[2]))
    left, right = f.shape([(4, 6), (13, 6), (11, 11), (13, 16), (11, 21), (4, 21)]), f.shape([(19, 6), (28, 6), (28, 21), (17, 21), (19, 16), (16, 12)])
    stone = lambda m: f.fill((m, s[2]), (m & ~pixel.shift(m, 1, 1), s[3]), (m & ~pixel.shift(m, -1, -1), s[1]))
    glyph = "c.c\nccc\n.c.\n\n.cc\nc..\ncc.\n\nccc\n.c."
    thread = [curve(f, a, RED[2]) for a in ([(9, 8), (14, 10), (21, 8)], [(9, 13), (15, 14), (22, 17)], [(9, 19), (14, 18), (21, 12)])]
    pins = f.dots([(x, y, b[4]) for x, y in ((9, 8), (21, 8), (9, 13), (22, 17), (9, 19), (21, 12))])
    return f.end([case, stone(left), stone(right), *[f.grid(glyph, {"c": CRYSTAL[1]}, x, 8, line=False) for x in (5, 24)], *thread, pins], (18, 30.6, 13, 1.3))


def made_bed() -> np.ndarray:
    """The corners are folded at forty-five degrees. It has been a desk since the spring."""
    f, v, b = Room(2, 3), VIOLET, BRASS
    frame = f.paint((2, 6, 28, 9, WALNUT[2]), (2, 6, 28, 1, WALNUT[3]), (2, 42, 28, 5, WALNUT[2]), (2, 42, 28, 1, WALNUT[3]), (2, 46, 28, 1, WALNUT[1]), (1, 4, 3, 5, b[2]), (1, 4, 2, 1, b[4]), (28, 4, 3, 5, b[2]), (28, 4, 2, 1, b[4]))
    sheet = f.paint((3, 12, 26, 9, PANEL[3]), (3, 20, 26, 1, PANEL[1]))
    pillow = f.paint((6, 11, 20, 7, "#ffffff"), (6, 17, 20, 1, PANEL[2]), (25, 12, 1, 6, PANEL[2]))
    cover = f.paint((3, 21, 26, 22, v[2]), (3, 21, 26, 1, v[3]), (3, 22, 1, 20, v[3]), (28, 22, 1, 21, v[1]), (3, 42, 26, 1, v[1]), (3, 23, 26, 1, b[3]), (3, 40, 26, 1, b[2]))
    papers = [f.paper(6 + (k % 3) * 7, 25 + k // 3 * 8, 6, 7, 2) for k in range(5)]
    fold = f.fill((f.shape([(3, 36), (9, 43), (3, 43)]), v[1]), line=False)
    return f.end([frame, sheet, pillow, cover, fold, *papers], (18, 46.6, 14, 1.4))


def writing_desk() -> np.ndarray:
    """A notebook, a pen parallel to it, a lamp that burns oil because the others burn nothing."""
    f = Room(3, 2)
    book = f.merge([f.paint((12, 12, 14, 7, LEATHER[1]), (13, 11, 12, 7, PAPER[0]), (19, 11, 1, 7, PAPER[1]), (13, 17, 12, 1, PAPER[1])), f.scribble(14, 12, 4, 3), f.scribble(21, 12, 3, 2)])
    pen = f.paint((37, 12, 1, 6, BRASS[3]), (37, 11, 1, 1, INK), line=False)
    ink = f.paint((41, 13, 4, 4, BLUE[1]), (41, 13, 3, 1, BLUE[3]), (42, 12, 2, 1, BRASS[3]))
    stack = [f.paint((2, 15 - k * 2, 10, 2, (TEAL, ROSE, BLUE, VIOLET)[k][2]), (2, 16 - k * 2, 10, 1, (TEAL, ROSE, BLUE, VIOLET)[k][1]), (10, 15 - k * 2, 2, 2, PAPER[1])) for k in range(4)]
    return f.end([f.bench(1, 11, 46, 9, "glassroom_wood"), *stack, book, pen, ink, oil_lamp(f, 29, 18)], (25, 30, 22, 1.8))


def weed() -> np.ndarray:
    """A flower in a glass from the laboratory, on the sill. It has a label. The label says: a weed."""
    f = Room(1, 2)
    glass = f.paint((6, 16, 4, 7, "#cdeee0"), (6, 16, 1, 7, "#f4fffa"), (6, 19, 4, 4, LAGOON[3]), (5, 15, 6, 1, STEEL[3]))
    bloom = f.grid(".pp.pp.\npPPyPPp\n.PyyyP.\npPPyPPp\n.pp.pp.", {"p": RAMP["bougainvillea"][3], "P": RAMP["bougainvillea"][2], "y": AMBER[3]}, 4, 9)
    stalk = f.paint((7, 14, 1, 8, GREEN[2]), (8, 16, 1, 2, GREEN[3]), line=False)
    return f.end([glass, stalk, bloom, f.paint((10, 20, 5, 3, PAPER[0]), (11, 21, 3, 1, INK))])


def travel_bag(opened: bool) -> np.ndarray:
    """One bag. Everything in it is rolled, and there is room for a book."""
    f, r = Room(1, 2), LEATHER
    body = f.paint((1, 21, 14, 10, r[2]), (1, 21, 14, 1, r[3]), (1, 29, 14, 2, r[1]), (3, 24, 2, 5, BRASS[2]), (11, 24, 2, 5, BRASS[2]))
    if opened:
        rolls = [f.paint((x, y, 3, 9, PAPER[0]), (x + 2, y, 1, 9, PAPER[1]), (x, y + 4, 3, 1, ribbon)) for x, y, ribbon in ((3, 14, RED[2]), (7, 12, TEAL[2]), (11, 15, VIOLET[2]))]
        lid = f.paint((1, 15, 14, 5, r[1]), (1, 15, 14, 1, r[2]))
        return f.end([lid, *rolls, body], (9, 31, 8, 1.2))
    return f.end([f.paint((5, 16, 6, 1, r[1]), (4, 17, 1, 3, r[1]), (11, 17, 1, 3, r[1])), body, f.paint((1, 19, 14, 5, r[2]), (1, 19, 14, 1, r[3]), (6, 23, 4, 3, BRASS[3]))], (9, 31, 8, 1.2))


# The page --------------------------------------------------------------------------------------------

def placer(page: Page):
    """A function that puts a thing on the page: one picture, frames, or states with `frames` pictures each."""

    def put(name: str, *pictures: np.ndarray, states: list[str] | None = None, frames: int = 1, glow: bool = False) -> None:
        page.thing(name, [list(pictures[k:k + frames]) for k in range(0, len(pictures), frames)], states)
        if glow:
            page.info["objects"][name]["glow"] = True

    return put


def furnish(page: Page) -> None:
    put = placer(page)
    for kind in ("a", "b", "c", "white"):
        put("chalk_" + kind, chalk_wall(kind))
    put("chalk_floor", chalk_floor())
    page.new_row()
    put("door_light", door_light())
    put("door_posts", door_posts())
    put("doormat", doormat())
    put("globe_lamp", globe_lamp(False), globe_lamp(True), states=["dark", "lit"])
    put("standing_lamp", standing_lamp(False), standing_lamp(True), states=["dark", "lit"])
    page.new_row()
    put("globe_lamp_light", *[globe_light(k) for k in range(4)], frames=4, glow=True)
    put("standing_lamp_light", *[standing_light(k) for k in range(4)], frames=4, glow=True)
    put("relay_light", *[relay_light(k) for k in range(4)], frames=4, glow=True)
    put("oil_lamp_light", *[oil_light(k) for k in range(4)], frames=4, glow=True)
    page.new_row()
    put("study_window", window(False))
    put("study_window_night", window(True), glow=True)
    put("work_table", work_table())
    put("map_easel", map_easel())
    put("writing_desk", writing_desk())
    page.new_row()
    put("book_wall_a", book_wall(0))
    put("book_wall_b", book_wall(1))
    put("globe_stand", globe_stand())
    put("untidy_drawers", untidy_drawers())
    put("cup_sideboard", cup_sideboard())
    put("glyph_case", glyph_case())
    page.new_row()
    put("orrery", *[orrery(k) for k in range(4)], frames=4)
    put("tide_clock", *[tide_clock(k) for k in range(4)], frames=4)
    put("made_bed", made_bed())
    put("weed", weed())
    put("travel_bag", travel_bag(True), travel_bag(False), states=["open", "shut"])
    page.new_row()
