"""The things that stand in the sea cave and the spring cave: dripstone, crystals, moss, snails, the
turtle, and what the Tidewrights built there. `make_tiles_cave.py` puts them on the tile sheet."""

from __future__ import annotations

import math

import numpy as np

import make_tiles_verbena as cay
import palette
import pixel
from rig import Rig
from tiles import T

RAMP, LINE, mix = palette.RAMPS, palette.LINE_OF, palette.mix
STONE, TOP, FLOOR, POOL, MOSS = (RAMP[n] for n in ("cave", "cave_top", "cave_floor", "cave_pool", "moss"))


# Shapes --------------------------------------------------------------------------------------------

def ellipse(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w]
    return ((xx + 0.5 - cx) / rx) ** 2 + ((yy + 0.5 - cy) / ry) ** 2 <= 1


def shadow(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return cay.shadow(img, cx, cy, rx, ry)


def dripstone(w: int, h: int, spikes: list[tuple[float, float, float, float]]) -> np.ndarray:
    """Stalagmites, the back ones first: middle, foot, height and width of each. Rings of old water
    marks run round them, and the tip is wet."""
    f = Rig(w, h)
    layers = []
    for cx, foot, tall, broad in spikes:
        points = [(cx - broad / 2, foot - 1.4), (cx - broad * 0.36, foot - tall * 0.3), (cx - broad * 0.2, foot - tall * 0.7), (cx - 0.9, foot - tall), (cx + 0.7, foot - tall),
                  (cx + broad * 0.22, foot - tall * 0.66), (cx + broad * 0.38, foot - tall * 0.28), (cx + broad / 2, foot - 1.4), (cx + broad * 0.3, foot), (cx - broad * 0.3, foot)]
        mask = pixel.poly(w, h, points)
        yy, xx = np.mgrid[0:h, 0:w]
        half = np.maximum(mask.sum(axis=1), 1)[:, None] / 2
        side = (xx + 0.5 - cx) / half
        img = pixel.new(w, h)
        pixel.paint(img, mask, STONE[2])
        pixel.paint(img, mask & (side < -0.25), STONE[3])
        pixel.paint(img, mask & (side < -0.55) & (yy < foot - tall * 0.35), STONE[4])
        pixel.paint(img, mask & (side > 0.4), STONE[1])
        ring = (yy + np.round(np.abs(side) * -1.5).astype(int) + int(cx)) % 5 == 0
        pixel.paint(img, mask & ring & (yy > foot - tall * 0.72) & (side > -0.4), STONE[1])
        layers.append(f.layer(img))
    return pixel.stack(layers, LINE)


def prism(img: np.ndarray, cx: float, foot: float, tall: float, broad: float, lean: float, ramp: list[str]) -> np.ndarray:
    """One crystal with three visible faces and a cut tip."""
    h, w = img.shape[:2]
    top, side = foot - tall, broad / 2
    neck = top + broad * 0.75

    def at(x: float, y: float) -> tuple[float, float]:
        return cx + x + lean * (foot - y) / tall, y

    whole = pixel.poly(w, h, [at(-side, foot - 1), at(-side, neck), at(-0.2, top), at(side, neck), at(side, foot - 1), at(0, foot)])
    left = pixel.poly(w, h, [at(-side, foot - 1), at(-side, neck), at(-0.2, top), at(-side * 0.25, neck + 1), at(-side * 0.25, foot)])
    right = pixel.poly(w, h, [at(side * 0.35, foot), at(side * 0.35, neck + 1), at(-0.2, top), at(side, neck), at(side, foot - 1)])
    layer = pixel.new(w, h)
    pixel.paint(layer, whole, ramp[2])
    pixel.paint(layer, left & whole, ramp[3])
    pixel.paint(layer, right & whole, ramp[1])
    x, y = at(-side * 0.55, neck + 1)
    for i in range(max(int(tall * 0.3), 1)):
        pixel.put(layer, int(x - lean * i / tall), int(y + i), ramp[4])
    return layer


def crystals(w: int, h: int, spikes: list[tuple[float, float, float, float, float]], ramp: str) -> np.ndarray:
    f = Rig(w, h)
    blank = pixel.new(w, h)
    out = pixel.stack([f.layer(prism(blank, *s, RAMP[ramp])) for s in spikes], LINE)
    return shadow(out, w / 2 + 1, h - 2, w * 0.46, 2)


# Small things --------------------------------------------------------------------------------------

MOSS_LIT = ["""
................
......g4........
..g4..44...g4...
..44...2...44...
...2...2..3.2...
...2.33433332...
..2.3344433332..
...344433333321.
..34433332333221
..33332233322221
.133322223222211
.012222112221110
..0111111111110.
....00000000....
""", """
......44........
.g4..4gg4..g4...
.44...44...44...
..2....2....2...
..2....2..3.2...
...2.34443332...
..2.3444443332..
...344443333321.
..34443333333221
..33333233332221
.133322223222211
.012222112221110
..0111111111110.
....00000000....
"""]
MOSS_DARK = """
................
................
................
................
................
................
.......22..2....
....2233322.32..
...2333222233221
.1123222112222.1
.1.122111122221.
.10111111111110.
..0011000110100.
....00000000....
"""


def moss(lit: bool, frame: int) -> np.ndarray:
    ramp = MOSS if lit else RAMP["moss_dark"]
    ink = {str(i): c for i, c in enumerate(ramp)} | {"g": ramp[-1]}
    img = cay.small(MOSS_LIT[frame % 2] if lit else MOSS_DARK, ink, dy=1)
    if lit:  # its light on the wet floor
        yy, xx = np.mgrid[0:T, 0:T]
        reach = ellipse(T, T, 8, 11, 7.8 + frame % 2, 6 + frame % 2)
        pixel.paint(img, reach & (img[..., 3] == 0) & ((xx + yy) % 2 == 0), mix(FLOOR[3], MOSS[3], 0.55))
    return img


CHIP = RAMP["cyan"]
LANTERN = """
................
.....aaaaa......
...aabAbAbaa....
..abAbbAbbAba...
.abAbbbAbbbAba..
.abbAbbgbbAbba..
.aabbAgggAbbaa..
..aaggGGGggaa...
...agGWWWGga....
...aagGGGgaa....
....aaaaaaa.....
......sss.......
.....rSSsr......
....rSSssss.....
...rrrrrrrrr....
"""


def shell_lantern(frame: int) -> np.ndarray:
    """A scallop that holds a warm light: the place to rest and save."""
    p, a = RAMP["coral_pink"], RAMP["amber"]
    ink = {"a": p[1], "b": "#ffd9c0", "A": p[3], "g": a[2], "G": a[3], "W": a[4], "s": STONE[2], "S": STONE[4], "r": STONE[1]}
    img = cay.small(LANTERN, ink, dy=0)
    yy, xx = np.mgrid[0:T, 0:T]
    if frame:
        pixel.put(img, 6, 6, a[4] if frame == 2 else a[3])
        pixel.put(img, 8, 6, a[4])
        pixel.put(img, 7, 5, a[3])
    ring = ellipse(T, T, 7.5, 9, (7.6, 8.4, 9, 8.4)[frame], (7, 7.8, 8.4, 7.8)[frame]) & (img[..., 3] == 0)
    pixel.paint(img, ring & ((xx + yy) % 2 == 0) & (yy > 8), a[4])
    return img


SLAB = """
.44444444444444.
4333333333333332
4333333333333332
1111111111111111
3222222222222221
322221.gg.122221
32221.2gg2.12221
3221.2dddd2.1221
322.2dAAAAd2.221
322gg.AWWA.gg221
322.2dAAAAd2.221
3221.2dddd2.1221
32221.2gg2.12221
322221.gg.122221
3222222gg2222221
1111111gg1111110
"""


def slab() -> np.ndarray:
    """A stone door. A groove runs from the ground to the carved sun: light has to flow into it."""
    r = RAMP["rock"]
    ink = {str(i): c for i, c in enumerate(r)} | {"g": r[0], "d": r[1], "A": RAMP["brass"][2], "W": RAMP["brass"][3]}
    img = pixel.new(T, T)
    pixel.rect(img, 0, 0, T, T, r[2])
    pixel.grid(img, 0, 0, SLAB, ink)
    pixel.rect(img, 0, 0, 1, 1, r[0])
    pixel.rect(img, 15, 0, 1, T, r[0])
    pixel.rect(img, 0, 15, T, 1, r[0])
    pixel.rect(img, 7, 14, 2, 2, r[0])
    return img


def healing_pool(frame: int) -> np.ndarray:
    """A spring in a ring of pale stones. Small lights rise from it."""
    img = pixel.new(32, T)
    c = RAMP["cyan"]
    yy, xx = np.mgrid[0:T, 0:32]
    pixel.paint(img, ellipse(32, T, 16, 8.5, 15, 6.6), STONE[2])
    angle = np.degrees(np.arctan2((yy - 8) * 2.2, xx - 15.5)) % 360
    ring = img[..., 3] > 0
    pixel.paint(img, ring & (yy < 8), STONE[3])
    pixel.paint(img, ring & ~pixel.shift(ring, 0, 1), STONE[4])
    pixel.paint(img, ring & ~pixel.shift(ring, 0, -2), STONE[1])
    pixel.paint(img, ring & (angle % 24 < 4), STONE[1])
    hole = ellipse(32, T, 16, 8, 11.6, 4.4)
    pixel.paint(img, hole, STONE[0])
    pool = ellipse(32, T, 16, 8.6, 11, 3.7) & hole
    pixel.paint(img, pool, c[2])
    pixel.paint(img, pool & (yy > 9), c[1])
    pixel.paint(img, ellipse(32, T, 16, 8.4, 6 + frame % 2, 2) & pool, c[3])
    for x, y, n in ((8 + frame, 8, 3), (19 - frame, 10, 4), (22, 7, 2)):
        pixel.rect(img, x, y, n, 1, c[3])
    out = pixel.outline(img, LINE)
    for i, (x, y) in enumerate(((11, 7), (17, 5), (21, 8))):
        rise = (frame + i) % 4
        pixel.put(out, x, y - rise, c[4])
        if rise == 1:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                pixel.put(out, x + dx, y - rise + dy, c[3])
    return out


def dig_spot(dug: bool) -> np.ndarray:
    ink = {"0": "#4d5a58", "1": FLOOR[1], "2": mix(FLOOR[2], RAMP["wet_sand"][3], 0.5), "3": RAMP["sand"][3]}
    return cay.small(cay.DIG_DUG if dug else cay.DIG_COVERED, ink, dy=2, line=False)


# Snails and other animals --------------------------------------------------------------------------

def spiral(img: np.ndarray, cx: float, cy: float, rx: float, ry: float, shell: list[str], groove: str, turns: float = 2.0, flip: int = 1) -> None:
    """A flat snail shell from above: broad enough to stand on, lit on the top left."""
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx + 0.5 - cx) / rx, (yy + 0.5 - cy) / ry
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx * flip) / (2 * np.pi)
    body = r <= 1
    pixel.paint(img, body, shell[2])
    pixel.paint(img, body & (dx + dy < -0.55), shell[3])
    pixel.paint(img, body & (dx + dy > 0.7), shell[1])
    pixel.paint(img, body & ((r * turns + a + 0.12) % 1 < 0.24) & (r < 0.9) & (r > 0.12), groove)
    pixel.paint(img, body & (r > 0.8) & (dx + dy < -0.9), shell[4] if len(shell) > 4 else shell[3])


def snail(across: bool, frame: int, long: int = 32) -> np.ndarray:
    """A stepping snail in the water: a broad foot, a flat shell to stand on and two eyes on stalks."""
    body, shell = RAMP["coral_pink"], RAMP["cream"] + ["#ffffff"]
    w, h = (long, T) if across else (T, long)
    f = Rig(w, h)
    sway = (0, 1, 1, 0)[frame % 4]
    if across:
        foot = f.limb_mask([(3, 11), (12, 10), (22, 10), (27, 9)], [2.5, 9, 10, 8])
        cx, cy, rx, ry = 12.5, 7, 9.4, 6.2
        eyes = ((23 + sway, 2), (27 + sway, 3))
    else:
        foot = f.limb_mask([(8, 3), (8, long * 0.3), (8, long * 0.62), (8, long - 6)], [4, 12, 12, 11])
        cx, cy, rx, ry = 8, 10.6 if long > 24 else 7.6, 7, 8.6 if long > 24 else 6
        eyes = ((3, long - 12 + sway), (11, long - 12 + sway))
    img = f.tone(foot, body)
    pixel.paint(img, foot & ~pixel.shift(foot, 0, -2), body[1])
    stalks = pixel.new(w, h)
    for x, y in eyes:
        pixel.rect(stalks, x + (0 if across or x > 8 else 1), y + 2, 1, 4, body[3])
        pixel.rect(stalks, x, y, 2, 2, "#ffffff")
        pixel.put(stalks, x + (across or x < 8), y + 1, RAMP["eye"][0])
    if across:
        pixel.put(img, 28, 10, body[0])
    else:
        pixel.rect(img, 7, long - 4, 2, 1, body[0])
        pixel.put(img, 6, long - 5, body[0])
        pixel.put(img, 9, long - 5, body[0])
    top = pixel.new(w, h)
    spiral(top, cx, cy + 1.5, rx, ry, [shell[0], shell[1], shell[1], shell[1]], shell[1])
    spiral(top, cx, cy, rx, ry, shell, RAMP["roof"][2], 1.9)
    return pixel.stack([f.layer(img), f.layer(top), f.layer(stalks)], LINE | {pixel.rgb("#ffffff"): body[0]})


def afloat(img: np.ndarray, frame: int) -> np.ndarray:
    """Water around something that stands in the pool: a ring that comes and goes."""
    solid = img[..., 3] > 0
    ring = pixel.grow(solid, True) & ~solid
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    pixel.paint(img, ring & ((xx + yy * 2 + frame * 2) % 8 < 6), POOL[3])
    pixel.paint(img, ring & pixel.shift(solid, 0, 1) & ((xx * 3 + frame * 2) % 8 < 5), POOL[4])
    return img


def snails_across(frame: int) -> np.ndarray:
    """Three snails nose to tail, a bridge six tiles long."""
    out = pixel.new(96, T)
    for i in range(3):
        pixel.over(out, snail(True, frame + i), i * 32, 0)
    return afloat(out, frame)


def snails_down(frame: int) -> np.ndarray:
    out = pixel.new(T, 48)
    for i in range(2):
        pixel.over(out, snail(False, frame + i, 24), 0, i * 24)
    return afloat(out, frame)


def snail_asleep(frame: int) -> np.ndarray:
    """Shut up in its shell, dull and low in the water: not a step to trust."""
    img = pixel.new(T, T)
    dull = [mix(c, POOL[1], 0.25) for c in RAMP["driftwood"]]
    spiral(img, 8, 8, 5.6, 4.6, dull, dull[0], 1.7)
    out = pixel.outline(img, LINE, RAMP["driftwood"][0])
    pixel.rect(out, 2, 11, 12, 5, POOL[2])
    pixel.rect(out, 2, 11, 12, 1, POOL[3])
    pixel.rect(out, 4 + frame % 2, 13, 5, 1, POOL[3])
    out[12:, :2] = 0
    for x, y in ((2, 12), (13, 12), (2, 13), (13, 13), (2, 14), (3, 14), (12, 14), (13, 14), (2, 15), (3, 15), (4, 15), (11, 15), (12, 15), (13, 15), (5, 15), (10, 15)):
        out[y, x] = 0
    return out


def turtle(frame: int) -> np.ndarray:
    """The big sea turtle of the spring pool, resting on her flippers. She blinks and breathes."""
    f = Rig(48, 32)
    skin = "turtle"
    lift = (0, 0, 1, 1)[frame]
    layers = [f.limb([(35, 23), (42, 27), (45, 28.5)], [6, 5, 3], skin), f.limb([(26, 18), (36, 12), (41, 10)], [6, 5, 3], skin)]
    shell = pixel.new(48, 32)
    g = RAMP["turtle_shell"]
    yy, xx = np.mgrid[0:32, 0:48]
    dome = ellipse(48, 32, 27, 17 - lift, 16.5, 11.6) & (yy < 25)
    pixel.paint(shell, ellipse(48, 32, 27, 19.5 - lift * 0.5, 17.5, 8.6), g[4])
    pixel.paint(shell, dome, g[2])
    pixel.paint(shell, dome & ((xx - 27) / 16.5 + (yy - 17 + lift) / 11.6 < -0.62), g[3])
    pixel.paint(shell, dome & ((xx - 27) / 16.5 + (yy - 17 + lift) / 11.6 > 0.66), g[1])
    # Plates: a row of three across the back, and four around them.
    plates = [(18.5, 13.5), (27, 11), (35.5, 14.5), (14, 19.5), (22.5, 20.5), (32, 21), (40, 20.5), (22, 6), (32, 6.5)]
    away = np.array([(xx + 0.5 - x) ** 2 + (1.25 * (yy + 0.5 - y + lift)) ** 2 for x, y in plates])
    plate = away.argmin(axis=0)
    seam = dome & ((plate != np.roll(plate, -1, axis=1)) | (plate != np.roll(plate, -1, axis=0)))
    pixel.paint(shell, dome & (pixel.shift(seam, 1, 1)) & ~seam, g[3])
    pixel.paint(shell, seam, g[0])
    layers.append(f.layer(shell))
    layers += [f.limb([(18, 23), (12, 28), (5, 29.5)], [7, 6, 3.4], skin), f.limb([(27, 26), (28, 29.5), (24, 30)], [5, 4, 3], skin)]
    y = 13 + lift
    head = f.tone(f.limb_mask([(14, y + 5), (9, y + 2), (7, y + 1.4)], [7.4, 9.4, 8.6]), RAMP[skin])
    for x, dy in ((11, -2), (13, 0), (9, -2), (12, 4), (14, 3)):
        pixel.put(head, x, y + dy, RAMP[skin][1])
    closed = frame == 3
    pixel.rect(head, 6, int(y + (1 if closed else 0)), 2, 1 if closed else 2, RAMP["eye"][0])
    if not closed:
        pixel.put(head, 6, y, "#ffffff")
    pixel.rect(head, 3, y + 4, 4, 1, RAMP[skin][1])
    pixel.put(head, 7, y + 3, RAMP[skin][1])
    layers.append(f.layer(head))
    out = pixel.stack(layers, LINE)
    return shadow(out, 26, 28.6, 20, 3)


SHELL_BOT = """
................
......3333......
....33222233....
...3222111221...
..322133331221..
..321322221321..
.32132211321321.
.32132132221321.
.32132211113221.
.32113333332210.
.bbbbbbbbbbbbbb.
.tkkkkkttttmttt.
..kgGkkktttttt..
...kkk.tttttt...
..s..s...s..s...
.ss..s...s..ss..
"""


def shell_bot(frame: int) -> np.ndarray:
    """One of Bastian's garden robots: a terracotta snail shell on a tin body, one round eye, four short legs."""
    b, s = RAMP["brass"], RAMP["steel"]
    ink = {str(i): c for i, c in enumerate(RAMP["roof"])} | {"b": b[2], "t": s[2], "m": s[1], "k": RAMP["cyan"][0], "g": RAMP["cyan"][3] if frame % 4 != 3 else RAMP["cyan"][1], "G": RAMP["cyan"][2], "s": s[1]}
    return cay.small(SHELL_BOT, ink, dy=0)


# What the Tidewrights built ------------------------------------------------------------------------

BUILT = RAMP["rock"]
CURL = """
...bbb...
..b...b..
.b..b..b.
.b.b.b.b.
b..b...b.
b...bbb..
"""


def big_sun(img: np.ndarray, cx: float, cy: float, r: float, squash: float, dark: str, lit: str, heart: list[str]) -> None:
    """A carved sun: a ring, eight rays and a small inlaid heart."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    dx, dy = xx + 0.5 - cx, (yy + 0.5 - cy) / squash
    d, a = np.hypot(dx, dy), np.degrees(np.arctan2(dy, dx)) % 45
    ray = (d > r * 0.72) & (d < r) & ((a < 11) | (a > 34))
    pixel.paint(img, pixel.shift(ray, 1, 1), lit)
    pixel.paint(img, ray, dark)
    pixel.paint(img, (d < r * 0.6) & (d >= r * 0.42), dark)
    pixel.paint(img, d < r * 0.42, heart[2])
    pixel.paint(img, (d < r * 0.42) & (dx + dy < -r * 0.1), heart[3])


def rubble(img: np.ndarray, mask: np.ndarray, points: list[tuple[float, float]], ramp: list[str], tall: float = 1.3) -> None:
    """Natural rock in rounded blocks around the given middles, lit from the top left."""
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    away = np.array([(xx + 0.25 * (yy - y) - x) ** 2 + (tall * (yy - y)) ** 2 for x, y in points])
    block = np.where(mask, away.argmin(axis=0) + 1, 0)

    def other(dx: int, dy: int) -> np.ndarray:
        return mask & (np.roll(block, (-dy, -dx), axis=(0, 1)) != block)

    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, other(2, 0) | other(0, 2), mix(ramp[1], ramp[2], 0.45))
    pixel.paint(img, other(0, -2) | other(-2, 0), mix(ramp[2], ramp[3], 0.5))
    pixel.paint(img, other(0, -1) | other(-1, 0), ramp[3])
    pixel.paint(img, other(0, 1) | other(1, 0), ramp[1])
    pixel.paint(img, other(0, 1) & other(1, 0), ramp[0])


def carved_arch() -> np.ndarray:
    """A gate the Tidewrights cut into the rock: waves on the posts, a sun on the keystone, moss light behind."""
    w, h = 96, 64
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    r = BUILT

    def dome(rx: float, ry: float, spring: float = 46) -> np.ndarray:
        return (((xx + 0.5 - 48) / rx) ** 2 + ((yy + 0.5 - spring) / ry) ** 2 <= 1) & (yy < spring) | (abs(xx + 0.5 - 48) <= rx) & (yy >= spring)

    ring = dome(29, 28) & ~dome(16, 16)
    pixel.paint(img, ring, r[2])
    a = np.degrees(np.arctan2(46 - yy - 0.5, xx + 0.5 - 48))
    block = np.where(yy < 46, np.floor((a - 12) / 26), 20 + (yy - 46) // 9 + (xx > 48) * 7)
    d = np.where(yy < 46, np.hypot((xx + 0.5 - 48) / 29, (yy + 0.5 - 46) / 28), abs(xx + 0.5 - 48) / 29)
    joint = ring & ((block != np.roll(block, 1, axis=1)) | (block != np.roll(block, 1, axis=0)))
    lit = ring & ((block != np.roll(block, 2, axis=1)) | (block != np.roll(block, 2, axis=0))) & ~joint
    pixel.paint(img, ring & (xx < 60) & (yy < 44), mix(r[2], r[3], 0.6))
    pixel.paint(img, ring & (xx > 70), mix(r[2], r[1], 0.35))
    pixel.paint(img, lit, r[3])
    pixel.paint(img, ring & (d > 0.93), r[3])
    pixel.paint(img, ring & (d > 0.93) & (xx > 66), r[1])
    pixel.paint(img, joint, r[1])
    inside = dome(16, 16)
    for rx, ry, color in ((16, 16, r[0]), (14.8, 14.8, "#143341"), (12, 11.6, MOSS[0]), (8.6, 7.6, MOSS[1]), (5, 4, MOSS[2])):
        pixel.paint(img, dome(rx, ry) & inside, color)
    pixel.paint(img, dome(2.4, 1.2) & (yy > 45), MOSS[3])
    # The way in: worn slabs, brighter where the light falls on them.
    way = inside & (yy >= 49)
    glow = [mix(FLOOR[1], MOSS[1], 0.45), mix(FLOOR[2], MOSS[2], 0.45), mix(FLOOR[3], MOSS[3], 0.55)]
    pixel.paint(img, way, glow[0])
    pixel.paint(img, way & (abs(xx + 0.5 - 48) < 12 + (yy - 60) * 0.3), glow[1])
    pixel.paint(img, way & (abs(xx + 0.5 - 48) < 6), glow[2])
    pixel.paint(img, way & (yy == 49), MOSS[3])
    pixel.paint(img, way & (yy == 55), glow[0])
    pixel.paint(img, way & (yy > 60) & ((xx + yy) % 2 == 0), FLOOR[2])
    pixel.paint(img, inside & (xx == 32), r[0])
    pixel.paint(img, inside & (xx == 63), r[0])
    # Posts: a curl of a wave on each of the two blocks.
    for x in (20, 68):
        for y in (48, 56):
            pixel.grid(img, x + 1, y + 1, CURL, {"b": r[4]})
            pixel.grid(img, x, y, CURL, {"b": r[1]})
        pixel.rect(img, x - 1, 63, 11, 1, r[1])
    # Keystone with the sun.
    disc = pixel.disc(w, h, 48, 25, 9.4)
    pixel.paint(img, disc, r[3])
    pixel.paint(img, disc & ~pixel.disc(w, h, 47.4, 24.4, 8.8), r[1])
    pixel.paint(img, disc & ~pixel.disc(w, h, 48.7, 25.7, 9), r[4])
    big_sun(img, 48, 25, 8.4, 1, r[1], r[4], RAMP["amber"])
    green = {"a": MOSS[0], "b": MOSS[1], "c": MOSS[2]}
    for x, y, rows in ((20, 30, "..cc..\n.bccb.\nabbcba\n.aabb.\n..ab..\n...a.."), (68, 27, ".cc...\nbbccb.\nabbcbb\n.aabba\n..ab..\n..a..."), (30, 18, ".cb\nbba\n.a."), (75, 41, "cb.\nbbc\nabb\n.ba\n.a.")):
        pixel.grid(img, x, y, rows, green)
    return pixel.outline(img, LINE)


MURAL_HAND = """
..............................ll......
............lll.............lloo......
...........loood.........lllooodll....
...........looood.....lllooooddlood...
...........looooodllllooooodddoooddll.
..........lloooooooooooodddloooodlood.
.......llloooooooooooooolloooodddoodd.
lllllllooooooooooooooooooooddloooodd..
ooooooooooooooooooooooooooloooooddd...
oooooooooooooooooooooooooooooddd......
ooooooooooooooooooooooooooddd.........
dooooooooooooooooooooodddd............
.ddddddddooooooooddddd................
.........dddddddd.....................
"""


def mural() -> np.ndarray:
    """Worn paint on smooth stone: an open hand that offers a light. For the gallery's wall, two tiles high."""
    img = pixel.new(48, 32)
    r, a = BUILT, RAMP["amber"]
    yy, xx = np.mgrid[0:32, 0:48]
    edge = np.array([2, 1, 1, 2, 3, 2, 1, 1, 0, 1, 2, 2, 1, 0, 1, 1])
    panel = (yy >= 1 + edge[xx % 16]) & (yy < 31 - edge[(xx + 5) % 16]) & (xx >= 1 + edge[yy % 16]) & (xx < 47 - edge[(yy + 9) % 16])
    wall = mix(r[3], STONE[3], 0.25)
    pixel.paint(img, panel, wall)
    teal, clay = mix(RAMP["teal"][2], wall, 0.35), mix(RAMP["roof"][2], wall, 0.3)
    low = panel & (yy >= 24)
    pixel.paint(img, low & ((yy - 25 + np.round(1.4 * np.sin(xx * 0.8))) > 0), teal)
    pixel.paint(img, low & ((yy - 27 + np.round(1.4 * np.sin(xx * 0.8 + 1.5))) == 0), mix(teal, r[4], 0.6))
    pixel.grid(img, 3, 13, MURAL_HAND, {"o": clay, "d": mix(RAMP["roof"][0], wall, 0.25), "l": mix(RAMP["roof"][3], wall, 0.35)})
    d, angle = np.hypot(xx + 0.5 - 26, yy + 0.5 - 9), np.degrees(np.arctan2(yy + 0.5 - 9, xx + 0.5 - 26)) % 45
    pixel.paint(img, panel & (d > 5.4) & (d < 8.4) & ((angle < 9) | (angle > 36)), mix(a[2], wall, 0.25))
    pixel.paint(img, d < 4.6, a[2])
    pixel.paint(img, d < 3.7, a[3])
    pixel.paint(img, d < 2, a[4])
    # Where the paint has fallen off, and cracks.
    for x, y, rows in ((38, 8, ".ww\nwwww\n.www"), (6, 6, "ww.\n.www"), (33, 26, "www\n.wwww"), (13, 22, "ww\n.w"), (10, 28, "www"), (41, 20, "w\nww\n.w"), (17, 19, "w.\nww")):
        pixel.grid(img, x, y, rows, {"w": mix(wall, r[2], 0.35)})
    pixel.grid(img, 35, 3, "..k\n.k.\n.k.\nk..\nk..\n.k.\n..k", {"k": r[1]})
    pixel.grid(img, 8, 18, "k..\n.k.\n.kk\n...k", {"k": r[1]})
    return pixel.outline(img, LINE, r[0])


def moss_gap() -> np.ndarray:
    """The hidden way behind the hanging moss, pushed aside: floor with a green fringe above and below."""
    img = pixel.new(48, T)
    yy, xx = np.mgrid[0:T, 0:48]
    pixel.paint(img, yy >= 0, FLOOR[2])
    pixel.paint(img, yy < 7, FLOOR[1])
    pixel.paint(img, (yy == 7) & (xx % 2 == 0), FLOOR[1])
    for x, y in ((6, 10), (19, 9), (33, 11), (42, 10)):
        pixel.rect(img, x, y, 2, 1, FLOOR[1])
    pixel.paint(img, yy < 3, STONE[1])
    pixel.paint(img, yy == 0, STONE[0])
    pixel.paint(img, yy == 14, STONE[0])
    pixel.paint(img, yy == 15, STONE[3])
    g = MOSS
    drop = np.array([5, 6, 7, 6, 4, 3, 5, 7, 8, 7, 5, 3, 2, 3, 4, 3, 5, 6, 8, 6, 4, 2, 3, 4])
    for x in range(48):
        n = int(drop[x % 24]) + (1 if x in (1, 2, 45, 46) else 0)
        for y in range(1, n):
            pixel.put(img, x, y, g[0] if y == n - 1 else g[2] if (x + y * 2) % 5 == 0 else g[1])
        rise = (2, 1, 0, 0, 1, 2, 3, 2, 1, 0, 0, 0, 1, 2, 1, 0)[(x + 3) % 16]
        for y in range(rise):
            pixel.put(img, x, 14 - y, g[2] if y == rise - 1 else g[1])
    for x in (8, 26, 41):
        pixel.put(img, x, 4, g[3])
    return img


MARK = """
..k.k.k..
.kbbbbbk.
kbbkkkbbk
.bkwewkb.
kbbkkkbbr
.kbbbbrk.
..k.krk..
"""


def siphon_cracked() -> np.ndarray:
    """What is left of the siphon: the collar in two halves, its lights out, its pipe bent."""
    f = Rig(32, T)
    red, dark = RAMP["static_edge"], ["#2b2a40", "#5a4038", "#8a6440", "#c39550"]
    layers = [f.limb([(12.6, 4), (7, 2.6), (3, 6), (3.4, 10.6), (8, 13.6), (12.4, 12.4)], [1.6, 3.6, 4.6, 4.6, 3.6, 1.6], "iron"),
              f.limb([(23, 12.4), (27, 13), (30, 10)], [3, 3, 3], "slate")]
    band = pixel.new(32, T)
    piece = pixel.poly(32, T, [(12, 9.6), (28, 3), (30, 7), (27, 8), (15, 13.4), (14.6, 11.4)])
    pixel.paint(band, piece, dark[2])
    pixel.paint(band, piece & ~pixel.shift(piece, 0, 1), dark[3])
    pixel.paint(band, piece & ~pixel.shift(piece, 0, -1), dark[1])
    layers.append(pixel.inner_line(band, {pixel.rgb(c): dark[0] for c in dark}))
    layers.append(f.grid(MARK, {"k": dark[0], "b": RAMP["brass"][2], "w": "#fff2d0", "e": dark[0], "r": RAMP["red"][2]}, 17, 4, line=False))
    layers.append(f.grid("dd\ndr", {"d": red[0], "r": red[1]}, 2, 7, line=False))
    layers.append(f.dots([(9, 8, red[2]), (11, 9, "#c8d4d4"), (10, 10, red[3]), (13, 7, "#c8d4d4")]))
    out = pixel.stack(layers, LINE | {pixel.rgb(c): dark[0] for c in dark})
    return shadow(out, 16, 13.6, 14, 2)


# The Tide-Well -------------------------------------------------------------------------------------

DULL = ["#1c2f40", "#2f4a58", "#456570", "#5f818a", "#86a5a8"]
ROCK_AROUND = [(12, 74), (9, 60), (17, 66), (8, 44), (16, 50), (12, 32), (21, 36), (20, 20), (29, 24), (31, 10), (39, 15), (47, 6), (54, 14), (64, 9), (66, 20), (76, 20), (74, 34), (86, 32), (80, 46), (90, 48), (79, 62), (88, 62), (84, 74)]


def seed_crystal(ramp: list[str], cx: float, cy: float, wide_: float, tall: float, size: tuple[int, int] = (96, 96)) -> np.ndarray:
    """The Seedlight core: a long green crystal with a point at each end."""
    w, h = size
    s, t = wide_ / 2, tall / 2
    whole = [(cx - 1, cy - t), (cx + s * 0.7, cy - t * 0.62), (cx + s, cy - t * 0.2), (cx + s * 0.86, cy + t * 0.42), (cx + 1, cy + t), (cx - s * 0.8, cy + t * 0.5), (cx - s, cy - t * 0.12), (cx - s * 0.76, cy - t * 0.6)]
    ridge_a, ridge_b, low = (cx - s * 0.3, cy - t * 0.46), (cx + s * 0.44, cy - t * 0.4), (cx + s * 0.1, cy + t * 0.52)
    img = pixel.new(w, h)
    pixel.paint(img, pixel.poly(w, h, whole), ramp[2])
    pixel.paint(img, pixel.poly(w, h, [whole[7], whole[0], ridge_a, low, whole[4], whole[5], whole[6]]), ramp[3])
    pixel.paint(img, pixel.poly(w, h, [whole[1], whole[2], whole[3], whole[4], low, ridge_b]), ramp[1])
    pixel.paint(img, pixel.poly(w, h, [whole[0], whole[1], ridge_b, ridge_a]), ramp[3])
    pixel.paint(img, pixel.poly(w, h, [whole[5], whole[4], low]), ramp[2])
    f = Rig(w, h)
    pixel.paint(img, f.stroke(ridge_a, low), ramp[4])
    pixel.paint(img, f.stroke(ridge_a, ridge_b), ramp[4])
    pixel.paint(img, f.stroke(whole[0], ridge_a), ramp[4])
    pixel.paint(img, f.stroke((cx - s * 0.72, cy - t * 0.3), (cx - s * 0.66, cy + t * 0.1)), ramp[4])
    return img


def tide_well(state: str, frame: int) -> np.ndarray:
    """The heart of the island. A round well with waves and a sun on its wall, and over it a hollow in the
    rock that holds the core. `siphoned`: an iron collar bites the dark crystal. `awake`: it shines.
    `lent`: the hollow is empty, but the water is still warm."""
    w = h = 96
    f = Rig(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    r, amber = BUILT, RAMP["amber"]
    lit, warm = state == "awake", state == "lent"
    glow = MOSS if lit or warm else DULL
    # The rock and its hollow.
    back = pixel.new(w, h)
    bumps = 1.6 * np.sin(np.arctan2(yy - 46, xx - 48) * 9) + 1.1 * np.sin(np.arctan2(yy - 46, xx - 48) * 5 + 1)
    far = np.hypot((xx + 0.5 - 48) / 43, (yy + 0.5 - 47) / 45) * 44
    rock = (far < 43 + bumps) & (yy < 84)
    rubble(back, rock, ROCK_AROUND, STONE)
    hollow = np.hypot((xx + 0.5 - 48) / 27, (yy + 0.5 - 44) / 32)
    inside = (hollow < 1 + bumps * 0.012) & rock
    pixel.paint(back, inside, STONE[0])
    pixel.paint(back, inside & (hollow < 0.94), TOP[0])
    around = np.hypot((xx + 0.5 - 48) / 25, (yy + 0.5 - (36 if lit else 72)) / (30 if lit else 32))
    if lit or warm:
        colors = (mix(MOSS[0], TOP[0], 0.6), mix(MOSS[0], TOP[0], 0.25), MOSS[0]) if lit else (mix(amber[0], TOP[0], 0.7), mix(amber[0], TOP[0], 0.45), mix(amber[1], MOSS[0], 0.55))
        for reach, color in zip((1.0, 0.8, 0.62), colors):
            pixel.paint(back, inside & (hollow < 0.94) & (around < reach + 0.05) & (yy % 2 == 0) & (xx % 2 == frame % 2), color)
            pixel.paint(back, inside & (hollow < 0.94) & (around < reach), color)
    else:
        for x, y in ((34, 26), (62, 30), (30, 48), (65, 52), (56, 20)):
            pixel.rect(back, x, y, 3, 1, TOP[2])
    pixel.paint(back, pixel.shift(inside, 1, 1) & ~inside & rock & (xx > 48), STONE[3])
    if lit:  # its light on the inner edge of the rock
        rim = rock & ~inside & (hollow < 1.09)
        pixel.paint(back, rim & ((xx + yy) % 3 > 0), MOSS[2])
        pixel.paint(back, rim & (xx > 48) & (yy < 50), MOSS[3])
    moss_ink = {"a": MOSS[0], "b": MOSS[1], "c": MOSS[2], "d": MOSS[3]} if lit or warm else dict(zip("abcd", (RAMP["moss_dark"][0], RAMP["moss_dark"][1], RAMP["moss_dark"][2], RAMP["moss_dark"][2])))
    for x, y, rows in ((10, 25, "...cd...\n.bccdcb.\nabbccbba\n.abbbcba\n..ab.ab.\n...a..a."), (70, 14, ".cdc...\nbccdcb.\nabbccbb\n.abbcba\n.a.ab..\n....a.."), (4, 52, ".cd.\nbccb\nabbc\n.aba\n..a."), (84, 48, "cd..\nccdb\nabcb\n.aba\n.a.."), (38, 3, ".cdcc.\nbccbcb\n.ab.a."), (60, 5, "dc.\nccb\n.ba")):
        pixel.grid(back, x, y, rows, moss_ink)
    layers = [f.layer(back)]
    # The crystal, held at the top by three fingers of dripstone.
    if state != "lent":
        ramp = [MOSS[0], mix(MOSS[1], MOSS[2], 0.5), mix(MOSS[2], MOSS[3], 0.35), MOSS[3], MOSS[4]] if lit else DULL
        crystal = seed_crystal(ramp, 48, 36, 23, 45)
        if lit:
            for x, y in (((42, 28), (52, 44), (46, 50)), ((44, 24), (54, 38), (43, 42)))[frame % 2]:
                pixel.grid(crystal, x - 1, y - 1, ".w.\nwww\n.w.", {"w": "#ffffff"})
        layers.append(pixel.inner_line(crystal, LINE | {pixel.rgb(c): (MOSS[0] if lit else DULL[0]) for c in ramp}))
    for points, widths in (([(37, 9), (41, 14), (42, 20)], [6, 4, 2]), ([(59, 9), (56, 14), (55, 20)], [6, 4, 2]), ([(48, 6), (49, 10), (48.6, 15)], [7, 4, 2])):
        layers.append(f.limb(points, widths, "cave"))
    # The well.
    well = pixel.new(w, h)
    step = ellipse(w, h, 48, 81, 45, 11.6) | ellipse(w, h, 48, 84, 45, 11.6)
    pixel.paint(well, step, r[1])
    pixel.paint(well, ellipse(w, h, 48, 81, 45, 11.6), r[2])
    pixel.paint(well, ellipse(w, h, 48, 81, 45, 11.6) & ~ellipse(w, h, 48.6, 82, 45, 11.6), r[4])
    joints = (np.degrees(np.arctan2((yy - 81) * 3.8, xx - 47.5)) % 20) < 2
    pixel.paint(well, step & joints & (yy > 83), r[0])
    drum = np.zeros((h, w), bool)
    for y in range(66, 80):
        drum |= ellipse(w, h, 48, y, 39, 11)
    pixel.paint(well, pixel.shift(drum, 1, 2) & step & ~drum, r[0])
    side = (xx + 0.5 - 48) / 39
    pixel.paint(well, drum, r[2])
    pixel.paint(well, drum & (side < -0.3), mix(r[2], r[3], 0.7))
    pixel.paint(well, drum & (side > 0.45), mix(r[2], r[1], 0.4))
    pixel.paint(well, drum & (side > 0.8), r[1])
    pixel.paint(well, drum & ~pixel.shift(drum, 0, -1), r[1])
    top = ellipse(w, h, 48, 66, 39, 11)
    pixel.paint(well, pixel.shift(top, 0, 2) & drum & ~top, r[1])
    pixel.paint(well, top, r[3])
    pixel.paint(well, top & ~ellipse(w, h, 48.6, 67, 38.6, 10.6), r[4])
    pixel.paint(well, top & joints & (np.hypot((xx - 48) / 39, (yy - 66) / 11) > 0.8), r[2])
    hole = ellipse(w, h, 48, 66, 31.5, 7.8)
    pixel.paint(well, pixel.grow(hole) & ~hole, r[1])
    pixel.paint(well, hole, r[0])
    pool = hole & ellipse(w, h, 48, 68.4, 31.5, 7.8)
    sea = [MOSS[1], MOSS[2], MOSS[3], MOSS[4]] if lit else [MOSS[1], MOSS[2], mix(MOSS[3], amber[3], 0.45), amber[4]] if warm else ["#1f3f4e", "#2c5562", "#3f6d76", "#5d8a8e"]
    pixel.paint(well, pool, sea[0] if not (lit or warm) else sea[1])
    pixel.paint(well, pool & ellipse(w, h, 48, 69, 22 + frame % 2, 4.6), sea[1] if not (lit or warm) else sea[2])
    if lit or warm:
        pixel.paint(well, pool & ellipse(w, h, 48, 69, 11 - frame % 2, 2.2), sea[3])
    for x, y, n in ((23, 66, 5), (34, 72, 7), (62, 65, 6), (68, 70, 5), (47, 73, 5)):
        pixel.paint(well, pool & (yy == y) & (xx >= x + frame) & (xx < x + n + frame), sea[3] if lit or warm else sea[2])
    # Carvings: a sun in the middle, waves to both sides, inlay that shines with the well.
    heart = MOSS if lit else amber if warm else [r[0], r[1], r[1], r[2]]
    drum_line = heart[1] if lit or warm else r[1]
    for x in (13, 21, 29, 60, 68, 76):
        y = 77 + round(8.4 * math.sqrt(max(0.0, 1 - ((x + 4 - 48) / 39) ** 2))) - 7
        pixel.grid(well, x + 1, y + 1, CURL, {"b": r[3] if x < 68 else r[2]})
        pixel.grid(well, x, y, CURL, {"b": r[1] if x < 68 else r[0]})
        if lit or warm:
            pixel.put(well, x + 4, y + 3, heart[3])
    big_sun(well, 48.5, 84, 6.6, 0.9, drum_line, r[4], heart)
    layers.append(f.layer(well))
    if state == "siphoned":
        layers += siphon(f, frame)
    out = pixel.stack(layers, LINE)
    if lit:  # rays in the hollow and light on the floor
        for i in range(8):
            a = math.radians(i * 45 + 22 + frame * 12)
            for k in range(14, 25, 2 + i % 2):
                x, y = int(48 + math.cos(a) * k), int(37 + math.sin(a) * k * 1.25)
                if inside[y, x] and y < 58:
                    pixel.put(out, x, y, MOSS[3])
    if lit or warm:
        near = ellipse(w, h, 48, 84, 47.5, 12.4) & (out[..., 3] == 0) & ((xx + yy) % 2 == 0)
        pixel.paint(out, near, mix(FLOOR[3], heart[3], 0.5))
    return out


def siphon(f: Rig, frame: int) -> list[np.ndarray]:
    """A Null Siphon: two pairs of iron tongs that bite into the crystal, a collar of blackened brass
    between them with the maker's mark, red lights, and a pipe that runs down over the well."""
    red, brass = RAMP["red"], RAMP["brass"]
    on = [red[2], red[3], "#ffd8c8"] if frame % 2 == 0 else [red[1], red[2], red[3]]
    layers = [f.limb([(68, 44), (77, 46), (82, 54), (80, 66), (84, 78), (91, 84)], [4.6] * 6, "slate"),
              f.dots([(x, y, RAMP["slate"][0]) for x, y in ((75, 45), (81, 51), (81, 57), (80, 63), (81, 70), (83, 75), (87, 81))])]
    for side in (-1, 1):
        def at(x: float, y: float) -> tuple[float, float]:
            return 48 + side * x, y

        layers.append(f.limb([at(30, 41), at(21, 41)], [9, 8], "iron_far"))
        layers.append(f.limb([at(21, 40), at(19, 31), at(13, 26), at(6, 27.4)], [6.4, 5.6, 4.6, 1.6], "iron"))
        layers.append(f.limb([at(21, 43), at(18.6, 51), at(12, 55), at(4.6, 52.6)], [6.4, 5.6, 4.6, 1.6], "iron"))
    yy, xx = np.mgrid[0:96, 0:96]
    band = np.zeros((96, 96), bool)
    for y in range(37, 45):
        band |= ellipse(96, 96, 48, y, 21, 3)
    band &= (yy > 38) & ~ellipse(96, 96, 48, 36, 20, 3)
    img = pixel.new(96, 96)
    dark = ["#2b2a40", "#4e3a3c", "#75553f", "#a57c48"]  # old brass gone nearly black
    pixel.paint(img, band, dark[1])
    pixel.paint(img, band & ~pixel.shift(band, 0, 2), dark[2])
    pixel.paint(img, band & ~pixel.shift(band, 0, 1), dark[3])
    pixel.paint(img, band & ~pixel.shift(band, 0, -1), dark[0])
    for x in (34, 38, 57, 61):
        y = int(np.nonzero(band[:, x])[0][0]) + 3
        pixel.put(img, x, y, dark[3])
        pixel.put(img, x, y + 1, dark[0])
    layers.append(pixel.inner_line(img, {pixel.rgb(c): dark[0] for c in dark}))
    ink = {"k": dark[0], "b": brass[2], "w": "#fff2d0", "e": dark[0], "r": red[2]}
    layers.append(f.grid(MARK, ink, 44, 40, line=False))
    for x, y in ((28, 33), (28, 47), (65, 33), (65, 47)):
        layers.append(f.grid("dddd\ndMLd\ndLld\ndddd", {"d": red[0], "l": on[0], "L": on[1], "M": on[2]}, x - 0, y, line=False))
    return layers


# More for the walls --------------------------------------------------------------------------------

def hanging_moss() -> np.ndarray:
    """Strands of moss from a ledge: decoration for a wall face, two tiles high."""
    img = pixel.new(T, 32)
    for x, drop in ((2, 14), (4, 22), (5, 17), (7, 26), (9, 20), (10, 27), (12, 18), (13, 12)):
        for y in range(1, drop):
            shade = MOSS[2] if (y + x) % 4 == 0 else MOSS[1]
            pixel.put(img, x + (y // 5) % 2, y, shade)
        pixel.put(img, x + (drop // 5) % 2, drop, MOSS[2])
        pixel.put(img, x + ((drop + 1) // 5) % 2, drop + 1, MOSS[3])
    pixel.grid(img, 0, 0, "..bcbbcbcbbcb...\n.bbcbccbbcbbcbb.\n..abbabbabbabb..", {"a": MOSS[0], "b": MOSS[1], "c": MOSS[2]})
    pixel.paint(img, pixel.shift(img[..., 3] > 0, 1, 0) & (img[..., 3] == 0), MOSS[0])
    return img


def moss_patch(variant: int) -> np.ndarray:
    """A thin carpet of moss on the floor, to walk over."""
    img = pixel.new(32, T)
    yy, xx = np.mgrid[0:T, 0:32]
    d = np.hypot((xx - 15.5) / 14.5, (yy - 7.5 - variant) / 6.2) + 0.16 * np.sin(xx * 1.1 + variant * 2) + 0.12 * np.sin(yy * 1.9 + xx * 0.7)
    pixel.paint(img, d < 0.98, mix(MOSS[1], FLOOR[1], 0.45))
    pixel.paint(img, d < 0.82, mix(MOSS[1], FLOOR[1], 0.15))
    for x, y in ((6, 6), (11, 4), (12, 9), (18, 6), (19, 11), (24, 5), (25, 9), (15, 7)):
        pixel.grid(img, x, y + variant * (1 if x % 2 else -1), ".cc\nccb\nb.b", {"c": MOSS[2], "b": MOSS[1]})
    pixel.paint(img, (d > 0.9) & (d < 0.98) & ((xx + yy) % 2 == 0), FLOOR[1])
    return img


def stalactites() -> np.ndarray:
    """Dripstone that hangs in front of a wall, two tiles wide and two high."""
    img = dripstone(32, 32, [(6, 30, 17, 7), (24, 30, 21, 8), (15, 31, 28, 10), (29.4, 31, 11, 5), (2.4, 31, 9, 5)])[::-1].copy()
    pixel.rect(img, 0, 0, 32, 1, STONE[1])
    return img


SHELLS = """
................
................
................
................
................
.....www........
....wpwpw.......
...wpwpwpw..gg..
...wpwpwpw.gyyg.
....wpwpw..ygyg.
.....ooo....yy..
................
"""
