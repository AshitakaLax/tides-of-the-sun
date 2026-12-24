"""Draws the tram of Brass Quay for scenes: 64x40, one row that runs and one that is stuck.

It is the same car that stands in the streets as the object `tram` of the city's tile sheet.
"""

from __future__ import annotations

import json

import city_market as market
import pixel

STATES = ["run", "stuck"]
TOP = 7  # the sheet's tram has two tiles and a half of car, and only air and a wisp of steam above


def main() -> None:
    rows = [[market.tram(state, frame)[TOP:TOP + 40] for frame in range(4)] for state in STATES]
    pixel.save(pixel.sheet(rows, 4), "props/tram.png")
    (pixel.ASSETS / "props/tram.json").write_text(json.dumps({"frame": [64, 40], "states": STATES}) + "\n")
    print("tram: 2 states of 4 frames")


if __name__ == "__main__":
    main()
