"""The ground of Crownhaven's reef and of the Causeway: the lagoon with light on its bottom, the deep channels, coral
sand, beds of living coral, the old white stones of the bridge and the sea far below it.
Used by make_tiles_crownhaven.py.
"""

from __future__ import annotations

import numpy as np

import ground
import palette
import pixel
import tiles
from shipwright import chance
from tiles import PAD, T, Bank, facing, wide

RAMP, mix = palette.RAMPS, palette.mix
LAGOON, DEEP_SEA, SAND_RAMP, STONE = RAMP["lagoon"], RAMP["lagoon_deep"], RAMP["atoll_sand"], RAMP["bridge_stone"]


# Water ---------------------------------------------------------------------------------------------
# Sunlight draws bright, crooked lines on the bottom. Their shape stays while the light runs along them: `a` is always
# soft, `b` shines in the first half of the four frames and `c` in the second half.

LIGHT = ["""
..bbb......
.b...aa.cc.
.a.....c...
..a...c.c..
...bba...c.
..........c
""", """
cc.......
..c..bbb.
...aa...b
..a......
.b.......
""", """
.....bb.
...aa..b
.cc.....
c..a....
....aab.
.......c
""", """
bb..cc.
..aa..a
""", """
...c.
.bb..
b....
a..cc
.aa..
""", """
aabb....
....b.cc
.....a..
"""]
# For each look of the deep: which lines, and where.
DEEP_LINES = (((3, 2, 4),), ((5, 6, 10),), (), ((3, 9, 1), (3, 1, 12)))


def _lit(img: np.ndarray, lines: tuple, frame: int, soft: str, bright: str) -> None:
    for i, (which, x, y) in enumerate(lines):
        half = (frame + i) % 4 < 2
        ink = {"a": soft, "b": bright if half else soft, "c": soft if half else bright}
        ground.stamp(img, x + (0, 1, 1, 0)[(frame + i) % 4], y, LIGHT[which], ink)


# The net of light on the bottom of the shallows. Its lines cross every border of a tile at the same places, so they go
# on from tile to tile whatever stands beside whatever. `p`, `q` and `r` are the knots inside, one set for each look.
KNOTS = (((5, 4), (11, 7), (8, 12)), ((7, 6), (12, 3), (4, 11)), ((4, 7), (10, 4), (11, 12)), ((8, 3), (10, 9), (3, 13)))
THREADS = ((((0, 5), "p"), ((6, 0), "p"), ("p", "q"), ("q", (16, 5)), ("q", "r"), ((0, 13), "r"), ("r", (6, 16)), ("r", (16, 13))),
           (((0, 5), "p"), ((6, 0), "q"), ("p", "q"), ("q", (16, 5)), ("p", "r"), ((0, 13), "r"), ("r", (6, 16)), ("p", (16, 13))),
           (((0, 5), "p"), ((6, 0), "q"), ("p", "q"), ("q", (16, 5)), ("q", "r"), ((0, 13), "p"), ("r", (6, 16)), ("r", (16, 13))),
           (((0, 5), "p"), ((6, 0), "p"), ("p", "q"), ("p", (16, 5)), ("q", (16, 13)), ((0, 13), "r"), ("r", (6, 16)), ("q", "r")))
SWAY = ((0, 0), (1, 0), (1, 1), (0, 1))


def _net(img: np.ndarray, look: int, frame: int, soft: str, bright: str) -> None:
    knots = {}
    for i, name in enumerate("pqr"):
        dx, dy = SWAY[(frame + i) % 4]
        knots[name] = (KNOTS[look][i][0] + dx, KNOTS[look][i][1] + dy)
    for i, (a, b) in enumerate(THREADS[look]):
        (ax, ay), (bx, by) = (knots.get(end, end) if isinstance(end, str) else end for end in (a, b))
        steps = max(abs(bx - ax), abs(by - ay))
        bend = (1.4, -1.2, 0.9, -1.5)[(i + look) % 4]
        for k in range(steps + 1):
            t = k / steps
            bow = 4 * t * (1 - t) * bend
            x, y = round(ax + (bx - ax) * t + (bow if abs(by - ay) > abs(bx - ax) else 0)), round(ay + (by - ay) * t + (bow if abs(by - ay) <= abs(bx - ax) else 0))
            shines = (k + frame * 2 + i * 3) % 8 < 3
            if (k + i * 2 + look) % 9 == 4 and not shines:
                continue  # a thread that does not quite hold
            pixel.put(img, x % T, y % T, bright if shines else soft)


def shallow(look: int, frame: int) -> np.ndarray:
    """Knee-deep and clear: people can walk here."""
    img = ground.flat(LAGOON[2])
    _net(img, look, frame, mix(LAGOON[2], LAGOON[3], 0.26), mix(LAGOON[2], LAGOON[3], 0.62))
    if look == 2 and frame == 1:
        ground.stamp(img, 3, 11, ".w\nww", {"w": LAGOON[4]})
    return img


def deep(look: int, frame: int) -> np.ndarray:
    """A channel between the reefs. A slow swell goes over it."""
    img = ground.flat(DEEP_SEA[2])
    low = mix(DEEP_SEA[2], DEEP_SEA[1], 0.4)
    for x, y, n in (((3, 9, 7),), ((10, 3, 6),), ((1, 6, 5), (9, 13, 5)), ((5, 7, 8),))[look]:
        for i in range(n):
            pixel.put(img, (x + i + frame // 2) % T, y, low)
    _lit(img, DEEP_LINES[look], frame, mix(DEEP_SEA[2], DEEP_SEA[3], 0.35), mix(DEEP_SEA[2], DEEP_SEA[3], 0.8))
    return img


SHALLOW = [[shallow(look, f) for f in range(4)] for look in range(4)]
DEEP = [[deep(look, f) for f in range(4)] for look in range(4)]
# What lies under an edge has almost no marks: edges repeat side by side.
CALM_SHALLOW, CALM_DEEP = [ground.flat(LAGOON[2]) for _ in range(4)], [ground.flat(DEEP_SEA[2]) for _ in range(4)]
for _f in range(4):
    _net(CALM_SHALLOW[_f], 1, _f, mix(LAGOON[2], LAGOON[3], 0.18), mix(LAGOON[2], LAGOON[3], 0.45))


# Sand ----------------------------------------------------------------------------------------------

def _sand(marks: list[tuple[int, int, str]], extra: dict[str, str] | None = None) -> np.ndarray:
    soft = {"s": mix(SAND_RAMP[2], SAND_RAMP[1], 0.35), "l": mix(SAND_RAMP[2], SAND_RAMP[3], 0.7), "w": SAND_RAMP[4]}
    return ground.marked("atoll_sand", 2, marks, soft | (extra or {}))


RIPPLE = "..sss...\nss...ss.\n......ll"
SAND = [
    _sand([(2, 3, "s"), (11, 5, "ss"), (6, 10, "l"), (13, 13, "s"), (4, 14, "ll")]),
    _sand([(3, 4, RIPPLE), (9, 11, "s"), (14, 1, "l")]),
    _sand([(8, 9, RIPPLE), (3, 2, "l"), (5, 6, "s"), (12, 3, "ss")]),
    _sand([(5, 6, ".w.\nwpw\n.ss"), (12, 12, "s"), (2, 13, "ll"), (13, 2, "s")], {"p": RAMP["polyp_pink"][3]}),
    _sand([(4, 5, "p.\n.s"), (10, 11, "v\ns"), (13, 4, "ll"), (3, 12, "s")], {"p": RAMP["polyp_pink"][3], "v": RAMP["polyp_violet"][3]}),
]
CALM_SAND = _sand([(3, 5, "s"), (11, 11, "l")])
WET = [mix(SAND_RAMP[1], LAGOON[2], 0.18), mix(SAND_RAMP[2], SAND_RAMP[1], 0.55)]


def _grass(marks: list[tuple[int, int, str]], extra: dict[str, str] | None = None) -> np.ndarray:
    return ground.marked("palace_garden", 2, marks, extra)


BLADE, TUFT = "3.\n13", "3..3\n1313\n.11."
GRASS = [
    _grass([(2, 3, BLADE), (10, 6, BLADE), (5, 12, BLADE), (13, 13, "1")]),
    _grass([(8, 3, TUFT), (3, 10, BLADE), (13, 11, BLADE)]),
    _grass([(4, 5, BLADE), (11, 9, "w.w\n3w1\n131"), (2, 13, BLADE), (13, 2, BLADE)], {"w": RAMP["bougainvillea"][4]}),
]
CALM_GRASS = _grass([(4, 6, BLADE), (12, 12, "1")])


# Living coral --------------------------------------------------------------------------------------

def colony(img: np.ndarray, cx: float, cy: float, r: float, kind: str, ramp: str, wrap: bool = True) -> None:
    """One round of coral seen from above, with a dark rim and light from the top left.
    `brain` has a maze of furrows, `table` is a flat plate with rings, `horn` a thicket of pale tips, `tube` a
    cluster of open mouths."""
    c = RAMP[ramp]
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    for ox in ((-w, 0, w) if wrap else (0,)):
        for oy in ((-h, 0, h) if wrap else (0,)):
            x, y = xx + 0.5 - cx - ox, (yy + 0.5 - cy - oy) * 1.15
            far = x * x + y * y
            bump = (chance(xx - ox - int(cx), yy - oy - int(cy), 7) < 90) * 1.6 * (r / 4) if kind in ("horn", "table") else 0
            body = far <= (r - bump * 0.4) * (r - bump * 0.4)
            if not body.any():
                continue
            pixel.paint(img, far <= (r + 0.9) * (r + 0.9), mix(c[0], LAGOON[0], 0.35))
            lit = -(x * 0.6 + y * 0.8) / r
            pixel.paint(img, body, c[2])
            pixel.paint(img, body & (lit < -0.35), c[1])
            u, v = xx - ox - int(cx) + 40, yy - oy - int(cy) + 40
            if kind == "brain":
                pixel.paint(img, body & (lit > 0.3), mix(c[2], c[3], 0.6))
                maze = ((u + (v // 2 % 2) * 2 + (v // 4 % 2)) % 4 == 0) | ((v % 4 == 1) & (u % 4 < 2))
                inner = far < (r - 0.8) * (r - 0.8)
                pixel.paint(img, body & maze & inner, mix(c[1], c[2], 0.35))
                pixel.paint(img, body & maze & (lit < -0.35), mix(c[0], c[1], 0.55))
                pixel.paint(img, body & (lit > 0.62) & ~maze, c[3])
            elif kind == "table":
                ring = np.sqrt(far).astype(int) % 3 == 1
                pixel.paint(img, body & ring, mix(c[2], c[1], 0.45))
                pixel.paint(img, body & (lit > 0.5), c[3])
                pixel.paint(img, body & ~pixel.shift(body, 1, 1), c[3])
                pixel.paint(img, body & (far < 1.6), c[1])
            elif kind == "horn":
                tip = (u * 2 + v * 3) % 5 == 0
                pixel.paint(img, body & ((u + v * 2) % 4 == 1), c[1])
                pixel.paint(img, body & pixel.shift(tip, 0, 1), c[2])
                pixel.paint(img, body & tip, c[3])
                pixel.paint(img, body & tip & (lit > 0.1), c[4])
            elif kind == "tube":
                hole = (u % 3 == 1) & (v % 3 == 1)
                pixel.paint(img, body & (pixel.shift(hole, 0, -1) | pixel.shift(hole, -1, 0)), c[3])
                pixel.paint(img, body & hole, c[0])


# Colonies that cross the border of the tile are the same in every look, so that any two fit together.
BORDER = ((0.5, 3.5, 3.4, "brain", "polyp_lime"), (15.5, 11.0, 3.2, "horn", "polyp_pink"), (5.0, 15.6, 3.6, "table", "polyp_violet"),
          (11.4, 0.4, 3.0, "tube", "polyp_orange"))
INSIDE = (
    ((8.2, 7.6, 4.3, "brain", "polyp_gold"), (3.4, 9.6, 2.4, "tube", "polyp_teal"), (12.0, 5.2, 2.0, "horn", "polyp_cream")),
    ((7.4, 6.4, 3.6, "horn", "polyp_cream"), (10.8, 9.8, 3.0, "table", "polyp_teal"), (3.6, 9.2, 2.6, "brain", "polyp_pink")),
    ((8.6, 8.4, 4.4, "table", "polyp_pink"), (5.0, 4.4, 2.4, "horn", "polyp_orange"), (11.8, 4.6, 2.0, "tube", "polyp_violet")),
    ((6.8, 8.6, 3.4, "brain", "polyp_teal"), (10.8, 6.0, 3.0, "horn", "polyp_gold"), (6.6, 3.4, 2.2, "table", "polyp_lime")),
)
CORAL_FLOOR = mix(LAGOON[0], LAGOON[1], 0.3)


def coral_bed(look: int) -> np.ndarray:
    """Living coral just below the surface, so dense that nobody can set a foot in it."""
    img = ground.flat(CORAL_FLOOR)
    for y in range(T):
        for x in range(T):
            if chance(x, y, 21) < 40:
                pixel.put(img, x, y, LAGOON[1])
    for one in sorted(BORDER + INSIDE[look], key=lambda c: c[1]):
        colony(img, *one)
    # A hand of clear water lies over it, so that people and things stand out.
    for y in range(T):
        for x in range(T):
            pixel.put(img, x, y, mix("#%02x%02x%02x" % tuple(int(v) for v in img[y, x, :3]), LAGOON[1], 0.34))
    return img


CORAL = [coral_bed(look) for look in range(4)]


# The Causeway --------------------------------------------------------------------------------------

def paving(look: int) -> np.ndarray:
    """Slabs of white stone in two courses. Their joints meet at the borders of every look."""
    soft, seam, dark = mix(STONE[2], STONE[3], 0.5), mix(STONE[1], STONE[2], 0.35), mix(STONE[1], STONE[2], 0.1)
    img = ground.flat(STONE[2])
    for row, joint in ((0, (3, 9, 12, 6)[look]), (8, (11, 5, 2, 8)[look])):
        tone = (STONE[2], soft, mix(STONE[2], STONE[1], 0.14), STONE[2])[(look + row // 8 * 3) % 4]
        pixel.rect(img, 0, row, T, 8, tone)
        pixel.rect(img, 0, row, T, 1, STONE[3])
        pixel.rect(img, 0, row + 7, T, 1, seam)
        pixel.rect(img, joint, row, 1, 8, seam)
        pixel.rect(img, (joint + 1) % T, row + 1, 1, 6, STONE[3])
        pixel.put(img, joint, row + 7, dark)
    for x, y in (((5, 3), (12, 12)), ((13, 4), (8, 11), (9, 11)), ((6, 5), (7, 4), (13, 13)), ((2, 2), (13, 11)))[look]:
        pixel.put(img, x, y, seam)
        pixel.put(img, x, y + 1, STONE[3])
    if look == 2:  # a chipped corner with a tuft of grass
        ground.stamp(img, 10, 6, "g.\nGg", {"g": RAMP["palace_garden"][3], "G": RAMP["palace_garden"][2]})
    return img


def kerb(look: int) -> np.ndarray:
    """The rim of the bridge under its parapet."""
    img = ground.flat(STONE[2])
    pixel.rect(img, 0, 0, T, 1, STONE[3])
    pixel.rect(img, 0, 5, T, 1, mix(STONE[1], STONE[2], 0.3))
    pixel.rect(img, 0, 6, T, 1, STONE[3])
    pixel.rect(img, 0, 14, T, 1, STONE[1])
    pixel.rect(img, 0, 15, T, 1, STONE[0])
    pixel.rect(img, (4, 12)[look], 6, 1, 8, mix(STONE[1], STONE[2], 0.3))
    return img


def far_below(look: int, frame: int) -> np.ndarray:
    """The lagoon seen from the height of the bridge: small, slow waves on turquoise."""
    base = mix(LAGOON[2], DEEP_SEA[2], 0.42)
    img = ground.flat(base)
    light, low = mix(base, LAGOON[3], 0.42), mix(base, DEEP_SEA[1], 0.3)
    waves = (((1, 4, 4), (9, 8, 3), (4, 13, 3)), ((6, 2, 3), (12, 6, 3), (2, 10, 4)), ((3, 6, 3), (10, 12, 4)), ((8, 4, 4), (1, 8, 3), (11, 14, 3)))[look]
    for i, (x, y, n) in enumerate(waves):
        step = (frame + i + look) % 4
        for k in range(n - (step == 3)):
            pixel.put(img, (x + k + (0, 1, 1, 0)[step]) % T, y, light)
            pixel.put(img, (x + k + 1 + (0, 1, 1, 0)[step]) % T, (y + 1) % T, low)
    if look == 1 and frame == 2:
        pixel.put(img, 7, 2, LAGOON[4])
    return img


BELOW = [[far_below(look, f) for f in range(4)] for look in range(4)]


# Edges ---------------------------------------------------------------------------------------------

BEACH = Bank(4.4, [-v for v in ground.SMOOTH], 6)
SHELF = Bank(3.4, [0.2, 0.7, 1.2, 1.5, 1.6, 1.4, 1.0, 0.4, -0.2, -0.7, -1.0, -1.1, -1.1, -0.9, -0.6, -0.2], 7)
BED = Bank(2.4, [1.8, 0.9, 0.2, 0.0, 0.3, 1.1, 1.8, 0.8, 0.1, -0.2, 0.0, 0.6, 1.5, 1.0, 0.4, 1.0], 5)
TURF = ground.TURF


def _field(shape: tuple[int, ...]) -> np.ndarray:
    return np.mgrid[0:shape[0], 0:shape[1]]


def _lay(img: np.ndarray, where: np.ndarray, texture: np.ndarray) -> None:
    pixel.over(img, np.where(where[..., None], texture, 0).astype(np.uint8))


def sand_by_water(water: str):
    """A beach: dry sand, a wet band, a line of foam that breathes, then water that is almost white at first."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = BEACH.distance(mask)
        yy, xx = _field(d.shape)
        line = (0.0, 0.8, 1.5, 0.7)[frame]
        img = wide(CALM_SAND)
        pixel.paint(img, d < 3.8, WET[1])
        pixel.paint(img, (d >= 3.0) & (d < 3.8) & ((xx + yy) % 4 < 2), SAND_RAMP[2])
        pixel.paint(img, d < line + 1.0, WET[0])
        sea = d < line
        _lay(img, sea, wide((CALM_SHALLOW if water == "shallow" else CALM_DEEP)[frame]))
        if water == "shallow":
            bands = ((-4.6, mix(LAGOON[2], LAGOON[3], 0.35)), (-3.0, mix(LAGOON[2], LAGOON[3], 0.8)))
        else:
            bands = ((-4.4, mix(LAGOON[2], DEEP_SEA[2], 0.35)), (-2.4, mix(LAGOON[2], LAGOON[3], 0.5)))
        for at, shade in bands:
            pixel.paint(img, sea & (d > at), shade)
            pixel.paint(img, sea & (d <= at) & (d > at - 1.0) & ((xx + yy * 2 + frame) % 5 < 2), shade)
        pixel.paint(img, sea & (d > line - 1.0), LAGOON[4])
        pixel.paint(img, sea & (d > line - 1.0) & ((xx * 5 + yy * 3) % 11 == frame), LAGOON[3])
        pixel.paint(img, sea & (d <= line - 2.0) & (d > line - 2.9) & ((xx * 2 + yy * 3 + frame) % 9 < 4), mix(LAGOON[3], LAGOON[4], 0.45))
        return img
    return paint


def shelf(mask: int, frame: int, number: int) -> np.ndarray:
    """The rim of the reef: a pale lip, then the floor drops away in steps of darker blue."""
    d = SHELF.distance(mask)
    yy, xx = _field(d.shape)
    img = wide(CALM_DEEP[frame])
    steps = ((-3.4, mix(LAGOON[1], DEEP_SEA[2], 0.72)), (-1.6, mix(LAGOON[1], DEEP_SEA[2], 0.28)), (0.2, mix(LAGOON[2], LAGOON[1], 0.45)))
    for i, (at, shade) in enumerate(steps):
        pixel.paint(img, d > at, shade)
        pixel.paint(img, (d > at - 1.0) & (d <= at) & ((xx + yy * 2 + frame + i) % 4 < 2), shade)
    _lay(img, d > 1.6, wide(CALM_SHALLOW[frame]))
    pixel.paint(img, (d > 1.6) & (d < 3.0), mix(LAGOON[2], LAGOON[3], 0.4))
    glint = (xx * 3 + yy * 5 + frame * 2) % 13
    pixel.paint(img, (d > 1.6) & (d < 2.6) & (glint < 5), LAGOON[3])
    return img


def bed_edge(water: str):
    """Coral that grows up from the bottom: a dark foot under water, round heads, and a ripple of light around them."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        d = BED.distance(mask)
        yy, xx = _field(d.shape)
        sea = LAGOON[2] if water == "shallow" else DEEP_SEA[2]
        img = wide((CALM_SHALLOW if water == "shallow" else CALM_DEEP)[frame])
        body = d > 0
        shade = LAGOON[1] if water == "shallow" else mix(DEEP_SEA[1], DEEP_SEA[0], 0.3)
        near = pixel.shift(body, 1, 1) | pixel.shift(body, 0, 2) | pixel.shift(body, 1, 2)
        pixel.paint(img, (d > -3.0) & ((xx + yy * 2 + frame) % 5 < 3), mix(shade, sea, 0.55))
        pixel.paint(img, d > -1.6, mix(shade, sea, 0.35))
        pixel.paint(img, near & ~body, shade)
        _lay(img, body, wide(CORAL[number % 4]))
        pixel.paint(img, facing(body, -1, 0) | facing(body, 0, -1), mix(LAGOON[0], LAGOON[1], 0.5))
        pixel.paint(img, facing(body, 1, 0) | facing(body, 0, 1), mix(LAGOON[0], DEEP_SEA[0], 0.5))
        flash = (xx * 7 + yy * 3 + frame * 3) % 17 < 3
        pixel.paint(img, (d > -1.0) & (d <= 0) & flash, LAGOON[3])
        return img
    return paint


def grass_on_sand(mask: int, frame: int, number: int) -> np.ndarray:
    turf = TURF.distance(mask) > 0
    g = RAMP["palace_garden"]
    img = wide(CALM_SAND)
    pixel.paint(img, pixel.shift(turf, 0, 1) & ~turf, SAND_RAMP[1])
    _lay(img, turf, wide(CALM_GRASS))
    pixel.paint(img, facing(turf, -1, 0) | facing(turf, 0, -1), g[3])
    pixel.paint(img, facing(turf, 1, 0), g[1])
    pixel.paint(img, facing(turf, 0, 1), g[0])
    return img


def drop(top: str):
    """The end of the stones: a rim lit from the top left, the front of the slab, and nothing but air."""
    def paint(mask: int, frame: int, number: int) -> np.ndarray:
        img = wide(paving(number % 2) if top == "paving" else kerb(number % 2))
        p, far = PAD, T + 2 * PAD
        if not mask & tiles.WEST:
            pixel.rect(img, p, 0, 1, far, STONE[3])
        if not mask & tiles.E:
            pixel.rect(img, p + T - 2, 0, 1, far, STONE[1])
            pixel.rect(img, p + T - 1, 0, 1, far, STONE[0])
        if not mask & tiles.N:
            pixel.rect(img, 0, p, far, 1, STONE[0])
            pixel.rect(img, 0, p + 1, far, 1, STONE[4])
        if not mask & tiles.S:
            pixel.rect(img, 0, p + 9, far, 1, STONE[4])
            pixel.rect(img, 0, p + 10, far, 5, STONE[1])
            pixel.rect(img, 0, p + 15, far, 1, STONE[0])
            for x in (2, 10):
                pixel.rect(img, p + x, p + 10, 1, 5, mix(STONE[0], STONE[1], 0.5))
        return img
    return paint


def add_to(page) -> None:
    page.waves("shallow", SHALLOW)
    page.waves("deep", DEEP)
    page.waves("pit", BELOW)
    page.ground("sand", SAND)
    page.ground("grass", GRASS)
    page.ground("thicket", CORAL)
    page.new_row()
    page.ground("paving", [paving(v) for v in range(4)])
    page.ground("canal_rim", [kerb(v) for v in range(2)])
    page.edge("sand/shallow", sand_by_water("shallow"), 4)
    page.edge("sand/deep", sand_by_water("deep"), 4)
    page.edge("shallow/deep", shelf, 4)
    page.edge("thicket/shallow", bed_edge("shallow"), 4)
    page.edge("thicket/deep", bed_edge("deep"), 4)
    page.edge("grass/sand", grass_on_sand)
    page.edge("paving/pit", drop("paving"))
    page.edge("canal_rim/pit", drop("canal_rim"))
