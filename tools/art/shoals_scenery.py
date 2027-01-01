"""What one sees from far away on the Starlight Shoals: its sky, water as still as a mirror, paper lanterns, the
rafts of Driftlight and the iron towers of the old world with their wires.

Everything paints on a 640x240 picture. It is night here unless a function says otherwise. Light spreads in flat
steps with a broken edge: `glow` adds up all lamps first and then colors the picture once.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from make_backgrounds import XX, YY, noise
from mistwood_scenery import PAPER, hang, rope, wash
from scenery import H, W

RAMP, mix = palette.RAMPS, palette.mix
NIGHT, HAZE, STAR, MIRROR, BAR, TIMBER, MAST = (RAMP[n] for n in (
    "shoals_night", "shoals_haze", "shoals_star", "shoals_mirror", "shoals_bar", "night_timber", "night_mast"))
GLOW, PULLEY, PEARL, CORAL = (RAMP[n] for n in ("star_glow", "pulley_red", "pearl_shell", "star_coral"))
PAPERS = {kind: RAMP["night_paper_" + kind] for kind in ("gold", "pink", "blue", "violet", "green", "red")}
# The color of the air around a lamp. Gold over a blue night would turn grey, so it leans toward red.
AIR = {"gold": "#ff9f6b", "pink": "#ff8fb4", "blue": "#8fc4ff", "violet": "#b59cff", "green": "#7fe6c4", "red": "#c8202f"}
CHECK = (XX + YY) % 2 == 0
ALL = np.ones((H, W), bool)


# Light -----------------------------------------------------------------------------------------------

def field(spots: list[tuple[float, float, float, float]], flat: float = 1.0) -> np.ndarray:
    """How much light falls on every pixel from lamps at (x, y) with a reach and a strength. With `flat` below 1
    the light lies on the ground: its circles are lower than wide."""
    out = np.zeros((H, W))
    for x, y, reach, strength in spots:
        x0, x1 = max(int(x - reach), 0), min(int(x + reach) + 2, W)
        y0, y1 = max(int(y - reach * flat), 0), min(int(y + reach * flat) + 2, H)
        if x0 >= x1 or y0 >= y1:
            continue
        d = steady.hypot(XX[y0:y1, x0:x1] + 0.5 - x, (YY[y0:y1, x0:x1] + 0.5 - y) / flat) / reach
        fall = np.clip(1 - d, 0, 1)
        out[y0:y1, x0:x1] += strength * fall * fall
    return out


def steps(img: np.ndarray, area: np.ndarray, value: np.ndarray, color: str, levels: list[tuple[float, float]]) -> None:
    """Every color moves toward `color`, the more the higher `value` is. Each step has a broken edge."""
    broken = value * np.where(CHECK, 1.0, 0.86)
    for i, (least, part) in enumerate(levels):
        here = area & (broken >= least)
        if i + 1 < len(levels):
            here &= broken < levels[i + 1][0]
        wash(img, here, color, part)


def glow(img: np.ndarray, spots: list[tuple[float, float, float, float]], color: str, part: float = 0.4, area: np.ndarray = ALL,
         flat: float = 1.0) -> None:
    steps(img, area, field(spots, flat), color, [(0.07, part * 0.3), (0.22, part * 0.62), (0.5, part)])


def graded(layer: np.ndarray, tint: str = "#6d7cc4", lift: str = "#101a48", part: float = 0.2) -> np.ndarray:
    """A thing that was drawn for the day, as it looks at night: its colors times `tint`, a little toward `lift`."""
    out = layer.copy()
    drawn = layer[..., 3] > 0
    here = layer[drawn]
    shade = (here[:, :3].astype(int) * np.array(pixel.rgb(tint)) + 127) // 255
    here[:, :3] = np.round(shade + (np.array(pixel.rgb(lift)) - shade) * part).astype(np.uint8)
    out[drawn] = here
    return out


def few_colors(img: np.ndarray, most: int = 250) -> np.ndarray:
    """At most 256 colors in a picture, and quickly: the common colors stay, and a rare one that lies close to one of
    them becomes that one. Only whole numbers are used, so every processor finds the same colors."""
    flat = img[..., :3].reshape(-1, 3).astype(np.int64)
    colors, index, counts = np.unique(flat, axis=0, return_inverse=True, return_counts=True)
    order = np.lexsort((colors[:, 2], colors[:, 1], colors[:, 0], -counts))
    for near in (0, 6, 10, 16, 24, 34, 46, 60, 78, 100, 130, 170, 220, 290, 380, 500, 700):
        kept: list[int] = []
        goes_to = np.zeros(len(colors), np.int64)
        for i in order:
            apart = ((colors[kept] - colors[i]) ** 2).sum(axis=1) if kept else np.array([1 << 30])
            best = int(apart.argmin())
            if apart[best] > near:
                goes_to[i] = i
                kept.append(int(i))
                if len(kept) > most:
                    break
            else:
                goes_to[i] = kept[best]
        if len(kept) <= most:
            break
    img[..., :3] = colors[goes_to][index.reshape(-1)].reshape(*img.shape[:2], 3).astype(np.uint8)
    return img


# Sky -------------------------------------------------------------------------------------------------

def shades(img: np.ndarray, area: np.ndarray, level: np.ndarray, tones: list[str]) -> None:
    """Flat tones by a level that runs from 0 to the number of tones. Broken pixels at each border."""
    for i, tone in enumerate(tones):
        pixel.paint(img, area & (level >= i), tone)
        if i:
            pixel.paint(img, area & (level < i) & (level >= i - 0.08) & CHECK, tone)
            pixel.paint(img, area & (level < i - 0.08) & (level >= i - 0.18) & (XX % 4 == 0) & (YY % 2 == 0), tone)


def milky_way(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, a: tuple[float, float], b: tuple[float, float], wide: float,
              part: float = 0.3, color: str = "#b9b2f6", rift: float = 0.6) -> np.ndarray:
    """A band of light across the sky from a to b, with dark clouds in its middle. Returns how dense it is."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    long = float(steady.hypot(dx, dy))
    along = ((XX - a[0]) * dx + (YY - a[1]) * dy) / long
    off = ((XX - a[0]) * dy - (YY - a[1]) * dx) / long + 7 * noise(rng, along / 90.0 + 9, YY * 0.0)
    t = off / wide
    big = noise(rng, along / 44.0 + 20, off / 17.0 + 30)
    small = noise(rng, along / 15.0 + 11, off / 7.0 + 40)
    dense = np.clip(1 - t * t, 0, 1) * (0.72 + 0.42 * big + 0.24 * small)
    dark = np.clip(1 - np.abs(t - 0.1 - 0.3 * noise(rng, along / 60.0 + 3, YY * 0.0 + 5)) / 0.3, 0, 1) * (0.55 + 0.6 * noise(rng, along / 24.0 + 7, off / 8.0 + 3))
    dense = np.clip(dense - rift * np.clip(dark, 0, 1), 0, 1.2)
    steps(img, area, dense, color, [(0.2, part * 0.26), (0.4, part * 0.5), (0.6, part * 0.76), (0.82, part)])
    return dense


SPARK = {2: ".a.\naxa\n.a.", 3: "..a..\n..b..\nabxba\n..b..\n..a..", 4: "...a...\n...a...\n...b...\naabxbaa\n...b...\n...a...\n...a..."}


def spark(img: np.ndarray, x: int, y: int, size: int, tones: tuple[str, str, str]) -> None:
    n = len(SPARK[size].split("\n")) // 2
    pixel.grid(img, x - n, y - n, SPARK[size], {"a": tones[0], "b": tones[1], "x": tones[2]})


def stars(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, count: int, dense: np.ndarray | None = None, bright: float = 0.03) -> None:
    """Stars of four sizes. Where `dense` is high there are many, most of them only dust."""
    for _ in range(count):
        x, y, pick, warm, chance = int(rng.integers(0, W)), int(rng.integers(0, H)), rng.random(), rng.random() < 0.18, rng.random()
        if not area[y, x]:
            continue
        near = 0.0 if dense is None else min(1.0, float(dense[y, x]))
        if dense is not None and chance > 0.3 + 0.7 * near:
            continue
        white = STAR[4] if warm else STAR[3]
        if pick < bright * 0.16:
            spark(img, x, y, 4, (STAR[1], STAR[2], "#ffffff"))
        elif pick < bright * 0.5:
            spark(img, x, y, 3, (STAR[0], STAR[1], white))
        elif pick < bright * 1.6:
            spark(img, x, y, 2, (STAR[0], STAR[1], white))
        elif pick < 0.2:
            pixel.put(img, x, y, white)
        elif pick < 0.55:
            pixel.put(img, x, y, STAR[2] if near < 0.5 else STAR[1])
        else:
            pixel.put(img, x, y, STAR[1] if pick < 0.8 else STAR[0])


# Water -----------------------------------------------------------------------------------------------

def mirror(img: np.ndarray, line: int, foot: int, water: list[tuple[int, str, float]], sway: float = 1.0, squash: float = 1.0,
           area: np.ndarray = ALL) -> None:
    """Water so still that everything above `line` stands in it upside down. `water` gives, from each row on, the
    color of the lagoon and how much of it covers the picture. `sway` is how far a row slips sideways."""
    above = img[:line].copy()
    for y in range(line, foot):
        d = y - line
        back = line - 1 - int(d * squash)
        back = -back - 1 if back < 0 else back
        slip = round(sway * (0.2 + d * 0.022) * float(steady.sin(y * 1.7) + 0.6 * steady.sin(y * 0.61 + 2)))
        row = np.roll(above[min(back, line - 1)], slip, axis=0)
        img[y, area[y]] = row[area[y]]
    done = np.zeros((H, W), bool)
    for i in reversed(range(len(water))):  # from the front to the horizon, because the nearer tone breaks into the farther one
        start, color, part = water[i]
        zone = area & (YY >= start) & (YY < foot) & ~done
        if i:
            zone |= area & ((YY == start - 1) & (XX % 2 == 1) | (YY == start - 2) & (XX % 4 == 0))
        wash(img, zone, color, part)
        done |= zone


def ripples(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, top: int, foot: int, count: int, color: str | None = None, part: float = 0.3) -> None:
    """Level strokes that grow toward us. Without a color they only move the picture in the water a little."""
    before = img.copy()
    marks = np.zeros((H, W), bool)
    for _ in range(count):
        t = float(steady.power(rng.random(), 1.2))
        y = int(top + t * (foot - top))
        n, x = int(3 + 26 * t * rng.uniform(0.4, 1.1)), int(rng.integers(-8, W))
        k = int(rng.integers(2, 4 + int(5 * t))) * (1 if rng.random() < 0.5 else -1)
        a, b = max(x, 0), min(x + n, W)
        if a >= b or not (top <= y < foot):
            continue
        keep = area[y, a:b]
        if color is None:
            source = min(max(y + k, top), foot - 1)
            img[y, a:b][keep] = before[source, a:b][keep]
        else:
            marks[y, a:b] |= keep
    if color is not None:
        wash(img, marks, color, part)


def ring_of_light(img: np.ndarray, x: float, y: float, r: float, flat: float = 0.3, area: np.ndarray = ALL, turns: int = 2) -> None:
    """Plankton that has been touched: rings of light that run outward."""
    d = steady.hypot((XX + 0.5 - x), (YY + 0.5 - y) / flat)
    wash(img, area & (d < r * 0.95) & CHECK, GLOW[2], 0.16)
    for k in range(turns):
        rr = r * (1 - 0.42 * k)
        band = area & (np.abs(d - rr) < 1.0 + rr * 0.05) & ((XX * 3 + YY * 5 + k) % 11 < 8)
        wash(img, band, GLOW[3 if k == turns - 1 else 2], 0.62 if k == turns - 1 else 0.42)


# Lanterns --------------------------------------------------------------------------------------------

LANTERNS = {
    1: "w", 2: "hw\nbh", 3: ".h.\nhwh\nbhb", 4: ".bh.\nbhwh\nbhwh\n.bb.",
    5: ".bbb.\nbhhhb\nbhwhb\nbhwhb\n.bhb.\n..l..",
    6: "..bbb..\n.bhhhb.\nbhhhhhb\nbhhwhhb\nbhwwwhb\nbhwwwhb\n.bhwhb.\n.bhhhb.\n..lbl..",
    7: "...lbbbl...\n..bbhhhbb..\n.bbhhhhhbb.\n.bhhhhhhhb.\nlbhhhwhhhbl\nlbhhwwwhhbl\nlbhhwwwhhbl\n.bhwwwwwhb.\n.bhhwwwhhb.\n.lbhhwhhbl.\n..bbhhhbb..\n..lbbwbbl..\n....lwl....",
    8: "....llbbbll....\n..lbbbhhhbbbl..\n.lbbhhhhhhhbbl.\n.bbhhhhhhhhhbb.\nlbbhhbhhhbhhbbl\nlbhhhbhhhbhhhbl\nlbhhhbhwhbhhhbl\nlbhhhbwwwbhhhbl\nlbhhhbwwwbhhhbl\n.bhhhwwwwwhhhb.\n.bbhhwwwwwhhbb.\n.lbhhbwwwbhhbl.\n..bbhbwwwbhbb..\n..lbbhhwhhbbl..\n...llbbbbbll...\n....l.www.l....\n.....l.w.l.....\n......lll......",
}
SIZE_OF = {k: (max(len(r) for r in v.split("\n")), len(v.split("\n"))) for k, v in LANTERNS.items()}


def lantern(img: np.ndarray, x: float, y: float, size: int, kind: str = "gold") -> None:
    """A sky lantern of paper with its middle at (x, y), from a single point to one that is near."""
    c = PAPERS[kind]
    w, h = SIZE_OF[size]
    ink = {"l": c[0], "b": c[1], "h": c[2], "w": c[4]} if size > 6 else {"l": c[1], "b": c[2], "h": c[3], "w": c[4]}
    pixel.grid(img, round(x - w / 2), round(y - h / 2), LANTERNS[size], ink)


ROUND = {1: "w", 2: "hh\nbb", 3: ".b.\nhwb\n.b.", 4: ".hb.\nhwhb\nhhbb\n.bl.", 5: "..k..\n.hbb.\nhwhbb\nhhhbl\n.bbl.\n..k..", 6: "..kkk..\n.hhbbb.\nhwwhbbl\nhwhhbbl\nhhhbbbl\n.bbbbl.\n..kkk..\n...k..."}


def round_lantern(img: np.ndarray, x: int, y: int, size: int, kind: str = "gold") -> None:
    """One of those that hang on every line in Driftlight. `y` is where its string ends."""
    c = PAPERS[kind]
    rows = ROUND[size]
    pixel.grid(img, x - len(rows.split("\n")[0]) // 2, y, rows, {"k": TIMBER[0], "l": c[1], "b": c[2], "h": c[3], "w": c[4]})


def garland(img: np.ndarray, a: tuple[float, float], b: tuple[float, float], sag: float, every: float, size: int, kinds: tuple[str, ...],
            line: str = TIMBER[1]) -> list[tuple[float, float, str]]:
    """A line with lanterns on it. Returns where they hang."""
    points = hang(a, b, sag, max(int(abs(b[0] - a[0]) / 2), 8))
    rope(img, points, (line,))
    spots, far = [], every * 0.5
    for (px, py), (qx, qy) in zip(points, points[1:]):
        far += float(steady.hypot(qx - px, qy - py))
        if far >= every:
            far -= every
            kind = kinds[len(spots) % len(kinds)]
            round_lantern(img, round(qx), round(qy) + 1, size, kind)
            spots.append((qx, qy + 1 + size / 2, kind))
    return spots


# The towers of the old world ---------------------------------------------------------------------------

def beam(img: np.ndarray, a: tuple[float, float], b: tuple[float, float], thick: float, tones: tuple[str, str, str]) -> None:
    """A bar of iron: light on its left, dark on its right."""
    if thick <= 1.2:
        pixel.paint(img, PAPER.stroke(a, b), tones[1])
        return
    body = PAPER.limb_mask([a, b], [thick, thick])
    pixel.paint(img, body, tones[1])
    pixel.paint(img, body & ~pixel.shift(body, 1, 0), tones[2])
    pixel.paint(img, body & ~pixel.shift(body, -1, 0), tones[0])


def mast(img: np.ndarray, x: float, foot: float, top: float, wide: float, thin: float, ramp: list[str], thick: float = 1.0, line: bool = False) -> None:
    """A relay tower: two legs that lean toward each other, struts and crossed braces between them."""
    layer = pixel.new(W, H)

    def half(y: float) -> float:
        return (thin + (wide - thin) * (y - top) / (foot - top)) / 2

    levels, y = [foot], foot
    while y > top + thin * 0.6:
        y = max(y - max(half(y) * 1.9, 3.0), top)
        levels.append(y)
    slim = max(thick * 0.6, 1.0)
    for low, high in zip(levels, levels[1:]):
        beam(layer, (x + half(low), low), (x - half(high), high), slim, (ramp[0], ramp[1], ramp[2]))
        beam(layer, (x - half(low), low), (x + half(high), high), slim, (ramp[1], ramp[2], ramp[3]))
        beam(layer, (x - half(high), high), (x + half(high), high), slim, (ramp[1], ramp[2], ramp[3]))
    beam(layer, (x + half(foot), foot), (x + half(top), top), thick, (ramp[0], ramp[1], ramp[2]))
    beam(layer, (x - half(foot), foot), (x - half(top), top), thick, (ramp[1], ramp[3], ramp[4]))
    pixel.over(img, pixel.outline(layer, {}, ramp[0]) if line else layer)


def prism_lamp(img: np.ndarray, x: int, foot: int, size: int, lit: bool = True) -> None:
    """The crystal on top of a tower. It still shines a little, for whoever is on the way."""
    c = PAPERS["blue"] if lit else MAST
    if size <= 3:
        pixel.rect(img, x, foot - size, 1, size, c[3])
        if size == 3:
            pixel.put(img, x - 1, foot - 2, c[2])
            pixel.put(img, x + 1, foot - 2, c[1])
        return
    half = size * 0.3
    body = pixel.poly(W, H, [(x + 0.5, foot - size), (x + 0.5 + half, foot - size * 0.5), (x + 0.5, foot), (x + 0.5 - half, foot - size * 0.5)])
    pixel.paint(img, pixel.grow(body) & ~body, c[0])
    pixel.paint(img, body, c[2])
    pixel.paint(img, body & (XX <= x) & (YY < foot - size * 0.5), c[4])
    pixel.paint(img, body & (XX <= x) & (YY >= foot - size * 0.5), c[3])
    pixel.paint(img, body & (XX > x) & (YY >= foot - size * 0.5), c[1])


def pulley(img: np.ndarray, x: float, y: float, r: float, ramp: list[str] = PULLEY) -> None:
    """A wheel in an iron fork, painted orange-red so that a hand finds it in the dark."""
    if r > 4:
        pixel.paint(img, PAPER.limb_mask([(x, y), (x, y - r - 4)], [r * 0.9, r * 0.6]), MAST[0])
        pixel.paint(img, PAPER.limb_mask([(x, y), (x, y - r - 4)], [r * 0.9 - 2, r * 0.6 - 2]), MAST[3])
    d = steady.hypot(XX + 0.5 - x, YY + 0.5 - y)
    light = (XX + YY) < x + y - r * 0.35
    pixel.paint(img, d < r + 1, ramp[0])
    pixel.paint(img, d < r, mix(ramp[2], ramp[3], 0.5))
    pixel.paint(img, (d < r) & light, ramp[4] if r > 4 else ramp[3])
    pixel.paint(img, d < r * 0.76, mix(ramp[1], ramp[2], 0.4))
    if r > 4:  # spokes, and the night between them
        a = steady.arctan2(YY + 0.5 - y, XX + 0.5 - x) * 57.29578 + 180
        gap = np.abs((a % 60) - 30) * d < 13 * r * 0.55
        pixel.paint(img, (d < r * 0.68) & (d > r * 0.34) & ~gap, MAST[1])
    pixel.paint(img, d < max(r * 0.26, 0.9), MAST[4])


# Rafts -----------------------------------------------------------------------------------------------

def sail_roof(img: np.ndarray, x0: float, x1: float, foot: float, peak: tuple[float, float], ramp: list[str], hem: int = 2) -> np.ndarray:
    """A sail that hangs over a pole as a roof: its edges sag, and its hem is cut in waves."""
    px, py = peak
    left = np.clip((px - XX - 0.5) / max(px - x0, 0.1), 0, 1.2)
    right = np.clip((XX + 0.5 - px) / max(x1 - px, 0.1), 0, 1.2)
    t = np.maximum(left, right)
    top = py + (foot - py) * (1.3 * t - 0.3 * t * t)
    body = (XX + 0.5 >= x0) & (XX + 0.5 <= x1) & (YY + 0.5 >= top) & (YY < foot + ((XX - int(x0)) % 6 < 4) * hem)
    wide = x1 - x0 > 11
    pixel.paint(img, body, ramp[2])
    fan = (XX + 0.5 - px) / np.maximum((YY + 1.5 - py) / max(foot - py, 1), 0.2)
    stripe = np.floor(fan / max((x1 - x0) / 7, 2) + 0.5).astype(int) % 2 == 0
    shade = XX + 0.5 > px + (x1 - px) * 0.3
    if wide:
        pixel.paint(img, body & stripe, mix(ramp[2], ramp[3], 0.55))
    pixel.paint(img, body & shade, mix(ramp[1], ramp[2], 0.35))
    if wide:
        pixel.paint(img, body & shade & stripe, mix(ramp[1], ramp[2], 0.75))
    pixel.paint(img, body & ~pixel.shift(body, 0, 1), ramp[3])
    pixel.paint(img, body & ~pixel.shift(body, 0, 1) & ~shade, ramp[4])
    pixel.paint(img, body & ~pixel.shift(body, 0, -1), ramp[1])
    return body


def raft(img: np.ndarray, x0: int, x1: int, y: int, thick: int = 2, tones: list[str] = TIMBER) -> None:
    """A raft that ends at the waterline y: planks, and the barrels that carry it."""
    pixel.rect(img, x0, y - thick, x1 - x0, 1, tones[4])
    pixel.rect(img, x0, y - thick + 1, x1 - x0, thick - 1, tones[2])
    if thick > 2:
        pixel.paint(img, (YY >= y - thick + 1) & (YY < y) & (XX >= x0) & (XX < x1) & ((XX - x0) % 7 == 0), tones[1])
    pixel.paint(img, (YY == y) & (XX >= x0) & (XX < x1) & ((XX - x0) % 8 < 6), tones[1])


def boards(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, tones: list[str], across: float = 3.0) -> None:
    """Planks that run from left to right, broader toward us, no two of the same shade. `tones`: joint, three shades of
    wood from dark to pale, and the light on an edge."""
    near = np.clip((YY - 106) / 134.0, 0.02, 1)
    u, v = (XX - 320) / (18 + 74 * near), 5.2 / (0.32 + near)
    row = np.floor(v * across).astype(int)
    col = np.floor(u * 0.34 + (row * 37) % 50 / 10.0 + 40).astype(int)
    pick = (row * 3 + col * 5) % 7
    pixel.paint(img, area, tones[2])
    pixel.paint(img, area & (pick < 2), mix(tones[1], tones[2], 0.5))
    pixel.paint(img, area & (pick == 3), mix(tones[2], tones[3], 0.55))
    grain = noise(rng, u * 1.2 + row * 9, v * 24.0)
    pixel.paint(img, area & (grain > 0.52), mix(tones[1], tones[2], 0.42))
    pixel.paint(img, area & (grain < -0.62), mix(tones[2], tones[3], 0.42))
    low, side = row != np.roll(row, 1, axis=0), (col != np.roll(col, 1, axis=1)) & (row == np.roll(row, 1, axis=1))
    low[0], side[:, 0] = False, False
    pixel.paint(img, area & np.roll(low, 1, axis=0) & ~low, mix(tones[2], tones[4], 0.5))
    pixel.paint(img, area & (low | side), tones[0])
    pixel.paint(img, area & low & (YY < 137), mix(tones[0], tones[1], 0.45))  # far away the joints are finer
    nail = np.roll(side, 2, axis=1) & np.roll(low, 3, axis=0)
    pixel.paint(img, area & nail, tones[0])


def rope_rail(img: np.ndarray, posts: list[tuple[int, int]], tall: int, wood: list[str] = TIMBER, shell: bool = True, line: tuple[str, str] = ("#84705a", "#3e312a")) -> None:
    """Posts with two ropes between them, and in every post a piece of pearl shell."""
    for (ax, ay), (bx, by) in zip(posts, posts[1:]):
        for up in (tall - 3, tall // 2):
            rope(img, hang((ax + 2, ay - up), (bx + 1, by - up), 2.4), line)
    for x, y in posts:
        pixel.rect(img, x - 1, y - tall - 1, 6, tall + 2, wood[0])
        pixel.rect(img, x, y - tall, 4, tall, wood[2])
        pixel.rect(img, x, y - tall, 1, tall, wood[4])
        pixel.rect(img, x + 3, y - tall + 1, 1, tall - 1, wood[1])
        pixel.rect(img, x, y - tall, 4, 1, wood[-1])
        for up in (tall - 3, tall // 2):
            pixel.rect(img, x - 1, y - up - 1, 6, 3, line[1])
            pixel.rect(img, x, y - up, 4, 1, line[0])
        if shell:
            pixel.rect(img, x + 1, y - tall + 7, 2, 2, PEARL[2])
            pixel.put(img, x + 2, y - tall + 8, PEARL[0])


def cloud_bank(img: np.ndarray, rng: np.random.Generator, base: int, tall: int, tones: list[str], count: int, area: np.ndarray = ALL) -> None:
    """Clouds from above, by the light of the stars: round heads, pale on top, blue below."""
    heads = sorted(((rng.uniform(-30, W + 30), base - rng.random() * tall, rng.uniform(0.5, 1.25) * (tall * 0.55 + 3)) for _ in range(count)), key=lambda h: h[1])
    pixel.paint(img, area & (YY >= base - tall * 0.2), tones[0])
    for x, y, r in heads:
        dx, dy = (XX + 0.5 - x) / (r * 1.7), (YY + 0.5 - y) / r
        body = area & (dx * dx + dy * dy <= 1)
        light = -0.45 * dx - 0.85 * dy + np.where(CHECK, 0.05, 0)
        for tone, least in zip(tones, (-9.0, -0.05, 0.42, 0.74)):
            pixel.paint(img, body & (light >= least), tone)


# Driftlight from far away ------------------------------------------------------------------------------

def far_driftlight(rng: np.random.Generator, cx: int, line: int, half: int, air: float = 0.12, lit: bool = True,
                   kinds: tuple[str, ...] = ("gold", "gold", "pink", "gold", "blue", "gold", "violet")) -> tuple[np.ndarray, list[tuple[float, float, float, float]]]:
    """The village on the horizon: sail roofs in a row, the tall Lantern House, and lanterns on lines between poles.
    Returns a layer, and the lamps on it for `glow`, which belongs behind it."""
    img = pixel.new(W, H)

    def haze(ramp: list[str]) -> list[str]:
        return [mix(c, HAZE[1], air) for c in ramp]

    wood, cloths = haze(TIMBER), [haze([ramp[0]] + [mix(a, b, 0.5) for a, b in zip(ramp[1:], ramp[2:])] + [ramp[4]]) for ramp in (RAMP["night_cloth_pink"], RAMP["night_cloth_gold"])]
    gold = PAPERS["gold"]
    lamps, poles, k, x = [], [], 0, cx - half
    while x < cx + half - 4:
        near = 1 - abs(x + 5 - cx) / half
        w = int(rng.integers(6, 11) + 5 * near)
        tall = int(3 + 6 * near + rng.integers(0, 4))
        wall = 3 + int(near > 0.4)
        pixel.rect(img, x + 1, line - wall - 1, w - 2, wall + 1, wood[1])
        sail_roof(img, x, x + w, line - wall, (x + w * rng.uniform(0.32, 0.62), line - wall - tall), cloths[int(rng.random() < 0.5)], 0)
        wx = x + 2 + int(rng.integers(0, 2))
        while lit and wx < x + w - 2:  # a door, a window, a dark one
            n = int(rng.integers(1, 4))
            if rng.random() < 0.75:
                pixel.rect(img, wx, line - wall, n, wall - 1, gold[2])
                pixel.put(img, wx, line - wall, gold[3])
            wx += n + int(rng.integers(1, 4))
        lamps.append((x + w / 2, line - 2, 13 + 6 * near, 0.6))
        pixel.rect(img, x - 1, line - 1, w + 2, 1, wood[3])
        if k % 2 == 0 and abs(x - cx) > 13:
            poles.append((x, line - 9 - round(7 * near) - int(rng.integers(0, 3))))
        x += w + int(rng.integers(0, 5))
        k += 1
    # The Lantern House: two storeys of paper windows under a sail that is pulled up to a point.
    for half_, top, tall in ((10, 9, 9), (6, 16, 6)):
        pixel.rect(img, cx - half_, line - top, half_ * 2 + 1, tall, wood[1])
        for wx in range(cx - half_ + 1, cx + half_ - 1, 5):
            pixel.rect(img, wx, line - top + 1, 4, tall - 3, gold[2] if lit else wood[2])
            pixel.rect(img, wx + 1, line - top + 1 + (tall - 3) // 2, 2, 2, gold[4] if lit else wood[2])
        pixel.rect(img, cx - half_ - 2, line - top - 1, half_ * 2 + 5, 1, cloths[0][3])
        pixel.rect(img, cx - half_ - 1, line - top, half_ * 2 + 3, 1, cloths[0][1])
    sail_roof(img, cx - 9, cx + 10, line - 16, (cx + 0.5, line - 27), cloths[0], 1)
    pixel.rect(img, cx, line - 30, 1, 5, wood[2])
    poles += [(cx, line - 28), (cx + half - 2, line - 9)]
    poles.sort()
    for px, py in poles:
        if px != cx:  # the house has its own
            pixel.rect(img, px, py, 1, line - py - 1, wood[2])
    n = 0
    for (ax, ay), (bx, by) in zip(poles, poles[1:]):
        points = hang((ax, ay), (bx, by), 3, max(bx - ax, 2))
        for i, (px, py) in enumerate(points):
            if i % 4 == 2:
                kind = kinds[n % len(kinds)]
                pixel.put(img, round(px), round(py), PAPERS[kind][3 if kind == "gold" else 2] if lit else wood[3])
                n += 1
        lamps.append(((ax + bx) / 2, (ay + by) / 2 + 3, (bx - ax) * 0.8, 0.4))
    lamps.append((cx, line - 8, half * 0.75, 0.6))
    return img, lamps if lit else []


def shine(img: np.ndarray, rng: np.random.Generator, x: float, y: int, long: int, wide: float, kind: str = "gold", share: float = 0.7, area: np.ndarray = ALL) -> None:
    """A lamp on still water: a column of short strokes under it, that thins out toward us."""
    c = PAPERS[kind]
    for d in range(long):
        t = d / max(long, 1)
        if rng.random() > share * (1 - 0.55 * t):
            continue
        n = max(1, int(round(wide * (0.5 + 0.9 * t) * rng.uniform(0.4, 1.15))))
        x0 = round(x - n / 2 + rng.uniform(-1, 1) * (0.4 + 1.6 * t))
        tone = c[3] if t < 0.22 else c[2] if t < 0.6 else c[1]
        for px in range(max(x0, 0), min(x0 + n, W)):
            if 0 <= y + d < H and area[y + d, px]:
                pixel.put(img, px, y + d, tone)
