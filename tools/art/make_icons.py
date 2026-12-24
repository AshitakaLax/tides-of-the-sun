"""Draws the launcher icons: the emblem rising over two waves.

Android cuts adaptive icons to a circle or square of its own, so the background fills the
whole 432x432 picture and the emblem stays inside the central safe circle (264 pixels).
"""

from __future__ import annotations

import numpy as np

import emblem
import pixel
import steady

SKY = ["#1b2a5a", "#3b3f7c", "#7a4f86", "#c26a7a", "#f0a070"]
SEA = ["#114a6b", "#1f6f9e", "#2f9bb0", "#3fc1c0", "#a8ecd8"]


def wave(size: int, top: float, length: float, height: float, phase: float) -> np.ndarray:
    """Everything under a row of leaning crests."""
    yy, xx = np.mgrid[0:size, 0:size]
    t = ((xx + phase) % length) / length
    crest = np.where(t < 0.62, steady.power(np.clip(t / 0.62, 0, None), 1.7), steady.power(np.clip((1 - t) / 0.38, 0, None), 0.8))
    return yy >= np.round(top - crest * height)


def background(size: int) -> np.ndarray:
    img = pixel.new(size, size)
    bands = [0, 0.27, 0.42, 0.54, 0.63]
    for color, start in zip(SKY, bands):
        pixel.rect(img, 0, round(size * start), size, size, color)
    for top, length, height, phase, body, crest in (
            (0.70, 0.31, 0.055, 3, SEA[2], SEA[4]), (0.79, 0.37, 0.065, 15, SEA[1], SEA[3]),
            (0.90, 0.43, 0.07, 6, SEA[0], SEA[2])):
        m = wave(size, size * top, size * length, size * height, phase)
        pixel.paint(img, m, crest)
        pixel.paint(img, m & pixel.shift(m, 0, 1), body)
    return img


def main() -> None:
    size = 72
    back = background(size)
    sun = emblem.draw(size, 9.0)
    pixel.save(back, "icons/adaptive_background.png", 6)
    pixel.save(sun, "icons/adaptive_foreground.png", 6)
    # The single-color version for themed icons.
    mono = pixel.new(size, size)
    pixel.paint(mono, sun[..., 3] > 0, "#ffffff")
    gem_ring = pixel.disc(size, size, 36, 36, 9.0 * 0.78) & ~pixel.disc(size, size, 36, 36, 9.0 * 0.58)
    mono[gem_ring] = 0
    pixel.save(mono, "icons/adaptive_monochrome.png", 6)
    # The square icon for old launchers and the desktop window: the middle of the same picture.
    whole = back.copy()
    pixel.over(whole, sun)
    crop = whole[12:60, 12:60].copy()
    corner = np.ones((48, 48), bool)
    for dy, cut in enumerate((5, 3, 2, 1, 1)):
        for row in (dy, 47 - dy):
            corner[row, :cut] = False
            corner[row, 48 - cut:] = False
    crop[~corner] = 0
    pixel.save(crop, "icons/icon_192.png", 4)
    print("icons written")


if __name__ == "__main__":
    main()
