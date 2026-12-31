"""The windows of the Causeway Vault and the lagoon behind them: long panes, portholes, shutters like eyelids,
light on the floor, coral, and the fish that `glide` past."""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from rig import Rig
from tiles import T, facing
from undertow_things import block, disc, ellipse, tiles
from vault_things import BRASS, IRON, LINE, PLATE, RAMP, SEA, bolts, done, mix, shadow

LAGOON = RAMP["lagoon"]
SUNLIT = mix(SEA[3], SEA[4], 0.45)
REEF_FAR, REEF_NEAR = mix(SEA[1], SEA[2], 0.35), mix(SEA[0], SEA[1], 0.45)


# The view -------------------------------------------------------------------------------------------

TURN = 2 * math.pi / 64  # everything in the view repeats after four tiles, so pieces fit side by side


def sea(w: int, h: int, frame: int, seed: int, floor: int = 10) -> np.ndarray:
    """The lagoon seen from the side: light from above, shafts of sun, a reef far away and one nearer."""
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    part = yy / max(1, h - 1)
    pixel.rect(img, 0, 0, w, h, SEA[2])
    for low, high, color in ((0.0, 0.16, SUNLIT), (0.16, 0.42, SEA[3])):
        pixel.paint(img, (part >= low) & (part < high), color)
        pixel.paint(img, (part >= high) & (part < high + 0.05) & ((xx + yy) % 2 == 0), color)
    pixel.paint(img, part > 0.8, mix(SEA[1], SEA[2], 0.5))
    for at, broad in ((4, 9), (25, 5), (43, 7)):  # shafts of sun that lean and sway a little
        lean = (xx - at - seed * 5 - (0, 1, 2, 1)[frame % 4] - yy * 0.42) % 64
        ray = lean < broad
        pixel.paint(img, ray & (part < 0.2), SEA[4])
        pixel.paint(img, ray & (part >= 0.2) & (part < 0.46), SUNLIT)
        pixel.paint(img, ray & (part >= 0.46) & (part < 0.66), SEA[3])
        pixel.paint(img, ray & (part >= 0.66) & (part < 0.8) & ((xx + yy) % 2 == 0), SEA[3])
    far = 0.5 + 0.3 * steady.sin(xx * TURN + seed) + 0.2 * steady.sin(xx * TURN * 3 + seed * 2)
    pixel.paint(img, yy > h - floor * 0.7 - far * floor * 1.1, REEF_FAR)
    near = 0.5 + 0.3 * steady.sin(xx * TURN * 2 + seed * 1.7) + 0.2 * steady.sin(xx * TURN * 5 + seed)
    line = yy > h - 2 - near * floor * 0.8
    pixel.paint(img, line, REEF_NEAR)
    pixel.paint(img, line & ~pixel.shift(line, 0, 1), SEA[1])
    for x0, tall in ((9, 8), (12, 5), (30, 6), (47, 9), (50, 6)):  # weed that bends
        for i in range(tall):
            x = x0 + seed * 3 + round(1.3 * steady.sin(i * 0.8 + frame * 1.5708 + x0))
            pixel.put(img, x % 64, h - 3 - i, REEF_NEAR if x0 % 2 else SEA[0])
    for x0, y0 in ((20, 6), (55, 15)):  # bubbles
        y = h - 6 - (y0 + frame * 4) % max(8, h - 12)
        pixel.put(img, (x0 + seed * 7) % 64 + frame % 2, y, SEA[4])
        pixel.put(img, (x0 + seed * 7) % 64 + 2, y + 3, SUNLIT)
    return img


def shine(img: np.ndarray, area: np.ndarray, at: list[tuple[int, int, int]]) -> None:
    """Glass shows itself only by a few slanting strokes of light."""
    for x, y, long in at:
        for i in range(long):
            for k in range(2):
                px, py = x - i + k, y + i
                if 0 <= py < img.shape[0] and 0 <= px < img.shape[1] and area[py, px]:
                    pixel.put(img, px, py, SEA[4])


# Long panes ------------------------------------------------------------------------------------------

def pane_sea(frame: int) -> np.ndarray:
    """What lies behind a long pane, four tiles of it. It is laid on the wall, so that a fish can glide between
    it and the frame."""
    img = tiles(4, 3)
    pixel.over(img, sea(64, 34, frame, 1), 0, 7)
    return img


def long_frame(wide_: int) -> np.ndarray:
    """The frame of a long pane: iron and brass around it, slender ribs, and a sill to lean on. A fish vanishes
    behind the posts, which are one tile wide."""
    img = tiles(wide_, 3)
    w = wide_ * T
    hole = np.zeros(img.shape[:2], bool)
    hole[8:40, 14:w - 14] = True
    for x, y in ((14, 8), (w - 15, 8)):  # rounded upper corners
        hole[y:y + 3, x] = hole[y, min(x, w - 17):min(x, w - 17) + 3] = False
    pixel.rect(img, 0, 3, w, 41, IRON[2])
    pixel.rect(img, 0, 3, w, 1, IRON[4])
    pixel.rect(img, 0, 4, w, 1, IRON[3])
    pixel.rect(img, 0, 5, w, 1, BRASS[2])
    pixel.rect(img, 0, 6, w, 1, BRASS[1])
    for x in (0, w - 14):
        block(img, x + 2, 7, 10, 34, IRON)
        pixel.rect(img, x + 6, 9, 2, 30, BRASS[1])
        pixel.rect(img, x + 6, 9, 1, 30, BRASS[2])
        bolts(img, [(x + 3, 9), (x + 9, 9), (x + 3, 36), (x + 9, 36)])
    img[hole] = 0
    edge = pixel.grow(hole, True) & ~hole
    pixel.paint(img, edge, IRON[0])
    pixel.paint(img, pixel.grow(edge) & ~hole & ~edge, BRASS[1])
    ribs = wide_ // 2 - 1
    for k in range(1, ribs + 1):
        x = round(k * w / (ribs + 1)) - 2
        pixel.rect(img, x, 7, 4, 33, IRON[1])
        pixel.rect(img, x + 1, 7, 2, 33, BRASS[2])
        pixel.rect(img, x + 2, 7, 1, 33, BRASS[1])
    pixel.rect(img, 14, 17, w - 28, 1, IRON[1])
    shine(img, hole & (img[..., 3] == 0), [(x, 20, 9) for x in range(28, w - 14, 32)] + [(x + 5, 20, 5) for x in range(28, w - 14, 32)])
    pixel.rect(img, 0, 40, w, 1, IRON[4])
    pixel.rect(img, 0, 41, w, 2, IRON[3])
    pixel.rect(img, 0, 43, w, 1, BRASS[2])
    pixel.rect(img, 0, 44, w, 1, BRASS[1])
    pixel.rect(img, 0, 45, w, 3, IRON[1])
    pixel.rect(img, 0, 47, w, 1, IRON[0])
    return img


# Round windows ---------------------------------------------------------------------------------------

def porthole(size: int, frame: int, seed: int) -> np.ndarray:
    """A round window in a ring of brass, two or three tiles wide."""
    img = tiles(size, size)
    mid = size * T / 2
    r = mid - 2
    view = sea(size * T, size * T, frame, seed, 7 + size)
    pixel.paint(img, disc(img, mid, mid, r), BRASS[1])
    pixel.paint(img, disc(img, mid - 0.6, mid - 0.6, r - 0.8), BRASS[2])
    pixel.paint(img, disc(img, mid - 1, mid - 1, r - 1.6) & ~disc(img, mid, mid, r - 2), BRASS[3])
    pixel.paint(img, disc(img, mid, mid, r - 3.4), IRON[0])
    glass = disc(img, mid, mid, r - 4.4)
    pixel.over(img, np.where(glass[..., None], view, 0).astype(np.uint8))
    shine(img, glass, [(int(mid + 1), 7, 6 + size), (int(mid + 6), 7, 4 + size)])
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        bolts(img, [(int(mid + steady.cos(a) * (r - 2) - 0.5), int(mid + steady.sin(a) * (r - 2) - 0.5))], [BRASS[0], BRASS[0], BRASS[1], BRASS[3]])
    return done(img)


LIDS = {"shut": 0.0, "half": 0.5, "open": 1.0}


def eye_window(state: str, frame: int) -> np.ndarray:
    """A great round window with shutters like eyelids: four by four tiles. Shut, it sleeps."""
    img = tiles(4, 4)
    mid, r = 32.0, 30.0
    yy, xx = np.mgrid[0:64, 0:64]
    pixel.paint(img, disc(img, mid, mid, r), IRON[1])
    pixel.paint(img, disc(img, mid - 0.7, mid - 0.7, r - 0.9), IRON[3])
    pixel.paint(img, disc(img, mid, mid, r - 2.4), BRASS[1])
    pixel.paint(img, disc(img, mid - 0.6, mid - 0.6, r - 3), BRASS[2])
    pixel.paint(img, disc(img, mid, mid, r - 5), IRON[0])
    glass = disc(img, mid, mid, r - 6)
    pixel.over(img, np.where(glass[..., None], sea(64, 64, frame, 5, 13), 0).astype(np.uint8))
    shine(img, glass, [(38, 14, 12), (44, 14, 8)])
    gap = LIDS[state]
    if gap < 1:
        bow = 1 - ((xx + 0.5 - mid) / 25.0) ** 2  # the lids meet in a smile
        meet = 34 + 7 * bow
        upper = glass & (yy < meet - gap * 26)
        lower = glass & (yy >= meet + gap * 9)
        for lid, way in ((upper, 1), (lower, -1)):
            pixel.paint(img, lid, IRON[2])
            for k in range(1, 6):
                d = steady.hypot((xx + 0.5 - mid) / 1.0, (yy + 0.5 - (6 if way > 0 else 70)) * 1.0)
                ring = np.abs(d - k * 8) < 0.55
                pixel.paint(img, lid & ring, IRON[1])
                pixel.paint(img, lid & pixel.shift(ring, 0, 1) & ~ring, IRON[3])
        edge = upper & ~pixel.shift(upper, 0, -3)
        pixel.paint(img, edge, BRASS[2])
        pixel.paint(img, upper & ~pixel.shift(upper, 0, -1), BRASS[1])
        pixel.paint(img, lower & ~pixel.shift(lower, 0, 2), BRASS[1])
        if gap == 0:  # lashes: the grips with which one opens it by hand
            for x in (14, 22, 31, 40, 48):
                y = int(34 + 7 * (1 - ((x + 1 - mid) / 25.0) ** 2))
                pixel.rect(img, x, y, 3, 5, IRON[0])
                pixel.rect(img, x, y, 2, 4, BRASS[2])
    for i in range(12):
        a = math.radians(i * 30 + 15)
        bolts(img, [(int(mid + steady.cos(a) * (r - 2) - 0.5), int(mid + steady.sin(a) * (r - 2) - 0.5))], [IRON[0], IRON[1], IRON[2], IRON[4]])
    return done(img)


def side_pane(frame: int) -> np.ndarray:
    """A pane in a wall that one sees from above only: a strip of glass, four tiles long."""
    img = tiles(1, 4)
    block(img, 2, 0, 12, 64, IRON)
    pixel.rect(img, 4, 2, 8, 60, BRASS[1])
    pixel.rect(img, 4, 2, 1, 60, BRASS[2])
    pixel.rect(img, 5, 3, 6, 58, SEA[1])
    pixel.rect(img, 6, 3, 4, 58, SEA[2])
    for y in range(3, 61):
        if (y + frame * 2) % 19 < 7:
            pixel.put(img, 6 + (y // 3) % 3, y, SEA[3])
        if (y * 2 + frame) % 41 < 3:
            pixel.put(img, 9, y, SEA[4])
    for y in (0, 21, 42, 61):
        pixel.rect(img, 3, y, 10, 3, BRASS[2])
        pixel.rect(img, 3, y + 2, 10, 1, BRASS[1])
        pixel.put(img, 3, y, BRASS[3])
    return img


def sea_light(wide_: int, high: int, frame: int, seed: int) -> np.ndarray:
    """The light that falls in through a pane and moves on the floor: a net of thin bright lines."""
    img = tiles(wide_, high)
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    t = frame * 1.5708
    x, y = xx + 0.5 - yy * 0.35, (yy + 0.5) * 1.7
    waves = steady.sin(x * 0.23 + 1.1 * steady.sin(y * 0.19 + seed) + 0.5 * steady.sin(t)) + steady.sin(y * 0.27 + 1.2 * steady.sin(x * 0.17 + seed * 2) + 0.5 * steady.cos(t))
    net = np.abs(waves) < 0.17
    fade = ((xx + 0.5 - w / 2 - yy * 0.3) / (w / 2 - 6)) ** 4 + ((yy + 0.5) / h) ** 3
    soft, bright = mix(PLATE[2], SEA[4], 0.45), mix(PLATE[3], SEA[4], 0.6)
    pixel.paint(img, net & (fade < 0.95), soft)
    pixel.paint(img, net & (np.abs(waves) < 0.07) & (fade < 0.4), bright)
    return img


# The reef outside, from above ------------------------------------------------------------------------

def sunk(img: np.ndarray, part: float = 0.42) -> np.ndarray:
    """The same picture under some fathoms of clear water."""
    out = img.copy()
    for shade in [tuple(c) for c in np.unique(img[img[..., 3] > 0].reshape(-1, 4), axis=0)]:
        old = "#%02x%02x%02x" % tuple(int(v) for v in shade[:3])
        pixel.paint(out, (img == np.array(shade)).all(axis=2), mix(old, SEA[2], part))
    return out


def dim(img: np.ndarray, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    """Its shadow on the bottom of the lagoon."""
    return shadow(img, cx, cy, rx, ry, SEA[1])


CORAL = {"rose": RAMP["sign_star"], "sun": RAMP["sign_sun"], "moon": RAMP["sign_moon"]}
STONE = RAMP["bridge_stone"]


def coral_head(frame: int = 0) -> np.ndarray:
    """Round brain corals that have grown into each other."""
    img = tiles(3, 2)
    for x, y, r, ramp in ((14, 18, 10, CORAL["sun"]), (32, 15, 12, CORAL["rose"]), (24, 24, 7, CORAL["moon"])):
        body = ellipse(img, x, y, r, r * 0.82)
        pixel.paint(img, pixel.grow(body), ramp[0])
        pixel.paint(img, body, ramp[1])
        pixel.paint(img, body & ellipse(img, x - 1, y - 2, r - 1.6, r * 0.62), ramp[2])
        yy, xx = np.mgrid[0:32, 0:48]
        maze = steady.sin((xx - x) * 1.15 + 1.4 * steady.sin((yy - y) * 0.8)) > 0.55
        pixel.paint(img, body & maze & ellipse(img, x - 1, y - 2, r - 2, r * 0.6), mix(ramp[1], ramp[2], 0.3))
        pixel.paint(img, body & ellipse(img, x - r * 0.4, y - r * 0.42, 2.6, 1.6), ramp[3])
    return dim(sunk(img), 25, 28, 23, 4)


def coral_fan() -> np.ndarray:
    """A sea fan: a net of violet branches."""
    img = tiles(2, 2)
    f = Rig(32, 32)
    ramp = CORAL["moon"]
    for a in range(-64, 65, 16):
        t = math.radians(a - 90)
        end = (16 + steady.cos(t) * 13, 27 + steady.sin(t) * (23 if abs(a) < 40 else 19))
        pixel.paint(img, f.limb_mask([(16, 28), (16 + (end[0] - 16) * 0.5, 27 + (end[1] - 27) * 0.6), end], [2.4, 1.8, 1.2]), ramp[1 if a > 10 else 2])
    yy, xx = np.mgrid[0:32, 0:32]
    d = steady.hypot((xx + 0.5 - 16) / 13.6, (yy + 0.5 - 26) / 23)
    for k in (0.42, 0.66, 0.9):
        pixel.paint(img, (np.abs(d - k) < 0.035) & (yy < 24) & (np.abs(xx - 15.5) < (27 - yy) * 1.9), ramp[2])
    pixel.paint(img, ellipse(img, 16, 28, 5, 2.4), STONE[1])
    return dim(pixel.outline(sunk(img), {}, mix(ramp[0], SEA[1], 0.4)), 17, 29, 12, 2.4)


def coral_tubes() -> np.ndarray:
    """Tube sponges, open at the top like chimneys."""
    img = tiles(2, 2)
    f = Rig(32, 32)
    for x, top, r in ((9, 10, 5), (22, 8, 5.4), (15, 4, 6)):
        ramp = CORAL["sun"]
        body = f.limb_mask([(x, 26), (x, top + 3)], [r * 1.7, r * 2])
        pixel.paint(img, pixel.grow(body), ramp[0])
        pixel.paint(img, body, ramp[2])
        pixel.paint(img, body & (np.mgrid[0:32, 0:32][1] > x + 1), ramp[1])
        pixel.paint(img, ellipse(img, x, top + 1, r, 2.6), ramp[3])
        pixel.paint(img, ellipse(img, x, top + 1.4, r - 1.6, 1.6), ramp[0])
    return dim(sunk(img), 17, 28, 14, 3)


def sea_grass(frame: int) -> np.ndarray:
    img = tiles(2, 1)
    green = RAMP["vine"]
    for k, x0 in enumerate(range(3, 30, 3)):
        tall = 8 + (k * 5) % 6
        for i in range(tall):
            x = x0 + round((i / tall) * 2.4 * steady.sin(frame * 1.5708 + k * 0.7))
            pixel.put(img, x, 14 - i, green[3] if i > tall - 3 else green[2 if k % 2 else 1])
    return dim(sunk(img, 0.35), 16, 14, 14, 1.8)


def sea_rock(big: bool) -> np.ndarray:
    """A rock of the reef with weed on its shoulders."""
    w, h = (4, 3) if big else (2, 2)
    img = tiles(w, h)
    pw, ph = w * T, h * T
    points = [(0.04, 0.86), (0.1, 0.5), (0.26, 0.22), (0.44, 0.1), (0.66, 0.16), (0.84, 0.4), (0.95, 0.7), (0.93, 0.9), (0.5, 0.96)]
    body = pixel.poly(pw, ph, [(x * pw, y * ph) for x, y in points])
    pixel.paint(img, body, STONE[1])
    lit = pixel.poly(pw, ph, [(x * pw, y * ph) for x, y in ((0.1, 0.52), (0.26, 0.24), (0.44, 0.12), (0.6, 0.17), (0.5, 0.42), (0.2, 0.6))])
    pixel.paint(img, lit & body, STONE[2])
    pixel.paint(img, pixel.poly(pw, ph, [(x * pw, y * ph) for x, y in ((0.6, 0.5), (0.95, 0.7), (0.93, 0.9), (0.5, 0.96))]) & body, mix(STONE[0], STONE[1], 0.5))
    yy, xx = np.mgrid[0:ph, 0:pw]
    for k, (y0, x0, x1) in enumerate(((0.4, 0.2, 0.62), (0.58, 0.44, 0.9), (0.72, 0.1, 0.5))):  # ledges in the stone
        edge = np.abs(yy - y0 * ph - 1.6 * steady.sin(xx * 0.5 + k)) < 0.8
        inside = body & (xx > x0 * pw) & (xx < x1 * pw)
        pixel.paint(img, edge & inside, STONE[0])
        pixel.paint(img, pixel.shift(edge & inside, 0, 1) & body, STONE[2])
    for x0, y0, long in ((0.5, 0.2, 0.2), (0.72, 0.6, 0.24), (0.3, 0.62, 0.12)):  # cracks
        for i in range(int(long * ph)):
            pixel.put(img, int(x0 * pw) + (i // 2) % 2 + i // 5, int(y0 * ph) + i, STONE[0])
    green = RAMP["vine"]
    for k in range(5 if big else 3):
        x, y = int(pw * (0.22 + k * (0.13 if big else 0.2))), int(ph * (0.24 + 0.1 * ((k * 3) % 4)))
        pixel.grid(img, x, y, ".bb..\nbccb.\n.bcbb\n..b..", {"b": green[1], "c": green[2]})
    out = pixel.outline(img, {}, STONE[0])
    return dim(sunk(out, 0.45), pw / 2 + 2, ph - 4, pw / 2 - 1, 3.6)


def sand_patch(variant: int) -> np.ndarray:
    """Pale sand on the bottom of the lagoon, ribbed by the tide."""
    img = tiles(6, 4)
    yy, xx = np.mgrid[0:64, 0:96]
    a = steady.arctan2(yy + 0.5 - 32, xx + 0.5 - 48)
    d = steady.hypot((xx + 0.5 - 48) / 45, (yy + 0.5 - 32) / 28) + 0.07 * steady.sin(a * 5 + variant) + 0.05 * steady.sin(a * 9 + variant * 2)
    pale, soft = mix(SEA[2], RAMP["atoll_sand"][2], 0.2), mix(SEA[2], RAMP["atoll_sand"][2], 0.3)
    pixel.paint(img, d < 1, pale)
    pixel.paint(img, (d >= 1) & (d < 1.06) & ((xx + yy) % 2 == 0), pale)
    ribs = (steady.sin(yy * 0.75 + 1.3 * steady.sin(xx * 0.11 + variant)) > 0.62) & (d < 0.84) & ((xx + yy * 7) % 23 < 15)
    pixel.paint(img, ribs, soft)
    return img


def sun_net(frame: int) -> np.ndarray:
    """Where the sun reaches the bottom: a wide net of light."""
    img = tiles(6, 4)
    yy, xx = np.mgrid[0:64, 0:96]
    t = frame * 1.5708
    waves = steady.sin(xx * 0.19 + 1.3 * steady.sin(yy * 0.17) + 0.6 * steady.sin(t)) + steady.sin(yy * 0.23 + 1.2 * steady.sin(xx * 0.13 + 2) + 0.6 * steady.cos(t))
    d = steady.hypot((xx + 0.5 - 48) / 46, (yy + 0.5 - 32) / 30)
    net = np.abs(waves) < 0.2
    pixel.paint(img, net & (d < 1) & (((xx + yy) % 2 == 0) | (d < 0.8)), mix(SEA[2], SEA[3], 0.8))
    pixel.paint(img, (np.abs(waves) < 0.07) & (d < 0.75), mix(SEA[3], SEA[4], 0.35))
    return img


def sunk_boat() -> np.ndarray:
    """A rowing boat that nobody came to fetch. Coral has moved in."""
    img = tiles(5, 3)
    f = Rig(80, 48)
    hull = pixel.poly(80, 48, [(6, 26), (18, 16), (56, 12), (74, 18), (66, 32), (44, 41), (18, 38)])
    inner = pixel.poly(80, 48, [(12, 26), (21, 20), (55, 16), (67, 20), (60, 28), (42, 34), (20, 32)])
    w = RAMP["driftwood"]
    pixel.paint(img, hull, w[1])
    pixel.paint(img, hull & ~pixel.shift(hull, 0, 2), w[3])
    pixel.paint(img, inner, w[0])
    for a, b in (((24, 20), (28, 32)), ((40, 18), (44, 33)), ((54, 16), (58, 28))):
        pixel.paint(img, f.limb_mask([a, b], [4.4, 4.4]), w[2])
        pixel.paint(img, f.limb_mask([(a[0] - 1, a[1]), (b[0] - 1, b[1])], [1.4, 1.4]), w[3])
    for i in range(3):
        pixel.paint(img, f.stroke((20 + i, 35 + i * 2), (62, 27 + i * 3)) & hull & ~inner, w[0])
    pixel.paint(img, pixel.poly(80, 48, [(30, 38), (37, 37), (36, 41), (31, 41)]), w[0])
    out = pixel.outline(img, {}, w[0])
    for x, y, ramp in ((14, 20, CORAL["rose"]), (62, 12, CORAL["sun"]), (19, 16, CORAL["rose"])):
        ball = disc(out, x, y, 4.6)
        pixel.paint(out, pixel.grow(ball), ramp[0])
        pixel.paint(out, ball, ramp[1])
        pixel.paint(out, disc(out, x - 1, y - 1.2, 3.2), ramp[2])
    return dim(sunk(out, 0.4), 42, 40, 36, 5)


# What swims ------------------------------------------------------------------------------------------

FISH = {
    "sun": ("""
.......ddd......
.t...dcccccd....
.ttdccccwcccd...
.ttcccccwcckcd..
.ttdccccwcccd...
.t...dcccccd....
.......ddd......
""", """
.......ddd......
.....dcccccd....
.tddccccwcccd...
.ttcccccwcckcd..
.tddccccwcccd...
.....dcccccd....
.......ddd......
"""),
    "moon": ("""
......dd........
.t..dccccd......
.tdccwwwwccdd...
..tcccccccckcd..
.tdcccccccccd...
.t..dcdcdd......
""", """
......dd........
....dccccd......
.tdccwwwwccdd...
.ttcccccccckcd..
.tdcccccccccd...
....dcdcdd......
"""),
}


def fish(kind: str, way: str, frame: int) -> np.ndarray:
    """A small fish. It has room behind the post of a window."""
    ramp = {"sun": RAMP["sign_sun"], "moon": RAMP["steel"]}[kind]
    img = tiles(1, 1)
    pixel.grid(img, 0, 4, FISH[kind][frame % 2], {"d": ramp[1], "c": ramp[2], "w": ramp[4], "t": ramp[1], "k": SEA[0]})
    img = sunk(img, 0.16)
    return pixel.flip(img) if way == "left" else img


def shoal(way: str, frame: int) -> np.ndarray:
    """Little silver fish that all turn at the same time."""
    img = tiles(3, 2)
    s = RAMP["steel"]
    for k, (x, y) in enumerate(((36, 6), (28, 11), (39, 15), (20, 6), (18, 17), (30, 20), (8, 12), (40, 24), (12, 23), (26, 26))):
        x += (frame + k) % 2
        pixel.rect(img, x, y, 4, 1, s[2] if (k + frame) % 3 else s[3])
        pixel.rect(img, x + 1, y + 1, 3, 1, s[1])
        pixel.put(img, x - 1, y - (frame + k) % 2, s[1])
    img = sunk(img, 0.2)
    return pixel.flip(img) if way == "left" else img


def ray(way: str, frame: int) -> np.ndarray:
    """An eagle ray seen from above: it flies more than it swims. `way` is left, right or up."""
    img = tiles(3, 3)
    dark = [SEA[0], "#24486a", "#33607f", "#4d7f98"]
    beat = (0, 2.4, 0, -2.4)[frame % 4]  # the tips of the wings come forward and go back
    f = Rig(48, 48)
    body = pixel.poly(48, 48, [(24, 6), (29, 11), (36, 17), (46, 21 + beat), (38, 27), (30, 30), (24, 33), (18, 30), (10, 27), (2, 21 + beat), (12, 17), (19, 11)])
    tail = f.limb_mask([(24, 31), (24 + beat * 0.3, 38), (24 - beat * 0.5, 46)], [2.4, 1.6, 1])
    pixel.paint(img, tail, dark[1])
    pixel.paint(img, body, dark[2])
    pixel.paint(img, body & ~pixel.shift(body, 0, 2), dark[3])
    pixel.paint(img, body & ~pixel.shift(body, 0, -2), dark[1])
    pixel.paint(img, ellipse(img, 24, 18, 5, 11) & body, dark[3])
    pixel.paint(img, ellipse(img, 24.6, 19, 4.4, 10) & body, dark[2])
    for x, y in ((14, 20), (18, 24), (30, 24), (34, 20), (21, 15), (27, 15), (10, 21), (38, 21), (24, 26), (17, 18), (31, 18)):
        pixel.put(img, x, y + round(beat * abs(x - 24) / 22), SEA[4])
    for x in (20, 27):
        pixel.put(img, x, 10, SEA[0])
    img = pixel.outline(img, {}, dark[0])
    if way == "right":
        return np.rot90(img, -1).copy()
    return np.rot90(img, 1).copy() if way == "left" else img


def turtle(way: str, frame: int) -> np.ndarray:
    """A sea turtle seen from above."""
    img = tiles(2, 2)
    f = Rig(32, 32)
    green, sand = RAMP["vine"], RAMP["atoll_sand"]
    row = (0, 3, 5, 2)[frame % 4]
    layers = []
    for side in (-1, 1):
        layers.append(f.limb([(16 + side * 5, 12), (16 + side * 11, 11 + row * 0.7), (16 + side * 13, 15 + row)], [5, 4, 2], "vine"))
        layers.append(f.limb([(16 + side * 4, 23), (16 + side * 7, 26 - row * 0.3)], [3.6, 2.4], "vine"))
    layers.append(f.limb([(16, 10), (16, 5)], [4.6, 5], "vine"))
    shell = pixel.new(32, 32)
    pixel.paint(shell, ellipse(shell, 16, 17, 7.6, 9), green[1])
    pixel.paint(shell, ellipse(shell, 15.4, 16.2, 6.6, 7.8), green[2])
    for x, y in ((14, 11), (14, 16), (14, 21), (10, 14), (10, 19), (18, 14), (18, 19)):
        pixel.rect(shell, x, y, 3, 3, mix(green[2], sand[1], 0.45))
        pixel.put(shell, x, y, mix(green[3], sand[2], 0.4))
    layers.append(f.layer(shell))
    img = sunk(pixel.stack(layers, LINE), 0.18)
    if way == "right":
        return np.rot90(img, -1).copy()
    return np.rot90(img, 1).copy() if way == "left" else img
