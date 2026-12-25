"""Leaves, trunks, cables, carved stone, mist and light for the wide pictures of Mistwood Isle.

Everything paints on a 640x240 picture. A ramp runs from the line to the brightest light, five shades,
and `veil` moves it toward the color of the air for what stands farther away.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_backgrounds import GROUND_Y, XX, YY, noise
from make_backgrounds_cay import depth
from rig import Rig
from scenery import H, W

RAMP, mix = palette.RAMPS, palette.mix
JUNGLE, FERN, MOSSY, WET, STONE, MIST, AMBER, CYAN, ORCHID, EARTH, BARK, WATER, WOVEN = (
    RAMP[n] for n in ("jungle", "fern", "mossy", "wet_stone", "temple_stone", "mist", "amber_glow", "cable_cyan", "orchid",
                      "jungle_earth", "jungle_bark", "jungle_water", "woven"))
PAPER = Rig(W, H)


def veil(ramp: list[str], part: float, air: str = MIST[2]) -> list[str]:
    return [mix(c, air, part) for c in ramp]


def wash(img: np.ndarray, area: np.ndarray, color: str, part: float) -> None:
    """Every color inside the area moves toward `color`. The edge of the area stays hard."""
    if not area.any():
        return
    here = img[area]
    colors, index = np.unique(here[:, :3], axis=0, return_inverse=True)
    moved = np.array([pixel.rgb(mix("#%02x%02x%02x" % tuple(int(v) for v in c), color, part)) for c in colors], np.uint8)
    here[:, :3] = moved[index.reshape(-1)]
    img[area] = here


# Leaves --------------------------------------------------------------------------------------------

LEAVES = [[[int(c) if c.isdigit() else -1 for c in row] for row in leaf.split("/")] for leaf in
          (".10/110/10.", "11./.10/..0", "110/.00", ".11/110/0..", "1./10/10/.0", "011/00.", ".1./110/.0.")]


def foliage(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, ramp: list[str], count: int, size: tuple[float, float], flat: float = 0.85) -> None:
    """Heaps of small leaves, from the back to the front. The top left of every heap has the light."""
    rows, cols = np.nonzero(area)
    if not len(rows):
        return
    for i in sorted(rng.integers(0, len(rows), count), key=lambda k: rows[k]):
        x, y, r = int(cols[i]), int(rows[i]), rng.uniform(*size)
        body = (((XX + 0.5 - x) / r) ** 2 + ((YY + 0.5 - y) / (r * flat)) ** 2) < 0.8
        pixel.paint(img, body, ramp[0])
        n = int(r * r * 0.55) + 4
        a, d = rng.uniform(0, 2 * math.pi, n), np.sqrt(rng.random(n)) * r
        dx, dy = steady.cos(a) * d, steady.sin(a) * d * flat
        light = -(dx * 0.55 + dy) / r + rng.uniform(-0.28, 0.28, n)
        for k in np.argsort(light, kind="stable"):
            level = 1 if light[k] < -0.2 else 2 if light[k] < 0.45 else 3
            leaf = LEAVES[int(rng.integers(0, len(LEAVES)))]
            top = ramp[min(level + int(light[k] > 0.95), len(ramp) - 1)]
            for ly, line in enumerate(leaf):
                for lx, tone in enumerate(line):
                    if tone >= 0:
                        pixel.put(img, int(x + dx[k]) + lx - 1, int(y + dy[k]) + ly - 1, top if tone else ramp[level - 1])


def curve(x: float, y: float, angle: float, length: float, droop: float, n: int) -> list[tuple[float, float]]:
    """A stalk that starts at an angle (degrees, 0 is right, -90 is up) and bends down under its weight."""
    a = math.radians(angle)
    return [(x + steady.cos(a) * length * t, y + steady.sin(a) * length * t + droop * t * t) for t in (i / n for i in range(n + 1))]


def fern(img: np.ndarray, x: float, y: float, angle: float, length: float, droop: float, wide: float, ramp: list[str], line: bool = True) -> None:
    """One frond: a stalk with leaflets on both sides, longest near its first third."""
    layer = pixel.new(W, H)
    points = curve(x, y, angle, length, droop, max(int(length / 1.6), 6))
    n = len(points) - 1
    for i in range(n, 0, -1):
        (px, py), (qx, qy) = points[i - 1], points[i]
        if i % 2:
            continue
        t = i / n
        reach = wide * min(1.0, t * 5 + 0.25) * steady.power(1 - t, 0.7) + 1
        way = steady.arctan2(qy - py, qx - px)
        for side in (-1, 1):
            a = way + side * math.radians(62 - 22 * t)
            up = steady.sin(a) < 0.1
            for k in range(1, int(reach) + 1):
                kx, ky = qx + steady.cos(a) * k, qy + steady.sin(a) * k + 0.03 * k * k
                tip = k >= reach - 1.4
                pixel.put(layer, round(kx), round(ky), ramp[4 if tip and wide > 6 else 3] if up else ramp[1 if tip else 2])
                if wide > 7 and k < reach * 0.7:
                    pixel.put(layer, round(kx + steady.cos(way)), round(ky + steady.sin(way)), ramp[2] if up else ramp[1])
    for p, q in zip(points, points[1:]):
        pixel.paint(layer, PAPER.stroke(p, q), ramp[1] if wide <= 7 else ramp[4])
    if line:
        layer = pixel.outline(layer, {}, ramp[0])
    pixel.over(img, layer)


def fern_bush(img: np.ndarray, x: float, y: float, size: float, ramp: list[str], rng: np.random.Generator, fronds: int = 7, line: bool = True) -> None:
    """Fronds in a fan from one foot, the outer ones first."""
    dull = [ramp[0], ramp[0], ramp[1], ramp[2], ramp[3]]
    for i in sorted(range(fronds), key=lambda k: -abs(k - (fronds - 1) / 2)):
        t = i / max(fronds - 1, 1) * 2 - 1
        angle = -90 + t * 72 + rng.uniform(-5, 5)
        length = size * rng.uniform(0.82, 1.05) * (1 - 0.1 * abs(t))
        fern(img, x + t * size * 0.08, y, angle, length, size * (0.14 + 0.3 * abs(t)), max(size * 0.2, 2.6), ramp if i % 3 else dull, line)


def blade(img: np.ndarray, x: float, y: float, angle: float, length: float, droop: float, thick: float, ramp: list[str]) -> None:
    """A broad smooth leaf with a light rib, as bananas and gingers have them."""
    points = curve(x, y, angle, length, droop, 9)
    mask = PAPER.limb_mask(points, [thick * w for w in (0.16, 0.5, 0.82, 1, 1, 0.94, 0.8, 0.6, 0.36, 0.1)])
    pixel.paint(img, pixel.grow(mask), ramp[0])
    pixel.paint(img, mask, ramp[2])
    rib = np.zeros_like(mask)
    for p, q in zip(points, points[1:]):
        rib |= PAPER.stroke(p, q)
    low = np.zeros_like(mask)
    for k in range(1, int(thick) + 1):
        low |= pixel.shift(rib, 0, k)
    pixel.paint(img, mask & low, ramp[1])
    pixel.paint(img, mask & ~low & ((XX - YY + int(x)) % 5 == 0), ramp[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1) & ~low, ramp[3])
    pixel.paint(img, mask & rib, ramp[4] if thick > 6 else ramp[3])


def orchid(img: np.ndarray, x: int, y: int, flowers: int = 3, way: int = 1) -> None:
    """A spray of orchids: an arching stalk with blossoms."""
    stalk = curve(x, y, -90 + way * 24, 7 + flowers * 4, 5 + flowers, 10)
    for p, q in zip(stalk, stalk[1:]):
        pixel.paint(img, PAPER.stroke(p, q), JUNGLE[3])
    for i in range(flowers):
        px, py = stalk[10 - i * 3]
        pixel.grid(img, round(px) - 2, round(py) - 2, "b.b..\nbcbc.\n.aeb.\nbcab.\n.b...", {"a": ORCHID[1], "b": ORCHID[3], "c": ORCHID[4], "e": AMBER[2]})


# Wood ----------------------------------------------------------------------------------------------

def trunk(img: np.ndarray, x: float, top: float, foot: float, thick: float, ramp: list[str], moss: list[str] | None, rng: np.random.Generator,
          flare: float = 1.0, lean: float = 0.0) -> np.ndarray:
    """A forest giant with roots like walls. Returns its shape."""
    t = np.clip((foot - YY) / max(foot - top, 1), 0, 1)
    mid = x + lean * t + 1.4 * steady.sin(YY / 17.0 + x)
    spread = thick * flare * steady.exp(-t * (foot - top) / (thick * 0.8))
    u = (XX + 0.5 - mid) / (thick / 2 + spread)
    folds = 1 + 0.12 * steady.sin(u * 7 + x) * np.clip(spread / thick * 2.5, 0, 1)
    mask = (np.abs(u) < folds) & (YY >= top) & (YY < foot + 2 * steady.sin(XX * 0.7 + x))
    pixel.paint(img, pixel.grow(mask) & (YY < foot + 2), ramp[0])
    pixel.paint(img, mask, ramp[2])
    grain = noise(rng, u * 3.4 + x, YY / 26.0)
    pixel.paint(img, mask & (u > 0.28 + 0.2 * grain), ramp[1])
    pixel.paint(img, mask & (u > 0.78 + 0.1 * grain), mix(ramp[0], ramp[1], 0.5))
    pixel.paint(img, mask & (u < -0.52 + 0.24 * grain), ramp[3])
    ribs = mask & (np.abs(steady.sin(u * 5.2 + grain * 1.7 + x)) < 0.16) & (noise(rng, u * 2 + 9, YY / 9.0) > -0.35)
    pixel.paint(img, ribs, ramp[1])
    pixel.paint(img, ribs & (u > 0.2), ramp[0])
    if moss:
        coat = mask & (noise(rng, XX / 7.0 + 30, YY / 15.0) - u * 0.7 - t * 0.45 > 0.42)
        pixel.paint(img, coat, moss[1])
        tuft = noise(rng, XX / 1.7 + 11, YY / 1.5)
        pixel.paint(img, coat & (tuft > 0.05), moss[2])
        pixel.paint(img, coat & (~pixel.shift(coat, 1, 1) | (tuft > 0.5)), moss[3])
    return mask


# Cables and vines ------------------------------------------------------------------------------------

def hang(a: tuple[float, float], b: tuple[float, float], sag: float, n: int = 40) -> list[tuple[float, float]]:
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) for t in (i / n for i in range(n + 1))]


def rope(img: np.ndarray, points: list[tuple[float, float]], tones: tuple[str, ...]) -> np.ndarray:
    """A line as thick as it has tones, the first one on top."""
    line = np.zeros((H, W), bool)
    for p, q in zip(points, points[1:]):
        line |= PAPER.stroke(p, q)
    for i, tone in reversed(list(enumerate(tones))):
        pixel.paint(img, pixel.shift(line, 0, i), tone)
    return line


def cable(img: np.ndarray, a: tuple[float, float], b: tuple[float, float], sag: float, part: float = 0.0, lights: int = 26,
          leaves: list[str] | None = None, air: str = MIST[2]) -> None:
    """An old cable that hangs like a vine: brown, with a cyan bead of light now and then."""
    bark, glow = veil(BARK, part, air), veil(CYAN, part * 0.5, air)
    points = hang(a, b, sag, max(int(math.hypot(b[0] - a[0], b[1] - a[1]) / 3), 8))
    rope(img, points, (bark[3], bark[1], bark[0]) if part < 0.35 else (bark[2], bark[1]))
    far = 0.0
    for i, (p, q) in enumerate(zip(points, points[1:])):
        far += math.hypot(q[0] - p[0], q[1] - p[1])
        x, y = round(q[0]), round(q[1])
        if leaves and i % 3 == 1:
            pixel.grid(img, x - 1, y + 2, ("bc.\nab.\n.a.", ".cb\n.ba\n.a.")[i % 2], {"a": leaves[1], "b": leaves[2], "c": leaves[3]})
        if far > lights:
            far = 0.0
            if part < 0.35:
                pixel.grid(img, x - 2, y - 1, ".ddd.\ndcwcd\ndcccd\n.ddd.", {"d": glow[0], "c": glow[2], "w": glow[4]})
            else:
                pixel.grid(img, x - 1, y, "cw\ncc", {"c": glow[2], "w": glow[3]})


def vine(img: np.ndarray, x: int, y: int, long: int, ramp: list[str], rng: np.random.Generator) -> None:
    """A vine that hangs straight down, with leaves left and right."""
    sway = rng.uniform(0, 6)
    for i in range(long):
        px = x + round(1.5 * steady.sin(i / 9.0 + sway))
        pixel.put(img, px, y + i, ramp[1])
        if i % 4 == 1 and i < long - 2:
            side = 1 if i % 8 < 4 else -1
            for dx, dy, tone in ((1, 0, 3), (2, 0, 2), (1, 1, 2), (2, 1, 1)):
                pixel.put(img, px + side * dx, y + i + dy, ramp[tone])


# Air -----------------------------------------------------------------------------------------------

def bank(img: np.ndarray, x: float, y: float, wide: float, thick: int, tones: tuple[str, str], seed: int) -> None:
    """A long flat bank of mist: rounded steps on top, level below."""
    d = (XX + 0.5 - x) / (wide / 2)
    lump = 0.55 + 0.45 * steady.sin(XX / 13.0 + seed) * steady.sin(XX / 31.0 + seed * 2.3)
    crown = np.round(y - thick * np.sqrt(np.clip(1 - d * d, 0, 1)) * (0.55 + 0.45 * lump))
    body = (np.abs(d) < 1) & (YY >= crown) & (YY < y + 1)
    pixel.paint(img, body, tones[0])
    pixel.paint(img, body & (YY < crown + max(thick // 3, 1)), tones[1])
    pixel.paint(img, (np.abs(d) < 0.8) & (YY == int(y) + 1) & ((XX + seed) % 9 < 6), tones[0])
    pixel.paint(img, (np.abs(d) < 0.6) & (YY == int(y) + 3) & ((XX + seed * 5) % 23 < 14), tones[0])


def shaft(top_x: float, wide: float, slope: float, spread: float = 0.0, y0: int = 0, y1: int = H) -> np.ndarray:
    """A beam of light that comes from the top left: its shape."""
    left = top_x + (YY - y0) * slope
    return (XX >= np.round(left)) & (XX < np.round(left + wide + (YY - y0) * spread)) & (YY >= y0) & (YY < y1)


def fall(img: np.ndarray, x: float, top: int, foot: int, wide: float, tones: list[str], rng: np.random.Generator, spread: float = 0.0) -> None:
    """Falling water: streaks from dark to white."""
    t = np.clip((YY - top) / max(foot - top, 1), 0, 1)
    half = wide / 2 * (1 + spread * t)
    u = (XX + 0.5 - x) / half
    body = (np.abs(u) < 1) & (YY >= top) & (YY < foot)
    streak = noise(rng, u * 4.5 + 20, YY / 24.0) + 0.5 * noise(rng, u * 9 + 40, YY / 11.0)
    pixel.paint(img, body, tones[2])
    pixel.paint(img, body & (streak > 0.12), tones[3])
    pixel.paint(img, body & (streak > 0.5), tones[4])
    pixel.paint(img, body & (streak < -0.42), tones[1])
    pixel.paint(img, body & (np.abs(u) > 1 - 1.4 / half) & (streak < 0.35), tones[1])


# Stone ---------------------------------------------------------------------------------------------

def courses(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, ramp: list[str], size: tuple[int, int], x0: int = 0, y0: int = 0,
            moss: list[str] | None = None, wear: float = 0.12) -> None:
    """A wall of dressed blocks in running bond, each with one tone, a lit top and left edge and worn corners."""
    w, h = size
    row = (YY - y0) // h + 40
    col = (XX - x0 + (row % 2) * (w // 2)) // w + 60
    pick = rng.random((int(row.max()) + 2, int(col.max()) + 2))[row, col]
    inx, iny = (XX - x0 + (row % 2) * (w // 2)) % w, (YY - y0) % h
    pixel.paint(img, area, ramp[2])
    pixel.paint(img, area & (pick < 0.22), mix(ramp[1], ramp[2], 0.55))
    pixel.paint(img, area & (pick > 0.84), mix(ramp[2], ramp[3], 0.45))
    pixel.paint(img, area & (iny == 0), ramp[3])
    pixel.paint(img, area & (inx == 0), mix(ramp[2], ramp[3], 0.7))
    pixel.paint(img, area & (iny == h - 2) & (h > 6), mix(ramp[1], ramp[2], 0.6))
    pixel.paint(img, area & ((iny == h - 1) | (inx == w - 1)), ramp[1])
    pixel.paint(img, area & (iny == h - 1) & (inx == w - 1), ramp[0])
    chip = noise(rng, XX / 3.4, YY / 2.8)
    pixel.paint(img, area & (chip > 1 - wear * 2.4) & (iny > 0) & (iny < h - 1), ramp[1])
    pixel.paint(img, area & (chip > 1 - wear) & (iny > 0), ramp[0])
    if moss:
        grown = area & (noise(rng, XX / 11.0 + 7, YY / 9.0) + 0.35 * (iny < 2) > 0.5)
        pixel.paint(img, grown, moss[1])
        pixel.paint(img, grown & (noise(rng, XX / 1.8 + 5, YY / 1.5) > 0.0), moss[2])
        pixel.paint(img, grown & (iny == 0), moss[3])


def slab(img: np.ndarray, x: int, y: int, w: int, h: int, ramp: list[str], lip: int = 2) -> None:
    """One squared stone with an outline, seen from the front, with a little of its top."""
    pixel.rect(img, x - 1, y - 1, w + 2, h + 2, ramp[0])
    pixel.rect(img, x, y, w, h, ramp[2])
    pixel.rect(img, x, y, w, lip, ramp[4] if len(ramp) > 4 else ramp[3])
    pixel.rect(img, x, y + lip, 1, h - lip, ramp[3])
    pixel.rect(img, x + w - 2, y + lip, 2, h - lip, ramp[1])
    pixel.rect(img, x, y + h - 1, w, 1, ramp[1])


# New signs of the Tidewrights: an open hand, a wave, a sun, a wheel, a leaf. Drawn for this game.
SIGNS = {
    "hand": "..x.x.x..\n..x.x.x..\nx.x.x.x..\nx.xxxxx.x\nx.xxxxx.x\n.xxxxxxxx\n..xxxxxx.\n..xx.xx..\n...xxx...",
    "wave": ".........\n..xxx....\n.x...x..x\nx..x..xx.\nx.x......\n.x...xx..\n..xxx..xx\n.........\nxxxxxxxxx",
    "sun": "....x....\n.x.....x.\n...xxx...\n..x...x..\nx.x.x.x.x\n..x...x..\n...xxx...\n.x.....x.\n....x....",
    "wheel": "..xxxxx..\n.x..x..x.\nx...x...x\nx..xxx..x\nxxxx.xxxx\nx..xxx..x\nx...x...x\n.x..x..x.\n..xxxxx..",
    "leaf": "......xx.\n...xxx.x.\n..x..x.x.\n.x..x..x.\n.x.x..x..\n.xx..x...\n.xxxx....\nx........\nx........",
}


def sign(img: np.ndarray, x: int, y: int, name: str, dark: str, light: str) -> None:
    """A sign cut into stone: the cut lies in the dark, its lower right edge has the light."""
    rows = SIGNS[name].split("\n")
    for color, d in ((light, 1), (dark, 0)):
        for dy, row in enumerate(rows):
            for dx, c in enumerate(row):
                if c == "x":
                    pixel.put(img, x + dx + d, y + dy + d, color)


def inlay(img: np.ndarray, points: list[tuple[int, int]], ramp: list[str] = CYAN, stone: str = "#3a3a40") -> None:
    """A thread of cyan light set into stone, along points."""
    line = np.zeros((H, W), bool)
    for p, q in zip(points, points[1:]):
        line |= PAPER.stroke(p, q)
    pixel.paint(img, pixel.grow(line), mix(ramp[0], stone, 0.5))
    pixel.paint(img, line, ramp[2])
    for p in points:
        pixel.put(img, round(p[0]), round(p[1]), ramp[4])


def carved_post(img: np.ndarray, x: int, foot: int, w: int, h: int, name: str, ramp: list[str], rng: np.random.Generator, lit: bool = True) -> None:
    """A squared stone with a cap, a sign of the Tidewrights and threads of cyan light, moss on its shoulders."""
    slab(img, x - w // 2, foot - h, w, h, ramp, 1)
    slab(img, x - w // 2 - 3, foot - h - 6, w + 6, 7, ramp)
    slab(img, x - w // 2 - 2, foot - 6, w + 4, 6, ramp, 1)
    mid = foot - h // 2 - 2
    pixel.rect(img, x - 7, mid - 7, 14, 14, ramp[1])
    pixel.rect(img, x - 7, mid + 6, 14, 1, ramp[3])
    pixel.rect(img, x + 6, mid - 7, 1, 14, ramp[3])
    pixel.rect(img, x - 6, mid - 6, 12, 12, mix(ramp[2], ramp[1], 0.35))
    sign(img, x - 5, mid - 5, name, CYAN[2] if lit else ramp[0], CYAN[0] if lit else mix(ramp[2], ramp[3], 0.6))
    for side in (-1, 1):
        edge = x + side * (w // 2 - 3)
        inlay(img, [(edge, foot - h + 5), (edge, mid - 4), (edge - side * 2, mid - 2)], CYAN if lit else ramp, ramp[0])
        inlay(img, [(edge, foot - 9), (edge, mid + 5)], CYAN if lit else ramp, ramp[0])
    top = (YY >= foot - h - 7) & (YY < foot - h + 2) & (np.abs(XX - x) < w // 2 + 4)
    mossy(img, top & (noise(rng, XX / 4.0 + x, YY / 3.0) + (foot - h - 4 - YY) * 0.12 > -0.1), rng)
    for k in range(3):
        px = x - w // 2 + 2 + k * (w // 2 - 1)
        for i in range(3 + (px * 7) % 6):
            pixel.put(img, px + i // 3 % 2, foot - h + 1 + i, MOSSY[2 - (i > 3)])


def mossy(img: np.ndarray, coat: np.ndarray, rng: np.random.Generator, ramp: list[str] = MOSSY) -> None:
    """Moss over an area: two tones of tufts and a light upper edge."""
    pixel.paint(img, coat, ramp[1])
    pixel.paint(img, coat & (noise(rng, XX / 1.7, YY / 1.5) > 0), ramp[2])
    pixel.paint(img, coat & ~pixel.shift(coat, 0, 1), ramp[3])


def paving(img: np.ndarray, area: np.ndarray, rng: np.random.Generator, tones: list[str], light: np.ndarray, top: int = GROUND_Y,
           wide: float = 0.52, moss: float = 0.0) -> None:
    """Great flat stones in perspective. `tones` are joint, shade, base, light and lip, close to one another so that
    people stand out; `light` moves each stone one tone up or down; `moss` is how much of it has grown over."""
    near, u, v = depth(top)
    row = np.floor(v * 1.25).astype(int)
    shove, long = rng.uniform(0, 1, 40)[row % 40], 0.8 + 0.5 * rng.random(40)[row % 40]
    col = np.floor(u * wide * long + 200 + shove).astype(int)
    pick = rng.uniform(-0.5, 0.5, (40, 401))[row % 40, col % 401]
    middle = np.clip((col + 0.5 - 200 - shove) / (wide * long) * (18 + 74 * near) + 320, 0, W - 1).astype(int)
    value = light[YY, middle] + pick * 0.75
    for tone, least in zip(tones[1:4], (-9, -0.12, 0.5)):
        pixel.paint(img, area & (value >= least), tone)
    worn = noise(rng, u * 2.2 + 9, v * 4.4 + 4)
    pixel.paint(img, area & (worn > 0.5) & (value < 0.5), mix(tones[2], tones[3], 0.45))
    pixel.paint(img, area & (worn < -0.56), mix(tones[1], tones[2], 0.4))
    side, across = col != np.roll(col, 1, axis=1), row != np.roll(row, 1, axis=0)
    joint = area & (side | across) & (XX > 0)
    pixel.paint(img, area & (np.roll(across, 1, axis=0) | np.roll(side, 1, axis=1)) & ~joint & (YY > top + 8) & (XX > 1), mix(tones[3], tones[4], 0.6))
    pixel.paint(img, joint, tones[0])
    if moss:
        damp = noise(rng, u * 1.1 + v * 0.8 + 31, v * 1.7 - u * 0.4 + 23)
        green = [mix(MOSSY[1], tones[1], 0.35), mix(MOSSY[1], tones[1], 0.35), mix(MOSSY[2], tones[2], 0.4), mix(MOSSY[3], tones[3], 0.4)]
        pixel.paint(img, pixel.grow(joint) & area & (damp > 0.6 - moss), green[1])
        pixel.paint(img, joint & (damp > 0.32 - moss), green[2])
        mossy(img, area & (damp > 0.78 - moss * 0.5), rng, green)


def solid(img: np.ndarray, mask: np.ndarray, ramp: list[str], thick: int = 1) -> None:
    """A shape with an outline, a lit upper left and a dark lower right edge."""
    pixel.paint(img, pixel.grow(mask) & ~mask, ramp[0])
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, mask & ~(pixel.shift(mask, -thick, 0) & pixel.shift(mask, 0, -thick)), ramp[1])
    pixel.paint(img, mask & ~(pixel.shift(mask, 1, 0) & pixel.shift(mask, 0, 1)), ramp[3])


def water_wheel(img: np.ndarray, cx: float, cy: float, r: float, turn: float, wood: list[str], iron: list[str], paddles: int = 12, moss: float = 0.0,
                rng: np.random.Generator | None = None) -> np.ndarray:
    """A water wheel from the side: buckets on a double rim, spokes, a hub. Returns its shape."""
    dx, dy = XX + 0.5 - cx, YY + 0.5 - cy
    far, angle = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx)) - turn

    def bars(count: int, half: float, r0: float, r1: float, shove: float = 0.0) -> np.ndarray:
        off = (angle + shove) % (360 / count) - 180 / count
        return (np.abs(steady.sin(np.radians(off)) * far) < half) & (far > r0) & (far < r1)

    whole = far < r + 1
    buckets = bars(paddles, max(r * 0.045, 1.2), r * 0.72, r + 1)
    boxes = (far > r * 0.74) & (far < r * 0.93) & (((angle * paddles / 360.0) % 1) < 0.5)
    pixel.paint(img, boxes, mix(wood[0], wood[1], 0.35))
    solid(img, buckets, wood)
    solid(img, bars(8, max(r * 0.04, 1.2), r * 0.12, r * 0.76, 10), [wood[0], wood[0], wood[1], wood[2], wood[3]])
    for a, b in ((0.88, 0.97), (0.68, 0.77)):
        solid(img, (far > r * a) & (far < r * b), wood)
    ring = (far > r * 0.36) & (far < r * 0.42)
    solid(img, ring, iron)
    solid(img, far < r * 0.19, iron, 2)
    solid(img, far < r * 0.08, [iron[0], iron[1], iron[3], iron[4]])
    joints = bars(paddles * 2, 0.8, r * 0.68, r * 0.78) | bars(paddles, 0.8, r * 0.88, r * 0.98, 15)
    pixel.paint(img, joints, wood[1])
    if moss and rng is not None:
        body = (far > r * 0.68) & (far < r + 1) & ~pixel.shift(~whole, 0, 0)
        mossy(img, (buckets | (far > r * 0.88) & (far < r * 0.97) | (far > r * 0.68) & (far < r * 0.77)) & body & (noise(rng, XX / 6.0 + cx, YY / 5.0) > 0.62 - moss), rng)
    return whole


def arch(cx: float, half: float, spring: float, foot: float, squash: float = 1.0) -> np.ndarray:
    """An opening with a round top."""
    return ((np.abs(XX + 0.5 - cx) < half) & (YY >= spring) & (YY < foot)) | ((((XX + 0.5 - cx) / half) ** 2 + ((YY + 0.5 - spring) / (half * squash)) ** 2 < 1) & (YY < spring))


def arch_stones(img: np.ndarray, cx: float, half: float, spring: float, foot: float, thick: float, ramp: list[str], count: int = 13, squash: float = 1.0) -> None:
    """The ring of wedge stones around an arch, and its two jambs."""
    outer, inner = arch(cx, half + thick, spring, foot, (half * squash + thick) / (half + thick)), arch(cx, half, spring, foot, squash)
    ring = outer & ~inner
    angle = np.degrees(steady.arctan2((YY + 0.5 - spring) / squash, XX + 0.5 - cx))
    joint = np.where(YY < spring, np.abs((angle * count / 180.0) % 1) < 0.09, (YY - int(spring)) % 11 == 0)
    pixel.paint(img, pixel.grow(outer) & ~outer & (YY < foot), ramp[0])
    pixel.paint(img, ring, ramp[2])
    tone = np.where(YY < spring, np.floor(angle * count / 180.0), YY // 11 + 40).astype(int) % 3
    pixel.paint(img, ring & (tone == 0), mix(ramp[2], ramp[3], 0.5))
    pixel.paint(img, ring & ~pixel.shift(outer, 1, 1), ramp[3])
    pixel.paint(img, ring & joint, ramp[1])
    pixel.paint(img, ring & pixel.grow(inner), ramp[1])
    pixel.paint(img, inner & ~pixel.shift(inner, 0, 1), ramp[0])


def lamp(img: np.ndarray, x: int, y: int, cord: int, reach: float = 15) -> None:
    """A lantern of glass and brass on a cord, with the light it gives in loose pixels."""
    glow = steady.hypot(XX - x, YY - (y + 5))
    pixel.paint(img, (glow < reach) & ((XX + YY * 2) % 4 == 0), mix(AMBER[1], AMBER[2], 0.4))
    pixel.paint(img, (glow < reach * 0.62) & ((XX + YY) % 2 == 0), AMBER[2])
    pixel.rect(img, x, y - cord, 1, cord, BARK[1])
    pixel.grid(img, x - 3, y, "..ddd..\n.dbbbd.\nddccddd\ndcwwacd\ndcwwacd\ndccaacd\nddbbbdd\n..ddd..", {"d": AMBER[0], "b": AMBER[1], "a": AMBER[2], "c": AMBER[3], "w": AMBER[4]})


def standing(img: np.ndarray, draw, shade: str = "#20303a", part: float = 0.5, dx: int = 4, dy: int = 2, foot: int = H) -> np.ndarray:
    """Draws something that stands in front of a wall, with the shadow it throws on it to the lower right. Returns its shape."""
    layer = pixel.new(W, H)
    draw(layer)
    mask = layer[..., 3] > 0
    dark = np.zeros_like(mask)
    for k in range(1, dx + 1):
        dark |= pixel.shift(mask, k, round(dy * k / dx))
    wash(img, dark & ~mask & (YY < foot), shade, part)
    pixel.over(img, layer)
    return mask


# Hands and gardeners ---------------------------------------------------------------------------------

FINGERS = [(-18, -17, -28, -47, 10), (-7, -22, -11, -62, 11), (5, -22, 6, -65, 11), (16, -17, 23, -56, 11)]  # foot, tip, thickness
PALM = [(-23, -18), (-12, -25), (10, -25), (21, -19), (25, -4), (23, 14), (17, 28), (-16, 28), (-22, 12)]


def open_hand(img: np.ndarray, x: float, y: float, size: float, tilt: float, side: int, ramp: list[str], cut: str | None = None, wrist: float = 70) -> np.ndarray:
    """An open hand, its palm toward us and its thumb toward the side `side`. `size` is its measure in
    percent: 100 is a hand of 95 pixels with a wrist below it. `cut` is the color of the lines in the palm. Returns its shape."""
    a, s = math.radians(tilt), size / 100

    def at(px: float, py: float) -> tuple[float, float]:
        px *= side * s
        py *= s
        return x + px * steady.cos(a) - py * steady.sin(a), y + px * steady.sin(a) + py * steady.cos(a)

    edge = max(round(2.4 * s), 1)
    whole = np.zeros((H, W), bool)
    parts = [pixel.poly(W, H, [at(-14, 24), at(15, 24), at(19, wrist), at(-18, wrist)])]
    parts += [PAPER.limb_mask([at(fx, fy), at((fx + tx) / 2 - 1, (fy + ty) / 2), at(tx, ty)], [thick * s * 1.08, thick * s, thick * s * 0.84]) for fx, fy, tx, ty, thick in FINGERS]
    parts += [pixel.poly(W, H, [at(*p) for p in PALM]), PAPER.limb_mask([at(13, 16), at(30, 2), at(39, -15), at(41, -24)], [21 * s, 15 * s, 11.6 * s, 8.6 * s])]
    for mask in parts:
        solid(img, mask, ramp, edge)
        whole |= mask
    palm = pixel.poly(W, H, [at(px * 0.86, py * 0.9) for px, py in PALM])
    pixel.paint(img, palm & ~parts[-1], ramp[2])
    for fx, fy, tx, ty, thick in FINGERS:  # the joints
        for t in (0.42, 0.72):
            jx, jy = fx + (tx - fx) * t, fy + (ty - fy) * t
            pixel.paint(img, PAPER.stroke(at(jx - thick * 0.3, jy + 0.6), at(jx + thick * 0.3, jy)) & whole, ramp[1])
    if cut:
        for line in (((-20, -6), (-6, -11), (8, -9), (15, -13)), ((-18, 4), (-6, 1), (6, 3), (14, 9)), ((14, -4), (6, 4), (4, 14), (7, 24))):
            for p, q in zip(line, line[1:]):
                pixel.paint(img, PAPER.stroke(at(*p), at(*q)) & palm, cut)
    return whole


def gardener(img: np.ndarray, x: int, foot: int, ramp: list[str], rng: np.random.Generator, way: int = 1) -> None:
    """A statue of a gardener in a broad sunhat who holds out both palms and seems to like the visitor."""
    def p(points: list[tuple[float, float]]) -> np.ndarray:
        return pixel.poly(W, H, [(x + px * way, foot + py) for px, py in points])

    slab(img, x - 20, foot - 9, 40, 9, ramp)
    slab(img, x - 16, foot - 13, 32, 5, ramp, 1)
    robe = p([(-9, -48), (9, -48), (13, -30), (15, -13), (-15, -13), (-13, -30)])
    solid(img, robe, ramp, 2)
    for a, b in (((-6, -30), (-9, -14)), ((0, -28), (0, -14)), ((6, -30), (9, -14))):
        pixel.paint(img, PAPER.stroke((x + a[0], foot + a[1]), (x + b[0], foot + b[1])), ramp[1])
    pixel.paint(img, robe & (YY == foot - 18) & (XX % 4 < 3), CYAN[1])
    pixel.paint(img, robe & (YY == foot - 31), ramp[1])
    pixel.paint(img, robe & (YY == foot - 32), ramp[3])
    for side in (-1, 1):  # sleeves, and hands with their palms up
        solid(img, PAPER.limb_mask([(x + side * 9, foot - 44), (x + side * 15, foot - 34), (x + side * 18, foot - 31)], [8, 8, 9]), ramp)
        solid(img, PAPER.limb_mask([(x + side * 17, foot - 33), (x + side * 23, foot - 34)], [5, 5]), ramp)
        for k in range(3):
            pixel.rect(img, x + side * (21 + k * 2) - (side < 0), foot - 38 + k // 2, 1, 4, ramp[0] if k == 1 else ramp[3])
    head = ((XX + 0.5 - x) / 9.5) ** 2 + ((YY + 0.5 - foot + 56) / 9.5) ** 2 < 1
    solid(img, head, ramp, 2)
    pixel.grid(img, x - 6, foot - 57, "a...a...a...a\n.aaa.....aaa.\n......b......\n.....bb......\n...a.....a...\n....aaaaa....", {"a": ramp[0], "b": ramp[1]})
    brim = ((XX + 0.5 - x) / 19) ** 2 + ((YY + 0.5 - foot + 62) / 4.6) ** 2 < 1
    crown = (((XX + 0.5 - x) / 10) ** 2 + ((YY + 0.5 - foot + 63) / 9) ** 2 < 1) & (YY < foot - 62)
    solid(img, brim, ramp)
    solid(img, crown, ramp, 2)
    pixel.paint(img, crown & (YY >= foot - 65), ramp[1])
    pixel.paint(img, brim & (YY > foot - 61), ramp[1])
    mossy(img, (brim | crown) & (noise(rng, XX / 5.0 + x, YY / 4.0) + (foot - 64 - YY) * 0.09 > 0.02) & (YY < foot - 60), rng)
    mossy(img, (robe | (YY > foot - 14) & (YY < foot - 8) & (np.abs(XX - x) < 20)) & (noise(rng, XX / 5.0 + x + 9, YY / 5.0) > 0.42), rng)
