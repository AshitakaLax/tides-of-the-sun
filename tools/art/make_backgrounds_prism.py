"""Draws the battle backgrounds of Prism Deep, 640x240: the Shelf, the Wall, the Drowned Hall and the Tide-Well.

The first two lie under water, the other two are dry. All of them are blue, and bright enough to see everything.
As in `make_backgrounds.py` the ground starts at y = 120 and is calm where the fighters stand, and the middle 320
pixels hold what names the room.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
import vault_well
from make_backgrounds import XX, YY, noise
from make_backgrounds_cay import depth, patches, rock_face
from make_backgrounds_crownhaven import antler, brain, fan, starfish, table, tubes
from make_backgrounds_vault import water_net
from mistwood_scenery import PAPER, rope, solid, wash
from scenery import H, W, bands
from shoals_scenery import AIR, ALL, CHECK, PAPERS, PEARL, RAMP, few_colors, field, glow, mix, steps

DEEP, STONE, SAND = RAMP["deep_blue"], RAMP["deep_stone"], RAMP["deep_sand"]
BRASS, VIOLET = RAMP["star_lantern"], RAMP["star_violet"]
DX = (XX + 0.5 - 320) / 320.0  # -1 at the left edge, 1 at the right one


def sunk(ramp: list[str], part: float = 0.34, sea: str = DEEP[4]) -> list[str]:
    """A ramp under some fathoms of clear water."""
    return [mix(c, sea, part) for c in (ramp if len(ramp) > 4 else ramp + [mix(ramp[-1], "#ffffff", 0.5)])]


CORALS = {"rose": sunk(RAMP["star_coral"]), "gold": sunk(RAMP["coral_gold"], 0.38), "violet": sunk(VIOLET, 0.2), "teal": sunk(RAMP["star_lagoon"], 0.2),
          "pink": sunk(RAMP["star_sail_pink"], 0.3), "pale": sunk(PEARL, 0.42)}


def reef(img: np.ndarray, rng: np.random.Generator, spots: list[tuple[str, int, int, int, str]], air: float = 0.0, far: str = DEEP[4]) -> None:
    """Corals from the back to the front: kind, x, foot, size, color. `air` lets them fade into the blue."""
    for kind, x, foot, size, color in sorted(spots, key=lambda s: s[2]):
        ramp = [mix(c, far, air) for c in CORALS[color]]
        if kind == "antler":
            antler(img, x, foot, size, ramp, rng)
        elif kind == "fan":
            fan(img, x, foot, size, ramp, 0.08)
        else:
            {"brain": brain, "tubes": tubes, "table": table}[kind](img, x, foot, size, ramp)


def rays_from_above(img: np.ndarray, spots: list[tuple[int, int]], foot: int, part: float = 0.3, color: str = DEEP[6]) -> None:
    """Shafts of light that slant down from the surface and fade on their way."""
    for x, wide in spots:
        lean = XX - x + YY * 0.42
        beam = (lean >= 0) & (lean < wide + YY * 0.12)
        for y0, y1, share in ((0, foot * 0.36, 1.0), (foot * 0.36, foot * 0.68, 0.62), (foot * 0.68, foot, 0.32)):
            wash(img, beam & (YY >= y0) & (YY < y1), color, part * share)
            wash(img, beam & (YY >= y1) & (YY < y1 + 3) & CHECK, color, part * share * 0.6)


def fishes(img: np.ndarray, rng: np.random.Generator, x: int, y: int, count: int, way: int, tones: tuple[str, str], spread: tuple[int, int] = (22, 9)) -> None:
    """A shoal of tiny fish that all think the same."""
    for _ in range(count):
        fx, fy = x + int(rng.normal(0, 1) * spread[0] / 2), y + int(rng.normal(0, 1) * spread[1] / 2)
        pixel.rect(img, fx, fy, 3, 1, tones[0])
        pixel.put(img, fx - way if way > 0 else fx + 3, fy - int(rng.integers(0, 2)), tones[1])


def bubbles(img: np.ndarray, rng: np.random.Generator, x: int, y0: int, y1: int, count: int, wide: float = 5) -> None:
    """Silver bubbles that rise from y0 to y1, larger the higher they are."""
    for k in range(count):
        t = (k + rng.random()) / count
        y = int(y0 - t * (y0 - y1))
        bx = int(x + steady.sin(t * 13.0) * wide * 0.4 + rng.uniform(-1, 1) * wide * (0.4 + 0.6 * t))
        pick = rng.random() + 0.3 * t
        if pick > 0.95:
            pixel.grid(img, bx - 2, y - 2, ".bb.\nbwcb\nbccb\n.bb.", {"b": DEEP[6], "w": "#ffffff", "c": DEEP[5]})
        elif pick > 0.5:
            pixel.grid(img, bx - 1, y - 1, ".b.\nbwb\n.b.", {"b": DEEP[6], "w": "#ffffff"})
        else:
            pixel.put(img, bx, y, "#e6f8f4")


def kelp(img: np.ndarray, x: int, foot: int, top: int, ramp: list[str], seed: int) -> None:
    """A strand of kelp that sways, with leaves on both sides."""
    for y in range(top, foot):
        cx = x + round(3.4 * float(steady.sin(y / 13.0 + seed)) * (1 - (y - top) / (foot - top) * 0.7))
        pixel.rect(img, cx, y, 2, 1, ramp[1])
        pixel.put(img, cx, y, ramp[2])
        if (y + seed) % 7 == 0:
            side = 1 if (y // 7 + seed) % 2 else -1
            for k in range(1, 8):
                pixel.put(img, cx + side * k, y - k // 2, ramp[3] if side < 0 else ramp[2])
                pixel.put(img, cx + side * k, y - k // 2 + 1, ramp[1])


def sea_floor(img: np.ndarray, rng: np.random.Generator, floor: np.ndarray, tones: list[str], net: str, seed: int) -> None:
    """Pale sand in soft waves, and on it the net of light that the surface draws."""
    _, u, v = depth(108)
    hills = 0.6 * noise(rng, u * 0.9 + seed, v * 1.6 + 5) + 0.4 * noise(rng, u * 2.2 + 9, v * 4.2) + 0.35 - np.abs(DX) ** 3 * 0.8
    patches(img, floor, hills, tones, [-0.35, -0.02, 0.3, 0.66])
    ripple = np.abs(steady.sin(v * 24 + noise(rng, u * 1.7 + 4, v * 3) * 3.5)) < 0.2
    pixel.paint(img, floor & ripple & (hills > -0.1) & (noise(rng, u * 3 + 1, v * 3) > -0.1), tones[2])
    mesh = water_net(rng, u * 1.5 + 60, v * 3.8 + 30)
    wash(img, floor & (mesh < 0.075), net, 0.42)
    wash(img, floor & (mesh >= 0.075) & (mesh < 0.13) & CHECK, net, 0.24)


def slabs(img: np.ndarray, rng: np.random.Generator, area: np.ndarray, tones: list[str], bend: float = 0.0, size: float = 0.4) -> np.ndarray:
    """A floor of large stones. `tones`: joint, three shades, the light on an edge. Returns where the joints are."""
    near = np.clip((YY - bend * DX * DX - 106) / 134.0, 0.02, 1)
    u, v = (XX - 320) / (18 + 74 * near), 5.2 / (0.32 + near)
    row = np.floor(v * 1.5 + 0.35).astype(int)
    col = np.floor(u * size + 40 + (row % 2) * 0.5).astype(int)
    pick = (col * 5 + row * 7) % 5
    for k, tone in enumerate((tones[2], mix(tones[1], tones[2], 0.55), tones[2], mix(tones[2], tones[3], 0.45), mix(tones[2], tones[3], 0.2))):
        pixel.paint(img, area & (pick == k), tone)
    worn = noise(rng, u * 1.3 + 7, v * 3.6)
    pixel.paint(img, area & (worn > 0.5), mix(tones[2], tones[3], 0.62))
    pixel.paint(img, area & (worn < -0.62), mix(tones[1], tones[2], 0.35))
    joint = (col != np.roll(col, 1, axis=1)) | (row != np.roll(row, 1, axis=0))
    joint[:, 0] = False
    pixel.paint(img, area & np.roll(joint, 1, axis=0) & ~joint, mix(tones[2], tones[4], 0.55))
    pixel.paint(img, area & joint, tones[0])
    return joint


# The Shelf -------------------------------------------------------------------------------------------

def terrace(img: np.ndarray, rng: np.random.Generator, left: float, right: float, top: float, foot: int, ramp: list[str], seed: int) -> np.ndarray:
    """A step of the reef: a flat top full of small growth, and a rounded face with holes in it."""
    lip = top + 1.6 * steady.sin(XX / 11.0 + seed) + 0.9 * steady.sin(XX / 4.1 + seed * 2)
    bow = 3 * steady.sin(YY / 9.0 + seed)
    body = (XX >= left + bow) & (XX < right + bow) & (YY >= np.round(lip)) & (YY < foot)
    pixel.paint(img, body, ramp[1])
    down = YY - lip
    lump = noise(rng, XX / 9.0 + seed, YY / 7.0)
    pixel.paint(img, body & (lump > 0.12), mix(ramp[1], ramp[2], 0.6))
    pixel.paint(img, body & (lump > 0.5), ramp[2])
    pixel.paint(img, body & (lump < -0.42), ramp[0])
    pixel.paint(img, body & (down < 5 + 2 * lump), ramp[2])
    pixel.paint(img, body & (down < 2.4), ramp[3])
    pixel.paint(img, body & (down < 1), ramp[4])
    for x in range(int(left) + 3, int(right) - 2, 5):  # tufts along its edge
        h = int(rng.integers(2, 6))
        if 0 <= x < W:
            y = int(lip[0, x]) if lip.ndim > 1 else int(top)
            tone = (ramp[3], ramp[4], mix(ramp[3], CORALS["rose"][2], 0.4), mix(ramp[3], CORALS["violet"][2], 0.4))[int(rng.integers(0, 4))]
            pixel.rect(img, x, y - h + 1, 1, h, tone)
            pixel.rect(img, x - 1, y - h + 2, 3, 1, tone)
    return body


def small_bell(img: np.ndarray, x: int, y: int) -> None:
    """The diving bell, far away on its cable, with a lamp and a round window. The others hold the rope."""
    rope(img, [(x, -2), (x, y)], (DEEP[2],))
    b = sunk(RAMP["star_lantern"], 0.26)
    pixel.grid(img, x - 8, y, "......kkkkk......\n.....kbbbbbk.....\n......kbbbk......\n....kkkhhbkkk....\n...khhhbbbbbdk...\n..khhbbkkkbbbdk..\n..khbbkwwykbbdk..\n.khhbbkwyykbbddk.\n.khbbbbkkkbbbbdk.\n.khhhhhhhhhhhddk.\n.kbbbbbbbbbbbddk.\nkhhbbbbbbbbbbbddk\nkkkkkkkkkkkkkkkkk\n.d..d..d..d..d..d", {"k": DEEP[1], "b": b[2], "h": b[3], "d": b[1], "w": "#fffbe8", "y": BRASS[2]})
    pixel.rect(img, x + 8, y + 13, 1, 1, DEEP[2])


def vent(img: np.ndarray, rng: np.random.Generator, x: int, y: int, top: int) -> None:
    """Where air comes out of the ground: a ring of pale sand and a column of silver bubbles."""
    for rx, ry, tone in ((19, 5.4, SAND[5]), (14, 3.7, SAND[3]), (9, 2.2, DEEP[3]), (6, 1.3, DEEP[2])):
        pixel.paint(img, ((XX + 0.5 - x) / rx) ** 2 + ((YY + 0.5 - y) / ry) ** 2 < 1, tone)
    steps(img, YY < y, np.clip(1 - np.abs(XX + 0.5 - x) / 15.0, 0, 1) * np.clip((YY - top) / (y - top), 0, 1), DEEP[6], [(0.2, 0.1), (0.5, 0.2)])
    bubbles(img, rng, x, y - 1, top, 46, 6)


def prism_shelf() -> np.ndarray:
    """Terraces of coral under a surface full of stars. The bell hangs behind, and air comes from the sand."""
    rng = np.random.default_rng(541)
    img = pixel.new(W, H)
    bands(img, [DEEP[6], mix(DEEP[5], DEEP[6], 0.4), DEEP[5], mix(DEEP[4], DEEP[5], 0.45), DEEP[4], mix(DEEP[3], DEEP[4], 0.45), DEEP[3]], [0, 5, 13, 26, 44, 68, 92], 0, 130)
    # The surface from below: light that swims, and the lanterns above it as spots of gold.
    mesh = water_net(rng, XX / (14.0 + YY * 0.3) + 20, YY / 4.0 + 6)
    pixel.paint(img, (YY < 16) & (mesh < 0.16 - YY * 0.006), "#d8f4ec")
    pixel.paint(img, (YY < 9) & (mesh < 0.07), "#ffffff")
    for x in (190, 232, 402, 446, 88, 560):
        pixel.paint(img, ((XX - x) / 9.0) ** 2 + ((YY - 4) / 2.2) ** 2 < 1, mix(BRASS[3], DEEP[6], 0.3))
    # The far side of the shelf goes down in steps, each paler than the one before it.
    for left, right, top, tone in ((-10, 170, 60, 0.72), (118, 262, 74, 0.6), (430, 700, 66, 0.72), (372, 480, 86, 0.6), (240, 400, 98, 0.52)):
        ramp = [mix(c, DEEP[4], tone) for c in STONE]
        terrace(img, rng, left, right, top, 128, ramp, left)
        reef(img, rng, [(("antler", "fan", "tubes", "brain")[(left + k) % 4], int(left + 16 + k * (right - left - 30) / 4), round(top) + 1, 8 + (k * 5) % 6, ("rose", "violet", "gold", "teal")[(k + left) % 4])
                        for k in range(5) if -20 < left + 16 + k * (right - left - 30) / 4 < 660], tone * 0.85)
    rays_from_above(img, [(60, 22), (150, 40), (262, 18), (330, 52), (430, 16), (520, 44), (640, 30), (700, 20)], 122)
    small_bell(img, 318, 40)
    glow(img, [(318, 48, 22, 0.8)], AIR["gold"], 0.26, YY < 100)
    fishes(img, rng, 262, 70, 13, 1, (DEEP[6], DEEP[5]))
    fishes(img, rng, 402, 56, 11, -1, (DEEP[6], DEEP[5]))
    fishes(img, rng, 118, 40, 14, 1, (DEEP[6], DEEP[5]))
    fishes(img, rng, 546, 44, 14, -1, (DEEP[6], DEEP[5]))
    # The ground.
    floor = YY >= 118 + np.round(1.6 * steady.sin(XX / 19.0) + steady.sin(XX / 6.3))
    sea_floor(img, rng, floor, [mix(SAND[0], SAND[1], 0.5), SAND[1], mix(SAND[1], SAND[2], 0.6), SAND[2], mix(SAND[2], SAND[3], 0.5)], SAND[4], 21)
    pixel.paint(img, floor & ~pixel.shift(floor, 0, 1), SAND[4])
    pixel.paint(img, floor & (YY < 124) & CHECK, mix(SAND[2], SAND[3], 0.5))
    for x, size in ((168, 1), (470, 1)):
        terrace(img, rng, x - 30, x + 30, 104, 124, STONE, x)
    reef(img, rng, [("fan", 152, 106, 22, "rose"), ("tubes", 176, 106, 20, "violet"), ("brain", 192, 125, 9, "teal"), ("antler", 196, 107, 14, "gold"),
                    ("fan", 486, 106, 24, "violet"), ("antler", 460, 107, 20, "rose"), ("table", 446, 126, 13, "pink"), ("brain", 474, 126, 9, "gold"),
                    ("antler", 120, 127, 24, "violet"), ("brain", 96, 128, 14, "rose"), ("tubes", 66, 128, 28, "gold"), ("fan", 34, 130, 32, "teal"), ("table", 8, 134, 20, "pink"),
                    ("tubes", 520, 127, 26, "teal"), ("brain", 546, 129, 15, "violet"), ("antler", 578, 129, 28, "gold"), ("fan", 616, 131, 34, "rose")])
    for x, foot, top, seed in ((44, 128, 30, 1), (52, 128, 52, 4), (22, 130, 18, 7), (590, 128, 26, 2), (600, 130, 48, 5), (630, 132, 14, 9)):
        kelp(img, x, foot, top, sunk(RAMP["fern"], 0.42), seed)
    vent(img, rng, 332, 130, 8)
    reef(img, rng, [("brain", 14, 238, 26, "violet"), ("tubes", 52, 241, 30, "rose"), ("antler", 92, 240, 26, "gold"), ("fan", 616, 241, 36, "rose"), ("brain", 578, 240, 18, "teal"), ("table", 540, 239, 16, "pink")])
    for x, y, color in ((134, 214, "gold"), (508, 206, "rose"), (238, 228, "violet")):
        starfish(img, x, y, CORALS[color])
    return img


# The Wall --------------------------------------------------------------------------------------------

LIGHTS = {"amber": ("#e0702c", "#ff9c4a", "#ffe2b0"), "green": ("#2fae86", "#74e8b4", "#e2fff0"), "blue": ("#3b7fe0", "#7ab8ff", "#e6f4ff"), "white": ("#a9c4e6", "#e2f0ff", "#ffffff")}


def ray(img: np.ndarray, a: tuple[float, float], b: tuple[float, float], wide: float, kind: str, area: np.ndarray = ALL) -> None:
    """A beam of colored light through dusty water: a soft edge, a body, and a bright line in its middle."""
    c = LIGHTS[kind]
    long = float(steady.hypot(b[0] - a[0], b[1] - a[1]))
    dx, dy = (b[0] - a[0]) / long, (b[1] - a[1]) / long
    along = (XX + 0.5 - a[0]) * dx + (YY + 0.5 - a[1]) * dy
    off = np.abs((XX + 0.5 - a[0]) * dy - (YY + 0.5 - a[1]) * dx)
    on = area & (along > 0) & (along < long)
    wash(img, on & (off < wide) & (off >= wide * 0.66) & CHECK, c[0], 0.4)
    wash(img, on & (off < wide * 0.66) & (off >= wide * 0.3), c[1], 0.44)
    wash(img, on & (off < wide * 0.3), c[1], 0.8)
    wash(img, on & (off < wide * 0.12) & ((along.astype(int) % 23) < 19), c[2], 0.85)


def prism_stand(img: np.ndarray, x: int, foot: int, tall: int, kind: str) -> None:
    """A crystal as high as a person, on a turning stand of brass."""
    c = LIGHTS[kind]
    half = tall * 0.24
    glow(img, [(x + 0.5, foot - tall * 0.55, tall * 1.1, 1.0)], c[1], 0.4)
    pixel.rect(img, x - 6, foot - 5, 13, 6, DEEP[0])
    pixel.rect(img, x - 5, foot - 4, 11, 4, BRASS[1])
    pixel.rect(img, x - 5, foot - 4, 11, 1, BRASS[3])
    pixel.rect(img, x - 3, foot - 7, 7, 3, BRASS[1])
    pixel.rect(img, x - 3, foot - 7, 7, 1, BRASS[2])
    top, low = foot - tall, foot - 7
    body = pixel.poly(W, H, [(x + 0.5, top), (x + 0.5 + half, top + tall * 0.26), (x + 0.5 + half, low - tall * 0.16), (x + 0.5, low), (x + 0.5 - half, low - tall * 0.16), (x + 0.5 - half, top + tall * 0.26)])
    pixel.paint(img, pixel.grow(body) & ~body, DEEP[1])
    pixel.paint(img, body, c[1])
    pixel.paint(img, body & (XX < x - half * 0.3), c[2])
    pixel.paint(img, body & (XX > x + half * 0.4), c[0])
    pixel.paint(img, body & (np.abs(XX - x) < 1) & (YY < low - 3), "#ffffff")


def prism_wall() -> np.ndarray:
    """A ledge in the round blue shaft. Light comes down in three colors, and below there is only blue."""
    rng = np.random.default_rng(547)
    img = pixel.new(W, H)
    bend = 26 * DX * DX
    # The far side of the shaft, brighter above, with rings of rock that run around it.
    level = np.clip(2.6 - (YY - bend) / 38.0 - np.abs(DX) * 0.8, 0, 2)
    ramps = [[DEEP[0], DEEP[1], mix(DEEP[1], DEEP[2], 0.6), mix(DEEP[2], DEEP[3], 0.4), DEEP[3]], [DEEP[1], DEEP[2], mix(DEEP[2], DEEP[3], 0.7), mix(DEEP[3], DEEP[4], 0.4), DEEP[4]],
             [DEEP[2], DEEP[3], mix(DEEP[3], DEEP[4], 0.6), mix(DEEP[4], DEEP[5], 0.3), mix(DEEP[4], DEEP[5], 0.8)]]
    rock_face(img, YY < 130, rng, ramps, level, (30, 15))
    for y, deep in ((22, 5), (56, 6), (88, 7)):
        ring = YY - bend * (1.1 - y / 130.0) - y - 1.5 * steady.sin(XX / 15.0 + y) - 0.8 * steady.sin(XX / 5.0)
        lip = (ring >= 0) & (ring < deep)
        tone = ramps[2 if y < 40 else 1 if y < 70 else 0]
        wash(img, (ring >= deep) & (ring < deep + 7), DEEP[0], 0.4)
        pixel.paint(img, lip, tone[3])
        pixel.paint(img, lip & (ring < 2), tone[4])
        pixel.paint(img, lip & (ring < 1), mix(tone[4], DEEP[6], 0.4))
        pixel.paint(img, lip & (ring >= deep - 1), tone[1])
        for k in range(26):
            x = int((k + rng.random()) * W / 26)
            base = int(round(y + float(bend[0, x]) * (1.1 - y / 130.0) + 1.5 * float(steady.sin(x / 15.0 + y))))
            size, color = int(rng.integers(4, 9)), ("rose", "violet", "teal", "gold", "pink")[int(rng.integers(0, 5))]
            if 152 < x < 176 or 200 < x < 232 or 414 < x < 446 or 308 < x < 338:
                continue
            reef(img, rng, [(("antler", "fan", "brain")[int(rng.integers(0, 3))], x, base + 1, size, color)], 0.35 + y / 260.0, DEEP[3])
    rays_from_above(img, [(286, 60), (170, 20), (440, 24)], 100, 0.26)
    # The deep under us, where the shaft goes on.
    gone = ((XX + 0.5 - 320) / 300.0) ** 2 + ((YY + 0.5 - 132) / 34.0) ** 2
    steps(img, YY < 132, 1 - gone, DEEP[0], [(0.0, 0.34), (0.3, 0.55), (0.62, 0.75)])
    # Three beams, three prisms, and the one place far below where they meet.
    for kind, start, at in (("amber", (74, -20), (214, 57)), ("green", (380, -20), (322, 72)), ("blue", (592, -20), (430, 53))):
        ray(img, start, at, 7, kind)
        ray(img, at, (321, 134), 6, kind, YY < 124)
    for kind, x, foot in (("amber", 214, 73), ("green", 322, 89), ("blue", 430, 70)):
        solid(img, ((XX + 0.5 - x) / 17.0) ** 2 + ((YY + 0.5 - foot - 2) / 5.0) ** 2 < 1, [DEEP[0], ramps[1][1], ramps[2][2], ramps[2][4]], 2)
        prism_stand(img, x, foot, 31, kind)
    fishes(img, rng, 270, 34, 12, 1, (DEEP[6], DEEP[5]))
    fishes(img, rng, 380, 100, 10, -1, (DEEP[5], DEEP[4]))
    fishes(img, rng, 110, 78, 14, 1, (DEEP[5], DEEP[4]))
    # The ledge: worn stone with sand in its hollows. A chain of the old world runs along its edge.
    edge = 119 + np.round(2 * steady.sin(XX / 25.0 + 1) + 1.2 * steady.sin(XX / 8.0))
    floor = YY >= edge
    slab_tones = [mix(STONE[1], STONE[2], 0.3), STONE[2], mix(STONE[2], STONE[3], 0.55), STONE[3], STONE[4]]
    slabs(img, rng, floor, slab_tones)
    _, u, v = depth(108)
    drift = noise(rng, u * 0.9 + 3, v * 2.0 + 8) + 0.35 * noise(rng, u * 2.6, v * 5.0) + np.abs(DX) * 0.3
    pixel.paint(img, floor & (drift > 0.34) & (YY > edge + 3), mix(SAND[1], SAND[2], 0.35))
    pixel.paint(img, floor & (drift > 0.44) & (YY > edge + 4), mix(SAND[1], SAND[2], 0.8))
    pixel.paint(img, floor & (drift > 0.62) & (YY > edge + 5), SAND[2])
    pixel.paint(img, floor & (YY < edge + 3), STONE[4])
    pixel.paint(img, floor & (YY < edge + 1), STONE[5])
    pixel.paint(img, floor & (YY == edge + 3), slab_tones[0])
    mesh = water_net(rng, u * 1.4 + 50, v * 3.4 + 20)
    wash(img, floor & (mesh < 0.06), SAND[4], 0.26)
    for kind, x in (("amber", 236), ("green", 322), ("blue", 408)):  # the colors touch the stone
        glow(img, [(x, 126, 60, 0.8)], LIGHTS[kind][1], 0.36, floor, 0.26)
    for x in (168, 476, 80, 562):  # posts with rings, for whoever climbs
        solid(img, (np.abs(XX + 0.5 - x) < 4) & (YY >= 104) & (YY < 123), STONE)
        pixel.rect(img, x - 5, 104, 10, 3, BRASS[1])
        pixel.rect(img, x - 5, 104, 10, 1, BRASS[3])
    reef(img, rng, [("fan", 148, 126, 24, "violet"), ("brain", 186, 125, 8, "rose"), ("antler", 494, 126, 22, "rose"), ("brain", 458, 125, 8, "teal"), ("tubes", 118, 127, 22, "gold"),
                    ("antler", 40, 129, 28, "rose"), ("brain", 12, 131, 16, "teal"), ("tubes", 528, 127, 24, "teal"), ("fan", 600, 130, 32, "gold"), ("brain", 630, 132, 15, "violet")])
    reef(img, rng, [("antler", 26, 240, 32, "gold"), ("brain", 70, 240, 16, "violet"), ("fan", 612, 241, 36, "violet"), ("tubes", 566, 241, 28, "rose")])
    starfish(img, 520, 208, CORALS["gold"])
    starfish(img, 126, 212, CORALS["rose"])
    bubbles(img, rng, 104, 206, 20, 26, 6)
    bubbles(img, rng, 540, 200, 26, 24, 6)
    return img


SCENES = {"prism_shelf": prism_shelf, "prism_wall": prism_wall}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = few_colors(SCENES[name]())
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
