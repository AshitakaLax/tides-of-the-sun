"""Draws the title lettering. The letters are built from strokes defined here, not from a font."""

from __future__ import annotations

import math

import numpy as np

import emblem
import pixel
import steady

LINE = "#1d1433"
EDGE = "#6b3a1e"
# From the top of a letter to the bottom: a metal look in five flat bands.
BANDS = ["#fff6d2", "#fbe08a", "#f2b84b", "#d98a35", "#b0602b"]

Point = tuple[float, float]


def bar(x0: float, y0: float, x1: float, y1: float) -> list[Point]:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arc(cx: float, cy: float, rx: float, ry: float, thick: float, thin: float, a0: float, a1: float) -> list[Point]:
    """A curved stroke that is thick at its sides and thin at its top and bottom."""
    angles = [math.radians(a0 + (a1 - a0) * i / 40) for i in range(41)]
    outer = [(cx + rx * steady.cos(a), cy + ry * steady.sin(a)) for a in angles]
    inner = [(cx + (rx - thick) * steady.cos(a), cy + (ry - thin) * steady.sin(a)) for a in angles]
    return outer + inner[::-1]


def serif(x: float, y: float, half: float, up: bool) -> list[Point]:
    """A flared foot (or, turned over, a head) centered on a stem."""
    h, d = 9.0, (-1 if up else 1)
    return [(x - half - 7, y), (x + half + 7, y), (x + half + 5, y + d * 4), (x + half, y + d * h),
            (x - half, y + d * h), (x - half - 5, y + d * 4)]


# Letters live on a grid 100 units high. Each is (width, list of filled shapes).
T, N = 21.0, 11.0


def stem(x: float) -> list[list[Point]]:
    return [bar(x - T / 2, 0, x + T / 2, 100), serif(x, 0, T / 2, False), serif(x, 100, T / 2, True)]


LETTERS: dict[str, tuple[float, list[list[Point]]]] = {
    "S": (68, [arc(35, 27, 29, 28, T * 0.9, N, 95, 300), arc(34, 72, 31, 29, T * 0.95, N, -85, 125),
               [(14, 40), (26, 34), (56, 56), (60, 64), (44, 64), (20, 50)],
               [(48, 3), (54, 6), (56, 0), (62, 0), (62, 29), (57, 29), (46, 12)],
               [(20, 97), (14, 94), (11, 100), (5, 100), (5, 69), (10, 69), (22, 88)]]),
    "U": (92, [bar(19 - T / 2, 0, 19 + T / 2, 66), serif(19, 0, T / 2, False), bar(74 - N / 2, 0, 74 + N / 2, 66),
               serif(74, 0, N / 2, False), arc(44, 64, 35.5, 37, T, N, 90, 180), arc(44, 64, 35.5, 37, N, N, 0, 90)]),
    "N": (98, [bar(20 - N / 2, 0, 20 + N / 2, 100), serif(20, 100, N / 2, True), bar(78 - N / 2, 0, 78 + N / 2, 100),
               serif(78, 0, N / 2, False), [(6, 0), (31, 0), (84, 100), (72, 100), (20, 14)], [(3, 0), (30, 0), (24, 7), (9, 6)]]),
    "K": (92, stem(20) + [[(66, 0), (82, 0), (42, 52), (30, 58), (28, 50)], serif(72, 0, 6, False),
                          [(36, 48), (50, 40), (84, 100), (58, 100)], bar(50, 94, 92, 100)]),
    "E": (76, stem(20) + [bar(20, 0, 66, N), [(60, 0), (68, 0), (68, 25), (63, 25), (60, 12)], bar(26, 44, 52, 44 + N),
                          bar(50, 36, 55, 62), bar(20, 100 - N, 68, 100), [(62, 88), (66, 73), (71, 73), (71, 100), (62, 100)]]),
    "Y": (90, [bar(45 - T / 2, 50, 45 + T / 2, 100), serif(45, 100, T / 2, True), [(8, 0), (33, 0), (55, 50), (52, 62), (36, 58)],
               [(68, 0), (80, 0), (55, 60), (44, 58)], serif(20, 0, 11, False), serif(74, 0, 5, False)]),
    "T": (78, stem(39)[:1] + [serif(39, 100, T / 2, True), bar(4, 0, 74, N), [(4, 0), (12, 0), (9, 27), (4, 27)],
                              [(66, 0), (74, 0), (74, 27), (69, 27)]]),
    "I": (40, stem(20)),
    "D": (88, stem(20) + [arc(38, 50, 44, 50, T, N, -90, 90), bar(20, 0, 40, N), bar(20, 100 - N, 40, 100)]),
    "O": (90, [arc(45, 50, 41, 51, T, N, 0, 360)]),
    "F": (72, stem(20) + [bar(20, 0, 64, N), [(58, 0), (66, 0), (66, 26), (61, 26), (58, 12)], bar(26, 45, 50, 45 + N),
                          bar(48, 37, 53, 63)]),
    "H": (96, stem(20) + stem(76) + [bar(20, 45, 76, 45 + N)]),
    " ": (34, []),
}


def word(text: str, height: int, track: float = 6) -> np.ndarray:
    """A mask of `text`, `height` pixels tall."""
    unit = height / 100
    width = math.ceil(sum(LETTERS[c][0] + track for c in text) * unit)
    out = np.zeros((height, width), bool)
    x = 0.0
    for c in text:
        w, shapes = LETTERS[c]
        for pts in shapes:
            out |= pixel.poly(width, height, [((x + px) * unit, py * unit) for px, py in pts])
        x += w + track
    return out


def gild(mask: np.ndarray, pad: int, deep: int) -> np.ndarray:
    """Bands of gold, a lit top-left edge, a shaded bottom-right edge, an outline and a drop."""
    h, w = mask.shape
    m = np.zeros((h + pad * 2 + deep, w + pad * 2 + deep), bool)
    m[pad:pad + h, pad:pad + w] = mask
    img = pixel.new(m.shape[1], m.shape[0])
    outline = pixel.grow(m, corners=True)
    for d in range(1, deep + 1):
        pixel.paint(img, pixel.shift(outline, d, d), LINE)
    pixel.paint(img, outline, LINE)
    cuts = [0, 0.16, 0.40, 0.66, 0.86]
    for color, cut in zip(BANDS, cuts):
        rows = np.zeros_like(m)
        rows[pad + round(h * cut):] = True
        pixel.paint(img, m & rows, color)
    pixel.paint(img, m & ~pixel.shift(m, -1, 0) & ~pixel.shift(m, 0, -1), EDGE)
    pixel.paint(img, m & ~pixel.shift(m, 0, -1), EDGE)
    pixel.paint(img, m & ~pixel.shift(m, 0, 1), BANDS[0])
    return img


def main() -> None:
    top = gild(word("TIDES OF THE", 15, 11), 2, 1)
    sun = gild(word("SUN", 40), 2, 2)
    key = gild(word("KEY", 40), 2, 2)
    gem = emblem.draw(60, 9.5)
    ys, xs = np.nonzero(gem[..., 3])
    gem = gem[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    gap = gem.shape[1] - 6
    width = sun.shape[1] + gap + key.shape[1]
    img = pixel.new(width, 20 + gem.shape[0])
    base = 18
    pixel.over(img, top, (width - top.shape[1]) // 2, 0)
    row = base + (gem.shape[0] - sun.shape[0]) // 2 + 1
    pixel.over(img, sun, 0, row)
    pixel.over(img, key, sun.shape[1] + gap, row)
    pixel.over(img, gem, sun.shape[1] - 3, base)
    ys = np.nonzero(img[..., 3])[0]
    img = img[:ys.max() + 1]
    pixel.save(img, "ui/logo.png")
    print("logo", img.shape[1], img.shape[0])


if __name__ == "__main__":
    main()
