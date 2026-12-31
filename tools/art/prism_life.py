"""What lives in Prism Deep: corals, sea fans, kelp, anemones, a clam with a pearl, small lights that drift, shoals of tiny fish
and the mantas far out in the shaft. Used by make_tiles_prism.py.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from prism_ground import ABYSS, BUBBLE, CREAM, GOLD, KELP, ORANGE, PEARL, REEF, ROCK, ROSE, SAND, SEA, TEAL, VIOLET
from reef_coral import branches, dome, fan, pipes, plates, starfish
from rig import Rig
from shipwright import chance
from tiles import T

RAMP, mix, LINE = palette.RAMPS, palette.mix, palette.LINE_OF
FOUR = range(4)
SWAY = (0.0, 0.7, 1.3, 0.7)


def tiles(w: int, h: int) -> np.ndarray:
    return pixel.new(w * T, h * T)


def ellipse(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    return ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1


def shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, color: str = REEF[1]) -> np.ndarray:
    """What something keeps from the light on the ground, behind what is already drawn."""
    empty = img[..., 3] == 0
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    pixel.paint(img, empty & ellipse(img, cx, cy, rx, ry) & (ellipse(img, cx, cy, rx - 2, ry - 1.2) | ((xx + yy) % 2 == 0)), color)
    return img


def together(columns: int, rows: int, layers: list[np.ndarray], foot: tuple[float, float, float, float]) -> np.ndarray:
    img = tiles(columns, rows)
    for one in layers:
        pixel.over(img, one)
    return shadow(img, *foot)


# Coral -------------------------------------------------------------------------------------------------

SMALL = ("brain", "horn", "table", "fan", "tubes", "moon", "cream", "teal")


def small(kind: str, frame: int = 0) -> np.ndarray:
    """One tile of coral."""
    if kind == "brain":
        img = dome(T, T, 8, 9, 6.4, 5.4, "deep_gold", 1)
    elif kind == "horn":
        img = branches(T, T, 8, 14, 11, 5.6, "deep_rose", 0, 7)
    elif kind == "table":
        img = plates(T, T, [(8.4, 9.6, 6.6), (7.2, 6.0, 5.4)], "deep_violet")
    elif kind == "fan":
        img = fan(T, T, 8, 15, 13.0, "deep_orange", SWAY[frame], 1)
    elif kind == "tubes":
        img = pipes(T, T, [(9, 4, 3), (3, 6, 3), (6, 8, 4), (11, 9, 3)], "deep_teal", 14)
    elif kind == "moon":
        img = dome(T, T, 8, 9.4, 6.6, 4.8, "deep_violet", 4)
    elif kind == "cream":
        img = branches(T, T, 8, 14, 9.5, 5.8, "deep_cream", 2, 7)
    else:
        img = plates(T, T, [(8.2, 8.6, 6.8)], "deep_teal")
    return shadow(img, 9, 13.4, 7.0, 2.4)


def coral_head() -> np.ndarray:
    w, h = 48, 48
    return together(3, 3, [dome(w, h, 23, 25, 18.5, 16.0, "deep_gold", 2), dome(w, h, 38, 37, 7.4, 6.2, "deep_rose", 5), dome(w, h, 9, 39, 6.4, 5.0, "deep_teal", 3)],
                    (25, 42, 23, 4.6))


def stag_bush() -> np.ndarray:
    w, h = 48, 48
    return together(3, 3, [branches(w, h, 25, 43, 36, 20, "deep_rose", 1, 13), branches(w, h, 11, 45, 18, 8, "deep_cream", 0, 7)], (26, 43.6, 20, 3.8))


def table_reef() -> np.ndarray:
    w, h = 64, 48
    return together(4, 3, [plates(w, h, [(36, 33, 22), (26, 24, 20), (40, 14, 16)], "deep_violet"), dome(w, h, 55, 39, 7, 5.6, "deep_orange", 1),
                           pipes(w, h, [(5, 28, 4), (10, 33, 4), (2, 36, 4)], "deep_gold", 45)], (33, 43, 29, 4.2))


def fan_pair(frame: int) -> np.ndarray:
    w, h = 64, 64
    return together(4, 4, [fan(w, h, 34, 59, 46, "deep_violet", SWAY[frame], 2), fan(w, h, 17, 60, 27, "deep_orange", SWAY[frame], 5), dome(w, h, 48, 57, 6.6, 5.0, "deep_teal", 2)],
                    (33, 60, 22, 3.4))


def rose_fan(frame: int) -> np.ndarray:
    """One tall fan of rose and gold."""
    w, h = 48, 48
    return together(3, 3, [fan(w, h, 24, 44, 38, "deep_rose", SWAY[frame], 4), dome(w, h, 14, 43, 4.6, 3.6, "deep_gold", 2)], (24, 44.6, 12, 2.8))


def tube_organ(frame: int) -> np.ndarray:
    """Chimneys of a sponge. They breathe, one after another."""
    w, h = 32, 48
    tubes = [(17, 7, 6), (8, 13, 6), (23, 19, 5), (13, 23, 6), (3, 26, 5), (20, 31, 6)]
    img = together(2, 3, [pipes(w, h, tubes, "deep_teal", 45)], (17, 45, 14, 2.8))
    for i, (x, y) in enumerate(((20, 4), (11, 9), (26, 15))):
        k = (frame + i) % 4
        if k < 3:
            pixel.put(img, x + k % 2, y - k * 2, BUBBLE[3])
    return img


def garden(look: int, frame: int) -> np.ndarray:
    """A whole bank of coral, five tiles wide: what a diver should stop for."""
    w, h = 80, 64
    lean = SWAY[frame]
    if look == 0:
        layers = [fan(w, h, 52, 54, 41, "deep_violet", lean, 1), branches(w, h, 30, 54, 44, 20, "deep_rose", 1, 13), plates(w, h, [(61, 52, 17), (65, 44, 13)], "deep_teal"),
                  dome(w, h, 16, 51, 13, 10.5, "deep_gold", 2), pipes(w, h, [(36, 39, 5), (42, 44, 5), (31, 46, 5)], "deep_orange", 61), branches(w, h, 50, 61, 13, 7, "deep_cream", 0, 7)]
    else:
        layers = [branches(w, h, 57, 52, 40, 18, "deep_cream", 2, 13), fan(w, h, 28, 53, 41, "deep_orange", lean, 4), dome(w, h, 43, 45, 15, 12.5, "deep_violet", 6),
                  plates(w, h, [(19, 54, 17), (14, 46, 12.5)], "deep_teal"), dome(w, h, 67, 55, 11, 8.0, "deep_rose", 1), pipes(w, h, [(37, 48, 5), (43, 52, 5)], "deep_gold", 62)]
    return together(5, 4, layers, (41, 59, 38, 4.6))


# What bows to the current ------------------------------------------------------------------------------

def weed(img: np.ndarray, x0: float, foot: int, tall: int, frame: int, seed: int, dark: bool = False) -> None:
    """One strand of kelp: a stem, broad leaves in turn on both sides, and small floats that carry it."""
    k = [ROCK[1], KELP[0], KELP[1], mix(KELP[1], KELP[2], 0.6), KELP[2]] if dark else KELP
    turn = frame * math.pi / 2

    def middle(i: float) -> float:
        up = i / tall
        return x0 + float(steady.sin(i * 0.11 + seed + turn)) * 2.6 * up + float(steady.sin(i * 0.045 + seed * 2)) * 3.0 * up

    f = Rig(img.shape[1], img.shape[0])
    leaves = list(range(6, tall - 4, 7))
    for n, i in enumerate(leaves):
        way = 1 if (n + seed) % 2 else -1
        x, y = middle(i), foot - i
        long = 9 - 3.5 * i / tall
        lift = 3.5 + float(steady.sin(turn + n * 1.1)) * 1.3
        body = f.limb_mask([(x, y), (x + way * long * 0.55, y - lift * 0.4), (x + way * long, y - lift - 1.5)], [2.0, 3.6, 1.2])
        pixel.paint(img, pixel.grow(body), k[0])
        pixel.paint(img, body, k[2])
        pixel.paint(img, body & ~pixel.shift(body, 0, 1), k[3])
    for i in range(tall):
        x, y = round(middle(i)), foot - i
        pixel.put(img, x - 1, y, k[0])
        pixel.put(img, x, y, k[2])
        pixel.put(img, x + 1, y, k[1])
    for n, i in enumerate(leaves):
        if n % 2 == 0:
            x, y = round(middle(i)), foot - i
            pixel.put(img, x, y, k[4])
            pixel.put(img, x + 1, y, k[3])
    x, y = round(middle(tall)), foot - tall
    pixel.grid(img, x - 1, y - 4, "..a\n.ab\nab.\nab.\n.a.", {"a": k[3], "b": k[2]})


def kelp(columns: int, rows: int, strands: list[tuple[float, int]], frame: int, dark: bool = False) -> np.ndarray:
    img = tiles(columns, rows)
    for i, (x, tall) in enumerate(strands):
        weed(img, x, rows * T - 3 - (i % 2) * 2, tall, frame, i * 3 + 1, dark)
    if not dark:
        shadow(img, columns * 8, rows * T - 2.6, columns * 8 - 4, 2.2)
    return img


def seagrass(frame: int) -> np.ndarray:
    """A small meadow. All blades bow to the same swell, one after another."""
    w, h = 48, 32
    img = pixel.new(w, h)
    for y in range(12, 30, 3):
        for x in range(4 + y % 2, 45, 3):
            px = x + chance(x, y, 2) % 3
            if ((px - 24) / 20) ** 2 + ((y - 20) / 10) ** 2 > 1:
                continue
            tall = 6 + chance(x, y, 5) % 4
            bend = (0, 1, 2, 1)[(frame + px // 12) % 4]
            for k in range(tall):
                dx = bend if k > tall * 0.6 else bend // 2 if k > tall * 0.3 else 0
                pixel.put(img, px + dx, y - k, KELP[1] if k < 3 else KELP[2] if k < tall - 1 else KELP[3])
    return img


FISH = """
..ooow...
kowwooow.
oowwoowoo
kowwooow.
..ooow...
"""


def anemone(look: int, frame: int, fish: bool) -> np.ndarray:
    """A cushion of soft fingers that all lean with the swell, and a small landlord."""
    w, h = 32, 32
    ramp, tip = ((VIOLET, ROSE), (TEAL, CREAM), (ROSE, GOLD))[look]
    img = pixel.new(w, h)
    base = ellipse(img, 16, 21, 13.5, 7.5)
    pixel.paint(img, base, ramp[1])
    lean = (-1, 0, 1, 0)[frame]
    for x, y in [(4 + i * 3 + (row % 2), 14 + row * 3) for row in range(4) for i in range(9)]:
        if ((x - 16) / 13.0) ** 2 + ((y - 19) / 7.5) ** 2 > 1:
            continue
        tall = 5 + chance(x, y, look) % 3
        out = round((x - 16) * 0.12)
        for k in range(tall):
            px = x + (out + lean if k > tall * 0.6 else out // 2 if k > tall * 0.3 else 0)
            pixel.put(img, px, y - k, ramp[2] if k < tall - 2 else ramp[3])
            pixel.put(img, px + 1, y - k, ramp[1] if k < tall - 2 else ramp[2])
        px = x + out + lean
        pixel.put(img, px, y - tall, tip[4])
        pixel.put(img, px + 1, y - tall, tip[3])
    img = pixel.outline(img, LINE, ramp[0])
    if fish:
        x, y = ((12, 8), (13, 7), (14, 8), (13, 9))[frame]
        one = pixel.new(w, h)
        pixel.grid(one, x, y, FISH, {"o": ORANGE[2], "w": CREAM[4], "k": ORANGE[0]})
        pixel.over(img, pixel.outline(one, LINE, ORANGE[0]))
        pixel.put(img, x + 1, y + 2, ORANGE[0])
    return shadow(img, 17, 26, 15, 4.6)


def clam(frame: int) -> np.ndarray:
    """As wide as a table. It opens a little, shows what it has, and closes again: it is not for sale."""
    w, h = 48, 32
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    side = (xx + 0.5 - 24) / 21
    arc = np.sqrt(np.clip(1 - side * side, 0, 1))
    gap = (1.4, 3.0, 4.2, 3.0)[frame]
    lip = 16.6 + 1.7 * np.abs(((xx + 0.5) / 8.4) % 1 - 0.5) * 2 - 3.0 * (1 - arc)
    inside = np.abs(side) < 0.99
    roof = 15.5 - gap - arc * 9.5
    upper, mouth, lower = inside & (yy < lip - gap) & (yy > roof), inside & (yy >= lip - gap) & (yy <= lip + 0.6) & (arc > 0.2), inside & (yy > lip + 0.6) & (yy < 17 + arc * 10.5)
    pixel.paint(img, mouth, VIOLET[0])
    pixel.paint(img, mouth & (yy > lip - 1.8), TEAL[2])
    pixel.paint(img, mouth & (yy > lip - 1.8) & ((xx + frame) % 5 == 0), GOLD[3])
    if frame:
        pearl = ellipse(img, 24, 16.4 - gap * 0.3, 3.0, 2.8) & mouth
        pixel.paint(img, pearl, PEARL[3])
        pixel.paint(img, pearl & ellipse(img, 23.2, 15.4 - gap * 0.3, 1.5, 1.3), PEARL[4])
    for part, up in ((upper, (17 - yy) / 13.5), (lower, (yy - 16) / 13.5)):  # the ribs run together at the hinge and at the foot
        ribs = side / np.sqrt(np.clip(1 - np.clip(up, 0, 0.92) ** 2, 0.1, 1))
        fold = np.abs((ribs * 2.5 + 0.5) % 1 - 0.5) * 2
        pixel.paint(img, part, CREAM[3])
        pixel.paint(img, part & (fold > 0.62), CREAM[2])
        pixel.paint(img, part & (fold > 0.86), CREAM[1])
        pixel.paint(img, part & (fold <= 0.62) & (side > 0.45), CREAM[2])
        pixel.paint(img, part & (fold > 0.62) & (side > 0.45), CREAM[1])
        pixel.paint(img, part & (fold < 0.2) & (side < 0.2), CREAM[4])
        pixel.paint(img, part & (up > 0.8), CREAM[1] if part is lower else CREAM[3])
    crust = (upper & (yy < roof + 4)) | (lower & (yy > 23))
    pixel.paint(img, crust & (chance(xx // 2, yy, 17) < 22), TEAL[1])
    return shadow(pixel.outline(img, LINE, CREAM[0]), 25, 27.4, 23, 4.0)


SHELL_ROWS = """
.....ooo........
....owwwo.......
...owpwpwo......
...opwpwpo......
....owpwo..oo...
.....ooo..owbo..
..........obbwo.
...oo......owbo.
..owwo......oo..
..opwo..........
...oo...........
"""


def shells() -> np.ndarray:
    img = tiles(1, 1)
    pixel.grid(img, 0, 3, SHELL_ROWS, {"o": SAND[1], "w": CREAM[3], "p": ROSE[3], "b": ORANGE[3]})
    return img


def urchin(frame: int) -> np.ndarray:
    """All spines and no company."""
    img = tiles(1, 1)
    f = Rig(T, T)
    for k in range(12):
        a = k * math.pi / 6 + (0.1 if frame % 2 else 0)
        long = 6.2 if k % 2 else 5.0
        pixel.paint(img, f.stroke((8, 8.5), (8 + float(steady.cos(a)) * long, 8.5 + float(steady.sin(a)) * long * 0.9)), VIOLET[0] if k in (2, 3, 4) else VIOLET[1])
    pixel.paint(img, ellipse(img, 8.5, 9, 3.4, 3.4), VIOLET[1])
    pixel.paint(img, ellipse(img, 7.8, 8.2, 2.0, 2.0), VIOLET[2])
    pixel.put(img, 7, 7, VIOLET[4])
    return img


JELLY = ["""
...hhhhh...
.hhwwhhhhh.
hhwhhhhhhhh
hhhhhhhhhhd
hdhdhdhdhdd
.d.d.d.d.d.
""", """
....hhh....
..hhwwhhh..
.hhwhhhhhd.
.hhhhhhhhd.
..dhdhdhd..
..d.d.d.d..
"""]


def jelly(kind: str, frame: int) -> np.ndarray:
    """A moon jelly: a small lamp that goes where the water goes. It rises a little with each beat."""
    c = RAMP[kind]
    img = tiles(1, 2)
    up = (0, 1, 2, 1)[frame]
    ink = {"h": c[2], "w": c[4], "d": c[1]}
    pixel.grid(img, 2, 6 - up, JELLY[frame in (1, 2)], ink)
    for i, x in enumerate((4, 6, 8, 10)):
        for k in range(8 + (i % 2) * 3):
            px = x + round(float(steady.sin(k * 0.7 + frame * math.pi / 2 + i)))
            if (k + i + frame) % 4:
                pixel.put(img, px, 12 - up + k, c[3] if k % 3 == 0 else c[1])
    return img


def beside(img: np.ndarray, right: bool) -> np.ndarray:
    """In the outer third of a wider picture, so that it drifts in from beyond the border of a map."""
    out = tiles(3, img.shape[0] // T)
    pixel.over(out, img, 2 * T if right else 0, 0)
    return out


# What swims --------------------------------------------------------------------------------------------

DART = [".bb.k\naabbk\n.bb.k", ".bbk.\naabbk\n.bbk."]
SPOTS = ((3, 9), (8, 4), (9, 14), (13, 9), (15, 20), (17, 2), (19, 14), (22, 8), (24, 19), (26, 4), (28, 13))


def shoal(kind: str, right: bool, frame: int) -> np.ndarray:
    """Many small bodies with one mind. They keep to one half of the picture, so that they come in from beyond the map."""
    c = RAMP[kind]
    img = tiles(4, 2)
    for i, (x, y) in enumerate(SPOTS):
        dx, dy = (0, 1, 1, 0)[(frame + i) % 4], (0, 0, 1, 1)[(frame + i * 3) % 4]
        pixel.grid(img, 32 + x - 2 + dx, y + dy + 3, DART[(frame + i) % 2], {"a": c[4], "b": c[3] if i % 3 else c[2], "k": c[1]})
    return pixel.flip(img) if right else img


def manta(right: bool, frame: int) -> np.ndarray:
    """A manta far out in the shaft, hardly lighter than the dark, with a line of light along its wings."""
    w, h = 64, 64
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    beat = (0.0, 0.8, 0.2, -0.7)[frame]
    x, y = xx + 0.5 - 46, yy + 0.5 - 32
    side = np.abs(y)
    span = 23.5 - abs(beat) * 1.6
    out = np.clip(side / span, 0, 1)
    tip = 8.0 + beat * 2.2
    front = -10.0 + (tip + 10.0) * out * (0.3 + 0.7 * out)
    rear = 8.5 + (tip - 8.5) * out - 4.2 * steady.sin(out * math.pi)
    body = (x > front) & (x < rear) & (side < span)
    horns = (x > -13) & (x < -7) & (np.abs(side - 3.4 + (x + 13) * 0.12) < 0.9)
    shape = body | horns
    dark, base, lit = mix(ABYSS[1], ABYSS[2], 0.7), mix(ABYSS[2], ABYSS[3], 0.55), mix(ABYSS[3], ABYSS[4], 0.5)
    pixel.paint(img, shape, base)
    pixel.paint(img, shape & (rear - x < 2.0), dark)
    pixel.paint(img, shape & (side < 1.1) & (x > -5), mix(base, lit, 0.5))
    pixel.paint(img, shape & (side >= 1.1) & (side < 3.4) & (x > 0) & ((xx + yy) % 2 == 0), dark)
    pixel.paint(img, body & (x - front < 1.4), lit)
    for k in range(6):
        ty = 32 + round(float(steady.sin(k * 0.6 + frame * math.pi / 2)) * 0.8)
        pixel.put(img, 55 + k, ty, base)
    for ey, ex in ((-6, -2), (6, -2), (-11, 2), (11, 2), (-3, 3), (3, 3)):  # spots like a chart of the stars
        pixel.put(img, 46 + ex, 32 + ey, BUBBLE[1] if (ey + frame) % 3 else ABYSS[4])
    return pixel.flip(img) if right else img


# Onto the sheet ----------------------------------------------------------------------------------------

def add_to(page) -> None:
    for i, kind in enumerate(SMALL):
        page.thing("coral" + ("_" + "abcdefgh"[i] if i else ""), [[small(kind, f) for f in FOUR]] if kind == "fan" else small(kind))
    page.thing("coral_head", coral_head())
    page.thing("staghorn", stag_bush())
    page.thing("table_coral", table_reef())
    page.thing("sea_fans", [[fan_pair(f) for f in FOUR]])
    page.thing("rose_fan", [[rose_fan(f) for f in FOUR]])
    page.thing("tube_sponge", [[tube_organ(f) for f in FOUR]])
    page.thing("coral_garden", [[garden(0, f) for f in range(3)]])
    page.thing("coral_garden_b", [[garden(1, f) for f in range(3)]])
    page.thing("kelp", [[kelp(2, 6, [(11, 84), (21, 66)], f) for f in FOUR]])
    page.thing("kelp_b", [[kelp(2, 4, [(20, 52), (9, 40)], f) for f in FOUR]])
    page.thing("kelp_curtain", [[kelp(4, 5, [(12, 66), (22, 70), (32, 64), (43, 72), (52, 62)], f) for f in FOUR]])
    page.thing("seagrass", [[seagrass(f) for f in FOUR]])
    page.thing("anemone", [[anemone(0, f, True) for f in FOUR]])
    page.thing("anemone_b", [[anemone(1, f, False) for f in FOUR]])
    page.thing("anemone_c", [[anemone(2, f, False) for f in FOUR]])
    page.thing("clam", [[clam(f) for f in FOUR]])
    page.thing("starfish", starfish("deep_orange", 3, 4))
    page.thing("starfish_b", starfish("deep_violet", 3, 4, True))
    page.thing("starfish_c", starfish("deep_gold", 3, 4))
    page.thing("shells", shells())
    page.thing("urchin", [[urchin(f) for f in FOUR]])
    for letter, kind in (("", "deep_teal"), ("_b", "deep_violet"), ("_c", "deep_rose")):
        page.thing("jelly" + letter, [[beside(jelly(kind, f), letter == "_b") for f in FOUR]])
    for letter, kind in (("", "deep_gold"), ("_b", "bubble")):
        for way in ("left", "right"):
            page.thing(f"shoal{letter}_{way}", [[shoal(kind, way == "right", f) for f in FOUR]])
    for way in ("left", "right"):
        page.thing(f"manta_{way}", [[manta(way == "right", f) for f in FOUR]])
