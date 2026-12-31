"""The three relay towers of Skein: masts of old iron that somebody else built, wrapped in rope by the people who found them.

Between two decks a mast is a straight piece of lattice (`mast`). Below the lowest one it goes down to the sea and gets
smaller and bluer on the way (`mast_foot`): that is how one sees how high the village hangs.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from skein_kit import BRASS, HAZE, IRON, LAGOON, LINE, PEARL, PINK, PLANK, POLE, RED, SEA, SHALLOW, TAR, VIOLET, YELLOW, Rigging, mix, tones

BRACE = tones(IRON[0], mix(IRON[1], IRON[0], 0.35), IRON[1], mix(IRON[1], IRON[2], 0.7), IRON[2])
RUST = tones(IRON[0], "#5a3a3a", "#8a5644", "#b57a58", "#d9a57c")
STAMP = "..k..\n.kyk.\nkyYyk\n.kyk.\n..k.."


class Mast(Rigging):
    def leg(self, x: float, y0: int, y1: int, w: int = 7, to: float | None = None) -> np.ndarray:
        """One leg: an iron beam with a lit edge, a groove and rivets. `to` is where it stands at its lower end."""
        img = self.blank()
        for y in range(y0, y1):
            left = round(x + ((x if to is None else to) - x) * (y - y0) / max(1, y1 - y0))
            for k in range(w):
                shade = IRON[4] if k == 0 else IRON[3] if k == 1 else IRON[1] if k == w // 2 else IRON[2] if k < w - 2 else mix(IRON[2], IRON[1], 0.6)
                pixel.put(img, left + k, y, shade)
            if y % 9 == 4 and w > 5:
                pixel.put(img, left + 2, y, IRON[4])
                pixel.put(img, left + 2, y + 1, IRON[0])
        return self.layer(img)

    def bar(self, a: tuple[float, float], b: tuple[float, float], thick: float = 3.0, r: list[str] = BRACE) -> np.ndarray:
        return self.layer(self.tone(self.limb_mask([a, b], [thick, thick]), r))

    def rusted(self, img: np.ndarray, spots: list[tuple[int, int, int]]) -> None:
        """Rust that runs down from a joint."""
        for x, y, n in spots:
            for k in range(n):
                if 0 <= y + k < self.h and 0 <= x < self.w and img[y + k, x, 3]:
                    pixel.put(img, x, y + k, RUST[3] if k == 0 else RUST[2] if k < n * 0.6 else RUST[1])


def lattice(kind: str) -> np.ndarray:
    """Five tiles wide and five high, from the lower edge of one deck to the back of the next one. `open` has no bars in
    the middle: a net hangs there."""
    f = Mast(5, 5, seed=4)
    layers = []
    if kind != "open":
        for y in (0, 39):
            layers += [f.bar((13, y + 3), (67, y + 36), 3.2), f.bar((67, y + 3), (13, y + 36), 3.2)]
    for y in (0, 37, 75):
        if kind != "open" or y != 37:
            layers.append(f.beam(12, y, 56, 5, IRON))
    layers += [f.leg(7, 0, 80), f.leg(66, 0, 80)]
    knots = f.blank()
    for x, y, h in ((6, 33, 13), (65, 35, 11), (65, 8, 6), (6, 62, 7)):
        pixel.over(knots, f.wrap(x, y, 9, h))
    layers.append(f.layer(knots))
    if kind != "open":
        layers += [f.tag(16, 43), f.tag(60, 47, YELLOW)]
    if kind == "ladder":
        layers.append(_ladder(f, 0, 80))
    elif kind == "plain":
        layers += [f.rope([(24, 0), (24, 30), (26, 46), (26, 80)]), f.pulley(25, 47, 4.5), f.grid(STAMP, {"k": IRON[0], "y": BRASS[2], "Y": BRASS[3]}, 37, 37)]
    out = f.done(layers)
    f.rusted(out, [(9, 18, 9), (68, 24, 12), (20, 41, 6), (69, 58, 8), (54, 41, 5)])
    shade = (out[..., 3] > 0) & ((f.yy < 5) | ((f.yy < 8) & ((f.xx + f.yy) % 2 == 0)))
    pixel.paint(out, shade, IRON[0])
    return out


def _ladder(f: Rigging, top: int, low: int) -> np.ndarray:
    """A rope ladder with wooden rungs, fast at both ends."""
    img = f.blank()
    pixel.rect(img, 33, top, 14, low - top, mix(IRON[0], IRON[1], 0.4))
    for y in range(top + 1, low, 5):
        pixel.rect(img, 34, y, 12, 1, PLANK[4])
        pixel.rect(img, 34, y + 1, 12, 1, PLANK[2])
        pixel.rect(img, 34, y + 2, 12, 1, IRON[0])
    for x in (33, 45):
        for y in range(top, low):
            pixel.put(img, x, y, TAR[4] if y % 3 == 0 else TAR[3])
            pixel.put(img, x + 1, y, TAR[2] if y % 3 else TAR[1])
    return f.layer(img)


def mast_foot() -> np.ndarray:
    """The last piece, all the way down into the lagoon. Its legs come together, because they are so far away."""
    f = Mast(5, 9, seed=6)
    y1 = 132

    def x_at(side: int, y: float) -> float:
        share = y / y1
        return 40 + side * (30 - 20 * (1 - (1 - share) * (1 - share)))

    levels = [0, 40, 70, 93, 110, 122, y1]
    layers = []
    for a, b in zip(levels, levels[1:]):
        thick = 3.0 if a < 40 else 2.2 if a < 93 else 1.4
        layers += [f.bar((x_at(-1, a), a), (x_at(1, b), b), thick), f.bar((x_at(1, a), a), (x_at(-1, b), b), thick)]
    legs = f.blank()
    for side in (-1, 1):
        for y in range(y1):
            w = 7 if y < 30 else 6 if y < 60 else 4 if y < 90 else 3 if y < 115 else 2
            left = round(x_at(side, y) - w / 2)
            for k in range(w):
                pixel.put(legs, left + k, y, IRON[4] if k == 0 else IRON[3] if k == 1 and w > 3 else IRON[2] if k < w - 1 else IRON[1])
    bars = f.blank()
    for y in levels[:-1]:
        pixel.rect(bars, round(x_at(-1, y)), y, round(x_at(1, y) - x_at(-1, y)), 3 if y < 70 else 2, IRON[2])
        pixel.rect(bars, round(x_at(-1, y)), y, round(x_at(1, y) - x_at(-1, y)), 1, IRON[3])
    layers += [f.layer(bars), f.layer(legs)]
    img = pixel.stack(layers, LINE)
    # Deeper and deeper into the haze, in bands with broken borders.
    out = img.copy()
    steps = [(0, 0.33), (18, 0.42), (40, 0.52), (62, 0.62), (84, 0.72), (104, 0.8), (120, 0.88)]
    haze = mix(HAZE, SEA, 0.5)
    for (y, part) in steps:
        far = _toward(img, haze, part)
        rows = (f.yy >= y + 2) | ((f.yy >= y) & ((f.xx + f.yy) % 2 == 0))
        out[rows] = far[rows]
    # Where it stands on its reef there is a ring of pale water.
    foot = f.blank()
    d = ((f.xx + 0.5 - 40) / 19) ** 2 + ((f.yy + 0.5 - 134) / 6.5) ** 2
    pixel.paint(foot, d < 1, mix(SEA, SHALLOW[2], 0.32))
    pixel.paint(foot, (d < 1) & (d > 0.66) & ((f.xx * 3 + f.yy * 5) % 7 < 3), mix(SEA, SHALLOW[3], 0.5))
    pixel.paint(foot, (d < 0.4) & ((f.xx + f.yy * 2) % 5 == 0), mix(SEA, LAGOON[0], 0.4))
    pixel.over(foot, out)
    return foot


def _toward(img: np.ndarray, color: str, part: float) -> np.ndarray:
    out = img.copy()
    solid = img[..., 3] > 0
    goal = np.array(pixel.rgb(color), dtype=float)
    out[solid, :3] = (img[solid, :3] * (1 - part) + goal * part + 0.5).astype(np.uint8)
    return out


def joists(columns: int) -> np.ndarray:
    """What is seen of the logs under a deck, and the ends of ropes nobody has cut off."""
    f = Rigging(columns, 1, seed=columns)
    img = f.blank()
    pixel.rect(img, 0, 0, f.w, 3, TAR[0])
    for x in range(1, f.w, 8):
        ends = pixel.disc(f.w, f.h, x + 2.5, 2.6, 2.9)
        pixel.paint(img, ends, POLE[1])
        pixel.paint(img, ends & (f.yy > 0) & (f.yy < 5) & (f.xx > x) & (f.xx < x + 4), POLE[2])
        pixel.put(img, x + 1, 1, POLE[3])
        pixel.put(img, x + 2, 2, POLE[1])
    for k, x in enumerate(range(6, f.w, 21)):
        n = 6 + (k * 5 + columns) % 7
        for y in range(3, 3 + n):
            pixel.put(img, x + (0, 0, 1, 1, 0)[y // 2 % 5], y, TAR[3] if y % 3 else TAR[4])
    return img


def brace(right: bool) -> np.ndarray:
    """A strut from the corner of a deck to its mast, three tiles wide and two high, with a stay of rope."""
    f = Rigging(3, 2)
    layers = [f.sagging((9, 0), (47, 25), 4), f.strut((15, -2), (50, 26), 5)]
    layers.append(f.wrap(22, 2, 6, 7))
    img = f.done(layers)
    return pixel.flip(img) if right else img


# What stands on top of the two smaller towers ------------------------------------------------------

def dish(f: Rigging, cx: float, cy: float, r: float, turn: int) -> np.ndarray:
    """A signal dish seen from the side of its bowl. `turn` is -1 when it looks left."""
    img = f.blank()
    dx, dy = (f.xx + 0.5 - cx) / (r * 0.72), (f.yy + 0.5 - cy) / r
    bowl = dx * dx + dy * dy <= 1
    pixel.paint(img, bowl, IRON[3])
    pixel.paint(img, bowl & (dx * turn > 0.35), IRON[4])
    pixel.paint(img, bowl & (dx * turn < -0.2), IRON[2])
    inner = ((f.xx + 0.5 - cx - turn * r * 0.1) / (r * 0.52)) ** 2 + dy * dy / 0.62 <= 1
    pixel.paint(img, inner, IRON[1])
    pixel.paint(img, inner & (dy > 0.1), IRON[2])
    pixel.paint(img, inner & (dy > 0.5), mix(IRON[2], IRON[3], 0.6))
    return f.layer(img)


def head_west() -> np.ndarray:
    """The top of the western mast: a crossarm with pulleys, a dish full of rain, and a pennant."""
    f = Mast(5, 7, seed=12)
    layers = [f.bar((26, 34), (54, 62), 3), f.bar((54, 34), (26, 62), 3), f.bar((16, 64), (64, 110), 3.2), f.bar((64, 64), (16, 110), 3.2)]
    layers += [f.beam(20, 60, 40, 5, IRON), f.beam(8, 34, 64, 5, IRON), f.beam(12, 107, 56, 5, IRON)]
    layers += [f.leg(22, 30, 62, 5, 17), f.leg(53, 30, 62, 5, 58), f.leg(16, 62, 112, 6, 7), f.leg(58, 62, 112, 6, 66)]
    layers += [f.pole(38, 6, 3, 30, IRON), dish(f, 40, 26, 9, -1)]
    layers += [f.rope([(12, 38), (12, 58)]), f.pulley(13, 41, 4.4), f.rope([(68, 38), (68, 70), (66, 86)]), f.pulley(68, 41, 4.4)]
    layers += [f.sail([(41, 4), (60, 8), (41, 14)], PINK, 5), f.wrap(16, 58, 8, 9), f.wrap(57, 58, 8, 9), f.tag(25, 66, PINK)]
    nest = f.grid("..n.n..n..\n.nmnmnmnn.\nnmnmmnmnmn\n.nnmnnmnn.", {"n": POLE[3], "m": POLE[1]}, 50, 30)
    layers.append(nest)
    out = f.done(layers)
    f.rusted(out, [(20, 40, 10), (55, 44, 8), (10, 84, 12), (69, 92, 9), (40, 36, 4)])
    return out


def head_east() -> np.ndarray:
    """The top of the eastern mast: two old aerials with glass bells, and a wind wheel somebody made from spoons."""
    f = Mast(5, 7, seed=13)
    layers = [f.bar((16, 58), (64, 108), 3.2), f.bar((64, 58), (16, 108), 3.2), f.beam(12, 56, 56, 5, IRON), f.beam(12, 107, 56, 5, IRON)]
    layers += [f.leg(17, 24, 58, 5, 12), f.leg(58, 14, 58, 5, 63), f.leg(12, 58, 112, 6, 7), f.leg(62, 58, 112, 6, 66)]
    layers.append(f.beam(17, 40, 46, 4, IRON))
    for x, y in ((18, 20), (60, 10)):
        bells = f.blank()
        for k in range(3):
            pixel.rect(bells, x - 3 + k % 2, y - 8 + k * 4, 7 - k % 2 * 2, 3, SHALLOW[3])
            pixel.rect(bells, x - 3 + k % 2, y - 8 + k * 4, 2, 1, SHALLOW[4])
            pixel.rect(bells, x + 1, y - 7 + k * 4, 2, 2, SHALLOW[1])
        layers.append(f.layer(bells))
    layers += [f.sagging((21, 16), (57, 8), 7), f.wrap(11, 54, 8, 9), f.wrap(62, 54, 8, 9), f.tag(40, 46, VIOLET)]
    wheel = f.blank()
    for k in range(8):
        a = k * np.pi / 4 + 0.3
        c, s = float(steady.cos(a)), float(steady.sin(a))
        pixel.paint(wheel, f.stroke((39, 34), (39 + 8 * c, 34 + 8 * s)), IRON[3])
        x, y = round(39 + 9 * c), round(34 + 9 * s)
        pixel.rect(wheel, x - 1, y - 1, 3, 3, (PEARL[2], RED[3], YELLOW[2], PEARL[2])[k % 4])
        pixel.put(wheel, x - 1, y - 1, PEARL[4])
    layers.append(f.layer(wheel))
    layers.append(f.pulley(39.5, 34.5, 2.4))
    out = f.done(layers)
    f.rusted(out, [(14, 44, 9), (64, 30, 10), (9, 80, 12), (69, 76, 14)])
    return out


def relay_above() -> np.ndarray:
    """Relay Top from below, seen from the highest deck: a round floor of logs, its railing, and the backs of the dishes."""
    f = Mast(11, 7, seed=21)
    cx = 88
    layers = [f.bar((64, 64), (112, 104), 3.2), f.bar((112, 64), (64, 104), 3.2)]
    # The upper side is a thin edge; most of what one sees is the underside.
    rim = f.blank()
    d = ((f.xx + 0.5 - cx) / 78) ** 2 + ((f.yy + 0.5 - 50) / 13) ** 2
    pixel.paint(rim, d < 1, mix(POLE[1], TAR[0], 0.35))
    around = np.floor((f.xx - cx) / 7.0 + 100).astype(int)
    pixel.paint(rim, (d < 0.86) & (around % 2 == 0), mix(POLE[1], POLE[2], 0.4))
    pixel.paint(rim, (d < 0.86) & ((f.xx - cx) % 14 == 0), TAR[0])
    pixel.paint(rim, (d < 1) & (d >= 0.86) & (f.yy >= 50), POLE[2])
    layers.append(f.layer(rim))
    edge = f.blank()
    bow = np.round(40 + 9 * ((f.xx + 0.5 - cx) / 78) ** 2 * 1.2)
    inside = np.abs(f.xx + 0.5 - cx) < 78
    for k, shade in enumerate((POLE[4], POLE[3], POLE[2], POLE[2], POLE[1])):
        pixel.paint(edge, inside & (f.yy == bow + k), shade)
    pixel.paint(edge, inside & (f.yy > bow) & (f.yy < bow + 5) & (f.xx % 16 < 3), TAR[2])
    pixel.paint(edge, inside & (f.yy > bow) & (f.yy < bow + 5) & (f.xx % 16 == 0), TAR[3])
    pixel.paint(edge, inside & (f.yy == bow + 2) & (f.xx % 16 == 9), PEARL[4])
    layers.append(f.layer(edge))
    for x in (14, 40, 66, 110, 136, 161):
        y = int(40 + 9 * ((x + 0.5 - cx) / 78) ** 2 * 1.2)
        layers.append(f.pole(x, y - 14, 3, 15))
    for y0 in (0, 7):
        pts = [(x, 40 + 9 * ((x - cx) / 78) ** 2 * 1.2 - 12 + y0) for x in range(15, 163, 4)]
        layers.append(f.rope(pts))
    layers += [f.leg(56, 62, 112, 7), f.leg(113, 62, 112, 7), f.beam(60, 60, 56, 5, IRON)]
    hatch = f.blank()
    pixel.rect(hatch, 78, 46, 20, 16, TAR[0])
    pixel.rect(hatch, 80, 48, 16, 14, "#101a2c")
    layers.append(f.layer(hatch))
    ladder = f.blank()
    for y in range(48, 112, 5):
        pixel.rect(ladder, 82, y, 12, 1, PLANK[4])
        pixel.rect(ladder, 82, y + 1, 12, 1, PLANK[2])
        pixel.rect(ladder, 82, y + 2, 12, 1, PLANK[0])
    for x in (81, 93):
        for y in range(47, 112):
            pixel.put(ladder, x, y, TAR[4] if y % 3 == 0 else TAR[3])
            pixel.put(ladder, x + 1, y, TAR[2] if y % 3 else TAR[1])
    layers.append(f.layer(ladder))
    back = [f.pole(52, 8, 4, 26, IRON), dish(f, 50, 14, 13, -1), f.pole(122, 12, 4, 24, IRON), dish(f, 126, 16, 11, 1), f.wrap(51, 26, 6, 5)]
    return f.done(back + layers)
