"""Tiles and objects for High Ceiba and the Old Waterworks beneath it. The layout is in docs/ASSET_LAYOUT.md."""

from __future__ import annotations

import ceiba_ground as land
from city_sheet import CityPage


def grounds(page: CityPage) -> None:
    page.ground("grass", land.GRASS)
    page.ground("road", land.ROAD)
    page.ground("cobble", [land.cobbles(v) for v in range(4)])
    page.ground("paving", [land.slabs(v) for v in range(4)])
    page.new_row()
    page.ground("terrace", [land.crown(v) for v in range(2)])
    page.ground("terrace_face", land.FACES)
    page.ground("terrace_foot", land.FEET)
    page.ground("stairs", [land.treads(v) for v in range(2)])
    page.new_row()
    page.ground("thicket", land.THICKET)
    page.ground("canal", land.BEDS)
    page.ground("canal_rim", [land.RIM])
    page.new_row()
    page.animated("pit", land.CLOUDS)
    page.info["tiles"]["pit"].update(count=4, frames=4)
    page.new_row()
    page.animated("deep", land.DEEP)
    page.animated("shallow", land.SHALLOW)
    for under in ("cobble", "paving", "grass", "pit"):
        page.edge("terrace/" + under, land.parapet(under))
    for other, like in (("stairs", "cobble"), ("canal", "paving"), ("canal_rim", "paving"), ("deep", "paving"), ("road", "grass"), ("thicket", "grass")):
        page.same_edge("terrace/" + other, "terrace/" + like)
    for name in ("cobble", "paving", "grass"):
        page.edge(name + "/pit", land.ledge(name))
    page.edge("grass/cobble", land.turf("cobble"))
    page.edge("grass/paving", land.turf("paving"))
    page.edge("grass/road", land.turf("road"))
    page.edge("paving/cobble", land.square_edge)
    for under in ("grass", "cobble", "pit"):
        page.edge("thicket/" + under, land.jungle(under))
    page.same_edge("thicket/paving", "thicket/cobble")
    page.edge("stairs/terrace", land.stair_side)
    page.edge("stairs/pit", land.stair_in_cloud)
    page.edge("canal_rim/canal", land.rim_by_canal("canal"))
    page.edge("canal_rim/deep", land.rim_by_canal("deep"), 4)
    page.edge("paving/canal_rim", land.joint_by_rim("paving"))
    page.edge("paving/deep", land.basin("paving", "deep"), 4)
    page.edge("paving/shallow", land.basin("paving", "shallow"), 4)


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    return page


if __name__ == "__main__":
    build().save("high_ceiba")
