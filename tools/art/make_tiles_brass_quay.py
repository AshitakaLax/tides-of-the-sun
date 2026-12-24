"""Tiles and objects for Brass Quay: streets, tall houses, the market, the harbor and the neon.

Light is an object of its own (`"glow": true`) that a map lays over the dark lamp, window or sign
while it is night: `house_mint` and `house_mint_lit`, `sign_fish` and `neon_fish`.
"""

from __future__ import annotations

import city_ground as streets
import city_harbor as harbor
import city_houses as houses
import city_market as market
import city_things as things
import ground
from city_sheet import CityPage
from townhouses import both

BLOOM = (("creeper", 3, 2, [(6, 5, 5), (16, 8, 7), (28, 6, 6), (39, 9, 7), (20, 17, 6), (42, 19, 4), (10, 14, 4)], "bougain", 0),
         ("creeper_gold", 3, 2, [(8, 8, 7), (20, 5, 5), (31, 9, 7), (43, 6, 4), (13, 19, 5), (33, 20, 6)], "coral_gold", 4),
         ("creeper_long", 2, 4, [(8, 6, 6), (19, 9, 7), (12, 20, 6), (17, 31, 5), (10, 40, 5), (13, 50, 4)], "bougain", 7))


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
    for under in ("cobble", "paving", "grass", "deep"):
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


def buildings(page: CityPage) -> None:
    for name, paint in (houses.HOMES | houses.PUBLIC).items():
        day, lights = both(paint)
        page.thing(name, day)
        page.light(name + "_lit", lights)
    page.light("tower_tribute", things.tower_tribute())
    for columns, look in ((7, "coral"), (6, "mint"), (7, "cream"), (4, "rose")):
        day, lights = both(market.roof_front, columns, look)
        page.thing("roof_front_" + look, day)
        page.light("roof_front_%s_lit" % look, lights)
    for columns in (7, 6, 4):
        page.thing("roof_deck_%d" % columns, market.roof_deck(columns))


def waterfront(page: CityPage) -> None:
    page.thing("tall_ship", harbor.tall_ship())
    page.thing("crane", harbor.crane(True))
    page.thing("crane_left", harbor.crane(False))
    page.thing("crane_gear", [[harbor.crane_gear(f) for f in range(4)]])
    page.thing("memorial", harbor.memorial())
    page.thing("fishing_boat", [[harbor.fishing_boat(f) for f in range(2)]])
    page.thing("rowboat", [[harbor.rowboat(ramp, load, f) for f in range(4)]
                           for ramp, load in (("wall_coral", "oars"), ("wall_mint", "flowers"), ("blue", "pots"))], ["oars", "flowers", "pots"])
    page.thing("quay_wall", [[harbor.quay_wall(f) for f in range(4)]])
    page.thing("quay_end", [[harbor.quay_wall(f)[:, 32:] for f in range(4)]])
    page.thing("gutter", [[harbor.gutter_across(r, f) for f in range(4)] for r in harbor.DYES.values()], list(harbor.DYES))
    page.thing("dye_in_water", [[harbor.dye_in_water(f) for f in range(4)]])
    page.thing("gutter_down", [[harbor.gutter_down(r, f) for f in range(4)] for r in harbor.DYES.values()], list(harbor.DYES))
    page.thing("spout", [[harbor.spout(r, f) for f in range(4)] for r in harbor.DYES.values()], list(harbor.DYES))
    page.thing("hoist", harbor.hoist())
    page.thing("skiff", harbor.city_skiff())
    page.thing("pier_posts", [[harbor.pier_posts(f) for f in range(4)]])


def square(page: CityPage) -> None:
    page.thing("fountain", [[market.fountain(f) for f in range(3)]])
    page.thing("mosaic", market.mosaic())
    page.thing("courtyard", market.courtyard())
    page.thing("rooftops", market.rooftops("a"))
    page.thing("rooftops_b", market.rooftops("b"))
    page.thing("rooftops_half", market.rooftops("a")[:, :64])
    page.thing("rooftops_b_half", market.rooftops("b")[:, :64])
    for name in ("fruit", "fish", "brass", "cloth"):
        stall = getattr(market, "stall_" + name)
        page.thing("stall_" + name, [[stall(False)], [stall(True)]], ["lively", "neat"])
    colors = {"pink": "coral_pink", "teal": "teal", "gold": "coral_gold"}
    page.thing("street_awning", [[market.street_awning(r)] for r in colors.values()], list(colors))
    page.thing("awning_deck", [[market.awning_deck(r)] for r in colors.values()], list(colors))
    page.thing("tram", [[market.tram("run", f) for f in range(4)], [market.tram("stuck", f) for f in range(4)]], ["run", "stuck"])
    day, lights = both(market.tram_tunnel)
    page.thing("tram_tunnel", day)
    page.light("tram_tunnel_lit", lights)
    page.thing("rails_bend", market.rails("bend"))
    page.thing("rails", market.rails("across"))
    page.thing("painted_wall", [[things.painted_wall("bare")], [things.painted_wall("record")]], ["bare", "record"])
    for name in market.NEON:
        page.thing("sign_" + name, market.neon(name, False))
        page.light("neon_" + name, market.neon(name, True))
    page.light("neon_edge", [[market.neon_edge("neon_pink")], [market.neon_edge("neon_cyan")]], ["pink", "cyan"])
    pools = {"pink": "neon_pink", "cyan": "neon_cyan", "amber": "amber"}
    page.light("light_pool", [[market.light_pool(r)] for r in pools.values()], list(pools))


def small_things(page: CityPage) -> None:
    page.thing("bunting", things.bunting())
    page.thing("washing", things.street_washing("s.D.c.S.t.C"))
    page.thing("washing_ribbons", things.street_washing("r.R.gc.b.r.kK"))
    page.thing("dye_rack", [[things.dye_rack("warm")], [things.dye_rack("cool")]], ["warm", "cool"])
    page.thing("cafe_table", [[things.cafe_table("coral_pink")], [things.cafe_table("teal")]], ["pink", "teal"])
    day, lights = both(things.lamp_post)
    page.thing("lamp_post", day)
    page.light("lamp_light", lights)
    vats = {"rose": "bougain", "indigo": "blue", "saffron": "coral_gold"}
    page.thing("dye_vat", [[things.dye_vat(r, f * 2) for f in range(2)] for r in vats.values()], list(vats))
    page.thing("wall_fountain", [[things.wall_fountain(f) for f in range(4)]])
    page.thing("pigeon_loft", [[things.pigeon_loft(f) for f in range(4)]])
    page.thing("weather_vane", [[things.weather_vane(f) for f in range(4)]])
    page.thing("orange_tree", things.orange_tree())
    page.thing("notice_pillar", things.notice_pillar())
    page.thing("crates", things.crates())
    page.thing("sign_post", things.sign_post())
    page.thing("ribbon_peg", [[market.ribbon_peg(f) for f in range(4)]])
    page.thing("telescope", things.telescope())
    page.thing("flower_tub", things.flower_tub())
    page.thing("roof_garden", things.roof_garden())
    page.thing("anchor", things.anchor())
    for name, columns, rows, spots, ramp, seed in BLOOM:
        page.thing(name, things.creeper(columns, rows, spots, ramp, seed))
    page.thing("cellar_door", things.cellar_door())
    page.thing("barrels", things.barrels())
    page.thing("painted_steps", things.painted_steps(5, 4))
    page.thing("tram_stop", things.tram_stop())
    page.thing("buffer_stop", things.buffer_stop())
    page.thing("balustrade", things.balustrade())
    page.thing("puddle_big", things.puddle(True))
    page.thing("puddle", things.puddle(False))
    page.thing("bench", things.bench())
    page.thing("cat", [[things.cat(f) for f in range(4)]])
    page.thing("cat_red", [[things.cat(f, "redbrown") for f in range(4)]])
    page.thing("pigeons", [[things.pigeons(f) for f in range(4)]])
    page.thing("crate", things.crate())
    page.thing("barrel", things.barrel())
    page.thing("rope_coil", things.rope_coil())
    page.thing("bollard", things.bollard())
    page.thing("flower_pot", things.flower_pot("coral_pink"))
    page.thing("flower_pot_gold", things.flower_pot("coral_gold"))
    page.thing("sacks", things.sacks())
    page.thing("fish_baskets", things.fish_baskets())


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    buildings(page)
    waterfront(page)
    square(page)
    small_things(page)
    return page


if __name__ == "__main__":
    build().save("brass_quay")
