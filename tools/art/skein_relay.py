"""Relay Top: the old signal relay, and the few things that people have carried up there and tied down.

The relay is one picture for each state. What shines in it is a picture of its own over the same foot (`relay_light`).
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from skein_houses import House
from skein_kit import (BRASS, CORAL, CREAM, GLOW, GOLD, IRON, LANTERNS, PEARL, PINK, PLANK, POLE, SHALLOW, TAR, VIOLET, YELLOW, curve, mix, tones)
from skein_masts import STAMP, Mast, dish
from skein_things import grounded

PRISM = tones("#2a4c78", "#5a93c4", "#8fd0ea", "#c9f2f6", "#ffffff")
SLEEPING = tones("#26384e", "#4a667e", "#6c8c9e", "#93b2ba", "#b8d0d2")
W, H = 7, 7
CX, TOP = 56, 16  # the middle of the mast, and the tip of the prism


def _prism(f: Mast, lit: bool) -> list[np.ndarray]:
    """A prism of glass as tall as a child, in a frame of iron. Its three faces turn the light three ways."""
    r = PRISM if lit else SLEEPING
    img = f.blank()
    body = pixel.poly(f.w, f.h, [(CX, TOP), (CX + 9, TOP + 9), (CX + 9, TOP + 22), (CX, TOP + 31), (CX - 9, TOP + 22), (CX - 9, TOP + 9)])
    pixel.paint(img, body, r[2])
    pixel.paint(img, body & (f.xx < CX - 3), r[3])
    pixel.paint(img, body & (f.xx > CX + 3), r[1])
    pixel.paint(img, body & (f.xx == CX - 4), r[4])
    pixel.paint(img, body & (f.xx == CX + 3), mix(r[1], r[0], 0.4))
    pixel.paint(img, body & (f.yy < TOP + 10) & (f.xx <= CX), r[4])
    pixel.paint(img, body & (f.yy < TOP + 10) & (f.xx > CX), r[2])
    pixel.paint(img, body & (f.yy > TOP + 21) & (f.xx <= CX), r[2])
    pixel.paint(img, body & (f.yy > TOP + 21) & (f.xx > CX), mix(r[1], r[0], 0.5))
    if not lit:  # salt and dust, wiped away in one place
        pixel.paint(img, body & ((f.xx * 3 + f.yy * 7) % 11 < 2) & (f.yy > TOP + 14), SLEEPING[1])
        pixel.paint(img, body & (np.abs(f.xx - CX + 5) < 2) & (f.yy > TOP + 14) & (f.yy < TOP + 20), PRISM[2])
    frame = f.blank()
    for side in (-1, 1):
        x = CX + side * 13 - (2 if side > 0 else 0)
        pixel.rect(frame, x, TOP - 2, 3, 34, IRON[2])
        pixel.rect(frame, x, TOP - 2, 1, 34, IRON[4])
    for y in (TOP - 4, TOP + 31):
        pixel.rect(frame, CX - 13, y, 27, 3, IRON[2])
        pixel.rect(frame, CX - 13, y, 27, 1, IRON[4])
    pixel.rect(frame, CX - 2, TOP - 10, 4, 7, BRASS[2])
    pixel.rect(frame, CX - 2, TOP - 10, 1, 7, BRASS[3])
    return [f.layer(img), f.layer(frame)]


def relay(running: bool) -> np.ndarray:
    """A mast on four feet with a prism at its head, two dishes that look at the horizon, and a chest of switches. Dead,
    one dish hangs and gulls have moved in. Running, everything is where the drawings want it, and the ropes are new."""
    f = Mast(W, H, seed=27)
    layers = [f.pole(CX - 1, 0, 3, 8, IRON)]
    # The far feet, the bracing, then the near ones.
    layers += [f.bar((CX - 9, 52), (CX - 21, 103), 4), f.bar((CX + 9, 52), (CX + 21, 103), 4)]
    layers += [f.bar((CX - 16, 66), (CX + 20, 90), 3), f.bar((CX + 16, 66), (CX - 20, 90), 3)]
    layers += [f.leg(CX - 15, 50, 109, 7, CX - 31), f.leg(CX + 9, 50, 109, 7, CX + 25)]
    layers += [f.beam(CX - 24, 78, 48, 5, IRON), f.beam(CX - 19, 49, 38, 6, IRON)]
    # Arms for the dishes.
    layers += [f.bar((CX - 14, 52), (21, 40), 4, IRON), f.bar((CX + 14, 52), (92, 40), 4, IRON)]
    if running:
        layers += [dish(f, 17, 32, 15, -1), dish(f, 95, 32, 15, 1)]
        layers += [f.grid("..gG\ngGGg\n..gG", {"g": BRASS[2], "G": BRASS[3]}, 6, 31), f.grid("Gg..\ngGGg\nGg..", {"g": BRASS[2], "G": BRASS[3]}, 103, 31)]
    else:
        layers += [dish(f, 17, 32, 15, -1), f.rope([(92, 40), (95, 50)], thick=2), dish(f, 93, 62, 13, 1)]
        layers.append(f.grid("..gG\ngGGg\n..gG", {"g": IRON[2], "G": IRON[3]}, 6, 31))
        layers.append(f.grid("....n...n...\n..nmnnmnmnn.\n.nmnmmnmnmnn\nnmnnmnmmnmmn\n.nnmnnmnnmn.", {"n": POLE[3], "m": POLE[1]}, 10, 13))
        layers.append(f.grid("ff.\n.fF\n..f", {"f": PEARL[1], "F": PEARL[3]}, 24, 8))
    layers += _prism(f, running)
    # The chest of switches: Tidewright work, with the maker's stamp, mended by three generations of riggers.
    layers.append(f.layer(_chest(f, running)))
    rope = CREAM if running else TAR
    layers += [f.rope(curve((CX - 12, 52), (CX - 13, 86), 0, 4), rope), f.rope(curve((CX + 12, 52), (CX + 13, 84), 0, 4), rope)]
    layers += [f.wrap(CX - 21, 74, 9, 11, rope), f.wrap(CX + 13, 74, 9, 11, rope), f.wrap(CX - 32, 100, 9, 6), f.wrap(CX + 23, 100, 9, 6)]
    if running:
        layers += [f.tag(CX - 22, 86, PINK), f.tag(CX + 19, 86, YELLOW)]
    else:
        # Loose ends, and one wire that has been pulled out.
        layers += [f.rope([(CX + 20, 64), (CX + 30, 74), (CX + 27, 84), (CX + 34, 92)], [IRON[0], IRON[1], IRON[2], CORAL[2], CORAL[3]], 1), f.rope([(30, 46), (28, 60), (31, 70)], thick=1)]
    out = f.done(layers)
    f.rusted(out, [(CX - 17, 60, 9), (CX + 20, 70, 12), (CX - 28, 92, 8)] + ([] if running else [(12, 40, 7), (CX + 4, 50, 8), (90, 66, 7), (CX - 8, 80, 6)]))
    return grounded(f, out, CX + 2, 108, 40, 4)


def _chest(f: Mast, running: bool) -> np.ndarray:
    img = f.blank()
    x, y, w, h = CX - 12, 80, 25, 26
    pixel.rect(img, x, y, w, h, IRON[2])
    pixel.rect(img, x, y, w, 2, IRON[4])
    pixel.rect(img, x, y, 2, h, IRON[3])
    pixel.rect(img, x + w - 3, y + 2, 3, h - 2, IRON[1])
    pixel.rect(img, x, y + h - 2, w, 2, IRON[1])
    pixel.rect(img, x + 4, y + 5, 16, 9, "#142236")
    needle = ((8, 12), (9, 9), (11, 7), (13, 6)) if running else ((8, 12), (7, 11), (6, 11), (6, 12))
    pixel.rect(img, x + 5, y + 12, 14, 1, IRON[1])
    for k in range(4):
        pixel.put(img, x + 7 + k * 3, y + 6 + (0, 0, 0, 0)[k], PEARL[1])
    for nx, ny in needle:
        pixel.put(img, x + nx + 1, y + ny, GOLD[3] if running else PEARL[1])
    pixel.over(img, f.grid(STAMP, {"k": IRON[0], "y": BRASS[2], "Y": BRASS[3]}, x + 9, y + 17))
    for k in (4, 17):
        pixel.rect(img, x + k, y + 17, 3, 5, IRON[0])
        up = running or k == 4
        pixel.rect(img, x + k, y + (16 if up else 20), 3, 2, BRASS[2])
        pixel.put(img, x + k, y + (16 if up else 20), BRASS[4])
    return img


def relay_light(frame: int) -> np.ndarray:
    """The running relay by night: the prism, and three thin colors that wander over the frame."""
    f = Mast(W, H, seed=27)
    out = f.blank()
    d = steady.hypot(f.xx + 0.5 - CX, (f.yy + 0.5 - TOP - 15) * 0.86)
    reach = (24, 26, 28, 26)[frame]
    pixel.paint(out, (d < reach) & (d > 14) & ((f.xx * 2 + f.yy * 3 + frame) % 7 == 0), "#4a7fc0")
    pixel.paint(out, (d < reach - 6) & (d > 12) & ((f.xx * 3 + f.yy + frame * 2) % 5 == 0), PRISM[1])
    body = f.blank()
    pixel.over(body, f.done(_prism(f, True)[:1]))
    pixel.over(out, body)
    # A bright line runs down inside the glass.
    y = TOP + 7 + frame * 5
    pixel.rect(out, CX - 7, y, 14, 1, PRISM[4])
    pixel.rect(out, CX - 5, y + 1, 10, 1, PRISM[3])
    # What leaves the glass: gold to the left, pale green up, violet to the right.
    for k in range(3 + frame):
        pixel.put(out, CX - 12 - k * 3, TOP + 10 + k, GOLD[3])
        pixel.put(out, CX - 13 - k * 3, TOP + 10 + k, GOLD[2])
        pixel.put(out, CX + 12 + k * 3, TOP + 10 + k, LANTERNS["violet"][3])
        pixel.put(out, CX + 13 + k * 3, TOP + 10 + k, LANTERNS["violet"][2])
    for k in range(2 + frame % 2):
        pixel.put(out, CX, TOP - 11 - k * 2, GLOW[4])
        pixel.put(out, CX, TOP - 12 - k * 2, GLOW[3])
    # The dial of the switch chest.
    pixel.rect(out, CX - 7, 86, 14, 1, mix(GOLD[1], "#142236", 0.4))
    for nx, ny in ((8, 12), (9, 9), (11, 7), (13, 6)):
        pixel.put(out, CX - 12 + nx + 1, 80 + ny, GOLD[3])
    for k in (-8, 5):
        if (frame + (k > 0)) % 2 == 0:
            pixel.rect(out, CX + k, 96, 3, 2, GOLD[2])
    return out


def relay_dish_light(frame: int) -> np.ndarray:
    """A small lamp in front of each dish. They wink at the other towers, first one and then the other."""
    f = Mast(W, H, seed=27)
    out = f.blank()
    for n, x in enumerate((5, 104)):
        on = (frame + n * 2) % 4 < 2
        pixel.rect(out, x, 31, 3, 3, GOLD[3] if on else GOLD[1])
        if on:
            pixel.put(out, x, 31, GOLD[4])
            for dx, dy in ((1, -3), (1, 5), (-3 if n == 0 else 5, 1)):
                pixel.put(out, x + dx, 31 + dy, GOLD[1])
    return out


def relay_beam(frame: int) -> np.ndarray:
    """Signals on their way: rings that leave the dish toward the next tower, thinner and thinner."""
    f = Mast(3, 3)
    out = f.blank()
    for k in range(3):
        r = 8 + k * 14 + frame * 3.5
        d = steady.hypot(f.xx + 0.5 - 46, f.yy + 0.5 - 24)
        ring = (np.abs(d - r) < 0.7) & (np.abs(f.yy + 0.5 - 24) < 3 + r * 0.42) & (f.xx < 44)
        pixel.paint(out, ring & ((f.yy + k) % (1 + k + (frame > 2)) == 0), (GLOW[3], SHALLOW[2], SHALLOW[1])[k])
    return out


def storm_nest(frame: int) -> np.ndarray:
    """What the storm elementals have carried together under the relay: rags of cloud, a lantern string, small sparks."""
    f = House(5, 2)
    img = f.blank()
    heads = ((14, 23, 13, 6), (33, 20, 17, 9), (54, 22, 15, 8), (68, 25, 10, 4))
    body = np.zeros((f.h, f.w), bool)
    for k, (cx, cy, rx, ry) in enumerate(heads):
        x = cx + (0, 1, 1, 0)[(frame + k) % 4]
        body |= ((f.xx + 0.5 - x) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 < 1
    pixel.paint(img, body, "#7f8fb4")
    pixel.paint(img, body & ~pixel.shift(body, 1, 2), "#a9b8d6")
    pixel.paint(img, body & ~pixel.shift(body, 0, -3), "#56658e")
    papers = [f.paper(x, y, color, False) for color, x, y in (("gold", 20, 17), ("pink", 38, 19), ("blue", 53, 18))]
    return f.done([f.layer(img), *papers])


def storm_spark(frame: int) -> np.ndarray:
    """Its sparks: pale blue, and harmless unless one is made of iron."""
    f = House(5, 2)
    out = f.blank()
    paths = (((10, 12), (14, 16), (11, 19), (16, 24)), ((44, 8), (41, 13), (46, 15), (43, 21)), ((66, 14), (62, 18), (67, 21), (64, 27)), ((28, 10), (32, 14), (29, 18), (34, 22)))
    path = paths[frame]
    for a, b in zip(path, path[1:]):
        pixel.paint(out, f.stroke(a, b), "#eaf6ff")
    other = paths[(frame + 2) % 4]
    pixel.paint(out, f.stroke(other[0], other[1]), "#9fd0ff")
    return out


def knot_tag() -> np.ndarray:
    """The knot that holds the first wire: tied by one, checked by another, and both names on one tag. It is a large
    tag, because one of them writes large."""
    f = House(2, 2)
    layers = [f.pole(12, 8, 5, 23), f.board(4, 12, 24, 4)]
    layers += [f.coil(14.5, 17, 8, 6.5, CREAM, 0.12), f.rope([(8, 13), (20, 21)], CREAM, 3, True), f.rope([(20, 13), (8, 21)], CREAM, 3, True)]
    tag = f.blank()
    pixel.rect(tag, 17, 20, 13, 9, CREAM[3])
    pixel.rect(tag, 17, 28, 13, 1, CREAM[2])
    pixel.rect(tag, 29, 20, 1, 9, CREAM[2])
    pixel.put(tag, 18, 21, TAR[0])
    pixel.grid(tag, 20, 22, "bbb.bb.b\n........\n........\ntt.ttt.t", {"b": IRON[1], "t": CORAL[1]})
    pixel.rect(tag, 19, 26, 7, 1, CORAL[1])
    layers += [f.layer(tag)]
    return grounded(f, f.done(layers), 16, 31, 9, 1.6)


def gus_post() -> np.ndarray:
    """The post that Gus likes. It has been polished, at the height of his arms, by nineteen years of liking it."""
    f = House(1, 3)
    layers = [f.pole(1, 2, 6, 44), f.wrap(0, 38, 8, 7), f.wrap(0, 34, 8, 3, CREAM), f.wrap(0, 9, 8, 4)]
    worn = f.blank()
    pixel.rect(worn, 1, 18, 6, 11, PLANK[3])
    pixel.rect(worn, 2, 18, 2, 11, PLANK[4])
    pixel.rect(worn, 6, 18, 1, 11, PLANK[2])
    layers += [worn, f.pearl(2, 0, True), f.tag(8, 11, YELLOW), f.tag(8, 38, CREAM)]
    return grounded(f, f.done(layers), 6, 46.2, 6, 1.5)


def windsock(frame: int) -> np.ndarray:
    """A sock of old sail on a pole. It is never quite empty up here."""
    f = House(3, 4)
    layers = [f.pole(4, 6, 3, 57), f.wrap(3, 54, 5, 7), f.pearl(4, 3), f.rope([(6, 10), (11, 8)], thick=1), f.rope([(6, 18), (11, 18)], thick=1)]
    lift = ((0, 1, 2, 3), (0, 0, 1, 1), (0, -1, 0, 1), (0, 1, 1, 0))[frame]
    sock = f.blank()
    for x in range(11, 45):
        t = (x - 11) / 33
        part = t * 3
        k = min(2, int(part))
        dy = lift[k] + (lift[k + 1] - lift[k]) * (part - k) + t * 3
        top, low = round(8 + t * 3 + dy), round(19 - t * 4 + dy)
        r = PINK if int(t * 5) % 2 == 0 else PEARL
        for y in range(top, low):
            share = (y - top) / max(1, low - top)
            pixel.put(sock, x, y, r[3] if share < 0.3 else r[2] if share < 0.7 else r[1])
    pixel.rect(sock, 11, 8, 1, 11, IRON[3])
    layers.append(f.layer(sock))
    return grounded(f, f.done(layers), 7, 62.4, 6, 1.6)


def hatch() -> np.ndarray:
    """The way down: a square hole in the logs, with the two ends of a ladder over its rim."""
    f = House(2, 2)
    img = f.blank()
    pixel.rect(img, 2, 5, 28, 26, TAR[0])
    pixel.rect(img, 3, 6, 26, 24, PLANK[3])
    pixel.rect(img, 3, 6, 26, 1, PLANK[4])
    pixel.rect(img, 3, 28, 26, 2, PLANK[1])
    pixel.rect(img, 27, 7, 2, 21, PLANK[1])
    pixel.rect(img, 6, 9, 20, 18, TAR[0])
    pixel.rect(img, 7, 10, 18, 17, "#123a5c")
    pixel.rect(img, 7, 10, 18, 4, "#0c2440")
    for y in (13, 17, 21, 25):
        pixel.rect(img, 10, y, 12, 1, PLANK[3])
        pixel.rect(img, 10, y + 1, 12, 1, PLANK[1])
    for x in (9, 21):
        for y in range(6, 28):
            pixel.put(img, x, y, TAR[4] if y % 3 == 0 else TAR[3])
            pixel.put(img, x + 1, y, TAR[2] if y % 3 else TAR[1])
        pixel.rect(img, x - 1, 28, 4, 2, TAR[2])
    for x, y in ((4, 7), (26, 7), (4, 28), (26, 28)):
        pixel.put(img, x, y, PEARL[4])
    return img


def lunch_pail() -> np.ndarray:
    """Gus has his lunch sent up, and the pail sent down again on a string, so that he need not go himself."""
    f = House(1, 1)
    return f.done([f.rope([(5, 6), (8, 2), (11, 6)], thick=1), f.grid("33333333\n21212121\n32222221\n32BB2221\n32BB2221\n.222221.", {"1": VIOLET[1], "2": VIOLET[2], "3": VIOLET[3], "B": YELLOW[2]}, 4, 7), f.rope([(12, 12), (15, 14)], thick=1)])


def tied_stool() -> np.ndarray:
    """The stool of the relay-minder. It is tied to the floor at four corners, and it has a belt."""
    f = House(1, 1)
    layers = [f.pole(3, 8, 2, 6), f.pole(11, 8, 2, 6), f.board(1, 5, 14, 4, VIOLET, False), f.rope([(1, 12), (4, 14)], thick=2), f.rope([(14, 12), (11, 14)], thick=2)]
    layers.append(f.rope([(3, 6), (8, 10), (13, 6)], CREAM, 2, True))
    return grounded(f, f.done(layers), 9, 15, 7, 1.3)
