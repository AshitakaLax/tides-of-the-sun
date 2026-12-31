"""Tiles and objects for Prism Deep under the Starlight Shoals. The layout is in docs/ASSET_LAYOUT.md."""

from __future__ import annotations

import numpy as np

import prism_ground as land
import prism_hall as hall
import prism_life as life
import prism_light as light
import prism_well as well
from make_tiles_temple import Packed

COLORS = 248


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

    def save(self, name: str) -> None:
        """A sheet holds 256 colors. The rarest ones give way to what is nearest to them."""
        sheet = np.vstack(self.rows)
        shades, counts = np.unique(sheet.reshape(-1, 4), axis=0, return_counts=True)
        solid = [(int(n), tuple(int(v) for v in c)) for c, n in zip(shades, counts) if c[3]]
        solid.sort()
        for i in range(max(0, len(solid) - COLORS)):
            rare = solid[i][1]
            near = min((sum((a - b) ** 2 for a, b in zip(rare, c)), c) for _, c in solid[i + 1:])[1]
            sheet[(sheet == np.array(rare)).all(axis=2)] = near
        self.rows = np.split(sheet, len(self.rows))
        super().save(name)


def build() -> Sorted:
    page = Sorted()
    land.add_to(page)
    page.new_row()
    page.packing = True
    life.add_to(page)
    light.add_to(page)
    hall.add_to(page)
    well.add_to(page)
    page.place_all()
    return page


if __name__ == "__main__":
    build().save("prism_deep")
