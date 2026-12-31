"""Tiles and objects for Driftlight, the village of rafts, and for its long dock.

Lanterns are what the village is about. A lantern object has the states `flat` (folded, not up yet), `gold` and
`pastel` (paper by day), `red`, and `taken_in`. What shines is an object of its own (`"glow": true`) that a map lays
over it at night: `lantern_string` and `lantern_string_glow:gold`. Nothing here is red but the lanterns of one night.
There are so many of them that they have a sheet of their own, `driftlight_lanterns`: a phone may refuse a picture
that is taller than 4096 pixels.
"""

from __future__ import annotations

import driftlight_ground as under
import driftlight_houses as houses
import driftlight_lanterns as light
from city_sheet import CityPage


def grounds(page: CityPage) -> None:
    page.animated("deep", [under.lagoon(f) for f in range(4)])
    page.animated("pool", [under.eye(f) for f in range(4)])
    page.animated("shallow", [under.shoal(f) for f in range(4)])
    page.ground("sand", [under.sand(v) for v in range(3)])
    page.new_row()
    page.ground("floor", [under.swept(v) for v in range(4)])
    page.ground("pier", [under.rough(v) for v in range(3)])
    page.ground("deck", [under.logs(v) for v in range(4)])
    page.ground("grass", [under.greens(v) for v in range(4)])
    page.new_row()
    page.ground("stairs", [under.treads(v) for v in range(2)])
    page.ground("ladder", [under.ladder()])
    page.edge("shallow/deep", under.shoal_rim, 4)
    page.edge("sand/shallow", under.beach, 4)
    page.edge("pool/deep", under.drop_off, 2)
    for kind in under.BOARDS:
        for water in ("deep", "pool"):
            page.edge(f"{kind}/{water}", under.raft_rim(kind, water), 2)
        page.edge("grass/" + kind, under.bed(kind))
    for kind, other in (("pier", "floor"), ("pier", "deck"), ("deck", "floor")):
        page.edge(f"{kind}/{other}", under.seam(kind, other), 2)


def on_the_rafts(page: CityPage) -> None:
    for way, across in (("across", True), ("down", False)):
        page.thing("gangplank_" + way, [[under.gangplank(across, f) for f in range(4)]])
        page.thing(f"gangplank_{way}_long", [[under.gangplank(across, f, 2) for f in range(4)]])
    page.thing("quiet_boards", under.quiet_boards(8, 4))
    page.thing("second_rope", under.second_rope(True))
    page.thing("second_rope_down", under.second_rope(False))


def village(page: CityPage) -> None:
    for name, build_house in houses.LARGE.items():
        house = build_house()
        page.thing(name, house.picture)
        page.light(name + "_light", house.glow)
    for name, build_house in houses.HOMES.items():
        house = build_house()
        page.thing(name, [[house.picture], [houses.drained(house.picture)]], ["plain", "quiet"])
        page.light(name + "_light", house.glow)


PAPER = ["flat", "gold", "pastel", "red", "taken_in"]
LIGHTS = ["weak", "gold", "pastel", "red"]


def lanterns(page: CityPage) -> None:
    """Every lantern stands on the sheet twice: as paper in all its states, and as light alone."""
    for name, columns, beats in (("lantern_string", 6, 2), ("lantern_eaves", 3, 4)):
        page.thing(name, [[light.string(columns, s)] for s in PAPER], PAPER)
        page.light(name + "_glow", [[light.string(columns, s, b * 4 // beats) for b in range(beats)] for s in LIGHTS], LIGHTS)
    for name, paint in (("lantern_pole", light.pole), ("lantern_tree", light.tree)):
        page.thing(name, [[paint(s)] for s in PAPER], PAPER)
        page.light(name + "_glow", [[paint(s, b) for b in range(4)] for s in LIGHTS], LIGHTS)
    dock = [s for s in PAPER if s != "pastel"]
    shine = [s for s in LIGHTS if s != "pastel"]
    for name, right in (("dock_lamp", False), ("dock_lamp_right", True)):
        page.thing(name, [[light.dock_lamp(right, s)] for s in dock], dock)
        page.light(name + "_glow", [[light.dock_lamp(right, s, b) for b in range(4)] for s in shine], shine)
    page.light("dock_light", [[light.dock_light(s)] for s in shine], shine)
    page.light("light_pool", [[light.pool_of_light(s)] for s in shine], shine)
    page.light("lamp_shine", [[light.shine_on_water(s, f) for f in range(4)] for s in shine], shine)
    page.thing("blank_lantern", light.blank(False))
    page.light("blank_lantern_light", [[light.blank(True, f) for f in range(4)]])
    floats = ["weak", "gold", "pastel", "cool", "red"]
    page.light("water_lanterns", [[light.afloat(s, f) for f in range(4)] for s in floats], floats)
    page.light("stars_on_water", [[light.stars_on_water(k, f) for f in range(4)] for k in range(3)], ["one", "two", "three"])
    page.light("plankton", [[light.plankton(f) for f in range(4)]])


def build() -> dict[str, CityPage]:
    pages = {"driftlight": CityPage(), "driftlight_lanterns": CityPage()}
    grounds(pages["driftlight"])
    on_the_rafts(pages["driftlight"])
    village(pages["driftlight"])
    lanterns(pages["driftlight_lanterns"])
    return pages


if __name__ == "__main__":
    for family, sheet in build().items():
        sheet.save(family)
