"""The ground of Port Brass outside the city: `ground.py` in other colors, with its own dry grass, red
earth, copper cliffs and bleached boardwalk. Used by make_tiles_port_brass.py.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

import palette
import pixel
import tiles
from tiles import PAD, T, wide

RAMP = palette.RAMPS
OTHER = {"deep": "harbor_deep", "shallow": "harbor_shallow", "sand": "gold_sand", "wet_sand": "gold_wet", "grass": "dry_grass",
         "road": "red_earth", "rock": "copper_rock", "leaf": "macchia"}


def _other_land():
    """A second copy of `ground` whose ramps are the ones of this island."""
    was = {name: RAMP[name] for name in OTHER}
    spec = importlib.util.spec_from_file_location("ground_of_port_brass", Path(__file__).with_name("ground.py"))
    module = importlib.util.module_from_spec(spec)
    RAMP.update({name: RAMP[other] for name, other in OTHER.items()})
    try:
        spec.loader.exec_module(module)
        module.RAMP = dict(RAMP)
    finally:
        RAMP.update(was)
    return module


land = _other_land()
marked, flat = land.marked, land.flat


# Dry grass: short straw tufts, bare earth showing through, a few white and yellow heads.
STRAW, SPRIG, BLADE, BARE = "4.3\n.31", "3..4.3\n.3.31.\n..11..", "3.\n13", ".ee.\neeEe\n.ee."
EARTH = {"e": palette.mix(RAMP["dry_grass"][2], RAMP["red_earth"][2], 0.4), "E": palette.mix(RAMP["dry_grass"][2], RAMP["red_earth"][2], 0.7)}
GRASS = [
    marked("grass", 2, [(2, 3, STRAW), (10, 7, STRAW), (5, 12, BLADE), (13, 13, "1")]),
    marked("grass", 2, [(7, 3, SPRIG), (2, 10, STRAW), (13, 11, BLADE)]),
    marked("grass", 2, [(1, 7, SPRIG), (11, 2, STRAW), (10, 12, BLADE), (6, 3, "1")]),
    marked("grass", 2, [(3, 4, BARE), (11, 9, BLADE), (2, 12, STRAW), (12, 2, STRAW)], EARTH),
    marked("grass", 2, [(4, 5, STRAW), (11, 10, "w.y\n3w1\n131"), (2, 13, BLADE), (13, 2, BLADE)], {"w": "#fbf3d8", "y": "#f3c13a"}),
]
COPPER_SPOT = {"c": palette.mix(RAMP["dry_grass"][3], RAMP["copper_rock"][3], 0.5), "C": RAMP["copper_rock"][3]}
CLIFF_TOP = [
    marked("grass", 3, [(3, 4, "2.\n32\n.2"), (11, 10, "4.\n24"), (7, 13, "2")]),
    marked("grass", 3, [(9, 3, "4..4\n2424\n.22."), (2, 11, "4.\n24"), (13, 13, "2")]),
    marked("grass", 3, [(4, 8, ".cc.\ncCcc\n.cc."), (12, 4, "4.\n24"), (10, 12, "2")], COPPER_SPOT),
]
PEBBLE = "33\n.1"
ROAD = [
    marked("road", 2, [(3, 4, PEBBLE), (11, 2, "11"), (8, 11, PEBBLE), (2, 13, "3"), (13, 9, "1")]),
    marked("road", 2, [(5, 3, "11.11\n..3.."), (12, 8, PEBBLE), (2, 9, "3"), (7, 13, "111")]),
    marked("road", 2, [(4, 6, ".33.\n3221\n.110"), (12, 3, "3"), (11, 13, PEBBLE)]),
    marked("road", 2, [(10, 5, "3"), (3, 11, "1.1\n.3."), (13, 12, "1")]),
]


def copper(variant: int) -> np.ndarray:
    """A cliff of copper-red rock: broad beds with thin dark seams between them, split by long cracks.
    The beds meet at the sides of every variant, so that a face of any width can be built. In one of
    the six the copper has bled out green."""
    r, v = RAMP["copper_rock"], RAMP["verdigris"]
    img = flat(r[2])
    waves = ([0, 0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0, 0, 0, 0], [0, 0, 0, -1, -1, -1, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0],
             [0, 0, 0, 0, 1, 1, 0, 0, 0, 0, -1, -1, 0, 0, 0, 0])
    line = waves[variant % 3]
    soft, warm, low = palette.mix(r[2], r[3], 0.55), palette.mix(r[1], r[2], 0.55), palette.mix(r[1], r[2], 0.25)
    # First row and shade: a broad bed, a thin one set back, a middle one.
    beds = [(0, r[4]), (1, r[3]), (2, soft), (5, r[2]), (7, warm), (8, r[0]), (9, low), (10, r[1]), (11, r[3]), (12, soft), (14, warm), (15, r[1])]
    for x in range(T):
        for i, (top, shade) in enumerate(beds):
            for y in range(top, beds[i + 1][0] if i + 1 < len(beds) else T):
                pixel.put(img, x, (y + line[x]) % T, shade)
    cracks = (((5, 1, 7), (13, 11, 4)), ((9, 1, 7),), ((3, 1, 7), (11, 11, 4)), ((12, 1, 7), (6, 11, 4)), ((2, 11, 4), (7, 1, 4)), ((10, 1, 7),))[variant]
    for x, y0, n in cracks:
        for i in range(n):
            px = x - i // 3
            pixel.put(img, px, (y0 + i + line[px]) % T, r[1] if i < n - 1 else r[0])
            pixel.put(img, px + 1, (y0 + i + line[px]) % T, r[4] if i % 3 else r[3])
    # Here and there two beds have grown together, so that no seam runs on forever.
    a, b, row = ((9, 14, 8), (0, 4, 8), (5, 10, 15), (2, 8, 8), (10, 15, 15), (12, 16, 8))[variant]
    for x in range(a, b):
        for k in (-1, 0, 1, 2):
            pixel.put(img, x, (row + k + line[x]) % T, (soft, r[2], r[2], warm)[k + 1])
        pixel.put(img, x, (row - 2 + line[x]) % T, r[3] if x % 3 else soft)
    # Chips on the ledges.
    for x, y in (((9, 4), (2, 13)), ((3, 5), (13, 3)), ((8, 3), (6, 13)), ((4, 4), (14, 13)), ((13, 5), (11, 13)), ((3, 3), (14, 12)))[variant]:
        pixel.put(img, x, y, r[1])
        pixel.put(img, x + 1, y, r[1])
        pixel.put(img, x, y + 1, r[3])
    if variant == 5:
        for x, y0, n in ((4, 3, 5), (5, 3, 3), (4, 11, 4), (14, 12, 2)):
            for y in range(y0, y0 + n):
                pixel.put(img, x, y, palette.mix(v[2], r[2], 0.25) if (x + y) % 3 else palette.mix(v[3], r[3], 0.3))
    return img


def boards(variant: int) -> np.ndarray:
    """A boardwalk that leads east and west: bleached boards laid across it, four to a tile."""
    b = RAMP["bleached"]
    img = flat(b[2])
    tones = (b[2], palette.mix(b[2], b[1], 0.28), b[2], palette.mix(b[2], b[3], 0.5))
    for i in range(4):
        x = i * 4
        pixel.rect(img, x, 0, 4, T, tones[i])
        pixel.rect(img, x, 0, 1, T, b[3] if i != 3 else palette.mix(b[3], b[4], 0.5))
        pixel.rect(img, x + 3, 0, 1, T, palette.mix(b[0], b[1], 0.6))
        grain = (i * 5 + variant * 3) % 11
        pixel.rect(img, x + 1 + (i + variant) % 2, grain, 1, 4, palette.mix(b[1], b[2], 0.3))
    for x in (1, 6, 9, 14):  # nails, always in the same rows
        pixel.put(img, x, 3, palette.mix(b[0], b[1], 0.7))
        pixel.put(img, x, 11, palette.mix(b[0], b[1], 0.7))
    if variant == 1:  # a worn hole and a crack
        pixel.rect(img, 5, 6, 2, 2, b[0])
        pixel.put(img, 6, 8, b[1])
        pixel.rect(img, 13, 5, 1, 5, b[1])
    elif variant == 2:  # one board from another ship, with old paint on it
        _old_paint(img, 8, "signal", ((9, 2), (10, 3), (9, 7), (10, 8), (9, 9), (8, 13), (10, 14), (9, 12)))
    elif variant == 3:  # a short board let in
        pixel.rect(img, 0, 7, 3, 1, b[0])
        pixel.rect(img, 0, 8, 3, 1, b[4])
    elif variant == 4:
        _old_paint(img, 4, "paint_teal", ((5, 3), (6, 4), (5, 9), (6, 10), (4, 11), (5, 14)))
    return img


def _old_paint(img: np.ndarray, x: int, ramp: str, gone: tuple[tuple[int, int], ...]) -> None:
    b, c = RAMP["bleached"], RAMP[ramp]
    pixel.rect(img, x, 0, 3, T, palette.mix(c[2], b[2], 0.45))
    pixel.rect(img, x, 0, 1, T, palette.mix(c[3], b[3], 0.35))
    for px, py in gone:
        pixel.put(img, px, py, b[2])


def boardwalk_side(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of the boardwalk: a beam along each side, and the tarred front beam under the board ends."""
    b, t = RAMP["bleached"], RAMP["tar"]
    img = wide(boards(0))
    p, far = PAD, T + 2 * PAD
    if not mask & tiles.N:
        pixel.rect(img, 0, p, far, 1, b[0])
        pixel.rect(img, 0, p + 1, far, 1, b[4])
    if not mask & tiles.S:
        pixel.rect(img, 0, p + 10, far, 1, b[4])
        pixel.rect(img, 0, p + 11, far, 1, b[0])
        pixel.rect(img, 0, p + 12, far, 1, b[1])
        pixel.rect(img, 0, p + 13, far, 2, palette.mix(b[1], t[2], 0.55))
        pixel.rect(img, 0, p + 15, far, 1, t[1])
        for x in (4, 12):
            pixel.rect(img, p + x, p + 12, 2, 3, b[2])
            pixel.put(img, p + x, p + 13, t[1])
    if not mask & tiles.WEST:
        for x, shade in ((0, b[0]), (1, b[4]), (2, b[1])):
            pixel.rect(img, p + x, 0, 1, far, shade)
    if not mask & tiles.E:
        for x, shade in ((15, b[0]), (14, b[1]), (13, b[3])):
            pixel.rect(img, p + x, 0, 1, far, shade)
    return img


def under_boards(water: str):
    """Water beside the boardwalk. Below its front the posts go down into the sea, and a ripple runs
    around them; to its right lies its shadow."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        w, b, t = RAMP[OTHER[water]], RAMP["bleached"], RAMP["tar"]
        img = wide((land.SHALLOW if water == "shallow" else land.DEEP)[frame])
        p, far = PAD, T + 2 * PAD
        dark, dim = palette.mix(w[0], t[1], 0.35), palette.mix(w[1], w[0], 0.4)
        if not mask & tiles.N:
            pixel.rect(img, 0, 0, far, p + 5, dark)
            pixel.rect(img, 0, p + 5, far, 3, dim)
            for x in range(far):
                if (x + frame) % 4 < 2:
                    pixel.put(img, x, p + 8, dim)
            for x in (2, 11):
                for dx, shade in ((0, b[2]), (1, b[1]), (2, t[1])):
                    pixel.rect(img, p + x + dx, 0, 1, p + 9, shade)
                pixel.rect(img, p + x, p + 6, 3, 3, t[1])
                pixel.put(img, p + x, p + 6, t[3])
                wash = (0, 1, 1, 0)[(frame + x) % 4]
                pixel.rect(img, p + x - 1 - wash, p + 9, 5 + 2 * wash, 1, w[4])
                pixel.rect(img, p + x, p + 10, 4, 1, w[3])
        if not mask & tiles.WEST:
            pixel.rect(img, 0, 0, p + 2, far, dim)
            for y in range(far):
                if (y + frame) % 4 < 2:
                    pixel.put(img, p + 2, y, dim)
        return img
    return paint


land.CALM_GRASS = marked("grass", 2, [(4, 6, BLADE), (12, 12, "1")])
land.CALM_ROAD = marked("road", 2, [(4, 7, "1"), (11, 10, "3")])
land.limestone = lambda number: copper((0, 1, 2, 3, 4, 0, 1, 5)[number % 8])
