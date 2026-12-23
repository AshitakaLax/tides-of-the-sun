"""Tiles and objects for Verbena Cay outdoors. The layout is in docs/ASSET_LAYOUT.md."""

from __future__ import annotations

import math

import numpy as np

import ground
import palette
import pixel
from rig import Rig
from tiles import T, Page

RAMP = palette.RAMPS
LINE = palette.LINE_OF


def shades(**letters: str) -> dict[str, str]:
    return palette.keys(**{k: v for k, v in letters.items()})


def small(rows: str, ink: dict[str, str], w: int = 1, h: int = 1, dx: int = 0, dy: int = 0, line: bool = True) -> np.ndarray:
    img = pixel.new(w * T, h * T)
    pixel.grid(img, dx, dy, rows, ink)
    return pixel.outline(img, LINE) if line else img


def shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """A shadow on the ground, in every other pixel, behind what is already drawn."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    m = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1
    pixel.paint(img, m & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), "#2f4a4c")
    return img


# Plants --------------------------------------------------------------------------------------------

def palm(frame: int) -> np.ndarray:
    f = Rig(48, 64)
    sway = (0, 0.8, 1.4, 0.8)[frame]
    crown = (25 + sway, 19)
    trunk = [(21, 61), (21.5, 48), (23, 34), crown]
    layers = [f.limb(trunk, [6.4, 4.6, 4.0, 3.8], "wood", lit=1, dark=2)]
    rings = f.limb_mask(trunk, [6.4, 4.6, 4.0, 3.8])
    for y in range(24, 61, 4):
        row = np.zeros_like(rings)
        row[y] = rings[y]
        pixel.paint(layers[0], row, RAMP["wood"][1])
    # Fronds from the back to the front: angle in degrees, length, droop.
    for angle, length, droop, tone in ((200, 19, 15, 0), (-25, 20, 16, 0), (250, 15, 4, 0), (-70, 16, 5, 1), (165, 21, 10, 1), (15, 21, 12, 1), (225, 20, 9, 1), (-48, 19, 8, 1), (120, 13, 6, 1), (62, 13, 7, 0)):
        a = math.radians(angle)
        points, widths = [], []
        for i in range(7):
            t = i / 6
            points.append((crown[0] + math.cos(a) * length * t + sway * t * 1.6, crown[1] + math.sin(a) * length * t * 0.8 + droop * t * t))
            widths.append((2.0, 4.2, 5.2, 5.2, 4.4, 3.2, 1.6)[i])
        mask = f.limb_mask(points, widths)
        spine = np.zeros_like(mask)
        for p, q in zip(points, points[1:]):
            spine |= f.stroke(p, q)
        yy, xx = np.mgrid[0:64, 0:48]
        # Slits between the leaflets, on the lower side of the spine.
        below = pixel.shift(spine, 0, 2) | pixel.shift(spine, 0, 3)
        mask &= ~(below & (xx % 3 == 0))
        g = RAMP["leaf"]
        img = pixel.new(48, 64)
        pixel.paint(img, mask, g[2] if tone else g[1])
        pixel.paint(img, mask & pixel.shift(spine, 0, 1), g[1])
        pixel.paint(img, mask & pixel.shift(spine, 0, -1), g[3] if tone else g[2])
        pixel.paint(img, mask & spine, g[4] if tone else g[3])
        layers.append(pixel.inner_line(img, LINE))
    nut = shades(**{"0123": "wood"})
    for x, y in ((-3, 2), (1, 3), (-1, 5)):
        layers.append(f.grid(".32.\n3221\n2211\n.11.", nut, crown[0] + x - 1, crown[1] + y - 1))
    out = pixel.stack(layers, LINE)
    return shadow(out, 25, 60.5, 12, 3.2)


FLOWERS = """
................
.....R..........
....RyR....l....
..l..R....Rl....
...lg.l..RyR.l..
.l..g.l...Rgl...
..l.gl..l..g..Y.
...lgl...l.g.YrY
...gl.Y..l.gl.Y.
.R.g.YrY..lgl.g.
RyRgl.Y.l.g..lg.
.R.gl.g..lg.lg..
.lg.lg.l.gl.g...
..lgg.lg.g.lg...
...g...gg..g....
................
"""


def grass_blades(frame: int) -> np.ndarray:
    """Knee-high grass. The tips lean with the wind."""
    img = pixel.new(T, T)
    g = RAMP["leaf"]
    lean = (0, 1, 2, 1)[frame]
    for i, (x, tall, tone) in enumerate(((1, 8, 1), (4, 11, 2), (6, 9, 1), (8, 12, 2), (11, 10, 1), (13, 11, 2), (3, 7, 2), (9, 7, 3), (14, 6, 3))):
        for k in range(tall):
            t = k / tall
            px = x + round((lean + (i % 3 - 1)) * t * t * 1.3)
            shade = g[1] if t < 0.3 else g[tone] if t < 0.8 else g[min(tone + 1, 4)]
            pixel.put(img, px, 15 - k, shade)
            if t < 0.55:
                pixel.put(img, px + 1, 15 - k, g[max(tone - 1, 1)])
    pixel.paint(img, (img[..., 3] == 0) & pixel.shift(img[..., 3] > 0, 0, -1) & (np.arange(T)[:, None] > 10), g[0])
    return img


# Stone and coral -----------------------------------------------------------------------------------

ROCK = """
................
................
.....3444.......
...344433332....
..34443332221...
..444333322211..
.34433332221110.
.33333222221110.
.32232222211110.
.22222221111100.
.22122211111100.
..1112211110100.
...11111110000..
"""
ROCK_B = """
................
................
................
................
................
.........443....
........443321..
........433221..
..3443..332210..
.344332.322110..
.443322122110...
.332221011100...
.222110.........
..1110..........
"""
CORAL = """
................
................
....c......c....
..c.cb..c..cb...
..cb.b..cb.b..c.
...b.bc..bbb.cb.
.c.bbb.c..ba.b..
.cb.ba.cb.b.bb..
..bbba..bba.ba..
...bba.bbabba...
....bbabbbba....
....abbbbaa.....
.....aabaa......
"""
CORAL_B = """
................
................
................
.....cccc.......
...ccbbbbcb.....
..cbbabbabbb.c..
..bbabbabbab.cb.
.cbabbabbabbacb.
.bbbabbabbabaab.
.babbabbabbaab..
..abbabbaabaa...
...aabaaaaa.....
"""


def coral(rows: str, ramp: str, frame: int = 0) -> np.ndarray:
    """Coral a hand under water: its foot takes on the color of the sea, and a ripple crosses it."""
    r = RAMP[ramp]
    img = small(rows, {"a": r[1], "b": r[2], "c": r[3]}, dy=1)
    sea = RAMP["shallow"][1]
    for y in range(T):
        part = 0.0 if y < 5 else 0.18 if y < 9 else 0.36 if y < 12 else 0.55
        for x in range(T):
            if img[y, x, 3]:
                pixel.put(img, x, y, palette.mix("#%02x%02x%02x" % tuple(int(v) for v in img[y, x, :3]), sea, part))
    if ramp != "static" or frame:
        y = 6 + frame * 2
        for x in range((frame * 5) % 7, T, 7):
            for k in range(2):
                if (x + k) < T and img[y, x + k, 3]:
                    pixel.put(img, x + k, y, RAMP["shallow"][3])
    return img


def stones(img: np.ndarray, mask: np.ndarray, tall: int, wide: int, seed: int) -> None:
    """Dressed blocks: each lit on top and left, dark at the joint, a few darker or mossy."""
    r = RAMP["rock"]
    h, w = mask.shape
    yy, xx = np.mgrid[0:h, 0:w]
    row = yy // tall
    x = xx + (row % 2) * (wide // 2)
    key = (row * 7 + (x // wide) * 5 + seed) % 11
    pixel.paint(img, mask, r[2])
    pixel.paint(img, mask & (key < 3), palette.mix(r[2], r[3], 0.5))
    pixel.paint(img, mask & (key == 7), palette.mix(r[2], r[1], 0.45))
    pixel.paint(img, mask & ((yy % tall == 0) | (x % wide == 0)), r[3])
    pixel.paint(img, mask & ((yy % tall == tall - 1) | (x % wide == wide - 1)), r[1])
    pixel.paint(img, mask & (key == 4) & (yy % tall > 1) & ((xx + yy) % 3 > 0) & (yy % tall < tall - 1), palette.mix(RAMP["leaf"][2], r[2], 0.45))


def arch() -> np.ndarray:
    """One bay of the aqueduct: two pillars, a round arch, and the old water channel on top."""
    w, h = 80, 80
    img = pixel.new(w, h)
    r = RAMP["rock"]
    yy, xx = np.mgrid[0:h, 0:w]
    cx, spring, radius = 40, 42, 24
    dist = np.hypot(xx + 0.5 - cx, (yy + 0.5 - spring) * 1.0)
    opening = ((dist < radius) & (yy < spring)) | ((yy >= spring) & (abs(xx + 0.5 - cx) < radius))
    wall = (yy >= 9) & ~opening
    stones(img, wall, 6, 11, 3)
    # The ring of wedge stones around the arch.
    ring = (dist >= radius) & (dist < radius + 6) & (yy < spring)
    angle = np.degrees(np.arctan2(spring - yy - 0.5, xx + 0.5 - cx))
    pixel.paint(img, ring, r[3])
    pixel.paint(img, ring & (angle % 18 < 2.6), r[1])
    pixel.paint(img, ring & (dist >= radius + 5), r[1])
    pixel.paint(img, ring & (dist < radius + 1), r[1])
    key = ring & (abs(xx + 0.5 - cx) < 4)
    pixel.paint(img, key, r[4])
    pixel.paint(img, key & ((abs(xx + 0.5 - cx) > 3) | (dist < radius + 1)), r[1])
    # Imposts where the arch springs, and wider feet.
    for x0 in (0, 64):
        pixel.rect(img, x0, spring - 1, 16, 1, r[4])
        pixel.rect(img, x0, spring, 16, 2, r[3])
        pixel.rect(img, x0, spring + 2, 16, 1, r[0])
        pixel.rect(img, x0, 74, 16, 1, r[4])
        pixel.rect(img, x0, 75, 16, 4, r[2])
        pixel.rect(img, x0, 79, 16, 1, r[0])
        pixel.rect(img, x0 + 12, 75, 4, 4, r[1])
        pixel.rect(img, x0 + 7, 75, 1, 4, r[1])
    # The underside of the arch is in shade.
    under = (dist >= radius - 0.2) & (dist < radius + 1.2) & (yy < spring)
    pixel.paint(img, under, r[0])
    for x0, shade in ((15, r[1]), (64, r[3])):
        pixel.rect(img, x0, spring + 3, 1, 31, shade)
    pixel.rect(img, 13, spring + 3, 3, 31, r[1])
    # Channel: a rim, a strip of water, and a ledge with a shadow under it.
    pixel.rect(img, 0, 1, w, 1, r[4])
    pixel.rect(img, 0, 2, w, 1, r[2])
    pixel.rect(img, 0, 3, w, 2, RAMP["shallow"][2])
    for x in range(4, w, 13):
        pixel.rect(img, x, 3, 5, 1, RAMP["shallow"][3])
    pixel.rect(img, 0, 5, w, 1, r[4])
    pixel.rect(img, 0, 6, w, 2, r[3])
    pixel.rect(img, 0, 8, w, 1, r[1])
    pixel.rect(img, 0, 9, w, 1, r[0])
    for x in range(9, w, 16):
        pixel.rect(img, x, 5, 1, 3, r[1])
    pixel.rect(img, 0, 0, w, 1, r[0])
    # Ivy hanging from the ledge.
    g = RAMP["leaf"]
    for x, drop in ((3, 16), (6, 9), (26, 7), (57, 6), (70, 12), (74, 20), (77, 9)):
        for k in range(drop):
            px = x + (k // 3 % 2)
            pixel.put(img, px, 9 + k, g[2] if k % 3 else g[3])
            pixel.put(img, px + 1, 9 + k, g[1])
            if k % 4 == 1:
                pixel.put(img, px - 1, 9 + k, g[2])
    solid = img[..., 3] > 0
    edge = solid & ~(pixel.shift(solid, 1, 0) & pixel.shift(solid, -1, 0) & pixel.shift(solid, 0, -1))
    pixel.paint(img, edge & (yy > 9), r[0])
    return img


# Wood and small things -----------------------------------------------------------------------------

WOODS = shades(**{"0123": "driftwood"})
LOG = """
................................................
................................................
..........aa....................................
.........a33.................aa.................
..........a32...............a32a................
...aaaaaaaaa32aaaaaaaaaaaaaaa32aaaaaaaaaa.......
..a3333aa333333333333333333333333333333333aa....
.a333233a3332222222233322222222222333222222aa...
a3322233a22222222222222222222222222222222222a...
a3232133a22111112222222222111111122222221122aa..
a3222233a222222222222222222222222222222222222a..
a3333333a21122222221111111122222222211111122a...
.a33333aa111111111111111111111111111111111aa....
..aaaaa.aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.....
"""


def lying_log(f: Rig, x: float, y: float, length: float, thick: float, tilt: float = 0, ramp: str = "wood") -> list[np.ndarray]:
    """A trunk on its side: a round cut end on the left, bark lines along it."""
    r = RAMP[ramp]
    a, b = (x + thick / 2, y), (x + length - thick / 2, y + tilt)
    img = f.tone(f.limb_mask([a, b], [thick, thick * 0.86]), r, lit=0, dark=0)
    mask = img[..., 3] > 0
    top = mask & ~pixel.shift(mask, 0, 2)
    low = mask & ~pixel.shift(mask, 0, -2)
    pixel.paint(img, top, r[3])
    pixel.paint(img, low, r[1])
    n = int(length)
    for k, off in enumerate((-0.18, 0.1, 0.3)):
        for i in range(int(thick) + k * 3, n - 4):
            if (i * 5 + k * 7) % 13 < 7:
                t = i / n
                px, py = round(x + i), round(y + off * thick + tilt * t)
                if mask[min(py, f.h - 1), min(px, f.w - 1)]:
                    pixel.put(img, px, py, r[1])
    end = f.limb_mask([a], [thick])
    pixel.paint(img, end, r[1])
    inner = f.limb_mask([a], [thick - 1.6])
    pixel.paint(img, inner, RAMP["wood"][4] if ramp == "wood" else r[3])
    pixel.paint(img, f.limb_mask([a], [thick - 4]) & ~f.limb_mask([a], [thick - 6]), r[2])
    return [f.layer(img)]


def log() -> np.ndarray:
    f = Rig(48, 16)
    layers = [f.limb([(17, 6), (15, 2)], [3, 2.2], "driftwood"), f.limb([(33, 6), (36, 2.4)], [3, 2], "driftwood")]
    layers += lying_log(f, 1.5, 9.4, 45, 10, 0, "driftwood")
    out = pixel.stack(layers, LINE)
    return shadow(out, 25, 14.4, 23, 2)


def log_jam() -> np.ndarray:
    f = Rig(48, 32)
    layers = lying_log(f, 6, 9, 38, 9, 3, "driftwood")
    layers += lying_log(f, 1.5, 16.5, 40, 9.4, -3, "wood")
    layers += [f.limb([(30, 14), (35, 6)], [2.6, 1.8], "wood"), f.limb([(11, 16), (8, 9)], [2.6, 1.8], "wood")]
    layers += lying_log(f, 4, 25, 42, 10, 0, "driftwood")
    layers += [f.grid(".33.\n3223\n.22.", shades(**{"0123": "leaf"}), 21, 17), f.grid("3.\n22", shades(**{"0123": "leaf"}), 36, 20)]
    out = pixel.stack(layers, LINE)
    return shadow(out, 25, 30, 23, 2)


def pier_beam() -> np.ndarray:
    """Timber of the old landing: two snapped posts and the boards that fell across them."""
    f = Rig(48, 32)
    layers = [f.limb([(8, 29), (7, 8)], [5, 4.6], "wood", dark=2), f.limb([(39, 29), (40.5, 12)], [5, 4.6], "wood", dark=2)]
    layers.append(f.cloth([(4.6, 9), (5.6, 4), (6.6, 7), (8, 3.4), (9.6, 9)], "wood", line=False))
    layers.append(f.cloth([(38, 13), (39, 8), (40.4, 11), (42, 7), (43, 13)], "wood", line=False))
    for (x0, y0), (x1, y1) in (((2, 15), (46, 23)), ((1, 25), (44, 15))):
        layers.append(f.limb([(x0, y0), (x1, y1)], [4.6, 4.2], "wood"))
        n = 40
        grain = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, RAMP["wood"][1]) for i in range(4, n - 2) if i % 9 < 5]
        layers.append(f.dots(grain))
    layers.append(f.dots([(9, 16.6, RAMP["wood"][0]), (39, 21.4, RAMP["wood"][0]), (8, 23.6, RAMP["wood"][0]), (39, 16.4, RAMP["wood"][0])]))
    rope = RAMP["canvas"]
    layers.append(f.limb([(36.6, 18), (43.4, 19)], [3, 3], "canvas", dark=1))
    layers.append(f.dots([(37 + i * 2, 18 + i % 2, rope[1]) for i in range(4)]))
    out = pixel.stack(layers, LINE)
    return shadow(out, 24, 30, 20, 2)


FENCE = """
................
......3332......
......3221......
2222222212222222
3333333213333333
1111112210111111
......2221......
......2221......
2222222212222222
3333333213333333
1111112210111111
......2221......
......2221......
......2211......
......1110......
"""
SIGN = """
...3333333333...
..3222222222210.
..3211121122210.
..3222222222210.
..3211211121210.
..3222222222110.
..1111111111100.
...00032210000..
......32210.....
......32210.....
......22210.....
......22110.....
......22110.....
.....222110.....
....g2g1110g....
"""
BUCKET = """
.....ssss.......
...ss....ss.....
..s........s....
..s33333333s....
..3wwwwwwww2....
..32wWWwww21....
..s33222211s....
..sssmmmmmss....
...33222211.....
...33222211.....
...ssmmmmss.....
...32222111.....
....222111......
"""
CHEST_CLOSED = """
...333333333....
..32222222221...
.3bb2222222bb1..
.3bb2222222bb1..
.2bb2222222bb1..
.bbbbbTTbbbbbb..
.3bb22tM2221bb..
.3bb22tt2221bb..
.2bb22222221bb..
.2bb22222211bb..
.bbbbbbbbbbbbb..
.111111111111...
"""
CHEST_OPEN = """
..bbbbbbbbbbb...
.b33333333333b..
.b22222222222b..
.b22222222222b..
.bbbbbbbbbbbbb..
.0000000000000..
.0k0000000000k..
.bbbbbTTbbbbbb..
.3bb22tM2221bb..
.3bb22tt2221bb..
.2bb22222221bb..
.2bb22222211bb..
.bbbbbbbbbbbbb..
.111111111111...
"""


def chest(rows: str) -> np.ndarray:
    b = RAMP["brass"]
    ink = shades(**{"0123": "wood"}) | {"b": b[1], "t": b[2], "T": b[3], "M": b[0], "k": b[2]}
    img = small(rows, ink, dx=0, dy=15 - len(rows.strip("\n").split("\n")))
    return img


def trough() -> np.ndarray:
    r = RAMP["rock"]
    img = pixel.new(32, 16)
    pixel.rect(img, 1, 3, 30, 11, r[2])
    pixel.rect(img, 1, 3, 30, 1, r[4])
    pixel.rect(img, 1, 4, 30, 1, r[3])
    pixel.rect(img, 3, 5, 26, 3, RAMP["shallow"][2])
    pixel.rect(img, 3, 5, 26, 1, RAMP["shallow"][0])
    for x in (6, 15, 22):
        pixel.rect(img, x, 6, 4, 1, RAMP["shallow"][3])
    pixel.rect(img, 1, 8, 30, 1, r[4])
    pixel.rect(img, 1, 9, 1, 5, r[3])
    pixel.rect(img, 29, 9, 2, 5, r[1])
    pixel.rect(img, 1, 13, 30, 1, r[1])
    for x, y in ((9, 9), (20, 9), (14, 11)):
        pixel.rect(img, x, y, 1, 3, r[1])
        pixel.rect(img, x + 1, y, 1, 3, r[3])
    for x in (4, 5, 6, 24, 25):
        pixel.put(img, x, 9 + x % 2, RAMP["leaf"][2])
    out = pixel.outline(img, LINE)
    return shadow(out, 17, 14.4, 16, 1.8)


def rope_ladder() -> np.ndarray:
    img = pixel.new(16, 48)
    c, w = RAMP["canvas"], RAMP["wood"]
    for x in (4, 11):
        for y in range(48):
            pixel.put(img, x + (y // 12) % 2, y, c[3] if y % 3 else c[1])
    for y in range(3, 47, 6):
        shift = (y // 12) % 2
        pixel.rect(img, 3 + shift, y, 10, 1, w[4])
        pixel.rect(img, 3 + shift, y + 1, 10, 1, w[2])
        for x in (4, 11):
            pixel.put(img, x + shift, y, c[3])
            pixel.put(img, x + shift, y + 1, c[1])
    return pixel.outline(img, LINE)


DIG_COVERED = """
................
................
................
................
......22........
....223322......
...23333332.2...
..2333233322....
..23233333232...
...2233322221...
.2..1222211..2..
.....1111.......
"""
DIG_DUG = """
................
................
................
....22222.......
..2233333222....
.233110001332...
.2310000001332..
.2100000000132..
.2310000001132..
.1231110011221..
..11222222211...
....111111......
"""
SPARKLE = ["""
.......w.......
......wYw......
.......w.......
""", """
.......w.......
.......w.......
......wYw......
.....wYYYw.....
......wYw......
.......w.......
.......w.......
""", """
.......y.......
.......w.......
.......w.......
....w..Y..w....
.....wYYYw.....
ywwwYYYYYYYwwwy
.....wYYYw.....
....w..Y..w....
.......w.......
.......w.......
.......y.......
""", """
....y......y...
.......w.......
......wYw......
.......w.......
...............
....y......y...
"""]


def sparkle(frame: int) -> np.ndarray:
    rows = SPARKLE[frame].strip("\n")
    return small(rows, {"w": "#fff3b0", "Y": "#ffffff", "y": "#f8d970"}, dy=8 - len(rows.split("\n")) // 2, line=False)


def build() -> Page:
    page = Page()
    page.animated("deep", ground.DEEP)
    page.animated("shallow", ground.SHALLOW)
    page.new_row()
    page.ground("sand", ground.SAND)
    page.ground("grass", ground.GRASS)
    page.ground("road", ground.ROAD)
    page.new_row()
    page.ground("pier", [ground.planks(v) for v in range(3)])
    page.ground("cliff", [ground.limestone(v) for v in range(4)])
    page.ground("cliff_top", ground.CLIFF_TOP)
    page.ground("stairs", [ground.steps()])
    page.edge("shallow/deep", ground.reef_edge, 4)
    page.edge("sand/shallow", ground.sand_by_water, 4)
    page.edge("grass/sand", ground.grass_on_sand)
    page.edge("road/grass", ground.road_in_grass)
    page.edge("road/sand", ground.road_on_sand)
    page.edge("cliff_top/grass", ground.cliff_rim)
    page.edge("thicket/grass", ground.hedge)

    page.thing("palm", [[palm(f) for f in range(4)]])
    page.new_row()
    page.thing("arch", arch())
    page.thing("log", log())
    page.thing("log_jam", log_jam())
    page.thing("pier_beam", pier_beam())
    page.new_row()
    page.thing("sign", small(SIGN, shades(**{"0123": "wood"}) | {"g": RAMP["leaf"][2]}, 1, 2, 0, 16))
    page.thing("rope_ladder", rope_ladder())
    page.thing("trough", trough())
    stone = shades(**{"01234": "rock"})
    page.thing("rock", shadow(small(ROCK, stone, dy=2), 9, 14, 8, 2))
    page.thing("rock_b", shadow(small(ROCK_B, stone, dy=1), 8, 14, 8, 2))
    page.thing("fence", small(FENCE, shades(**{"0123": "wood"})))
    page.thing("bucket", small(BUCKET, shades(**{"0123": "wood"}) | {"s": RAMP["iron"][1], "m": RAMP["iron"][2], "w": RAMP["shallow"][2], "W": RAMP["shallow"][3]}, dx=1, dy=2))
    red, gold = RAMP["coral_pink"], RAMP["coral_gold"]
    page.thing("flowers", small(FLOWERS, {"R": red[2], "Y": gold[3], "y": gold[3], "r": gold[1], "l": RAMP["leaf"][2], "g": RAMP["leaf"][1]}, line=False))
    page.new_row()
    page.thing("tall_grass", [[grass_blades(f) for f in range(4)]])
    page.thing("coral", [[coral(CORAL, "coral_pink", f) for f in range(4)]])
    page.thing("coral_b", [[coral(CORAL_B, "coral_gold", f) for f in range(4)]])
    page.new_row()
    page.thing("grey_coral", coral(CORAL, "static"))
    page.thing("grey_coral_b", coral(CORAL_B, "static"))
    page.thing("chest", [[chest(CHEST_CLOSED)], [chest(CHEST_OPEN)]], ["closed", "open"])
    sand = {"0": RAMP["sand"][0], "1": RAMP["sand"][1], "2": RAMP["sand"][2], "3": RAMP["sand"][4]}
    page.thing("dig_spot", [[small(DIG_COVERED, sand, dy=2, line=False)], [small(DIG_DUG, sand, dy=2, line=False)]], ["covered", "dug"])
    page.thing("sparkle", [[sparkle(f) for f in range(4)]])
    return page


if __name__ == "__main__":
    build().save("verbena_cay")
