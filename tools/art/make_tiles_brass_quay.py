"""Tiles and objects for Brass Quay: streets, tall houses, the market, the harbor and the neon."""

from __future__ import annotations

import city_ground as streets
import city_harbor as harbor
import city_houses as houses
import ground
from city_sheet import CityPage
from townhouses import both


def grounds(page: CityPage) -> None:
    page.animated("deep", [streets.harbor(f) for f in range(4)])
    page.ground("cobble", [streets.setts(v) for v in range(4)])
    page.ground("paving", [streets.slabs(v) for v in range(4)])
    page.ground("pier", [streets.boards(v) for v in range(3)])
    page.new_row()
    page.ground("terrace", [streets.flags(v) for v in range(2)])
    page.ground("terrace_face", [streets.blocks(v, False) for v in range(4)])
    page.ground("terrace_foot", [streets.blocks(v, True) for v in range(4)])
    page.ground("stairs", [streets.treads(v) for v in range(2)])
    page.ground("grass", ground.GRASS)
    for under in ("cobble", "paving", "pier", "grass", "deep"):
        page.edge("terrace/" + under, streets.parapet(under))
    page.same_edge("terrace/stairs", "terrace/cobble")
    page.edge("cobble/deep", streets.quay_rim)
    page.edge("pier/deep", streets.wharf_rim)
    page.edge("pier/cobble", streets.sill)
    page.edge("paving/cobble", streets.square_edge)
    page.edge("grass/cobble", streets.garden("cobble"))
    page.edge("grass/paving", streets.garden("paving"))
    page.edge("stairs/terrace", streets.stair_side)
    page.edge("stairs/deep", streets.stair_in_water, 4)


def waterfront(page: CityPage) -> None:
    page.new_row()
    page.thing("tall_ship", [[harbor.tall_ship()]])
    page.new_row()
    page.thing("crane", harbor.crane(True))
    page.thing("crane_left", harbor.crane(False))
    page.new_row()
    page.thing("crane_gear", [[harbor.crane_gear(f, True) for f in range(4)]])
    page.thing("memorial", harbor.memorial())
    page.new_row()
    page.thing("crane_gear_left", [[harbor.crane_gear(f, False) for f in range(4)]])
    page.new_row()
    page.thing("fishing_boat", [[harbor.fishing_boat(f) for f in range(3)]])
    page.new_row()
    page.thing("rowboat", [[harbor.rowboat(ramp, load, f) for f in range(4)]
                           for ramp, load in (("wall_coral", "oars"), ("wall_mint", "flowers"), ("blue", "pots"))], ["oars", "flowers", "pots"])
    page.new_row()
    page.thing("quay_wall", [[harbor.quay_wall(f) for f in range(4)]])
    page.new_row()
    page.thing("gutter", [[harbor.gutter_across(r, f) for f in range(4)] for r in harbor.DYES.values()], list(harbor.DYES))
    page.new_row()
    page.thing("dye_in_water", [[harbor.dye_in_water(f) for f in range(4)]])
    page.new_row()
    page.thing("gutter_down", [[harbor.gutter_down(r, f) for f in range(4)] for r in harbor.DYES.values()], list(harbor.DYES))
    page.thing("spout", [[harbor.spout(r, f) for f in range(4)] for r in harbor.DYES.values()], list(harbor.DYES))
    page.thing("hoist", harbor.hoist())
    page.thing("skiff", harbor.city_skiff())
    page.new_row()
    page.thing("pier_posts", [[harbor.pier_posts(f) for f in range(4)]])


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    for name, paint in (houses.HOMES | houses.PUBLIC).items():
        day, lights = both(paint)
        page.thing(name, day)
        page.light(name + "_lit", lights)
    waterfront(page)
    return page


if __name__ == "__main__":
    build().save("brass_quay")
