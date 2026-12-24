"""Draws the other battle backgrounds of Verbena Cay, 640x240: two paths in the open and four caves.

As in `make_backgrounds.py` the horizon lies near y = 92, the ground starts at y = 120 and is pale and
calm from y = 150 to 225, and the middle 320 pixels hold the one thing that names the place.
"""

from __future__ import annotations

import math
import sys

import numpy as np

import palette
import pixel
from make_backgrounds import CLOUD, FAR_LEAF, GROUND_Y, NEAR_LEAF, SEA_Y, SKY, SKY_AT, STONE, XX, YY, noise, open_sea, windmill
from rig import Rig
from scenery import H, W, bands, bushes, cumulus, facets, ridge, under

RAMP, mix = palette.RAMPS, palette.mix
LEAF, GRASS, ROAD, SAND, MOSS = (RAMP[n] for n in ("leaf", "grass", "road", "sand", "moss"))
PAPER = Rig(W, H)


# Ground --------------------------------------------------------------------------------------------

def depth(top: int = GROUND_Y) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """How near each row is, 0 to 1, and coordinates on the ground that shrink toward the far edge."""
    near = np.clip((YY - top + 14) / (H - top + 14), 0.02, 1)
    return near, (XX - 320) / (18 + 74 * near), 5.2 / (0.32 + near)


def patches(img: np.ndarray, area: np.ndarray, value: np.ndarray, tones: list[str], steps: list[float]) -> None:
    """Flat tones by value. Every border has a row or two of broken pixels."""
    for tone, least in zip(tones, [-99.0] + steps):
        pixel.paint(img, area & (value >= least), tone)
        pixel.paint(img, area & (value >= least - 0.05) & (value < least) & ((XX + YY * 2) % 4 == 0), tone)


def dashes(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, colors: list[str], count: int, long: tuple[int, int] = (2, 9), top: int = GROUND_Y) -> None:
    """Short level strokes that grow toward the viewer."""
    for _ in range(count):
        x, y = int(rng.integers(0, W)), int(rng.integers(top, H))
        t = (y - top) / (H - top)
        n = int(long[0] + (long[1] - long[0]) * t * rng.uniform(0.5, 1.2)) + 1
        stroke = (YY == y) & (XX >= x) & (XX < x + n)
        if area[y, min(x, W - 1)] and area[y, min(x + n, W - 1)]:
            pixel.paint(img, stroke, colors[int(rng.integers(0, len(colors)))])


def tufts(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, ramp: list[str], count: int, tall: tuple[float, float]) -> None:
    """Blades of grass in small fans, the far ones first."""
    spots = sorted((int(rng.integers(GROUND_Y - 4, H)), int(rng.integers(0, W))) for _ in range(count))
    for y, x in spots:
        if not area[min(y, H - 1), x]:
            continue
        t = (y - GROUND_Y + 4) / (H - GROUND_Y + 4)
        size = tall[0] + (tall[1] - tall[0]) * t
        for k in range(3 + int(size // 4)):
            lean, length = rng.uniform(-0.5, 0.5), size * rng.uniform(0.55, 1)
            shade = ramp[int(rng.integers(1, 4))]
            for i in range(int(length)):
                pixel.put(img, int(x + k - 1 + lean * i * i / max(length, 1)), y - i, shade if i < length - 2 else ramp[min(ramp.index(shade) + 1, len(ramp) - 1)])


def flowers(img: np.ndarray, rng: np.random.Generator, spots: list[tuple[int, int, int, int]], ramps: list[str]) -> None:
    """Loose groups of small round blossoms: middle, spread and number."""
    for x, y, spread, count in spots:
        for i in range(count):
            px, py = int(x + rng.normal(0, spread)), int(y + rng.normal(0, spread * 0.22))
            r = RAMP[ramps[i % len(ramps)]]
            pixel.rect(img, px, py + 1, 1, 4, LEAF[1])
            pixel.grid(img, px - 1, py - 1, ".b.\nbcb\n.a.", {"a": r[1], "b": r[2], "c": r[3]})


def pebbles(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, ramp: list[str], count: int) -> None:
    for y, x in sorted((int(rng.integers(GROUND_Y + 6, H - 1)), int(rng.integers(2, W - 4))) for _ in range(count)):
        if area[y, x]:
            n = 1 + int((y - GROUND_Y) / 45 * rng.uniform(0.6, 1.3))
            pixel.rect(img, x, y - n // 2, n + 1, max(n // 2, 1) + 1, ramp[2])
            pixel.rect(img, x, y - n // 2, n, 1, ramp[3])
            pixel.rect(img, x, y + 1, n + 1, 1, ramp[1])


def sky(img: np.ndarray, rng: np.random.Generator, clouds: list[tuple[int, int, int, int]]) -> None:
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    for cx, base, w, h in clouds:
        cumulus(img, rng, cx, base, w, h, CLOUD)


def meadow(img: np.ndarray, line: np.ndarray, foot: int, rng: np.random.Generator, ramp: list[str], stripes: bool = False) -> np.ndarray:
    """A smooth grassy hill: light along its crest and on its left slopes, in three flat tones."""
    land = under(line, foot)
    below = YY - line[None, :]
    slope = np.convolve(np.gradient(line), np.ones(9) / 9, "same")[None, :]
    value = 0.9 - below / 26 - slope * 1.1 + 0.55 * noise(rng, XX / 34.0, YY / 9.0)
    patches(img, land, value, [ramp[1], mix(ramp[1], ramp[2], 0.5), ramp[2], ramp[3]], [-0.35, 0.1, 0.72])
    if stripes:
        rows = land & (below > 5) & ((below + XX * 0.28).astype(int) % 5 == 0) & (np.abs(noise(rng, XX / 60.0, YY / 30.0)) > 0.2)
        pixel.paint(img, rows, ramp[1])
    pixel.paint(img, land & (below < 1), ramp[3])
    return land


# Aqueduct Road -------------------------------------------------------------------------------------

def aqueduct(img: np.ndarray, x0: int, x1: int, top: int, foot: np.ndarray, bay: int, road_at: int) -> None:
    """The old stone water bridge across the valley, one arch after the other."""
    r = STONE
    body = (XX >= x0) & (XX < x1) & (YY >= top) & (YY < foot[None, :])
    at = (XX - road_at + bay // 2) % bay
    radius = bay / 2 - 5
    spring = top + 11 + radius
    hole = (abs(at + 0.5 - bay / 2) < radius) & ((YY > spring) | (np.hypot(at + 0.5 - bay / 2, YY + 0.5 - spring) < radius))
    wall = body & ~hole
    pixel.paint(img, wall, r[2])
    pixel.paint(img, wall & (at < 2), r[3])
    pixel.paint(img, wall & (at >= bay - 5) & (at < bay - 3), mix(r[1], r[2], 0.3))
    pixel.paint(img, wall & (at >= 3) & (at < 5) & (YY > spring - 2), r[1])
    pixel.paint(img, wall & ((YY - top) % 5 == 4) & ((at * 3 + YY * 7) % 11 < 6), mix(r[1], r[2], 0.45))
    ring = wall & (np.hypot(at + 0.5 - bay / 2, YY + 0.5 - spring) < radius + 2.4) & (YY <= spring)
    pixel.paint(img, ring, r[3])
    pixel.paint(img, ring & (at > bay / 2 + 4), r[1])
    # The shaded inside of every arch, on its left where the light does not reach.
    pixel.paint(img, body & hole & pixel.shift(wall, 2, 0), r[0])
    pixel.paint(img, body & hole & pixel.shift(wall, 0, 2) & (YY < spring), r[0])
    pixel.paint(img, body & (YY < top + 2), r[4])
    pixel.paint(img, body & (YY == top + 2), r[3])
    pixel.paint(img, body & (YY == top + 5), r[0])
    pixel.paint(img, body & (YY == top + 6) & (XX % 3 > 0), r[1])
    for x in range(x0 + 6, x1, 19):  # ivy
        for i in range(3 + x * 7 % 9):
            if body[min(top + 6 + i, H - 1), x] and not hole[top + 6 + i, x]:
                pixel.put(img, x + i // 3 % 2, top + 6 + i, NEAR_LEAF[2] if i % 3 else NEAR_LEAF[3])
                pixel.put(img, x + 1 + i // 3 % 2, top + 6 + i, NEAR_LEAF[1])


def verbena_hill_road() -> np.ndarray:
    """The road to Windmill Rise where it comes out from under the aqueduct."""
    rng = np.random.default_rng(52)
    img = pixel.new(W, H)
    sky(img, rng, [(84, 56, 150, 42), (262, 40, 104, 30), (404, 30, 84, 22), (586, 46, 128, 36), (186, 82, 60, 13)])
    open_sea(img, rng)
    # Hills from the back to the front, with the mills on the ridge.
    back = ridge([(150, 95), (220, 84), (300, 72), (380, 60), (450, 50), (540, 44), (639, 50)], 0.8, rng)
    land = under(back, GROUND_Y)
    pixel.paint(img, land, FAR_LEAF[1])
    bushes(img, land, back, rng, FAR_LEAF, 150, (2.0, 4.4))
    far_grass = [mix(c, SKY[4], 0.34) for c in GRASS]
    meadow(img, ridge([(200, 99), (300, 84), (380, 68), (440, 55), (500, 50), (560, 48), (639, 52)], 0.5, rng), GROUND_Y, rng, far_grass, True)
    for x, y in ((432, 58), (508, 51), (590, 50)):
        big_mill(img, x, y)
    near_grass = [mix(c, SKY[4], 0.14) for c in GRASS]
    crest = ridge([(0, 92), (60, 88), (130, 94), (210, 104), (320, 111), (400, 106), (450, 92), (500, 72), (540, 60), (590, 56), (639, 62)], 0.5, rng)
    foot = np.minimum(crest + 7, GROUND_Y)
    aqueduct(img, 0, 548, 64, foot.astype(int), 40, 320)
    hill = meadow(img, crest, GROUND_Y + 6, rng, near_grass)
    tree = [mix(c, SKY[4], 0.08) for c in LEAF[:4]]
    for x, wide in ((26, 60), (150, 44), (480, 40), (560, 70), (628, 40)):
        bushes(img, hill & (abs(XX - x) < wide / 2), crest, rng, tree, wide // 3, (2.6, 5.6))
    # Ground: grass, and the road that opens into a wide trodden place.
    near, u, v = depth()
    rough = noise(rng, u * 1.4 + 9, v * 2.2 + 3)
    turf = YY >= GROUND_Y - 2 + np.round(1.2 * np.sin(XX / 9.0) + np.sin(XX / 23.0))
    patches(img, turf, rough + near * 0.4, [GRASS[1], mix(GRASS[1], GRASS[2], 0.6), GRASS[2], GRASS[3]], [-0.5, -0.1, 0.62])
    t = np.clip((YY - 106) / 134.0, 0, 1)
    half = 9 + 330 * t ** 0.92 - 90 * np.clip(t - 0.82, 0, 1) * 3
    middle = 320 + 26 * np.sin(t * 5.2) * (1 - t)
    edge = half - abs(XX - middle) + (4 + 22 * t) * noise(rng, u * 2.2 + 31, v * 3.1 + 17)
    road = (edge > 0) & (YY >= 108)
    pale = [mix(ROAD[1], ROAD[2], 0.55), ROAD[2], mix(ROAD[2], ROAD[3], 0.6), ROAD[3], mix(ROAD[3], SAND[3], 0.5)]
    rut = 0.5 * noise(rng, u * 0.8 + 5, v * 3.0 + 11) + 0.3 * noise(rng, u * 2.6, v * 5.0)
    patches(img, road, np.minimum(edge / (10 + 60 * t), 1.0) + rut, pale, [0.12, 0.4, 0.72, 1.18])
    lip = road & ~pixel.shift(road, 0, 1)
    pixel.paint(img, lip | (road & pixel.shift(lip, 0, 1) & (YY > 150)), ROAD[1])
    fight = road & (edge > 14)
    dashes(img, fight, rng, [pale[1], pale[4], pale[2]], 170)
    pebbles(img, fight & ((YY < 148) | (YY > 226) | (abs(XX - 320) > 170)), rng, RAMP["rock"], 46)
    lawn = turf & ~road & (YY > GROUND_Y)
    dashes(img, lawn, rng, [GRASS[1], GRASS[3]], 260, (2, 5))
    tufts(img, turf & ~road, rng, LEAF, 300, (3, 12))
    border = pixel.grow(road) & ~road
    tufts(img, border, rng, GRASS, 1500, (2, 7))
    flowers(img, rng, [(52, 156, 22, 16), (590, 160, 20, 16), (150, 133, 14, 9), (478, 134, 14, 9)], ["coral_pink", "coral_gold", "white"])
    flowers(img, rng, [(28, 224, 18, 16), (612, 222, 18, 16)], ["coral_gold", "white", "coral_pink"])
    fence(img, [(464, 131), (492, 133), (520, 136), (550, 140), (582, 145), (616, 151), (652, 158)])
    return img


def big_mill(img: np.ndarray, x: int, y: int) -> None:
    """A windmill on the ridge: white tower, red cap, four patched sails."""
    wall, roof, line = [mix(c, SKY[4], 0.15) for c in RAMP["cream"]], [mix(c, SKY[4], 0.15) for c in RAMP["roof"]], mix(RAMP["umber"][1], SKY[4], 0.25)
    for i in range(17):
        w = 3 + i // 6
        pixel.rect(img, x - w - 1, y - 16 + i, 2 * w + 3, 1, line)
        pixel.rect(img, x - w, y - 16 + i, 2 * w + 1, 1, wall[3])
        pixel.rect(img, x + 1, y - 16 + i, w, 1, wall[2])
    pixel.grid(img, x - 4, y - 22, "...kkk...\n..kRrrk..\n.kRRrrrk.\nkRRrrrrrk\nkkkkkkkkk", {"k": line, "R": roof[3], "r": roof[2]})
    pixel.rect(img, x - 1, y - 4, 2, 4, line)
    pixel.rect(img, x - 1, y - 11, 2, 2, line)
    for dx, dy in ((0.94, -0.34), (0.34, 0.94), (-0.94, 0.34), (-0.34, -0.94)):
        for i in range(1, 14):
            px, py = x + dx * i, y - 17 + dy * i
            pixel.put(img, round(px), round(py), line)
            if i > 3:
                for k in (1, 2):
                    pixel.put(img, round(px - dy * k), round(py + dx * k), wall[3] if k == 1 else wall[2])
    pixel.put(img, x, y - 17, roof[1])


def fence(img: np.ndarray, posts: list[tuple[int, int]]) -> None:
    """A wooden fence that comes toward the viewer."""
    w = RAMP["wood"]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(posts, posts[1:])):
        tall = 9 + i * 1.6
        for part in (0.42, 0.8):
            a, b = PAPER.stroke((x0, y0 - tall * part), (x1, y1 - (tall + 1.6) * part)), None
            pixel.paint(img, pixel.shift(a, 0, 1) | pixel.shift(a, 0, 2), w[1])
            pixel.paint(img, a, w[3])
            pixel.paint(img, pixel.shift(a, 0, 3), w[0])
    for i, (x, y) in enumerate(posts):
        tall, wide = int(10 + i * 1.7), 3 + i // 4
        pixel.rect(img, x - 1, y - tall - 1, wide + 2, tall + 2, w[0])
        pixel.rect(img, x, y - tall, wide, tall, w[2])
        pixel.rect(img, x, y - tall, 1, tall, w[3])
        pixel.rect(img, x, y - tall, wide, 1, w[4])


# North Point Path ----------------------------------------------------------------------------------

def frond(img: np.ndarray, x: float, y: float, angle: float, length: float, droop: float, thick: float, ramp: list[str]) -> None:
    """One palm leaf from its stalk at (x, y): a lit spine and slits between the leaflets."""
    size = int(length + droop * 0.5) * 2 + 12
    f, c, a = Rig(size, size), size / 2, math.radians(angle)
    points, widths = [], []
    for i in range(8):
        t = i / 7
        points.append((c + math.cos(a) * length * t, c + math.sin(a) * length * t * 0.85 + droop * t * t))
        widths.append(thick * (0.35, 0.8, 1, 1, 0.92, 0.74, 0.46, 0.14)[i])
    mask, spine = f.limb_mask(points, widths), np.zeros((size, size), bool)
    for p, q in zip(points, points[1:]):
        spine |= f.stroke(p, q)
    yy, xx = np.mgrid[0:size, 0:size]
    gap = 3 if thick < 8 else 4
    away = pixel.grow(pixel.grow(spine)) if thick > 7 else pixel.grow(spine)
    mask &= ~(~away & ((xx + (yy // 2 if thick > 7 else 0)) % gap == 0))
    leaf = pixel.new(size, size)
    pixel.paint(leaf, mask, ramp[2])
    low = np.zeros_like(mask)
    for k in range(1, int(thick) + 1):
        low |= pixel.shift(spine, 0, k)
    pixel.paint(leaf, mask & low, ramp[1])
    pixel.paint(leaf, mask & spine, ramp[3])
    pixel.over(img, pixel.outline(leaf, {}, ramp[0]), round(x - c), round(y - c))


def palm(img: np.ndarray, foot: tuple[float, float], crown: tuple[float, float], bend: float, thick: float, reach: float, ramp: list[str], wood: list[str]) -> None:
    """A coconut palm that leans from its foot to its crown."""
    mid = (foot[0] + (crown[0] - foot[0]) * 0.35 + bend, (foot[1] + crown[1]) / 2)
    points = [foot, ((foot[0] * 2 + mid[0]) / 3, foot[1] * 0.7 + mid[1] * 0.3), mid, crown]
    trunk = PAPER.limb_mask(points, [thick * 1.5, thick * 1.1, thick, thick * 0.85])
    pixel.paint(img, pixel.grow(trunk) & (YY <= foot[1] + 1), wood[0])
    pixel.paint(img, trunk, wood[2])
    pixel.paint(img, trunk & ~pixel.shift(trunk, max(int(thick / 3), 1), 0), wood[3])
    pixel.paint(img, trunk & ~pixel.shift(trunk, -max(int(thick / 2.6), 1), 0), wood[1])
    pixel.paint(img, trunk & ((YY + np.round((XX - crown[0]) * 0.2)) % 5 == 0), wood[1])
    for angle, part, droop, dull in ((203, 0.95, 0.7, 1), (-22, 0.95, 0.75, 1), (252, 0.7, 0.15, 1), (-66, 0.75, 0.2, 0), (168, 1, 0.45, 0), (14, 1, 0.5, 0), (226, 0.95, 0.4, 0), (-44, 0.92, 0.36, 0), (118, 0.6, 0.3, 0), (64, 0.6, 0.3, 1)):
        tone = [ramp[0], ramp[0], ramp[1], ramp[2]] if dull else ramp
        frond(img, crown[0], crown[1], angle, reach * part, reach * droop, max(reach * 0.26, 3), tone)
    for dx, dy in ((-3, 3), (2, 4), (-1, 6)):
        nut = pixel.disc(W, H, crown[0] + dx * thick / 4, crown[1] + dy * thick / 4, thick * 0.45)
        pixel.paint(img, pixel.grow(nut), wood[0])
        pixel.paint(img, nut, wood[2])


def driftwood(img: np.ndarray, x: int, y: int, long: int) -> None:
    """A whole bleached tree the sea has carried up here, its roots in the air."""
    d = RAMP["driftwood"]
    pixel.paint(img, (((XX - x - long * 0.45) / (long * 0.56)) ** 2 + ((YY - y - 4) / 5.0) ** 2 <= 1) & ((XX + YY) % 2 == 0), mix(ROAD[1], LEAF[1], 0.4))
    parts = [([(x + long * 0.86, y - 6), (x + long * 0.98, y - 17), (x + long * 1.12, y - 21)], [5, 3.4, 1.6]), ([(x + long * 0.6, y - 9), (x + long * 0.66, y - 22), (x + long * 0.76, y - 27)], [5, 3, 1.4]),
             ([(x + 6, y - 6), (x - 7, y - 16), (x - 12, y - 25)], [7, 4, 1.6]), ([(x + 5, y - 4), (x - 10, y - 5), (x - 17, y - 9)], [7, 4, 1.6]), ([(x + 7, y - 8), (x + 2, y - 21), (x + 6, y - 30)], [7, 4, 1.6]),
             ([(x + 6, y - 2), (x - 6, y + 3), (x - 13, y + 2)], [6, 4, 1.6]), ([(x + 5, y - 5), (x + long * 0.5, y - 6), (x + long, y - 1)], [15, 12, 7])]
    for points, widths in parts:
        mask = PAPER.limb_mask(points, widths)
        pixel.paint(img, pixel.grow(mask), d[0])
        pixel.paint(img, mask, d[2])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 2), d[3])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -3 if widths[0] > 9 else -1), d[1])
    body = mask
    for i, off in enumerate((-8, -5, -2)):
        for k in range(4, long - 8, 13 + i * 3):
            line = body & (YY == y + off + round(k / long * 3)) & (XX >= x + k + i * 5) & (XX < x + k + i * 5 + 7)
            pixel.paint(img, line, d[1])
    for hole in (0.34, 0.7):
        spot = ((XX - x - long * hole) / 3.4) ** 2 + ((YY - y + 5) / 2.0) ** 2 <= 1
        pixel.paint(img, spot, d[1])
        pixel.paint(img, spot & pixel.shift(spot, 1, 1), d[0])


def verbena_north_path() -> np.ndarray:
    """The path through the sea-grapes, where the thicket opens toward the sea and the white north cliff."""
    rng = np.random.default_rng(77)
    img = pixel.new(W, H)
    sky(img, rng, [(286, 66, 120, 40), (430, 46, 70, 20), (366, 84, 52, 12)])
    open_sea(img, rng)
    # The cliff of the north point with its green-lit cave, nearer than from the reef.
    crown = ridge([(352, 100), (358, 74), (372, 66), (404, 62), (440, 60), (480, 58), (520, 60)], 0.8, rng)
    cliff = under(crown, SEA_Y + 9)
    facets(img, cliff, 350, 520, SEA_Y + 9, rng, STONE, ("#e8f6f0", "#ffffff"))
    pixel.paint(img, under(crown - 2, crown + 3 + np.round(1.6 * np.sin(np.arange(W) / 2.3))), NEAR_LEAF[1])
    pixel.paint(img, under(crown - 2, crown + 1), NEAR_LEAF[3])
    for rx, ry, color in ((11, 17, STONE[1]), (9.4, 15, MOSS[0]), (6.6, 11, MOSS[1]), (3.6, 7, MOSS[2]), (1.8, 4, MOSS[3])):
        pixel.paint(img, (((XX + 0.5 - 394) / rx) ** 2 + ((YY + 0.5 - 101) / ry) ** 2 <= 1) & (YY < SEA_Y + 9), color)
    # Shore and undergrowth beyond the path.
    shore = np.round(110 + 2 * np.sin(np.arange(W) / 21) + np.sin(np.arange(W) / 6.0))
    pixel.paint(img, under(shore, H), SAND[3])
    pixel.paint(img, under(shore - 1, shore + 1), RAMP["shallow"][4])
    pixel.paint(img, under(shore + 1, shore + 3), RAMP["wet_sand"][3])
    # Jungle on both sides: a dark depth, trunks, then rounds of leaves that get lighter toward the front.
    deep = [mix(LEAF[0], "#0f2036", 0.35), LEAF[0], mix(LEAF[0], LEAF[1], 0.5), LEAF[1]]
    gap = noise(rng, XX / 17.0, YY / 13.0) * 12
    left = (XX < 214 - 0.0016 * (YY - 40.0) ** 2 + gap) & (YY < 134)
    right = (XX > 486 + 0.0016 * (YY - 40.0) ** 2 + gap) & (YY < 134)
    canopy = YY < 15 + 26 * (np.abs(XX - 330) / 170.0) ** 2 + gap * 0.5
    dark = left | right | canopy
    pixel.paint(img, dark, deep[0])
    pixel.paint(img, dark & (noise(rng, XX / 9.0, YY / 7.0) > 0.15), deep[1])
    for x, lean, thick in ((22, 6, 9), (64, -4, 6), (103, 9, 8), (146, -6, 5), (176, 5, 6), (520, -5, 6), (556, 7, 8), (596, -8, 6), (628, 4, 9)):
        trunk = (abs(XX + 0.5 - x - lean * (134 - YY) / 134.0) < thick / 2 + (YY - 60) / 90.0) & dark
        pixel.paint(img, trunk, mix(RAMP["wood"][1], deep[0], 0.35))
        pixel.paint(img, trunk & ~pixel.shift(trunk, 2, 0), mix(RAMP["wood"][2], deep[1], 0.35))
        pixel.paint(img, trunk & ((YY * 3 + x) % 11 < 2), mix(RAMP["wood"][0], deep[0], 0.3))
    for ramp, area, count, size in ((deep, canopy & (YY < 80), 230, (5, 9)), (deep, dark & (YY > 74), 170, (5, 9)), (LEAF[:4], canopy & (YY < 26) & ((XX < 210) | (XX > 480)), 60, (4, 8)),
                                    (LEAF[:4], (left | right) & (YY > 92), 170, (4, 8))):
        clumps(img, area, rng, ramp, count, size)
    # Ground: sand and packed earth in the shade of the leaves, with light falling through.
    near, u, v = depth()
    ground = YY >= GROUND_Y + 2 + np.round(1.5 * np.sin(XX / 13.0) + np.sin(XX / 5.0))
    earth = [mix(ROAD[1], LEAF[1], 0.45), mix(ROAD[2], GRASS[1], 0.34), mix(SAND[1], GRASS[2], 0.24), mix(SAND[2], GRASS[2], 0.16), mix(SAND[3], GRASS[4], 0.12)]
    side = 1.25 - np.abs((XX - 320) / (225.0 + 110 * near)) ** 3
    light = 0.65 * noise(rng, u * 1.1 + 3, v * 2.6 + 8) + 0.5 * noise(rng, u * 3 + 50, v * 6.5)
    patches(img, ground | under(shore + 3, H), side + 0.55 * light - 0.2 * (YY < 132), earth, [0.35, 0.72, 1.12, 1.46])
    fight = ground & (side > 0.75)
    dashes(img, fight, rng, [earth[2], earth[3], earth[4]], 190)
    lawn = ground & (side + 0.4 * noise(rng, u * 3 + 4, v * 4 + 9) < 0.3)
    patches(img, lawn, light, [LEAF[1], mix(LEAF[1], GRASS[1], 0.6), GRASS[1], GRASS[2]], [-0.45, 0.0, 0.5])
    edge = pixel.grow(lawn, True) & ~lawn & ground
    tufts(img, lawn, rng, LEAF, 420, (4, 13))
    tufts(img, edge, rng, GRASS, 700, (3, 9))
    driftwood(img, 256, 133, 118)
    # Palms that frame the view, big leaves in the corners, sea-grapes with their red ribs.
    palm(img, (196, 131), (228, 44), -10, 8, 46, LEAF[:4], RAMP["wood"])
    palm(img, (505, 131), (468, 58), 14, 6.4, 36, LEAF[:4], RAMP["wood"])
    pebbles(img, fight & ((YY < 146) | (YY > 226)), rng, RAMP["rock"], 30)
    flowers(img, rng, [(60, 150, 26, 14), (585, 150, 24, 14)], ["violet", "white", "coral_pink"])
    for x, y, scale in ((20, 236, 1), (72, 243, 0.8), (622, 236, 1), (566, 244, 0.8)):
        grape(img, x, y, scale, rng)
    return img


def clumps(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, ramp: list[str], count: int, size: tuple[float, float]) -> None:
    """Rounds of leaves, each a small heap of lit and shaded blots, from the back to the front."""
    rows, cols = np.nonzero(area)
    picks = rng.integers(0, len(rows), count)
    for i in sorted(picks, key=lambda k: rows[k]):
        x, y, r = int(cols[i]), int(rows[i]), rng.uniform(*size)
        box = (slice(max(y - 12, 0), min(y + 13, H)), slice(max(x - 12, 0), min(x + 13, W)))
        d = np.hypot((XX[box] + 0.5 - x) * 0.9, YY[box] + 0.5 - y)
        wobble = r * (1 + 0.16 * np.sin(np.arctan2(YY[box] - y, XX[box] - x) * 5 + x))
        part = img[box]
        lit = (XX[box] - x) * 0.5 + (YY[box] - y)
        for shade, inside in ((ramp[0], d < wobble), (ramp[1], d < wobble - 1), (ramp[2], (d < wobble - 1) & (lit < 0)), (ramp[3], (d < wobble - 1.6) & (lit < -r * 0.5) & ((XX[box] * 2 + YY[box]) % 5 < 4))):
            pixel.paint(part, inside, shade)


def grape(img: np.ndarray, x: int, y: int, scale: float, rng: np.random.Generator) -> None:
    """A sea-grape bush close to the viewer: big round leaves with red ribs, and hanging fruit."""
    leaves = [(rng.uniform(-1, 1) * 42 * scale, rng.uniform(0, 1)) for _ in range(int(34 * scale))]
    for dx, dy in sorted(((dx, -up * 30 * scale * (1 - (dx / (46 * scale)) ** 2)) for dx, up in leaves), key=lambda p: p[1]):
        cx, cy, r = x + dx, y + dy, rng.uniform(6, 9) * scale
        leaf = ((XX + 0.5 - cx) / r) ** 2 + ((YY + 0.5 - cy) / (r * 0.86)) ** 2 <= 1
        pixel.paint(img, pixel.grow(leaf), LEAF[0])
        pixel.paint(img, leaf, LEAF[2])
        pixel.paint(img, leaf & ~pixel.shift(leaf, -2, -2), LEAF[1])
        pixel.paint(img, leaf & ~pixel.shift(leaf, 1, 1), LEAF[3])
        for k in range(int(r)):
            pixel.put(img, int(cx - r * 0.5 + k), int(cy + r * 0.4 - k * 0.8), "#a8683f")
    for dx, dy in ((-10 * scale, -8 * scale), (13 * scale, -13 * scale)):
        for k in range(7):
            pixel.grid(img, int(x + dx + (k % 3) * 2 - (k > 4)), int(y + dy + k // 3 * 3), "aa\nab", {"a": "#a573ad", "b": "#6d3f78"})


SCENES = {"verbena_hill_road": verbena_hill_road, "verbena_north_path": verbena_north_path}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
