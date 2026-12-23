"""Draws the title picture: dawn over Verbena Cay, 640x240.

The middle 320 pixels carry the logo, the sun and the menu; wider phones see more of the
cliff on the left and the village on the right. The skiff, the windmill sails and the glints
on the water are separate pictures so that the scene can move them.
"""

from __future__ import annotations

import numpy as np

import pixel

W, H, SEA_Y = 640, 240, 134

SKY = ["#171b45", "#232757", "#373169", "#573f7b", "#864f85", "#b9637f", "#e28672", "#f6b176", "#fcdb98"]
SKY_AT = [0, 26, 48, 68, 86, 101, 113, 122, 129]
CLOUD = ["#6b4a82", "#9a5f8c", "#cf7f85", "#f3b08a", "#fde0b0"]
SEA = ["#c98a86", "#8f7a96", "#5a7ba0", "#38759c", "#27668f", "#1e567e", "#18476c", "#133a5b"]
SEA_AT = [0, 3, 8, 16, 28, 46, 68, 90]
ROCK = ["#2b2440", "#463755", "#6b5268", "#96757c", "#c9a08f"]
LEAF = ["#1f3a3f", "#2c5a48", "#418052", "#6fa85a", "#b3cf6e"]
SAND = ["#a8765f", "#d9a878", "#f2dda8"]
MOSS = ["#1f6b62", "#3fb58c", "#7cf2b4", "#d6ffe6"]
WALL = ["#8d6f8a", "#cbb0b0", "#f3e6cf"]
ROOF = ["#6b2b33", "#a34433", "#c8603a", "#ec9258"]
WOOD = ["#3b2438", "#6b4238", "#9c6a48", "#cf9c68"]
GLOW = ["#ffc764", "#fff3c0"]
BLUE = "#6fb7ff"


def bands(img: np.ndarray, colors: list[str], starts: list[int], y0: int, y1: int) -> None:
    """Flat bands. Each border gets two rows of broken pixels, as on a 16-bit console."""
    for i, (color, start) in enumerate(zip(colors, starts)):
        pixel.rect(img, 0, y0 + start, W, y1 - y0 - start, color)
        if i:
            y = y0 + start
            pixel.paint(img, _rows(y - 2, lambda x: x % 4 == 0), color)
            pixel.paint(img, _rows(y - 1, lambda x: x % 2 == 1), color)


def _rows(y: int, keep) -> np.ndarray:
    m = np.zeros((H, W), bool)
    if 0 <= y < H:
        m[y] = keep(np.arange(W))
    return m


def cumulus(img: np.ndarray, rng: np.random.Generator, cx: int, base: int, width: int, height: int) -> None:
    """A trade-wind cloud: a few large lobes whose edges break into small puffs, on a flat foot.
    The light falls from above and a little from the left."""
    lobes = []
    n = max(3, width // 24)
    for i in range(n):
        t = (i + 0.5) / n * 2 - 1 + rng.uniform(-0.12, 0.12)
        r = height * (0.30 + 0.24 * (1 - t * t)) * rng.uniform(0.85, 1.12)
        lobes.append((cx + t * (width / 2 - r * 0.8), base - r * 0.35 - (1 - t * t) * (height * 0.95 - r * 1.35), r))
    lobes.sort(key=lambda v: v[1])
    yy, xx = np.mgrid[0:H, 0:W]
    lit = np.full((H, W), -9.0)
    for x, y, r in lobes:
        puffs = [(x, y, r)]
        for k in range(int(9 + r * 0.6)):
            a = np.pi * (-1.12 + 1.24 * k / (8 + r * 0.6)) + rng.uniform(-0.1, 0.1)
            pr = r * rng.uniform(0.20, 0.36)
            puffs.append((x + np.cos(a) * (r - pr * 0.35), y + np.sin(a) * (r - pr * 0.35), pr))
        for px, py, pr in puffs:
            dx, dy = (xx + 0.5 - px) / pr, (yy + 0.5 - py) / pr
            inside = dx * dx + dy * dy <= 1
            whole_lobe = -0.45 * (xx - x) / r - 0.75 * (yy - y) / r
            own = -0.45 * dx - 0.75 * dy
            value = 0.60 * whole_lobe + (0.32 * own if pr < r else 0) + 0.45 * (base - yy) / height - 0.10
            lit[inside] = value[inside]
    lit[base:] = -9.0
    for shade, least in enumerate((-8.0, -0.16, 0.12, 0.42, 0.74)):
        pixel.paint(img, lit >= least, CLOUD[shade])


def streaks(img: np.ndarray, rng: np.random.Generator, x0: int, x1: int, y0: int, y1: int, count: int) -> None:
    """Thin bars of cloud low over the horizon, lit from beneath by the sun."""
    for _ in range(count):
        length = int(rng.integers(12, 40))
        x, y = int(rng.integers(x0, x1 - length)), int(rng.integers(y0, y1))
        pixel.rect(img, x + 3, y - 1, length - 9, 1, CLOUD[2])
        pixel.rect(img, x, y, length, 1, CLOUD[1])
        pixel.rect(img, x + 4, y + 1, length - 6, 1, CLOUD[4])


def sky(img: np.ndarray, rng: np.random.Generator) -> None:
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    for _ in range(70):
        x, y = int(rng.integers(0, W)), int(rng.integers(2, 52))
        pixel.put(img, x, y, "#c9b8e0" if rng.random() < 0.3 else "#6f64a0")
    for r, color in ((44, "#fbc987"), (37, "#fddf9f"), (30, "#fff3c4")):
        pixel.paint(img, pixel.disc(W, H, 320, SEA_Y + 2, r), color)
    streaks(img, rng, 214, 296, 112, 130, 7)
    streaks(img, rng, 350, 440, 110, 130, 8)
    for cx, base, w, h in ((214, 112, 92, 26), (438, 108, 76, 22), (72, 98, 150, 54), (560, 90, 176, 60)):
        cumulus(img, rng, cx, base, w, h)


def dash(img: np.ndarray, x: int, y: int, length: int, color: str) -> None:
    pixel.rect(img, x, y, length, 1, color)


def sea(img: np.ndarray, rng: np.random.Generator) -> None:
    bands(img, SEA, SEA_AT, SEA_Y, H)
    for y in range(SEA_Y + 2, H):
        depth = (y - SEA_Y) / (H - SEA_Y)
        band = sum(1 for s in SEA_AT if y - SEA_Y >= s) - 1
        for _ in range(int(11 - depth * 5)):
            x = int(rng.integers(-10, W))
            length = int(3 + depth * 13 * rng.uniform(0.6, 1.4))
            light = rng.random() < 0.55
            pick = max(band - 1, 0) if light else min(band + 1, len(SEA) - 1)
            dash(img, x, y, length, SEA[pick])
            if depth > 0.3 and light:
                dash(img, x + 2, y - 1, max(length - 5, 1), SEA[pick])
    for x in range(W):
        if (x * 7) % 5 < 3:
            pixel.put(img, x, SEA_Y, SKY[8] if abs(x - 320) < 70 else SEA[0])


def glints(frames: int = 4) -> np.ndarray:
    """The sun's path on the water, as `frames` pictures stacked from top to bottom."""
    h = H - SEA_Y
    out = pixel.new(W, h * frames)
    rng = np.random.default_rng(77)
    sparks = []
    for y in range(1, h, 1):
        half = 26 + y * 0.42
        for _ in range(4 if y < 26 else 3 if y < 60 else 2):
            sparks.append((rng.normal(320, half * 0.52), y, int(2 + y * 0.09 * rng.uniform(0.5, 1.5)), int(rng.integers(0, frames)), half))
    for f in range(frames):
        for x, y, length, phase, half in sparks:
            step = (f + phase) % frames
            if abs(x - 320) > half or step == 3:
                continue
            color = ["#fff3c4", "#fcdb98", "#f0a878"][step] if y < 60 else ["#fcdb98", "#e59a7d", "#a87f92"][step]
            pixel.rect(out, int(x) - length // 2, f * h + y, length, 1, color)
    return out


def ridge(points: list[tuple[int, int]], rough: float, rng: np.random.Generator) -> np.ndarray:
    """Height of the land for every column, through `points`, with small bumps."""
    xs, ys = zip(*points)
    line = np.interp(np.arange(W), xs, ys, left=H * 2, right=H * 2)
    bumps = np.interp(np.arange(W), np.arange(0, W + 7, 7), rng.uniform(-rough, rough, W // 7 + 2))
    return np.round(line + bumps)


def under(line: np.ndarray, foot: np.ndarray | int) -> np.ndarray:
    yy = np.arange(H)[:, None]
    return (yy >= line[None, :]) & (yy < (foot if isinstance(foot, int) else foot[None, :]))


def bushes(img: np.ndarray, land: np.ndarray, line: np.ndarray, rng: np.random.Generator,
           ramp: list[str], count: int, size: tuple[float, float]) -> None:
    """Rounds of leaves over a hill, drawn from the back to the front."""
    cols = np.nonzero(land.any(axis=0))[0]
    spots = []
    for _ in range(count):
        x = int(rng.choice(cols))
        rows = np.nonzero(land[:, x])[0]
        spots.append((x, int(rows[0] + (rows[-1] - rows[0]) * rng.random() ** 1.3)))
    for x, y in sorted(spots, key=lambda p: p[1]):
        r = rng.uniform(*size)
        cover = pixel.disc(W, H, x, y, r) & (land | (np.arange(H)[:, None] < line[None, :]))
        pixel.paint(img, cover, ramp[0])
        pixel.paint(img, pixel.disc(W, H, x - r * 0.12, y - r * 0.16, r * 0.84) & cover, ramp[1])
        pixel.paint(img, pixel.disc(W, H, x - r * 0.26, y - r * 0.32, r * 0.58) & cover, ramp[2])
        if r > 3:
            pixel.paint(img, pixel.disc(W, H, x - r * 0.42, y - r * 0.46, r * 0.26) & cover, ramp[3])


def facets(img: np.ndarray, face: np.ndarray, x0: int, x1: int, foot: int, rng: np.random.Generator) -> None:
    """Upright blocks of rock, each lit on its left and in shade on its right."""
    yy, xx = np.mgrid[0:H, 0:W]
    pixel.paint(img, face, ROCK[2])
    top = int(np.nonzero(face.any(axis=1))[0][0])
    edges = [x0]
    while edges[-1] < x1:
        edges.append(edges[-1] + int(rng.integers(6, 16)))
    for a, b in zip(edges, edges[1:]):
        lean = rng.uniform(-0.12, 0.2)
        left = a + (yy - top) * lean
        inside = face & (xx >= left) & (xx < left + (b - a))
        pixel.paint(img, inside & (xx < left + (b - a) * 0.34), ROCK[3])
        pixel.paint(img, inside & (xx < left + 1.5) & ((yy + a) % 11 < 7), ROCK[4])
        pixel.paint(img, inside & (xx > left + (b - a) * 0.72), ROCK[1])
        cut = int(rng.integers(top + 8, foot))
        pixel.paint(img, inside & (yy == cut) & (xx > left + 2), ROCK[1])
        pixel.paint(img, inside & (yy == cut + 1) & (xx > left + 2) & (xx < left + (b - a) * 0.7), ROCK[4])
    pixel.paint(img, face & (yy >= foot - 3), ROCK[0])
    pixel.paint(img, face & (yy == foot - 4) & (xx % 5 < 3), ROCK[1])
    # Foam where the swell meets the rock.
    for x in np.nonzero(face[foot - 1])[0]:
        if rng.random() < 0.62:
            pixel.put(img, int(x), foot - 1 + int(rng.random() < 0.35), "#a8c4d0" if rng.random() < 0.6 else "#e8dcd8")


def cliff(img: np.ndarray, rng: np.random.Generator) -> None:
    """The north point: layered rock, a green-lit cave mouth and jungle on top."""
    top = ridge([(0, 82), (50, 76), (104, 84), (140, 96), (176, 104), (198, 118), (214, 137), (220, 150)], 2.5, rng)
    yy, xx = np.mgrid[0:H, 0:W]
    facets(img, under(top, 152), 0, 224, 152, rng)
    # The cave: a dark mouth inside a mossy lip, light growing toward the water.
    cx, cy = 156, 150
    for r, color in ((19, ROCK[1]), (16.5, MOSS[0]), (14.5, "#123b45"), (11.5, MOSS[0]), (8, MOSS[1]), (4.6, MOSS[2])):
        m = ((xx + 0.5 - cx) / r) ** 2 + ((yy + 0.5 - cy) / (r * 1.28)) ** 2 <= 1
        pixel.paint(img, m & (yy < 152), color)
    pixel.paint(img, pixel.disc(W, H, cx - 0.5, cy - 1, 2.2) & (yy < 152), MOSS[3])
    for x, y in ((139, 133), (144, 127), (166, 126), (172, 134), (150, 124), (175, 142), (136, 142)):
        pixel.rect(img, x, y, 2, 1, MOSS[2])
        pixel.put(img, x, y + 1, MOSS[1])
    for i, (y, w) in enumerate(((153, 20), (155, 16), (157, 18), (160, 12), (163, 14), (167, 8), (171, 9))):
        dash(img, cx - w // 2 + (i % 3) * 3 - 3, y, w, MOSS[1] if i % 2 else MOSS[0])
    green = under(top - 2, top + 12 + 4 * np.sin(np.arange(W) / 9))
    green &= xx < 205
    pixel.paint(img, green, LEAF[1])
    bushes(img, green, top, rng, LEAF, 170, (3.0, 6.5))
    for x, y in ((230, 151), (243, 153)):
        h = 17 if x == 230 else 8
        stack = pixel.poly(W, H, [(x - 7, y), (x - 4, y - h * 0.7), (x - 1, y - h), (x + 3, y - h * 0.8), (x + 6, y)])
        pixel.paint(img, stack, ROCK[1])
        pixel.paint(img, stack & (xx < x - 1), ROCK[3])
        pixel.paint(img, stack & (yy >= y - 2), ROCK[0])


COTTAGE = """
.....kkkkkkkkkk.....
....k3333333332k....
...k333222222221k...
..k33222222222211k..
.k3322222222222211k.
k332222222222222111k
kkkkkkkkkkkkkkkkkkkk
..kccccccccccccbak..
..kcggcccmmccggbak..
..kcgGcccmmccGgbak..
..kcccccCmmccccbak..
..kbbbbbbmmbbbbaak..
.kwwwwwwwwwwwwwwwwk.
..kv.kv..kv..kv.kv..
..kv.kv..kv..kv.kv..
..kv.kv..kv..kv.kv..
"""
SMALL = """
....kkkkkkk....
...k3333332k...
..k332222221k..
.k33222222211k.
kkkkkkkkkkkkkkk
..kcccccccbak..
..kcgGcmmcbak..
..kcggcmmcbak..
..kbbbbmmbaak..
.kwwwwwwwwwwwk.
..kv.kv..kv.kv.
..kv.kv..kv.kv.
"""
COT = {"k": "#3a2036", "3": ROOF[3], "2": ROOF[2], "1": ROOF[1], "c": WALL[2], "C": WALL[1], "b": WALL[1], "a": WALL[0],
       "g": GLOW[0], "G": GLOW[1], "m": WOOD[1], "w": WOOD[2], "v": WOOD[1]}
MILL = """
.....kkkkk.....
....k33221k....
...k3322211k...
..k332222111k..
..kkkkkkkkkkk..
...kcccccbak...
...kccccbbak...
...kccmmbbak...
...kccmmbbak...
...kcccccbak...
..kccccccbbak..
..kcccccccbak..
..kccgGcccbak..
..kccggccbbak..
..kcccccccbak..
.kccccccccbbak.
.kcccccccccbak.
.kccccmmmcbbak.
.kccccmmmccbak.
.kbbbbmmmbbaak.
"""
LIGHT = """
....kkk....
...k322k...
..k32221k..
..kkkkkkk..
..kGgggGk..
..kGgggGk..
..kkkkkkk..
.kwwwwwwwk.
..kccccak..
..kcccbak..
..k22211k..
..k22211k..
..kcccbak..
..kccmbak..
..kcccbak..
..k22211k..
..k22211k..
..kcccbak..
.kccccbbak.
.kcccccbak.
.kccmccbak.
.k2222211k.
.k2222211k.
.kcccccbak.
.kcccccbak.
.kcccccbak.
kccccccbbak
kcccmmcbbak
kbbbmmbbaak
"""


def palm(img: np.ndarray, x: int, y: int, h: int, lean: int) -> None:
    for i in range(h):
        px = x + round(lean * (i / h) ** 1.8)
        pixel.put(img, px, y - i, WOOD[2])
        pixel.put(img, px + 1, y - i, WOOD[0])
    tx, ty = x + lean, y - h
    for dx, dy, n in ((-1, -0.35, 9), (-1, 0.25, 9), (1, -0.35, 9), (1, 0.25, 9), (-0.55, -0.8, 6), (0.55, -0.8, 6)):
        for i in range(n):
            fx, fy = round(tx + dx * i), round(ty + dy * i + 0.07 * i * i)
            pixel.put(img, fx, fy, LEAF[3] if dx < 0 else LEAF[2])
            pixel.put(img, fx, fy + 1, LEAF[1])


def village(img: np.ndarray, rng: np.random.Generator) -> None:
    yy, xx = np.mgrid[0:H, 0:W]
    far = ridge([(470, 134), (506, 112), (548, 92), (596, 84), (639, 90)], 2.0, rng)
    land = under(far, 150)
    pixel.paint(img, land, LEAF[1])
    haze = ["#4a4a6b", "#56607a", "#6b7a85", "#8a9a8c", "#b3cf6e"]
    pixel.paint(img, land, haze[1])
    bushes(img, land, far, rng, haze, 160, (3.0, 6.0))
    near = ridge([(424, 146), (442, 130), (468, 118), (500, 110), (528, 114), (560, 122), (600, 112), (639, 106)], 1.6, rng)
    land = under(near, 158)
    pixel.paint(img, land, LEAF[2])
    bushes(img, land, near, rng, LEAF, 330, (2.6, 6.2))
    # Open grass where the windmills stand.
    for cx, cy, rx, ry in ((497, 114, 20, 6), (606, 114, 22, 6)):
        m = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
        pixel.paint(img, m & (yy > cy - 3), LEAF[3])
        pixel.paint(img, m & (yy > cy + 2), LEAF[2])
        pixel.paint(img, m & (yy > cy - 3) & ((xx * 3 + yy * 5) % 11 == 0), LEAF[4])
    pixel.grid(img, 489, 94, MILL, COT)
    pixel.grid(img, 599, 93, MILL, COT)
    # The lighthouse on its headland, at the near end of the bay.
    crown = ridge([(405, 157), (409, 148), (416, 141), (428, 138), (444, 139), (456, 146), (468, 157)], 0.8, rng)
    facets(img, under(crown, 158), 404, 470, 158, rng)
    grass = under(crown - 1, crown + 3 + np.round(np.sin(np.arange(W) / 2.3)))
    pixel.paint(img, grass, LEAF[2])
    pixel.paint(img, under(crown - 1, crown + 1), LEAF[3])
    pixel.grid(img, 423, 110, LIGHT, COT)
    # The beach, then cottages on stilts with their feet in the shallows.
    shore = np.round(156 + 3 * np.sin(np.arange(W) / 23) + np.where(np.arange(W) < 470, (470 - np.arange(W)) * 0.1, 0))
    beach = under(shore - 7, shore) & (xx > 452)
    pixel.paint(img, beach, SAND[1])
    pixel.paint(img, beach & under(shore - 7, shore - 3), SAND[2])
    pixel.paint(img, under(shore, shore + 1) & (xx > 448), "#fff3d8")
    pixel.paint(img, under(shore + 1, shore + 3) & (xx > 444), "#3fc1c0")
    pixel.paint(img, under(shore + 3, shore + 5) & (xx > 440) & ((xx + yy * 3) % 6 < 4), "#2f9bb0")
    for x, y, h, lean in ((478, 152, 20, -5), (541, 151, 24, 6), (575, 152, 18, -4), (631, 150, 25, 5)):
        palm(img, x, y, h, lean)
    pixel.grid(img, 484, 143, SMALL, COT)
    pixel.grid(img, 508, 145, COTTAGE, COT)
    pixel.grid(img, 545, 143, SMALL, COT)
    pixel.grid(img, 566, 146, COTTAGE, COT)
    pixel.grid(img, 606, 144, COTTAGE, COT)
    # The pier, running out from the beach toward the viewer.
    for i in range(20):
        y, half = 156 + i, 4 + i * 0.16
        x = 536 - i * 0.55
        x0, wide = round(x - half), round(half * 2)
        if i >= 16:
            pixel.rect(img, x0, y, wide, 1, WOOD[1] if i == 16 else WOOD[0])
            if i > 16:
                pixel.rect(img, x0 + 1, y, wide - 2, 1, SEA[5])
            continue
        pixel.rect(img, x0, y, wide, 1, WOOD[3] if i % 3 else WOOD[2])
        pixel.put(img, x0, y, WOOD[1])
        pixel.put(img, x0 + wide - 1, y, WOOD[1])
        if i % 5 == 2:
            for px in (x0 - 1, x0 + wide):
                pixel.rect(img, px, y - 3, 1, 6, WOOD[0])
    # Lantern lines: amber for people at home, blue for people at sea.
    for x0, y0, x1, y1 in ((500, 146, 512, 146), (526, 146, 550, 145), (560, 146, 570, 147), (584, 147, 610, 146)):
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            y = round(y0 + (y1 - y0) * t + 5 * 4 * t * (1 - t) * 0.6)
            pixel.put(img, x, y, WOOD[0])
            if (x - x0) % 4 == 2:
                color = BLUE if (x // 4) % 3 == 0 else GLOW[0]
                pixel.put(img, x, y + 1, color)
                pixel.put(img, x, y + 2, color)
    # Warm window light, broken up on the water.
    for x in (490, 514, 552, 573, 613, 622):
        for i, y in enumerate((163, 166, 169, 173)):
            dash(img, x + (i % 2) * 2 - 1, y, 4 - i // 2, GLOW[0] if i < 2 else "#c98a86")


# Ellie at the tiller, Sophie amidships and very pleased, Champ up in the bow.
ELLIE = """
....hhhh....
...hhhhhh...
..hhGGGGG...
.hhhhhfff...
hhh.hfeffe..
hh..hfffff..
h....ffff...
...kccck....
..kccccck...
..kcgccgffff
..kggggggk..
..kgggggk...
..kgggggk...
..kgggggk...
"""
SOPHIE = """
...rr..rr...
...rrrrrrR..
..rrrerrrrn.
..rrrrrrwww.
..rrrrrwpw..
..RrqqqqqR..
..RrrqqqR...
.RrrrraarR..
.RrrrrrrrR..
.RrrrrrrrR..
.RrrrrrrrR..
"""
CHAMP = """
............bb.bb.
............bbbbb.
B..........bbbebbn
.b.........bbbwwww
.bb........bttbww.
..bb.......btttt..
..bbbBbbBbbbttt...
..bBbbBbbBbbbb....
..bbBbbBbbBbbw....
..bbbbbbbbbbbw....
..bb.bb...bb.bb...
..bb.bb...bb.bb...
"""
CREW = {"h": "#b08a55", "G": "#3f9a5a", "f": "#f0c39b", "e": "#3a2036", "c": "#e6d8b4", "g": "#3f7a45", "k": "#3a2036",
        "r": "#a85a34", "R": "#74382a", "n": "#3a2036", "w": "#f3e6cf", "p": "#e0707a", "q": "#d2413f", "a": GLOW[0],
        "b": "#9a6238", "B": "#4a2f20", "t": "#36a6a4"}


def boat() -> np.ndarray:
    w, h = 72, 66
    img = pixel.new(w, h)
    line = "#3a2036"
    yy, xx = np.mgrid[0:h, 0:w]
    main_sail = pixel.poly(w, h, [(34, 3), (34, 31), (8, 31), (13, 24), (21, 15), (29, 6)])
    jib = pixel.poly(w, h, [(38, 7), (46, 16), (54, 25), (61, 32), (38, 30)])
    for sail in (main_sail, jib):
        pixel.paint(img, pixel.grow(sail), line)
        pixel.paint(img, sail, "#f3d9b4")
        pixel.paint(img, sail & ~pixel.shift(sail, 4, 1), "#fff3d8")
        pixel.paint(img, sail & ~pixel.shift(sail, -3, -2), "#d9a98f")
        pixel.paint(img, sail & (yy % 8 == 6) & (xx % 2 == 0), "#d9a98f")
    pixel.rect(img, 34, 1, 4, 47, line)
    pixel.rect(img, 35, 2, 1, 46, WOOD[3])
    pixel.rect(img, 36, 2, 1, 46, WOOD[1])
    pixel.rect(img, 6, 32, 30, 1, WOOD[2])
    pixel.rect(img, 6, 33, 30, 1, line)
    # Her staff leans on the stern, with the small green lantern at its top.
    for i in range(18):
        pixel.put(img, 20 + i // 9, 49 - i, WOOD[2])
    pixel.grid(img, 19, 34, ".M.\nMLM\n.M.", {"M": MOSS[1], "L": MOSS[3]})
    pixel.grid(img, 7, 35, ELLIE, CREW)
    pixel.grid(img, 22, 38, SOPHIE, CREW)
    pixel.grid(img, 41, 37, CHAMP, CREW)
    hull = pixel.poly(w, h, [(1, 46), (6, 49), (60, 49), (70, 44), (66, 53), (58, 60), (12, 60), (5, 55)])
    pixel.paint(img, pixel.grow(hull), line)
    pixel.paint(img, hull, WOOD[2])
    pixel.paint(img, hull & ~pixel.shift(hull, 0, 2), WOOD[3])
    for y in (52, 55, 58):
        pixel.paint(img, hull & (yy == y), WOOD[1])
    pixel.paint(img, hull & (yy > 56) & (yy != 58), "#80523f")
    pixel.paint(img, hull & (yy > 50) & (yy < 52), "#3f9a8a")
    for x, y, length in ((0, 61, 12), (16, 62, 22), (42, 61, 16), (60, 60, 11), (8, 63, 18), (34, 64, 24)):
        pixel.rect(img, x, y, length, 1, "#a8d0d8" if y < 62 else "#5f9dbb")
    return img


def blades(frames: int = 4) -> np.ndarray:
    """Four canvas sails, drawn at `frames` turns of an eighth each, side by side."""
    size = 29
    out = pixel.new(size * frames, size)
    c = size / 2
    for f in range(frames):
        for arm in range(4):
            a = np.radians(arm * 90 + f * 90 / frames + 12)
            ux, uy = np.sin(a), -np.cos(a)
            px, py = -uy, ux
            sail = [(c + ux * r + px * s, c + uy * r + py * s) for r, s in ((3.5, 0.2), (13.4, 0.2), (13.4, 4.0), (4.5, 3.2))]
            spar = [(c + ux * r + px * s, c + uy * r + py * s) for r, s in ((0, -0.7), (14.2, -0.7), (14.2, 0.6), (0, 0.6))]
            part = pixel.new(size, size)
            m = pixel.poly(size, size, sail)
            pixel.paint(part, m, WALL[2])
            pixel.paint(part, m & ~pixel.shift(m, -1, -1), WALL[1])
            pixel.paint(part, pixel.poly(size, size, spar), WOOD[1])
            pixel.over(out, part, f * size, 0)
        pixel.rect(out, f * size + 13, 13, 3, 3, WOOD[0])
        pixel.put(out, f * size + 13, 13, WOOD[3])
    return out


def main() -> None:
    rng = np.random.default_rng(2026)
    img = pixel.new(W, H)
    sky(img, rng)
    sea(img, rng)
    cliff(img, rng)
    village(img, rng)
    pixel.save(img, "story/title/back.png")
    pixel.save(glints(), "story/title/glints.png")
    pixel.save(boat(), "story/title/skiff.png")
    pixel.save(blades(), "story/title/windmill_sails.png")
    print("title written:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
