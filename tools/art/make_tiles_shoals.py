"""Tiles and objects for the Starlight Shoals outdoors: the Star Flats, Tower Row and the Glass Grotto. The layout is in
docs/ASSET_LAYOUT.md. The ground is in shoals_ground.py, everything that lies or stands on it in the other shoals_*.py
beside it.
"""

from __future__ import annotations

import numpy as np

import shoals_ground as land
import shoals_sky as sky
from city_sheet import CityPage


class ShoalsPage(CityPage):
    def waves(self, name: str, looks: list[list[np.ndarray]]) -> None:
        """Water with several looks, each with its four frames beside it."""
        self.new_row()
        at = self._place(np.hstack([one for look in looks for one in look]))
        self.info["tiles"][name] = {"at": at, "count": len(looks), "frames": len(looks[0])}
        self.new_row()


def build() -> ShoalsPage:
    page = ShoalsPage()
    land.add_to(page)
    sky.add_to(page)
    return page


if __name__ == "__main__":
    build().save("starlight_shoals")
