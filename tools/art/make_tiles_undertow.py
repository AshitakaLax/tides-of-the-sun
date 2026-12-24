"""Tiles and objects for the Undertow Clockworks under Port Brass. The layout is in docs/ASSET_LAYOUT.md.

A proud machine that nobody has oiled for a long time: calm iron floors over a teal-black depth, old wet
brick, and brass and copper wherever something still turns.
"""

from __future__ import annotations

import palette
import undertow_ground as land
import undertow_things as things
import undertow_well as well
from tiles import Page

IRON = palette.RAMPS["grate"]
LEVELS = ["low", "middle", "high"]


def four(draw, *how) -> list[list]:
    return [[draw(*how, frame) for frame in range(4)]]


def build() -> Page:
    page = Page()
    page.ground("grating", land.IRONS)
    page.ground("brick_wall", land.TOPS)
    page.new_row()
    page.ground("brick_wall_face", land.FACES)
    page.ground("brick_wall_foot", land.FEET)
    page.new_row()
    for name, frames in (("canal", land.MIDDLE), ("canal_high", land.HIGH), ("pool", land.WELL)):
        page.animated(name, frames)
        page.info["tiles"][name].update(count=len(frames) // 4, frames=4)
        page.new_row()
    page.ground("canal_low", land.BED)
    page.ground("pit", land.DEPTH)
    page.new_row()
    page.ground("canal_rim", [land.QUAY])
    page.ground("stairs", [land.steps()])
    page.ground("ladder", [land.rungs()])
    page.edge("grating/pit", land.iron_over_pit)
    page.edge("grating/canal_rim", land.iron_by_stone)
    page.edge("grating/pool", land.iron_by_well, 4)
    page.edge("canal_rim/canal", land.stone_by_canal)
    page.edge("brick_wall/grating", land.wall_rim)
    for other in ("pit", "canal", "canal_rim", "pool", "stairs", "ladder"):
        page.same_edge(f"brick_wall/{other}", "brick_wall/grating")

    page.thing("chest", things.chest(), ["closed", "open"])
    page.thing("ring", things.ring())
    page.thing("chalk_mark", things.chalk_mark())
    page.thing("tools", things.tools_box())
    page.thing("dock", things.dock(True))
    page.thing("puddle", four(things.puddle, False))
    page.new_row()
    page.thing("puddle_b", four(things.puddle, True))
    page.thing("moss", things.moss_patch(0))
    page.thing("moss_b", things.moss_patch(1))
    page.thing("loot", things.loot())
    page.thing("rail", things.railing(3))
    page.thing("rail_short", things.railing(2))
    page.new_row()
    page.thing("lever", [[things.lever("left")], [things.lever("right")]], ["left", "right"])
    page.thing("valve_up", [[things.valve(True, t)] for t in range(3)], LEVELS)
    page.thing("valve_down", [[things.valve(False, t)] for t in range(3)], LEVELS)
    page.thing("tide_gauge", [[things.tide_gauge(t)] for t in range(3)], LEVELS)
    page.thing("hatch", [[things.hatch("shut")], [things.hatch("open")]], ["shut", "open"])
    page.thing("save_bell", four(things.save_bell))
    page.thing("lever_barred", [[things.lever_barred("left")], [things.lever_barred("right")]], ["left", "right"])
    page.thing("notice", things.notice())
    page.thing("notice_tide", things.notice(things.SIGN_TIDE))
    page.thing("dock_side", things.dock(False))
    page.thing("barrel", things.barrel())
    page.new_row()
    page.thing("lamp", things.hanging_lamp())
    page.thing("lamp_light", four(things.lamp_light))
    page.thing("chalk_post", things.chalk_post())
    page.thing("lamp_post", things.lamp_post())
    page.new_row()
    page.thing("post_light", four(things.post_light))
    page.thing("steam", four(things.steam))
    page.new_row()
    page.thing("pipes", things.pipes_long())
    page.thing("pipes_knot", four(things.pipes_knot))
    page.new_row()
    page.thing("riser", things.riser())
    page.thing("chains", things.chains(False))
    page.thing("chain_hook", things.chains(True))
    page.thing("weeds", things.weeds())
    page.thing("bell_ropes", things.bell_ropes())
    page.thing("floor_pipe", things.floor_pipe())
    page.thing("crates", things.crates())
    page.thing("fallen_gear", things.fallen_gear())
    page.new_row()
    page.thing("gauges", four(things.gauges))
    page.thing("broken_wall", things.broken_wall())
    page.thing("plaque", things.plaque())
    page.new_row()
    page.thing("iron_stair", things.iron_stair())
    page.thing("doorway", things.doorway())
    page.thing("tunnel_mouth", things.tunnel_mouth())
    page.new_row()
    page.thing("canal_gate", [[things.canal_gate("shut")], [things.canal_gate("open")]], ["shut", "open"])
    page.thing("rubble", well.rubble())
    page.new_row()
    page.thing("pump", four(things.pump))
    page.new_row()
    page.thing("boiler", things.boiler())
    page.thing("boiler_light", [[things.boiler_light(f) for f in range(3)]])
    page.new_row()
    brass, copper = palette.RAMPS["brass"], palette.RAMPS["old_copper"]
    page.thing("wall_gear", [[things.wall_gear(3, f, brass, 15, 5) for f in range(4)]])
    page.new_row()
    page.thing("wall_gear_small", [[things.wall_gear(2, f, copper, 10, 5, -1) for f in range(4)]])
    page.new_row()
    page.thing("wall_gear_iron", [[things.wall_gear(3, f, IRON, 15, 5, -1) for f in range(4)]])
    page.new_row()
    page.thing("gear_train", four(things.gear_train))
    page.new_row()
    page.thing("deep_gear", things.deep_gear(8, 0))
    page.new_row()
    page.thing("deep_gear_small", [[things.deep_gear(4, f, -1) for f in range(4)]])
    page.new_row()

    page.thing("raft", [[things.raft(3, 2, f) for f in range(2)], [things.raft(3, 2, 0, True)] * 2], ["afloat", "aground"])
    page.thing("raft_tall", [[things.raft(2, 3, f) for f in range(2)], [things.raft(2, 3, 0, True)] * 2], ["afloat", "aground"])
    page.new_row()
    page.thing("plank_down", things.plank(True))
    page.thing("plank_side", things.plank(False))
    page.new_row()
    page.thing("bank", [[things.bank(2, "low")], [things.bank(2, "middle")]], ["low", "middle"])
    page.thing("bank_isle", [[things.bank(7, "low")], [things.bank(7, "middle")]], ["low", "middle"])
    page.new_row()
    page.thing("bank_long", [[things.bank(8, "low")], [things.bank(8, "middle")]], ["low", "middle"])
    page.new_row()
    page.thing("brim", four(things.brim, 2))
    page.new_row()
    page.thing("brim_long", [[things.brim(8, f) for f in range(2)]])
    page.new_row()
    page.thing("brim_isle", [[things.brim(7, f) for f in range(2)]])
    page.new_row()
    page.thing("outfall", four(things.outfall))
    page.new_row()
    page.thing("seal", well.seal())
    page.new_row()
    states = ["empty", "asleep", "awake", "tipping"]
    page.thing("cradle", [[well.cradle(s, f) for f in range(2)] for s in states], states)
    page.new_row()
    page.thing("siphon", [[well.siphon(s, f) for f in range(2)] for s in ("running", "broken")], ["running", "broken"])
    page.new_row()
    page.thing("crane", [[well.crane(s, f) for f in range(2)] for s in ("watching", "still")], ["watching", "still"])
    page.new_row()
    page.thing("crane_eye", [[well.crane_eye(f) for f in range(2)]])
    for lit in ("lamp_light", "post_light", "boiler_light", "crane_eye"):
        page.info["objects"][lit]["glow"] = True
    return page


if __name__ == "__main__":
    build().save("undertow_clockworks")
