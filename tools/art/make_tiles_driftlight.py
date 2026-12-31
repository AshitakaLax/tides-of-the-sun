"""Tiles and objects for Driftlight, the village of rafts, and for its long dock.

Lanterns are what the village is about. A lantern object has the states `flat` (folded, not up yet), `gold` and
`pastel` (paper by day), `red`, and `taken_in`. What shines is an object of its own (`"glow": true`) that a map lays
over it at night: `lantern_string` and `lantern_string_glow:gold`. Nothing here is red but the lanterns of one night.
"""

from __future__ import annotations

import driftlight_ground as under
from city_sheet import CityPage


def grounds(page: CityPage) -> None:
    page.animated("deep", [under.lagoon(f) for f in range(4)])
    page.animated("pool", [under.eye(f) for f in range(4)])
    page.animated("shallow", [under.shoal(f) for f in range(4)])
    page.ground("sand", [under.sand(v) for v in range(3)])
    page.new_row()
    page.ground("floor", [under.swept(v) for v in range(4)])
    page.ground("pier", [under.rough(v) for v in range(3)])
    page.ground("deck", [under.logs(v) for v in range(4)])
    page.ground("grass", [under.greens(v) for v in range(4)])
    page.new_row()
    page.ground("stairs", [under.treads(v) for v in range(2)])
    page.ground("ladder", [under.ladder()])
    page.edge("shallow/deep", under.shoal_rim, 4)
    page.edge("sand/shallow", under.beach, 4)
    page.edge("pool/deep", under.drop_off, 2)
    for kind in under.BOARDS:
        for water in ("deep", "pool"):
            page.edge(f"{kind}/{water}", under.raft_rim(kind, water), 2)
        page.edge("grass/" + kind, under.bed(kind))
    for kind, other in (("pier", "floor"), ("pier", "deck"), ("deck", "floor")):
        page.edge(f"{kind}/{other}", under.seam(kind, other), 2)


def on_the_rafts(page: CityPage) -> None:
    for way, across in (("across", True), ("down", False)):
        page.thing("gangplank_" + way, [[under.gangplank(across, f) for f in range(4)]])
        page.thing(f"gangplank_{way}_long", [[under.gangplank(across, f, 2) for f in range(4)]])
    page.thing("quiet_boards", under.quiet_boards(8, 4))
    page.thing("second_rope", under.second_rope(True))
    page.thing("second_rope_down", under.second_rope(False))


def build() -> CityPage:
    page = CityPage()
    grounds(page)
    on_the_rafts(page)
    return page


if __name__ == "__main__":
    build().save("driftlight")
