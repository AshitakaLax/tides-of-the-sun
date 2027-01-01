"""The four little cays on the sea chart that only a ship with sails for gliding, or a map of sea glass, can find.

    assets/ui/sea_chart_cays.png     frames of 24x24: a row for each cay, columns: known, chosen

They lie beside `sea_chart_islands` and share its ink, its light and the line of gold around the chosen one.
The picture itself is 18x18 in the middle: one pixel for its outline and two for the gold.
"""

from __future__ import annotations

import json

import numpy as np

import palette
import pixel
from make_sea_chart import CORAL, LEAF, ROCK, SAND, WOOD
from rooms import AMBER, RED

S, EDGE = 24, 3
FOAM = "#fffaf0"  # the white of the clouds on the same chart

INK = {"r": ROCK[2], "l": ROCK[3], "d": ROCK[1], "k": ROCK[0], "S": SAND[3], "s": SAND[2], "g": LEAF[2], "G": LEAF[3], "h": LEAF[1], "t": WOOD[3], "u": WOOD[1],
       "w": FOAM, "v": "#e4d8be", "c": CORAL[2], "C": CORAL[1], "o": AMBER[2], "O": AMBER[1], "y": AMBER[3]}

# Every cay is a pile of drawings, the lowest first.
CAYS: dict[str, list[tuple[int, int, str]]] = {
    # A rock with a spout, a lid and a handle. When the wind is right it whistles.
    "teakettle": [(1, 14, """
.SSSSSSSSSSSSSSS.
SSSSSSSSSSSSSSSSS
.sssssssssssssss.
....sssssssss....
"""), (12, 5, """
.GG.GG
GgGGgg
g.tgGg
..t..g
..tu..
...t..
...tu.
...t..
...tu.
...tu.
"""), (0, 2, """
.....llllr....
....l.....r...
....l.....d...
....l.....d...
....l.....d...
.....lllrd....
l...lllrrrd...
ll.kkkkkkkkkk.
.llllrrrrrrrdd
.lllrrrrrrrrdd
..llrrrrrrrrdd
...lrrrrrrrddd
....rrrrrrddd.
.....dddddd...
"""), (0, 2, """
ww.
wwv
.w.
""")],
    # Two palms, one hammock, and nobody in it.
    "long_nap": [(0, 13, """
...SSSSSSSSSSSS...
SSSSSSSSSSSSSSSSSS
.ssssssssssssssss.
....ssssssssss....
"""), (0, 1, """
.GG.GG.
GggGGgg
G.gtgGg
g..t..g
...t...
...t...
..tu...
..tu...
..tu...
..tu...
..tu...
.ttu...
"""), (11, 0, """
.GG.GG.
GgGGggG
gGgtg.g
g..t..g
...t...
...t...
...ut..
...ut..
...ut..
...ut..
...ut..
...ut..
...uut.
"""), (3, 7, """
w..........w
.cw......cw.
.CcwwccwwcC.
..CCwwccwC..
....CCCC....
""")],
    # A dot of sand that somebody has planted.
    "marigold": [(0, 9, """
.....SSSSSSSS.....
..SSSSSSSSSSSSSS..
SSSSSSSSSSSSSSSSSS
SSSSSSSSSSSSSSSSSS
.SSSSSSSSSSSSSSSS.
..ssssssssssssss..
....ssssssssss....
"""), (4, 6, """
...g.....
g..h..g..
.g.h.g..g
..hh.h.g.
"""), (1, 9, """
g..
.g.
.h.
"""), (6, 1, """
.oo.
oyyo
oyyO
.OO.
"""), (2, 4, """
.oo.
oyyO
oyyO
.OO.
"""), (11, 4, """
.oo.
oyyO
oyyO
.OO.
"""), (0, 8, """
.o.
oyO
.O.
"""), (12, 10, """
.oo.
oyyO
oyyO
.OO.
"""), (6, 10, """
.o.
oyO
.O.
""")],
    # Old stone, cut flat, with one step down to the water.
    "first_step": [(0, 8, """
...wwwwwwwwwwww...
.wwwwwwwwwwwwwwww.
wwwwwwwwwwwwwwwwww
wwwwwwwwwwwwwwwwww
wwwwwwwwwwwwwwwwww
.vwwwwwwwwwwwwwwv.
...vvwwwvvvwwvv...
"""), (2, 5, """
...lllllllllll
.lllllrlllllll
lllllrllllllr.
rrrrrdrrrrrrd.
dddddkdddddkd.
ddddkddddddkd.
"""), (3, 12, """
..lllll.
lllllld.
dddddd..
""")],
}


def cay(name: str) -> np.ndarray:
    layers = []
    for x, y, rows in CAYS[name]:
        img = pixel.new(S, S)
        pixel.grid(img, EDGE + x, EDGE + y, rows, INK)
        layers.append(pixel.inner_line(img, palette.LINE_OF) if layers else img)
    return pixel.stack(layers, palette.LINE_OF)


def chosen(known: np.ndarray) -> np.ndarray:
    """The same line of gold as around a chosen island."""
    solid = known[..., 3] > 0
    out = pixel.new(S, S)
    pixel.paint(out, pixel.grow(pixel.grow(solid, True)), RED[1])
    pixel.paint(out, pixel.grow(solid, True), AMBER[3])
    pixel.over(out, known)
    return out


def main() -> None:
    rows = [cay(name) for name in CAYS]
    pixel.save(np.vstack([np.hstack([known, chosen(known)]) for known in rows]), "ui/sea_chart_cays.png")
    info = {"frame": [S, S], "states": list(CAYS), "columns": ["known", "chosen"]}
    (pixel.ASSETS / "ui/sea_chart_cays.json").write_text(json.dumps(info, indent=1) + "\n")
    print("sea chart cays:", len(rows))


if __name__ == "__main__":
    main()
