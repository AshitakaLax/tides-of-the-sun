"""What one sees between the decks of Skein: the lagoon a long way down, and what passes on the way to it.

Everything here is small and hazy, so that nobody takes it for something one could step on. The lights are pictures of
their own: they lie on the water only at night.
"""

from __future__ import annotations

import random

import numpy as np

import pixel
import steady
from skein_kit import CORAL, DEEP, GLOW, GOLD, IRON, LAGOON, LANTERNS, PEARL, PINK, SAND, SEA, SHALLOW, YELLOW, Rigging, mix

PALE = mix(SEA, SHALLOW[2], 0.30)
PALER = mix(SEA, SHALLOW[3], 0.42)
BAR = mix(SEA, SAND[2], 0.42)
BAR_LIT = mix(SEA, SAND[3], 0.52)
SHADE = mix(SEA, DEEP[1], 0.42)
CHECKER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])


def blob(f: Rigging, dice: random.Random, cx: float, cy: float, rx: float, ry: float, wild: float = 0.22) -> np.ndarray:
    """How far each pixel lies inside an uneven patch: 0 at the rim, 1 in the middle."""
    a = steady.arctan2((f.yy + 0.5 - cy) / ry, (f.xx + 0.5 - cx) / rx)
    r = steady.hypot((f.xx + 0.5 - cx) / rx, (f.yy + 0.5 - cy) / ry)
    rim = np.ones_like(r)
    for k in (2, 3, 5, 7):
        rim = rim + wild / k * 1.6 * steady.sin(a * k + dice.random() * 6.28) * (0.5 + dice.random())
    return 1 - r / rim


def reef(look: int) -> np.ndarray:
    """Shallows seen from above: a pale patch with a bar of sand, and coral heads no bigger than crumbs."""
    w, h, spots = ((6, 4, ((47, 33, 35, 22), (64, 27, 22, 15))), (5, 5, ((39, 43, 29, 27), (46, 24, 23, 14))), (4, 3, ((32, 24, 24, 16),)))[look]
    f = Rigging(w, h)
    dice = random.Random(40 + look)
    depth = np.max([blob(f, dice, *spot) for spot in spots], axis=0)
    img = f.blank()
    noise = CHECKER[f.yy % 4, f.xx % 4] / 16
    pixel.paint(img, depth > 0.02 + noise * 0.10, PALE)
    pixel.paint(img, depth > 0.36 + noise * 0.08, PALER)
    sand = blob(f, dice, spots[0][0] - 4, spots[0][1] + 2, spots[0][2] * 0.42, spots[0][3] * 0.36, 0.3)
    pixel.paint(img, sand > 0, BAR)
    pixel.paint(img, sand > 0.4, BAR_LIT)
    heads = [mix(SEA, CORAL[2], 0.62), mix(SEA, CORAL[1], 0.55), mix(SEA, DEEP[1], 0.45), mix(SEA, "#3f8f6c", 0.6)]
    for _ in range(26 if look < 2 else 14):
        x, y = dice.randrange(4, f.w - 4), dice.randrange(4, f.h - 4)
        if 0.1 < depth[y, x] < 0.7 and sand[y, x] < 0:
            shade = dice.choice(heads)
            pixel.rect(img, x, y, dice.choice((1, 2, 2)), dice.choice((1, 1, 2)), shade)
            pixel.put(img, x + 1, y + 1, mix(SEA, DEEP[1], 0.35))
    return img


def village_shadow() -> np.ndarray:
    """The village once more, as a shadow on the sea floor: three small masts and all that hangs between them."""
    f = Rigging(9, 5)
    dark = f.blank()

    def deck(x: int, y: int, w: int, h: int) -> None:
        pixel.rect(dark, x + 1, y, w - 2, h, SHADE)
        pixel.rect(dark, x, y + 1, w, h - 2, SHADE)

    for x, y0, y1 in ((22, 12, 62), (72, 4, 70), (118, 16, 66)):
        for k in range(y0, y1):
            if k % 4 != 3:
                pixel.put(dark, x, k, SHADE)
                pixel.put(dark, x + 5, k, SHADE)
            pixel.put(dark, x + k % 5, k, SHADE)
    for spot in ((12, 14, 25, 9), (11, 32, 26, 8), (13, 51, 24, 8), (62, 8, 27, 9), (61, 28, 28, 9), (62, 47, 27, 9), (110, 18, 21, 8), (109, 36, 22, 8), (110, 55, 22, 8)):
        deck(*spot)
    pixel.rect(dark, 71, 66, 9, 6, SHADE)
    for a, b in (((36, 18), (62, 12)), ((88, 12), (110, 22)), ((37, 36), (62, 31)), ((88, 32), (110, 40)), ((36, 56), (66, 68)), ((110, 60), (80, 70)), ((37, 34), (62, 52))):
        pixel.paint(dark, f.stroke(a, b) & ((f.xx + f.yy) % 3 != 0), SHADE)
    # Water moves between it and us.
    dark[(f.yy % 9 == 5) & ((f.xx + f.yy * 5) % 29 < 8)] = 0
    return dark


def tiny_boat(frame: int) -> np.ndarray:
    """An outrigger with a pink sail. From up here it is as long as a thumbnail."""
    f = Rigging(1, 1)
    img = f.blank()
    wake = PALER
    for k in range(3):
        pixel.put(img, 3 - k + frame % 2, 9 + k // 2, wake)
        pixel.put(img, 3 - k + (frame + 1) % 2, 12 + k // 2, wake)
    inks = {"p": mix(SEA, PINK[2], 0.85), "P": mix(SEA, PINK[3], 0.9), "b": mix(SEA, IRON[0], 0.55), "B": mix(SEA, YELLOW[3], 0.8), "w": wake}
    pixel.grid(img, 5, 5, "...p...\n..pp...\n..pPp..\n.ppPp..\n.bbbbb.\nwbBBBbw\n.w.w.w.", inks)
    return img


def tiny_boat_light(frame: int) -> np.ndarray:
    """Its lamp, and the path that the light makes over the water."""
    f = Rigging(1, 1)
    img = f.blank()
    pixel.rect(img, 9, 8, 2, 2, GOLD[3])
    pixel.put(img, 9, 8, GOLD[4])
    for k in range(3):
        if (k + frame) % 3 != 2:
            pixel.rect(img, 8 + (k + frame) % 2, 12 + k, 2, 1, GOLD[1])
    return img


def stars(look: int, frame: int) -> np.ndarray:
    """The night sky in very clear water. The swell takes one star away now and then, and gives it back."""
    f = Rigging(4, 4)
    dice = random.Random(70 + look)
    img = f.blank()
    # These lie over the darkened sea, so they are mixed with the color it has at night.
    dim, soft, bright = "#3d62a0", "#8fb0e4", "#f2f7ff"
    for k in range(20):
        x, y = dice.randrange(1, 62), dice.randrange(1, 62)
        phase = (k + frame) % 4
        if k < 3:
            if phase != 2:
                pixel.put(img, x, y, bright)
                if phase == 0:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        pixel.put(img, x + dx, y + dy, soft)
        elif k < 11:
            if phase != 3:
                pixel.put(img, x + (phase == 1), y, soft)
        else:
            pixel.put(img, x, y, dim)
    return img


LANES = (
    (4, 5, (((58, 6), (30, 18), (22, 38), (36, 56), (20, 76)), ((44, 2), (52, 20), (44, 42), (56, 70)), ((8, 24), (6, 44), (12, 66)))),
    (4, 3, (((2, 34), (20, 22), (42, 26), (62, 12)), ((8, 44), (28, 34), (52, 38)))),
)


def glow(look: int, frame: int) -> np.ndarray:
    """Plankton in the current, seen from high above: long bent streaks of light that crawl along."""
    w, h, lanes = LANES[look]
    f = Rigging(w, h)
    img = f.blank()
    faint, mid, lit = "#1d6f9c", GLOW[2], GLOW[4]
    for n, lane in enumerate(lanes):
        at = 0
        for a, b in zip(lane, lane[1:]):
            steps = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            for i in range(steps):
                t = i / steps
                x = round(a[0] + (b[0] - a[0]) * t + 3 * float(steady.sin((at + i) * 0.16 + n)))
                y = round(a[1] + (b[1] - a[1]) * t)
                beat = (at + i + n * 5 - frame * 4) % 16
                if beat < 11:
                    pixel.put(img, x, y, lit if beat == 9 else mid if beat > 4 else faint)
                    if beat > 5:
                        pixel.put(img, x + 1, y, mid if beat in (8, 9) else faint)
                if (at + i) % 13 == 4 and beat % 8 < 5:
                    pixel.put(img, x + 4, y + 2, faint)
            at += steps
    return img


HEADS = (((18, 19, 14, 6), (36, 15, 16, 9), (54, 18, 15, 7), (66, 21, 10, 4)), ((14, 20, 10, 5), (30, 18, 15, 7), (47, 20, 13, 5), (60, 22, 12, 4)))


def cloud(look: int) -> np.ndarray:
    """A shred of cloud between two decks. Up here one meets them at eye level."""
    f = Rigging(5, 2)
    dice = random.Random(90 + look)
    img = f.blank()
    body = np.zeros((f.h, f.w), bool)
    for cx, cy, rx, ry in HEADS[look]:
        body |= blob(f, dice, cx, cy, rx, ry, 0.12) > 0
    body &= f.yy < 25
    top, low = mix(PEARL[4], SHALLOW[3], 0.25), mix(PEARL[2], LAGOON[3], 0.45)
    pixel.paint(img, body, mix(top, low, 0.4))
    pixel.paint(img, body & ~pixel.shift(body, 1, 2), top)
    pixel.paint(img, body & ~pixel.shift(body, 0, -3), low)
    pixel.paint(img, body & ~pixel.shift(body, 0, -1), mix(low, SEA, 0.4))
    # The hem is thin: the sea shows through.
    img[body & (f.yy > 19) & ((f.xx + f.yy) % 2 == 0) & ((f.xx // 7) % 2 == 0)] = 0
    return img


FLAP = ("w.......w\nwW.....Ww\n.gWW.WWg.\n...WoW...\n...gWg...\n....g....", ".........\nwwWW.WWww\ng.gWWWg.g\n...WoW...\n...gWg...\n....g....",
        ".........\n...W.W...\n.gWWWWWg.\nwwgWoWgww\nw..gWg..w\n....g....", ".........\nwwWW.WWww\ng.gWWWg.g\n...WoW...\n...gWg...\n....g....")


def far_gull(frame: int) -> np.ndarray:
    """A gull from above. It flies below the upper decks, which is what makes them high."""
    f = Rigging(1, 1)
    return f.done([f.grid(FLAP[frame], {"W": PEARL[4], "w": IRON[2], "g": PEARL[1], "o": GOLD[2]}, 3, 5, line=False)])


# From the very top one sees the other places of the Shoals ------------------------------------------

ROOFS = [(30, 14, 4), (38, 10, 5), (47, 12, 4), (26, 21, 5), (35, 18, 7), (46, 20, 5), (54, 17, 4), (31, 27, 5), (40, 26, 6), (50, 27, 4), (58, 23, 4)]


def _roof(img: np.ndarray, x: int, y: int, w: int, shade: str) -> None:
    pixel.rect(img, x, y, w, 2, mix(SEA, shade, 0.75))
    pixel.rect(img, x, y, w, 1, mix(SEA, "#ffffff", 0.55))
    pixel.rect(img, x, y + 2, w, 1, mix(SEA, IRON[0], 0.5))


def far_driftlight() -> np.ndarray:
    """Driftlight from the top of the world: rafts around a lantern house, and one long dock with a ship at its end."""
    f = Rigging(6, 6)
    img = f.blank()
    pixel.over(img, reef(2), 14, 4)
    wood = mix(SEA, "#b9a486", 0.7)
    for x, y, w in ROOFS:
        pixel.rect(img, x - 1, y - 1, w + 2, 5, wood)
    for k, (x, y, w) in enumerate(ROOFS):
        _roof(img, x, y, w, (PINK[2], YELLOW[2], SHALLOW[2])[k % 3])
    pixel.rect(img, 42, 13, 3, 6, mix(SEA, PEARL[2], 0.85))
    pixel.rect(img, 45, 14, 1, 5, mix(SEA, IRON[1], 0.6))
    for y in range(32, 78):
        x = 44 + (y - 32) // 12
        pixel.rect(img, x, y, 2, 1, wood if y % 5 else mix(SEA, IRON[0], 0.4))
    # The Windrunner, small enough to put into a pocket.
    inks = {"c": mix(SEA, YELLOW[2], 0.8), "C": mix(SEA, PEARL[4], 0.85), "h": mix(SEA, "#6a4632", 0.75), "H": mix(SEA, "#a9764c", 0.8)}
    pixel.grid(img, 50, 70, "..cccc..\n.cCCCCc.\n..cccc..\nhhhhhhhh\n.hHHHHh.\n..hhhh..", inks)
    return img


def far_driftlight_lit(awake: bool, frame: int) -> np.ndarray:
    """Its windows and lanterns at night. While the Pearl Core sleeps there are fewer of them."""
    f = Rigging(6, 6)
    img = f.blank()
    colors = [GOLD[2], LANTERNS["pink"][2], GOLD[3], LANTERNS["blue"][2], LANTERNS["mint"][2]]
    for k, (x, y, w) in enumerate(ROOFS):
        if awake or k % 3 == 0:
            pixel.put(img, x + 1, y + 3, colors[k % 5])
            if awake:
                pixel.rect(img, x + 1, y + 3, 2, 1, colors[k % 5])
                pixel.put(img, x, y - 2, colors[(k + 1) % 5])
                pixel.put(img, x + w, y + 1 + k % 2, colors[(k + 2) % 5])
                if (k + frame) % 4 != 1:
                    pixel.put(img, x + w // 2, y + 4, mix(SEA, colors[k % 5], 0.6))
    pixel.rect(img, 42, 11, 3, 2, GOLD[3] if awake else GOLD[1])
    if awake:
        pixel.put(img, 43, 10, GOLD[4])
    for y in range(34, 78, 6 if awake else 12):
        pixel.put(img, 43 + (y - 32) // 12, y, GOLD[2])
    pixel.rect(img, 52, 74, 1, 1, GOLD[3])
    pixel.rect(img, 55, 74, 1, 1, GOLD[3])
    return img


TOWER = ".iii.\ni.I.i\n.iIi.\n.i.i.\n.iIi.\n.i.i.\n.iIi.\ni.i.i\niiIii\ni...i\npPPPp\n.ppp."


def far_towers() -> np.ndarray:
    """The other relay towers, all the way to the flats. A thread runs from each one to the next."""
    f = Rigging(7, 3)
    img = f.blank()
    spots = ((12, 32), (40, 24), (70, 30), (98, 16))
    for a, b in zip(spots, spots[1:]):
        n = b[0] - a[0]
        for i in range(n + 1):
            t = i / n
            pixel.put(img, a[0] + 2 + i, round(a[1] - 11 + (b[1] - a[1]) * t + 16 * t * (1 - t)), mix(SEA, IRON[0], 0.4))
    for x, y in spots:
        pixel.grid(img, x, y - 12, TOWER, {"i": mix(SEA, IRON[1], 0.65), "I": mix(SEA, IRON[3], 0.7), "p": PALE, "P": PALER})
    return img


def far_flats() -> np.ndarray:
    """The Glimmerflats: bars of sand like brush strokes."""
    f = Rigging(6, 3)
    dice = random.Random(5)
    img = f.blank()
    for cx, cy, rx, ry in ((34, 14, 30, 7), (62, 26, 30, 8), (30, 36, 22, 6)):
        d = blob(f, dice, cx, cy, rx, ry, 0.25)
        pixel.paint(img, d > 0, PALE)
        pixel.paint(img, d > 0.25, PALER)
        pixel.paint(img, d > 0.5, BAR)
        pixel.paint(img, d > 0.72, BAR_LIT)
    return img


def beside(img: np.ndarray, columns: int, right: bool) -> np.ndarray:
    """A picture for the sea beside a small map. Things stand on the middle of their cells, and those are inside the
    map: so this one gets an empty half, and the rest of it hangs over the edge."""
    out = pixel.new(columns * 16, img.shape[0])
    pixel.over(out, img, out.shape[1] - img.shape[1] if right else 0, 0)
    return out
