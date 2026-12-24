"""Effects of the moves of Verbena Cay's enemies. They come from the left, where enemies stand."""

from __future__ import annotations


import numpy as np

import pixel
import steady
from effects import C, FEET, FX, RIG, S, arc, burst, disc, drop, flat, frame, lay, light, mote, puff, ribbon, ring, shrink, spokes, stone, streak
from make_enemies import claw
from palette import RAMPS

STRAW = """
....wWWw....
...wWWwww...
...rrrrrr...
.wWWwwwwwvv.
wWWwwwwwwvvv
..vvvvvvvv..
"""
STRAW_INK = dict(zip("vwW", RAMPS["canvas"][1:])) | {"r": RAMPS["red"][2]}
COIN = (".TT.\nTttS\nTtSS\n.SS.", ".T.\nTtS\nTtS\n.S.", "T\nt\nt\nS")
COIN_INK = {"T": RAMPS["brass"][4], "t": RAMPS["brass"][3], "S": RAMPS["brass"][2]}
FEATHER = ("..l.\n.lls\nllss\n.ls.\nq...", "lll..\n.llss\n...sq")


def thing(img: np.ndarray, rows: str, ink: dict[str, str], x: float, y: float) -> None:
    """A small solid thing with its outline, centered on x and y."""
    lines = rows.strip("\n").split("\n")
    lay(img, [RIG.grid(rows, ink, x - len(lines[0]) / 2, y - len(lines) / 2, line=False)])


def feather(img: np.ndarray, x: float, y: float, look: int) -> None:
    ramp = RAMPS["static"]
    pixel.grid(img, round(x) - 2, round(y) - 2, FEATHER[look % 2], {"l": ramp[3], "s": ramp[2], "q": ramp[0]})


def cling() -> list[np.ndarray]:
    """Tide-Slime: a wave rolls up, breaks over the target and clings to it in slow drops."""
    out = []
    # A wave from the left: back, crest, curl and foot, growing toward the target.
    for grow, x in ((0.45, 12), (0.8, 21), (1.0, 31)):
        img = frame()
        h, w = 46 * grow, 34 * grow
        at = lambda px, py: (x + px * w, FEET + 3 - py * h)
        back = ribbon([at(-0.75, 0.0), at(-0.45, 0.3), at(-0.25, 0.62), at(0.05, 0.9), at(0.4, 0.84), at(0.58, 0.6)], [w * 0.3, w * 0.5, w * 0.46, w * 0.36, w * 0.24, 2.4])
        foot = pixel.poly(S, S, [at(-0.9, -0.04), at(-0.5, 0.4), at(-0.1, 0.45), at(0.12, 0.18), at(0.55, -0.04)])
        mask = (back | foot) & (np.arange(S)[:, None] < FEET + 4)
        light(img, mask, "water", heart=0)
        ramp = FX["water"]
        flat(img, mask & arc(x - 0.06 * w, FEET + 3 - 0.36 * h, w * 0.5, h * 0.44, 150, 268, 4 * grow, 0.5), ramp[3])
        flat(img, mask & arc(x + 0.22 * w, FEET + 3 - 0.56 * h, w * 0.3, h * 0.24, 190, 372, 3 * grow + 1, 0.5), ramp[1])
        foam = pixel.shift(mask, 0, -1) & mask & ~pixel.shift(mask, 1, 2) & (np.arange(S)[None, :] > x - w * 0.3)
        flat(img, foam, ramp[4])
        for dx, dy, size in ((0.72, 0.5, 2), (0.62, 0.32, 1), (0.5, 1.02, 2), (0.8, 0.8, 0))[: 1 + round(grow * 3)]:
            drop(img, *at(dx, dy), size)
        out.append(img)
    # It breaks: a crown of water, the far side dark behind the near side.
    for tall, wide in ((1.0, 1.0), (0.55, 1.2)):
        img = frame()
        for high, phase, shade in ((46, 0.5, 2), (34, 0, 3)):
            up = (FEET - np.arange(S)[:, None] + 0.5) / (high * tall)
            half = (15 + 13 * steady.power(np.clip(up, 0, 1), 1.6)) * wide
            across = (np.arange(S)[None, :] + 0.5 - C) / half
            crown = (np.abs(across) <= 1) & (up <= 0.5 + 0.5 * (1 - steady.power(np.abs(steady.sin((across * 2.5 + phase) * np.pi)), 0.7))) & (up > -0.05)
            pixel.paint(img, pixel.grow(crown) & ~crown, FX["water"][1])
            pixel.paint(img, crown, FX["water"][shade])
            if shade == 3:
                flat(img, crown & ~shrink(crown), FX["water"][4])
                flat(img, crown & (up < 0.34 - 0.2 * np.abs(across)), FX["water"][4])
        light(img, ring(C, FEET, 21 * wide, 4.6, 2.4) & (np.arange(S)[:, None] >= FEET), "water", heart=1)
        for x, y, size in ((5, 13, 3), (17, 5, 3), (32, 3, 4), (47, 6, 3), (59, 12, 3), (11, 24, 1), (54, 25, 2)):
            drop(img, C + (x - C) * (1.1 if wide > 1 else 0.94), y + 24 * (1 - tall), size - (wide > 1))
        out.append(img)
    # Blue goo stays on the target and slides down in slow drops.
    blobs = ((19, 24, 6.5, 9), (45, 30, 7.5, 12), (30, 43, 6, 8))
    for step, (fall, thin) in enumerate(((0, 1.0), (11, 0.8))):
        img = frame()
        for x, y, r, long in blobs:
            y, r = min(y + fall, FEET - 6), r * thin
            goo = disc(x, y, r, r * 0.8) | disc(x - r * 0.7, y - r * 0.5, r * 0.5) | disc(x + r * 0.8, y - r * 0.3, r * 0.45)
            goo |= ribbon([(x - r * 0.5, y), (x - r * 0.5, y + r + long * 0.4 + step * 2)], [r * 0.6, r * 0.55]) | ribbon([(x + r * 0.4, y), (x + r * 0.4, y + r * 0.9 + long * 0.2)], [r * 0.6, r * 0.5])
            light(img, goo & (np.arange(S)[:, None] < FEET + 2), "water", heart=0)
            flat(img, disc(x - r * 0.3, y - r * 0.35, r * 0.5, r * 0.28), FX["water"][3])
            pixel.put(img, round(x - r * 0.5), round(y - r * 0.4), FX["water"][4])
            pixel.put(img, round(x - r * 0.5) + 1, round(y - r * 0.4), FX["water"][4])
        light(img, disc(C, FEET, 15 + step * 3, 3), "water", heart=1)
        out.append(img)
    img = frame()
    light(img, ring(C, FEET, 15, 3.4, 1.4, 5, 0.6, 0.2), "water", rim=False, heart=0)
    for x, y, size in ((24, 48, 2), (39, 45, 2), (32, 52, 1)):
        drop(img, x, y, size)
    return out + [img]


def pinch() -> list[np.ndarray]:
    """Stray Crab-Bot: one claw reaches in, opens and snaps shut."""
    out = []
    poses = ((9, 36, -20, 20, 1.5), (18, 34, -6, 74, 2.1), (22, 33, 0, 6, 2.1), (19, 33, 2, 12, 2.0), (9, 34, 4, 16, 1.7))
    for i, (x, y, turn, jaw, size) in enumerate(poses):
        img = frame()
        if i == 1:
            for dy in (-20, 20):
                light(img, arc(38, 33, 17, 22, -50 if dy < 0 else 50, -10 if dy < 0 else 10, 2, 0.3), "hit", heart=0)
        if i == 2:
            light(img, burst(43, 32, 20, 7, 8, 12, 1, 0.3), "hit")
        if i == 3:
            light(img, spokes(43, 32, 11, 21, 8, 12, 3.4, every=0.4), "hit", heart=1)
        if i == 4:
            light(img, spokes(43, 32, 17, 23, 8, 12, 2, every=0.3), "hit", rim=False, heart=0)
        lay(img, big_claw((x, y), turn, jaw, size, "roof"))
        if i >= 2:
            for k, (sx, sy) in enumerate(((52, 14), (58, 44), (36, 54), (47, 52))):
                push = (i - 2) * 3
                mote(img, 43 + (sx - 43) * (1 + push / 12), 32 + (sy - 32) * (1 + push / 12), 2 - (i > 2) - (i > 3), "light")
        out.append(img)
    img = frame()
    for x, y, size in ((58, 10, 1), (61, 48, 0), (34, 60, 0), (24, 14, 0), (50, 58, 1)):
        mote(img, x, y, size, "light")
    return out + [img]


def hat_snatch() -> list[np.ndarray]:
    """Wind-Imp: a whirl of wind takes a hat and a few coins and runs off with them."""
    out = []

    def whirl(img: np.ndarray, x: float, turns: int, spin: float, wide: float, top: float) -> None:
        """A small whirlwind of rings, narrow at the foot. Only the front of each ring is bright."""
        for k in range(turns):
            y = FEET - 1 - k * (FEET - top) / max(turns - 1, 1)
            r = wide * (0.35 + 0.65 * k / max(turns - 1, 1))
            lean = steady.sin(k * 0.9 + spin) * 2.4
            flat(img, ring(x + lean, y - 2, r, r * 0.3, 1.2, 3, 0.62, spin + k * 0.21) & (np.arange(S)[:, None] < y - 2), FX["wind"][1])
            light(img, arc(x + lean, y - 2, r, r * 0.3, 178 - spin * 20 % 40, 4, 3.4, 0.55), "wind", heart=2)

    for x, turns, wide, top in ((10, 3, 9, 38), (22, 5, 16, 22), (32, 6, 22, 12), (32, 6, 24, 9)):
        i = len(out)
        img = frame()
        whirl(img, x, turns, i * 1.3, wide, top)
        if i >= 2:
            a = i * 1.9
            thing(img, STRAW, STRAW_INK, x + steady.sin(a) * 10, 27 - i * 5)
            for k in range(3):
                b = a + 2.1 * k
                thing(img, COIN[(k + i) % 3], COIN_INK, x + steady.cos(b) * (15 + 2 * k), 44 - k * 8 - (i - 2) * 6)
        out.append(img)
    # Off to the left with it, the way the imp came.
    for i, x in enumerate((22, 9)):
        img = frame()
        for k, (y, long) in enumerate(((14, 26), (24, 34), (36, 30), (47, 20))):
            light(img, streak((x - 6 + k * 2, y), (x - 6 + k * 2 + long, y + 3 - k * 2), 3.2 - i, 0.25), "wind", heart=2 - i)
        thing(img, STRAW, STRAW_INK, x + 2, 16 - i * 3)
        for k in range(3 - i):
            thing(img, COIN[(k + i) % 3], COIN_INK, x + 12 + k * 9, 28 + k * 6 - i * 2)
        out.append(img)
    img = frame()
    for x, y, long in ((2, 20, 9), (10, 33, 12), (24, 44, 7)):
        light(img, streak((x, y), (x + long, y), 1.4, 0.3), "wind", rim=False, heart=0)
    mote(img, 34, 30, 2, "hit")
    return out + [img]


def dull_cry() -> list[np.ndarray]:
    """Grey Gull: a flat, colorless cry. Bands of grey with a thin red edge roll over the target."""
    out = []
    yy, xx = np.mgrid[0:S, 0:S]
    angle = np.degrees(steady.arctan2(yy + 0.5 - 30, xx + 0.5 + 6))
    for i in range(7):
        img = frame()
        for k in range(4):
            r = 16 + i * 11 - k * 12
            if not 10 <= r <= 64 or i == 6 and k < 2:
                continue
            band = ring(-6, 30, r, r, 5 if i < 5 else 3) & (np.abs(angle) < 38)
            if i >= 5:  # it breaks into dashes
                band &= np.abs(angle) % 19 > (6 if i == 5 else 12)
            flat(img, band, FX["static"][3 if k % 2 == 0 else 2])
            flat(img, band & ~pixel.shift(band, 1, 0), FX["static"][1])
            flat(img, band & ~pixel.shift(band, -1, 0), FX["edge"][2])
        if i >= 1:
            for k, (x, y) in enumerate(((19, 8), (34, 3), (48, 12))):
                fall = (i - 1) * 8
                if y + fall < 58 and (i < 6 or k < 2):
                    feather(img, x + steady.sin((i + k) * 1.6) * 3, y + fall, i + k)
        out.append(img)
    return out


def iron_blow() -> list[np.ndarray]:
    """Old Clamps: the great dredging claw comes down like a gate."""
    out = []
    hits = ((12, -6, 62, 40, 2.9), (24, 10, 74, 44, 3.4), (30, 29, 86, 8, 3.5), (30, 31, 88, 4, 3.5), (25, 14, 80, 22, 3.4))
    for i, (x, y, turn, jaw, size) in enumerate(hits):
        img = frame()
        if i < 2:
            flat(img, disc(C, FEET + 1, 8 + i * 8, 1.6 + i) & (np.indices((S, S)).sum(axis=0) % 2 == 0), "#2f4a4c")
            for k, dx in enumerate((-19, 2, 20)):
                if i:
                    light(img, streak((x + dx, 0), (x + dx + 3, 22 - k % 2 * 8), 2.4, 0.3), "hit", heart=1)
        if i == 2:
            light(img, burst(C, 47, 34, 15, 11, -90, 0.72, 0.3), "hit")
        if i >= 3:
            wide = 24 + (i - 3) * 6
            light(img, ring(C, FEET, wide, wide * 0.24, 3.4 - (i - 3)), "hit", heart=1)
        lay(img, big_claw((x, y), turn, jaw, size, "iron"))
        if i == 2:
            light(img, burst(C, 57, 24, 9, 9, -90, 0.55, 0.3) & (np.arange(S)[:, None] < 60), "hit")
        if i >= 3:
            cracks(img, i - 3)
            for k, (sx, up) in enumerate(((7, 20), (17, 31), (47, 33), (57, 18), (39, 26))):
                stone(img, sx + (sx - C) * 0.12 * (i - 3), FEET - up - (i - 3) * 4, k)
            for px, r in ((8, 5), (55, 5.4), (20, 3.4), (44, 3.6)):
                puff(img, px + (px - C) * 0.1 * (i - 3), FEET - 2, r)
        out.append(img)
    for i in range(3):
        img = frame()
        cracks(img, 2 + i)
        if i < 2:
            light(img, ring(C, FEET, 31 - i, 7, 1.6, 7, 0.55 - i * 0.2, 0.3), "hit", rim=False, heart=0)
        for px, r in ((5, 4.6), (58, 4.8), (17, 4), (47, 4.2), (32, 3))[: 5 - i * 2 + (i > 1)]:
            puff(img, px + (px - C) * 0.04 * i, FEET - 4 - i * 4, r - i * 1.1)
        for k, (sx, up) in enumerate(((4, 14), (13, 26), (51, 27), (60, 12))[: 4 - i]):
            if FEET - up + i * 13 < FEET:
                stone(img, sx, FEET - up + i * 13, k)
        out.append(img)
    return out


def big_claw(at: tuple[float, float], turn: float, jaw: float, size: float, ramp: str) -> list[np.ndarray]:
    """The crab-bot's claw, large enough for broad light and shade. Old Clamps' is iron with worn rivets."""
    layers = []
    *jaws, bolt = claw(RIG, at, turn, jaw, size)
    for layer in jaws:
        mask = layer[..., 3] == 255
        layer = RIG.tone(mask, RAMPS[ramp], lit=2, dark=round(size) + 1)
        inner = shrink(shrink(shrink(mask)))
        pixel.paint(layer, inner & ~pixel.shift(inner, 1, 1), RAMPS[ramp][3])
        if ramp == "iron":
            deep = shrink(shrink(mask))
            spots = np.argwhere(deep & ~pixel.shift(deep, -1, -1))
            for y, x in spots[4::9]:
                pixel.put(layer, int(x), int(y), RAMPS["brass"][2])
                pixel.put(layer, int(x) - 1, int(y) - 1, RAMPS["brass"][4])
        layers.append(RIG.layer(layer))
    knuckle = disc(at[0] - 2.4 * size, at[1], size * 1.1)
    metal = RIG.tone(knuckle, RAMPS["brass"])
    return layers + [RIG.layer(metal)]


def cracks(img: np.ndarray, age: int) -> None:
    """Broken ground under a heavy blow. It closes again from its ends."""
    lines = (((32, 56), (24, 58), (17, 56), (9, 59)), ((32, 56), (40, 58), (48, 55), (57, 58)), ((32, 56), (29, 61), (24, 63)), ((32, 56), (37, 60), (44, 62)))
    for points in lines:
        keep = max(len(points) - 1 - age // 2, 1)
        for a, b in list(zip(points, points[1:]))[:keep]:
            flat(img, RIG.stroke(a, b), FX["dust"][0])
            if age < 2:
                flat(img, RIG.stroke((a[0], a[1] + 1), (b[0], b[1] + 1)) & (img[..., 3] == 0), FX["dust"][3])


EFFECTS = {"en_tide_slime": cling, "en_stray_crab_bot": pinch, "en_wind_imp": hat_snatch, "en_grey_gull": dull_cry, "boss_old_clamps": iron_blow}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
