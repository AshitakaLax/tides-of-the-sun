"""Mock game screens, to see tiles and sprites together before the game can show them.

    python tools/art/mock.py map OUT.png [FRAME]
    python tools/art/mock.py battle OUT.png [FRAME]

The map is built from the tile .json the way the game does it. Writes only where it is told to.
"""

from __future__ import annotations

import json
import sys

import numpy as np

import pixel
import review
from tiles import MASKS, T

VIEW_W, VIEW_H = 426, 240
KEY = {"~": "deep", "-": "shallow", ".": "sand", ",": "grass", "=": "road", "#": "pier", "C": "cliff", "^": "cliff_top", "H": "stairs", "%": "thicket"}
SCREEN = """
^^^^^^^^^^^,,,,,,====,,%%%%
^^^^^^^^^^^,,,,,,====,,%%%%
CCCCHHCCCCC,,,,,,,===,,,,,%
CCCCHHCCCCC,%%%,,,===,,,,,,
,,,,==,,,,,,%%%%,,===,,,,,,
,,,,=====================,,
,,,,=====================,,
,,,,,,,,,,,,,,,,,===,,,,,,,
.....,,,,,,,,,,..===.,,,,..
.................===.......
--.........--..............
-------.------.---##----...
~------------------##------
~~~------~~~------~##~~----
~~~~~~~~~~~~~~~~~~~##~~~~~~
"""
OBJECTS = [("arch", 13, 0), ("palm", 1, 6), ("palm", 22, 7), ("rock", 5, 8), ("rock_b", 24, 3), ("flowers", 7, 4), ("flowers", 21, 7), ("tall_grass", 9, 7), ("tall_grass", 10, 7),
           ("tall_grass", 10, 4), ("log", 10, 9), ("sign", 16, 6), ("fence", 22, 4), ("fence", 23, 4), ("fence", 24, 4), ("coral", 3, 11), ("coral_b", 5, 12), ("grey_coral", 11, 12),
           ("grey_coral_b", 23, 12), ("chest", 25, 9), ("bucket", 21, 10), ("dig_spot", 6, 10), ("sparkle", 6, 9)]
# name, file, frame size, facing row, walk column, feet at (x, y)
PEOPLE = [("characters/ellie/field_ellie_default.png", 16, 0, 1, 210, 150), ("characters/caelen/field_caelen_pier.png", 16, 1, 1, 240, 170),
          ("characters/champ/field_champ_unlit.png", 24, 1, 3, 178, 158), ("characters/sophie/field_sophie_unlit.png", 24, 0, 3, 262, 146),
          ("people/npc_old_siro.png", 16, 1, 0, 130, 172), ("characters/ellie/field_ellie_default.png", 16, 3, 2, 304, 188),
          ("characters/champ/field_champ_default.png", 24, 2, 1, 40, 94), ("characters/sophie/field_sophie_default.png", 24, 1, 1, 330, 96),
          ("enemies/field_en_tide_slime.png", 24, 0, 0, 118, 198), ("enemies/field_en_stray_crab_bot.png", 24, 0, 0, 292, 106)]


def tile_map(family: str, rows: str, objects: list[tuple[str, int, int]], frame: int) -> tuple[np.ndarray, list[tuple[int, np.ndarray, int, int]]]:
    info = json.loads((pixel.ASSETS / f"tiles/{family}.json").read_text())
    art = pixel.load(f"tiles/{family}.png")
    grid = [[KEY[c] for c in row] for row in rows.strip("\n").split("\n")]
    h, w = len(grid), len(grid[0])
    out = pixel.new(w * T, h * T)

    def cut(x: int, y: int, cw: int = 1, ch: int = 1) -> np.ndarray:
        return art[y * T:(y + ch) * T, x * T:(x + cw) * T]

    for y in range(h):
        for x in range(w):
            here = grid[y][x]
            tile = info["tiles"].get(here)
            if tile:
                ax, ay = tile["at"]
                step = frame % tile["frames"] if "frames" in tile else (x * 7 + y * 13 + (x * y) % 5) % tile.get("count", 1)
                pixel.over(out, cut(ax + step, ay), x * T, y * T)
            around = [(0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]
            near = [grid[min(max(y + dy, 0), h - 1)][min(max(x + dx, 0), w - 1)] for dx, dy in around]
            for name, block in info["edges"].items():
                a = name.split("/")[0]
                below = [n.split("/")[1] for n, other in info["edges"].items() if other == block and n.startswith(a + "/")]
                if a != here or not set(below) & set(near):
                    continue
                mask = sum(1 << i for i, n in enumerate(near) if n not in below)
                for bit, side1, side2 in ((2, 1, 4), (8, 4, 16), (32, 16, 64), (128, 64, 1)):
                    if not (mask & side1 and mask & side2):
                        mask &= ~bit
                i = MASKS.index(mask)
                pixel.over(out, cut(block["at"][0] + i % 16, block["at"][1] + i // 16 + 3 * (frame % block.get("frames", 1))), x * T, y * T)
                break
    standing = []
    for name, x, y in objects:
        o = info["objects"][name]
        ow, oh = o["size"]
        img = cut(o["at"][0] + ow * (frame % o.get("frames", 1)), o["at"][1], ow, oh)
        standing.append(((y + oh) * T, img, x * T, y * T))
    return out, standing


def field_screen(frame: int) -> np.ndarray:
    ground, things = tile_map("verbena_cay", SCREEN, OBJECTS, frame)
    for name, fw, row, col, x, y in PEOPLE:
        if (pixel.ASSETS / name).exists():
            art = pixel.load(name)
            fh = 24
            things.append((y, art[row * fh:(row + 1) * fh, col * fw:(col + 1) * fw], x - fw // 2, y - fh))
    for _, img, x, y in sorted(things, key=lambda t: t[0]):
        pixel.over(ground, img, x, y)
    return ground[:VIEW_H, :VIEW_W]


# file, frame size, row (pose), feet at (x, y) of the 640-wide background
BATTLE = [("enemies/en_tide_slime.png", None, 0, 228, 168), ("enemies/en_tide_slime.png", None, 1, 252, 208), ("enemies/en_stray_crab_bot.png", None, 0, 196, 196),
          ("characters/ellie/battle_ellie_default.png", (32, 48), 0, 412, 172), ("characters/caelen/battle_caelen_pier.png", (32, 48), 1, 376, 202),
          ("characters/champ/battle_champ_default.png", (32, 32), 0, 446, 194), ("characters/sophie/battle_sophie_default.png", (32, 32), 0, 414, 222)]


def battle_screen(frame: int) -> np.ndarray:
    back = pixel.load("backgrounds/verbena_shallows.png")
    for name, size, row, x, y in sorted(BATTLE, key=lambda b: b[4]):
        if not (pixel.ASSETS / name).exists():
            continue
        art = pixel.load(name)
        fw, fh = size or (art.shape[1] // 4, art.shape[0] // 4)
        pixel.over(back, art[row * fh:(row + 1) * fh, frame * fw:(frame + 1) * fw], x - fw // 2, y - fh)
    left = (640 - VIEW_W) // 2
    return back[:, left:left + VIEW_W]


if __name__ == "__main__":
    picture = {"map": field_screen, "battle": battle_screen}[sys.argv[1]](int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    pixel.save(review.enlarge(picture, 3), sys.argv[2])
