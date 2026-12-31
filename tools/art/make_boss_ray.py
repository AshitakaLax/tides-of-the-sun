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
    "calm": (".KKKKKK.\nKKKKKKKK\nKGGKKGGK\nKLWKKGGK\n.KLKKGK.\n..KKKK..", ".KKKKK.\nKKKKKKK\nKGKKGGK\nKWKKGGK\n.KKKGK.\n..KKK.."),
    "low": ("........\n.KKKKKK.\nKKKKKKKK\nKGGKKGGK\n.KLKKGK.\n..KKKK..", ".......\n.KKKKK.\nKKKKKKK\nKGKKGGK\n.KKKGK.\n..KKK.."),
    "wide": ("..KKKK..\n.KLLGGK.\nKLWKKGGK\nKLKKKGGK\n.KLGGGK.\n..KKKK..", "..KKK..\n.KLGGK.\nKWKKGGK\nKLKKGGK\n.KGGGK.\n..KKK.."),
    "shut": ("........\n........\nKK....KK\n.KKKKKK.\n..GGGG..\n........", ".......\n.......\nKK...KK\n.KKKKK.\n..GGG..\n......."),
    "hurt": (".KK.....\n..KKK...\n...KKKK.\n...KKKK.\n..KKK...\n.KK.....", ".....KK\n...KKK.\n.KKKK..\n.KKKK..\n...KKK.\n.....KK"),
    "glad": ("........\n..KKKK..\n.KKKKKK.\nKK....KK\n........\n........", ".......\n..KKK..\n.KKKKK.\nKK...KK\n.......\n......."),
}


@dataclass
class Ray:
    body: Body
    look: int = 1
    eye: str = "calm"
    face: Point = (12.5, 11)  # where its eyes are: forward and to the side
    drift: float = 0  # how far the storm on its back has turned, in degrees
    spots: int = 0  # which spots are bright at the moment
    wisps: float = 1
    pane: bool = False
    bare: float | None = None  # how much of the dark has run off, from the top down; None: it is whole
    pool: float = 0  # what lies below it then: half its width
    ink: tuple[tuple[float, float, float], ...] = ()  # drops of the dark
    rings: tuple[tuple[float, float, float, float], ...] = ()  # on the pane: x, y, radius, how much of the ring is left
    gust: tuple[tuple[Point, ...], ...] = ()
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
            if not shown[0]:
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
        if p.look == 2 or away - near < 8:
            pixel.grid(img, math.floor(x - len(rows.split("\n")[0]) / 2 + 0.5), math.floor(y - 2.5), rows, ink)


def streamers(p: Ray, seen: Seen, color: str) -> np.ndarray:
    """Long shreds of cloud that trail behind its wings."""
    img = pixel.new(W, H)
    b = p.body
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


def wind(points: tuple[Point, ...]) -> np.ndarray:
    """One line of a gust: thin, and rolled up at its end."""
    line, wide = smooth(list(points), [0.8, *[2.2] * (len(points) - 2), 0.8])
    return tube(SIZE, line, wide)


def runs_off(p: Ray, seen: Seen) -> np.ndarray:
    """Where the dark still is: it slides down in long drops."""
    m = seen.mask
    top = np.where(m.any(axis=0), m.argmax(axis=0), H)
    low = np.where(m.any(axis=0), H - 1 - m[::-1].argmax(axis=0), 0)
    x = np.arange(W)
    drip = np.maximum(steady.sin(x * 0.55) + 0.6 * steady.sin(x * 0.23 + 1), 0) ** 2 * 5
    cut = np.round(top + (low - top) * p.bare + 2 * steady.sin(x * 0.31) - drip + 3, 6)
    return m & (YY > cut[None, :])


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
            for x in range(6, W, 11):  # threads of it hang down below
                column = np.nonzero(here[:, x])[0]
                if len(column):
                    y, long = column[-1], 5 + x * 7 % 9
                    layers.append(flat(tube(SIZE, [(x + 0.5, y - 2), (x + 0.5, min(y + long, 90))], [4, 1.6]) | ball(SIZE, (x + 0.5, min(y + long, 90)), 1.7), DARK[1]))
    layers.append(img)
    out = pixel.stack(layers, LINE)
    eyes(out, p, seen, NIGHT if p.bare is None else MANTLE[0])
    if p.pane:
        pane(out)
    extras(out, p)
    return out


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
    for line in p.gust:
        mask = wind(line)
        pixel.paint(out, pixel.grow(mask) & ~mask & (out[..., 3] == 0), DARK[0])
        pixel.paint(out, mask, SKY[4])
        pixel.paint(out, mask & ~pixel.shift(mask, 0, 1) & pixel.shift(mask, 0, -1), "#ffffff")
    for x, y, a, r in p.shards:
        mask = poly(SIZE, turned([(-r, r * 0.5), (r * 0.2, -r), (r, r * 0.6)], (x, y), a))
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
    up = Ray(Body(at=(84, 50), yaw=-40, lift=38, left=(20, 40), right=(20, 40), size=1.25, tail=(6, 4)), look=3, eye="wide", bare=1.0, pool=44 if floor else 0,
             ink=((40, 70, 2), (118, 66, 2.4), (88, 80, 1.8)) if floor else ((40, 72, 2), (118, 70, 2.4), (90, 86, 1.8)), motes=((30, 30, 1), (128, 28, 1), (60, 12, 0)))
    away = Ray(Body(at=(66, 32), yaw=146, lift=42, roll=8, left=(8, 26), right=(8, 26), size=0.96, tail=(-10, 6)), look=3, eye="glad", bare=1.0, pool=26 if floor else 0,
               motes=((104, 60, 1), (116, 74, 0), (94, 46, 0), (126, 62, 1), (110, 84, 0), (86, 66, 1)))
    return [up, away]


def look_one() -> list[list[Ray]]:
    a = Ray(Body(at=(88, 52), yaw=-34, lift=38, roll=-6, left=(10, 26), right=(10, 26), size=1.22, tail=(8, 6)), pane=True)
    s = lambda **k: replace(a.body, **k)
    idle = [replace(a, body=s(left=(14, 30), right=(14, 30), at=(88, 54), tail=(8, 2))), replace(a, drift=18, spots=3, body=s(left=(4, 10), right=(4, 10), at=(88, 52), tail=(4, 6))),
            replace(a, drift=36, spots=2, body=s(left=(-8, -14), right=(-8, -14), at=(88, 50), tail=(0, 10))), replace(a, drift=54, spots=1, body=s(left=(2, 8), right=(2, 8), at=(88, 51), tail=(4, 6)))]
    attack = [replace(a, eye="low", drift=20, body=s(at=(70, 48), yaw=-50, roll=-26, left=(20, 40), right=(24, 50), sweep=(0, -10), tail=(0, 14))),
              replace(a, eye="low", drift=50, body=s(at=(78, 42), yaw=-20, roll=26, left=(24, 46), right=(-6, -20), sweep=(0, 26), tail=(12, 0))),
              replace(a, eye="low", drift=80, body=s(at=(86, 38), yaw=-6, roll=34, left=(20, 40), right=(-10, -16), sweep=(0, 58), tail=(16, -4)), rings=((128, 80, 7, 1), (128, 80, 13, 0.8), (128, 80, 19, 0.45))),
              replace(a, drift=100, body=s(at=(86, 46), yaw=-24, roll=8, left=(12, 20), right=(2, 4), sweep=(0, 14)), rings=((128, 80, 22, 0.3),))]
    hurt = [replace(a, eye="hurt", drift=30, wisps=0.6, body=s(at=(78, 54), yaw=-48, pitch=14, roll=-16, left=(26, 70), right=(20, 60), tail=(-16, 14)), glints=((122, 30), (132, 48), (112, 74))),
            replace(a, eye="shut", drift=40, wisps=0.8, body=s(at=(82, 53), yaw=-42, pitch=6, roll=-10, left=(16, 44), right=(12, 34), tail=(-8, 12)), glints=((128, 40),))]
    defeat = [replace(a, eye="wide", drift=50, bare=0.12, body=s(at=(82, 50), yaw=-44, pitch=10, left=(24, 54), right=(20, 44), tail=(-10, 12)), glints=((40, 30), (128, 34))),
              replace(a, eye="shut", bare=0.62, body=s(at=(84, 48), yaw=-38, left=(-6, -26), right=(-6, -26), tail=(0, 10)), ink=((36, 88, 2), (70, 86, 2.4), (118, 78, 2)))]
    return [idle, attack, hurt, [replace(q, pane=False) if q.bare else q for q in defeat] + leaving(False)]


def look_two() -> list[list[Ray]]:
    a = Ray(Body(at=(82, 45), yaw=-64, pitch=80, lift=8, left=(-56, -112), right=(-56, -112), size=1.34, tail=(34, -30), long=40), look=2, face=(8.5, 6.6))
    s = lambda **k: replace(a.body, **k)
    idle = [a, replace(a, drift=18, spots=3, body=s(left=(-53, -110), right=(-53, -110), at=(82, 44.6), tail=(36, -24))), replace(a, drift=36, spots=2, body=s(left=(-50, -108), right=(-50, -108), at=(82, 44), tail=(38, -20))),
            replace(a, drift=54, spots=1, body=s(left=(-53, -110), right=(-53, -110), at=(82, 44.4), tail=(36, -24)))]
    attack = [replace(a, eye="low", drift=20, body=s(left=(-70, -120), right=(-70, -120), at=(76, 48), pitch=86, yaw=-60)),
              replace(a, eye="wide", drift=50, body=s(left=(10, 30), right=(10, 30), at=(80, 44), pitch=72, yaw=-72), spots=1),
              replace(a, eye="low", drift=80, body=s(left=(-10, -40), right=(-30, -40), sweep=(0, 40), at=(76, 44), pitch=60, yaw=-40), spots=2),
              replace(a, drift=100, body=s(left=(-40, -90), right=(-40, -90), at=(80, 45), pitch=76), spots=3)]
    hurt = [replace(a, eye="hurt", drift=30, body=s(at=(74, 46), pitch=94, roll=0, left=(-40, -90), right=(-30, -80)), glints=((124, 24), (130, 46), (118, 66))),
            replace(a, eye="shut", drift=40, body=s(at=(78, 46), pitch=86, left=(-52, -106), right=(-48, -100)), glints=((122, 36),))]
    defeat = [replace(a, eye="wide", drift=50, body=s(left=(-20, -60), right=(-20, -60), at=(80, 45)), glints=((40, 30), (128, 34), (120, 70))),
              replace(a, eye="shut", look=3, face=(12.5, 11), bare=0.6, body=s(at=(82, 48), yaw=-44, pitch=30, lift=30, left=(-6, -40), right=(-6, -40), size=1.22, tail=(0, 10)), ink=((36, 88, 2), (70, 86, 2.4), (118, 78, 2)))]
    return [idle, attack, hurt, defeat + leaving(False)]


def look_three() -> list[list[Ray]]:
    a = Ray(Body(at=(88, 68), yaw=-54, lift=26, left=(6, -14), right=(6, -14), size=1.5, floor=-7, tail=(24, 6), wave=(2, 0)), look=3, eye="low", wisps=0.6,
            shards=((18, 90, 20, 3), (136, 88, 160, 3.4), (60, 92, 80, 2.6), (148, 80, 40, 2.2)))
    s = lambda **k: replace(a.body, **k)
    blow = [((20, 84), (34, 80), (46, 84), (44, 90), (38, 88)), ((104, 86), (122, 80), (136, 84), (134, 90), (128, 88))]
    idle = [replace(a, gust=(tuple(blow[0]),)), replace(a, drift=18, spots=3, body=s(wave=(2, 90))), replace(a, drift=36, spots=2, body=s(wave=(2, 180), at=(88, 67.4)), gust=(tuple(blow[1]),)), replace(a, drift=54, spots=1, body=s(wave=(2, 270)))]
    attack = [replace(a, body=s(left=(10, -60), right=(10, -60), at=(80, 70))), replace(a, eye="wide", drift=30, body=s(left=(36, 30), right=(36, 30), at=(84, 66), pitch=8)),
              replace(a, drift=60, body=s(left=(0, -30), right=(0, -30), at=(90, 69)), gust=(((8, 70), (20, 60), (34, 62), (34, 70), (28, 68)), ((110, 88), (130, 78), (148, 82), (146, 90), (139, 88)), ((120, 70), (138, 60), (154, 64), (152, 72), (146, 70)))),
              replace(a, drift=80, body=s(left=(4, -20), right=(4, -20)), gust=(((130, 84), (144, 76), (156, 80), (154, 86), (149, 84)),))]
    hurt = [replace(a, eye="hurt", drift=20, body=s(at=(82, 68), yaw=-60, pitch=10, left=(16, 20), right=(16, 20)), glints=((126, 34), (140, 52), (110, 26))), replace(a, eye="shut", drift=30, body=s(at=(85, 68), pitch=4, left=(10, 0), right=(10, 0)), glints=((132, 42),))]
    defeat = [replace(a, eye="wide", drift=40, bare=0.1, body=s(at=(82, 66), pitch=12, left=(26, 30), right=(26, 30)), glints=((30, 30), (128, 34), (140, 60))),
              replace(a, eye="shut", bare=0.62, body=s(at=(84, 66), left=(4, -10), right=(4, -10)), pool=66)]
    return [idle, attack, hurt, defeat + leaving(True)]


def main() -> None:
    rows = [[draw(p) for p in row] for look in (look_one(), look_two(), look_three()) for row in look]
    pixel.save(pixel.sheet(rows, 4), "enemies/boss_gloam_ray.png")
    (pixel.ASSETS / "enemies/boss_gloam_ray.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
