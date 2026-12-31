"""A great ray in space: a thin body with two soft wings, two horns and a long tail.

A wing is bent like a sail: `root` is the angle at which it leaves the body and `curl` how much further it has
turned at its tip, both upward. The whole is turned, looked at from a little above and laid down as pixels,
so that the Gloam Ray keeps one body in every pose. x runs forward, y to its left, z up.

`render` returns what was seen in every pixel. The colors are given by whoever draws the picture.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

import steady
from rig import Point

FINE = 3  # a pixel is looked at in 3 by 3 places

# Where the front and the back edge of a wing lie, from the middle (0) to the tip (1).
SPAN = (0, 0.13, 0.2, 0.34, 0.52, 0.7, 0.86, 0.95, 1)
FRONT = (17, 17, 15.6, 12, 6, -2.4, -12, -19, -25)
BACK = (-27, -23.6, -20, -15.6, -13.4, -14, -18, -22, -26)
THICK = (8, 7, 5, 3.2, 2, 1.3, 0.8, 0.5, 0.2)
SPANS = 64.0  # from the middle to a tip


@dataclass(frozen=True)
class Body:
    at: Point = (80, 50)  # where its middle is in the picture
    yaw: float = -30  # 0 swims to the right, -90 toward us
    pitch: float = 0  # nose up
    roll: float = 0  # its left wing up
    lift: float = 32  # how far from above we look
    left: tuple[float, float] = (10, 20)  # root and curl of the far wing
    right: tuple[float, float] = (10, 20)
    twist: float = 0  # how far the front of the tips is turned up
    sweep: tuple[float, float] = (0, 0)  # how far the tips of its left and right wing reach forward
    wave: tuple[float, float] = (0, 0)  # ripples along the wings: their height and where they are
    horns: tuple[float, float] = (0, 0)  # how far they point down, how far they lie together
    tail: tuple[float, float] = (0, 0)  # bent to its left, bent up
    long: float = 46
    size: float = 1
    floor: float | None = None  # nothing of it lies lower than this


@dataclass
class Seen:
    """What there is in every pixel, or on every point of an edge."""
    mask: np.ndarray
    light: np.ndarray  # -1 to 1
    span: np.ndarray  # -1 (tip of the right wing) to 1
    chord: np.ndarray  # 0 at the front edge, 1 at the back
    part: np.ndarray  # 1 back, 2 belly, 3 horn, 4 tail
    edge: np.ndarray  # the lit rim of the wings
    depth: np.ndarray
    place: object = None  # x, y, z of the body to a point of the picture and how far away it is


def _turn(b: Body):
    """The two rows of the picture and the way into it, for a point of the body."""
    cy, sy = steady.cos(math.radians(b.yaw)), steady.sin(math.radians(b.yaw))
    cp, sp = steady.cos(math.radians(b.pitch)), steady.sin(math.radians(b.pitch))
    cr, sr = steady.cos(math.radians(b.roll)), steady.sin(math.radians(b.roll))
    ce, se = steady.cos(math.radians(b.lift)), steady.sin(math.radians(b.lift))

    def place(x, y, z):
        y, z = y * cr - z * sr, y * sr + z * cr
        x, z = x * cp - z * sp, x * sp + z * cp
        x, y = x * cy - y * sy, x * sy + y * cy
        if b.floor is not None:
            z = np.maximum(z, b.floor)
        return b.at[0] + x * b.size, b.at[1] - (z * ce + y * se) * b.size, y * ce - z * se

    return place


def _wing(b: Body, span: np.ndarray, x: np.ndarray, up: np.ndarray):
    """A point of the wings: `span` along it, `x` forward, `up` out of the skin."""
    n = 240
    far = np.abs(span)
    out = []
    for root, curl in (b.right, b.left):
        t = (np.arange(n) + 0.5) / n
        free = np.clip((t - 0.1) / 0.9, 0, 1)
        angle = np.radians(np.round(root * np.clip(t / 0.2, 0, 1) + curl * free * free * (1.5 - 0.5 * free), 9))
        y = np.concatenate([[0], np.cumsum(steady.cos(angle))]) * SPANS / n
        z = np.concatenate([[0], np.cumsum(steady.sin(angle))]) * SPANS / n
        out.append((y, z, np.concatenate([[angle[0]], angle])))
    grid = np.arange(n + 1) / n
    side = span >= 0
    pick = lambda k: np.where(side, np.interp(far, grid, out[1][k]), np.interp(far, grid, out[0][k]))
    y, z, a = pick(0), pick(1), pick(2)
    z = z + b.twist * far * far * (x + 14) / 30
    if b.wave[0]:
        z = z + b.wave[0] * far * steady.sin(far * 7 - np.radians(b.wave[1]) + x * 0.09)
    x = x + np.where(side, b.sweep[0], b.sweep[1]) * far * far
    sign = np.where(side, 1.0, -1.0)
    return x, sign * (y - steady.sin(a) * up), z + steady.cos(a) * up


def render(b: Body, size: tuple[int, int], tail: float = 1.5) -> Seen:
    w, h = size
    place = _turn(b)
    points = []  # x, y, away, light, span, chord, part

    def surface(x, y, z, span, chord, part, flip: float) -> None:
        px, py, away = place(x, y, z)
        ax, ay, aw = (np.gradient(v, axis=0) for v in (px, py, away))
        bx, by, bw = (np.gradient(v, axis=1) for v in (px, py, away))
        nx, ny, nw = ay * bw - aw * by, aw * bx - ax * bw, ax * by - ay * bx
        n = np.sqrt(nx * nx + ny * ny + nw * nw) + 1e-9
        toward = np.where(nw < 0, 1, -1)  # the side that we see
        light = (nx * -0.5 + ny * -0.68 + nw * -0.53) * toward / n
        points.append([np.round(v, 5).ravel() for v in (px, py, away, light, span, chord, np.full(px.shape, float(part)))])

    s = np.linspace(-1, 1, int(560 * max(b.size, 0.4)) | 1)
    c = np.linspace(0, 1, int(210 * max(b.size, 0.4)))
    span, chord = np.meshgrid(s, c)
    far = np.abs(span)
    front, back, thick = (np.interp(far, SPAN, v) for v in (FRONT, BACK, THICK))
    x = front + (back - front) * chord
    bulge = np.sqrt(np.maximum(1 - (2 * np.sqrt(chord) - 1) ** 2, 0)) * thick
    for part, up in ((1, bulge), (2, -bulge * 0.7)):
        surface(*_wing(b, span, x, up), span, chord, part, 1)
    # Horns: two soft lobes in front of the mouth.
    t, a = np.meshgrid(np.linspace(0, 1, 60), np.linspace(0, 2 * math.pi, 40))
    down, close = b.horns
    for side in (1, -1):
        bend = t * t
        wide = 3.1 * (1 - 0.55 * t * t) * np.sqrt(np.maximum(1 - (t * 1.02 - 0.02) ** 8, 0))
        x = 13 + 16 * t - 2 * bend
        y = side * (8.6 + 1.4 * steady.sin(t * 3.1) - close * bend) + steady.cos(a) * wide * 0.5
        z = 1 - down * bend + steady.sin(a) * wide
        surface(x, y, z, np.full(t.shape, side * 0.1), t, 3, 1)
    # The tail grows thinner to a hair.
    t, a = np.meshgrid(np.linspace(0, 1, 160), np.linspace(0, 2 * math.pi, 16))
    r = tail * (1 - t) + 0.55
    x = -24 - b.long * t
    y = b.tail[0] * t * t + steady.cos(a) * r / b.size ** 0.5
    z = b.tail[1] * t * t + steady.sin(a) * r / b.size ** 0.5
    surface(x, y, z, np.zeros(t.shape), t, 4, 1)

    px, py, away, light, span, chord, part = (np.concatenate(v) for v in zip(*points))
    ix, iy = np.floor(px * FINE).astype(int), np.floor(py * FINE).astype(int)
    inside = (ix >= 0) & (iy >= 0) & (ix < w * FINE) & (iy < h * FINE)
    order = np.nonzero(inside)[0]
    order = order[np.argsort(-away[order], kind="stable")]  # what is near comes last and stays
    big = np.full((h * FINE, w * FINE), -1)
    big[iy[order], ix[order]] = order
    depth = np.where(big >= 0, away[big], 1e9)
    # The rim: points along the edges, where nothing lies before them.
    rim = np.zeros((h * FINE, w * FINE), bool)
    es = np.linspace(-1, 1, 1600)
    for table, k in ((FRONT, 0.0), (BACK, 1.0)):
        ex, ey, ew = place(*_wing(b, es, np.interp(np.abs(es), SPAN, table), np.zeros(es.shape)))
        jx, jy = np.floor(np.round(ex * FINE, 5)).astype(int), np.floor(np.round(ey * FINE, 5)).astype(int)
        ok = (jx >= 0) & (jy >= 0) & (jx < w * FINE) & (jy < h * FINE)
        ok[ok] = np.round(ew[ok] - depth[jy[ok], jx[ok]], 5) < 2.2
        rim[jy[ok], jx[ok]] = True
    blocks = lambda a: a.reshape(h, FINE, w, FINE)
    mask = blocks(big >= 0).sum(axis=(1, 3)) * 2 >= FINE * FINE
    # Each pixel takes what most of its middle shows.
    middle = big[FINE // 2::FINE, FINE // 2::FINE]
    any_ = blocks(big).max(axis=(1, 3))
    index = np.where(middle >= 0, middle, any_)
    mask &= index >= 0
    take = lambda v, empty: np.where(mask, v[index], empty)
    return Seen(mask, take(light, 0), take(span, 0), take(chord, 0), take(part, 0).astype(int), blocks(rim).sum(axis=(1, 3)) >= 1, take(away, 1e9), place)


def on_skin(b: Body, seen: Seen, span, chord, belly: bool = False) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Where points of the wings are in the picture, and whether nothing lies before them."""
    span, chord = np.atleast_1d(np.asarray(span, float)), np.atleast_1d(np.asarray(chord, float))
    far = np.abs(span)
    front, back, thick = (np.interp(far, SPAN, v) for v in (FRONT, BACK, THICK))
    bulge = np.sqrt(np.maximum(1 - (2 * np.sqrt(np.clip(chord, 0, 1)) - 1) ** 2, 0)) * thick * (-0.7 if belly else 1)
    x, y, away = _turn(b)(*_wing(b, span, front + (back - front) * chord, bulge))
    x, y = np.round(x, 5), np.round(y, 5)
    h, w = seen.mask.shape
    jx, jy = np.clip(np.floor(x), 0, w - 1).astype(int), np.clip(np.floor(y), 0, h - 1).astype(int)
    shown = (x >= 0) & (y >= 0) & (x < w) & (y < h) & (np.round(away - seen.depth[jy, jx], 5) < 2.6) & seen.mask[jy, jx]
    return x, y, shown
