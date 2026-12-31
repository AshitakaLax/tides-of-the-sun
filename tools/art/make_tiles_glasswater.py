"""Tiles and objects for Glasswater: glass domes on short piers over the lagoon, and what its people test there.

Light is an object of its own (`"glow": true`) that a map lays over the dark dome, lamp or floor while it is night:
`dome_inn` and `dome_inn_light`, a floor of glass and `floor_glow_*`.
"""

from __future__ import annotations

import glasswater_ground as under
import glasswater_houses as houses
import glasswater_things as things
import glasswater_trials as trials
from city_sheet import CityPage
from glasswater_domes import three


def grounds(page: CityPage) -> None:
    page.animated("deep", [under.lagoon(f) for f in range(4)])
    page.animated("shallow", [under.shoal(f) for f in range(4)])
    page.animated("floor", [under.pane(f) for f in range(4)])
    page.ground("paving", [under.slabs(v) for v in range(4)])
    page.ground("pier", [under.tiled(v) for v in range(3)])
    page.new_row()
    page.ground("terrace", [under.wall_top(v) for v in range(2)])
    page.ground("terrace_face", [under.wall_face(v, False) for v in range(4)])
    page.ground("terrace_foot", [under.wall_face(v, True) for v in range(4)])
    page.ground("stairs", [under.treads(v) for v in range(2)])
    page.ground("grass", [under.lawn(v) for v in range(4)])
    page.edge("shallow/deep", under.shoal_rim, 4)
    page.edge("paving/deep", under.walk_rim, 4)
    page.edge("floor/paving", under.floor_rim)
    page.edge("pier/deep", under.covered_rim)
    page.edge("pier/paving", under.threshold)
    page.edge("grass/paving", under.bed("paving"))
    for name in ("deep", "paving"):
        page.edge("terrace/" + name, under.parapet(name))
    page.edge("stairs/terrace", under.stair_side)
    page.same_edge("stairs/deep", "stairs/terrace")


def domes(page: CityPage) -> None:
    for name, paint in houses.DOMES.items():
        dark, lit, light = three(paint)
        page.thing(name, [[dark], [lit]], ["dark", "lit"])
        if name != "dome_workshop":
            page.light(name + "_light", light)


def city(page: CityPage) -> None:
    page.thing("slow_glass", [[things.slow_glass("lit", f) for f in range(4)]])
    page.thing("slow_glass_still", things.slow_glass("dark", 0))
    page.thing("basin_rim", things.basin_rim())
    for name, paint in (("crystal_spire", things.spire), ("crystal_lamp", things.crystal_lamp), ("tram_house", things.tram_house),
                        ("applause_sign", trials.applause_sign)):
        dark, lit, light = three(paint)
        page.thing(name, [[dark], [lit]], ["dark", "lit"])
        page.light(name + "_light", light)
    page.thing("tram_shelter", things.tram_shelter())
    page.thing("tram_sign", things.tram_sign())
    page.thing("tram_track", [[things.tram_track(k)] for k in ("deck", "stop", "end")], ["deck", "stop", "end"])
    page.thing("gate", things.gate())
    for k in range(3):
        page.thing("arcade_" + "abc"[k], things.arcade(k))
    page.thing("walk_rib", things.rib())
    page.thing("walk_sill", [[under.sill("top")], [under.sill("bottom")]], ["top", "bottom"])
    page.thing("walk_sill_side", under.sill("right"))
    page.thing("piers", [[things.piers(f, 3) for f in range(4)]])
    page.thing("pier_one", [[things.piers(f, 1) for f in range(4)]])
    topics = ["waves", "wheels", "spiral"]
    page.thing("blackboard", [[things.blackboard(t)] for t in topics], topics)
    page.thing("chalk_line", things.chalk_run("line"))
    page.thing("chalk_block", things.chalk_run("block"))
    page.thing("chalk_spiral", things.chalk_run("spiral"))
    page.thing("drawing_table", [[things.table(False, seed=k)] for k in range(2)], ["plan", "other"])
    dark, lit, light = three(lambda look: things.table(True, look))
    page.thing("lamp_table", lit)
    page.light("lamp_table_light", light)
    page.thing("lamp_shine", things.lamp_shine())
    page.thing("drawer_counter", things.drawer_counter())
    page.thing("beacon_shelf", things.beacon_shelf())
    page.thing("tea_trolley", [[things.tea_trolley(f) for f in range(4)]])
    page.thing("bench", things.bench())
    for kind in ("flowers", "lemon", "fern"):
        page.thing("tub_" + kind, things.tub(kind))
    page.thing("bed_flowers", things.bed_flowers())
    page.thing("banner", [[things.banner(f) for f in range(4)]])
    page.thing("rail", [[things.rail(k)] for k in ("plain", "chalk")], ["plain", "chalk"])
    for k in range(3):
        page.thing("coral" + ("", "_b", "_c")[k], things.coral(k))


def experiments(page: CityPage) -> None:
    page.thing("octopus_tank", [[trials.octopus_tank(s, f) for f in range(4)] for s in ("awake", "asleep")], ["awake", "asleep"])
    page.thing("chest", [[trials.chest_tank(False)], [trials.chest_tank(True)]], ["closed", "open"])
    page.thing("fish_shadow", [[trials.fish(f) for f in range(4)]])
    page.thing("toy_boat", [[trials.toy_boat(f) for f in range(4)]])
    page.thing("kite", [[trials.kite(f) for f in range(4)]])
    for name, paint in (("bubble_machine", trials.bubble_machine), ("spark_coil", trials.spark_coil)):
        page.thing(name, [[paint(True, f) for f in range(4)]])
        page.thing(name + "_still", paint(False, 0))
    page.thing("soap_bubble", [[trials.soap_bubble(f) for f in range(4)]])
    page.thing("scorch", trials.scorch())
    page.thing("cake", trials.cake())
    page.thing("warning_sign", [[trials.warning(k)] for k in trials.SIGNS], list(trials.SIGNS))
    page.thing("telescope", trials.telescope())
    page.thing("gull", [[trials.gull(f) for f in range(4)]])
    page.thing("paper_plane", [[trials.paper_plane(f) for f in range(4)]])
    page.thing("inn_steam", [[trials.steam(f * 4) for f in range(4)]])
    page.thing("lunch_flight", [[trials.lunch_flight(f) for f in range(4)]])
    page.thing("lunch_box", trials.lunch_box())
    page.thing("vault_door", [[trials.vault_door(s)] for s in ("shut", "unlocked")], ["shut", "unlocked"])


def night(page: CityPage) -> None:
    """The floors are lit from below, and far away there is one red window."""
    page.light("floor_glow_wide", under.floor_light(5, 3))
    page.light("floor_glow_long", under.floor_light(8, 3))
    page.light("floor_glow_tall", under.floor_light(3, 5))
    page.light("floor_glow_square", under.floor_light(4, 4))
    page.light("floor_glow_pane", [[under.floor_light(3, 3)], [under.floor_light(3, 3, tired=True)]], ["bright", "tired"])
    page.light("floor_glow_round", under.floor_light(11, 9, holes=[(2, 2, 7, 5)]))
    page.light("red_window", [[trials.red_window(f) for f in (0, 0, 1, 2)]])
    page.light("red_on_walk", [[trials.red_on_walk(f) for f in (0, 0, 1, 2)]])
    page.light("red_on_water", [[trials.red_on_water(f, far) for f in range(4)] for far in (0, 1, 2)], ["near", "middle", "far"])
    page.light("stars_on_water", [[trials.stars_on_water(k, f) for f in range(4)] for k in range(3)], ["one", "two", "three"])


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    domes(page)
    city(page)
    experiments(page)
    night(page)
    return page


if __name__ == "__main__":
    build().save("glasswater")
