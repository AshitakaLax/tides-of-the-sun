"""Tiles and objects for Crownhaven Atoll outdoors: Crown Reef, and the ground of the Causeway. The layout is in
docs/ASSET_LAYOUT.md. The objects of the Causeway are made by make_tiles_causeway.py.
The ground is in reef_ground.py, everything that stands on it in the other reef_*.py beside it.
"""

from __future__ import annotations

import numpy as np

import reef_coral as coral
import reef_ground as land
import reef_life as life
import reef_shore as shore
import reef_wreck as wreck
from city_sheet import CityPage


class ReefPage(CityPage):
    def waves(self, name: str, looks: list[list[np.ndarray]]) -> None:
        """Water with several looks, each with its four frames beside it."""
        self.new_row()
        at = self._place(np.hstack([one for look in looks for one in look]))
        self.info["tiles"][name] = {"at": at, "count": len(looks), "frames": len(looks[0])}
        self.new_row()


def build() -> ReefPage:
    page = ReefPage()
    land.add_to(page)
    shore.add_to(page)
    coral.add_to(page)
    wreck.add_to(page)
    life.add_to(page)
    return page


if __name__ == "__main__":
    build().save("crownhaven_atoll")
