"""The Gloam Ray, guardian of the Pearl Core: a storm in the shape of a great ray, dark except for its edges.

It faces right. There are three looks of four rows (idle, attack, hurt, defeat):

1. outside the glass: it circles, and the pane lies over it as two pale bands,
2. it has put out the lights and folded its wings around itself like a cloak. Only its rim, its spots and its eyes show,
3. broken in: spread over the floor, too heavy to move, with a gust under its wings.

It is not evil. Something dark has settled on it, and its eyes stay calm the whole time. In the end the dark runs off
like ink, and a silver ray with stars on its back glides away.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, RAMP, ball, flat, poly, sparks, tube, turned
from growth import smooth
from ray_body import Body, Seen, on_skin, render
from rig import Point

W, H = 160, 96
SIZE = (W, H)
DARK, RIM, SILVER, GOLD, GLOW, VIOLET, SKY = (RAMP[n] for n in ("gloam", "gloam_rim", "silver_ray", "star_lantern", "star_glow", "star_violet", "high_sky"))
NIGHT = "#060820"  # the rim of its eyes, and all of its body when the lights are out
MANTLE = ["#4b4488", "#544d9c", "#6a62b8", "#8a83d2"]  # the back of the freed ray
LINE.setdefault(pixel.rgb(NIGHT), DARK[0])
for _shade in MANTLE:
    LINE.setdefault(pixel.rgb(_shade), SILVER[0])

# K dark, G gold, L light gold, W white. First the near eye, then the far one, which is narrower.
EYES = {
    "calm": ("..........\n.KKKKKKKK.\nKKGGGGGGKK\nKLLGGKKGGK\nKLWGGKKGGK\n.KLGGKKGK.\n..KKKKKK..", "........\n.KKKKKK.\nKKGGGGKK\nKLGKKGGK\nKWGKKGGK\n.KGKKGK.\n..KKKK.."),
    "low": ("..........\n..........\nKKKKKKKKKK\nKLLGGKKGGK\nKLWGGKKGGK\n.KKGGKKKK.\n...KKKK...", "........\n........\nKKKKKKKK\nKLGKKGGK\nKWGKKGGK\n.KGKKGK.\n..KKKK.."),
    "wide": ("..KKKKKK..\n.KLLLLGGK.\nKLLWKKGGGK\nKLWWKKGGGK\nKLLKKKGGGK\n.KLGGGGGK.\n..KKKKKK..", "..KKKK..\n.KLLGGK.\nKLWKKGGK\nKLWKKGGK\nKLKKKGGK\n.KGGGGK.\n..KKKK.."),
    "shut": ("..........\n..........\nK........K\nGG......GG\nKGGGGGGGGK\n.KKGGGGKK.\n...KKKK...", "........\n........\nK......K\nGG....GG\nKGGGGGGK\n.KKGGKK.\n..KKKK.."),
    "hurt": (".GGK......\n.KGGGK....\n..KKGGGK..\n....KKGGG.\n..KKGGGK..\n.KGGGK....\n.GGK......", ".....KGG\n...KGGGK\n.KGGGK..\nGGGKK...\n.KGGGK..\n...KGGGK\n.....KGG"),
    "glad": ("...KKKK...\n.KKGGGGKK.\nKGGGGGGGGK\nGGK....KGG\nK........K\n..........\n..........", "..KKKK..\n.KGGGGK.\nKGGGGGGK\nGG....GG\nK......K\n........\n........"),
}


@dataclass
class Ray:
    body: Body
    look: int = 1
    eye: str = "calm"
    face: Point = (12.5, 11)  # where its eyes are: forward and to the side
    turn: float = 0  # how far it looks to the right, in pixels
    drift: float = 0  # how far the storm on its back has turned, in degrees
    spots: int = 0  # which spots are bright at the moment
    wisps: float = 1
    pane: bool = False
    bare: float | None = None  # how much of the dark has run off, from the top down; None: it is whole
    pool: float = 0  # what lies below it then: half its width
    ink: tuple[tuple[float, float, float], ...] = ()  # drops of the dark
    rings: tuple[tuple[float, float, float, float], ...] = ()  # on the pane: x, y, radius, how much of the ring is left
    gust: tuple[tuple[float, float, float, float, int], ...] = ()  # x, y, length, how wide it rolls up, and which way
    shards: tuple[tuple[float, float, float, float], ...] = ()
    glints: tuple[Point, ...] = ()
    motes: tuple[tuple[float, float, int], ...] = ()


def grids(size: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:size[1], 0:size[0]]
    return yy, xx


YY, XX = grids(SIZE)


def curl(at: Point, r: float, turns: float, start: float, way: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """A spiral on the skin: span and chord of its points."""
    t = np.linspace(0, 1, 90)
    a = np.radians(np.round(start + way * 360 * turns * t, 9))
    far = r * (1 - 0.86 * t)
    return at[0] + steady.cos(a) * far * 0.55, at[1] + steady.sin(a) * far * 1.7


def put_line(mask: np.ndarray, x: np.ndarray, y: np.ndarray, shown: np.ndarray) -> None:
    mask[np.floor(y[shown]).astype(int), np.floor(x[shown]).astype(int)] = True


CURLS = (((0.36, 0.52), 0.2, 20, 1), ((0.61, 0.52), 0.15, 200, -1), ((0.8, 0.5), 0.09, 80, 1))


def dark_body(p: Ray, seen: Seen) -> np.ndarray:
    size = seen.mask.shape[1], seen.mask.shape[0]
    yy, xx = grids(size)
    light = np.round(seen.light + (((xx + yy) % 2) - 0.5) * 0.04, 6)
    img = pixel.new(*size)
    if p.look == 2:  # without light there is nothing to see but the inside of its hood, darker still
        pixel.paint(img, seen.mask, DARK[1])
        pixel.paint(img, seen.mask & (seen.part == 2), NIGHT)
        pixel.paint(img, seen.mask & (seen.part == 1) & (light > 0.5), DARK[2])
        gills = np.zeros_like(seen.mask)
        t = np.linspace(0, 1, 30)
        for side in (1, -1):
            for k in range(5):
                put_line(gills, *on_skin(p.body, seen, side * (0.055 + 0.085 * t - k * 0.004), 0.4 + k * 0.062 + 0.045 * t, belly=True))
        pixel.paint(img, gills & (seen.part == 2), DARK[3])
        pixel.paint(img, gills & (seen.part == 2) & (light > 0.2), DARK[4])
        return img
    # The storm: dark tones close to each other, and curls of cloud that turn slowly.
    for level, shade in ((-9, 1), (0.36, 2), (0.7, 3)):
        pixel.paint(img, seen.mask & (light > level), DARK[shade])
    storm = np.zeros_like(seen.mask)
    for side in (1, -1):
        for (at, chord), r, start, way in CURLS:
            put_line(storm, *on_skin(p.body, seen, *curl((side * at, chord), r, 1.6, start + p.drift, way * side)))
    storm &= seen.part == 1
    pixel.paint(img, storm, DARK[3])
    pixel.paint(img, storm & (light > 0.7), DARK[4])
    top = seen.mask & ~pixel.shift(seen.mask, 1, 1) & (seen.part != 4)
    pixel.paint(img, top, DARK[4])
    return img


STARS = [(0.04, 0.3, 2), (0.13, 0.42, 0), (-0.12, 0.36, 1), (0.05, 0.55, 1), (-0.08, 0.68, 2), (0.16, 0.66, 1), (0.27, 0.42, 2), (0.36, 0.6, 0), (-0.24, 0.52, 0), (-0.32, 0.36, 2), (-0.42, 0.56, 1), (0.48, 0.42, 1), (-0.54, 0.4, 0), (0.6, 0.5, 0), (-0.66, 0.5, 1), (0.72, 0.42, 0)]
LINKS = [(2, 0), (0, 1), (1, 6), (6, 7), (7, 11), (0, 3), (3, 4), (3, 5), (2, 8), (8, 9), (9, 10), (10, 12)]


def silver_body(p: Ray, seen: Seen) -> np.ndarray:
    """What was under the dark: silver wings, and on its back a mantle of evening with stars in it."""
    size = seen.mask.shape[1], seen.mask.shape[0]
    yy, xx = grids(size)
    light = np.round(seen.light + (((xx + yy) % 2) - 0.5) * 0.04, 6)
    img = pixel.new(*size)
    for level, shade in ((-9, 1), (0.12, 2), (0.56, 3)):
        pixel.paint(img, seen.mask & (light > level), SILVER[shade])
    far = np.abs(seen.span)
    wave = steady.sin(seen.span * 17) * 0.05
    mantle = (seen.part == 1) & (far < 0.86) & (seen.chord > 0.2 + far * 0.16 + wave) & (seen.chord < 0.9 - far * 0.24 + wave)
    for level, shade in ((-9, 1), (0.3, 2), (0.76, 3)):
        pixel.paint(img, mantle & (light > level), MANTLE[shade])
    pixel.paint(img, seen.part == 4, SILVER[1])
    points = [on_skin(p.body, seen, s, c) for s, c, _ in STARS]
    if p.body.size > 0.7:
        thread = np.zeros_like(seen.mask)
        for a, b in LINKS:
            t = np.linspace(0, 1, 40)
            put_line(thread, *on_skin(p.body, seen, STARS[a][0] + (STARS[b][0] - STARS[a][0]) * t, STARS[a][1] + (STARS[b][1] - STARS[a][1]) * t))
        pixel.paint(img, thread & mantle & ((xx + yy) % 3 != 0), VIOLET[2])
    for (x, y, shown), (_, _, big) in zip(points, STARS):
        if shown[0]:
            x, y = math.floor(x[0]), math.floor(y[0])
            if big and p.body.size > 0.7:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    pixel.put(img, x + dx, y + dy, GOLD[3] if big == 2 else VIOLET[3])
            pixel.put(img, x, y, "#ffffff" if big else GOLD[3])
    return img


def rim(img: np.ndarray, seen: Seen, ramp: list[str]) -> None:
    pixel.paint(img, seen.edge, ramp[2])
    pixel.paint(img, seen.edge & ((seen.light > 0.2) | (np.abs(seen.span) > 0.7)), ramp[3])
    pixel.paint(img, seen.edge & (np.abs(seen.span) > 0.88), ramp[4])


SPOTS = [(0.2, 0.3), (0.3, 0.24), (0.41, 0.2), (0.52, 0.18), (0.63, 0.18), (0.73, 0.2), (0.82, 0.24), (0.9, 0.3)]
BACK_SPOTS = [(0.07, 0.42), (0.1, 0.56), (0.09, 0.7), (0.05, 0.82)]


def spots(img: np.ndarray, p: Ray, seen: Seen) -> None:
    """Small lights in rows, as fish of the deep sea have them."""
    for side in (1, -1):
        for k, (s, c) in enumerate(SPOTS + BACK_SPOTS):
            x, y, shown = on_skin(p.body, seen, side * s, c)
            if not shown[0] or p.body.size < 0.7 and k % 2:
                continue
            x, y = math.floor(x[0]), math.floor(y[0])
            bright = (k + p.spots) % 4 == 0
            pixel.put(img, x, y, GLOW[4] if bright else GLOW[3])
            if p.body.size > 0.7 and (k < 6 or bright):
                pixel.put(img, x + 1, y, GLOW[3] if bright else GLOW[1])
            if p.body.size > 0.7 and bright:
                pixel.put(img, x, y + 1, GLOW[2])
                pixel.put(img, x + 1, y + 1, GLOW[1])


def eyes(img: np.ndarray, p: Ray, seen: Seen, dark: str = NIGHT) -> None:
    ink = {"K": dark, "G": GOLD[2], "L": GOLD[3], "W": "#ffffff"}
    x0, y0 = p.face
    for side, rows in ((1, EYES[p.eye][1]), (-1, EYES[p.eye][0])):
        x, y, away = (float(v) for v in seen.place(x0, side * y0, -3.0 if p.look == 2 else 5.0))
        near = seen.depth[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))]
        if p.body.size < 0.7:
            if away - near < 8:
                pixel.grid(img, math.floor(x - 1), math.floor(y - 1), "KKKK\nKWGK\nKGGK", ink)
        elif p.look == 2 or away - near < 8:
            pixel.grid(img, math.floor(x + p.turn - len(rows.split("\n")[0]) / 2 + 0.5), math.floor(y - 3), rows, ink)


def streamers(p: Ray, seen: Seen, color: str) -> np.ndarray:
    """Long shreds of cloud that trail behind its wings."""
    img = pixel.new(W, H)
    b = p.body
    if b.size < 0.7:
        return img
    for side in (1, -1):
        for k, (s, long, wide) in enumerate(((0.26, 15, 5), (0.44, 19, 4.4), (0.62, 16, 3.8), (0.8, 11, 3))):
            x, y, _ = on_skin(b, seen, [side * s, side * s], [0.75, 1.0])
            dx, dy = float(x[1] - x[0]), float(y[1] - y[0])
            n = math.sqrt(dx * dx + dy * dy) or 1
            dx, dy = dx / n, dy / n
            a = (float(x[1]) - dx * 3, float(y[1]) - dy * 3)
            reach = long * p.wisps * b.size * min(n / 6, 1)
            line = [a]
            for t in (0.3, 0.6, 0.85, 1):
                sway = steady.sin(math.radians(-p.drift * 5 + t * 300 + k * 70 + side * 50)) * 3 * t
                line.append((a[0] + dx * reach * t - dy * sway, a[1] + dy * reach * t + dx * sway + t * t * 2))
            mask = tube(SIZE, *smooth(line, [wide * b.size, wide * b.size * 0.9, wide * b.size * 0.6, wide * b.size * 0.34, 0.8]))
            pixel.paint(img, mask, color)
    return img


def pane(img: np.ndarray) -> None:
    """The glass between us and it: two pale bands that stand still while it swims."""
    solid = img[..., 3] > 0
    slope = XX + YY * 0.5
    band = solid & (((slope > 100) & (slope < 110)) | ((slope > 114) & (slope < 117)))
    before = img.copy()
    for low, high in ((DARK[1], DARK[2]), (DARK[2], DARK[3]), (DARK[3], DARK[4]), (DARK[4], "#4b5aa0"), (DARK[0], RIM[1])):
        same = (before[..., :3] == np.array(pixel.rgb(low), np.uint8)).all(axis=2)
        pixel.paint(img, band & same, high)


def roll(x: float, y: float, long: float, r: float, way: int = 1) -> tuple[Point, ...]:
    """A line of wind from the left to x, y, which rolls up there."""
    c = (x, y - way * r)
    points = [(x - long, y + way * 1.5), (x - long * 0.5, y - way * 0.8)]
    for k in range(9):
        a = math.radians(way * (90 - k * 42))
        points.append((c[0] + steady.cos(a) * r * (1 - k * 0.085), c[1] + steady.sin(a) * r * (1 - k * 0.085)))
    return tuple(points)


def blow(out: np.ndarray, p: Ray) -> None:
    for x, y, long, r, way in p.gust:
        line, wide = smooth(list(roll(x, y, long, r, way)), [0.9, *[1.5] * 9, 1])
        mask = tube(SIZE, line, wide)
        free = mask & (out[..., 3] == 0)
        pixel.paint(out, free, SKY[3])
        pixel.paint(out, free & (XX > x - long * 0.3), SKY[4])


def runs_off(p: Ray, seen: Seen) -> np.ndarray:
    """Where the dark still is: it slides down in long drops."""
    m = seen.mask
    top = np.where(m.any(axis=0), m.argmax(axis=0), H)
    low = np.where(m.any(axis=0), H - 1 - m[::-1].argmax(axis=0), 0)
    x = np.arange(W)
    drip = np.maximum(steady.sin(x * 0.55) + 0.6 * steady.sin(x * 0.23 + 1), 0) ** 2 * 5
    cut = np.round(top + (low - top) * p.bare + 2 * steady.sin(x * 0.31) - drip + 3, 6)
    return m & (YY > cut[None, :])


def lit_line(out: np.ndarray, seen: Seen) -> None:
    """Horns and tail have a rim of light as well, brighter toward the top left."""
    for part, ramp in ((4, (1, 1)), (3, (2, 3))):
        here = seen.part == part
        line = pixel.grow(here) & ~seen.mask & (out[..., 3] > 0)
        pixel.paint(out, line, RIM[ramp[0]])
        pixel.paint(out, line & (pixel.shift(here, -1, 0) | pixel.shift(here, 0, -1)), RIM[ramp[1]])


def draw(p: Ray) -> np.ndarray:
    seen = render(p.body, SIZE)
    layers = []
    if p.pool:  # what has run off lies on the floor for a moment
        lake = (((XX + 0.5 - p.body.at[0] + 6) / p.pool) ** 2 + ((YY + 0.5 - 89) / 5.4) ** 2 < 1 + 0.16 * steady.sin(XX * 0.4))
        img = flat(lake, DARK[1])
        pixel.paint(img, lake & ~pixel.shift(lake, 1, 1), DARK[3])
        layers.append(img)
    if p.bare is None:
        layers.append(streamers(p, seen, DARK[1] if p.look != 2 else DARK[1]))
        img = dark_body(p, seen)
        rim(img, seen, RIM)
        spots(img, p, seen)
    else:
        img = silver_body(p, seen)
        rim(img, seen, SILVER)
        if p.bare < 1:
            old = dark_body(p, seen)
            rim(old, seen, RIM)
            here = runs_off(p, seen)
            pixel.paint(img, pixel.grow(here) & seen.mask, RIM[1])
            img[here] = old[here]
            for k in range(11) if not p.pool else ():  # threads of it hang down below
                x = 7 + k * 14 + k * k * 5 % 9
                column = np.nonzero(here[:, min(x, W - 1)])[0]
                if len(column):
                    y, long, wide = column[-1], (4, 9, 14, 6, 11)[k * 3 % 5] * (0.5 + p.bare), (2, 3.4, 2.6)[k % 3]
                    end = min(y + long, 90)
                    layers.append(flat(tube(SIZE, [(x - 1, y - 3), (x, y), (x + 0.5, end - 1)], [wide + 4, wide, 1.4]) | ball(SIZE, (x + 0.5, end), 0.7 + wide * 0.36), DARK[1]))
    layers.append(img)
    out = pixel.stack(layers, LINE)
    if p.bare is None:
        lit_line(out, seen)
    eyes(out, p, seen, NIGHT if p.bare is None else MANTLE[0])
    if p.pane:
        pane(out)
    extras(out, p)
    blow(out, p)
    return out


PIECES = (((-1, 0.5), (-0.5, -0.6), (0.4, -0.4), (1, 0.6)), ((-1, 0.4), (0.2, -0.9), (0.7, 0.5)), ((-0.9, 0.1), (0, -0.7), (1, 0), (0.2, 0.6)))  # of the broken pane


def extras(out: np.ndarray, p: Ray) -> None:
    for x, y, r in p.ink:
        drop = ball(SIZE, (x, y), r) | tube(SIZE, [(x, y), (x, y - r * 2.4)], [r * 1.3, 0.8])
        img = flat(drop, DARK[2])
        pixel.paint(img, drop & ~pixel.shift(drop, 1, 1), DARK[4])
        pixel.over(out, pixel.outline(img, LINE))
    for x, y, r, left in p.rings:  # rings run over the pane from where it was struck
        far = steady.hypot((XX + 0.5 - x) * 1.25, YY + 0.5 - y)
        a = steady.arctan2(YY + 0.5 - y, XX + 0.5 - x) / math.pi * 4
        ring = (far < r) & (far >= r - 1.6) & (np.round(a % 1, 6) < left)
        pixel.paint(out, ring, SKY[3] if r > 9 else "#ffffff")
    for i, (x, y, a, r) in enumerate(p.shards):
        mask = poly(SIZE, turned([(q * r, t * r) for q, t in PIECES[i % 3]], (x, y), a))
        img = flat(mask, SKY[2])
        pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), "#ffffff")
        pixel.paint(img, mask & ~pixel.shift(mask, -1, -1), SKY[1])
        pixel.over(out, pixel.outline(img, LINE))
    sparks(out, p.glints, "star_glow")
    for x, y, size in p.motes:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if size else ():
            pixel.put(out, round(x) + dx, round(y) + dy, VIOLET[3])
        pixel.put(out, round(x), round(y), "#ffffff" if size else VIOLET[3])


# Poses ---------------------------------------------------------------------------------------------

def leaving(floor: bool) -> list[Ray]:
    """The dark has run off. It lifts itself, looks back once and glides out."""
    up = Ray(Body(at=(82, 62), yaw=-42, lift=35, left=(12, 26), right=(12, 26), size=1.12, tail=(6, 4)), look=3, eye="wide", bare=1.0, pool=44 if floor else 0,
             ink=((40, 74, 2), (116, 76, 2.4), (88, 84, 1.8)) if floor else ((40, 76, 2), (116, 78, 2.4), (90, 90, 1.8)), motes=((30, 26, 1), (134, 28, 1), (64, 14, 0)))
    away = Ray(Body(at=(64, 38), yaw=146, lift=42, roll=8, left=(4, 16), right=(8, 26), size=0.96, tail=(-10, 6)), look=3, eye="glad", bare=1.0, pool=26 if floor else 0,
               motes=((104, 62, 1), (116, 76, 0), (96, 50, 0), (126, 64, 1), (110, 86, 0), (88, 68, 1)))
    return [up, away]


def look_one() -> list[list[Ray]]:
    a = Ray(Body(at=(84, 58), yaw=-38, lift=36, roll=-4, left=(10, 24), right=(10, 24), size=1.18, tail=(8, 6)), pane=True)
    s = lambda **k: replace(a.body, **k)
    idle = [replace(a, body=s(left=(10, 20), right=(10, 20), at=(84, 61), tail=(8, 2))), replace(a, drift=18, spots=3, body=s(left=(4, 8), right=(4, 8), at=(84, 58), tail=(4, 6))),
            replace(a, drift=36, spots=2, body=s(left=(-4, -8), right=(-4, -8), at=(84, 57), tail=(0, 10))), replace(a, drift=54, spots=1, body=s(left=(2, 6), right=(2, 6), at=(84, 57), tail=(4, 6)))]
    # It turns toward us, lifts its far wing over its head and brings the tip down on the glass.
    b = replace(a, eye="low", body=s(yaw=-84, lift=32, size=1.12, tail=(0, 10)))
    t = lambda **k: replace(b.body, **k)
    attack = [replace(b, drift=20, body=t(at=(74, 63), yaw=-66, roll=-6, left=(34, 60), right=(12, 24), size=1.06)),
              replace(b, drift=50, body=t(at=(74, 58), roll=6, left=(56, -90), right=(16, 30))),
              replace(b, drift=80, body=t(at=(78, 56), roll=-8, left=(12, -54), right=(18, 36), sweep=(46, -10)), rings=((144, 79, 5, 1), (144, 79, 10, 0.8), (144, 79, 15, 0.5))),
              replace(b, drift=100, eye="calm", body=t(at=(80, 54), yaw=-60, roll=-4, left=(6, -10), right=(14, 26), sweep=(16, 0)), rings=((144, 79, 17, 0.35),))]
    hurt = [replace(a, eye="hurt", drift=30, wisps=0.6, body=s(at=(76, 62), yaw=-56, pitch=12, roll=-12, left=(18, 56), right=(18, 56), size=1.12, tail=(-16, 14)), glints=((122, 30), (134, 46), (118, 70))),
            replace(a, eye="shut", drift=40, wisps=0.8, body=s(at=(80, 60), yaw=-46, pitch=6, roll=-8, left=(14, 36), right=(12, 34), size=1.14, tail=(-8, 12)), glints=((130, 38),))]
    defeat = [replace(a, eye="wide", drift=50, bare=0.12, body=s(at=(80, 61), yaw=-50, pitch=8, left=(16, 34), right=(16, 34), size=1.12, tail=(-10, 12)), glints=((36, 28), (134, 34)), pane=False),
              replace(a, eye="shut", bare=0.62, body=s(at=(82, 50), yaw=-42, left=(-4, -20), right=(-4, -20), size=1.16, tail=(0, 10)), ink=((36, 90, 2), (120, 80, 2)), pane=False)]
    return [idle, attack, hurt, defeat + leaving(False)]


def look_two() -> list[list[Ray]]:
    a = Ray(Body(at=(80, 45), yaw=-66, pitch=80, lift=8, left=(-56, -112), right=(-56, -112), size=1.34, tail=(34, -30), long=40), look=2, face=(8.5, 6.8), turn=4)
    s = lambda **k: replace(a.body, **k)
    idle = [a, replace(a, drift=18, spots=3, body=s(left=(-53, -110), right=(-53, -110), at=(80, 44.6), tail=(36, -24))), replace(a, drift=36, spots=2, body=s(left=(-50, -108), right=(-50, -108), at=(80, 44), tail=(38, -20))),
            replace(a, drift=54, spots=1, body=s(left=(-53, -110), right=(-53, -110), at=(80, 44.4), tail=(36, -24)))]
    # The cloak flies open, and one half of it sweeps to the right.
    attack = [replace(a, eye="low", drift=20, body=s(left=(-68, -118), right=(-68, -118), at=(74, 48), pitch=88, yaw=-62)),
              replace(a, eye="wide", drift=50, body=s(left=(8, 20), right=(8, 20), at=(80, 44), pitch=74, yaw=-76, size=1.2), spots=1, turn=1),
              replace(a, eye="low", drift=80, body=s(left=(4, -36), right=(-50, -100), sweep=(16, 0), at=(66, 44), pitch=66, roll=0, yaw=-62), spots=2),
              replace(a, drift=100, body=s(left=(-34, -84), right=(-50, -104), at=(76, 45), pitch=78), spots=3)]
    hurt = [replace(a, eye="hurt", drift=30, body=s(at=(72, 47), pitch=92, left=(-36, -84), right=(-28, -76)), glints=((124, 24), (132, 46), (120, 72))),
            replace(a, eye="shut", drift=40, body=s(at=(76, 46), pitch=86, left=(-50, -104), right=(-46, -98)), glints=((124, 36),))]
    defeat = [replace(a, eye="wide", drift=50, body=s(left=(-20, -60), right=(-20, -60), at=(78, 45)), glints=((26, 30), (134, 34), (128, 70))),
              replace(a, eye="shut", look=3, face=(12.5, 11), bare=0.62, body=s(at=(82, 50), yaw=-46, pitch=8, lift=34, left=(-4, -24), right=(-4, -24), size=1.16, tail=(0, 10)), ink=((36, 90, 2), (120, 82, 2)))]
    return [idle, attack, hurt, defeat + leaving(False)]


def look_three() -> list[list[Ray]]:
    a = Ray(Body(at=(89, 69), yaw=-62, lift=31, left=(4, -14), right=(4, -14), size=1.36, sweep=(0, 8), floor=-7, tail=(-26, 2), long=44, wave=(2, 0)), look=3, eye="low", wisps=0.6,
            shards=((10, 90, 12, 4), (149, 74, 160, 4), (76, 93, 0, 3), (155, 90, 24, 3.4)))
    s = lambda **k: replace(a.body, **k)
    idle = [replace(a, gust=((36, 91, 22, 4, 1), (128, 91, 16, 3, 1))), replace(a, drift=18, spots=3, body=s(wave=(2, 90)), gust=((48, 91, 26, 4, 1), (142, 89, 20, 4, 1))),
            replace(a, drift=36, spots=2, body=s(wave=(2, 180), at=(89, 68.4)), gust=((20, 90, 14, 3, 1), (100, 92, 26, 4, 1), (152, 88, 16, 3, 1))), replace(a, drift=54, spots=1, body=s(wave=(2, 270)), gust=((28, 90, 18, 4, 1), (112, 92, 24, 4, 1)))]
    attack = [replace(a, body=s(left=(10, -56), right=(10, -56), at=(84, 70)), gust=((24, 90, 18, 3, 1),)),
              replace(a, eye="wide", drift=30, body=s(left=(24, 24), right=(24, 24), at=(86, 69), pitch=6, size=1.28), gust=((40, 88, 30, 5, 1), (110, 90, 30, 5, 1))),
              replace(a, drift=60, body=s(left=(0, -30), right=(0, -30), at=(91, 69)), gust=((52, 91, 44, 5, 1), (120, 91, 40, 6, 1), (150, 80, 34, 7, 1), (146, 34, 36, 5, -1), (34, 50, 30, 5, -1), (152, 56, 20, 4, -1))),
              replace(a, drift=80, body=s(left=(2, -20), right=(2, -20)), gust=((70, 91, 30, 4, 1), (146, 90, 30, 4, 1), (152, 46, 20, 4, -1)))]
    hurt = [replace(a, eye="hurt", drift=20, body=s(at=(84, 68), yaw=-66, pitch=8, left=(12, 14), right=(12, 14), size=1.3), glints=((126, 30), (142, 50), (108, 22))), replace(a, eye="shut", drift=30, body=s(at=(87, 67), pitch=4, left=(8, 0), right=(8, 0)), glints=((134, 40),))]
    defeat = [replace(a, eye="wide", drift=40, bare=0.12, body=s(at=(84, 68), pitch=8, left=(18, 22), right=(18, 22), size=1.28), glints=((30, 30), (128, 28), (146, 56))),
              replace(a, eye="shut", bare=0.62, body=s(at=(87, 67), left=(4, -10), right=(4, -10), size=1.32), pool=72)]
    return [idle, attack, hurt, defeat + leaving(True)]


# On the map ----------------------------------------------------------------------------------------

def small(b: Body, **k) -> np.ndarray:
    """The same ray as small as the map needs it, in the middle of a frame of 48x48."""
    return draw(Ray(b, **k))[H // 2 - 24:H // 2 + 24, W // 2 - 24:W // 2 + 24]


def field() -> list[list[np.ndarray]]:
    b = Body(at=(82, 50), yaw=-40, lift=40, roll=-4, size=0.41, tail=(8, 6), long=36)
    beat = ((8, 18), (3, 6), (-3, -6), (2, 5))
    idle = [small(replace(b, left=q, right=q, at=(82, 51 - (0, 0.6, 1.4, 0.8)[i])), drift=18 * i, spots=(4 - i) % 4) for i, q in enumerate(beat)]
    freed = [small(replace(b, left=q, right=q, at=(82, 51 - (0, 0.6, 1.4, 0.8)[i])), bare=1.0, look=3, motes=(((64, 32, 1), (98, 60, 0)), ((65, 31, 0), (97, 62, 1)), ((96, 64, 0), (66, 66, 1)), ((67, 67, 0), (64, 33, 0)))[i]) for i, q in enumerate(beat)]
    return [idle, freed]


SHADOW = (48, 16)


def shadow() -> np.ndarray:
    """What falls on whoever it will strike: a ray on the ground, with a soft rim that shows on dark floors too."""
    seen = render(Body(at=(24, 6.4), yaw=-90, lift=36, left=(0, 0), right=(0, 0), size=0.3, sweep=(8, 8), long=4), SHADOW)
    m = seen.mask
    yy, xx = grids(SHADOW)
    img = pixel.new(*SHADOW)
    ring = pixel.grow(m, corners=True)
    pixel.paint(img, pixel.grow(ring) & ((xx + yy) % 2 == 0), RIM[1])
    pixel.paint(img, ring, RIM[2])
    pixel.paint(img, m, DARK[2])
    pixel.paint(img, m & pixel.shift(m, 1, 1) & pixel.shift(m, -1, -1), DARK[1])
    return img


def main() -> None:
    rows = [[draw(p) for p in row] for look in (look_one(), look_two(), look_three()) for row in look]
    for name, sheet, frame in (("boss_gloam_ray", rows, {"frame": [W, H]}), ("field_boss_gloam_ray", field(), {"frame": [48, 48], "states": ["idle", "freed"]})):
        pixel.save(pixel.sheet(sheet, 4), f"enemies/{name}.png")
        (pixel.ASSETS / f"enemies/{name}.json").write_text(json.dumps(frame) + "\n")
    pixel.save(shadow(), "enemies/boss_gloam_ray_shadow.png")


if __name__ == "__main__":
    main()
