"""Tiles and objects for the Temple of Two Hands on Mistwood Isle. The layout is in docs/ASSET_LAYOUT.md.

Warm worn stone and moss that has had centuries. Whatever can be used wears one of three signs, a wave, a leaf or
a sun, so that a player sees at once what in one half of the temple belongs to what in the other.
"""

from __future__ import annotations

import make_tiles_verbena as cay
import temple_ground as land
import temple_puzzle as puzzle
import temple_statues as statues
from tiles import Page

KINDS = ("wave", "leaf", "sun")


def four(draw, *how) -> list[list]:
    return [[draw(*how, frame) for frame in range(4)]]


def grounds(page: Page) -> None:
    page.ground("paving", land.SLABS)
    page.ground("trap_tile", land.PLATES)
    page.ground("grass", land.TURF_TILES)
    page.new_row()
    page.ground("cliff_top", land.LEDGES)
    page.ground("wall", land.TOPS)
    page.ground("thicket", land.THICKET)
    page.ground("stairs", land.STEPS)
    page.ground("ladder", [land.rungs()])
    page.new_row()
    page.ground("wall_face", land.FACES)
    page.ground("wall_foot", land.FEET)
    page.new_row()
    page.ground("cliff", land.WALLS_OUT)
    page.ground("cliff_face", land.OUT_FACES)
    page.ground("cliff_foot", land.OUT_FEET)
    page.new_row()
    for name, frames in (("deep", land.DEEP), ("pool", land.WELL), ("pit", land.DEPTH), ("shallow", land.SHALLOW)):
        page.animated(name, frames)
        page.info["tiles"][name].update(count=len(frames) // 4, frames=4)
        page.new_row()
    page.edge("paving/pit", land.slabs_over_pit)
    page.edge("paving/deep", land.slabs_by_water(land.DEEP, land.WATER, 5), 4)
    page.edge("paving/shallow", land.slabs_by_water(land.SHALLOW, land.LOW, 3), 4)
    page.edge("paving/pool", land.slabs_by_well, 4)
    page.edge("paving/cliff", land.kerb_over_wall)
    page.edge("grass/paving", land.turf_on([land.CALM], land.SLAB[1]))
    for other in ("trap_tile", "stairs"):
        page.same_edge(f"grass/{other}", "grass/paving")
    page.edge("grass/deep", land.turf_by_water, 4)
    page.same_edge("grass/shallow", "grass/deep")
    page.edge("grass/pit", land.turf_over_pit)
    page.edge("cliff_top/cliff", land.turf_on([land.WALLS_OUT[0]], land.SLAB[1]))
    page.same_edge("grass/cliff", "cliff_top/cliff")
    page.edge("shallow/deep", land.shallow_by_deep, 4)
    page.edge("wall/paving", land.wall_rim)
    for other in ("trap_tile", "grass", "stairs", "ladder", "deep", "shallow", "pit", "pool", "cliff_top", "thicket"):
        page.same_edge(f"wall/{other}", "wall/paving")
    page.edge("cliff/grass", land.masonry_rim)
    for other in ("paving", "stairs", "thicket", "cliff_top", "deep"):
        page.same_edge(f"cliff/{other}", "cliff/grass")
    page.edge("thicket/grass", land.hedge_on(land.CALM_TURF, land.FERN[1]))
    page.edge("thicket/paving", land.hedge_on(land.CALM, land.SLAB[1]))
    for other in ("stairs", "trap_tile"):
        page.same_edge(f"thicket/{other}", "thicket/paving")
    page.edge("thicket/cliff_top", land.hedge_on(land.CALM_LEDGE, land.FERN[2]))


def puzzles(page: Page) -> None:
    for kind in KINDS:
        page.thing(f"wheel_{kind}", [[puzzle.wheel(kind, on, f) for f in range(4)] for on in (False, True)], ["0", "1"])
        page.new_row()
    for kind in KINDS:
        page.thing(f"gate_{kind}", [[puzzle.gate(kind, False)], [puzzle.gate(kind, True)]], ["shut", "open"])
    page.new_row()
    page.thing("vine_bridge", four(puzzle.vine_bridge))
    page.new_row()
    page.thing("lily_pad", [[puzzle.lily_pad(high, f) for f in range(4)] for high in (False, True)], ["low", "high"])
    page.thing("vine_stub", [[puzzle.vine_stub(False)], [puzzle.vine_stub(True)]], ["near", "far"])
    page.thing("fallen_wheel", [[puzzle.fallen_wheel(False)], [puzzle.fallen_wheel(True)]], ["fallen", "lifted"])
    page.new_row()
    for kind in KINDS[:2]:
        page.thing(f"pod_{kind}", [[puzzle.pod(kind, on, f) for f in range(4)] for on in (False, True)], ["shut", "open"])
        page.new_row()
    page.thing("pod_three", [[puzzle.pod_three(on, f) for f in range(4)] for on in (False, True)], ["shut", "open"])
    page.new_row()
    ways = {"mirror_1": ["right", "up", "down"], "mirror_2": ["down", "up", "right"], "mirror_3": ["up", "right", "down"], "mirror_4": ["right", "up", "left"]}
    for name, order in ways.items():
        page.thing(name, [[puzzle.mirror(way)] for way in order], order)
    page.thing("mirror_set", [[puzzle.mirror(way, True)] for way in ("right", "up", "left", "down")], ["right", "up", "left", "down"])
    for kind in KINDS:
        page.thing(f"crystal_{kind}", [[puzzle.crystal(kind, False)], [puzzle.crystal(kind, True)]], ["dark", "lit"])
    for kind in KINDS:
        page.thing(f"stone_{kind}", [[puzzle.stone(kind, False)], [puzzle.stone(kind, True)]], ["dark", "lit"])
    page.thing("window_leaf", [[puzzle.window("leaf", s)] for s in ("shut", "open", "lit")], ["shut", "open", "lit"])
    page.thing("pad_wheel", [[puzzle.pad_wheel(s)] for s in ("0", "1", "both")], ["0", "1", "both"])
    page.new_row()
    page.thing("crystal_light", four(puzzle.crystal_light))
    for kind in KINDS:
        page.thing(f"stone_{kind}_light", four(puzzle.stone_light, kind))
    page.new_row()
    for kind in KINDS:
        page.thing(f"inlay_{kind}", puzzle.inlay(kind))
    page.thing("bud_light", four(puzzle.bud_light))
    page.thing("sparkle", four(puzzle.sparkle))
    page.thing("beam_h_1", four(puzzle.beam, "h", 1))
    page.new_row()
    page.thing("beam_h_2", four(puzzle.beam, "h", 2))
    page.new_row()
    page.thing("beam_h_4", four(puzzle.beam, "h", 4))
    page.new_row()
    for long in (1, 2, 4):
        page.thing(f"beam_v_{long}", four(puzzle.beam, "v", long))
    page.new_row()
    page.thing("beam_from_left", [[puzzle.corner("left", way, f) for f in range(4)] for way in ("right", "up", "down")], ["right", "up", "down"])
    page.thing("beam_from_below", [[puzzle.corner("down", way, f) for f in range(4)] for way in ("right", "up", "left")], ["right", "up", "left"])
    page.thing("beam_end", [[puzzle.beam_end(way, f) for f in range(4)] for way in ("right", "up", "left", "down")], ["right", "up", "left", "down"])
    page.new_row()
    for name in page.info["objects"]:
        if name.startswith("beam_") or name.endswith("_light") or name == "sparkle":
            page.info["objects"][name]["glow"] = True


def people_of_stone(page: Page) -> None:
    for name in ("yawner", "laugher", "twins", "listener"):
        page.thing(f"statue_{name}", getattr(statues, name)())
    page.new_row()
    page.thing("statue_polite", [[statues.polite(False)], [statues.polite(True)]], ["up", "down"])
    page.thing("statue_nose", [[statues.nose(False)], [statues.nose(True)]], ["plain", "smiling"])
    page.thing("statue_nose_light", four(statues.nose_light))
    page.thing("statue_hollow", statues.hollow())
    page.new_row()
    page.thing("statue_bather", four(statues.bather))
    page.info["objects"]["statue_nose_light"]["glow"] = True
    page.thing("chest", [[cay.chest(cay.CHEST_CLOSED)], [cay.chest(cay.CHEST_OPEN)]], ["closed", "open"])
    page.new_row()


def build() -> Page:
    page = Page()
    grounds(page)
    puzzles(page)
    people_of_stone(page)
    return page


if __name__ == "__main__":
    build().save("temple_of_two_hands")
