"""Draws the battle backgrounds of Crownhaven Atoll above the water, 640x240: the reef, the Causeway, the Royal
Museum of Kingsreach and the Test Vault of Glasswater.

As in `make_backgrounds.py` the horizon lies near y = 92, the ground starts at y = 120 and is pale and calm from
y = 140 to 225, and the middle 320 pixels hold the one thing that names the place.
"""

from __future__ import annotations

import sys

import numpy as np

import glass_vault_things as testing
import museum_furniture as museum
import pixel
import steady
from crownhaven_scenery import (BLOOM, BLUE, BRASS, CRYSTAL, HAZE, LAGOON, RAMP, SAND, SKY, SKY_AT, STONE, WHITE, arm, balustrade, billow, crystal, crystal_lamp, far, glasswater, halo,
                                gulls, kingsreach, lagoon, mix, newel, reflect, sail, storm, surf, tram, tub, wisps)
from make_backgrounds import GROUND_Y, SEA_Y, XX, YY, noise
from make_backgrounds_cay import dashes, depth, patches
from make_picture_ship_deck import fit
from mistwood_scenery import PAPER, paving, rope, solid, wash
from scenery import H, W, bands
from undertow_well import smooth


# Living reef ---------------------------------------------------------------------------------------

CORALS = {"rose": RAMP["coral_pink"] + ["#ffd9c8"], "gold": RAMP["coral_gold"] + ["#fff2c4"], "violet": RAMP["violet"], "plum": RAMP["plum"] + ["#eecbe8"],
          "sea": [LAGOON[0], "#22888f", "#46b9a8", "#97e0c0", "#e2fae8"], "leaf": ["#2a4f3a", "#4f8a4c", "#86b85a", "#c0dc80", "#eef6bc"]}


def brain(img: np.ndarray, x: float, foot: float, r: float, ramp: list[str]) -> None:
    """A round coral with winding furrows."""
    d = ((XX + 0.5 - x) / r) ** 2 + ((YY + 0.5 - foot) / (r * 0.86)) ** 2
    body = (d <= 1) & (YY < foot)
    solid(img, body, ramp, 1)
    light = -0.55 * (XX + 0.5 - x) / r - 0.75 * (YY + 0.5 - foot + r * 0.4) / r
    pixel.paint(img, body & (light > 0.34), ramp[3])
    pixel.paint(img, body & (light < -0.42), ramp[1])
    if r > 5:
        a = steady.arctan2(YY + 0.5 - foot, XX + 0.5 - x)
        maze = steady.sin(np.sqrt(d) * r * 1.5 + 1.8 * steady.sin(a * 5 + x) + steady.sin(a * 11))
        pixel.paint(img, body & (maze > 0.45) & (d < 0.86), ramp[1])
        pixel.paint(img, body & (maze > 0.45) & (d < 0.86) & (light > 0.2), ramp[2])


def antler(img: np.ndarray, x: float, foot: float, tall: float, ramp: list[str], rng: np.random.Generator) -> None:
    """A coral that grows like antlers, pale at its tips."""
    layer = pixel.new(W, H)
    tips = []

    def grow(px: float, py: float, a: float, long: float, thick: float, left: int) -> None:
        qx, qy = px + steady.cos(a) * long, py + steady.sin(a) * long
        limb = PAPER.limb_mask([(px, py), (qx, qy)], [thick, thick * 0.8])
        pixel.paint(layer, limb, ramp[2])
        pixel.paint(layer, limb & ~pixel.shift(limb, 1, 1), ramp[3])
        pixel.paint(layer, limb & ~pixel.shift(limb, -1, 0), ramp[1])
        if left:
            for way in (-1, 1):
                grow(qx, qy, a + way * rng.uniform(0.3, 0.62), long * rng.uniform(0.6, 0.85), thick * 0.78, left - 1)
        else:
            tips.append((qx, qy))

    for k in range(3):
        grow(x + (k - 1) * tall * 0.14, foot, -np.pi / 2 + (k - 1) * 0.55 + rng.uniform(-0.1, 0.1), tall * 0.36, max(1.6, tall * 0.13), 2)
    for px, py in tips:
        pixel.put(layer, int(px), int(py), ramp[4])
        pixel.put(layer, int(px), int(py) - 1, ramp[4])
    pixel.over(img, pixel.outline(layer, {}, ramp[0]))


def fan(img: np.ndarray, x: float, foot: float, r: float, ramp: list[str], lean: float = 0.0) -> None:
    """A sea fan: a flat net on a short stem."""
    cy = foot - r * 0.95
    dx, dy = XX + 0.5 - x - lean * (foot - YY), YY + 0.5 - cy
    a = steady.arctan2(YY + 0.5 - foot, dx)
    d = steady.hypot(dx / r, dy / (r * 0.94))
    body = (d < 1 + 0.07 * steady.sin(a * 17 + x)) & (YY < foot - 1)
    pixel.paint(img, pixel.grow(body) & ~body, ramp[0])
    pixel.paint(img, body, ramp[1])
    far_ = steady.hypot(dx, YY + 0.5 - foot)
    ribs = np.abs(((a * 57.3) % 15) - 7.5) < 60 / np.maximum(far_, 4)
    pixel.paint(img, body & ribs, ramp[2])
    pixel.paint(img, body & (far_ % 4 < 1), ramp[2])
    pixel.paint(img, body & ribs & (dx + dy < -r * 0.1), ramp[3])
    pixel.rect(img, round(x) - 1, round(foot) - 3, 2, 4, ramp[0])


def tubes(img: np.ndarray, x: int, foot: int, tall: int, ramp: list[str]) -> None:
    """Sponges like organ pipes."""
    for dx, h, w in ((-7, 0.62, 5), (6, 0.74, 5), (-2, 1.0, 6), (3, 0.5, 4)):
        top = foot - round(tall * h)
        pixel.rect(img, x + dx - 1, top - 1, w + 2, foot - top + 1, ramp[0])
        pixel.rect(img, x + dx, top, w, foot - top, ramp[2])
        pixel.rect(img, x + dx, top, 1, foot - top, ramp[3])
        pixel.rect(img, x + dx + w - 2, top, 2, foot - top, ramp[1])
        pixel.rect(img, x + dx, top, w, 2, ramp[3])
        pixel.rect(img, x + dx + 1, top + 1, w - 2, 1, ramp[0])


def table(img: np.ndarray, x: int, foot: int, half: int, ramp: list[str]) -> None:
    """A table coral: a flat plate on a stem."""
    pixel.paint(img, PAPER.limb_mask([(x, foot - half * 0.5), (x, foot)], [half * 0.7, half * 0.36]), ramp[0])
    top = foot - round(half * 0.62)
    plate = ((XX + 0.5 - x) / half) ** 2 + ((YY + 0.5 - top) / (half * 0.24)) ** 2 <= 1
    pixel.paint(img, pixel.shift(plate, 0, 2) | pixel.grow(plate), ramp[0])
    pixel.paint(img, pixel.shift(plate, 0, 1), ramp[1])
    pixel.paint(img, plate, ramp[2])
    pixel.paint(img, plate & ((XX * 3 + YY * 5) % 7 < 2), ramp[3])
    pixel.paint(img, plate & ~pixel.shift(plate, 1, 1), ramp[4])


def garden(img: np.ndarray, rng: np.random.Generator, spots: list[tuple[str, int, int, int, str]]) -> None:
    for kind, x, foot, size, color in sorted(spots, key=lambda s: s[2]):
        ramp = CORALS[color]
        if kind == "brain":
            brain(img, x, foot, size, ramp)
        elif kind == "antler":
            antler(img, x, foot, size, ramp, rng)
        elif kind == "fan":
            fan(img, x, foot, size, ramp, 0.08)
        elif kind == "tubes":
            tubes(img, x, foot, size, ramp)
        else:
            table(img, x, foot, size, ramp)


def starfish(img: np.ndarray, x: int, y: int, ramp: list[str]) -> None:
    pixel.grid(img, x, y, "...a...\n...b...\nabbcbba\n.bccbd.\n..bbd..\n.bb.dd.\n.a...d.", {"a": ramp[3], "b": ramp[2], "c": ramp[3], "d": ramp[1]})


# The wreck of the Prince's ship --------------------------------------------------------------------

CREST = """
..y.....y.....y..
..yy...yyy...yy..
..yyy.yyyyy.yyy..
..yyyyyyyyyyyyy..
..yyyyyyyyyyyyy..
.................
.................
......yyyyy......
.....yy...yy.....
.....yy...yy.....
......yyyyy......
.......yyy.......
...yyyyyyyyyyy...
...yyyyyyyyyyy...
.......yyy.......
.......yyy.......
.y.....yyy.....y.
yyy....yyy....yyy
yyyy...yyy...yyyy
.yyy...yyy...yyy.
.yyyy..yyy..yyyy.
..yyyyyyyyyyyyy..
....yyyyyyyyy....
......yyyyy......
"""


def wreck(img: np.ndarray, rng: np.random.Generator, x: int, foot: int) -> None:
    """Levi's ship, set on the reef by the stalkers: her bow in the air, her side open, and on the mast that still
    stands the royal blue sail with the crowned anchor. All thirty of her crew walked home."""
    wood = [mix(c, HAZE, 0.05) for c in RAMP["ship_hull"]]
    old = [mix(c, HAZE, 0.05) for c in RAMP["bleached"]]
    gold = BRASS
    blue = [mix(c, HAZE, 0.04) for c in BLUE]

    def at(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
        return [(x + px, foot + py) for px, py in points]

    # Ribs of the open stern.
    for i, (rx, tall) in enumerate(((-66, 26), (-57, 34), (-47, 38))):
        rib = PAPER.limb_mask(*smooth(at([(rx + 8, 0), (rx - 3, -tall * 0.5), (rx + 3, -tall)]), [4.4, 4, 2.4]))
        solid(img, rib, [old[0], old[1], mix(old[1], old[2], 0.6), old[3]])
    # The mainmast leans back, with its yard and what is left of the sail.
    mast = PAPER.limb_mask(at([(4, -20), (-7, -66), (-12, -98)]), [5.4, 4.4, 3])
    solid(img, mast, wood[:1] + wood[2:5])
    yard = PAPER.limb_mask(at([(-51, -78), (-11, -86), (33, -89)]), [2.4, 3.4, 2.4])
    cloth = pixel.poly(W, H, at([(-48, -77), (-10, -84), (30, -87), (33, -70), (36, -52), (31, -44), (27, -50), (22, -37), (15, -45), (9, -31), (2, -42), (-5, -28), (-12, -40), (-19, -33), (-27, -47), (-35, -41), (-41, -56), (-46, -64)]))
    pixel.paint(img, pixel.grow(cloth), blue[0])
    pixel.paint(img, cloth, blue[2])
    fold = steady.sin((XX - x) / 5.2 + (YY - foot) / 23.0 + 0.6)
    pixel.paint(img, cloth & (fold > 0.45), blue[3])
    pixel.paint(img, cloth & (fold < -0.5), blue[1])
    pixel.paint(img, cloth & ~pixel.shift(cloth, 0, 2) & (fold > -0.5), blue[3])
    edge = cloth & ~(pixel.shift(cloth, 0, -2))
    pixel.paint(img, edge & (YY > foot - 62), blue[1])
    for hole in ([(-30, -66), (-24, -69), (-20, -62), (-26, -57), (-31, -60)], [(20, -66), (25, -64), (24, -56), (18, -58)]):
        torn = pixel.poly(W, H, at(hole))
        pixel.paint(img, pixel.grow(torn) & cloth, blue[0])
        pixel.paint(img, torn & cloth, mix(SKY[4], blue[3], 0.12))
    for drop in (1, 0):  # the sign of the house, a crowned anchor, over its own shadow
        for dy, row in enumerate(CREST.strip("\n").split("\n")):
            for dx, c in enumerate(row):
                px, py = x - 15 + dx - dy // 10 + drop, foot - 79 + dy - dx // 7 + drop
                if c == "y" and cloth[py, px]:
                    pixel.put(img, px, py, blue[0] if drop else gold[3] if fold[py, px] > -0.5 else gold[2])
    solid(img, yard, wood[:1] + wood[2:5])
    for a, b, sag in (((-12, -97), (76, -56), 5), ((-12, -97), (-50, -24), 3), ((33, -89), (52, -32), 2), ((-51, -78), (-38, -30), 2)):
        n = 24
        line = [(x + a[0] + (b[0] - a[0]) * t / n, foot + a[1] + (b[1] - a[1]) * t / n + sag * 4 * (t / n) * (1 - t / n)) for t in range(n + 1)]
        rope(img, line, (mix(old[1], wood[0], 0.4),))
    pixel.grid(img, x - 11, foot - 102, "bbb......\nBBbbbbb..\nbbbbBBbbb\nb.bbbb...", {"b": blue[2], "B": blue[3]})
    # The hull: heeled toward us, the bow to the right.
    rail = [(-44, -30), (-20, -26), (10, -25), (38, -31), (60, -42), (78, -57)]
    keel = [(75, -40), (64, -16), (46, -2), (10, 4), (-24, 5), (-40, 4)]
    torn = [(-40, 4), (-36, -4), (-43, -10), (-36, -16), (-45, -23), (-44, -30)]
    top_curve, _ = smooth([(float(a), float(b)) for a, b in rail], [1.0] * len(rail))
    hull = pixel.poly(W, H, at(top_curve + keel + torn))
    pixel.paint(img, pixel.grow(hull), wood[0])
    pixel.paint(img, hull, wood[2])
    xs, ys = np.array([p[0] for p in top_curve]) + x, np.array([p[1] for p in top_curve]) + foot
    line = np.interp(np.arange(W), xs, ys)
    below = YY + 0.5 - line[None, :]
    seam = 4.6 + 1.2 * np.clip((XX - x) / 60.0, -0.4, 1)
    pixel.paint(img, hull & (below > 11) & (np.abs((below % seam) - 0.5) < 0.5), wood[1])
    pixel.paint(img, hull & (below > 11) & ((below % seam) > 1) & ((below % seam) < 2) & ((XX * 7 + (below // seam).astype(int) * 23) % 41 < 27), wood[3])
    pixel.paint(img, hull & (noise(rng, XX / 9.0, YY / 4.0) < -0.42) & (below > 11), mix(wood[1], wood[2], 0.5))
    pixel.paint(img, hull & (below < 3), wood[4])
    pixel.paint(img, hull & (below >= 3) & (below < 4), wood[0])
    pixel.paint(img, hull & (below >= 4) & (below < 9), blue[2])
    pixel.paint(img, hull & (below >= 4) & (below < 5), blue[3])
    pixel.paint(img, hull & (below >= 9) & (below < 11), gold[2])
    pixel.paint(img, hull & (below >= 9) & (below < 10), gold[3])
    for i, px in enumerate(range(-30, 54, 14)):  # small round windows in the blue band
        wx, wy = x + px, round(line[x + px]) + 5
        pixel.grid(img, wx, wy, ".gg.\ngddg\ngddg\n.gg.", {"g": gold[3], "d": wood[0]})
    # Where the reef came in.
    hole = pixel.poly(W, H, at([(-12, -10), (-5, -14), (3, -11), (9, -16), (17, -12), (24, -14), (27, -7), (22, -3), (24, 2), (12, 4), (2, 2), (-6, 4), (-11, -2)]))
    pixel.paint(img, pixel.grow(hole) & hull, wood[4])
    pixel.paint(img, hole & hull, "#241b2c")
    for rx in (-5, 5, 15):
        rib = PAPER.limb_mask([(x + rx, foot + 4), (x + rx + 1.6, foot - 16)], [2.2, 2.2]) & hole
        pixel.paint(img, rib, wood[1])
        pixel.paint(img, rib & ~pixel.shift(rib, 1, 0), wood[2])
    bow = PAPER.limb_mask(at([(77, -58), (74, -38), (63, -15)]), [4, 4, 3.4])
    solid(img, bow, wood[:2] + [wood[1], wood[3]])
    sprit = PAPER.limb_mask(at([(70, -52), (84, -66), (96, -76)]), [4, 3, 2])
    solid(img, sprit, wood[:1] + wood[2:5])
    pixel.grid(img, x + 74, foot - 66, "..g.\n.gGg\ngGgb\n.gb.", {"g": gold[2], "G": gold[4], "b": gold[1]})


# Crown Reef ----------------------------------------------------------------------------------------

def flats(img: np.ndarray, rng: np.random.Generator, pools: list[tuple[float, float, float, float]]) -> tuple[np.ndarray, np.ndarray]:
    """The sand between the corals at low water, wet and rippled, with clear pools in it. Returns sand and pools."""
    near, u, v = depth()
    shore = GROUND_Y - 1 + np.round(1.6 * steady.sin(XX / 29.0 + 1) + 1.1 * steady.sin(XX / 11.0))
    beach = YY >= shore
    tones = [mix(SAND[1], SAND[2], 0.62), mix(SAND[1], SAND[2], 0.85), mix(SAND[2], SAND[3], 0.2), mix(SAND[2], SAND[3], 0.6)]
    rough = noise(rng, u * 1.1 + 6, v * 2.0 + 3)
    patches(img, beach, rough + 0.12 * near, tones, [-0.52, -0.1, 0.46])
    ripple = steady.sin(v * 21 + 2.2 * noise(rng, u * 1.6 + 30, v * 1.2) + u * 0.7)
    pixel.paint(img, beach & (ripple > 0.93) & (rough < 0.1) & (YY > shore + 9) & (noise(rng, u * 3 + 9, v * 3) > 0.0), tones[0])
    pixel.paint(img, beach & (YY < shore + 6), mix(tones[0], tones[1], 0.4))
    pixel.paint(img, beach & (YY < shore + 3), mix(SAND[1], LAGOON[2], 0.12))
    pixel.paint(img, beach & ((YY == shore + 3) | (YY == shore + 6)) & (XX % 3 == 0), mix(tones[0], tones[1], 0.4))
    water = np.full((H, W), 9.0)
    for x, y, rx, ry in pools:
        water = np.minimum(water, steady.hypot((XX + 0.5 - x) / rx, (YY + 0.5 - y) / ry))
    water = water + 0.24 * noise(rng, XX / 13.0, YY / 4.0) + 0.07 * noise(rng, XX / 4.0, YY / 2.0)
    pool = beach & (water < 1)
    pixel.paint(img, beach & (water < 1.14), tones[0])
    pixel.paint(img, beach & (water < 1.05), mix(SAND[1], LAGOON[2], 0.35))
    clear = [mix(LAGOON[4], SAND[3], 0.35), mix(LAGOON[3], SAND[2], 0.32), mix(LAGOON[3], LAGOON[2], 0.35), mix(LAGOON[2], LAGOON[1], 0.15), LAGOON[1]]
    for tone, least in zip(clear, (1.0, 0.94, 0.74, 0.46, 0.2)):
        pixel.paint(img, pool & (water < least), tone)
        pixel.paint(img, pool & (water < least + 0.05) & (water >= least) & ((XX + YY) % 2 == 0), tone)
    net = np.abs(steady.sin(u * 5.0 + 1.6 * noise(rng, u * 2.6, v * 4.0)) + steady.sin(v * 13.0 + 1.8 * noise(rng, u * 2.2 + 11, v * 3.0)))
    pixel.paint(img, pool & (net < 0.16) & (water < 0.9), mix(LAGOON[3], LAGOON[4], 0.45))
    pixel.paint(img, (YY < shore) & (YY >= shore - 4) & (XX % 7 < 6), LAGOON[3])
    pixel.paint(img, (YY < shore) & (YY >= shore - 1), "#f3fcf4")
    return beach & ~pool, pool


def way_pole(img: np.ndarray, x: int, foot: int, tall: int, flag: list[str], part: float = 0.06) -> None:
    """One of the poles with a pennant that show where it is safe to wade."""
    w = far(RAMP["driftwood"], part)
    c = far(flag, part)
    pixel.rect(img, x - 1, foot - tall, 4, tall, w[0])
    pixel.rect(img, x, foot - tall, 1, tall, w[3])
    pixel.rect(img, x + 1, foot - tall, 1, tall, w[1])
    pixel.grid(img, x + 3, foot - tall + 1, "aaaaaa.......\nabbbbbbbaa...\nabbbbbbbbbbaa\nacccccccaa...\naccaaaa......\naaa..........", {"a": c[0], "b": c[2], "c": c[1]})
    pixel.rect(img, x + 4, foot - tall + 2, 5, 1, c[3])


def crown_reef() -> np.ndarray:
    """The coral flats at low water: the wreck in the middle, Kingsreach on its height far behind it."""
    rng = np.random.default_rng(411)
    img = pixel.new(W, H)
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    wisps(img, rng, [(30, 10, 90), (330, 6, 120), (560, 22, 70)])
    billow(img, rng, 70, 60, 150, 44, towers=4)
    billow(img, rng, 566, 66, 150, 46, towers=4)
    billow(img, rng, 372, 38, 84, 22, towers=3)
    storm(img, rng, 88, 226, 84, 17, SEA_Y, 0.36)
    lagoon(img, rng, SEA_Y, GROUND_Y + 8, SEA_Y + 3)
    # The Causeway leaves the city for the east and is lost in the light.
    arm(img, (474, 83.0, 95.0), (660, 88.5, 94.0), 17, 14, WHITE, (0.3, 0.55))
    kingsreach(img, rng, 440, SEA_Y + 3, 0.46, 0.22, lit=0.5)
    surf(img, rng, SEA_Y + 3, 388, 500, 0.1)
    reflect(img, rng, 392, 490, SEA_Y + 6, SEA_Y + 17, [mix(STONE[2], LAGOON[2], 0.45), mix(LAGOON[1], STONE[1], 0.3), LAGOON[1]], 0.5)
    sail(img, 356, 101, RAMP["sailcloth"])
    sail(img, 524, 103, RAMP["sailcloth"], 0.2)
    sail(img, 200, 96, RAMP["sailcloth"], 0.35, 1)
    gulls(img, [(150, 34, 0), (166, 42, 1), (352, 58, 1), (484, 40, 0), (500, 30, 2)])
    sand, pool = flats(img, rng, [(20, 236, 120, 34), (628, 234, 116, 36), (92, 132, 66, 5), (556, 133, 80, 6), (420, 129, 38, 3), (330, 236, 70, 7), (196, 206, 26, 3)])
    dashes(img, sand & (YY > 128), rng, [mix(SAND[1], SAND[2], 0.6), mix(SAND[3], SAND[4], 0.6)], 130, (2, 10))
    way_pole(img, 176, 128, 40, BLUE)
    way_pole(img, 497, 131, 42, BLUE)
    garden(img, rng, [("fan", 18, 128, 14, "plum"), ("table", 42, 125, 18, "gold"), ("brain", 58, 130, 10, "violet"), ("antler", 78, 127, 27, "rose"), ("brain", 92, 131, 6, "leaf"),
                      ("tubes", 124, 130, 19, "sea"), ("brain", 136, 132, 7, "gold"), ("antler", 160, 129, 12, "leaf"),
                      ("brain", 406, 130, 7, "rose"), ("antler", 422, 130, 15, "gold"), ("brain", 434, 131, 5, "sea"),
                      ("fan", 528, 129, 15, "rose"), ("table", 552, 127, 17, "sea"), ("brain", 568, 131, 10, "gold"), ("brain", 516, 131, 5, "violet"),
                      ("tubes", 604, 130, 23, "violet"), ("antler", 626, 131, 29, "plum"), ("brain", 590, 132, 6, "rose")])
    wreck(img, rng, 306, 127)
    garden(img, rng, [("brain", 262, 132, 6, "violet"), ("antler", 276, 133, 11, "rose"), ("brain", 356, 131, 5, "gold"),
                      ("fan", 18, 226, 24, "rose"), ("antler", 54, 234, 34, "gold"), ("brain", 88, 240, 17, "sea"), ("tubes", 8, 242, 26, "violet"), ("brain", 30, 244, 13, "plum"),
                      ("antler", 624, 230, 40, "rose"), ("table", 584, 238, 24, "violet"), ("brain", 552, 242, 14, "gold"), ("fan", 606, 242, 20, "sea"), ("brain", 634, 244, 15, "leaf")])
    starfish(img, 214, 214, CORALS["rose"])
    starfish(img, 446, 222, CORALS["gold"])
    starfish(img, 118, 200, CORALS["plum"])
    return img


# The Causeway --------------------------------------------------------------------------------------

ROAD = ["#b3a69f", "#cdc2b3", "#ddd3c0", "#e8dfcc", "#f5eedc"]  # white stone with a mile of dust and sun on it


def boulder(img: np.ndarray, points: list[tuple[float, float]], ramp: list[str]) -> None:
    """A piece of broken masonry: a lit top, a front and a dark right side."""
    body = pixel.poly(W, H, points)
    solid(img, body, ramp, 1)
    top = min(y for _, y in points)
    pixel.paint(img, body & (YY < top + 3) & ~pixel.shift(body, 0, 3), ramp[4])


def drum(img: np.ndarray, x: int, foot: int, w: int, h: int, ramp: list[str]) -> None:
    """A drum of a fallen pillar, lying on its side: flutes along it and its round end to the left."""
    r = h / 2
    body = (XX >= x) & (XX < x + w) & (YY >= foot - h) & (YY < foot)
    end = ((XX + 0.5 - x) / (r * 0.42)) ** 2 + ((YY + 0.5 - foot + r) / r) ** 2 <= 1
    back = ((XX + 0.5 - x - w) / (r * 0.42)) ** 2 + ((YY + 0.5 - foot + r) / r) ** 2 <= 1
    whole = body | end | back
    pixel.paint(img, pixel.grow(whole), ramp[0])
    pixel.paint(img, body | back, ramp[2])
    v = (YY + 0.5 - foot + h) / h
    pixel.paint(img, (body | back) & (v < 0.22), ramp[4])
    pixel.paint(img, (body | back) & (v > 0.62), ramp[1])
    for at in (0.12, 0.3, 0.5, 0.7, 0.88):
        pixel.paint(img, (body | back) & (np.abs(v - at) * h < 0.5), mix(ramp[0], ramp[1], 0.55 if at > 0.4 else 0.9))
    pixel.paint(img, end, ramp[3])
    pixel.paint(img, end & (XX + YY > x + foot - r + 1), ramp[2])
    pixel.paint(img, pixel.grow(end) & ~end & body, ramp[1])
    pixel.rect(img, x, round(foot - r) - 1, 2, 3, ramp[0])


def petals(img: np.ndarray, rng: np.random.Generator, count: int) -> None:
    """What the wind has brought over from Kingsreach."""
    for _ in range(count):
        x, y = int(rng.integers(0, W)), int(rng.integers(GROUND_Y + 8, H - 2))
        c = BLOOM[int(rng.integers(2, 4))]
        pixel.rect(img, x, y, 2, 1, c)
        if y > 170:
            pixel.put(img, x + (x % 2), y + 1, BLOOM[1])


def pylon(img: np.ndarray, x: int, top: int, foot: int, part: float) -> None:
    """A slender mast that carries the cables of the tram, with a cyan light on its tip."""
    iron, b = far(RAMP["steel"], part), far(BRASS, part)
    t = np.clip((YY - top) / (foot - top), 0, 1)
    half = 1.6 + 2.6 * t
    body = (np.abs(XX + 0.5 - x) < half) & (YY >= top) & (YY < foot)
    pixel.paint(img, pixel.grow(body) & (YY < foot), iron[0])
    pixel.paint(img, body, iron[2])
    pixel.paint(img, body & (XX + 0.5 < x - half * 0.3), iron[3])
    pixel.paint(img, body & (XX + 0.5 > x + half * 0.4), iron[1])
    for y in range(top + 14, foot, 17):
        pixel.rect(img, x - 4, y, 8, 2, b[1])
        pixel.rect(img, x - 4, y, 8, 1, b[3])
    pixel.rect(img, x - 12, top + 4, 24, 3, iron[0])
    pixel.rect(img, x - 12, top + 4, 24, 1, iron[2])
    for side in (-1, 1):
        pixel.paint(img, PAPER.stroke((x + side * 11, top + 6), (x + side * 2, top + 13)), iron[0])
    pixel.rect(img, x - 2, top - 2, 4, 3, b[2])
    crystal(img, x, top - 2, 7, True, part * 0.4)


def causeway() -> np.ndarray:
    """The bridge between the cities, from its middle pier: the arches run away to both sides, to Kingsreach on its
    height and to the domes of Glasswater. Between them hangs the tram, and far behind it the storm."""
    rng = np.random.default_rng(417)
    img = pixel.new(W, H)
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    wisps(img, rng, [(70, 26, 90), (292, 8, 110), (470, 14, 90)])
    billow(img, rng, 28, 46, 150, 34, towers=4)
    billow(img, rng, 618, 52, 150, 40, towers=4)
    billow(img, rng, 160, 40, 80, 20, towers=3)
    billow(img, rng, 452, 44, 96, 22, towers=3)
    storm(img, rng, 252, 420, 85, 19, SEA_Y, 0.24)
    lagoon(img, rng, SEA_Y, GROUND_Y + 4, SEA_Y + 2)
    kingsreach(img, rng, 219, SEA_Y + 3, 0.42, 0.18, lit=0.5)
    glasswater(img, rng, 422, SEA_Y + 3, 0.5, 0.05)
    for x0, x1, tone in ((168, 270, STONE), (366, 480, WHITE)):
        reflect(img, rng, x0, x1, SEA_Y + 5, SEA_Y + 13, [mix(tone[2], LAGOON[2], 0.4), LAGOON[1], mix(tone[1], LAGOON[1], 0.5)], 0.45)
    arm(img, (-34, 58.0, 128.0), (174, 87.0, 95.5), 60, 8, WHITE, (0.04, 0.3))
    arm(img, (676, 62.0, 128.0), (474, 89.0, 95.0), 58, 8, WHITE, (0.04, 0.3))
    gulls(img, [(262, 58, 0), (276, 66, 1), (386, 54, 2), (108, 40, 1), (532, 36, 0)])
    sail(img, 292, 102, RAMP["sailcloth"], 0.2, 1)
    sail(img, 372, 105, RAMP["sailcloth"], 0.15)
    # The tram on its cables.
    masts = ((-190, 10), (149, 20), (491, 20), (830, 10))
    for x, top in masts[1:-1]:
        pylon(img, x, top, 112, 0.1)
    for (x0, y0), (x1, y1) in zip(masts, masts[1:]):
        for side in (-10, 10):
            line = [(x0 + side + (x1 - x0) * t / 40, y0 + 6 + (y1 - y0) * t / 40 + 15 * 4 * (t / 40) * (1 - t / 40) + (side > 0)) for t in range(41)]
            rope(img, line, (mix("#3c4258", HAZE, 0.12),))
    tram(img, 289, 52, 0.05)
    # The parapet of white stone and its lamps: every second one is dark.
    foot = GROUND_Y + 3
    for x0, x1 in ((-4, 52), (52, 96), (138, 196), (196, 272), (272, 368), (368, 444), (444, 520), (520, 588), (588, 646)):
        balustrade(img, x0, x1, foot, WHITE)
    paving(img, YY >= foot, rng, ROAD, 1.05 - steady.hypot((XX - 318) / 330.0, (YY - 172) / 90.0), GROUND_Y, 0.46)
    pixel.rect(img, 0, foot, W, 3, ROAD[1])
    pixel.paint(img, (YY == foot + 3) & (XX % 3 > 0), ROAD[1])
    # The brass line along the road, worn by a hundred years of feet.
    line = (YY >= 134) & (YY < 136) & ((XX + 7) % 46 < 41)
    pixel.paint(img, line, mix(BRASS[3], ROAD[2], 0.3))
    pixel.paint(img, line & (YY == 135), mix(BRASS[1], ROAD[1], 0.4))
    pixel.paint(img, line & ((XX + 7) % 46 == 20) & (YY == 134), CRYSTAL[2])
    # A piece of the parapet has fallen out.
    pixel.rect(img, 97, foot - 4, 41, 4, WHITE[1])
    pixel.rect(img, 97, foot - 4, 41, 1, WHITE[3])
    for px, high, way in ((96, 16, 1), (137, 11, -1)):
        boulder(img, [(px - 6 * way, foot), (px - 6 * way, foot - high - 2), (px, foot - high), (px + 4 * way, foot - high + 6), (px + 2 * way, foot - 6), (px + 7 * way, foot)], WHITE)
    for points in ([(104, 130), (106, 121), (114, 119), (120, 124), (119, 131), (108, 132)], [(122, 134), (124, 128), (131, 127), (134, 133), (128, 136)],
                   [(94, 134), (96, 130), (101, 130), (102, 134)], [(140, 138), (142, 134), (147, 134), (148, 138)]):
        boulder(img, points, WHITE)
    for i, x in enumerate((10, 52, 196, 272, 368, 444, 520, 588, 632)):
        newel(img, x, foot, 12, 20, WHITE)
        crystal_lamp(img, x, foot - 22, 16, i % 2 == 1)
    petals(img, rng, 16)
    for x, w in ((234, 24), (406, 24), (470, 26), (554, 26), (30, 24)):
        tub(img, rng, x, foot + 5, w, STONE)
    # What lies in the corners: two drums of a fallen pillar, and flowers.
    drum(img, 26, 236, 44, 32, WHITE)
    drum(img, 84, 240, 22, 26, WHITE)
    boulder(img, [(-4, 242), (0, 226), (10, 222), (18, 230), (20, 242)], WHITE)
    tub(img, rng, 612, 240, 52, STONE)
    tub(img, rng, 566, 243, 30, STONE)
    return img


# The Royal Museum ----------------------------------------------------------------------------------

MARBLE, OAK, VELVET, CASE, CANVAS = (RAMP[n] for n in ("hall_marble", "royal_oak", "velvet", "case_glass", "canvas"))
CROWNS = ("""
.....r.....
..y..Y..y..
r.yy.y.yy.r
Y.yyyyyyy.Y
yyYyyYyyYyy
yYrYyYyYrYy
bbbbbbbbbbb""", """
...y.y.y...
..YYrYrYY..
..y.yyy.y..
..yyyyyyy..
..yrYyYry..
..bbbbbbb..""", """
......Y......
.Y...yyy...Y.
.yy.yy.yy.yy.
yyyyy...yyyyy
ybyyybrbyyyby
yYyYyYyYyYyYy
.bbbbbbbbbbb.""", """
....Y....
.Y.yry.Y.
.yyyyyyy.
.bybybyb.""")


def hall_wall(img: np.ndarray, foot: int) -> None:
    """Honey stone in courses, with a painted frieze under the ceiling and a plinth at the foot."""
    wall = YY < foot
    row, joint = (YY - 20) // 14, mix(STONE[2], STONE[1], 0.34)
    pixel.paint(img, wall, STONE[2])
    pixel.paint(img, wall & ((YY - 20) % 14 == 0), joint)
    pixel.paint(img, wall & ((YY - 20) % 14 == 1), mix(STONE[2], STONE[3], 0.4))
    pixel.paint(img, wall & ((XX + row * 17) % 38 == 0) & ((YY - 20) % 14 > 0), joint)
    pixel.paint(img, wall & (noise(np.random.default_rng(5), XX / 19.0, YY / 7.0) > 0.52) & ((YY - 20) % 14 > 1), mix(STONE[2], STONE[1], 0.14))
    for y, tone in enumerate((STONE[1], STONE[3], STONE[4], STONE[3], STONE[1], BRASS[3], BRASS[1], BLUE[2], BLUE[2], BLUE[2], BLUE[2], BLUE[2], BLUE[1], BRASS[3], BRASS[1], STONE[1], mix(STONE[1], STONE[2], 0.6))):
        pixel.rect(img, 0, y, W, 1, tone)
    for x in range(6, W, 16):
        pixel.grid(img, x, 7, "..b..\n.bgb.\nbgygb\n.bgb.\n..b..", {"b": BLUE[3], "g": BRASS[2], "y": BRASS[4]})
    for y, tone in enumerate((STONE[4], STONE[3], STONE[3], STONE[1], mix(STONE[1], STONE[2], 0.5), mix(STONE[1], STONE[2], 0.5), mix(STONE[1], STONE[2], 0.5), STONE[1], STONE[0])):
        pixel.rect(img, 0, foot - 9 + y, W, 1, tone)


def gallery_window(img: np.ndarray, rng: np.random.Generator, x: int, top: int, foot: int, half: int, view: str = "sea") -> np.ndarray:
    """A window as high as a mast: old colored glass in its arch, and the lagoon in its clear panes."""
    def arch(grow: int) -> np.ndarray:
        r = half + grow
        return (np.abs(XX + 0.5 - x) < r) & (YY >= top + half) & (YY < foot + grow * 0) | (steady.hypot(XX + 0.5 - x, YY + 0.5 - top - half) < r) & (YY < top + half + 1)

    for grow, tone in ((6, STONE[0]), (5, STONE[3]), (3, STONE[4]), (2, STONE[1]), (1, BRASS[0])):
        pixel.paint(img, arch(grow), tone)
    pixel.paint(img, (arch(5) & ~arch(2)) & (XX > x + half * 0.7), STONE[1])
    glass = arch(0)
    sea = foot - 20
    tones = [SKY[2], SKY[3], SKY[4], SKY[5]]
    for tone, y in zip(tones, (0, top + half + 6, sea - 16, sea - 7)):
        pixel.paint(img, glass & (YY >= y), tone)
        pixel.paint(img, glass & (YY == y - 1) & (XX % 2 == 0), tone)
    for _ in range(4):
        cx, cy, r = x + rng.uniform(-half, half), sea - rng.uniform(8, 24), rng.uniform(3, 6)
        puff = glass & (((XX + 0.5 - cx) / (r * 1.7)) ** 2 + ((YY + 0.5 - cy) / r) ** 2 < 1) & (YY < cy + r * 0.4)
        pixel.paint(img, puff, "#fbf6ec")
        pixel.paint(img, puff & (YY >= cy), "#e6e4e6")
    pixel.paint(img, glass & (YY >= sea), LAGOON[2])
    pixel.paint(img, glass & (YY >= sea) & (YY < sea + 4), LAGOON[1])
    pixel.paint(img, glass & (YY >= sea + 3) & ((XX * 3 + YY * 7) % 11 < 3), LAGOON[3])
    pixel.paint(img, glass & (YY == sea), "#eefaf4")
    # The colored arch: a fan of blue, amber and green around a small sun.
    a = np.degrees(steady.arctan2(YY + 0.5 - top - half, XX + 0.5 - x))
    crown = glass & (YY < top + half)
    fan_ = [BLUE[3], "#f0c25e", "#7cc4a4", "#e88a72"]
    for i in range(8):
        pixel.paint(img, crown & (a >= -180 + i * 22.5) & (a < -157.5 + i * 22.5), fan_[(i if i < 4 else 7 - i) % 4])
    d = steady.hypot(XX + 0.5 - x, YY + 0.5 - top - half)
    pixel.paint(img, crown & (np.abs((a % 22.5) - 11.25) > 11.25 - 40 / np.maximum(d, 3)) & (d < half), BRASS[1])
    pixel.paint(img, crown & (d < half * 0.34), "#fff2c4")
    pixel.paint(img, crown & (np.abs(d - half * 0.36) < 0.7), BRASS[1])
    bars = glass & (YY >= top + half) & ((np.abs(XX - x + half // 3 + 1) < 1) | (np.abs(XX - x - half // 3) < 1) | ((YY - top - half) % 17 == 0))
    pixel.paint(img, bars, BRASS[1])
    pixel.rect(img, x - half - 7, foot, half * 2 + 14, 4, STONE[3])
    pixel.rect(img, x - half - 7, foot, half * 2 + 14, 1, STONE[4])
    pixel.rect(img, x - half - 7, foot + 3, half * 2 + 14, 1, STONE[0])
    return glass


def half_column(img: np.ndarray, x: int, foot: int, w: int) -> None:
    """A fluted column against the wall, with the blue ring of the house under its capital."""
    left, top = x - w // 2, 17
    pixel.rect(img, left - 1, top, w + 2, foot - top, STONE[0])
    pixel.rect(img, left, top, w, foot - top, STONE[2])
    for i in range(w):
        u = (i + 0.5) / w
        tone = STONE[4] if 0.12 < u < 0.26 else STONE[3] if u < 0.45 else STONE[2] if u < 0.72 else STONE[1]
        pixel.rect(img, left + i, top, 1, foot - top, tone if i % 4 else mix(tone, STONE[1], 0.45 if u < 0.7 else 0.0))
    pixel.rect(img, left + w - 2, top, 2, foot - top, mix(STONE[1], STONE[0], 0.3))
    for y, grow, tall, ramp in ((top, 5, 5, STONE), (top + 5, 3, 3, STONE), (top + 10, 1, 4, BLUE), (foot - 12, 3, 5, STONE), (foot - 7, 6, 8, STONE)):
        pixel.rect(img, left - grow - 1, y - 1, w + grow * 2 + 2, tall + 2, ramp[0])
        pixel.rect(img, left - grow, y, w + grow * 2, tall, ramp[2])
        pixel.rect(img, left - grow, y, w + grow * 2, 1, ramp[4] if ramp is STONE else BRASS[3])
        pixel.rect(img, left - grow, y + tall - 1, w + grow * 2, 1, ramp[1] if ramp is STONE else BRASS[2])
        pixel.rect(img, left + w + grow - 4, y + 1, 4, tall - 2, ramp[1])


def glass_box(img: np.ndarray, x: int, foot: int, w: int, h: int, stand: int, plate: int = 14) -> tuple[int, int, int, int]:
    """A display case: an oak stand with a brass plate, and glass above it. Returns what is inside the glass."""
    left, top = x - w // 2, foot - stand - h
    pixel.rect(img, left - 2, foot - stand - 1, w + 4, stand + 1, OAK[0])
    pixel.rect(img, left - 1, foot - stand, w + 2, stand, OAK[2])
    pixel.rect(img, left - 1, foot - stand, w + 2, 2, OAK[4])
    pixel.rect(img, left + 3, foot - stand + 5, w - 6, stand - 9, OAK[1])
    pixel.rect(img, left + 4, foot - stand + 6, w - 7, stand - 10, OAK[3])
    pixel.rect(img, left + w - 2, foot - stand + 2, 3, stand - 2, OAK[1])
    pixel.rect(img, x - plate // 2, foot - stand + stand // 2 - 2, plate, 5, BRASS[1])
    pixel.rect(img, x - plate // 2, foot - stand + stand // 2 - 2, plate, 4, BRASS[3])
    pixel.rect(img, x - plate // 2 + 2, foot - stand + stand // 2, plate - 4, 1, BRASS[0])
    pixel.rect(img, left - 1, top - 1, w + 2, h + 1, CASE[0])
    pixel.rect(img, left, top, w, h, CASE[2])
    pixel.rect(img, left, foot - stand - 4, w, 4, CASE[1])
    return left, top, w, h


def pane(img: np.ndarray, left: int, top: int, w: int, h: int) -> None:
    """The front glass of a case: light edges and two slanted lines."""
    for off, n in ((round(w * 0.3), 2), (round(w * 0.42), 1), (round(w * 0.9), 1)):
        for i in range(h - 4):
            px = left + off - i * 2 // 3
            if px > left:
                pixel.rect(img, px, top + 2 + i, n, 1, CASE[3])
    pixel.rect(img, left, top, w, 1, "#ffffff")
    pixel.rect(img, left, top, 1, h, "#ffffff")
    pixel.rect(img, left + w - 1, top, 1, h, CASE[1])
    pixel.rect(img, left - 1, top - 2, w + 2, 2, BRASS[2])
    pixel.rect(img, left - 1, top - 2, w + 2, 1, BRASS[4])


def crown_case(img: np.ndarray, x: int, foot: int, which: int) -> None:
    """One of the crowns that are too small, on its cushion."""
    pixel.paint(img, (((XX - x - 4) / 23.0) ** 2 + ((YY - foot) / 3.0) ** 2 < 1) & ((XX + YY) % 2 == 0), STONE[0])
    left, top, w, h = glass_box(img, x, foot, 34, 27, 20)
    cushion = ((XX + 0.5 - x) / 12.0) ** 2 + ((YY + 0.5 - foot + 26) / 5.0) ** 2 < 1
    solid(img, cushion, VELVET, 2)
    for side in (-12, 11):
        pixel.rect(img, x + side, foot - 24, 2, 3, BRASS[3])
    rows = CROWNS[which].strip("\n").split("\n")
    wide = max(len(r) for r in rows)
    layer = pixel.new(W, H)
    pixel.grid(layer, x - wide // 2, foot - 29 - len(rows), "\n".join(rows), {"y": BRASS[3], "Y": BRASS[4], "b": BRASS[1], "r": (CRYSTAL[2], BLOOM[2], CRYSTAL[2], "#7cc4a4")[which]})
    pixel.over(img, pixel.outline(layer, {}, BRASS[0]))
    pane(img, left, top, w, h)


def flying_machine(img: np.ndarray, x: int, y: int) -> None:
    """It has flown once. One wing is still proud of it. It hangs from the ceiling, pedals and all."""
    f = PAPER
    wood = RAMP["ship_hull"]
    before = img.copy()
    rope_ = mix(RAMP["canvas"][1], RAMP["canvas"][0], 0.3)
    for a, b in (((-70, -4), (-52, -60)), ((-20, -10), (-14, -60)), ((22, -10), (16, -60)), ((66, 2), (52, -60))):
        rope(img, [(x + a[0], y + a[1]), (x + b[0], y + b[1])], (rope_,))

    def wing(side: int, drop: float) -> None:
        def at(px: float, py: float) -> tuple[float, float]:
            return x + side * px, y + py + drop * (px / 82.0) ** 2

        lead = [at(8, -4), at(30, -17), at(56, -19), at(82, -6)]
        curve, _ = smooth(lead, [1.0] * 4)
        tail = [at(82, -6), at(75, 4), at(70, 2), at(60, 16), at(51, 9), at(40, 23), at(31, 13), at(21, 25), at(14, 12), at(8, 10)]
        cloth = pixel.poly(W, H, curve + tail)
        pixel.paint(img, pixel.grow(cloth), CANVAS[0])
        pixel.paint(img, cloth, mix(CANVAS[3], "#fff8e6", 0.35))
        for px, tone in ((22, CANVAS[3]), (41, CANVAS[2]), (61, CANVAS[3])):
            part = cloth & (np.abs((XX + 0.5 - x) * side - px + (YY - y) * 0.25) < 8)
            pixel.paint(img, part & ((XX + 0.5 - x) * side > px), tone)
        pixel.paint(img, cloth & ~pixel.shift(cloth, 0, -3) & (YY > y), CANVAS[2])
        ribs = [(at(30, -17), at(21, 24)), (at(30, -17), at(40, 22)), (at(56, -19), at(60, 15)), (at(56, -19), at(75, 3)), (at(30, -17), at(10, 6))]
        for a, b in ribs:
            line = f.stroke(a, b)
            pixel.paint(img, line & cloth, wood[2])
        spar = f.limb_mask(*smooth(lead, [4.4, 4, 3.4, 2.2]))
        solid(img, spar, wood[:1] + wood[2:5])

    wing(-1, 0)
    wing(1, 24)
    # The hurt one: a patch of blue cloth, a splint, and a rib that hangs out.
    patch = pixel.poly(W, H, [(x + 36, y - 2), (x + 50, y + 1), (x + 47, y + 14), (x + 34, y + 10)])
    pixel.paint(img, pixel.grow(patch), BLUE[1])
    pixel.paint(img, patch, BLUE[3])
    pixel.paint(img, pixel.grow(patch) & ~patch & ((XX + YY) % 3 == 0), CANVAS[3])
    solid(img, f.limb_mask([(x + 58, y - 7), (x + 74, y + 4)], [3, 3]), [wood[0]] + RAMP["driftwood"][1:4])
    for px, py in ((61, -5), (70, 1)):
        pixel.rect(img, x + px, y + py - 2, 2, 5, CANVAS[3])
    pixel.paint(img, f.stroke((x + 79, y + 20), (x + 76, y + 33)), wood[2])
    # The body: a boat for one, a seat, two pedals, a tail and a screw that was to help.
    tail_ = pixel.poly(W, H, [(x - 4, y + 16), (x + 4, y + 16), (x + 11, y + 34), (x + 3, y + 30), (x, y + 36), (x - 3, y + 30), (x - 11, y + 34)])
    pixel.paint(img, pixel.grow(tail_), CANVAS[0])
    pixel.paint(img, tail_, CANVAS[3])
    pixel.paint(img, tail_ & (XX > x), CANVAS[2])
    hull = pixel.poly(W, H, [(x - 9, y - 9), (x + 9, y - 9), (x + 7, y + 12), (x + 3, y + 20), (x - 3, y + 20), (x - 7, y + 12)])
    solid(img, hull, wood[:1] + wood[2:5], 2)
    for k in range(4):
        pixel.paint(img, hull & (YY == y - 3 + k * 6), wood[1])
    pixel.rect(img, x - 11, y - 11, 22, 4, wood[0])
    pixel.rect(img, x - 10, y - 11, 20, 3, BRASS[2])
    pixel.rect(img, x - 10, y - 11, 20, 1, BRASS[4])
    pixel.paint(img, f.limb_mask([(x, y - 12), (x, y - 19)], [3, 3]), wood[1])
    for side in (-1, 1):
        blade = f.limb_mask([(x + side * 2, y - 19), (x + side * 15, y - 21 + side * 2)], [3, 5])
        solid(img, blade, wood[:1] + wood[2:5])
    pixel.rect(img, x - 2, y - 21, 5, 4, BRASS[1])
    pixel.rect(img, x - 1, y - 21, 2, 2, BRASS[4])
    for side in (-1, 1):
        pixel.paint(img, f.stroke((x + side * 7, y + 8), (x + side * 13, y + 13)), BRASS[1])
        pixel.rect(img, x + side * 13 - 2, y + 13, 5, 2, BRASS[2])
    shadow_of(img, before, 7, 9, 112, STONE[0], 0.24)





def shadow_of(img: np.ndarray, before: np.ndarray, dx: int, dy: int, foot: int, color: str, part: float) -> None:
    """The shadow of what was drawn since `before`, on the wall behind it."""
    new = (img != before).any(axis=2)
    wash(img, pixel.shift(new, dx, dy) & ~new & (YY < foot), color, part)


def hall_floor(img: np.ndarray, rng: np.random.Generator, foot: int, windows: list[int]) -> None:
    """Polished marble in large squares with small blue stones, and the light of the windows lying on it."""
    near, u, v = depth()
    floor = YY >= foot
    warm = [mix(MARBLE[1], MARBLE[0], 0.12), mix(MARBLE[1], MARBLE[2], 0.45), mix(MARBLE[2], STONE[2], 0.08), MARBLE[3], MARBLE[4]]
    col, row = np.floor(u * 0.72 + 40).astype(int), np.floor(v * 1.9 + 0.3).astype(int)
    pixel.paint(img, floor, warm[2])
    pixel.paint(img, floor & ((col + row) % 2 == 0), mix(warm[1], warm[2], 0.55))
    vein = noise(rng, u * 1.7 + 9, v * 5.0)
    pixel.paint(img, floor & (np.abs(vein) < 0.035) & ((col * 7 + row * 5) % 4 == 0), mix(warm[1], warm[2], 0.3))
    for wx in windows:  # what falls through the glass, slanted to the right
        t = (YY - 126) / 100.0
        mid = wx + 34 + t * 96
        half = 19 + t * 15
        beam = floor & (YY >= 130) & (YY < 214) & (np.abs(XX - mid) < half)
        bar = (np.abs(np.abs(XX - mid) - half * 0.34) < 1 + t) | (np.abs((v * 2.4) % 1 - 0.5) < 0.06)
        wash(img, beam & ~bar, "#fff3cf", 0.5)
    joint = (col != np.roll(col, 1, axis=1)) | (row != np.roll(row, 1, axis=0))
    pixel.paint(img, floor & joint & (YY > foot + 1) & (XX > 0), mix(warm[0], warm[1], 0.4))
    pixel.rect(img, 0, foot, W, 2, warm[0])
    pixel.paint(img, floor & (YY < foot + 5) & ((XX + YY) % 2 == 0), warm[1])


def stand_up(img: np.ndarray, picture: np.ndarray, x: int, foot: int) -> None:
    """A thing of the maps with its middle at `x` and its foot at `foot`."""
    pixel.over(img, picture, x - picture.shape[1] // 2, foot - picture.shape[0])


def barrier(img: np.ndarray, posts: list[int], foot: int, tall: int = 20) -> None:
    """Brass posts with a velvet rope between them."""
    for a, b in zip(posts, posts[1:]):
        rope(img, [(a + (b - a) * t / 16, foot - tall + 4 + 9 * 4 * (t / 16) * (1 - t / 16)) for t in range(17)], (VELVET[3], VELVET[2], VELVET[1]))
    for x in posts:
        pixel.rect(img, x - 1, foot - tall, 4, tall, BRASS[0])
        pixel.rect(img, x, foot - tall, 2, tall, BRASS[2])
        pixel.rect(img, x, foot - tall, 1, tall, BRASS[4])
        pixel.rect(img, x - 4, foot - 2, 10, 3, BRASS[0])
        pixel.rect(img, x - 3, foot - 2, 8, 2, BRASS[2])
        pixel.rect(img, x - 3, foot - 2, 8, 1, BRASS[3])
        pixel.paint(img, pixel.disc(W, H, x + 1, foot - tall - 1, 3.4), BRASS[0])
        pixel.paint(img, pixel.disc(W, H, x + 1, foot - tall - 1, 2.4), BRASS[3])
        pixel.put(img, x, foot - tall - 3, "#ffffff")


def royal_museum() -> np.ndarray:
    """A long gallery in the morning: high windows, crowns that are too small, ships in glass, and under the
    ceiling the flying machine that did not."""
    rng = np.random.default_rng(431)
    img = pixel.new(W, H)
    foot = 120
    hall_wall(img, foot)
    windows = [96, 208, 320, 432, 544]
    for x in windows:
        gallery_window(img, rng, x, 24, 96, 25 if x != 320 else 31)
    for x in (40, 152, 488, 600):
        half_column(img, x, foot, 22)
    for x in (264, 376):
        half_column(img, x, foot, 18)
    for x in (124, 180, 460, 516):  # crystals in the brackets that were made for torches
        halo(img, x + 0.5, 55, 13, CRYSTAL[3], 0.3)
        pixel.grid(img, x - 4, 58, "kkkkkkkkk\nkbBBbbbbk\n.kbBbbbk.\n..kkbkk..\n...kbk...\n...kbk...\n....k....", {"k": BRASS[0], "b": BRASS[2], "B": BRASS[4]})
        crystal(img, x, 59, 13, True)
    hall_floor(img, rng, foot, windows)
    flying_machine(img, 320, 56)
    for x, which in ((180, 0), (236, 2), (406, 1), (460, 3)):
        crown_case(img, x, 128, which)
    stand_up(img, museum.bottle_giant(), 80, 130)
    stand_up(img, museum.bath_ship(), 548, 130)
    stand_up(img, museum.crowned_bust(1), 128, 128)
    stand_up(img, museum.crowned_bust(2), 505, 128)
    stand_up(img, museum.flyer_chair(), 14, 130)
    stand_up(img, museum.crowned_bust(0), 616, 128)
    barrier(img, [290, 321, 352], 131)
    barrier(img, [-14, 26, 66], 238, 34)
    barrier(img, [574, 614, 654], 238, 34)
    return img


# The Test Vault ------------------------------------------------------------------------------------

IRON, PLATE, PAD = (RAMP[n] for n in ("vault_iron", "vault_floor", "glassroom_pad"))
AMBER, SIGNAL, THICK = RAMP["amber"], RAMP["red"], ["#17383c", "#2f6a68", "#5fa79c", "#a4d8c8", "#e4f8ec"]
SOOT = "#2a222c"


def rounded(x: int, y: int, w: int, h: int, r: float) -> np.ndarray:
    """A box with round corners."""
    dx = np.maximum(np.maximum(x + r - XX - 0.5, XX + 0.5 - x - w + r), 0)
    dy = np.maximum(np.maximum(y + r - YY - 0.5, YY + 0.5 - y - h + r), 0)
    return (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h) & (dx * dx + dy * dy < r * r)


def padding(img: np.ndarray, x0: int, y0: int, x1: int, y1: int, size: int = 16) -> None:
    """Buttoned leather, as on a good sofa: every cushion is lit from the top left."""
    area = (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
    a, b = (XX + YY) % size, (XX - YY) % size
    pixel.paint(img, area, PAD[2])
    pixel.paint(img, area & ((a < 5) | (b < 2) & (a < size - 4)), PAD[3])
    pixel.paint(img, area & (a > 1) & (a < 4) & (b > 5) & (b < size - 5), mix(PAD[3], PAD[4], 0.6))
    pixel.paint(img, area & (a >= size - 4), mix(PAD[2], PAD[1], 0.5))
    pixel.paint(img, area & ((a == 0) | (b == 0)), mix(PAD[1], PAD[0], 0.2))
    pixel.paint(img, area & ((a <= 1) | (a >= size - 1)) & (b <= 1), PAD[0])
    pixel.paint(img, area & (YY < y0 + 5), mix(PAD[1], PAD[0], 0.25))
    pixel.paint(img, area & (YY < y0 + 2), PAD[0])


def girder(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    """A band of riveted iron, standing or lying."""
    pixel.rect(img, x - 1, y - 1, w + 2, h + 2, IRON[0])
    pixel.rect(img, x, y, w, h, IRON[2])
    down = h > w
    thick = w if down else h
    for at, tone in ((0, IRON[4]), (1, IRON[3]), (3, IRON[1]), (thick - 4, IRON[3]), (thick - 2, IRON[1]), (thick - 1, IRON[1])):
        pixel.rect(img, *((x + at, y, 1, h) if down else (x, y + at, w, 1)), tone)
    for k in range(6, h if down else w, 12):
        px, py = (x + w // 2 - 1, y + k) if down else (x + k, y + h // 2 - 1)
        pixel.rect(img, px, py, 3, 3, IRON[0])
        pixel.rect(img, px, py, 2, 2, IRON[4])


def burst(x: float, y: float, r: float, seed: float, flat: float = 1.0) -> np.ndarray:
    """How far each pixel lies from a bang, 1 at the tips of its star."""
    a = steady.arctan2((YY + 0.5 - y) / flat, XX + 0.5 - x)
    return steady.hypot((XX + 0.5 - x) / r, (YY + 0.5 - y) / (r * flat)) + 0.2 * steady.sin(a * 9 + seed) + 0.13 * steady.sin(a * 5 + seed * 2.7)


def singe(img: np.ndarray, area: np.ndarray, d: np.ndarray, part: float = 0.34) -> None:
    """Soot in three steps, the outer one broken."""
    wash(img, area & (d < 1) & (d >= 0.72) & ((XX + YY) % 2 == 0), SOOT, part)
    wash(img, area & (d < 0.72), SOOT, part)
    wash(img, area & (d < 0.42), SOOT, part)


def bullseye(img: np.ndarray, x: int, y: int, r: int) -> None:
    """Every shot has found the wall beside it."""
    pixel.paint(img, pixel.disc(W, H, x + 2, y + 3, r + 1), mix(PAD[0], IRON[0], 0.4))
    pixel.paint(img, pixel.disc(W, H, x, y, r + 1), IRON[0])
    for k, tone in enumerate(("#f6ecd8", SIGNAL[2], "#f6ecd8", SIGNAL[2])):
        size = r * (1 - k * 0.25)
        ring = pixel.disc(W, H, x, y, size)
        pixel.paint(img, ring, tone)
        pixel.paint(img, ring & (XX - x + YY - y > size * 0.85), SIGNAL[1] if k % 2 else "#d8c8ae")
    pixel.paint(img, pixel.disc(W, H, x - 1, y - 1, 1.6), SIGNAL[3])
    for dx, dy in ((-1.25, -0.7), (1.2, -0.95), (1.45, 0.2), (0.95, 1.15), (-1.3, 0.75), (-0.5, -1.4), (0.3, 1.4)):
        hx, hy = int(x + dx * r), int(y + dy * r)
        pixel.paint(img, pixel.disc(W, H, hx + 0.5, hy + 0.5, 3), PAD[0])
        pixel.paint(img, pixel.disc(W, H, hx, hy, 2), IRON[0])
        pixel.rect(img, hx + 1, hy + 2, 2, 1, PAD[4])


def thick_window(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    """Glass as thick as a book. Behind it everything is burnt, except for one boiled egg in its cup."""
    def box(grow: int) -> np.ndarray:
        return rounded(x - grow, y - grow, w + grow * 2, h + grow * 2, 9 + grow)

    def bolt(bx: int, by: int) -> None:
        pixel.paint(img, pixel.disc(W, H, bx + 1.5, by + 1.5, 2.6), IRON[0])
        pixel.paint(img, pixel.disc(W, H, bx + 1, by + 1, 1.8), BRASS[3])
        pixel.put(img, bx, by, BRASS[4])

    for grow, tone in ((13, IRON[0]), (12, IRON[4]), (11, IRON[3]), (9, IRON[2]), (3, IRON[1]), (1, IRON[0])):
        pixel.paint(img, box(grow), tone)
    pixel.paint(img, box(12) & ~box(9) & ((XX > x + w + 5) | (YY > y + h + 5)), IRON[1])
    for i in range(9):
        for by in (y - 7, y + h + 5):
            bolt(x + 5 + i * (w - 12) // 8, by)
    for i in range(3):
        for bx in (x - 8, x + w + 5):
            bolt(bx, y + 10 + i * (h - 22) // 2)
    room = box(0)
    cx, cy, floor = x + w // 2, y + h - 22, y + h - 14
    pixel.paint(img, room, "#a8937e")
    pixel.paint(img, room & (((YY - y) % 12 == 3) | ((XX - x) % 24 == 8)), "#8a7568")
    for k, tone in enumerate(("#84706a", "#5e4e52", "#42363f", "#2c2530")):
        pixel.paint(img, room & (YY < floor) & (burst(cx, cy - 2, (74, 62, 49, 36)[k], 1.3, 0.62) < 1), tone)
    pixel.paint(img, room & (YY >= floor), "#8a7568")
    pixel.paint(img, room & (YY == floor), "#c0aa90")
    for k, tone in enumerate(("#6a585a", "#463a42")):
        pixel.paint(img, room & (YY > floor) & (burst(cx, floor + 6, 66 - k * 16, 0.4, 0.2) < 1), tone)
    for r, part in ((17, 0.16), (11, 0.3)):  # even the soot has kept away from it
        pixel.paint(img, pixel.disc(W, H, cx, floor - 9, r) & room & (YY < floor), mix("#2a2431", AMBER[3], part))
    # A little table, a chair that has lost its back, and the egg.
    for px, py, pw, ph, tone in ((cx - 15, floor - 2, 30, 3, "#1c1722"), (cx - 15, floor - 2, 30, 1, "#8a7672"), (cx - 12, floor + 1, 3, 8, "#1c1722"), (cx + 8, floor + 1, 3, 8, "#1c1722")):
        pixel.rect(img, px, py, pw, ph, tone)
    for a, b in (((x + 22, floor + 6), (x + 30, floor - 9)), ((x + 30, floor + 7), (x + 25, floor - 1)), ((x + 24, floor - 1), (x + 36, floor + 1)), ((x + 36, floor + 1), (x + 38, floor + 7))):
        solid(img, PAPER.limb_mask([a, b], [2.4, 2.4]), ["#1c1722", "#2a2431", "#3c323c", "#5a4a50"])
    pixel.grid(img, cx - 6, floor - 15, """
....kkkk....
...keeeek...
..kewweeek..
..kewweeEk..
..keeeeeEk..
..keeeeEEk..
.kbbbbbbbbk.
.kbybbbbBBk.
..kbbbbBBk..
...kkbBkk...
....kbBk....
..kbbbbBBk..
""", {"k": BRASS[0], "e": "#fff4e2", "w": "#ffffff", "E": "#dcc6a8", "b": BRASS[3], "y": BRASS[4], "B": BRASS[2]})
    # The glass itself: a green edge all around, where one looks into its thickness, and long reflections.
    edge = room & ~rounded(x + 5, y + 5, w - 10, h - 10, 6)
    wash(img, room, THICK[2], 0.2)
    wash(img, edge, THICK[1], 0.72)
    pixel.paint(img, room & ~rounded(x + 1, y + 1, w - 1, h - 1, 9), THICK[3])
    inner = rounded(x + 5, y + 5, w - 10, h - 10, 6) & ~rounded(x + 6, y + 6, w - 12, h - 12, 5)
    pixel.paint(img, inner & ((XX > cx) | (YY > y + h // 2)), THICK[2])
    for off, wide, part in ((14, 16, 0.2), (36, 5, 0.26), (w - 30, 9, 0.16)):
        run = XX - x + (YY - y) * 0.7
        wash(img, room & (run >= off + 20) & (run < off + 20 + wide), THICK[4], part)
    pixel.rect(img, x + 9, y + 9, 12, 2, THICK[4])
    pixel.rect(img, x + 9, y + 9, 2, 8, THICK[4])


def caged_lamp(img: np.ndarray, x: int, y: int) -> None:
    """A lamp in a cage, in case it should wish to join in."""
    cone = (YY >= y + 6) & (YY < 100) & (np.abs(XX + 0.5 - x) < 7 + (YY - y - 6) * 0.42)
    wash(img, cone, "#fff0c0", 0.24)
    halo(img, x + 0.5, y + 7, 17, AMBER[3], 0.34)
    pixel.grid(img, x - 7, y, """
.....kkkkk.....
.....kIiJk.....
...kkkkkkkkk...
..kIiiiiiiJJk..
.kkkkkkkkkkkkk.
.kaakaaakaaaAk.
.kawkwwakaaaAk.
.kkkkkkkkkkkkk.
.kawkwwakaaaAk.
.kaakaaakaaaAk.
..kaakaakaaAk..
...kkkkkkkkk...
.....kkkkk.....
""", {"k": IRON[0], "I": IRON[4], "i": IRON[2], "J": IRON[1], "a": AMBER[3], "w": "#fffbe6", "A": AMBER[2]})


def egg_drop(img: np.ndarray, x: int, rail: int, drop: int) -> None:
    """The next one. It hangs from the crane in a harness, under a parachute that somebody has embroidered."""
    pixel.rect(img, x - 15, rail + 2, 30, 10, IRON[0])
    pixel.rect(img, x - 14, rail + 3, 28, 8, BRASS[2])
    pixel.rect(img, x - 14, rail + 3, 28, 1, BRASS[4])
    pixel.rect(img, x - 14, rail + 9, 28, 2, BRASS[1])
    for dx in (-9, 9):
        pixel.paint(img, pixel.disc(W, H, x + dx, rail + 2, 4.6), IRON[0])
        pixel.paint(img, pixel.disc(W, H, x + dx, rail + 2, 3.4), IRON[3])
        pixel.rect(img, x + dx - 1, rail + 1, 2, 2, IRON[0])
    top = rail + drop
    pixel.rect(img, x - 1, rail + 12, 1, top - rail - 12, IRON[3])
    pixel.rect(img, x, rail + 12, 1, top - rail - 12, IRON[0])
    cloth = (((XX + 0.5 - x) / 17.0) ** 2 + ((YY + 0.5 - top - 13) / 13.0) ** 2 < 1) & (YY < top + 13 - 2 * (np.abs((XX - x + 20) % 8 - 4) < 2))
    rose = RAMP["rose"]
    solid(img, cloth, [rose[0], rose[1], rose[2], rose[2]])
    pixel.paint(img, cloth & ((XX - x + 40) // 4 % 2 == 0), "#fbf0e0")
    pixel.paint(img, cloth & (XX > x + 9) & ((XX + YY) % 2 == 0), rose[1])
    for dx in (-14, -6, 6, 13):
        pixel.paint(img, PAPER.stroke((x + dx, top + 13), (x, top + 31)), "#6e5a50")
    pixel.grid(img, x - 5, top + 28, """
...kkkk...
..keeeek..
.kewweeek.
.kewweeEk.
.ktttttTk.
.keeteeEk.
..keteEk..
...kkkk...
""", {"k": "#5e463e", "e": "#fff4e2", "w": "#ffffff", "E": "#dcc6a8", "t": RAMP["teal"][2], "T": RAMP["teal"][1]})


def test_plates(img: np.ndarray, rng: np.random.Generator, foot: int) -> None:
    """The test floor: iron plates in pale paint, the hourglass of the city in the middle, and what experiments left."""
    near, u, v = depth()
    floor = YY >= foot
    tones = [mix(PLATE[2], PLATE[3], t) for t in (0.2, 0.42, 0.6)]
    col, row = np.floor(u * 0.62 + 40.5).astype(int), np.floor(v * 1.5 + 0.2).astype(int)
    pick = (col * 7 + row * 3 + col * row) % 3
    for k, tone in enumerate(tones):
        pixel.paint(img, floor & (pick == k), tone)
    joint = (col != np.roll(col, 1, axis=1)) | (row != np.roll(row, 1, axis=0))
    below = np.roll(joint, 1, axis=0)
    pixel.paint(img, floor & below & ~joint & (YY > foot + 6), mix(PLATE[3], PLATE[4], 0.35))
    pixel.paint(img, floor & joint, mix(PLATE[1], PLATE[2], 0.35))
    # The ring and the glass, worn by boots and wheels.
    cx, cy = 320, 184
    d = steady.hypot((XX + 0.5 - cx) / 122, (YY + 0.5 - cy) / 40)
    worn = noise(rng, XX / 5.0, YY / 2.6) > -0.42
    paint = mix(PLATE[4], "#ffffff", 0.2)
    t = np.clip((YY - (cy - 24)) / 48.0, 0, 1)
    half = 40 * np.minimum(np.abs(t * 2 - 1) * 1.25, 1) + 4
    glass = (np.abs(XX + 0.5 - cx) < half) & (YY >= cy - 24) & (YY < cy + 24)
    hollow = (np.abs(XX + 0.5 - cx) < half - 6) & (YY >= cy - 22) & (YY < cy + 22) & (np.abs(YY + 0.5 - cy) > 4)
    caps = (np.abs(XX + 0.5 - cx) < 52) & (np.abs(np.abs(YY + 0.5 - cy) - 25) < 2.5)
    marks = (np.abs(d - 0.96) < 0.045) | (np.abs(d - 0.84) < 0.014) | glass & ~hollow | caps
    wash(img, floor & marks & worn, paint, 0.46)
    heap = (YY + 0.5 - cy) > 12 + (XX + 0.5 - cx) ** 2 / 150.0
    wash(img, floor & hollow & worn & (heap | (t > 0.24) & (t < 0.42)), paint, 0.26)
    for x, y, r, seed in ((132, 196, 46, 0.5), (516, 188, 40, 2.1), (598, 224, 34, 4.0), (30, 228, 30, 3.1)):
        singe(img, floor, burst(x, y, r, seed, 0.36), 0.2)
    pixel.rect(img, 0, foot, W, 3, mix(PLATE[0], IRON[0], 0.4))
    wash(img, floor & (YY < foot + 7) & ((XX + YY) % 2 == 0), IRON[0], 0.4)


def test_vault() -> np.ndarray:
    """Under Glasswater, where everything is tried out on eggs: walls like a sofa, glass as thick as a book,
    and targets nobody has ever hit."""
    rng = np.random.default_rng(547)
    img = pixel.new(W, H)
    foot = 120
    pixel.rect(img, 0, 0, W, foot, PAD[2])
    padding(img, 0, 24, W, 100)
    wall = (YY >= 26) & (YY < 100)
    for x, y, r, seed in ((112, 74, 34, 0.2), (446, 82, 30, 1.7), (196, 92, 26, 3.0), (590, 40, 30, 2.4)):
        singe(img, wall, burst(x, y, r, seed), 0.3)
    girder(img, 0, 100, W, 12)
    stripes = (YY >= 113) & (YY < 119)
    yellow = stripes & ((XX + YY) % 16 < 8)
    pixel.rect(img, 0, 112, W, 8, IRON[0])
    pixel.paint(img, yellow, mix(BRASS[2], IRON[1], 0.22))
    pixel.paint(img, yellow & (YY == 113), mix(BRASS[3], IRON[1], 0.12))
    # The ceiling, with the rail of a crane.
    pixel.rect(img, 0, 0, W, 24, IRON[1])
    pixel.paint(img, (YY < 12) & (XX % 40 < 3), IRON[0])
    pixel.paint(img, (YY < 12) & (XX % 40 == 3), IRON[2])
    pixel.rect(img, 0, 22, W, 3, IRON[0])
    girder(img, 0, 12, W, 9)
    for x in (72, 228, 398, 554):
        girder(img, x, 24, 14, 88)
    thick_window(img, 252, 40, 136, 52)
    for x in (198, 500):
        bullseye(img, x, 62, 17)
    for x in (24, 120, 618):
        caged_lamp(img, x, 26)
    egg_drop(img, 446, 12, 22)
    stand_up(img, testing.fan_wall(1), 40, 90)
    test_plates(img, rng, foot)
    stand_up(img, testing.parts_bench(), 34, 131)
    stand_up(img, testing.sorry_cake(0), 108, 130)
    stand_up(img, testing.fire_buckets(), 158, 129)
    stand_up(img, testing.dummy(), 320, 129)
    stand_up(img, testing.oil_drum(), 494, 129)
    stand_up(img, testing.oil_drum(), 508, 132)
    stand_up(img, testing.test_sled(0), 556, 131)
    stand_up(img, testing.dummy(), 604, 129)
    return img


SCENES = {"crown_reef": crown_reef, "causeway": causeway, "royal_museum": royal_museum, "test_vault": test_vault}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = fit(SCENES[name]())
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
