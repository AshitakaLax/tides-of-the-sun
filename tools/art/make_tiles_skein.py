"""Tiles and objects for Skein, a village hung in the air between three old relay towers, and for the relay on top of it.

The ground is in `skein_ground.py`, the towers in `skein_masts.py`, the lines and all ropes in `skein_lines.py`, houses in
`skein_houses.py`, what people own in `skein_things.py`, the lagoon far below in `skein_sea.py` and Relay Top in
`skein_relay.py`. `pier`, `deck`, `floor` and `rug` are the same planks at four heights, from the highest to the lowest,
and what belongs to a deck has the states `high`, `mid`, `low` and `deep` to match. A light is an object of its own
(`"glow": true`) that lies over its dark lamp or window: `hut` and `hut_lit`, `lantern_post` and `lantern_light`.
"""

from __future__ import annotations

import numpy as np

import skein_ground as land
import skein_houses as houses
import skein_lines as lines
import skein_masts as masts
import skein_relay as top
import skein_sea as sea
import skein_things as things
from city_sheet import CityPage
from skein_kit import LANTERNS, heights
from tiles import T
from townhouses import both

ALL = ("high", "mid", "low", "deep")


def frames(paint, *words, count: int = 4) -> list[np.ndarray]:
    return [paint(*words, f) for f in range(count)]


def grounds(page: CityPage) -> None:
    page.info["tiles"]["pit"] = {"at": page._place(np.hstack([land.far_sea(v, f) for v in range(8) for f in range(2)])), "count": 8, "frames": 2}
    page.new_row()
    for name, height in land.DECKS.items():
        page.ground(name, land.deck(height))
    page.ground("grating", [land.net(v) for v in range(2)])
    page.ground("ladder", [land.rungs()])
    page.new_row()
    page.animated("deep", [land.lagoon(f) for f in range(4)])
    page.animated("shallow", [land.shoal(f) for f in range(4)])
    for name, height in land.DECKS.items():
        page.edge(name + "/pit", land.deck_rim(height))
    page.edge("grating/pit", land.net_rim)
    page.edge("shallow/deep", land.shoal_rim, 4)


def towers(page: CityPage) -> None:
    names = ("mid", "low")
    page.thing("mast", *heights(masts.lattice, names, "plain"))
    page.thing("mast_ladder", *heights(masts.lattice, names, "ladder"))
    page.thing("mast_open", *heights(masts.lattice, names, "open"))
    page.thing("mast_stub", masts.lattice("open")[:T])
    page.thing("mast_foot", masts.mast_foot())
    page.thing("head_west", masts.head_west())
    page.thing("head_east", masts.head_east())
    page.thing("relay_above", masts.relay_above())
    for n in (1, 2, 4, 8):
        page.thing("joists_%d" % n, *heights(masts.joists, ALL, n))
        page.thing("rail_%d" % n, *heights(lines.rope_rail, ALL, n))
    page.thing("brace_left", *heights(masts.brace, ALL, False))
    page.thing("brace_right", *heights(masts.brace, ALL, True))
    page.thing("net_seam", land.net_seam())


def ropes(page: CityPage) -> None:
    ways = [*lines.WAYS, "end"]
    page.thing("line_post", [[lines.line_post(way)] for way in ways], ways)
    page.light("line_light", [[lines.line_light(way)] for way in lines.WAYS], list(lines.WAYS))
    page.thing("mat", lines.mat())
    page.thing("lines_up", lines.lines_up())
    page.light("lines_light", lines.lines_light())
    page.thing("lines_down", lines.lines_down())
    page.thing("string_pole", lines.string_pole())
    page.thing("cradle_rope", [[lines.cradle_rope(False)], [lines.cradle_rope(True)]], ["left", "right"])


def homes(page: CityPage) -> None:
    day, lit = both(houses.loft)
    page.thing("loft", day)
    page.light("loft_lit", lit)
    looks = list(houses.SAILS)
    for name, paint, colors in (("hut", houses.hut, looks), ("pod", houses.pod, looks[:2])):
        pairs = [both(paint, color) for color in colors]
        page.thing(name, [[pair[0]] for pair in pairs], colors)
        page.light(name + "_lit", [[pair[1]] for pair in pairs], colors)


def belongings(page: CityPage) -> None:
    page.thing("hammock_tree", things.hammock_tree())
    colors = (("sky", "cream"), ("coral", "yellow"), ("violet", "mint"))
    page.thing("hammock", [[things.hammock(*pair)] for pair in colors], [pair[0] for pair in colors])
    page.thing("washing", [[things.washing(0), things.washing(1)]])
    page.thing("tag_board", [[things.tag_board(False)], [things.tag_board(True)]], ["full", "fuller"])
    page.light("tag_board_light", things.tag_board_light())
    page.thing("rope_coil", [[things.rope_coil(False)], [things.rope_coil(True)]], ["one", "two"])
    page.thing("spool", things.spool())
    page.thing("tool_rack", things.tool_rack())
    page.thing("crate", [[things.crate(0)], [things.crate(1)]], ["fruit", "floats"])
    page.thing("lantern_crate", things.lantern_crate())
    page.thing("rail_tags", things.rail_tags())
    page.thing("rain_barrel", [frames(things.rain_barrel)])
    page.thing("bird_house", [[things.bird_house(0)], [things.bird_house(1)]], ["pink", "tall"])
    page.thing("telescope_bench", things.telescope_bench())
    page.thing("cooking_pot", [frames(things.cooking_pot)])
    page.light("cooking_fire", [frames(things.cooking_fire)])
    page.thing("table", things.table())
    page.thing("stool", [[things.stool(0)], [things.stool(1)]], ["pink", "sky"])
    page.thing("shell_heap", things.shell_heap())
    page.thing("drying_net", things.drying_net())
    page.thing("planter", [[things.planter(0)], [things.planter(1)]], ["beans", "flowers"])
    page.thing("village_sign", things.village_sign())
    page.thing("kip_board", things.kip_board())
    page.thing("chest", [[things.chest(False)], [things.chest(True)]], ["closed", "open"])
    page.thing("hat", things.wonder_hat())


def in_the_air(page: CityPage) -> None:
    looks = list(LANTERNS)
    page.thing("lantern_post", [[things.lantern_post(c)] for c in [*looks, "bare"]], [*looks, "bare"])
    page.light("lantern_light", [[things.lantern_light(c)] for c in looks], looks)
    page.light("light_pool", [[things.light_pool(c)] for c in looks], looks)
    page.light("light_spot", [[things.light_pool(c, True)] for c in looks], looks)
    page.thing("kite", [frames(things.kite)])
    page.thing("shell_chime", [frames(things.shell_chime)])
    page.thing("bunting", things.bunting())
    page.thing("basket", [[things.basket(f, False) for f in range(4)]])
    page.thing("basket_long", [[things.basket(f, True) for f in range(4)]])
    page.thing("hanging_net", things.hanging_net())


def below(page: CityPage) -> None:
    for look, end in enumerate(("", "_b", "_c")):
        page.thing("reef" + end, sea.reef(look))
    page.thing("village_shadow", sea.village_shadow())
    page.thing("tiny_boat", [frames(sea.tiny_boat)])
    page.light("tiny_boat_light", [frames(sea.tiny_boat_light)])
    for look, end in enumerate(("", "_b", "_c")):
        page.light("stars" + end, [frames(sea.stars, look)])
    page.light("glow_long", [frames(sea.glow, 0)])
    page.light("glow_wide", [frames(sea.glow, 1)])
    page.thing("cloud", sea.cloud(0))
    page.thing("cloud_b", sea.cloud(1))
    page.thing("far_gull", [frames(sea.far_gull)])
    page.thing("far_driftlight", sea.beside(sea.far_driftlight(), 10, True))
    page.thing("far_driftlight_lit", [[sea.beside(sea.far_driftlight_lit(awake, 0), 10, True)] for awake in (False, True)], ["few", "many"])
    page.info["objects"]["far_driftlight_lit"]["glow"] = True  # `light` would cut off the empty half
    page.thing("far_flats", sea.beside(sea.far_flats(), 10, True))
    page.thing("far_towers", sea.beside(sea.far_towers(), 13, False))
    page.thing("far_reef", sea.beside(sea.reef(0), 11, False))


def relay_top(page: CityPage) -> None:
    page.thing("relay", [[top.relay(False)], [top.relay(True)]], ["dead", "running"])
    page.light("relay_light", [frames(top.relay_light, count=3)])
    page.light("relay_dish_light", [[top.relay_dish_light(0), top.relay_dish_light(2)]])
    page.light("relay_beam", [frames(top.relay_beam)])
    page.thing("storm_nest", [[top.storm_nest(0), top.storm_nest(1)]])
    page.light("storm_spark", [[top.storm_spark(0), top.storm_spark(1), top.storm_spark(2)]])
    page.thing("knot_tag", top.knot_tag())
    page.thing("gus_post", top.gus_post())
    page.thing("windsock", [frames(top.windsock)])
    page.thing("hatch", top.hatch())
    page.thing("lunch_pail", top.lunch_pail())
    page.thing("tied_stool", top.tied_stool())


if __name__ == "__main__":
    sheet = CityPage()
    for part in (grounds, towers, ropes, homes, belongings, in_the_air, below, relay_top):
        part(sheet)
    sheet.save("skein")
