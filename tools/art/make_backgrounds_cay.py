"""Draws the other battle backgrounds of Verbena Cay, 640x240: two paths in the open and four caves.

As in `make_backgrounds.py` the horizon lies near y = 92, the ground starts at y = 120 and is pale and
calm from y = 150 to 225, and the middle 320 pixels hold the one thing that names the place.
"""

from __future__ import annotations

import math
import sys

import numpy as np

import cave_things as things
import palette
import pixel
import steady
from make_backgrounds import CLOUD, FAR_LEAF, GROUND_Y, NEAR_LEAF, SEA_Y, SKY, SKY_AT, STONE, XX, YY, noise, open_sea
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
    hole = (abs(at + 0.5 - bay / 2) < radius) & ((YY > spring) | (steady.hypot(at + 0.5 - bay / 2, YY + 0.5 - spring) < radius))
    wall = body & ~hole
    pixel.paint(img, wall, r[2])
    pixel.paint(img, wall & (at < 2), r[3])
    pixel.paint(img, wall & (at >= bay - 5) & (at < bay - 3), mix(r[1], r[2], 0.3))
    pixel.paint(img, wall & (at >= 3) & (at < 5) & (YY > spring - 2), r[1])
    pixel.paint(img, wall & ((YY - top) % 5 == 4) & ((at * 3 + YY * 7) % 11 < 6), mix(r[1], r[2], 0.45))
    ring = wall & (steady.hypot(at + 0.5 - bay / 2, YY + 0.5 - spring) < radius + 2.4) & (YY <= spring)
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
    turf = YY >= GROUND_Y - 2 + np.round(1.2 * steady.sin(XX / 9.0) + steady.sin(XX / 23.0))
    patches(img, turf, rough + near * 0.4, [GRASS[1], mix(GRASS[1], GRASS[2], 0.6), GRASS[2], GRASS[3]], [-0.5, -0.1, 0.62])
    t = np.clip((YY - 106) / 134.0, 0, 1)
    half = 9 + 330 * steady.power(t, 0.92) - 90 * np.clip(t - 0.82, 0, 1) * 3
    middle = 320 + 26 * steady.sin(t * 5.2) * (1 - t)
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
            a = PAPER.stroke((x0, y0 - tall * part), (x1, y1 - (tall + 1.6) * part))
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
        points.append((c + steady.cos(a) * length * t, c + steady.sin(a) * length * t * 0.85 + droop * t * t))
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
    pixel.paint(img, under(crown - 2, crown + 3 + np.round(1.6 * steady.sin(np.arange(W) / 2.3))), NEAR_LEAF[1])
    pixel.paint(img, under(crown - 2, crown + 1), NEAR_LEAF[3])
    for rx, ry, color in ((11, 17, STONE[1]), (9.4, 15, MOSS[0]), (6.6, 11, MOSS[1]), (3.6, 7, MOSS[2]), (1.8, 4, MOSS[3])):
        pixel.paint(img, (((XX + 0.5 - 394) / rx) ** 2 + ((YY + 0.5 - 101) / ry) ** 2 <= 1) & (YY < SEA_Y + 9), color)
    # Shore and undergrowth beyond the path.
    shore = np.round(110 + 2 * steady.sin(np.arange(W) / 21) + steady.sin(np.arange(W) / 6.0))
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
    ground = YY >= GROUND_Y + 2 + np.round(1.5 * steady.sin(XX / 13.0) + steady.sin(XX / 5.0))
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
        d = steady.hypot((XX[box] + 0.5 - x) * 0.9, YY[box] + 0.5 - y)
        wobble = r * (1 + 0.16 * steady.sin(steady.arctan2(YY[box] - y, XX[box] - x) * 5 + x))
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


# Caves ---------------------------------------------------------------------------------------------

CAVE, TOP, POOL, FLOOR = (RAMP[n] for n in ("cave", "cave_top", "cave_pool", "cave_floor"))


def tinted(ramp: list[str], color: str, part: float) -> list[str]:
    return [mix(c, color, part) for c in ramp]


def rock_face(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, ramps: list[list[str]], level: np.ndarray, size: tuple[int, int]) -> None:
    """Rounded blocks of limestone, each lit on its top left. `level` picks a ramp for every block: 0 is
    the one that lies in the dark, the last one stands in the light."""
    w, h = size
    points = [(x + rng.uniform(-0.42, 0.42) * w + (row % 2) * w / 2, y + rng.uniform(-0.4, 0.4) * h) for row, y in enumerate(range(-h, H + h, h)) for x in range(-w, W + w, w)]
    best, block = np.full((H, W), 1e9), np.zeros((H, W), int)
    for i, (x, y) in enumerate(points):
        d = ((XX - x + 0.25 * (YY - y)) / w) ** 2 + ((YY - y) / h) ** 2
        closer = d < best
        best[closer], block[closer] = d[closer], i
    shade = np.array([level[min(max(int(y), 0), H - 1), min(max(int(x), 0), W - 1)] for x, y in points]) + rng.uniform(-0.35, 0.35, len(points))
    shade = np.clip(np.round(shade), 0, len(ramps) - 1).astype(int)[block]

    def border(dx: int, dy: int) -> np.ndarray:
        return np.roll(block, (-dy, -dx), axis=(0, 1)) != block

    marks = [(border(3, 0) | border(0, 3), 1.5), (border(0, -3) | border(-3, 0), 2.5), (border(0, -1) | border(-1, 0), 3), (border(1, 0) | border(0, 1), 1), (border(1, 0) & border(0, 1), 0)]
    for i, r in enumerate(ramps):
        here = area & (shade == i)
        pixel.paint(img, here, r[2])
        for mark, tone in marks:
            color = r[int(tone)] if tone == int(tone) else mix(r[int(tone)], r[int(tone) + 1], 0.5)
            pixel.paint(img, here & mark, color)


def spike(img: np.ndarray, x: float, y: float, long: float, thick: float, ramp: list[str], up: bool = False) -> None:
    """A stalactite from (x, y) down, or with `up` a stalagmite."""
    s = -1 if up else 1
    t = np.clip((YY + 0.5 - y) * s / long, 0, 1)
    half = thick / 2 * steady.power(1 - t, 0.75) * (1 + 0.1 * steady.sin(YY * 0.9 + x)) + 0.4
    body = (abs(XX + 0.5 - x) < half) & ((YY + 0.5 - y) * s >= 0) & ((YY + 0.5 - y) * s < long)
    pixel.paint(img, pixel.grow(body) & ((YY + 0.5 - y) * s >= 0), ramp[0])
    side = (XX + 0.5 - x) / np.maximum(half, 0.5)
    pixel.paint(img, body, ramp[2])
    pixel.paint(img, body & (side < -0.3), ramp[3])
    pixel.paint(img, body & (side > 0.35), ramp[1])
    pixel.paint(img, body & ((YY + int(x) + (side * -1.5).astype(int)) % 7 == 0) & (side > -0.5) & (t < 0.75), ramp[1])
    if len(ramp) > 4:
        pixel.paint(img, body & (side < -0.55) & (t > 0.35), ramp[4])


def basin(img: np.ndarray, x: float, y: float, rx: float, ry: float, rng: np.random.Generator, water: list[str], stone: list[str]) -> np.ndarray:
    """A pool in the floor: a lit ledge, the dark drop behind it, water in two tones with short glints."""
    a = steady.arctan2((YY + 0.5 - y) / ry, (XX + 0.5 - x) / rx)
    d = steady.hypot((XX + 0.5 - x) / rx, (YY + 0.5 - y) / ry) + 0.05 * steady.sin(a * 5 + x) + 0.035 * steady.sin(a * 11 + y)
    rim, hole = d < 1 + 2.6 / ry, d < 1
    pixel.paint(img, rim, stone[3])
    pixel.paint(img, rim & ~pixel.shift(rim, 0, 1), stone[4])
    pixel.paint(img, rim & (YY > y) & ~pixel.shift(rim, 0, -1), stone[1])
    pixel.paint(img, hole, water[2])
    pixel.paint(img, hole & ~pixel.shift(hole, 0, max(int(ry / 7), 2)), stone[0])
    pixel.paint(img, hole & ~pixel.shift(hole, 0, 1), stone[1])
    pixel.paint(img, hole & (YY > y + ry * 0.35) & ((XX + YY) % 2 == 0), water[3])
    pixel.paint(img, hole & (YY > y + ry * 0.62), water[3])
    for _ in range(int(rx * ry / 26) + 3):
        px, py, n = int(x + rng.uniform(-0.8, 0.8) * rx), int(y + rng.uniform(-0.45, 0.8) * ry), int(rng.integers(3, 5 + int(rx / 9)))
        pixel.paint(img, hole & pixel.shift(hole, 0, 3) & (YY == py) & (XX >= px) & (XX < px + n), water[4] if rng.random() < 0.35 else water[3])
    return hole


def cushion(img: np.ndarray, x: float, y: float, r: float, ramp: list[str], rng: np.random.Generator, sprouts: bool = True) -> None:
    """A mound of glowing moss with its light on the ground around it."""
    halo = ((XX + 0.5 - x) / (r * 1.9)) ** 2 + ((YY + 0.5 - y) / (r * 0.62)) ** 2 <= 1
    pixel.paint(img, halo & ((XX + YY) % 2 == 0), ramp[2])
    lumps = [(x + r * k, y - r * lift, r * s) for k, lift, s in ((-0.62, 0.18, 0.5), (0.6, 0.16, 0.52), (-0.18, 0.34, 0.66), (0.28, 0.3, 0.58))]
    body = np.zeros((H, W), bool)
    for lx, ly, lr in lumps:
        body |= pixel.disc(W, H, lx, ly, lr)
    body &= YY < y + r * 0.22
    pixel.paint(img, pixel.grow(body), ramp[0])
    pixel.paint(img, body, ramp[1])
    for lx, ly, lr in lumps:
        pixel.paint(img, pixel.disc(W, H, lx - lr * 0.15, ly - lr * 0.2, lr * 0.8) & body, ramp[2])
        pixel.paint(img, pixel.disc(W, H, lx - lr * 0.3, ly - lr * 0.4, lr * 0.45) & body, ramp[3])
    pixel.paint(img, body & ((XX * 5 + YY * 3) % 11 == 0), ramp[1])
    if sprouts:
        for k in range(int(r / 3)):
            sx, tall = int(x + rng.uniform(-0.7, 0.7) * r), int(rng.uniform(0.35, 0.7) * r)
            base = int(y - r * 0.6)
            pixel.rect(img, sx, base - tall, 1, tall, ramp[2])
            pixel.grid(img, sx - 1, base - tall - 2, ".a.\naba\n.a.", {"a": ramp[3], "b": ramp[4]})


def strands(img: np.ndarray, x0: int, x1: int, top: np.ndarray | int, long: tuple[int, int], ramp: list[str], rng: np.random.Generator) -> None:
    """Moss that hangs from a mound on a ledge, with a light at the end of the longer threads."""
    for x in range(x0, x1):
        t = (x + 0.5 - x0) / (x1 - x0) * 2 - 1
        wave = 0.5 + 0.5 * steady.sin(x * 0.42 + x0) * steady.cos(x * 0.13)
        n = int((long[0] + (long[1] - long[0]) * wave * rng.uniform(0.5, 1)) * (1 - 0.35 * t * t))
        y = (top if isinstance(top, int) else int(top[x])) + round(1.6 * t * t + steady.sin(x * 0.9))
        rise = int((x1 - x0) * 0.12 * (1 - t * t))
        for i in range(rise):
            pixel.put(img, x, y - 1 - i, ramp[2] if i >= rise - 2 and x % 6 < 4 else ramp[1])
        for i in range(n):
            pixel.put(img, x, y + i, ramp[0] if x % 4 == 3 and i > 2 else ramp[2] if (i * 3 + x) % 7 == 0 else ramp[1])
        if n > long[1] * 0.62:
            pixel.put(img, x, y + n, ramp[3])
            pixel.put(img, x, y + n + 1, ramp[4])


def cave_floor(img: np.ndarray, rng: np.random.Generator, ground: np.ndarray, tones: list[str], light: np.ndarray, count: int = 200) -> None:
    """Worn wet stone. `light` is about 0 in the dark and 1 where the floor is brightest."""
    near, u, v = depth()
    value = light + 0.24 * noise(rng, u * 0.9 + 7, v * 2.2 + 2) + 0.14 * noise(rng, u * 2.6 + 21, v * 4.8 + 5)
    patches(img, ground, value, tones, [0.2, 0.45, 0.7, 0.98])
    dashes(img, ground & (value > 0.45), rng, tones[2:], count)


def sea_cave_mouth() -> np.ndarray:
    """Just inside the sea cave. The arch stands open to the sea, and daylight lies on the wet floor."""
    rng = np.random.default_rng(31)
    img = pixel.new(W, H)
    sky(img, rng, [(282, 74, 104, 34), (398, 60, 84, 26), (352, 86, 44, 10)])
    open_sea(img, rng)
    # What is left of the old landing.
    for x, tall in ((262, 18), (276, 12), (290, 20), (420, 9), (408, 15)):
        pixel.rect(img, x - 1, 110 - tall, 6, tall + 2, RAMP["wood"][0])
        pixel.rect(img, x, 111 - tall, 4, tall, RAMP["wood"][2])
        pixel.rect(img, x, 111 - tall, 1, tall, RAMP["wood"][3])
        pixel.rect(img, x - 3, 111, 10, 1, RAMP["shallow"][4])
    pixel.paint(img, PAPER.limb_mask([(258, 98), (298, 92)], [4, 4]), RAMP["wood"][0])
    pixel.paint(img, PAPER.limb_mask([(258, 97.6), (298, 91.6)], [2.4, 2.4]), RAMP["wood"][3])
    strip = YY >= 112 + np.round(steady.sin(XX / 11.0) + 0.7 * steady.sin(XX / 4.0))
    pixel.paint(img, strip, SAND[3])
    pixel.paint(img, strip & ~pixel.shift(strip, 0, 2), RAMP["shallow"][4])
    pixel.paint(img, strip & pixel.shift(strip, 0, 2) & ~pixel.shift(strip, 0, 4), RAMP["wet_sand"][3])
    # The rock around the opening, lighter the nearer it is to the day.
    a = steady.arctan2(YY - 106.0, (XX - 332.0) * 0.8)
    rough = 6 * steady.sin(a * 7 + 1) + 4 * steady.sin(a * 13) + 7 * noise(rng, XX / 15.0, YY / 12.0)
    reach = steady.hypot((XX - 332) / 1.28, np.minimum(YY - 104, 0) * 1.0) + rough * 0.55
    rock = (reach > 90) & (YY < 134)
    dark = [TOP[0], mix(TOP[0], TOP[1], 0.5), TOP[2], TOP[3]]
    dim = [TOP[0], TOP[2], mix(CAVE[1], TOP[2], 0.55), mix(CAVE[1], CAVE[2], 0.3)]
    middle = [CAVE[0], mix(CAVE[1], TOP[2], 0.25), mix(CAVE[1], CAVE[2], 0.45), mix(CAVE[2], CAVE[3], 0.35)]
    day = [RAMP["rock"][0], RAMP["rock"][1], RAMP["rock"][2], RAMP["rock"][3]]
    level = 3.35 - (reach - 90) / 38
    rock_face(img, rock, rng, [dark, dim, middle, day], level, (25, 17))
    lip = rock & (reach < 95)
    pixel.paint(img, lip & (XX > 332), RAMP["rock"][4])
    pixel.paint(img, lip & (XX <= 332), RAMP["rock"][1])
    pixel.paint(img, rock & pixel.grow(~rock & (YY < 112)), CAVE[0])
    for x, y, long, thick, r in ((248, 30, 26, 10, day), (274, 14, 34, 11, day), (300, 9, 17, 8, day), (322, 6, 27, 9, day), (352, 7, 14, 7, day), (378, 12, 30, 10, day), (404, 22, 18, 9, day), (424, 36, 20, 9, day),
                                 (60, 0, 48, 20, dark), (130, 0, 36, 16, dim), (196, 0, 30, 14, dim), (468, 0, 34, 14, dim), (530, 0, 52, 20, dark), (598, 0, 38, 16, dark)):
        spike(img, x, y, long, thick, r)
    for x0, x1, y in ((150, 176, 58), (92, 116, 78), (486, 510, 62), (548, 578, 80), (20, 44, 56), (606, 632, 60)):
        strands(img, x0, x1, y, (3, 15), MOSS, rng)
    # Floor: the light of the opening falls toward the viewer and spreads.
    ground = YY >= 122 + np.round(1.6 * steady.sin(XX / 15.0) + steady.sin(XX / 6.0)) - 4 * (abs(XX - 332) < 104)
    near, u, v = depth()
    beam = 1.12 - np.clip((np.abs(XX - 330 + (YY - 120) * 0.12) - 96 - (YY - 120) * 1.15) / 95.0, 0, 1.2)
    tones = [mix(CAVE[1], TOP[2], 0.4), mix(CAVE[1], FLOOR[1], 0.55), mix(FLOOR[1], FLOOR[2], 0.7), mix(FLOOR[2], SAND[2], 0.42), mix(SAND[3], FLOOR[3], 0.35)]
    cave_floor(img, rng, ground, tones, beam)
    # The bright sea mirrored in the wettest part of the floor.
    wet = ground & (YY < 146) & (abs(XX - 332) < 92 - (YY - 120) * 0.9)
    ripple = noise(rng, u * 1.6 + 3, v * 9)
    pixel.paint(img, wet & (ripple > 0.12), mix(SAND[3], SKY[4], 0.42))
    pixel.paint(img, wet & (ripple > 0.42), mix(SAND[4], SKY[5], 0.5))
    stone = [CAVE[0], CAVE[1], CAVE[2], CAVE[3], RAMP["rock"][3]]
    sea = [RAMP["shallow"][0], RAMP["shallow"][0], RAMP["shallow"][1], RAMP["shallow"][2], RAMP["shallow"][4]]
    for x, y, rx, ry in ((112, 143, 46, 7), (548, 145, 50, 8), (38, 212, 74, 18), (606, 216, 70, 18)):
        basin(img, x, y, rx, ry, rng, sea, stone)
    for x, y, long, thick in ((190, 133, 30, 14), (204, 135, 16, 10), (470, 134, 24, 13), (488, 137, 36, 15), (22, 150, 44, 22), (622, 152, 40, 22)):
        spike(img, x, y, long, thick, middle + [CAVE[3]], True)
    star(img, 92, 206, 7, RAMP["coral_gold"])
    star(img, 566, 211, 8, RAMP["coral_pink"])
    star(img, 160, 232, 6, RAMP["coral_pink"])
    pebbles(img, ground & ((YY > 228) | (YY < 146)) & (beam > 0.5), rng, RAMP["rock"], 40)
    cushion(img, 146, 134, 8, MOSS, rng)
    cushion(img, 512, 135, 9, MOSS, rng)
    return img


def star(img: np.ndarray, x: float, y: float, r: float, ramp: list[str]) -> None:
    """A starfish."""
    points = []
    for i in range(10):
        a = math.radians(-90 + i * 36 + 8)
        k = r if i % 2 == 0 else r * 0.42
        points.append((x + steady.cos(a) * k * 1.25, y + steady.sin(a) * k * 0.7))
    body = pixel.poly(W, H, points)
    pixel.paint(img, pixel.grow(body), ramp[0])
    pixel.paint(img, body, ramp[2])
    pixel.paint(img, body & ~pixel.shift(body, 1, 1), ramp[3])


HAND_ARM = [(-64, 13), (-40, 9), (-24, 5), (-16, -1), (-7, -14), (-1, -17), (3, -14), (1, -6), (2, 1), (14, 3), (30, -2), (46, -11), (52, -12), (54, -8), (47, -2), (56, -5), (60, -2), (56, 3), (47, 7), (56, 5), (59, 8), (55, 12), (44, 15), (50, 16), (50, 20), (42, 22), (24, 25), (4, 27), (-16, 27), (-38, 26), (-64, 30)]
HAND_LINES = [((30, 4), (47, -2)), ((30, 11), (47, 7)), ((28, 17), (45, 15)), ((-9, 9), (2, 1)), ((-14, 14), (-9, 9)), ((2, 13), (16, 16))]


def great_mural(img: np.ndarray, cx: int, cy: int, wide: int, tall: int, rng: np.random.Generator) -> None:
    """The mural of the gallery: an open hand that offers a light. The paint is old and has gaps."""
    mist = mix(MOSS[1], CAVE[2], 0.5)  # everything here lies in the green light of the hall
    amber, roof, tide = tinted(RAMP["amber"], mist, 0.1), tinted(RAMP["roof"], mist, 0.3), tinted(RAMP["teal"], mist, 0.15)
    wall = tinted(RAMP["rock"], mist, 0.34)
    x0, x1, y0, y1 = cx - wide // 2, cx + wide // 2, cy - tall // 2, cy + tall // 2
    chip = noise(rng, XX / 11.0, YY / 8.0) + 0.45 * noise(rng, XX / 4.0, YY / 3.0)
    # A field with a low round top. Its rim has crumbled back to the living rock.
    bow = y0 + 15 * np.abs((XX - cx) / (wide / 2)) ** 2.4
    inner = np.minimum(np.minimum(XX - x0, x1 - 1 - XX), np.minimum(YY - bow, (y1 - 1 - YY) * 1.0))
    frame = (inner > -8) & (chip < 0.62 + (inner > -1) * 9)
    panel = inner >= 0
    pixel.paint(img, pixel.grow(frame), wall[0])
    pixel.paint(img, frame, wall[2])
    around = np.where(YY > bow + 4, YY // 13 * 7, np.floor((XX - cx) / 17))
    pixel.paint(img, frame & (np.roll(around, 1, axis=0) != around) & (YY > bow), wall[1])
    pixel.paint(img, frame & (np.roll(around, 1, axis=1) != around) & (YY <= bow + 1), wall[1])
    pixel.paint(img, frame & (~pixel.shift(frame, 0, 1) | ~pixel.shift(frame, 1, 0)), wall[3])
    pixel.paint(img, frame & ~panel & pixel.grow(panel), wall[1])
    ground = mix(wall[3], wall[2], 0.45)
    pixel.paint(img, panel, ground)
    pixel.paint(img, panel & (inner < 2) & (YY < y1 - 3), wall[1])
    pixel.paint(img, panel & (chip > 0.1) & (chip < 0.3), mix(ground, wall[3], 0.6))
    # Sea along the foot, then the hand, then the light it gives.
    teal = [mix(c, ground, 0.28) for c in tide]
    for k, (color, base) in enumerate(((teal[3], y1 - 15), (teal[2], y1 - 10), (teal[1], y1 - 5))):
        line = base + np.round(2.2 * steady.sin(XX / 5.5 + k * 2.1))
        pixel.paint(img, panel & (YY >= line) & (YY < y1 - 1), color)
        pixel.paint(img, panel & (YY == line), mix(tide[3], wall[4], 0.5))
    hx, hy = cx - 6, cy + 6
    hand = pixel.poly(W, H, [(hx + x, hy + y) for x, y in HAND_ARM]) & panel
    clay = [mix(c, ground, 0.16) for c in roof]
    pixel.paint(img, pixel.grow(hand) & panel, clay[0])
    pixel.paint(img, hand, clay[2])
    pixel.paint(img, hand & ~pixel.shift(hand, 0, 2), clay[3])
    pixel.paint(img, hand & ~pixel.shift(hand, 0, -3), clay[1])
    for (ax, ay), (bx, by) in HAND_LINES:
        pixel.paint(img, PAPER.stroke((hx + ax, hy + ay), (hx + bx, hy + by)) & hand, clay[0])
    cuff = hand & (XX < hx - 47) & (XX > hx - 53)
    pixel.paint(img, cuff, mix(amber[2], ground, 0.25))
    lx, ly = hx + 22, hy - 25
    d, angle = steady.hypot(XX + 0.5 - lx, YY + 0.5 - ly), np.degrees(steady.arctan2(YY + 0.5 - ly, XX + 0.5 - lx))
    pixel.paint(img, panel & (d > 13) & (d < 22 + 3 * (np.round(angle / 22.5) % 2)) & (np.abs((angle + 11.25) % 22.5 - 11.25) < 3.4 - (d - 13) * 0.12), mix(amber[2], ground, 0.15))
    for rr, color in ((10.6, amber[1]), (9.6, amber[2]), (7.6, amber[3]), (4.4, amber[4])):
        pixel.paint(img, d < rr, color)
    gone = panel & (chip > 0.6) & (d > 13)
    pixel.paint(img, gone, wall[2])
    pixel.paint(img, gone & ~pixel.shift(gone, 1, 1), wall[1])
    for x, y, steps in ((x0 + 27, y0 + 6, 17), (x1 - 20, y0 + 20, 22), (x0 + 60, y1 - 26, 14)):
        for i in range(steps):
            x += int(rng.integers(-1, 2))
            pixel.put(img, x, y + i, wall[0])


def sea_cave_gallery() -> np.ndarray:
    """The Moss Gallery: a high green hall, still pools, and the old picture of a hand that gives."""
    rng = np.random.default_rng(404)
    img = pixel.new(W, H)
    green = mix(MOSS[0], TOP[0], 0.45)
    deep = tinted(TOP[:4], green, 0.5)
    dim = [deep[0], mix(TOP[2], MOSS[0], 0.5), mix(CAVE[1], MOSS[0], 0.62), mix(CAVE[1], MOSS[1], 0.5)]
    lit = [deep[0], mix(CAVE[1], MOSS[0], 0.55), mix(CAVE[2], MOSS[1], 0.5), mix(CAVE[3], MOSS[2], 0.45)]
    level = 0.2 + 1.7 * steady.exp(-(((XX - 330) / 170.0) ** 2 + ((YY - 74) / 52.0) ** 2)) + 0.9 * steady.exp(-(((XX - 60) / 60.0) ** 2 + ((YY - 100) / 34.0) ** 2)) + 0.9 * steady.exp(-(((XX - 590) / 60.0) ** 2 + ((YY - 100) / 34.0) ** 2))
    rock_face(img, YY < 126, rng, [deep, dim, lit], level, (30, 20))
    great_mural(img, 330, 60, 150, 72, rng)
    # Columns where dripstone from above and below has met.
    for x, thick, r in ((224, 24, lit), (438, 26, lit), (118, 34, dim), (536, 36, dim)):
        t = np.abs(YY - 62) / 62.0
        half = thick / 2 * (0.62 + 0.55 * np.clip(t, 0, 1.1) ** 2.2) + 1.1 * steady.sin(YY / 4.0 + x)
        body = (abs(XX + 0.5 - x) < half) & (YY < 127)
        side = (XX + 0.5 - x) / half
        pixel.paint(img, pixel.grow(body), deep[0])
        pixel.paint(img, body, r[2])
        pixel.paint(img, body & (side < -0.25), mix(r[2], r[3], 0.5))
        pixel.paint(img, body & (side < -0.62), r[3])
        pixel.paint(img, body & (side > 0.35), mix(r[1], r[2], 0.4))
        pixel.paint(img, body & (side > 0.7), r[1])
        pixel.paint(img, body & ((YY + (np.abs(side) * -3).astype(int) + x) % 9 == 0) & (side > -0.6), r[1])
        pixel.paint(img, body & ((YY + (np.abs(side) * -3).astype(int) + x) % 9 == 1) & (side < 0.5), r[3])
    for x, long, thick in ((20, 44, 18), (66, 30, 14), (168, 34, 15), (196, 20, 10), (262, 16, 9), (300, 12, 8), (366, 14, 8), (404, 18, 10), (482, 38, 16), (590, 48, 20), (628, 28, 14)):
        spike(img, x, 0, long, thick, dim)
    for x0, x1, y, long in ((84, 104, 34, 30), (132, 152, 30, 26), (206, 224, 22, 22), (440, 460, 20, 24), (500, 522, 34, 30), (552, 570, 28, 30), (0, 16, 26, 30), (608, 624, 34, 26)):
        strands(img, x0, x1, y, (6, long), MOSS, rng)
    # Still water along the wall, with the glow and the picture lying in it.
    water = (YY >= 112) & (YY < 142)
    pool = [mix(POOL[0], MOSS[0], 0.4), mix(POOL[1], MOSS[0], 0.35), mix(POOL[2], MOSS[1], 0.35), mix(POOL[3], MOSS[2], 0.4), MOSS[4]]
    pixel.paint(img, water, pool[1])
    glow = noise(rng, XX / 26.0, YY / 5.0) + 0.9 * steady.exp(-((XX - 330) / 120.0) ** 2)
    patches(img, water, glow, [pool[0], pool[1], pool[2]], [-0.2, 0.55])
    mirror = water & (abs(XX - 347 + 2 * steady.sin(YY * 1.4)) < 15 - (YY - 114) * 0.4) & (YY % 3 != 2)
    pixel.paint(img, mirror, mix(RAMP["amber"][3], pool[2], 0.3))
    pixel.paint(img, water & (YY == 112), pool[4])
    pixel.paint(img, water & (YY == 113) & (XX % 7 < 4), pool[3])
    for _ in range(90):
        x, y, n = int(rng.integers(0, W)), int(rng.integers(115, 132)), int(rng.integers(4, 13))
        pixel.rect(img, x, y, n, 1, pool[3] if rng.random() < 0.7 else pool[4])
    for x, y, way in ((262, 127, 1), (376, 129, -1), (478, 124, -1), (166, 124, 1)):
        stepping_snail(img, x, y, way)
    # The floor.
    ground = YY >= 135 + np.round(2 * steady.sin(XX / 19.0) + 1.2 * steady.sin(XX / 7.0))
    near, u, v = depth()
    light = 1.02 - ((XX - 325) / 330.0) ** 2 * 0.75 - np.clip((YY - 226) / 40.0, 0, 1)
    tones = [mix(CAVE[1], MOSS[0], 0.6), mix(FLOOR[1], MOSS[1], 0.5), mix(FLOOR[2], MOSS[1], 0.3), mix(FLOOR[2], MOSS[2], 0.24), mix(FLOOR[3], MOSS[3], 0.26)]
    cave_floor(img, rng, ground, tones, light)
    drop = (pixel.shift(ground, 0, -3) | pixel.shift(ground, 0, -2) | pixel.shift(ground, 0, -1)) & ~ground
    pixel.paint(img, drop, pool[0])
    pixel.paint(img, ground & ~pixel.shift(ground, 0, 2), tones[4])
    pixel.paint(img, ground & ~pixel.shift(ground, 0, 1) & (XX % 9 < 7), MOSS[4])
    stone = [CAVE[0], mix(CAVE[1], MOSS[0], 0.4), mix(CAVE[2], MOSS[1], 0.3), mix(CAVE[3], MOSS[2], 0.25), mix(CAVE[4], MOSS[3], 0.3)]
    for x, y, rx, ry in ((60, 220, 84, 15), (600, 222, 84, 15), (84, 151, 48, 6), (566, 152, 46, 6)):
        basin(img, x, y, rx, ry, rng, [pool[0], pool[0], pool[1], pool[2], pool[4]], stone)
    for x, y, r in ((22, 146, 15), (142, 143, 10), (504, 144, 11), (614, 148, 16), (156, 230, 13), (502, 233, 13), (10, 196, 13), (632, 198, 13)):
        cushion(img, x, y, r, MOSS, rng)
    return img


def stepping_snail(img: np.ndarray, x: int, y: int, way: int) -> None:
    """One of the gallery's snails, seen from the side, its shell above the water. `way` is -1 or 1."""
    body, shell = RAMP["coral_pink"], RAMP["cream"]
    foot = PAPER.limb_mask([(x - 13 * way, y), (x, y - 1), (x + 12 * way, y - 2)], [3, 7, 6])
    pixel.paint(img, pixel.grow(foot), body[0])
    pixel.paint(img, foot, body[2])
    pixel.paint(img, foot & ~pixel.shift(foot, 0, 1), body[3])
    for dx in (11 * way, 15 * way):
        pixel.rect(img, x + dx, y - 9, 1, 6, body[2])
        pixel.rect(img, x + dx, y - 11, 2, 2, "#ffffff")
        pixel.put(img, x + dx + (way > 0), y - 10, RAMP["eye"][0])
    d = steady.hypot(XX + 0.5 - x + 1, (YY + 0.5 - y + 7) * 1.1)
    a = steady.arctan2(YY + 0.5 - y + 7, XX + 0.5 - x + 1) / (2 * np.pi)
    disc = d < 9
    pixel.paint(img, d < 10, shell[0])
    pixel.paint(img, disc, shell[2])
    pixel.paint(img, disc & (XX + YY < x + y - 13), shell[3])
    pixel.paint(img, disc & (XX + YY > x + y - 2), shell[1])
    pixel.paint(img, disc & (d > 1) & (d < 8.4) & ((d / 4.2 + a) % 1 < 0.26), RAMP["roof"][2])
    pixel.rect(img, x - 17, y + 3, 34, 1, POOL[4])
    pixel.rect(img, x - 13, y + 4, 24, 1, POOL[3])


def gem(img: np.ndarray, x: float, foot: float, tall: float, broad: float, lean: float, ramp: list[str]) -> None:
    """One crystal, from `cave_things`."""
    w, h = int(broad + abs(lean) * 2) + 10, int(tall) + 6
    art = pixel.outline(things.prism(pixel.new(w, h), w / 2, h - 2, tall, broad, lean, ramp), {}, ramp[0])
    pixel.over(img, art, round(x - w / 2), round(foot - h + 2))


def cluster(img: np.ndarray, x: float, foot: float, size: float, ramp: list[str]) -> None:
    halo = ((XX + 0.5 - x) / (size * 1.25)) ** 2 + ((YY + 0.5 - foot + 1) / (size * 0.3)) ** 2 <= 1
    pixel.paint(img, halo & ((XX + YY) % 2 == 0), ramp[2])
    for dx, up, tall, broad, lean in ((-0.55, 0.12, 0.62, 0.3, -0.3), (0.52, 0.12, 0.7, 0.32, 0.3), (-0.2, 0.08, 1.0, 0.36, -0.1), (0.22, 0.02, 0.84, 0.34, 0.14), (-0.44, -0.04, 0.36, 0.24, -0.2), (0.62, -0.04, 0.34, 0.22, 0.24)):
        gem(img, x + dx * size, foot - up * size, tall * size, broad * size, lean * size, ramp)


def sea_cave_well() -> np.ndarray:
    """The chamber of the Tide-Well. The core hangs dark in the siphon's tongs, and the crystals of the
    walls give the only light. A round floor lies ready for whoever guards it."""
    rng = np.random.default_rng(1207)
    img = pixel.new(W, H)
    cx = 336
    dusk = "#2a2450"
    dark = [mix(c, dusk, 0.55) for c in TOP[:4]]
    dim = [dark[0], "#322f5c", "#434274", "#575a8c"]
    soft = [dark[0], "#484678", "#61649a", "#8288b6"]
    built = [mix(c, "#5a5596", 0.34) for c in RAMP["rock"]]
    gold = [mix(c, "#5a5596", 0.18) for c in RAMP["brass"]]
    out = (XX - cx) / 330.0
    foot = 118 + 20 * out ** 2
    level = 0.1 + 1.5 * steady.exp(-(((XX - cx) / 210.0) ** 2 + ((YY - 84) / 46.0) ** 2)) + 0.8 * steady.exp(-(((np.abs(XX - cx) - 260) / 50.0) ** 2 + ((YY - 110) / 30.0) ** 2))
    rock_face(img, YY < 145, rng, [dark, dim, soft], level, (28, 18))
    # Two bands of dressed stone run round the wall, bent like the room itself.
    band = YY - foot
    for top, tall, wave in ((-50, 15, True), (-13, 13, False)):
        here = (band >= top) & (band < top + tall)
        block = np.floor((XX - cx + (9 if wave else 0)) / 18)
        pixel.paint(img, here, built[1])
        pixel.paint(img, here & (np.abs(out) < 0.62), mix(built[1], built[2], 0.55))
        pixel.paint(img, here & (np.abs(out) < 0.36), built[2])
        pixel.paint(img, here & (np.roll(block, 1, axis=1) != block), built[0])
        pixel.paint(img, here & (band < top + 1), built[3])
        pixel.paint(img, here & (band >= top + tall - 1), built[0])
        pixel.paint(img, (band >= top + tall) & (band < top + tall + 1.5), dark[0])
        if wave:
            curve = np.round(3.4 * steady.sin((XX - cx) / 18.0 * 2 * np.pi))
            line = here & (np.abs(band - top - 7 - curve) < 0.9)
            pixel.paint(img, pixel.shift(line, 0, 1) & here, built[3])
            pixel.paint(img, line, built[0])
            pixel.paint(img, here & (np.abs(XX - cx) % 18 == 9) & (np.abs(band - top - 7) < 1.5), gold[3])
    # A great sun is cut into the wall behind the well.
    d, a = steady.hypot(XX + 0.5 - cx, (YY + 0.5 - 76)), np.degrees(steady.arctan2(YY + 0.5 - 76, XX + 0.5 - cx))
    up = YY < 116
    disc = (d < 62) & up
    pixel.paint(img, (d < 64) & up, dark[0])
    pixel.paint(img, disc, built[1])
    pixel.paint(img, disc & (XX + YY < cx + 60), mix(built[1], built[2], 0.6))
    turn = (a + 7.5) % 15 - 7.5
    ray = disc & (d < 59 - 6 * (np.round(a / 15) % 2)) & (np.abs(turn) * d / 57.3 < 4.2 - (d - 40) * 0.11)
    pixel.paint(img, ray, gold[1])
    pixel.paint(img, ray & (turn < 0), gold[2])
    pixel.paint(img, disc & (d > 60), built[3])
    pixel.paint(img, disc & (d > 60) & (XX > cx + 20), built[0])
    # Dripstone round the vault, moss that has gone dark.
    for x, long, thick in ((18, 40, 18), (70, 26, 14), (112, 42, 17), (158, 24, 12), (204, 30, 13), (246, 14, 9), (424, 16, 9), (468, 32, 14), (514, 22, 12), (560, 44, 18), (604, 28, 14), (632, 36, 16)):
        spike(img, x, 0, long, thick, dim)
    old = [mix(c, dusk, 0.2) for c in RAMP["moss_dark"]] + [mix(MOSS[1], RAMP["moss_dark"][3], 0.5)]
    for x0, x1, y in ((86, 108, 56), (176, 198, 46), (476, 500, 46), (572, 594, 58)):
        strands(img, x0, x1, y, (5, 20), old, rng)
    # Niches with crystal lights.
    for x, y, ramp in ((132, 104, "violet"), (540, 104, "violet"), (206, 96, "cyan"), (466, 96, "cyan")):
        for rx, ry, color in ((13, 19, built[0]), (12, 18, built[2]), (9.4, 15, dark[0]), (7.6, 12, mix(RAMP[ramp][0], dark[0], 0.3))):
            pixel.paint(img, ((((XX + 0.5 - x) / rx) ** 2 + ((YY + 0.5 - y + 4) / ry) ** 2 <= 1) & (YY < y - 4)) | ((np.abs(XX + 0.5 - x) < rx) & (YY >= y - 4) & (YY < y + 8 + (rx > 10))), color)
        pixel.rect(img, x - 14, y + 8, 28, 2, built[3])
        pixel.rect(img, x - 14, y + 10, 28, 1, built[0])
        for dx, tall, lean in ((-4, 9, -2), (4, 10, 2), (0, 16, 0)):
            gem(img, x + dx, y + 7, tall, 6, lean, RAMP[ramp])
    # Floor, with rings and rays of inlay so worn that they are only a shade darker.
    ground = YY >= np.round(foot)
    near, u, v = depth()
    light = 1.0 - np.clip(steady.hypot((XX - 326) / 330.0, (YY - 178) / 74.0) - 0.42, 0, 2) * 0.95
    tones = ["#3f3d69", "#605f8c", "#8585a9", "#a3a2bf", "#bfbdd0"]
    cave_floor(img, rng, ground, tones, light, 170)
    e = steady.hypot((XX + 0.5 - 330) / 250.0, (YY + 0.5 - 184) / 47.0)
    ang = np.degrees(steady.arctan2((YY + 0.5 - 184) / 47.0, (XX + 0.5 - 330) / 250.0))
    thin = np.where(np.abs(steady.sin(np.radians(ang))) > 0.35, 0.014, 0.007)
    ring = (np.abs(e - 1.0) < thin) | (np.abs(e - 0.93) < thin) | (np.abs(e - 0.4) < thin * 1.6)
    round_ = e * steady.hypot(250 * steady.sin(np.radians(ang)), 47 * steady.cos(np.radians(ang))) * np.pi / 180
    spoke = (e > 0.46) & (e < 0.86) & (np.abs((ang + 11.25) % 22.5 - 11.25) * round_ < (0.88 - e) * 13)
    worn = noise(rng, u * 2.1 + 13, v * 5 + 40) < 0.3
    pixel.paint(img, ground & spoke, "#9694b4")
    pixel.paint(img, ground & spoke & (light < 0.7), "#77769d")
    pixel.paint(img, ground & ring & worn, "#77769d")
    pixel.paint(img, ground & ~pixel.shift(ground, 0, 1), dark[0])
    # The well itself, as large as a house beside the people in front of it.
    hollow = ((XX - cx) / 62.0) ** 2 + ((YY - 134) / 9.0) ** 2 <= 1
    pixel.paint(img, hollow & ground, "#605f8c")
    pixel.paint(img, hollow & ground & ((XX + YY) % 2 == 0), "#4a4874")
    pixel.over(img, things.tide_well("siphoned", 0), cx - 48, 44)
    for x, y, n in ((296, 143, 9), (318, 145, 12), (346, 144, 14), (370, 142, 8)):  # its red lights on the wet stone
        pixel.rect(img, x, y, n, 1, mix(RAMP["red"][2], tones[1], 0.35))
    water = [dark[0], "#1f3f6a", "#2d6390", "#4d92b8", "#bfeaf2"]
    stone = [dark[0], "#565a88", "#7f86ae", "#a7adca", "#d2d5e2"]
    for x, y, rx, ry in ((92, 154, 44, 7), (572, 154, 46, 7), (30, 226, 78, 15), (614, 226, 78, 15)):
        basin(img, x, y, rx, ry, rng, water, stone)
    for x, y, size, ramp in ((26, 158, 26, "cyan"), (148, 147, 17, "violet"), (520, 147, 17, "violet"), (620, 158, 28, "cyan"), (124, 236, 24, "violet"), (522, 238, 22, "cyan")):
        cluster(img, x, y, size, RAMP[ramp])
    for x, y, long, thick in ((58, 146, 26, 13), (500, 143, 16, 9), (602, 148, 34, 15), (170, 144, 13, 8)):
        spike(img, x, y, long, thick, soft, True)
    return img


# Spring Cave ---------------------------------------------------------------------------------------

def spring_cave() -> np.ndarray:
    """The spring that feeds the aqueduct: a small sunlit cave with a hole in its roof, ferns and clear water."""
    rng = np.random.default_rng(88)
    img = pixel.new(W, H)
    cx = 322
    bright = ["#7a5a4c", "#c2a079", "#e6cfa0", "#f8eac2", "#fffbe8"]
    warm = ["#6b4d4c", "#a8876c", "#cdb084", "#e6d0a2", "#f8eac2"]
    shade = ["#4c4050", "#7d6a66", "#a08b77", "#bfa98a", "#dcc9a2"]
    # Daylight comes in from the top left and lands on the right of the spring.
    beam = (XX - 262 - YY * 0.62 > 0) & (XX - 352 - YY * 0.95 < 0)
    level = 0.25 + 1.55 * steady.exp(-(((XX - 340) / 180.0) ** 2 + ((YY - 60) / 80.0) ** 2)) + 0.75 * beam
    rock_face(img, YY < 140, rng, [shade, warm, bright], level, (34, 20))
    for x0, x1, part in ((262, 300, 0.4), (312, 352, 0.4)):
        ray = (YY < 122) & (XX > x0 + YY * 0.62) & (XX < x1 + YY * 0.8)
        for tone in np.unique(img[ray][:, :3], axis=0):
            here = ray & np.all(img[..., :3] == tone, axis=2)
            pixel.paint(img, here, mix("#%02x%02x%02x" % tuple(int(v) for v in tone), bright[4], part))
    # The hole in the roof, with sky and leaves.
    a = steady.arctan2(YY + 0.0, (XX - 306.0) / 2.2)
    sky_hole = steady.hypot((XX - 306) / 2.4, YY + 4) + 2.4 * steady.sin(a * 9) + 1.6 * steady.sin(a * 17 + 1) < 26
    pixel.paint(img, pixel.grow(pixel.grow(sky_hole)), shade[0])
    pixel.paint(img, sky_hole, SKY[2])
    pixel.paint(img, sky_hole & (YY > 9 + steady.sin(XX / 5.0)), SKY[4])
    for x, y, r in ((286, 10, 9), (299, 7, 11), (314, 12, 8)):
        pixel.paint(img, sky_hole & pixel.disc(W, H, x, y, r), CLOUD[3])
        pixel.paint(img, sky_hole & pixel.disc(W, H, x - 1, y - 2, r - 2), CLOUD[4])
    rim = pixel.grow(pixel.grow(pixel.grow(sky_hole))) & ~sky_hole & (YY > 2)
    clumps(img, rim, rng, LEAF[:4], 54, (3, 6))
    for x0, x1, y, long in ((238, 256, 14, 30), (352, 372, 14, 36), (262, 274, 22, 14), (338, 350, 22, 16)):
        strands(img, x0, x1, y, (6, long), [LEAF[0], LEAF[1], LEAF[2], LEAF[3], LEAF[4]], rng)
    for x, long, thick in ((22, 40, 18), (74, 28, 14), (128, 34, 16), (182, 20, 11), (212, 26, 11), (398, 24, 11), (440, 34, 14), (486, 20, 11), (532, 38, 16), (580, 26, 14), (622, 42, 18)):
        spike(img, x, 0, long, thick, warm if abs(x - cx) < 170 else shade)
    # The first arch of the aqueduct: the water leaves the cave through it, on the right.
    for rx, ry, color in ((29, 35, warm[0]), (28, 34, bright[2]), (20, 26, warm[0]), (19, 25, "#2f5f6a"), (14, 19, "#7fc4bf"), (9, 12, SKY[5])):
        pixel.paint(img, ((((XX + 0.5 - 470) / rx) ** 2 + ((YY + 0.5 - 92) / ry) ** 2 <= 1) & (YY < 92)) | ((np.abs(XX + 0.5 - 470) < rx) & (YY >= 92) & (YY < 124)), color)
    d, turn = steady.hypot((XX + 0.5 - 470) / 28, (YY + 0.5 - 92) / 34), np.degrees(steady.arctan2(92.5 - YY, XX + 0.5 - 470))
    ring = (d <= 1) & (steady.hypot((XX + 0.5 - 470) / 20, (YY + 0.5 - 92) / 26) > 1) & (YY < 92)
    pixel.paint(img, ring & (turn % 22.5 < 3), warm[1])
    pixel.paint(img, ring & (d > 0.95) & (XX < 480), bright[4])
    pixel.rect(img, 490, 92, 8, 40, bright[2])
    pixel.rect(img, 498, 92, 1, 40, warm[0])
    pixel.rect(img, 489, 92, 1, 40, warm[0])
    for x in (442, 490):
        for y in (92, 103, 114, 125):
            pixel.rect(img, x, y, 8, 1, bright[4])
            pixel.rect(img, x, y + 10, 8, 1, warm[1])
    # The spring: a carved shell high in the rock, and the water that falls from it.
    water = [RAMP["shallow"][0], RAMP["shallow"][1], RAMP["shallow"][2], RAMP["shallow"][3], RAMP["shallow"][4]]
    sheet = (np.abs(XX + 0.5 - cx) < 7 + (YY - 58) * 0.05 + 0.8 * steady.sin(YY * 0.5)) & (YY >= 57) & (YY < 124)
    pixel.paint(img, pixel.grow(sheet) & (YY > 58), warm[1])
    pixel.paint(img, sheet, water[3])
    streak = noise(rng, XX / 1.7, YY / 19.0)
    pixel.paint(img, sheet & (streak > 0.12), water[4])
    pixel.paint(img, sheet & (streak < -0.3), water[2])
    pixel.paint(img, sheet & (streak > 0.5), "#ffffff")
    shell = (((XX + 0.5 - cx) / 21) ** 2 + ((YY + 0.5 - 59) / 19) ** 2 <= 1) & (YY < 59)
    fan = np.degrees(steady.arctan2(62.0 - YY, XX + 0.5 - cx))
    pixel.paint(img, pixel.grow(shell), warm[0])
    pixel.paint(img, shell, bright[3])
    pixel.paint(img, shell & (fan % 20 < 5), warm[1])
    pixel.paint(img, shell & ((XX > cx + 12) | (YY > 55)), bright[2])
    pixel.paint(img, shell & (steady.hypot(XX + 0.5 - cx, YY + 0.5 - 59) < 8), RAMP["amber"][3])
    pixel.paint(img, shell & (steady.hypot(XX + 0.5 - cx, YY + 0.5 - 59) < 5), RAMP["amber"][4])
    pixel.rect(img, cx - 16, 58, 32, 3, bright[4])
    pixel.rect(img, cx - 16, 61, 32, 1, warm[0])
    pixel.paint(img, sheet & (YY < 64) & (YY > 58), water[4])
    # Pool and channel.
    pool = (YY >= 119) & (((XX - cx) / 122.0) ** 2 + ((YY - 122) / 15.0) ** 2 <= 1 + 0.06 * steady.sin(XX / 6.0))
    channel = (YY >= 119) & (YY < 129) & (XX >= 380) & (XX < 490)
    pool |= channel
    pillar = (XX >= 489) & (XX < 499) & (YY < 134)
    inside = (np.abs(XX + 0.5 - 470) < 19) & (YY >= 106) & (YY < 119)
    pixel.paint(img, inside, water[2])
    pixel.paint(img, inside & ((YY == 106) | ((XX * 3 + YY * 7) % 17 < 5)), water[3])
    ground = (YY >= 119) & ~pillar
    near, u, v = depth()
    light = 0.98 - ((XX - 330) / 340.0) ** 2 * 0.7
    tones = ["#a08b77", "#c9b088", "#dfc99a", "#efdfb2", "#faf1d0"]
    cave_floor(img, rng, ground, tones, light, 210)
    curb = pixel.shift(pool, 0, 2) | pixel.shift(pool, 0, 4) | pixel.shift(pool, 3, 1) | pixel.shift(pool, -3, 1) | pool
    curb &= ~pillar
    pixel.paint(img, pixel.shift(curb, 0, 2) & ~curb & ~pillar, warm[1])
    pixel.paint(img, curb, bright[3])
    pixel.paint(img, curb & ((XX // 13 * 13) == XX), warm[1])
    pixel.paint(img, curb & ~pixel.shift(curb, 0, -1), warm[0])
    pixel.paint(img, pool, water[2])
    pixel.paint(img, pool & ~pixel.shift(pool, 0, 2) & ~pixel.shift(inside, 0, 2), water[0])
    pixel.paint(img, pool & (steady.hypot((XX - cx) / 74.0, (YY - 124) / 8.0) < 1), water[3])
    pixel.paint(img, pool & (np.abs(steady.hypot((XX - cx) / 2.6, YY - 123) - 12) < 0.8), water[4])
    pixel.paint(img, pool & (np.abs(steady.hypot((XX - cx) / 2.6, YY - 123) - 7) < 0.8), "#ffffff")
    for _ in range(46):
        x, y, n = int(rng.integers(200, 490)), int(rng.integers(121, 136)), int(rng.integers(3, 10))
        pixel.paint(img, pool & (YY == y) & (XX >= x) & (XX < x + n), water[4] if rng.random() < 0.5 else water[3])
    for x, y, r in ((cx - 8, 122, 4), (cx + 8, 122, 4), (cx, 124, 5), (cx - 14, 124, 2.6), (cx + 14, 124, 2.6)):
        pixel.paint(img, pixel.disc(W, H, x, y, r) & (YY < 126), "#ffffff" if r > 3 else water[4])
    # The deep pool on the left reaches the sea, and the old turtle rests there. A small one on the right.
    stone = [warm[0], warm[1], warm[2], bright[2], bright[4]]
    deep = [water[0], RAMP["deep"][2], mix(RAMP["deep"][3], water[1], 0.5), water[2], water[4]]
    basin(img, 138, 148, 60, 11, rng, deep, stone)
    head = things.turtle(0)[:21]
    pixel.over(img, pixel.flip(head), 116, 127)
    pixel.rect(img, 112, 148, 54, 1, water[4])
    pixel.rect(img, 118, 149, 38, 1, water[3])
    basin(img, 600, 214, 74, 17, rng, deep, stone)
    # Ferns, grass and flowers where the light reaches.
    for x, y, reach in ((213, 137, 26), (517, 135, 30), (546, 141, 19), (24, 166, 34), (630, 166, 34), (16, 240, 46), (510, 243, 30)):
        for i, t in enumerate((0, 1, 0.14, 0.86, 0.3, 0.7, 0.5)):
            frond(img, x, y, -166 + 152 * t, reach * (0.8 + 0.3 * steady.sin(t * math.pi)), reach * 0.42, max(reach * 0.15, 3), LEAF[:4] if i < 3 else [LEAF[0], LEAF[1], mix(LEAF[2], LEAF[3], 0.45), LEAF[4]])
    turf = ground & ~pool & (np.abs(XX - 322) > 262 - np.clip(YY - 200, 0, 40) * 0.5 + 9 * steady.sin(YY / 7.0) + 12 * noise(rng, u * 2, v * 3)) & (YY > 136)
    turf &= ~((steady.hypot((XX - 600) / 80.0, (YY - 214) / 20.0) < 1.08) | (steady.hypot((XX - 138) / 66.0, (YY - 148) / 14.0) < 1.08))
    patches(img, turf, noise(rng, u * 2 + 5, v * 3 + 30), [GRASS[1], GRASS[2], GRASS[3]], [-0.3, 0.35])
    tufts(img, pixel.grow(turf), rng, GRASS, 420, (3, 9))
    flowers(img, rng, [(232, 139, 6, 5), (494, 138, 7, 6), (60, 226, 20, 14), (590, 238, 16, 8)], ["white", "coral_gold", "coral_pink"])
    pebbles(img, ground & ~pool & ((YY > 228) | (YY < 146)), rng, warm, 34)
    return img


SCENES = {"verbena_hill_road": verbena_hill_road, "verbena_north_path": verbena_north_path, "sea_cave_mouth": sea_cave_mouth, "sea_cave_gallery": sea_cave_gallery,
          "sea_cave_well": sea_cave_well, "spring_cave": spring_cave}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
