"""Objects of the Causeway, the old white bridge between Kingsreach and Glasswater. Its ground is that of
crownhaven_atoll: a map names both families, that one first. One sheet for everything would be too tall for a phone.
"""

from __future__ import annotations

import reef_bridge as bridge
import reef_things as things
import reef_tramway as tramway
from city_sheet import CityPage


def build() -> CityPage:
    page = CityPage()
    bridge.add_to(page)
    tramway.add_to(page)
    things.add_to(page)
    return page


if __name__ == "__main__":
    build().save("crownhaven_causeway")
