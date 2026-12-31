"""Draws the keys of the lock in Glasswater's test vault: brass, green glass, and eight half pictures.

Frames are 24x24. Rows: the key plain, chosen (pressed in, its glass dark) and matched (it stays down, its rim
has turned to gold and its four studs shine); then sign 1 to 8, each dark, for a plain key, and lit, for the
other two. A sign lies on its key without any shift: a lit one already sits a pixel lower.
"""

from __future__ import annotations

import json

import numpy as np

import palette
import pixel
import tidewright_signs as signs
from palette import RAMPS

N = 24


def rounded(x0: int, y0: int, x1: int, y1: int, cut: int) -> np.ndarray:
    """A box with its corners cut in steps."""
    yy, xx = np.mgrid[0:N, 0:N]
    side = np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)) >= 0
    corner = np.minimum(xx - x0, x1 - xx) + np.minimum(yy - y0, y1 - yy) >= cut
    return side & corner


def key(state: str) -> np.ndarray:
    img = pixel.new(N, N)
    brass, glass, floor = RAMPS["crown_brass"], RAMPS["dome_glass"], RAMPS["lit_floor"]
    down = state != "plain"
    pixel.paint(img, rounded(0, 0, 23, 23, 3), brass[0])
    top, low = (1, 22) if down else (0, 20)  # a key that is not pressed shows its front below
    if down:
        pixel.paint(img, rounded(1, 1, 22, 22, 3), palette.mix(brass[0], brass[1], 0.35))
    else:
        pixel.paint(img, rounded(1, 3, 22, 22, 3), brass[1])
    plate = rounded(1, top + 1, 22, low, 3)
    rim = {"plain": (brass[1], brass[2], brass[3]), "chosen": (brass[0], brass[1], brass[2]), "matched": (brass[2], brass[3], brass[4])}[state]
    pixel.paint(img, plate, rim[1])
    pixel.paint(img, plate & ~pixel.shift(plate, 1, 1), rim[2])
    pixel.paint(img, plate & ~pixel.shift(plate, -1, -1), rim[0])
    y0 = top + 3
    pane = rounded(4, y0, 19, y0 + 15, 2)
    pixel.paint(img, pixel.grow(pane) & ~pane, RAMPS["crystal"][2] if state == "chosen" else brass[0])
    yy, xx = np.mgrid[0:N, 0:N]
    if state == "plain":
        pixel.paint(img, pane, glass[3])
        pixel.paint(img, pane & ((xx + yy - y0 == 6) | (xx + yy - y0 == 8)), glass[4])
        pixel.paint(img, pane & ~pixel.shift(pane, -1, -1), glass[2])
    else:
        pixel.paint(img, pane, floor[1] if state == "chosen" else palette.mix(floor[1], floor[2], 0.7))
        pixel.paint(img, pane & ~pixel.shift(pane, 1, 1), floor[0])
        pixel.paint(img, pane & ~pixel.shift(pane, -1, -1), floor[2] if state == "chosen" else floor[3])
    for x, y in ((3, 4 + down), (20, 4 + down), (3, 17 + down * 2), (20, 17 + down * 2)):  # studs
        if state == "matched":
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pixel.put(img, x + dx, y + dy, RAMPS["crystal"][2])
            pixel.put(img, x, y, "#ffffff")
        else:
            pixel.put(img, x, y, brass[0])
    return img


def sign(number: int, lit: bool) -> np.ndarray:
    img = pixel.new(N, N)
    half = signs.half(number)
    x0, y0 = 6, 4 + lit
    mask = np.zeros((N, N), bool)
    mask[y0:y0 + 14, x0:x0 + 12] = half
    if lit:
        glow = RAMPS["crystal"]
        pixel.paint(img, pixel.grow(mask) & ~mask, glow[0])
        pixel.paint(img, mask, glow[4])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 1) & ~pixel.shift(mask, 1, 0), glow[3])
    else:  # cut into the glass
        pixel.paint(img, pixel.shift(mask, 1, 1) & ~mask, RAMPS["dome_glass"][4])
        pixel.paint(img, mask, RAMPS["dome_glass"][0])
    return img


def main() -> None:
    rows = [[key(state)] for state in ("plain", "chosen", "matched")] + [[sign(n, False), sign(n, True)] for n in range(1, 9)]
    pixel.save(pixel.sheet(rows, 2), "ui/keypad.png")
    states = ["plain", "chosen", "matched"] + [f"sign_{n}" for n in range(1, 9)]
    (pixel.ASSETS / "ui/keypad.json").write_text(json.dumps({"frame": [N, N], "states": states}) + "\n")
    print("keypad: 3 keys, 8 signs")


if __name__ == "__main__":
    main()
