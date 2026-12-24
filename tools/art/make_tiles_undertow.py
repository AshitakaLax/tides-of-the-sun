"""Tiles and objects for the Undertow Clockworks under Port Brass. The layout is in docs/ASSET_LAYOUT.md.

A proud machine that nobody has oiled for a long time: calm iron floors over a teal-black depth, old wet
brick, and brass and copper wherever something still turns.
"""

from __future__ import annotations

import undertow_ground as land
from tiles import Page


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
    return page


if __name__ == "__main__":
    build().save("undertow_clockworks")
