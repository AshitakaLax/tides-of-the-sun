"""Levi's iron and Jen's light: hammer, anchor and gauntlet, orrery, clock faces and star diagrams.

Everything here can be drawn on a picture of any size. Angles are in degrees, 0 to the right and 90 downward.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from effects import FX, light, swell
from palette import RAMPS
from rig import Point, Rig

FX["cell"] = RAMPS["crystal"]  # the light in the hammer and in the gauntlet
FX["chart"] = RAMPS["star_chart"]  # Jen's thin lines
FX["hour"] = RAMPS["hour_glow"]  # time that runs slowly
FX["emerald"] = RAMPS["emerald_bloom"]
FX["lagoon"] = RAMPS["lagoon"]
FX["iron"] = RAMPS["cast_iron"]


def rig_of(img: np.ndarray) -> Rig:
    return Rig(img.shape[1], img.shape[0])


def cells(img: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """The middle of every pixel, as columns and rows."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    return xx + 0.5, yy + 0.5


def at(x: float, y: float, r: float, angle: float, squash: float = 1.0) -> Point:
    a = math.radians(angle)
    return x + steady.cos(a) * r, y + steady.sin(a) * r * squash


def turned(x: float, y: float, turn: float) -> Point:
    a = math.radians(turn)
    return x * steady.cos(a) - y * steady.sin(a), x * steady.sin(a) + y * steady.cos(a)


# Lines of light ------------------------------------------------------------------------------------


def oval(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, wide: float = 1.4, tilt: float = 0, arc: tuple[float, float] | None = None, gaps: int = 0, keep: float = 1.0) -> np.ndarray:
    """An ellipse line, tilted by `tilt`. `arc` keeps only the part between two angles; `gaps` breaks it into dashes."""
    x, y = cells(img)
    x, y = x - cx, y - cy
    if tilt:
        c, s = steady.cos(math.radians(tilt)), steady.sin(math.radians(tilt))
        x, y = x * c + y * s, -x * s + y * c
    rx, ry = max(rx, 0.6), max(ry, 0.6)
    far = steady.hypot(x / rx, y / ry)
    # How far the edge is, measured along the way from the middle.
    span = steady.hypot(x, y) / np.maximum(far, 1e-6)
    out = np.abs(far - 1) * span <= wide / 2
    if arc or gaps:
        a = (steady.arctan2(y / ry, x / rx) * 180 / np.pi) % 360
        if arc:
            out &= (a - arc[0]) % 360 <= (arc[1] - arc[0])
        if gaps:
            out &= (a / 360 * gaps) % 1 < keep
    return out


def wire(img: np.ndarray, mask: np.ndarray, kind: str = "chart", shade: int = 3, rim: bool = True, thin: bool = False) -> None:
    """A thin line of light with a dark edge, so that it shows on white walks as well as at night. With `thin` the
    edge is only on the lower side, for many lines at once."""
    if rim:
        pixel.paint(img, (pixel.shift(mask, 0, 1) if thin else pixel.grow(mask)) & ~mask, FX[kind][1])
    pixel.paint(img, mask, FX[kind][shade])


def diagram(img: np.ndarray, x: float, y: float, r: float, turn: float = 0, kind: str = "chart", squash: float = 1.0, points: int = 8, step: int = 3, share: float = 1.0, thin: bool = False) -> None:
    """One of her star diagrams: a star in one line between the points of a circle. `share` is how much of it is drawn."""
    rig = rig_of(img)
    spots = [at(x, y, r, turn + 360 * k / points, squash) for k in range(points)]
    mask = np.zeros(img.shape[:2], bool)
    for k in range(round(points * share)):
        mask |= rig.stroke(spots[k * step % points], spots[(k + 1) * step % points])
    wire(img, mask, kind, 3 if thin else 2, thin=thin)
    dots = np.zeros(img.shape[:2], bool)
    cx, cy = cells(img)
    for px, py in spots:
        dots |= steady.hypot(cx - px, cy - py) <= (1.5 if r > 9 else 0.9)
    wire(img, dots, kind, 4, rim=r > 9)


def dial(img: np.ndarray, x: float, y: float, rx: float, ry: float, kind: str, ticks: int = 12, turn: float = 0, wide: float = 1.6, long: float = 0.18, shade: int = 3) -> None:
    """The face of a clock: its rim, and a mark for every hour, longer at the quarters."""
    rig = rig_of(img)
    mask = oval(img, x, y, rx, ry, wide)
    for k in range(ticks):
        inner = 1 - long * (1.7 if k % 3 == 0 else 1)
        a = math.radians(turn + 360 * k / ticks)
        c, s = steady.cos(a), steady.sin(a)
        mask |= rig.stroke((x + c * rx * inner, y + s * ry * inner), (x + c * rx * 0.97, y + s * ry * 0.97))
    wire(img, mask, kind, shade)


def clock_hand(img: np.ndarray, x: float, y: float, rx: float, ry: float, angle: float, wide: float, kind: str, tail: float = 0.18) -> None:
    """A hand with a pointed tip and a short tail on the other side."""
    a = math.radians(angle)
    c, s = steady.cos(a), steady.sin(a)
    path = [(x - c * rx * tail, y - s * ry * tail), (x + c * rx * 0.55, y + s * ry * 0.55), (x + c * rx, y + s * ry)]
    light(img, rig_of(img).limb_mask(path, [wide * 0.7, wide, 0.8]), kind, heart=2 if wide > 2.4 else 1)


def sweep(img: np.ndarray, x: float, y: float, rx: float, ry: float, start: float, stop: float, kind: str, inner: float = 0.2, shade: int = 2) -> None:
    """Where a hand has just been: a fan of broken pixels that gets denser toward `stop`."""
    if abs(stop - start) < 2:
        return
    px, py = cells(img)
    dx, dy = (px - x) / rx, (py - y) / ry
    far = steady.hypot(dx, dy)
    a = steady.arctan2(dy, dx) * 180 / np.pi
    along = ((a - start) % 360) / (stop - start)
    fan = (far <= 0.94) & (far >= inner) & (along <= 1)
    ix, iy = px.astype(int), py.astype(int)
    pixel.paint(img, fan & (along > 0.66) & ((ix + iy) % 2 == 0), FX[kind][shade])
    pixel.paint(img, fan & (along > 0.3) & (along <= 0.66) & ((ix + iy * 2) % 4 == 0), FX[kind][shade])
    pixel.paint(img, fan & (along <= 0.3) & (ix % 3 == 0) & (iy % 3 == (ix // 3) % 3), FX[kind][shade])


# The orrery on her staff ----------------------------------------------------------------------------


def crystal(img: np.ndarray, x: float, y: float, r: float, lit: int = 0) -> None:
    """A pale cyan stone with two points. `lit` 1 and 2 let it shine."""
    w, h = img.shape[1], img.shape[0]
    whole = pixel.poly(w, h, [(x, y - r * 1.45), (x + r * 0.8, y - r * 0.5), (x + r * 0.62, y + r * 0.72), (x, y + r * 1.45), (x - r * 0.62, y + r * 0.72), (x - r * 0.8, y - r * 0.5)])
    ramp = FX["cell"]
    if lit > 1:
        light(img, pixel.grow(pixel.grow(whole)), "cell", heart=0)
    pixel.paint(img, pixel.grow(whole) & ~whole, ramp[0] if lit < 2 else ramp[2])
    pixel.paint(img, whole, ramp[2] if not lit else ramp[3])
    px, _ = cells(img)
    pixel.paint(img, whole & (px > x + r * 0.2), ramp[1] if not lit else ramp[2])
    pixel.paint(img, whole & (px < x - r * 0.15), ramp[3] if not lit else ramp[4])


def orrery(img: np.ndarray, x: float, y: float, r: float, turn: float, lit: int = 0, staff: float = 0) -> None:
    """Three rings of brass around the stone. `turn` moves them against each other; `staff` is how much of it hangs below."""
    layers = []
    brass = RAMPS["crown_brass"]
    rig = rig_of(img)
    if staff:
        layers.append(rig.limb([(x, y + r), (x, y + r + staff)], [2.6, 2.6], "leather"))
        layers.append(rig.limb([(x, y + r - 0.4), (x, y + r + 3)], [4.4, 2.8], "crown_brass"))
    rings = [(r, r * abs(steady.cos(math.radians(turn))) * 0.9 + r * 0.1, 90), (r * 0.82, r * 0.24 + r * 0.4 * abs(steady.sin(math.radians(turn * 1.3 + 30))), 30 + turn), (r * 1.22, r * 0.3, -14 + turn * 0.4)]
    for rx, ry, tilt in rings:
        mask = oval(img, x, y, rx, ry, 1.8 if r > 8 else 1.2, tilt)
        layer = pixel.new(img.shape[1], img.shape[0])
        pixel.paint(layer, mask, brass[2])
        pixel.paint(layer, mask & ~pixel.shift(mask, 1, 1), brass[3])
        if lit > 1:
            pixel.paint(layer, mask, brass[4])
        layers.append(rig.layer(layer))
    whole = pixel.stack(layers, palette.LINE_OF)
    pixel.over(img, whole)
    crystal(img, x, y, r * 0.42, lit)


# Iron -----------------------------------------------------------------------------------------------


def anchor_mask(img: np.ndarray, x: float, y: float, high: float, turn: float = 0, wide: float = 1.0) -> np.ndarray:
    """An anchor as one shape, with the lowest point of its arms at (x, y)."""
    w, h = img.shape[1], img.shape[0]
    rig = rig_of(img)

    def spot(px: float, py: float) -> Point:
        dx, dy = turned(px * high, py * high, turn)
        return x + dx, y + dy

    t = high * 0.085 * wide
    cx, cy = spot(0, -0.93)
    mask = oval(img, cx, cy, high * 0.075, high * 0.075, max(t * 0.75, 1.4))
    mask |= rig.limb_mask([spot(0, -0.87), spot(0, -0.04)], [t, t * 1.35])
    mask |= rig.limb_mask([spot(-0.27, -0.76), spot(0, -0.78), spot(0.27, -0.76)], [t * 0.7, t * 1.15, t * 0.7])
    for s in (-1, 1):
        mask |= rig.limb_mask([spot(s * 0.27, -0.76), spot(s * 0.27, -0.76)], [t * 1.3, t * 1.3])
        path = [spot(0, -0.05), spot(s * 0.16, -0.075), spot(s * 0.29, -0.16), spot(s * 0.375, -0.30)]
        mask |= rig.limb_mask(path, [t * 1.6, t * 1.4, t * 1.2, t * 0.8])
        mask |= pixel.poly(w, h, [spot(s * 0.41, -0.43), spot(s * 0.45, -0.25), spot(s * 0.335, -0.18), spot(s * 0.225, -0.285), spot(s * 0.32, -0.32)])
    mask |= pixel.poly(w, h, [spot(-0.10, -0.06), spot(0, 0.05), spot(0.10, -0.06)])
    return mask


def hammer(long: float, turn: float, glow: int = 0) -> np.ndarray:
    """Levi's hammer: a double head shaped like the flukes of an anchor, bound with rope, and a round cell in the
    middle. `long` is the length of the head; with `turn` 0 it strikes downward and its handle points to the right.
    The middle of the head is in the middle of the picture."""
    side = math.ceil(long * 2.7)
    side += side % 2
    img = pixel.new(side, side)
    rig = Rig(side, side)
    k, c = long / 100, side / 2

    def p(u: float, v: float) -> Point:
        dx, dy = turned(u * k, v * k, turn)
        return c + dx, c + dy

    def many(*spots: Point) -> list[Point]:
        return [p(*s) for s in spots]

    big = long > 60
    iron, brass, cell = RAMPS["hammer_iron"], RAMPS["crown_brass"], RAMPS["crystal"]
    edge = 2 if big else 1
    layers = [rig.limb(many((14, 0), (112, 0)), [9 * k, 9 * k], "leather", dark=edge)]
    for u in range(40, 92, 9):  # the grip is wound
        layers[0][rig.stroke(p(u, -4), p(u + 4, 4)) & (layers[0][..., 3] == 255)] = (*pixel.rgb(RAMPS["leather"][1]), 255)
    ring = pixel.new(side, side)
    rx, ry = p(119, 0)
    pixel.paint(ring, oval(ring, rx, ry, 8 * k, 8 * k, max(4 * k, 1.5)), iron[3])
    layers.append(rig.layer(ring))
    for u in (106, 34):
        layers.append(rig.limb(many((u - 3, 0), (u + 3, 0)), [13 * k, 13 * k], "crown_brass", dark=edge))
    tube = rig.limb_mask(many((20, 0), (30, 0)), [10 * k, 10 * k])
    glass = pixel.new(side, side)
    pixel.paint(glass, tube, cell[2])
    pixel.paint(glass, tube & rig.limb_mask(many((20, -2), (30, -2)), [4 * k, 4 * k]), cell[4])
    layers.append(rig.layer(glass))
    for s in (-1, 1):
        block = rig.cloth(many((-15, 12 * s), (15, 12 * s), (18, 40 * s), (-18, 40 * s)), "hammer_iron", dark=edge, lit=edge)
        fluke = rig.cloth(many((-17, 36 * s), (-30, 34 * s), (-44, 20 * s), (-40, 38 * s), (-27, 49 * s), (-13, 53 * s), (13, 53 * s), (27, 49 * s), (40, 38 * s), (44, 20 * s), (30, 34 * s), (17, 36 * s)),
                          "hammer_iron", dark=edge, lit=edge)
        pixel.paint(fluke, pixel.poly(side, side, many((-13, 53 * s), (13, 53 * s), (17, 44 * s), (-17, 44 * s))) & (fluke[..., 3] == 255), iron[3])
        layers += [block, fluke]
        for a, b in (((-17, 18), (17, 25)), ((-17, 27), (17, 34))) if big else (((-16, 20), (16, 30)),):
            layers.append(rig.limb(many((a[0], a[1] * s), (b[0], b[1] * s)), [5.4 * k, 5.4 * k], "canvas"))
    cube = rig.cloth(many((-21, -17), (21, -17), (21, 17), (-21, 17)), "hammer_iron", dark=edge, lit=edge)
    layers.append(cube)
    star = pixel.new(side, side)
    points = [p(*at(0, 0, 17 if i % 2 == 0 else 11, i * 22.5)) for i in range(16)]
    pixel.paint(star, pixel.poly(side, side, points), brass[2])
    pixel.paint(star, pixel.poly(side, side, points) & ~pixel.shift(pixel.poly(side, side, points), 1, 1), brass[3])
    layers.append(rig.layer(star))
    x, y = cells(img)
    heart = pixel.new(side, side)
    for r, shade in ((9, cell[1]), (7.4, cell[2]), (5, cell[3]), (2.6, cell[4])):
        r = r * k * (1 + 0.16 * glow)
        pixel.paint(heart, steady.hypot(x - c, y - c) <= max(r, 0.8), shade)
    layers.append(rig.layer(heart))
    if big:
        rivets = [p(u, v) for u, v in ((-17, -13), (17, -13), (-17, 13), (17, 13), (-14, 41), (14, 41), (-14, -41), (14, -41))]
        layers.append(rig.dots([(px, py, iron[4]) for px, py in rivets]))
    return pixel.stack(layers, palette.LINE_OF)


def lay_middle(img: np.ndarray, part: np.ndarray, x: float, y: float) -> None:
    """Puts a small picture on a larger one, its middle on (x, y)."""
    pixel.over(img, part, round(x) - part.shape[1] // 2, round(y) - part.shape[0] // 2)


def fist(img: np.ndarray, x: float, y: float, lit: int = 3) -> None:
    """His left gauntlet, coming from the right with its knuckles at (x, y): bronze plates, and three lights in a row."""
    rig = rig_of(img)
    brass, cell = RAMPS["crown_brass"], RAMPS["crystal"]

    def p(u: float, v: float) -> Point:
        return x + u, y + v

    layers = [rig.cloth([p(27, -9.4), p(52, -12), p(52, 12), p(27, 9)], "crown_brass", folds=[(p(41, -11), p(41, 11))], dark=2),
              rig.limb([p(26, -7.6), p(26, 7.6)], [5.4, 5.4], "leather"),
              rig.cloth([p(11, -11), p(17, -12), p(25, -9.4), p(25, 9.4), p(15, 11.4), p(9, 10)], "crown_brass", dark=2)]
    for v, near, far in ((7.6, 3.4, 13), (2.6, 1.4, 13), (-2.6, 1.0, 13), (-7.6, 2.8, 14)):  # fingers, the lowest first
        layers.append(rig.limb([p(far, v), p(near + 2.6, v)], [5.6, 5.8], "crown_brass"))
    layers.append(rig.limb([p(20, 9.6), p(12, 11.4), p(7.6, 9.4)], [5, 4.6, 4], "crown_brass"))
    for v in (-7.6, -2.6, 2.6):
        layers.append(rig.dots([(x + 8, y + v - 1.4, brass[4]), (x + 9, y + v - 1.4, brass[4])]))
    px, py = cells(img)
    for k, (u, v, r) in enumerate(((19, -1.4, 3.4), (34, -1, 3.8), (47, -0.6, 3.8))):
        lamp = pixel.new(img.shape[1], img.shape[0])
        far = steady.hypot(px - x - u, py - y - v)
        on = k < lit
        pixel.paint(lamp, far <= r, cell[1])
        pixel.paint(lamp, far <= r - 0.9, cell[3] if on else cell[1])
        if on:
            pixel.paint(lamp, far <= r - 2, cell[4])
        layers.append(rig.layer(lamp))
    pixel.over(img, pixel.stack(layers, palette.LINE_OF))


# Shapes for pictures of any size ---------------------------------------------------------------------


def spindle(img: np.ndarray, a: Point, b: Point, wide: float, peak: float = 0.7) -> np.ndarray:
    """Like `effects.streak`, on a picture of any size."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = float(steady.hypot(dx, dy)) or 1
    left, right = [], []
    for i in range(21):
        t = i / 20
        w = wide * swell(t, peak) / 2
        x, y = a[0] + dx * t, a[1] + dy * t
        left.append((x - dy / n * w, y + dx / n * w))
        right.append((x + dy / n * w, y - dx / n * w))
    return pixel.poly(img.shape[1], img.shape[0], left + right[::-1])


def star_shape(img: np.ndarray, x: float, y: float, out: float, inner: float, points: int, turn: float = 0, squash: float = 1.0, uneven: float = 0.0) -> np.ndarray:
    """Like `effects.burst`, on a picture of any size."""
    spots = []
    for i in range(points * 2):
        r = inner if i % 2 else out * (1 - uneven * (i // 2 % 2))
        spots.append(at(x, y, r, turn + 180 * i / points, squash))
    return pixel.poly(img.shape[1], img.shape[0], spots)
