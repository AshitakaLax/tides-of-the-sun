"""Tiles and objects for Mistwood Isle outdoors: the landing, the Fern Trail, the Mossy Valley, the Berry Grove and
the Cloud Stair. The layout is in docs/ASSET_LAYOUT.md. The ground is in forest_ground.py, trees, plants, stone,
made things and animals in the other forest_*.py beside it.
"""

from __future__ import annotations

import numpy as np

import forest_critters as critters
import forest_ground as land
import forest_plants as plants
import forest_stone as stone
import forest_things as things
import forest_trees as trees
import make_tiles_verbena as cay
import pixel
from shipwright import few_colors, other_ramps
from tiles import T, Page

FOUR = range(4)
LETTERS = ("", "_b", "_c", "_d")


class Packed(Page):
    """A page whose objects are laid side by side by size, so that the sheet stays below 4096 pixels: more than
    that many a phone cannot show."""

    def __init__(self) -> None:
        super().__init__()
        self.waiting: list[tuple[str, np.ndarray, dict]] = []

    def thing(self, name: str, pictures: list[list[np.ndarray]] | np.ndarray, states: list[str] | None = None) -> None:
        rows = [[pictures]] if isinstance(pictures, np.ndarray) else pictures
        h, w = rows[0][0].shape[:2]
        entry = {"at": [0, 0], "size": [w // T, h // T]}
        if len(rows[0]) > 1:
            entry["frames"] = len(rows[0])
        if states:
            entry["states"] = states
        self.info["objects"][name] = entry
        self.waiting.append((name, np.vstack([np.hstack(r) for r in rows]), entry))

    def pack(self) -> None:
        self.new_row()
        first, taken = len(self.rows), np.zeros((400, 16), bool)
        for name, img, entry in sorted(self.waiting, key=lambda one: (-one[1].shape[0], -one[1].shape[1], one[0])):
            h, w = img.shape[0] // T, img.shape[1] // T
            y, x = next((y, x) for y in range(400) for x in range(17 - w) if not taken[y:y + h, x:x + w].any())
            taken[y:y + h, x:x + w] = True
            entry["at"] = [x, first + y]
            while len(self.rows) < first + y + h:
                self.rows.append(pixel.new(16 * T, T))
            for i in range(h):
                pixel.over(self.rows[first + y + i], img[i * T:(i + 1) * T], x * T, 0)
        assert len(self.rows) * T <= 4096


def palm(frame: int) -> np.ndarray:
    with other_ramps(leaf="fern_leaf", wood="jungle_bark"):
        return cay.palm(frame)


def chest(rows: str) -> np.ndarray:
    return cay.chest(rows)


def glowing(page: Page, name: str, pictures: list[list[np.ndarray]] | np.ndarray, states: list[str] | None = None) -> None:
    """Neither night nor the Static dims it."""
    page.thing(name, pictures, states)
    page.info["objects"][name]["glow"] = True


def add_trees(page: Page) -> None:
    page.thing("ceiba", trees.ceiba())
    page.thing("fig", trees.fig())
    page.thing("rain_tree", trees.rain_tree())
    page.thing("umbrella_tree", trees.umbrella_tree())
    page.thing("tree_fern", trees.tree_fern())
    page.thing("cloud_tree", trees.cloud_tree(0))
    page.thing("cloud_tree_b", trees.cloud_tree(1))
    page.thing("hollow_tree", [[trees.hollow_tree(False)], [trees.hollow_tree(True)]], ["empty", "note"])
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("tree" + letter, trees.young_tree(i))
    for i in (0, 1, 2, 3):
        page.thing("canopy" + LETTERS[i], trees.canopy(i))
    page.thing("palm", [[palm(f) for f in FOUR]])
    page.thing("palm_top", [[trees.palm_top(f) for f in FOUR]])


def add_plants(page: Page) -> None:
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("bush" + letter, plants.bush(i))
    for kind, letter in (("red", ""), ("blue", "_b"), ("gold", "_c")):
        page.thing("berry_bush" + letter, plants.berry_bush(kind))
    page.thing("mushrooms_b", plants.mushrooms(1))
    page.thing("mushrooms_c", plants.mushrooms(2))
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("fern" + letter, plants.fern(i))
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("orchid" + letter, plants.orchid(i))
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("flowers" + letter, plants.flowers(i))
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("tall_grass" + letter, [[plants.tall_grass(i, f) for f in FOUR]])
    page.thing("mushrooms", plants.mushrooms(0))
    glowing(page, "mushrooms_c_lights", plants.mushroom_glow())
    page.thing("giant_fern", plants.giant_fern(0))
    page.thing("giant_fern_b", plants.giant_fern(1))
    page.thing("fern_curtain", [[plants.fern_curtain(False)], [plants.fern_curtain(True)]], ["closed", "parted"])
    page.thing("berry_arch", plants.berry_arch())
    page.thing("vine_gate_open", plants.vine_gate_open())
    page.thing("vine_gate", [[plants.vine_gate(f) for f in FOUR[:3]]])
    page.thing("moss_patch", plants.moss_patch(0))
    page.thing("moss_patch_b", plants.moss_patch(1))
    page.thing("moss_patch_c", plants.moss_patch(2))
    page.thing("lily_pads", plants.lily_pads(0))


def add_stone(page: Page) -> None:
    page.thing("aqueduct_arch", stone.aqueduct_arch())
    page.thing("temple_block", stone.temple_block(0))
    page.thing("temple_block_b", stone.temple_block(1))
    page.thing("temple_block_c", stone.temple_block(2))
    for i, letter in enumerate(LETTERS[:2]):
        page.thing("waystone" + letter, stone.waystone(i, 0))
        glowing(page, f"waystone{letter}_lights", [[stone.only_light(stone.waystone(i, f)) for f in FOUR]])
        page.thing("stone_hand", stone.stone_hand(0))
    glowing(page, "stone_hand_lights", [[stone.only_light(stone.stone_hand(f)) for f in FOUR]])
    page.thing("stone_frog", stone.stone_frog())
    page.thing("fallen_column", stone.fallen_column())
    page.thing("boulder", stone.boulder())
    for i, letter in enumerate(LETTERS[:3]):
        page.thing("rock" + letter, stone.rock(i))
    page.thing("chest", [[chest(cay.CHEST_CLOSED)], [chest(cay.CHEST_OPEN)]], ["closed", "open"])
    page.thing("bay_rock", [[stone.bay_rock(f) for f in FOUR]])


def add_cables(page: Page) -> None:
    page.thing("cable_span", [[things.cable_span(s, 0, False)] for s in ("sparking", "steady")], ["sparking", "steady"])
    page.thing("torn_cable", things.torn_cable(0, False))
    page.thing("cable_post", things.cable_post(False))
    page.thing("cable_down", things.cable_down(False))
    glowing(page, "cable_span_lights", [[things.cable_span(s, f, True) for f in FOUR] for s in ("sparking", "steady")], ["sparking", "steady"])
    glowing(page, "torn_cable_lights", [[things.torn_cable(f, True) for f in FOUR[:3]]])
    glowing(page, "cable_post_lights", [[things.cable_post(True, f) for f in FOUR]])
    glowing(page, "cable_down_lights", [[things.cable_down(True, f) for f in FOUR]])


def add_made_things(page: Page) -> None:
    page.thing("lift_station", things.lift_station(0))
    page.thing("lift_wheel", [[things.lift_wheel(f) for f in FOUR]])
    page.thing("log_bridge", things.log_bridge())
    page.thing("bridge_post", things.bridge_post(True))
    page.thing("bridge_post_right", things.bridge_post(False))
    page.thing("signpost", things.signpost())
    page.thing("stump_seat", things.stump_seat())
    page.thing("gangplank", things.gangplank())
    page.thing("lantern", things.lantern())
    glowing(page, "lantern_light", things.lantern_light())
    page.thing("berry_table", things.berry_table())
    page.thing("driftwood", things.driftwood(0))
    page.thing("driftwood_b", things.driftwood(1))
    glowing(page, "lantern_shine", things.lantern_shine(0))
    page.thing("rowboat", things.rowboat(0))


def add_water(page: Page) -> None:
    page.thing("waterfall", [[things.waterfall(2, 3, f) for f in FOUR]])
    page.thing("waterfall_low", [[things.waterfall(2, 2, f) for f in FOUR]])
    page.thing("waterfall_high", [[things.waterfall(2, 6, f) for f in FOUR]])
    page.thing("waterfall_into_mist", [[things.waterfall(2, 5, f, False) for f in FOUR]])
    page.thing("waterfall_wide", [[things.waterfall(4, 4, f) for f in FOUR]])
    page.thing("ripples", [[things.ripples(3, f) for f in FOUR]])
    page.thing("steam", [[things.steam(f) for f in FOUR]])
    page.thing("puddle", [[critters.puddle(0, f) for f in FOUR]])
    page.thing("puddle_b", [[critters.puddle(1, f) for f in FOUR]])
    page.thing("puddle_c", [[critters.puddle(2, f) for f in FOUR]])
    page.thing("far_trees", things.far_trees(0))
    page.thing("far_trees_b", things.far_trees(1))
    page.thing("mist_bank", things.mist_bank(0, 0))
    page.thing("mist_bank_b", things.mist_bank(1, 0))
    page.thing("mist_bank_c", things.mist_bank(2, 0))


def add_animals(page: Page) -> None:
    for letter in ("", "_b", "_c"):
        page.thing("frog" + letter, [critters.frog(letter)])
    page.thing("snail", critters.snail())
    for letter in ("", "_b"):
        page.thing("butterflies" + letter, [critters.butterflies(letter)])
    page.thing("butterflies_c", [critters.butterflies("_c")])
    page.thing("beetle_hole", [[critters.beetle_hole(f) for f in FOUR]])
    page.thing("rolling_mango", [[critters.rolling_mango(f) for f in FOUR]])
    page.thing("dragonfly", [[critters.dragonfly(f) for f in FOUR]])
    page.thing("nest", critters.nest(0))
    page.thing("nest_b", critters.nest(1))
    page.thing("tracks", critters.tracks(0))
    page.thing("tracks_big", critters.tracks(1))


def build() -> Page:
    page = Packed()
    land.add_to(page)
    add_trees(page)
    add_plants(page)
    add_stone(page)
    add_cables(page)
    add_made_things(page)
    add_water(page)
    add_animals(page)
    page.pack()
    few_colors(page)
    return page


if __name__ == "__main__":
    build().save("mistwood_isle")
