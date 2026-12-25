"""The great ceiba: a tree so large that it is the village. Its crown closes the upper edge of the map, a
wooden gallery runs around its trunk, and its roots hold lamps.

The whole tree is painted once, 40 tiles wide, as it stands on `map_high_ceiba`, and then cut into three
objects. Everything else here belongs to it: lamps, gallery, ladder, hammocks, the root with the shrine.
"""

from __future__ import annotations

from functools import cache

import numpy as np

import palette
import pixel
import steady
from houses import LINE
from make_tiles_verbena import shadow
from rig import Rig
from tiles import T, facing

RAMP, mix = palette.RAMPS, palette.mix
BARK, LEAF, MOSS, FERN, WOOD, ROPE, ORCHID, AMBER, MIST, SLAB = (RAMP[n] for n in (
    "great_bark", "great_leaf", "mossy", "fern", "village_wood", "woven", "orchid", "amber_glow", "mist", "village_slab"))
COLUMNS, ROWS = 40, 22
CX = 320  # the middle of the trunk
BARK_DIM = [BARK[0], mix(BARK[1], BARK[0], 0.35), mix(BARK[2], BARK[1], 0.45), mix(BARK[3], BARK[2], 0.6), BARK[3]]


# Leaves --------------------------------------------------------------------------------------------

def foliage(img: np.ndarray, clouds: list[tuple[float, float, float]], seed: int, ramp: list[str] = LEAF, dim: float = 0.0) -> None:
    """Clouds of leaves at (x, y, radius), from the back to the front. Each is a heap of small tufts, bright
    where it faces the light and dark underneath."""
    h, w = img.shape[:2]
    rng = np.random.default_rng(seed)
    c = [mix(shade, ramp[0], dim) for shade in ramp]
    half = [mix(c[k], c[k + 1], 0.5) for k in range(4)]
    looks = ((c[0], c[0], c[1]), (c[0], c[1], half[1]), (half[0], half[1], c[2]), (c[1], c[2], half[2]), (c[1], c[2], c[3]), (half[1], half[2], c[4]))
    yy, xx = np.mgrid[-9:10, -9:10]
    for cx, cy, r in clouds:
        tufts = []
        step = 5.0
        rows = int(r / step) + 1
        for i in range(-rows, rows + 1):
            for j in range(-rows, rows + 1):
                x, y = (j + (i % 2) * 0.5) * step * 1.25, i * step * 0.9
                x, y = x + float(rng.integers(-2, 3)), y + float(rng.integers(-1, 2))
                if steady.hypot(x, y * 1.2) < r - 3:
                    tufts.append((y, x, int(rng.integers(0, 8))))
        for y, x, odd in sorted(tufts):
            light = (-0.42 * x - 0.95 * y) / r + (odd - 3.5) * 0.045
            look = looks[5 if light > 0.62 else 4 if light > 0.3 else 3 if light > -0.05 else 2 if light > -0.4 else 1 if light > -0.75 else 0]
            size = 3.6 + odd % 3 * 0.7
            left, top = int(round(cx + x)) - 9, int(round(cy + y)) - 9
            x0, y0, x1, y1 = max(left, 0), max(top, 0), min(left + 19, w), min(top + 19, h)
            if x0 >= x1 or y0 >= y1:
                continue
            part = img[y0:y1, x0:x1]
            px, py = xx[y0 - top:y1 - top, x0 - left:x1 - left], yy[y0 - top:y1 - top, x0 - left:x1 - left]
            leafy = np.where((px * 2 + py * 3 + odd) % 5 < 2, 1.0, 0.0)
            far = steady.hypot(px, py * 1.25)
            pixel.paint(part, far < size + 1 - leafy, look[0])
            upper = steady.hypot(px + 0.6, py * 1.25 + 1.4)
            pixel.paint(part, upper < size - 0.6 - leafy * 0.8, look[1])
            pixel.paint(part, (upper < size - 1.4) & (py < 0) & ((px + py * 2 + odd) % 4 < 2), look[2])


ORCHIDS = """
...o....
..oOo.o.
..mom.oO
g..g.om.
.gg.gg..
..gGg...
.g.g.gg.
"""
BROMELIAD = """
...3...3
.3..32.3
..33r23.
3332R233
.122r21.
..1221..
"""


def bloom(img: np.ndarray, x: int, y: int) -> None:
    pixel.grid(img, x, y, ORCHIDS, {"o": ORCHID[2], "O": ORCHID[3], "m": ORCHID[1], "g": FERN[1], "G": FERN[2]})


def bromeliad(img: np.ndarray, x: int, y: int) -> None:
    pixel.grid(img, x, y, BROMELIAD, {"1": FERN[0], "2": FERN[1], "3": FERN[2], "r": RAMP["hearth"][2], "R": RAMP["hearth"][3]})


def vine(img: np.ndarray, x: int, y: int, long_: int, sway: int = 2) -> None:
    """A thin vine that hangs down, with a pair of leaves here and there."""
    for k in range(long_):
        at = x + round(sway * (k / long_) ** 2)
        pixel.put(img, at, y + k, LEAF[1] if k % 5 else LEAF[2])
        if k % 6 == 3 and k > 3:
            side = 1 if k // 6 % 2 else -1
            pixel.put(img, at + side, y + k, LEAF[3])
            pixel.put(img, at + side * 2, y + k + 1, LEAF[2])


# Trunk ---------------------------------------------------------------------------------------------

EDGES = (-1.0, -0.78, -0.5, -0.24, 0.1, 0.34, 0.66, 1.0)  # between the ribs, in parts of the trunk's half width
ENDS = (320, 335, 343, 351, 347, 338, 322)  # where each root goes into the ground


def half_width(y: np.ndarray) -> np.ndarray:
    down = np.clip((y - 176) / 176.0, 0, 1)
    up = np.clip((132 - y) / 80.0, 0, 1)
    return 60 + 62 * steady.power(down, 2.4) + 20 * up ** 2


def trunk(img: np.ndarray) -> None:
    """Smooth and round where the gallery runs, and lower down ribs that widen into roots like walls. Between
    two roots there is a dark hollow."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    half = half_width(yy)
    lean = 2.2 * steady.sin(yy / 37.0)
    rng = np.random.default_rng(7)
    grain = rng.integers(0, 16, (h // 4 + 1, w // 5 + 1))[yy // 4, xx // 5]
    fine = rng.integers(0, 8, (h, w))
    across = (xx + 0.5 - CX - lean + half) / (2 * half)
    ribs = np.clip((yy - 214) / 96.0, 0, 1)
    round_ = 1.05 - np.abs(across - 0.24) * np.where(across < 0.24, 1.6, 1.32)
    tones = [BARK[0], mix(BARK[1], BARK[0], 0.3), BARK[1], mix(BARK[2], BARK[1], 0.5), BARK[2], BARK[3], BARK[4]]
    limits = (-0.2, 0.08, 0.26, 0.44, 0.7, 0.98)
    for k, end in enumerate(ENDS):
        left = CX + lean + EDGES[k] * half
        right = CX + lean + EDGES[k + 1] * half
        t = (xx + 0.5 - left) / (right - left)
        inside = (t >= 0) & (t < 1) & (yy > 40)
        gap = np.clip((yy - (end - 50)) / 50.0, 0, 1) ** 1.4 * 11
        toe = inside & (xx + 0.5 - left > gap * (k > 0)) & (right - xx - 0.5 > gap * (k < len(ENDS) - 1)) & (yy < end - 12 * (2 * t - 1) ** 2)
        hollow = inside & ~toe & (yy < end - 7)
        pixel.paint(img, hollow, BARK[0])
        pixel.paint(img, hollow & (yy > end - 15), mix(BARK[0], RAMP["jungle_earth"][1], 0.5))
        rib = 1.1 - 1.15 * t
        value = (1 - ribs) * round_ + ribs * (0.62 * rib + 0.38 * round_) + (fine - 3.5) * 0.005
        value -= 0.34 * np.clip((140 - yy) / 40.0, 0, 1)  # under the crown
        for n, tone in enumerate(tones):
            low = limits[n - 1] if n else -9
            pixel.paint(img, toe & (value >= low), tone)
        # Shallow furrows above, real seams below.
        near = (xx + 0.5 - left - gap * (k > 0) < 1.0) if k else xx < 0
        pixel.paint(img, toe & near & (ribs < 0.12) & (grain % 4 != 0) & (yy > 130), mix(BARK[2], BARK[1], 0.7) if k < 5 else mix(BARK[1], BARK[0], 0.3))
        pixel.paint(img, toe & (ribs >= 0.12) & near, mix(BARK[1], BARK[0], 0.5))
        pixel.paint(img, toe & (ribs >= 0.4) & near, BARK[0])
        # Bark: short level lines, each with a light one below.
        line = toe & (grain == 3) & (xx % 5 < 4) & (value > 0.2)
        pixel.paint(img, line & (yy % 4 == 1), mix(BARK[2], BARK[1], 0.75))
        pixel.paint(img, line & (yy % 4 == 2) & (value > 0.44), BARK[3])
        # Moss where the rain runs down.
        foot = toe & (yy > end - 40 - grain * 2)
        pixel.paint(img, foot & (t < 0.5) & (fine + (yy - end + 60) // 7 > 6) & (grain % 3 != 1), MOSS[1])
        pixel.paint(img, foot & (t < 0.36) & (fine + (yy - end + 60) // 7 > 9) & (grain % 3 != 1), MOSS[2])
        pixel.paint(img, facing(toe, 0, 1) & (yy > end - 18), BARK[0])
    body = (across >= 0) & (across < 1) & (yy > 40) & (yy < 316)
    pixel.paint(img, facing(body, -1, 0) | facing(body, 1, 0), BARK[0])


KNOT_HOLE = """
....3333.....
..333222333..
.33211111223.
.32100000122.
33210000001221
32100000000122
3210000000k122
3210000000k121
32100000kk0121
.3211kkkk0121.
.322111111221.
..2222222221..
....22221.....
"""


def details(img: np.ndarray) -> None:
    """What has grown on the trunk, and the rope around it on which the whole village has tied a string."""
    pixel.grid(img, 332, 140, KNOT_HOLE, {"0": BARK[0], "k": mix(BARK[0], BARK[1], 0.4), "1": BARK[1], "2": mix(BARK[2], BARK[1], 0.4), "3": BARK[3]})
    colors = (ORCHID[2], MOSS[2], AMBER[2], RAMP["cable_cyan"][2], RAMP["hearth"][2], "#ffffff")
    for x in range(CX - 74, CX + 79):
        part = (x - CX - 2) / 78.0
        y = 260 + round(9 * (1 - part * part))
        for k, shade in enumerate((3, 2, 1)):
            pixel.put(img, x, y + k, ROPE[shade] if (x + k) % 4 else ROPE[1])
        pixel.put(img, x, y + 3, BARK[1])
        if x % 9 == 4:
            long_ = 5 + (x * 7) % 9
            for k in range(long_):
                pixel.put(img, x, y + 3 + k, ROPE[4] if k % 2 else ROPE[3])
            pixel.rect(img, x - 1, y + 3 + long_, 2, 2, colors[(x // 9) % 6])
            pixel.put(img, x, y + 5 + long_ // 2, colors[(x // 9) % 6])
    for x, y in ((276, 150), (300, 226), (352, 232), (438, 93), (118, 71), (288, 292)):
        bloom(img, x, y)
    for x, y in ((362, 180), (266, 196), (214, 74), (366, 284)):
        bromeliad(img, x, y)


def bough(img: np.ndarray, points: list[tuple[float, float]], widths: list[float], ramp: list[str] = BARK) -> None:
    """A branch as thick as a tree: lit from above, dark below, with a line around it."""
    h, w = img.shape[:2]
    mask = Rig(w, h).limb_mask(points, widths)
    rim = pixel.grow(mask) & ~mask
    pixel.paint(img, rim, ramp[0])
    pixel.paint(img, mask, ramp[2])
    thick = max(widths)
    for deep, color in ((max(2, int(thick * 0.42)), mix(ramp[2], ramp[1], 0.5)), (max(1, int(thick * 0.2)), ramp[1])):
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -deep), color)
    pixel.paint(img, mask & ~pixel.shift(mask, 0, max(1, int(thick * 0.24))), ramp[3])
    if thick > 9:
        yy, xx = np.mgrid[0:h, 0:w]
        pixel.paint(img, mask & ~pixel.shift(mask, 0, 1) & (xx % 11 < 6), ramp[4])
        pixel.paint(img, mask & pixel.shift(mask, 0, 5) & pixel.shift(mask, 0, -3) & (xx % 19 < 5) & ((yy + xx // 19) % 4 == 0), ramp[1])


# x, y, radius. The lower edge stays above the roofs of the upper terrace.
BACK_CLOUDS = [(x, 34 + (x * 7 % 23), 40) for x in range(8, 640, 42)] + [(x, 72 + (x * 5 % 13), 22) for x in range(20, 640, 46)]
FRONT_CLOUDS = [
    (14, 16, 42), (66, 10, 46), (128, 20, 44), (186, 8, 46), (246, 18, 48), (306, 6, 50), (368, 14, 48), (430, 4, 48), (492, 16, 46), (552, 6, 48), (614, 18, 44),
    (34, 56, 32), (92, 50, 29), (152, 60, 31), (212, 50, 32), (262, 62, 27), (318, 50, 33), (372, 60, 26), (430, 50, 31), (488, 58, 27), (546, 52, 32), (606, 62, 33),
    (10, 82, 21), (60, 80, 18), (184, 80, 20), (234, 78, 18), (300, 78, 16), (344, 74, 18), (404, 72, 16), (566, 80, 20), (628, 90, 22)]


@cache
def whole() -> np.ndarray:
    """The tree from the top edge of the map to its lowest root."""
    img = pixel.new(COLUMNS * T, ROWS * T)
    foliage(img, BACK_CLOUDS, 3, dim=0.42)
    dim = BARK_DIM
    bough(img, [(300, 128), (252, 98), (186, 84), (110, 78), (30, 84)], [40, 25, 18, 13, 7], dim)
    bough(img, [(350, 124), (398, 88), (470, 72), (548, 74), (632, 66)], [40, 22, 15, 11, 6], dim)
    for points, widths in ((((250, 306), (226, 322), (204, 326), (188, 336)), (24, 17, 12, 6)), (((276, 318), (252, 336), (228, 344)), (22, 15, 8)),
                           (((392, 304), (420, 320), (446, 324), (462, 334)), (22, 16, 11, 5)), (((372, 320), (396, 338), (418, 343)), (20, 13, 7))):
        bough(img, list(points), list(widths), BARK if points[0][0] < CX else dim)
    # The high branch: broad and level enough to walk on. Its upper side is row 6 of the map.
    bough(img, [(340, 130), (376, 114), (430, 105), (480, 104), (524, 103)], [40, 27, 17, 14, 9], BARK)
    trunk(img)
    details(img)
    foliage(img, FRONT_CLOUDS, 11)
    foliage(img, [(540, 98, 18), (526, 111, 12), (554, 110, 13)], 5)
    for x, y, long_, sway in ((24, 96, 26, 2), (72, 92, 18, -2), (196, 94, 22, 2), (238, 90, 40, -3), (246, 92, 24, 2), (412, 116, 20, 2), (452, 112, 14, -2), (566, 98, 26, 2),
                              (620, 108, 30, -3), (150, 88, 14, 1)):
        vine(img, x, y, long_, sway)
    return shadow(img, 330, 334, 136, 14)


def ceiba() -> np.ndarray:
    return whole()[:, 12 * T:28 * T].copy()


def crown_left() -> np.ndarray:
    return whole()[:8 * T, :12 * T].copy()


def crown_right() -> np.ndarray:
    return whole()[:8 * T, 28 * T:].copy()


def tuft(kind: int) -> np.ndarray:
    """A branch tip that hangs in front of a roof. Its foot is five rows below, so that it lies over the house."""
    img = pixel.new(5 * T, 8 * T)
    clouds = [[(16, 8, 17), (44, 4, 19), (68, 10, 14), (30, 22, 13), (56, 20, 11)], [(12, 10, 14), (36, 6, 20), (64, 6, 18), (48, 23, 12), (22, 24, 11)]][kind]
    foliage(img, clouds, 21 + kind)
    for x, y, long_ in ((24, 32, 13), (52, 30, 18), (66, 20, 9)):
        vine(img, x - kind * 4, y, long_, 2 - kind * 3)
    return img


# What people built into the tree ----------------------------------------------------------------------

def gallery() -> np.ndarray:
    """The walk around the trunk, three planks of a village deep. Bolted to nothing: it is lashed on, and
    every knot is checked once a year."""
    w, h = 10 * T, 3 * T
    img = pixel.new(w, h)
    for i in range(12):
        y = i * 4
        pixel.rect(img, 0, y, w, 4, WOOD[2])
        pixel.rect(img, 0, y, w, 1, WOOD[3])
        pixel.rect(img, 0, y + 3, w, 1, WOOD[1])
        joint = (i * 53 + 17) % w
        for x in (joint, (joint + 74) % w):
            pixel.rect(img, x, y, 1, 4, WOOD[0])
            pixel.put(img, (x + 3) % w, y + 1, WOOD[1])
            pixel.put(img, (x - 3) % w, y + 1, WOOD[1])
        pixel.rect(img, (i * 31 + 40) % (w - 14), y + 1, 9, 1, mix(WOOD[2], WOOD[3], 0.6))
    pixel.rect(img, 0, 0, w, 1, WOOD[0])
    pixel.rect(img, 0, 1, w, 1, WOOD[4])
    for x in (0, w - 1):
        pixel.rect(img, x, 0, 1, h, WOOD[0])
    for y in range(2, h - 2, 8):  # rope around the last board on each side
        for x in (1, w - 3):
            pixel.rect(img, x, y, 2, 3, ROPE[3])
            pixel.rect(img, x, y + 3, 2, 1, ROPE[1])
    return img


def gallery_front() -> np.ndarray:
    """The beam under its front edge, the struts down to the trunk, and a rail of rope between posts."""
    f = Rig(10 * T, 4 * T)
    layers = []
    for x, foot in ((24, 44), (56, 52), (104, 108), (136, 116)):
        layers.append(f.limb([(x, 36), (foot, 62)], [5, 4], "village_wood"))
    beam = pixel.new(f.w, f.h)
    pixel.rect(beam, 0, 32, f.w, 2, WOOD[4])
    pixel.rect(beam, 0, 34, f.w, 4, WOOD[2])
    pixel.rect(beam, 0, 38, f.w, 2, WOOD[1])
    for x in range(6, f.w, 24):
        pixel.rect(beam, x, 32, 4, 8, ROPE[2])
        pixel.rect(beam, x, 32, 1, 8, ROPE[3])
        pixel.rect(beam, x + 3, 32, 1, 8, ROPE[1])
    rail = pixel.new(f.w, f.h)
    for x0 in range(4, f.w - 20, 38):
        for k in range(39):
            sag = round(3 * (1 - ((k - 19) / 19.0) ** 2))
            for y, shade in ((20, 3), (21, 1), (26, 2)):
                pixel.put(rail, x0 + k, y + sag, ROPE[shade])
    posts = [f.limb([(x, 34), (x, 18)], [4, 4], "village_wood") for x in range(4, f.w, 38)]
    knots = pixel.new(f.w, f.h)
    for i, x in enumerate(range(4, f.w, 38)):
        pixel.rect(knots, x - 2, 20, 4, 2, ROPE[4])
        color = (ORCHID[2], MOSS[2], AMBER[2], RAMP["cable_cyan"][2], RAMP["hearth"][2])[i]
        pixel.rect(knots, x + 2, 22, 1, 6, ROPE[2])
        pixel.rect(knots, x + 2, 27, 2, 2, color)
    out = pixel.new(f.w, f.h)
    for layer in layers + [beam, rail] + posts + [knots]:
        solid = layer.copy()
        solid[solid[..., 3] > 0, 3] = 255
        pixel.over(out, solid)
    return pixel.outline(out, LINE)[1 * T:]


def ladder_up() -> np.ndarray:
    """The rope ladder of the high branch. Somebody has rolled it up, out of everybody's reach but one."""
    img = pixel.new(T, 3 * T)
    for y in range(2, 26):
        for x in (4, 11):
            pixel.put(img, x, y, ROPE[3] if y % 3 else ROPE[1])
        if y % 6 == 3:
            pixel.rect(img, 4, y, 8, 1, WOOD[3])
            pixel.rect(img, 4, y + 1, 8, 1, WOOD[1])
    pixel.grid(img, 2, 25, "..333333...\n.32222221..\n3211331121.\n3213223121.\n3213113121.\n.32133121..\n..222211...\n....r......\n...r.r.....", {"1": WOOD[1], "2": WOOD[2], "3": WOOD[3], "r": ROPE[3]})
    return pixel.outline(img, LINE)


LAMP = """
...kkkk...
..k3223k..
.k322221k.
.kyyyyyyk.
.kyYYYYyk.
.kyYWWYyk.
.kyYWWYyk.
.kyYYYYyk.
.k322221k.
..kkkkkk..
"""


def root_lamp(lit: bool, frame: int = 0) -> np.ndarray:
    """A clay lamp in the hollow between two roots. The light alone is an object of its own."""
    img = pixel.new(T, 2 * T)
    clay = RAMP["hearth"]
    if not lit:
        ink = {"k": clay[0], "3": clay[2], "2": clay[1], "1": mix(clay[1], clay[0], 0.5), "y": "#8a9088", "Y": "#b7bcae", "W": "#dcdfd0"}
        pixel.grid(img, 3, 20, LAMP, ink)
        return img
    glow = ("#ffb03b", "#ffd57c", "#fff4d0")
    flame = "\n".join(row.replace("k", ".").replace("3", ".").replace("2", ".").replace("1", ".") for row in LAMP.strip("\n").split("\n"))
    pixel.grid(img, 3, 20, flame, {"y": glow[0], "Y": glow[1], "W": glow[2]})
    if frame % 2:
        pixel.put(img, 7, 24, glow[2])
    for x, y in ((1, 23), (14, 24), (2, 28), (13, 29), (7, 17), (9, 18), (4, 31), (11, 31)):
        if (x + y + frame) % 4:
            pixel.put(img, x, y, glow[0])
    return img


def low_root() -> np.ndarray:
    """The lowest root of the ceiba, which comes out of the ground once more and bends around a small lamp.
    Everybody who leaves puts a hand on it, so the bark there shines."""
    f = Rig(3 * T, 2 * T)
    out = pixel.new(f.w, f.h)
    bough(out, [(5, 29), (5.6, 21), (8.6, 14), (14, 9), (21, 7), (28, 7), (35, 9.5), (40, 14), (42.4, 21), (43, 29)], [9, 9, 9, 9, 9, 9, 9, 9, 9, 9])
    for x, y in ((16, 4), (17, 4), (18, 3), (19, 3), (20, 3), (21, 3), (22, 3), (23, 3), (25, 3), (26, 3)):
        pixel.put(out, x, y, "#fff8dc")
    pixel.grid(out, 5, 24, ".22.\n2212\n.11.", {"1": MOSS[1], "2": MOSS[2]})
    pixel.grid(out, 37, 25, "..2.\n1221\n.11.", {"1": MOSS[1], "2": MOSS[2]})
    # A flat stone, the lamp on it, and three strings people have left.
    pixel.rect(out, 15, 28, 18, 3, SLAB[2])
    pixel.rect(out, 15, 28, 18, 1, SLAB[4])
    pixel.rect(out, 15, 31, 18, 1, SLAB[0])
    clay = RAMP["hearth"]
    pixel.grid(out, 19, 18, LAMP, {"k": clay[0], "3": clay[2], "2": clay[1], "1": mix(clay[1], clay[0], 0.5), "y": AMBER[2], "Y": AMBER[3], "W": AMBER[4]})
    for x, long_, color in ((13, 9, ORCHID[2]), (30, 11, RAMP["cable_cyan"][2]), (34, 8, AMBER[2])):
        top = 12 if x < 20 else 11
        pixel.rect(out, x, top, 1, long_, ROPE[3])
        pixel.rect(out, x - 1, top + 3, 3, 2, color)
        pixel.rect(out, x - 1, top + long_, 2, 2, color)
    return shadow(pixel.outline(out, LINE), 26, 30.5, 21, 1.8)


def low_root_light(frame: int) -> np.ndarray:
    img = pixel.new(3 * T, 2 * T)
    flame = "\n".join(row.translate(str.maketrans("k321", "....")) for row in LAMP.strip("\n").split("\n"))
    pixel.grid(img, 19, 18, flame, {"y": AMBER[2], "Y": AMBER[3], "W": AMBER[4]})
    for x, y in ((15, 21), (32, 20), (17, 26), (31, 26), (23, 14), (25, 15), (20, 15), (28, 16)):
        if (x * 3 + y + frame) % 4:
            pixel.put(img, x, y, AMBER[2])
    return img


def hammock(ramp: str, frame: int) -> np.ndarray:
    """Woven cloth between two posts, wide enough for two people or one and a dog. It sways a little."""
    f = Rig(4 * T, 2 * T)
    c = RAMP[ramp]
    posts = [f.limb([(5, 31), (7, 5)], [5, 4], "village_wood"), f.limb([(59, 31), (57, 5)], [5, 4], "village_wood")]
    img = pixel.new(f.w, f.h)
    sway = (0, 1, 0, -1)[frame]
    low = 25
    for x in range(8, 57):
        part = (x - 32) / 24.0
        back = 9 + round(9 * (1 - part * part))
        front = 9 + round((low - 9) * (1 - part * part) ** 0.5) if abs(part) < 1 else 9
        shift = round(sway * (1 - part * part))
        inside = abs(x - 32) < 19
        if inside:
            stripe = (x + shift) // 3 % 4
            for y in range(back, front + 1):
                tone = c[3] if stripe == 0 else c[2] if stripe < 3 else RAMP["village_slab"][3]
                if y > front - 3:
                    tone = c[1]
                if y == back:
                    tone = c[4]
                pixel.put(img, x, y + (shift if y > back else 0), tone)
        else:
            for y in {back, (back + front) // 2, front}:
                pixel.put(img, x, y, ROPE[3])
    pillow = f.grid(".3333.\n333332\n322222\n.2222.", {"2": RAMP["village_slab"][2], "3": RAMP["village_slab"][4]}, 15, 17)
    out = pixel.outline(img, LINE)
    cloth = f.layer(img)
    return shadow(pixel.stack([cloth, pillow] + posts, LINE) if out is not None else out, 34, 30.5, 24, 1.8)


def leaf_fall() -> np.ndarray:
    """The tree sheds white floss all year round. This is why the village owns so many brooms."""
    img = pixel.new(2 * T, T)
    for x, y, rows in ((3, 5, ".44.\n4433\n.33."), (14, 9, "44.\n433"), (23, 3, ".4.\n443"), (26, 11, ".44\n433"), (9, 13, "43")):
        pixel.grid(img, x, y, rows, {"4": "#ffffff", "3": MIST[2]})
    return img


def floss_heap() -> np.ndarray:
    """What has been swept together by now, a broom beside it."""
    f = Rig(2 * T, 2 * T)
    img = pixel.new(f.w, f.h)
    pixel.grid(img, 3, 20, "......44....\n....44444...\n..44443444..\n.4443444434.\n444434434443\n433443444333\n.3333333333.", {"4": "#ffffff", "3": MIST[2]})
    broom = [f.limb([(27, 5), (22, 24)], [2, 2], "village_wood"), f.grid("..33..\n.3333.\n332323\n323232\n.2.2.2", {"2": ROPE[1], "3": ROPE[3]}, 18, 23)]
    return shadow(pixel.stack([f.layer(img)] + broom, LINE), 13, 28, 12, 1.6)
