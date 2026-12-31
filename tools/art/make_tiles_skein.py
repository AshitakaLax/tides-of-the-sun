"""Tiles and objects for Skein, a village hung in the air between three old relay towers, and for the relay on top of it.

The ground is in `skein_ground.py`, the towers in `skein_masts.py`, the lines and all ropes in `skein_lines.py`, houses in
`skein_houses.py`, what people own in `skein_things.py`, and the lagoon far below in `skein_sea.py`. `pier`, `deck`, `floor`
and `rug` are the same planks at four heights, from the highest to the lowest.
"""

from __future__ import annotations

import numpy as np

import skein_ground as land
from city_sheet import CityPage


def grounds(page: CityPage) -> None:
    page.info["tiles"]["pit"] = {"at": page._place(np.hstack([land.far_sea(v, f) for v in range(4) for f in range(4)])), "count": 4, "frames": 4}
    page.new_row()
    for name, height in land.DECKS.items():
        page.ground(name, land.deck(height))
    page.ground("grating", [land.net(v) for v in range(2)])
    page.ground("ladder", [land.rungs()])
    page.new_row()
    page.animated("deep", [land.lagoon(f) for f in range(4)])
    page.animated("shallow", [land.shoal(f) for f in range(4)])
    for name, height in land.DECKS.items():
        page.edge(name + "/pit", land.deck_rim(height))
    page.edge("grating/pit", land.net_rim)
    page.edge("shallow/deep", land.shoal_rim, 4)


if __name__ == "__main__":
    sheet = CityPage()
    grounds(sheet)
    sheet.save("skein")
