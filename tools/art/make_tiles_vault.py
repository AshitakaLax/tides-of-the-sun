"""Tiles and objects for the Causeway Vault under Crownhaven Atoll. The layout is in docs/ASSET_LAYOUT.md.

A guard station of the old world under the sea: dark blue iron, brass, pale floors, and long panes behind which
the lagoon lives. Clean, grand and cold, until one notices with how much care it was built.
"""

from __future__ import annotations

import vault_glass as glass
import vault_ground as land
import vault_locks as locks
import vault_rooms as rooms
import vault_things as things
import vault_well as well
from tiles import Page
from undertow_things import chest

DOORS = ["shut", "open"]


def four(draw, *how) -> list[list]:
    return [[draw(*how, frame) for frame in range(4)]]


def rows(draw, states: list[str], frames: int, *how) -> list[list]:
    """A row of frames for each state. With one frame the picture does not know about frames."""
    if frames == 1:
        return [[draw(*how, state)] for state in states]
    return [[draw(*how, state, frame) for frame in range(frames)] for state in states]


def ground(page: Page) -> None:
    page.ground("paving", land.PLATES)
    page.ground("grating", land.LATTICES)
    page.ground("floor", land.BOARDS)
    page.ground("wall", land.TOPS)
    page.ground("wall_face", land.FACES)
    page.ground("wall_foot", land.FEET)
    page.ground("rug", land.CARPET)
    page.ground("stairs", [land.steps()])
    page.ground("ladder", [land.rungs()])
    page.new_row()
    for name, frames in (("pit", land.DEPTH), ("deep", land.LAGOON), ("pool", land.WELL_WATER)):
        page.animated(name, frames)
        page.info["tiles"][name].update(count=len(frames) // 4, frames=4)
        page.new_row()
    page.edge("paving/pit", land.plates_over_shaft)
    page.edge("grating/pit", land.lattice_over_shaft)
    page.edge("paving/pool", land.by_well(land.CALM_PLATE), 4)
    page.edge("grating/paving", land.lattice_by_plates)
    page.edge("paving/floor", land.plates_by_boards)
    page.edge("rug/floor", land.carpet_on(land.BOARDS[1]))
    page.edge("rug/paving", land.carpet_on(land.CALM_PLATE))
    page.edge("wall/paving", land.wall_rim)
    for other in ("grating", "floor", "rug", "pit", "deep", "pool", "stairs", "ladder"):
        page.same_edge(f"wall/{other}", "wall/paving")


def doors_and_lines(page: Page) -> None:
    for way in things.WAYS:
        for pips in (1, 2):
            page.thing(f"door_{way}_{pips}", rows(things.door, DOORS, 1, way, pips), DOORS)
        page.new_row()
    for way in things.WAYS:
        page.new_row()
        page.thing(f"door_{way}_light", [[things.door_light(way, s, f) for f in range(3)] for s in DOORS], DOORS)
    page.new_row()
    page.thing("door_sill", things.sill(3))
    for way in things.WAYS:
        page.thing(f"terminal_{way}", rows(things.terminal, ["0", "1"], 1, way), ["0", "1"])
    page.new_row()
    for way in things.WAYS:
        page.thing(f"terminal_{way}_light", rows(things.terminal_light, ["0", "1"], 4, way), ["0", "1"])
    page.new_row()
    for name, ramp in [(way, things.GLASS[way]) for way in things.WAYS] + [("cyan", things.WELL), ("dark", things.DARK_WIRE)]:
        page.thing(f"wire_{name}_long", things.wire("h", ramp, 4))
        for shape in ("h", "v", "ne", "nw", "se", "sw", "end"):
            page.thing(f"wire_{name}_{shape}", things.wire(shape, ramp))
    page.new_row()
    for name, ramp in [(way, things.GLASS[way]) for way in things.WAYS] + [("cyan", things.WELL), ("dark", things.DARK_WIRE)]:
        page.thing(f"wire_{name}_tall", things.wire("v", ramp, 4))


def lamps_and_iron(page: Page) -> None:
    for kind in things.BOARDS:
        page.thing(f"board_{kind}", things.board(kind))
    page.new_row()
    page.thing("wall_lamp", rows(things.wall_lamp, ["dark", "lit"], 1), ["dark", "lit"])
    page.thing("wall_lamp_light", four(things.wall_lamp_light))
    page.thing("rail", things.rail(3))
    page.thing("rail_short", things.rail(1))
    page.thing("rail_side", things.rail_side(3))
    page.thing("column", things.column())
    page.new_row()
    page.thing("post_lamp", rows(things.post_lamp, ["dark", "lit"], 1), ["dark", "lit"])
    page.thing("post_lamp_light", four(things.post_lamp_light))
    page.new_row()
    page.thing("warning_lamp", rows(things.warning_lamp, ["red", "calm"], 1), ["red", "calm"])
    page.thing("warning_light", rows(things.warning_light, ["red", "calm"], 4), ["red", "calm"])
    page.new_row()
    page.thing("puddle", four(things.puddle, False))
    page.thing("puddle_b", four(things.puddle, True))
    page.thing("hose", things.hose("h"))
    for bend in ("ne", "nw", "se", "sw"):
        page.thing(f"hose_{bend}", things.hose(bend))
    page.new_row()
    page.thing("hose_tall", things.hose("v"))
    page.new_row()


def windows(page: Page) -> None:
    page.thing("pane_sea", four(glass.pane_sea))
    page.new_row()
    page.thing("pane_8", glass.long_frame(8))
    page.thing("pane_6", glass.long_frame(6))
    page.new_row()
    page.thing("pane_12", glass.long_frame(12))
    page.thing("pane_4", glass.long_frame(4))
    page.new_row()
    page.thing("porthole", [[glass.porthole(3, f, 2) for f in range(4)]])
    page.new_row()
    page.thing("porthole_small", [[glass.porthole(2, f, 5) for f in range(4)]])
    page.thing("side_pane", four(glass.side_pane))
    page.new_row()
    states = ["shut", "half", "open"]
    page.thing("eye_window", rows(glass.eye_window, states, 4), states)
    page.new_row()
    page.thing("sea_shine", [[glass.sea_light(4, 3, f, 1) for f in range(4)]])
    page.new_row()
    page.thing("sea_shine_low", [[glass.sea_light(4, 2, f, 3) for f in range(4)]])
    page.new_row()


def lagoon(page: Page) -> None:
    page.thing("coral_head", glass.coral_head())
    page.thing("coral_fan", glass.coral_fan())
    page.thing("coral_tubes", glass.coral_tubes())
    page.thing("sunk_boat", glass.sunk_boat())
    page.thing("sea_rock_big", glass.sea_rock(True))
    page.new_row()
    page.thing("sea_rock", glass.sea_rock(False))
    page.thing("sea_grass", four(glass.sea_grass))
    page.new_row()
    page.thing("sand_patch", glass.sand_patch(0))
    page.thing("sand_patch_b", glass.sand_patch(2))
    page.new_row()
    page.thing("sun_net", [[glass.sun_net(f) for f in range(2)]])
    page.new_row()
    for kind in ("sun", "moon"):
        for way in ("left", "right"):
            page.thing(f"fish_{kind}_{way}", [[glass.fish(kind, way, f) for f in range(2)]])
    page.new_row()
    for way in ("left", "right"):
        page.thing(f"shoal_{way}", [[glass.shoal(way, f) for f in range(2)]])
    page.new_row()
    for way in ("left", "right", "up"):
        page.thing(f"ray_{way}", four(glass.ray, way))
        page.thing(f"turtle_{way}", [[glass.turtle(way, f) for f in range(2)]])
        page.new_row()


def lift_hall(page: Page) -> None:
    page.thing("lift_frame", locks.lift_frame())
    page.thing("lift_platform", locks.lift_platform())
    page.new_row()
    page.thing("lift_gate", rows(locks.lift_gate, DOORS, 1), DOORS)
    page.thing("lift_shaft", locks.lift_shaft())
    page.thing("great_weight", locks.great_weight())
    page.new_row()
    page.thing("riddle_face", rows(locks.riddle_face, DOORS, 1), DOORS)
    page.thing("riddle_face_light", rows(locks.riddle_face_light, DOORS, 4), DOORS)
    page.new_row()
    page.thing("weight_plate", rows(locks.weight_plate, DOORS, 1), DOORS)
    page.thing("ribbon_lock", rows(locks.ribbon_lock, DOORS, 1), DOORS)
    page.thing("ribbon_lock_light", rows(locks.ribbon_lock_light, DOORS, 4), DOORS)
    page.new_row()
    for kind in locks.SEATS:
        page.thing(f"lock_lamp_{kind}_light", rows(locks.lock_lamp_light, DOORS, 4, kind), DOORS)
    page.new_row()


def archive(page: Page) -> None:
    page.thing("shelf", rooms.shelf(4, 0))
    page.thing("shelf_b", rooms.shelf(4, 3))
    page.thing("shelf_c", rooms.shelf(4, 5))
    page.thing("shelf_short", rooms.shelf(2, 2))
    page.thing("shelf_ladder", rooms.shelf_ladder())
    page.new_row()
    page.thing("names_wall", rooms.names_wall())
    page.new_row()
    page.thing("lectern", rooms.lectern())
    page.thing("code_terminal", rooms.code_terminal())
    page.thing("sea_globe", rooms.sea_globe())
    page.thing("decode_drawer", rows(rooms.decode_drawer, DOORS, 1), DOORS)
    page.thing("card_cabinet", rooms.card_cabinet())
    page.thing("book_cart", rooms.book_cart())
    page.new_row()
    page.thing("code_terminal_light", four(rooms.code_terminal_light))
    page.new_row()
    page.thing("archive_lamp", four(rooms.archive_lamp))
    page.thing("archive_lamp_light", four(rooms.archive_lamp_light))
    page.new_row()
    for seed, name in enumerate(("reading_table", "reading_table_b")):
        page.thing(name, rooms.reading_table(seed))
        page.thing(name + "_light", [[rooms.reading_table_light(seed, f * 2) for f in range(2)]])
        page.new_row()
    page.thing("reading_chair", rooms.reading_chair())
    page.thing("flower_jar", rooms.flower_jar())


def keepers(page: Page) -> None:
    page.thing("bench", rooms.bench())
    page.thing("height_marks", rooms.height_marks())
    page.thing("hooks", rooms.hooks())
    page.thing("child_drawing", rooms.child_drawing())
    page.thing("roster", rooms.roster())
    page.new_row()
    page.thing("trunk", rooms.trunk())
    page.thing("tea_corner", four(rooms.tea_corner))
    page.thing("bucket", four(rooms.bucket))
    page.thing("stool", rooms.stool())
    page.thing("toy_fish", rooms.toy_fish())
    page.new_row()
    page.thing("chest", chest(), ["closed", "open"])
    page.thing("sleeper", rooms.sleeper("folded"))
    page.thing("sleeper_blanket", rooms.sleeper("blanket"))
    page.thing("ring_map", rooms.ring_map())
    page.new_row()
    page.thing("sleeper_light", four(rooms.sleeper_light))
    page.new_row()


def tide_well(page: Page) -> None:
    states = ["empty", "asleep", "awake"]
    page.thing("cradle", [[well.cradle(s, 0)] * 2 for s in states[:2]] + [[well.cradle("awake", f) for f in (0, 2)]], states)
    page.new_row()
    page.thing("cradle_light", [[well.cradle_light(f) for f in (0, 1)]])
    page.new_row()
    page.thing("siphon", rows(well.siphon, ["running", "broken"], 2), ["running", "broken"])
    page.new_row()
    page.thing("well_shine", [[well.well_shine(f) for f in (0, 2)]])
    page.new_row()
    page.thing("seal", well.seal())
    page.new_row()
    page.thing("core_door", rows(well.core_door, DOORS, 1), DOORS)
    page.new_row()
    page.thing("core_door_light", [[well.core_door_light(s, f) for f in (0, 2)] for s in DOORS], DOORS)
    page.new_row()


def build() -> Page:
    page = Page()
    ground(page)
    doors_and_lines(page)
    page.new_row()
    lamps_and_iron(page)
    windows(page)
    lagoon(page)
    lift_hall(page)
    archive(page)
    keepers(page)
    tide_well(page)
    for name in page.info["objects"]:
        if name.endswith("_light"):
            page.info["objects"][name]["glow"] = True
    return page


if __name__ == "__main__":
    build().save("causeway_vault")
