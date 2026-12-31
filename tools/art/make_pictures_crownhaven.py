"""Draws the two story pictures of Crownhaven Atoll, 640x240. The middle 320 pixels make sense alone.

`crownhaven_in_sight`: a clear and windy morning over the bow of the *Windrunner*. The ring of reef is broken in
two places. Kingsreach stands on its high islet at the left, the domes of Glasswater lie low at the right, and a
mile of white arches joins them. Half of the lamps are dark. Very far away lies a low storm cloud.

`open_water_night`: the night the King speaks of, eighteen years ago. He stands at a lit window over the harbor
and we see only his back. Out on the black water are the lamps of many ships, and some of them are going out.
One ship has come near with all its lamps lit, and waits for an order.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
import windrunner_things as windrunner
from crownhaven_scenery import (BLUE, BRASS, CRYSTAL, DEEP, HAZE, LAGOON, RAMP, SAND, SKY, STONE, WHITE, Plan, billow, far, glasswater, gulls, halo,
                                kingsreach, mix, reflect, sail, span, storm, wisps)
from make_backgrounds import XX, YY, noise
from make_backgrounds_cay import patches
from make_picture_ship_deck import fit
from mistwood_scenery import PAPER, hang, rope, solid, wash
from scenery import H, W, bands
from undertow_well import smooth

HULL, DECK, CLOTH = RAMP["ship_hull"], RAMP["ship_deck"], RAMP["room_cream"]


# Crownhaven in sight -------------------------------------------------------------------------------

LINE = 84  # the horizon


def ring_of_reef(img: np.ndarray, rng: np.random.Generator, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """The atoll from the height of a bow: turquoise inside, a band of coral, and surf along its outer side.
    Returns where the lagoon is."""
    a = np.degrees(steady.arctan2((YY + 0.5 - cy) / ry, (XX + 0.5 - cx) / rx))
    d = steady.hypot((XX + 0.5 - cx) / rx, (YY + 0.5 - cy) / ry)
    wobble = 0.05 * noise(rng, XX / 26.0, YY / 5.0) + 0.02 * noise(rng, XX / 6.0, YY / 2.0)
    d = d + wobble * np.clip((YY - LINE) / 20.0, 0.2, 1.2)
    # Two gaps: one toward us, one at the far right. The sea looks deep in them.
    gap = ((a > 48) & (a < 71)) | ((a > -26) & (a < -8)) | ((a > 126) & (a < 136))
    sea = YY > LINE + 1
    inside = sea & (d < 0.93)
    tones = [mix(LAGOON[1], HAZE, 0.12), mix(LAGOON[1], LAGOON[2], 0.5), LAGOON[2], mix(LAGOON[2], LAGOON[3], 0.4), mix(LAGOON[2], LAGOON[3], 0.8)]
    patches(img, inside, d * 0.75 + 0.35 * noise(rng, XX / 40.0, YY / 6.0) + np.clip((YY - cy) / 60.0, 0, 0.4), tones, [0.02, 0.24, 0.5, 0.74])
    coral = sea & (d >= 0.93) & (d < 1.05) & ~gap
    pixel.paint(img, coral, mix(LAGOON[3], SAND[2], 0.35))
    spots = noise(rng, XX / 5.0, YY / 1.6)
    pixel.paint(img, coral & (spots > 0.28), SAND[3])
    pixel.paint(img, coral & (spots < -0.36), mix(LAGOON[1], SAND[1], 0.4))
    pixel.paint(img, sea & gap & (d >= 0.8) & (d < 1.1), mix(DEEP[2], LAGOON[1], 0.5))
    pixel.paint(img, sea & gap & (d >= 0.9) & (d < 1.1), DEEP[2])
    edge = sea & (d >= 1.05) & (d < 1.05 + 0.1 * np.clip((YY - LINE) / 40.0, 0.35, 1.2)) & ~gap
    pixel.paint(img, edge, "#fbfdf8")
    pixel.paint(img, edge & (noise(rng, XX / 4.0, YY / 1.3) < -0.28), mix(LAGOON[3], "#ffffff", 0.45))
    pixel.paint(img, sea & ~edge & pixel.shift(edge, 2, 1) & (d > 1.05) & ((XX + YY) % 3 > 0), mix(DEEP[2], LAGOON[2], 0.6))
    return inside


def swell(img: np.ndarray, rng: np.random.Generator, top: int, count: int, tones: tuple[str, str, str], cap: str) -> None:
    """Waves that come toward us: a lit back, a dark front, and white caps where the wind has them."""
    for _ in range(count):
        y = int(top + steady.power(rng.random(), 1.3) * (H - top))
        near = (y - top) / (H - top)
        n, x = int(4 + 34 * near * rng.uniform(0.5, 1.2)), int(rng.integers(-20, W))
        lift = max(1, int(1 + 3 * near))
        for i in range(n):
            up = round(lift * steady.sin(np.pi * (i + 0.5) / n))
            if 0 <= x + i < W:
                pixel.rect(img, x + i, y - up, 1, 1, tones[2])
                pixel.rect(img, x + i, y - up + 1, 1, max(1, up), tones[1])
                pixel.rect(img, x + i, y + 1, 1, 1 + int(near > 0.4), tones[0])
        if rng.random() < 0.3:  # a white cap, blown to the right
            m = max(3, n // 3)
            pixel.rect(img, x + n // 2 - m // 2, y - lift, m, 1, cap)
            pixel.rect(img, x + n // 2 - m // 2 + 2, y - lift + 1, max(2, m - 1), 1, cap)
            for i in range(int(near * 5)):
                pixel.rect(img, x + n // 2 + m // 2 + 2 + i * 3, y - lift - (i % 2), 2, 1, cap)


def long_bridge(img: np.ndarray, x0: int, x1: int, road: tuple[float, float], sea: tuple[float, float], wide: float) -> None:
    """A mile of arches, and a lamp on every pier. Every second one is dark."""
    count = round((x1 - x0) / wide)
    step = (x1 - x0) / count

    def at(i: float) -> tuple[float, float, float]:
        t = i / count
        return x0 + step * i, road[0] + (road[1] - road[0]) * t - 3.0 * steady.sin(np.pi * t), sea[0] + (sea[1] - sea[0]) * t

    for i in range(count):
        a, b = at(i), at(i + 1)
        span(img, a[0], b[0], (a[1], b[1]), (a[2], b[2]), far(WHITE, 0.1), 1, 0.16)
    for i in range(1, count):
        x, y, _ = at(i)
        px, py = round(x), round(y)
        pixel.rect(img, px, py - 3, 1, 4, "#5c5a6e")
        if i % 2:  # lit: a small star
            pixel.grid(img, px - 2, py - 8, "..c..\n.cwc.\ncwwwc\n.cwc.\n..c..", {"c": CRYSTAL[3], "w": "#ffffff"})
        else:
            pixel.grid(img, px - 1, py - 7, ".d.\nddd\nddd\n.d.", {"d": "#3d5670"})


def foredeck(img: np.ndarray, rng: np.random.Generator, x: int, y: int) -> None:
    """The bow from behind: boards that run together, the rail on both sides, the bowsprit with its furled jib."""
    left = [(18, H + 46), (96, H + 1), (176, 214), (252, 193), (x - 7, y)]
    right = [(2 * x - px, py) for px, py in left]
    cl, _ = smooth(left, [1.0] * 5)
    cr, _ = smooth(right, [1.0] * 5)
    inside = pixel.poly(W, H, cl + cr[::-1])
    # White water that the bow throws to both sides.
    rim = np.where(inside.any(axis=0), inside.argmax(axis=0), H + 30)  # the highest row of the ship in each column
    for px in range(int(cl[0][0]) - 60, int(cr[0][0]) + 60):
        if not 0 <= px < W:
            continue
        away = abs(px - x)
        edge = rim[px] if rim[px] < H else H + 0.55 * (away - 226)
        crest = 3 + 0.055 * away + (1 + away / 130) * steady.sin(px / 8.0) + (0.6 + away / 260) * steady.sin(px / 3.1 + 1)
        top = int(round(edge - crest))
        pixel.rect(img, px, top, 1, H - top, mix(DEEP[2], LAGOON[2], 0.55))
        pixel.rect(img, px, top + 5, 1, H - top - 5, LAGOON[3])
        pixel.rect(img, px, top, 1, 5 + int(px % 9 > 5), "#d3ecec")
        pixel.rect(img, px, top, 1, 3 + int(px % 7 < 3) + int(away > 120), "#ffffff")
        if rng.random() < 0.05 + away / 1800:  # spray
            pixel.rect(img, px, top - int(rng.integers(2, 9)), int(rng.integers(1, 3)), 1, "#ffffff")
    pixel.paint(img, inside, DECK[2])
    # The boards: they meet far in front of the ship.
    for k in range(-26, 27):
        a, b = (x + k * 18, H + 6), (x + k * 3.4, y - 6)
        seam = PAPER.stroke(a, b) & inside
        pixel.paint(img, seam, mix(DECK[1], DECK[0], 0.35))
        if k % 3 == 0:
            pixel.paint(img, PAPER.stroke((a[0] + 1.4, a[1]), (b[0] + 1.4, b[1])) & inside & ~seam, mix(DECK[2], DECK[3], 0.5))
    pixel.paint(img, inside & (noise(rng, XX / 20.0, YY / 6.0) > 0.45) & ((XX + YY) % 2 == 0), mix(DECK[2], DECK[1], 0.4))
    # The inner side of the bulwark and its rail.
    for line, side in ((cl, 1), (cr, -1)):
        wall = pixel.poly(W, H, line + [(px + side * 5, py + 15) for px, py in line[::-1]]) & (YY < H)
        pixel.paint(img, wall, HULL[2] if side > 0 else HULL[3])
        for i in range(2, len(line) - 1, 3):
            px, py = line[i]
            post = PAPER.stroke((px, py), (px + side * 4, py + 14)) | PAPER.stroke((px + 1, py), (px + side * 4 + 1, py + 14)) | PAPER.stroke((px + 2, py), (px + side * 4 + 2, py + 14))
            pixel.paint(img, post & wall, HULL[1])
        pixel.paint(img, pixel.shift(wall, 0, 2) & inside & ~wall, mix(DECK[1], DECK[0], 0.6))
        rail = PAPER.limb_mask(line, [6.0 + 3.0 * abs(px - x) / 330 for px, _ in line])
        solid(img, rail, HULL, 2)
        pixel.paint(img, rail & ~pixel.shift(rail, 0, 1), HULL[4])
        inlay = PAPER.limb_mask([(px, py + 1) for px, py in line], [1.6] * len(line))
        pixel.paint(img, inlay & rail, RAMP["paint_teal"][2])
    # The stem, the bowsprit and the jib that is rolled up on it.
    tip = (x + 2, 118)
    solid(img, PAPER.limb_mask([(x, y + 18), (x, y - 4), tip], [17, 14, 4]), HULL, 3)
    roll, wide = smooth([(x + 2, y - 9), (x + 5, 162), (x + 4, 144), (x + 3, 127)], [9, 12, 9, 4])
    furl = PAPER.limb_mask(roll, wide)
    solid(img, furl, [HULL[0]] + CLOTH[1:4], 2)
    for t in range(y - 14, 126, -9):
        tie = furl & (np.abs(YY - t - (XX - x) * 0.3) < 1.2)
        pixel.paint(img, tie, HULL[2])
    for py, w in ((y - 2, 20), (y + 7, 22)):
        pixel.rect(img, x - w // 2 - 1, py - 1, w + 2, 6, BRASS[0])
        pixel.rect(img, x - w // 2, py, w, 4, BRASS[2])
        pixel.rect(img, x - w // 2, py, w, 1, BRASS[4])
        pixel.rect(img, x + w // 2 - 4, py + 1, 4, 3, BRASS[1])
    # Stays: one goes up over our heads, two go down to the rail.
    tarred = mix(HULL[0], HULL[2], 0.4)
    rope(img, [tip, (x - 7, -4)], (tarred, mix(tarred, HAZE, 0.5)))
    rope(img, hang(tip, cl[-6], 3), (tarred,))
    rope(img, hang(tip, cr[-6], 3), (tarred,))
    flag = pixel.poly(W, H, [(x + 1, 86), (x + 17, 89), (x + 13, 92), (x + 18, 96), (x + 1, 94)])
    pixel.paint(img, pixel.grow(flag), RAMP["paint_teal"][0])
    pixel.paint(img, flag, RAMP["paint_teal"][2])
    pixel.paint(img, flag & (YY < 90), RAMP["paint_teal"][3])


def corner_sail(img: np.ndarray, points: list[tuple[float, float]], patch: tuple[int, int, int, int, str], lit: float) -> None:
    """The edge of a sail that hangs into the picture."""
    mask = pixel.poly(W, H, points)
    pixel.paint(img, pixel.grow(mask), RAMP["sailcloth"][0])
    pixel.paint(img, mask, CLOTH[2])
    pixel.paint(img, mask & (np.abs(((XX + YY * lit) % 44) - 10) < 9), CLOTH[3])
    pixel.paint(img, mask & ((XX + np.round(YY * lit)) % 22 == 0), mix(CLOTH[2], CLOTH[1], 0.5))
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -6), mix(CLOTH[2], CLOTH[1], 0.6))
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -2), CLOTH[1])
    x, y, w, h, tone = patch
    cloth = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h) & mask
    pixel.paint(img, cloth, tone)
    pixel.paint(img, cloth & ((XX == x) | (XX == x + w - 1) | (YY == y) | (YY == y + h - 1)) & ((XX + YY) % 3 == 0), CLOTH[3])


def crownhaven_in_sight() -> np.ndarray:
    rng = np.random.default_rng(1111)
    img = pixel.new(W, H)
    bands(img, SKY, [0, 16, 32, 47, 60, 71, 79], 0, LINE)
    wisps(img, rng, [(140, 12, 90), (356, 8, 120), (470, 30, 80), (24, 40, 70)])
    billow(img, rng, 44, 66, 130, 34, towers=4)
    billow(img, rng, 604, 70, 130, 40, towers=4)
    billow(img, rng, 404, 44, 84, 20, towers=3)
    storm(img, rng, 312, 404, LINE - 5, 11, LINE, 0.34)
    # The open sea, the ring, the two cities and what joins them.
    bands(img, [mix(DEEP[2], SKY[4], 0.35), mix(DEEP[2], SKY[4], 0.12), DEEP[2], mix(DEEP[2], DEEP[1], 0.5), DEEP[1]], [0, 3, 12, 60, 100], LINE, H)
    pixel.paint(img, (YY == LINE) & (XX % 5 < 3), SKY[5])
    swell(img, rng, 132, 330, (mix(DEEP[1], DEEP[0], 0.4), mix(DEEP[2], DEEP[1], 0.4), mix(DEEP[2], LAGOON[2], 0.35)), "#eef9f6")
    inside = ring_of_reef(img, rng, 322, 114, 316, 26)
    for _ in range(170):
        x, y = int(rng.integers(0, W)), int(rng.integers(LINE + 6, 140))
        if inside[y, x]:
            pixel.paint(img, inside & (YY == y) & (XX >= x) & (XX < x + int(rng.integers(3, 11))), LAGOON[3] if rng.random() < 0.7 else LAGOON[4])
    kingsreach(img, rng, 214, 108, 0.68, 0.1, lit=0.5)
    glasswater(img, rng, 452, 112, 0.46, 0.04)
    long_bridge(img, 292, 402, (95.0, 99.0), (108.0, 112.0), 9.2)
    for x0, x1, y, tone in ((140, 290, 110, STONE), (404, 502, 114, WHITE)):
        reflect(img, rng, x0, x1, y, y + 11, [mix(tone[2], LAGOON[2], 0.4), LAGOON[1], mix(tone[1], LAGOON[1], 0.5)], 0.45)
    # Small islands of sand on the ring.
    for x, y, r, palms in ((58, 122, 24, 3), (560, 124, 26, 3), (520, 132, 12, 1), (112, 131, 11, 1)):
        bar = (((XX + 0.5 - x) / r) ** 2 + ((YY + 0.5 - y) / (r * 0.16)) ** 2 < 1)
        pixel.paint(img, bar, SAND[2])
        pixel.paint(img, bar & (YY < y), SAND[3])
        pixel.paint(img, bar & ~pixel.shift(bar, 0, -1), SAND[1])
        plan = Plan(img, x, y, 1.0, 0.04)
        for k in range(palms):
            plan.palm(-r * 0.5 + k * r * 0.45, 0, 12 + (k * 5) % 7)
    for x, y, size, tone in ((334, 122, 0, "sailcloth"), (372, 128, 0, "royal_blue"), (300, 118, 1, "sailcloth"), (386, 119, 1, "sailcloth"), (118, 113, 1, "sailcloth")):
        sail(img, x, y, RAMP[tone], 0.08, size)
    gulls(img, [(336, 30, 0), (352, 38, 1), (300, 52, 0), (396, 62, 2), (536, 44, 0), (120, 56, 1), (86, 70, 0)])
    corner_sail(img, [(-4, -4), (118, -4), (104, 10), (70, 26), (36, 36), (-4, 42)], (30, 4, 17, 15, RAMP["coral_gold"][2]), 0.4)
    rope(img, hang((-2, 42), (30, 236), 4), (HULL[1],))
    foredeck(img, rng, 322, 182)
    pixel.over(img, windrunner.coil(True), 236, 222)
    pixel.over(img, windrunner.rail_lantern(), 408, 178)
    return img


# The Night of Open Water ---------------------------------------------------------------------------

NIGHT = ["#0a0f22", "#0f1730", "#16213e", "#1f2d4f", "#2c3f66", "#3f5680"]  # the sky, down to the horizon
BLACK = ["#080d1d", "#0c1429", "#121d38", "#1b2b4c", "#33507a", "#7f9cc0"]  # the sea, from its hollows to its foam
COLD = [mix(c, "#101a36", part) for c, part in zip(STONE, (0.9, 0.8, 0.72, 0.62, 0.5))]  # honey stone without the sun
WARM = ["#5a2f26", "#a5602f", "#e09a45", "#ffd27a", "#fff3c8"]
FAR_OUT = 98  # the horizon of that night


def heavy_cloud(img: np.ndarray, rng: np.random.Generator, base: int, tall: int, tones: list[str], count: int) -> None:
    """A lid of cloud over the whole sky. Its heads roll with the wind, toward the land."""
    heads = sorted(((rng.uniform(-30, W + 30), base - rng.random() * tall, rng.uniform(9, 24)) for _ in range(count)), key=lambda h: h[1])
    pixel.paint(img, YY < base - tall * 0.6, tones[1])
    for x, y, r in heads:
        dx, dy = (XX + 0.5 - x) / (r * 2.3), (YY + 0.5 - y) / r
        head = dx * dx + dy * dy <= 1
        light = 0.5 * dx + 0.8 * dy  # what light there is comes from below, from the sea
        for tone, least in zip(tones, (-9.0, -0.25, 0.42, 0.74)):
            pixel.paint(img, head & (light >= least), tone)


def dark_sea(img: np.ndarray, rng: np.random.Generator, top: float, foot: float) -> float:
    """Rows of high waves with sharp crests, each row nearer, larger and blacker than the one behind it. Returns
    where the next row would start, so that something can stand between two of them."""
    if top <= FAR_OUT + 1:
        pixel.paint(img, YY >= FAR_OUT, BLACK[3])
    y, k = top, 0
    while y < foot:
        near = (y - FAR_OUT) / (H - FAR_OUT)
        long, tall = 13 + 92 * near, 1.4 + 15 * near
        shift = rng.uniform(0, long)
        sway = 0.5 + 0.5 * steady.sin(XX[0] / (long * 1.7) + rng.uniform(0, 6))
        swing = 1 - np.abs(steady.sin(np.pi * (XX[0] + shift) / long))
        crest = np.round(y - tall * swing * swing * (0.45 + 0.75 * sway))
        lean = (((XX + shift) / long) % 1) > 0.5  # the side that is turned to the wind has the light
        body = YY >= crest
        fall = YY - crest
        pixel.paint(img, body, mix(BLACK[2], BLACK[1], min(1, near * 1.5)))
        pixel.paint(img, body & lean & (fall < (2 + tall * 0.9) * np.minimum(1, swing * 1.6)), mix(BLACK[3], BLACK[2], near * 0.6))
        pixel.paint(img, body & (fall >= 2 + tall * 0.9), mix(BLACK[1], BLACK[0], min(1, near * 1.2)))
        pixel.paint(img, body & (fall == 0) & (swing > 0.22), BLACK[4])
        foam = body & (swing > 0.72) & (fall < 1 + 2.4 * near) & (noise(rng, XX / 5.0, YY / 2.0 + k * 9) > -0.1)
        pixel.paint(img, foam, mix(BLACK[5], BLACK[4], 0.35 if near > 0.12 else 0.7))
        y += 2.6 + 15 * near
        k += 1
    return y


def lamp(img: np.ndarray, x: int, y: int, r: float = 5, part: float = 0.4) -> None:
    """A lamp far out: a white heart and warm air around it."""
    halo(img, x + 0.5, y + 0.5, r, WARM[2], part)
    pixel.rect(img, x - 1, y, 3, 1, WARM[3])
    pixel.rect(img, x, y - 1, 1, 3, WARM[3])
    pixel.put(img, x, y, WARM[4])


def glitter(img: np.ndarray, rng: np.random.Generator, x: int, y: int, long: int, wide: int, share: float = 0.6) -> None:
    """A lamp on black water: short broken strokes under it."""
    for dy in range(1, long):
        if rng.random() < share * (1 - 0.6 * dy / long):
            n = int(rng.integers(1, wide + 1 + dy // 6))
            pixel.rect(img, x - n // 2 + int(rng.integers(-1, 2)), y + dy, n, 1, WARM[3] if dy < long * 0.3 else WARM[2] if dy < long * 0.66 else WARM[1])


FLEET = ("""
...m....
...m.m..
..sm.m..
..sm.sm.
hhhhhhhh
.hhhhhh.""", """
..m..
.sm..
.sm..
hhhhh
.hhh.""", """
....m...
..m.ms..
..m.ms..
.sm.ms..
hhhhhhhh
.hhhhhh.""")


def fleet(img: np.ndarray, rng: np.random.Generator) -> None:
    """Many ships, each on its own way. Most have lit their lamps. On a few of them the lamps are going out."""
    ships = ((268, 102, 1, 2), (284, 105, 0, 2), (299, 101, 1, 1), (314, 109, 2, 2), (330, 102, 0, 2), (343, 112, 1, 0), (463, 103, 1, 2), (478, 108, 2, 1), (492, 101, 0, 2),
             (507, 106, 1, 2), (520, 114, 0, 0), (536, 102, 2, 2), (553, 107, 0, 2), (569, 101, 1, 1), (582, 112, 2, 2), (600, 104, 0, 2), (616, 108, 1, 0), (630, 102, 2, 2), (274, 116, 1, 1), (556, 120, 1, 2))
    for x, y, kind, lit in ships:
        rows = FLEET[kind].strip("\n").split("\n")
        wide, high = len(rows[0]), len(rows)
        left, top = x - wide // 2, y - high + 2
        pixel.grid(img, left, top, "\n".join(rows), {"m": NIGHT[1], "s": NIGHT[5] if lit else NIGHT[4], "h": BLACK[0]})
        ends = ((left - 1, y - 2), (left + wide, y - 2))
        if lit == 2:
            for lx, ly in ends:
                lamp(img, lx, ly, 4.6, 0.36)
                glitter(img, rng, lx, ly + 3, 6 + (y - 98) // 2, 2)
            pixel.rect(img, left + 2, y, wide - 4, 1, WARM[2])
        elif lit:  # it burns low
            for lx, ly in ends:
                pixel.rect(img, lx, ly - 1, 1, 3, WARM[1])
                pixel.put(img, lx, ly, WARM[2])
        else:  # only an ember is left
            pixel.rect(img, ends[0][0], ends[0][1] - 1, 1, 2, WARM[1])
            pixel.put(img, *ends[1], WARM[0])


def waiting_ship(img: np.ndarray, rng: np.random.Generator, x: int, y: int) -> None:
    """She has turned toward the harbor with every lamp lit. Her sails are furled: she waits for a word."""
    hull_ = [mix(c, "#0e1730", part) for c, part in zip(HULL, (0.75, 0.55, 0.45, 0.35, 0.2))]
    spar = [BLACK[0], mix(HULL[1], BLACK[1], 0.5), mix(HULL[2], BLACK[2], 0.4), mix(HULL[4], BLACK[3], 0.45)]
    cloth = [BLACK[0], "#4a5674", "#7e8296", "#b9ae9c"]
    f = PAPER

    def at(px: float, py: float) -> tuple[float, float]:  # her bow is lifted by a wave
        return x + px, y + py + px * 0.045

    glow = ((XX - x) / 88.0) ** 2 + ((YY - y + 18) / 40.0) ** 2
    wash(img, (glow < 1) & (glow >= 0.62) & ((XX + YY) % 2 == 0), WARM[1], 0.1)
    wash(img, glow < 0.62, WARM[1], 0.1)
    rig = mix(BLACK[4], BLACK[2], 0.3)
    masts = ((-27, 66), (4, 78), (31, 54))
    for (a, high), b in zip(masts, ((-82, -37), (-27, -74), (4, -84))):
        rope(img, [at(a, -14 - high), at(*b)], (rig,))
        for foot in (-9, 9):
            rope(img, [at(a, -10 - high * 0.72), at(a + foot, -16)], (rig,))
    rope(img, [at(31, -66), at(52, -26)], (rig,))
    for a, high in masts:
        solid(img, f.limb_mask([at(a, -12), at(a, -14 - high)], [4, 2]), spar)
        for part, half in ((0.42, 19), (0.68, 15), (0.88, 10)):
            if a == 31 and part > 0.8:
                continue
            yard = -14 - high * part
            roll = f.limb_mask([at(a - half + 2, yard + 2), at(a, yard + 3.5), at(a + half - 2, yard + 2)], [2.6, 4.2, 2.6])
            solid(img, roll, cloth)
            for k in range(-half + 5, half - 2, 6):
                pixel.rect(img, round(at(a + k, 0)[0]), round(at(a + k, yard)[1]) + 1, 1, 4, cloth[1])
            solid(img, f.limb_mask([at(a - half, yard), at(a + half, yard)], [2, 2]), spar)
    solid(img, f.limb_mask([at(-50, -20), at(-82, -37)], [4.4, 2]), spar)
    side = pixel.poly(W, H, [at(-62, -28), at(-48, -20), at(-22, -15), at(24, -16), (at(26, -25)), at(56, -29), at(53, -8), at(46, 6), at(-40, 6), at(-51, -8)])
    solid(img, side, hull_, 2)
    pixel.paint(img, side & (np.abs(YY - y - (XX - x) * 0.045 + 12) < 1), mix(BLUE[2], "#0e1730", 0.25))
    pixel.paint(img, side & (np.abs(YY - y - (XX - x) * 0.045 + 10) < 0.6), mix(BRASS[2], "#0e1730", 0.3))
    for px in range(-38, 46, 9):  # her cabins are awake
        wx, wy = (round(v) for v in at(px, -6))
        pixel.rect(img, wx - 1, wy - 1, 5, 5, hull_[0])
        pixel.rect(img, wx, wy, 3, 3, WARM[3])
        pixel.rect(img, wx, wy, 1, 1, WARM[4])
    for px, py in ((38, -22), (45, -23)):
        wx, wy = (round(v) for v in at(px, py))
        pixel.rect(img, wx - 1, wy - 1, 5, 5, hull_[0])
        pixel.rect(img, wx, wy, 3, 3, WARM[3])
    flag = pixel.poly(W, H, [at(4, -95), at(22, -92), at(15, -89), at(20, -85), at(4, -88)])
    pixel.paint(img, pixel.grow(flag), BLACK[0])
    pixel.paint(img, flag, BLUE[3])
    lights = [(-82, -39, 7), (-62, -31, 8), (-27, -82, 7), (4, -94, 7), (31, -70, 7), (55, -34, 10)] + [(px, -21, 5.5) for px in (-44, -34, -18, -8, 12, 22)] + [(-46, -43, 5), (-9, -46, 5), (23, -48, 5)]
    for px, py, r in lights:
        lx, ly = (round(v) for v in at(px, py))
        lamp(img, lx, ly, r, 0.42)
    # Foam at her side, and all her lamps again in the water.
    for px in range(-46, 52, 3):
        pixel.rect(img, x + px, round(at(px, 5)[1]) - int(rng.integers(0, 2)), int(rng.integers(2, 5)), 1, BLACK[5] if rng.random() < 0.6 else BLACK[4])
    for px in range(-60, 58, 7):
        glitter(img, rng, x + px, round(at(px, 7)[1]), int(rng.integers(20, 42)), 4, 0.7)


def night_block(img: np.ndarray, x: int, y: int, w: int, h: int, ramp: list[str], seed: int = 0) -> None:
    """A wall of dressed stone at night, lit a little along its right side, where the sea is."""
    area = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h)
    row = (YY - y) // 9
    pixel.paint(img, area, ramp[2])
    pixel.paint(img, area & ((row * 5 + (XX + row * 11) // 21 * 3 + seed) % 7 == 0), mix(ramp[2], ramp[1], 0.4))
    pixel.paint(img, area & ((row * 3 + (XX + row * 11) // 21 * 5 + seed) % 11 == 0), mix(ramp[2], ramp[3], 0.35))
    pixel.paint(img, area & (((YY - y) % 9 == 8) | ((XX + row * 11) % 21 == 0)), mix(ramp[1], ramp[2], 0.3))
    pixel.paint(img, area & (XX >= x + w - 3), ramp[3])
    pixel.paint(img, area & (XX < x + 4), ramp[1])


def the_king(img: np.ndarray, x: int, foot: int) -> None:
    """Seen from behind: a crown, a long blue cloak with the crowned anchor on its back, and one hand on the
    frame of the window."""
    pixel.grid(img, x - 9, foot - 32, """
......y..Y..y.......
......yy.Y.yy.......
......yyYyYyy.......
......YyYyYyY.......
......hhhhhhh.......
......hHhhhhh.......
......hHhhhhd.......
......hHhhhhd.......
......hhhhhdd.......
.....wwhhhddww......
....wwwwhhwwwww.....
...bwwkwwwwkwwwb....
..bbBwwwkwwwwwbbb...
..bBBbbwwwwwbbbbbb..
.bbBBbbbbbbbbbdbbbb.
.bbBbbbbYbbbbbdbbbbs
.bbBbbbYbYbbbbddbbss
.bBBbbbbYbbbbbdd.ss.
.bBbbbbbYbbbbbdd.s..
.bBbbbYbYbYbbbdd....
.bBbbbbYYYbbbbdd....
.bBbbbbbYbbbbbdd....
.bBbbbbbbbbbbbbd....
.bBbbbbbbbbbbbbd....
.bBbbbdbbbbbdbbdd...
bbBbbbdbbbbbdbbbd...
bBBbbbdbbbbbdbbbd...
bBbbbdbbbbbbdbbbd...
bBbbbdbbbbbbdbbbdd..
bBbbbdbbbbbbdbbbbd..
yYyYyYyYyYyYyYyYyYy.
""", {"y": BRASS[2], "Y": BRASS[4], "h": "#5a4038", "H": "#86624a", "w": "#efe3cc", "k": "#4a3a40", "b": BLUE[2], "B": BLUE[3], "d": BLUE[1], "s": "#e2a884"})


def royal_window(img: np.ndarray, x: int, foot: int) -> np.ndarray:
    """The only light in the whole palace: a high window that stands open to the sea. Returns what is lit."""
    def arch(cx: float, half: float, top: float, low: float) -> np.ndarray:
        return (np.abs(XX + 0.5 - cx) < half) & (YY >= top + half) & (YY < low) | (steady.hypot(XX + 0.5 - cx, YY + 0.5 - top - half) < half) & (YY < top + half + 1)

    top = foot - 58
    for grow, tone in ((6, COLD[0]), (5, mix(COLD[4], WARM[1], 0.2)), (2, COLD[1])):
        pixel.paint(img, arch(x, 23 + grow, top - grow, foot), tone)
    room = arch(x, 23, top, foot)
    pixel.paint(img, room, WARM[2])
    pixel.paint(img, room & ((YY - foot) % 9 == 0), mix(WARM[2], WARM[1], 0.5))
    pixel.paint(img, room & (steady.hypot(XX + 0.5 - x + 11, YY + 0.5 - foot + 34) < 17), mix(WARM[3], WARM[2], 0.4))
    pixel.paint(img, room & (steady.hypot(XX + 0.5 - x + 11, YY + 0.5 - foot + 34) < 10), WARM[3])
    pixel.paint(img, room & (XX > x + 17), WARM[1])
    # Beyond him the open casement and the rain.
    outer = arch(x + 4, 13, foot - 46, foot - 4)
    pixel.paint(img, pixel.grow(pixel.grow(outer)) & room, WARM[0])
    pixel.paint(img, outer & room, NIGHT[4])
    pixel.paint(img, outer & room & (YY < foot - 30), NIGHT[3])
    pixel.paint(img, outer & room & (YY >= foot - 17), BLACK[2])
    pixel.paint(img, outer & room & (YY == foot - 17), BLACK[4])
    pixel.paint(img, outer & room & ((XX * 2 + YY) % 13 == 0), NIGHT[5])
    pixel.paint(img, room & (YY >= foot - 5), mix(WARM[1], WARM[0], 0.4))
    pixel.paint(img, room & (YY == foot - 5), WARM[3])
    # A lamp on a chain at his left hand.
    pixel.rect(img, x - 12, top + 8, 1, 14, WARM[0])
    pixel.grid(img, x - 15, top + 21, "..kkk..\n.kyyyk.\nkywwwyk\nkywwwyk\nkyywyyk\n.kyyyk.\n..kkk..", {"k": WARM[0], "y": WARM[3], "w": "#fffbe8"})
    the_king(img, x + 1, foot - 3)
    pixel.rect(img, x - 30, foot, 60, 6, COLD[0])
    pixel.rect(img, x - 29, foot, 58, 4, mix(COLD[4], WARM[2], 0.4))
    pixel.rect(img, x - 29, foot, 58, 1, WARM[2])
    pixel.rect(img, x - 29, foot + 4, 58, 1, COLD[1])
    return pixel.grow(pixel.grow(room))


def open_water_night() -> np.ndarray:
    rng = np.random.default_rng(1212)
    img = pixel.new(W, H)
    bands(img, NIGHT, [0, 34, 56, 72, 83, 92], 0, FAR_OUT)
    heavy_cloud(img, rng, 74, 34, [NIGHT[1], mix(NIGHT[1], NIGHT[2], 0.6), NIGHT[2], mix(NIGHT[2], NIGHT[3], 0.8)], 46)
    heavy_cloud(img, rng, 42, 44, [NIGHT[0], mix(NIGHT[0], NIGHT[1], 0.6), NIGHT[1], NIGHT[2]], 60)
    near = dark_sea(img, rng, FAR_OUT + 1, 206)
    fleet(img, rng)
    waiting_ship(img, rng, 412, 158)
    # The palace over the harbor: every window is dark, except for one.
    dim = [mix(c, NIGHT[1], 0.45) for c in COLD]
    for x, top, w in ((18, 52, 26), (60, 30, 20), (92, 58, 34)):
        night_block(img, x, top, w, 130 - top, dim, x)
        roof = pixel.poly(W, H, [(x - 4, top), (x + w + 4, top), (x + w // 2 + 4, top - 17), (x + w // 2 - 4, top - 17)])
        solid(img, roof, [NIGHT[0]] + [mix(c, NIGHT[1], 0.66) for c in RAMP["palace_roof"][1:4]], 2)
        for wy in range(top + 9, 100, 15):
            for wx in range(x + 6, x + w - 6, 9):
                pixel.rect(img, wx, wy, 3, 6, NIGHT[0])
    night_block(img, 0, 96, 160, 60, dim, 3)
    for x in range(2, 156, 14):
        pixel.rect(img, x - 1, 88, 10, 9, dim[0])
        pixel.rect(img, x, 89, 8, 8, dim[2])
        pixel.rect(img, x, 89, 8, 1, dim[3])
    # The tower at the harbor.
    pixel.rect(img, 158, 0, 96, H, NIGHT[0])
    night_block(img, 160, 0, 92, H, COLD, 1)
    for y, grow in ((2, 6), (108, 4)):
        pixel.rect(img, 160 - grow, y - 1, 92 + grow * 2, 8, COLD[0])
        pixel.rect(img, 160 - grow + 1, y, 90 + grow * 2, 6, COLD[3])
        pixel.rect(img, 160 - grow + 1, y, 90 + grow * 2, 1, COLD[4])
        pixel.rect(img, 160 - grow + 1, y + 5, 90 + grow * 2, 1, COLD[1])
    lit = royal_window(img, 206, 88)
    # Its light on the wet stone.
    away = steady.hypot(XX + 0.5 - 206, (YY + 0.5 - 62) * 0.9)
    stone = ~lit & (XX >= 160) & (XX < 252) & (YY < 154)
    wash(img, stone & (away < 60) & (away >= 50) & ((XX + YY) % 2 == 0), WARM[1], 0.12)
    wash(img, stone & (away < 50), WARM[1], 0.12)
    wash(img, stone & (away < 42) & (away >= 36) & ((XX + YY) % 2 == 0), WARM[2], 0.12)
    wash(img, stone & (away < 36), WARM[2], 0.12)
    # The harbor wall, with a walk on it and black water before it.
    pixel.rect(img, 0, 154, 306, 86, NIGHT[0])
    night_block(img, 0, 162, 300, 78, COLD, 5)
    pixel.rect(img, 0, 154, 304, 8, COLD[0])
    pixel.rect(img, 0, 155, 303, 6, COLD[3])
    pixel.rect(img, 0, 155, 303, 1, COLD[4])
    pixel.rect(img, 0, 160, 303, 1, COLD[1])
    for x in range(4, 300, 6):
        if rng.random() < 0.5:
            pixel.rect(img, x, 157 + int(rng.integers(0, 3)), int(rng.integers(3, 12)), 1, mix(COLD[4], NIGHT[5], 0.5))
    for x in (28, 104, 276):  # bollards
        pixel.rect(img, x - 4, 143, 9, 12, COLD[0])
        pixel.rect(img, x - 3, 144, 7, 11, COLD[2])
        pixel.rect(img, x - 3, 144, 7, 2, COLD[4])
        pixel.rect(img, x + 2, 146, 2, 9, COLD[3])
    dark_sea(img, rng, near, H + 20)
    # Rain, blown toward the land. It does not reach the window.
    drops = np.zeros((H, W), bool)
    for _ in range(330):
        x, y, n = int(rng.integers(0, W + 40)), int(rng.integers(-10, H)), int(rng.integers(7, 17))
        for i in range(n):
            if 0 <= y + i < H and 0 <= x - i // 2 < W:
                drops[y + i, x - i // 2] = True
    wash(img, drops & ~lit, "#8fa8cc", 0.24)
    return img


SCENES = {"crownhaven_in_sight": crownhaven_in_sight, "open_water_night": open_water_night}


def main() -> None:
    for name in sys.argv[1:] or SCENES:
        img = fit(SCENES[name]())
        pixel.save(img, "story/" + name + ".png")
        print(name + ":", len(np.unique(img[..., :3].reshape(-1, 3), axis=0)), "colors")


if __name__ == "__main__":
    main()
