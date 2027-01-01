"""Tiles and objects for the Starlight Shoals outdoors: the Star Flats, Tower Row and the Glass Grotto. The layout is in
docs/ASSET_LAYOUT.md. The ground is in shoals_ground.py, everything that lies or stands on it in the other shoals_*.py
beside it.
"""

from __future__ import annotations

import numpy as np

import pixel
import shoals_grotto as grotto
import shoals_ground as land
import shoals_sky as sky
import shoals_things as things
import shoals_towers as towers
from city_sheet import CityPage
from tiles import T

COLUMNS = 32


class ShoalsPage(CityPage):
    def waves(self, name: str, looks: list[list[np.ndarray]]) -> None:
        """Water with several looks, each with its four frames beside it."""
        self.new_row()
        at = self._place(np.hstack([one for look in looks for one in look]))
        self.info["tiles"][name] = {"at": at, "count": len(looks), "frames": len(looks[0])}
        self.new_row()

    def _pack(self) -> None:
        """Water in four frames needs many tiles. So that the sheet stays short enough for a phone, it is twice as wide as
        the others: the ground is on the left, the objects are beside it and below it."""
        if self.x:
            self.new_row()
        ground = np.vstack(self.rows)
        taken = np.zeros((1024, COLUMNS), bool)
        taken[:len(self.rows), :16] = True
        board = pixel.new(COLUMNS * T, 1024 * T)
        pixel.over(board, ground)
        for name, img in sorted(self.loose, key=lambda one: (-one[1].shape[0], -one[1].shape[1], one[0])):
            h, w = img.shape[0] // T, img.shape[1] // T
            assert w <= COLUMNS and img.shape[0] % T == 0 and img.shape[1] % T == 0, name
            y, x = next((y, x) for y in range(1024) for x in range(COLUMNS + 1 - w) if not taken[y:y + h, x:x + w].any())
            taken[y:y + h, x:x + w] = True
            self.info["objects"][name]["at"] = [x, y]
            pixel.over(board, img, x * T, y * T)
        deep = int(np.nonzero(taken.any(axis=1))[0][-1]) + 1
        self.rows = [board[y:y + T] for y in range(0, deep * T, T)]


def build() -> ShoalsPage:
    page = ShoalsPage()
    land.add_to(page)
    sky.add_to(page)
    things.add_to(page)
    towers.add_to(page)
    grotto.add_to(page)
    return page


if __name__ == "__main__":
    build().save("starlight_shoals")
