"""Tiles and objects for Prism Deep under the Starlight Shoals. The layout is in docs/ASSET_LAYOUT.md."""

from __future__ import annotations

import prism_ground as land
import prism_life as life
from make_tiles_temple import Packed


def build() -> Packed:
    page = Packed()
    land.add_to(page)
    page.new_row()
    page.packing = True
    life.add_to(page)
    return page


if __name__ == "__main__":
    build().save("prism_deep")
