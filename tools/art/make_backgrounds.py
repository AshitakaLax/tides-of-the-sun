"""Draws battle backgrounds, 640x240. The middle 320 pixels must make sense alone.

The ground starts at y = 120. Between y = 150 and 225 it stays pale and calm, because the fighters
stand there; the detail sits at the far edge, in the bottom corners and beyond x = 160 and 480.
"""

from __future__ import annotations

import math

import numpy as np

import palette
import pixel
import steady
from scenery import H, W, bands, bushes, cumulus, facets, ridge, under

RAMP, mix = palette.RAMPS, palette.mix
SEA_Y, GROUND_Y = 92, 120
YY, XX = np.mgrid[0:H, 0:W]

SKY = ["#4f93cf", "#64a6da", "#7cbae2", "#98cce8", "#b8dcea", "#d8e9e2", "#f3efd2"]
SKY_AT = [0, 20, 38, 54, 67, 78, 86]
CLOUD = ["#93a9cf", "#b9c6e0", "#dfe3ec", "#f8f1e4", "#fffdf4"]
SEA = [mix(RAMP["deep"][3], SKY[5], 0.35), mix(RAMP["deep"][3], RAMP["shallow"][2], 0.35), mix(RAMP["deep"][2], RAMP["shallow"][1], 0.45), RAMP["shallow"][1]]
HAZE = SKY[4]
FAR_LEAF = [mix(c, HAZE, 0.42) for c in RAMP["leaf"][:4]]
NEAR_LEAF = [mix(c, HAZE, 0.2) for c in RAMP["leaf"][:4]]
STONE = [mix(c, HAZE, 0.22) for c in RAMP["rock"][:2]] + [mix(c, SKY[6], 0.3) for c in RAMP["rock"][2:]]


def noise(rng: np.random.Generator, u: np.ndarray, v: np.ndarray) -> np.ndarray:
    """Soft random hills between -1 and 1, one per unit of u and v."""
    grid = rng.uniform(-1, 1, (64, 64))
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    top = grid[j % 64, i % 64] * (1 - a) + grid[j % 64, (i + 1) % 64] * a
    low = grid[(j + 1) % 64, i % 64] * (1 - a) + grid[(j + 1) % 64, (i + 1) % 64] * a
    return top * (1 - b) + low * b


def far_shore(img: np.ndarray, rng: np.random.Generator) -> None:
    """Verbena Cay seen from its reef: white cliff with the lit cave, windmill hill, lighthouse and cove."""
    back = ridge([(352, 93), (382, 78), (424, 66), (470, 60), (520, 52), (580, 44), (639, 48)], 1.4, rng)
    land = under(back, SEA_Y + 1)
    pixel.paint(img, land, FAR_LEAF[1])
    bushes(img, land, back, rng, FAR_LEAF, 260, (2.0, 4.6))
    front = ridge([(404, 94), (430, 84), (470, 79), (520, 74), (570, 78), (639, 70)], 1.2, rng)
    land = under(front, SEA_Y + 3)
    pixel.paint(img, land, NEAR_LEAF[1])
    bushes(img, land, front, rng, NEAR_LEAF, 300, (1.6, 4.0))
    for x in (452, 520, 592):
        windmill(img, x, int(back[x]) - 7)
    # The sea cave's cliff, at the near end of the island.
    crown = ridge([(338, 94), (343, 84), (352, 78), (372, 76), (394, 80), (410, 88), (418, 95)], 0.7, rng)
    facets(img, under(crown, SEA_Y + 3), 336, 420, SEA_Y + 3, rng, STONE, ("#e8f6f0", "#ffffff"))
    pixel.paint(img, under(crown - 1, crown + 2 + np.round(steady.sin(np.arange(W) / 2.1))), NEAR_LEAF[2])
    pixel.paint(img, under(crown - 1, crown), NEAR_LEAF[3])
    for rx, ry, color in ((5.6, 8, STONE[1]), (4.6, 7, RAMP["moss"][0]), (3.2, 5, RAMP["moss"][1]), (1.8, 3, RAMP["moss"][3])):
        pixel.paint(img, (((XX + 0.5 - 366) / rx) ** 2 + ((YY + 0.5 - 95) / ry) ** 2 <= 1) & (YY < SEA_Y + 3), color)
    # Beach, stilt houses and the lighthouse that stands over the cove.
    beach = under(np.full(W, SEA_Y), SEA_Y + 3) & (XX > 416)
    pixel.paint(img, beach, RAMP["sand"][3])
    pixel.paint(img, beach & (YY == SEA_Y + 2) & (XX % 7 < 5), RAMP["sand"][2])
    for x in (432, 445, 463, 488, 502, 531, 556, 574, 603, 622):
        house(img, x, SEA_Y + 1 - (x % 3 == 0))
    lighthouse(img, 412, 67)


def windmill(img: np.ndarray, x: int, y: int) -> None:
    wall, roof, line = RAMP["cream"], RAMP["roof"], mix(RAMP["umber"][1], HAZE, 0.25)
    pixel.grid(img, x - 3, y, "..kkk..\n.kRrrk.\nkRrrrrk\n.kWWwk.\n.kWWwk.\n.kWWwk.\n.kWWwk.\nkWWWwwk\nkWWWwwk", {"k": line, "R": roof[3], "r": roof[2], "W": wall[3], "w": wall[2]})
    for dx, dy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        for i in range(1, 7):
            pixel.put(img, x + dx * i, y + 3 + dy * i, line)
            if i > 2:
                pixel.put(img, x + dx * i + dy, y + 3 + dy * i, wall[3])


def house(img: np.ndarray, x: int, y: int) -> None:
    wall, roof, line = RAMP["cream"], RAMP["roof"], mix(RAMP["umber"][1], HAZE, 0.2)
    pixel.grid(img, x - 4, y - 6, "..kkkkk..\n.kRRrrrk.\nkRrrrrrrk\n.WWWWWww.\n.WkWkkWw.\n.wwwwwww.\n.k..k..k.", {"k": line, "R": roof[3], "r": roof[2], "W": wall[3], "w": wall[2]})


def lighthouse(img: np.ndarray, x: int, y: int) -> None:
    wall, roof, line = RAMP["cream"], RAMP["roof"], mix(RAMP["umber"][1], HAZE, 0.2)
    rows = "...k...\n..kRk..\n.kRrrk.\n.kGGgk.\n.kkkkk.\n.kWWwk.\n.kWWwk.\n.kRrrk.\n.kRrrk.\n.kWWwk.\n.kWWwk.\nkWWWwwk\nkRRrrrk\nkRRrrrk\nkWWWwwk\nkWWWwwk\nkWWkwwk\nkWWkwwk"
    pixel.grid(img, x - 3, y, rows, {"k": line, "R": roof[3], "r": roof[2], "W": wall[3], "w": wall[2], "G": RAMP["amber"][4], "g": RAMP["amber"][3]})


def open_sea(img: np.ndarray, rng: np.random.Generator) -> None:
    bands(img, SEA, [0, 4, 10, 17], SEA_Y, GROUND_Y + 12)
    pixel.paint(img, (YY == SEA_Y) & (XX % 5 < 3), SKY[5])
    for y in range(SEA_Y + 2, GROUND_Y):
        level = sum(y - SEA_Y >= s for s in (0, 4, 10, 17)) - 1
        for _ in range(9):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 6 + (y - SEA_Y) // 2))
            pixel.rect(img, x, y, n, 1, SEA[max(level - 1, 0)] if rng.random() < 0.6 else SEA[min(level + 1, 3)])


def static_tide(img: np.ndarray, rng: np.random.Generator) -> None:
    """The Static Tide on the left horizon: grey water with a silent grey bank on it, edged in red."""
    s, red = RAMP["static"], RAMP["static_edge"]
    x = np.arange(W)
    reach = 250 + 24 * steady.sin(np.arange(H) * 0.9) - np.clip(np.arange(H) - SEA_Y, 0, 30) * 4.5
    water = (XX < reach[:, None]) & (YY >= SEA_Y) & (YY < GROUND_Y - 4)
    broken = (XX > reach[:, None] - 60) & ((XX + YY * 3) % 4 < 2)
    pixel.paint(img, water & ~broken, mix(s[2], SEA[1], 0.35))
    pixel.paint(img, water & ~broken & ((XX * 3 + YY * 17) % 23 < 6) & (YY % 3 == 1), mix(s[3], SEA[0], 0.3))
    top = SEA_Y - 2 - np.round(9 * steady.power(np.clip((262 - x) / 150, 0, 1), 0.7) + 1.6 * steady.sin(x / 9) * (x < 230) + 1.2 * steady.sin(x / 3.7) * (x < 215))
    bank = under(np.where(x < 262, top, H), SEA_Y + 1)
    pixel.paint(img, bank, mix(s[2], HAZE, 0.25))
    pixel.paint(img, bank & ~pixel.shift(bank, 0, 1), mix(s[3], HAZE, 0.35))
    pixel.paint(img, bank & (YY > SEA_Y - 4) & ((XX + YY * 5) % 9 < 6), mix(s[1], HAZE, 0.25))
    for _ in range(46):  # flecks that stand still where water should move
        px = int(rng.integers(0, 236))
        py = int(top[px]) + int(rng.integers(0, 6))
        pixel.rect(img, px, py, int(rng.integers(1, 4)), 1, red[2] if rng.random() < 0.6 else red[3])


def reef_flat(img: np.ndarray, rng: np.random.Generator) -> None:
    """Knee-deep water over a long sand bar. Four flat colors, with a net of light on the bar."""
    c, sand = RAMP["shallow"], RAMP["sand"]
    near = np.clip((YY - GROUND_Y + 14) / (H - GROUND_Y + 14), 0.02, 1)  # 0 at the far edge, 1 at the viewer
    u, v = (XX - 320) / (18 + 74 * near), 5.2 / (0.32 + near)
    hills = 0.65 * noise(rng, u + 20, v * 1.5 + 9) + 0.35 * noise(rng, u * 2.3 + 40, v * 3.4)
    bar = 1.15 - np.abs((XX - 318) / 262.0) ** 3 - ((YY - 190) / 64.0) ** 2 * 0.9 + 0.42 * hills
    ground = YY >= GROUND_Y - 4 + np.round(1.5 * steady.sin(XX / 17) + steady.sin(XX / 5.3))
    tones = [mix(c[1], RAMP["deep"][3], 0.25), c[2], mix(c[2], c[3], 0.55), mix(c[3], sand[3], 0.42), mix(c[3], sand[3], 0.78)]
    for tone, least in zip(tones, (-9, -0.25, 0.18, 0.52, 0.86)):
        pixel.paint(img, ground & (bar >= least), tone)
        # Two broken rows soften each border, as in the sky.
        pixel.paint(img, ground & (bar >= least - 0.05) & (bar < least) & ((XX + YY * 2) % 4 == 0), tone)
    net = np.abs(noise(rng, u * 3.1 + 7, v * 5.2 + 3) + 0.4 * noise(rng, u * 6 + 11, v * 9)) < 0.035 + 0.03 * near
    pixel.paint(img, ground & net & (bar >= 0.52), mix(c[4], sand[3], 0.35))
    pixel.paint(img, ground & net & (bar < 0.52) & (bar > -0.1), mix(c[2], c[3], 0.75))
    # Ripples: short bars that grow toward the viewer.
    for y in range(GROUND_Y + 2, H):
        t = (y - GROUND_Y) / (H - GROUND_Y)
        for _ in range(3 if t < 0.35 else 2 if y % 2 else 1):
            x, n = int(rng.integers(0, W)), int(rng.integers(3, 6 + int(12 * t)))
            b = bar[y, min(x + n // 2, W - 1)]
            color = tones[2] if b < 0.18 else c[3] if b < 0.52 else mix(tones[4], c[4], 0.5)
            pixel.rect(img, x, y, n, 1, color)
            if t > 0.3 and b < 0.52:
                pixel.rect(img, x + 2, y + 1, max(n - 3, 1), 1, tones[0] if b < 0.18 else c[2])
    # The swell breaks on the outer edge of the reef.
    edge = GROUND_Y - 4 + np.round(1.5 * steady.sin(np.arange(W) / 17) + steady.sin(np.arange(W) / 5.3)).astype(int)
    for x in range(W):
        k = (x * 13 + (x // 11) * 7) % 29
        if k < 21:
            pixel.put(img, x, int(edge[x]) - 1, c[4])
        if k < 15:
            pixel.put(img, x, int(edge[x]), "#ffffff")
        if k % 5 < 3:
            pixel.put(img, x, int(edge[x]) + 1, c[3])


# Coral ----------------------------------------------------------------------------------------------

PINK, GOLD, VIOLET = RAMP["coral_pink"], RAMP["coral_gold"], ["#4a2a5e", "#83509a", "#b984c4", "#e6bfe2"]
DEAD = RAMP["static"]


def tones(mask: np.ndarray, ramp: list[str], img: np.ndarray, light: int = 1) -> None:
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, mask & ~(pixel.shift(mask, -light, 0) & pixel.shift(mask, 0, -light)), ramp[1])
    pixel.paint(img, mask & ~(pixel.shift(mask, light, 0) & pixel.shift(mask, 0, light)), ramp[3])


def limb(w: int, h: int, a: tuple[float, float], b: tuple[float, float], r0: float, r1: float) -> np.ndarray:
    def draw(d, s: int) -> None:
        for i in range(17):
            t = i / 16
            x, y, r = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, r0 + (r1 - r0) * t
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
    return pixel.shape(w, h, draw)


def staghorn(w: int, h: int, ramp: list[str], rng: np.random.Generator) -> np.ndarray:
    """A thicket of forked branches, no two alike, the back ones first."""
    img = pixel.new(w, h)
    count = max(3, w // 7)
    spread = [(i + rng.uniform(0.2, 0.8)) / count * 2 - 1 for i in range(count)]
    for t in sorted(spread, key=lambda v: -abs(v) + rng.uniform(-0.3, 0.3)):
        tall = h * (0.98 - 0.42 * t * t - rng.uniform(0, 0.24))
        root = (w / 2 + t * w * 0.2, h - 2.0)
        elbow = (w / 2 + t * w * 0.33, h - tall * 0.5)
        thick = max(min(w, 34) * 0.05, 1.0)
        mask = limb(w, h, root, elbow, thick * 1.2, thick)
        for side in (-1, 1):
            reach = rng.uniform(0.5, 1.2)
            tip = (min(max(elbow[0] + (side * 0.1 * reach + t * 0.1) * w, 2), w - 2), h - tall * (1 if side * t <= 0 else rng.uniform(0.7, 0.95)) + 2)
            mask |= limb(w, h, elbow, tip, thick * 0.9, max(thick * 0.55, 0.7))
        part = pixel.new(w, h)
        tones(mask, ramp, part)
        part = pixel.inner_line(part, palette.LINE_OF)
        show = (part[..., 3] == 255) | ((part[..., 3] == pixel.INNER) & (img[..., 3] > 0))
        img[show] = part[show]
        img[show, 3] = 255
    return pixel.outline(img, palette.LINE_OF, ramp[0])


def brain(w: int, h: int, ramp: list[str]) -> np.ndarray:
    """A round head with winding grooves."""
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    dx, dy = (xx + 0.5 - w / 2) / (w / 2 - 1), (yy + 0.5 - h + 1) / (h - 2)
    mask = (dx * dx + dy * dy <= 1) & (yy < h - 1)
    pixel.paint(img, mask, ramp[2])
    pixel.paint(img, mask & (dx * 0.6 + dy * 0.8 < -0.45), ramp[3])
    pixel.paint(img, mask & (dx * 0.6 + dy * 0.4 > 0.3), ramp[1])
    groove = steady.sin(xx * 1.05 + 1.8 * steady.sin(yy * 0.8 + xx * 0.2)) + steady.sin(yy * 1.25 + 1.5 * steady.sin(xx * 0.55)) > 0.95
    pixel.paint(img, mask & groove & (dx * 0.6 + dy * 0.8 < 0.35), mix(ramp[1], ramp[2], 0.4))
    pixel.paint(img, mask & groove & (dx * 0.6 + dy * 0.8 >= 0.35), mix(ramp[1], ramp[0], 0.3))
    return pixel.outline(img, palette.LINE_OF, ramp[0])


def fan(w: int, h: int, ramp: list[str]) -> np.ndarray:
    """A flat sea fan with a net of holes and three ribs."""
    img = pixel.new(w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    a = np.degrees(steady.arctan2(h - 1 - yy, xx + 0.5 - w / 2))
    r = steady.hypot((xx + 0.5 - w / 2) / (w / 2 - 1), (h - 1 - yy) / (h - 2))
    mask = (r < 0.94 + 0.06 * steady.sin(np.radians(a) * 11)) & (a > 22) & (a < 158) & (yy < h - 1)
    tones(mask, ramp, img)
    pixel.paint(img, mask & (r > 0.3) & (r < 0.86) & ((xx + yy) % 3 == 0) & ((xx - yy) % 3 == 0), ramp[0])
    for angle in (52, 90, 128):
        pixel.paint(img, mask & (np.abs(a - angle) * r < 2.2), ramp[1])
    return pixel.outline(img, palette.LINE_OF, ramp[0])


def mound(img: np.ndarray, x: int, foot: int, w: int, h: int, dead: bool) -> None:
    """The old reef a group of corals grows on, just under the surface."""
    c = RAMP["shallow"]
    rock = [mix(a, c[0], 0.42) for a in (RAMP["static"] if dead else RAMP["rock"])]
    lump = np.round(1.4 * steady.sin(XX / 3.1 + x) + 1.1 * steady.sin(XX / 7.3))
    body = (((XX + 0.5 - x) / (w / 2)) ** 2 + ((YY + 0.5 - foot - lump) / h) ** 2 <= 1) & (YY <= foot + 1)
    shade = ((XX + 0.5 - x - 2) / (w * 0.56)) ** 2 + ((YY + 0.5 - foot) / max(h * 0.55, 2.5)) ** 2 <= 1
    pixel.paint(img, shade, c[1])
    pixel.paint(img, body, rock[1])
    pixel.paint(img, body & ~pixel.shift(body, 1, 2), rock[2])
    pixel.paint(img, body & ((XX * 7 + YY * 11) % 13 < 2), rock[0])
    ring = (shade & ~pixel.shift(shade, 0, -1)) | (body & (YY == foot + 1))
    pixel.paint(img, ring & ((XX * 3 + x) % 7 < 5), c[3])
    pixel.paint(img, body & (YY == foot + 1) & ((XX * 3 + x) % 11 < 6), c[4])


def gardens(img: np.ndarray, rng: np.random.Generator) -> None:
    """Coral in groups around the sand bar. What the Static has touched, on the left, is grey."""
    groups = [  # x, foot, width, tallest coral; the far edge first
        (30, 138, 50, 13), (101, 134, 30, 9), (176, 139, 56, 12), (241, 133, 22, 7), (318, 135, 40, 9), (381, 132, 20, 7), (437, 138, 58, 13), (508, 134, 34, 10), (582, 140, 66, 15),
        (30, 188, 74, 24), (612, 186, 78, 25), (118, 170, 30, 12), (547, 168, 28, 12), (70, 236, 124, 34), (176, 240, 52, 16), (574, 236, 128, 35), (468, 240, 54, 17)]
    colors = [PINK, GOLD, PINK, VIOLET, GOLD]
    for number, (x, foot, w, tall) in sorted(enumerate(groups), key=lambda g: g[1][1]):
        dead = x < 300
        mound(img, x, foot, w, max(round(tall * 0.3), 3), dead)
        count = max(2, round(w / (tall * 0.95)))
        pieces = []
        for i in range(count):
            t = (i + 0.5) / count * 2 - 1
            size = tall * (1 - 0.45 * abs(t)) * rng.uniform(0.75, 1.05)
            pieces.append((x + round(t * w * 0.42), foot - int(rng.integers(0, max(tall // 6, 1) + 1)), size, i))
        for px, py, size, i in sorted(pieces, key=lambda v: v[1]):
            kind = (i * 2 + number) % 5
            ramp = colors[(i + number * 2) % 5]
            if dead and not (number in (3, 4) and i == 0):
                ramp = DEAD
            high, wide = max(round(size), 6), max(round(size * (1.35 if kind != 4 else 1.15)), 9)
            if kind in (0, 3):
                art = staghorn(wide, high, ramp, rng)
            elif kind == 4:
                art = fan(wide, high, ramp)
            else:
                art = brain(max(round(size * 1.3), 8), max(round(size * 0.72), 5), ramp)
            pixel.over(img, art, px - art.shape[1] // 2, py - art.shape[0] + 1)


def verbena_shallows() -> np.ndarray:
    """The Far Reef in the early morning, with the first grey wave already on the horizon."""
    rng = np.random.default_rng(411)
    img = pixel.new(W, H)
    bands(img, SKY, SKY_AT, 0, SEA_Y)
    for cx, base, w, h in ((66, 74, 150, 46), (246, 66, 118, 38), (322, 82, 40, 12), (508, 40, 90, 24), (604, 62, 130, 40), (152, 85, 46, 12)):
        cumulus(img, rng, cx, base, w, h, CLOUD)
    open_sea(img, rng)
    static_tide(img, rng)
    far_shore(img, rng)
    reef_flat(img, rng)
    gardens(img, rng)
    return img


def main() -> None:
    img = verbena_shallows()
    pixel.save(img, "backgrounds/verbena_shallows.png")
    print("verbena_shallows:", len(np.unique(img.reshape(-1, 4), axis=0)), "colors")


if __name__ == "__main__":
    main()
