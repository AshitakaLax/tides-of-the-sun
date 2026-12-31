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
from rig import Point, Rig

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


def main() -> None:
    save("sky_lantern", {color: [sky_lantern(color, i) for i in range(4)] for color in PAPER}, glow=True)
    save("neon_bottle", {"buried": [buried(i) for i in range(4)]} | {scent: [bottle(scent, i) for i in range(4)] for scent in SCENTS}, glow=True)
    save("gull", {size: [gull(size, i) for i in range(4)] for size in ("far", "nearer", "near")})
    save("guide_birds", {"fly": [guide_bird(i) for i in range(4)]})
    save("zip_hook", {size: [zip_hook(size, i) for i in range(2)] for size in HOOKS})


if __name__ == "__main__":
    main()
