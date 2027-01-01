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
import driftlight_things as things
from city_sheet import CityPage
from make_tiles_gullrest import gangway
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest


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
        houses.spill(house)
        page.thing(name, house.picture)
        page.light(name + "_light", house.glow)
    for name, build_house in houses.HOMES.items():
        house = build_house()
        houses.spill(house)
        page.thing(name, [[house.picture], [houses.drained(house.picture)]], ["plain", "quiet"])
        page.light(name + "_light", house.glow)


def life(page: CityPage) -> None:
    """What people have built, planted, moored and hung up."""
    show = things.stage()
    page.thing("stage", show.picture)
    page.light("stage_light", show.glow)
    page.thing("quartet", [[things.quartet(True, f) for f in range(2)], [things.quartet(False, f) for f in range(2)]], ["play", "still"])
    page.light("quartet_lit", [[houses.by_lamplight(things.quartet(plays, f), (0.90, 0.74, 0.64)) for f in range(2)] for plays in (True, False)], ["play", "still"])
    page.thing("bell_crane", things.bell_crane())
    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.thing("name_board", things.name_board())
    page.thing("garden_cabbages", things.garden(0))
    page.thing("garden_tomatoes", things.garden(1))
    page.thing("boat_bed", things.boat_bed())
    page.thing("tub_tree", things.tub_tree())
    page.thing("hen_coop", things.hen_coop())
    page.thing("hens", [[things.hens(f) for f in range(4)]])
    page.thing("oar_fence", things.oar_fence(0))
    page.thing("oar_fence_2", things.oar_fence(2))
    page.thing("oar_fence_side", things.oar_fence_side(1))
    for columns in (2, 4):
        page.thing(f"rope_rail_{columns}", things.rope_rail(columns))
    page.thing("rope_rail_side", things.rope_rail_side())
    page.thing("towel_post", things.towel_post())
    page.thing("chime_post", [[things.chime_post(f) for f in range(4)]])
    page.thing("fish_rack", things.fish_rack())
    page.thing("towels", [[things.towels(f) for f in range(3)]])
    page.thing("hammock", [[things.hammock(False)], [things.hammock(True)]], ["empty", "asleep"])
    page.thing("bench", things.bench(False))
    page.thing("bench_back", things.bench(True))
    page.thing("table", [[things.table(f) for f in range(4)]])
    page.thing("signpost", things.signpost())
    page.thing("chalk", things.chalk())
    for name, ramp, seed in (("rowboat", "star_sail_pink", 5), ("rowboat_yellow", "star_sail_yellow", 6), ("rowboat_teal", "paint_teal", 7)):
        page.thing(name, [[things.rowboat(ramp, seed, f) for f in range(4)]])
    page.thing("sailboat", [[things.sailboat(f) for f in range(3)]])
    page.thing("mooring_post", [[things.mooring_post(False, f) for f in range(4)]])
    page.thing("mooring_gull", [[things.mooring_post(True, f) for f in range(4)]])
    page.thing("bollard", things.bollard())
    page.thing("crates", things.crates(0))
    page.thing("barrels", things.crates(1))
    page.thing("rope_coil", things.rope_coil())
    page.thing("fishing_spot", [[things.fishing_spot(f) for f in range(4)]])
    page.thing("dock_sign", things.dock_sign())
    page.thing("gangway", gangway())
    page.light("south_glow", [[things.south_glow(0)], [things.south_glow(1)]], ["one", "two"])


PAPER = ["flat", "gold", "pastel", "red", "taken_in"]
LIGHTS = ["weak", "gold", "pastel", "red"]


def festival(page: CityPage) -> None:
    """The stall with towels, which is always there, and what else is there on Lantern Night."""
    for kind in ("towels", "sweets", "names", "rings"):
        booth = things.stall(kind)
        page.thing("stall_" + kind, booth.picture)
        page.light(f"stall_{kind}_light", booth.glow)
    page.thing("names_line", [[things.names_line(f) for f in range(3)]])
    page.thing("garland", things.garland())
    page.thing("pennants", [[things.pennants(f) for f in range(2)]])


def lanterns(page: CityPage) -> None:
    """Every lantern stands on the sheet twice: as paper in all its states, and as light alone."""
    page.thing("mast", light.mast())
    for name, columns in (("lantern_string", 6), ("lantern_string_long", 8)):
        page.thing(name, [[light.string(columns, s)] for s in PAPER], PAPER)
        page.light(name + "_glow", [[light.string(columns, s, b) for b in (0, 2)] for s in LIGHTS], LIGHTS)
    for name, tall in (("lantern_eaves", 3), ("lantern_eaves_high", 5)):
        page.thing(name, [[light.eaves(tall, s)] for s in PAPER], PAPER)
        page.light(name + "_glow", [[light.eaves(tall, s, b) for b in range(4)] for s in LIGHTS], LIGHTS)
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
    page.light("light_wide", [[light.pool_of_light(s, 9, 5)] for s in shine[1:]], shine[1:])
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
    life(pages["driftlight"])
    lanterns(pages["driftlight_lanterns"])
    festival(pages["driftlight_lanterns"])
    return pages


if __name__ == "__main__":
    for family, sheet in build().items():
        sheet.save(family)
