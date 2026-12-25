"""Shapes for effects: 64x64 frames played once over a target.

A light shape is a mask painted in bands of one ramp: a dark rim so that it shows on pale sand, then
base, light and glint toward its heart. Nothing is transparent; a shape fades by getting thinner,
by breaking into dashes and by ending in a few motes. Angles are in degrees, 0 to the right and
90 downward. The target's middle is at (32, 32) and its feet are near y = 56.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from palette import RAMPS
from rig import Point, Rig

S = 64
C = 32.0
FEET = 55

# line, shade, base, light, glint for every element. `hit` is for plain physical blows.
FX: dict[str, list[str]] = {
    "hit": [RAMPS["cream"][0], RAMPS["coral_gold"][1], RAMPS["brass"][3], RAMPS["cream"][3], "#ffffff"],
    "dust": [RAMPS["rock"][0], RAMPS["rock"][1], RAMPS["rock"][2], RAMPS["rock"][3], RAMPS["rock"][4]],
    "wind": RAMPS["cyan"],
    "water": RAMPS["tide"],
    "nature": RAMPS["moss"],
    "leaf": RAMPS["leaf"],
    "light": RAMPS["amber"],
    "static": [RAMPS["static"][0], RAMPS["static"][1], RAMPS["static"][2], RAMPS["static"][3], "#dfe1e2"],
    "edge": RAMPS["static_edge"] + ["#f6b7ae"],
    "dream": RAMPS["dream"],
    "rose": RAMPS["coral_pink"] + ["#fff0dc"],
    "ribbon": RAMPS["ribbon_pink"],
    "lilac": RAMPS["ribbon_lilac"],
    "hook": [RAMPS["blue"][0], RAMPS["blue"][1], RAMPS["slate"][3], RAMPS["steel"][3], "#ffffff"],
    "gold": RAMPS["brass"],
}

RIG = Rig(S, S)


def frame() -> np.ndarray:
    return pixel.new(S, S)


def shrink(mask: np.ndarray) -> np.ndarray:
    return ~pixel.grow(~mask)


def light(img: np.ndarray, mask: np.ndarray, kind: str, rim: bool = True, heart: int = 2) -> None:
    """Paints a glowing shape. `heart` is how many bands lie inside its base color."""
    ramp = FX[kind]
    if rim:
        pixel.paint(img, pixel.grow(mask) & ~mask, ramp[1])
    pixel.paint(img, mask, ramp[2])
    for shade in ramp[3:3 + heart]:
        mask = shrink(mask)
        pixel.paint(img, mask, shade)


def flat(img: np.ndarray, mask: np.ndarray, color: str) -> None:
    pixel.paint(img, mask, color)


def lay(img: np.ndarray, layers: list[np.ndarray]) -> None:
    """Solid things, such as a bird or a claw, with their own outline."""
    pixel.over(img, pixel.stack(layers, palette.LINE_OF))


# Masks ---------------------------------------------------------------------------------------------


def swell(t: float, peak: float) -> float:
    """0 at both ends, 1 at `peak`, with round shoulders."""
    side = t / peak if t < peak else (1 - t) / (1 - peak)
    return steady.sin(max(0.0, min(1.0, side)) * math.pi / 2)


def turned(x: float, y: float, turn: float) -> Point:
    a = math.radians(turn)
    return x * steady.cos(a) - y * steady.sin(a), x * steady.sin(a) + y * steady.cos(a)


def arc(cx: float, cy: float, rx: float, ry: float, start: float, stop: float, wide: float, peak: float = 0.6, turn: float = 0) -> np.ndarray:
    """A crescent: the trail of a blow, or one turn of a ribbon."""
    outer, inner = [], []
    for i in range(41):
        t = i / 40
        a = math.radians(start + (stop - start) * t)
        w = wide * swell(t, peak) / 2
        for side, sign in ((outer, 1), (inner, -1)):
            x, y = turned(steady.cos(a) * (rx + sign * w), steady.sin(a) * (ry + sign * w), turn)
            side.append((cx + x, cy + y))
    return pixel.poly(S, S, outer + inner[::-1])


def streak(a: Point, b: Point, wide: float, peak: float = 0.7) -> np.ndarray:
    """A straight spindle from a to b, thickest at `peak`."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    left, right = [], []
    for i in range(21):
        t = i / 20
        w = wide * swell(t, peak) / 2
        x, y = a[0] + dx * t, a[1] + dy * t
        left.append((x - dy / n * w, y + dx / n * w))
        right.append((x + dy / n * w, y - dx / n * w))
    return pixel.poly(S, S, left + right[::-1])


def ring(cx: float, cy: float, rx: float, ry: float, wide: float, gaps: int = 0, keep: float = 1.0, phase: float = 0) -> np.ndarray:
    """An ellipse line. With `gaps` it falls into that many dashes, each as long as `keep` of its share."""
    yy, xx = np.mgrid[0:S, 0:S]
    x, y = xx + 0.5 - cx, yy + 0.5 - cy
    if rx <= 0 or ry <= 0:
        return np.zeros((S, S), bool)
    out = (x / rx) ** 2 + (y / ry) ** 2 <= 1
    if rx > wide and ry > wide * ry / rx:
        out &= (x / (rx - wide)) ** 2 + (y / max(ry - max(wide * (0.6 if ry < rx * 0.7 else 1), 1), 0.1)) ** 2 > 1
    if gaps:
        out &= ((steady.arctan2(y / ry, x / rx) / (2 * np.pi) * gaps + phase) % 1) < keep
    return out


def disc(cx: float, cy: float, r: float, ry: float | None = None) -> np.ndarray:
    yy, xx = np.mgrid[0:S, 0:S]
    return ((xx + 0.5 - cx) / max(r, 0.1)) ** 2 + ((yy + 0.5 - cy) / max(ry if ry is not None else r, 0.1)) ** 2 <= 1


def burst(cx: float, cy: float, out: float, inner: float, points: int, turn: float = 0, squash: float = 1, uneven: float = 0.0) -> np.ndarray:
    """The jagged star of a blow. `uneven` makes every other ray shorter."""
    shape = []
    for i in range(points * 2):
        a = math.radians(turn) + math.pi * i / points
        r = inner if i % 2 else out * (1 - uneven * (i // 2 % 2))
        shape.append((cx + steady.cos(a) * r, cy + steady.sin(a) * r * squash))
    return pixel.poly(S, S, shape)


def petals(cx: float, cy: float, r: float, depth: float, count: int, turn: float = 0, squash: float = 1) -> np.ndarray:
    """A round flower with `count` soft petals; `depth` is how deep the notches between them go."""
    yy, xx = np.mgrid[0:S, 0:S]
    x, y = xx + 0.5 - cx, (yy + 0.5 - cy) / squash
    a = steady.arctan2(y, x) - math.radians(turn)
    return steady.hypot(x, y) <= r * (1 - depth + depth * np.abs(steady.cos(a * count / 2)))


def ribbon(points: list[Point], widths: list[float]) -> np.ndarray:
    return RIG.limb_mask(points, widths)


def spokes(cx: float, cy: float, near: float, far: float, count: int, turn: float = 0, wide: float = 2.4, squash: float = 1, peak: float = 0.35, every: float = 0) -> np.ndarray:
    """Rays that leave the middle. `every` makes every other ray shorter by that share."""
    mask = np.zeros((S, S), bool)
    for i in range(count):
        a = math.radians(turn + 360 * i / count)
        f = far - (far - near) * every * (i % 2)
        mask |= streak((cx + steady.cos(a) * near, cy + steady.sin(a) * near * squash), (cx + steady.cos(a) * f, cy + steady.sin(a) * f * squash), wide, peak)
    return mask


# Small things --------------------------------------------------------------------------------------


def mote(img: np.ndarray, x: float, y: float, size: int, kind: str) -> None:
    """A point of light: 0 one pixel, 1 a plus, 2 and 3 a glint with longer arms."""
    ramp, px, py = FX[kind], round(x), round(y)
    if size == 0:
        pixel.put(img, px, py, ramp[3])
        return
    for d in range(size, 0, -1):
        shade = ramp[2] if d == size and size > 1 else ramp[3]
        for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)):
            pixel.put(img, px + dx, py + dy, shade)
    if size == 3:
        for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            pixel.put(img, px + dx, py + dy, ramp[2])
    pixel.put(img, px, py, ramp[4])


DROPS = ("w", "l\nb", ".l.\nlgb\n.b.", "..l..\n..l..\n.lgb.\n.gbb.\n..s..", "...l...\n..lls..\n..lgs..\n.lggbs.\n.lgbbs.\n.lbbbs.\n..sss..")


def drop(img: np.ndarray, x: float, y: float, size: int, kind: str = "water") -> None:
    """A drop of water, from one pixel to seven rows."""
    ramp = FX[kind]
    pixel.grid(img, round(x) - size // 2, round(y) - size // 2, DROPS[size], dict(zip("sblgw", (ramp[1], ramp[2], ramp[3], ramp[4], ramp[3]))))


LEAVES = ("..ll\n.lbs\nlbs.\ns...", "ll..\nlbbs\n.sss", ".l..\nlbs.\n.bbs\n..s.")


def leaf(img: np.ndarray, x: float, y: float, look: int, kind: str = "leaf") -> None:
    ramp = FX[kind]
    pixel.grid(img, round(x) - 2, round(y) - 1, LEAVES[look % 3], dict(zip("slb", (ramp[1], ramp[3], ramp[2]))))


STONES = (".l.\nlbs\n.s.", ".ll.\nlbbs\nlbss\n.ss.", "l\ns")


def stone(img: np.ndarray, x: float, y: float, look: int) -> None:
    """A jumping pebble with its own dark edge."""
    small = pixel.new(8, 8)
    pixel.grid(small, 2, 2, STONES[look % 3], dict(zip("slb", (RAMPS["rock"][1], RAMPS["rock"][3], RAMPS["rock"][2]))))
    pixel.over(img, pixel.outline(small, palette.LINE_OF) if look % 3 != 2 else small, round(x) - 3, round(y) - 3)


def puff(img: np.ndarray, x: float, y: float, r: float, lumps: tuple[Point, ...] = ((-0.8, 0.25), (0.75, 0.3), (0, -0.3))) -> None:
    """A little cloud of dust, lit from the top left, flat below."""
    mask = np.zeros((S, S), bool)
    for dx, dy in lumps:
        mask |= disc(x + dx * r, y + dy * r, r * 0.72)
    mask &= np.arange(S)[:, None] < y + r * 0.8
    ramp = FX["dust"]
    rim = pixel.grow(mask) & ~mask
    pixel.paint(img, rim, ramp[1])
    pixel.paint(img, mask, ramp[3])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, -1) & ~pixel.shift(mask, -2, -2) | mask & ~pixel.shift(mask, 0, -1), ramp[2])
    if r > 2.5:
        pixel.paint(img, mask & ~pixel.shift(mask, 1, 1) & pixel.shift(mask, 0, -1) & pixel.shift(mask, -1, 0), ramp[4])


def crumbs(img: np.ndarray, spots: list[Point], kind: str = "dust") -> None:
    """What is left at the very end."""
    for i, (x, y) in enumerate(spots):
        pixel.put(img, round(x), round(y), FX[kind][2 + i % 2])
        if i % 2 == 0:
            pixel.put(img, round(x) + 1, round(y), FX[kind][1])


def around(count: int, r: float, turn: float = 0, squash: float = 1, cx: float = C, cy: float = C) -> list[Point]:
    """Points spread over an ellipse."""
    return [(cx + steady.cos(math.radians(turn + 360 * i / count)) * r, cy + steady.sin(math.radians(turn + 360 * i / count)) * r * squash) for i in range(count)]
