"""Tiles and objects for Prism Deep under the Starlight Shoals. The layout is in docs/ASSET_LAYOUT.md."""

from __future__ import annotations

import numpy as np

import prism_ground as land
import prism_life as life
import prism_light as light
from make_tiles_temple import Packed


class Sorted(Packed):
    """Places the big pictures first and the small ones into the gaps. The list of objects keeps the order of the calls."""

    def __init__(self) -> None:
        super().__init__()
        self.waiting: dict[str, tuple] = {}

    def thing(self, name: str, pictures, states: list[str] | None = None) -> None:
        self.waiting[name] = ([[pictures]] if isinstance(pictures, np.ndarray) else pictures, states)
        self.info["objects"][name] = {}

    def place_all(self) -> None:
        def size(name: str) -> tuple[int, int]:
            rows = self.waiting[name][0]
            h, w = rows[0][0].shape[:2]
            return -w * len(rows[0]), -h * len(rows)
        for name in sorted(self.waiting, key=size):
            notes = self.info["objects"][name]
            super().thing(name, *self.waiting[name])
            self.info["objects"][name] |= notes


def build() -> Sorted:
    page = Sorted()
    land.add_to(page)
    page.new_row()
    page.packing = True
    life.add_to(page)
    light.add_to(page)
    page.place_all()
    return page


if __name__ == "__main__":
    build().save("prism_deep")
