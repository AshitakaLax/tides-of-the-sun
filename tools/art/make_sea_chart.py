"""The sea chart at the helm: a sheet of parchment without islands, and the seven islands that come out
of the clouds one after the other.

    assets/ui/sea_chart.png          640x240. The middle 320 pixels are enough to understand it.
    assets/ui/sea_chart_islands.png  frames of 64x48: a row for each island in the order of the story,
                                     columns: hidden under clouds, known, chosen

The game centers the island pictures at the places in `PLACES` and lays a text window over the lowest
46 rows between x = 165 and 475, so the rose and the creatures keep away from there.
"""

from __future__ import annotations

import json
import math

import numpy as np

import pixel
import steady
from houses import RAMP, blend
from rooms import AMBER, BRASS, CREAM, IRON, RED, ROCK, WOOD, Room

W, H = 640, 240
PAPER = ("#7a5636", "#b98f5c", "#d9b985", "#ecd5a4", "#f5e5bd")
INK, FAINT, WASH = "#5a3a30", "#c4a06c", "#b9cba6"
PLACES = {"verbena_cay": (198, 158), "port_brass": (264, 108), "mistwood_isle": (336, 150), "crownhaven_atoll": (320, 58),
          "starlight_shoals": (402, 102), "obsidian_channel": (408, 158), "mount_ignis": (446, 52)}
LEAF, SAND, SEA, ROOF, VIOLET, BLUE = (RAMP[n] for n in ("leaf", "sand", "shallow", "roof", "violet", "blue"))
CORAL, MINT, LIME, LIMESTONE = (RAMP[n] for n in ("room_coral", "room_mint", "room_lime", "room_brick"))


# The sheet -------------------------------------------------------------------------------------------

def noise(seed: int, scale: int) -> np.ndarray:
    """Soft blotches between 0 and 1."""
    rng = np.random.default_rng(seed)
    small = rng.random((H // scale + 3, W // scale + 3))
    yy, xx = np.mgrid[0:H, 0:W] / scale
    y, x = yy.astype(int), xx.astype(int)
    fy, fx = yy - y, xx - x
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (small[y, x] * (1 - fy) + small[y + 1, x] * fy) * (1 - fx) + (small[y, x + 1] * (1 - fy) + small[y + 1, x + 1] * fy) * fx


def rose(f: Room, img: np.ndarray, cx: int, cy: int, r: int) -> None:
    """A compass rose with the sun of the Sun-Key in its middle."""
    d = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
    pixel.paint(img, d < r + 1.5, INK)
    pixel.paint(img, d < r + 0.5, PAPER[4])
    pixel.paint(img, (d < r - 2) & (d > r - 3.2), PAPER[1])
    a = np.degrees(steady.arctan2(f.yy + 0.5 - cy, f.xx + 0.5 - cx))
    pixel.paint(img, (d < r + 0.5) & (d > r - 2) & (np.mod(a, 20) < 10), BRASS[2])
    for k in range(8):
        turn = k * math.pi / 4
        long, wide = ((r + 5, 4.2) if k % 2 == 0 else (r - 5, 3.4))
        tip = (cx + steady.cos(turn) * long, cy + steady.sin(turn) * long)
        for side in (-1, 1):
            root = (cx + steady.cos(turn + side * math.pi / 4) * wide * 1.3, cy + steady.sin(turn + side * math.pi / 4) * wide * 1.3)
            mask = f.shape([(cx, cy), root, tip])
            dark, light = (RED[1], RED[3]) if k == 6 else (RAMP["teal"][1], RAMP["teal"][3]) if k % 2 == 0 else (BRASS[1], BRASS[4])
            pixel.paint(img, mask, dark if side == 1 else light)
    pixel.paint(img, d < 5, INK)
    pixel.paint(img, d < 4, AMBER[2])
    pixel.paint(img, d < 2, AMBER[4])
    pixel.over(img, f.words("N", cx - 1, cy - r - 12, INK))


def line(f: Room, img: np.ndarray, a: tuple[float, float], b: tuple[float, float], color: str, dash: int = 0) -> None:
    mask = f.stroke(a, b)
    if dash:
        mask &= (f.xx + f.yy) % (dash * 2) < dash
    pixel.paint(img, mask, color)


WAVE = ".xx....\nx..x..x\n....xx."
WHALE = """
..............xx..xx
...............xxxx.
.....x..x.......xx..
......xx.......xix..
......x.......xix...
...xxxxxxx...xix....
..xiiiiiiixxxiix....
.xiiiiiiiiiiiiix....
xiieiiiiiiiiiix.....
xiiiiiiiiiiiix......
.xwwwwwwiiixx.......
..xxxwwxxxx.........
.....xx.............
"""
SERPENT = """
...xxxx.........................
..xiiiix........................
.xieiiiix.......xxxx............
xiiiiiiix......xiiiix.......xx..
.xxxxiiix.....xiixxiix.....xix..
.....xiix....xiix..xiix...xiix..
.....xiix....xix....xix..xiix...
.....xiix....xix....xiix.xix....
xx.x.xiixxx.xxix.x..xxix.xixx.x.
..x.x.....x.....x.xx....x....x.x
"""
OCTOPUS = """
.....xxxxx......
....xiiiiix.....
...xiiiiiiix....
...xieiieiix....
...xiiiiiiix....
.xxxiiiiiiixxx..
xiixxixxixxiiix.
xix.xixxix.xxix.
xix.xix.xix.xix.
.xixxix.xixxix..
..xx.x...x.xx...
"""
FISH = """
...xxxx...x
..xiiiix.xx
.xeiiiiixix
.xiiiiiixix
..xiiiix.xx
...xxxx...x
"""


def sheet() -> np.ndarray:
    f = Room(40, 15)
    img = pixel.new(W, H)
    pixel.rect(img, 0, 0, W, H, PAPER[3])
    blot = noise(7, 46) * 0.65 + noise(8, 17) * 0.35
    pixel.paint(img, blot > 0.60, blend(PAPER[3], PAPER[4], 0.6))
    pixel.paint(img, blot < 0.38, blend(PAPER[3], PAPER[2], 0.45))
    # Age comes in from the edges.
    edge = np.minimum(np.minimum(f.yy, H - 1 - f.yy), np.minimum(f.xx, W - 1 - f.xx) * 0.5) + noise(9, 11) * 12
    pixel.paint(img, edge < 13, PAPER[2])
    pixel.paint(img, edge < 7, PAPER[1])
    # The sea itself is a thin green wash.
    inside = f.box(14, 16, W - 28, H - 32)
    wash = inside & (noise(11, 34) * 0.7 + noise(12, 13) * 0.3 > 0.47)
    pixel.paint(img, wash, blend(PAPER[3], WASH, 0.45))
    # Folds in the parchment.
    for x in (160, 320, 480):
        pixel.paint(img, (f.xx == x) & (noise(13, 9) > 0.3), blend(PAPER[2], PAPER[1], 0.3))
        pixel.paint(img, (f.xx == x + 1) & (noise(13, 9) > 0.3), PAPER[4])
    # Rhumb lines from the rose and from a second center in the east.
    for cx, cy, n in ((206, 58, 16), (560, 176, 16)):
        for k in range(n):
            a = k * 2 * math.pi / n + 0.01
            mask = f.stroke((cx, cy), (cx + steady.cos(a) * 700, cy + steady.sin(a) * 700))
            pixel.paint(img, mask & inside, blend(PAPER[3], FAINT, 0.55))
    # Shoals: dotted lines around the places where the land is.
    for k, (x, y) in enumerate(PLACES.values()):
        d = steady.hypot((f.xx - x) / 1.25, (f.yy - y - 2) * 1.12) + (noise(20 + k, 12) - 0.5) * 9
        pixel.paint(img, (d < 25), blend(PAPER[3], WASH, 0.85))
        pixel.paint(img, (d >= 28) & (d < 29.2) & ((f.xx + f.yy) % 3 < 2), blend(FAINT, INK, 0.35))
    rng = np.random.default_rng(5)
    busy = lambda x, y, pad: any(abs(x - px) < 34 + pad and abs(y - py) < 25 + pad for px, py in PLACES.values()) or steady.hypot(x - 206, y - 58) < 40
    taken: list[tuple[int, int]] = [(258, 166), (383, 44), (462, 176), (108, 60), (560, 64), (118, 186), (520, 130), (52, 130), (600, 200)]
    def free(x: int, y: int, far: int) -> bool:
        return not busy(x, y, 6) and all(abs(x - a) > far or abs(y - b) > 14 for a, b in taken)
    for _ in range(900):  # little waves
        x, y = int(rng.integers(22, W - 30)), int(rng.integers(24, H - 28))
        if free(x, y, 26):
            taken.append((x, y))
            if len(taken) % 3:
                pixel.grid(img, x, y, WAVE, {"x": blend(FAINT, INK, 0.25)})
            else:
                number = str(int(rng.integers(1, 6)) * 10 + int(rng.choice([1, 2, 3, 4, 5, 8])))
                if "6" in number or "7" in number or "9" in number:
                    number = "12"
                pixel.over(img, f.words(number, x, y, blend(FAINT, INK, 0.5)))
    # Creatures, in the ink of whoever was bored on that voyage.
    def beast(rows: str, x: int, y: int, body: str, mirror: bool = False) -> None:
        if mirror:
            rows = "\n".join(row[::-1] for row in rows.strip("\n").split("\n"))
        pixel.grid(img, x, y, rows, {"x": INK, "i": body, "e": INK, "w": PAPER[4]})
    beast(WHALE, 247, 158, blend(BLUE[2], PAPER[3], 0.45))
    beast(SERPENT, 368, 34, blend(LEAF[2], PAPER[3], 0.35))
    beast(FISH, 458, 172, blend(RAMP["coral_gold"][2], PAPER[3], 0.3))
    beast(FISH, 474, 180, blend(RAMP["coral_gold"][2], PAPER[3], 0.3))
    beast(OCTOPUS, 100, 52, blend(CORAL[2], PAPER[3], 0.3))
    beast(SERPENT, 540, 58, blend(RAMP["teal"][2], PAPER[3], 0.35), True)
    beast(WHALE, 108, 180, blend(BLUE[2], PAPER[3], 0.45), True)
    beast(FISH, 514, 126, blend(RAMP["coral_gold"][2], PAPER[3], 0.3), True)
    beast(OCTOPUS, 592, 192, blend(VIOLET[2], PAPER[3], 0.3))
    beast(FISH, 46, 126, blend(RAMP["coral_gold"][2], PAPER[3], 0.3))
    rose(f, img, 206, 58, 22)
    # The frame: two lines and a scale of dark and light between them, with a corner sun at each end.
    for y0 in (6, H - 12):
        pixel.rect(img, 6, y0 - 1, W - 12, 7, INK)
        pixel.rect(img, 7, y0, W - 14, 5, PAPER[4])
        for x in range(8, W - 8, 40):
            pixel.rect(img, x, y0 + 1, 20, 3, blend(INK, RED[1], 0.35))
        pixel.rect(img, 6, y0 + (8 if y0 == 6 else -4), W - 12, 1, blend(FAINT, INK, 0.4))
    for x0 in (6, W - 12):
        pixel.rect(img, x0 - 1, 6, 7, H - 12, INK)
        pixel.rect(img, x0, 7, 5, H - 14, PAPER[4])
        for y in range(16, H - 24, 40):
            pixel.rect(img, x0 + 1, y, 3, 20, blend(INK, RED[1], 0.35))
    for cx in (9, W - 10):
        for cy in (9, H - 10):
            d = steady.hypot(f.xx + 0.5 - cx, f.yy + 0.5 - cy)
            pixel.paint(img, d < 8, INK)
            pixel.paint(img, d < 7, BRASS[2])
            pixel.paint(img, d < 4, AMBER[3])
    return img


# The islands -----------------------------------------------------------------------------------------

def land(f: Room, points: list[tuple[float, float]], top: list[str], cliff: list[str], deep: int = 5) -> list[np.ndarray]:
    """A piece of land seen from the south and a little from above: its top, and a cliff below it."""
    mask = f.shape(points)
    whole = mask.copy()
    for k in range(1, deep + 1):
        whole |= pixel.shift(mask, 0, k)
    front = whole & ~mask
    return [f.fill((whole, cliff[2]), (front & (f.xx % 7 < 2), cliff[1]), (front & (f.xx % 7 == 3), cliff[3]), (mask, top[2]), (mask & ~pixel.shift(mask, 0, 2), top[3]), (mask & ~pixel.shift(mask, 0, -2), top[1]),
                   (mask & ((f.xx * 3 + f.yy * 5) % 13 == 0), top[1]))]


def house(f: Room, x: int, y: int, wall: str, roof: str = ROOF[2], w: int = 4, h: int = 3) -> np.ndarray:
    return f.paint((x, y, w, h, wall), (x, y - 2, w, 2, roof), (x, y - 2, w - 1, 1, blend(roof, "#ffffff", 0.3)), (x + 1, y + 1, 1, 1, INK))


def windmill(f: Room, x: int, y: int) -> list[np.ndarray]:
    sails = f.merge([f.limb([(x - 4, y - 5), (x + 4, y + 3)], [1.6, 1.6], "canvas"), f.limb([(x + 4, y - 5), (x - 4, y + 3)], [1.6, 1.6], "canvas")])
    return [f.fill((f.shape([(x - 2, y), (x + 2, y), (x + 3, y + 10), (x - 3, y + 10)]), "#fff8ea"), (f.shape([(x + 1, y), (x + 2, y), (x + 3, y + 10), (x + 1, y + 10)]), CREAM[1])), f.paint((x - 2, y - 3, 4, 3, ROOF[2])), sails]


def tree(f: Room, x: int, y: int) -> np.ndarray:
    return f.fill((f.oval(x, y, 2.6, 2.4), LEAF[1]), (f.oval(x - 0.6, y - 0.8, 1.4, 1.2), LEAF[3]))


def verbena(f: Room) -> list[np.ndarray]:
    """A cupped green hand of limestone, with windmills on its knuckles."""
    layers = land(f, [(8, 26), (13, 17), (24, 12), (40, 11), (52, 17), (57, 26), (50, 32), (41, 27), (32, 25), (24, 28), (16, 33)], LEAF, LIMESTONE, 6)
    cave = f.fill((f.oval(14.6, 35, 2.6, 3.4), RAMP["teal"][1]), (f.oval(14.6, 36, 1.6, 2), RAMP["teal"][3]))
    beach = f.fill((f.shape([(24, 33), (32, 29), (41, 32), (36, 37), (28, 37)]), SAND[3]), (f.shape([(24, 33), (32, 29), (34, 30), (28, 37)]), SAND[4 if len(SAND) > 4 else 3]))
    return [beach, *layers, cave, *windmill(f, 21, 9), *windmill(f, 43, 7), house(f, 29, 17, "#fff8ea"), house(f, 34, 19, SAND[3]), house(f, 38, 16, "#fff8ea"), tree(f, 50, 23), tree(f, 13, 25), tree(f, 27, 22)]


def port_brass(f: Room) -> list[np.ndarray]:
    """A horseshoe of terraces around the harbor, a white tower, a spit of sand."""
    back = land(f, [(8, 30), (9, 16), (18, 8), (33, 5), (48, 9), (56, 18), (55, 30), (46, 32), (45, 24), (38, 19), (26, 19), (19, 24), (18, 33)], LEAF, SAND, 4)
    bay = f.fill((f.oval(32, 29, 13, 9), SEA[2]), (f.oval(30, 27, 8, 4), SEA[3]), line=False)
    spit = f.fill((f.shape([(47, 34), (52, 32), (47, 40), (34, 43), (32, 41), (43, 38)]), SAND[3]), (f.shape([(47, 34), (52, 32), (50, 35), (46, 38)]), SAND[2]))
    homes = [house(f, x, y, c) for x, y, c in ((14, 14, CORAL[2]), (20, 11, SAND[3]), (26, 9, MINT[2]), (40, 11, CORAL[2]), (46, 14, "#fff8ea"), (11, 21, MINT[2]), (17, 18, "#fff8ea"), (23, 16, CORAL[2]), (41, 17, MINT[2]), (48, 21, CORAL[2]), (11, 28, CORAL[2]), (49, 27, SAND[3]))]
    tower = [f.paint((31, 5, 6, 14, "#ffffff"), (35, 5, 2, 14, CREAM[1]), (30, 4, 8, 2, BRASS[2]), (32, 8, 3, 4, "#33405e"), (33, 9, 1, 2, BRASS[3])), f.fill((f.shape([(30, 4), (38, 4), (34, -1)]), ROOF[2]))]
    boats = f.merge([f.paint((29, 31, 5, 1, WOOD[1]), (31, 27, 1, 4, "#ffffff"), (32, 28, 1, 3, "#ffffff"))])
    return [bay, *back, spit, *homes, *tower, boats]


def mistwood(f: Room) -> list[np.ndarray]:
    """Three peaks like green teeth, a stepped temple, and mist that never quite leaves."""
    base = land(f, [(5, 34), (12, 27), (32, 24), (52, 27), (59, 34), (48, 39), (32, 41), (16, 39)], LEAF, ROCK, 3)
    def peak(x: int, top: int, wide: int) -> np.ndarray:
        mask = f.shape([(x - wide, 34), (x - wide * 0.45, top + 9), (x - 1, top), (x + 2, top), (x + wide * 0.5, top + 10), (x + wide, 34)])
        return f.fill((mask, LEAF[1]), (mask & (f.xx < x - (f.yy - top) * 0.1), LEAF[2]), (mask & ((f.xx * 2 + f.yy * 3) % 11 < 2), LEAF[0]), (mask & (f.xx < x - 1) & ((f.xx + f.yy * 2) % 9 == 0), LEAF[3]))
    temple = [f.paint((24, 31, 16, 4, ROCK[2]), (26, 28, 12, 3, ROCK[3]), (28, 25, 8, 3, ROCK[2]), (30, 22, 4, 3, ROCK[3]), (31, 30, 2, 5, "#3a4a4a"), (31, 23, 2, 2, AMBER[2]))]
    mist = [f.fill((f.oval(x, y, rx, ry) | f.oval(x + rx * 0.5, y - 1.4, rx * 0.5, ry), "#ffffff"), (f.oval(x, y + 1, rx * 0.9, ry * 0.5), "#dfeae6")) for x, y, rx, ry in ((15, 22, 10, 2.2), (48, 18, 11, 2.4), (33, 14, 7, 1.8), (32, 38, 13, 2))]
    return [peak(15, 9, 11), peak(50, 7, 12), peak(33, 3, 13), *base[:1], *temple, *mist]


def crownhaven(f: Room) -> list[np.ndarray]:
    """A ring of coral, a city with red roofs, a city of glass, and one white bridge between them."""
    ring = f.oval(32, 27, 28, 15) & ~f.oval(32, 27, 21, 9.6)
    lagoon = f.fill((f.oval(32, 27, 22, 10.4), SEA[2]), (f.oval(29, 25, 13, 4.4), SEA[3]), line=False)
    reef = f.fill((ring, RAMP["coral_pink"][2]), (ring & (f.yy < 27) & (steady.hypot((f.xx - 32) / 28, (f.yy - 27) / 15) > 0.92), RAMP["coral_pink"][3]), (ring & ((f.xx * 3 + f.yy * 7) % 11 < 3), SAND[3]))
    bridge = [f.paint((14, 25, 36, 3, "#ffffff"), (14, 27, 36, 1, CREAM[1])), f.fill(*[(f.box(x, 28, 2, 5), "#ffffff") for x in range(17, 48, 6)]), ]
    west = [f.fill((f.oval(12, 29, 9, 4.4), LEAF[2])), house(f, 5, 24, "#fff8ea"), house(f, 15, 24, "#fff8ea"), f.paint((9, 13, 6, 14, "#fff8ea"), (13, 13, 2, 14, CREAM[1]), (11, 20, 2, 3, INK)), f.fill((f.shape([(8, 13), (16, 13), (12, 5)]), RED[2]), (f.shape([(8, 13), (12, 13), (12, 5)]), RED[3])), f.paint((12, 2, 4, 2, BRASS[3]))]
    dome = lambda x, y, r: f.fill((f.oval(x, y, r, r) & (f.yy < y + 1), RAMP["cyan"][2]), (f.oval(x - r * 0.3, y - r * 0.3, r * 0.5, r * 0.5) & (f.yy < y + 1), "#ffffff"), (f.box(int(x - r), int(y + 1), int(r * 2), 3), "#e6eef0"))
    east = [f.fill((f.oval(51, 29, 9, 4.4), LEAF[2])), dome(45, 23, 4), dome(57, 24, 3.6), dome(51, 19, 6.4), f.paint((50, 8, 2, 5, STEEL_LIGHT))]
    return [lagoon, reef, *bridge, *west, *east]


STEEL_LIGHT = RAMP["steel"][3]


def starlight(f: Room) -> list[np.ndarray]:
    """Banks of sand, rafts with lanterns, and a round blue hole that nobody has measured."""
    banks = [f.fill((f.shape(p), SAND[3]), (f.shape(p) & ~pixel.shift(f.shape(p), 0, -2), SAND[2])) for p in ([(4, 22), (14, 15), (26, 14), (20, 19), (12, 26)], [(38, 9), (52, 11), (59, 19), (55, 21), (48, 15)], [(8, 37), (22, 40), (30, 38), (24, 44), (12, 42)], [(44, 40), (57, 32), (60, 34), (54, 42)])]
    hole = f.fill((f.oval(35, 27, 11, 7.4), SEA[3]), (f.oval(35, 27, 9, 5.8), BLUE[2]), (f.oval(35, 28, 7, 4), BLUE[1]), (f.oval(35, 28.6, 4.4, 2.2), "#1a2450"))
    def raft(x: int, y: int, color: str) -> list[np.ndarray]:
        return [f.paint((x, y, 10, 3, WOOD[3]), (x, y + 2, 10, 1, WOOD[1]), (x + 3, y - 4, 5, 4, color), (x + 3, y - 5, 5, 1, "#ffffff"), (x, y - 5, 1, 5, WOOD[1])), f.paint((x - 1, y - 6, 3, 3, AMBER[3]), (x, y - 5, 1, 1, "#ffffff"))]
    stars = [f.grid("..y..\n..y..\nyyWyy\n..y..\n..y..", {"y": AMBER[2], "W": "#ffffff"}, x, y) for x, y in ((19, 3), (46, 1))]
    return [*banks, hole, *raft(14, 30, VIOLET[2]), *raft(48, 27, CORAL[2]), *raft(29, 13, MINT[2]), *stars]


def obsidian(f: Room) -> list[np.ndarray]:
    """Two black cliffs, the stumps of the sea-towers, and the storm behind them."""
    storm = [f.fill((f.oval(x, y, rx, ry), VIOLET[1]), (f.oval(x - 2, y - 2, rx * 0.7, ry * 0.6), VIOLET[2])) for x, y, rx, ry in ((14, 9, 11, 6), (50, 9, 11, 6), (32, 7, 13, 6.4))]
    bolt = f.fill((f.shape([(34, 11), (29, 20), (32, 20), (29, 29), (37, 17), (33, 17), (37, 11)]), AMBER[3]))
    black = ["#1c1a2e", "#2e2b46", "#47446a", "#7a78a6"]
    def cliff(points: list[tuple[float, float]]) -> np.ndarray:
        mask = f.shape(points)
        return f.fill((mask, black[1]), (mask & ((f.xx * 2 + f.yy) % 9 < 3), black[2]), (mask & ~pixel.shift(mask, 1, 1), black[3]))
    tower = lambda x, y: f.paint((x, y, 6, 40 - y, IRON[2]), (x, y, 2, 40 - y, IRON[3]), (x + 1, y - 2, 1, 2, IRON[2]), (x + 4, y - 3, 1, 3, IRON[2]), (x + 2, y + 5, 2, 3, VIOLET[3]))
    foam = f.fill(*[(f.oval(x, 41, 7, 1.8), "#ffffff") for x in (12, 26, 40, 53)])
    return [*storm, bolt, tower(26, 24), tower(38, 28), cliff([(3, 41), (5, 20), (12, 14), (19, 17), (24, 41)]), cliff([(43, 41), (46, 19), (53, 12), (59, 21), (61, 41)]), foam]


def ignis(f: Room) -> list[np.ndarray]:
    """A black cone with fire in its seams."""
    smoke = [f.fill((f.oval(x, y, rx, ry), ROCK[1]), (f.oval(x - 1, y - 1, rx * 0.6, ry * 0.6), ROCK[2])) for x, y, rx, ry in ((40, 5, 8, 4), (48, 3, 7, 3), (35, 9, 5, 3))]
    dark = ["#241a2c", "#3d2b3c", "#5c4050", "#8a6470"]
    mask = f.shape([(5, 40), (16, 27), (25, 11), (39, 11), (47, 26), (59, 40)])
    cone = f.fill((mask, dark[1]), (mask & (f.xx < 32 - (f.yy - 11) * 0.3), dark[2]), (mask & ((f.xx + f.yy * 2) % 13 < 2), dark[0]), (mask & ~pixel.shift(mask, 1, 1), dark[3]))
    crater = f.fill((f.oval(32, 11.6, 7.6, 2.8), RED[1]), (f.oval(32, 12, 6, 1.9), AMBER[2]), (f.oval(31, 11.8, 3, 1), AMBER[4]))
    seams = f.merge([f.limb(p, [2.2, 2, 1.8, 1.2], "amber") for p in ([(30, 13), (27, 21), (30, 28), (25, 38)], [(35, 13), (39, 20), (37, 27), (44, 36)], [(29, 24), (22, 28), (19, 33), (13, 38)])])
    shore = f.fill((f.shape([(3, 40), (16, 37), (32, 41), (48, 37), (61, 40), (50, 45), (32, 46), (14, 45)]), dark[2]), (f.shape([(3, 40), (14, 39), (32, 43), (50, 39), (61, 40), (50, 42), (32, 45), (14, 42)]), dark[1]))
    return [*smoke, shore, cone, seams, crater]


ISLANDS = {"verbena_cay": verbena, "port_brass": port_brass, "mistwood_isle": mistwood, "crownhaven_atoll": crownhaven, "starlight_shoals": starlight, "obsidian_channel": obsidian, "mount_ignis": ignis}


def clouds(f: Room, seed: int) -> np.ndarray:
    """A bank of cloud as people draw it on charts: round on top, flat below, a curl here and there."""
    rng = np.random.default_rng(40 + seed)
    puffs = [(x + int(rng.integers(-2, 3)), y + int(rng.integers(-1, 2)), r) for x, y, r in ((11, 29, 8), (21, 20, 10), (34, 15, 12), (46, 21, 10), (54, 30, 8), (32, 28, 14))]
    whole = f.box(8, 28, 48, 10) | f.oval(10, 33, 7, 5) | f.oval(54, 33, 7, 5)
    for x, y, r in puffs:
        whole |= f.oval(x, y, r, r)
    whole &= f.yy < 38
    layers = [f.fill((f.oval(20, 42, 13, 2.6) | f.oval(45, 41, 11, 2.2), "#fffaf0"), (f.box(8, 42, 50, 4) & (f.oval(20, 42, 13, 2.6) | f.oval(45, 41, 11, 2.2)), "#e4d8be")),
              f.fill((whole, "#fffaf0"), (whole & (f.yy > 33), "#e4d8be"), (whole & (f.yy == 33) & (f.xx % 9 < 5), "#e4d8be"))]
    # A line inside each puff, on its lower right side, and a curl in three of them.
    ink = "#b89f7c"
    for k, (x, y, r) in enumerate(puffs[:5]):
        d, a = steady.hypot(f.xx + 0.5 - x, f.yy + 0.5 - y), np.degrees(steady.arctan2(f.yy + 0.5 - y, f.xx + 0.5 - x))
        layers.append(f.fill((whole & (np.abs(d - r + 2) < 0.6) & (a > -40) & (a < 60), ink), line=False))
        if k in (0, 2, 3):
            c = [(x - 3, y + 3), (x - 4, y), (x - 2, y - 3), (x + 1, y - 3), (x + 2, y - 1), (x + 1, y + 1), (x - 1, y + 1)]
            layers.append(f.fill(*[(f.stroke(q, w), ink) for q, w in zip(c, c[1:])], line=False))
    return f.end(layers)


def pictures(name: str, number: int) -> list[np.ndarray]:
    f = Room(4, 3)
    known = f.end(ISLANDS[name](f))
    # Chosen: the same island with a line of gold around it, as if the sun stood on it alone.
    solid = known[..., 3] > 0
    chosen = pixel.new(f.w, f.h)
    pixel.paint(chosen, pixel.grow(pixel.grow(solid, True)), RED[1])
    pixel.paint(chosen, pixel.grow(solid, True), AMBER[3])
    pixel.over(chosen, known)
    return [clouds(f, number), known, chosen]


def main() -> None:
    pixel.save(sheet(), "ui/sea_chart.png")
    rows = [pictures(name, k) for k, name in enumerate(ISLANDS)]
    pixel.save(np.vstack([np.hstack(r) for r in rows]), "ui/sea_chart_islands.png")
    info = {"frame": [64, 48], "rows": list(ISLANDS), "columns": ["hidden", "known", "chosen"]}
    (pixel.ASSETS / "ui/sea_chart_islands.json").write_text(json.dumps(info, indent=1) + "\n")
    print("sea chart and", len(rows), "islands")


if __name__ == "__main__":
    main()
