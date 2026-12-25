"""Draws the battle backgrounds of Port Brass outside the city, 640x240: the Long Spit and Copperback Hills.

The horizon lies near y = 92, the ground starts at y = 120 and is pale and calm from y = 140 to 225.
What stands at its far edge are the objects of the maps, a little faded. Enemies stand on the left, in
front of the bandits' toll and the bare rock; on the right is what is worth saving.
"""

from __future__ import annotations

import math
import sys

import numpy as np

import make_tiles_port_brass as port
import palette
import pixel
import steady
from make_backgrounds import CLOUD, GROUND_Y, SEA_Y, XX, YY, noise
from make_backgrounds_cay import dashes, depth, patches, pebbles, tufts
from scenery import H, W, bands, bushes, cumulus, ridge, under

RAMP, mix = palette.RAMPS, palette.mix
SKY = ["#5a9fcb", "#74b2d4", "#93c5da", "#b4d8df", "#d2e5da", "#eeeccd", "#faebc2"]
SKY_AT = [0, 22, 41, 56, 69, 80, 87]
HAZE = "#cfe0d8"
SEA = [mix(RAMP["harbor_deep"][3], SKY[5], 0.40), mix(RAMP["harbor_deep"][3], RAMP["harbor_deep"][2], 0.35), RAMP["harbor_deep"][2], mix(RAMP["harbor_deep"][2], RAMP["harbor_shallow"][1], 0.6)]


def far(ramp: str, part: float) -> list[str]:
    return [mix(c, HAZE, part) for c in RAMP[ramp]]


def place(img: np.ndarray, picture: np.ndarray, x: int, foot: int, part: float = 0.0) -> None:
    """An object of the maps with its middle at `x` and its foot at `foot`, faded a little by the air."""
    out = picture.copy()
    flat = out.reshape(-1, 4)
    # The sand that has blown against it on the maps would lie on this ground like a mat.
    for color in RAMP["gold_sand"][2:4]:
        flat[(flat[:, :3] == pixel.rgb(color)).all(axis=1)] = 0
    if part:
        solid = flat[:, 3] == 255
        for color in np.unique(flat[solid][:, :3], axis=0):
            same = solid & (flat[:, :3] == color).all(axis=1)
            flat[same, :3] = pixel.rgb(mix("#%02x%02x%02x" % tuple(int(c) for c in color), HAZE, part))
    pixel.over(img, out, x - out.shape[1] // 2, foot - out.shape[0])


def air(img: np.ndarray, rng: np.random.Generator, clouds: list[tuple[int, int, int, int]]) -> None:
    """Sky, clouds and the sea in front of them."""
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    for cx, base, w, h in clouds:
        cumulus(img, rng, cx, base, w, h, CLOUD)
    bands(img, SEA, [0, 4, 10, 18], SEA_Y, GROUND_Y + 12)
    pixel.paint(img, (YY == SEA_Y) & (XX % 5 < 3), SKY[5])
    for y in range(SEA_Y + 2, GROUND_Y + 4):
        level = sum(y - SEA_Y >= s for s in (0, 4, 10, 18)) - 1
        for _ in range(9):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 6 + (y - SEA_Y) // 2))
            pixel.rect(img, x, y, n, 1, SEA[max(level - 1, 0)] if rng.random() < 0.65 else SEA[min(level + 1, 3)])


def sail_boat(img: np.ndarray, x: int, y: int, ramp: str) -> None:
    c = far(ramp, 0.25)
    pixel.grid(img, x - 5, y - 12, "....a......\n....ab.....\n...aab.....\n...aabb....\n..aaabb....\n..aaabbb...\n.aaaabbbb..\n.aaaabbbb..\n....m......\nhhhhhhhhhhh\n.hhhhhhhhh.\nw.www.wwww.",
               {"a": c[3], "b": c[2], "m": "#6b5560", "h": mix(RAMP["wood"][1], HAZE, 0.25), "w": SKY[5]})


# The Long Spit -------------------------------------------------------------------------------------

def brass_quay(img: np.ndarray, rng: np.random.Generator) -> None:
    """The city across the bay: painted houses one above another inside the horseshoe of hills, and the
    bell tower over them."""
    line = ridge([(396, 95), (424, 84), (456, 70), (490, 60), (530, 53), (570, 47), (610, 42), (639, 44)], 1.0, rng)
    land = under(line, SEA_Y + 3)
    grass, rock, leaf = far("dry_grass", 0.42), far("copper_rock", 0.42), far("macchia", 0.42)
    value = 0.5 - (YY - line[None, :]) / 30 + 0.5 * noise(rng, XX / 26.0, YY / 7.0)
    patches(img, land, value, [grass[1], grass[2], grass[3]], [-0.35, 0.35])
    pixel.paint(img, land & (YY - line[None, :] > 7) & (noise(rng, XX / 9.0 + 5, YY / 5.0) > 0.42), rock[2])
    bushes(img, land, line, rng, leaf[:4], 60, (1.8, 3.6))
    walls = [far(n, 0.26) for n in ("limewash", "limewash", "coral_gold", "paint_teal", "cream", "coral_pink", "signal")]
    roof = [far("rusty", 0.22), far("roof", 0.22)] if "roof" in RAMP else [far("rusty", 0.22)]
    dark = mix("#3a4460", HAZE, 0.25)
    for k in range(6):
        foot = 52 + k * 8 + (k > 3)
        x = 404 + int(rng.integers(0, 6))
        while x < W:
            w, h = int(rng.integers(6, 11)), int(rng.integers(6, 10))
            if line[min(x + w, W - 1)] < foot - h + 1 and line[x] < foot - h + 3:
                c, r = walls[int(rng.integers(0, len(walls)))], roof[int(rng.integers(0, len(roof)))]
                pixel.rect(img, x, foot - h, w, h, c[2])
                pixel.rect(img, x, foot - h, 1, h, c[3])
                pixel.rect(img, x + w - 2, foot - h, 2, h, c[1])
                pixel.rect(img, x - 1, foot - h - 2, w + 1, 2, r[2])
                pixel.rect(img, x - 1, foot - h - 2, w // 2, 1, r[3])
                for wx in range(x + 2, x + w - 2, 3):
                    pixel.rect(img, wx, foot - h + 2, 1, 2, dark)
                    if h > 7:
                        pixel.rect(img, wx, foot - h + 5, 1, 2, dark)
            x += w + int(rng.integers(0, 4))
    # The bell tower.
    stone, brass, teal = far("limewash", 0.16), far("brass", 0.16), far("verdigris", 0.16)
    x, foot, top = 536, 78, 26
    pixel.rect(img, x, top, 13, foot - top, stone[2])
    pixel.rect(img, x, top, 2, foot - top, stone[3])
    pixel.rect(img, x + 9, top, 4, foot - top, stone[1])
    for y in (top, top + 15, top + 30):
        pixel.rect(img, x - 1, y, 15, 2, stone[3])
        pixel.rect(img, x - 1, y + 2, 15, 1, stone[0])
    pixel.rect(img, x + 4, top + 4, 5, 9, dark)
    pixel.paint(img, pixel.disc(W, H, x + 6.5, top + 5, 2.2), stone[2])
    pixel.grid(img, x + 4, top + 6, ".bB..\n.bBb.\nbbBbb", {"b": brass[2], "B": brass[3]})
    pixel.paint(img, pixel.disc(W, H, x + 6.5, top + 23, 4.2), brass[2])
    pixel.paint(img, pixel.disc(W, H, x + 6.5, top + 23, 3.2), stone[3])
    pixel.rect(img, x + 6, top + 21, 1, 3, dark)
    pixel.rect(img, x + 6, top + 23, 3, 1, dark)
    for i in range(9):
        half = round(7 * steady.cos(i / 9 * math.pi / 2))
        pixel.rect(img, x + 6 - half, top - 1 - i, half * 2 + 1, 1, teal[2])
        pixel.rect(img, x + 6 - half, top - 1 - i, half, 1, teal[3])
    pixel.rect(img, x + 6, top - 14, 1, 5, brass[2])
    # Quay wall and the masts in front of it.
    pixel.rect(img, 418, SEA_Y + 1, W - 418, 3, stone[1])
    pixel.rect(img, 418, SEA_Y + 1, W - 418, 1, stone[3])
    for mx in (438, 447, 470, 503, 512, 566, 590, 598, 622):
        tall = 11 + mx * 7 % 9
        pixel.rect(img, mx, SEA_Y + 2 - tall, 1, tall, mix("#5b4350", HAZE, 0.2))
        pixel.rect(img, mx - 3, SEA_Y + 5 - tall, 7, 1, mix("#5b4350", HAZE, 0.2))
        pixel.rect(img, mx - 5, SEA_Y + 2, 11, 2, mix(RAMP["wood"][1], HAZE, 0.2))


def port_brass_spit() -> np.ndarray:
    """The sand road between the city and Gullrest, with the largest wreck in the middle."""
    rng = np.random.default_rng(71)
    img = pixel.new(W, H)
    air(img, rng, [(96, 54, 150, 38), (268, 34, 92, 24), (404, 32, 112, 27), (612, 28, 120, 28)])
    brass_quay(img, rng)
    sail_boat(img, 176, 101, "sailcloth")
    sail_boat(img, 398, 104, "coral_gold")
    # Sand, wet where the sea runs up.
    r = RAMP["gold_sand"]
    near, u, v = depth()
    shore = GROUND_Y - 4 + np.round(2.0 * steady.sin(XX / 31.0) + 1.3 * steady.sin(XX / 13.0 + 2))
    beach = YY >= shore
    rough = noise(rng, u * 1.2 + 4, v * 2.1 + 8)
    patches(img, beach, rough - 0.25 * near, [mix(r[2], r[3], 0.45), mix(r[2], r[3], 0.75), r[3], mix(r[3], r[4], 0.55)], [-0.62, -0.28, 0.42])
    pixel.paint(img, beach & (YY < shore + 3), RAMP["gold_wet"][3])
    pixel.paint(img, beach & (YY < shore + 1), RAMP["harbor_shallow"][4])
    pixel.paint(img, (YY < shore) & (YY >= shore - 3), RAMP["harbor_shallow"][2])
    pixel.paint(img, (YY < shore) & (YY >= shore - 1) & (XX % 11 < 8), RAMP["harbor_shallow"][3])
    dashes(img, beach & (YY > shore + 5), rng, [mix(r[2], r[3], 0.5), r[4]], 170, (3, 11))
    # The toll of the bandits on the left, the wreck in the middle, ribs and a palm on the right.
    place(img, port.wreck_big(), 318, 130, 0.10)
    place(img, port.tent("red", True), 42, 128, 0.08)
    place(img, port.toll_bar(True), 104, 131, 0.05)
    place(img, port.toll_sign(), 148, 131, 0.05)
    place(img, port.crates(), 12, 133, 0.04)
    place(img, port.barrels(), 200, 128, 0.08)
    place(img, port.wreck_ribs(), 452, 131, 0.10)
    place(img, port.palm(0), 516, 128, 0.08)
    place(img, port.palm(2), 604, 132, 0.03)
    place(img, port.driftwood(1), 560, 133, 0.05)
    corner = beach & ((steady.hypot(XX / 1.7, YY - 252) < 62) | (steady.hypot((XX - W) / 1.7, YY - 252) < 62))
    edge = beach & (YY < 137) & ((abs(XX - 180) < 14) | (abs(XX - 396) < 18) | (abs(XX - 488) < 12) | (abs(XX - 626) < 14))
    grass = [RAMP["straw"][0], RAMP["straw"][1], RAMP["dry_grass"][2], RAMP["straw"][3], RAMP["straw"][4]]
    tufts(img, corner, rng, grass, 330, (4, 15))
    tufts(img, edge, rng, grass, 260, (4, 10))
    pebbles(img, beach & (YY > 134), rng, RAMP["bleached"], 26)
    return img


# Copperback Hills ----------------------------------------------------------------------------------

def terraces(img: np.ndarray, rng: np.random.Generator) -> None:
    """The bare side of the hills: beds of copper rock with green streaks, one step behind another."""
    for part, points, foot in ((0.30, [(0, 40), (60, 42), (118, 50), (150, 62), (176, 80), (196, 98)], 104),
                               (0.12, [(0, 74), (54, 76), (92, 82), (118, 92), (136, 108), (146, 122)], GROUND_Y + 6)):
        line = ridge(points, 1.0, rng)
        line[int(points[-1][0]):] = H * 2
        land = under(line, foot)
        r, g, v = far("copper_rock", part), far("dry_grass", part), far("verdigris", part)
        below = YY - line[None, :]
        bed = (YY + np.round(2 * steady.sin(XX / 23.0) + noise(rng, XX / 15.0, YY / 40.0) * 2)).astype(int)
        step = bed % 9
        level = noise(rng, XX / 22.0, bed // 9 * 1.7)
        pixel.paint(img, land, r[2])
        pixel.paint(img, land & (level > 0.25), mix(r[2], r[3], 0.6))
        pixel.paint(img, land & (level < -0.35), mix(r[2], r[1], 0.45))
        pixel.paint(img, land & (step < 2), r[3])
        pixel.paint(img, land & (step == 0) & (level > -0.2), r[4])
        pixel.paint(img, land & (step == 8), r[1])
        crack = (XX + bed // 9 * 17) % 29
        pixel.paint(img, land & (crack == 0) & (step > 1), r[1])
        pixel.paint(img, land & (crack == 1) & (step > 1), r[3])
        streak = land & (noise(rng, XX / 3.0, YY / 60.0) > 0.62) & (below > 9)
        pixel.paint(img, streak & (YY % 7 < 5), v[3])
        turf = land & (below < 5 + np.round(1.5 * steady.sin(XX / 7.0)))
        pixel.paint(img, turf, g[2])
        pixel.paint(img, turf & (below < 2), g[3])
        bushes(img, land & (below < 9), line, rng, far("macchia", part)[:4], 26, (2.4, 5.0))


def mistwood(img: np.ndarray, rng: np.random.Generator) -> None:
    """Mistwood Isle on a clear day, with a belt of mist around its foot."""
    leaf = [mix(c, SKY[4], 0.55) for c in RAMP["leaf"][:4]]
    line = ridge([(196, 92), (224, 84), (246, 72), (262, 66), (280, 70), (300, 60), (322, 55), (344, 62), (370, 76), (400, 86), (430, 92)], 0.9, rng)
    line[:196] = H * 2
    line[431:] = H * 2
    land = under(line, SEA_Y)
    slope = np.gradient(line)[None, :]
    pixel.paint(img, land, leaf[1])
    pixel.paint(img, land & (slope < 0), mix(leaf[1], leaf[2], 0.7))
    pixel.paint(img, land & (YY - line[None, :] < 2) & (slope < 0.3), leaf[3])
    mist = [SKY[5], SKY[4]]
    for x, y, n in ((204, 86, 70), (236, 82, 54), (300, 84, 96), (340, 80, 40), (262, 88, 150), (190, 90, 120), (330, 89, 110)):
        pixel.rect(img, x, y, n, 2, mist[(x + y) % 2])
        pixel.rect(img, x + 6, y - 1, n - 16, 1, mist[0])


def port_brass_hills() -> np.ndarray:
    """The lookout over the harbor: the old gun in the middle, the orchards on the right."""
    rng = np.random.default_rng(83)
    img = pixel.new(W, H)
    air(img, rng, [(250, 38, 120, 26), (424, 56, 124, 28), (560, 34, 130, 30), (84, 30, 130, 28)])
    mistwood(img, rng)
    sail_boat(img, 208, 108, "sailcloth")
    sail_boat(img, 396, 102, "signal")
    terraces(img, rng)
    # The orchard hill.
    g = RAMP["dry_grass"]
    near_grass = [mix(c, HAZE, 0.16) for c in g]
    line = ridge([(418, 122), (446, 108), (480, 96), (520, 87), (570, 80), (610, 78), (639, 80)], 0.6, rng)
    line[:418] = H * 2
    hill = under(line, GROUND_Y + 8)
    value = 0.6 - (YY - line[None, :]) / 34 + 0.5 * noise(rng, XX / 30.0, YY / 8.0)
    patches(img, hill, value, [near_grass[1], mix(near_grass[1], near_grass[2], 0.6), near_grass[2], near_grass[3]], [-0.4, 0.05, 0.6])
    leaf = [mix(c, HAZE, 0.22) for c in RAMP["orange_leaf"]]
    fruit = mix(RAMP["amber"][2], HAZE, 0.12)
    for k in range(4):
        for x in range(470 + k * 11, W + 8, 17 + k):
            y = int(line[min(x, W - 1)]) + 5 + k * 8
            if y > GROUND_Y - 4:
                continue
            size = 4.4 + k * 0.7
            for shade, dx, dy, part in ((0, 0.6, 0.8, 1), (1, 0, 0, 1), (2, -0.8, -0.9, 0.72), (3, -1.4, -1.8, 0.36)):
                pixel.paint(img, pixel.disc(W, H, x + dx, y - size + dy, size * part), leaf[shade])
            pixel.rect(img, x - 1, y, 2, 3, mix(RAMP["limewash"][2], HAZE, 0.2))
            for dx, dy in ((-2, -3), (2, -5), (1, -1)):
                pixel.put(img, x + dx, y + dy - 1, fruit)
    # Dry grass, and red earth where people stop to look at the sea.
    near, u, v = depth()
    brink = GROUND_Y - 1 + np.round(1.4 * steady.sin(XX / 17.0) + 1.1 * steady.sin(XX / 7.0 + 1))
    turf = YY >= brink
    rough = noise(rng, u * 1.3 + 14, v * 2.2 + 5)
    patches(img, turf, rough + near * 0.25, [mix(g[1], g[2], 0.55), mix(g[2], g[1], 0.15), mix(g[2], g[3], 0.35), g[3]], [-0.55, -0.05, 0.55])
    rim = RAMP["copper_rock"]
    pixel.paint(img, turf & (YY < brink + 1), g[4])
    pixel.paint(img, (YY < brink) & (YY >= brink - 2) & (XX > 146) & (XX < 440), rim[2])
    pixel.paint(img, (YY == brink - 3) & (XX > 146) & (XX < 440) & (XX % 13 < 9), rim[1])
    e = RAMP["red_earth"]
    t = np.clip((YY - 122) / 118.0, 0, 1)
    edge = 96 + 230 * steady.power(t, 0.8) - abs(XX - 322) + (6 + 22 * t) * noise(rng, u * 2.0 + 21, v * 2.8 + 11)
    path = turf & (edge > 0) & (YY > 123)
    pale = [mix(c, RAMP["gold_sand"][3], 0.42) for c in e]
    patches(img, path, rough * 0.9, [mix(pale[2], pale[1], 0.25), pale[2], mix(pale[2], pale[3], 0.6), pale[3]], [-0.55, -0.1, 0.5])
    pixel.paint(img, path & (edge < 2.5) & ((XX + YY) % 3 > 0), pale[1])
    dashes(img, path, rng, [mix(pale[2], pale[1], 0.35), mix(pale[3], "#ffffff", 0.2)], 130, (3, 11), 126)
    dashes(img, turf & ~path, rng, [g[1], g[4]], 110, (2, 7))
    # The gun between two pieces of the old wall.
    for x in (238, 402):
        place(img, port.parapet(), x, 129, 0.06)
    pixel.rect(img, 262, 126, 116, 7, mix(RAMP["limewash"][1], HAZE, 0.1))
    pixel.rect(img, 262, 126, 116, 2, mix(RAMP["limewash"][3], HAZE, 0.1))
    pixel.rect(img, 262, 132, 116, 1, mix(RAMP["rock"][0], HAZE, 0.1))
    for x in range(278, 378, 17):
        pixel.rect(img, x, 128, 1, 4, mix(RAMP["rock"][1], HAZE, 0.1))
    place(img, port.cannon(), 318, 129, 0.04)
    place(img, port.telescope(), 436, 131, 0.04)
    place(img, port.orchard_hut(), 572, 128, 0.08)
    place(img, port.cypress(), 512, 128, 0.08)
    place(img, port.cypress(), 494, 131, 0.05)
    place(img, port.orange_cart(), 618, 134, 0.04)
    place(img, port.olive_tree(0), 176, 130, 0.08)
    place(img, port.olive_tree(1), 30, 133, 0.05)
    place(img, port.boulder(), 96, 132, 0.05)
    place(img, port.broom(), 134, 130, 0.08)
    grass = [RAMP["straw"][0], RAMP["macchia"][2], g[2], RAMP["straw"][3], RAMP["straw"][4]]
    corner = turf & ((steady.hypot(XX / 1.7, YY - 252) < 64) | (steady.hypot((XX - W) / 1.7, YY - 252) < 64))
    tufts(img, corner, rng, grass, 320, (4, 14))
    tufts(img, turf & ~path & (YY < 142), rng, grass, 150, (3, 7))
    for cx, cy, spread, count in ((58, 214, 26, 9), (590, 216, 28, 10), (226, 136, 10, 4), (468, 138, 12, 5), (92, 228, 20, 5)):
        for i in range(count):
            x, y = int(cx + rng.normal(0, spread)), int(cy + rng.normal(0, spread * 0.2))
            c = RAMP["red"] if i % 4 else RAMP["signal"]
            pixel.rect(img, x, min(y + 1, H - 1), 1, 5, RAMP["macchia"][1])
            pixel.grid(img, x - 1, y - 1, ".b.\nbcb\n.a.", {"a": c[1], "b": c[2], "c": c[3]})
    pebbles(img, path & (YY > 136), rng, RAMP["copper_rock"], 22)
    return img


SCENES = {"port_brass_spit": port_brass_spit, "port_brass_hills": port_brass_hills}


def main() -> None:
    """Without arguments it draws both. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = SCENES[name]()
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
