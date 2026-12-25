"""The two Sea-Syncs of Mistwood Isle, over the whole screen: 640x240, six frames each.

Enemies stand near x = 180 to 290 with their feet at y = 145 to 167, the party near x = 350 to 460. Zoomies stays
around the enemies. The Dino-Stampede comes down a road of light that passes over the party's heads.
"""

from __future__ import annotations

import json
import math

import numpy as np

import dinosaurs as dinos
import make_battle_dogs as dogs
import pixel
import steady
from effects import FX, S, burst, light, mote, puff, stone, swell
from make_effects_mistwood import CLAWED, FIELD, H, PRINTS, W, field, stamp
from make_effects_port_brass import along
from make_effects_status import STAR_SMALL, letters
from make_effects_syncs import big_silk, confetti, far_leaf, scatter
from palette import RAMPS
from rig import Point

XX, YY = np.arange(W)[None, :], np.arange(H)[:, None]


def small(img: np.ndarray, x: float, y: float, draw, *args, **more) -> None:
    """Lays something that is drawn on a 64x64 frame anywhere on the screen, its (32, 32) on (x, y)."""
    part = pixel.new(S, S)
    draw(part, 32, 32, *args, **more)
    pixel.over(img, part, round(x) - 32, round(y) - 32)


def blow(img: np.ndarray, x: float, y: float, r: float, turn: float = 0, kind: str = "hit") -> None:
    part = pixel.new(S, S)
    light(part, burst(32, 32, r, r * 0.42, 7, turn, 1, 0.3), kind)
    pixel.over(img, part, round(x) - 32, round(y) - 32)


def little_star(img: np.ndarray, x: float, y: float, kind: str) -> None:
    part = pixel.new(16, 16)
    pixel.grid(part, 4, 4, STAR_SMALL, letters("sblg", kind))
    pixel.over(img, pixel.outline(part, STAR_LINES), round(x) - 8, round(y) - 8)


STAR_LINES = {pixel.rgb(shade): ramp[0] for ramp in (FX["gold"], FX["ribbon"], FX["wind"]) for shade in ramp}


# Zoomies -------------------------------------------------------------------------------------------


MID = (236, 152)
PAW_FOOT = """
...bab.
...bba.
..bab..
.wbba..
wwwwb..
wwwww..
vvvvv..
"""
BOOT_FOOT = """
..ccc..
..ddd..
..lbs.y
.llbszy
llbbsy.
lbbbs..
sssss..
"""
FEET_INK = {"w": RAMPS["white"][3], "v": RAMPS["white"][1], "a": RAMPS["brindle"][1], "b": RAMPS["brindle"][2], "c": RAMPS["skin"][2], "d": RAMPS["cream"][3],
            "y": RAMPS["brass"][3], "z": RAMPS["brass"][4]}
BOOT_INK = FEET_INK | {"l": RAMPS["leather"][3], "b": RAMPS["leather"][2], "s": RAMPS["leather"][1]}


def wheel(img: np.ndarray, x: float, y: float, foot: str, turn: float, kind: str, r: float = 10) -> None:
    """Legs that go so fast that there are four of them on one wheel."""
    ink = FEET_INK if foot is PAW_FOOT else BOOT_INK
    part = pixel.new(44, 44)
    yy, xx = np.mgrid[0:44, 0:44]
    far = steady.hypot(xx + 0.5 - 22, yy + 0.5 - 22)
    angle = (steady.arctan2(yy + 0.5 - 22, xx + 0.5 - 22) / (2 * np.pi) * 4 - turn / 90) % 1
    for near, wide, shade in ((r - 5, r + 4.5, 1), (r - 4, r + 3.5, 2), (r - 1.5, r + 1.5, 3)):
        pixel.paint(part, (far < wide) & (far > near) & (angle < 0.72 - 0.1 * shade), FX[kind][shade])
    for k in range(4):
        a = math.radians(turn + k * 90)
        one = pixel.new(11, 11)
        pixel.grid(one, 2, 2, foot, ink)
        lines = {pixel.rgb(c): RAMPS["brindle"][0] for c in ink.values()}
        pixel.over(part, pixel.outline(one, lines), round(22 + steady.cos(a) * r) - 5, round(22 + steady.sin(a) * r) - 5)
    pixel.over(img, part, round(x) - 22, round(y) - 22)


def lap(start: float, stop: float, rx: float, ry: float, lift: float = 0, count: int = 70) -> list[tuple[Point, bool]]:
    """A piece of the way round, in degrees; 90 is nearest to the player. `lift` is how much a round climbs."""
    out = []
    for t in along(0, 1, count):
        a = math.radians(start + (stop - start) * t)
        out.append(((MID[0] + steady.cos(a) * rx, MID[1] + steady.sin(a) * ry - lift * t), bool(steady.sin(a) > -0.05)))
    return out


def ring_run(img: np.ndarray, way: list[tuple[Point, bool]], cloth: bool, wide: float, near: bool) -> None:
    """Draws the half of a lap that is `near` or far: his white streak or her ribbon."""
    run: list[Point] = []
    n = len(way)
    runs, at = [], []
    for i, (spot, here) in enumerate(way):
        if here == near:
            run.append(spot)
            at.append(i / (n - 1))
        elif run:
            runs.append((run, at))
            run, at = [], []
    if run:
        runs.append((run, at))
    for path, share in runs:
        if len(path) < 4:
            continue
        if not near:
            pixel.paint(img, FIELD.limb_mask(path, [2.6] * len(path)), FX["lilac" if cloth else "wind"][1])
            pixel.paint(img, FIELD.limb_mask(path, [1.2] * len(path)), FX["lilac" if cloth else "wind"][3])
        elif cloth:
            big_silk(img, path, wide, 1.6 + len(path) / 26, share[0] * 3)
        else:
            light(img, FIELD.limb_mask(path, [1.4 + wide * t for t in share]), "hit")
            for off in (-0.62, 0.62):
                light(img, FIELD.limb_mask([(x, y + off * (2 + wide * t)) for (x, y), t in zip(path, share)], [1.0 + 1.2 * t for t in share]), "wind", rim=False, heart=1)


def zoomies() -> list[np.ndarray]:
    """Somebody has said the word. Round and round they go, and nobody inside the ring has any idea where to look."""
    out = []
    # 0: legs first. The rest of them will follow in a moment.
    img = field()
    for x, y, foot, turn, kind in ((312, 158, PAW_FOOT, 10, "wind"), (298, 135, BOOT_FOOT, 40, "ribbon")):
        wheel(img, x, y, foot, turn, kind)
        for k in range(3):
            small(img, x + 17 + k * 8, y + 7 - k * 3, puff, 5 - k)
    big_silk(img, [(306 + t * 32, 128 - steady.sin(t * 7) * 6 - t * 6) for t in along(0, 1, 30)], 5, 3)
    out.append(img)
    laps = (
        # his start, his end, her start, her end, reach, lift
        (10, 235, -40, 140, 82, 0),
        (70, 420, 210, 560, 92, 12),
        (150, 700, 330, 880, 98, 34),
    )
    hits = (((262, 128, 13),), ((196, 126, 15), (232, 150, 14)), ((264, 126, 17), (190, 140, 14), (226, 112, 15)))
    for i, (a0, a1, b0, b1, rx, lift) in enumerate(laps):
        img = field()
        his, hers = lap(a0, a1, rx, 24, lift, 60 + i * 50), lap(b0, b1, rx - 10, 19, lift + 8, 60 + i * 50)
        for near in (False, True):
            if near:
                for k, (x, y, r) in enumerate(hits[i]):
                    blow(img, x, y, r, i * 20 + k * 31)
            ring_run(img, hers, True, 10, near)
            ring_run(img, his, False, 9, near)
            for way, foot, kind in ((his, PAW_FOOT, "wind"), (hers, BOOT_FOOT, "ribbon")):
                (x, y), here = way[-1]
                if here == near:
                    wheel(img, x, y - 4, foot, i * 31, kind, 10 if near else 8)
        for k in range(4 + i * 2):  # dust along the way
            a = math.radians(k * 137 + i * 40)
            x, y = MID[0] + steady.cos(a) * (rx + 8), MID[1] + 6 + steady.sin(a) * 25
            small(img, x, y, puff, 3 + (k + i) % 3)
        confetti(img, scatter(12 + i * 10, 40 + i, 136, 340, 84, 176), i)
        out.append(img)
    # 4: they are off again. The ring has not noticed yet.
    img = field()
    for k, (y, rx, a) in enumerate(((158, 100, 20), (150, 92, 100), (138, 96, 60), (124, 88, 130), (150, 92, 215), (132, 92, 260))):
        path = [(MID[0] + steady.cos(math.radians(a + 48 * t)) * rx, y + steady.sin(math.radians(a + 48 * t)) * 20) for t in along(0, 1, 24)]
        if k % 2:
            big_silk(img, path, 5, 1, k * 0.3)
        else:
            light(img, FIELD.limb_mask(path, [1 + 4 * swell(t, 0.5) for t in along(0, 1, 24)]), "wind", heart=1)
    big_silk(img, [(300 + t * 30, 166 - t * 12 + steady.sin(t * 6) * 5) for t in along(0, 1, 24)], 5, 2)
    wheel(img, 330, 150, PAW_FOOT, 50, "wind")
    for x, y, q in ((138, 158, 6), (160, 170, 5), (206, 176, 5.4), (262, 175, 6), (300, 168, 5), (318, 160, 4)):
        small(img, x, y, puff, q)
    for k in range(5):  # what those in the middle see
        a = math.radians(k * 72 + 20)
        little_star(img, MID[0] - 6 + steady.cos(a) * 34, 104 + steady.sin(a) * 9, ("gold", "ribbon", "wind")[k % 3])
    confetti(img, scatter(30, 47, 130, 344, 76, 178), 1)
    out.append(img)
    # 5: what is left: prints, all the way round, and paper.
    img = field()
    for k in range(14):
        a = math.radians(k * 360 / 14 + 8)
        x, y = MID[0] + steady.cos(a) * 92, MID[1] + 6 + steady.sin(a) * 23
        mask = stamp(PRINTS[k % 2 * 2], x, y, 0, w=W, h=H)
        pixel.paint(img, pixel.grow(mask) & ~mask, FX["dust"][0])
        pixel.paint(img, mask, FX["dust"][4 if k % 2 else 3])
    for x, y, q in ((146, 150, 3.4), (318, 150, 3.6), (214, 174, 3)):
        small(img, x, y, puff, q)
    big_silk(img, [(262 + t * 24, 118 + t * 12 + steady.sin(t * 6) * 3) for t in along(0, 1, 24)], 3.6, 2)
    for k in range(3):
        little_star(img, MID[0] - 6 + (k - 1) * 24, 96 - (k == 1) * 4, ("gold", "ribbon", "wind")[k])
    confetti(img, scatter(16, 48, 130, 344, 110, 182), 2)
    return out + [img]


# Dino-Stampede -------------------------------------------------------------------------------------


LAND = 170


def road(x: float) -> float:
    """How high the road of light lies: over the party's heads, then down a slope, then along the ground."""
    if x >= 350:
        return 91 - (x - 350) * 0.16
    if x <= 256:
        return LAND
    t = (350 - x) / 94
    return 91 + (LAND - 91) * (3 * t * t - 2 * t * t * t)


def slope(x: float) -> float:
    return -math.degrees(float(steady.arctan2(road(x - 16) - road(x + 16), 32)))


def pave(img: np.ndarray, x0: float, x1: float, wide: float, step: int, keep: float = 1.0) -> None:
    """The road, with a second line of light that winds around it."""
    xs = along(x0, x1, 90)
    wind = [(x, road(x) + 5 + steady.sin(x * 0.045 + step * 1.4) * (9 if x > 256 else 5)) for x in xs]
    line = FIELD.limb_mask([(x, road(x) + 5) for x in xs], [1 + wide * swell(t, 0.5) for t in along(0, 1, 90)])
    thin = FIELD.limb_mask(wind, [2.4] * 90)
    if keep < 1:
        line &= (XX + YY * 2) % 14 < 14 * keep
        thin &= (XX + YY * 2) % 14 < 14 * keep
    light(img, thin, "light", rim=keep == 1, heart=0)
    light(img, line, "memory", rim=keep == 1, heart=2 if keep == 1 else 0)


def runs(img: np.ndarray, beast, x: float, size: float, step: float, keep: float = 1.0, **more) -> None:
    """One of the herd on the road at x. What it was a moment ago hangs behind it as streaks."""
    wide, tall = 240, 190
    part = pixel.new(wide, tall)
    y = road(x)
    beast(part, 110, 160, size, step, slope(x) * 0.8, **more)
    if keep < 1:
        yy, xx = np.mgrid[0:tall, 0:wide]
        part[(xx * 3 + yy) % 7 >= 7 * keep] = 0
    else:
        solid = part[..., 3] > 0
        halo = pixel.grow(pixel.grow(solid)) & ~pixel.grow(solid)  # the air glows a little
        yy, xx = np.mgrid[0:tall, 0:wide]
        pixel.paint(part, halo & ((xx + yy) % 4 < 2), FX["memory"][2])
    pixel.over(img, part, round(x) - 110, round(y) - 160)


def sophie(img: np.ndarray, x: float, stretch: bool) -> None:
    """In front, solid, and happier than she has ever been."""
    p = dogs.SOPHIE
    fnear, ffar, hnear, hfar = p.paws
    if stretch:
        pose = dogs.moved(p, -1, -1.4, mouth="grin", chest=(11.5, 16.4), paws=((8, 23.4), (4.7, 25), (28, 26), (30, 24)), tail=((27, 13), (30, 12), (30.4, 9)), fur={"scarf": 5})
    else:
        pose = dogs.moved(p, 0, -0.4, mouth="grin", rump=(21, 17.4), paws=((13, 26), (10, 27.4), (17, 27), (20, 28.4)), tail=((26, 14), (29, 11), (30, 8)), fur={"scarf": 3})
    ink = dogs.ink("redbrown", "red", "iron", "amber", True) | {"Y": "#e08a2e", "W": "#fffaf0"}
    art = pixel.new(40, 40)
    pixel.over(art, dogs.draw(pose, "sophie", ink), 4, 4)
    solid = art[..., 3] > 0
    one = pixel.grow(solid) & ~solid
    two = pixel.grow(pixel.grow(solid)) & ~pixel.grow(solid)
    pixel.paint(art, two, FX["memory"][2])
    pixel.paint(art, one, FX["memory"][4])
    y = road(x)
    pixel.over(img, art, round(x) - 20, round(y) - 34)


def dino_stampede() -> list[np.ndarray]:
    """Kate asks who wants to run. Sophie is already running, and everybody who ever ran on this island runs behind her."""
    out = []
    # Who runs how far behind Sophie, from the last to the first.
    herd = ((dinos.longneck, 388, 0.66, 0.1, {}), (dinos.stegosaurus, 288, 0.8, 0.5, {}), (dinos.rex, 196, 0.74, 0.0, {}), (dinos.raptor, 244, 0.95, 0.3, {}),
            (dinos.triceratops, 112, 0.78, 0.65, {"glad": True}), (dinos.raptor, 50, 0.95, 0.8, {}))
    for i, lead in enumerate((424, 322, 218, 118, 14, -96)):
        img = field()
        if i == 0:
            pave(img, 640, 380, 9, i)
        elif i < 4:
            pave(img, 640, max(lead - 26, 20), 10, i)
        elif i == 4:
            pave(img, 500, 20, 8, i)
        else:
            pave(img, 330, 40, 6, i, 0.4)
        if i in (1, 2, 3, 4):  # one that flies above them
            fx = lead + (60, 120, 168, 214)[i - 1]
            part = pixel.new(120, 90)
            dinos.pteranodon(part, 60, 45, 0.8, (1, 0.1, 1, 0.3)[i - 1])
            pixel.over(img, part, round(fx) - 60, round((30, 44, 58, 48)[i - 1]) - 45)
        for beast, behind, size, step, more in herd:
            x = lead + behind
            if -70 < x < 690:
                if i == 5:
                    if behind < 380:
                        continue
                    runs(img, beast, x - 20, size, step + i * 0.3, 0.5, **more)
                else:
                    runs(img, beast, x, size, step + i * 0.37, 1.0, **more)
        if i < 5:
            sophie(img, lead, i % 2 == 0)
        if i >= 2:  # the ground answers where they come down
            spots = {2: ((250, 7), (262, 5), (236, 4)), 3: ((146, 6), (176, 5), (206, 6), (236, 5), (258, 7), (270, 5)),
                     4: ((66, 6), (100, 5), (150, 6), (182, 5), (212, 6), (246, 6), (264, 5)), 5: ((110, 6), (138, 5), (170, 6), (204, 4), (232, 6), (262, 5), (284, 4))}[i]
            for k, (x, q) in enumerate(spots):
                small(img, x, LAND + 4 - k % 2 * 3 - (i == 5) * 4, puff, q)
        if i in (3, 4):
            for k, (x, y, r) in enumerate(((196, 138, 13), (262, 140, 14), (226, 158, 12))):
                if (k + i) % 2 or i == 4:
                    blow(img, x, y, r, k * 27 + i * 15)
            for k, (x, y) in enumerate(((160, 132), (212, 118), (244, 128), (290, 122), (180, 108))):
                small(img, x, y - (i == 4) * 8, stone, k)
        for k, (x, y) in enumerate(scatter((8, 12, 14, 14, 14, 10)[i], 60 + i, max(100, lead - 20), min(560, lead + 420), 20, 160)):
            if x > 344 and y > 88:  # not into a face
                continue
            if k % 3:
                mote(img, x, y, k % 3, "memory")
            else:
                far_leaf(img, x, y, k)
        if i == 5:  # and here they went
            for k in range(9):
                mask = stamp(CLAWED if k % 3 else ".xxx.\nxxxxx\nxxxxx\n.xxx.\n", 96 + k * 23, 160 + k % 2 * 9, 1 if k % 3 else 0, w=W, h=H)
                pixel.paint(img, mask & (img[..., 3] == 0), FX["memory"][3 if k % 2 else 2])
        out.append(img)
    return out


EFFECTS = {"zoomies": zoomies, "dino_stampede": dino_stampede}


def main() -> None:
    for name, draw in EFFECTS.items():
        frames = draw()
        pixel.save(pixel.sheet([frames], len(frames)), f"effects/{name}.png")
        (pixel.ASSETS / f"effects/{name}.json").write_text(json.dumps({"frame": [W, H]}) + "\n")


if __name__ == "__main__":
    main()
