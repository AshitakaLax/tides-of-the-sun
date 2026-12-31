"""Things that move on the Starlight Shoals: lanterns in the sky, bottles in the sand, the diving bell with its winch,
and what one meets on a zip-line: Tessa from behind, gulls, and the hook at the end.

Every state is one row, and a `.json` beside each picture names the rows and says what shines at night.
`diving_bell_lights` has the frames of the bell and holds only its lamp and its warm windows.
"""

from __future__ import annotations

import json
import math

import numpy as np

import palette
import pixel
import steady
from rig import Point, Rig, add, between

RAMP = palette.RAMPS
LINE = palette.LINE_OF


def mix(a: str, b: str, t: float) -> str:
    """A color between two of one ramp, which gets the outline of the first."""
    color = palette.mix(a, b, t)
    LINE.setdefault(pixel.rgb(color), LINE[pixel.rgb(a)])
    return color


def save(name: str, states: dict[str, list[np.ndarray]], glow: bool = False) -> None:
    rows = list(states.values())
    h, w = rows[0][0].shape[:2]
    assert len({len(row) for row in rows}) == 1, name
    note: dict = {"frame": [w, h]} | ({"states": list(states)} if len(states) > 1 else {}) | ({"glow": True} if glow else {})
    pixel.save(pixel.sheet(rows, len(rows[0])), f"props/{name}.png")
    (pixel.ASSETS / f"props/{name}.json").write_text(json.dumps(note) + "\n")


def oval(f: Rig, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return pixel.shape(f.w, f.h, lambda d, s: d.ellipse([(cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s], fill=255))


def field(f: Rig) -> tuple[np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:f.h, 0:f.w]
    return xx, yy


# Sky lanterns --------------------------------------------------------------------------------------
# Oiled paper over two hoops, with a flame below. Each carries a name, three strokes of a brush, except the first of
# the evening, which is blank. The flame breathes, and the light in the paper with it.

PAPER = {"gold": "star_lantern", "pink": "lantern_pink", "blue": "lantern_sky", "violet": "star_violet", "green": "lantern_green", "blank": "lantern_blank", "red": "varek_red"}
HALF = (3.2, 4.6, 5.5, 6, 6, 6, 6, 5.8, 5.6, 5.2, 4.8, 4.4, 4)  # half the width of the paper, row by row
NAMES = {"gold": "xx.xxx\n......\nxxxx.x", "pink": "xxxx..\n......\nx.xxxx", "blue": "x.xxxx\n......\nxxx.xx",
         "violet": "xxx.xx\n......\nxx.x..", "green": "xxxxx.\n......\nxx.xxx", "red": "xx.xxx\n......\nxxxx.x"}


def sky_lantern(color: str, i: int) -> np.ndarray:
    f = Rig(16, 24)
    xx, yy = field(f)
    r, a = RAMP[PAPER[color]], RAMP["amber"]
    paper = np.zeros((24, 16), bool)
    for n, half in enumerate(HALF):
        paper[1 + n] = np.abs(xx[0] + 0.5 - 8) <= half
    breath = (0.0, 0.7, 1.3, 0.6)[i]
    far = steady.hypot((xx + 0.5 - 7.8) * 1.05, (yy + 0.5 - 13.5) * 0.9)
    img = pixel.new(16, 24)
    pixel.paint(img, paper, r[2])
    pixel.paint(img, paper & (far > 9.4 + breath), mix(r[2], r[1], 0.55))
    pixel.paint(img, paper & (far < 6.0 + breath), r[3])
    pixel.paint(img, paper & (far < 2.6 + breath), r[4])
    pixel.paint(img, paper & (yy == 13), r[1])
    pixel.grid(img, 5, 5, NAMES.get(color, "."), {"x": mix(r[1], r[0], 0.6)})
    out = pixel.outline(img, LINE)
    # Two cords run together at the wick. They stay one pixel wide, so they get no outline.
    sway = (0, 0, 1, 0)[i]
    for left, right, y in ((4, 11, 15), (5, 10, 16), (5, 10, 17), (6, 9, 18), (6, 9, 19)):
        shift = sway if y > 17 else 0
        pixel.put(out, left + shift, y, r[1])
        pixel.put(out, right + shift, y, r[1])
    pixel.rect(out, 6 + sway, 20, 4, 1, r[0])
    flame = (".b.\naba\nabba\n.aa.", ".b.\nabb\nabba\n.aa.", "..b\n.ba\nabba\n.aa.", ".b.\nbba\nabba\n.aa.")[i]
    pixel.grid(out, 6 + sway, 16, flame, {"a": a[3], "b": a[4]})
    return out


# Messages in bottles -------------------------------------------------------------------------------
# Under sand only the neck shows, and a light that comes and goes. Dug out, each shines in the color it smells of.

BOTTLE = """
.....cck....
.....ckk....
....LGggd...
.....Lgd....
.....Lgd....
...LLGggd...
..LGGggggd..
..LGNNNNgd..
..LGNxxNgd..
..LGNNNNgd..
..LGNxNNgd..
..LGNNNNgd..
..GGggggdd..
...dddddd...
"""
SCENTS = {"marigold": "bottle_marigold", "cocoa": "bottle_cocoa", "tar": "bottle_tar"}


def bottle(scent: str, i: int) -> np.ndarray:
    r, paper = RAMP[SCENTS[scent]], RAMP["star_sand"]
    bright = i in (1, 2)
    ink = {"d": r[1], "g": r[2] if bright else mix(r[2], r[1], 0.3), "G": r[3], "L": r[4] if bright else r[3], "x": paper[1], "N": paper[3], "c": RAMP["wood"][2], "k": RAMP["wood"][1]}
    img = pixel.new(16, 16)
    pixel.grid(img, 2, 1, BOTTLE, ink)
    img = pixel.outline(img, LINE)
    # A few grains of its light on the ground, more when it is bright.
    for x, y in (((1, 13), (14, 12)), ((1, 11), (14, 10), (13, 14), (2, 14)), ((0, 9), (15, 8), (14, 13), (1, 13), (12, 15)), ((1, 12), (14, 11), (2, 15)))[i]:
        if img[y, x, 3] == 0:
            pixel.put(img, x, y, r[3] if (x + y) % 2 else r[2])
    return img


def buried(i: int) -> np.ndarray:
    r = RAMP["bottle_sand"]
    bright = (0, 1, 2, 1)[i]
    img = pixel.new(16, 16)
    neck = "...cc\n...ck\n..LgL\n..Lgd\n.LGgd\n.LGgd"
    pixel.grid(img, 6, 5, neck, {"c": RAMP["wood"][2], "k": RAMP["wood"][1], "g": r[2], "G": r[2 + (bright > 0)], "L": r[3 + (bright > 1)], "d": r[1]})
    img = pixel.outline(img, LINE)
    img[11:] = 0  # the sand closes around it
    ring = [((5, 11), (12, 11), (6, 12), (11, 12), (8, 12)), ((4, 11), (13, 11), (5, 12), (12, 12), (7, 12), (10, 12)),
            ((3, 11), (14, 11), (4, 12), (13, 12), (6, 13), (11, 13), (8, 13), (7, 12), (10, 12)), ((4, 11), (13, 11), (5, 12), (12, 12), (7, 12), (10, 12))][i]
    pixel.rect(img, 7, 11, 5, 1, r[3] if bright else r[2])
    for x, y in ring:
        pixel.put(img, x, y, r[3] if bright == 2 else r[2])
    return img


# The gull ------------------------------------------------------------------------------------------
# It has always flown here. Whoever hangs on a rope and rings bells is the one who is in the way.

GULL_INK = {"w": RAMP["white"][3], "u": RAMP["white"][2], "v": RAMP["white"][1], "k": RAMP["slate"][0], "o": RAMP["amber"][2], "O": RAMP["amber"][3], "q": RAMP["amber"][1], "X": RAMP["eye"][0]}
GULL = {"near": """
....wwuu....
...wwwwuu...
..kwwwwwuk..
..wkkwwkkv..
..wOXwwXOv..
..wwooOowv..
..wwoOOouv..
..uwwoquvv..
.wwwwqquuvv.
.wwwwwuuuvv.
.wwwwwuuuvv.
.uwwwuuuvvv.
..uuuuuvvv..
...oo.oo....
..o.o.o.o...
""", "nearer": """
..wwuu..
.kwwwuk.
.wkwwkv.
.wXooXv.
.uwoOuv.
.wwqquv.
wwwuuuvv
.wuuuvv.
..uuvv..
..o..o..
""", "far": """
.wuv.
kwowk
.uov.
.uvv.
"""}
# One wing, to the left of the body: shoulder, joint and tip, for each beat; and how broad it is.
WINGS = {"near": (((-4, 10), (-9, 3), (-14, 1), 5.0), ((-4, 10), (-10, 7), (-15, 9), 4.6), ((-4, 11), (-9, 13), (-13, 19), 5.0)),
         "nearer": (((-3, 10), (-6, 5), (-9, 4), 3.4), ((-3, 10), (-6, 9), (-10, 10), 3.0), ((-3, 11), (-6, 13), (-8, 16), 3.4)),
         "far": (((-2, 11), (-4, 9), (-5, 8), 1.6), ((-2, 11), (-4, 11), (-6, 11), 1.4), ((-2, 12), (-4, 13), (-5, 14), 1.6))}


def gull(size: str, i: int) -> np.ndarray:
    f = Rig(32, 24)
    xx, yy = field(f)
    beat = (0, 1, 2, 1)[i]
    a, b, c, broad = WINGS[size][beat]
    white, grey = RAMP["white"], RAMP["slate"]
    lift = (1, 0, -1, 0)[i] if size != "far" else 0
    layers = []
    for side in (-1, 1):
        at = [(16 - side * x, y + lift) for x, y in (a, b, c)]
        mask = f.limb_mask(at, [broad, broad * 0.92, broad * 0.35])
        wing = pixel.new(32, 24)
        pixel.paint(wing, mask, grey[3] if side < 0 else mix(grey[3], grey[2], 0.5))
        pixel.paint(wing, mask & ~pixel.shift(mask, 0, 1), white[3] if side < 0 else white[2])
        pixel.paint(wing, mask & ~pixel.shift(mask, 0, -1), white[2])
        tip = steady.hypot(xx + 0.5 - at[2][0], yy + 0.5 - at[2][1]) < {"near": 3.9, "nearer": 2.6, "far": 1.3}[size]
        pixel.paint(wing, mask & tip, grey[0])
        layers.append(f.layer(wing))
    rows = GULL[size].strip("\n").split("\n")
    layers.append(f.grid(GULL[size], GULL_INK, 16 - len(rows[0]) // 2, 12 - len(rows) // 2 + lift))
    return pixel.stack(layers, LINE)


# Birds that lead the lanterns ----------------------------------------------------------------------

# The far half, beat by beat; the near half is the same in shade.
BIRD = ("""
.......kkk..............
.......kkuww............
........uuwww...........
.........uuwww..........
..........uuwww.........
.v........uuwwww..ww....
.vvvvuuwwwwwwwwwwwwwOO..
""", """
........................
........................
......kkkuw.............
.......kkuwww...........
.........uuwwww.........
.v........uuwwww..ww....
.vvvvuuwwwwwwwwwwwwwOO..
""", """
........................
........................
........................
........................
.......kkkuwww..........
.v......kuuwwwww..ww....
.vvvvuuwwwwwwwwwwwwwOO..
""")


def guide_bird(i: int) -> np.ndarray:
    """Straight from below: beak to the right, a small fan of a tail, and a long bent wing on either side."""
    w, a = RAMP["white"], RAMP["amber"]
    k = RAMP["slate"][1]
    far = BIRD[(0, 1, 2, 1)[i]].strip("\n").split("\n")
    img = pixel.new(24, 16)
    pixel.grid(img, 0, 1, "\n".join(far), {"w": w[3], "u": mix(w[2], w[1], 0.3), "v": w[1], "k": k, "O": a[3]})
    pixel.grid(img, 0, 8, "\n".join(reversed(far)), {"w": w[2], "u": w[1], "v": w[1], "k": k, "O": a[2]})
    return pixel.outline(img, LINE)


# The hook at the end of a line ---------------------------------------------------------------------
# An arm of old timber reaches out of the tower, and from it hangs a brass hook as large as a dinner plate. The bend
# is in the middle of the frame, where Tessa's hand has to go. The lamp says when.

HOOKS = {  # radius of the bend, thickness, half the beam, height of the beam, radius of the lamp
    "far": (2.6, 1.6, 5, 2, 1.0), "nearer": (4.4, 2.6, 9, 4, 2.0), "near": (6.2, 3.8, 14, 5, 2.9)}
FAR_HOOK = """
....Lg...
....Lgg..
.....ggd.
LL....gd.
Lg....gd.
.gg..ggd.
..Lgggd..
...ddd...
"""


def zip_hook(size: str, i: int) -> np.ndarray:
    f = Rig(32, 32)
    xx, yy = field(f)
    bend, thick, half, tall, glass = HOOKS[size]
    b, wood, iron, a = RAMP["brass"], RAMP["star_driftwood"], RAMP["relay_iron"], RAMP["amber"]
    cx, cy = 16.0, 17.5
    outer, inner = bend + thick / 2, bend - thick / 2
    top = round(cy - outer - tall - thick * 0.35)
    beam = pixel.new(32, 32)
    pixel.rect(beam, 16 - half, top, half * 2, tall, wood[2])
    pixel.rect(beam, 16 - half, top, half * 2, 1, wood[3])
    pixel.rect(beam, 16 - half, top + tall - 1, half * 2, 1, wood[1])
    for x, y, n in ((1, 2, 5), (21, 2, 4), (24, 4, 6), (4, 4, 4)) if tall > 3 else ():
        if y < tall - 1:
            pixel.rect(beam, 16 - half + round(x * half / 16), top + y, round(n * half / 16), 1, wood[1])
    layers = [f.layer(beam)]
    # The shank comes down from the beam, the bend goes around by the right, and the tip looks up on the left.
    far = steady.hypot(xx + 0.5 - cx, yy + 0.5 - cy)
    ring = (far <= outer) & (far >= inner) & ~((xx + 0.5 < cx - thick * 0.4) & (yy + 0.5 < cy + 0.5))
    shank = (np.abs(xx + 0.5 - cx) <= thick * 0.5) & (yy >= top + tall - 1) & (yy + 0.5 < cy - inner)
    tip = oval(f, cx - bend, cy, thick * 0.56, thick * 0.7)
    mask = ring | shank | tip
    metal = pixel.new(32, 32)
    if size == "far":
        pixel.grid(metal, 11, top + tall, FAR_HOOK, {"L": b[3], "g": b[2], "d": b[1]})
    else:
        pixel.paint(metal, mask, b[2])
        lit_edge = mask & ~pixel.shift(mask, 1, 1)
        dark_edge = mask & ~pixel.shift(mask, -1, -1)
        pixel.paint(metal, dark_edge, b[1])
        pixel.paint(metal, lit_edge, b[3])
        pixel.paint(metal, mask & (far < inner + thick * 0.45) & (yy + 0.5 > cy + inner * 0.5), b[3])
        pixel.put(metal, int(cx - bend), int(cy - thick * 0.4), b[4])
        pixel.put(metal, int(cx - 1), int(cy + bend - 1), b[4])
    layers.append(f.layer(metal))
    # An iron band with the lamp in it, right over the hook.
    w = round(glass * 2) + 2
    band = pixel.new(32, 32)
    pixel.rect(band, 16 - w // 2, top, w, tall + (tall > 3), iron[2])
    pixel.rect(band, 16 - w // 2, top, 1, tall + (tall > 3), iron[3])
    layers.append(f.layer(band))
    lit, ly = i == 1, top + tall / 2 - glass * 0.45
    ball = oval(f, 16, ly, glass, glass) if glass > 1 else (np.abs(xx + 0.5 - 16) < 1) & (np.abs(yy + 0.5 - top) < 1)
    lamp = pixel.new(32, 32)
    dull = RAMP["star_deep"]
    pixel.paint(lamp, ball, a[3] if lit else dull[2])
    near = steady.hypot(xx + 0.5 - 15.4, yy + 0.5 - ly + 0.6)
    if glass > 1:
        pixel.paint(lamp, ball & (near < glass * 0.62), a[4] if lit else dull[3])
    layers.append(f.layer(lamp))
    out = pixel.stack(layers, LINE)
    if lit:  # rays, so that the blink shows in the outline as well
        start, n = {1.0: (3, 1), 2.0: (4, 1), 2.9: (5, 2)}[glass]
        y0 = int(ly)
        for side in (-1, 1):
            for k in range(n):
                x = 16 + side * (start + k) - (side < 0)
                pixel.put(out, x, y0, a[4] if k == 0 else a[3])
                pixel.put(out, 16 + side * (start - 1 + k) - (side < 0), y0 - start + 2 - k, a[3])
        for k in range(n):
            for x in (15, 16):
                pixel.put(out, x, y0 - start - k, a[3])
    return out


# The diving bell -----------------------------------------------------------------------------------
# Older than anybody on the rafts, dented by every rock of the shelf, and polished once a week all the same.

HALF_BELL, CROWN, RIM = 17.0, 12, 56  # half its width, the top of the dome, and the lower rim
DOOR = (17, 30, 14, 26)  # x, y, width and height of the opening


def bell_half(y: np.ndarray) -> np.ndarray:
    """Half the width of the bell at a height: a round dome, straight flanks, and a rim that flares."""
    up = np.clip((CROWN + 16 - y) / 16.0, 0, 1)
    return np.where(y < CROWN + 16, HALF_BELL * np.sqrt(1 - up * up), np.where(y < RIM - 6, HALF_BELL, HALF_BELL + 1.5))


def bell_body(f: Rig) -> np.ndarray:
    xx, yy = field(f)
    b, blue = RAMP["brass"], RAMP["star_deep"]
    t = (xx + 0.5 - 24) / np.maximum(bell_half(yy + 0.5), 0.5)
    body = (np.abs(t) <= 1) & (yy >= CROWN) & (yy < RIM)
    img = pixel.new(48, 64)
    for edge, shade in ((-1.0, b[2]), (-0.84, b[3]), (-0.42, b[2]), (0.18, mix(b[2], b[1], 0.5)), (0.52, b[1]), (0.86, mix(b[1], b[0], 0.45))):
        pixel.paint(img, body & (t >= edge), shade)
    pixel.paint(img, body & (t > -0.68) & (t < -0.54) & (yy > CROWN + 5) & (yy < 44), b[4])
    # Bands with rivets, bent a little because one looks down on them.
    for y in (29, RIM - 7):
        bent = y + np.round(1.6 * (1 - t * t)).astype(int)
        band = body & (yy >= bent) & (yy < bent + 3)
        pixel.paint(img, band, b[2])
        pixel.paint(img, band & (yy == bent) & (t < 0.5), b[3])
        pixel.paint(img, body & (yy == bent + 3), b[0])
        pixel.paint(img, band & (yy == bent + 1) & (xx % 4 == 1), b[4])
        pixel.paint(img, band & (yy == bent + 2) & (xx % 4 == 1), b[1])
    # A ring of blue enamel under the crown, mostly worn off.
    bent = 20 + np.round(1.4 * (1 - t * t)).astype(int)
    ring = body & (yy >= bent) & (yy < bent + 2) & ((xx * 7 + yy * 3) % 11 > 1)
    pixel.paint(img, ring, blue[3])
    pixel.paint(img, ring & (t > 0.3), blue[2])
    # Dents: a dark dip with a bright lower lip.
    pixel.grid(img, 34, 38, ".dd.\ndddb\n.bb.", {"d": b[0], "b": b[2]})
    pixel.grid(img, 30, 15, "dd..\n.ddb\n..b.", {"d": b[1], "b": b[3]})
    pixel.grid(img, 9, 43, "dd.\n.db", {"d": b[1], "b": b[4]})
    # A plate somebody has riveted over the worst of them.
    pixel.grid(img, 8, 35, "Lllll\nlxlxd\nlllld\nlxlxd\nldddd", {"L": b[4], "l": b[3], "x": b[0], "d": b[1]})
    return f.layer(img)


def bell_lamp(f: Rig, lit: bool, i: int) -> tuple[np.ndarray, np.ndarray]:
    """The lamp on its bracket beside the crown, and what of it shines."""
    b, dull, a = RAMP["brass"], RAMP["star_deep"], RAMP["amber"]
    img, light = pixel.new(48, 64), pixel.new(48, 64)
    pixel.grid(img, 9, 18, "xx...\n.xxx.\n...xx", {"x": RAMP["relay_iron"][2]})
    glass = {"g": a[3], "G": a[4], "d": a[2]} if lit else {"g": dull[3], "G": dull[4], "d": dull[2]}
    pixel.grid(img, 4, 13, "..k..\n.kkk.\nmgGgm\nmGGgm\nmgggm\nmddgm\n.kkk.", glass | {"k": b[1], "m": b[2]})
    if lit:
        pixel.grid(light, 5, 15, "gGg\nGGg\nggg\nddg", glass)
        small = ((-3, -2), (3, -2), (-3, 2), (3, 2), (0, -5), (-4, 0))
        for x, y in (((-3, 0), (0, -5)), small, ((-4, 0), (4, 0), (-3, -3), (3, -3), (-3, 3), (3, 3), (0, -6), (-5, 0)), small)[i]:
            pixel.put(light, 6 + x, 17 + y, a[3] if abs(x) < 4 else a[2])
    return f.layer(img), light


def bell_window(cx: int, cy: int, i: int) -> np.ndarray:
    """Lamplight behind round glass."""
    f = Rig(48, 64)
    xx, yy = field(f)
    a = RAMP["amber"]
    glass = steady.hypot(xx - cx, yy - cy) < 3.3
    img = pixel.new(48, 64)
    pixel.paint(img, glass, a[2])
    pixel.paint(img, glass & (steady.hypot(xx - cx + 0.8, yy - cy + 0.8) < (2.4, 2.7, 3.0, 2.7)[i]), a[3])
    pixel.paint(img, steady.hypot(xx - cx + 1, yy - cy + 1) < 1.3, a[4])
    return img


def bell_room(f: Rig, arch: np.ndarray, i: int) -> tuple[np.ndarray, np.ndarray]:
    """What one sees through the open door: a bench, a coil of hose on a peg, and a small lantern under the roof."""
    x, y, w, h = DOOR
    xx, yy = field(f)
    b, wood, oak, a, night = RAMP["brass"], RAMP["star_driftwood"], RAMP["wood"], RAMP["amber"], RAMP["star_deep"]
    room, light = pixel.new(48, 64), pixel.new(48, 64)
    warm = steady.hypot((xx + 0.5 - x - w / 2) * 0.9, (yy + 0.5 - y - 6) * 0.62)
    pixel.paint(room, arch, mix(oak[0], night[0], 0.35))
    pixel.paint(room, arch & (warm < 9 + i % 2), mix(oak[1], oak[0], 0.35))
    pixel.paint(room, arch & (warm < 6 + i % 2), mix(oak[1], oak[2], 0.45))
    pixel.paint(room, arch & (warm < 3.4 + i % 2), mix(oak[2], a[3], 0.4))
    pixel.paint(room, arch & (yy == y + 17), wood[3])
    pixel.paint(room, arch & (yy == y + 18), wood[1])
    pixel.paint(room, arch & ((xx == x + 2) | (xx == x + w - 3)) & (yy > y + 18) & (yy < y + 23), wood[1])
    pixel.paint(room, arch & (yy >= y + 23), wood[2])
    pixel.paint(room, arch & (yy == y + 23), wood[1])
    pixel.paint(room, arch & (yy == y + h - 1), wood[3])
    pixel.grid(room, x + 9, y + 10, ".hh.\nh..h\nh..h\n.hh.", {"h": RAMP["tarred_rope"][2]})
    flame = {"y": a[3], "W": a[4], "k": b[1]}
    pixel.grid(room, x + 5, y + 2, ".k.\nyWy\nyyy", flame)
    pixel.grid(light, x + 5, y + 3, "yWy\nyyy", flame)
    return room, light


def bell_door(f: Rig, is_open: bool, i: int) -> tuple[list[np.ndarray], np.ndarray]:
    x, y, w, h = DOOR
    b, iron = RAMP["brass"], RAMP["relay_iron"]
    xx, yy = field(f)
    head = steady.hypot(xx + 0.5 - x - w / 2, (yy + 0.5 - y - 5) * 1.35) <= w / 2
    arch = (xx >= x) & (xx < x + w) & (yy < y + h) & ((yy >= y + 5) | head)
    rim = pixel.new(48, 64)
    edge = pixel.grow(arch) & (yy < y + h) & ~arch
    pixel.paint(rim, edge, b[3])
    pixel.paint(rim, edge & (xx > x + w - 1), b[1])
    if is_open:
        room, light = bell_room(f, arch, i)
        # The leaf stands open to the right, and one sees it nearly from the side.
        leaf = f.tone((xx >= x + w + 1) & (xx < x + w + 6) & (yy >= y + 2) & (yy < y + h + 1), b)
        for hinge in (y + 6, y + 21):
            pixel.rect(leaf, x + w, hinge, 3, 2, iron[3])
        pixel.grid(leaf, x + w + 2, y + 9, ".g.\nggg\nggg\nggg\n.g.", {"g": RAMP["star_deep"][3]})
        return [f.layer(rim), room, f.layer(leaf)], light
    leaf = f.tone(arch, b)
    for rx, ry in ((2, 6), (11, 6), (2, 16), (11, 16), (2, 23), (11, 23)):
        pixel.put(leaf, x + rx, y + ry, b[4])
        pixel.put(leaf, x + rx, y + ry + 1, b[0])
    cx, cy = x + 7, y + 9
    far = steady.hypot(xx - cx, yy - cy)
    ring = pixel.new(48, 64)
    pixel.paint(ring, far < 4.7, b[2])
    pixel.paint(ring, (far < 4.7) & (xx + yy < cx + cy - 1), b[4])
    pixel.paint(ring, (far < 4.7) & (xx + yy > cx + cy + 2), b[1])
    light = bell_window(cx, cy, i)
    pixel.over(ring, light)
    wheel = f.grid(".xxx.\nx.x.x\nxxoxx\nx.x.x\n.xxx.", {"x": iron[3], "o": b[4]}, x + 5, y + 18)
    return [f.layer(rim), f.layer(leaf), f.layer(ring), wheel], light


def bell_cable(f: Rig, dx: int, low: int) -> np.ndarray:
    r = RAMP["tarred_rope"]
    img = pixel.new(48, 64)
    for y in range(low):
        x = 23 + round(dx * y / low)
        pixel.put(img, x, y, r[3] if y % 3 else r[1])
        pixel.put(img, x + 1, y, r[2] if y % 3 else r[1])
    return f.layer(img)


def bubbles(i: int) -> np.ndarray:
    """Used air out of the crown. In four frames every bubble rises to where the next one began."""
    img = pixel.new(48, 64)
    g = RAMP["star_glow"]
    for x, y, size in ((33, 14, 1), (35, 10, 2), (33, 6, 2), (36, 2, 3), (15, 11, 1), (13, 7, 2), (15, 3, 2)):
        y -= i
        x += (0, 1, 0, -1)[(i + y) % 4]
        shape = {1: "b", 2: "ab\nbc", 3: ".aa.\na..b\nb..b\n.bb."}[size]
        pixel.grid(img, x, y, shape, {"a": g[4], "b": g[3], "c": g[2]})
    return img


def sea_floor(img: np.ndarray) -> None:
    """Sand that has come up around the weights."""
    sand, water = RAMP["star_sand"], RAMP["star_lagoon"][1]
    for x in range(4, 45):
        top = 61 - (x % 7 in (2, 3, 4)) - (8 <= x < 13 or 33 <= x < 40)
        for y in range(top, 63 if 6 < x < 42 else 62):
            pixel.put(img, x, y, mix(sand[2], water, 0.45) if y == top else mix(sand[1], water, 0.5))


def diving_bell(state: str, i: int) -> tuple[np.ndarray, np.ndarray]:
    """The picture, and only what shines of it."""
    f = Rig(48, 64)
    iron = RAMP["relay_iron"]
    dx = (0, 1, 0, -1)[i] if state == "closed" else 0
    dy = {"open": (0, 0, 1, 1)[i], "closed": 0, "deep": 2}[state]
    # The rope is spliced to a ring on the crown.
    eye = f.grid("..mm..\n.m..m.\n.m..m.\n..mm..\n.nnnn.\nnnnnnn", {"m": iron[3], "n": iron[2]}, 21, 6)
    # Iron weights around the rim take her down.
    feet = pixel.new(48, 64)
    for x in (7, 14, 21, 28, 35):
        pixel.rect(feet, x, RIM - 1, 6, 4, iron[2])
        pixel.rect(feet, x, RIM - 1, 6, 1, iron[3])
        pixel.rect(feet, x + 5, RIM, 1, 3, iron[1])
    lamp, shine = bell_lamp(f, state != "open", i)
    door, lights = bell_door(f, state == "open", i)
    pixel.over(lights, shine)
    parts = [pixel.move(part, dx, dy) for part in (eye, f.layer(feet), bell_body(f), lamp, *door)]
    out = pixel.stack([bell_cable(f, dx, 9 + dy), *parts], LINE)
    if state == "deep":
        sea_floor(out)
        rising = bubbles(i)
        rising[out[..., 3] > 0] = 0
        pixel.over(out, rising)
    return out, pixel.move(lights, dx, dy)


# Its winch -----------------------------------------------------------------------------------------
# A drum between two posts, a crank for two, and a brass tube to talk into: whoever is below hears it all.

def bell_winch(turn: int, i: int) -> np.ndarray:
    """`turn` is a quarter of the crank. While it stands still, only a glint runs over the horn."""
    f = Rig(48, 48)
    xx, yy = field(f)
    wood, oak, rope, iron, b = RAMP["star_driftwood"], RAMP["wood"], RAMP["tarred_rope"], RAMP["relay_iron"], RAMP["brass"]
    axle = 24
    layers = []

    def bar(x: int, y: int, w: int, h: int, r: list[str]) -> np.ndarray:
        img = pixel.new(48, 48)
        pixel.rect(img, x, y, w, h, r[2])
        pixel.rect(img, x, y, w if w > h else 1, h if h > w else 1, r[3])
        if w > h:
            pixel.rect(img, x, y + h - 1, w, 1, r[1])
        else:
            pixel.rect(img, x + w - 1, y, 1, h, r[1])
        return img

    for y, x0, x1 in ((39, 8, 41), (43, 6, 43)):
        skid = bar(x0, y, x1 - x0, 4, wood)
        for x in range(x0 + 5, x1 - 4, 9):
            pixel.rect(skid, x, y + 2, 4, 1, wood[1])
        layers.append(f.layer(skid))
    reach = (-9, -1, 8, 1)[turn]
    top = min(axle, axle + reach)
    crank = [f.layer(bar(39, top - 1, 2, abs(reach) + 3, iron)), f.layer(bar(41, axle + reach - 1, 6, 3, oak))]
    if turn == 3:
        layers += crank
    # The drum with its rope.
    drum = pixel.new(48, 48)
    inside = (xx >= 14) & (xx < 33) & (yy >= 16) & (yy < 33)
    lay = (xx * 2 + yy + turn * 2) % 8
    pixel.paint(drum, inside, rope[3])
    pixel.paint(drum, inside & (yy < 21), rope[4])
    pixel.paint(drum, inside & (yy > 27), rope[2])
    pixel.paint(drum, inside & (lay < 2), rope[2])
    pixel.paint(drum, inside & (lay < 2) & (yy > 27), rope[1])
    layers.append(f.layer(drum))
    for x in (12, 32):
        flange = bar(x, 13, 3, 23, b)
        for k in range(4):  # studs on the rim pass by
            pixel.rect(flange, x + 1, 14 + (k * 6 + turn * 3 // 2) % 21, 1, 2, b[4])
        layers.append(f.layer(flange))
    # The rope runs down through a block on the skid.
    fall = bar(22, 31, 2, 9, rope)
    pixel.paint(fall, (fall[..., 3] > 0) & ((yy + turn) % 3 == 0), rope[0])
    layers.append(f.layer(fall))
    layers.append(f.grid(".mmmm.\nmmnnmm\nmnoonm\nmmnnmm", {"m": iron[2], "n": iron[3], "o": iron[0]}, 20, 38))
    for x in (8, 35):
        post = bar(x, 11, 4, 31, wood)
        for y in (16, 34):
            pixel.rect(post, x + 1, y, 2, 1, wood[1])
        layers.append(f.layer(post))
        layers.append(f.grid("mmmmmm\nmnnnnm\nmnoonm\nmnoonm\nmnnnnm\nmmmmmm", {"m": iron[2], "n": iron[3], "o": b[3]}, x - 1, axle - 3))
    if turn != 3:
        layers += crank
    # The speaking tube.
    layers.append(f.limb([(4, 44), (4, 18), (4.5, 13), (6, 10.5)], [3, 3, 3, 3.4], "brass"))
    horn = f.grid("..LLLL..\n.LbbbbB.\nLbkkkkbB\nLbkkkkbB\nLbkkkbbB\n.BbbbbB.\n..BBBB..", {"L": b[4], "b": b[3], "B": b[1], "k": b[0]}, 3, 3)
    pixel.put(horn, *((5, 3), (7, 3), (9, 4), (10, 6))[i], "#ffffff")
    layers.append(horn)
    return pixel.stack(layers, LINE)


# Tessa on her pulley -------------------------------------------------------------------------------
# Seen from behind and a little from above. The line itself is drawn by whoever shows the ride; it runs over the wheel,
# whose top is in the middle of the frame at the upper edge.

BACK_HEAD = """
.....eefffe.....
...eefffdffee...
..eefffedfffee..
.eeffffedffffed.
.eefffeedefffed.
.effffeedeffeed.
.effeeefdeffeed.
.eefeefedeefeed.
.eeefeeedeefedd.
.deeefeedefeedd.
..deeeeedeeedd..
...ddeedddedd...
....dabbbbad....
.....abbbba.....
"""
BOW_BEHIND = "34.34\n23432\n.3t3.\n2.t.2"
SOLE = "qrrq\nrqqr\nqppq\n.pp."
TESSA_INK = {"d": RAMP["hair_caramel"][1], "e": RAMP["hair_caramel"][2], "f": RAMP["hair_caramel"][3], "a": RAMP["skin"][1], "b": RAMP["skin"][2],
             "2": RAMP["bow"][1], "3": RAMP["bow"][2], "4": RAMP["bow"][4], "t": RAMP["brass"][3], "p": RAMP["leather"][1], "q": RAMP["leather"][2], "r": RAMP["leather"][3]}


def smooth(points: list[Point], steps: int = 8) -> list[Point]:
    """A curve through all points."""
    pts = [points[0], *points, points[-1]]
    out: list[Point] = []
    for i in range(1, len(pts) - 2):
        for k in range(steps):
            t = k / steps
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t) for a, b, c, d in zip(*pts[i - 1:i + 3])))
    return [*out, points[-1]]


def streamer(f: Rig, points: list[Point]) -> np.ndarray:
    """Her ribbon: pink where it is tied, lilac at its end, two pixels wide."""
    line = smooth(points)
    img = pixel.new(f.w, f.h)
    shades = ((RAMP["bow"][3], RAMP["bow"][2]), (RAMP["bow"][3], RAMP["ribbon"][2]), (RAMP["ribbon"][3], RAMP["ribbon"][2]), (RAMP["ribbon"][3], RAMP["ribbon"][1]))
    for low in (True, False):
        for i, (a, b) in enumerate(zip(line, line[1:])):
            steep = abs(b[1] - a[1]) > abs(b[0] - a[0]) * 1.4
            mask = f.stroke(a, b)
            if low:
                mask = pixel.shift(mask, 1, 0) if steep else pixel.shift(mask, 0, 1)
            pixel.paint(img, mask, shades[min(3, i * 4 // len(line))][low])
    return f.layer(img)


def zip_rider(state: str, i: int) -> np.ndarray:
    f = Rig(48, 64)
    lean = {"straight": 0.0, "left": 0.27, "right": -0.27, "grab": -0.1, "bump": (0.12, -0.14, 0.1, -0.08)[i]}[state]
    swing = (-1.0, 0.0, 1.0, 0.0)[i]
    lean += 0.03 * swing if state != "bump" else 0
    c, n = steady.cos(lean), steady.sin(lean)
    drop = (0, 1, 1, 0)[i]

    def at(x: float, y: float) -> Point:
        """Everything hangs from the wheel, so everything turns around it."""
        x, y = x - 24, y + drop - 5
        return 24 + x * c - y * n, 5 + x * n + y * c

    iron, wood, b = RAMP["relay_iron"], RAMP["wood"], RAMP["brass"]
    layers = []
    # The wheel, seen along its line, in a fork, and the bar below.
    fork = f.grid("m.bb.m\nm.bB.m\nmBbBBm\nmBbBBm\nmBbBBm\n.mBBm.\n..mm..\n..mm..", {"m": iron[2], "b": b[4], "B": b[2]}, 21, 0)
    grip_l, grip_r = at(14.5, 10.5), at(33.5, 10.5)
    if state == "bump":
        grip_r = add(at(37, 21), 0, (0, -2, 1, -1)[i])
    if state == "grab":
        grip_r = add(at(38, 8), (0, 1, 1, 0)[i], (1, 0, -1, 0)[i])
    layers += [fork, f.limb([at(11, 9), at(37, 9)], [3, 3], "wood")]
    # Arms: a puffed sleeve, a bare forearm, and a glove without fingers.
    for shoulder, hand, bend in ((at(19, 32), grip_l, -2.4), (at(29.5, 32), grip_r, 2.4 if state != "bump" else 1.0)):
        elbow = between(shoulder, hand, bend)
        puff = (shoulder[0] * 0.55 + elbow[0] * 0.45, shoulder[1] * 0.55 + elbow[1] * 0.45)
        wrist = (elbow[0] * 0.25 + hand[0] * 0.75, elbow[1] * 0.25 + hand[1] * 0.75)
        layers += [f.limb([puff, elbow, wrist], [3.0, 3.0, 2.6], "skin"), f.limb([shoulder, puff], [4.6, 5.2], "cream")]
        layers.append(f.limb([wrist, hand], [3.2, 3.6], "leather"))
        if (state, hand) in (("grab", grip_r), ("bump", grip_r)):  # fingers spread wide
            s = RAMP["skin"]
            layers.append(f.layer(f.dots([(hand[0] + x, hand[1] + y, s[2 + (y < -1)]) for x, y in ((-2, -2), (-2, -3), (0, -2), (0, -3), (0, -4), (2, -2), (2, -3), (3, 0), (4, -1), (-1, -1), (1, -1))])))
    # Legs in white tights, and boots with a small wing at the heel. They swing against each other.
    hips = (at(21.4, 45), at(27, 45))
    kick = 2.2 * swing
    feet = {"straight": (at(19.6 + kick, 57.5 - swing), at(28.6 + kick, 56 + swing)), "left": (at(20 + kick, 57), at(28 + kick, 54.5 + swing)), "right": (at(20 + kick, 54.5 - swing), at(28 + kick, 57)),
            "grab": (at(20.4, 55 - swing), at(27.6, 53.4 - swing)), "bump": (at(13.6 - swing, 53 + swing), at(35.4 - swing, 51 - swing))}[state]
    order = (0, 1) if swing <= 0 else (1, 0)
    for k in order:
        hip, foot = hips[k], feet[k]
        knee = between(hip, foot, (1.6, -1.6)[k])
        boot = f.limb([(knee[0] * 0.35 + foot[0] * 0.65, knee[1] * 0.35 + foot[1] * 0.65), foot], [4.2, 4.4], "leather")
        wing = f.grid("W.W\nWWw\n.w." if k else "W.W\nwWW\n.w.", {"W": RAMP["white"][3], "w": RAMP["white"][2]}, foot[0] + (2 if k else -4), foot[1] - 5)
        layers += [f.limb([hip, knee, foot], [4.8, 4.0, 3.2], "white"), boot, f.grid(SOLE, TESSA_INK, foot[0] - 2, foot[1] - 1), wing]
    # The vest and the frilled hem.
    hem = [at(18, 41), at(30, 41), at(33, 46.6), at(28.5, 47.6), at(24, 46.8), at(19.5, 47.6), at(15, 46.6)]
    layers.append(f.cloth(hem, "cream", folds=[(at(21, 43), at(20, 47)), (at(27, 43), at(28, 47)), (at(24, 43), at(24, 46))]))
    layers.append(f.cloth([at(18, 30), at(30, 30), at(30.6, 34), at(28.4, 39), at(30.4, 43), at(17.6, 43), at(19.6, 39), at(17.4, 34)], "raspberry", folds=[(at(24, 32), at(24, 42))], lights=[(at(20.4, 32), at(21, 38))]))
    layers.append(f.limb([at(19.4, 39.4), at(28.8, 39.4)], [2.2, 2.2], "leather"))
    layers.append(f.limb([at(19, 31), at(28.6, 39)], [1.6, 1.6], "leather"))  # the strap of her satchel
    layers.append(f.cloth([at(27, 38.4), at(33, 38.8), at(32.8, 43.6), at(27.2, 43.4)], "leather", lights=[(at(28, 40), at(32, 40.3))]))
    # Ribbon from the belt, drawn up and out by the wind.
    wave = (0, 1.6, 0, -1.6)[i]
    side = -1 if state == "left" else 1
    knot = at(24 - side * 4.6, 40)
    layers.append(streamer(f, [knot, add(knot, -side * 6, 3 + wave), add(knot, -side * 11, -2 - wave), add(knot, -side * 15, 2 + wave * 0.7), add(knot, -side * 18.4, -5 - wave)]))
    # The head, with both tails out in the wind.
    hx, hy = at(24, 23)
    up = {"bump": -4.0, "grab": 1.0}.get(state, 0.0)
    flip = (0.0, -1.4, 0.4, 1.4)[i]
    for s in (-1, 1):
        root = (hx + s * 7, hy - 1)
        tail = smooth([root, (hx + s * 11.4, hy - 1.6 + up * 0.5 + flip * 0.4), (hx + s * 13.6, hy + 3 + up + flip), (hx + s * 16.4, hy + 6.4 + up * 1.8 + flip * 1.4)], 4)
        width = [4.4 + 1.6 * min(1, k / 4) - max(0, k - 5) * 0.62 for k in range(len(tail))]
        layers.append(f.limb(tail, width, "hair_caramel"))
    layers.append(f.grid(BACK_HEAD, TESSA_INK, hx - 8, hy - 8))
    for s in (-1, 1):
        layers.append(f.grid(BOW_BEHIND, TESSA_INK, hx + s * 8 - 2.5, hy - 5))
    out = pixel.stack(layers, LINE)
    a, w = RAMP["amber"], RAMP["white"]
    if state == "grab" and i in (1, 2):  # got it
        for x, y in ((-5, -3), (6, -4), (7, 2)):
            pixel.put(out, round(grip_r[0] + x), round(grip_r[1] + y), a[4] if i == 2 else a[3])
    if state == "bump":
        ring = ((-12, -9), (-4, -13), (7, -12), (13, -7))
        for k, (x, y) in enumerate(ring):
            x, y = ring[(k + i) % 4]
            star = "..y..\n.yYy.\nyYWYy\n.yYy.\n..y.." if (k + i) % 2 == 0 else ".y.\nyWy\n.y."
            pixel.over(out, pixel.outline(f.grid(star, {"y": a[3], "Y": a[3], "W": a[4]}, hx + x - 2, hy + y - 1, line=False), LINE))
        for x, y in (((6, 40), (41, 44)), ((5, 43), (43, 47)), ((7, 46), (41, 50)), ((5, 49), (43, 53)))[i]:  # feathers sink
            pixel.over(out, pixel.outline(f.grid("WW.\n.Ww\n..w", {"W": w[3], "w": w[1]}, x - 2, y, line=False), LINE))
    return out


def main() -> None:
    save("sky_lantern", {color: [sky_lantern(color, i) for i in range(4)] for color in PAPER}, glow=True)
    save("neon_bottle", {"buried": [buried(i) for i in range(4)]} | {scent: [bottle(scent, i) for i in range(4)] for scent in SCENTS}, glow=True)
    save("gull", {size: [gull(size, i) for i in range(4)] for size in ("far", "nearer", "near")})
    save("guide_birds", {"fly": [guide_bird(i) for i in range(4)]})
    save("zip_hook", {size: [zip_hook(size, i) for i in range(2)] for size in HOOKS})
    bell = {state: [diving_bell(state, i) for i in range(4)] for state in ("open", "closed", "deep")}
    save("diving_bell", {state: [picture for picture, _ in row] for state, row in bell.items()})
    save("diving_bell_lights", {state: [light for _, light in row] for state, row in bell.items()}, glow=True)
    save("bell_winch", {"still": [bell_winch(0, i) for i in range(4)], "turning": [bell_winch(i, 0) for i in range(4)]})
    save("zip_rider", {state: [zip_rider(state, i) for i in range(4)] for state in ("straight", "left", "right", "grab", "bump")})


if __name__ == "__main__":
    main()
