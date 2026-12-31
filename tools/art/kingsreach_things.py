"""What stands in the streets of Kingsreach: crystal lamps, blue cloth, bougainvillea on the walls, the flower
market, the guard, the tram stop, and what people put on the steps while the lamps were out."""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import RAMP, blend
from kingsreach_ground import treads
from kingsreach_kit import BRASS, BRASS_INK, CLOTH, CREST, CREST_BIG, CRYSTAL, DULL, IRON, LEAF, STONE, TRIM, Stone

WALL, WOOD, STEEL, CREAM = RAMP["honey_wall"], RAMP["wood"], RAMP["steel"], RAMP["cream"]


def _oval(f: Stone, cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
    return ((f.xx + 0.5 - cx) / rx) ** 2 + ((f.yy + 0.5 - cy) / ry) ** 2 <= 1


# Light ---------------------------------------------------------------------------------------------

GEM = "....d....\n...dcb...\n...dcb...\n..ddcba..\n..dccba..\n..dccba..\n..dcbba..\n...cba..."


def _gem(f: Stone, x: int, y: int, lit: bool, line: bool = True) -> np.ndarray:
    c = CRYSTAL[1:] if lit else DULL
    return f.grid(GEM, {"a": c[0], "b": c[1], "c": c[2], "d": c[3]}, x, y, line)


def _rays(f: Stone, cx: int, cy: int, frame: int = 0) -> np.ndarray:
    """Short beams around a crystal. Light in this city is quiet, so there are only a few."""
    img = f.blank()
    for dx, dy in ((0, -1), (1, 0), (-1, 0), (1, -1), (-1, -1), (1, 1), (-1, 1)):
        near, far = (7, 9 + frame % 2) if dx * dy else (8, 10 + (frame + 1) % 2)
        if dy == 0:
            near, far = near - 1, far - 1
        for d in range(near, far):
            pixel.put(img, cx + dx * d * (3 if dx * dy == 0 else 2) // (3 if dx * dy == 0 else 3), cy + dy * d * (3 if dx * dy == 0 else 2) // 3, CRYSTAL[2])
    return img


def lamp(lit: bool) -> np.ndarray:
    """A post of iron with the basket of an old torch on it. The crystal does not quite fit."""
    f = Stone(1, 3)
    basket = f.grid("G.......G\ng.i.i.i.g\nggiiiiigg\n.gGgGgGg.\n..ggggg..", {"g": BRASS[1], "G": BRASS[3], "i": IRON[2]}, 3, 11)
    foot = f.blank()
    pixel.rect(foot, 4, 43, 8, 4, WALL[2])
    pixel.rect(foot, 4, 43, 8, 1, WALL[4])
    pixel.rect(foot, 4, 46, 8, 1, WALL[1])
    return f.done([f.layer(foot), f.limb([(8, 43), (8, 16)], [2.8, 2.4], "iron"), f.limb([(5, 24), (11, 24)], [1.6, 1.6], "crown_brass"), _gem(f, 3, 4, lit), basket], (10, 46.4, 6.4, 1.4))


def lamp_light(frame: int) -> np.ndarray:
    f = Stone(3, 5)
    return f.merge([_rays(f, 24, 40, frame), _gem(f, 19, 36, True, False)])


def wall_lamp(lit: bool) -> np.ndarray:
    f = Stone(1, 2)
    return f.done([f.torch_lamp(3, 9, lit)])


def wall_light(frame: int) -> np.ndarray:
    f = Stone(3, 4)
    return f.merge([_rays(f, 24, 45, frame), _gem(f, 19, 41, True, False)])


def beacon(lit: bool) -> np.ndarray:
    """A crystal as tall as a guard, on a pier of stone. Three of them once guided ships in by night."""
    f = Stone(2, 5)
    c = CRYSTAL if lit else ("#33505f",) + DULL
    gem = f.blank()
    body = pixel.poly(f.w, f.h, [(16, 4), (24, 17), (22, 37), (16, 42), (10, 37), (8, 17)])
    pixel.paint(gem, body, c[2])
    pixel.paint(gem, body & (f.xx < 13), c[3])
    pixel.paint(gem, body & (f.xx >= 19), c[1])
    pixel.paint(gem, body & (f.yy < 17) & (f.xx + (17 - f.yy) // 2 >= 13) & (f.xx < 16), c[4])
    pixel.paint(gem, body & (f.yy > 34), blend(c[1], c[0], 0.4))
    pixel.rect(gem, 11, 20, 1, 9, c[4])
    base = f.blank()
    pixel.rect(base, 6, 46, 20, 30, STONE[2])
    pixel.rect(base, 6, 46, 4, 30, STONE[3])
    pixel.rect(base, 21, 46, 5, 30, STONE[1])
    for y in (54, 63):
        pixel.rect(base, 6, y, 20, 1, STONE[1])
    for x, y, w in ((3, 42, 26), (3, 74, 26)):
        pixel.rect(base, x, y, w, 5, TRIM[2])
        pixel.rect(base, x, y, w, 1, TRIM[3])
        pixel.rect(base, x, y + 4, w, 1, TRIM[1])
    claws = f.grid("g..........g\nGg........gG\n.Gg......gG.\n..GgggggggG.", {"g": BRASS[1], "G": BRASS[3]}, 10, 38)
    return f.done([f.layer(gem), f.layer(base), claws, f.grid(CREST, BRASS_INK, 13, 57, line=False)], (18, 78, 14, 2))


def beacon_light(frame: int) -> np.ndarray:
    f = Stone(4, 7)
    img = f.blank()
    pixel.over(img, beacon(True)[:42], 16, 32)
    body = pixel.poly(f.w, f.h, [(32, 36), (40, 49), (38, 69), (32, 74), (26, 69), (24, 49)])
    img[~body] = 0
    for k in range(8):
        angle = np.radians(k * 45 + 22.5)
        for d in range(19 + (k + frame) % 2, 25 + (k + frame) % 2 * 2):
            pixel.put(img, round(32 + d * 0.8 * steady.cos(angle)), round(55 + d * steady.sin(angle)), CRYSTAL[3 if d < 22 else 2])
    return img


def light_pool() -> np.ndarray:
    """The light of a crystal on the stones below it, in a pattern so that the stones show through."""
    f = Stone(3, 2)
    img = f.blank()
    pool = _oval(f, 24, 16, 23, 13)
    pixel.paint(img, pool & ((f.xx + f.yy) % 4 == 0) & (f.xx % 2 == 0), CRYSTAL[3])
    core = _oval(f, 24, 15, 14, 8)
    pixel.paint(img, core & ((f.xx + f.yy) % 2 == 0) & (f.yy % 2 == 0), CRYSTAL[3])
    return img


def candles(frame: int) -> np.ndarray:
    """Candles in saucers on the steps. Somebody has lent the good ones."""
    f = Stone(1, 1)
    a, img = RAMP["amber"], f.blank()
    for i, (x, y, h) in enumerate(((3, 14, 5), (8, 13, 8), (12, 14, 4))):
        pixel.rect(img, x - 2, y, 5, 1, STEEL[3])
        pixel.rect(img, x - 1, y - h, 2, h, CREAM[3])
        pixel.rect(img, x, y - h, 1, h, CREAM[2])
        lean = (0, 1, 0, -1)[(frame + i) % 4]
        pixel.put(img, x - 1, y - h - 1, a[3])
        pixel.put(img, x, y - h - 1, a[2])
        pixel.put(img, x - 1 + (lean > 0), y - h - 2, a[4])
        if (frame + i) % 2:
            pixel.put(img, x - 1 + (lean > 0), y - h - 3, a[3])
    return f.done([f.layer(img)])


def candle_light(frame: int) -> np.ndarray:
    f = Stone(1, 1)
    img, a = candles(frame), RAMP["amber"]
    keep = np.zeros(img.shape[:2], bool)
    for tone in a[2:]:
        keep |= (img[:, :, :3] == np.array(pixel.rgb(tone))).all(axis=2)
    img[~keep] = 0
    return img


def buckets(full: bool) -> np.ndarray:
    """Buckets of water and of sand, because candles are not lamps."""
    f = Stone(2, 1)
    layers = []
    for x, y, water in ((3, 4, True), (12, 6, False), (21, 4, True)):
        img = f.blank()
        for k in range(8):
            pixel.rect(img, x + k // 4, y + k, 9 - k // 4 * 2, 1, STEEL[2])
            pixel.rect(img, x + k // 4, y + k, 2, 1, STEEL[3])
            pixel.rect(img, x + 7 - k // 4, y + k, 2, 1, STEEL[1])
        pixel.rect(img, x + 1, y, 7, 2, RAMP["lagoon"][2] if water else RAMP["atoll_sand"][1])
        pixel.rect(img, x + 2, y, 3, 1, RAMP["lagoon"][4] if water else RAMP["atoll_sand"][2])
        pixel.rect(img, x, y + 4, 9, 1, STEEL[1])
        layers.append(f.layer(img))
    return f.done(layers, (17, 14.6, 14, 1.4))


# On the walls --------------------------------------------------------------------------------------

BLOOMS: dict[str, tuple[int, int, list[tuple[float, float, float]], int]] = {
    "bloom_corner": (3, 3, [(8, 7, 7), (19, 6, 7), (31, 5, 6), (41, 5, 4), (7, 18, 6), (15, 16, 6), (6, 29, 5), (14, 26, 4), (7, 38, 4)], 1),
    "bloom_right": (3, 3, [(40, 7, 7), (29, 6, 7), (17, 5, 6), (7, 5, 4), (41, 18, 6), (33, 16, 6), (42, 29, 5), (34, 26, 4), (41, 38, 4)], 6),
    "bloom_long": (6, 3, [(6, 6, 5), (16, 7, 7), (28, 6, 6), (40, 8, 7), (52, 6, 6), (64, 7, 7), (77, 6, 6), (88, 6, 5), (17, 18, 5), (41, 20, 6), (43, 31, 5), (40, 39, 3), (66, 18, 5), (67, 27, 4)], 3),
    "bloom_fall": (2, 4, [(16, 7, 8), (8, 9, 6), (24, 10, 6), (14, 19, 7), (21, 26, 6), (13, 33, 6), (18, 42, 5), (14, 50, 4), (17, 57, 3)], 9),
    "bloom_small": (2, 2, [(9, 7, 6), (19, 7, 7), (26, 9, 4), (15, 16, 5), (20, 23, 4)], 5),
}


def bloom(name: str) -> np.ndarray:
    columns, rows, spots, seed = BLOOMS[name]
    f = Stone(columns, rows)
    petals = f.blank()  # some always lie below
    return f.done([f.bloom(spots, seed), petals])


def petals_on_floor() -> np.ndarray:
    """What a bougainvillea leaves on the stones, and what is swept up every morning."""
    f = Stone(3, 1)
    b = RAMP["bougainvillea"]
    img = f.blank()
    for k in range(30):
        x, y = (k * 19 + k * k * 7) % 46 + 1, (k * 11 + k * k * 3) % 14 + 1
        if ((x - 24) / 24) ** 2 + ((y - 7) / 7) ** 2 < 1:
            pixel.put(img, x, y, b[2 + k % 2])
            if k % 3 == 0:
                pixel.put(img, x + 1, y, b[3])
    return img


def wall_banner(frame: int) -> np.ndarray:
    """Blue cloth down the wall of a terrace. It moves a little, like the curtains of a house with open windows."""
    f = Stone(2, 4)
    return f.done([f.banner(7, 5, 18, 48, "big", 6, (0, 1, 2, 1)[frame])])


def street_flags(rows: int = 4) -> np.ndarray:
    """Little flags over the street, for the day the lamps came back."""
    f = Stone(8, 3)
    colors = ("royal_cloth", "cream", "coral_gold", "bougainvillea")
    at = lambda x: round(3 + 12 * (1 - ((x - 64) / 63) ** 2))
    layers = []
    for i, x in enumerate(range(3, 120, 9)):
        y, r = at(x + 3), RAMP[colors[i % 4]]
        flag = f.blank()
        for k in range(9):
            pixel.rect(flag, x + (k + 1) // 2, y + 1 + k, max(1, 8 - (k + 1) // 2 * 2), 1, r[2])
            pixel.put(flag, x + (k + 1) // 2, y + 1 + k, r[3])
        layers.append(f.layer(flag))
    rope = f.blank()
    for x in range(128):
        pixel.put(rope, x, at(x), RAMP["canvas"][3 if x % 4 else 1])
    return f.done([*layers, rope])


def paper_lanterns() -> np.ndarray:
    """A string of paper lanterns between two houses, with a crumb of crystal in each."""
    f = Stone(6, 2)
    at = lambda x: round(3 + 6 * (1 - ((x - 48) / 47) ** 2))
    rope = f.blank()
    for x in range(96):
        pixel.put(rope, x, at(x), RAMP["canvas"][1 if x % 5 else 3])
    layers = [rope]
    for i, x in enumerate((9, 27, 45, 63, 81)):
        r = RAMP[("coral_gold", "royal_blue", "coral_pink")[i % 3]]
        y, img = at(x + 3) + 2, f.blank()
        ball = pixel.disc(f.w, f.h, x + 3.5, y + 5, 4.6)
        pixel.paint(img, ball, r[2])
        pixel.paint(img, ball & (f.xx < x + 3), r[3])
        pixel.paint(img, ball & ((f.yy - y) % 3 == 1), r[1])
        pixel.rect(img, x + 2, y, 3, 1, BRASS[2])
        pixel.rect(img, x + 2, y + 9, 3, 1, BRASS[1])
        layers.append(f.layer(img))
    return f.done(layers)


def rail(columns: int) -> np.ndarray:
    """A stone rail along the edge of a terrace, one tile high, open at both ends."""
    f = Stone(columns, 1)
    out = f.balusters(-2, 4, f.w + 4)
    posts = f.blank()
    for x in range(0, f.w, 32):
        pixel.rect(posts, x + 12, 2, 8, 12, TRIM[2])
        pixel.rect(posts, x + 12, 2, 8, 1, TRIM[3])
        pixel.rect(posts, x + 12, 2, 2, 12, TRIM[3])
        pixel.rect(posts, x + 18, 3, 2, 11, TRIM[1])
    return f.done([out, f.layer(posts)])


def wall_spout(frame: int) -> np.ndarray:
    """A stone fish in the wall. Its water has run since before the palace, and tastes of coins."""
    f = Stone(2, 3)
    m, img = RAMP["lagoon"], f.blank()
    niche = f.arch_mask(4, 3, 24, 36)
    ring = f.arch_mask(2, 1, 28, 38)
    pixel.paint(img, ring, TRIM[2])
    pixel.paint(img, ring & (f.xx < 16), TRIM[3])
    pixel.paint(img, niche, blend(STONE[1], STONE[0], 0.4))
    pixel.paint(img, niche & (f.yy < 14), blend(STONE[1], STONE[0], 0.7))
    fish = f.grid("....33333....\n..333333322..\n.33222222221.\n.3wkk222kkw1.\n33wkk222kkw11\n3222222222211\n.32222222221.\n.3222kkk2221.\n..322kkk221..\n...3222211...", {"1": STONE[1], "2": STONE[2], "3": STONE[3], "k": STONE[0], "w": TRIM[3]}, 10, 7)
    bowl = f.blank()
    pixel.rect(bowl, 1, 33, 30, 12, WALL[2])
    pixel.rect(bowl, 1, 33, 30, 1, WALL[4])
    pixel.rect(bowl, 4, 34, 24, 3, m[2])
    pixel.rect(bowl, 4, 34, 24, 1, m[1])
    pixel.rect(bowl, 1, 38, 30, 1, WALL[3])
    pixel.rect(bowl, 1, 43, 30, 2, WALL[1])
    water = f.blank()
    pixel.rect(water, 15, 15, 3, 19, m[3])
    pixel.rect(water, 16, 16 + frame * 4 % 13, 1, 4, m[4])
    pixel.rect(water, 12 + frame % 2, 35, 9 - frame % 2 * 2, 1, m[4])
    return f.done([f.layer(img), fish, f.layer(bowl), water], (17, 46, 14, 1.6))


# Steps and squares ---------------------------------------------------------------------------------

def stair_step(frame: int) -> np.ndarray:
    """The eighth step of the grand stair, the upper one of these four: worn hollow by everybody who has ever sat
    down on it. Somebody has left a cushion there, and somebody else a crystal in a saucer, for the late ones."""
    f = Stone(3, 1)
    s, img = RAMP["honey_flag"], np.hstack([treads(v) for v in (0, 1, 0)])
    for x in range(5, 45):
        dip = 1 - ((x + 0.5 - 25) / 20) ** 2
        for step, deep in ((0, 3.4), (1, 2.2), (2, 1.0)):
            low = round(dip * deep)
            if low:
                pixel.rect(img, x, step * 4, 1, low, blend(s[2], s[1], 0.75))
                pixel.rect(img, x, step * 4 + low, 1, 1, "#ffffff" if step == 0 and 14 < x < 36 else s[4])
    brass = f.grid(".33.\n3..3\n.33.\n3..3\n.33.", {"3": BRASS[1]}, 41, 9, line=False)
    c = CLOTH
    pillow = f.blank()
    pixel.rect(pillow, 9, 1, 12, 7, c[2])
    pixel.rect(pillow, 9, 1, 12, 2, c[3])
    pixel.rect(pillow, 9, 7, 12, 1, c[1])
    pixel.rect(pillow, 14, 4, 2, 1, BRASS[3])
    for x, y in ((8, 1), (21, 1), (8, 7), (21, 7)):
        pixel.put(pillow, x, y, BRASS[3])
    k = CRYSTAL
    gem = f.grid("..4..\n.432.\n.432.\n.321.\nBBBBB\n.bbb.", {"1": k[1], "2": k[2], "3": k[3], "4": k[4], "B": BRASS[3], "b": BRASS[1]}, 30, 2)
    glints = ((), ((32, 1),), ((32, 0), (29, 4), (35, 4)), ((28, 3), (36, 3)))[frame]
    return f.done([img, brass, f.layer(pillow), gem, f.dots([(x, y, k[3]) for x, y in glints])])


def medallion() -> np.ndarray:
    """The crowned anchor in colored stone, seven by four tiles, in front of the palace. Children hop from fluke to fluke."""
    f = Stone(7, 4)
    s, img = RAMP["honey_flag"], f.blank()
    out, mid, inn = _oval(f, 56, 32, 55, 31), _oval(f, 56, 32, 51, 28), _oval(f, 56, 32, 43, 22.6)
    pixel.paint(img, out, s[1])
    pixel.paint(img, mid, blend(CLOTH[2], s[2], 0.35))
    turn = np.floor(np.degrees(steady.arctan2((f.yy + 0.5 - 32) * 1.8, f.xx + 0.5 - 56)) / 15)
    pixel.paint(img, mid & (turn % 2 == 0), s[3])
    pixel.paint(img, _oval(f, 56, 32, 45, 24.4), s[1])
    pixel.paint(img, inn, s[3])
    pixel.paint(img, inn & ((f.xx // 7 + f.yy // 6) % 5 == 0), blend(s[3], s[2], 0.6))
    rows = CREST_BIG.strip("\n").split("\n")
    r = (blend(CLOTH[2], s[2], 0.2), blend(CLOTH[3], s[2], 0.25), blend(CLOTH[3], s[2], 0.25))
    for j, row in enumerate(rows):
        for i, sign in enumerate(row):
            if sign != ".":
                gold = j < 4
                tone = blend(BRASS[2], s[2], 0.15) if gold else r[int(sign) - 1]
                pixel.rect(img, 56 - len(row) * 3 // 2 + i * 3, 32 - len(rows) + j * 2, 3, 2, tone)
    joints = inn & (((f.xx + f.yy) % 23 == 0) | ((f.xx - f.yy) % 29 == 0))
    pixel.paint(img, joints, blend(s[2], s[1], 0.5))
    return img


def rosette() -> np.ndarray:
    """A star of colored stone on a landing of the grand stair, five by four tiles. Nobody steps on its middle, for luck."""
    f = Stone(5, 4)
    s, img = RAMP["honey_flag"], f.blank()
    blue, red = blend(CLOTH[2], s[2], 0.3), blend(RAMP["palace_roof"][2], s[2], 0.35)
    pixel.paint(img, _oval(f, 40, 32, 39, 30), s[1])
    pixel.paint(img, _oval(f, 40, 32, 37, 28), s[3])
    dx, dy = (f.xx + 0.5 - 40) / 36, (f.yy + 0.5 - 32) / 27
    far = steady.hypot(dx, dy)
    turn = steady.arctan2(dy, dx) / np.radians(45)
    off = np.abs(turn - np.round(turn)) * 2  # 0 on a ray, 1 between two rays
    ray = np.round(turn).astype(int) % 2 == 0
    pixel.paint(img, (far < 0.62) & (off < 1 - far / 0.62), red)
    star = ray & (far < 0.98) & (off < 0.98 - far)
    pixel.paint(img, star, blue)
    pixel.paint(img, star & (turn - np.round(turn) < 0), blend(CLOTH[3], s[2], 0.35))
    pixel.paint(img, far < 0.2, s[4])
    pixel.paint(img, far < 0.13, BRASS[2])
    return img


def gate_pier() -> np.ndarray:
    """One of the two piers of the lower gate. The hinges were taken off so long ago that a bird lives in the hole."""
    f = Stone(2, 5)
    top = f.grid(CREST_BIG, BRASS_INK, 9, 1)
    cap = f.blank()
    for x, y, w, h in ((2, 19, 28, 4), (4, 23, 24, 2), (2, 73, 28, 6)):
        pixel.rect(cap, x, y, w, h, TRIM[2])
        pixel.rect(cap, x, y, w, 1, TRIM[3])
        pixel.rect(cap, x, y + h - 1, w, 1, TRIM[1])
    bird = f.grid(".22.\n2k2.\n.33o", {"2": RAMP["leather"][2], "3": CREAM[3], "k": "#2b2233", "o": RAMP["coral_gold"][2]}, 20, 62)
    hole = f.blank()
    pixel.rect(hole, 19, 60, 7, 6, STONE[0])
    return f.done([f.ashlar(5, 24, 22, 50, seed=3, plinth=0, shade=2), f.layer(cap), top, f.banner(9, 29, 12, 28, "small"), f.layer(hole), bird], (18, 79, 15, 1.6))


# The guard -----------------------------------------------------------------------------------------

def guard_box() -> np.ndarray:
    """A box for a guard, in stripes. There is a cat's cushion in it."""
    f = Stone(2, 3)
    img = f.blank()
    for x in range(4, 28):
        tone = CLOTH if ((x - 4) // 4) % 2 == 0 else CREAM
        pixel.rect(img, x, 14, 1, 33, tone[2] if tone is CLOTH else tone[3])
        if x > 23:
            pixel.rect(img, x, 14, 1, 33, tone[1] if tone is CLOTH else tone[2])
    inside = f.arch_mask(9, 18, 14, 29)
    pixel.paint(img, inside, "#2b2740")
    pixel.paint(img, inside & (f.yy > 43), RAMP["leather"][1])
    pillow = f.grid(".33333333.\n3222222221\n.11111111.", {"1": RAMP["coral_pink"][1], "2": RAMP["coral_pink"][2], "3": RAMP["coral_pink"][3]}, 11, 42)
    roof = f.slope([(15, 3), (17, 3), (31, 15), (1, 15)], CLOTH, ridge=False)
    return f.done([f.layer(img), pillow, roof, f.finial(16, 5)], (18, 46.6, 13, 1.6))


def petition_desk() -> np.ndarray:
    """The desk on the palace steps. Whoever is awake sits here in the morning and listens."""
    f = Stone(4, 3)
    chair = f.blank()
    pixel.rect(chair, 24, 5, 16, 20, WOOD[2])
    pixel.rect(chair, 26, 7, 12, 14, CLOTH[2])
    pixel.rect(chair, 26, 7, 12, 1, CLOTH[3])
    pixel.rect(chair, 24, 5, 16, 1, WOOD[4])
    pixel.rect(chair, 38, 6, 2, 19, WOOD[1])
    desk = f.blank()
    pixel.rect(desk, 3, 21, 58, 5, WOOD[3])
    pixel.rect(desk, 3, 21, 58, 1, WOOD[4])
    pixel.rect(desk, 3, 25, 58, 1, WOOD[1])
    pixel.rect(desk, 5, 26, 54, 19, CLOTH[2])
    for x in range(5, 59, 6):
        pixel.rect(desk, x, 26, 1, 19, CLOTH[3])
        pixel.rect(desk, x + 4, 27, 1, 18, CLOTH[1])
    pixel.rect(desk, 5, 43, 54, 2, BRASS[2])
    pixel.rect(desk, 5, 43, 54, 1, BRASS[3])
    paper = f.blank()
    for k, (x, y, w) in enumerate(((8, 20, 10), (9, 18, 9), (8, 16, 10), (10, 14, 9))):  # yesterday's petitions
        pixel.rect(paper, x, y, w, 2, CREAM[3])
        pixel.rect(paper, x, y + 1, w, 1, CREAM[2])
    pixel.rect(paper, 25, 22, 9, 3, CREAM[3])
    pixel.rect(paper, 27, 23, 5, 1, CREAM[1])
    pixel.grid(paper, 38, 15, "....w\n...ww\n..ww.\n.iw..\niii..\nIii..\niii..", {"w": STEEL[3], "i": CLOTH[1], "I": CLOTH[3]})
    bell = f.grid("..3..\n.332.\n.322.\n33222\n.....", BRASS_INK, 46, 17)
    glasses = f.grid(".gg.gg.\ng..g..g\n.gg.gg.", {"g": BRASS[1]}, 51, 22, line=False)
    return f.done([f.layer(chair), f.layer(desk), f.layer(paper), bell, glasses, f.grid(CREST, BRASS_INK, 29, 29, line=False)], (33, 46, 29, 1.6))


# The flower market ---------------------------------------------------------------------------------

BUNCHES = (("bougainvillea", "coral_pink"), ("coral_gold", "cream"), ("royal_blue", "steel"), ("coral_pink", "cream"), ("red", "coral_pink"), ("cream", "coral_gold"))


def _bunch(f: Stone, x: int, y: int, kind: int, wide: int = 9) -> np.ndarray:
    """Flowers in a tin bucket. (x, y) is the corner of the bucket."""
    a, b = (RAMP[n] for n in BUNCHES[kind % len(BUNCHES)])
    img = f.blank()
    for k in range(7):
        inset = k // 4
        pixel.rect(img, x + inset, y + k, wide - 2 * inset, 1, STEEL[2])
        pixel.put(img, x + inset, y + k, STEEL[3])
        pixel.rect(img, x + wide - inset - 2, y + k, 2, 1, STEEL[1])
    pixel.rect(img, x, y + 1, wide, 1, STEEL[1])
    head = f.blank()
    ball = _oval(f, x + wide / 2, y - 4, wide / 2 + 2, 6)
    pixel.paint(head, ball, LEAF[2])
    pixel.paint(head, ball & (f.yy > y - 3), LEAF[1])
    layers = [f.layer(head)]
    heads = f.blank()
    for i, (dx, dy) in enumerate(((0, -5), (4, -8), (8, -5), (2, -2), (6, -3), (4, -5))):
        r = a if i % 3 else b
        px, py = x - 1 + dx, y + dy
        pixel.rect(heads, px, py, 3, 2, r[2])
        pixel.rect(heads, px, py, 2, 1, r[3])
        pixel.put(heads, px + 1, py + 1, r[1] if r is not RAMP["cream"] else RAMP["coral_gold"][2])
    return f.merge([*layers, heads, f.layer(img)])


def flower_buckets(kind: int) -> np.ndarray:
    f = Stone(3, 2)
    order = ((0, 1, 2, 3, 4), (3, 5, 0, 2, 1))[kind]
    spots = ((3, 14), (18, 13), (33, 14), (10, 23), (26, 23))
    return f.done([_bunch(f, x, y, k) for (x, y), k in zip(spots, order)], (25, 30.6, 22, 1.4))


def flower_stall(ramp: str, kind: int) -> np.ndarray:
    """A stall with steps of flowers under a striped cloth. `kind` turns the flowers."""
    f = Stone(4, 4)
    layers = [f.limb([(x, 62), (x, 12)], [3, 2.6], "wood") for x in (4, 60)]
    shelf = f.blank()
    pixel.rect(shelf, 3, 24, 58, 24, blend(WOOD[1], WOOD[0], 0.45))
    for y in (32, 46):
        pixel.rect(shelf, 3, y, 58, 2, WOOD[3])
        pixel.rect(shelf, 3, y + 2, 58, 1, WOOD[1])
    layers.append(f.layer(shelf))
    layers += [_bunch(f, 5 + i * 11, 25, kind + i, 8) for i in range(5)]
    layers += [_bunch(f, 5 + i * 11, 39, kind + i * 2 + 1, 8) for i in range(5)]
    counter = f.blank()
    pixel.rect(counter, 2, 48, 60, 14, WOOD[2])
    pixel.rect(counter, 2, 48, 60, 2, WOOD[4])
    for x in range(8, 62, 6):
        pixel.rect(counter, x, 51, 1, 11, WOOD[1])
    pixel.rect(counter, 2, 61, 60, 1, WOOD[0])
    layers += [f.layer(counter), f.shade_cloth(4, 3, 56, 12, ramp)]
    return f.done(layers, (33, 62.4, 29, 1.6))


def florist_counter() -> np.ndarray:
    """Hugh's counter: ribbon, scissors, a bunch he does not approve of. He stands behind it."""
    f = Stone(4, 2)
    counter = f.blank()
    pixel.rect(counter, 1, 11, 62, 19, WOOD[2])
    pixel.rect(counter, 1, 11, 62, 3, WOOD[4])
    pixel.rect(counter, 1, 14, 62, 1, WOOD[1])
    for x in (16, 32, 48):
        pixel.rect(counter, x, 15, 1, 15, WOOD[1])
    pixel.rect(counter, 1, 29, 62, 1, WOOD[0])
    carving = [f.grid("..p..\n.pgp.\n..p..\n.lvl.\n..v..", {"p": WOOD[4], "g": WOOD[3], "l": WOOD[3], "v": WOOD[3]}, x, 19, line=False) for x in (6, 22, 38, 53)]
    b, r = RAMP["bougainvillea"], RAMP["royal_blue"]
    top = f.blank()
    pixel.rect(top, 8, 7, 6, 5, b[2])  # two rolls of ribbon
    pixel.rect(top, 8, 7, 6, 1, b[3])
    pixel.rect(top, 13, 11, 6, 1, b[2])
    pixel.rect(top, 16, 8, 5, 4, r[3])
    pixel.rect(top, 16, 8, 5, 1, r[4])
    pixel.grid(top, 40, 9, "s...s.\n.s.s..\n..s...\n.o.o..", {"s": STEEL[2], "o": IRON[1]})
    fan = f.grid("..p.y..\n.pPpYy.\n..lpyl.\n...ll..\n..lll..\n..www..\n...l...", {"p": b[2], "P": b[3], "y": RAMP["coral_gold"][2], "Y": RAMP["coral_gold"][3], "l": LEAF[2], "w": CREAM[3]}, 27, 4)
    pot = _bunch(f, 50, 6, 1, 8)
    return f.done([f.layer(counter), *carving, f.layer(top), fan, pot], (33, 30.4, 30, 1.4))


def flower_board() -> np.ndarray:
    """The board of meanings: a flower on the left, what it says on the right. The last line is crossed out."""
    f = Stone(3, 3)
    img = f.blank()
    pixel.rect(img, 4, 3, 40, 33, WOOD[2])
    pixel.rect(img, 4, 3, 40, 1, WOOD[4])
    pixel.rect(img, 6, 5, 36, 29, "#24424a")
    layers = [f.limb([(8, 46), (10, 34)], [3, 3], "wood"), f.limb([(40, 46), (38, 34)], [3, 3], "wood"), f.layer(img)]
    for k, name in enumerate(("bougainvillea", "coral_gold", "cream", "royal_blue")):
        r, y = RAMP[name], 7 + k * 7
        layers.append(f.grid(".a.\nabA\n.a.\n.l.", {"a": r[2], "A": r[3], "b": RAMP["coral_gold"][3], "l": LEAF[3]}, 9, y, line=False))
        layers.append(f.lettering(15, y + 1, (20, 16, 22, 18)[k], "#d9e2d2"))
    cross = f.blank()
    pixel.rect(cross, 14, 29, 20, 1, RAMP["coral_pink"][3])
    return f.done([*layers, cross], (25, 46.4, 19, 1.6))


def flower_cart() -> np.ndarray:
    """A handcart full of roses. The wheel squeaks, so one always knows where it is."""
    f = Stone(3, 3)
    box = f.blank()
    pixel.rect(box, 6, 25, 34, 11, RAMP["sea_shutter"][2])
    pixel.rect(box, 6, 25, 34, 1, RAMP["sea_shutter"][3])
    pixel.rect(box, 6, 35, 34, 1, RAMP["sea_shutter"][1])
    for x in range(13, 40, 7):
        pixel.rect(box, x, 26, 1, 9, RAMP["sea_shutter"][1])
    wheel = f.blank()
    ring = pixel.disc(f.w, f.h, 17, 38, 7.4) & ~pixel.disc(f.w, f.h, 17, 38, 5.4)
    pixel.paint(wheel, ring, WOOD[3])
    pixel.rect(wheel, 16, 31, 1, 14, WOOD[2])
    pixel.rect(wheel, 10, 38, 14, 1, WOOD[2])
    pixel.paint(wheel, pixel.disc(f.w, f.h, 17, 38, 2), BRASS[2])
    return f.done([f.limb([(38, 28), (46, 23)], [2.4, 2.4], "wood"), f.limb([(36, 34), (36, 45)], [2.6, 2.6], "wood"),
                   f.bloom([(10, 20, 6), (19, 16, 7), (29, 17, 7), (36, 21, 5)], 4, "red", 0.35), f.layer(box), f.layer(wheel)], (24, 46, 19, 1.6))


# People's things -------------------------------------------------------------------------------------

def cat_dishes() -> np.ndarray:
    """Three dishes and a saucer in a neat row. They belong to the guard, officially to no one."""
    f = Stone(2, 1)
    b, img = RAMP["royal_blue"], f.blank()
    for x, fill in ((2, "coral_pink"), (12, "cream"), (22, "coral_pink")):
        pixel.rect(img, x, 8, 8, 4, b[3])
        pixel.rect(img, x + 1, 12, 6, 1, b[2])
        pixel.rect(img, x + 1, 8, 6, 2, RAMP[fill][3])
        pixel.rect(img, x, 8, 1, 3, b[4])
    fish = f.grid("s.ss.\nssSks\ns.ss.", {"s": STEEL[1], "S": STEEL[3], "k": "#2b2233"}, 13, 5)
    return f.done([f.layer(img), fish], (17, 13.4, 14, 1.4))


def tram_stop(lit: bool) -> np.ndarray:
    """A roof of brass and glass over a bench, a clock that is right, and the fare, crossed out nine times."""
    f = Stone(5, 4)
    g = RAMP["dome_glass"]
    pane = f.blank()
    pixel.rect(pane, 8, 20, 64, 26, blend(g[2], RAMP["honey_flag"][2], 0.55))
    for x in (8, 24, 40, 56, 71):
        pixel.rect(pane, x, 20, 1, 26, BRASS[1])
    for k in range(5):
        pixel.paint(pane, f.box(8, 20, 64, 26) & (f.xx - 14 - k * 16 == (46 - f.yy) // 2), g[4])
    roof = f.blank()
    for y in range(6, 17):
        bend = (y - 6)
        pixel.rect(roof, 4 - bend // 5, y, 72 + bend // 5 * 2, 1, g[2] if y > 8 else g[3])
    for x in range(8, 78, 9):
        pixel.rect(roof, x, 6, 1, 11, BRASS[2])
    pixel.rect(roof, 1, 16, 78, 3, BRASS[2])
    pixel.rect(roof, 1, 16, 78, 1, BRASS[3])
    pixel.rect(roof, 1, 18, 78, 1, BRASS[1])
    seat = f.blank()
    for y, tone in ((43, 4), (46, 2), (49, 3)):
        pixel.rect(seat, 14, y, 40, 2, WOOD[tone])
    pixel.rect(seat, 14, 51, 40, 1, WOOD[1])
    for x in (16, 34, 50):
        pixel.rect(seat, x, 52, 2, 8, IRON[1])
    post = [f.limb([(x, 62), (x, 18)], [2.6, 2.4], "crown_brass") for x in (5, 75)]
    fare = f.blank()
    pixel.rect(fare, 58, 25, 12, 18, CREAM[3])
    pixel.rect(fare, 58, 25, 12, 4, CLOTH[2])
    for k in range(4):
        pixel.rect(fare, 60, 31 + k * 3, 7, 1, CREAM[1])
        pixel.rect(fare, 59, 31 + k * 3, 9, 1, RAMP["coral_pink"][1]) if k < 3 else None
    clock = f.blank()
    pixel.paint(clock, pixel.disc(f.w, f.h, 40, 9, 7), BRASS[2])
    pixel.paint(clock, pixel.disc(f.w, f.h, 40, 9, 5.4), TRIM[3] if not lit else CRYSTAL[3])
    pixel.paint(clock, f.stroke((39, 9), (39, 5)) | f.stroke((39, 9), (42, 10)), "#2b2233")
    return f.done([f.layer(pane), f.layer(seat), *post, f.layer(roof), f.layer(fare), f.layer(clock)], (41, 62.6, 37, 1.6))


def tram_frame(lit: bool) -> np.ndarray:
    """A frame of brass over the tram line, three tiles wide, with a crystal on each arm that hums when a tram comes."""
    f = Stone(5, 6)
    c = CRYSTAL[1:] if lit else DULL
    layers = []
    for x in (8, 72):
        layers += [f.limb([(x, 92), (x, 22)], [4.4, 3.6], "crown_brass")]
        foot = f.blank()
        pixel.rect(foot, x - 6, 88, 12, 7, TRIM[2])
        pixel.rect(foot, x - 6, 88, 12, 1, TRIM[3])
        pixel.rect(foot, x - 6, 94, 12, 1, TRIM[1])
        layers.append(f.layer(foot))
    arc = f.blank()
    outer, inner = f.arch_mask(5, 4, 70, 40), f.arch_mask(10, 9, 60, 40)
    band = outer & ~inner & (f.yy < 40)
    pixel.paint(arc, band, BRASS[2])
    pixel.paint(arc, band & ~pixel.shift(outer, 1, 1), BRASS[3])
    pixel.paint(arc, band & pixel.shift(inner, 0, -1), BRASS[1])
    layers.append(f.layer(arc))
    layers += [f.limb([(8, 44), (20, 44)], [2, 2], "crown_brass"), f.limb([(72, 44), (60, 44)], [2, 2], "crown_brass")]
    for x in (16, 56):
        layers.append(f.grid("..g....g.\n..ggggg..\n...dcb...\n..ddcba..\n..dccba..\n..dcbba..\n...cba...\n....b....", {"a": c[0], "b": c[1], "c": c[2], "d": c[3], "g": BRASS[1]}, x, 45))
    layers.append(f.grid("...3...\n..333..\n.33.32.\n33...22\n.33.22.\n..322..\n...2...", BRASS_INK, 37, 1))
    return f.done(layers)


def tram_frame_light() -> np.ndarray:
    f = Stone(5, 6)
    img = f.blank()
    for x in (16, 56):
        pixel.over(img, f.grid("...dcb...\n..ddcba..\n..dccba..\n..dcbba..\n...cba...\n....b....", {"a": CRYSTAL[1], "b": CRYSTAL[2], "c": CRYSTAL[3], "d": CRYSTAL[4]}, x, 47, line=False), 0, 0)
    return img


def tram_rail() -> np.ndarray:
    """Two rails of brass with a strip of glass between them, four tiles long. The glass carries the light."""
    img = pixel.new(64, 16)
    s, g = RAMP["honey_flag"], RAMP["dome_glass"]
    pixel.rect(img, 0, 1, 64, 14, s[1])
    pixel.rect(img, 0, 1, 64, 1, s[4])
    pixel.rect(img, 0, 14, 64, 1, s[0])
    pixel.rect(img, 0, 6, 64, 4, blend(g[1], g[0], 0.3))
    pixel.rect(img, 0, 6, 64, 1, g[2])
    for x in range(3, 64, 16):
        pixel.rect(img, x, 7, 5, 1, g[3])
    for y in (3, 11):
        pixel.rect(img, 0, y, 64, 1, BRASS[3])
        pixel.rect(img, 0, y + 1, 64, 1, BRASS[1])
    for x in range(0, 64, 8):
        pixel.rect(img, x, 5, 1, 1, s[2])
        pixel.rect(img, x, 10, 1, 1, s[2])
    return img


def signpost() -> np.ndarray:
    """Three arrows: palace, harbor, trams. Underneath somebody has scratched: eggs."""
    f = Stone(2, 3)
    layers = [f.limb([(16, 45), (16, 4)], [3.4, 3], "crown_brass")]
    for y, left in ((7, True), (16, False), (25, True)):
        points = [(2, y + 4), (6, y), (26, y), (26, y + 8), (6, y + 8)] if left else [(6, y), (26, y), (30, y + 4), (26, y + 8), (6, y + 8)]
        layers += [f.cloth(points, "royal_cloth"), f.lettering(9, y + 3, 14, BRASS[3])]
    return f.done([*layers, f.limb([(16, 3)], [4], "crown_brass")], (18, 46.4, 9, 1.6))


def washing_line(things: str) -> np.ndarray:
    f = Stone(5, 4)
    return f.done([*[f.limb([(x, 62), (x, 4)], [3, 2.4], "wood") for x in (3, 76)], f.washing(3, 7, 76, 7, things, 5)])


def cafe(ramp: str) -> np.ndarray:
    """A round table, two chairs and the inn's eggs."""
    f = Stone(3, 2)
    img = f.blank()
    top = _oval(f, 24, 13, 12, 5)
    pixel.paint(img, pixel.shift(top, 0, 2), WOOD[1])
    pixel.paint(img, top, RAMP[ramp][2])
    pixel.paint(img, top & ((f.xx // 3 + f.yy // 2) % 2 == 0), CREAM[3])
    plate = f.grid(".wwwww.\nwwyywww\n.wwwww.", {"w": STEEL[4], "y": RAMP["coral_gold"][2]}, 17, 11)
    cup = f.grid("ccc.\ncccc\nccc.", {"c": RAMP["royal_blue"][3]}, 27, 10)
    chairs = []
    for x, flip in ((4, 1), (43, -1)):
        chairs += [f.limb([(x, 28), (x, 9)], [2.2, 2.2], "wood"), f.limb([(x, 19), (x + 6 * flip, 19)], [3, 3], "coral_gold"), f.limb([(x + 6 * flip, 28), (x + 6 * flip, 20)], [2, 2], "wood")]
    return f.done([f.limb([(24, 28), (24, 17)], [4, 3], "iron"), *chairs, f.layer(img), plate, cup], (25, 30, 20, 1.6))


def chess_table() -> np.ndarray:
    """A stone table with a game on it that has been going on for three weeks. White is losing slowly."""
    f = Stone(2, 2)
    img = f.blank()
    pixel.rect(img, 4, 11, 24, 7, TRIM[2])
    pixel.rect(img, 4, 11, 24, 1, TRIM[3])
    pixel.rect(img, 4, 17, 24, 2, TRIM[1])
    pixel.rect(img, 12, 19, 8, 9, TRIM[2])
    pixel.rect(img, 17, 19, 3, 9, TRIM[1])
    pixel.rect(img, 10, 27, 12, 3, TRIM[1])
    for x in range(8, 24, 2):
        for y in range(12, 17):
            if (x // 2 + y) % 2:
                pixel.rect(img, x, y, 2, 1, RAMP["leather"][1])
    men = f.blank()
    for x, y, tone in ((9, 11, "#2b2740"), (13, 13, "#2b2740"), (17, 10, "#2b2740"), (21, 12, "#2b2740"), (12, 15, "#ffffff"), (19, 15, "#ffffff")):
        pixel.rect(men, x, y - 2, 1, 3, tone)
        pixel.rect(men, x - 1, y, 3, 1, tone)
    return f.done([f.layer(img), men], (17, 30.4, 11, 1.4))
