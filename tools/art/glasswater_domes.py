"""The glass domes of Glasswater: a round drum of stone or iron, brass ribs, and panes that catch the light.

A dome is worked out on the sphere: every pixel knows between which two ribs and which two rings it lies, so a
pane has one flat shade. Each dome is drawn `dark` and `lit`, and once more by night for its light alone.
"""

from __future__ import annotations

import numpy as np

import pixel
import steady
from houses import RAMP, House, blend

STONE, WALK, BRASS, GLASS, IRON = (RAMP[n] for n in ("palace_stone", "white_walk", "crown_brass", "dome_glass", "vault_iron"))
CRYSTAL, AMBER, ROOF = RAMP["crystal"], RAMP["amber"], RAMP["palace_roof"]
SLEEP = RAMP["glass_asleep"]
RAD = np.pi / 180

CAPS = {
    "ball": "......3......\n......3......\n......2......\n.....342.....\n....33221....\n.....221.....\n......2......\n.....321.....\n....33211....\n...3332211...\n.33332222111.\n3333222221111",
    "crystal": "......C......\n.....WCc.....\n.....WCc.....\n....WWCcc....\n....WCCcc....\n....WCCcc....\n....WCccc....\n...3.Ccc.1...\n...33.c.11...\n...333211....\n....33211....\n..333222111..\n3333222221111",
    "hourglass": "....33211....\n...3.....1...\n..3.33311.1..\n..3..WCc..1..\n..3...C...1..\n..3..C.c..1..\n..3.33311.1..\n...3.....1...\n....33211....\n......2......\n....33211....\n..333222111..\n3333222221111",
    "vane": "......3......\n......2......\n.333332.2211.\n......2......\n......2......\n.....321.....\n....33211....\n..333222111..\n3333222221111",
    "bent": "........3....\n.......32....\n.......2.....\n......21.....\n.....321.....\n....33211....\n..333222111..\n3333222221111",
}


def root(value: np.ndarray, least: float = 0.0) -> np.ndarray:
    """The square root of a value between `least` and one, the same on every processor."""
    return steady.power(np.clip(value, least, 1), 0.5)


class Dome(House):
    """A picture of `columns` by `rows` tiles. `look` is dark, lit or night."""

    def __init__(self, columns: int, rows: int, look: str = "dark") -> None:
        super().__init__(columns, rows)
        self.look = look
        self.lit = look != "dark"
        self.night = look == "night"

    def blank(self) -> np.ndarray:
        return pixel.new(self.w, self.h)

    # The round wall ------------------------------------------------------------------------------

    def around(self, cx: float, rx: float, bow: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """For a wall that stands in a circle: which pixels are on it, their angle from the front in degrees,
        and how far the front bows down toward the viewer there."""
        part = (self.xx + 0.5 - cx) / rx
        on = np.abs(part) < 1
        angle = steady.arcsin(np.clip(part, -1, 1)) / RAD
        return on, angle, np.round(bow * steady.cos(angle * RAD)).astype(int)

    def drum(self, cx: float, rx: float, top: int, low: int, bow: float, ramp: str | list[str], courses: int = 0, seed: int = 0) -> np.ndarray:
        """A round wall between two heights, both measured at its sides."""
        r = RAMP[ramp] if isinstance(ramp, str) else ramp
        on, angle, drop = self.around(cx, rx, bow)
        v = self.yy - drop
        mask = on & (v >= top) & (v < low)
        img = self.blank()
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (angle < -8) & (angle > -62), blend(r[2], r[3], 0.75))
        pixel.paint(img, mask & (angle > 38), blend(r[2], r[1], 0.45))
        pixel.paint(img, mask & (angle > 62), r[1])
        if courses:  # blocks: a seam below each course, and joints that miss each other
            row = (v - top) // courses
            seam = (v - top) % courses == courses - 1
            joint = (np.floor(angle + 90 + row * 9 + seed).astype(int) % 19) == 0
            soft = blend(r[2], r[1], 0.5)
            pixel.paint(img, mask & seam & ((self.xx * 3 + row * 7) % 11 < 8), soft)
            pixel.paint(img, mask & joint & ~seam & ((row * 5 + seed) % 3 > 0), soft)
        return self.layer(img)

    def band(self, cx: float, rx: float, y: int, high: int, bow: float, ramp: str, teeth: int = 0) -> np.ndarray:
        """A ring around the wall: a cornice, a plinth or a strip of brass."""
        r = RAMP[ramp]
        on, angle, drop = self.around(cx, rx, bow)
        v = self.yy - drop - y
        mask = on & (v >= 0) & (v < high)
        img = self.blank()
        pixel.paint(img, mask, r[2])
        pixel.paint(img, mask & (angle > 40), blend(r[2], r[1], 0.6))
        pixel.paint(img, mask & (v == 0), r[3])
        pixel.paint(img, mask & (v == 0) & (angle < -10) & (angle > -55), r[4])
        pixel.paint(img, mask & (v == 0) & (angle > 45), r[2])
        if high > 2:
            pixel.paint(img, mask & (v == high - 1), r[1])
        if teeth:
            under = on & (v >= high) & (v < high + 2) & (np.floor(angle + 90).astype(int) % teeth < teeth // 2)
            pixel.paint(img, under, r[1])
        return self.layer(img)

    def arches(self, cx: float, rx: float, bow: float, at: list[float], half: float, top: int, low: int, paint, frame: str = "white_walk", sill: bool = True, asleep: bool = False) -> np.ndarray:
        """Arched windows at the given angles. `paint(img, mask, u, v)` fills the glass; u runs from -1 to 1."""
        r = RAMP[frame]
        on, angle, drop = self.around(cx, rx, bow)
        v = self.yy - drop
        img = self.blank()
        for a in at:
            u = (angle - a) / half
            rise = np.round((1 - root(1 - u * u)) * half * 0.42).astype(int)
            wide_u = (angle - a) / (half * 1.28)
            rise_out = np.round((1 - root(1 - wide_u * wide_u)) * half * 0.5).astype(int)
            outer = on & (np.abs(wide_u) <= 1) & (v >= top - 2 + rise_out) & (v < low + 1)
            inner = on & (np.abs(u) <= 1) & (v >= top + rise) & (v < low)
            pixel.paint(img, outer, r[3])
            pixel.paint(img, outer & (angle > a) & ~inner, r[2])
            pixel.paint(img, outer & (v == low), r[1])
            paint(img, inner, u, v - top)
            pixel.paint(img, inner & (v == top + rise), GLASS[0] if asleep or not self.lit else blend(AMBER[2], BRASS[1], 0.4))
            if sill:
                ledge = on & (np.abs(wide_u) <= 1.12) & (v >= low + 1) & (v < low + 3)
                pixel.paint(img, ledge, r[3])
                pixel.paint(img, ledge & (v == low + 2), r[1])
        return self.layer(img)

    def glazing(self, warm: bool = True, sleeping: bool = False):
        """Window glass: dull by itself, and by lamplight warm below and pale in its middle."""
        def paint(img: np.ndarray, mask: np.ndarray, u: np.ndarray, v: np.ndarray) -> None:
            if self.lit and not sleeping:
                r = AMBER if warm else CRYSTAL
                pixel.paint(img, mask, r[3])
                pixel.paint(img, mask & ((np.abs(u) > 0.62) | (v % 17 > 12)), blend(r[3], r[2], 0.7))
                pixel.paint(img, mask & (np.abs(u) < 0.35) & (v < 9), r[4])
            else:
                pixel.paint(img, mask, SLEEP[1])
                pixel.paint(img, mask & (np.abs(u * 6 + v - 6) < 1.6), SLEEP[2])
                pixel.paint(img, mask & (np.abs(u * 6 + v - 10) < 0.8), SLEEP[2])
            pixel.paint(img, mask & (np.abs(u) < 0.1), BRASS[1])
            pixel.paint(img, mask & (v % 9 == 8), BRASS[1])
        return paint

    # The glass -----------------------------------------------------------------------------------

    def sphere(self, cx: float, base: float, rx: float, ry: float, bow: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Which pixels are on a dome, and their longitude and height on it in degrees. `base` is the line
        through the middle of its foot, and the foot bows down by `bow` in front."""
        x, y = (self.xx + 0.5 - cx) / rx, base - (self.yy + 0.5)
        near = np.ones(x.shape)  # how much of the foot's bow a pixel feels
        up = np.zeros(x.shape)
        for _ in range(9):
            up = np.clip((y + bow * near) / ry, 0, 1)
            flat = root(1 - up * up, 0.0001)
            side = np.clip(x / flat, -1, 1)
            near = flat * root(1 - side * side)
        front = root(1 - x * x) * bow
        on = (np.abs(x) < 1) & (y + front >= 0) & (x * x + (np.clip(y, 0, None) / ry) ** 2 <= 1)
        flat = root(1 - up * up, 0.0001)
        return on, steady.arcsin(np.clip(x / flat, -1, 1)) / RAD, steady.arcsin(up) / RAD

    def glass(self, cx: float, base: float, rx: float, ry: float, bow: float, ribs: int = 8, rings: tuple[float, ...] = (0, 27, 51, 70), turn: float = 0.0,
              ramp: str = "dome_glass", rib: str = "crown_brass", heart: str = "crystal", inside=None, missing: tuple[tuple[int, int], ...] = (),
              thick: float = 1.0, glow: float = 1.0) -> np.ndarray:
        """The dome itself. `heart` is the color of the light within, `inside(img, mask)` draws what can be seen
        through the panes, and `missing` panes are boarded up: pairs of rib and ring."""
        on, lon, high = self.sphere(cx, base, rx, ry, bow)
        r, b, light = RAMP[ramp], RAMP[rib], RAMP[heart]
        if (not self.lit or self.night) and ramp == "dome_glass":
            r = SLEEP
        step = 180 / ribs
        col = np.floor((lon + 90 + turn) / step).astype(int)
        row = np.searchsorted(np.array(rings), high, side="right") - 1
        img = self.blank()
        pixel.paint(img, on, r[2])
        bright = self.lit and not self.night
        tops = tuple(rings) + (90.0,)
        for i in range(-1, ribs + 2):
            for j in range(len(rings)):
                pane = on & (col == i) & (row == j)
                if not pane.any():
                    continue
                a = float(np.clip((i + 0.5) * step - 90 - turn, -84, 84)) * RAD
                h = (tops[j] + tops[j + 1]) / 2 * RAD
                shine = -0.50 * float(steady.cos(h) * steady.sin(a)) + 0.62 * float(steady.sin(h)) + 0.60 * float(steady.cos(h) * steady.cos(a))
                odd = (i * 5 + j * 3) % 7
                shine += 0.09 if odd == 0 else -0.09 if odd == 3 else 0
                shade = r[3] if shine > 0.93 else blend(r[2], r[3], 0.5) if shine > 0.80 else r[2] if shine > 0.60 else blend(r[2], r[1], 0.5) if shine > 0.36 else r[1]
                lamp = (1.12 - abs(a) * 0.62 - h * 0.62) * glow  # it hangs low in the middle
                if self.night and lamp > 0.42:  # only the lowest panes are bright, and the others stay as they are
                    shade = blend(light[2], light[3], 0.3) if lamp > 0.86 else blend(light[2], light[1], 0.6) if lamp > 0.64 else blend(light[1], light[0], 0.55)
                elif bright:
                    if lamp > 0.8:
                        shade = blend(light[3], r[3], 0.25)
                    elif lamp > 0.55:
                        shade = blend(shade, light[3], 0.55 if heart != "amber" else 0.75)
                    elif lamp > 0.3:
                        shade = blend(shade, light[2], 0.32) if heart != "amber" else blend(shade, light[3], 0.5)
                pixel.paint(img, pane, shade)
        if inside is not None:
            inside(img, on)
        # The sky lies on the panes in slanting streaks, all of them toward the light.
        streak = (self.xx * 2 + self.yy * 3 + col * 11) % 47
        sky = on & (lon < 20) & (lon > -66) & (high > 8) & (high < 66) & ((col * 3 + row) % 4 == 1)
        pixel.paint(img, sky & (streak < 3), r[4] if bright else SLEEP[3])
        pixel.paint(img, sky & (streak > 8) & (streak < 11), r[3] if bright else SLEEP[2])
        for i, j in missing:
            pane = on & (col == i) & (row == j)
            w = RAMP["driftwood"]
            board = (self.yy + self.xx // 6) % 5
            pixel.paint(img, pane, w[1])
            pixel.paint(img, pane & (board < 4), w[2])
            pixel.paint(img, pane & (board == 0), w[3])
        # Ribs and rings are thinner the farther they turn away.
        down, across = np.gradient(lon)
        slope = np.maximum(steady.hypot(down, across), 0.2)  # degrees to a pixel, so that a line is never broken
        for k in range(ribs + 1):
            at = k * step - 90 - turn
            if at < -88 or at > 88:
                continue
            off = (lon - at) / slope
            wide = max(thick * (0.55 + 0.6 * float(steady.cos(at * RAD))), 0.72)
            line = on & (np.abs(off) < wide) & (high < 82)
            pixel.paint(img, line, b[2] if at < 30 else b[1])
            pixel.paint(img, line & (off < -wide * 0.2), b[3] if at < 30 else b[2])
            pixel.paint(img, line & (off > wide * 0.45), b[1])
        for h in rings[1:]:
            deep = (high - h) * RAD * ry * np.maximum(steady.cos(high * RAD), 0.35)
            line = on & (deep >= 0) & (deep < 1.05 * thick)
            pixel.paint(img, line, b[2])
            pixel.paint(img, line & (lon < -15), b[3])
            pixel.paint(img, line & (lon > 45), b[1])
        return self.layer(img)

    def cap(self, cx: int, y: int, kind: str = "ball") -> np.ndarray:
        """The brass cap that holds the ribs, and what stands on it."""
        c = CRYSTAL if self.lit else SLEEP
        ink = {str(i): shade for i, shade in enumerate(BRASS)} | {"c": c[2], "C": c[3], "W": c[4]}
        return self.grid(CAPS[kind], ink, cx - 6, y)

    # Doors and porches ---------------------------------------------------------------------------

    def porch(self, cx: int, low: int, leaf: str, wide: int = 28, high: int = 38, frame: str = "white_walk", sign: str = "", ink: dict[str, str] | None = None,
              open_: bool = True, lamps: bool = True, light: bool = True) -> np.ndarray:
        """A round-arched porch in front of the wall, so that a door is found at once. Its foot is at `low`."""
        f, r, img = RAMP[frame], RAMP[leaf], self.blank()
        light = light and self.lit
        x0, y0 = cx - wide // 2, low - high
        side, dy = self.xx + 0.5 - cx, self.yy + 0.5
        dx, half = np.abs(side), wide / 2
        bend = y0 + half
        ring = np.where(dy < bend, steady.hypot(dx, dy - bend), dx)
        body = (ring < half) & (dy < low) & (dy > y0)
        pixel.paint(img, body, f[2])
        pixel.paint(img, body & (side < 0) & (ring > half - 3.2), f[3])
        pixel.paint(img, body & (side > 0) & (ring > half - 2.2), f[1])
        brass = body & (ring < half - 3.6) & (ring > half - 5.2)
        pixel.paint(img, brass, BRASS[2])
        pixel.paint(img, brass & (side < 0) & (dy < bend + 6), BRASS[3])
        hole = body & (ring <= half - 5.0)
        pixel.paint(img, hole, blend(r[0], "#1a1426", 0.35))
        top, reach = int(bend), half - 5
        fan = hole & (dy < top + 1)  # a fan light above two leaves
        pixel.paint(img, fan, AMBER[3] if light else SLEEP[2])
        pixel.paint(img, fan & (ring < reach * 0.45), AMBER[4] if light else SLEEP[3])
        slant = steady.arctan2(bend - dy, side) / RAD % 45
        pixel.paint(img, fan & (ring > 2) & ((slant < 7) | (slant > 40)), BRASS[1])
        pixel.paint(img, hole & (self.yy == top + 1), BRASS[2])
        pixel.paint(img, hole & (self.yy == top + 2), BRASS[0])
        below = hole & (dy > top + 3)
        if open_:  # both leaves are swung back, and the room behind them is warm
            room = below & (dx <= reach - 3.5)
            pixel.paint(img, room, "#5b2f30" if light else "#33283a")
            pixel.paint(img, room & (self.yy > low - 8), blend(AMBER[1], "#5b2f30", 0.4) if light else "#40324a")
            pixel.paint(img, room & (dx <= reach - 5) & (self.yy > low - 5), AMBER[2] if light else "#51425a")
            below &= dx > reach - 3.5
        pixel.paint(img, below, r[2])
        pixel.paint(img, below & (side > reach - 1.2), r[1])
        pixel.paint(img, below & (side < 0) & (dx > reach - 1.2), r[3])
        if not open_:
            pixel.paint(img, below & (dx < 1), r[0])
            glassy = below & (dx > 2) & (dx < reach - 2) & (dy > top + 5) & (dy < low - 8)
            pixel.paint(img, glassy, SLEEP[1])
            pixel.paint(img, glassy & ((self.xx + self.yy) % 9 < 2), SLEEP[2])
            pixel.paint(img, below & (dx > 1) & (dx < 2.4) & (self.yy > low - 9) & (self.yy < low - 6), BRASS[3])
        steps = self.blank()
        for i in range(2):
            pixel.rect(steps, x0 - 1 - i * 2, low + i * 2, wide + 2 + i * 4, 1, WALK[4] if i == 0 else WALK[3])
            pixel.rect(steps, x0 - 1 - i * 2, low + i * 2 + 1, wide + 2 + i * 4, 1, WALK[1])
        layers = [self.layer(img), self.layer(steps)]
        if sign:
            rows = sign.strip("\n").split("\n")
            layers.append(self.grid(sign, ink or {}, cx - len(rows[0]) // 2, y0 - len(rows) + 3))
        if lamps:
            layers += [self.lamp(x, low - 25) for x in (x0 - 6, x0 + wide + 2)]
        return self.merge(layers)

    def lamp(self, x: int, y: int) -> np.ndarray:
        """A small crystal on a brass bracket."""
        c = CRYSTAL[2:] if self.lit else SLEEP[1:4]
        ink = {"b": BRASS[1], "B": BRASS[3], "c": c[0], "C": c[1], "W": c[2]}
        return self.grid(".W..\nWCc.\nWCc.\nWCc.\n.c..\nBBb.\n.b..", ink, x, y)

    def creeper(self, spots: list[tuple[int, int, int]], seed: int = 0, flower: str = "bougainvillea") -> np.ndarray:
        """Clouds of leaves and blossoms at (x, y, radius)."""
        g, p, img = RAMP["palace_garden"], RAMP[flower], self.blank()
        mask = np.zeros((self.h, self.w), bool)
        for x, y, r in spots:
            mask |= pixel.disc(self.w, self.h, x, y, r)
        rough = (self.xx * 7 + self.yy * 5 + seed) % 6
        edge = mask & ~(pixel.shift(mask, 1, 0) & pixel.shift(mask, -1, 0) & pixel.shift(mask, 0, 1) & pixel.shift(mask, 0, -1))
        mask &= ~(edge & (rough == 0))
        pixel.paint(img, mask, g[2])
        pixel.paint(img, mask & ~pixel.shift(mask, 0, -2), g[1])
        pixel.paint(img, mask & (rough == 2), g[1])
        pixel.paint(img, mask & (rough == 4) & ((self.xx + self.yy) % 3 == 0), g[3])
        for y in range(1, self.h - 1):
            for x in range(1, self.w - 1):
                if mask[y, x] and (x * 13 + y * 29 + seed * 7 + (x // 3) * (y // 3)) % 17 < 4 and (x + 2 * y + seed) % 3 == 0:
                    for dx, dy, shade in ((0, 0, p[3]), (1, 0, p[2]), (0, 1, p[2]), (1, 1, p[1])):
                        pixel.put(img, x + dx, y + dy, shade)
        return self.layer(img)

    def brass_wheel(self, cx: float, cy: float, r: float, turn: float = 0.0) -> np.ndarray:
        """A toothed wheel with four spokes."""
        img = self.blank()
        dx, dy = self.xx + 0.5 - cx, self.yy + 0.5 - cy
        far, angle = steady.hypot(dx, dy), steady.arctan2(dy, dx) / RAD + turn + 360
        body = (far < r - 1.4) | ((far < r) & (angle % 36 > 8) & (angle % 36 < 28))
        body &= ~((far > r * 0.35) & (far < r - 3) & (angle % 90 > 18) & (angle % 90 < 72))
        pixel.paint(img, body, BRASS[2])
        pixel.paint(img, body & (dx + dy > r * 0.55), BRASS[1])
        pixel.paint(img, body & (dx + dy < -r * 0.6), BRASS[4])
        pixel.paint(img, far < 1.4, BRASS[0])
        return self.layer(img)

    def on_ground(self, layers: list[np.ndarray], cx: float, cy: float, rx: float, ry: float) -> np.ndarray:
        """Everything on one picture, and a checkerboard of shade on the ground, low and to the right."""
        out = self.blank()
        inside = ((self.xx + 0.5 - cx) / rx) ** 2 + ((self.yy + 0.5 - cy) / ry) ** 2 < 1
        pixel.paint(out, inside & ((self.xx + self.yy) % 2 == 0), blend(WALK[1], WALK[0], 0.45))
        pixel.over(out, self.merge(layers))
        out[out[..., 3] > 0, 3] = 255
        return out


def three(paint, *words) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A dome dark, lit, and the light alone that lies over the dark one at night."""
    dark, lit, night = paint("dark", *words), paint("lit", *words), paint("night", *words)
    light = night.copy()
    light[(dark == night).all(axis=2)] = 0
    return dark, lit, light
