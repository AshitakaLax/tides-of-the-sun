"""What the still water of the Star Flats holds: stars, the milky way, the moon, clouds by day, the lamps on their poles,
and the plankton that shines along the sandbars. Nearly all of it is light: neither night nor the Static dims it.
Used by make_tiles_shoals.py.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from shipwright import chance
from tiles import T

RAMP, mix = palette.RAMPS, palette.mix
MIRROR, LAGOON, DEEP, GOLD, VIOLET, GLOW, PEARL, SOUTH = (RAMP[n] for n in (
    "star_shallow", "star_lagoon", "star_deep", "star_lantern", "star_violet", "star_glow", "pearl_shell", "south_light"))
FOUR = range(4)
# What the shader of the night makes of the shallows. Lights that melt into the water are mixed with it.
NIGHT_WATER = "#%02x%02x%02x" % tuple(int(v * n) for v, n in zip(pixel.rgb(MIRROR[2]), (0.42, 0.47, 0.78)))
STAR_COLORS = (MIRROR[4], VIOLET[3], GOLD[3], GLOW[3], RAMP["star_coral"][4])


def cloudy(w: int, h: int, size: float, seed: int, turn: float = 0.0) -> np.ndarray:
    """Soft chance from 0 to 1: hills of about `size` pixels, laid in the direction `turn`."""
    yy, xx = np.mgrid[0:h, 0:w]
    x, y = xx + yy * turn, yy - xx * turn
    out = np.zeros((h, w))
    for k, part in ((1.0, 0.6), (0.5, 0.28), (0.25, 0.12)):
        u, v = x / (size * k) + 40, y / (size * k * 0.6) + 40
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        corner = [chance(i + dx, j + dy, seed) / 255 for dy in (0, 1) for dx in (0, 1)]
        out += part * ((corner[0] * (1 - a) + corner[1] * a) * (1 - b) + (corner[2] * (1 - a) + corner[3] * a) * b)
    return out


def broken(level: np.ndarray, at: float, soft: float) -> np.ndarray:
    """Where `level` passes `at`. The border is broken in two steps, as everywhere in the game."""
    yy, xx = np.mgrid[0:level.shape[0], 0:level.shape[1]]
    return (level > at + soft) | ((level > at) & ((xx + yy * 2) % 4 < 2)) | ((level > at - soft) & ((xx + yy * 2) % 4 == 0) & (yy % 2 == 0))


def star(img: np.ndarray, x: int, y: int, kind: int, color: str, phase: int, frame: int) -> None:
    """0 is a point, 1 a small star that opens and closes, 2 a bright one with a cross of light."""
    step = (frame + phase) % 4
    if kind == 0:
        pixel.put(img, x, y, color if step else mix(color, NIGHT_WATER, 0.45))
        return
    dim = mix(color, NIGHT_WATER, 0.4)
    reach = (1, 1, 0, 1)[step] if kind == 1 else (2, 3, 2, 1)[step]
    for k in range(1, reach + 1):
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            pixel.put(img, x + dx, y + dy, dim if k == reach else color)
    pixel.put(img, x, y, "#ffffff")


# Each piece of sky: size in tiles, and its stars as x, y, kind, color. Nobody should see a pattern, so they are placed
# by hand: a few bright ones, small ones near them, and wide places with nothing.
SKIES = (
    (4, 3, ((9, 8, 1, 0), (21, 14, 0, 1), (27, 5, 0, 0), (44, 11, 2, 0), (52, 21, 0, 2), (15, 27, 0, 0), (34, 30, 1, 1), (58, 36, 0, 0), (6, 39, 0, 3), (25, 42, 0, 1), (47, 41, 1, 2))),
    (4, 3, ((14, 6, 0, 1), (30, 9, 1, 2), (50, 6, 0, 0), (5, 18, 1, 0), (41, 20, 0, 3), (57, 23, 1, 1), (22, 25, 2, 1), (11, 36, 0, 0), (36, 38, 0, 2), (52, 42, 0, 0))),
    (4, 4, ((32, 12, 1, 0), (24, 20, 0, 0), (41, 19, 0, 1), (18, 31, 1, 1), (29, 35, 0, 2), (39, 33, 1, 0), (50, 42, 1, 3), (33, 47, 0, 0), (8, 9, 0, 3), (57, 8, 0, 2), (10, 52, 0, 1), (55, 57, 2, 2))),
    (3, 3, ((8, 7, 0, 0), (25, 12, 2, 3), (40, 8, 0, 1), (13, 24, 0, 2), (36, 27, 1, 0), (22, 38, 0, 0), (43, 41, 0, 3), (6, 42, 1, 1))),
)


def star_mirror(which: int, frame: int) -> np.ndarray:
    columns, rows, stars = SKIES[which]
    img = pixel.new(columns * T, rows * T)
    for i, (x, y, kind, color) in enumerate(stars):
        star(img, x, y, kind, STAR_COLORS[color], i * 3 % 4, frame)
    return img


def milky_way(look: int) -> np.ndarray:
    """A piece of the milky way, seven tiles by five, that runs from the lower left to the upper right."""
    w, h = 7 * T, 5 * T
    yy, xx = np.mgrid[0:h, 0:w]
    middle = h * 0.72 - xx * 0.40 + (cloudy(w, h, 46, look + 3) - 0.5) * 16
    across = (yy - middle) / 25.0
    along = np.minimum(xx + 0.5, w - 0.5 - xx) / 30.0
    body = 1 - across * across - 1.5 * np.maximum(0, 1 - along) ** 2
    level = body * 0.62 + cloudy(w, h, 19, look * 5 + 1, -0.35) * 0.62 - 0.2
    img = pixel.new(w, h)
    haze = [mix(NIGHT_WATER, VIOLET[2], part) for part in (0.17, 0.34, 0.54, 0.76)]
    for at, shade in zip((0.22, 0.42, 0.6, 0.76), haze):
        pixel.paint(img, broken(level, at, 0.05), shade)
    lane = broken(cloudy(w, h, 15, look * 5 + 9, -0.4) - np.abs(across) * 0.5, 0.52, 0.035) & (level > 0.3)
    pixel.paint(img, lane, mix(NIGHT_WATER, DEEP[2], 0.32))
    dust = chance(xx, yy, look + 21)
    pixel.paint(img, (level > 0.28) & (dust < 4), VIOLET[3])
    pixel.paint(img, (level > 0.42) & (dust > 250), MIRROR[4])
    pixel.paint(img, (level > 0.5) & (dust > 118) & (dust < 121), RAMP["star_coral"][3])
    pixel.paint(img, (level > 0.5) & (dust > 128) & (dust < 131), GOLD[3])
    return img


def moon(frame: int) -> np.ndarray:
    """A crescent that lies in the water, and the road of light below it."""
    w, h = 4 * T, 5 * T
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    drift = np.array([(0, 0, 1, 0, -1, 0)[(y // 3 + frame) % 6] if y > 14 else 0 for y in range(h)])[:, None]
    x = xx + 0.5 - 32 + drift
    disc = x * x + (yy + 0.5 - 22) ** 2
    bite = (x - 8.5) ** 2 + (yy + 0.5 - 18.0) ** 2
    body = (disc <= 17.5 * 17.5) & (bite > 15.0 * 15.0)
    pixel.paint(img, (disc <= 17.5 * 17.5) & ~body, mix(NIGHT_WATER, DEEP[2], 0.18))
    halo = (disc <= 23.5 * 23.5) & (disc > 17.5 * 17.5)
    pixel.paint(img, halo & ((xx + yy * 2) % 4 == 0), mix(NIGHT_WATER, PEARL[2], 0.4))
    pixel.paint(img, body, PEARL[2])
    pixel.paint(img, body & (x + (yy - 22) * 0.6 < -11), "#ffffff")
    pixel.paint(img, body & (cloudy(w, h, 9, 5) > 0.62), mix(PEARL[1], VIOLET[3], 0.4))
    for y in range(26, h):  # the swell cuts slices out of it, and lays them out toward whoever is looking
        if (y + frame) % 7 == 5 and y < 41:
            img[y] = 0
        if y >= 43 and (y + frame) % 4 == 0:
            n = max(2, 16 - (y - 43) // 3 + int(chance(y, frame, 4)) % 5)
            at = 32 - n // 2 + int(chance(y, frame, 8)) % 5 - 2
            pixel.rect(img, at, y, n, 1, PEARL[2] if y < 60 else mix(PEARL[2], NIGHT_WATER, 0.35))
            if n > 9:
                pixel.rect(img, at + 3, y, n // 3, 1, "#ffffff")
    return img


def shooting_star() -> np.ndarray:
    """It falls to the lower left, and its tail points back to where it came from."""
    img = pixel.new(2 * T, T)
    for i in range(24):
        x, y = 4 + i, 13 - i // 2
        pixel.put(img, x, y, "#ffffff" if i < 6 else GOLD[3] if i < 13 else mix(GOLD[3], NIGHT_WATER, 0.5) if i % 2 else NIGHT_WATER)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
        pixel.put(img, 4 + dx, 13 + dy, "#ffffff")
    return img


def lightning(frame: int) -> np.ndarray:
    """Heat lightning, so far away that nobody hears it: for a moment the water in the south is pale."""
    w, h = 4 * T, 2 * T
    img = pixel.new(w, h)
    if frame == 3:
        return img
    yy, xx = np.mgrid[0:h, 0:w]
    far = ((xx + 0.5 - w / 2) / (w * 0.46)) ** 2 + ((yy + 0.5 - h) / (h * 0.9)) ** 2
    level = cloudy(w, h, 26, 3 + frame) * 0.7 + (0.42, 0.2, 0.32)[frame] - far * 0.8
    cool = RAMP["star_violet"]  # by the time it has come this far, it is hardly warm any more
    for at, shade in ((0.22, mix(cool[1], NIGHT_WATER, 0.6)), (0.4, mix(cool[2], NIGHT_WATER, 0.35)), (0.56, mix(cool[3], SOUTH[3], 0.4))):
        pixel.paint(img, broken(level, at, 0.06) & (far < 1), shade)
    return img


def cloud(look: int) -> np.ndarray:
    """By day the mirror is full of clouds."""
    w, h = ((6, 3), (5, 2))[look][0] * T, ((6, 3), (5, 2))[look][1] * T
    yy, xx = np.mgrid[0:h, 0:w]
    far = ((xx + 0.5 - w / 2) / (w * 0.48)) ** 2 + ((yy + 0.5 - h / 2) / (h * 0.46)) ** 2
    level = cloudy(w, h, 26, look + 14) * 0.9 + 0.42 - far
    img = pixel.new(w, h)
    pixel.paint(img, broken(level, 0.26, 0.08), mix(MIRROR[2], MIRROR[3], 0.5))
    pixel.paint(img, broken(level, 0.5, 0.06), MIRROR[3])
    pixel.paint(img, broken(level, 0.74, 0.05), mix(MIRROR[3], MIRROR[4], 0.6))
    # A hand of wind goes over the picture and shakes it.
    for y in range(3, h, 7):
        pixel.paint(img, (yy == y) & ((xx + y) % 9 < 5) & (img[..., 3] > 0), mix(MIRROR[2], MIRROR[3], 0.25))
    return img


def plankton(look: int, frame: int) -> np.ndarray:
    """Where the water touches something, it shines by itself: a loose string of points, now here, now there."""
    w, h = ((4, 1), (3, 2), (2, 2))[look][0] * T, ((4, 1), (3, 2), (2, 2))[look][1] * T
    img = pixel.new(w, h)
    for i in range((22, 26, 18)[look]):
        a, b = int(chance(i, look, 41)), int(chance(i, look, 42))
        x = 2 + a * (w - 5) // 255
        if look == 0:
            y = 8 + round(float(steady.sin(x * 0.16)) * 2.6) + b % 4 - 1
        else:
            y = 3 + b * (h - 7) // 255
            if ((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2 > 1:
                continue
        step = (frame + a) % 4
        if step == 3:
            continue
        pixel.put(img, x, y, GLOW[(3, 4, 2)[step]] if a % 3 else GLOW[2])
        if step == 1 and a % 3:
            pixel.put(img, x + 1, y, GLOW[2])
            pixel.put(img, x - 1, y, GLOW[2])
            if a % 5 == 0:
                pixel.put(img, x, y - 1, GLOW[2])
                pixel.put(img, x, y + 1, GLOW[2])
    return img


def ring_of_light(frame: int) -> np.ndarray:
    """Around a foot, a stake or a hull that the water touches."""
    img = pixel.new(2 * T, T)
    yy, xx = np.mgrid[0:T, 0:2 * T]
    far = steady.hypot((xx + 0.5 - 16) / 13.0, (yy + 0.5 - 8) / 5.6)
    at = (0.62, 0.74, 0.88, 0.74)[frame]
    ring = np.abs(far - at) < 0.09
    pixel.paint(img, ring & ((xx + yy + frame) % 3 > 0), GLOW[2])
    pixel.paint(img, ring & (yy > 8) & ((xx * 3 + frame * 2) % 5 < 2), GLOW[3])
    return img


def lamp_road(ramp: str, frame: int) -> np.ndarray:
    """A lantern's image in the water: dashes that come and go, thinner the further they are."""
    c = RAMP[ramp]
    img = pixel.new(T, 2 * T)
    for y in range(2, 30, 3):
        n = max(1, 8 - y // 4 + (int(chance(y, frame, 12)) % 3) - 1)
        at = 8 - n // 2 + (0, 1, 0, -1)[(y // 3 + frame) % 4]
        pixel.rect(img, at, y, n, 1, c[2] if y < 16 else mix(c[2], NIGHT_WATER, 0.4))
        if n > 4:
            pixel.rect(img, at + 2, y, n - 4, 1, c[3] if y < 9 else c[2])
    return img


def add_to(page) -> None:
    for i in FOUR:
        page.light("star_mirror_%d" % (i + 1), [[star_mirror(i, f) for f in FOUR]])
    for i, letter in enumerate(("", "_b", "_c")):
        page.light("milky_way" + letter, milky_way(i))
    page.light("moon_mirror", [[moon(f) for f in FOUR]])
    page.light("shooting_star", shooting_star())
    page.light("heat_lightning", [[lightning(f) for f in FOUR]])
    for i, letter in enumerate(("", "_b")):
        page.thing("cloud_mirror" + letter, cloud(i))
    for i, letter in enumerate(("", "_b", "_c")):
        page.light("plankton" + letter, [[plankton(i, f) for f in FOUR]])
    page.light("water_ring", [[ring_of_light(f) for f in FOUR]])
    page.light("lantern_shine", [[lamp_road(ramp, f) for f in FOUR] for ramp in ("star_lantern", "star_sail_pink", "star_violet", "bottle_green")], ["gold", "pink", "violet", "green"])
