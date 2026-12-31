"""Tiles and objects of the treasure cays. The layout is in docs/ASSET_LAYOUT.md, the things are in cays_things.py.

One ground for all four: pale sand, soft grass, light rock, and a lagoon that ends in deep water. The sea at the edge
of a map is the sea beyond it, so the last tiles on every side must be deep.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel

# The shared ground of the islands is painted in the colors of the cays: `ground.py` looks its ramps up by name.
for _name, _own in {"sand": "star_sand", "wet_sand": "cay_wet_sand", "shallow": "star_shallow", "deep": "cay_sea", "grass": "cay_grass", "rock": "cay_rock", "leaf": "cay_palm"}.items():
    palette.RAMPS[_name] = palette.RAMPS[_own]

import cays_things  # noqa: E402
import ground  # noqa: E402
from make_tiles_verbena import CHEST_CLOSED, CHEST_OPEN, chest  # noqa: E402
from tiles import T, Page, wide  # noqa: E402

RAMP, mix = palette.RAMPS, palette.mix
SAND, GRASS, ROCK, SEA, SHALLOW, LAGOON = (RAMP[n] for n in ("star_sand", "cay_grass", "cay_rock", "cay_sea", "star_shallow", "star_lagoon"))


# Water -----------------------------------------------------------------------------------------------

def mirror(frame: int) -> np.ndarray:
    """Knee-deep water so clear that the sand shows through, with a net of light on it."""
    img = ground.flat(mix(SHALLOW[2], SHALLOW[3], 0.25))
    lit, soft = SHALLOW[4], mix(SHALLOW[2], SHALLOW[3], 0.75)
    for x, y, rows, part in ((1, 2, "..ss...\n.s..ss.\ns.....s", 0), (9, 6, ".sss..\ns...s.\n.....s", 1), (3, 11, "..sss..\nss...s.", 2), (12, 13, "ss.\n..s", 3), (13, 1, "s..\n.ss", 1)):
        ground.stamp(img, x, y, rows, {"s": lit if (frame + part) % 4 == 0 else soft})
    return img


def open_sea(frame: int) -> np.ndarray:
    """Deep water: quiet swells, and now and then a spark."""
    img = ground.flat(SEA[2])
    lit, low = mix(SEA[2], SEA[3], 0.35), mix(SEA[2], SEA[1], 0.4)
    for x, y, long, phase in ((6, 3, 7, 1), (0, 11, 6, 3)):
        step = (frame + phase) % 4
        size = long - (0, 2, 4, 2)[step]
        for i in range(max(2, size)):
            pixel.put(img, (x + (0, 1, 2, 1)[step] + i) % T, y, lit)
            pixel.put(img, (x + (0, 1, 2, 1)[step] + i + 1) % T, y + 1, low)
    return img


def drop_off(mask: int, frame: int, number: int) -> np.ndarray:
    """Where the lagoon ends: from mint over turquoise to blue in three soft steps."""
    d = ground.REEF.distance(mask)
    img = wide(ground.DEEP[frame])
    yy, xx = np.mgrid[0:d.shape[0], 0:d.shape[1]]
    for start, color in ((-4.4, mix(SEA[2], LAGOON[1], 0.6)), (-2.2, LAGOON[1]), (-0.2, LAGOON[2])):
        pixel.paint(img, d > start, color)
        pixel.paint(img, (d > start) & (d < start + 0.9) & ((xx + yy * 2 + frame) % 5 < 2), mix(color, SEA[2], 0.5))
    pixel.over(img, np.where((d > 1.6)[..., None], wide(ground.SHALLOW[frame]), 0).astype(np.uint8))
    pixel.paint(img, (d > 1.6) & (d < 2.6), SHALLOW[1] if frame % 2 else mix(SHALLOW[1], SHALLOW[2], 0.4))
    return img


ground.SHALLOW[:] = [mirror(f) for f in range(4)]
ground.DEEP[:] = [open_sea(f) for f in range(4)]


# Land ------------------------------------------------------------------------------------------------

RIPPLE = "..111...\n11...11."
BEACH = [
    ground.marked("sand", 2, [(2, 3, "1"), (11, 5, "11"), (6, 10, "3"), (13, 13, "1")]),
    ground.marked("sand", 2, [(3, 4, RIPPLE), (9, 11, "1"), (14, 1, "3")]),
    ground.marked("sand", 2, [(9, 9, RIPPLE), (3, 2, "3"), (5, 7, "1")]),
    ground.marked("sand", 2, [(5, 6, ".w.\nwpw\n.11"), (12, 12, "1"), (13, 2, "1")], {"w": "#ffffff", "p": "#eeb4a8"}),
]


def soft_sand(pictures: list[np.ndarray]) -> list[np.ndarray]:
    """The marks in the sand are only a shade darker than it: footsteps are to be the loudest thing here."""
    dark, soft = pixel.rgb(SAND[1]), pixel.rgb(mix(SAND[2], SAND[1], 0.55))
    for img in pictures:
        img[(img[..., :3] == dark).all(axis=-1), :3] = soft
    return pictures


ground.CALM_SAND[:] = ground.marked("sand", 2, [(3, 5, "3"), (11, 11, "3")])


def rock_on(under: str):
    """A cliff that stands in water instead of on a floor."""
    inner = ground.cliff_foot("sand")

    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = inner(mask, 0, number)
        floor = wide(ground.CALM_SAND)
        water = wide((ground.SHALLOW if under == "shallow" else ground.DEEP)[frame])
        shade = np.zeros_like(img)
        pixel.rect(shade, 0, 0, img.shape[1], img.shape[0], RAMP["sand"][1])
        bare = (img[..., :3] == floor[..., :3]).all(axis=-1) | (img[..., :3] == shade[..., :3]).all(axis=-1)
        stone = ~bare
        img[bare] = water[bare]
        foam = bare & (pixel.shift(stone, 0, 1) | pixel.shift(stone, 1, 0) | pixel.shift(stone, -1, 0))
        pixel.paint(img, foam, SHALLOW[4] if under == "shallow" else SHALLOW[2])
        return img

    return paint


def build() -> Page:
    page = Page()
    page.animated("deep", ground.DEEP)
    page.animated("shallow", ground.SHALLOW)
    page.new_row()
    page.ground("sand", soft_sand(BEACH))
    page.ground("grass", ground.GRASS)
    page.ground("cliff_top", ground.CLIFF_TOP)
    page.new_row()
    page.ground("pier", [ground.planks(v) for v in range(3)])
    page.ground("cliff", [ground.limestone(v) for v in range(4)])
    page.ground("stairs", [ground.steps()])
    page.edge("shallow/deep", drop_off, 4)
    page.edge("sand/shallow", ground.sand_by_water, 4)
    page.edge("grass/sand", ground.grass_on_sand)
    page.edge("cliff_top/grass", ground.cliff_rim)
    page.same_edge("cliff_top/cliff", "cliff_top/grass")
    page.edge("cliff/grass", ground.cliff_foot("grass"))
    page.edge("cliff/sand", ground.cliff_foot("sand"))
    page.edge("cliff/shallow", rock_on("shallow"), 4)
    page.edge("pier/shallow", ground.pier_side)
    page.same_edge("pier/deep", "pier/shallow")
    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    page.new_row()
    cays_things.furnish(page)
    return page


if __name__ == "__main__":
    build().save("treasure_cays")
