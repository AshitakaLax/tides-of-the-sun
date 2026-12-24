"""assets/story/ship_deck.png: the deck of the *Windrunner* from the side, under sail, for voyages and camp.

640x240. People stand on it with their feet at y = 176, at x = 214, 238, 282, 316 and 372, and one at
the wheel at x = 436 who faces left, toward the bow. Nothing here is in front of them. What stands on
the deck comes from `windrunner_things.py`, so it is the same ship as on the map.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import scenery
import steady
from houses import RAMP, blend
from rooms import BRASS, CANVAS, WOOD, Room
from windrunner_things import DECK, HULL, SAIL, barrel, boat, coil, engine, helm, laundry, mast, paddle_box, rail_lantern, ship_bell, stern_lantern, windlass

W, H = 640, 240
FEET, HORIZON, WATER = 176, 130, 222
BOW, STERN = 74, 560
SKY = ["#5d9fd6", "#79b4e0", "#9cc9e6", "#c2dde6", "#e6e6d2", "#fbe3b8"]
SKY_AT = [0, 28, 54, 80, 102, 118]
CLOUD = ["#8fb0cf", "#b5cadb", "#dbe2e2", "#f6efe0", "#fffaf0"]
SEA, TEAL = RAMP["deep"], RAMP["paint_teal"]


def sky_and_sea(img: np.ndarray) -> None:
    scenery.bands(img, SKY, SKY_AT, 0, HORIZON)
    rng = np.random.default_rng(31)
    for cx, base, wide, high in ((92, 116, 150, 40), (596, 112, 130, 46), (448, 124, 64, 24), (330, 125, 84, 32), (196, 60, 70, 18), (354, 46, 38, 18)):
        scenery.cumulus(img, rng, cx, base, wide, high, CLOUD)
    scenery.bands(img, ["#79c3d4", SEA[3], SEA[2], blend(SEA[2], SEA[1], 0.6), SEA[1]], [0, 3, 12, 40, 76], HORIZON, H)
    yy, xx = np.mgrid[0:H, 0:W]
    # The light lies on the water in short strokes that grow toward us.
    for _ in range(420):
        y = int(HORIZON + 2 + rng.random() ** 1.6 * (H - HORIZON - 4))
        x, n = int(rng.integers(0, W)), 2 + int((y - HORIZON) / 9) + int(rng.integers(0, 3))
        near = y > 200
        pixel.rect(img, x, y, n, 1, blend(SEA[2], SEA[4], 0.35 if near else 0.6))
        if n > 6:
            pixel.rect(img, x + 2, y + 1, n - 2, 1, blend(SEA[2], SEA[0], 0.5))


def sheer(x: np.ndarray) -> np.ndarray:
    """How far her lines rise toward the bow and the stern."""
    return np.round(20 * np.clip((168 - x) / 94, 0, 1) ** 2 + 9 * np.clip((x - 486) / 74, 0, 1) ** 2)


def hull(f: Room, img: np.ndarray) -> None:
    """The far rail, the boards, the near edge of the deck, and her side down to the water."""
    h, x, y = HULL, f.xx, f.yy + sheer(np.arange(W))
    on = (x >= BOW) & (x < STERN)
    # The far rail.
    for low, high, tone in ((152, 153, h[0]), (153, 154, h[4]), (154, 156, h[3]), (156, 157, h[0]), (157, 168, blend(h[3], h[2], 0.45)), (161, 162, h[1]), (162, 163, h[3])):
        pixel.paint(img, on & (y >= low) & (y < high), tone)
    post = on & (y >= 157) & (y < 168) & (x % 32 > 12) & (x % 32 < 17)
    pixel.paint(img, post, h[2])
    pixel.paint(img, post & (x % 32 == 13), h[4])
    pixel.paint(img, on & (y == 167), h[0])
    # The boards, wider toward us.
    pixel.paint(img, on & (y >= 168) & (y < 185), DECK[2])
    pixel.paint(img, on & (y >= 168) & (y < 170), blend(DECK[2], DECK[1], 0.75))
    for seam in (172, 177, 183):
        pixel.paint(img, on & (y == seam), blend(DECK[2], DECK[1], 0.75))
    pixel.paint(img, on & (y > 172) & (y < 177) & ((x * 3 + 11) % 71 < 14), DECK[3])
    pixel.paint(img, on & (y > 177) & (y < 183) & ((x * 5 + 40) % 173 < 18), blend(DECK[2], DECK[3], 0.6))
    for joint in range(96, STERN, 58):
        pixel.paint(img, on & (y > 172) & (y < 177) & (x == joint), DECK[1])
        pixel.paint(img, on & (y > 177) & (y < 183) & (x == joint + 27), DECK[1])
    # Her side. The bow cuts forward as it rises; the stern leans back.
    stem = BOW - 6 + np.clip((f.yy - 160) * 0.62, 0, None) + np.clip(f.yy - 204, 0, None) * 0.5
    back = STERN + 2 - np.clip((f.yy - 172) * 0.34, 0, None)
    side = (x >= stem) & (x < back) & (y >= 185) & (f.yy < WATER)
    d = y - 185
    pixel.paint(img, side, h[2])
    for low, high, tone in ((0, 1, h[4]), (1, 3, h[3]), (3, 4, h[0]), (4, 6, h[1]), (6, 7, TEAL[3]), (7, 13, TEAL[2]), (13, 14, BRASS[3]), (14, 15, h[1]), (15, 22, h[3]), (22, 23, h[1]), (23, 24, h[3]), (29, 30, h[1])):
        pixel.paint(img, side & (d >= low) & (d < high), tone)
    pixel.paint(img, side & (d >= 7) & (d < 13) & ((x * 7 + d * 13) % 89 < 5), blend(TEAL[2], h[3], 0.5))
    pixel.paint(img, side & (f.yy >= WATER - 7), h[1])
    pixel.paint(img, side & (f.yy >= WATER - 3), h[0])
    pixel.paint(img, side & (x < stem + 2), h[4])
    pixel.paint(img, side & (x >= back - 1), h[0])
    for cx in (152, 200, 248, 296, 408, 456, 504):
        cy = 185 + 26 - sheer(np.array([cx]))[0]
        ring, glass = f.oval(cx, cy, 5, 5), f.oval(cx, cy, 3.4, 3.4)
        pixel.paint(img, ring, BRASS[1])
        pixel.paint(img, ring & (f.xx + f.yy < cx + cy - 1), BRASS[3])
        pixel.paint(img, glass, "#e9d6a2")
        pixel.paint(img, glass & (f.xx + f.yy < cx + cy - 1), "#fff2c8")


def foam(f: Room, img: np.ndarray) -> None:
    x, y = f.xx, f.yy
    wave = np.round(1.6 * steady.sin(x / 9) + 1.2 * steady.sin(x / 5 + 1))
    bow = 11 * steady.exp(-((x - 118) / 20) ** 2)
    on = (x > 96) & (x < 556)
    pixel.paint(img, on & (y >= WATER - 1 - bow) & (y < WATER + 4 + wave), "#e2faec")
    pixel.paint(img, on & (y >= WATER + 4 + wave) & (y < WATER + 6 + wave) & (x % 11 < 7), "#8accd6")
    pixel.paint(img, on & (y >= WATER + 1) & (y < WATER + 3) & ((x * 3 + y * 7) % 23 < 7), "#b9e6e0")
    pixel.paint(img, (x > 90) & (np.abs(y - WATER - 11 - wave) < 1) & (x % 27 < 15), "#8accd6")
    for px, py in ((92, 214), (86, 209), (97, 205), (104, 203), (82, 217), (88, 221), (110, 206)):
        pixel.rect(img, px, py, 2, 2, "#e2faec")
    # The wake behind her.
    wake = (x >= 552) & (np.abs(y - WATER - 2 - (x - 552) * 0.05 - wave) < 2.6 - (x - 552) * 0.018)
    pixel.paint(img, wake, "#e2faec")
    pixel.paint(img, (x >= 556) & (np.abs(y - WATER - 9 - (x - 552) * 0.07) < 1) & (x % 19 < 11), "#8accd6")


def sail(f: Room, points: list[tuple[float, float]], lean: float, seams: int, patches: tuple = (), belly: float = 0.5) -> np.ndarray:
    """Cloth with wind in it: lit where it turns to the sun, a soft shade along the foot and the leech."""
    c, mask = SAIL, f.shape(points)
    img = pixel.new(W, H)
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    across = (f.xx - min(xs)) / (max(xs) - min(xs)) + lean * (f.yy - min(ys)) / (max(ys) - min(ys))
    down = (f.yy - min(ys)) / (max(ys) - min(ys))
    pixel.paint(img, mask, c[2])
    pixel.paint(img, mask & (np.abs(across - belly) < 0.16 - down * 0.05), c[3])
    pixel.paint(img, mask & (across > 0.84 + lean * down * 0.4), blend(c[2], c[1], 0.45))
    pixel.paint(img, mask & (f.xx % seams == 0), blend(c[2], c[1], 0.55))
    foot = mask & ~pixel.shift(mask, 0, -4)
    pixel.paint(img, foot, blend(c[2], c[1], 0.7))
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -1), c[1])
    for x, y, w, h, color in patches:
        box = f.box(x, y, w, h)
        pixel.paint(img, box & mask, color)
        pixel.paint(img, box & mask & ~f.box(x + 1, y + 1, w - 2, h - 2) & ((f.xx + f.yy) % 3 == 0), c[3])
    return f.layer(img)


def curve(a: tuple[float, float], b: tuple[float, float], push: tuple[float, float], n: int = 8) -> list[tuple[float, float]]:
    """Points from a to b along a bow."""
    return [(a[0] + (b[0] - a[0]) * t + push[0] * steady.sin(t * math.pi), a[1] + (b[1] - a[1]) * t + push[1] * steady.sin(t * math.pi)) for t in (i / n for i in range(n + 1))]


def rigging(f: Room, img: np.ndarray) -> None:
    fore, main = 260, 395
    rope = lambda a, b, tone=CANVAS[1]: pixel.paint(img, f.stroke(a, b), tone)
    # Behind the sails: stays, and the shrouds of the far side with their rungs.
    for a, b in (((fore, -4), (40, 140)), ((main, -4), (fore, 60)), ((fore, 20), (main, 30)), ((548, 90), (556, 160))):
        rope(a, b, WOOD[2])
    for foot in (fore, main):
        for k in range(4):
            rope((foot - 26 + k * 7, 154), (foot - 5 + k * 1.5, 0), WOOD[2])
        for y in range(84, 154, 9):
            t = (154 - y) / 154
            rope((foot - 26 + 21 * t, y), (foot - 5 + 4.5 * t, y), WOOD[2])
    pixel.over(img, f.end([f.limb([(104, 160), (36, 140)], [7, 3.6], "wood"), f.paint((84, 150, 3, 9, RAMP["iron"][2]))]))
    pixel.over(img, mast(False, 11), fore - 24, -7)
    pixel.over(img, mast(True, 11), main - 24, -7)
    # Two jibs.
    for tip, head, clew, shade in (((56, 137), (212, 22), (176, 122), 0.35), ((92, 142), (244, 22), (222, 124), 0.5)):
        pixel.over(img, f.end([sail(f, curve(tip, head, (5, 4)) + curve(head, clew, (-7, 0)) + curve(clew, tip, (0, -9)), 0.2, 19, (), shade)]))
        rope(clew, (clew[0] + 22, 154))
    # Two square sails on the fore mast, blown toward the bow.
    yard = lambda x0, x1, y: f.end([f.limb([(x0, y + 1), ((x0 + x1) / 2, y), (x1, y + 1)], [2.6, 4.4, 2.6], "wood")])
    top = curve((222, 34), (302, 34), (0, 0), 1) + curve((302, -8), (228, -8), (0, 0), 1)
    low = curve((226, 44), (300, 44), (0, 0), 1) + curve((300, 44), (312, 112), (-5, 0)) + curve((312, 112), (212, 112), (0, -11)) + curve((212, 112), (226, 44), (-13, 0))
    pixel.over(img, f.end([sail(f, curve((228, -8), (302, -8), (0, 0), 1) + curve((302, -8), (308, 34), (-4, 0)) + curve((308, 34), (216, 34), (0, -7)) + curve((216, 34), (228, -8), (-8, 0)), -0.05, 15, (), 0.3)]))
    pixel.over(img, f.end([sail(f, low, -0.05, 15, ((276, 62, 13, 12, RAMP["cyan"][2]),), 0.3)]))
    pixel.over(img, yard(216, 306, 40))
    for x0, x1 in ((212, 200), (312, 326)):
        rope((x0, 112), (x1, 154))
    # The big sail behind the main mast, on its boom over the wheel.
    big = [(403, -8), (520, -8)] + curve((520, -8), (548, 90), (6, 0)) + curve((548, 90), (403, 88), (0, 5))
    pixel.over(img, f.end([sail(f, big, 0.1, 24, ((424, 48, 17, 15, TEAL[3]), (498, 26, 14, 14, RAMP["coral_gold"][2]), (468, 66, 12, 11, RAMP["room_coral"][3])), 0.42)]))
    boom = f.end([f.limb([(398, 95), (554, 97)], [5, 4], "wood"), f.paint((396, 92, 6, 7, RAMP["iron"][2]), (396, 92, 6, 1, RAMP["iron"][3])), *[f.paint((x, 90, 2, 6, CANVAS[2])) for x in range(414, 548, 18)]])
    pixel.over(img, boom)
    rope((520, 98), (508, 154))
    rope((523, 98), (512, 154))


GULL = "x.....x\n.xx.xx.\n...x..."


def draw() -> np.ndarray:
    f = Room(40, 15)
    img = pixel.new(W, H)
    sky_and_sea(img)
    for x, y in ((150, 84), (164, 92), (586, 70), (342, 76)):
        pixel.grid(img, x, y, GULL, {"x": "#fffaf0"})
    hull(f, img)
    rigging(f, img)
    # On deck, along the far rail, from the bow to the stern.
    pixel.over(img, windlass(), 92, 125)
    pixel.over(img, boat(), 128, 138)
    pixel.over(img, barrel(), 292, 139)
    pixel.over(img, engine(True, 1), 314, 107)
    pixel.over(img, laundry(1), 448, 122)
    pixel.over(img, ship_bell(), 514, 135)
    pixel.over(img, coil(True), 342 + 140, 156)
    pixel.over(img, stern_lantern(), 530, 112)
    pixel.over(img, rail_lantern(), 196, 126)
    pixel.over(img, helm(), 404, 147)
    foam(f, img)
    pixel.over(img, paddle_box(True, True, 1), 314, 175)
    return img


def fit(img: np.ndarray, most: int = 250) -> np.ndarray:
    """At most 256 colors in a picture: of the two most alike, the rarer one gives way."""
    colors, counts = np.unique(img[..., :3].reshape(-1, 3), axis=0, return_counts=True)
    points, counts = colors.astype(float), counts.astype(float)
    while len(points) > most:
        apart = ((points[:, None] - points[None]) ** 2).sum(axis=2)
        apart[np.tril_indices(len(points))] = np.inf
        a, b = np.unravel_index(int(apart.argmin()), apart.shape)
        rare, common = (a, b) if counts[a] < counts[b] else (b, a)
        img[(img[..., :3] == points[rare]).all(axis=2), :3] = points[common]
        counts[common] += counts[rare]
        points, counts = np.delete(points, rare, axis=0), np.delete(counts, rare)
    return img


if __name__ == "__main__":
    pixel.save(fit(draw()), "story/ship_deck.png")
    print("ship deck, feet at y =", FEET)
