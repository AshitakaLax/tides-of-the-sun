"""The gauge of a held breath: a tube of brass and glass with air in it, as divers wear one on their arm. Two rows of
96x16: empty and full.

The game shows the full row from the left as far as there is air, so the brass is the same in both rows, and a cut at
any column fits. A pale line around it keeps it readable on dark water, a dark one on pale sand.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
from make_ui import LINE

R = palette.RAMPS
W, H = 96, 16
FIRST, LAST = 13, 82  # the columns of the glass
BUBBLES = (18, 27, 35, 44, 53, 61, 70, 78)  # their middles, large ones and small ones
LARGE = (4, 3, 4, 4, 3, 4, 4, 3)


def round_box(x0: int, y0: int, x1: int, y1: int) -> np.ndarray:
    """A box from x0 to x1 with its corners taken off."""
    mask = np.zeros((H, W), bool)
    mask[y0:y1 + 1, x0:x1 + 1] = True
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        mask[y, x] = False
    return mask


def gauge(full: bool) -> np.ndarray:
    img = pixel.new(W, H)
    brass = R["brass"]
    tube = round_box(8, 2, W - 9, 13)
    caps = round_box(3, 1, 13, 14) | round_box(W - 14, 1, W - 4, 14)
    valve = round_box(0, 5, 4, 10) | round_box(W - 5, 5, W - 1, 10)
    whole = tube | caps | valve
    pixel.paint(img, whole, LINE)
    inner = ~pixel.grow(~whole)
    pixel.paint(img, inner, brass[2])
    pixel.paint(img, inner & ~pixel.shift(inner, 0, 1), brass[4])
    pixel.paint(img, inner & ~pixel.shift(inner, 0, -1), brass[1])
    for x in (12, W - 13):  # where the caps are screwed on
        pixel.rect(img, x, 2, 1, 12, brass[0])
    for x in (5, 8, W - 9, W - 6):  # their grooves
        pixel.rect(img, x, 3, 1, 10, brass[1])
        pixel.rect(img, x - 1, 3, 1, 10, brass[3])
    # the glass
    pixel.rect(img, FIRST, 4, LAST - FIRST + 1, 8, LINE)
    water = ["#0d1c40", "#14284f", "#1d3a68"]
    air = [R["lagoon"][1], R["lagoon"][2], R["lagoon"][3], "#eafcf6"]
    glass = (FIRST, 5, LAST - FIRST + 1, 6)
    pixel.rect(img, *glass, air[1] if full else water[0])
    if full:
        pixel.rect(img, FIRST, 5, LAST - FIRST + 1, 1, air[2])
        pixel.rect(img, FIRST, 10, LAST - FIRST + 1, 1, air[0])
    yy, xx = np.mgrid[0:H, 0:W]
    for x, size in zip(BUBBLES, LARGE):
        r = size - 0.6
        ball = ((xx + 0.5 - x) ** 2 + (yy + 0.5 - 8) ** 2 <= r * r) & (yy >= 5) & (yy <= 10)
        edge = ball & pixel.grow(~ball)
        if full:
            pixel.paint(img, ball, air[3])
            pixel.paint(img, ball & ~pixel.shift(ball, -1, -1), air[2])
            pixel.put(img, x - 1, 6, "#ffffff")
        else:  # where it was
            pixel.paint(img, edge & ((xx + yy) % 2 == 0), water[2])
    return img


def main() -> None:
    pixel.save(pixel.sheet([[gauge(False)], [gauge(True)]], 1), "ui/air_gauge.png")


if __name__ == "__main__":
    main()
