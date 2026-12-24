"""Old Clamps, the boss of Verbena Cay: a crab as large as a cottage that used to dig out the harbor.

Villagers have patched it for decades and children rode on it, so there is a bench on its back, a lever
that lets you steer, and chalk drawings on its shell. Then something clamped itself to its head, and its
green lights went red. In battle it faces right. Rows: idle, attack, hurt and defeat, then the same four
pulled into its shell. When it is beaten the thing falls off, the lights turn green, and it sits down.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
from functools import lru_cache

import numpy as np

import palette
import pixel
import steady
from rig import Rig

RAMP, LINE = palette.RAMPS, palette.LINE_OF
Point = tuple[float, float]
W, H = 144, 112
RUST, PAINT, BRASS, IRON, FAR, OCHRE, WOOD, STEEL = (RAMP[n] for n in ("rust", "verdigris", "brass", "iron", "iron_far", "dredge", "wood", "steel"))
WHITE, LEAF, CREAM = RAMP["white"], RAMP["leaf"], RAMP["cream"]
FOAM = (RAMP["shallow"][3], RAMP["shallow"][4])


# Shapes --------------------------------------------------------------------------------------------

def clipped(size: tuple[int, int], points: list[Point], pad: float, draw) -> np.ndarray:
    """A mask drawn only around its points: these frames are too large to paint whole each time."""
    w, h = size
    out = np.zeros((h, w), bool)
    x0, y0 = math.floor(min(p[0] for p in points) - pad), math.floor(min(p[1] for p in points) - pad)
    x1, y1 = math.ceil(max(p[0] for p in points) + pad), math.ceil(max(p[1] for p in points) + pad)
    part = pixel.shape(x1 - x0, y1 - y0, lambda d, s: draw(d, s, x0, y0))
    a, b, c, e = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if a < c and b < e:
        out[b:e, a:c] = part[b - y0:e - y0, a - x0:c - x0]
    return out


def poly(size: tuple[int, int], points: list[Point]) -> np.ndarray:
    return clipped(size, points, 1, lambda d, s, x0, y0: d.polygon([((x - x0) * s, (y - y0) * s) for x, y in points], fill=255))


def tube(size: tuple[int, int], points: list[Point], widths: list[float]) -> np.ndarray:
    def draw(d, s: int, x0: int, y0: int) -> None:
        local = [((x - x0) * s, (y - y0) * s, w * s / 2) for (x, y), w in zip(points, widths)]
        for i, (x, y, r) in enumerate(local):
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
            if i:
                px, py, pr = local[i - 1]
                a = steady.arctan2(y - py, x - px) + math.pi / 2
                c, n = steady.cos(a), steady.sin(a)
                d.polygon([(px + c * pr, py + n * pr), (x + c * r, y + n * r), (x - c * r, y - n * r), (px - c * pr, py - n * pr)], fill=255)
    return clipped(size, points, max(widths) / 2 + 1, draw)


def ball(size: tuple[int, int], at: Point, r: float) -> np.ndarray:
    return tube(size, [at], [r * 2])


def bulk(mask: np.ndarray, ramp: list[str], deep: int = 3, lit: int = 2, glint: bool = True) -> np.ndarray:
    """A heavy thing: wide shade along the bottom right, wide light along the top left, a worn bright edge."""
    img = pixel.new(mask.shape[1], mask.shape[0])
    pixel.paint(img, mask, ramp[2])
    if lit:
        pixel.paint(img, mask & ~pixel.shift(mask, lit, lit), ramp[3])
    if deep:
        pixel.paint(img, mask & ~pixel.shift(mask, -deep, -deep), ramp[1])
    if glint and len(ramp) > 4:
        yy, xx = np.mgrid[0:mask.shape[0], 0:mask.shape[1]]
        edge = mask & ~pixel.shift(mask, 1, 1) & pixel.shift(mask, -4, -4)
        pixel.paint(img, edge & ((xx + yy * 2) % 11 < 7), ramp[4])
    return img


def flat(mask: np.ndarray, color: str) -> np.ndarray:
    img = pixel.new(mask.shape[1], mask.shape[0])
    pixel.paint(img, mask, color)
    return img


def lined(img: np.ndarray) -> np.ndarray:
    return pixel.inner_line(img, LINE)


def stamp(size: tuple[int, int], rows: str, ink: dict[str, str], x: float, y: float, line: bool = True) -> np.ndarray:
    img = pixel.new(*size)
    pixel.grid(img, round(x), round(y), rows, ink)
    return lined(img) if line else img


# The shell -----------------------------------------------------------------------------------------

# Nothing round with spokes here: that would look like the mark of whoever made the siphons.
HEART = """
.cc.cc.
c..c..c
c.....c
.c...c.
..c.c..
...c...
"""
FISH = """
..cccc..c
.c....cc.
c.c....c.
.c....cc.
..cccc..c
"""
KIDS = """
.ccc.....ccc.
.c.c.....c.c.
.ccc.....ccc.
c.c...c...c.c
.ccccc.ccccc.
..c.......c..
.c.c.....c.c.
"""
STAR = """
...p...
..Ppq..
PPPpppq
.PpPqq.
.Pp.pq.
Pp...pq
"""
BARNACLE = ".wv.\nwoov\nwoov\nvvvu"
SMALL_BARNACLE = "wv\nou"


def dome(size: tuple[int, int], cx: float, cy: float, rx: float, ry: float, tilt: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Half a ball seen from a little above: its mask, how much light falls on it, latitude and longitude."""
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w]
    nx, up = (xx + 0.5 - cx) / rx, -(yy + 0.5 - cy) / ry
    inside = nx ** 2 + up ** 2 < 1
    nz = np.sqrt(np.clip(1 - nx ** 2 - up ** 2, 0, 1))
    high = up * steady.cos(tilt) + nz * steady.sin(tilt)
    front = nz * steady.cos(tilt) - up * steady.sin(tilt)
    return inside & (high >= 0), -0.52 * nx + 0.6 * up + 0.61 * nz, steady.arcsin(np.clip(high, -1, 1)), steady.arctan2(nx, front)


def plates(mask: np.ndarray, light: np.ndarray, lat: np.ndarray, lon: np.ndarray, rows: tuple[float, ...], step: tuple[float, ...], ramps: dict[tuple[int, int], list[str]],
           levels: tuple[float, float, float] = (0.24, 0.62, 0.86)) -> np.ndarray:
    """Riveted plates over a dome. Each keeps the light of the place it is in, with a bright upper edge and a dark seam."""
    row = np.searchsorted(np.array(rows), lat)
    column = np.floor((lon + row * 0.31) / np.array(step)[np.clip(row, 0, len(step) - 1)]).astype(int)
    plate = row * 100 + column
    level = 1 + (light > levels[0]).astype(int) + (light > levels[1]) + (light > levels[2])
    img = pixel.new(mask.shape[1], mask.shape[0])
    seam = mask & ((plate != pixel_shift(plate, 1, 0)) | (plate != pixel_shift(plate, 0, 1)))
    below = mask & ~seam & (pixel.shift(seam, 0, 1) | pixel.shift(seam, 1, 0))
    above = mask & ~seam & (pixel.shift(seam, 0, -1) | pixel.shift(seam, -1, 0))
    level = np.clip(level + below.astype(int) - (above & ~below).astype(int), 1, 4)
    for key in np.unique(plate[mask]):
        ramp = ramps.get((int(key) // 100, int(key) % 100 if key % 100 < 50 else int(key) % 100 - 100), RUST)
        here = mask & (plate == key)
        for k in range(1, 5):
            pixel.paint(img, here & (level == k), ramp[min(k, len(ramp) - 1)])
        pixel.paint(img, here & seam, ramp[0])
    return img


def pixel_shift(a: np.ndarray, dx: int, dy: int) -> np.ndarray:
    out = a.copy()
    out[dy:, dx:] = a[:a.shape[0] - dy, :a.shape[1] - dx]
    return out


CX, CY, RX, RY, TILT = 54, 63, 46, 41, 0.38


@lru_cache(maxsize=4)
def shell(lights: str) -> np.ndarray:
    """Dome and rim at their usual place, with everything that has been bolted on, drawn on or grown there."""
    size = (W, H)
    mask, light, lat, lon = dome(size, CX, CY, RX, RY, TILT)
    faded = [*PAINT[:3], palette.mix(PAINT[2], PAINT[3], 0.7), PAINT[3]]
    paint = {(1, -2): faded, (1, 1): faded, (2, 0): faded, (2, -1): faded, (0, 1): BRASS, (3, 0): faded}
    img = plates(mask, light, lat, lon, (0.34, 0.74, 1.12), (0.52, 0.6, 0.86, 1.6), paint)
    yy, xx = np.mgrid[0:H, 0:W]
    # Rust eats the old harbor paint from below and runs down from the rivets.
    flake = steady.sin(xx * 0.55 + yy * 0.21) + steady.sin(yy * 0.63 - xx * 0.17) + steady.sin(xx * 0.23 + 1.7)
    drawing = (xx > 47) & (xx < 59) & (yy > 33) & (yy < 46)
    for shade, rust in zip(faded[1:], (RUST[1], RUST[2], RUST[3], RUST[3])):
        same = (img[..., :3] == pixel.rgb(shade)).all(axis=2) & mask
        pixel.paint(img, same & (flake > 1.25) & ~drawing, rust)
    for x, y, n in ((22, 47, 7), (38, 53, 9), (41, 30, 6), (70, 50, 8), (84, 57, 7), (58, 31, 5), (28, 64, 6), (63, 62, 8)):
        for k in range(n):
            if mask[y + k, x] and k != 1:
                level = [i for i, c in enumerate(RUST) if tuple(img[y + k, x, :3]) == pixel.rgb(c)]
                pixel.put(img, x, y + k, RUST[max((level or [2])[0] - 1, 1)])
        pixel.put(img, x, y, STEEL[1])
        pixel.put(img, x - 1, y - 1, STEEL[3])
        pixel.put(img, x, y - 1, STEEL[2])
        pixel.put(img, x - 1, y, STEEL[2])
    # Planks from somebody's fence, nailed over a hole.
    planks = poly(size, [(24, 53), (43, 50), (44.6, 64), (25.4, 67)])
    board = bulk(planks, WOOD, deep=1, lit=1)
    for a, b in (((24, 57.6), (44, 54.6)), ((24.6, 62.4), (44.4, 59.4))):
        cut = tube(size, [a, b], [1.1, 1.1]) & planks
        pixel.paint(board, cut, WOOD[0])
        pixel.paint(board, pixel.shift(cut, 0, 1) & planks & ~cut, WOOD[4])
    for x, y in ((27, 55), (41, 53), (28, 60), (42, 58), (28, 64), (42, 62)):
        pixel.put(board, x, y, STEEL[3])
        pixel.put(board, x + 1, y + 1, WOOD[0])
    pixel.over(img, pixel.outline(board, LINE))
    chalk = {"c": palette.mix(CREAM[3], RUST[3], 0.18)}
    pixel.grid(img, 49, 37, HEART, {"c": RAMP["coral_pink"][1]})
    pixel.grid(img, 47, 52, KIDS, chalk)
    pixel.grid(img, 66, 40, FISH, chalk)
    coral = RAMP["coral_pink"]
    pixel.over(img, pixel.outline(stamp(size, STAR, {"P": coral[3], "p": coral[2], "q": coral[1]}, 17, 38, line=False), LINE))
    # The rim: iron, with running lights between the rivets.
    rim = np.zeros_like(mask)
    for k in range(1, 9):
        rim |= pixel.shift(mask, 0, k)
    rim &= ~mask
    band = pixel.new(W, H)
    pixel.paint(band, rim, IRON[2])
    pixel.paint(band, rim & (xx > 78), IRON[1])
    top = rim & pixel.shift(mask, 0, 1)
    low = rim & ~pixel.shift(rim, 0, -2)
    pixel.paint(band, low, IRON[1])
    pixel.paint(band, low & (xx > 78), FAR[1])
    pixel.paint(band, pixel.shift(top, 0, 1) & rim & (xx < 86), IRON[3])
    pixel.paint(band, top, IRON[0])
    pixel.over(img, band)
    bottom = [int(np.nonzero(mask[:, x])[0].max()) if mask[:, x].any() else 0 for x in range(W)]
    for n, x in enumerate(range(16, 98, 9)):
        y = bottom[x] + 5
        if n % 2:
            glass = {"red": RAMP["red"], "green": RAMP["moss"], "dim": RAMP["moss"], "off": FAR}[lights if lights != "one" else "red" if n == 5 else "off"]
            bright = lights in ("red", "green") or (lights == "one" and n == 5)
            pixel.rect(img, x - 2, y - 2, 5, 5, IRON[0])
            pixel.rect(img, x - 1, y - 1, 3, 3, glass[2] if bright else glass[1])
            pixel.put(img, x - 1, y - 1, "#fff4e0" if bright else glass[2])
            pixel.put(img, x, y - 1, glass[3] if bright else glass[2])
            pixel.put(img, x - 1, y, glass[3] if bright else glass[2])
        else:
            pixel.put(img, x, y, IRON[0])
            pixel.put(img, x - 1, y - 1, STEEL[3])
            pixel.put(img, x, y - 1, IRON[3])
            pixel.put(img, x - 1, y, IRON[3])
    crust = {"w": WHITE[3], "v": WHITE[1], "o": WHITE[0], "u": WHITE[0]}
    for rows, spots in ((BARNACLE, ((9, 60), (13, 65), (18, 72), (12, 71), (72, 72), (30, 78))), (SMALL_BARNACLE, ((13, 58), (17, 68), (23, 76), (77, 77), (69, 78), (26, 80), (10, 67), (88, 67)))):
        for x, y in spots:
            if img[y + 1, x + 1, 3]:
                pixel.over(img, pixel.outline(stamp(size, rows, crust, x, y, line=False), {pixel.rgb(c): WHITE[0] for c in WHITE}))
    return lined(img)


BENCH = """
.xxxxxxxxxxxxxxxxxxxxxxxxxxxx.
xxxwwwwwwxwwwwwwwwwxwwwwwwwwwv
wwwwwwwwwwwwwwwwwwwwwwwwwwwwvv
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
xxxwwwwwwwwwxwwwwwwwwwwxwwwwwv
wwwwwwwwwwwwwwwwwwwwwwwwwwwwvv
kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk
.vv..vv................vv..vv.
.vv..vv................vv..vv.
xyyyyyyyyyyyyyyyyyyyyyyyyyyyxx
xxxxxxxxxxxxxxxxxxxxxxxxxxxxxw
wwwwwwwwwwwwwwwwwwwwwwwwwwwwvv
kvvkkkkkkkkkkkkkkkkkkkkkkkkvvk
.vv......................vv...
.vv......................vv...
.vv......................vv...
"""
SIPHON = """
.....kkkkkkk.....
...kkBbbbbbbkk...
..kBbbbbbbbbbbk..
.kBbrrbbrrbbrrbk.
.kbbRrbbRrbbRrbk.
kbbbbbbbbbbbbbbkk
kkbbkkbbbbkkbbkkk
.kbk..kbbk..kbk..
.kk...kbk....kk..
.k.....k......k..
"""


# The rest of the machine ---------------------------------------------------------------------------

@dataclass
class Clamps:
    x: int = 0
    y: int = 0  # how far the body has sunk
    lights: str = "red"  # red, one, off, dim or green
    lids: str = "angry"  # angry, wide, shut, sad or kind
    jaw: float = 3  # how wide its mouth stands open
    smile: bool = False
    near: Point = (99, 97)
    near_turn: float = -4
    near_jaw: float = 10
    elbow: Point | None = None  # of the near arm
    far: Point = (126, 61)
    far_turn: float = -80
    far_jaw: float = 18
    chin: int = 0  # how far the head is lowered
    stalk: Point = (0, 0)  # how far the eyes lean
    step: tuple[float, ...] = (0, 0, 0, 0)
    siphon: Point | None = (0, 0)  # moved away from its place on the head
    tuck: bool = False
    peek: int = 0  # where it looks from inside
    rattle: int = 0
    fold: bool = False  # legs folded, the body on the ground
    steam: int = 0
    sway: float = 0
    sparks: tuple[Point, ...] = ()
    burst: tuple[float, float, float] | None = None  # where a claw came down: x, y and size
    clang: tuple[tuple[float, float, float], ...] = ()  # short lines around a blow: x, y and angle


PALM = [(-6, -5), (0, -11), (10, -15), (20, -14), (25, -8), (24, -1), (36, 3), (46, -4), (46, 5), (37, 12), (22, 15), (8, 13), (-3, 7)]
FINGER = [(13, -11), (18, -20), (30, -24), (42, -18), (49, -7), (47, -3), (40, -10), (30, -13), (22, -6)]
PIVOT = (18, -10)


def turned(points: list[Point], at: Point, angle: float, scale: float, about: Point | None = None, extra: float = 0) -> list[Point]:
    out = []
    for x, y in points:
        if about:
            a = math.radians(extra)
            dx, dy = x - about[0], y - about[1]
            x, y = about[0] + dx * steady.cos(a) - dy * steady.sin(a), about[1] + dx * steady.sin(a) + dy * steady.cos(a)
        a = math.radians(angle)
        out.append((at[0] + scale * (x * steady.cos(a) - y * steady.sin(a)), at[1] + scale * (x * steady.sin(a) + y * steady.cos(a))))
    return out


SHUT = -19  # the jaw of a closed claw


def claw(at: Point, turn: float, jaw: float, scale: float, far: bool = False, flip: bool = False) -> list[np.ndarray]:
    """Two halves of a dredging grab: ocher paint, worn stripes, rust in the corners and steel teeth.
    A flipped claw points left."""
    size = (W, H)
    ramp = [OCHRE[0], OCHRE[1], palette.mix(OCHRE[1], OCHRE[2], 0.5), OCHRE[2], OCHRE[3]] if far else OCHRE
    mirror = lambda points: [(2 * at[0] - x, y) for x, y in points] if flip else points
    go = lambda points: mirror(turned(points, at, turn, scale))
    lift = lambda points: mirror(turned(points, at, turn, scale, PIVOT, -jaw))
    layers = []
    closed = jaw <= -15
    if closed:
        layers.append(lined(flat(poly(size, go([(20, -8), (30, -9), (42, -6), (45, -2), (36, 5), (24, 2)])), ramp[1])))
    for spots, place, way in () if closed else (([(27, 1), (33, 2.4), (39.6, 0.6)], go, -1), ([(29, -12.6), (35, -12), (41, -9)], lift, 1)):
        for x, y in spots:
            tooth = poly(size, place([(x - 2.8, y), (x + 2.8, y), (x + 0.6, y + way * 5.4)]))
            layers.append(lined(flat(tooth, STEEL[2] if far else STEEL[3])))
    palm = poly(size, go(PALM))
    body = bulk(palm, ramp, deep=3, lit=2)
    for x in (3, 11):
        stripe = poly(size, go([(x, -18), (x + 4, -18), (x + 1, 18), (x - 3, 18)])) & palm
        for shade, worn in ((ramp[2], RUST[2]), (ramp[3], RUST[3]), (ramp[4], RUST[3]), (ramp[1], RUST[1])):
            pixel.paint(body, stripe & (body[..., :3] == pixel.rgb(shade)).all(axis=2), worn)
    for (x, y), r in (((40, 8), 4), ((20, 13), 4.4), ((-2, 4), 3)):
        blot = ball(size, go([(x, y)])[0], r * scale) & palm
        pixel.paint(body, blot, RUST[2 if not far else 1])
        pixel.paint(body, blot & ~pixel.shift(blot, -1, -1), RUST[1])
    layers.append(lined(body))
    finger = poly(size, lift(FINGER))
    top = bulk(finger, ramp, deep=3, lit=2)
    blot = ball(size, lift([(44, -11)])[0], 4 * scale) & finger
    pixel.paint(top, blot, RUST[2 if not far else 1])
    layers.append(lined(top))
    bolt = ball(size, go([PIVOT])[0], 4.6 * scale)
    layers.append(lined(bulk(bolt, IRON, deep=1, lit=1)))
    bx, by = go([PIVOT])[0]
    layers.append(stamp(size, "S", {"S": STEEL[4]}, bx - 1.6, by - 1.6, line=False))
    return layers


def arm(points: list[Point], widths: list[float], far: bool) -> list[np.ndarray]:
    """A forearm on an elbow, with a piston along it."""
    size = (W, H)
    ramp = FAR if far else IRON
    layers = [lined(bulk(tube(size, points, widths), ramp, deep=2, lit=0 if far else 1))]
    (ax, ay), (bx, by) = points[0], points[1]
    rod = tube(size, [(ax + 2, ay - 3), (bx + 3, by - 2)], [2.2, 2.2])
    layers.append(lined(flat(rod, STEEL[1 if far else 2])))
    for x, y in points[1:2]:
        layers.append(lined(bulk(ball(size, (x, y), widths[1] * 0.62), RUST, deep=1, lit=0 if far else 1)))
    return layers


def leg(hip: Point, foot: Point, far: bool) -> list[np.ndarray]:
    size = (W, H)
    side = -1 if foot[0] < hip[0] else 1
    knee = (foot[0] + side * 3, hip[1] + (foot[1] - hip[1]) * 0.3)
    ramp = FAR if far else IRON
    layers = [lined(bulk(tube(size, [hip, knee], [8, 7]) , ramp, deep=2, lit=0 if far else 1)),
              lined(bulk(poly(size, [(knee[0] - 4, knee[1]), (knee[0] + 4, knee[1]), (foot[0] + 2, foot[1] - 3), (foot[0] + 1.4, foot[1]), (foot[0] - 1.6, foot[1]), (foot[0] - 2, foot[1] - 3)]), ramp, deep=2, lit=0 if far else 1))]
    if not far:
        layers.append(lined(bulk(ball(size, knee, 4.4), RUST, deep=1, lit=1)))
        layers.append(stamp(size, "S", {"S": STEEL[3]}, knee[0] - 1, knee[1] - 1, line=False))
    return layers


def lamp(at: Point, r: float, lights: str, lids: str, left: bool) -> list[np.ndarray]:
    """An eye: a ship's lamp with iron lids, which is all the face it has."""
    size = (W, H)
    layers = [lined(bulk(ball(size, at, r + 2.4), IRON, deep=2, lit=1))]
    glass = ball(size, at, r)
    ramp = {"red": [*RAMP["red"], "#ffd9b8"], "one": [*RAMP["red"], "#ffd9b8"] if left else [*FAR, IRON[2]], "off": [*FAR, IRON[2]], "dim": [RAMP["moss"][0], RAMP["moss"][0], RAMP["moss"][1], RAMP["moss"][2], RAMP["moss"][3]],
            "green": RAMP["moss"]}[lights]
    img = flat(glass, ramp[2])
    pixel.paint(img, glass & ~ball(size, (at[0] - 1, at[1] - 1), r - 0.6), ramp[1])
    pixel.paint(img, glass & ball(size, (at[0] - 0.6, at[1] - 0.6), r * 0.62), ramp[3])
    pixel.paint(img, glass & ball(size, (at[0] - 1, at[1] - 1), r * 0.34), ramp[4])
    yy, xx = np.mgrid[0:H, 0:W]
    dx, dy = xx + 0.5 - at[0], yy + 0.5 - at[1]
    inward = dx if left else -dx  # toward the other eye
    lid = {"angry": dy < -r * 0.36 + inward * 0.5, "wide": dy < -r, "shut": np.abs(dy - r * 0.2) > 0.9, "sad": dy < -r * 0.3 - inward * 0.34, "kind": (dy < -r * 0.62) | (dy > r * 0.78)}[lids]
    cover = glass & lid
    if lights == "red":
        cover &= ~ball(size, at, 0.1)
    pixel.paint(img, cover, IRON[2])
    pixel.paint(img, cover & ~pixel.shift(cover, 0, 1), IRON[3])
    pixel.paint(img, cover & ~pixel.shift(cover, 0, -1) & pixel.shift(glass & ~lid, 0, -1), IRON[0])
    layers.append(lined(img))
    # A shiny hood over the lamp.
    layers.append(flat(ball(size, at, r + 2.4) & ~ball(size, (at[0] + 1, at[1] + 1.2), r + 2.4), IRON[3]))
    return layers


def puff(at: Point, r: float) -> np.ndarray:
    mask = ball((W, H), at, r)
    img = flat(mask, WHITE[2])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), WHITE[1])
    pixel.paint(img, mask & ball((W, H), (at[0] - 1, at[1] - 1), r * 0.6), WHITE[3])
    return img


def clamps(p: Clamps) -> np.ndarray:
    size = (W, H)
    cx, cy = CX + p.x, CY + p.y
    layers: list[np.ndarray] = []
    ground = 111
    shown = not p.tuck

    if shown and not p.fold:
        shoulder = (cx + 42, cy + 8)
        elbow = (max(p.far[0], cx + 62) + 2, (p.far[1] + shoulder[1]) / 2 + 6)
        layers += arm([shoulder, elbow, p.far], [8, 7, 7], True)
        layers += claw(p.far, p.far_turn, p.far_jaw, 0.72, far=True)

    # Funnel, bench and steering lever.
    pipe = poly(size, [(cx - 30, cy - 44), (cx - 23, cy - 45), (cx - 21, cy - 22), (cx - 28, cy - 20)])
    layers.append(lined(bulk(pipe, IRON, deep=2, lit=1)))
    layers.append(lined(bulk(poly(size, [(cx - 32, cy - 47), (cx - 21, cy - 48.4), (cx - 21, cy - 44.6), (cx - 32, cy - 43)]), RUST, deep=1, lit=1)))
    wood = {"k": WOOD[0], "v": WOOD[1], "w": WOOD[2], "x": WOOD[3], "y": WOOD[4]}
    layers.append(stamp(size, BENCH, wood, cx - 16, cy - 57))
    layers.append(lined(flat(tube(size, [(cx + 19, cy - 34), (cx + 23, cy - 52)], [2.4, 2.2]), STEEL[2])))
    layers.append(lined(bulk(ball(size, (cx + 23.4, cy - 53.6), 3.2), RAMP["red"], deep=1, lit=1)))

    # Far legs, belly, head and near legs, all under the shell.
    feet = [(-42, 0), (-22, 1), (3, 2), (24, 3)]
    if shown and not p.fold:
        for hx, fx in ((-30, -36), (-8, -10), (16, 14)):
            layers += leg((cx + hx, cy + 18), (CX + fx, ground - 4), True)
    belly = poly(size, [(cx - 38, cy + 14), (cx + 40, cy + 14), (cx + 34, min(cy + 32, ground)), (cx - 32, min(cy + 32, ground))])
    layers.append(flat(belly, FAR[0]))
    hx, hy = cx + 38, cy + 10 + p.chin
    if shown:
        head = poly(size, [(hx - 16, hy - 8), (hx + 8, hy - 8), (hx + 17, hy - 2), (hx + 19, hy + 9), (hx + 13, hy + 17), (hx - 8, hy + 19), (hx - 17, hy + 10)])
        skull = bulk(head, RUST, deep=3, lit=2)
        layers.append(lined(skull))
        gape = p.jaw
        mouth = poly(size, [(hx - 7, hy + 4 - gape * 0.3), (hx + 17.4, hy + 1 - gape * 0.3), (hx + 17, hy + 7 + gape), (hx - 5, hy + 10 + gape)])
        if p.smile:
            # Shut, with a line that goes up at the end.
            grin = tube(size, [(hx - 6, hy + 3), (hx - 2, hy + 7.4), (hx + 6, hy + 9), (hx + 13, hy + 6.4), (hx + 16.4, hy + 1.6)], [1.8] * 5) & head
            layers.append(flat(grin, RUST[0]))
            layers.append(flat(pixel.shift(grin, 0, 1) & ~grin & head, RUST[3]))
        else:
            inside = flat(mouth & head, IRON[0])
            glow = {"red": RAMP["red"][1], "one": RAMP["red"][0]}.get(p.lights)
            if glow:
                pixel.paint(inside, mouth & head & poly(size, [(hx - 2, hy + 5), (hx + 15, hy + 3), (hx + 15, hy + 5 + gape), (hx, hy + 7 + gape)]), glow)
            layers.append(inside)
            for i in range(5):
                x = hx - 5.4 + i * 4.8
                rise = -i * 0.6
                layers.append(lined(flat(poly(size, [(x, hy + 2.8 + rise - gape * 0.3), (x + 4.2, hy + 2.4 + rise - gape * 0.3), (x + 2, hy + 7.4 + rise - gape * 0.3)]) & head, STEEL[3])))
                layers.append(lined(flat(poly(size, [(x + 1.4, hy + 11 + rise + gape), (x + 5.6, hy + 10.6 + rise + gape), (x + 3.8, hy + 6.4 + rise + gape)]) & head, STEEL[2])))
    if shown and not p.fold:
        for fx, i in feet:
            layers += leg((cx + fx * 0.78, cy + 20), (CX + fx, ground - p.step[i]), False)
    elif p.fold:
        for fx, i in feet:
            x = cx + fx * 0.86
            layers.append(lined(bulk(tube(size, [(x - 5, ground - 4), (x + 3, cy + 22)], [6, 8]), IRON, deep=2, lit=1)))
            layers.append(lined(bulk(ball(size, (x + 3, cy + 21), 4.6), RUST, deep=1, lit=1)))

    layers.append(pixel.move(shell("off" if p.lights == "dim" else p.lights), p.x, p.y))

    # Weed that hangs from the rim and swings a little.
    for x, y, n in ((14, 13, 13), (20, 17, 9), (62, 24, 12), (67, 23, 8), (46, 25, 7)):
        top = (x + p.x, CY - 38 + y + 36 + p.y)
        points = [top, (top[0] + p.sway * 0.4 + 1, top[1] + n * 0.4), (top[0] - 1 + p.sway * 0.8, top[1] + n * 0.7), (top[0] + p.sway, min(top[1] + n, ground))]
        strand = bulk(tube(size, points, [3.4, 3, 2.6, 1.4]), LEAF, deep=1, lit=1, glint=False)
        layers.append(lined(strand))

    if p.tuck:
        # Its door: a dark opening under a heavy lip, two lights far inside, and two claws shut before it.
        door = tube(size, [(cx + 22, cy + 19), (cx + 40, cy + 18)], [35, 33]) & (np.arange(H)[:, None] < ground)
        lip = pixel.grow(pixel.grow(pixel.grow(door))) & ~door & (np.arange(H)[:, None] < ground)
        frame = bulk(lip | door, RUST, deep=2, lit=2)
        layers.append(lined(frame))
        layers.append(flat(door, FAR[0]))
        layers.append(flat(door & ~pixel.shift(door, 0, 5), "#1f1c33"))
        for x, r, left in ((cx + 24 + p.peek, 5, True), (cx + 38 + p.peek, 4.6, False)):
            layers += lamp((x, cy + 11 - p.rattle), r, p.lights, "angry" if p.lights == "red" else "wide", left)[1:2]
        layers += claw((cx + 62, ground - 8 - p.rattle), 0, SHUT + p.rattle * 2, 0.62, flip=True)
        layers += claw((cx - 1, ground - 8 - p.rattle), 0, SHUT + p.rattle * 2, 0.66)

    if shown:
        # Eyes on stalks, and the thing that clamped itself between them.
        sx, sy = p.stalk
        one, two = (cx + 33 + sx, cy - 27 + sy), (cx + 53 + sx, cy - 21 + sy)
        for base, eye in (((cx + 29, cy - 1), one), ((cx + 43, cy + 2), two)):
            layers.append(lined(bulk(tube(size, [base, ((base[0] + eye[0]) / 2 + 2, (base[1] + eye[1]) / 2), eye], [6, 5, 5]), IRON, deep=1, lit=1)))
            layers.append(lined(bulk(ball(size, base, 3.6), IRON, deep=1, lit=1)))
        if p.siphon == (0, 0):
            layers.append(siphon((cx + 30, cy - 9), p.lights))
        layers += lamp(one, 7.4, p.lights, p.lids, True) + lamp(two, 6.4, p.lights, p.lids, False)
        if p.fold:
            layers += claw(p.far, p.far_turn, p.far_jaw, 0.68, flip=True)
        else:
            shoulder = (cx + 22, cy + 21)
            elbow = p.elbow or ((shoulder[0] + p.near[0]) / 2 - 2, max((shoulder[1] + p.near[1]) / 2 + 4, p.near[1] + 1))
            layers += arm([shoulder, elbow, p.near], [10, 9, 9], False)
        layers += claw(p.near, p.near_turn, p.near_jaw, 0.86)
    out = pixel.stack(layers, LINE)

    if p.siphon and p.siphon != (0, 0):
        pixel.over(out, pixel.outline(siphon(p.siphon, "off", line=False), LINE))
    for i in range(3):  # steam rises in three steps
        k = (p.steam + i * 4) % 12
        if p.steam >= 0 and k < 10:
            at = (cx - 28 - k * 0.9 - (k % 3), cy - 51 - k * 2.2)
            pixel.over(out, puff(at, 2 + k * 0.26))
    effects(out, p, ground)
    return out


def siphon(at: Point, lights: str, line: bool = True) -> np.ndarray:
    hot = lights in ("red", "one")
    ink = {"k": "#2d1c27", "b": "#6b4030", "B": "#a56a28", "r": RAMP["red"][3 if hot else 0], "R": RAMP["red"][2] if hot else FAR[1]}
    return stamp((W, H), SIPHON, ink, at[0], at[1], line)


def effects(out: np.ndarray, p: Clamps, ground: int) -> None:
    amber = RAMP["amber"]
    for i, (x, y) in enumerate(p.sparks):
        pixel.put(out, round(x), round(y), amber[4])
        arms = 2 if i % 2 == 0 else 1
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            for k in range(1, arms + 1):
                pixel.put(out, round(x) + dx * k, round(y) + dy * k, amber[4 if k == 1 and arms == 2 else 3])
    for x, y, angle in p.clang:
        c, s = steady.cos(math.radians(angle)), steady.sin(math.radians(angle))
        for k in range(3, 9):
            pixel.put(out, round(x + c * k), round(y + s * k), "#ffffff" if k < 7 else STEEL[3])
    if p.burst:
        bx, by, r = p.burst
        for i in range(13):  # stones and drops thrown up in a fan
            a = math.radians(-168 + i * 13)
            d = r * (0.72 + (i * 7 % 5) * 0.11)
            x, y = round(bx + steady.cos(a) * d), round(by + steady.sin(a) * d * 0.8)
            if y < ground:
                pixel.rect(out, x, y, 2, 2, FOAM[1] if i % 3 else RAMP["rock"][3])
                pixel.put(out, x + 1, y + 1, FOAM[0] if i % 3 else RAMP["rock"][1])
        for i in range(-2, 3):
            at = (bx + i * r * 0.36, by - 1 + abs(i))
            mask = ball((W, H), at, 4.4 - abs(i) * 0.8) & (np.arange(H)[:, None] < ground)
            pixel.paint(out, mask, FOAM[0])
            pixel.paint(out, mask & pixel.shift(mask, -1, -1), FOAM[1])


def poses() -> list[list[Clamps]]:
    a = Clamps()
    idle = [a, replace(a, y=1, near=(99, 98), far=(126, 61), far_jaw=12, steam=1, sway=1), replace(a, y=2, near=(99, 98), near_jaw=2, far=(126, 63), far_jaw=4, steam=2, sway=1.6, stalk=(1, 0), jaw=1.4),
            replace(a, y=1, near=(99, 98), near_jaw=6, far=(126, 62), far_jaw=12, steam=3, sway=0.6, jaw=2)]
    attack = [replace(a, x=-3, y=3, near=(125, 55), near_turn=-82, near_jaw=22, elbow=(111, 91), far=(117, 78), far_turn=70, far_jaw=0, stalk=(-7, 0), jaw=2, step=(0, 0, 0, 2), steam=4, sway=-1.4),
              replace(a, x=1, y=-1, near=(127, 47), near_turn=-97, near_jaw=36, elbow=(115, 84), far=(118, 78), far_turn=66, far_jaw=0, jaw=6, stalk=(-10, 0), step=(2, 0, 2, 0), steam=5, sway=-2.4, lids="wide"),
              replace(a, x=3, y=3, near=(98, 92), near_turn=15, near_jaw=SHUT, far=(125, 62), far_turn=-70, jaw=5, stalk=(2, 2), steam=6, sway=2.6, burst=(127, 109, 17)),
              replace(a, x=1, y=1, near=(98, 97), near_turn=2, near_jaw=-6, jaw=2, steam=7, sway=1.4)]
    hurt = [replace(a, x=-5, y=-1, near=(97, 97), near_turn=22, near_jaw=34, far=(123, 57), far_turn=-104, far_jaw=36, lids="shut", jaw=6, stalk=(-6, 1), step=(0, 3, 0, 5), steam=8, sway=-3, sparks=((108, 62), (74, 30), (70, 88)),
                    clang=((108, 44, -30), (109, 50, 0), (106, 38, -60))),
            replace(a, x=-3, y=2, near=(97, 98), near_turn=4, near_jaw=16, far=(123, 63), far_turn=-64, lids="angry", jaw=4, stalk=(-2, 1), steam=9, sway=2, sparks=((98, 62),))]
    sitting = Clamps(y=19, lights="green", lids="kind", smile=True, near=(37, 100), near_turn=0, near_jaw=SHUT, far=(138, 102), far_turn=0, far_jaw=SHUT, siphon=(84, 101), fold=True, chin=-9, steam=0)
    defeat = [replace(a, x=-3, y=3, lights="one", lids="wide", near=(97, 98), near_turn=8, near_jaw=30, far=(123, 62), far_turn=-96, far_jaw=34, jaw=5, stalk=(-3, 2), steam=10, sparks=((106, 62), (118, 30), (60, 26), (84, 92)), sway=-2),
              replace(a, y=11, lights="off", lids="shut", near=(97, 98), near_turn=4, near_jaw=4, far=(124, 88), far_turn=-60, far_jaw=4, jaw=2, stalk=(1, 5), siphon=(118, 38), steam=-1, sparks=((102, 68), (114, 62)), sway=2),
              replace(sitting, lights="dim", lids="sad", smile=False, jaw=0, chin=-7, steam=2, stalk=(0, 2)), sitting]
    shut = Clamps(tuck=True, y=17, steam=0)
    closed = [shut, replace(shut, steam=1, sway=0.6), replace(shut, y=18, steam=2, sway=1, peek=1), replace(shut, steam=3, sway=0.6, peek=1)]
    spring = [replace(shut, y=18, x=-1, steam=4, sway=-1, rattle=2, clang=((16, 62, 200), (12, 74, 180), (94, 56, -40), (100, 66, -10))),
              replace(a, y=-3, near=(126, 48), near_turn=-80, near_jaw=34, elbow=(113, 84), far=(97, 40), far_turn=-96, far_jaw=30, jaw=7, stalk=(-9, 4), lids="wide", steam=6, sway=-3, step=(0, 1, 1, 0)),
              replace(a, x=4, y=5, near=(96, 94), near_turn=12, near_jaw=SHUT, far=(108, 84), far_turn=14, far_jaw=SHUT, jaw=6, stalk=(2, 3), steam=7, sway=3, burst=(124, 109, 21)),
              replace(shut, y=16, steam=8, sway=1, rattle=1)]
    rung = [replace(shut, x=-3, y=16, steam=9, sway=-2.4, rattle=1, sparks=((92, 60), (84, 48)), clang=((94, 58, -40), (98, 68, -10), (88, 48, -70), (98, 78, 15))), replace(shut, x=-1, y=18, steam=10, sway=1.6)]
    opened = [replace(shut, x=-2, lights="one", steam=11, sway=-1.6, rattle=2, sparks=((88, 98), (70, 46), (30, 58), (106, 82))), defeat[1], defeat[2], defeat[3]]
    return [idle, attack, hurt, defeat, closed, spring, rung, opened]


# On the map ----------------------------------------------------------------------------------------
# 48x48, facing left. Too small for the machine above, so it is drawn again with less on it.

SMALL_BENCH = """
xxxxxxxxxxxx
wwwwwwwwwwwv
kkkkkkkkkkkk
.v........v.
yyyyyyyyyyyx
wwwwwwwwwwwv
.v........v.
"""
SMALL_CLAW = """
.....33333.....
...332222233...
..3222222222...
.32222t122S22..
.322t...12222..
.........12222r
..........122r2
..........122r2
.........1222r2
.322t...12222r.
.32222t12222r2.
..122222222r1..
...11111111....
"""
SMALL_FIST = """
....333333....
..33222222233.
.32222222S22r2
322222222222r2
22211111222r22
12222222222r21
.1222222222r1.
...11111111...
"""


def small(freed: bool, i: int) -> np.ndarray:
    f = Rig(48, 48)
    size = (48, 48)
    dy = (0, 1, 1, 0)[i] + (9 if freed else 0)
    sway = (0, 0, 1, 1)[i]
    cx, cy = 28, 25 + dy
    glow = RAMP["moss"] if freed else [*RAMP["red"], "#ffd9b8"]
    layers = []
    if not freed:
        for hx, fx in ((-8, -7), (2, 1), (12, 12)):
            layers.append(f.limb([(cx + hx, cy + 9), (28 + fx, 34), (28 + fx, 45)], [3, 3, 2], "iron_far", lit=0, dark=0))
    layers.append(f.limb([(cx + 11, cy - 11), (cx + 12, cy - 17)], [3.4, 3.4], "iron"))
    layers.append(f.limb([(cx + 10.6, cy - 18), (cx + 14, cy - 18)], [2.6, 2.6], "rust"))
    layers.append(f.grid(SMALL_BENCH, {"k": WOOD[0], "v": WOOD[1], "w": WOOD[2], "x": WOOD[3], "y": WOOD[4]}, cx - 5, cy - 21))
    layers.append(f.limb([(cx - 8, cy - 12), (cx - 9.4, cy - 18)], [1.2, 1.2], "steel"))
    layers.append(f.limb([(cx - 9.6, cy - 19.4)], [3.4], "red"))
    layers.append(flat(poly(size, [(cx - 14, cy + 5), (cx + 14, cy + 5), (cx + 11, 46), (cx - 11, 46)]) & (np.arange(48)[:, None] < (47 if freed else cy + 13)), FAR[0]))
    mask, light, lat, lon = dome(size, cx, cy, 17, 14.6, TILT)
    faded = [*PAINT[:3], palette.mix(PAINT[2], PAINT[3], 0.7), PAINT[3]]
    img = plates(mask, light, lat, lon, (0.5, 1.02), (0.86, 1.1, 1.7), {(1, 0): faded, (0, 1): BRASS, (2, 0): faded})
    plank = poly(size, [(cx + 3, cy - 3), (cx + 10, cy - 2), (cx + 9.6, cy + 2.6), (cx + 2.6, cy + 2)])
    board = pixel.new(48, 48)
    pixel.paint(board, plank, WOOD[2])
    pixel.paint(board, plank & ~pixel.shift(plank, 0, 1), WOOD[4])
    pixel.over(img, pixel.outline(board, LINE))
    pixel.grid(img, cx - 2, cy - 8, ".cc.cc.\nc..c..c\n.c...c.\n..c.c..\n...c...", {"c": CREAM[3]})
    rim = np.zeros_like(mask)
    for k in range(1, 5):
        rim |= pixel.shift(mask, 0, k)
    rim &= ~mask
    pixel.paint(img, rim, IRON[2])
    pixel.paint(img, rim & pixel.shift(mask, 0, 1), IRON[0])
    pixel.paint(img, rim & pixel.shift(mask, 0, 2) & ~pixel.shift(mask, 0, 1), IRON[3])
    pixel.paint(img, rim & ~pixel.shift(rim, 0, -1), IRON[1])
    for x in (cx - 4, cx + 4, cx + 12):
        y = int(np.nonzero(rim[:, x])[0].max()) - 1
        pixel.rect(img, x, y - 1, 2, 2, glow[2])
        pixel.put(img, x, y - 1, glow[4])
    for x, y in ((cx + 13, cy + 1), (cx + 14, cy + 4), (cx + 11, cy + 4), (cx - 2, cy + 7)):
        pixel.put(img, x, y, WHITE[3])
        pixel.put(img, x + 1, y, WHITE[1])
        pixel.put(img, x, y + 1, WHITE[1])
        pixel.put(img, x + 1, y + 1, WHITE[0])
    layers.append(f.layer(img))
    if not freed:
        for hx, fx, lift in ((-6, -6, 0), (4, 5, 0), (12, 16, 0)):
            layers.append(f.limb([(cx + hx, cy + 10), (28 + fx + 1, 38), (28 + fx, 46.4)], [3.6, 3.8, 2.2], "iron"))
            layers.append(f.limb([(28 + fx + 1, 38)], [4], "rust"))
    else:
        layers += [f.limb([(cx + 8, cy + 11), (cx + 16, 45)], [4, 3.6], "iron"), f.limb([(cx + 14, cy + 10.6)], [4], "rust")]
    layers += [f.limb([(x + (sway if y > 40 or k else 0), y) for k, (x, y) in enumerate(((cx + a, cy + 7), (cx + a - 1, cy + 10), (cx + a, cy + 7 + n)))], [2, 1.8, 1.2], "leaf") for a, n in ((14, 7), (8, 5))]
    # Head, jaw and eyes.
    hx, hy = cx - 15, cy + 8 - (2 if freed else 0)
    layers.append(f.cloth([(hx - 5, hy - 2), (hx + 5, hy - 4), (hx + 8, hy + 3), (hx + 3, hy + 6), (hx - 5, hy + 5)], "rust"))
    if freed:
        layers.append(f.grid("k....k\n.kkkk.", {"k": RUST[0]}, hx - 4, hy + 1, line=False))
    else:
        layers.append(f.grid("tktktkt\nkkrrrkk\nktktktk", {"k": IRON[0], "t": STEEL[3], "r": RAMP["red"][1]}, hx - 5, hy, line=False))
    for (ex, ey), (bx, by), left in (((cx - 13, cy - 11), (cx - 11, cy + 1), False), ((cx - 21, cy - 8), (cx - 16, cy + 3), True)):
        layers.append(f.limb([(bx, by), (ex, ey)], [2.6, 2.2], "iron", lit=0))
        ex, ey = ex + 0.5, ey + 0.5
        ring = ball(size, (ex, ey), 4.6)
        lens = ball(size, (ex, ey), 3.3)
        eye = bulk(ring, IRON, deep=1, lit=1)
        pixel.paint(eye, lens, glow[2])
        pixel.paint(eye, lens & ball(size, (ex - 0.6, ey - 0.6), 1.9), glow[3])
        pixel.put(eye, math.floor(ex - 1), math.floor(ey - 1), glow[4])
        yy, xx = np.mgrid[0:48, 0:48]
        slope = (xx + 0.5 - ex) * (0.5 if left else -0.5)
        lid = lens & ((yy + 0.5 - ey < -2 if i != 2 else yy + 0.5 - ey < 1) if freed else (yy + 0.5 - ey < -1.2 + slope))
        pixel.paint(eye, lid, IRON[2])
        layers.append(f.layer(eye))
    if not freed:
        layers.append(f.grid("kkkkkk\nkRkRkk\n.k.k.k", {"k": "#4a2a24", "R": RAMP["red"][3]}, cx - 17, cy - 3))
    ocher = {"t": STEEL[3], "1": OCHRE[1], "2": OCHRE[2], "3": OCHRE[3], "r": RUST[2], "S": STEEL[3]}
    if freed:
        layers.append(f.grid("\n".join(r[::-1] for r in SMALL_FIST.strip("\n").split("\n")).replace("3", "2"), ocher, 1, 39))
        layers.append(f.grid(SMALL_FIST, ocher, 14, 39))
    else:
        layers.insert(0, f.grid(SMALL_CLAW.replace("2", "1").replace("3", "2"), ocher, 1, 13 + dy))
        layers.append(f.limb([(cx - 9, cy + 11), (cx - 9, cy + 15)], [4, 4], "iron"))
        layers.append(f.grid(SMALL_CLAW, ocher, 2, 33 + (dy if i != 2 else 0)))
    return pixel.stack(layers, LINE)


def main() -> None:
    pixel.save(pixel.sheet([[small(freed, i) for i in range(4)] for freed in (False, True)], 4), "enemies/field_boss_old_clamps.png")
    (pixel.ASSETS / "enemies/field_boss_old_clamps.json").write_text(json.dumps({"frame": [48, 48], "states": ["idle", "freed"]}) + "\n")
    drawn: dict[str, np.ndarray] = {}
    rows = []
    for row in poses():
        for p in row:
            drawn.setdefault(repr(p), clamps(p))
        rows.append([drawn[repr(p)] for p in row])
    pixel.save(pixel.sheet(rows, 4), "enemies/boss_old_clamps.png")
    (pixel.ASSETS / "enemies/boss_old_clamps.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
