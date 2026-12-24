"""The Static Tide creeping in, and the first core waking. Both are played on the map, seen from above."""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from effects import C, FX, S, around, disc, flat, frame, leaf, light, mote, petals, ring, shrink
from palette import RAMPS

def front(x: float, lobe: float, phase: float) -> np.ndarray:
    """Everything left of a scalloped line near x, as a wave drawn with scissors."""
    yy, xx = np.mgrid[0:S, 0:S]
    y = yy + 0.5 + phase
    return xx + 0.5 < x + lobe * steady.power(np.abs(steady.sin(y * math.pi / 14)), 0.7) + 2.4 * steady.sin(y * 0.11)


def static_tide() -> list[np.ndarray]:
    """Grey water as flat as paper: sheet slides over sheet from the left, each with a thin red edge,
    and there is no wave on it anywhere. It rolls through and is gone; what it touched stays grey."""
    out = []
    grey = RAMPS["static"]
    yy, xx = np.mgrid[0:S, 0:S]
    bed = ((xx + 0.5 - C) / 31) ** 2 + ((yy + 0.5 - C) / (24 + 2 * steady.sin(xx * 0.32))) ** 2 <= 1
    for ahead, behind in ((11, -20), (23, -20), (36, -20), (49, -20), (60, -6), (64, 13), (64, 35), (64, 53)):
        img = frame()
        for lag, lobe, phase, shade in ((0, 5, 0, grey[3]), (11, 5, 7, grey[2]), (23, 5, 2, grey[1])):
            sheet = bed & front(ahead - lag, lobe, phase) & ~front(behind, 5, 7)
            for _ in range(lag // 11):  # an upper sheet is a little narrower, so that the lower one shows
                sheet &= pixel.shift(sheet, 0, 2) & pixel.shift(sheet, 0, -2)
            if not sheet.any():
                continue
            flat(img, sheet, shade)
            side = sheet & ~(pixel.shift(sheet, 0, 1) & pixel.shift(sheet, 0, -1) & pixel.shift(sheet, 1, 0))
            flat(img, side, grey[2] if lag == 0 else grey[1] if lag == 11 else grey[0])
            flat(img, sheet & ~pixel.shift(sheet, -1, 0), FX["edge"][2])
            for k in range(9):  # dead calm: short straight lines
                y, x = 12 + k * 5, (k * 23 + lag * 2) % 50 + 4
                line = (yy == y) & (xx >= x) & (xx < x + 5 + k % 3 * 2)
                inner = shrink(shrink(sheet))
                flat(img, line & inner, grey[2] if lag == 0 else grey[1] if lag == 11 else grey[0])
        out.append(img)
    return out


def rays(near: float, far: float, count: int, turn: float, wide: float, every: float = 0) -> np.ndarray:
    """Fine rays that end in a point. `every` makes every other ray shorter by that share."""
    mask = np.zeros((S, S), bool)
    for i in range(count):
        a = math.radians(turn + 360 * i / count)
        c, n = steady.cos(a), steady.sin(a)
        f = far - (far - near) * every * (i % 2)
        mask |= pixel.poly(S, S, [(C + c * near - n * wide / 2, C + n * near + c * wide / 2), (C + c * f - n * 0.5, C + n * f + c * 0.5),
                                  (C + c * f + n * 0.5, C + n * f - c * 0.5), (C + c * near + n * wide / 2, C + n * near - c * wide / 2)])
    return mask


def beads(img: np.ndarray, count: int, r: float, turn: float, size: float, kind: str) -> None:
    for x, y in around(count, r, turn):
        light(img, disc(x, y, size), kind, heart=1)


def wreath(r: float, wide: float, count: int, depth: float, turn: float) -> np.ndarray:
    return petals(C, C, r, depth, count, turn) & ~petals(C, C, r - wide, depth, count, turn)


def core_verbena() -> list[np.ndarray]:
    """The green core wakes. One spark, then a flower, then rings of warm light that run outward
    like the ones a stone makes in still water, and carry leaves and motes with them."""
    out = []

    def heart(img: np.ndarray, r: float, turn: float) -> None:
        """The core itself, a green flower with a white middle."""
        light(img, petals(C, C, r, 0.26, 8, turn), "nature", heart=0)
        flat(img, petals(C, C, r * 0.74, 0.3, 8, turn + 22.5), FX["nature"][3])
        flat(img, petals(C, C, r * 0.46, 0.3, 8, turn), FX["nature"][4])
        flat(img, disc(C, C, r * 0.22), "#ffffff")

    # 0: something in the dark answers.
    img = frame()
    light(img, rays(0, 9, 4, 0, 4), "nature", heart=1)
    flat(img, disc(C, C, 2), "#ffffff")
    out.append(img)

    # 1: a star, and the first warm light on its points.
    img = frame()
    light(img, rays(3, 21, 4, 0, 6), "light", heart=2)
    light(img, rays(3, 14, 4, 45, 5), "light", heart=1)
    heart(img, 7, 0)
    out.append(img)

    # 2: it opens.
    img = frame()
    light(img, rays(8, 31, 8, 0, 8, every=0.34), "light", heart=2)
    light(img, wreath(15, 3, 8, 0.2, 22.5), "light", heart=1)
    heart(img, 10.5, 0)
    for x, y in around(8, 21, 22.5):
        mote(img, x - 0.5, y - 0.5, 1, "light")
    out.append(img)

    # 3: the first ring leaves, a second one follows.
    img = frame()
    light(img, rays(18, 31, 16, 0, 5, every=0.4), "light", heart=1)
    light(img, wreath(21, 4, 8, 0.18, 0), "light")
    light(img, wreath(14.5, 2.4, 8, 0.22, 22.5), "rose", heart=1)
    heart(img, 9.5, 11)
    out.append(img)

    # 4: the peak, three rings like petals in petals.
    img = frame()
    light(img, wreath(30.5, 4, 16, 0.12, 0), "light")
    light(img, wreath(23, 3, 8, 0.2, 22.5), "rose", heart=1)
    light(img, wreath(16.5, 3, 8, 0.22, 0), "light", heart=2)
    beads(img, 8, 25.4, 0, 1.5, "light")
    heart(img, 9, 22.5)
    for k, (x, y) in enumerate(((4, 4), (59, 4), (4, 59), (59, 59))):
        mote(img, x, y, 2, "light")
    out.append(img)

    # 5: the rings run out over the water.
    img = frame()
    light(img, wreath(31.5, 2.4, 16, 0.1, 11) & ring(C, C, 40, 40, 38, 16, 0.7, 0.1), "light", heart=1)
    light(img, wreath(26.5, 3, 8, 0.18, 0), "light", heart=1)
    light(img, wreath(19, 2, 8, 0.2, 22.5), "rose", heart=0)
    heart(img, 7.6, 33)
    for k, (x, y) in enumerate(around(8, 13.5, 0)):
        mote(img, x - 0.5, y - 0.5, k % 2, "nature")
    out.append(img)

    # 6: what they leave: leaves, motes, and a heart that goes on beating.
    img = frame()
    light(img, wreath(30.4, 1.2, 8, 0.12, 0) & ring(C, C, 40, 40, 38, 16, 0.55, 0.3), "light", rim=False, heart=0)
    light(img, wreath(24, 1.6, 8, 0.18, 22.5) & ring(C, C, 40, 40, 38, 8, 0.5, 0.25), "rose", rim=False, heart=0)
    heart(img, 5.6, 45)
    for k, (x, y) in enumerate(((17, 15), (47, 17), (51, 44), (14, 46))):
        leaf(img, x, y, k)
    for x, y, size in ((32, 9, 2), (55, 31, 1), (9, 30, 1), (33, 53, 1), (24, 22, 1), (41, 40, 0), (43, 24, 0)):
        mote(img, x, y, size, "light")
    out.append(img)

    # 7: quiet again, but warm.
    img = frame()
    light(img, disc(C, C, 2.2), "nature", heart=1)
    for x, y, size, kind in ((19, 10, 1, "light"), (46, 12, 0, "light"), (32, 3, 1, "light"), (55, 25, 0, "nature"), (10, 26, 0, "nature"), (25, 20, 0, "light"), (40, 21, 1, "nature")):
        mote(img, x, y, size, kind)
    leaf(img, 49, 49, 0)
    leaf(img, 15, 51, 1)
    return out + [img]


EFFECTS = {"static_tide": static_tide, "core_verbena": core_verbena}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
