"""What lives and lies on Crown Reef: coral heads of many kinds, anemones, clams, starfish, tide pools and rocks.
Used by make_tiles_crownhaven.py. All of it stands in knee-deep water, so its foot takes on the color of the lagoon.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from reef_ground import DEEP_SEA, LAGOON, SAND_RAMP, colony
from rig import Rig
from shipwright import chance
from tiles import T, facing

RAMP, mix = palette.RAMPS, palette.mix
LINE = palette.LINE_OF
FOUR = range(4)


def tint(img: np.ndarray, top: int, low: int, sea: str = LAGOON[1], most: float = 0.55) -> np.ndarray:
    """What is under water takes on its color, from row `top` down to row `low`, in three steps."""
    out = img.copy()
    for y in range(max(top, 0), img.shape[0]):
        share = most * min(3, 1 + (y - top) * 3 // max(low - top, 1)) / 3
        for x in np.nonzero(img[y, :, 3])[0]:
            pixel.put(out, int(x), y, mix("#%02x%02x%02x" % tuple(int(v) for v in img[y, x, :3]), sea, share))
    return out


def waterline(img: np.ndarray, y: int, x0: int, x1: int, frame: int) -> None:
    """A thin bright ring where something breaks the surface. It opens and closes like breath."""
    reach = (0, 1, 2, 1)[frame]
    for x in range(x0 - reach, x1 + reach):
        if (x * 3 + frame * 2) % 7 < 5:
            pixel.put(img, x, y, LAGOON[4] if (x + frame) % 5 else LAGOON[3])
    for x in range(x0 + 2 - reach, x1 - 2 + reach):
        if (x * 5 + frame) % 7 < 3:
            pixel.put(img, x, y + 2, LAGOON[3])


def under(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """The shadow something throws on the bottom of the lagoon, behind what is already drawn."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    far = ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2
    empty = img[..., 3] == 0
    pixel.paint(img, empty & (far <= 1) & ((far <= 0.72) | ((xx + yy) % 2 == 0)), mix(LAGOON[2], LAGOON[1], 0.55))
    return img


# Coral heads -----------------------------------------------------------------------------------------

def dome(w: int, h: int, cx: float, cy: float, rx: float, ry: float, ramp: str, seed: int = 0) -> np.ndarray:
    """A brain coral: a round head with a maze of furrows that follow its curve."""
    c = RAMP[ramp]
    yy, xx = np.mgrid[0:h, 0:w]
    x, y = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    far = x * x + y * y
    body = far <= 1
    lit = -(x * 0.55 + y * 0.8)
    img = pixel.new(w, h)
    pixel.paint(img, body, c[2])
    pixel.paint(img, body & (lit > 0.25), mix(c[2], c[3], 0.55))
    pixel.paint(img, body & (lit < -0.3), mix(c[2], c[1], 0.6))
    pixel.paint(img, body & (lit < -0.62), c[1])
    # The maze: bands around the crown, broken and joined by chance.
    ring = np.floor((np.sqrt(far) * max(rx, ry) + steady.sin(steady.arctan2(y, x) * 5 + seed) * 1.1) / 3.0).astype(int)
    part = np.floor((steady.arctan2(y, x) + math.pi) * (ring + 1) * 1.1 + ring * 1.7 + seed).astype(int)
    edge = (ring != pixel.shift(ring + 99, 1, 0) - 99) | (ring != pixel.shift(ring + 99, 0, 1) - 99)
    spoke = ((part != pixel.shift(part + 99, 1, 0) - 99) | (part != pixel.shift(part + 99, 0, 1) - 99)) & (part % 2 == 0)
    maze = ((edge & (chance(part, ring, seed) < 205)) | spoke) & body & (far < 0.9)
    pixel.paint(img, maze, mix(c[1], c[2], 0.35))
    pixel.paint(img, maze & (lit < -0.2), mix(c[1], c[0], 0.3))
    pixel.paint(img, maze & (lit > 0.35), mix(c[2], c[1], 0.35))
    pixel.paint(img, body & ~maze & (lit > 0.5) & pixel.shift(maze, 1, 1), c[3])
    pixel.paint(img, body & ~maze & (lit > 0.72), c[3])
    return pixel.outline(img, LINE, c[0])


def plates(w: int, h: int, tiers: list[tuple[float, float, float]], ramp: str) -> np.ndarray:
    """Table coral: broad flat plates above one another, each with a pale, ragged growing rim and a dark underside.
    A tier is x, y and reach."""
    c = RAMP[ramp]
    yy, xx = np.mgrid[0:h, 0:w]
    layers = []
    for i, (cx, cy, r) in enumerate(tiers):
        img = pixel.new(w, h)
        x, y = xx + 0.5 - cx, yy + 0.5 - cy
        angle = steady.arctan2(y * 2.6, x)
        lobes = steady.sin(angle * 5 + i * 2) * 0.05 + steady.sin(angle * 11 + i) * 0.045
        far = steady.hypot(x / r, y / (r * 0.36)) + lobes
        belly = (abs(x) < r * 0.74 - (y - 1) * 0.9) & (y > 0) & (y < r * 0.5 + 2)
        pixel.paint(img, belly, mix(c[1], c[0], 0.45))
        pixel.paint(img, belly & (x < -r * 0.1) & ((xx + yy) % 3 == 0), c[1])
        rim = steady.hypot(x / r, (y - 1.6) / (r * 0.36)) + lobes <= 1
        pixel.paint(img, rim, c[1])
        top = far <= 1
        pixel.paint(img, top, c[2])
        pixel.paint(img, top & (far > 0.84), c[3])
        pixel.paint(img, top & (far > 0.84) & (y < 0) & (chance(xx, yy, i) < 150), c[4])
        rays = np.floor((angle + math.pi) * 5.1).astype(int)
        knob = chance(rays, np.floor(far * 5).astype(int), i + 3)
        pixel.paint(img, top & (far <= 0.84) & (rays % 2 == 0) & (far > 0.2) & (knob < 170), mix(c[2], c[1], 0.45))
        pixel.paint(img, top & (far <= 0.8) & (knob > 225), mix(c[2], c[3], 0.6))
        layers.append(pixel.inner_line(img, LINE))
    return pixel.stack(layers, LINE)


def branches(w: int, h: int, cx: float, foot: float, tall: float, spread: float, ramp: str, seed: int = 0, count: int = 9) -> np.ndarray:
    """Staghorn: a bush of antlers with pale tips."""
    f = Rig(w, h)
    c = RAMP[ramp]
    layers = []
    order = sorted(range(count), key=lambda i: -abs(i - (count - 1) / 2) - (i % 2) * 2)
    for i in order:
        lean = (i - (count - 1) / 2) / ((count - 1) / 2)
        up = tall * (1 - 0.38 * lean * lean) * (0.72 + (i * 5 + seed) % 4 * 0.1)
        tip = (cx + lean * spread, foot - up)
        knee = (cx + lean * spread * 0.45, foot - up * 0.45)
        img = pixel.new(w, h)
        for a, b, wide in ((( cx + lean * 3, foot), knee, 2.6), (knee, tip, 2.0)):
            pixel.paint(img, f.limb_mask([a, b], [wide + 0.4, wide]), c[2] if (i + seed) % 3 else mix(c[2], c[1], 0.4))
        side = -1 if lean > 0 else 1
        for k, part in ((0, 0.55), (1, 0.78)):
            at = (knee[0] + (tip[0] - knee[0]) * part, knee[1] + (tip[1] - knee[1]) * part)
            way = side if k == 0 else -side
            twig = (at[0] + way * (3.4 - k), at[1] - 3.2)
            pixel.paint(img, f.limb_mask([at, twig], [1.8, 1.5]), c[2])
            pixel.put(img, math.floor(twig[0]), math.floor(twig[1]) - 1, c[4])
        body = img[..., 3] > 0
        pixel.paint(img, body & ~pixel.shift(body, 1, 0), c[3])
        pixel.paint(img, body & ~pixel.shift(body, -1, 0) & pixel.shift(body, 1, 0), c[1])
        x, y = math.floor(tip[0]), math.floor(tip[1])
        for dx, dy in ((0, -1), (0, 0), (-1, 0)):
            pixel.put(img, x + dx, y + dy, c[4])
        layers.append(pixel.inner_line(img, LINE))
    return pixel.stack(layers, LINE)


def fan(w: int, h: int, cx: float, foot: float, r: float, ramp: str, lean: float, seed: int = 0) -> np.ndarray:
    """A sea fan: a flat lace of veins that stands across the current and sways."""
    c = RAMP[ramp]
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    img = pixel.new(w, h)
    x = xx + 0.5 - cx - (foot - yy) * lean * 0.06
    y = foot - yy - 0.5
    angle = steady.arctan2(x, y)
    far = steady.hypot(x * 1.12, y)
    rim = r * (0.93 + 0.05 * steady.sin(angle * 8 + seed) + 0.03 * steady.sin(angle * 19 + seed) - 0.2 * angle * angle)
    body = (abs(angle) < 1.08) & (far < rim) & (far > r * 0.12)
    pixel.paint(img, body, mix(c[1], c[2], 0.45))
    pixel.paint(img, body & (angle > 0.35), c[1])
    mesh = body & (((np.floor(far / 2.6 + abs(angle) * 1.5).astype(int) + np.floor((angle + 2) * 7).astype(int)) % 2) == 0) & (far > r * 0.3)
    pixel.paint(img, mesh, mix(c[2], c[3], 0.25))
    pixel.paint(img, mesh & (angle > 0.35), c[2])
    for k in range(-4, 5):  # the veins, each split in two on its way out
        end = k * 0.24
        bow = lean * 0.06 * r
        mid = (cx + steady.sin(end * 0.8) * r * 0.5 + bow * 0.4, foot - steady.cos(end * 0.8) * r * 0.5)
        pixel.paint(img, f.stroke((cx, foot - 2), mid) & body, c[3] if k <= 0 else c[2])
        for split in (-0.07, 0.07):
            tip = (cx + steady.sin(end + split) * r + bow, foot - steady.cos(end + split) * r)
            pixel.paint(img, f.stroke(mid, tip) & body, c[3] if k <= 0 else c[2])
    pixel.paint(img, body & (far > rim - 1.5), c[3])
    pixel.paint(img, body & (far > rim - 1.2) & (angle < 0) & (chance(xx, yy, seed) < 110), c[4])
    pixel.paint(img, f.limb_mask([(cx, foot), (cx, foot - r * 0.2)], [3.2, 2.2]), c[1])
    return pixel.outline(img, LINE, c[0])


def pipes(w: int, h: int, tubes: list[tuple[int, int, int]], ramp: str, foot: int) -> np.ndarray:
    """A tube sponge: open chimneys of several heights. A tube is x, top and width."""
    c = RAMP[ramp]
    layers = []
    for x, top, wide in tubes:
        img = pixel.new(w, h)
        for y in range(top, foot):
            swell = 1 if (y - top) in (0, 1, 2) else 0
            a, b = x - swell, x + wide + swell
            pixel.rect(img, a, y, b - a, 1, c[2])
            pixel.rect(img, a, y, max(1, wide // 4), 1, c[3])
            pixel.rect(img, b - max(1, wide // 3), y, max(1, wide // 3), 1, c[1])
            if (y - top) % 5 == 4:
                pixel.rect(img, a + 1, y, wide - 1, 1, mix(c[2], c[1], 0.5))
        pixel.rect(img, x - 1, top, wide + 2, 1, c[3])
        pixel.rect(img, x, top - 1, wide, 1, c[4])
        pixel.rect(img, x + 1, top, wide - 2, 1, c[0])
        pixel.rect(img, x, top + 1, wide, 1, c[2])
        layers.append(pixel.inner_line(img, LINE))
    return pixel.stack(layers, LINE)


def small(kind: str, frame: int) -> np.ndarray:
    """One tile of coral for the open shallows."""
    if kind == "brain":
        img = dome(T, T, 8, 9, 6.4, 5.4, "polyp_gold", 1)
    elif kind == "lime":
        img = dome(T, T, 8, 9.4, 6.6, 4.8, "polyp_lime", 4)
    elif kind == "horn":
        img = branches(T, T, 8, 14, 11, 5.6, "polyp_pink", 0, 7)
    elif kind == "cream":
        img = branches(T, T, 8, 14, 9.5, 5.8, "polyp_cream", 2, 7)
    elif kind == "table":
        img = plates(T, T, [(8.4, 9.6, 6.6), (7.2, 6.0, 5.4)], "polyp_violet")
    elif kind == "fan":
        img = fan(T, T, 8, 15, 13.0, "polyp_violet", (0, 0.7, 1.2, 0.7)[frame], 1)
    elif kind == "tubes":
        img = pipes(T, T, [(9, 4, 3), (3, 6, 3), (6, 8, 4), (11, 9, 3)], "polyp_orange", 14)
    else:
        img = plates(T, T, [(8.2, 8.6, 6.8)], "polyp_teal")
    img = tint(img, 9, 14)
    under(img, 9, 13, 7.0, 2.6)
    waterline(img, 13, 3, 14, frame)
    return img


SMALL = ("brain", "horn", "table", "fan", "tubes", "lime", "cream", "teal")


def _head(columns: int, rows: int, layers: list[np.ndarray], frame: int, sea: int, x0: int, x1: int) -> np.ndarray:
    img = pixel.new(columns * T, rows * T)
    for one in layers:
        pixel.over(img, one)
    img = tint(img, sea - 4, rows * T - 1)
    under(img, columns * 8 + 1, sea + 0.5, (x1 - x0) / 2 + 3, 4.0)
    waterline(img, sea, x0, x1, frame)
    return img


def brain_head(frame: int) -> np.ndarray:
    w, h = 48, 48
    layers = [dome(w, h, 23, 24, 18.5, 16.0, "polyp_gold", 2), dome(w, h, 38, 36, 7.4, 6.2, "polyp_lime", 5), dome(w, h, 9, 38, 6.4, 5.0, "polyp_teal", 3)]
    return _head(3, 3, layers, frame, 42, 4, 45)


def stag_bush(frame: int) -> np.ndarray:
    w, h = 48, 48
    layers = [branches(w, h, 25, 42, 34, 20, "polyp_pink", 1, 13), branches(w, h, 12, 44, 17, 8, "polyp_cream", 0, 7)]
    return _head(3, 3, layers, frame, 43, 6, 43)


def table_reef(frame: int) -> np.ndarray:
    w, h = 64, 48
    layers = [plates(w, h, [(36, 32, 22), (26, 23, 20), (40, 13, 16)], "polyp_violet"), dome(w, h, 55, 38, 7, 5.6, "polyp_orange", 1),
              pipes(w, h, [(5, 28, 4), (10, 33, 4), (2, 36, 4)], "polyp_gold", 44)]
    return _head(4, 3, layers, frame, 43, 3, 61)


def fan_pair(frame: int) -> np.ndarray:
    w, h = 48, 48
    lean = (0, 0.8, 1.5, 0.8)[frame]
    layers = [fan(w, h, 25, 43, 34, "polyp_violet", lean, 2), fan(w, h, 13, 43, 21, "polyp_orange", lean, 5), dome(w, h, 39, 40, 6.6, 5.0, "polyp_teal", 2)]
    return _head(3, 3, layers, frame, 43, 5, 45)


def tube_organ(frame: int) -> np.ndarray:
    w, h = 32, 48
    tubes = [(17, 6, 6), (8, 12, 6), (23, 18, 5), (13, 22, 6), (3, 25, 5), (20, 30, 6)]
    img = _head(2, 3, [pipes(w, h, tubes, "polyp_orange", 44)], frame, 43, 3, 30)
    for i, (x, y) in enumerate(((20, 3), (11, 8), (26, 13))):  # a breath of bubbles from one mouth after another
        k = (frame + i) % 4
        if k < 3:
            pixel.put(img, x + k % 2, y - k * 2, LAGOON[4])
    return img


def garden(look: int, frame: int) -> np.ndarray:
    """A whole bank of coral, five tiles wide: what a player should stop for."""
    w, h = 80, 64
    lean = (0, 0.7, 1.3, 0.7)[frame]
    if look == 0:
        layers = [fan(w, h, 54, 50, 42, "polyp_violet", lean, 1), branches(w, h, 30, 50, 42, 20, "polyp_pink", 1, 13), plates(w, h, [(61, 49, 17), (65, 41, 13)], "polyp_teal"),
                  dome(w, h, 16, 48, 13, 10.5, "polyp_gold", 2), pipes(w, h, [(36, 36, 5), (42, 41, 5), (31, 43, 5)], "polyp_orange", 59), dome(w, h, 70, 55, 7, 5, "polyp_lime", 4),
                  branches(w, h, 50, 59, 13, 7, "polyp_cream", 0, 7)]
    else:
        layers = [branches(w, h, 57, 48, 38, 18, "polyp_cream", 2, 13), fan(w, h, 26, 48, 40, "polyp_orange", lean, 4), dome(w, h, 43, 42, 15, 12.5, "polyp_lime", 6),
                  plates(w, h, [(19, 51, 17), (14, 43, 12.5)], "polyp_violet"), dome(w, h, 67, 52, 11, 8.6, "polyp_pink", 1), pipes(w, h, [(37, 45, 5), (43, 49, 5)], "polyp_teal", 60),
                  dome(w, h, 54, 57, 5.6, 4, "polyp_gold", 2)]
    return _head(5, 4, layers, frame, 59, 4, 76)


# Anemones and the fish that live in them -------------------------------------------------------------

FISH = """
..ooow...
kowwooow.
oowwoowoo
kowwooow.
..ooow...
"""


def anemone(look: int, frame: int, fish: bool) -> np.ndarray:
    """A cushion of soft fingers that all lean with the swell."""
    columns = 2
    w, h = columns * T, 2 * T
    ramp = RAMP[("polyp_violet", "polyp_teal")[look]]
    tip = RAMP[("polyp_pink", "polyp_cream")[look]]
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    base = ((xx + 0.5 - 16) / 13.5) ** 2 + ((yy + 0.5 - 21) / 7.5) ** 2 <= 1
    pixel.paint(img, base, ramp[1])
    pixel.paint(img, base & (yy > 24), mix(ramp[1], ramp[0], 0.5))
    lean = (-1, 0, 1, 0)[frame]
    fingers = [(4 + i * 3 + (row % 2), 14 + row * 3) for row in range(4) for i in range(9)]
    for i, (x, y) in enumerate(fingers):
        far = ((x - 16) / 13.0) ** 2 + ((y - 19) / 7.5) ** 2
        if far > 1:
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
        ink = {"o": RAMP["polyp_orange"][2], "w": "#fffaf0", "k": RAMP["polyp_orange"][0]}
        x, y = ((12, 8), (13, 7), (14, 8), (13, 9))[frame]
        one = pixel.new(w, h)
        pixel.grid(one, x, y, FISH, ink)
        pixel.over(img, pixel.outline(one, LINE, RAMP["polyp_orange"][0]))
        pixel.put(img, x + 1, y + 2, "#2f1b2e")
    img = tint(img, 24, 31)
    under(img, 17, 26, 15, 4.6)
    return img


# Clams, stars and shells -----------------------------------------------------------------------------

def giant_clam(frame: int) -> np.ndarray:
    """As wide as a table. It opens a little, shows its blue lips, and thinks better of it."""
    w, h = 48, 32
    s, m = RAMP["polyp_cream"], RAMP["lantern_blue"]
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    gap = (4, 6, 7, 6)[frame]
    # Five deep folds: the two shells meet in a zigzag like the teeth of a wheel.
    side = (xx + 0.5 - 24) / 21.0
    fold = np.abs(((xx + 0.5 - 24) / 8.4 + 0.5) % 1.0 - 0.5) * 2  # 0 on a ridge, 1 in a furrow
    arc = np.sqrt(np.maximum(1 - side * side, 0))
    lip = 18 - arc * 2.0 + fold * 4.2 - 2.0  # where the front shell ends
    layers = []
    back = pixel.new(w, h)
    top = (yy > 18 - arc * (9.0 + gap) + fold * 2.6) & (yy < 18) & (np.abs(side) < 0.97)
    pixel.paint(back, top, s[2])
    pixel.paint(back, top & (fold < 0.35), s[3])
    pixel.paint(back, top & (fold > 0.75), s[1])
    pixel.paint(back, top & (yy > 18 - arc * (4.5 + gap)), mix(s[1], s[0], 0.3))
    layers.append(f.layer(back))
    soft = pixel.new(w, h)
    flesh = (yy > 18 - arc * (4.0 + gap) + (1 - fold) * 2.4) & (yy < 22) & (np.abs(side) < 0.9)
    pixel.paint(soft, flesh, m[1])
    pixel.paint(soft, flesh & ((yy + np.floor(fold * 3).astype(int)) % 4 == 1), m[2])
    pixel.paint(soft, flesh & (chance(xx // 2, yy // 2, 5) < 60), RAMP["cyan"][2])
    pixel.paint(soft, flesh & ~pixel.shift(flesh, 0, 1), m[3])
    pixel.paint(soft, flesh & pixel.shift(~pixel.shift(flesh, 0, 1) & flesh, 0, 1), m[2])
    layers.append(f.layer(soft))
    front = pixel.new(w, h)
    low = (yy > lip) & (yy < 18 + arc * 10.5) & (np.abs(side) < 0.99)
    pixel.paint(front, low, s[2])
    pixel.paint(front, low & (fold < 0.4), s[3])
    pixel.paint(front, low & (fold < 0.2) & (side < 0.3), s[4])
    pixel.paint(front, low & (fold > 0.72), s[1])
    pixel.paint(front, low & (fold > 0.9), mix(s[1], s[0], 0.5))
    pixel.paint(front, low & (side > 0.6) & (fold < 0.72), mix(s[2], s[1], 0.5))
    for k in (5.0, 9.0):  # a rib for every ten years
        pixel.paint(front, low & (np.abs(yy + 0.5 - lip - k * arc) < 0.6) & (fold < 0.9), mix(s[1], s[2], 0.4))
    pixel.paint(front, low & ~pixel.shift(low, 0, 1), s[4])
    pixel.paint(front, low & (chance(xx // 2, yy // 2, 17) < 14) & (yy > 21), RAMP["polyp_lime"][2])
    layers.append(f.layer(front))
    img = tint(pixel.stack(layers, LINE), 23, 30)
    under(img, 25, 27, 23, 4.6)
    waterline(img, 28, 7, 42, frame)
    if frame == 3:
        for x, y in ((22, 3), (25, 1)):
            pixel.put(img, x, y, LAGOON[4])
    return img


STAR = """
....a....
...aba...
...abc...
aaabbbccc
.abbbbbc.
..abbbc..
..abcbbc.
.abc..bc.
.ac....c.
"""


def starfish(ramp: str, x: int = 3, y: int = 4, flip: bool = False) -> np.ndarray:
    c = RAMP[ramp]
    img = pixel.new(T, T)
    pixel.grid(img, x, y, STAR, {"a": c[3], "b": c[2], "c": c[1]})
    img = pixel.outline(img, LINE, c[0])
    for px, py in ((x + 4, y + 2), (x + 4, y + 4), (x + 2, y + 4), (x + 6, y + 4), (x + 3, y + 6)):
        pixel.put(img, px, py, c[4])
    return pixel.flip(img) if flip else img


SHELLS = """
................
................
................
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
................
................
"""


def shells() -> np.ndarray:
    s, p = RAMP["polyp_cream"], RAMP["polyp_pink"]
    img = pixel.new(T, T)
    pixel.grid(img, 0, 0, SHELLS, {"o": SAND_RAMP[0], "w": s[3], "p": p[3], "b": RAMP["polyp_orange"][3]})
    return img


def urchin(frame: int) -> np.ndarray:
    """All spines and no company."""
    img = pixel.new(T, T)
    v = RAMP["plum"]
    f = Rig(T, T)
    for k in range(12):
        a = k * math.pi / 6 + (0.1 if frame % 2 else 0)
        long = 6.2 if k % 2 else 5.0
        pixel.paint(img, f.stroke((8, 8.5), (8 + steady.cos(a) * long, 8.5 + steady.sin(a) * long * 0.9)), v[0] if k in (2, 3, 4) else v[1])
    core = pixel.disc(T, T, 8.5, 9, 3.4)
    pixel.paint(img, core, v[1])
    pixel.paint(img, pixel.disc(T, T, 7.8, 8.2, 2.0), v[2])
    pixel.put(img, 7, 7, v[3])
    return img


def tide_pool(look: int, frame: int) -> np.ndarray:
    """A hollow in the sand that keeps a piece of the sea when the tide goes: a whole small world."""
    w, h = 48, 32
    yy, xx = np.mgrid[0:h, 0:w]
    turn = steady.arctan2((yy - 16) * 1.5, xx - 24)
    wob = steady.sin(turn * 2 + 1 + look) * 0.05 + steady.sin(turn * 5 + look * 2) * 0.04 + steady.sin(turn * 3 + look) * 0.03
    far = steady.hypot((xx + 0.5 - 24) / 22.5, (yy + 0.5 - 16) / 14.0) + wob
    img = pixel.new(w, h)
    pixel.paint(img, far <= 1.0, mix(SAND_RAMP[1], SAND_RAMP[2], 0.4))
    pixel.paint(img, far <= 0.93, SAND_RAMP[1])
    pixel.paint(img, far <= 0.86, mix(LAGOON[0], LAGOON[1], 0.5))
    pool = far <= 0.8
    pixel.paint(img, pool, LAGOON[2])
    pixel.paint(img, pool & (far < 0.52), mix(LAGOON[2], LAGOON[1], 0.45))
    pixel.paint(img, pool & (yy < 9) & (far > 0.6), LAGOON[1])
    if look == 0:
        colony(img, 14, 14, 3.6, "horn", "polyp_pink", False)
        colony(img, 33, 19, 3.2, "brain", "polyp_gold", False)
        pixel.over(img, tint(starfish("polyp_orange", 0, 0), 0, 9, LAGOON[2], 0.3), 20, 11)
        crab = "r...r\n.rrr.\nrRrRr\n.rrr.\nr.r.r"
        pixel.grid(img, (27, 27, 28, 28)[frame], 9, crab, {"r": RAMP["polyp_orange"][2], "R": RAMP["polyp_orange"][0]})
    else:
        colony(img, 31, 13, 4.0, "table", "polyp_violet", False)
        colony(img, 15, 19, 2.8, "tube", "polyp_teal", False)
        for i, (x, y) in enumerate(((20, 12), (24, 15), (21, 18))):  # three tiny fish that keep their distance from one another
            dx = (0, 1, 2, 1)[(frame + i) % 4]
            pixel.grid(img, x + dx, y, "b.yy\nbyyw\nb.yy".replace("b.", "."), {"y": RAMP["polyp_gold"][2], "b": RAMP["polyp_gold"][1], "w": RAMP["polyp_gold"][0]})
    for i, (x, y, n) in enumerate(((10, 10, 5), (28, 22, 6), (36, 13, 4))):
        if (frame + i) % 4 < 2:
            pixel.rect(img, x, y, n, 1, LAGOON[3])
            pixel.rect(img, x + 2, y - 1, 2, 1, LAGOON[4])
    return img


# Rocks -----------------------------------------------------------------------------------------------

def reef_rock(columns: int, rows: int, lumps: list[tuple[float, float, float, float]], frame: int, seed: int, wet: bool = True) -> np.ndarray:
    """Old grey coral rock, eaten by the sea: lumps with holes, a dark wet foot, and living coral on its shoulders."""
    w, h = columns * T, rows * T
    r = RAMP["bleached"]
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    layers = []
    for i, (cx, cy, rx, ry) in enumerate(lumps):
        x, y = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
        rough = (chance(xx // 3, yy // 3, seed + i) / 255 - 0.5) * 0.24
        body = (x * x + y * y + rough <= 1) & (yy < h - 1)
        lit = -(x * 0.55 + y * 0.8) + (chance(xx // 2, yy // 2, seed + i + 9) / 255 - 0.5) * 0.5
        img = pixel.new(w, h)
        pixel.paint(img, body, r[2])
        pixel.paint(img, body & (lit > 0.35), r[3])
        pixel.paint(img, body & (lit > 0.85), r[4])
        pixel.paint(img, body & (lit < -0.25), r[1])
        pixel.paint(img, body & (lit < -0.8), mix(r[1], r[0], 0.5))
        hole = body & (chance(xx // 2, yy // 2, seed + i + 30) < 22) & (y > -0.5)
        pixel.paint(img, hole, mix(r[0], r[1], 0.4))
        pixel.paint(img, body & pixel.shift(hole, 0, 1) & ~hole, r[3])
        layers.append(f.layer(img))
    img = pixel.stack(layers, LINE)
    if wet:
        solid = img[..., 3] > 0
        low = solid & (yy > h - 7)
        pixel.paint(img, low & (chance(xx, yy, seed + 3) < 170), mix(r[1], RAMP["moss"][0], 0.5))
        img = tint(img, h - 5, h - 1)
        under(img, w / 2 + 1, h - 3.5, w / 2 - 1.5, 3.4)
        waterline(img, h - 3, 3, w - 3, frame)
    return img


def rock(look: int, frame: int) -> np.ndarray:
    lumps = ([(8, 9.5, 6.4, 5.8)], [(5.4, 11, 4.4, 3.8), (11, 8.4, 4.4, 5.6)], [(9.4, 11.2, 5.6, 3.6), (5.4, 8.4, 3.6, 4.6)])[look]
    return reef_rock(1, 1, lumps, frame, 3 + look * 5)


def rock_big(look: int, frame: int) -> np.ndarray:
    if look == 0:
        img = reef_rock(3, 3, [(32, 26, 13, 17), (15, 30, 12.5, 14.5), (25, 38, 14, 8)], frame, 11)
        colony(img, 12, 21, 4.4, "horn", "polyp_pink", False)
        colony(img, 36, 14, 3.8, "brain", "polyp_gold", False)
    else:
        img = reef_rock(2, 2, [(20, 17, 10, 12.5), (9.5, 22, 7.5, 7.5)], frame, 23)
        colony(img, 21, 8, 3.4, "tube", "polyp_orange", False)
    return img


# Under the clear water: patches one wades over -------------------------------------------------------

def shoal(look: int, frame: int) -> np.ndarray:
    """A bank of pale sand under the water, with a net of sunlight on it."""
    w, h = 64, 48
    yy, xx = np.mgrid[0:h, 0:w]
    angle = steady.arctan2((yy - 24) * 1.4, xx - 32)
    far = steady.hypot((xx + 0.5 - 32) / 30.5, (yy + 0.5 - 24) / 22.5) + steady.sin(angle * 3 + look * 2.2) * 0.10 + steady.sin(angle * 5 + look) * 0.05
    pale, paler = mix(LAGOON[2], LAGOON[3], 0.42), mix(LAGOON[3], SAND_RAMP[3], 0.16)
    img = pixel.new(w, h)
    pixel.paint(img, (far <= 1.0) & ((xx + yy * 2) % 4 < 1), pale)
    pixel.paint(img, (far <= 0.92) & ((xx + yy * 2) % 4 < 2), pale)
    pixel.paint(img, far <= 0.84, pale)
    pixel.paint(img, (far <= 0.66) & ((xx + yy * 2) % 4 < 2), paler)
    pixel.paint(img, far <= 0.58, paler)
    # The net: borders between slowly turning cells.
    best = np.full((h, w), 999.0)
    second = np.full((h, w), 999.0)
    for j in range(-1, 5):
        for i in range(-1, 6):
            a = (frame / 4 + chance(i, j, look + 3) / 255) * 2 * math.pi
            px = (i + 0.5 + (chance(i, j, look) / 255 - 0.5) * 0.9 + (j % 2) * 0.5) * 13 + steady.cos(a) * 1.2
            py = (j + 0.5 + (chance(i, j, look + 7) / 255 - 0.5) * 0.9) * 10 + steady.sin(a) * 0.9
            bent = steady.sin((yy + px) * 0.55) * 1.2
            away = steady.hypot(xx + 0.5 - px + bent, (yy + 0.5 - py + steady.sin(xx * 0.5) * 0.9) * 1.3)
            second = np.where(away < best, best, np.minimum(second, away))
            best = np.minimum(best, away)
    net = (second - best) < 0.95
    node = (second - best < 1.5) & (chance(xx // 6, yy // 5, look + 13 + frame // 2) < 70)
    pixel.paint(img, net & (far <= 0.9), LAGOON[3])
    pixel.paint(img, net & (far <= 0.6), mix(LAGOON[3], LAGOON[4], 0.55))
    pixel.paint(img, net & node & (far <= 0.6), LAGOON[4])
    return img


def seagrass(look: int, frame: int) -> np.ndarray:
    """A meadow under water. All blades bow to the same swell, one after another."""
    w, h = 48, 32
    img = pixel.new(w, h)
    dark, green, light = mix(LAGOON[1], RAMP["palace_garden"][1], 0.45), mix(LAGOON[1], RAMP["palace_garden"][2], 0.55), mix(LAGOON[2], RAMP["palace_garden"][3], 0.55)
    yy, xx = np.mgrid[0:h, 0:w]
    far = steady.hypot((xx + 0.5 - 24) / 22, (yy + 0.5 - 17) / 12.5) + (chance(xx // 3, yy // 2, look) / 255 - 0.5) * 0.3
    pixel.paint(img, (far <= 0.95) & ((xx + yy) % 2 == 0), mix(LAGOON[2], LAGOON[1], 0.6))
    for y in range(8, 30, 3):
        for x in range(3 + y % 2, 45, 3):
            px = x + chance(x, y, look + 2) % 3
            if ((px - 24) / 20) ** 2 + ((y - 19) / 11) ** 2 > 1:
                continue
            tall = 5 + chance(x, y, look + 5) % 3
            bend = (0, 1, 2, 1)[(frame + px // 12) % 4]
            for k in range(tall):
                dx = bend if k > tall * 0.6 else bend // 2 if k > tall * 0.3 else 0
                pixel.put(img, px + dx, y - k, dark if k < 2 else green if k < tall - 1 else light)
    return img


def sunken_stones(look: int) -> np.ndarray:
    """Pebbles and broken coral on the bottom."""
    img = pixel.new(2 * T, T)
    low, mid, high = mix(LAGOON[2], LAGOON[1], 0.7), mix(LAGOON[2], RAMP["bleached"][1], 0.35), mix(LAGOON[3], RAMP["bleached"][3], 0.35)
    for x, y, r in ((((6, 9, 2.4), (12, 6, 1.8), (22, 10, 2.8), (27, 5, 1.6)), ((5, 5, 1.8), (15, 10, 2.6), (20, 8, 1.6), (28, 11, 2.0)))[look]):
        pixel.paint(img, pixel.disc(32, 16, x + 0.6, y + 1.0, r + 0.3), low)
        pixel.paint(img, pixel.disc(32, 16, x, y, r), mid)
        pixel.paint(img, pixel.disc(32, 16, x - 0.5, y - 0.6, r * 0.55), high)
    return img


def add_to(page) -> None:
    for i, kind in enumerate(SMALL):
        page.thing("coral" + ("_" + "abcdefgh"[i] if i else ""), [[small(kind, f) for f in FOUR]])
    page.thing("brain_coral", [[brain_head(f) for f in FOUR]])
    page.thing("staghorn", [[stag_bush(f) for f in FOUR]])
    page.thing("table_coral", [[table_reef(f) for f in FOUR]])
    page.thing("sea_fans", [[fan_pair(f) for f in FOUR]])
    page.thing("tube_sponge", [[tube_organ(f) for f in FOUR]])
    page.thing("coral_garden", [[garden(0, f) for f in range(3)]])
    page.thing("coral_garden_b", [[garden(1, f) for f in range(3)]])
    page.thing("anemone", [[anemone(0, f, True) for f in FOUR]])
    page.thing("anemone_b", [[anemone(1, f, False) for f in FOUR]])
    page.thing("giant_clam", [[giant_clam(f) for f in FOUR]])
    for name, ramp, flip in (("starfish", "polyp_orange", False), ("starfish_b", "polyp_violet", True), ("starfish_c", "polyp_pink", False)):
        page.thing(name, starfish(ramp, 3, 4, flip))
    page.thing("shells", shells())
    page.thing("urchin", [[urchin(f) for f in FOUR]])
    page.thing("tide_pool", [[tide_pool(0, f) for f in FOUR]])
    page.thing("tide_pool_b", [[tide_pool(1, f) for f in FOUR]])
    for i, letter in enumerate(("", "_b", "_c")):
        page.thing("rock" + letter, [[rock(i, f) for f in FOUR]])
    page.thing("reef_rock", [[rock_big(0, f) for f in FOUR]])
    page.thing("reef_rock_b", [[rock_big(1, f) for f in FOUR]])
    page.thing("shoal", [[shoal(0, f) for f in FOUR]])
    page.thing("shoal_b", [[shoal(1, f) for f in FOUR]])
    page.thing("seagrass", [[seagrass(0, f) for f in FOUR]])
    page.thing("seagrass_b", [[seagrass(1, f) for f in FOUR]])
    page.thing("sunken_stones", sunken_stones(0))
    page.thing("sunken_stones_b", sunken_stones(1))
