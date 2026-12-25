"""Tiles and objects for Fernhollow, the town that was grown as much as built.

The ground is in `fernhollow_ground.py`, houses in `fernhollow_houses.py` and `fernhollow_trees.py`, plants in
`fernhollow_plants.py`, and all else in `fernhollow_things.py`. A light is an object of its own (`"glow": true`) that lies
over its dark lamp or window: `round_house` and `round_house_lit`, `cable_mast` and `cable_mast_light`.
"""

from __future__ import annotations

import fernhollow_ground as land
import fernhollow_houses as houses
import fernhollow_plants as plants
import fernhollow_things as things
import fernhollow_trees as trees
from city_sheet import CityPage
from townhouses import both

MAST = ["sparking", "steady", "chewed"]


def grounds(page: CityPage) -> None:
    page.animated("deep", land.DEEP)
    page.animated("shallow", land.SHALLOW)
    page.new_row()
    page.ground("grass", land.GRASS)
    page.ground("road", land.ROAD)
    page.ground("paving", land.PAVING)
    page.ground("pier", land.BOARDS)
    page.new_row()
    page.ground("cliff", land.ROCKFACE)
    page.ground("cliff_top", land.CLIFF_TOP)
    page.ground("stairs", land.STEPS)
    page.ground("ladder", [land.rungs()])
    page.ground("thicket", land.THICKET)
    page.edge("grass/shallow", land.bank("grass"), 4)
    page.edge("cliff_top/shallow", land.bank("cliff_top"), 4)
    page.same_edge("grass/deep", "grass/shallow")
    page.edge("shallow/deep", land.pool_edge, 4)
    page.edge("road/grass", land.road_in_grass)
    page.edge("paving/grass", land.paving_in_grass)
    page.edge("paving/road", land.paving_on_road)
    page.edge("cliff_top/grass", land.cliff_rim("grass"))
    page.same_edge("cliff_top/cliff", "cliff_top/grass")
    for under in ("grass", "road"):
        page.edge("cliff/" + under, land.cliff_foot(under))
    page.edge("cliff/thicket", land.cliff_foot("thicket"))
    page.same_edge("cliff/shallow", "cliff/grass")
    for under in ("grass", "road", "cliff_top"):
        page.edge("thicket/" + under, land.hedge(under))
    page.edge("thicket/shallow", land.hedge("shallow"), 4)
    page.edge("pier/thicket", land.walk_side)
    for under in ("grass", "shallow", "deep", "cliff", "cliff_top", "road"):
        page.same_edge("pier/" + under, "pier/thicket")
    page.edge("stairs/cliff", land.stair_side)


def growing(page: CityPage) -> None:
    for look, end in enumerate(("", "_b", "_c")):
        page.thing("tree" + end, plants.tree(look))
    for look, end in enumerate(("", "_b")):
        page.thing("fern" + end, plants.fern(look))
        page.thing("bush" + end, plants.bush(look))
        page.thing("orchid" + end, plants.orchid(look))
        page.thing("flowers" + end, plants.flowers(look))
        page.thing("rock" + end, plants.rock(look))
    page.thing("tall_grass", [[plants.tall_grass(f) for f in range(4)]])
    page.thing("fern_curtain", plants.fern_curtain())
    page.thing("great_tree", trees.great_tree())
    page.thing("great_trunk", trees.great_trunk())
    page.thing("swing", trees.swing())
    page.thing("kite_tree", trees.kite_tree())


def buildings(page: CityPage) -> None:
    for name, paint in (houses.HOUSES | trees.TREE_HOUSES).items():
        day, lights = both(paint)
        page.thing(name, day)
        page.light(name + "_lit", lights)
    page.thing("under_deck", trees.under_deck(0))
    page.thing("under_deck_b", trees.under_deck(1))
    page.thing("rope_bridge", trees.rope_bridge())
    page.thing("broken_bridge", trees.broken_bridge())
    for columns in (1, 2, 4):
        page.thing("rope_rail_%d" % columns, trees.rope_rail(columns))


def green(page: CityPage) -> None:
    page.thing("fire_pit", [[things.fire_pit(f) for f in range(4)]])
    page.light("fire_pit_light", [[things.fire_light(f) for f in range(4)]])
    page.thing("long_table", [[things.long_table(False)], [things.long_table(True)]], ["empty", "supper"])
    page.light("candle_light", things.candle_light())
    page.thing("stool", things.stool(0))
    page.thing("stool_b", things.stool(1))
    page.thing("paper_lanterns", things.paper_lanterns(False))
    page.light("paper_lanterns_lit", things.paper_lanterns(True))
    page.thing("string_pole", things.string_pole())
    page.thing("story_stump", things.story_stump())
    page.light("story_stump_light", things.stump_light())


def cables(page: CityPage) -> None:
    page.thing("cable_mast", [[things.cable_mast(state, f) for f in range(4)] for state in MAST], MAST)
    page.light("cable_mast_light", [[things.mast_light(state, f) for f in range(4)] for state in MAST], MAST)
    page.thing("porch_lamp", things.porch_lamp())
    page.light("porch_light", [[things.porch_light(state, f) for f in range(4)] for state in ("flicker", "lit")], ["flicker", "lit"])
    page.light("light_pool", [[things.light_pool("cyan")], [things.light_pool("hearth")]], ["cyan", "hearth"])
    for kind in ("across", "down", "bend_se", "bend_sw", "bend_ne", "bend_nw"):
        page.thing("cable_" + kind, things.cable(kind))
    page.light("cable_spark", [[things.cable_spark(f) for f in range(4)]])
    page.thing("overhead_cable", [[things.overhead("dead")], [things.overhead("live")]], ["dead", "live"])
    page.thing("old_stone", things.old_stone())
    page.light("old_stone_light", things.old_stone_light())
    page.thing("lift_station", [[things.lift_station(False, f) for f in range(4)], [things.lift_station(True, f) for f in range(4)]], ["still", "turning"])


def belongings(page: CityPage) -> None:
    for look, end in enumerate(("", "_b", "_c")):
        page.thing("plant_bed" + end, things.plant_bed(look))
    for name in ("height_chart", "hat_rack", "mango_baskets", "drums", "firewood", "mail_box", "bram_net", "washing", "sign_post", "notice_board", "hammock", "stepping_stones", "bunting"):
        page.thing(name, getattr(things, name)())
    page.thing("puddle", [[things.puddle(f) for f in range(4)]])
    page.thing("waterfall", [[things.waterfall(f) for f in range(4)]])
    page.thing("frog", [[things.frog(f) for f in (0, 0, 1, 0)]])
    page.thing("porch_mat", things.porch_mat(0))
    page.thing("porch_mat_b", things.porch_mat(1))
    page.thing("chest", [[things.chest(False)], [things.chest(True)]], ["closed", "open"])


if __name__ == "__main__":
    sheet = CityPage()
    for fill in (grounds, growing, buildings, green, cables, belongings):
        fill(sheet)
    sheet.save("fernhollow")
