"""The gauge of a Sea-Sync: a trough between two ropes that fills with sea water, tied at both ends, because it
takes two to fill it. Three rows of 96x16: empty, full, and the flash of a gauge that is ready.

The game shows the full row from the left as far as it is filled, so ropes and knots are the same pixels in the first
two rows and a cut at any column fits.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from make_ui import LINE

R = palette.RAMPS
W, H = 96, 16
LEFT, RIGHT = 9, 87  # the water runs on under the knots; columns 16 to 79 are seen
TOP, LOW = 5, 10  # its first and last row


def rope(img: np.ndarray, y: int, shades: list[str]) -> None:
    ink = dict(zip("abcd", shades))
    for x in range(4, W - 4):
        pixel.put(img, x, y, ink["dcb"[x % 3]])
        pixel.put(img, x, y + 1, ink["cba"[(x + 1) % 3]])


def knot(img: np.ndarray, x: int, shades: list[str], bead: list[str]) -> None:
    """A rope wound around a glass bead: one end is his, the other is hers."""
    disc = pixel.disc(W, H, x, 8, 7.4)
    pixel.paint(img, disc, LINE)
    yy, xx = np.mgrid[0:H, 0:W]
    ring = pixel.disc(W, H, x, 8, 6.4)
    turn = np.floor((steady.arctan2(yy + 0.5 - 8, xx + 0.5 - x) / (2 * np.pi) + 0.02) * 12 * 3) % 3
    for k, shade in enumerate((shades[3], shades[2], shades[1])):
        pixel.paint(img, ring & (turn == k), shade)
    pixel.paint(img, ring & ~pixel.shift(ring, -1, -1) & (xx + yy > x + 8), shades[1])
    pixel.paint(img, pixel.disc(W, H, x, 8, 4.4), LINE)
    glass = pixel.disc(W, H, x, 8, 3.4)
    pixel.paint(img, glass, bead[2])
    pixel.paint(img, glass & (xx + yy > x + 9), bead[1])
    pixel.paint(img, pixel.disc(W, H, x - 0.6, 7.4, 1.8), bead[3])
    pixel.put(img, x - 2, 6, "#ffffff")


def swell_line(x: int) -> int:
    """The top of the water: a crest every thirteen pixels that leans to the right."""
    t = (x - LEFT) % 13
    return (1, 1, 0, 0, 0, 1, 1, 2, 2, 2, 2, 2, 1)[t]


def gauge(state: str) -> np.ndarray:
    img = pixel.new(W, H)
    shades = R["brass"][1:] if state == "flash" else [R["canvas"][0], R["canvas"][1], R["canvas"][2], R["canvas"][3]]
    pixel.rect(img, 4, 1, W - 8, 14, LINE)
    pixel.rect(img, LEFT - 2, TOP, RIGHT - LEFT + 4, LOW - TOP + 1, "#1d3463")
    pixel.rect(img, LEFT - 2, TOP, RIGHT - LEFT + 4, 1, "#0f1b3a")
    if state == "empty":  # still, dark water
        for x in range(LEFT, RIGHT):
            if swell_line(x) == 0:
                pixel.put(img, x, LOW - 1, "#2a4a80")
    else:
        sea = [R["tide"][1], R["tide"][2], R["tide"][3], R["tide"][4]] if state == "full" else [R["amber"][2], R["amber"][3], R["brass"][4], "#ffffff"]
        for x in range(LEFT - 2, RIGHT + 2):
            top = TOP + swell_line(x)
            pixel.rect(img, x, top, 1, LOW - top + 1, sea[1])
            pixel.put(img, x, top, sea[3])
            pixel.put(img, x, top + 1, sea[2])
            if (x - LEFT) % 13 in (5, 6, 7):  # the shade under a crest
                pixel.put(img, x, top + 2, sea[0])
            pixel.put(img, x, LOW, sea[0])
            if (x * 5) % 13 < 3:
                pixel.put(img, x, LOW - 1, sea[0])
            if (x * 7 + 3) % 26 == 0:
                pixel.put(img, x, LOW - 3, sea[3])
    rope(img, TOP - 3, shades)
    rope(img, LOW + 2, shades)
    knot(img, 8, shades, R["coral_pink"] if state != "flash" else [R["amber"][1], R["amber"][2], R["amber"][3], R["amber"][4]])
    knot(img, W - 8, shades, R["lantern_blue"] if state != "flash" else [R["amber"][1], R["amber"][2], R["amber"][3], R["amber"][4]])
    return img


def main() -> None:
    pixel.save(np.vstack([gauge("empty"), gauge("full"), gauge("flash")]), "ui/sync_gauge.png")


if __name__ == "__main__":
    main()
