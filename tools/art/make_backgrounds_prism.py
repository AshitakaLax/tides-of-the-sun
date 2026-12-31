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
import vault_glass as glass
import vault_well
from make_backgrounds import XX, YY, noise
from make_backgrounds_cay import depth, patches, rock_face
from make_backgrounds_crownhaven import antler, brain, fan, starfish, table, tubes
from make_backgrounds_vault import tall_arch, water_net
from mistwood_scenery import PAPER, rope, solid, wash
from scenery import H, W, bands
from shoals_scenery import AIR, ALL, CHECK, PEARL, RAMP, few_colors, glow, mix, steps
from undertow_well import smooth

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


# The Drowned Hall ------------------------------------------------------------------------------------

def deep_view(rng: np.random.Generator) -> np.ndarray:
    """What stands behind the windows: the blue of the deep, light that falls into it, and gardens far away."""
    img = pixel.new(W, H)
    bands(img, [mix(DEEP[4], DEEP[5], 0.6), mix(DEEP[4], DEEP[5], 0.2), DEEP[4], mix(DEEP[3], DEEP[4], 0.5), DEEP[3], mix(DEEP[2], DEEP[3], 0.5), DEEP[2]], [0, 12, 26, 42, 58, 76, 96], 0, 130)
    for base, tall, tone, seed in ((92, 20, mix(DEEP[3], DEEP[4], 0.3), 3), (104, 16, mix(DEEP[2], DEEP[3], 0.4), 8)):
        hill = base - tall * (0.5 + 0.5 * steady.sin(XX / 37.0 + seed)) - 3 * steady.sin(XX / 9.0 + seed * 2)
        pixel.paint(img, (YY >= hill) & (YY < 130), tone)
        pixel.paint(img, (YY >= hill) & (YY < hill + 1), mix(tone, DEEP[5], 0.4))
        spots = [18 + k * 47 + seed * 3 for k in range(13)]
        reef(img, rng, [(("antler", "fan", "brain", "tubes")[k % 4], x, int(hill[0, x]) + 2, 9 + (k * 7) % 8, ("violet", "rose", "teal", "gold", "pink")[k % 5]) for k, x in enumerate(spots)], 0.62 - seed * 0.03, DEEP[3])
    rays_from_above(img, [(20, 26), (120, 34), (216, 20), (300, 46), (410, 26), (500, 40), (620, 24), (690, 30)], 112, 0.34)
    return img


def wall_window(img: np.ndarray, view: np.ndarray, cx: float, half: float, top: float, low: float, tones: list[str]) -> None:
    """A tall window with a round head: a stone frame, thin ribs like the lines of a shell, and the deep behind it."""
    for more, tone in ((8, tones[0]), (7, tones[3]), (4, tones[2]), (1, tones[0])):
        pixel.paint(img, tall_arch(cx, half + more, top - more, low + min(more, 3)), tone)
    pixel.paint(img, tall_arch(cx, half + 7, top - 7, low) & ~tall_arch(cx, half + 6, top - 6, low) & (XX < cx + half * 0.4), tones[4])
    pane = tall_arch(cx, half, top, low)
    img[pane] = view[pane]
    a = np.degrees(steady.arctan2(top + half - YY - 0.5, XX + 0.5 - cx))
    d = steady.hypot(XX + 0.5 - cx, YY + 0.5 - top - half)
    head = YY < top + half
    lead = head & (d > 8) & (np.abs(((a + 18) % 36) - 18) * d < 52) | head & (np.abs(d - 8) < 1)
    lead |= ~head & (np.abs(np.abs(XX + 0.5 - cx) - half * 0.36) < 1) | (np.abs(YY - top - half) < 1)
    pixel.paint(img, pane & lead, tones[0])
    pixel.paint(img, pane & pixel.shift(lead, 1, 1) & ~lead, mix(DEEP[4], DEEP[6], 0.35))
    slant = XX - cx + (YY - 40) * 0.7
    wash(img, pane & ~lead & ((slant > -14) & (slant < -7) | (slant > -4) & (slant < -2)) & (YY > top + half), DEEP[6], 0.24)


def pearl_lamp(img: np.ndarray, x: int, y: int) -> None:
    """A lamp of the Tidewrights: a pearl in an open shell. It has never gone out."""
    pixel.paint(img, pixel.disc(W, H, x + 0.5, y, 5), DEEP[0])
    pixel.grid(img, x - 6, y + 1, "k...........k\nkbk.......kbk\nkhbkkkkkkkbdk\n.khhbbbbbddk.\n..kkhbbbdkk..\n....kkkkk....", {"k": DEEP[0], "b": BRASS[1], "h": BRASS[2], "d": BRASS[0]})
    pixel.paint(img, pixel.disc(W, H, x + 0.5, y, 4), PEARL[1])
    pixel.paint(img, pixel.disc(W, H, x, y - 0.5, 3), "#ffeab4")
    pixel.paint(img, pixel.disc(W, H, x - 0.5, y - 1, 1.6), "#ffffff")


SIGNS = ("..bbb..\n.b...b.\nb..bb.b\nb.b..b.\n.b.....\n..bbbb.", "b.....b\n.b.b.b.\n..bbb..\nbbbbbbb\n..bbb..\n.b.b.b.\nb.....b", ".b..b..\nb.bb.b.\n.......\n.b..b..\nb.bb.b.", "...b...\n..b.b..\n.b...b.\nb..b..b\n.b...b.\n..b.b..\n...b...")


def stone_seat(img: np.ndarray, x: int, foot: int, sign: int, tones: list[str]) -> None:
    """One of the seats of the Tidewrights, high and plain, with a sign on its back."""
    back = tall_arch(x + 0.5, 11, foot - 41, foot)
    pixel.paint(img, pixel.grow(back), tones[0])
    pixel.paint(img, back, tones[2])
    pixel.paint(img, back & ~tall_arch(x + 0.5, 8.5, foot - 38.5, foot), tones[3])
    pixel.paint(img, back & ~pixel.shift(back, 1, 1), tones[4])
    pixel.paint(img, back & (XX > x + 8), tones[1])
    pixel.grid(img, x - 3, foot - 33, SIGNS[sign % 4], {"b": mix(BRASS[1], tones[2], 0.45)})
    pixel.rect(img, x - 12, foot - 15, 26, 16, tones[0])
    pixel.rect(img, x - 11, foot - 15, 24, 4, tones[4])
    pixel.rect(img, x - 11, foot - 12, 24, 3, tones[3])
    pixel.rect(img, x - 11, foot - 9, 24, 9, tones[2])
    pixel.rect(img, x - 11, foot - 9, 24, 1, tones[1])
    pixel.rect(img, x + 9, foot - 9, 4, 9, tones[1])
    for side in (-13, 11):  # arms, worn round by many hands
        pixel.rect(img, x + side, foot - 21, 5, 22, tones[0])
        pixel.rect(img, x + side + 1, foot - 20, 3, 20, tones[2])
        pixel.rect(img, x + side + 1, foot - 20, 3, 2, tones[4])
        pixel.rect(img, x + side + 3, foot - 18, 1, 18, tones[1])


def mosaic(img: np.ndarray, area: np.ndarray, cx: float, cy: float, rx: float, ry: float, base: list[str], part: float) -> None:
    """A ring of small stones in the floor: waves that run around a star with eight points."""
    dx, dy = (XX + 0.5 - cx) / rx, (YY + 0.5 - cy) / ry
    d, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
    blue, gold, pale = mix(DEEP[4], base[2], part), mix(BRASS[2], base[2], part + 0.08), mix(PEARL[2], base[2], part)
    pixel.paint(img, area & (d < 1) & (d > 0.72), blue)
    wave = 0.86 + 0.055 * steady.sin(a * 0.3490658)  # twenty waves
    pixel.paint(img, area & (np.abs(d - wave) < 0.022), pale)
    pixel.paint(img, area & ((np.abs(d - 0.99) < 0.02) | (np.abs(d - 0.72) < 0.018)), gold)
    eight = np.abs(((a + 22.5) % 45) - 22.5)
    long = np.where(np.round(a / 45.0) % 2 == 0, 0.64, 0.44)
    star = area & (d < long) & (eight * d < 7.0 * (1 - d / long) + 0.3)
    pixel.paint(img, star, blue)
    pixel.paint(img, star & (((a + 22.5) % 45) > 22.5), gold)
    pixel.paint(img, area & (d < 0.1), gold)
    pixel.paint(img, area & (d < 0.06), pale)


def drum(img: np.ndarray, x: int, y: int, r: float, tones: list[str]) -> None:
    """A piece of a fallen pillar."""
    u = (XX + 0.5 - x) / r
    low, top = (u * u + ((YY + 0.5 - y) / (r * 0.34)) ** 2 < 1), (u * u + ((YY + 0.5 - y + 17) / (r * 0.34)) ** 2 < 1)
    body = low | (u * u < 1) & (YY >= y - 17) & (YY < y)
    pixel.paint(img, pixel.grow(body | top), DEEP[0])
    pixel.paint(img, body, tones[2])
    pixel.paint(img, body & (XX % 6 < 2), tones[1])
    pixel.paint(img, body & (u < -0.4) & (XX % 6 >= 2), tones[3])
    pixel.paint(img, pixel.shift(top, 0, 1), tones[0])
    pixel.paint(img, top, tones[3])
    pixel.paint(img, top & ~pixel.shift(top, 0, 1), tones[4])


def prism_hall() -> np.ndarray:
    """A hall of the old Tidewrights, far down and dry. A long row of stone seats, and windows into the deep."""
    rng = np.random.default_rng(557)
    img = pixel.new(W, H)
    foot = 120
    wall = [mix(STONE[0], STONE[1], 0.4), mix(STONE[1], STONE[2], 0.25), mix(STONE[1], STONE[2], 0.7), mix(STONE[2], STONE[3], 0.6), mix(STONE[3], STONE[4], 0.5)]
    pixel.rect(img, 0, 0, W, foot, wall[1])
    course = YY // 11
    joint = (YY % 11 == 0) | ((XX + (course % 2) * 13) % 26 == 0)
    blocks = noise(rng, course * 3.7 + 1, ((XX + (course % 2) * 13) // 26) * 2.3)
    pixel.paint(img, (YY < foot) & (blocks > 0.2), mix(wall[1], wall[2], 0.45))
    pixel.paint(img, (YY < foot) & (blocks < -0.35), mix(wall[0], wall[1], 0.5))
    pixel.paint(img, (YY < foot) & joint, wall[0])
    view = deep_view(rng)
    for picture, x, y in ((glass.turtle("left", 0), 396, 40), (glass.shoal("right", 0), 290, 38), (glass.shoal("left", 1), 116, 46), (glass.shoal("right", 1), 580, 34)):
        pixel.over(view, glass.sunk(picture, 0.45), x, y)
    for k in range(-3, 4):
        wall_window(img, view, 320 + k * 97, 33 if k else 36, 14 if k else 9, 84, wall)
    # A frieze of waves under the roof, and pillars like stems of coral, each with a pearl that shines.
    for y, tone in ((0, wall[0]), (1, wall[2]), (4, wall[3]), (5, wall[0])):
        pixel.rect(img, 0, y, W, 6 - y, tone)
    pixel.paint(img, (np.abs(YY - 2.5 - 1.2 * steady.sin(XX / 3.0)) < 0.8) & (YY < 5), mix(BRASS[2], wall[2], 0.35))
    lamps = []
    for k in range(-4, 4):
        x = 320 + k * 97 + 48
        for half, tone in ((8, wall[0]), (7, wall[1])):
            pixel.rect(img, x - half, 6, half * 2 + 1, foot - 6, tone)
        for dx, wide, tone in ((-6, 3, wall[4]), (-3, 5, wall[3]), (2, 3, wall[2])):
            pixel.rect(img, x + dx, 6, wide, foot - 6, tone)
        pixel.rect(img, x - 2, 14, 1, foot - 14, wall[2])
        for y, tall, more in ((6, 5, 4), (11, 3, 2), (foot - 9, 9, 4), (foot - 12, 3, 2)):
            pixel.rect(img, x - 8 - more, y, 17 + 2 * more, tall, wall[0])
            pixel.rect(img, x - 7 - more, y, 15 + 2 * more, tall - 1, wall[3])
            pixel.rect(img, x - 7 - more, y, 15 + 2 * more, 1, wall[4])
        lamps.append((x, 54))
    glow(img, [(x + 0.5, y, 46, 1.0) for x, y in lamps], "#ffc88a", 0.5, YY < foot)
    for x, y in lamps:
        pearl_lamp(img, x, y)
    # The floor: pale stone, still a little wet, with the light of the windows on it.
    floor = YY >= foot
    pale = [mix(STONE[1], STONE[2], 0.4), mix(STONE[2], STONE[3], 0.4), STONE[3], mix(STONE[3], STONE[4], 0.5), STONE[4]]
    slabs(img, rng, floor, pale, 0.0, 0.34)
    mosaic(img, floor, 320, 186, 214, 43, pale, 0.56)
    _, u, v = depth(108)
    for k in range(-3, 4):  # the windows, drawn long on the stone
        off, half = np.abs(XX + 0.5 - 320 - k * 97 * (1 + (YY - foot) / 150.0)), 22 + (YY - foot) * 0.2
        for y0, y1, part in ((foot + 7, 146, 0.26), (146, 168, 0.17), (168, 186, 0.09)):
            wash(img, floor & (off < half) & (np.abs(off - half * 0.36) > 1.2) & (YY >= y0) & (YY < y1), DEEP[6], part)
    mesh = water_net(rng, u * 1.5 + 11, v * 3.8 + 17)
    wash(img, floor & (mesh < 0.06), DEEP[6], 0.24)
    pixel.rect(img, 0, foot, W, 4, wall[2])
    pixel.rect(img, 0, foot, W, 1, wall[4])
    pixel.rect(img, 0, foot + 3, W, 1, pale[0])
    wash(img, (YY >= foot + 4) & (YY < foot + 8) & CHECK, pale[0], 0.5)
    for k in range(-10, 11):
        stone_seat(img, 320 + k * 32, foot + 2, k + 40, [DEEP[0], wall[1], wall[2], wall[3], mix(STONE[3], STONE[4], 0.75)])
    glow(img, [(x, foot + 20 + 0.03 * abs(x - 320), 62, 0.75) for x, _ in lamps], "#ffc88a", 0.34, floor, 0.3)
    glow(img, [(x, 96, 34, 0.7) for x, _ in lamps], "#ffc88a", 0.24, (YY > 80) & (YY < foot))
    for x, y, rx, ry in ((86, 176, 58, 11), (562, 182, 62, 12), (196, 226, 50, 8)):  # what the sea left behind
        pool = ((XX + 0.5 - x) / rx + 0.05 * steady.sin(YY / 2.0)) ** 2 + ((YY + 0.5 - y) / ry) ** 2 < 1
        pixel.paint(img, pixel.grow(pool), pale[4])
        pixel.paint(img, pool, mix(DEEP[4], DEEP[5], 0.3))
        pixel.paint(img, pool & ~pixel.shift(pool, 0, 2), DEEP[3])
        pixel.paint(img, pool & (noise(rng, XX / 11.0 + x, YY / 1.4) > 0.35), DEEP[5])
        pixel.paint(img, pool & (noise(rng, XX / 9.0 + y, YY / 1.3) > 0.58), DEEP[6])
    # A fallen pillar in the corners, and what has begun to grow there.
    drum(img, 36, 222, 20, wall)
    drum(img, 606, 224, 22, wall)
    reef(img, rng, [("tubes", 66, 236, 16, "violet"), ("brain", 14, 238, 14, "teal"), ("antler", 580, 237, 18, "rose"), ("brain", 634, 238, 12, "gold")])
    return img


# The Tide-Well ---------------------------------------------------------------------------------------

WELL_X, WELL_Y = 408, 124  # the middle of the basin
ASLEEP = ["#4a4372", "#7c78a6", "#a9a8c8", "#d0d0e0", "#f1eff4"]  # the Pearl Core before it wakes


def shell_cradle(img: np.ndarray, x: float, y: float, r: float) -> None:
    """The great shell that holds the core, open like a hand. `y` is where its ribs meet."""
    dx, dy = XX + 0.5 - x, y - YY - 0.5
    d, a = steady.hypot(dx, dy), np.degrees(steady.arctan2(dy, dx))
    beat = np.abs(((a + 9) % 18) - 9)
    body = (d < r * (0.95 + 0.05 * steady.cos((a - 90) * 0.3490658))) & (a > 14) & (a < 166)
    pixel.paint(img, pixel.grow(body), DEEP[0])
    pixel.paint(img, body, mix(PEARL[0], VIOLET[1], 0.35))
    pixel.paint(img, body & (a > 78), mix(PEARL[1], VIOLET[2], 0.4))
    pixel.paint(img, body & (a > 78) & (d > r * 0.72), PEARL[1])
    pixel.paint(img, body & (beat * d < 34), mix(PEARL[2], VIOLET[3], 0.4))
    pixel.paint(img, body & (beat > 7.6), mix(VIOLET[0], VIOLET[1], 0.6))
    pixel.paint(img, body & (d > r * 0.9) & (beat < 7), PEARL[2])
    for part in (0.5, 0.72):
        pixel.paint(img, body & (np.abs(d - r * part) < 0.8) & (beat < 7), mix(PEARL[0], VIOLET[2], 0.5))


def prism_well() -> np.ndarray:
    """A round room of glass over the depth. On the right the Pearl Core sleeps over its well; on the left there is
    only dark blue water behind thin ribs, because something large swims there."""
    rng = np.random.default_rng(563)
    img = pixel.new(W, H)
    curve = DX * DX
    foot = 114 + 15 * curve
    wall = YY + 0.5 < foot
    bands(img, [mix(DEEP[3], DEEP[4], 0.5), DEEP[3], mix(DEEP[2], DEEP[3], 0.55), DEEP[2], mix(DEEP[1], DEEP[2], 0.55), DEEP[1]], [0, 9, 22, 40, 62, 88], 0, 132)
    # Gardens of coral stand around the room, but not where the guardian swims.
    for base, tall, tone, seed in ((104, 34, mix(DEEP[2], DEEP[3], 0.4), 2), (116, 26, mix(DEEP[1], DEEP[2], 0.6), 5)):
        beside = np.clip((np.abs(XX - 238) - 88) / 70.0, 0, 1)
        hill = base + 16 - tall * beside * (0.65 + 0.35 * steady.sin(XX / 29.0 + seed)) - 2 * steady.sin(XX / 7.0 + seed)
        pixel.paint(img, wall & (YY >= hill), tone)
        pixel.paint(img, wall & (YY >= hill) & (YY < hill + 1), mix(tone, DEEP[4], 0.6))
        spots = (14, 44, 72, 104, 350, 372, 446, 474, 508, 536, 566, 594, 626)
        reef(img, rng, [(("fan", "antler", "tubes", "brain")[k % 4], x, int(hill[0, x]) + 2, 11 + (k * 5) % 8, ("violet", "rose", "teal", "gold")[k % 4]) for k, x in enumerate(spots)], 0.52 if seed == 2 else 0.34, DEEP[2])
    rays_from_above(img, [(12, 20), (90, 26), (430, 30), (520, 22), (600, 40), (690, 24)], 108, 0.3)
    wash(img, wall & (((XX - 240) / 128.0) ** 2 + ((YY - 74) / 74.0) ** 2 < 1) & CHECK, DEEP[1], 0.3)
    wash(img, wall & (((XX - 240) / 104.0) ** 2 + ((YY - 78) / 58.0) ** 2 < 1), DEEP[1], 0.32)
    pixel.over(img, glass.sunk(glass.shoal("left", 0), 0.5), 536, 36)
    pixel.over(img, glass.sunk(glass.turtle("left", 0), 0.5), 462, 30)
    fishes(img, rng, 88, 34, 12, 1, (DEEP[5], DEEP[4]))
    for _ in range(46):  # small lights of the deep
        x, y = int(rng.integers(0, W)), int(rng.integers(12, 104))
        pixel.put(img, x, y, mix(DEEP[5], DEEP[6], 0.4) if rng.random() < 0.3 else DEEP[4])
    # Ribs as thin as the lines of a shell. They meet above the core, higher than we can see.
    iron = [DEEP[0], mix(STONE[1], VIOLET[0], 0.4), mix(STONE[3], VIOLET[1], 0.35), mix(STONE[4], VIOLET[2], 0.4), STONE[5]]
    for x0, lean, wide in ((-14, 34, 4), (62, 26, 3.4), (142, 15, 3), (336, -2, 3), (478, -13, 3), (556, -24, 3.4), (632, -34, 4)):
        t = np.clip((120 - YY) / 120.0, 0, 1)
        off = XX + 0.5 - (x0 + lean * t * t)
        for half, tone in ((wide + 1, iron[0]), (wide, iron[1]), (wide - 1, iron[2])):
            pixel.paint(img, wall & (np.abs(off) < half), tone)
        pixel.paint(img, wall & (off > -wide + 0.6) & (off < -wide + 2.2), iron[3])
    ring = np.round(YY + 26 * curve)
    for low, tone in ((12, iron[0]), (13, iron[3]), (14, iron[2]), (15, iron[1]), (16, iron[0])):
        pixel.paint(img, wall & (ring == low), tone)
    for x0 in (62, 142, 336, 478, 556):
        x = x0 + (13 if x0 < 320 else -12 if x0 > 400 else -2)
        y = 14 - 26 * ((x - 320) / 320.0) ** 2
        pixel.paint(img, pixel.disc(W, H, x, y, 5), iron[0])
        pixel.paint(img, pixel.disc(W, H, x, y, 4), BRASS[1])
        pixel.paint(img, pixel.disc(W, H, x - 1, y - 1, 2), BRASS[3])
    slant = XX + YY * 0.8
    for at, wide in ((116, 5), (126, 2), (330, 3), (470, 4), (520, 8), (534, 3), (618, 6)):  # on the glass
        wash(img, wall & (slant > at) & (slant < at + wide) & (YY > 26) & (YY < 92), DEEP[6], 0.16)
    skirt = foot - YY
    for low, high, tone in ((0, 2, iron[0]), (2, 8, iron[2]), (8, 10, iron[3]), (10, 11, iron[0])):
        pixel.paint(img, wall & (skirt >= low) & (skirt < high), tone)
    pixel.paint(img, wall & (skirt >= 3) & (skirt < 7) & (XX % 18 < 13), iron[1])
    pixel.paint(img, wall & (np.abs(skirt - 5 - 1.2 * steady.sin(XX / 2.86)) < 0.7) & (XX % 18 > 0) & (XX % 18 < 12), mix(BRASS[2], iron[1], 0.4))
    # The floor: large slabs of pale stone, and before the well a ring of mosaic.
    floor = YY + 0.5 >= foot
    pale = [mix(DEEP[1], VIOLET[0], 0.4), mix(STONE[1], VIOLET[0], 0.35), mix(STONE[2], VIOLET[0], 0.32), mix(STONE[3], VIOLET[1], 0.35), mix(STONE[4], VIOLET[2], 0.45)]
    slabs(img, rng, floor, pale, 15, 0.36)
    pixel.paint(img, floor & (YY + 0.5 < foot + 2), iron[0])
    wash(img, floor & (YY + 0.5 >= foot + 2) & (YY + 0.5 < foot + 6) & CHECK, iron[0], 0.45)
    mosaic(img, floor, 306, 196, 176, 38, pale, 0.6)
    ex, ey = XX + 0.5 - WELL_X, YY + 0.5 - WELL_Y

    def bowl(rx: float, ry: float, down: float = 0) -> np.ndarray:
        return (ex / rx) ** 2 + ((ey - down) / ry) ** 2 < 1

    glow(img, [(WELL_X, 142, 250, 0.95)], VIOLET[2], 0.34, floor & ~bowl(116, 21, 3), 0.26)
    for rx, ry, down, tone in ((116, 21, 4, iron[0]), (115, 20, 3, pale[1]), (115, 20, 0, mix(PEARL[0], VIOLET[1], 0.3)), (113, 19, 0, PEARL[2]), (109, 17.6, 0, PEARL[1]), (104, 16.2, 0, VIOLET[0])):
        pixel.paint(img, bowl(rx, ry, down), tone)
    water = bowl(102, 15.4)
    for rx, ry, tone in ((102, 15.4, VIOLET[1]), (84, 12, mix(VIOLET[1], VIOLET[2], 0.55)), (62, 9, VIOLET[2]), (40, 6.4, VIOLET[3])):
        pixel.paint(img, bowl(rx, ry), tone)
    pixel.paint(img, water & ~pixel.shift(water, 0, 2), VIOLET[0])
    swell = water & (np.abs(((ex / 102) ** 2 + (ey / 15.4) ** 2) * 6 % 1 - 0.5) < 0.09) & (noise(rng, XX / 7.0, YY / 1.5) > -0.1)
    pixel.paint(img, swell, VIOLET[4])
    for spread, part in ((1.0, 0.12), (0.66, 0.15), (0.34, 0.14)):  # its light rises to the roof
        shaft = (np.abs(ex) < (100 - (WELL_Y - YY) * 0.3) * spread) & (YY < WELL_Y)
        rim = shaft & ~(pixel.shift(shaft, 4, 0) & pixel.shift(shaft, -4, 0))
        wash(img, shaft & ~rim & ~water, VIOLET[2], part)
        wash(img, rim & ~water & CHECK, VIOLET[2], part)
    # The core in its shell, asleep, and the last siphon. Its hose lies on the floor.
    left, top = WELL_X - 56, WELL_Y - 102
    hose = [(WELL_X + 41, WELL_Y - 4), (WELL_X + 58, WELL_Y + 8), (WELL_X + 96, WELL_Y + 13), (WELL_X + 150, WELL_Y + 12), (W + 10, WELL_Y + 20)]
    line, _ = smooth(hose, [1.0] * 5)
    tube = PAPER.limb_mask(line, [7.0] * len(line))
    slate = RAMP["slate"]
    wash(img, pixel.shift(tube, 1, 3) & ~tube & ~water & CHECK, pale[0], 0.8)
    solid(img, tube, [slate[0], slate[0], slate[1], slate[2]], 2)
    pixel.paint(img, tube & ((XX + YY // 3) % 5 == 0), slate[0])
    shell_cradle(img, WELL_X, WELL_Y - 10, 52)
    pier = bowl(24, 6, -8) | (np.abs(ex) < 24) & (YY >= WELL_Y - 8) & (YY < WELL_Y) | bowl(24, 6)
    solid(img, pier, [iron[0], pale[2], pale[3], mix(PEARL[1], VIOLET[2], 0.3), PEARL[2]], 3)
    pixel.paint(img, bowl(23, 5, -8), PEARL[1])
    pixel.paint(img, bowl(16, 3.4, -8), mix(VIOLET[0], VIOLET[1], 0.5))
    pixel.over(img, pixel.stack([vault_well.tideglass(ASLEEP)], {pixel.rgb(c): ASLEEP[0] for c in ASLEEP}), left, top)
    pixel.over(img, vault_well.siphon("running", 0), left, top)
    for x, y in ((40, 178), (604, 176)):  # shells full of water from the well
        glow(img, [(x, y - 14, 46, 0.8)], VIOLET[2], 0.34)
        solid(img, (np.abs(XX + 0.5 - x) < 4) & (YY >= y - 10) & (YY < y) | (np.abs(XX + 0.5 - x) < 8) & (YY >= y) & (YY < y + 4), iron, 2)
        dish = ((XX + 0.5 - x) / 17.0) ** 2 + ((YY + 0.5 - y + 14) / 8.0) ** 2 < 1
        solid(img, dish & (YY > y - 15), [iron[0], mix(PEARL[0], VIOLET[1], 0.4), mix(PEARL[0], VIOLET[2], 0.4), PEARL[1]], 2)
        pixel.paint(img, ((XX + 0.5 - x) / 17.0) ** 2 + ((YY + 0.5 - y + 14) / 3.6) ** 2 < 1, PEARL[2])
        pixel.paint(img, ((XX + 0.5 - x) / 15.0) ** 2 + ((YY + 0.5 - y + 14) / 2.6) ** 2 < 1, VIOLET[3])
    return img


SCENES = {"prism_shelf": prism_shelf, "prism_wall": prism_wall, "prism_hall": prism_hall, "prism_well": prism_well}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = few_colors(SCENES[name]())
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
