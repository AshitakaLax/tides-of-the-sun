"""Draws the six story pictures of the Starlight Shoals, 640x240. The middle 320 pixels make sense alone.

`shoals_in_sight`: dusk over the bow of the *Windrunner*. The water is like glass and holds the first stars.
`marigold_pier`: two years ago in Brass Quay, the last hour of a night. A boy waits at the end of a pier.
`lantern_night`: Driftlight from the lagoon, on the night when it sends up a lantern for everybody who is missed.
`lantern_night_red`: the same place a moment later. What the light does not touch has not changed at all.
`zip_ride`: along a wire, high over the lagoon. The rider and the gulls are drawn over it by the game.
`sky_path`: almost only sky, for a line that somebody draws into it.
"""

from __future__ import annotations

import sys

import numpy as np

import cave_things
import pixel
import steady
from crownhaven_scenery import CRYSTAL
from make_backgrounds import XX, YY, noise
from make_backgrounds_shoals import night_sky
from make_pictures_crownhaven import foredeck, heavy_cloud
from mistwood_scenery import PAPER, hang, rope, solid, wash
from scenery import H, W, bands
from undertow_well import smooth
from shoals_scenery import (AIR, ALL, CHECK, GLOW, HAZE, MAST, MIRROR, NIGHT, PAPERS, RAMP, STAR, TIMBER, few_colors, far_driftlight, garland, glow, graded, lantern, mast,
                            mirror, mix, prism_lamp, ripples, round_lantern, sail_roof, shine, spark, stars, steps)

DUSK, DAWN, RED = RAMP["shoals_dusk"], RAMP["pier_dawn"], RAMP["red_dark"]


def between(tones: list[str]) -> list[str]:
    """The same ramp with one more shade between every two."""
    out = [tones[0]]
    for a, b in zip(tones, tones[1:]):
        out += [mix(a, b, 0.5), b]
    return out


# The Shoals in sight ---------------------------------------------------------------------------------

def long_cloud(img: np.ndarray, x: float, y: float, wide: float, tall: float, tones: tuple[str, str, str], seed: int) -> None:
    """A thin cloud of the evening, dark above and lit from below."""
    t = (XX + 0.5 - x) / wide
    thick = np.clip(1 - t * t, 0, 1) * tall * (0.75 + 0.25 * steady.sin(XX / 11.0 + seed)) + 0.6 * steady.sin(XX / 4.0 + seed)
    middle = y + 1.4 * steady.sin(XX / 31.0 + seed)
    body = (np.abs(t) < 1) & (YY >= np.round(middle - thick * 0.6)) & (YY < np.round(middle + thick * 0.4))
    pixel.paint(img, body, tones[0])
    lit = body & (thick > 1.8) & (np.abs(t + 0.12 * steady.sin(XX / 5.0 + seed)) < 0.82)
    pixel.paint(img, lit & ~pixel.shift(body, 0, -2), tones[1])
    pixel.paint(img, lit & ~pixel.shift(body, 0, -1) & (thick > 2.6), tones[2])


def bow_at_dusk(img: np.ndarray, x: int, y: int) -> None:
    """The bow of the Windrunner, with the crystal that the storm prow has brought to it. The water here is so calm
    that there is no foam."""
    ship = pixel.new(W, H)
    foredeck(ship, np.random.default_rng(1), 322, 198)
    left, _ = smooth([(18, H + 46), (96, H + 1), (176, 214), (252, 193), (315, 198)], [1.0] * 5)  # her rail, as in `foredeck`
    rail = left + [(644 - px, py) for px, py in left[::-1]]
    keep = pixel.poly(W, H, rail) | PAPER.limb_mask(rail, [7.0 + 3.0 * abs(px - 322) / 330 for px, _ in rail]) | (np.abs(XX - 322) < 11) & (YY < 200)
    ship[~keep] = 0  # leave the foam behind
    ship[80:98, 323:342] = 0  # the pennant hangs down this evening
    pixel.over(img, graded(ship, "#a184b4", "#2c2a63", 0.22), x - 322, y - 198)
    tarred = mix(TIMBER[1], DUSK[1], 0.3)
    rope(img, [(x + 2, y - 80), (x - 5, -4)], (tarred,))
    for px, py in (left[-6], (644 - left[-6][0], left[-6][1])):
        rope(img, hang((x + 2, y - 80), (x - 322 + px, y - 198 + py), 3), (tarred,))
    glow(img, [(x + 1, y - 6, 44, 0.9)], RAMP["star_glow"][1], 0.3, YY < y + 30)
    ice = [mix(c, DUSK[0], part) for c, part in zip(CRYSTAL, (0.6, 0.46, 0.34, 0.24, 0.1))]
    for dx, foot, tall, broad, lean in ((-17, 11, 14, 6, -8), (20, 11, 13, 6, 8), (-11, 8, 21, 7, -5), (14, 8, 20, 7, 5)):
        shard = cave_things.prism(pixel.new(W, H), x + dx, y + foot, tall, broad, lean, ice)
        edge = shard[..., 3] > 0
        pixel.paint(img, pixel.grow(edge) & ~edge, mix(ice[0], NIGHT[1], 0.6))
        pixel.over(img, shard)


def shoals_in_sight() -> np.ndarray:
    """The fifth evening. The storm lies behind the ship, and the sea holds its breath."""
    rng = np.random.default_rng(571)
    img = pixel.new(W, H)
    line = 104
    sky = between([mix(NIGHT[2], DUSK[0], 0.4)] + DUSK)
    bands(img, sky[:14], [0, 9, 18, 27, 36, 45, 53, 61, 69, 77, 84, 90, 95, 99], 0, line)
    steps(img, YY < line, np.clip(1 - steady.hypot((XX - 250) / 260.0, (YY - line) / 62.0), 0, 1), DUSK[6], [(0.12, 0.12), (0.34, 0.2), (0.6, 0.28)])
    stars(img, rng, YY < 46, 150, None, 0.05)
    stars(img, rng, (YY >= 46) & (YY < 70), 40, None, 0.0)
    for x, y, wide, tall, k in ((120, 58, 130, 6, 2), (470, 50, 150, 7, 5), (330, 72, 96, 4, 9), (560, 78, 110, 5, 1), (40, 82, 90, 4, 7), (212, 86, 70, 3, 3)):
        deep = np.clip((y - 40) / 50.0, 0, 1)
        long_cloud(img, x, y, wide, tall, (mix(DUSK[1], DUSK[3], deep), mix(DUSK[3], DUSK[4], deep), mix(DUSK[4], DUSK[6], deep)), k)
    # The three towers of Skein, tall and thin, with wires between them.
    iron = [mix(c, DUSK[1], 0.42) for c in MAST]
    tips = []
    for x, tall, wide in ((392, 58, 11), (418, 78, 14), (446, 64, 12)):
        glow(img, [(x + 0.5, line - tall, 15, 0.9)], AIR["blue"], 0.42, YY < line)
        mast(img, x, line, line - tall, wide, 3, iron, 1.0)
        for share in (0.36, 0.62):
            half, deck = round(wide * (0.62 - share * 0.3)), round(line - tall * share)
            pixel.rect(img, x - half, deck, half * 2 + 1, 2, iron[1])
            for k in range(-half, half + 1, 3):
                pixel.put(img, x + k, deck - 1, PAPERS["gold"][3])
        prism_lamp(img, x, line - tall + 1, 5)
        tips.append((x, line - tall + 5))
    for a, b in zip(tips, tips[1:]):
        rope(img, hang(a, b, 5), (iron[0],))
        rope(img, hang((a[0], a[1] + 24), (b[0], b[1] + 24), 4), (iron[0],))
    # Driftlight: a string of paper lanterns with a village under it.
    village, lamps = far_driftlight(rng, 278, line, 74, 0.0)
    glow(img, lamps + [(278, line - 4, 64, 0.5)], AIR["gold"], 0.4, YY < line)
    pixel.over(img, graded(village, "#efe0f0", DUSK[1], 0.1))
    for x0, x1, tall in ((166, 200, 9), (354, 380, 9)):  # the string goes on, over rafts too low to see
        points = hang((x0, line - tall), (x1, line - tall - 3), 4)
        rope(img, points, (DUSK[1],))
        for k, (px, py) in enumerate(points[1::4]):
            pixel.rect(img, round(px), round(py), 2, 2, PAPERS[("gold", "pink", "gold", "violet")[k % 4]][2])
            pixel.put(img, round(px), round(py), PAPERS["gold"][4])
        for x, y in ((x0, line - tall), (x1, line - tall - 3)):
            pixel.rect(img, x, y, 1, line - y, DUSK[0])
    for x, y, size, kind in ((262, 64, 3, "gold"), (295, 54, 3, "pink"), (309, 70, 2, "gold"), (247, 48, 2, "gold")):  # somebody tries one out
        lantern(img, x, y, size, kind)
    # The sheet of water.
    mirror(img, line, H, [(line, DUSK[3], 0.12), (112, DUSK[2], 0.2), (126, DUSK[1], 0.3), (146, mix(MIRROR[3], DUSK[1], 0.4), 0.42), (176, MIRROR[2], 0.56)], 0.7, 0.8)
    pixel.paint(img, (YY == line) & (XX % 6 < 4) & (np.abs(XX - 278) > 76), DUSK[6])
    t = np.clip((YY + 0.5 - line) / (H - line), 0.02, 1)
    u, v = (XX - 320) / (12 + 100 * t), 6.0 / (0.14 + t)
    shoal = noise(rng, u * 1.6 + 40, v * 2.4 + 4) + 0.4 * noise(rng, u * 4.0 + 3, v * 5.0) + np.where((XX + YY * 2) % 4 == 0, 0.06, 0)
    for least, part in ((0.42, 0.12), (0.72, 0.15), (0.98, 0.18)):  # pale sand and coral just under it
        wash(img, (YY > line + 9) & (shoal > least), RAMP["star_lagoon"][2], part)
    ripples(img, rng, YY > line + 1, line + 2, H, 110)
    ripples(img, rng, YY > line + 6, line + 8, H, 60, DUSK[5], 0.26)
    for x, reach in ((278, 26), (256, 16), (302, 16), (224, 12), (332, 12)):
        shine(img, rng, x, line + 1, reach, 4, "gold", 0.55)
    for x in (392, 418, 446):
        shine(img, rng, x, line + 1, 22, 3, "blue", 0.45)
    for _ in range(150):  # the first stars, and what swims here and answers them
        x, y = int(rng.integers(0, W)), int(rng.integers(126, H))
        if rng.random() < 0.12:
            spark(img, x, y, 2, (STAR[1], STAR[2], STAR[3]))
        else:
            pixel.rect(img, x, y, 1 + int(y > 190), 1, STAR[2] if rng.random() < 0.6 else GLOW[3])
    before = img.copy()
    bow_at_dusk(img, 204, 206)
    hull = (img != before).any(axis=2) & (np.abs(XX - 204) > 34)
    for far, tone, part in ((3, GLOW[1], 0.5), (6, GLOW[2], 0.24)):  # the water shines where the ship touches it
        rim = ~hull & pixel.shift(hull, 0, -far) & ~pixel.shift(hull, 0, 2 - far) & (YY > 190)
        wash(img, rim & ((XX + far * 5) % 17 < 12), tone, part)
    lamp = (238, 210)
    pixel.rect(img, lamp[0], lamp[1] - 26, 2, 30, TIMBER[1])
    pixel.rect(img, lamp[0] - 6, lamp[1] - 26, 8, 2, TIMBER[2])
    glow(img, [(lamp[0] - 5, lamp[1] - 18, 30, 0.9)], AIR["gold"], 0.42)
    round_lantern(img, lamp[0] - 5, lamp[1] - 24, 6, "gold")
    return img


# The pier --------------------------------------------------------------------------------------------

BOY = """
......kkk.k......
....kkhhhkhk.....
...khhHhhhhhk....
..khhHhhhhhhhk...
..khHhhhhhhhhk...
..khhhhhhhhhdk...
..kkhhhhhhhdkk...
...khhdhhdhdk....
....kkdkkdkkk....
...krrrllrrrwk...
..krrrrrrrrrrwk..
.krrlrrrrlrrrwk..
.krrlrrrrlrrrrwk.
krrrlrrrrlrrrrwk.
kllllllllllllllwk
krrrlrrrrlrrrrrwk
krrrlrrrrlrrrdrwk
kdrrlrrrrlrrrdrwk
kdrrlrrrrlrrddrwk
kddlllllllllllllk
kdddlrrrdlrrddrwk
.kddldrrdldrddrk.
..kkkkkkkkkkkkk..
"""


def marigold_pier() -> np.ndarray:
    """The storm is over and nothing is on the sea. He has been told to go home, and he has stayed."""
    rng = np.random.default_rng(577)
    img = pixel.new(W, H)
    line, vx = 108, 372
    bands(img, between(DAWN)[1:13], [0, 26, 40, 52, 62, 71, 79, 86, 92, 97, 101, 105], 0, line)
    steps(img, YY < line, np.clip(1 - steady.hypot((XX - 430) / 250.0, (YY - line) / 52.0), 0, 1), "#f6dcb0", [(0.1, 0.14), (0.32, 0.24), (0.6, 0.4)])
    stars(img, rng, YY < 60, 26, None, 0.0)  # the last ones
    heavy_cloud(img, rng, 27, 36, [mix(DAWN[0], NIGHT[2], 0.3), mix(DAWN[0], NIGHT[2], 0.1), mix(DAWN[0], DAWN[1], 0.6), mix(DAWN[1], DAWN[2], 0.5)], 130)
    for x, y, wide, tall, k in ((96, 50, 150, 13, 3), (570, 47, 150, 14, 8), (344, 58, 120, 9, 1), (476, 70, 126, 7, 4), (196, 73, 120, 7, 6), (610, 82, 90, 5, 2), (330, 84, 86, 4, 9)):
        long_cloud(img, x, y, wide, tall, (mix(DAWN[1], DAWN[2], np.clip((y - 44) / 40.0, 0, 1)), DAWN[3], mix(DAWN[4], DAWN[5], np.clip((x - 160) / 260.0, 0, 1))), k)
    # Brass Quay sleeps at the left: roofs, a crane, two windows in which somebody else is awake.
    town = [mix(DAWN[0], DAWN[1], 0.5), DAWN[1], mix(DAWN[1], DAWN[2], 0.6)]
    for x, w, tall, tone in ((-6, 30, 44, 1), (20, 24, 33, 0), (40, 34, 40, 1), (70, 20, 26, 0), (86, 30, 32, 1), (112, 22, 20, 0), (128, 26, 14, 1)):
        pixel.rect(img, x, line - tall, w, tall, town[tone])
        pixel.paint(img, pixel.poly(W, H, [(x - 2, line - tall), (x + w * 0.5, line - tall - 9), (x + w + 2, line - tall)]), town[0])
        pixel.rect(img, x + w - 1, line - tall, 1, tall, town[2])
    pixel.paint(img, PAPER.stroke((104, line - 30), (120, line - 74)) | PAPER.stroke((108, line - 30), (122, line - 74)) | PAPER.stroke((120, line - 74), (154, line - 58)) | PAPER.stroke((120, line - 73), (154, line - 57)), town[0])
    pixel.rect(img, 153, line - 58, 1, 22, town[0])
    for x, y in ((52, 78), (97, 86)):
        glow(img, [(x + 1, y + 2, 12, 0.8)], AIR["gold"], 0.4, YY < line)
        pixel.rect(img, x, y, 3, 4, PAPERS["gold"][2])
    # The sea, grey and quite calm.
    mirror(img, line, H, [(line, DAWN[4], 0.36), (114, DAWN[3], 0.46), (128, DAWN[2], 0.56), (156, mix(DAWN[1], DAWN[2], 0.5), 0.64), (196, DAWN[1], 0.7)], 1.3, 0.9)
    ripples(img, rng, YY > line, line + 1, H, 170)
    ripples(img, rng, (YY > line + 2) & (np.abs(XX - 324) > 34), line + 3, H, 150, DAWN[5], 0.3)
    ripples(img, rng, YY > line + 8, line + 10, H, 90, DAWN[0], 0.24)
    for _ in range(120):  # the light comes over it
        y = int(line + 1 + 46 * steady.power(rng.random(), 1.6))
        n = 2 + int((y - line) * 0.24)
        x = int(436 + rng.normal(0, 1) * (16 + (y - line) * 0.9))
        if x > 356 or y < 128 and x > 330:  # none of it near the boy
            pixel.rect(img, x, y, n, 1, DAWN[6] if rng.random() < 0.6 else DAWN[5])
    # The pier goes out to the left of us.
    end, near = 150, (H - line)
    left = vx + (18 - vx) * (YY + 0.5 - line) / near
    right = vx + (330 - vx) * (YY + 0.5 - line) / near
    wood = ["#2c2f3e", "#4c4a55", "#696269", "#857a79", "#ab9d92"]
    # Its piles stand in the water, and there again upside down.
    for k, z in enumerate((1.0, 0.78, 0.6, 0.47, 0.375, 0.33)):
        y = line + near * z
        x, high, wide = vx + (330 - vx) * z, 74 * z, max(round(11 * z), 3)
        pixel.rect(img, round(x - wide), round(y), wide, round(high), wood[0])
        pixel.rect(img, round(x - wide) + 1, round(y), max(wide - 2, 1), round(high), wood[1])
        pixel.rect(img, round(x) - 2, round(y), 1, round(high), wood[2])
        dark = (XX >= x - wide) & (XX < x) & (YY >= y + high) & (YY < y + high * 1.9) & (steady.sin(YY * 1.3 + k) > -0.5)
        wash(img, dark, wood[0], 0.55)
    side = (XX >= right) & (XX < vx + (330 - vx) * (YY + 0.5 - line) / near / 1.16) & (YY >= end)
    top = (XX + 0.5 >= left) & (XX + 0.5 < right) & (YY >= end)
    beam = pixel.new(W, H)[..., 3] > 0
    for k in range(1, 15):
        beam |= pixel.shift(top, 0, k) & (YY < end + 3 + (YY - end) * 0.17 + 3)
    beam = (beam | side) & ~top & (XX > left)
    pixel.paint(img, beam, wood[1])
    pixel.paint(img, beam & ~pixel.shift(beam, 0, -2), wood[0])
    pixel.paint(img, top, wood[2])
    z = near / np.maximum(YY + 0.5 - line, 0.5)
    plank = np.floor(z * 13).astype(int)
    pick = (plank * 7) % 5
    pixel.paint(img, top & (pick == 1), mix(wood[2], wood[1], 0.35))
    pixel.paint(img, top & (pick == 3), mix(wood[2], wood[3], 0.45))
    across = (XX - vx) * z / 60.0
    grain = noise(rng, across * 3 + plank * 5, z * 30)
    pixel.paint(img, top & (grain > 0.5), mix(wood[2], wood[1], 0.3))
    pixel.paint(img, top & (grain < -0.55), mix(wood[2], wood[3], 0.6))
    gap = plank != np.roll(plank, -1, axis=0)
    pixel.paint(img, top & np.roll(gap, 1, axis=0) & (YY > 164), wood[3])
    pixel.paint(img, top & gap, wood[0])
    wet = noise(rng, across * 1.7 + 11, z * 5.0 + 3) + 0.3 * noise(rng, across * 5.0, z * 12.0)
    pixel.paint(img, top & (wet > 0.3), mix(wood[1], wood[2], 0.45))
    pool = top & (wet > 0.62) & (YY > end + 6)  # rain still lies on it
    pixel.paint(img, pool, mix(DAWN[2], wood[2], 0.35))
    pixel.paint(img, pool & (wet > 0.74), DAWN[3])
    pixel.paint(img, pool & (wet > 0.86) & (np.floor(YY / 2.0 + XX / 23.0) % 3 > 0), DAWN[4])
    pixel.paint(img, pool & ~pixel.shift(pool, 0, 1), wood[1])
    pixel.paint(img, top & (XX + 0.5 > right - 1 - (YY - end) * 0.02), wood[4])
    pixel.paint(img, top & (YY == end), wood[4])
    # Bollards, a rope that holds nothing, and a lamp that has burned the whole night.
    for z_, edge in ((0.98, 18), (0.62, 18), (0.42, 18), (0.44, 330)):
        x, foot, r = vx + (edge - vx) * z_, line + near * z_, 13 * z_
        x += r * 1.2 if edge == 18 else -r * 1.2
        body = (np.abs(XX + 0.5 - x) < r * 0.62) & (YY < foot) & (YY > foot - r * 1.9)
        cap = ((XX + 0.5 - x) / (r * 0.95)) ** 2 + ((YY + 0.5 - foot + r * 1.9) / (r * 0.5)) ** 2 < 1
        solid(img, body, wood[:4], 1 + int(z_ > 0.5))
        solid(img, cap, wood[:3] + [wood[4]], 1 + int(z_ > 0.5))
    rope(img, hang((vx + (18 - vx) * 0.62 + 10, line + near * 0.62 - 8), (vx + (18 - vx) * 0.42 + 6, line + near * 0.42 - 6), 9), ("#8d8374", wood[0]))
    lx, ly = 264, end + 4
    pixel.rect(img, lx - 1, ly - 46, 4, 47, wood[0])
    pixel.rect(img, lx, ly - 45, 2, 45, wood[2])
    pixel.rect(img, lx, ly - 45, 14, 2, wood[0])
    pixel.rect(img, lx + 1, ly - 45, 12, 1, wood[3])
    glow(img, [(lx + 11.5, ly - 36, 26, 0.9)], AIR["gold"], 0.36)
    pixel.grid(img, lx + 8, ly - 43, "..kk...\n.kkkkk.\nkgyyygk\nkgywygk\nkgyoygk\nkgoeogk\n.kkkkk.\n..kkk..", {"k": wood[0], "g": "#c9a878", "y": "#ffd37a", "w": "#fffbe8", "o": "#d98c3c", "e": "#8a4a24"})
    # The boy.
    hair, wool = RAMP["hair_ink"], ["#4a2f3c", "#7d4a48", "#a9684f", "#d79a6c", "#f0c48e"]
    bx, by = 308, end + 5
    wash(img, top & (((XX - bx + 6) / 17.0) ** 2 + ((YY - by) / 3.4) ** 2 < 1), wood[0], 0.6)
    pixel.grid(img, bx - 8, by - 23, BOY.strip("\n"), {"k": "#1c1a28", "h": hair[1], "H": hair[2], "d": wool[1], "r": wool[2], "l": "#d9c3a0", "w": wool[4]})
    head = np.zeros((H, W), bool)
    head[by - 23:by - 14, bx - 8:bx + 9] = True
    pixel.paint(img, head & (img[..., :3] == np.array(pixel.rgb(wool[1]))).all(axis=2), hair[0])
    pixel.grid(img, bx + 13, by - 4, ".www.\nwcccwk\nwwwwkk\nbwwbk.\n.bbb..", {"w": "#c9c6b8", "c": "#8a6a58", "b": "#77879a", "k": "#56657b"})  # a mug that somebody has brought him, cold by now
    # One gull has come back. It stands on a pile and does not mind him.
    pixel.grid(img, 343, end - 5, "..ww....\n.wkw....\nowwwww..\n..wwggg.\n..wwwggk\n...ww...\n...o....", {"w": "#efeae0", "g": "#77879a", "k": "#29334a", "o": "#d98c3c"})
    return img


# Lantern Night ---------------------------------------------------------------------------------------

NIGHT_LINE = 156  # where the lagoon begins
KINDS = ("gold", "gold", "pink", "gold", "gold", "violet", "gold", "blue", "gold", "green")


def paper_window(img: np.ndarray, x: int, y: int, w: int, h: int, red: bool, kind: str = "gold") -> None:
    """Paper in a frame of driftwood. On the red night there is no light behind it any more."""
    c = PAPERS[kind] if not red else [RED[1], RED[2], RED[3], RED[4], RED[4]]
    pixel.rect(img, x, y, w, h, c[2])
    pixel.rect(img, x, y + h - max(h // 3, 1), w, max(h // 3, 1), c[3])
    if w > 3 and h > 4:
        pixel.rect(img, x + w // 2 - 1, y + h // 2, 2, 2, c[4])


def house_raft(img: np.ndarray, rng: np.random.Generator, x: int, w: int, foot: int, tall: int, cloth: list[str], wood: list[str], red: bool) -> None:
    """A raft with a house on it: walls of driftwood, a sail as its roof, people on the edge."""
    wall = 9 + int(w > 26) * 3
    pixel.rect(img, x - 3, foot - 2, w + 6, 3, wood[1])
    pixel.rect(img, x - 3, foot - 2, w + 6, 1, wood[4])
    pixel.rect(img, x + 2, foot - wall - 2, w - 4, wall, wood[1])
    for k in range(x + 2, x + w - 3, 4):
        pixel.rect(img, k, foot - wall - 2, 1, wall, wood[0])
    wx = x + 4
    while wx < x + w - 6:
        n = int(rng.integers(3, 6))
        if rng.random() < 0.78:
            paper_window(img, wx, foot - wall + 1, n, wall - 4, red, ("gold", "gold", "pink")[int(rng.integers(0, 3))])
        wx += n + int(rng.integers(2, 4))
    sail_roof(img, x - 1, x + w + 1, foot - wall - 1, (x + w * rng.uniform(0.36, 0.6), foot - wall - tall), cloth, 2)


def lantern_house(img: np.ndarray, cx: int, foot: int, cloth: list[str], wood: list[str], red: bool) -> tuple[int, int]:
    """The house of the village where the lanterns are made: three storeys of paper under sails. Returns its top."""
    pixel.rect(img, cx - 36, foot - 3, 73, 4, wood[1])
    pixel.rect(img, cx - 36, foot - 3, 73, 1, wood[4])
    y = foot - 3
    for half, tall, n in ((28, 17, 9), (20, 13, 6), (12, 10, 4)):
        pixel.rect(img, cx - half, y - tall, half * 2 + 1, tall, wood[0])
        pixel.rect(img, cx - half, y - tall, 1, tall, wood[3])
        wide = (half * 2 - 1) // n
        for k in range(n):
            paper_window(img, cx - (wide * n) // 2 + k * wide + 1, y - tall + 4, wide - 1, tall - 6, red)
        if half == 28:  # the door stands open
            paper_window(img, cx - 5, y - 12, 11, 12, red)
            if not red:
                pixel.rect(img, cx - 3, y - 10, 7, 10, PAPERS["gold"][4])
        y -= tall
        sail_roof(img, cx - half - 5, cx + half + 6, y + 3, (cx + 0.5, y - (4 if half > 12 else 17)), cloth, 2)
        y -= 2
    pixel.rect(img, cx, y - 24, 1, 11, wood[2])
    return cx, y - 24


def small_person(img: np.ndarray, x: int, foot: int, tone: str, kind: str, arms: bool) -> None:
    """Somebody on the edge of a raft, as high as a thumbnail."""
    pixel.rect(img, x, foot - 5, 2, 5, tone)
    pixel.rect(img, x, foot - 7, 2, 2, mix(tone, "#e0a890", 0.35))
    if arms:
        pixel.put(img, x - 1, foot - 7, tone)
        pixel.put(img, x + 2, foot - 7, tone)
        lantern(img, x + 1, foot - 10, 3, kind)


NEAR = [(192, 50, 7, "gold"), (441, 44, 7, "pink"), (396, 82, 6, "gold"), (232, 86, 6, "violet"), (116, 34, 7, "blue"), (548, 58, 8, "gold"), (58, 84, 8, "gold"), (604, 24, 7, "green"),
        (166, 106, 5, "pink"), (472, 98, 5, "gold"), (340, 22, 7, "gold"), (276, 40, 6, "green"), (372, 48, 5, "blue"), (500, 20, 6, "gold"), (20, 30, 6, "pink")]


def rising(rng: np.random.Generator) -> list[tuple[float, float, int, str]]:
    """Where the lanterns are. They leave the village as a cloud, and the wind of the height draws them into long arms.
    The farther they are along, the nearer they are to us."""
    out: list[tuple[float, float, int, str]] = list(NEAR)
    for size, count, apart in ((5, 26, 21), (4, 60, 13), (3, 130, 8), (2, 230, 4), (1, 170, 2)):
        done = tries = 0
        while done < count and tries < count * 30:
            tries += 1
            t = float(steady.power(rng.random(), 0.62 + 0.13 * size - 0.1 * int(size > 3)))
            way = (-1, 1, 0, -1, 1)[int(rng.integers(0, 5))]
            x = 314 + way * (14 + 40 * t + 240 * t * t) + (24 * float(steady.sin(t * 5.0)) if way == 0 else 0) + rng.normal(0, 1) * (12 + 34 * t)
            y = 134 - 132 * t + (12 * t * t if way < 0 else 0) + rng.normal(0, 1) * (7 + 10 * t)
            kind = KINDS[int(rng.integers(0, len(KINDS)))]
            if not -4 < y < 142 or y > 70 and abs(x - 312) < 12 + (y - 70) * 0.45:  # the house itself stays free
                continue
            if any(abs(x - a) < apart * 0.8 + s and abs(y - b) < apart + s for a, b, s, _ in out if s >= min(size, 3)):
                continue
            out.append((x, y, size, kind))
            done += 1
    return sorted(out, key=lambda one: one[2])


def black_ship(img: np.ndarray, x: int, line: int) -> None:
    """The Iron Vow at the edge of the sea: very straight, quite dark, one lamp."""
    tone = RED[0]
    pixel.paint(img, pixel.poly(W, H, [(x - 22, line - 6), (x + 18, line - 6), (x + 21, line - 9), (x + 17, line + 1), (x - 19, line + 1)]), tone)
    pixel.rect(img, x - 22, line - 10, 8, 5, tone)
    for dx, tall in ((-9, 27), (3, 32), (13, 25)):
        pixel.rect(img, x + dx, line - tall, 1, tall - 5, tone)
        for k in range(8, tall - 2, 4):
            pixel.rect(img, x + dx - 4, line - k - 3, 9, 3, tone)
    glow(img, [(x - 21, line - 12, 13, 1.0)], AIR["red"], 0.5)
    pixel.rect(img, x - 22, line - 13, 3, 3, PAPERS["red"][2])
    pixel.put(img, x - 21, line - 12, PAPERS["red"][4])


def festival(red: bool) -> np.ndarray:
    """Driftlight from the lagoon, once by the light of all its lanterns and once by a red one. Every part has its
    own dice, so that both pictures place everything alike."""
    img = pixel.new(W, H)
    line, cx = NIGHT_LINE, 312
    night_sky(img, np.random.default_rng(601), line, ((70, 176), (500, -70)), 1000, 40, 0.42, True)
    lights = rising(np.random.default_rng(607))
    air = {kind: AIR["red"] if red else AIR[kind] for kind in KINDS}
    dice = np.random.default_rng(613)
    # The light over the village, and around every lantern that is large enough to have some.
    glow(img, [(cx, line + 6, 190, 1.0)], air["gold"], 0.42, YY < line, 0.6)
    glow(img, [(cx, line - 14, 84, 0.9)], air["pink"], 0.3, YY < line, 0.8)
    for kind in ("violet", "blue", "green", "pink", "gold"):
        glow(img, [(x, y, 6, 0.6) for x, y, size, k in lights if k == kind and size == 3], air[kind], 0.3, YY < line)
        glow(img, [(x, y, 3 * size + 1, 0.85) for x, y, size, k in lights if k == kind and size > 3], air[kind], 0.4, YY < line)
    def draw(some: list[tuple[float, float, int, str]]) -> None:
        for x, y, size, kind in some:
            lantern(img, x, y, size, "red" if red else kind)

    draw([one for one in lights if one[2] < 4])
    # The village. What is farther away has more of the night in it.
    wood = [mix(c, "#5a3a4a", 0.18) for c in TIMBER]
    pink, gold = RAMP["night_cloth_pink"], RAMP["night_cloth_gold"]
    rows = ((line - 5, 13, 0.4, (-104, -82, -61, -42, 40, 60, 80, 100)), (line, 18, 0.0, (-118, -84, -54, 38, 66, 98)))
    poles = []
    for foot, tall, haze, places in rows:
        for k, dx in enumerate(places):
            w = int(dice.integers(16, 21) if haze else dice.integers(22, 29))
            cloth = [mix(c, HAZE[0], haze) for c in ((pink, gold, pink, gold, gold)[(k + int(haze > 0)) % 5])]
            house_raft(img, dice, cx + dx - w // 2, w, foot, tall + int(dice.integers(0, 6)), cloth, [mix(c, HAZE[0], haze) for c in wood], red)
            if not haze:
                poles.append((cx + dx + w // 2 + 3, foot - 34 - int(dice.integers(0, 8))))
    peak = lantern_house(img, cx, line, pink, wood, red)
    poles = sorted([(cx - 134, line - 28)] + poles + [(peak[0], peak[1] + 2)])
    strings = []
    for x, y in poles:
        if x != cx:
            pixel.rect(img, x, y, 2, line - y, wood[2])
    for a, b in zip(poles, poles[1:]):
        strings += garland(img, (a[0] + 1, a[1]), b, 5 + abs(b[0] - a[0]) * 0.07, 7, 3, ("red",) if red else ("gold", "pink", "gold", "blue", "gold", "violet"), wood[1])
    glow(img, [(x, y, 8, 0.7) for x, y, _ in strings], air["gold"], 0.3, (YY < line) & (img[..., 3] > 0))
    for x, y, kind in strings:
        round_lantern(img, round(x), round(y - 1.5), 3, "red" if red else kind)
    for k, x in enumerate((202, 222, 241, 256, 273, 290, 335, 351, 364, 381, 398, 414)):
        small_person(img, x, line - 1, (wood[0], "#3b2c4e", "#2c3558")[k % 3], "red" if red else KINDS[(k * 3 + 2) % 10], k % 3 != 1)
    draw([one for one in lights if one[2] >= 4])
    if red:
        black_ship(img, 459, line)
        bands_of_dark(img, line)
        cut = np.random.default_rng(617)
        for x, y, _ in strings[::3]:
            shine(img, cut, x, line + 2, 9 + (int(x) * 7) % 12, 3, "red", 0.4)
        shine(img, cut, 437, line + 2, 12, 2, "red", 0.5)
    else:
        mirror(img, line, H, [(line, MIRROR[3], 0.06), (170, MIRROR[2], 0.13), (196, MIRROR[2], 0.2), (220, MIRROR[1], 0.3)], 0.55, 1.3)
        soft = np.random.default_rng(617)
        ripples(img, soft, YY > line + 1, line + 2, H, 150)
        ripples(img, soft, YY > line + 8, line + 10, H, 46, GLOW[2], 0.2)
        for x, y, kind in strings[::2]:
            shine(img, soft, x, line + 1, 14 + (int(x) * 7) % 16, 4, kind, 0.5)
        for x in range(cx - 24, cx + 25, 8):
            shine(img, soft, x, line + 1, 44, 5, "gold", 0.55)
    # A boat that has rowed out to see it, with two people and one lantern that is not yet up.
    boat(img, 206, 203, red)
    return img


def bands_of_dark(img: np.ndarray, line: int) -> None:
    """The lagoon when its own light has gone out: flat, and without a single star."""
    bands(img, [mix(RED[2], RED[3], 0.4), RED[2], mix(RED[1], RED[2], 0.4), RED[1], mix(RED[0], RED[1], 0.5), RED[0]], [0, 3, 9, 20, 38, 60], line, H)
    ripples(img, np.random.default_rng(619), YY > line + 2, line + 3, H, 60, RED[3], 0.22)


HER = "...kk....\n..khhk...\n..kkkkk..\n..khhhhk.\n..khhhlk.\n...khhk..\n..kccclk.\n.kcccclkk\n.kcccccck\n.kccccckk\nkcccclk..\nkcccclk.."
HIM = "..kkkkk..\n.khhhhhk.\nkkkkkkkkk\n.klhhhk..\n.klhhhk..\n..khhk...\n.klccck..\nkklccccck\nkcccccck.\nkkcccccck\n..klccccc\n..klccccc"


def boat(img: np.ndarray, x: int, y: int, red: bool) -> None:
    """Two old people who have done this in every year."""
    hull = pixel.poly(W, H, [(x - 21, y - 5), (x + 21, y - 5), (x + 14, y + 4), (x - 13, y + 4)])
    glow(img, [(x + 1, y - 17, 30, 0.9)], AIR["red" if red else "gold"], 0.36)
    if not red:
        for k in range(4):
            wash(img, (np.abs(XX - x) < 16 - k * 3) & (YY >= y + 4 + k * 3) & (YY < y + 6 + k * 3), NIGHT[0], 0.5 - k * 0.1)
    pixel.paint(img, pixel.grow(hull), NIGHT[0])
    pixel.paint(img, hull, TIMBER[1])
    pixel.paint(img, hull & (YY < y - 3), TIMBER[4])
    lamp = PAPERS["red" if red else "gold"][1]
    for dx, coat, hair, rows in ((-16, "#4b3560", "#4a3040", HER), (8, "#2f4a70", "#8d8aa6", HIM)):
        pixel.grid(img, x + dx, y - 16, rows, {"k": NIGHT[0], "h": hair, "c": coat, "l": mix(coat, lamp, 0.6)})
    lantern(img, x + 1, y - 15, 6, "red" if red else "gold")


# The zip-line ----------------------------------------------------------------------------------------

def long_wire(img: np.ndarray, near: tuple[float, float], far: tuple[float, float], wide: float) -> None:
    """A wire that comes from over our heads and grows as thin as a hair."""
    dx, dy = far[0] - near[0], far[1] - near[1]
    long = float(steady.hypot(dx, dy))
    along = ((XX + 0.5 - near[0]) * dx + (YY + 0.5 - near[1]) * dy) / long
    off = ((XX + 0.5 - near[0]) * dy - (YY + 0.5 - near[1]) * dx) / long
    t = np.clip(along / long, 0, 1)
    half = np.maximum(wide * (1 - t) ** 2, 0.55)
    body = (np.abs(off) < half) & (along >= 0) & (along <= long)
    pixel.paint(img, (np.abs(off) < half + 0.9) & (along >= 0) & (along <= long * 0.75), MAST[0])
    pixel.paint(img, body, MAST[3])
    pixel.paint(img, body & (half > 1) & (off > half * 0.2 if dx > 0 else off < -half * 0.2), MAST[5])
    twist = np.floor((1 / np.maximum(1.04 - t, 0.04)) * 9 + off / np.maximum(half, 1)).astype(int) % 2 == 0
    pixel.paint(img, body & twist & (half > 1.4), MAST[2])


def reefs_below(img: np.ndarray, rng: np.random.Generator, line: int) -> None:
    """The lagoon as a gull sees it: rings of pale sand around gardens of coral, and deep blue between them."""
    down = np.maximum(YY + 0.5 - line, 0.5)
    lagoon = RAMP["star_lagoon"]
    bands(img, [HAZE[1], NIGHT[5], mix(NIGHT[4], MIRROR[3], 0.5), mix(MIRROR[2], NIGHT[4], 0.2), MIRROR[2], mix(MIRROR[2], MIRROR[1], 0.5)], [0, 2, 6, 14, 34, 80], line, H)
    u, v = (XX + 0.5 - 320) / down * 2.6 + 30, 190.0 / down * 2.6 + 9
    ring = noise(rng, u, v) + 0.34 * noise(rng, u * 2.7 + 5, v * 2.7) + 0.14 * noise(rng, u * 7 + 2, v * 7)
    ring = ring - 0.55 * np.clip(1.2 - np.abs(XX - 320) / 84.0, 0, 1) * np.clip((YY - 118) / 20.0, 0, 1)  # calm where the rider hangs
    ring = ring + np.where((XX + YY * 2) % 4 == 0, 0.03, 0)
    ring = np.where(down < 22, ring - 0.5 * np.clip((22 - down) / 18.0, 0, 1), ring)  # far away it is only blue
    far = (down > 5) & (YY >= line)
    for least, tone in ((0.06, mix(MIRROR[2], lagoon[1], 0.26)), (0.2, mix(MIRROR[3], lagoon[1], 0.4)), (0.34, mix(MIRROR[4], lagoon[2], 0.45)), (0.5, mix(MIRROR[3], lagoon[1], 0.6)),
                        (0.66, mix(MIRROR[3], RAMP["star_violet"][1], 0.5)), (0.84, mix(MIRROR[3], RAMP["star_coral"][2], 0.42))):
        pixel.paint(img, far & (ring > least), tone)
    pixel.paint(img, far & (ring > 0.4) & (ring < 0.45) & (down > 26), mix(MIRROR[5], lagoon[3], 0.4))
    buds = noise(rng, u * 11, v * 11) > 0.45
    pixel.paint(img, far & (down > 22) & (ring > 0.58) & buds, mix(MIRROR[4], RAMP["star_coral"][3], 0.4))
    for _ in range(150):  # stars in it
        x, y = int(rng.integers(0, W)), int(line + 4 + rng.random() * (H - line - 4))
        pixel.put(img, x, y, STAR[2] if rng.random() < 0.6 else GLOW[2])


def zip_ride() -> np.ndarray:
    """Along the line to the next tower. The sea lies so far below that its coral looks like clouds."""
    rng = np.random.default_rng(631)
    img = pixel.new(W, H)
    vx, line = 320, 96
    night_sky(img, rng, line, ((40, 110), (330, -50)), 900, 30, 0.44)
    reefs_below(img, rng, line)
    for x, y, w in ((132, 150, 9), (166, 128, 6), (452, 138, 7), (520, 176, 12), (78, 190, 13), (246, 112, 4), (404, 114, 4)):  # rafts, and the light they stand in
        glow(img, [(x, y, w * 2.6, 0.9)], AIR["gold"], 0.42, YY > line + 1, 0.6)
        pixel.rect(img, x - w // 2, y, w, max(w // 5, 1), TIMBER[4])
        pixel.paint(img, pixel.poly(W, H, [(x - w * 0.36, y), (x, y - w * 0.8), (x + w * 0.36, y)]), RAMP["night_cloth_pink"][3])
        pixel.rect(img, x + w // 4, y - 1 - w // 8, 1 + w // 8, 1 + w // 8, PAPERS["gold"][4])
    # The row of towers. The one in the middle is where the wire ends.
    for x, foot, top, wide, thin, part in ((214, 104, 62, 9, 3, 0.4), (438, 106, 56, 11, 4, 0.34), (262, 101, 74, 6, 2, 0.52), (388, 101, 72, 6, 2, 0.52)):
        ramp = [mix(c, HAZE[0], part) for c in MAST]
        glow(img, [(x + 0.5, top - 2, 14, 0.9)], AIR["blue"], 0.42)
        mast(img, x, foot, top, wide, thin, ramp, 1.0)
        pixel.rect(img, x - wide // 2 - 1, round(top + (foot - top) * 0.4), wide + 3, 1, TIMBER[4])
        prism_lamp(img, x, top + 1, 4)
    glow(img, [(vx, 40, 40, 0.9)], AIR["blue"], 0.4)
    mast(img, vx, 124, 44, 38, 9, MAST, 1.7, True)
    glow(img, [(vx, 92, 44, 0.9)], AIR["gold"], 0.4)
    for y, half in ((66, 13), (98, 22)):  # its decks, with hammocks and lamps
        pixel.rect(img, vx - half, y, half * 2 + 1, 3, TIMBER[0])
        pixel.rect(img, vx - half, y, half * 2 + 1, 1, TIMBER[5])
        pixel.rect(img, vx - half + 1, y + 1, half * 2 - 1, 1, TIMBER[3])
        for side in (-1, 1):
            pixel.rect(img, vx + side * half, y - 8, 1, 8, TIMBER[3])
            round_lantern(img, vx + side * half, y - 8, 3, "gold")
        rope(img, [(vx - half, y - 4), (vx + half, y - 4)], (TIMBER[3],))
    sail_roof(img, vx - 14, vx + 15, 90, (vx + 0.5, 78), RAMP["night_cloth_pink"], 1)
    prism_lamp(img, vx, 45, 18)
    for side in (-1, 1):
        long_wire(img, (vx + side * 350, -14), (vx + side * 9, 92), 3.6)
    long_wire(img, (vx, -26), (vx + 0.5, 90), 4.4)
    # Lanterns on both side wires, each nearer than the one before it.
    hung = []
    for side in (-1, 1):
        for k, z in enumerate((0.05, 0.085, 0.13, 0.19, 0.27, 0.37, 0.5, 0.66, 0.84)):
            x, y = vx + side * (9 + 341 * z), 92 - 106 * z
            size = min(1 + int(z * 13), 6)
            hung.append((x, y, size, ("gold", "pink", "gold", "blue", "gold", "violet")[(k + (side > 0) * 2) % 6]))
    for kind in ("gold", "pink", "blue", "violet"):
        glow(img, [(x, y + size, 4 * size + 2, 0.8) for x, y, size, k in hung if k == kind], AIR[kind], 0.36)
    for x, y, size, kind in hung:
        if size > 4:
            pixel.rect(img, round(x), round(y), 1, 4, TIMBER[1])
        round_lantern(img, round(x), round(y) + (3 if size > 4 else 1), size, kind)
    # The wind: at the edges everything is already a stroke.
    for _ in range(64):
        a = float(rng.uniform(0, 360)) / 57.29578
        c, s = float(steady.cos(a)), float(steady.sin(a))
        r = float(rng.uniform(190, 330))
        if abs(s) > 0.72 and s > 0 or abs(s * r) > 150:
            continue
        n = int(5 + r / 22)
        pixel.paint(img, PAPER.stroke((vx + c * r, line + s * r), (vx + c * (r + n), line + s * (r + n))), STAR[2] if rng.random() < 0.5 else STAR[1])
    return img


# The path in the sky ---------------------------------------------------------------------------------

def sky_path() -> np.ndarray:
    """All the sky there is. Under it lie both villages, small enough to be covered by a thumb."""
    rng = np.random.default_rng(641)
    img = pixel.new(W, H)
    line = 212
    night_sky(img, rng, line, ((60, 250), (520, -60)), 1500, 52, 0.42, True)
    village, lamps = far_driftlight(rng, 222, line, 44, 0.05)
    glow(img, lamps, AIR["gold"], 0.4, YY < line)
    pixel.over(img, village)
    iron = [mix(c, HAZE[0], 0.2) for c in MAST]
    tips = []
    for x, tall, wide in ((402, 27, 7), (418, 36, 8), (436, 30, 7)):
        glow(img, [(x + 0.5, line - tall, 13, 0.9)], AIR["blue"], 0.42, YY < line)
        mast(img, x, line, line - tall, wide, 2, iron, 1.0)
        for share in (0.34, 0.62):
            deck = round(line - tall * share)
            pixel.rect(img, x - 3, deck, 7, 1, TIMBER[3])
            for k in (-3, 0, 3):
                pixel.put(img, x + k, deck - 1, PAPERS[("gold", "pink", "gold")[k // 3 + 1]][3])
        prism_lamp(img, x, line - tall + 1, 3)
        tips.append((x, line - tall + 3))
    for a, b in zip(tips, tips[1:]):
        rope(img, hang(a, b, 3), (iron[1],))
    mirror(img, line, H, [(line, MIRROR[3], 0.18), (219, MIRROR[2], 0.34), (230, MIRROR[1], 0.44)], 0.6)
    pixel.paint(img, (YY == line) & (XX % 6 < 4) & (np.abs(XX - 222) > 46), HAZE[3])
    ripples(img, rng, YY > line + 1, line + 2, H, 40)
    for x, _, reach, _ in lamps[::3]:
        shine(img, rng, x, line + 1, int(8 + reach * 0.3), 3, "gold", 0.45)
    for x, _ in tips:
        shine(img, rng, x, line + 1, 14, 2, "blue", 0.45)
    return img


SCENES = {"shoals_in_sight": shoals_in_sight, "marigold_pier": marigold_pier, "zip_ride": zip_ride, "sky_path": sky_path}


def main() -> None:
    """Without arguments it draws all of them. A name draws only that one, while working on it."""
    done = {name: few_colors(SCENES[name]()) for name in SCENES if not sys.argv[1:] or name in sys.argv[1:]}
    if not sys.argv[1:] or "lantern_night" in sys.argv[1:]:  # both share their colors, so that what is alike stays alike
        both = few_colors(np.concatenate([festival(False), festival(True)]))
        done |= {"lantern_night": both[:H], "lantern_night_red": both[H:]}
    for name, img in done.items():
        pixel.save(img, f"story/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
