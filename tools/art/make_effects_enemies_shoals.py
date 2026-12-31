"""Effects of the moves of the Shoals' enemies and of the Gloam Ray. Enemies stand on the left.

They are made of lagoon light, cut glass, wind, coral and dusk. None of them flashes: light grows once and fades
once, because hard flashes can hurt people.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from clockwork import LINE, ball, lined, poly, polar, stamp, tube, turned
from effects import C, FEET, FX, S, arc, around, disc, flat, frame, light, mote, ring, spokes, streak
from growth import mass, smooth
from make_enemies_shoals import maze, oval
from palette import RAMPS
from rig import Point

SIZE = (S, S)
for _name in ("star_glow", "star_violet", "star_lantern", "high_sky", "prism_glass", "storm_cloud", "gloam_rim", *palette.SHOALS_EFFECTS):
    FX[_name] = RAMPS[_name]
INK, RIM, GLASS, CLOUD, CORAL, SKY, GLOW = (RAMPS[n] for n in ("gloam", "gloam_rim", "prism_glass", "storm_cloud", "star_coral", "high_sky", "star_glow"))
HORN, FAN, SPONGE = (RAMPS[n] for n in ("polyp_cream", "polyp_violet", "polyp_teal"))
RAINBOW = ("prism_rose", "prism_gold", "prism_mint", "prism_violet")
ROWS, COLUMNS = np.mgrid[0:S, 0:S]


# Mirage: one light becomes three -------------------------------------------------------------------

def bell(x: float, y: float, r: float) -> np.ndarray:
    """The outline of a jellyfish, as light remembers it."""
    dome = poly(SIZE, [(x + steady.cos(math.radians(a)) * r, y + steady.sin(math.radians(a)) * (r if a > 180 else r * 0.22)) for a in range(0, 360, 10)])
    arms = np.zeros((S, S), bool)
    for k in (-1, 0, 1):
        line, wide = smooth([(x + k * r * 0.6, y + 1), (x + k * r * 0.8 + 1.4, y + r * 0.55), (x + k * r * 0.62, y + r * (1.1 if k else 1.4))], [2.6, 2.4, 1.2])
        arms |= tube(SIZE, line, wide)
    return dome | arms


def almond(x: float, y: float, wide: float, high: float) -> np.ndarray:
    t = np.round(np.abs(ROWS + 0.5 - y) / high, 6)
    return (t < 1) & (np.abs(COLUMNS + 0.5 - x) <= np.round(wide * (1 - t * t), 6))


def mirage() -> list[np.ndarray]:
    out = []
    kinds = ("prism_rose", "star_glow", "prism_gold")
    for i in range(8):
        img = frame()
        if i < 2:  # it gathers
            light(img, almond(C, 32, (3.4, 6.4)[i], (13, 23)[i]), "star_glow", heart=1)
            for x, y in around((4, 6)[i], (20, 15)[i], 30):
                mote(img, x, y, 1, "star_lantern")
        elif i < 4:  # and comes apart
            far = (5, 11)[i - 2]
            for k in (-1, 1, 0):
                light(img, almond(C + k * far, 32, 6, (23, 21)[i - 2]), kinds[k + 1], heart=1)
        elif i < 7:  # three of the same, until nobody knows which was the first
            far, r = (16, 18.6, 19.6)[i - 4], (8.6, 9.4, 9.4)[i - 4]
            for k in (-1, 1, 0):
                shape = bell(C + k * far, 31 + (2 if k else -1) - (i - 4), r)
                if i == 4:
                    light(img, shape, kinds[k + 1])
                else:
                    edge = shape & ~(pixel.shift(shape, 1, 0) & pixel.shift(shape, -1, 0) & pixel.shift(shape, 0, 1) & pixel.shift(shape, 0, -1))
                    if i == 6:
                        edge &= (COLUMNS + ROWS) // 2 % 3 != 0
                    flat(img, edge, FX[kinds[k + 1]][3 if i == 5 else 2])
        if i >= 4:
            for k, (x, y) in enumerate(((13, 14), (51, 14), (32, 10), (22, 52), (43, 54))):
                if (k + i) % 2 or i < 6:
                    mote(img, x, y - (i - 4) * 2, 2 if (k + i) % 3 == 0 and i < 7 else 1, "star_lantern")
        out.append(img)
    return out


# Refract: a ray comes in, and goes back as a rainbow -----------------------------------------------

def facet(img: np.ndarray, x: float, y: float, r: float, lit: int) -> None:
    """One cut stone, turned a little."""
    corners = turned([(0, -r), (r * 0.62, -r * 0.3), (r * 0.62, r * 0.42), (0, r), (-r * 0.62, r * 0.42), (-r * 0.62, -r * 0.3)], (x, y), 14)
    middle = turned([(-r * 0.08, -r * 0.12)], (x, y), 14)[0]
    small = pixel.new(S, S)
    for k in range(6):
        shade = (4, 3, 2, 1, 2, 3)[(k + lit) % 6]
        pixel.paint(small, poly(SIZE, [corners[k], corners[(k + 1) % 6], middle]), GLASS[shade])
    pixel.over(img, pixel.stack([lined(small)], LINE))


def refract() -> list[np.ndarray]:
    out = []
    at = (24, 32)
    for i in range(8):
        img = frame()
        if i in (1, 2):  # the ray comes in from the right
            light(img, streak((63, 14), (52, 19) if i == 1 else at, 3.4, 0.6), "star_lantern")
        if 3 <= i <= 6:  # and leaves in four colors
            near, far = (6, 6, 16, 30)[i - 3], (28, 44, 46, 46)[i - 3]
            for k, kind in enumerate(RAINBOW):
                a = -21 + k * 14
                flat_ray = tube(SIZE, [polar(at, a, near), polar(at, a, far)], [1.6, (4.4, 5, 3.6, 1.8)[i - 3]])
                light(img, flat_ray, kind, heart=1)
        if i < 7:
            facet(img, *at, (7, 10, 12, 13, 12, 11, 7)[i], i)
        if i in (3, 4):  # it flares: one soft star, no more
            light(img, spokes(at[0] + 2, at[1] - 3, 0, (13, 9)[i - 3], 4, 0, 3, peak=0.1), "prism_glass", rim=False)
        if i >= 4:
            for k, (x, y) in enumerate(((46, 16), (55, 27), (58, 40), (48, 48), (36, 20))):
                if (k + i) % 2:
                    mote(img, x + (i - 4), y, 1 if i > 5 else 2, RAINBOW[k % 4])
        out.append(img)
    return out


# Thunderclap: a clap of wind -----------------------------------------------------------------------

def thunderclap() -> list[np.ndarray]:
    out = []
    at = (C, 33)
    for i in range(8):
        img = frame()
        if i >= 2:  # rings of sound, one behind the other
            for k in range(3):
                r = 9 + (i - 2) * 5.4 - k * 7
                if 6 < r < 31:
                    thin = max(3.6 - r * 0.07 - k * 0.6, 1.2)
                    light(img, ring(*at, r, r * 0.86, thin, gaps=0 if r < 20 else 7, keep=0.74 if r < 27 else 0.46, phase=i * 9), "high_sky" if k % 2 else "star_violet")
        if i < 5:  # the cloud draws a breath and claps
            r = (5, 7.4, 9.4, 7, 4)[i]
            puffs = [(-r * 0.8, 1, 0.62), (r * 0.8, 1, 0.64), (-r * 0.36, -r * 0.5, 0.66), (r * 0.42, -r * 0.44, 0.6), (0, 0.6, 0.8)]
            pixel.over(img, pixel.stack([lined(mass(ball(SIZE, (at[0] + x, at[1] + y), r * q), (at[0] + x, at[1] + y), r * q * 1.1, r * q * 1.1, "storm_cloud", (0.3, 0.74, 1.1))) for x, y, q in puffs], LINE))
        if i in (1, 2, 3):  # small sparks, like fireflies
            for k, (x, y) in enumerate(((20, 22), (45, 25), (24, 46), (42, 45))):
                if (k + i) % 2:
                    pixel.over(img, pixel.stack([stamp(SIZE, "..h\n.hh\nhh.\n.hh\nhh.\nh.." if k % 2 else "h..\nhh.\n.hh\nhh.\n.hh\n..h", {"h": RAMPS["star_lantern"][3]}, x, y - 3)], LINE))
        if i >= 5:  # and wind that runs off to both sides
            for way in (-1, 1):
                for y, long in ((22, 11), (34, 15), (46, 10)):
                    x = C + way * (13 + (i - 4) * 4.4)
                    end = x + way * long * (1.1 - (i - 4) * 0.2)
                    line, wide = smooth([(x, y), ((x + end) / 2, y - 1.6), (end, y), (end + way * 1.6, y - 3), (end - way * 1, y - 4)], [1, 2.4 - (i - 4) * 0.4, 2, 1.6, 1])
                    light(img, tube(SIZE, line, wide), "high_sky", rim=i < 6, heart=1)
        out.append(img)
    return out


# Brittle Hug: two arms of coral --------------------------------------------------------------------

def coral_twig(points: list[Point], wide: list[float], ramp: list[str]) -> np.ndarray:
    line, widths = smooth(points, wide)
    mask = tube(SIZE, line, widths)
    img = pixel.new(S, S)
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, mask & ~pixel.shift(mask, -1, 0), ramp[1])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), ramp[3])
    pixel.paint(img, mask & ball(SIZE, line[-1], widths[-1] * 0.5 + 0.8), ramp[4])
    return lined(img)


def coral_arm(way: int, near: float, low: float) -> list[np.ndarray]:
    """It comes from one side and bends around the front. `near` is how far it has closed. Things grow on it, and its
    end is a round lump of brain coral with three blunt branches, the same as the Golem's own hand."""
    x = lambda q: C + way * q
    line, wide = smooth([(x(33), 47 + low), (x(25 - near * 4), 42 + low), (x(18 - near * 13), 38 + low), (x(12 - near * 17), 36.6 + low)], [12, 11, 9.4, 8])
    mask = tube(SIZE, line, wide)
    img = mass(mask, (x(16), 39 + low), 22, 13, "star_coral", (0.32, 0.72, 1.06))
    maze(mask, (x(16), 39 + low), img, CORAL[1], 1.1)
    hand = line[-1]
    palm = oval(SIZE, hand, 7, 6.4)
    fist = mass(palm, hand, 7.4, 6.8, "star_coral", (0.3, 0.76, 1.06))
    maze(palm, hand, fist, CORAL[1], 1.25)
    ahead = 180 if way > 0 else 0
    layers = []
    for k, (at, a) in enumerate(((5, -118), (9, -74), (13, -112))):  # staghorn and sponges along its back
        q = line[at]
        ramp = (HORN, SPONGE, FAN)[k]
        tilt = a if way > 0 else -180 - a
        layers.append(coral_twig([q, polar(q, tilt, 8), polar(q, tilt + 8, 12.6)], [5, 4.2, 3.4], ramp))
    layers.append(lined(img))
    for turn in (-44, -4, 36):
        layers.append(coral_twig([hand, polar(hand, ahead + turn * way, 6.4), polar(hand, ahead + turn * way * 0.8, 9.6)], [5.4, 5, 4.2], CORAL))
    layers.append(lined(fist))
    for at in (7, 12):
        layers.append(stamp(SIZE, ".t.\ntTt\n.t.", {"t": SPONGE[2], "T": SPONGE[4]}, line[at][0] - 1.5, line[at][1] - 0.5))
    return layers


HEART = ".hh.hh.\nhHhhhhh\nhhhhhhh\n.hhhhh.\n..hhh..\n...h..."


def brittle_hug() -> list[np.ndarray]:
    out = []
    pink = RAMPS["prism_rose"]
    for i in range(8):
        img = frame()
        if i < 6:
            near = (-0.5, 0.1, 0.62, 0.86, 0.8, 0.1)[i]
            low = (6, 4, 3, 4, 3, 6)[i]
            layers = coral_arm(1, near, low - 3)
            pixel.over(img, pixel.stack(layers, LINE))
            pixel.over(img, pixel.stack(coral_arm(-1, near, low + 5), LINE))
        if i in (3, 4):  # that was a little too hard
            for k, a in enumerate((-150, -120, -90, -60, -30)):
                r = 17 + (i - 3) * 4 + (k % 2) * 2
                light(img, streak(polar((C, 33), a, r), polar((C, 33), a, r + 6), 2.4), "prism_rose", rim=False)
        if i >= 3:  # crumbs jump off and fall
            t = i - 3
            for k, (x, vx) in enumerate(((17, -2.6), (24, -1.2), (32, 0.4), (40, 1.4), (47, 2.8))):
                y = 30 - (k % 3) * 3 - t * 5 + t * t * 2.7
                if y < FEET:
                    pixel.rect(img, round(x + vx * t), round(y), 2, 2, CORAL[3 if k % 2 else 4])
                    pixel.put(img, round(x + vx * t) + 1, round(y) + 1, CORAL[1])
        if i >= 4:  # it meant well
            pixel.over(img, pixel.stack([stamp(SIZE, HEART if i < 7 else ".h.h.\nhHhhh\n.hhh.\n..h..", {"h": pink[2], "H": pink[4]}, C - (3.5 if i < 7 else 2.5), 17 - (i - 4) * 3)], LINE))
        out.append(img)
    return out


# Dim: a scrap of dusk ------------------------------------------------------------------------------

def scrap(line: list[Point], wide: list[float], torn: float = 0) -> np.ndarray:
    points, widths = smooth(line, wide)
    mask = tube(SIZE, points, widths)
    if torn:
        mask &= np.round(steady.sin(np.round(COLUMNS * 0.9 + ROWS * 0.35, 6)) + steady.sin(np.round(ROWS * 1.1 - COLUMNS * 0.4, 6)), 6) > -1 + torn
    img = pixel.new(S, S)
    pixel.paint(img, mask, INK[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, -2), INK[1])
    pixel.paint(img, mask & pixel.shift(mask, 0, 2) & ~pixel.shift(mask, 0, 3), INK[3])
    pixel.paint(img, mask & ~pixel.shift(mask, 1, 1), RIM[2])
    pixel.paint(img, mask & ~pixel.shift(mask, 0, 1) & ((COLUMNS + ROWS) % 5 < 2), RIM[3])
    return pixel.stack([lined(img)], LINE)


def dim() -> list[np.ndarray]:
    """It sails down like a leaf, lies over the eyes for a moment and crumbles. Eyes are near y = 26."""
    out = []
    ways = [([(6, 8), (12, 4), (19, 8), (26, 5)], [2, 7, 8, 2]), ([(12, 14), (20, 20), (30, 15), (39, 20)], [2, 9, 10, 3]), ([(14, 22), (24, 27), (36, 24), (48, 27)], [3, 11, 11, 4])]
    for i in range(8):
        img = frame()
        if i < 3:
            line, wide = ways[i]
            pixel.over(img, scrap(line, wide))
        elif i < 6:  # around the head, with two ends that wave behind it
            wave = (0, 2.4, -1)[i - 3]
            pixel.over(img, scrap([(44, 25), (51, 23 + wave), (57, 27 - wave), (61, 24 + wave)], [4, 5, 4, 1.6]))
            pixel.over(img, scrap([(44, 27), (49, 31 - wave), (54, 33 + wave), (57, 38)], [4, 4.6, 3.6, 1.4]))
            pixel.over(img, scrap([(18, 26), (25, 27.4), (32, 27.6), (39, 27), (46, 25.6)], [8, 11.4, 12, 11.4, 7], 0 if i < 5 else 0.24))
        for k, (x, y) in enumerate(((22, 30), (31, 27), (40, 30), (47, 26), (27, 22), (53, 30))):
            if i >= 5 and not (i == 7 and k % 2):  # flakes
                t = i - 5
                pixel.over(img, pixel.stack([stamp(SIZE, ("dd.\nddd\n.dd", ".d\ndd\nd.", "d")[(k + t) % 3 if t < 2 else 2], {"d": INK[2]}, x + t * 2 - 1, y + t * (5 + k % 3))], LINE))
        if 3 <= i <= 5:
            for k, (x, y) in enumerate(((20, 16), (33, 13), (45, 17))):
                if (k + i) % 2:
                    mote(img, x, y - (i - 3), 1, "gloam_rim")
        out.append(img)
    return out


# The Gloam Ray: the tip of its wing ----------------------------------------------------------------

def wing(points: list[Point], wide: list[float], drift: int) -> np.ndarray:
    line, widths = smooth(points, wide, 8)
    mask = tube(SIZE, line, widths)
    img = pixel.new(S, S)
    pixel.paint(img, mask, INK[1])
    inner = pixel.shift(mask, 3, 3) & mask
    pixel.paint(img, inner, INK[2])
    storm = np.round(steady.sin(np.round(COLUMNS * 0.32 + 1.6 * steady.sin(np.round(ROWS * 0.21 + drift * 0.5, 6)), 6)) + steady.sin(np.round(ROWS * 0.36 - COLUMNS * 0.12, 6)), 6)
    pixel.paint(img, inner & (storm > 0.9), INK[3])
    edge = mask & ~(pixel.shift(mask, 1, 0) & pixel.shift(mask, -1, 0) & pixel.shift(mask, 0, 1) & pixel.shift(mask, 0, -1))
    edge &= (ROWS > 0) & (COLUMNS > 0)  # it goes on beyond the picture
    pixel.paint(img, edge, RIM[2])
    pixel.paint(img, edge & ~pixel.shift(mask, -1, -1), RIM[3])
    pixel.paint(img, mask & ball(SIZE, line[-1], 5) & edge, RIM[4])
    for k in range(6, len(line) - 3, 4):  # its small lights
        x, y = line[k]
        pixel.rect(img, math.floor(x), math.floor(y), 2, 2, GLOW[3 if (k // 4 + drift) % 3 else 4])
        pixel.put(img, math.floor(x) + 1, math.floor(y) + 1, GLOW[2])
    return pixel.stack([lined(img)], LINE)


def gloam_ray() -> list[np.ndarray]:
    out = []
    reach = [([(-8, -8), (8, -2), (19, 9)], [36, 20, 2]), ([(-8, -6), (12, 2), (26, 13), (33, 26)], [38, 26, 14, 2]), ([(-8, -2), (16, 9), (33, 25), (42, 46)], [40, 29, 17, 2]),
             ([(-8, 6), (16, 15), (39, 29), (55, 51)], [38, 28, 16, 2]), ([(-10, 26), (8, 38), (27, 47), (47, 50)], [32, 21, 11, 2]), ([(-10, 44), (2, 50), (13, 53), (25, 52)], [22, 13, 7, 1.6])]
    for i in range(8):
        img = frame()
        if 2 <= i <= 5:  # the air it pushes before it
            t = i - 2
            for k in range(2):
                light(img, arc(24, 14, 26 + k * 6 + t * 3, 24 + k * 6 + t * 3, -34 + t * 16 + k * 5, 26 + t * 18 - k * 5, 3.2 - k * 0.8), "star_violet" if k % 2 else "high_sky", heart=1)
        if i < 6:
            pixel.over(img, wing(*reach[i], i))
        if i in (3, 4, 5, 6):  # and where it touches the ground, the air rolls away in a low ring
            r = (9, 16, 22, 26)[i - 3]
            light(img, ring(38, FEET - 1, r, r * 0.26, (2.6, 2.4, 2, 1.4)[i - 3], gaps=0 if i < 5 else 6, keep=0.7, phase=i * 11), "gloam_rim", rim=i < 5, heart=1)
        if i >= 4:  # stars that were in the dark stay behind for a moment
            for k, (x, y) in enumerate(((20, 18), (33, 12), (45, 23), (52, 36), (28, 33), (13, 32))):
                if (k + i) % 3 or i < 6:
                    mote(img, x + (i - 4), y + (i - 4) * 2, 2 if (k + i) % 3 == 0 and i < 7 else 1, "star_lantern" if k % 2 else "gloam_rim")
        out.append(img)
    return out


EFFECTS = {"en_mirage_jelly": mirage, "en_prism_shark": refract, "en_storm_elemental": thunderclap, "en_coral_golem": brittle_hug, "en_gloam_fry": dim, "boss_gloam_ray": gloam_ray}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
