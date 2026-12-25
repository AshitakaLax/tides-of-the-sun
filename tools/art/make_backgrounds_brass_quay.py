"""Draws the two battle backgrounds of Brass Quay, 640x240: the quay and a street on the terraces.

As in `make_backgrounds.py` the horizon lies near y = 92, the ground starts at y = 120 and is pale and
calm from y = 140 to 225, and the middle 320 pixels make sense alone. On the terraces the left of the
middle stays free: the game sets the Magpie's three awnings there, with their feet at y 136 to 146.
"""

from __future__ import annotations

import sys

import numpy as np

import city_harbor as harbor
import city_houses as houses
import city_market as market
import city_things as things
import palette
import pixel
import steady
from city_sheet import settle
from make_backgrounds import CLOUD, GROUND_Y, HAZE, SEA_Y, SKY, SKY_AT, XX, YY, noise, open_sea
from scenery import H, W, bands, bushes, cumulus, ridge, under
from townhouses import Town

RAMP, mix = palette.RAMPS, palette.mix
COB, WALL, IRON, BRASS, TIMBER = (RAMP[n] for n in ("cobble", "terrace", "iron", "brass", "timber"))


# Far away ------------------------------------------------------------------------------------------

def hazy(color: str, share: float) -> str:
    return mix(color, HAZE, share)


def faded(img: np.ndarray, share: float) -> np.ndarray:
    """A picture seen through that much summer air."""
    out, air = img.copy(), np.array(pixel.rgb(HAZE), float)
    solid = out[..., 3] > 0
    out[solid, :3] = np.round(out[solid, :3] * (1 - share) + air * share).astype(np.uint8)
    return out


def tiny_house(img: np.ndarray, x: int, foot: int, w: int, h: int, ramp: str, share: float) -> None:
    r, roof = [hazy(c, share) for c in RAMP[ramp]], [hazy(c, share) for c in RAMP["roof"]]
    dark = hazy(RAMP["harbor"][1], share * 0.8)
    pixel.rect(img, x, foot - h, w, h, r[2])
    pixel.rect(img, x, foot - h, 1, h, r[3])
    pixel.rect(img, x + w - 2, foot - h, 2, h, r[1])
    pixel.rect(img, x - 1, foot - h - 1, w + 2, 1, roof[1])
    pixel.rect(img, x - 1, foot - h - 2, w + 2, 1, roof[2])
    pixel.rect(img, x + 1, foot - h - 3, w - 2, 1, roof[3])
    for y in range(foot - h + 2, foot - 2, 4):
        for k in range(x + 2, x + w - 2, 3):
            pixel.rect(img, k, y, 1, 2, dark)


def far_tower(img: np.ndarray, x: int, foot: int, share: float) -> None:
    """The bell tower, which every sailor steers by."""
    w, b, dark = [hazy(c, share) for c in RAMP["wall_white"]], [hazy(c, share) for c in BRASS], hazy(RAMP["harbor"][0], share)
    pixel.rect(img, x - 6, foot - 14, 13, 14, w[3])
    pixel.rect(img, x + 3, foot - 14, 4, 14, w[1])
    pixel.rect(img, x - 4, foot - 44, 9, 30, w[3])
    pixel.rect(img, x + 2, foot - 44, 3, 30, w[1])
    pixel.rect(img, x - 6, foot - 15, 13, 1, w[2])
    pixel.rect(img, x - 5, foot - 45, 11, 1, w[2])
    pixel.rect(img, x - 5, foot - 53, 11, 8, w[3])
    pixel.rect(img, x + 3, foot - 53, 3, 8, w[1])
    for k in (x - 3, x + 1):
        pixel.rect(img, k, foot - 51, 2, 6, dark)
    for i, n in enumerate((11, 11, 9, 7, 3)):
        pixel.rect(img, x - n // 2, foot - 54 - i, n, 1, hazy(RAMP["roof"][2 if i else 1], share))
        pixel.rect(img, x - n // 2, foot - 54 - i, n // 3, 1, hazy(RAMP["roof"][3], share))
    pixel.rect(img, x, foot - 62, 1, 4, b[2])
    pixel.grid(img, x - 2, foot - 40, ".cc.\ncckc\ncckk\n.cc.", {"c": hazy(RAMP["amber"][4], share), "k": dark})


def hillside(img: np.ndarray, rng: np.random.Generator, crest: list[tuple[int, int]], share: float, tower: int | None = None, foot: int = SEA_Y + 6) -> None:
    """A slope of the horseshoe with the painted city on it, row over row, down to its own quay."""
    leaf = [hazy(c, share) for c in RAMP["leaf"][:4]]
    line = ridge(crest, 1.0, rng)
    land = under(line, foot)
    pixel.paint(img, land, leaf[1])
    bushes(img, land, line, rng, leaf, int(land.sum() / 46), (1.8, 4.2))
    colors = ("wall_coral", "wall_cream", "wall_mint", "wall_white", "wall_rose", "wall_cream", "wall_coral")
    for level, y in enumerate(range(int(line.min()) + 14, foot + 1, 11)):
        x = int(rng.integers(0, 9))
        while x < W:
            w, h = int(rng.integers(8, 14)), int(rng.integers(8, 15))
            if y - h - 1 > line[min(x, W - 1)] and y - h - 1 > line[min(x + w, W - 1)] and rng.random() < 0.72:
                tiny_house(img, x, y, w, h, colors[int(rng.integers(0, len(colors)))], share)
            x += w + int(rng.integers(0, 6))
        if tower is not None and y > line[tower] + 16 and level < 9:
            far_tower(img, tower, y, share)
            tower = None
    quay = land & (YY >= foot - 2)
    pixel.paint(img, quay, hazy(WALL[3], share))
    pixel.paint(img, quay & (YY == foot - 1), hazy(WALL[1], share))


# The ground ----------------------------------------------------------------------------------------

def street(img: np.ndarray, rng: np.random.Generator, puddles: list[tuple[int, int, int]]) -> None:
    """Cobbles that grow toward us, pale where people stand. Only some stones have a seam to be seen."""
    # A share of cream makes the stones quiet enough to fight on.
    pale = [mix(COB[1], RAMP["paving"][2], 0.5), mix(COB[2], RAMP["paving"][2], 0.55), mix(COB[3], RAMP["paving"][2], 0.55), mix(COB[4], RAMP["paving"][3], 0.5)]
    pixel.paint(img, YY >= GROUND_Y, pale[1])
    seam, soft = mix(pale[0], pale[1], 0.45), mix(pale[1], pale[2], 0.5)
    rows, y, tall = [], float(GROUND_Y), 2.0
    while y < H:
        rows.append((int(y), max(2, int(tall))))
        y, tall = y + int(tall), tall * 1.075
    for i, (top, high) in enumerate(rows):
        wide = high * 2.3
        x, shift = -wide * rng.random(), 0
        while x < W:
            w = wide * rng.uniform(0.8, 1.25)
            tone = (pale[1], pale[1], pale[1], soft, soft, mix(pale[1], pale[0], 0.22))[int(rng.integers(0, 6))]
            x0, x1 = int(x), int(x + w)
            pixel.rect(img, x0, top, x1 - x0, high, tone)
            if high > 2:
                if rng.random() < 0.65:
                    pixel.rect(img, x1 - 1, top, 1, high - 1, seam)
                if rng.random() < 0.18:
                    pixel.rect(img, x0 + 1, top, max(1, (x1 - x0) // 2), 1, pale[2])
                if rng.random() < 0.05:
                    pixel.rect(img, x0 + 1, top, 2, 1, pale[3])
            x += w
        if high > 2:
            pixel.paint(img, (YY == top + high - 1) & (noise(rng, XX / 11.0, YY * 1.0) > -0.35), seam)
    water = mix(pale[1], RAMP["harbor"][3], 0.34)
    for cx, cy, rx in puddles:
        ry = rx * 0.2
        spot = ((XX - cx) / rx) ** 2 + ((YY - cy) / ry) ** 2 + 0.25 * noise(rng, XX / 9.0, YY / 4.0) < 1
        pixel.paint(img, spot, water)
        pixel.paint(img, spot & ~pixel.shift(spot, 0, 1), pale[0])
        pixel.paint(img, spot & ~pixel.shift(spot, 0, -1), pale[2])
        pixel.paint(img, spot & pixel.shift(spot, 0, 3) & pixel.shift(spot, 0, -3) & ((XX - YY * 2) % 23 < 9) & (YY % 4 == 0), mix(water, RAMP["wall_white"][3], 0.6))


def corners(img: np.ndarray) -> None:
    """The bottom corners fall into shade, so that the eye stays in the middle."""
    side = np.minimum(XX, W - 1 - XX)
    far = steady.hypot(side / 120.0, (H - 1 - YY) / 40.0) + 0.05 * steady.sin(XX / 5.0) + 0.04 * steady.sin(YY / 3.0 + XX / 11.0)
    shade = (far < 1) & ((XX + YY) % 2 == 0) | (far < 0.62) & (YY % 2 == 0) | (far < 0.4)
    area = shade & (img[..., 3] > 0)
    img[area, :3] = (img[area, :3] * np.array([0.84, 0.84, 0.9])).astype(np.uint8)


def stand(img: np.ndarray, picture: np.ndarray, x: int, foot: int, share: float = 0.0) -> None:
    """Sets a picture of the tile sheet on the ground: `x` is its left edge, `foot` its last row."""
    pixel.over(img, faded(picture, share) if share else picture, x, foot + 1 - picture.shape[0])


# The quay ------------------------------------------------------------------------------------------

def little_crane() -> np.ndarray:
    """A crane at the far side of the quay, with its arm out over the water and a crate on the hook."""
    f = Town(8, 7)
    beam = lambda a, b, w: f.limb([a, b], [w, w], "timber")
    layers = [beam((18, 108), (25, 58), 4), beam((52, 108), (45, 58), 4), beam((21, 90), (48, 66), 2.6), beam((49, 90), (22, 66), 2.6), beam((20, 88), (50, 88), 3)]
    deck, hut = f.blank(), f.blank()
    pixel.rect(deck, 12, 54, 46, 1, TIMBER[4])
    pixel.rect(deck, 12, 55, 46, 4, TIMBER[2])
    pixel.rect(deck, 12, 59, 46, 1, TIMBER[1])
    pixel.rect(hut, 15, 38, 16, 16, RAMP["wall_mint"][2])
    for x in range(15, 31, 4):
        pixel.rect(hut, x + 3, 38, 1, 16, RAMP["wall_mint"][1])
    layers += [beam((37, 54), (37, 6), 5), f.layer(deck), f.layer(hut), f.sash(19, 42, 8, 8, dark=True), f.slope([(17, 30), (28, 30), (34, 39), (12, 39)], RAMP["roof"], ridge=False)]
    layers += [beam((36, 46), (106, 14), 3.4), beam((38, 34), (106, 11), 2.8)]
    for t in range(1, 7):
        a, b = (36 + 70 * t / 7, 46 - 32 * t / 7), (38 + 68 * (t + 0.5) / 7, 34 - 23 * (t + 0.5) / 7)
        layers.append(beam(a, b, 1.6))
    line = f.blank()
    for t in range(70):
        pixel.put(line, 37 + t, 7 + t * 5 // 70 - (6 * t * (69 - t)) // 4761, RAMP["canvas"][2])
    pixel.rect(line, 105, 16, 1, 42, RAMP["canvas"][3])
    layers += [line, f.brass_gear(38, 46, 10, 12, 6), f.brass_gear(37, 7, 5.6, 8, 0, hole=False), f.brass_gear(105, 13, 4.4, 8, 0, hole=False)]
    layers += [f.grid(harbor.CRATE, palette.keys(**{"0123": "wood"}), 98, 58)]
    return f.done(layers)


def rim(img: np.ndarray, x0: int, x1: int) -> None:
    """The edge of the quay, seen from the land: a line of long pale stones with the water behind it."""
    area = (XX >= x0) & (XX < x1)
    pixel.paint(img, area & (YY >= GROUND_Y - 3) & (YY < GROUND_Y + 2), WALL[3])
    pixel.paint(img, area & (YY == GROUND_Y - 3), WALL[4])
    pixel.paint(img, area & (YY == GROUND_Y + 1), WALL[1])
    pixel.paint(img, area & (YY > GROUND_Y - 3) & (YY < GROUND_Y + 1) & (XX % 27 == 0), WALL[1])


def docks() -> np.ndarray:
    """The quay with the tall ship on the right, a crane in the middle, and the city around its bay."""
    rng = np.random.default_rng(71)
    img = pixel.new(W, H)
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    for cloud in ((270, 40, 120, 32), (420, 58, 150, 40), (560, 30, 110, 26), (330, 72, 74, 14)):
        cumulus(img, rng, *cloud, CLOUD)
    open_sea(img, rng)
    hillside(img, rng, [(0, 24), (70, 28), (140, 38), (210, 50), (260, 66), (300, 80), (322, 92)], 0.36, 178)
    hillside(img, rng, [(500, 94), (540, 84), (590, 74), (639, 66)], 0.45, None, SEA_Y + 3)
    stand(img, harbor.fishing_boat(0), 330, 113, 0.16)
    stand(img, harbor.tall_ship(), 398, 126, 0.08)
    street(img, rng, [(470, 158, 26), (120, 215, 34)])
    rim(img, 0, W)
    stand(img, houses.warehouse(False), -16, 125)
    stand(img, houses.house_coral(False), 82, 125)
    stand(img, little_crane(), 196, 126)
    for x in (182, 336, 396, 520, 606):
        stand(img, things.bollard(), x, 126)
    stand(img, things.barrels(), 160, 131)
    stand(img, things.crates(), 552, 134)
    stand(img, things.sacks(), 590, 137)
    stand(img, things.rope_coil(), 376, 129)
    stand(img, things.fish_baskets(), 300, 129)
    stand(img, things.crates(), -4, 236)
    stand(img, things.barrel(), 32, 237)
    stand(img, things.anchor(), 604, 236)
    corners(img)
    return img


# The terraces --------------------------------------------------------------------------------------

def terraces() -> np.ndarray:
    """A street high over the bay. On its left there is only a railing and the air, for the Magpie."""
    rng = np.random.default_rng(72)
    img = pixel.new(W, H)
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    for cloud in ((60, 62, 120, 28), (250, 78, 90, 14), (330, 40, 100, 24)):
        cumulus(img, rng, *cloud, CLOUD)
    open_sea(img, rng)
    hillside(img, rng, [(0, 58), (40, 60), (80, 68), (112, 78), (140, 93)], 0.42, 72, SEA_Y + 3)
    for x, y, tone in ((178, 100, "wall_coral"), (262, 97, "wall_white"), (222, 104, "coral_gold")):  # sails far below
        r = [hazy(c, 0.35) for c in RAMP[tone]]
        for k in range(6):
            pixel.rect(img, x + 1, y - 7 + k, 1 + k * 2 // 3, 1, r[2])
        pixel.rect(img, x - 2, y, 8, 1, hazy(TIMBER[1], 0.3))
    # Roofs of the street below look over the edge.
    for x, piece in ((-6, "b"), (122, "a"), (250, "b")):
        stand(img, market.rooftops(piece)[6:30], x, 127, 0.14)
    street(img, rng, [(404, 162, 24), (560, 210, 32), (90, 176, 20)])
    pixel.rect(img, 0, 122, W, 3, WALL[2])
    pixel.rect(img, 0, 121, W, 1, WALL[4])
    pixel.rect(img, 0, 125, W, 1, WALL[1])
    for x in range(-40, 344, 64):
        stand(img, things.balustrade(), x, 122)
    for x, paint in ((590, houses.house_mint), (347, houses.ribbon_shop), (526, houses.house_tall), (444, houses.house_coral)):
        stand(img, paint(False), x, 126)
    # The gutter of the Dyers runs along the houses.
    dye = RAMP["bougain"]
    for x in range(330, W):
        for y, tone in ((128, WALL[1]), (129, dye[1]), (130, dye[2]), (131, dye[2] if (x * 3) % 41 > 6 else dye[3]), (132, WALL[4])):
            pixel.put(img, x, y, tone)
    for x in range(0, 330):
        pixel.put(img, x, 128, mix(COB[1], RAMP["paving"][2], 0.4))
    stand(img, things.lamp_post(False), 336, 134)
    stand(img, things.dye_vat("bougain", 0), 500, 141)
    stand(img, things.dye_vat("blue", 0), 610, 146)
    stand(img, things.flower_tub(), 0, 140)
    stand(img, things.orange_tree(), 34, 138)
    stand(img, things.flower_tub(), 100, 136)
    stand(img, things.barrels(), 606, 236)
    stand(img, things.crate(), 588, 238)
    stand(img, things.flower_tub(), 4, 237)
    corners(img)
    return img


SCENES = {"brass_quay_docks": docks, "brass_quay_terraces": terraces}


def main() -> None:
    """Without arguments it draws both. A name draws only that one, while working on it."""
    for name in sys.argv[1:] or SCENES:
        img = settle(SCENES[name](), 250)
        pixel.save(img, f"backgrounds/{name}.png")
        print(f"{name}:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
