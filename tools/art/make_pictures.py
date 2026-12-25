"""Draws the story pictures, 640x240. The middle 320 pixels must make sense alone.

`port_brass_in_sight`: the end of the first voyage. The fog opens and there is the town: terraces of
coral, cream and mint houses, a white bell tower, cranes with brass gears and tall ships.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from scenery import H, W, bands, bushes, cumulus, ridge, under

RAMP, mix = palette.RAMPS, palette.mix
YY, XX = np.mgrid[0:H, 0:W]
SEA_Y = 150
SKY = ["#5d9fd6", "#79b4e0", "#9cc9e6", "#c2dde6", "#e6e6d2", "#fbe3b8"]
SKY_AT = [0, 26, 50, 74, 96, 116]
HAZE = "#d6dfdc"
LINE = "#4c3345"
CORAL = ["#a34f48", "#cd7560", "#e9967a", "#f8bb9c"]
CREAM = ["#a58f82", "#d8c09c", "#f5e3c0", "#fff6de"]
MINT = ["#3f7f70", "#5ca589", "#7cc4a4", "#aee3c6"]
BRASS = RAMP["brass"]
FOG = ["#aebccb", "#c6d2da", "#dde5e6", "#f1f4ee", "#fffdf6"]


def house(img: np.ndarray, x: int, foot: int, w: int, h: int, wall: list[str], rng: np.random.Generator, far: float) -> None:
    """A narrow town house: lit from the left, tiled roof, shutters, and an awning on some."""
    tint = lambda c: mix(c, HAZE, far)
    wall, roof = [tint(c) for c in wall], [tint(c) for c in RAMP["roof"]]
    top, line = foot - h, tint(LINE)
    pixel.rect(img, x - 1, top, w + 2, h, line)
    pixel.rect(img, x, top, w, h, wall[2])
    pixel.rect(img, x, top, 2, h, wall[3])
    pixel.rect(img, x + w - max(2, w // 5), top, max(2, w // 5), h, wall[1])
    peak = 3 + w // 4
    for row in range(peak):  # a hipped roof, with rows of tiles
        inset = (peak - 1 - row) * 2 // 3
        y = top - peak + row
        pixel.rect(img, x - 2 + inset, y, w + 4 - inset * 2, 1, roof[2] if row % 2 else roof[1])
        pixel.rect(img, x - 1 + inset, y, max(1, (w - inset * 2) // 3), 1, roof[3] if row % 2 else roof[2])
        pixel.put(img, x - 3 + inset, y, line)
        pixel.put(img, x + w + 2 - inset, y, line)
    pixel.rect(img, x - 1 + (peak - 1) * 2 // 3, top - peak - 1, max(1, w + 2 - (peak - 1) * 2 // 3 * 2), 1, line)
    pixel.rect(img, x - 1, top, w + 2, 1, line)
    shutter = tint(MINT[1] if wall[2] != tint(MINT[2]) else CORAL[1])
    for wy in range(top + 3, foot - 6, 7):
        for wx in range(x + 2, x + w - 4, 5):
            lit = rng.random() < 0.22
            pixel.rect(img, wx, wy, 2, 3, tint(RAMP["amber"][3]) if lit else tint("#3c4a72"))
            pixel.rect(img, wx + 2, wy, 1, 3, shutter)
    if far < 0.12 and w >= 13:
        stripe = [RAMP["red"][2], "#fffaf0"] if rng.random() < 0.5 else [MINT[1], "#fffaf0"]
        for i in range(w + 2):
            pixel.rect(img, x - 1 + i, foot - 6, 1, 2 + (i % 4 < 2), stripe[i // 2 % 2])
        pixel.rect(img, x + 2, foot - 3, w - 4, 3, tint("#3a2a44"))


def terraces(img: np.ndarray, rng: np.random.Generator) -> None:
    """Rows of houses climb the hill, from the farthest to the harbor front."""
    walls = [CORAL, CREAM, MINT, CREAM, CORAL]
    for level, (foot, half, far) in enumerate(((94, 92, 0.42), (108, 132, 0.30), (122, 168, 0.19), (137, 206, 0.08))):
        x, last = 320 - half + int(rng.integers(0, 6)), -1
        while x < 320 + half:
            w, h = int(rng.integers(9 + level, 14 + level * 2)), int(rng.integers(11, 17 + level * 2))
            pick = int(rng.integers(0, 5))
            pick = (pick + 1) % 5 if pick == last else pick
            last = pick
            if not (level < 3 and 306 < x + w // 2 < 336):
                house(img, x, foot, w, h, walls[pick], rng, far)
            x += w + int(rng.integers(2, 6))
        # The street of this terrace, with a low wall under it.
        cobble = mix("#8e8578", HAZE, far)
        pixel.rect(img, 320 - half - 6, foot, half * 2 + 14, 1, mix("#d9cdb4", HAZE, far))
        pixel.rect(img, 320 - half - 6, foot + 1, half * 2 + 14, 3, cobble)
        for bx in range(320 - half - 6, 320 + half + 8, 5):
            pixel.rect(img, bx, foot + 1 + (bx // 5) % 2, 1, 2, mix("#6b6470", HAZE, far))


def bell_tower(img: np.ndarray) -> None:
    x, w, top, foot = 311, 19, 34, 122
    white = ["#8f8ba0", "#c9c6cc", "#f3efe6", "#fffdf6"]
    pixel.rect(img, x - 1, top, w + 2, foot - top, LINE)
    pixel.rect(img, x, top, w, foot - top, white[2])
    pixel.rect(img, x, top, 3, foot - top, white[3])
    pixel.rect(img, x + w - 5, top, 5, foot - top, white[1])
    for y in (top + 26, top + 48, top + 68):
        pixel.rect(img, x - 2, y, w + 4, 2, white[1])
        pixel.rect(img, x - 2, y + 2, w + 4, 1, white[0])
    pixel.rect(img, x + 5, top + 5, 9, 17, "#3a4668")  # the open belfry with its brass bell
    pixel.paint(img, pixel.disc(W, H, x + 9.5, top + 6, 4.5), "#3a4668")
    pixel.grid(img, x + 6, top + 9, "..yy...\n.yYyo..\n.yYyo..\nyYYyoo.\nooooooo\n...o...", {"y": BRASS[3], "Y": BRASS[4], "o": BRASS[1]})
    face = pixel.disc(W, H, x + 9.5, top + 38, 7)
    pixel.paint(img, face, BRASS[1])
    pixel.paint(img, pixel.disc(W, H, x + 9.5, top + 38, 5.5), "#fff6de")
    pixel.rect(img, x + 9, top + 34, 1, 5, LINE)
    pixel.rect(img, x + 9, top + 38, 4, 1, LINE)
    dome = pixel.disc(W, H, x + 9.5, top + 1, 11) & (YY < top)
    pixel.paint(img, pixel.grow(dome), LINE)
    pixel.paint(img, dome, BRASS[2])
    pixel.paint(img, pixel.disc(W, H, x + 7, top - 2, 7.5) & dome, BRASS[3])
    pixel.paint(img, pixel.disc(W, H, x + 5.5, top - 5, 2.6) & dome, BRASS[4])
    pixel.paint(img, dome & (XX > x + 15), BRASS[1])
    pixel.rect(img, x + 9, top - 21, 1, 11, LINE)
    pixel.grid(img, x + 10, top - 21, "rrrr.\nrRRrr\nrrrr.", {"r": RAMP["red"][2], "R": RAMP["red"][3]})
    for y in (top + 56, top + 76):
        pixel.rect(img, x + 8, y, 3, 6, "#4a5680")


def gear(img: np.ndarray, cx: float, cy: float, r: float) -> None:
    angle = steady.arctan2(YY + 0.5 - cy, XX + 0.5 - cx)
    dist = steady.hypot(YY + 0.5 - cy, XX + 0.5 - cx)
    body = dist <= r + 1.6 * (steady.cos(angle * 8) > 0.1)
    pixel.paint(img, pixel.grow(body), LINE)
    pixel.paint(img, body, BRASS[2])
    pixel.paint(img, body & (XX + YY < cx + cy - r * 0.35), BRASS[3])
    pixel.paint(img, body & (XX + YY > cx + cy + r * 0.8), BRASS[1])
    pixel.paint(img, dist <= r * 0.42, LINE)
    pixel.paint(img, dist <= r * 0.22, BRASS[4])


def beam(img: np.ndarray, a: tuple[int, int], b: tuple[int, int], thick: int = 3) -> None:
    """A wooden beam with a dark edge and a lit upper side."""
    wood = RAMP["wood"]
    n = max(abs(b[0] - a[0]), abs(b[1] - a[1])) + 1
    spots = [(round(a[0] + (b[0] - a[0]) * i / max(n - 1, 1)), round(a[1] + (b[1] - a[1]) * i / max(n - 1, 1))) for i in range(n)]
    for x, y in spots:
        pixel.rect(img, x - 1, y - 1, thick + 2, thick + 2, LINE)
    for x, y in spots:
        pixel.rect(img, x, y, thick, thick, wood[1])
    for x, y in spots:
        pixel.rect(img, x, y, max(1, thick - 1), 1, wood[3])
        pixel.rect(img, x, y + 1, 1, thick - 1, wood[2])


def crane(img: np.ndarray, x: int, foot: int, side: int, load: str) -> None:
    """A wooden harbor crane that turns on a brass gear. `side` is where the arm points."""
    beam(img, (x - 9, foot), (x - 1, foot - 34))
    beam(img, (x + 9, foot), (x + 1, foot - 34))
    beam(img, (x - 6, foot - 13), (x + 6, foot - 13), 2)
    tip = (x + side * 38, foot - 68)
    beam(img, (x - side * 13, foot - 27), tip)
    pixel.rect(img, x - side * 17 - 4, foot - 29, 9, 9, LINE)
    pixel.rect(img, x - side * 17 - 3, foot - 28, 7, 7, RAMP["iron"][2])
    pixel.rect(img, x - side * 17 - 3, foot - 28, 7, 2, RAMP["iron"][3])
    gear(img, x + 0.5, foot - 36.5, 7)
    gear(img, x + side * 13 + 0.5, foot - 48.5, 4)
    pixel.rect(img, tip[0] + 1, tip[1] + 3, 1, 30, LINE)
    y = tip[1] + 33
    pixel.rect(img, tip[0] - 6, y, 15, 11, LINE)
    ramp = CORAL if load == "coral" else MINT
    pixel.rect(img, tip[0] - 5, y + 1, 13, 9, ramp[1])
    pixel.rect(img, tip[0] - 5, y + 1, 13, 2, ramp[3])
    pixel.rect(img, tip[0] - 1, y + 1, 1, 9, LINE)
    pixel.rect(img, tip[0] + 3, y + 1, 1, 9, LINE)


def ship(img: np.ndarray, x: int, water: int, side: int, sail: list[str]) -> None:
    """A tall ship at the quay, with two masts and furled and set sails. `side` is where the bow points."""
    hull, wood = RAMP["umber"], RAMP["wood"]
    for i in range(-30, 31):
        rise = round((abs(i) / 30.0) ** 3 * 7) + (3 if i * side < -20 else 0)
        depth = 12 + rise - (3 if abs(i) > 26 else 0)
        cx = x + i
        pixel.rect(img, cx, water - 11 - rise, 1, depth, wood[1])
        pixel.put(img, cx, water - 12 - rise, LINE)
        pixel.put(img, cx, water - 11 - rise, wood[3])
        pixel.put(img, cx, water - 8 - rise, BRASS[2])
        pixel.rect(img, cx, water - 4, 1, 3, hull[1])
    for i in range(-20, 21, 8):
        pixel.rect(img, x + i, water - 6, 2, 2, "#ffc764")
    beam(img, (x + side * 28, water - 18), (x + side * 44, water - 27), 1)
    for mast, tall in ((-12, 62), (10, 70)):
        mx = x + mast * side
        pixel.rect(img, mx - 1, water - tall, 4, tall - 11, LINE)
        pixel.rect(img, mx, water - tall, 2, tall - 11, wood[2])
        pixel.rect(img, mx, water - tall, 1, tall - 11, wood[3])
        for n, (y, half) in enumerate(((tall - 8, 9), (tall - 25, 12))):
            top = water - y
            for row in range(15):
                belly = round(2.5 * steady.sin(np.pi * row / 14))
                w0 = half + row // 7
                pixel.rect(img, mx + 1 - w0 - 1, top + row, w0 * 2 + 3, 1, LINE)
                pixel.rect(img, mx + 1 - w0, top + row, w0 * 2 + 1, 1, sail[2])
                pixel.rect(img, mx + 1 - w0, top + row, 3 + belly, 1, sail[3])
                pixel.rect(img, mx + 1 + w0 - 3 - belly, top + row, 4 + belly, 1, sail[1])
                if row in (4, 9):
                    pixel.rect(img, mx + 1 - w0, top + row, w0 * 2 + 1, 1, sail[1])
            pixel.rect(img, mx - half - 2, top - 1, half * 2 + 6, 1, wood[1])
            pixel.rect(img, mx - half - 1, top + 15, half * 2 + 5, 1, LINE)
        flag = RAMP["red"] if mast < 0 else RAMP["teal"]
        pixel.grid(img, mx + 2, water - tall - 4, "ffff..\nfFFFff\nffff..", {"f": flag[2], "F": flag[3]})


def quay(img: np.ndarray) -> None:
    """The harbor wall: pale blocks with dark arches for the boats, and brass rings."""
    x0, x1, top = 92, 548, 137
    rock = RAMP["rock"]
    pixel.rect(img, x0 - 1, top, x1 - x0 + 2, SEA_Y - top + 6, LINE)
    pixel.rect(img, x0, top + 1, x1 - x0, 3, rock[4])
    pixel.rect(img, x0, top + 3, x1 - x0, SEA_Y - top + 3, rock[2])
    for y in range(top + 6, SEA_Y + 6, 4):
        pixel.rect(img, x0, y, x1 - x0, 1, rock[1])
        for x in range(x0 + (y // 4 % 2) * 5, x1, 10):
            pixel.rect(img, x, y, 1, 4, rock[1])
            pixel.rect(img, x + 1, y + 1, 5, 1, rock[3])
    for x in range(x0 + 24, x1 - 10, 58):
        arch = pixel.disc(W, H, x + 8, SEA_Y - 2, 8) & (YY < SEA_Y + 6) | ((XX >= x) & (XX < x + 16) & (YY >= SEA_Y - 2) & (YY < SEA_Y + 6))
        pixel.paint(img, pixel.grow(arch), rock[3])
        pixel.paint(img, arch, "#22304f")
    for x in range(x0 + 6, x1, 29):
        pixel.rect(img, x, top - 5, 3, 6, LINE)
        pixel.rect(img, x + 1, top - 5, 1, 5, BRASS[2])
        pixel.put(img, x + 1, top - 5, BRASS[4])


def harbor(img: np.ndarray, rng: np.random.Generator) -> None:
    """Morning water. The town shines in it, and the way the green light showed runs up the middle."""
    blue = [mix("#2c7da0", "#fbe3b8", 0.30), mix("#2c7da0", "#9cc9e6", 0.28), "#2c7da0", "#22698f", "#1c5880"]
    bands(img, blue, [0, 14, 32, 54, 76], SEA_Y + 6, H)
    for y in range(SEA_Y + 7, H):
        t = (y - SEA_Y - 6) / (H - SEA_Y - 6)
        for _ in range(9 if t < 0.4 else 7):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 8 + int(14 * t)))
            pixel.rect(img, x, y, n, 1, blue[min(4, int(t * 5) + 1)] if rng.random() < 0.55 else blue[max(0, int(t * 5) - 1)])
        if t < 0.55:  # broken reflections of the houses
            for _ in range(7):
                x = int(rng.integers(130, 512))
                pixel.rect(img, x, y, int(rng.integers(3, 10)), 1, mix([CORAL, CREAM, MINT][int(rng.integers(0, 3))][2], blue[1], 0.35 + t * 0.6))
        if t > 0.05:
            spread = 5 + t * 34
            for _ in range(2 + int(t * 3)):
                x = int(320 + rng.uniform(-spread, spread))
                pixel.rect(img, x, y, int(rng.integers(2, 4 + int(7 * t))), 1, RAMP["moss"][3] if rng.random() < 0.7 else RAMP["moss"][4])
    for x in range(92, 548):
        if (x * 7 + x // 9 * 5) % 11 < 6:
            pixel.put(img, x, SEA_Y + 6, "#eafcff")


def fog(img: np.ndarray, rng: np.random.Generator) -> None:
    """The fog bank, drawn back on both sides like a curtain."""
    for cx, base, w, h in ((22, 168, 190, 104), (618, 168, 196, 110), (70, 196, 210, 62), (574, 198, 214, 60),
                           (6, 240, 230, 78), (636, 240, 236, 82), (128, 240, 130, 30), (516, 240, 132, 30)):
        cumulus(img, rng, cx, base, w, h, FOG)
        foot = (YY >= base - 2) & (YY < base + 3) & (np.abs(XX - cx) < w / 2 - (YY - base + 2) * 7)
        pixel.paint(img, foot & ((XX + YY * 3) % 5 < 3), FOG[1])


def port_brass_in_sight() -> np.ndarray:
    rng = np.random.default_rng(612)
    img = pixel.new(W, H)
    bands(img, SKY, SKY_AT, 0, SEA_Y + 8)
    cumulus(img, rng, 196, 62, 120, 34, ["#a7b8d8", "#c7d3e4", "#e6e8e8", "#fbf3e2", "#fffdf4"])
    cumulus(img, rng, 452, 46, 140, 32, ["#a7b8d8", "#c7d3e4", "#e6e8e8", "#fbf3e2", "#fffdf4"])
    leaf = [mix(c, HAZE, 0.34) for c in RAMP["leaf"][:4]]
    line = ridge([(60, 152), (130, 122), (214, 92), (268, 76), (330, 70), (392, 80), (450, 98), (520, 126), (590, 152)], 2.0, rng)
    land = under(line, SEA_Y)
    pixel.paint(img, land, leaf[1])
    bushes(img, land, line, rng, leaf, 260, (3.0, 7.5))
    terraces(img, rng)
    bell_tower(img)
    house(img, 292, 122, 17, 19, CREAM, rng, 0.08)
    house(img, 333, 122, 17, 17, CORAL, rng, 0.08)
    quay(img)
    crane(img, 208, 138, 1, "mint")
    crane(img, 446, 138, -1, "coral")
    harbor(img, rng)
    ship(img, 262, 160, -1, CREAM)
    ship(img, 384, 162, 1, [RAMP["canvas"][0], RAMP["canvas"][2], RAMP["canvas"][3], "#fff3d0"])
    fog(img, rng)
    return img


def main() -> None:
    img = port_brass_in_sight()
    pixel.save(img, "story/port_brass_in_sight.png")
    print("port_brass_in_sight:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
