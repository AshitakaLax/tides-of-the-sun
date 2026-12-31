"""What one sees from far away on Crownhaven Atoll: its sky, the lagoon and the ring of reef, Kingsreach on its
height, Glasswater on its low islet, the white arches between them and the storm that waits in the south.

Everything paints on a 640x240 picture. Both cities are drawn from one plan each, at any size, so that they are
the same city in a battle, on the Causeway and on the day of arrival. A plan counts in steps from the middle of
its islet at the height of the sea, x to the right and y up.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from make_backgrounds import XX, YY, noise
from mistwood_scenery import wash
from scenery import H, W, bands

RAMP, mix = palette.RAMPS, palette.mix
STONE, ROOF, BLOOM, BLUE, LAGOON, DEEP, GLASS, BRASS, CRYSTAL, SAND, WHITE, WALK, GREEN, STORM = (
    RAMP[n] for n in ("palace_stone", "palace_roof", "bougainvillea", "royal_blue", "lagoon", "lagoon_deep", "dome_glass", "crown_brass", "crystal",
                      "atoll_sand", "bridge_stone", "white_walk", "palace_garden", "far_storm"))
ROCK = RAMP["rock"]
SKY = ["#3f86cd", "#5699d8", "#74afe0", "#97c6e8", "#bcdaea", "#dde8df", "#f6eed0"]
SKY_AT = [0, 18, 36, 52, 66, 78, 87]
CLOUD = ["#a3aed0", "#c6cbe0", "#e6dcdc", "#f9ecd8", "#fffcf2"]
HAZE = "#cfe2e2"


def far(ramp: list[str], part: float, air: str = HAZE) -> list[str]:
    return [mix(c, air, part) for c in ramp]


# Sky -----------------------------------------------------------------------------------------------

def billow(img: np.ndarray, rng: np.random.Generator, cx: float, base: int, wide: float, tall: float, ramp: list[str] = CLOUD, towers: int = 3) -> None:
    """A cloud of the trade wind: a few towers of round heads, each head lit from the top left, on a level foot."""
    heads = []
    for k in range(towers):
        t = (k + 0.5) / towers * 2 - 1 + rng.uniform(-0.16, 0.16)
        top = tall * (1 - 0.62 * t * t) * rng.uniform(0.78, 1.05)
        n = 3 + int(top / 9)
        for i in range(n):
            up = i / max(n - 1, 1)
            r = tall * (0.36 - 0.17 * up) * rng.uniform(0.85, 1.15)
            heads.append((cx + t * wide * 0.36 + rng.uniform(-1, 1) * r * 0.75 * (1.2 - up), base - top * up * 0.86 - r * 0.3, r))
    for k in range(int(wide / 6)):  # the skirt that ties the towers together
        t = (k + rng.uniform(0.2, 0.8)) / int(wide / 6) * 2 - 1
        heads.append((cx + t * wide * 0.46, base - rng.uniform(0, 0.2) * tall, tall * rng.uniform(0.14, 0.24) * (1.3 - abs(t))))
    small = []
    for x, y, r in heads:
        for k in range(int(4 + r * 0.55)):
            a = math.pi * rng.uniform(1.02, 1.98)
            small.append((x + steady.cos(a) * r * 0.86, y + steady.sin(a) * r * 0.86, r * rng.uniform(0.24, 0.42)))
    heads = [(x, y, r) for x, y, r in heads + small if r > 1.2]
    for x, y, r in sorted(heads, key=lambda h: h[1] + h[2] * 0.7):
        dx, dy = (XX + 0.5 - x) / r, (YY + 0.5 - y) / r
        d = dx * dx + dy * dy
        body = (d <= 1) & (YY < base)
        light = -0.52 * dx - 0.70 * dy + 0.46 * np.sqrt(np.clip(1 - d, 0, 1)) + 0.55 * ((base - YY) / tall - 0.42)
        for shade, least in enumerate((-9.0, -0.28, 0.08, 0.42, 0.80)):
            pixel.paint(img, body & (light >= least), ramp[shade])
    foot = (YY == base) & (np.abs(XX - cx) < wide * 0.46) & ((XX * 3 + int(cx)) % 7 < 4)
    pixel.paint(img, foot, ramp[1])


def wisps(img: np.ndarray, rng: np.random.Generator, spots: list[tuple[int, int, int]], color: str = "#d3e6ee") -> None:
    """High thin clouds, combed out by the wind: x, y and length."""
    for x, y, long in spots:
        for k in range(5):
            n = int(long * rng.uniform(0.35, 1))
            pixel.rect(img, x + int(rng.integers(0, max(long - n, 1))) - k * 3, y + k * 2 - int(k > 2), n, 1, color)


def storm(img: np.ndarray, rng: np.random.Generator, x0: int, x1: int, base: int, tall: int, sea: int, part: float = 0.3) -> None:
    """The cloud on the southern horizon: long, low and dark, with rain under it."""
    ramp = [mix(c, SKY[5], part) for c in STORM]
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    t = (XX + 0.5 - mid) / half
    # Rain first: slanted veils of different width that hang from the cloud.
    veils = np.zeros((H, W), bool)
    for at, wide in ((-0.52, 0.2), (-0.08, 0.3), (0.42, 0.16), (0.62, 0.07)):
        veils |= np.abs(t - at + (YY - base) * 0.012) < wide
    veils &= (YY >= base) & (YY < sea)
    pixel.paint(img, veils, mix(ramp[2], SKY[6], 0.45))
    pixel.paint(img, veils & ((XX * 2 + YY) % 7 < 2), mix(ramp[1], SKY[6], 0.4))
    # One long body, with heads that lean with the wind.
    body = (np.abs(t) < 1) & (YY < base) & (base - YY < tall * 0.5 * np.sqrt(np.clip(1 - t * t, 0, 1)) + 1)
    pixel.paint(img, body, ramp[0])
    heads = []
    for k in range(int(half / 1.7)):
        u = rng.uniform(-0.96, 0.96)
        r = tall * rng.uniform(0.16, 0.3) * (1.15 - 0.6 * abs(u))
        heads.append((mid + u * (half - r), base - tall * (0.22 + 0.6 * rng.random()) * (1 - 0.7 * u * u), r))
    for x, y, r in sorted(heads, key=lambda h: h[1]):
        dx, dy = (XX + 0.5 - x) / (r * 1.7), (YY + 0.5 - y) / r
        d = dx * dx + dy * dy
        head = (d <= 1) & (YY < base)
        light = -0.45 * dx - 0.7 * dy + 1.0 * ((base - YY) / tall - 0.55)
        for shade, least in enumerate((-9.0, -0.3, 0.3, 0.78)):
            pixel.paint(img, head & (light >= least), ramp[shade])
    pixel.paint(img, body & (YY >= base - 2) & (np.abs(t) < 0.93), ramp[0])
    pixel.paint(img, body & (YY == base - 3) & ((XX * 5) % 9 < 5), ramp[0])


def gulls(img: np.ndarray, spots: list[tuple[int, int, int]], color: str = "#fffdf6", shade: str = "#8fa3c4") -> None:
    for x, y, kind in spots:
        pixel.grid(img, x, y, ("w.....w\n.ww.ww.\n..sws..", "ww...\n..wws\n....w", ".w.w.\nw.s.w")[kind], {"w": color, "s": shade})


# Water ---------------------------------------------------------------------------------------------

def lagoon(img: np.ndarray, rng: np.random.Generator, top: int, foot: int, reef: int | None = None, count: int = 11) -> None:
    """Open sea on the horizon, the white line of the reef, and behind it the turquoise of the lagoon."""
    tones = [mix(DEEP[2], SKY[4], 0.3), DEEP[2], mix(DEEP[2], LAGOON[1], 0.6), LAGOON[1], mix(LAGOON[1], LAGOON[2], 0.55), LAGOON[2], mix(LAGOON[2], LAGOON[3], 0.4)]
    tall = foot - top
    at = [0, 2, 5] + [5 + round((tall - 5) * s) for s in (0.18, 0.4, 0.66, 0.86)]
    bands(img, tones, at, top, foot)
    pixel.paint(img, (YY == top) & (XX % 5 < 3), SKY[5])
    for y in range(top + 1, foot):
        level = sum(y - top >= a for a in at) - 1
        t = (y - top) / max(tall, 1)
        for _ in range(count):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 6 + int(12 * t)))
            step = level - 1 if rng.random() < 0.45 else level + 1
            pixel.rect(img, x, y, n, 1, tones[min(max(step, 0), len(tones) - 1)])
        for _ in range(int(t * 5)):  # sparks of sun
            x = int(rng.integers(0, W))
            pixel.rect(img, x, y, int(rng.integers(1, 3 + int(5 * t))), 1, LAGOON[3] if rng.random() < 0.75 else LAGOON[4])
    if reef is not None:
        surf(img, rng, reef)


def surf(img: np.ndarray, rng: np.random.Generator, y: int, x0: int = 0, x1: int = W, part: float = 0.25) -> None:
    """The ring of reef seen from its own height: a pale bar, green water in front of it and white water behind."""
    sand, green = far(SAND, part), mix(LAGOON[3], HAZE, 0.15)
    x = x0
    while x < x1:
        n = int(rng.integers(12, 110))
        pixel.rect(img, x, y, min(n, x1 - x), 1, "#f6fbf4")
        pixel.rect(img, x + 3, y - 1, min(max(n - 9, 2), max(x1 - x - 3, 0)), 1, "#dff1ee" if rng.random() < 0.5 else sand[3])
        pixel.rect(img, x + 2, y + 1, min(n - 3, x1 - x - 2), 1, sand[2] if rng.random() < 0.5 else green)
        pixel.rect(img, x + 6, y + 2, min(max(n - 14, 2), max(x1 - x - 6, 0)), 1, green)
        x += n + int(rng.integers(2, 34))


# Buildings of stone --------------------------------------------------------------------------------

def crystal(img: np.ndarray, x: int, foot: int, size: int, lit: bool, part: float = 0.0, air: str = HAZE) -> None:
    """A lamp crystal standing on its point's foot, `size` pixels high. Dark ones are only blue stone."""
    c = far(CRYSTAL, part, air) if lit else far(["#22455c", "#3b6d86", "#5b8fa3", "#86b3bf", "#a9cdd2"], part, air)
    if size < 5:
        pixel.rect(img, x, foot - size, 1, size, c[3] if lit else c[2])
        if size > 2:
            pixel.put(img, x - 1, foot - 2, c[2])
            pixel.put(img, x + 1, foot - 2, c[1])
        return
    half = size * 0.26
    body = pixel.poly(W, H, [(x + 0.5, foot - size), (x + 0.5 + half, foot - size * 0.66), (x + 0.5 + half * 0.8, foot), (x + 0.5 - half * 0.8, foot), (x + 0.5 - half, foot - size * 0.66)])
    pixel.paint(img, body, c[2])
    pixel.paint(img, body & (XX < x), c[3])
    pixel.paint(img, body & (XX > x + half * 0.45), c[1])
    pixel.rect(img, x - 1 if half > 2 else x, foot - round(size * 0.8), 1, round(size * 0.55), c[4])


def tone_block(img: np.ndarray, x: int, y: int, w: int, h: int, ramp: list[str]) -> None:
    """A wall that stands in the morning sun: light on its left, shade on its right."""
    pixel.rect(img, x, y, w, h, ramp[2])
    pixel.rect(img, x, y, max(1, w // 6), h, ramp[3])
    pixel.rect(img, x + w - max(1, w // 4), y, max(1, w // 4), h, ramp[1])
    if w >= 12:
        pixel.paint(img, (XX == x + w - w // 4 - 1) & (YY >= y) & (YY < y + h) & (YY % 2 == 0), ramp[1])


def slot(img: np.ndarray, x: int, y: int, w: int, h: int, dark: str, sill: str | None = None) -> None:
    """A window or an arch: round at the top when it is wide enough."""
    pixel.rect(img, x, y, w, h, dark)
    if w >= 3:
        pixel.rect(img, x, y - 1, w, 1, dark)
        pixel.rect(img, x + 1, y - 2, w - 2, 1, dark)
    if w >= 6:
        pixel.rect(img, x + 2, y - 3, w - 4, 1, dark)
    if sill:
        pixel.rect(img, x, y + h, w, 1, sill)


def hip_roof(img: np.ndarray, x: int, foot: int, w: int, h: int, ramp: list[str], over: int = 1) -> None:
    """Red tiles: a hipped roof with its light on the left, rows of tiles and a dark line under the eaves."""
    for row in range(h):
        inset = round((h - 1 - row) * min(1.0, (w / 2 + over - 1) / max(h, 1) * 0.72))
        y, x0, n = foot - h + row, x - over + inset, w + over * 2 - inset * 2
        pixel.rect(img, x0, y, n, 1, ramp[2])
        if h > 4 and row % 2:
            pixel.rect(img, x0, y, n, 1, mix(ramp[1], ramp[2], 0.6))
        pixel.rect(img, x0, y, max(1, n * 2 // 5), 1, ramp[3] if not (h > 4 and row % 2) else ramp[2])
        pixel.rect(img, x0 + n - max(1, n // 4), y, max(1, n // 4), 1, ramp[1])
    pixel.rect(img, x - over, foot, w + over * 2, 1, ramp[0])


def round_roof(img: np.ndarray, cx: float, foot: int, r: float, tall: float, ramp: list[str]) -> None:
    """A dome of red tiles or of green glass, without ribs."""
    d = ((XX + 0.5 - cx) / r) ** 2 + ((YY + 0.5 - foot) / tall) ** 2
    body = (d <= 1) & (YY < foot)
    pixel.paint(img, body, ramp[2])
    pixel.paint(img, body & (XX + 0.5 > cx + r * 0.36 - (foot - YY) / tall * r * 0.12), ramp[1])
    pixel.paint(img, body & (((XX + 0.5 - cx + r * 0.36) / (r * 0.42)) ** 2 + ((YY + 0.5 - foot + tall * 0.52) / (tall * 0.38)) ** 2 <= 1), ramp[3])


class Plan:
    """Turns the steps of a plan into pixels: `k` pixels for a step, faded by `part` toward the air."""

    def __init__(self, img: np.ndarray, cx: float, sea: int, k: float, part: float, air: str = HAZE) -> None:
        self.img, self.cx, self.sea, self.k, self.part, self.air = img, cx, sea, k, part, air
        self.stone, self.roof, self.blue, self.bloom, self.green, self.rock, self.glass, self.brass, self.walk, self.wood = (
            far(r, part, air) for r in (STONE, ROOF, BLUE, BLOOM, GREEN, ROCK, GLASS, BRASS, WALK, RAMP["wood"]))
        self.dark = mix("#4b4a6b", air, part * 0.8)

    def x(self, x: float) -> int:
        return round(self.cx + x * self.k)

    def y(self, y: float) -> int:
        return round(self.sea - y * self.k)

    def n(self, long: float, least: int = 1) -> int:
        return max(least, round(long * self.k))

    def windows(self, x: int, y: int, w: int, h: int, step: int = 4, tall: int = 2) -> None:
        for wy in range(y + 2, y + h - tall, tall + 3):
            for wx in range(x + 2, x + w - 2, step):
                pixel.rect(self.img, wx, wy, 1 if step < 5 else 2, tall, self.dark)

    def house(self, x: float, y: float, w: float, h: float, ramp: list[str] | None = None, roof: float = 4) -> None:
        px, foot, pw, ph = self.x(x), self.y(y), self.n(w, 4), self.n(h, 3)
        tone_block(self.img, px, foot - ph, pw, ph, ramp or self.stone)
        self.windows(px, foot - ph, pw, ph, 3 if pw < 9 else 4)
        hip_roof(self.img, px, foot - ph, pw, self.n(roof, 2), self.roof)

    def tower(self, x: float, y: float, w: float, h: float, kind: str, tip: float, bands_at: tuple[float, ...] = ()) -> None:
        """A tower with an open gallery under its roof. `kind` is `hip`, `dome` or `spire`."""
        px, foot, pw, ph = self.x(x), self.y(y), self.n(w, 4), self.n(h, 6)
        top = foot - ph
        tone_block(self.img, px, top, pw, ph, self.stone)
        for at in bands_at:
            yy = foot - self.n(at)
            pixel.rect(self.img, px - 1, yy, pw + 2, 1, self.stone[3])
            pixel.rect(self.img, px, yy + 1, pw, 1, self.stone[1])
        # The gallery: a row of arches in the dark under the eaves.
        tall = self.n(6, 3)
        wide = max(1, pw // 7)
        for wx in range(px + max(1, wide), px + pw - wide, wide * 2):
            slot(self.img, wx, top + max(2, self.n(3)), wide, tall, self.dark)
        pixel.rect(self.img, px - 1, top + max(2, self.n(3)) + tall, pw + 2, 1, self.stone[3])
        pixel.rect(self.img, px, top + max(2, self.n(3)) + tall + 1, pw, 1, self.stone[1])
        for wy in range(top + tall + self.n(10, 7), foot - 4, self.n(9, 6)):
            slot(self.img, px + pw // 2 - (pw > 9), wy, 2 if pw > 9 else 1, self.n(3, 2), self.dark)
        pixel.rect(self.img, px - 1, top, pw + 2, 1, self.stone[3])
        t = self.n(tip, 3)
        if kind == "hip":
            hip_roof(self.img, px, top, pw, t, self.roof, 1 + (self.k > 0.7))
        elif kind == "dome":
            round_roof(self.img, px + pw / 2, top, pw / 2 + 0.6, t, self.roof)
        else:
            for row in range(t):
                half = (row + 1) / t * (pw / 2 + 1)
                n = max(1, round(half * 2))
                x0 = round(px + pw / 2 - n / 2)
                pixel.rect(self.img, x0, top - t + row, n, 1, self.roof[2])
                pixel.rect(self.img, x0, top - t + row, max(1, n // 2), 1, self.roof[3])
                pixel.rect(self.img, x0 + n - max(1, n // 4), top - t + row, max(1, n // 4) if n > 2 else 0, 1, self.roof[1])
        pixel.rect(self.img, px + pw // 2, top - t - self.n(4, 2), 1, self.n(4, 2), self.brass[2])

    def wall(self, x: float, y: float, w: float, h: float, arches: int = 0, ramp: list[str] | None = None) -> None:
        """A terrace wall with a light coping, and blind arches when there is room."""
        ramp = ramp or self.stone
        px, foot, pw, ph = self.x(x), self.y(y), self.n(w), self.n(h, 2)
        pixel.rect(self.img, px, foot - ph, pw, ph, mix(ramp[1], ramp[2], 0.45))
        pixel.rect(self.img, px, foot - ph, pw, 1, ramp[3])
        if ph > 3:
            pixel.rect(self.img, px, foot - ph + 1, pw, 1, ramp[1])
        if arches and ph >= 5:
            step = pw / arches
            for i in range(arches):
                wide = max(2, round(step * 0.5))
                slot(self.img, round(px + step * (i + 0.25)), foot - max(2, ph - 4), wide, max(2, ph - 4), ramp[0])

    def tree(self, x: float, y: float, r: float, ramp: list[str] | None = None) -> None:
        ramp = ramp or self.green
        px, py, pr = self.cx + x * self.k, self.sea - y * self.k, max(1.4, r * self.k)
        for shade, dx, dy, share in ((0, 0.25, 0.25, 1.0), (1, 0, 0, 0.95), (2, -0.16, -0.2, 0.7), (3, -0.36, -0.42, 0.34)):
            pixel.paint(self.img, pixel.disc(W, H, px + dx * pr, py + dy * pr, pr * share), ramp[shade])

    def palm(self, x: float, y: float, h: float) -> None:
        px, py, ph = self.x(x), self.y(y), self.n(h, 5)
        for i in range(ph):
            pixel.put(self.img, px + (i * i) // max(ph * 5, 1), py - i, self.wood[1])
        tx, ty, long = px + ph // 5, py - ph, max(3, ph * 2 // 5 + 1)
        for way, drop in ((-1, 0), (1, 0), (-1, 1), (1, 1), (-1, 2), (1, 2)):
            for i in range(long - drop // 2):
                fall_ = round(i * i / long * (0.35 + 0.42 * drop)) - (2 if drop == 0 and i > 0 else 0) + drop // 2
                pixel.put(self.img, tx + way * i, ty + fall_, self.green[3 if way < 0 and drop < 2 else 2 if drop < 2 else 1])
        pixel.put(self.img, tx, ty - 1, self.green[3])

    def blooms(self, rng: np.random.Generator, x: float, y: float, w: float, h: float) -> None:
        """Bougainvillea that spills over a wall."""
        x0, y0, pw, ph = self.x(x), self.y(y), self.n(w, 3), self.n(h, 2)
        for i in range(pw):
            drop = round(ph * (0.45 + 0.55 * abs(steady.sin(i * 1.7 + x))))
            for j in range(drop):
                c = self.bloom[3] if (i + j * 2) % 5 == 0 else self.bloom[2] if (i * 3 + j) % 4 else self.green[1]
                pixel.put(self.img, x0 + i, y0 + j, c)


# Kingsreach ----------------------------------------------------------------------------------------

def kingsreach(img: np.ndarray, rng: np.random.Generator, cx: float, sea: int, k: float, part: float, air: str = HAZE, lit: float = 0.5) -> Plan:
    """The palace city: four terraces of honey stone on a high islet, red roofs, towers over all of it.
    `lit` is how many of its lamps burn."""
    p = Plan(img, cx, sea, k, part, air)
    # The rock it stands on.
    crest = [(-122, 0), (-112, 9), (-98, 14), (-86, 27), (-70, 34), (-56, 50), (-34, 60), (30, 60), (52, 48), (66, 36), (84, 30), (98, 16), (112, 12), (122, 0)]
    islet = pixel.poly(W, H, [(p.cx + x * k, sea - y * k) for x, y in crest])
    pixel.paint(img, islet, p.rock[2])
    blocks = noise(rng, XX / (5.0 * max(k, 0.5)) + 3, YY / 15.0)
    pixel.paint(img, islet & (blocks > 0.25), p.rock[3])
    pixel.paint(img, islet & (blocks < -0.2), p.rock[1])
    pixel.paint(img, islet & (noise(rng, XX / 9.0, YY / 2.6) > 0.5), mix(p.rock[1], p.rock[2], 0.4))
    pixel.paint(img, islet & (YY >= sea - 1), p.rock[0])
    grass = islet & ~pixel.shift(islet, 0, max(1, round(3 * k)))
    pixel.paint(img, grass, p.green[2])
    for x, y in crest[1:-1]:
        for _ in range(3):
            p.tree(x + rng.uniform(-9, 9), y - rng.uniform(0, 5), rng.uniform(3, 6))
    # The palace on the fourth terrace, from the back to the front.
    p.tower(16, 58, 17, 48, "dome", 9, (20, 34))
    p.tower(-52, 52, 11, 38, "spire", 14, (18,))
    p.tower(-34, 54, 22, 58, "hip", 9, (30, 44))
    p.tower(42, 50, 10, 32, "spire", 13, (16,))
    p.wall(-60, 56, 112, 6)
    p.house(-14, 60, 32, 20, roof=6)
    p.house(33, 58, 12, 13, roof=4)
    for i in range(5):  # the arcade of its front
        if k > 0.35:
            slot(img, p.x(-11 + i * 5.6), p.y(68), p.n(2.6), p.n(6, 2), p.dark)
    if k > 0.7:  # banners without a sign, too far away to read
        for x in (-29, -20, 21):
            pixel.rect(img, p.x(x), p.y(92 if x < 0 else 88), 3, p.n(14), p.blue[2])
            pixel.rect(img, p.x(x), p.y(92 if x < 0 else 88), 1, p.n(14), p.blue[3])
            pixel.put(img, p.x(x) + 1, p.y(92 if x < 0 else 88) + p.n(14), p.blue[1])
    # Three terraces of houses, each on its wall, and the grand stair up the middle.
    pale = [mix(a, b, 0.45) for a, b in zip(p.stone, far(RAMP["limewash"] + ["#ffffff"], part, air))]
    warm = [mix(a, b, 0.4) for a, b in zip(p.stone, far(RAMP["wall_coral"] + ["#ffffff"], part, air))]
    rows = [(41, -62, 62, 9.0), (25, -80, 78, 10.0), (8, -84, 80, 11.0)]
    for level, (base, x0, x1, tall) in enumerate(rows):
        x = x0 + 5
        last = 0
        while x < x1 - 9:
            w = float(rng.uniform(9, 15))
            if x < 7 and x + w > -7:
                x = 7.5
                continue
            pick = (last + int(rng.integers(1, 3))) % 3
            last = pick
            if rng.random() < 0.88:
                p.house(x, base + 5, w, tall * float(rng.uniform(0.75, 1.25)), (p.stone, pale, warm)[pick], float(rng.uniform(3, 5)))
            else:
                p.palm(x + 4, base + 5, 14)
            x += w + float(rng.uniform(0.5, 3))
        p.wall(x0, base + 6, x1 - x0, 9 - level, (12, 15, 0)[level])
        for _ in range(4):
            bx = float(rng.uniform(x0 + 4, x1 - 16))
            p.blooms(rng, bx, base + 6, float(rng.uniform(5, 13)), 7)
        for _ in range(3):
            p.tree(float(rng.uniform(x0, x1)), base + 6, float(rng.uniform(2.5, 4)))
        if k > 0.35:
            p.palm(x0 + 1, base + 5, 15)
            p.palm(x1 - 2, base + 4, 14)
    stair, top = p.n(5, 3), p.y(58)
    for y in range(top, p.y(8)):
        pixel.rect(img, p.x(-2.5), y, stair, 1, p.stone[3] if y % 2 else p.stone[1] if y % 4 else p.stone[2])
        pixel.put(img, p.x(-2.5) + stair, y, p.stone[1])
    # The harbor wall.
    quay = far(STONE, part, air)
    p.wall(-92, 8, 180, 10, 0, quay)
    if k > 0.35:
        for x in range(-84, 84, 13):
            slot(img, p.x(x), p.y(5), p.n(5, 2), p.n(6, 2), mix(DEEP[0], air, part))
    pixel.rect(img, p.x(-92), sea - 1, p.n(180), 1, p.stone[0])
    # Lamps: a light tower at each end of the harbor, and crystals along the terraces.
    for x in (-92, 88):
        px = p.x(x)
        tone_block(img, px, p.y(20), p.n(7, 3), p.n(20), p.stone)
        pixel.rect(img, px - 1, p.y(20), p.n(7, 3) + 2, 1, p.stone[3])
        crystal(img, px + p.n(7, 3) // 2, p.y(20), p.n(11, 4), x > 0, part * 0.35, air)
    for level, (base, x0, x1, _) in enumerate(rows):
        for i in range(6):
            x = x0 + (i + 0.5) * (x1 - x0) / 6
            crystal(img, p.x(x), p.y(base + 6), max(2, p.n(4)), rng.random() < lit and level < 2, part * 0.35, air)
    return p


# Glasswater ----------------------------------------------------------------------------------------

def glass_dome(img: np.ndarray, cx: float, foot: int, r: float, lit: bool, part: float, air: str = HAZE, ribs: int = 3, tall: float = 0.95) -> None:
    """A dome of green glass between brass ribs. A lit one is full of light, a dark one shows the sky."""
    g = far(GLASS if lit else ["#1c4048", "#2f6468", "#4b8a86", "#7fb5ab", "#c4e2d8"], part, air)
    b = far(BRASS, part, air)
    h = r * tall
    d = ((XX + 0.5 - cx) / r) ** 2 + ((YY + 0.5 - foot) / h) ** 2
    body = (d <= 1) & (YY < foot)
    if not body.any():
        return
    pixel.paint(img, body, g[2])
    u = (XX + 0.5 - cx) / np.maximum(r * np.sqrt(np.clip(1 - ((foot - YY - 0.5) / h) ** 2, 0.001, 1)), 0.6)  # -1 to 1 along each row
    pixel.paint(img, body & (u > 0.34), g[1])
    pixel.paint(img, body & (u > -0.72) & (u < -0.22) & (foot - YY > h * 0.18) & (foot - YY < h * 0.86), g[3])
    pixel.paint(img, body & (u > -0.6) & (u < -0.42) & (foot - YY > h * 0.45) & (foot - YY < h * 0.8), g[4])
    if lit:
        pixel.paint(img, body & (foot - YY < h * 0.24) & (np.abs(u) < 0.8), mix(g[4], CRYSTAL[3], 0.4) if r > 15 else g[3])
    if r >= 6:
        for i in range(1, ribs * 2):
            at = steady.sin(math.pi * (i / (ribs * 2) - 0.5))
            rib = body & (np.abs(u - at) * r * np.sqrt(np.clip(1 - ((foot - YY - 0.5) / h) ** 2, 0, 1)) < 0.55)
            pixel.paint(img, rib, b[3] if at < 0.2 and r > 15 else b[2] if at < 0.4 else b[1])
        ring = foot - round(h * 0.5)
        pixel.paint(img, body & (YY == ring), b[2])
    rim = body & ~(pixel.shift(body, 1, 0) & pixel.shift(body, -1, 0) & pixel.shift(body, 0, 1))
    pixel.paint(img, rim, b[2] if r >= 6 else g[1])
    pixel.paint(img, rim & (XX < cx - r * 0.2), b[3])
    pixel.rect(img, round(cx - r), foot - 1, round(r * 2), 1, b[1])
    top = foot - round(h)
    pixel.rect(img, round(cx - 0.5), top - max(2, round(r * 0.28)), 1, max(2, round(r * 0.28)), b[3])
    if r >= 9:
        pixel.rect(img, round(cx) - 2, top - 2, 4, 2, b[2])


def glasswater(img: np.ndarray, rng: np.random.Generator, cx: float, sea: int, k: float, part: float, air: str = HAZE, dark_share: float = 0.5) -> Plan:
    """The research city: domes of green glass on short piers over the lagoon, white walks between them, crystal spires."""
    p = Plan(img, cx, sea, k, part, air)
    white, b = p.walk, p.brass
    # A bar of sand and palms behind the domes.
    bar = (((XX + 0.5 - cx) / (124 * k)) ** 2 + ((YY + 0.5 - sea) / (10 * k + 1)) ** 2 <= 1) & (YY < sea)
    pixel.paint(img, bar, far(SAND, part, air)[2])
    for _ in range(26):
        x = float(rng.uniform(-112, 112))
        p.tree(x, 6 + 4 * (1 - abs(x) / 112), float(rng.uniform(3, 6)))
    for x in (-108, -90, -64, 30, 62, 104, 114):
        p.palm(x, 8, float(rng.uniform(17, 24)))

    def spire(x: float, h: float, on: bool) -> None:
        px, w = p.x(x), p.n(5, 2)
        for row in range(p.n(h)):
            half = w / 2 + (1 if row > p.n(h) * 0.7 else 0)
            y = p.y(h) + row
            pixel.rect(img, round(px - half), y, max(2, round(half * 2)), 1, white[2])
            pixel.put(img, round(px - half), y, white[3])
            pixel.put(img, round(px - half) + max(2, round(half * 2)) - 1, y, white[1])
        for at in (0.35, 0.7):
            pixel.rect(img, px - w // 2 - 1, p.y(h * at), w + 2, 1, b[2])
        pixel.rect(img, px - w // 2 - 1, p.y(h), w + 2, max(1, p.n(1.6)), b[2])
        crystal(img, px, p.y(h), p.n(13, 4), on, part * 0.35, air)

    def drum(x: float, r: float, h: float) -> None:
        """The white ring of arches under a dome."""
        x0, w, y, n = p.x(x - r), p.n(r * 2), p.y(h + 5), p.n(h, 2)
        tone_block(img, x0, y, w, n, white)
        pixel.rect(img, x0 - 1, y, w + 2, 1, white[3])
        if n >= 4:
            for wx in range(x0 + 2, x0 + w - 2, 4):
                slot(img, wx, y + 2, 2, n - 3, p.dark if rng.random() < 0.5 else mix(CRYSTAL[2], air, part * 0.5))

    spire(-26, 62, True)
    spire(58, 50, False)
    plan = [(-86, 11, 7), (84, 17, 9), (-52, 17, 10), (34, 15, 8), (2, 27, 13), (108, 9, 5), (-104, 8, 5)]
    lit = [i % 2 == 0 for i in range(len(plan))] if dark_share == 0.5 else [rng.random() >= dark_share for _ in plan]
    for (x, r, h), on in zip(plan, lit):
        drum(x, r, h)
        glass_dome(img, p.cx + x * k, p.y(h + 5), r * k, on, part, air, 3 if r * k > 12 else 2)
    # White walks on their piers, all along the water.
    pixel.rect(img, p.x(-114), p.y(6), p.n(230), max(1, p.n(2.2)), white[3])
    pixel.rect(img, p.x(-114), p.y(6) + max(1, p.n(2.2)), p.n(230), 1, white[1])
    for x in range(-112, 116, 9 if k > 0.5 else 14):
        pixel.rect(img, p.x(x), p.y(4), max(1, p.n(1.6)), p.n(4), white[1])
        if k > 0.5:
            pixel.rect(img, p.x(x), p.y(4), 1, p.n(4), white[2])
    if k > 0.5:
        for x in range(-108, 112, 6):  # the handrail
            pixel.rect(img, p.x(x), p.y(6) - 2, 1, 2, white[1])
        pixel.rect(img, p.x(-108), p.y(6) - 3, p.n(218), 1, white[3])
    return p


# The Causeway --------------------------------------------------------------------------------------

def span(img: np.ndarray, x0: float, x1: float, top: tuple[float, float], sea: tuple[float, float], ramp: list[str], see: int = 1, pier: float = 0.13) -> None:
    """One arch between two piers, in perspective: the height of the road and of the water at both ends.
    `see` tells on which side of the opening one sees the thickness of the bridge."""
    u = (XX + 0.5 - x0) / (x1 - x0)
    t, s = top[0] + (top[1] - top[0]) * u, sea[0] + (sea[1] - sea[0]) * u
    v = (YY + 0.5 - t) / np.maximum(s - t, 1)
    tall = abs(sea[0] - top[0])
    body = (u >= 0) & (u < 1) & (v >= 0) & (v < 1)
    deck = 0.17
    half, spring = 0.5 - pier, 0.56
    hole = body & (np.abs(u - 0.5) < half) & ((v > spring) | (((u - 0.5) / half) ** 2 + ((v - spring) / (spring - deck - 0.05)) ** 2 < 1))
    ring = body & ~hole & (((np.abs(u - 0.5) / (half + 0.045)) ** 2 + (np.minimum(v - spring, 0) / (spring - deck)) ** 2) < 1)
    wall = body & ~hole
    pixel.paint(img, wall, ramp[2])
    if tall > 26:  # courses of old blocks
        row = np.floor(v * tall / 6).astype(int)
        joint = wall & (np.floor((v * tall + 1) / 6).astype(int) != row) & ((XX + row * 5) % 13 < 8)
        pixel.paint(img, joint, mix(ramp[1], ramp[2], 0.45))
    pixel.paint(img, wall & (u < pier * 0.35), ramp[3])
    pixel.paint(img, wall & (u > 1 - pier * 0.5), mix(ramp[1], ramp[2], 0.5))
    pixel.paint(img, ring, ramp[3])
    pixel.paint(img, ring & (u > 0.62), mix(ramp[1], ramp[2], 0.6))
    thick = max(1, round((x1 - x0) * 0.085))
    inner = hole & (pixel.shift(wall, thick, 0) if see > 0 else pixel.shift(wall, -thick, 0))
    pixel.paint(img, inner, ramp[1] if see > 0 else mix(ramp[1], ramp[2], 0.6))
    pixel.paint(img, hole & pixel.shift(wall, 0, max(1, thick // 2)) & (v < spring), ramp[1])
    if tall > 20:
        pixel.paint(img, inner & pixel.shift(wall, 1, 0) & (see > 0), ramp[0])
    # The road: a light edge, a line of shade below the cornice.
    lip = body & (v < deck * 0.55)
    pixel.paint(img, lip, ramp[3])
    pixel.paint(img, body & (YY + 0.5 - t < 1), ramp[4])
    pixel.paint(img, body & (v >= deck * 0.55) & (v < deck * 0.8), ramp[1])
    foot = body & ~hole & (v > 0.93)
    pixel.paint(img, foot, ramp[1])


def arm(img: np.ndarray, near: tuple[float, float, float], end: tuple[float, float, float], wide: float, count: int, ramp: list[str], part: tuple[float, float], air: str = HAZE) -> list[tuple[float, float, float]]:
    """Arches that run away from us. `near` and `end` are x, road and water; `wide` the first arch. Each arch is a
    little smaller and paler than the one before it. Returns where the piers stand, the near ones first."""
    way = 1 if end[0] > near[0] else -1
    long = abs(end[0] - near[0])
    q = 0.9
    for _ in range(40):  # how much smaller, so that `count` arches fill the way
        q = q + 0.01 if wide * sum(steady.power(q, i) for i in range(count)) < long else q - 0.0101
    xs, x = [near[0]], near[0]
    for i in range(count):
        x += way * wide * steady.power(q, i)
        xs.append(x)
    xs[-1] = end[0]
    size = [steady.power(q, i) for i in range(count + 1)]
    piers = []
    for x, s in zip(xs, size):
        t = (s - size[-1]) / (1 - size[-1])
        piers.append((x, end[1] + (near[1] - end[1]) * t, end[2] + (near[2] - end[2]) * t))
    for i in range(count - 1, -1, -1):
        a, b = piers[i], piers[i + 1]
        fade = part[0] + (part[1] - part[0]) * i / max(count - 1, 1)
        left, right = (a, b) if way > 0 else (b, a)
        span(img, left[0], right[0], (left[1], right[1]), (left[2], right[2]), far(ramp, fade, air), 1 if way > 0 else -1)
    return piers


def reflect(img: np.ndarray, rng: np.random.Generator, x0: int, x1: int, y0: int, y1: int, tones: list[str], share: float = 0.5) -> None:
    """Broken lines of a building in the water in front of it."""
    for y in range(y0, y1):
        t = (y - y0) / max(y1 - y0, 1)
        for x in range(x0, x1, 5):
            if rng.random() < share * (1 - t):
                pixel.rect(img, x + int(rng.integers(0, 4)), y, int(rng.integers(2, 7)), 1, tones[int(rng.integers(0, len(tones)))])


def sail(img: np.ndarray, x: int, y: int, ramp: list[str], part: float = 0.2, size: int = 0) -> None:
    """A fishing boat under sail, far out."""
    c, w = far(ramp, part), far(RAMP["wood"], part)
    rows = ("....a......\n....ab.....\n...aab.....\n...aabb....\n..aaabb....\n..aaabbb...\n.aaaabbbb..\n.aaaabbbb..\n....m......\nhhhhhhhhhhh\n.hhhhhhhhh.\nw.www.wwww.",
            "...a...\n..aab..\n..aab..\n.aaabb.\nhhhhhhh\n.wwwww.")[size]
    pixel.grid(img, x - 5, y - 12 if size == 0 else y - 6, rows, {"a": c[3], "b": c[2], "m": w[0], "h": w[1], "w": "#e9f8f2"})


# Things that stand on the bridge -------------------------------------------------------------------

BALUSTER = "llmmdd\n.lmmd.\n..md..\n.lmmd.\nllmmdd\nllmmdd\n.lmmd.\n..md..\n.lmmd.\nllmmdd"


def balustrade(img: np.ndarray, x0: int, x1: int, foot: int, ramp: list[str]) -> None:
    """A parapet of white stone, 18 pixels high: a rail on turned posts."""
    ink = {"l": ramp[3], "m": ramp[2], "d": ramp[1]}
    for x in range(x0 + 1, x1 - 5, 8):
        for dy, row in enumerate(BALUSTER.split("\n")):
            for dx, c in enumerate(row):
                if c != ".":
                    pixel.put(img, x + dx, foot - 14 + dy, ink[c])
    for y, n, tone in ((foot - 18, 1, ramp[4]), (foot - 17, 2, ramp[3]), (foot - 15, 1, ramp[1]), (foot - 4, 1, ramp[4]), (foot - 3, 2, ramp[2]), (foot - 1, 1, ramp[1])):
        pixel.rect(img, x0, y, x1 - x0, n, tone)
    pixel.rect(img, x0, foot - 14, x1 - x0, 1, mix(ramp[0], ramp[1], 0.4))


def newel(img: np.ndarray, x: int, foot: int, w: int, h: int, ramp: list[str]) -> None:
    """The square pillar between two pieces of parapet."""
    left = x - w // 2
    pixel.rect(img, left - 1, foot - h, w + 2, h, ramp[0])
    pixel.rect(img, left, foot - h, w, h, ramp[2])
    pixel.rect(img, left, foot - h, max(2, w // 5), h, ramp[3])
    pixel.rect(img, left + w - max(2, w // 4), foot - h, max(2, w // 4), h, ramp[1])
    for y, grow in ((foot - h - 3, 2), (foot - 5, 1)):
        pixel.rect(img, left - grow - 1, y - 1, w + grow * 2 + 2, 5, ramp[0])
        pixel.rect(img, left - grow, y, w + grow * 2, 3, ramp[2])
        pixel.rect(img, left - grow, y, w + grow * 2, 1, ramp[4])
        pixel.rect(img, left + w + grow - 3, y + 1, 3, 2, ramp[1])


def halo(img: np.ndarray, x: float, y: float, r: float, color: str, part: float = 0.3) -> None:
    """Light around a lamp: a solid heart and a ring of broken pixels, both hard."""
    d = steady.hypot(XX + 0.5 - x, YY + 0.5 - y)
    wash(img, d < r * 0.62, color, part)
    wash(img, (d >= r * 0.62) & (d < r) & ((XX + YY) % 2 == 0), color, part * 0.8)


def crystal_lamp(img: np.ndarray, x: int, foot: int, tall: int, lit: bool) -> None:
    """A lamp of the Causeway: a slender post, a ring of brass, and in it a crystal as long as an arm."""
    c, top = BRASS, foot - tall
    if lit:
        halo(img, x + 0.5, top - 6, 15, CRYSTAL[3], 0.34)
    pixel.rect(img, x - 2, top, 5, tall, c[0])
    pixel.rect(img, x - 1, top, 3, tall, c[2])
    pixel.rect(img, x - 1, top, 1, tall, c[3])
    pixel.rect(img, x + 1, top, 1, tall, c[1])
    for y in (top + tall // 3, foot - 3):
        pixel.rect(img, x - 3, y, 7, 3, c[0])
        pixel.rect(img, x - 2, y, 5, 2, c[3])
    pixel.grid(img, x - 5, top - 5, "kk.......kk\nkbk.....kbk\nkbBk...kBbk\n.kbBkkkBbk.\n..kbBBBbk..\n...kbbbk...", {"k": c[0], "b": c[2], "B": c[3]})
    crystal(img, x, top - 2, 14, lit)


def bush(img: np.ndarray, rng: np.random.Generator, x: float, y: float, rx: float, ry: float) -> None:
    """Bougainvillea: dark leaves, and blossoms in heaps with their light on the top left."""
    spots = []
    for _ in range(int(rx * ry * 0.5) + 6):
        a, d = rng.uniform(0, 2 * math.pi), math.sqrt(rng.random())
        spots.append((x + steady.cos(a) * d * rx, y + steady.sin(a) * d * ry))
    for px, py in spots:
        pixel.paint(img, pixel.disc(W, H, px, py, 2.6), GREEN[0])
    for px, py in spots:
        pixel.paint(img, pixel.disc(W, H, px, py, 1.8), GREEN[1])
        pixel.put(img, int(px) - 1, int(py) - 1, GREEN[2])
    for px, py in sorted(spots, key=lambda s: s[1]):
        if rng.random() < 0.72:
            light = -(px - x) / rx * 0.5 - (py - y) / ry
            tone = 3 if light > 0.35 else 2
            pixel.grid(img, int(px) - 1, int(py) - 1, ".a.\naba\n.c.", {"a": BLOOM[tone], "b": BLOOM[min(tone + 1, 4)], "c": BLOOM[tone - 1]})


def tub(img: np.ndarray, rng: np.random.Generator, x: int, foot: int, w: int, ramp: list[str]) -> None:
    """A stone tub with bougainvillea that has grown over its rim."""
    h = w * 2 // 5
    pixel.rect(img, x - w // 2 - 1, foot - h, w + 2, h, ramp[0])
    pixel.rect(img, x - w // 2, foot - h, w, h - 1, ramp[2])
    pixel.rect(img, x - w // 2, foot - h, 2, h - 1, ramp[3])
    pixel.rect(img, x + w // 2 - 3, foot - h, 3, h - 1, ramp[1])
    pixel.rect(img, x - w // 2 - 2, foot - h - 2, w + 4, 3, ramp[0])
    pixel.rect(img, x - w // 2 - 1, foot - h - 2, w + 2, 2, ramp[3])
    bush(img, rng, x, foot - h - 3, w * 0.62, w * 0.42)


def tram(img: np.ndarray, x: int, y: int, part: float = 0.0) -> None:
    """The tram between the cities, six windows long. It has no wheels: it floats on cyan light."""
    g, b, c = far(["#16393f", "#2a6a62", "#439781", "#77c3a2"], part), far(BRASS, part), far(CRYSTAL, part * 0.5)
    glass = far(["#28455f", "#4d7f9c", "#9fd2dd"], part)
    w = 62
    pixel.rect(img, x + 2, y, w - 4, 1, g[0])
    pixel.rect(img, x, y + 1, w, 4, g[0])
    pixel.rect(img, x + 2, y + 1, w - 4, 1, b[3])
    pixel.rect(img, x + 1, y + 2, w - 2, 2, b[2])
    pixel.rect(img, x + 1, y + 4, w - 2, 1, b[1])
    pixel.rect(img, x + 2, y + 5, w - 4, 18, g[0])
    pixel.rect(img, x + 3, y + 5, w - 6, 9, glass[0])
    for i in range(6):
        wx = x + 4 + i * 9
        pixel.rect(img, wx, y + 6, 8, 7, glass[1])
        pixel.rect(img, wx, y + 6, 3, 7, glass[2])
        pixel.rect(img, wx + 8, y + 5, 1, 9, b[2])
    pixel.rect(img, x + 3, y + 14, w - 6, 6, g[2])
    pixel.rect(img, x + 3, y + 14, w - 6, 1, g[3])
    pixel.rect(img, x + 3, y + 16, w - 6, 1, b[2])
    pixel.rect(img, x + 3, y + 19, w - 6, 1, g[1])
    pixel.rect(img, x + 1, y + 20, w - 2, 2, b[1])
    pixel.rect(img, x + 1, y + 20, w - 2, 1, b[3])
    pixel.rect(img, x + 6, y + 23, w - 12, 1, c[2])
    pixel.rect(img, x + 10, y + 24, w - 20, 1, c[1])
    pixel.paint(img, (YY == y + 26) & (XX > x + 12) & (XX < x + w - 12) & (XX % 3 < 2), c[1])
    pixel.grid(img, x, y + 15, "yy\nyY\nyy", {"y": b[1], "Y": b[4]})
    for hx in (x + 14, x + w - 15):  # what holds it to its cables
        pixel.rect(img, hx, y - 7, 1, 7, g[0])
        pixel.rect(img, hx - 2, y - 9, 5, 2, b[1])
        pixel.rect(img, hx - 2, y - 9, 5, 1, b[3])


__all__ = ["PAPER", "wash"]
