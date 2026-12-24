"""The game's emblem: the eight-rayed sun of the shield, crossed by a compass needle."""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady

GOLD = ["#6b3a1e", "#a8622a", "#d9973a", "#f6cf62", "#fff3b8"]
AMBER = ["#7a2f1c", "#c2541f", "#f08c2a", "#ffc764", "#fff6d2"]
LINE = "#3a1f2b"


def ray(size: int, cx: float, cy: float, angle: float, inner: float, outer: float, half: float) -> tuple[np.ndarray, np.ndarray]:
    """One pointed ray, returned as its lit half and its shaded half."""
    a = math.radians(angle)
    ux, uy = steady.sin(a), -steady.cos(a)
    px, py = -uy, ux
    base = (cx + ux * inner, cy + uy * inner)
    tip = (cx + ux * outer, cy + uy * outer)
    # The half whose edge lies toward the top left is the lit one; ties go to the upper half.
    sides = sorted(((px * half * k, py * half * k) for k in (-1, 1)), key=lambda v: (round(v[0] + v[1], 6), v[1]))
    lit, shaded = (pixel.poly(size, size, [base, (base[0] + sx, base[1] + sy), tip]) for sx, sy in sides)
    return lit, shaded


def draw(size: int, r: float) -> np.ndarray:
    """A square picture with the emblem centered. `r` is the radius of the round plate."""
    img = pixel.new(size, size)
    c = size / 2
    lit = np.zeros((size, size), bool)
    dark = np.zeros((size, size), bool)
    for k in range(8):
        long = k % 4 == 0
        reach = 2.35 if long else (1.75 if k % 2 == 0 else 1.5)
        half = 0.36 if k % 2 == 0 else 0.26
        a, b = ray(size, c, c, k * 45, r * 0.7, r * reach, r * half)
        lit |= a
        dark |= b
    dark &= ~lit
    plate = pixel.disc(size, size, c, c, r)
    whole = lit | dark | plate
    pixel.paint(img, pixel.grow(whole), LINE)
    pixel.paint(img, dark, GOLD[1])
    pixel.paint(img, lit, GOLD[3])
    # The brass plate: a rim lit from the top left, and a darker ring inside it.
    yy, xx = np.mgrid[0:size, 0:size]
    toward_light = -(xx + 0.5 - c) - (yy + 0.5 - c)
    pixel.paint(img, plate, GOLD[2])
    pixel.paint(img, plate & (toward_light > r * 0.5), GOLD[3])
    pixel.paint(img, plate & (toward_light < -r * 0.6), GOLD[1])
    pixel.paint(img, pixel.disc(size, size, c, c, r * 0.76), LINE)
    gem = pixel.disc(size, size, c, c, r * 0.66)
    pixel.paint(img, gem, AMBER[2])
    pixel.paint(img, gem & (toward_light < -r * 0.35), AMBER[1])
    pixel.paint(img, gem & (toward_light > r * 0.2), AMBER[3])
    glint = pixel.disc(size, size, c - r * 0.24, c - r * 0.24, max(r * 0.17, 1.0))
    pixel.paint(img, glint, AMBER[4])
    return img
