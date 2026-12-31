"""Effects of the moves of Crownhaven's enemies and of Warden Prime. Enemies stand on the left.

All of them are made of light or brass, and none of them flashes: light grows once and fades once, because hard
flashes can hurt people.
"""

from __future__ import annotations

import math

import numpy as np

import pixel
import steady
from clockwork import ball, bulk, burst, lined, polar, stamp, tube, turned
from effects import C, FEET, FX, S, arc, disc, drop, flat, frame, lay, light, mote, petals, ring, spokes
from growth import smooth
from make_enemies_crownhaven import BRASS, PINK, PLATE, STEEL, STOLEN, glove, shaped
from palette import RAMPS

SIZE = (S, S)
for _name in ("crystal", "crown_brass", "lagoon", "amber_glow", "beacon_red", "atoll_sand"):
    FX[_name] = RAMPS[_name]
FX["stolen"] = STOLEN
FX["bloom"] = ["#3a9384", "#86d3bd", "#c9f0dc", "#fff6d2", "#ffffff"]  # the light in the Wisp's bell, seen through glass
ROWS, COLUMNS = np.mgrid[0:S, 0:S]


# Security Drone -------------------------------------------------------------------------------------

BRACKET = "lwwwww\nwbbbbb\nwb....\nwb....\nwb....\nwb...."
SHACKLE = ".kkkkk.\nkhsssdk\nks...dk\nks...dk\nks...dk"
LOCK = "kkkkkkkkk\nkhhhbbbdk\nkhbbkbbdk\nkbbkkkbdk\nkbbbkbbdk\nkbbbkbddk\nkbbddddkk\nkkkkkkkk."


def scan() -> list[np.ndarray]:
    """Scan: a net of light runs down over somebody, the corners close in, and it locks."""
    out = []
    top, bottom, half = 9, 56, 19

    def net(img: np.ndarray, upto: float, keep: int = 0) -> None:
        """Lines that bend around whoever stands there."""
        x, y = COLUMNS + 0.5 - C, ROWS + 0.5
        bend = np.round((1 - (x / (half + 3)) ** 2) * 3, 6)
        inside = (np.abs(x) <= half) & (y >= top) & (y <= upto)
        across = np.floor(y - bend).astype(int) % 7 == 3
        wide = np.round(np.clip(x / (half + 2), -1, 1), 6)
        along = np.zeros((S, S), bool)
        for a in (-60, -36, -12, 12, 36, 60):
            along |= np.floor(C + (half + 1) * steady.sin(math.radians(a))) == COLUMNS
        lines = (across | along) & inside
        if keep:
            lines &= (ROWS + COLUMNS) // 2 % keep != 0
        flat(img, lines & (np.abs(wide) > 0.62), FX["crystal"][1])
        flat(img, lines & (np.abs(wide) <= 0.62), FX["crystal"][2])
        flat(img, across & along & inside & (np.abs(wide) <= 0.8), FX["crystal"][4] if not keep else FX["crystal"][3])

    def corners(img: np.ndarray, w: float, h: float, kind: str) -> None:
        ramp = FX[kind]
        for sx in (0, 1):
            for sy in (0, 1):
                rows = [row[::-1] if sx else row for row in BRACKET.split("\n")]
                rows = rows[::-1] if sy else rows
                x, y = C + (w - 6 if sx else -w), 32.5 + (h - 6 if sy else -h)
                lay(img, [stamp(SIZE, "\n".join(rows), {"l": ramp[4], "w": ramp[3], "b": ramp[2]}, x, y, line=False)])

    def padlock(img: np.ndarray, lift: int) -> None:
        pixel.grid(img, 29, 27 - lift, SHACKLE, {"k": STEEL[0], "h": STEEL[4], "s": STEEL[3], "d": STEEL[1]})
        pixel.grid(img, 28, 31, LOCK, {"k": BRASS[0], "h": BRASS[4], "b": BRASS[3], "d": BRASS[2]})

    for i in range(8):
        img = frame()
        if i < 4:
            line = (11, 25, 41, 55)[i]
            if i:
                net(img, line)
            reach = half + (3 if i else -4)
            light(img, (ROWS == line) & (np.abs(COLUMNS + 0.5 - C) <= reach) | (np.abs(ROWS - line) <= 1) & (np.abs(COLUMNS + 0.5 - C) <= reach - 3), "crystal", heart=2)
            for k in range(3):
                mote(img, C + (-17, 4, 15)[k], line + (4, 6, 3)[k], k % 2, "crystal")
        elif i == 4:
            net(img, bottom)
            corners(img, 26, 29, "crystal")
        elif i == 5:
            net(img, bottom, 3)
            corners(img, 21, 25, "crystal")
            padlock(img, 3)
        elif i == 6:
            corners(img, 18, 22, "amber_glow")
            padlock(img, 0)
            light(img, spokes(C, 34, 11, 16, 8, 22, 1.8), "amber_glow", rim=False, heart=1)
        else:
            corners(img, 20, 24, "amber_glow")
            for k in range(6):
                x, y = polar((C, 34), k * 60 + 10, 13)
                mote(img, x, y, k % 2, "amber_glow")
        out.append(img)
    return out


# Reef-Stalker ---------------------------------------------------------------------------------------


def shell_guard() -> list[np.ndarray]:
    """Shell Guard: a great scallop with a hem of coral slides in front of a friend and stays there."""
    out = []

    def shell(x: float, y: float, tilt: float = 0) -> np.ndarray:
        go = lambda points: turned(points, (x, y), tilt)
        layers = []
        for a, long in ((-150, 25), (-128, 29), (-108, 30), (-88, 31), (-68, 30), (-48, 29), (-28, 25)):  # coral behind the edge
            root, tip = polar((0, 14), a, 20), polar((0, 14), a, long)
            for d in (-7, 7):
                layers.append(lined(bulk(tube(SIZE, go([root, polar((0, 14), a, long - 4), polar((0, 14), a + d, long + 1)]), [4.4, 3.4, 2.6]), PINK, deep=1, lit=1, glint=False)))
            layers.append(lined(bulk(tube(SIZE, go([root, tip]), [4.4, 3.4]), PINK, deep=1, lit=1, glint=False)))
        edge = []
        for k in range(8):  # seven round waves
            a = -168 + k * 156 / 7
            edge.append(polar((0, 14), a, 25))
            if k < 7:
                edge.append(polar((0, 14), a + 156 / 14, 28.6))
        fan = shaped(SIZE, go([(-5, 17), *edge, (5, 17)]))
        img = bulk(fan, PLATE, deep=3, lit=2)
        for k in range(1, 7):
            a = -168 + k * 156 / 7
            groove = tube(SIZE, go([(0, 15), polar((0, 14), a, 27)]), [1, 1]) & fan
            pixel.paint(img, pixel.shift(groove, 1, 0) & fan, PLATE[3])
            pixel.paint(img, groove, PLATE[0])
        for r, shade in ((21, 1), (13, 1)):  # rings it has grown
            band = ball(SIZE, go([(0, 14)])[0], r) & ~ball(SIZE, go([(0, 14)])[0], r - 1)
            pixel.paint(img, band & fan & (img[..., 0] == int(PLATE[2][1:3], 16)), PLATE[shade])
        layers.append(lined(img))
        layers.append(lined(bulk(shaped(SIZE, go([(-9, 13), (0, 10.6), (9, 13), (7, 18), (0, 19.6), (-7, 18)])), PLATE, deep=1, lit=1, glint=False)))
        whole = frame()
        lay(whole, layers)
        return whole

    for i, (x, y, tilt) in enumerate(((-6, 34, -16), (14, 35, -10), (31, 35, 4), (34, 35, 2), (33, 35, 0), (33, 35, 0))):
        img = frame()
        if i < 3:  # it pushes a small wave of sand along
            for k, dy in enumerate((-12, 2, 14)):
                light(img, arc(x - 20, y + dy, 10, 3, 200, 340, 2.2), "lagoon", rim=False, heart=1)
        pixel.over(img, shell(x, y, tilt))
        if i in (1, 2, 3):
            burst(img, (x - 8, 56), 8 - i, 57)
        if i == 3:
            light(img, ring(33, 36, 31, 29, 1.6, 10, 0.55), "lagoon", rim=False, heart=1)
        if i == 4:  # a gleam runs over it
            solid = img[..., 3] > 0
            for off, wide in ((0, 3), (6, 1.4)):
                gleam = tube(SIZE, [(20 + off, 50), (38 + off, 12)], [wide, wide]) & solid
                shine = gleam & (img[..., 0] >= int(PLATE[1][1:3], 16)) & (img[..., 1] >= int(PLATE[1][3:5], 16) - 8)
                pixel.paint(img, shine, PLATE[4])
        if i > 3:
            for k in range(6):
                bx, by = polar((33, 34), k * 60 + 15 + i * 6, 28)
                mote(img, min(bx, 62), by - (i - 4) * 3, (k + i) % 2, "lagoon")
        out.append(img)
    last = shell(33, 35)
    img = frame()  # it thins out into its own ribs
    keep = (last[..., 3] > 0) & ((COLUMNS + ROWS) % 4 < 2) & ((COLUMNS - ROWS) % 4 < 2)
    img[keep] = last[keep]
    for k in range(6):
        bx, by = polar((33, 34), k * 60 + 30, 27)
        mote(img, bx, by - 7, 1, "lagoon")
    out.append(img)
    img = frame()
    for k in range(9):
        bx, by = polar((33, 30), k * 40 + 5, 12 + k % 3 * 7)
        mote(img, bx, by - 5, k % 2, ("lagoon", "atoll_sand")[k % 2])
    return out + [img]


# Brass Sentry ---------------------------------------------------------------------------------------


def halt() -> list[np.ndarray]:
    """Halt: a bell rings, and there is a brass hand as large as a door."""
    out = []

    def bell(img: np.ndarray, x: float, y: float, swing: float) -> None:
        go = lambda points: turned(points, (x, y), swing)
        layers = [lined(bulk(ball(SIZE, go([(-swing * 0.06, 9.4)])[0], 1.8), STEEL, deep=1, lit=1, glint=False)),
                  lined(bulk(shaped(SIZE, go([(-2.4, -3), (2.4, -3), (4.4, 0), (5, 4), (7.6, 8), (0, 9), (-7.6, 8), (-5, 4), (-4.4, 0)])), BRASS, deep=1, lit=2)),
                  lined(bulk(ball(SIZE, go([(0, -4)])[0], 1.8), BRASS, deep=0, lit=1, glint=False))]
        lay(img, layers)

    def chime(img: np.ndarray, x: float, y: float, far: float) -> None:
        for side in (0, 180):
            for r in (far, far + 4):
                light(img, arc(x, y + 4, r, r * 0.9, side - 32, side + 32, 1.8, 0.5), "crown_brass", rim=False, heart=1)

    def palm(img: np.ndarray, x: float, y: float, big: float, tilt: float) -> None:
        go = lambda q: turned([q], (x, y), tilt, big)[0]
        wrist = lined(bulk(tube(SIZE, [go((0, 5)), go((0, 14))], [8.6 * big, 8 * big]), BRASS, deep=1, lit=1, glint=False))
        cuff = lined(bulk(tube(SIZE, [go((-5, 10.4)), go((5, 10.4))], [4 * big, 4 * big]), RAMPS["royal_blue"], deep=1, lit=1, glint=False))
        lay(img, [wrist, *glove((x, y), tilt, big, SIZE, BRASS), cuff])

    img = frame()
    bell(img, 32, 9, 18)
    chime(img, 32, 9, 11)
    out.append(img)
    steps = ((17, 45, 0.9, -16, -20), (27, 40, 1.6, -7, 14), (32, 38, 2.15, 0, -12), (32, 38, 2.05, 0, 8), (32, 38, 2.05, 0, 0))
    for i, (x, y, big, tilt, swing) in enumerate(steps):
        img = frame()
        if i == 2:  # it stands: a wide ring of still air around it
            light(img, ring(C, 34, 31, 30, 2.2, 12, 0.66), "crown_brass", rim=False, heart=1)
        if i == 3:
            light(img, ring(C, 34, 31.6, 31, 1.4, 12, 0.36), "crown_brass", rim=False, heart=0)
        if i < 2:
            bell(img, 46, 8, swing)
            chime(img, 46, 8, 11)
        palm(img, x, y, big, tilt)
        if i == 4:  # going: only its outline is left
            dark = (img[..., 3] > 0) & (img[..., 0].astype(int) + img[..., 1] < 130) & (img[..., 2] < 75)
            img = frame()
            flat(img, dark & ((ROWS + COLUMNS) % 9 < 7), BRASS[3])
        out.append(img)
    img = frame()
    light(img, ring(C, 34, 28, 27, 1.2, 9, 0.3), "crown_brass", rim=False, heart=0)
    for k in range(8):
        x, y = polar((C, 34), k * 45 + 12, 12 + k % 3 * 6)
        mote(img, x, y, 1 + k % 2, "crown_brass")
    out.append(img)
    img = frame()
    for k in range(6):
        x, y = polar((C, 32), k * 60 + 30, 17 + k % 2 * 8)
        mote(img, x, y, k % 2, "crown_brass")
    return out + [img]


# Glass Wisp -----------------------------------------------------------------------------------------


def glare() -> list[np.ndarray]:
    """Glare: a white flower of light opens slowly, stays for a moment and closes. It is lovely, and that is the trouble."""
    out = []
    for i, r in enumerate((5, 11, 18, 23, 25, 21, 13)):
        img = frame()
        turn = i * 5
        if 1 < i < 6:
            light(img, ring(C, C, min(r + 5, 31), min(r + 5, 31), 1.4, 16, 0.4, i * 0.25), "bloom", rim=False, heart=0)
        if i > 0:
            light(img, petals(C, C, r, 0.3, 8, turn), "bloom", rim=i < 6, heart=0)
            light(img, petals(C, C, r * 0.74, 0.24, 8, turn + 22), "bloom", rim=False, heart=1)
        core = r * (0.36 if i < 5 else 0.28)
        flat(img, disc(C, C, core + 1.4), FX["bloom"][3])
        flat(img, disc(C, C, core), FX["bloom"][4])
        if i == 6:  # it breaks into its petals
            gone = (np.round(steady.arctan2(ROWS + 0.5 - C, COLUMNS + 0.5 - C) / math.pi * 8, 6) % 2 < 0.8) & ~disc(C, C, 6)
            img[gone] = 0
        for k in range(3 + i):  # small lights around it, as in the bell
            x, y = polar((C, C), k * 137 + i * 11, min(r + 5 + k % 3 * 2, 30))
            mote(img, x, y, 1 + k % 2 if i in (2, 3, 4, 5) else k % 2, ("bloom", "lagoon")[k % 2])
        out.append(img)
    img = frame()
    for k in range(9):
        x, y = polar((C, C), k * 40 + 12, 9 + k % 3 * 8)
        mote(img, x, y, k % 2, ("bloom", "lagoon")[k % 2])
    return out + [img]


# Siphon Tick ----------------------------------------------------------------------------------------


def sip() -> list[np.ndarray]:
    """Sip: blue light is drawn out of somebody, drop by drop, and flies off to the left, where the tick stands."""
    out = []
    ways = [smooth(points, [1] * 5)[0] for points in ([(34, 34), (28, 20), (18, 19), (8, 27), (-5, 29)], [(34, 34), (25, 37), (16, 33), (7, 29), (-5, 30)], [(34, 34), (30, 48), (20, 49), (9, 36), (-5, 31)])]

    def spot(way: int, t: float) -> tuple[float, float]:
        line = ways[way]
        return line[max(0, min(len(line) - 1, round(t * (len(line) - 1))))]

    for i in range(8):
        img = frame()
        # Light gathers at the middle first, and later there is less and less of it.
        r = (15, 11, 8.6, 7.6, 6.4, 5, 3, 0)[i]
        if i < 2:
            light(img, ring(C + 2, 34, r + 6, r + 6, 2, 7, 0.55, i * 0.3), "stolen", rim=False, heart=1)
        if r and i:
            light(img, disc(C + 2, 34, r), "stolen", heart=0)
            swirl = np.round((steady.arctan2(ROWS + 0.5 - 34, COLUMNS + 0.5 - C - 2) / math.pi + steady.hypot(ROWS + 0.5 - 34, COLUMNS + 0.5 - C - 2) * 0.12 + i * 0.4) % 1, 6)
            flat(img, disc(C + 2, 34, r) & (swirl < 0.45), FX["stolen"][3])
            flat(img, disc(C + 2, 34, r * 0.36), FX["stolen"][4])
        for way in range(3):  # each drop pulls a short tail behind it
            for k in range(2):
                t = i * 0.22 - k * 0.3 - way * 0.1 - 0.04
                if 0.1 < t < 0.98:
                    tail = [spot(way, max(t - 0.2 + n * 0.02, 0)) for n in range(11)]
                    light(img, tube(SIZE, tail, [1 + n * 0.22 for n in range(11)]), "stolen", rim=False, heart=1)
                    x, y = spot(way, t)
                    pixel.over(img, pixel.outline(_bead(x, y, (4, 3, 4)[way] if t < 0.8 else 2), {pixel.rgb(c): STOLEN[0] for c in STOLEN}))
        for k in range((4, 5, 5, 5, 4, 4, 5, 4)[i]):
            x, y = polar((C + 2, 34), k * 77 + i * 23, 23 - i * 1.4 if i < 3 else 14 + k * 2)
            mote(img, x, y, (k + i) % 2, "stolen")
        out.append(img)
    return out


def _bead(x: float, y: float, size: int) -> np.ndarray:
    img = frame()
    drop(img, x, y, size, "stolen")
    return img


# Warden Prime ---------------------------------------------------------------------------------------


def searchlight() -> list[np.ndarray]:
    """Its searchlight comes down from above as a pillar. The shadows of its shutters slide down in it."""
    out = []
    floor = FEET + 1
    for i, half in enumerate((2, 6, 13, 17, 17, 14, 6)):
        img = frame()
        width = half * 1.0
        x = COLUMNS + 0.5 - C
        spread = 0.5 + 0.5 * ROWS / floor  # wider below
        pool = ring(C, floor, half + 11 if i < 5 else half + 14, 5.6, 1.8, 0 if 0 < i < 5 else 8, 1 if 0 < i < 5 else 0.5)
        light(img, pool & (ROWS < 62), "amber_glow", rim=False, heart=0)
        if i > 0:
            flat(img, disc(C, floor, half + 6, 4.4) & (ROWS < 62), FX["amber_glow"][2])
        column = (np.abs(x) <= width * spread) & (ROWS <= floor)
        body = column | disc(C, floor, width, 3.4)
        light(img, body, "amber_glow", heart=0)
        for part, shade in ((0.82, 3), (0.52, 4)):
            flat(img, body & (np.abs(x) <= width * spread * part), FX["amber_glow"][shade])
        flat(img, body & (np.abs(x) <= width * spread * 0.26), "#ffffff")
        if 1 < i < 6:  # six shutters, as many as it has
            slats = ((ROWS - i * 3) % 9 == 0) & column & (ROWS < floor - 6)
            flat(img, slats, FX["amber_glow"][3])
            flat(img, slats & (np.abs(x) > width * spread * 0.52), FX["amber_glow"][2])
            for k in (-1, 1):  # two thin rays beside it
                ray = (np.floor(x - k * (width * spread + 4)) == 0) & (ROWS < floor - 8) & ((ROWS + i * 5) % 17 < 11)
                flat(img, ray, FX["amber_glow"][3])
        if i == 6:
            img[(ROWS // 3 + (x > 0)) % 3 == 0] = 0
        for k in range(8 if i > 1 else 3):
            side = 1 if k % 2 else -1
            mote(img, C + side * (half + 5 + k * 1.7), 50 - (k * 13 + i * 6) % 44, (k + i) % 3 if i < 6 else k % 2, "amber_glow")
        out.append(img)
    img = frame()
    light(img, ring(C, floor, 21, 5.4, 1.4, 9, 0.4) & (ROWS < 62), "amber_glow", rim=False, heart=0)
    for k in range(8):
        mote(img, C + (k * 11 + 3) % 40 - 19, 50 - k * 17 % 42, k % 2, "amber_glow")
    return out + [img]


EFFECTS = {
    "en_security_drone": scan,
    "en_reef_stalker": shell_guard,
    "en_brass_sentry": halt,
    "en_glass_wisp": glare,
    "en_siphon_tick": sip,
    "boss_warden_prime": searchlight,
}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")


if __name__ == "__main__":
    main()
