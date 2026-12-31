"""Draws assets/effects/weather_petals.png: petals of bougainvillea, and now and then a leaf, on the wind of
Crownhaven. Six pictures of 8x8 show one of them turning over. Each row is another color.

    python tools/art/make_weather_petals.py
"""

from __future__ import annotations

import json

import palette
import pixel

OUT = "effects/weather_petals"
# A petal from the front, tilting, on its edge, and again from behind. s is its shade, b its base, l its light.
TURN = [
    ["........", "...ll...", "..lbbl..", "..bbbb..", "..bbss..", "...ss...", "........", "........"],
    ["........", "........", "..llb...", ".lbbbb..", "..bbbs..", "....s...", "........", "........"],
    ["........", "........", "........", "..llbb..", ".bbbss..", "........", "........", "........"],
    ["........", "........", "...ss...", "..sbbb..", "..bbll..", "...l....", "........", "........"],
    ["........", "...ss...", "..sbbs..", "..bbbb..", "..lbbl..", "...ll...", "........", "........"],
    ["........", "........", "....bl..", "...bbl..", "..sbb...", "..ss....", "........", "........"],
]
COLORS = [("bougainvillea", 1), ("bougainvillea", 2), ("palace_garden", 1)]


def main() -> None:
    sheet = pixel.new(8 * len(TURN), 8 * len(COLORS))
    for row, (ramp, first) in enumerate(COLORS):
        shades = dict(zip("sbl", palette.RAMPS[ramp][first:first + 3]))
        for column, grid in enumerate(TURN):
            for y, line in enumerate(grid):
                for x, mark in enumerate(line):
                    if mark != ".":
                        pixel.put(sheet, column * 8 + x, row * 8 + y, shades[mark])
    pixel.save(sheet, OUT + ".png")
    (pixel.ASSETS / (OUT + ".json")).write_text(json.dumps({"frame": [8, 8]}) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
