"""Draws the weather of Mistwood Isle, which the game lays over a map with one even transparency.

    weather_mist.png    256x128, flat banks of mist; repeats in both directions
    weather_rain.png    128x128, thin slanted strokes in two shades; repeats in both directions
    weather_splash.png  4 frames of 16x16: a drop breaks on the ground
    weather_sun.png     320x240, shafts of light from the top left; none touches the left or right edge, so on a
                        wide screen a second one can lie beside the first
    weather_cloud.png   96x48, three wisps of 96x16 below one another, for the feet of people on the Cloud Stair

The shades are flat and opaque and the edges hard. Meant for about 35 percent (mist), 60 (rain), 20 (sun)
and 75 (cloud).
"""

from __future__ import annotations

import json
import math

import numpy as np

import palette
import pixel
import steady

MIST, WATER, AMBER = (palette.RAMPS[n] for n in ("mist", "jungle_water", "amber_glow"))
mix = palette.mix
FRAMES = {"splash": [16, 16], "cloud": [96, 16]}  # written beside the picture, for the game


def mist() -> np.ndarray:
    """Banks that are long and low. Each is a stack of level strokes, and what leaves on one side comes in on the other."""
    w, h = 256, 128
    rng = np.random.default_rng(21)
    img = pixel.new(w, h)

    def stroke(x: float, y: int, long: float, color: str) -> None:
        for i in range(round(long)):
            pixel.put(img, (round(x) + i) % w, y % h, color)

    # Middle, length and height: a long bank with a shorter one that leans on its shoulder.
    banks = ((40, 17, 150, 6), (72, 12, 84, 6), (190, 32, 128, 5), (166, 28, 60, 5), (110, 53, 180, 8), (62, 47, 84, 6), (236, 68, 116, 5), (252, 64, 56, 5),
             (24, 85, 136, 6), (50, 80, 70, 5), (164, 100, 176, 8), (206, 93, 88, 6), (70, 118, 124, 5), (44, 114, 58, 4))
    for tone, grow in ((MIST[1], 0), (MIST[2], -1), (MIST[3], -3)):
        for n, (cx, cy, long, tall) in enumerate(banks):
            for k in range(-tall, tall + 1):
                if abs(k) > tall + grow * 1.5:
                    continue
                t = k / (tall + 0.5)
                half = long / 2 * float(np.sqrt(1 - t * t)) + 5 * float(steady.sin(k * 1.7 + n)) + 3 * float(steady.sin(k * 0.6 + n * 2)) + grow * 9
                lean = 7 * float(steady.sin(k * 0.45 + n * 1.3)) - grow * 4 * (1 if n % 2 else -1)
                if half > 5:
                    stroke(cx + lean - half, cy + k + (grow < -1) * -1, half * 2, tone)
    for _ in range(26):  # loose strokes around the banks
        cx, cy, long, tall = banks[int(rng.integers(0, len(banks)))]
        side = 1 if rng.random() < 0.5 else -1
        stroke(cx + side * rng.uniform(0.35, 0.62) * long - 12, cy + int(rng.integers(-tall, tall + 1)), rng.uniform(10, 34), MIST[1])
    return img


def rain() -> np.ndarray:
    """One slant for all of them. The near drops are longer and lighter."""
    size = 128
    rng = np.random.default_rng(22)
    img = pixel.new(size, size)
    far, near = mix(MIST[0], WATER[2], 0.35), MIST[3]
    for count, long, color, cell in ((20, 7, far, 5), (13, 13, near, 4)):
        spots = [(i, j) for i in range(cell) for j in range(cell)]
        for i, j in (spots[k] for k in rng.permutation(len(spots))[:count]):  # one in a field, so that they never bunch up
            x, y = int((i + rng.uniform(0.1, 0.9)) * size / cell), int((j + rng.uniform(0.1, 0.9)) * size / cell)
            for k in range(long):
                pixel.put(img, (x - k // 3) % size, (y + k) % size, color)
    return img


SPLASH = ("""
................
................
................
................
................
................
.........b......
.........b......
........bb......
........w.......
........w.......
........w.......
................
......abba......
................
................
""", """
................
................
................
................
................
................
................
................
................
.......w........
....b..w...b....
.....b.ww.b.....
.....bwwwwb.....
....abwwwwba....
......abba......
................
""", """
................
................
................
................
................
.......b........
...b........b...
................
..b...b..b...b..
................
................
...abb....bba...
..a..........a..
...aa......aa...
.....aaaaaa.....
................
""", """
................
................
................
................
................
................
................
................
................
...a........a...
................
...aa......aa...
.a............a.
.a............a.
...aa......aa...
................
""")


def splash() -> np.ndarray:
    ink = {"a": mix(MIST[0], WATER[2], 0.25), "b": MIST[2], "w": MIST[4]}
    out = pixel.new(64, 16)
    for i, rows in enumerate(SPLASH):
        pixel.grid(out, i * 16, 0, rows, ink)
    return out


def sun() -> np.ndarray:
    """Four broad shafts, each with a brighter heart. They widen on their way down and end in steps, not in a line."""
    w, h = 320, 240
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    pale, bright = mix(AMBER[3], AMBER[4], 0.55), "#fffbe8"
    for top, wide, spread, foot in ((2, 28, 0.10, 214), (58, 46, 0.13, 240), (132, 20, 0.07, 226), (182, 30, 0.10, 156)):
        left, right = np.floor(top + yy * 0.55), np.floor(top + wide + yy * (0.55 + spread))
        along = (xx - left) / np.maximum(right - left, 1)
        end = foot - 14 * np.floor(np.abs(along - 0.45) * 6)
        inside = (xx >= left) & (xx < right) & (yy < end)
        pixel.paint(img, inside, pale)
        pixel.paint(img, inside & (along > 0.18) & (along < 0.62) & (yy < end - 18), bright)
        pixel.paint(img, inside & (along > 0.76) & (along < 0.84), bright)
    return img


def cloud() -> np.ndarray:
    """Three wisps, each a heap of low rounds on a level foot."""
    img = pixel.new(96, 48)
    yy, xx = np.mgrid[0:48, 0:96]
    heaps = (((16, 5, 13), (32, 8, 17), (50, 10, 20), (68, 7, 16), (82, 4, 10)), ((22, 6, 17), (44, 9, 18), (62, 6, 15)), ((12, 4, 10), (28, 8, 16), (45, 5, 13), (64, 9, 19), (84, 5, 10)))
    for row, heap in enumerate(heaps):
        foot = row * 16 + 14
        body = np.zeros((48, 96), bool)
        for x, tall, half in heap:
            body |= (((xx + 0.5 - x) / half) ** 2 + ((yy + 0.5 - foot) / tall) ** 2 < 1) & (yy < foot)
        low = min(x - half for x, _, half in heap), max(x + half for x, _, half in heap)
        body |= (yy == foot) & (xx > low[0] + 8) & (xx < low[1] - 5) & ((xx + row * 5) % 13 < 10)
        body |= (yy == foot + 1) & (xx > low[0] + 20) & (xx < low[1] - 16) & ((xx + row * 7) % 19 < 11)
        pixel.paint(img, body, MIST[2])
        lit = body & ~pixel.shift(body, 1, 3)
        pixel.paint(img, lit, MIST[4])
        pixel.paint(img, body & (yy >= foot - 1) & ((xx * 3 + yy * 7) % 11 < 8), MIST[1])
    return img


def main() -> None:
    for name, img in (("mist", mist()), ("rain", rain()), ("splash", splash()), ("sun", sun()), ("cloud", cloud())):
        pixel.save(img, f"effects/weather_{name}.png")
        solid = (img[..., 3] > 0).mean()
        if name in FRAMES:
            (pixel.ASSETS / f"effects/weather_{name}.json").write_text(json.dumps({"frame": FRAMES[name]}) + "\n")
        print(f"weather_{name}: {img.shape[1]}x{img.shape[0]}, {math.floor(solid * 100)} percent filled")


if __name__ == "__main__":
    main()
