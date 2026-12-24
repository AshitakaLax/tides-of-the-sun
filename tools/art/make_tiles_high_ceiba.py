"""Tiles and objects for High Ceiba and the Old Waterworks beneath it. The layout is in docs/ASSET_LAYOUT.md."""

from __future__ import annotations

import ceiba_ground as land
import ceiba_houses as houses
import ceiba_things as things
import ceiba_tree as tree
import ceiba_waterworks as works
from city_sheet import CityPage
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest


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


def village(page: CityPage) -> None:
    page.thing("ceiba", tree.ceiba())
    page.thing("crown_left", tree.crown_left())
    page.thing("crown_right", tree.crown_right())
    page.thing("tuft_a", tree.tuft(0))
    page.thing("tuft_b", tree.tuft(1))
    page.thing("gallery", tree.gallery())
    page.thing("gallery_front", tree.gallery_front())
    page.thing("ladder_up", tree.ladder_up())
    page.thing("root_lamp", tree.root_lamp(False))
    page.light("root_lamp_light", [[tree.root_lamp(True, f) for f in range(4)]])
    page.thing("low_root", tree.low_root())
    page.light("low_root_light", [[tree.low_root_light(f) for f in range(4)]])
    page.thing("hammock_orchid", [[tree.hammock("orchid", f) for f in range(4)]])
    page.thing("hammock_moss", [[tree.hammock("mossy", f) for f in range(4)]])
    page.thing("leaf_fall", tree.leaf_fall())
    page.thing("floss_heap", tree.floss_heap())
    for name in ("house_orchid", "house_moss", "house_tall", "house_round", "house_garden", "keepers_hall", "lift_house", "loom"):
        page.thing(name, getattr(houses, name)())
    page.thing("great_wheel", [[houses.great_wheel(f, turning) for f in range(3)] for turning in (False, True)], ["still", "turning"])
    page.thing("garden_bed", [[things.garden_bed("dry")], [things.garden_bed("green")]], ["dry", "green"])
    page.thing("bean_poles", [[things.bean_poles("dry")], [things.bean_poles("green")]], ["dry", "green"])
    page.thing("runnel", [[things.runnel(state, f) for f in range(4)] for state in ("dry", "green")], ["dry", "green"])
    for name in ("rain_gauge", "seed_trays", "tool_row", "lending_post", "bench", "stool", "telescope", "bell", "ladder_lean", "broom_and_bucket", "jars", "jar_one",
                 "carving_hands", "carving_wheel", "carving_waves", "tree", "bush", "orchid", "flowers", "far_peak"):
        page.thing(name, getattr(things, name)())
    page.thing("laundry", things.laundry(False))
    page.thing("laundry_full", things.laundry(True))
    for i, letter in enumerate("ab"):
        page.thing("fern_" + letter, things.fern(i))
        page.thing("rock_" + letter, things.rock(i))
        page.thing("cloud_bank_" + letter, [[things.cloud_bank(i, 0), things.cloud_bank(i, 2)]])
    page.thing("tall_grass", [[things.blades(f) for f in range(4)]])
    page.thing("cloud_foot", [[things.cloud_foot(f) for f in range(4)]])
    page.thing("aqueduct", works.aqueduct())
    page.thing("culvert", works.culvert())
    page.thing("works_door", works.works_door())
    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])


def waterworks(page: CityPage) -> None:
    page.thing("wood_wheel", [[works.wood_wheel(f, turning) for f in range(3)] for turning in (False, True)], ["still", "turning"])
    page.thing("stone_wheel", [[works.stone_wheel(f, turning) for f in range(3)] for turning in (False, True)], ["still", "turning"])
    page.thing("sluice_gate", [[works.sluice_gate("jammed")], [works.sluice_gate("open")]], ["jammed", "open"])
    page.thing("boulder", works.boulder())
    page.thing("junction", [[works.junction(state, f) for f in (0, 2)] for state in ("tangled", "clear")], ["tangled", "clear"])
    page.light("junction_light", [[works.junction_light(f) for f in range(4)]])
    for shape in ("across", "down", "right_down", "left_down", "right_up", "left_up"):
        page.thing("conduit_" + shape, [[works.conduit(shape, lit)] for lit in (False, True)], ["dark", "lit"])
        page.light("light_" + shape, [[works.conduit(shape, True, True, f) for f in range(4)]])
    page.thing("arch_out", [[works.arch_out(False)], [works.arch_out(True)]], ["dry", "running"])
    page.thing("inflow", [[works.inflow(False)], [works.inflow(True)]], ["dry", "running"])
    page.thing("wall_niche", works.blind_arch(0))
    page.thing("wall_door", works.blind_arch(1))
    for name in ("wall_pipes", "small_bridge", "basin_drained", "rubble", "rota_stone"):
        page.thing(name, getattr(works, name)())
    for i, letter in enumerate("ab"):
        page.thing("moss_wall_" + letter, works.moss_wall(i))
        page.thing("hanging_vines_" + letter, works.hanging_vines(i))
    page.thing("puddle", [[works.puddle(f) for f in range(4)]])
    page.thing("frog", [[works.frog(f) for f in range(4)]])
    page.thing("floor_lamp", works.floor_lamp(False))
    page.light("floor_lamp_light", [[works.floor_lamp(True, f) for f in range(4)]])


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    village(page)
    waterworks(page)
    return page


if __name__ == "__main__":
    build().save("high_ceiba")
