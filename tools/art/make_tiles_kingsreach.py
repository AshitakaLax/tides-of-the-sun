"""Tiles and objects for Kingsreach: the Royal Harbor, four terraces, the palace and its garden.

Honey stone, red roofs, blue banners, bougainvillea over every wall. The lamps are crystals in brackets that
were made for torches. A lamp has the states `dark` and `lit`, and its light is an object of its own
(`"glow": true`) that a map lays over the lit one.
"""

from __future__ import annotations

import city_things
import kingsreach_garden as garden
import kingsreach_ground as streets
import kingsreach_harbor as harbor
import kingsreach_houses as houses
import kingsreach_palace as palace
import kingsreach_things as things
import make_tiles_verbena as verbena
from city_sheet import CityPage

FOUR = range(4)


def grounds(page: CityPage) -> None:
    page.animated("deep", streets.DEEP)
    page.animated("shallow", streets.SHALLOW)
    page.ground("grass", streets.GRASS)
    page.ground("road", streets.ROAD)
    page.new_row()
    page.ground("cobble", [streets.setts(v) for v in range(4)])
    page.ground("paving", [streets.flags(v) for v in range(4)])
    page.ground("pier", [streets.boards(v) for v in range(3)])
    page.ground("thicket", streets.THICKET)
    page.new_row()
    page.ground("terrace", [streets.crown(v) for v in range(2)])
    page.ground("terrace_face", streets.FACES)
    page.ground("terrace_foot", streets.FEET)
    page.ground("stairs", [streets.treads(v) for v in range(2)])
    for under in ("cobble", "paving", "grass", "road", "deep"):
        page.edge("terrace/" + under, streets.parapet(under))
    page.same_edge("terrace/stairs", "terrace/cobble")
    page.same_edge("terrace/shallow", "terrace/deep")
    for under in ("cobble", "paving"):
        page.edge("grass/" + under, streets.turf(under))
    for under in ("cobble", "paving", "road", "grass"):
        page.edge("thicket/" + under, streets.hedge(under))
    page.edge("road/grass", streets.path_in_grass)
    page.edge("paving/cobble", streets.curbed("paving", streets.FLAG))
    page.edge("road/cobble", streets.curbed("road", streets.WALL))
    page.same_edge("road/paving", "road/cobble")
    page.edge("cobble/deep", streets.quay_rim("cobble"))
    page.edge("paving/deep", streets.quay_rim("paving"))
    page.edge("pier/deep", streets.wharf_rim)
    page.edge("pier/cobble", streets.sill)
    page.edge("stairs/terrace", streets.stair_side)
    page.edge("stairs/deep", streets.stair_in_water, 4)
    page.edge("shallow/deep", streets.reef_edge, 4)


def buildings(page: CityPage) -> None:
    for name, paint in (houses.HOMES | palace.GREAT).items():
        page.thing(name, paint())


def lights(page: CityPage) -> None:
    page.thing("lamp", [[things.lamp(False)], [things.lamp(True)]], ["dark", "lit"])
    page.light("lamp_light", [[things.lamp_light(f) for f in range(2)]])
    page.thing("wall_lamp", [[things.wall_lamp(False)], [things.wall_lamp(True)]], ["dark", "lit"])
    page.light("wall_light", [[things.wall_light(f) for f in range(2)]])
    page.thing("beacon", [[things.beacon(False)], [things.beacon(True)]], ["dark", "lit"])
    page.light("beacon_light", [[things.beacon_light(f) for f in range(2)]])
    page.light("light_pool", things.light_pool())
    page.thing("candles", [[things.candles(f) for f in FOUR]])
    page.light("candle_light", [[things.candle_light(f) for f in FOUR]])
    page.thing("buckets", things.buckets(True))
    page.thing("tram_frame", [[things.tram_frame(False)], [things.tram_frame(True)]], ["dark", "lit"])
    page.light("tram_frame_light", things.tram_frame_light())


def streets_and_market(page: CityPage) -> None:
    for name in things.BLOOMS:
        page.thing(name, things.bloom(name))
    page.thing("petals", things.petals_on_floor())
    page.thing("wall_banner", [[things.wall_banner(f) for f in FOUR]])
    page.thing("street_flags", things.street_flags())
    page.thing("paper_lanterns", things.paper_lanterns())
    page.thing("rail", things.rail(4))
    page.thing("rail_short", things.rail(2))
    page.thing("wall_spout", [[things.wall_spout(f) for f in FOUR]])
    page.thing("stair_step", [[things.stair_step(f) for f in FOUR]])
    page.thing("medallion", things.medallion())
    page.thing("rosette", things.rosette())
    page.thing("gate_pier", things.gate_pier())
    page.thing("guard_box", things.guard_box())
    page.thing("petition_desk", things.petition_desk())
    page.thing("flower_buckets", [[things.flower_buckets(k)] for k in range(2)], ["a", "b"])
    page.thing("flower_stall", [[things.flower_stall("royal_cloth", 0)], [things.flower_stall("coral_pink", 3)]], ["blue", "pink"])
    page.thing("florist_counter", things.florist_counter())
    page.thing("flower_board", things.flower_board())
    page.thing("flower_cart", things.flower_cart())
    page.thing("cat_dishes", things.cat_dishes())
    page.thing("cat", [[city_things.cat(f) for f in FOUR]])
    page.thing("cat_red", [[city_things.cat(f, "redbrown") for f in FOUR]])
    page.thing("pigeons", [[city_things.pigeons(f) for f in FOUR]])
    page.thing("tram_stop", [[things.tram_stop(False)], [things.tram_stop(True)]], ["dark", "lit"])
    page.thing("tram_rail", things.tram_rail())
    page.thing("signpost", things.signpost())
    page.thing("washing", things.washing_line("s.D.c.S.t.C"))
    page.thing("cafe", [[things.cafe("royal_cloth")], [things.cafe("coral_pink")]], ["blue", "pink"])
    page.thing("chess_table", things.chess_table())
    page.thing("notice_pillar", city_things.notice_pillar())
    page.thing("orange_tree", city_things.orange_tree())
    page.thing("flower_tub", city_things.flower_tub())
    for name in ("crate", "crates", "barrel", "barrels", "sacks"):
        page.thing(name, getattr(city_things, name)())


def green(page: CityPage) -> None:
    page.thing("bandstand_floor", garden.bandstand_floor())
    page.thing("bandstand_roof", garden.bandstand_roof())
    page.thing("music_stand", garden.music_stand())
    page.thing("garden_fountain", [[garden.garden_fountain(f) for f in range(3)]])
    page.thing("statue", [[garden.statue(name)] for name in garden.FIGURES], list(garden.FIGURES))
    page.thing("garden_bench", garden.garden_bench())
    page.thing("topiary", [[garden.topiary(name)] for name in ("balls", "cone", "anchor")], ["balls", "cone", "anchor"])
    page.thing("rose_bed", [[garden.rose_bed(r)] for r in ("red", "cream", "coral_gold")], ["red", "white", "gold"])
    page.thing("rose_arch", garden.rose_arch())
    page.thing("blossom_tree", garden.garden_tree("coral_pink"))
    page.thing("tree", garden.garden_tree("clipped"))
    page.thing("cypress", garden.cypress())
    page.thing("hedge", [[garden.hedge("bougainvillea")], [garden.hedge("cream")]], ["pink", "white"])
    page.thing("bush", garden.bush())
    page.thing("flowers", garden.lawn_flowers())
    page.thing("tall_grass", garden.long_grass())
    page.thing("palm", [[verbena.palm(f) for f in FOUR]])
    page.thing("sundial", garden.sundial())
    page.thing("chairs", garden.listeners_chairs())
    page.thing("crest_bed", garden.crest_flowerbed())


def waterfront(page: CityPage) -> None:
    page.thing("quay_wall", [[harbor.quay_wall(f) for f in FOUR]])
    page.thing("quay_end", [[harbor.quay_wall(f)[:, 32:] for f in FOUR]])
    page.thing("pier_posts", [[harbor.pier_posts(f) for f in FOUR]])
    page.thing("crane", harbor.crane(False, "crate"))
    page.thing("crane_left", harbor.crane(True, "hook"))
    page.thing("fishing_boat", [[harbor.fishing_boat(ramp, f) for f in range(2)] for ramp in ("sea_shutter", "coral_gold")], ["teal", "gold"])
    page.thing("rowboat", [[harbor.rowboat(ramp, load, f) for f in FOUR] for ramp, load in (("royal_cloth", "baskets"), ("coral_pink", "flowers"))], ["baskets", "flowers"])
    page.thing("net_rack", harbor.net_rack())
    page.thing("lobster_pots", harbor.pots())
    page.thing("berth_ring", harbor.berth_ring())
    page.thing("berth_board", harbor.berth_board())
    page.thing("berth_post", [[harbor.berth_post(f) for f in FOUR]])
    page.thing("berth_ropes", harbor.berth_ropes())
    page.thing("low_ledge", harbor.low_ledge())
    page.thing("reef_gate", harbor.reef_gate())
    page.thing("buoy", [[harbor.buoy(f) for f in FOUR]])
    page.thing("gull", [[harbor.gull(f) for f in FOUR]])
    page.thing("bollard", harbor.quay_lamp_ropes())
    page.thing("fish_board", harbor.fish_board())
    page.thing("fish_baskets", city_things.fish_baskets())
    page.thing("rope_coil", city_things.rope_coil())
    page.thing("anchor", city_things.anchor())
    page.thing("flag_mast", [[harbor.flag_mast(f) for f in FOUR]])


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    buildings(page)
    lights(page)
    streets_and_market(page)
    green(page)
    waterfront(page)
    return page


if __name__ == "__main__":
    build().save("kingsreach")
