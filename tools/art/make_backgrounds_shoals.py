"""Draws the battle backgrounds of the Starlight Shoals above the water, 640x240, all of them at night: the Star
Flats, Tower Row, the Glass Grotto, the Long Dock under red lamps and Relay Top.

As in `make_backgrounds.py` the ground starts at y = 120 and is calm where the fighters stand, and the middle 320
pixels hold what names the place. Prism Deep is in `make_backgrounds_prism.py`.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel
import steady
from make_backgrounds import XX, YY, noise
from make_backgrounds_cay import basin, dashes, depth, patches, rock_face, spike
from make_backgrounds_crownhaven import antler, brain, starfish, table, tubes
from mistwood_scenery import PAPER, hang, rope, solid, wash
from scenery import H, W, bands
from shoals_scenery import (AIR, BAR, CHECK, CORAL, GLOW, HAZE, MAST, MIRROR, NIGHT, PAPERS, RAMP, STAR, TIMBER, boards, cloud_bank, far_driftlight, few_colors, field, garland,
                            glow, graded, lantern, mast, milky_way, mirror, mix, prism_lamp, pulley, raft, ring_of_light, ripples, rope_rail, round_lantern, sail_roof, shine,
                            stars, steps)


def dark(ramp: list[str], part: float = 0.42, night: str = "#15205a") -> list[str]:
    """A ramp of the day as it looks at night."""
    return [mix(c, night, part) for c in (ramp if len(ramp) > 4 else ramp + [mix(ramp[-1], "#ffffff", 0.5)])]


ROSE, LILAC, HONEY, SEA = dark(CORAL), dark(RAMP["star_violet"], 0.3), dark(RAMP["coral_gold"], 0.45), dark(RAMP["star_lagoon"], 0.4)


def lamp_post(img: np.ndarray, x: int, foot: int, tall: int, wood: list[str] = TIMBER) -> tuple[int, int]:
    """A stake of driftwood with an arm for a lantern. Returns where the lantern hangs."""
    pixel.rect(img, x - 1, foot - tall, 4, tall, wood[0])
    pixel.rect(img, x, foot - tall + 1, 2, tall - 1, wood[2])
    pixel.rect(img, x, foot - tall + 1, 1, tall - 1, wood[4])
    pixel.rect(img, x - 1, foot - tall - 1, 10, 3, wood[0])
    pixel.rect(img, x, foot - tall, 8, 1, wood[4])
    pixel.rect(img, x + 6, foot - tall + 2, 1, 2, wood[0])
    return x + 6, foot - tall + 3


def light_lamp(img: np.ndarray, x: int, y: int, kind: str = "gold", reach: float = 26, part: float = 0.42, size: int = 6) -> None:
    """The air around a lantern, and then the lantern, so that it stays the brightest thing."""
    glow(img, [(x + 0.5, y + 4, reach, 0.9)], AIR[kind], part)
    round_lantern(img, x, y, size, kind)


# The Star Flats --------------------------------------------------------------------------------------

LINE = 90  # the horizon


def night_sky(img: np.ndarray, rng: np.random.Generator, line: int, way: tuple[tuple[float, float], tuple[float, float]], count: int = 900, wide: float = 30, part: float = 0.34, fine: bool = False) -> None:
    """Indigo above, violet at the horizon, stars, and the band of light across it. `fine`: more steps, for a high sky."""
    tones = [NIGHT[0], NIGHT[1], NIGHT[2], NIGHT[3], NIGHT[4], HAZE[0], HAZE[1], HAZE[2]]
    at = [round(line * s) for s in (0, 0.17, 0.36, 0.54, 0.7, 0.82, 0.91, 0.97)]
    if fine:
        tones = [c for a, b in zip(tones, tones[1:]) for c in (a, mix(a, b, 0.5))] + tones[-1:]
        at = [c for a, b in zip(at, at[1:]) for c in (a, (a + b) // 2)] + at[-1:]
    bands(img, tones, at, 0, line)
    sky = YY < line
    dense = milky_way(img, rng, sky & (YY < line - 6), way[0], way[1], wide, part)
    stars(img, rng, YY < (line * 0.86 if fine else line - 5), count, None, 0.035)
    stars(img, rng, YY < line - 9, count * 3, np.where(dense > 0.3, dense, 0) - 0.3, 0.01)


def far_storm(img: np.ndarray, x: int, line: int) -> None:
    """Heat lightning far in the south, behind a low bank of cloud. One does not hear it."""
    warm = RAMP["south_light"]
    steps(img, YY < line, field([(x, line, 70, 1.0)], 0.36), warm[3], [(0.08, 0.14), (0.24, 0.3), (0.5, 0.52)])
    top = line - 2 - np.round(np.clip(1 - np.abs(XX + 0.5 - x) / 58.0, 0, 1) * 4 + 1.0 * steady.sin(XX / 7.0) * (np.abs(XX - x) < 46))
    bank = (YY >= top) & (YY < line) & (np.abs(XX + 0.5 - x) < 60)
    pixel.paint(img, bank, mix(warm[0], HAZE[0], 0.35))
    pixel.paint(img, bank & (YY == top) & (np.abs(XX - x) < 26) & (XX % 7 < 5), warm[2])


def shoals_flats() -> np.ndarray:
    """Water as deep as a hand from here to the horizon, and in it all the stars. Far away the lanterns of Driftlight."""
    rng = np.random.default_rng(501)
    img = pixel.new(W, H)
    night_sky(img, rng, LINE, ((-20, 74), (520, -34)))
    far_storm(img, 448, LINE)
    village, lamps = far_driftlight(rng, 318, LINE, 66)
    glow(img, lamps, AIR["gold"], 0.36, YY < LINE)
    pixel.over(img, village)
    for x, y, size, kind in ((290, 58, 3, "gold"), (338, 50, 3, "pink"), (352, 64, 2, "gold"), (274, 66, 2, "blue"), (311, 44, 2, "gold"), (364, 40, 2, "violet")):
        lantern(img, x, y, size, kind)
    mirror(img, LINE, H, [(LINE, MIRROR[3], 0.16), (98, MIRROR[3], 0.3), (110, MIRROR[2], 0.42)], 0.8)
    pixel.paint(img, (YY == LINE) & (XX % 6 < 4) & (np.abs(XX - 318) > 68) & (np.abs(XX - 448) > 60), HAZE[3])
    for x, _, reach, _ in lamps[::2]:
        shine(img, rng, x, LINE + 1, int(12 + reach * 0.5), 3, share=0.45)
    # The bar in the middle, where one stands: pale sand under a finger of water.
    _, u, v = depth(112)
    hills = 0.6 * noise(rng, u + 20, v * 1.5 + 9) + 0.4 * noise(rng, u * 2.3 + 40, v * 3.4)
    level = 1.12 - np.abs((XX - 322) / 272.0) ** 3 - ((YY - 176) / 62.0) ** 2 * 0.86 + 0.4 * hills
    ground = YY >= 108
    lagoon = RAMP["star_lagoon"]
    tones = [(mix(MIRROR[3], lagoon[1], 0.3), 0.3), (mix(BAR[1], lagoon[1], 0.45), 0.55), (mix(BAR[2], lagoon[2], 0.5), 0.6), (mix(BAR[2], lagoon[3], 0.5), 0.68), (mix(BAR[3], lagoon[3], 0.36), 0.72)]
    least = [0.06, 0.24, 0.46, 0.7, 0.92, 99]
    shown = level + np.where((XX + YY * 2) % 4 == 0, 0.05, 0)  # broken pixels at each border
    for i, (tone, part) in enumerate(tones):  # what stands above the water still shows in it
        wash(img, ground & (shown >= least[i]) & (shown < least[i + 1]), tone, part)
    wet = ground & (level < 0.06)
    ripples(img, rng, ground & (level > 0.06), 116, H, 110, BAR[4], 0.18)
    ripples(img, rng, ground & (level > 0.06), 116, H, 80, MIRROR[2], 0.18)
    ripples(img, rng, YY > LINE + 2, LINE + 3, H, 70)
    for _ in range(170):  # the stars lie on it
        x, y, pick = int(rng.integers(0, W)), int(rng.integers(114, H - 2)), rng.random()
        if level[y, x] > 0.1:
            if pick < 0.06:
                pixel.rect(img, x - 1, y, 3, 1, BAR[5])
                pixel.put(img, x, y, "#ffffff")
            else:
                pixel.rect(img, x, y, 1 + int(y > 176), 1, BAR[5] if pick < 0.4 else BAR[4])
    pixel.paint(img, wet & pixel.shift(level > 0.06, 0, 1) & ground & (XX % 9 < 6), GLOW[2])
    # Coral, stakes with lanterns, and a raft that somebody has moored here for tomorrow.
    raft(img, 78, 142, 118, 4)
    pixel.rect(img, 107, 66, 3, 48, TIMBER[0])
    pixel.rect(img, 108, 66, 1, 48, TIMBER[3])
    sail_roof(img, 84, 138, 104, (109, 70), RAMP["night_cloth_pink"], 3)
    spots = [(*lamp_post(img, 172, 126, 40), "gold"), (*lamp_post(img, 470, 128, 42), "pink"), (*lamp_post(img, 562, 122, 36), "gold"),
             (*lamp_post(img, 24, 124, 38), "blue"), (132, 104, "gold")]
    brain(img, 154, 128, 11, LILAC)
    antler(img, 190, 127, 15, ROSE, rng)
    table(img, 494, 130, 15, SEA)
    brain(img, 516, 128, 8, ROSE)
    antler(img, 452, 125, 11, HONEY, rng)
    for x, foot, r, ramp in ((20, 236, 25, LILAC), (58, 239, 13, ROSE), (622, 238, 26, SEA), (586, 240, 14, HONEY)):
        brain(img, x, foot, r, ramp)
    antler(img, 88, 240, 26, ROSE, rng)
    tubes(img, 556, 241, 26, LILAC)
    starfish(img, 134, 206, ROSE)
    starfish(img, 520, 212, HONEY)
    for x, y, r in ((174, 126, 22), (471, 128, 22), (563, 122, 20), (26, 124, 18), (110, 119, 34)):
        ring_of_light(img, x, y, r, 0.22, YY >= y - 2)
    for x, y, kind in spots:
        light_lamp(img, x, y, kind)
        shine(img, rng, x, 128, 26, 4, kind, 0.55)
    return img


# Tower Row -------------------------------------------------------------------------------------------

WOOD = [TIMBER[1], TIMBER[3], mix(TIMBER[3], TIMBER[4], 0.5), TIMBER[4], TIMBER[5]]  # planks by the light of lanterns


def sea_below(img: np.ndarray, rng: np.random.Generator, line: int, foot: int) -> None:
    """The lagoon from high above: so clear that one sees its coral, and the light of what swims there."""
    lagoon = RAMP["star_lagoon"]
    t = np.clip((YY + 0.5 - line) / (foot - line), 0.02, 1)
    sea = (YY >= line) & (YY < foot)
    bands(img, [HAZE[1], NIGHT[5], mix(NIGHT[4], MIRROR[3], 0.5), MIRROR[2], mix(MIRROR[2], MIRROR[1], 0.5)], [0, 2, 6, 14, 28], line, foot)
    u, v = (XX - 320) / (10 + 90 * t), 6.0 / (0.12 + t)
    reef = noise(rng, u * 3.6 + 20, v * 3.6 + 8) + 0.5 * noise(rng, u * 8.0 + 3, v * 8.0) + np.where((XX + YY * 2) % 4 == 0, 0.06, 0)
    for least, tone in ((0.3, mix(MIRROR[2], lagoon[1], 0.45)), (0.52, mix(MIRROR[3], lagoon[2], 0.4)), (0.78, mix(BAR[2], lagoon[3], 0.5))):
        pixel.paint(img, sea & (t > 0.07) & (reef > least), tone)
    for _ in range(130):
        x, y = int(rng.integers(0, W)), int(line + 3 + rng.random() * (foot - line - 3))
        pixel.put(img, x, y, STAR[2] if rng.random() < 0.6 else GLOW[2])


def big_tower(img: np.ndarray, x: int, foot: int, top: int, wide: float, thin: float) -> None:
    """One of the two near towers: old iron, bound with tarred rope where people have mended it."""
    mast(img, x, foot, top, wide, thin, MAST, 4.4, True)
    tar = dark(RAMP["tarred_rope"], 0.2)
    for y in range(foot - 14, max(top, 0), -31):
        half = (thin + (wide - thin) * (y - top) / (foot - top)) / 2
        for side in (-1, 1):
            for k in range(4):
                pixel.rect(img, round(x + side * half) - 3, y - k * 2, 7, 2, tar[1])
                pixel.rect(img, round(x + side * half) - 3, y - k * 2, 6, 1, tar[3])


def wire(img: np.ndarray, a: tuple[float, float], b: tuple[float, float], sag: float, near: bool = True) -> None:
    rope(img, hang(a, b, sag), (MAST[4], MAST[1]) if near else (MAST[3],))


def rope_coil(img: np.ndarray, x: int, y: int, r: float) -> None:
    ramp = dark(RAMP["tarred_rope"], 0.25)
    for k in range(4):
        ring = np.abs(steady.hypot((XX + 0.5 - x) / r, (YY + 0.5 - y + k * 3) / (r * 0.36)) - 0.82) < 0.2
        pixel.paint(img, pixel.grow(ring), ramp[0])
        pixel.paint(img, ring, ramp[2])
        pixel.paint(img, ring & ((XX * 2 + YY * 3) % 7 < 3), ramp[4])


def crate(img: np.ndarray, x: int, y: int, w: int, h: int) -> None:
    solid(img, (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + h), [TIMBER[0], TIMBER[2], TIMBER[3], TIMBER[4]], 2)
    for k in range(y + 8, y + h - 2, 9):
        pixel.rect(img, x + 2, k, w - 4, 1, TIMBER[0])
        pixel.rect(img, x + 2, k + 1, w - 4, 1, TIMBER[4])
    for px in (x + 2, x + w - 6):
        pixel.rect(img, px, y + 1, 4, h - 2, TIMBER[4])
        pixel.rect(img, px + 3, y + 1, 1, h - 2, TIMBER[2])


def shoals_towers() -> np.ndarray:
    """A platform between two towers. The wires run on to the next ones, and the sea is a long way down."""
    rng = np.random.default_rng(502)
    img = pixel.new(W, H)
    line = 70
    night_sky(img, rng, line, ((660, 60), (180, -20)), 760, 26, 0.36)
    sea_below(img, rng, line, 124)
    # The other towers of the row, the farthest first. All of them are as high as we are, and higher.
    row = [(318, 80, 38, 8, 3), (288, 86, 27, 11, 4), (360, 95, 14, 16, 6)]
    tips = []
    for (x, foot, top, wide, thin), part in zip(row, (0.5, 0.34, 0.16)):
        ramp = [mix(c, HAZE[0], part) for c in MAST]
        pixel.paint(img, ((XX + 0.5 - x) / (wide * 0.9)) ** 2 + ((YY + 0.5 - foot) / (wide * 0.2)) ** 2 < 1, mix(ramp[1], RAMP["star_lagoon"][1], 0.4))
        glow(img, [(x + 0.5, top - 2, 9 + wide * 0.6, 0.9)], AIR["blue"], 0.4)
        mast(img, x, foot, top, wide, thin, ramp, 1.0 if wide < 14 else 1.6)
        deck, thick = round(top + (foot - top) * 0.36), 1 + int(wide > 12)
        pixel.rect(img, x - wide // 2 - 1, deck, wide + 3, thick, mix(TIMBER[4], HAZE[0], 0.25))
        pixel.rect(img, x - wide // 2 - 1, deck + thick, wide + 3, 1, ramp[0])
        prism_lamp(img, x, top + 1, 3 if wide < 14 else 6)
        tips.append((x, top + 4))
    wire(img, tips[0], tips[1], 2, False)
    wire(img, tips[1], tips[2], 4, False)
    for x, y in ((250, 108), (398, 82), (120, 98), (560, 104)):  # rafts, as small as leaves
        pixel.rect(img, x, y, 5, 1, TIMBER[4])
        pixel.rect(img, x + 1, y - 2, 3, 2, RAMP["night_cloth_pink"][3])
        glow(img, [(x + 2.5, y, 8, 0.9)], AIR["gold"], 0.4, YY < 121)
        pixel.put(img, x + 4, y - 1, PAPERS["gold"][3])
    # The two near towers, their wheels, and the wires that meet in the distance.
    for x in (186, 462):
        big_tower(img, x, 124, -34, 50, 22)
    for start, end, sag in (((196, 30), tips[1], 7), ((452, 34), tips[2], 5), ((452, 62), (361, 45), 6), ((186, 58), (289, 52), 8), ((-6, 20), (176, 28), 12), ((472, 28), (W + 6, 14), 12)):
        wire(img, start, end, sag)
    strings = []
    for a, b, sag, kinds in (((197, 12), (451, 14), 17, ("gold", "pink", "gold", "blue", "gold", "violet")), ((-6, 36), (175, 46), 15, ("violet", "gold", "green", "gold")),
                             ((473, 46), (W + 6, 30), 15, ("gold", "pink", "gold", "blue"))):
        strings += garland(img, a, b, sag, 23, 5, kinds, MAST[1])
    for x, y, r in ((196, 30, 6), (452, 34, 6), (452, 62, 4.6), (186, 58, 4.6)):
        pulley(img, x, y, r)
    floor = YY >= 121
    rope_rail(img, [(x, 121) for x in (12, 74, 136, 212, 270, 328, 386, 436, 502, 564, 626)], 21)
    boards(img, rng, floor, WOOD)
    pixel.rect(img, 0, 121, W, 1, TIMBER[5])
    pixel.rect(img, 0, 122, W, 2, TIMBER[1])
    wash(img, (YY >= 124) & (YY < 129) & CHECK, TIMBER[0], 0.4)
    for x in (186, 462):  # the platform hangs in the tower's legs
        for side in (-25, 25):
            solid(img, (np.abs(XX - x - side) < 5) & (YY >= 114) & (YY < 125), MAST[1:5])
            for dx, dy in ((-2, 3), (2, 3), (-2, 8), (2, 8)):
                pixel.put(img, x + side + dx, 114 + dy, MAST[5])
    glow(img, [(x, y, 17, 0.8) for x, y, _ in strings], AIR["gold"], 0.3, YY < 121)
    for x, y, kind in strings:
        round_lantern(img, round(x), round(y - 2.5), 5, kind)
    glow(img, [(100, 150, 130, 0.5), (320, 132, 170, 0.62), (540, 150, 130, 0.5)], AIR["gold"], 0.32, floor, 0.3)
    # What riggers leave lying about.
    for x, y, r in ((92, 208, 17), (566, 214, 19), (120, 214, 11)):
        rope_coil(img, x, y, r)
    for x, y, w, h in ((30, 152, 28, 25), (14, 176, 40, 34), (588, 172, 42, 36)):
        crate(img, x, y, w, h)
    pulley(img, 606, 163, 9)
    pulley(img, 140, 232, 11)
    return img

# The Glass Grotto ------------------------------------------------------------------------------------

BOTTLES = {
    "small": "..k..\n.kck.\n.kgk.\nkgggk\nkhggk\nkhwgk\nkhwgk\nkgggk\n.kkk.",
    "tall": "..kkk..\n..kck..\n..kgk..\n..khk..\n.kkgkk.\nkghgggk\nkhhgggk\nkhhwggk\nkhwwwgk\nkhwwwgk\nkhhwggk\nkghgggk\nkgggggk\n.kkkkk.",
    "round": "...kkk...\n...kck...\n...kgk...\n...khk...\n..kkgkk..\n.kghgggk.\nkghhggggk\nkhhgggggk\nkhhgwwggk\nkhgwwwwgk\nkhgwwwwgk\nkggwwwwgk\nkgggwwggk\n.kgggggk.\n..kkkkk..",
    "lying": ".kkkkkkkk.....\nkghhhhhggkkkk.\nkhhwwwhhgggggk\nkhhwwwwhgggggc\nkghhwwhhgggggk\nkggggggggkkkk.\n.kkkkkkkk.....",
}
CAVE = [["#0c1034", "#151b48", "#1f2860", "#2b3877", "#3d4e92"], ["#131a48", "#212f6a", "#2f4588", "#4562a2", "#6f8dc2"], ["#1b2a5e", "#2f4c88", "#466ca4", "#6a96bd", "#a4ccd8"]]


def bottle(img: np.ndarray, x: int, foot: int, shape: str, kind: str, lit: bool = True) -> tuple[float, float, str]:
    """One of the bottles that the tide has carried in here. The lit ones have a letter inside. Returns its light."""
    c = PAPERS[kind]
    rows = BOTTLES[shape]
    lines = rows.split("\n")
    glass = {"k": mix(c[0], "#10163e", 0.55), "g": c[1], "h": mix(c[1], c[2], 0.6), "w": c[4], "c": "#c49a74"} if lit else {
        "k": "#10163e", "g": mix(c[0], "#1a2658", 0.35), "h": mix(c[1], "#1a2658", 0.35), "w": mix(c[0], "#1a2658", 0.35), "c": "#8a6f6a"}
    pixel.grid(img, x - len(lines[0]) // 2, foot - len(lines), rows, glass)
    return x + 0.5, foot - len(lines) * 0.42, kind


def ledge(img: np.ndarray, x0: int, x1: int, y: int) -> None:
    """Rock that the sea has polished until it looks like glass."""
    c = CAVE[2]
    t = np.clip((XX - x0) / (x1 - x0), 0, 1)
    top = y + np.round(1.4 * steady.sin(XX / 9.0 + y))
    deep = np.round(9 * np.clip(4 * t * (1 - t), 0, 1) + 2 + 1.6 * steady.sin(XX / 4.0 + y))
    body = (XX >= x0) & (XX < x1) & (YY >= top) & (YY < top + deep)
    pixel.paint(img, pixel.grow(body), CAVE[0][0])
    pixel.paint(img, body, c[1])
    pixel.paint(img, body & (YY < top + 4), c[2])
    pixel.paint(img, body & (YY < top + 2), c[3])
    pixel.paint(img, body & (YY < top + 1), c[4])


def glass_grotto() -> np.ndarray:
    """Half a cave, half a tide pool. The sea has filled it with bottles, and some of them still shine."""
    rng = np.random.default_rng(533)
    img = pixel.new(W, H)
    line = 86
    night_sky(img, rng, line, ((250, 60), (420, 10)), 1500, 26, 0.5)
    for x, y, kind in ((304, 66, "gold"), (331, 58, "pink"), (346, 72, "gold")):
        lantern(img, x, y, 3, kind)
    mirror(img, line, 122, [(line, MIRROR[3], 0.2), (98, MIRROR[3], 0.36)], 0.8)
    pixel.paint(img, (YY == line) & (XX % 6 < 4), HAZE[3])
    # The mouth of the cave, and the wall around it.
    a = steady.arctan2(YY - 92.0, XX - 322.0)
    edge = 1 + 0.07 * steady.sin(a * 5 + 1) + 0.05 * steady.sin(a * 11) + 0.03 * steady.sin(a * 23)
    mouth = steady.hypot((XX + 0.5 - 322) / 62.0, (YY + 0.5 - 96) / 72.0) < edge
    wall = ~mouth & (YY < 124)
    spots = [(322, 96, 150, 0.9), (212, 66, 70, 0.6), (430, 66, 70, 0.6), (110, 90, 80, 0.55), (540, 90, 80, 0.55)]
    level = np.clip(field(spots, 0.9) * 3.2, 0, 2)
    rock_face(img, wall, rng, CAVE, level, (25, 17))
    rim = wall & pixel.grow(pixel.grow(mouth), True)
    pixel.paint(img, rim, CAVE[2][3])
    pixel.paint(img, rim & pixel.grow(mouth) & (XX < 322), CAVE[2][4])
    pixel.paint(img, rim & (XX > 322) & (YY > 60), CAVE[2][1])
    for x, long, thick in ((166, 34, 13), (182, 20, 8), (246, 26, 10), (272, 15, 7), (384, 22, 9), (398, 34, 13), (470, 28, 11), (20, 40, 15), (62, 24, 10), (128, 30, 11), (512, 38, 14), (560, 22, 9), (614, 36, 15)):
        spike(img, x, -2, long, thick, CAVE[1 if thick < 11 else 2])
    # Ledges full of bottles.
    lights, shelved = [], []
    kinds = ("green", "blue", "gold", "violet", "pink")
    for x0, x1, y in ((160, 244, 66), (150, 262, 98), (396, 486, 62), (386, 494, 97), (26, 120, 78), (520, 626, 76), (0, 90, 108), (556, 640, 107)):
        ledge(img, x0, x1, y)
        x = x0 + 9
        while x < x1 - 7:
            shape = ("tall", "small", "round", "small", "tall", "lying")[int(rng.integers(0, 6))]
            wide = {"small": 5, "tall": 7, "round": 9, "lying": 14}[shape]
            lit = rng.random() < 0.42
            shelved.append((x + wide // 2, y + 1, shape, kinds[int(rng.integers(0, 5))], lit))
            if lit:
                lights.append(bottle(img, *shelved[-1]))
            x += wide + int(rng.integers(1, 6))
    # A fishing net under the roof, with the best of them in it.
    for cx, top, wide, deep in ((216, 0, 26, 33), (430, 0, 28, 30)):
        u, v = (XX + 0.5 - cx) / wide, (YY + 0.5 - top) / deep
        bag = (np.abs(u) < np.sqrt(np.clip(1 - v * v, 0, 1)) * 0.92) & (YY >= top)
        for dx, dy, shape, kind in ((-9, 17, "tall", "blue"), (8, 16, "round", "gold"), (-1, 26, "lying", "green")):
            lights.append(bottle(img, cx + dx, top + dy, shape, kind))
        mesh = bag & (((XX + YY * 1.0) % 7 == 0) | ((XX - YY * 1.0) % 7 == 0))
        pixel.paint(img, mesh, "#8a7a78")
        pixel.paint(img, bag & ~pixel.shift(bag, 0, -1) | bag & ~pixel.shift(bag, 1, 0), "#b0a08e")
    # The floor: stone like glass, and pools in it.
    floor = YY >= 118 + np.round(2 * steady.sin(XX / 21.0) + steady.sin(XX / 7.0))
    _, u, v = depth(112)
    lie = 0.7 * noise(rng, u * 0.8 + 20, v * 1.7 + 5) + 0.3 * noise(rng, u * 2.1 + 4, v * 4.0) + 0.5 - np.abs((XX - 320) / 330.0) ** 2 * 0.9
    stone = [CAVE[1][2], mix(CAVE[1][2], CAVE[1][3], 0.6), CAVE[1][3], mix(CAVE[1][3], CAVE[2][3], 0.6), CAVE[2][3]]
    patches(img, floor, lie, stone, [-0.1, 0.22, 0.55, 0.92])
    pixel.paint(img, floor & ~pixel.shift(floor, 0, 1), CAVE[2][4])
    crease = np.abs(noise(rng, u * 1.1 + 9, v * 2.4 + 30)) < 0.02
    pixel.paint(img, floor & crease & (YY > 126), mix(CAVE[1][2], CAVE[1][1], 0.5))
    pixel.paint(img, floor & pixel.shift(crease, 0, 1) & ~crease & (YY > 126), mix(CAVE[2][3], CAVE[2][4], 0.35))
    dashes(img, floor, rng, [CAVE[2][3], mix(CAVE[2][3], CAVE[2][4], 0.4)], 90, (3, 16), 126)
    water = [MIRROR[1], MIRROR[2], MIRROR[3], MIRROR[4], MIRROR[5]]
    for x, y, rx, ry in ((106, 176, 62, 13), (548, 182, 66, 14), (322, 222, 92, 12), (322, 125, 58, 6)):
        basin(img, x, y, rx, ry, rng, water, CAVE[2])
    for x, y, kind in ((92, 178, "blue"), (560, 184, "gold"), (300, 224, "pink")):  # some still drift
        shine(img, rng, x + 1, y + 1, 7, 9, kind, 0.8)
        lights.append(bottle(img, x, y, "lying", kind))
    piles = [(66, 238, "round", "blue", True), (84, 232, "small", "green", True), (558, 238, "tall", "pink", True), (540, 230, "small", "gold", False)]
    for x, foot, shape, kind, lit in ((22, 214, "round", "pink", True), (38, 220, "tall", "blue", False), (54, 226, "lying", "gold", True), (10, 232, "tall", "green", True), (34, 238, "lying", "violet", True),
                                      (612, 216, "tall", "violet", True), (596, 224, "round", "green", True), (628, 230, "round", "gold", True), (606, 238, "lying", "blue", True), (574, 234, "small", "pink", False),
                                      (140, 214, "small", "gold", True), (496, 216, "lying", "green", False), (176, 131, "lying", "violet", True), (478, 132, "small", "pink", True)):
        piles.append((x, foot, shape, kind, lit))
    lights += [(x + 0.5, foot - 5.0, kind) for x, foot, _, kind, lit in piles if lit]
    for kind in kinds:
        own = [(x, y) for x, y, k in lights if k == kind]
        glow(img, [(x, y, 25, 0.8) for x, y in own], AIR[kind], 0.36, ~mouth | floor)
        glow(img, [(x, max(y + 8, 124), 40, 0.7) for x, y in own if y > 84], AIR[kind], 0.36, floor, 0.3)
    for x, y, rx, ry, kind in ((224, 142, 66, 11, "green"), (424, 144, 70, 11, "violet"), (320, 160, 80, 12, "gold")):  # colors that lie on the stone
        glow(img, [(x, y, rx, 0.5)], AIR[kind], 0.26, floor, ry / rx)
    for one in shelved + piles:
        bottle(img, *one)
    return img


# The Long Dock ---------------------------------------------------------------------------------------

RED = RAMP["red_dark"]
LAMPS = {5: ".kkk.\n.hbb.\nhwhbb\nhhhbb\nhhbbl\n.bbl.\n.kkk.", 6: "...k...\n..kkk..\n.hhbbb.\nhwwhbbl\nhwwhbbl\nhwhhbbl\nhhhbbbl\n.bbbbl.\n..kkk.."}


def dock_post(img: np.ndarray, x: int, foot: int, tall: int, size: int) -> None:
    """A lantern post on the dock."""
    wood = [RED[0], RED[1], RED[3], RED[4], RED[5]]
    if size < 5:
        pixel.rect(img, x, foot - tall + 1, 1 + size // 4, tall - 1, wood[2])
        pixel.rect(img, x, foot - tall + 1, 1, tall - 1, wood[3])
        return
    pixel.rect(img, x - 2, foot - tall, 5, tall, wood[0])
    pixel.rect(img, x - 1, foot - tall + 1, 3, tall - 1, wood[2])
    pixel.rect(img, x - 1, foot - tall + 1, 1, tall - 1, wood[4])
    pixel.rect(img, x - 4, foot - tall - 1, 9, 2, wood[0])
    pixel.rect(img, x - 3, foot - tall - 1, 7, 1, wood[3])


def dock_lamp(img: np.ndarray, x: int, y: int, size: int) -> None:
    """The lantern on it. A moment ago its light was gold."""
    c = PAPERS["red"]
    if size < 5:
        round_lantern(img, x, y - min(size, 3) // 2, min(size, 3), "red")
        return
    rows = LAMPS[size]
    pixel.grid(img, x - len(rows.split("\n")[1]) // 2, y - size // 2 - 1, rows, {"k": RED[0], "l": c[1], "b": c[2], "h": c[3], "w": c[4]})


def driftlight_long_dock() -> np.ndarray:
    """The Long Dock on the red night. Its lamps lead back to a village that has gone dark."""
    rng = np.random.default_rng(516)
    img = pixel.new(W, H)
    line = 88
    bands(img, [RED[0], RED[1], mix(RED[1], RED[2], 0.5), RED[2], mix(RED[2], RED[3], 0.5), RED[3], mix(RED[3], RED[4], 0.6)], [0, 18, 36, 52, 65, 76, 83], 0, line)
    for _ in range(150):  # few stars are left
        x, y = int(rng.integers(0, W)), int(rng.integers(0, 62))
        pixel.put(img, x, y, "#6a5a86" if rng.random() < 0.7 else "#a99bc0")
    village, _ = far_driftlight(rng, 320, line, 70, 0.0, False)
    pixel.over(img, graded(village, "#8a5468", RED[1], 0.45))
    dots = [(262, 84), (283, 81), (301, 83), (339, 82), (352, 84), (371, 81)]
    glow(img, [(x, y, 8, 0.8) for x, y in dots], AIR["red"], 0.4, YY < line)
    mirror(img, line, H, [(line, RED[1], 0.35), (98, RED[0], 0.42), (112, RED[0], 0.6)], 0.5)
    pixel.paint(img, (YY == line) & (XX % 7 < 4) & (np.abs(XX - 320) > 72), RED[4])
    for x, y in dots:
        pixel.rect(img, x, y, 1, 2, PAPERS["red"][3])
        pixel.put(img, x, 2 * line - y, PAPERS["red"][2])
    ripples(img, rng, YY > line + 1, line + 2, 126, 80, RED[4], 0.3)
    glow(img, [(320, 111, 390, 0.72)], "#a8485a", 0.4, (YY > line + 1) & (YY < 122), 0.055)  # a dark coat stands out from this
    # The dock, straight to the north. It grows broader toward us and ends at the wide place where we stand.
    half = 1.9 * (YY + 0.5 - line) + 1.0
    way = (np.abs(XX + 0.5 - 320) < half) & (YY > line + 1) & (YY < 124)
    pixel.paint(img, pixel.shift(way, 0, 3) & (YY < 124) & (YY > line + 6), RED[0])
    wood = [RED[1], mix(RED[3], "#6a4a58", 0.5), "#7d5160", "#94636c", "#b98482"]
    pixel.paint(img, way, wood[2])
    slat = np.floor(200.0 / np.maximum(YY + 0.5 - line, 0.5)).astype(int)
    pixel.paint(img, way & (slat % 2 == 0), mix(wood[1], wood[2], 0.6))
    pixel.paint(img, way & (slat != np.roll(slat, 1, axis=0)) & (YY > 97), wood[0])
    pixel.paint(img, way & (np.abs(np.abs(XX + 0.5 - 320) - half) < 1.2 + (YY - line) * 0.05), wood[3])
    floor, beside = YY >= 121, np.abs(XX - 320) > 66
    boards(img, rng, floor, wood)
    pixel.rect(img, 0, 121, W, 1, wood[4])
    pixel.paint(img, (YY >= 122) & (YY < 124) & beside, RED[1])
    wash(img, (YY >= 124) & (YY < 129) & CHECK & beside, RED[0], 0.4)
    # Lamps along both sides, and along the edge of the wide place.
    lamps = [(round(320 + side * (1.9 * (foot - line) - 1)), foot, tall, size) for foot, tall, size in ((92, 5, 1), (95, 9, 2), (99, 16, 3), (105, 26, 4), (113, 40, 5)) for side in (-1, 1)]
    lamps += [(x, 123, 52, 6) for x in (30, 104, 178, 462, 536, 610)]
    heads = [(x, foot - tall - 1 - size // 2, size, foot) for x, foot, tall, size in lamps]
    for x, _, size, _ in heads:  # they stand in the water as well
        if size == 6:
            shine(img, rng, x, 104, 15, 3, "red", 0.5, ~way & (YY < 121))
    for x, foot, tall, size in lamps:
        dock_post(img, x, foot, tall, size)
    glow(img, [(x + 0.5, y, 5 + size * 5.5, 0.9) for x, y, size, _ in heads], AIR["red"], 0.44, YY < 121)
    glow(img, [(x, foot + 2, 14 + size * 13, 0.7) for x, _, size, foot in heads if size > 4] + [(320, 150, 190, 0.35)], "#e0404a", 0.3, floor | way, 0.3)
    for x, y, size, _ in heads:
        dock_lamp(img, x, y, size)
    for x in (66, 574):  # mooring posts
        solid(img, (np.abs(XX - x) < 8) & (YY >= 197) & (YY < 222), [RED[0], RED[2], wood[1], wood[3]], 3)
        pixel.rect(img, x - 7, 197, 15, 3, wood[4])
        for k in range(4):
            pixel.rect(img, x - 9, 206 + k * 3, 19, 3, RED[1])
            pixel.rect(img, x - 8, 206 + k * 3, 16, 1, "#a07868")
    return img


# Relay Top -------------------------------------------------------------------------------------------

def dish(img: np.ndarray, x: float, y: float, r: float, way: int) -> None:
    """A bowl of old iron that listens to one side."""
    c, s = float(steady.cos(0.4)), way * float(steady.sin(-0.4))
    dx, dy = XX + 0.5 - x, YY + 0.5 - y
    u, v = (dx * c + dy * s) * way, dy * c - dx * s
    bowl = (u / (r * 0.42)) ** 2 + (v / r) ** 2 < 1
    back = (((u + r * 0.2) / (r * 0.62)) ** 2 + (v / (r * 0.96)) ** 2 < 1) & (u < 0)
    pixel.paint(img, pixel.grow(bowl | back), MAST[0])
    pixel.paint(img, back, MAST[2])
    pixel.paint(img, bowl, MAST[3])
    pixel.paint(img, bowl & (v > r * 0.1), MAST[4])
    pixel.paint(img, bowl & ~pixel.shift(bowl, way, 1), MAST[5])
    pixel.paint(img, bowl & (np.abs(v) < 0.6), MAST[2])
    tip = (x + way * r * 0.85 * c, y - way * r * 0.85 * s * way)
    pixel.paint(img, PAPER.stroke((x, y), tip), MAST[1])
    pixel.paint(img, pixel.disc(W, H, *tip, 2.2), MAST[0])
    pixel.paint(img, pixel.disc(W, H, *tip, 1.5), RAMP["star_lantern"][1])


def old_relay(img: np.ndarray, x: int, foot: int) -> None:
    """The relay of the old world: a short mast with bowls that listen, a prism that sends, and mended cables."""
    mast(img, x, foot, 34, 36, 13, MAST, 3.2, True)
    for y, half in ((foot - 34, 18), (56, 12)):
        solid(img, (np.abs(XX + 0.5 - x) < half) & (YY >= y) & (YY < y + 4), MAST[1:5])
        pixel.rect(img, x - half + 1, y, half * 2 - 2, 1, MAST[5])
    for a, b in (((x - 6, 64), (x - 24, 63)), ((x + 6, 78), (x + 26, 77)), ((x + 3, 48), (x + 17, 45))):
        solid(img, PAPER.limb_mask([a, b], [3, 3]), MAST)
    dish(img, x - 26, 61, 14, -1)
    dish(img, x + 28, 76, 11, 1)
    dish(img, x + 19, 43, 8, 1)
    brass = dark(RAMP["star_lantern"], 0.3)
    solid(img, (np.abs(XX + 0.5 - x) < 8) & (YY >= 31) & (YY < 35), brass)
    glow(img, [(x + 0.5, 18, 46, 1.0)], AIR["blue"], 0.42)
    ring = np.abs(steady.hypot(XX - x, YY + 0.5 - 18) - 13) < 1.4
    pixel.paint(img, pixel.grow(ring), brass[0])
    pixel.paint(img, ring, brass[2])
    pixel.paint(img, ring & (XX + YY < x + 14), brass[4])
    prism_lamp(img, x, 30, 24)
    for sag, start, end in ((12, x - 6, x - 58), (9, x + 6, x + 60)):
        rope(img, hang((start, 48), (end, foot - 2), sag), (MAST[1], MAST[0]))


def kite(img: np.ndarray, x: int, y: int, kind: str) -> None:
    cloth = dark(RAMP["star_sail_" + kind], 0.3)
    body = pixel.poly(W, H, [(x, y - 11), (x + 8, y), (x, y + 13), (x - 8, y)])
    solid(img, body, cloth)
    pixel.paint(img, body & ((np.abs(XX + 0.5 - x) < 1) | (YY == y)), cloth[1])
    tail = [(x + round(4 * float(steady.sin(k * 0.5))), y + 13 + k * 3) for k in range(9)]
    rope(img, tail, (cloth[3],))
    for k in (2, 5, 8):
        pixel.rect(img, tail[k][0] - 1, tail[k][1], 3, 2, cloth[4])


def relay_top() -> np.ndarray:
    """The highest place of the Shoals: a round platform, the old relay, stars above and clouds below."""
    rng = np.random.default_rng(521)
    img = pixel.new(W, H)
    night_sky(img, rng, 112, ((30, 140), (430, -60)), 1000, 40, 0.46)
    cloud_bank(img, rng, 112, 16, [NIGHT[4], mix(NIGHT[5], HAZE[1], 0.4), mix(HAZE[2], HAZE[1], 0.4), mix(HAZE[3], HAZE[2], 0.3)], 90)
    glow(img, [(x, y, r * 2.4, 0.9) for x, y, r in ((214, 101, 13), (446, 99, 11), (96, 104, 12))], AIR["gold"], 0.34, YY > 84)  # villages under it
    cloud_bank(img, rng, 152, 34, [NIGHT[3], NIGHT[4], mix(NIGHT[5], HAZE[0], 0.5), HAZE[1]], 90, YY > 108)
    cloud_bank(img, rng, 236, 60, [NIGHT[2], NIGHT[3], mix(NIGHT[4], NIGHT[5], 0.3), NIGHT[5]], 70, YY > 136)
    # The platform, round and bound with rope.
    ey, rx, ry = 188, 306.0, 68.0
    d = ((XX + 0.5 - 320) / rx) ** 2 + ((YY + 0.5 - ey) / ry) ** 2
    top = d < 1
    edge = np.zeros((H, W), bool)
    for k in range(1, 10):
        edge |= pixel.shift(top, 0, k)
    edge &= ~top
    pixel.paint(img, pixel.shift(edge, 0, 2) & ~top, TIMBER[0])
    pixel.paint(img, edge, TIMBER[2])
    pixel.paint(img, edge & (XX % 13 < 2), TIMBER[0])
    pixel.paint(img, edge & pixel.shift(top, 0, 1), TIMBER[4])
    boards(img, rng, top, WOOD, 2.7)
    pixel.paint(img, top & (d > 0.93), mix(TIMBER[3], TIMBER[4], 0.2))
    pixel.paint(img, top & ~pixel.shift(top, 0, 1), TIMBER[5])
    pixel.paint(img, top & (d <= 0.93) & (d > 0.915), TIMBER[1])
    posts = [(round(320 + rx * 0.985 * float(steady.sin(a))), round(ey - ry * 0.985 * float(steady.cos(a)))) for a in np.radians(np.array([-78, -64, -50, -37, -25, -13, 13, 25, 37, 50, 64, 78]))]
    rope_rail(img, posts[:6], 21)
    rope_rail(img, posts[6:], 21)
    old_relay(img, 322, 126)
    glow(img, [(322, 134, 150, 0.6)], AIR["blue"], 0.22, top & (d < 0.93), 0.26)
    for k, kind in ((3, "gold"), (8, "pink"), (1, "violet"), (10, "gold")):
        x, y = lamp_post(img, *posts[k], 40)
        light_lamp(img, x, y, kind, 24)
        glow(img, [(x, posts[k][1] + 9, 54, 0.6)], AIR[kind], 0.3, top, 0.32)
    kite(img, 520, 34, "pink")
    kite(img, 128, 42, "yellow")
    return img


SCENES = {"shoals_flats": shoals_flats, "shoals_towers": shoals_towers, "glass_grotto": glass_grotto, "driftlight_long_dock": driftlight_long_dock, "relay_top": relay_top}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = few_colors(SCENES[name]())
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
