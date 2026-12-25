"""Parts of the tall painted houses of Port Brass: plaster, balconies, shutters, awnings, signs.

A `Town` picture can be drawn by day or by night. By night the glass, the lamps and the open doors
are lit. `both` keeps what differs, and the game lays that over the dark house.
"""

from __future__ import annotations

import numpy as np

import palette
import pixel
import steady
from houses import GLASS, LINE, RAMP, ROOF, House, blend
from pixel import rgb

LAMP_OFF = ("#8f9aa0", "#c3ccc8", "#e8ece2")
for _shade in LAMP_OFF:
    LINE.setdefault(rgb(_shade), RAMP["iron"][0])
AMBER = RAMP["amber"]
ROOM = blend(RAMP["leather"][0], RAMP["leather"][1], 0.35)  # a room seen through a door by day


class Town(House):
    """A house in the city, seen from the front."""

    def __init__(self, columns: int, rows: int, night: bool = False) -> None:
        super().__init__(columns, rows)
        self.night = night

    def blank(self) -> np.ndarray:
        return pixel.new(self.w, self.h)

    # Walls ---------------------------------------------------------------------------------------

    def plaster(self, x: int, y: int, w: int, h: int, ramp: str, shade: int = 4, plinth: int = 5, bare: tuple[tuple[int, int], ...] = ()) -> np.ndarray:
        """Painted plaster: light from the left, the eave's shade on top, a stone foot. `bare` are spots
        where the plaster has come off the bricks."""
        r, img = RAMP[ramp], self.blank()
        pixel.rect(img, x, y, w, h, r[2])
        pixel.rect(img, x, y, 2, h, r[3])
        pixel.rect(img, x + w - 4, y, 4, h, blend(r[2], r[1], 0.35))
        pixel.rect(img, x + w - 1, y, 1, h, r[1])
        for i in range(0, w - 8, 11):  # old streaks of rain and brush
            k = (i * 7 + w) % (h - 12)
            pixel.rect(img, x + 4 + i, y + 6 + k, 4 + i % 3, 1, blend(r[2], r[3], 0.6))
            pixel.rect(img, x + 7 + i, y + 6 + (k * 3 + 11) % (h - 12), 3, 1, blend(r[2], r[1], 0.35))
        if shade:
            pixel.rect(img, x, y, w, shade, blend(r[2], r[1], 0.75))
            pixel.rect(img, x, y, w, 1, r[1])
        brick = RAMP["roof"]
        for bx, by in bare:
            for j, (dx, n) in enumerate(((1, 6), (0, 9), (0, 8), (2, 5))):
                pixel.rect(img, bx + dx, by + j * 2, n, 2, blend(brick[2], r[2], 0.35))
                pixel.rect(img, bx + dx, by + j * 2 + 1, n, 1, blend(brick[1], r[1], 0.4))
                pixel.put(img, bx + (2 if j % 2 else 5), by + j * 2, blend(brick[1], r[1], 0.4))
        if plinth:
            t = RAMP["terrace"]
            pixel.rect(img, x, y + h - plinth, w, plinth, t[2])
            pixel.rect(img, x, y + h - plinth, w, 1, t[4])
            pixel.rect(img, x, y + h - 1, w, 1, t[1])
            for i in range(x + 5, x + w - 1, 9):
                pixel.rect(img, i, y + h - plinth + 1, 1, plinth - 1, t[1])
        return self.layer(img)

    def cornice(self, x: int, y: int, w: int, ramp: str = "wall_white", teeth: bool = True) -> np.ndarray:
        """A molding between two floors, with small teeth under it."""
        r, img = RAMP[ramp], self.blank()
        pixel.rect(img, x, y, w, 1, r[3])
        pixel.rect(img, x, y + 1, w, 1, r[2])
        pixel.rect(img, x + 1, y + 2, w - 2, 1, r[1])
        if teeth:
            for i in range(x + 2, x + w - 2, 4):
                pixel.rect(img, i, y + 3, 2, 1, r[2])
        return self.layer(img)

    def quoins(self, x: int, y: int, h: int, right: bool = False, ramp: str = "wall_white") -> np.ndarray:
        """Corner stones, long and short in turn."""
        r, img = RAMP[ramp], self.blank()
        for i in range(h // 5):
            w = 6 if i % 2 else 4
            left = x - w if right else x
            pixel.rect(img, left, y + i * 5, w, 4, r[2] if right else r[3])
            pixel.rect(img, left, y + i * 5 + 4, w, 1, r[1])
        return self.layer(img, line=False)

    def tiles(self, x0: int, x1: int, top: int, eave: int, hip: int = 8) -> np.ndarray:
        """A tiled roof that comes toward us, with a white gutter board under it."""
        roof = self.slope([(x0 + hip, top), (x1 - hip, top), (x1, eave), (x0, eave)])
        img = self.blank()
        w = RAMP["wall_white"]
        pixel.rect(img, x0 + 3, eave + 1, x1 - x0 - 6, 1, w[2])
        pixel.rect(img, x0 + 3, eave + 2, x1 - x0 - 6, 1, w[1])
        for i in range(x0 + 5, x1 - 5, 6):
            pixel.rect(img, i, eave + 2, 2, 2, RAMP["wood"][1])
        return self.merge([self.layer(img), roof])

    # Openings ------------------------------------------------------------------------------------

    def pane(self, img: np.ndarray, x: int, y: int, w: int, h: int, dark: bool = False, who: str = "") -> None:
        """Glass. By night there is a lamp behind it, unless everybody is asleep."""
        if self.night and not dark:
            pixel.rect(img, x, y, w, h, AMBER[3])
            pixel.rect(img, x, y + h - max(2, h // 4), w, max(2, h // 4), AMBER[2])
            pixel.rect(img, x + w // 3, y + 1, max(1, w // 3), max(1, h // 3), AMBER[4])
            if who == "cat":
                pixel.grid(img, x + 1, y + h - 5, "k..k.\nkkkk.\nkkkkk\n.kkkk\n.kkkk", {"k": AMBER[0]})
            elif who == "person":
                pixel.grid(img, x + w // 2 - 2, y + h - 8, ".kkk.\n.kkk.\n.kkk.\n..k..\nkkkkk\nkkkkk\nkkkkk\nkkkkk", {"k": blend(AMBER[1], AMBER[0], 0.4)})
            return
        pixel.rect(img, x, y, w, h, GLASS[1])
        pixel.rect(img, x, y, w, 1, GLASS[0])
        for k in range(h):
            if 0 <= w - 2 - k < w:
                pixel.put(img, x + w - 2 - k, y + k, GLASS[2])
            if 0 <= w - 4 - k < w:
                pixel.put(img, x + w - 4 - k, y + k, blend(GLASS[1], GLASS[2], 0.4))

    def sash(self, x: int, y: int, w: int = 10, h: int = 14, shutters: str = "", arch: bool = False, box: str = "", dark: bool = False,
             curtain: str = "", who: str = "", frame: str = "wall_white") -> np.ndarray:
        """A window with a frame, a cross and open shutters. `box` is the flower in its box."""
        c, img = RAMP[frame], self.blank()
        layers = []
        if shutters:
            s, leaves = RAMP[shutters], self.blank()
            for side, sx in enumerate((x - 5, x + w)):
                pixel.rect(leaves, sx, y, 5, h, s[2])
                pixel.rect(leaves, sx, y, 1, h, s[3])
                pixel.rect(leaves, sx + 4, y, 1, h, s[1])
                for k in range(y + 2, y + h - 1, 2):
                    pixel.rect(leaves, sx + 1, k, 3, 1, blend(s[2], s[1], 0.7))
                pixel.rect(leaves, sx, y + h // 2, 5, 1, s[3])
            layers.append(self.layer(leaves))
        pixel.rect(img, x, y, w, h, c[3])
        pixel.rect(img, x + w - 1, y, 1, h, c[1])
        self.pane(img, x + 1, y + 1, w - 2, h - 2, dark, who)
        if curtain and not self.night:
            t = RAMP[curtain]
            for k in range(h - 3):
                n = max(1, 3 - k // 3)
                pixel.rect(img, x + 1, y + 1 + k, n, 1, t[3])
                pixel.rect(img, x + w - 1 - n, y + 1 + k, n, 1, t[2])
        pixel.rect(img, x + w // 2 - (w + 1) % 2, y + 1, 1, h - 2, c[2])
        pixel.rect(img, x + 1, y + h // 2 - 1, w - 2, 1, c[2])
        if arch:
            for sx, d in ((x, 1), (x + w - 1, -1)):
                for px, py in ((0, 0), (1, 0), (0, 1)):
                    img[y + py, sx + px * d] = 0
                pixel.put(img, sx + d, y + 1, c[2])
        layers.append(self.layer(img))
        sill = self.blank()
        pixel.rect(sill, x - 1, y + h, w + 2, 1, c[3])
        pixel.rect(sill, x - 1, y + h + 1, w + 2, 1, c[1])
        layers.append(self.layer(sill))
        if box:
            layers.append(self.flowers(x - 1, y + h - 1, w + 2, box))
        return self.merge(layers)

    def flowers(self, x: int, y: int, w: int, ramp: str = "coral_pink") -> np.ndarray:
        """A long box of blossoms that hang over its edge."""
        g, f, t, img = RAMP["leaf"], RAMP[ramp], RAMP["roof"], self.blank()
        pixel.rect(img, x, y + 2, w, 3, t[2])
        pixel.rect(img, x, y + 4, w, 1, t[1])
        for k in range(w):
            pixel.rect(img, x + k, y + (k * 5 % 3 == 0), 1, 2, g[2] if k % 3 else g[3])
            if k % 4 == 1:
                pixel.rect(img, x + k, y - 1 + k % 3 % 2, 2, 2, f[2])
                pixel.put(img, x + k, y - 1 + k % 3 % 2, f[3])
            elif k % 4 == 3:
                pixel.rect(img, x + k, y + 2, 1, 1 + k % 3, g[2])
                if k % 8 == 3:
                    pixel.put(img, x + k, y + 4, f[2])
        return self.layer(img)

    def balcony(self, x: int, y: int, w: int, box: str = "", deep: int = 3) -> np.ndarray:
        """An iron railing of ten rows on a stone slab with brackets. `y` is the top of the rail."""
        i, s, img = RAMP["iron"], RAMP["wall_white"], self.blank()
        for k in range(x, x + w, 3):
            pixel.rect(img, k, y + 1, 1, 9, i[1])
        for k in range(x + 1, x + w - 1, 6):  # curls
            pixel.put(img, k, y + 4, i[2])
            pixel.put(img, k + 1, y + 4, i[2])
        pixel.rect(img, x, y, w, 1, i[3])
        pixel.rect(img, x, y + 8, w, 1, i[1])
        slab = self.blank()
        pixel.rect(slab, x - 2, y + 10, w + 4, 1, s[3])
        pixel.rect(slab, x - 2, y + 11, w + 4, deep - 2, s[2])
        pixel.rect(slab, x - 2, y + 9 + deep, w + 4, 1, s[1])
        for k in (x + 2, x + w - 5):
            pixel.rect(slab, k, y + 10 + deep, 3, 2, s[2])
            pixel.rect(slab, k + 1, y + 12 + deep, 2, 1, s[1])
        layers = [self.layer(img, line=False), self.layer(slab)]
        if box:
            layers.append(self.flowers(x + 1, y - 1, w - 2, box))
        return self.merge(layers)

    def door(self, x: int, y: int, h: int, w: int = 14, leaf: str = "paint_teal", frame: str = "wall_white", arch: bool = True, open: bool = False) -> np.ndarray:
        """A house door. The ones somebody can enter stand open and show a warm room."""
        f, r, img = RAMP[frame], RAMP[leaf], self.blank()
        pixel.rect(img, x, y, w, h, f[3])
        pixel.rect(img, x + w - 2, y + 1, 2, h - 1, f[1])
        inner = self.box(x + 2, y + 2, w - 4, h - 2)
        if open:
            pixel.paint(img, inner, AMBER[2] if self.night else ROOM)
            pixel.rect(img, x + 4, y + h // 3, w - 7, h - h // 3, AMBER[3] if self.night else blend(RAMP["leather"][1], AMBER[1], 0.35))
            pixel.rect(img, x + 2, y + h - 6, w - 4, 6, AMBER[3] if self.night else blend(AMBER[1], AMBER[2], 0.4))
            pixel.rect(img, x + 4, y + h - 3, w - 8, 3, AMBER[4] if self.night else AMBER[3])
            n = max(3, w // 5)
            for lx, tone in ((x + 2, 2), (x + w - 2 - n, 1)):  # both leaves, swung in
                pixel.rect(img, lx, y + 2, n, h - 2, r[tone])
                pixel.rect(img, lx, y + 2, 1, h - 2, r[tone + 1])
                pixel.rect(img, lx + (n - 1 if tone == 2 else 0), y + 2, 1, h - 2, r[0])
                for k in (h // 4, h * 2 // 3):
                    pixel.rect(img, lx + 1, y + k, n - 2, 1, r[tone - 1])
                pixel.put(img, lx + n // 2, y + h // 2, RAMP["brass"][3])
        else:
            pixel.paint(img, inner, r[2])
            pixel.rect(img, x + 2, y + 2, 1, h - 2, r[3])
            pixel.rect(img, x + w // 2, y + 2, 1, h - 2, r[0])
            for lx in (x + 4, x + w // 2 + 2):
                for k, n in ((5, h // 3), (h // 2 + 2, h // 3)):
                    pixel.rect(img, lx, y + k, w // 2 - 5, n, r[1])
                    pixel.rect(img, lx, y + k + n - 1, w // 2 - 5, 1, r[3])
            pixel.put(img, x + w // 2 + 1, y + h // 2, RAMP["brass"][3])
            pixel.put(img, x + w // 2 - 1, y + h // 2, RAMP["brass"][3])
        if arch:
            for sx, d in ((x, 1), (x + w - 1, -1)):
                for px, py in ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2)):
                    if py < h:
                        img[y + py, sx + px * d] = 0
                for px, py in ((3, 1), (2, 2), (2, 3)):
                    pixel.put(img, sx + px * d, y + py, f[2])
            pixel.rect(img, x + w // 2 - 1, y, 3, 3, f[2])
        return self.layer(img)

    def step(self, x: int, w: int, high: int = 3) -> np.ndarray:
        """One or two stone steps on the bottom rows."""
        t, img = RAMP["terrace"], self.blank()
        pixel.rect(img, x, self.h - high, w, high, t[3])
        pixel.rect(img, x, self.h - high, w, 1, t[4])
        pixel.rect(img, x, self.h - 1, w, 1, t[1])
        return self.layer(img)

    def arcade(self, x: int, y: int, w: int, h: int, bays: int, ramp: str) -> np.ndarray:
        """A row of round arches one could sit under."""
        r, img = RAMP[ramp], self.blank()
        bay = w // bays
        for b in range(bays):
            cx, rad = x + b * bay + bay / 2, bay / 2 - 3
            side = np.abs(self.xx + 0.5 - cx)
            hole = ((side < rad) & (self.yy >= y + rad) & (self.yy < y + h)) | (steady.hypot(side, self.yy + 0.5 - y - rad) < rad) & (self.yy < y + rad)
            ring = ((side < rad + 2) & (self.yy >= y + rad) & (self.yy < y + h)) | (steady.hypot(side, self.yy + 0.5 - y - rad) < rad + 2) & (self.yy < y + rad)
            pixel.paint(img, ring, RAMP["wall_white"][3])
            pixel.paint(img, ring & (self.xx > cx), RAMP["wall_white"][2])
            pixel.paint(img, hole, blend(r[0], r[1], 0.18))
            pixel.paint(img, hole & (self.yy > y + h - 5), blend(r[0], r[1], 0.5))
            pixel.paint(img, hole & (self.xx < cx - rad + 2), r[0])
        return self.layer(img)

    # What hangs on a house -------------------------------------------------------------------------

    def awning(self, x: int, y: int, w: int, h: int = 9, ramp: str = "coral_pink", spread: int = 3, wide: int = 5) -> np.ndarray:
        """Striped canvas that comes toward us and grows on the way, with a scalloped edge."""
        a, c, img = RAMP[ramp], RAMP["wall_cream"], self.blank()
        for j in range(h):
            grow = spread * j // max(h - 1, 1)
            for px in range(x - grow, x + w + grow):
                at = (px - x + grow) * w // (w + 2 * grow)
                color = a if at // wide % 2 == 0 else c
                tone = color[3] if j < 2 else color[2]
                if at % wide == wide - 1:
                    tone = blend(color[2], color[1], 0.45)
                pixel.put(img, px, y + j, tone)
        left, right = x - spread, x + w + spread
        for px in range(left, right):
            color = a if (px - left) // wide % 2 == 0 else c
            pixel.put(img, px, y + h, color[1])
            u = (px - left) % wide
            pixel.put(img, px, y + h + 1, blend(color[2], color[1], 0.3))
            if 0 < u < wide - 1 or wide < 4:
                pixel.put(img, px, y + h + 2, color[1])
        return self.layer(img)

    def rods(self, x: int, w: int, y: int, h: int) -> np.ndarray:
        """The two poles an awning over the street stands on."""
        img = self.blank()
        t = RAMP["timber"]
        for px in (x, x + w - 3):
            pixel.rect(img, px, y, 3, h, t[2])
            pixel.rect(img, px, y, 1, h, t[4])
            pixel.rect(img, px + 2, y, 1, h, t[1])
            pixel.rect(img, px - 1, y + h - 2, 5, 2, RAMP["iron"][1])
        return self.layer(img)

    def lamp(self, x: int, y: int) -> np.ndarray:
        """A brass lamp on the wall, six by seven."""
        b, img = RAMP["brass"], self.blank()
        tones = (AMBER[2], AMBER[3], AMBER[4]) if self.night else LAMP_OFF
        pixel.grid(img, x, y, "..bb..\n.bBBb.\nbyYYyb\nbyWYyb\nbyYYyb\n.bbbb.", {"b": b[1], "B": b[3], "y": tones[0], "Y": tones[1], "W": tones[2]})
        return self.layer(img)

    def board(self, x: int, y: int, w: int, h: int, ramp: str = "wall_cream", icon: str = "", ink: dict[str, str] | None = None, chains: bool = False) -> np.ndarray:
        """A painted sign in a wooden frame with a small picture in the middle."""
        r, wood, img = RAMP[ramp], RAMP["wood"], self.blank()
        pixel.rect(img, x, y, w, h, wood[3])
        pixel.rect(img, x, y + h - 1, w, 1, wood[1])
        pixel.rect(img, x + w - 1, y, 1, h, wood[1])
        pixel.rect(img, x + 1, y + 1, w - 2, h - 2, r[2])
        pixel.rect(img, x + 1, y + 1, w - 2, 1, r[3])
        if chains:
            for px in (x + 2, x + w - 3):
                pixel.rect(img, px, y - 3, 1, 3, RAMP["iron"][1])
        layers = [self.layer(img)]
        if icon:
            rows = icon.strip("\n").split("\n")
            layers.append(self.grid(icon, ink or {}, x + (w - len(rows[0])) // 2, y + (h - len(rows)) // 2, line=False))
        return self.merge(layers)

    def lettering(self, x: int, y: int, w: int, color: str) -> np.ndarray:
        """Painted writing too small to read: strokes of different length."""
        img = self.blank()
        k, n = 0, 0
        while k < w - 2:
            size = (3, 2, 4, 2, 3, 1)[n % 6]
            pixel.rect(img, x + k, y, min(size, w - k), 3, color)
            if n % 2:
                img[y, x + k] = 0
            k += size + 1
            n += 1
        return img

    def creeper(self, spots: list[tuple[int, int, int]], ramp: str = "bougain", seed: int = 0) -> np.ndarray:
        """Bougainvillea: round clouds of leaves and blossoms at (x, y, radius)."""
        g, f, img = RAMP["leaf"], RAMP[ramp], self.blank()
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
                    pixel.put(img, x, y, f[3])
                    pixel.put(img, x + 1, y, f[2])
                    pixel.put(img, x, y + 1, f[2])
                    pixel.put(img, x + 1, y + 1, f[1])
        return self.layer(img)

    def washing(self, x0: int, y0: int, x1: int, y1: int, things: str, sag: int = 4) -> np.ndarray:
        """A line between two points, and what hangs on it. Letters: s shirt, t trousers, c cloth, k sock,
        r ribbon, d dress. A capital letter is the same in another color, a dot is a gap."""
        line = self.blank()
        n = x1 - x0
        at = lambda x: round(y0 + (y1 - y0) * (x - x0) / n + sag * (1 - ((x - (x0 + x1) / 2) / (n / 2)) ** 2))
        for x in range(x0, x1 + 1):
            pixel.put(line, x, at(x), RAMP["canvas"][3 if x % 3 else 1])
        layers = [line]
        x = x0 + 3
        colors = {"s": "wall_white", "S": "blue", "t": "dusk", "T": "leather", "c": "wall_white", "C": "coral_gold", "k": "red", "K": "teal", "d": "wall_rose", "D": "coral_pink", "r": "bougain", "R": "teal", "g": "coral_gold", "b": "blue"}
        for ch in things:
            if ch == ".":
                x += 4
                continue
            r = RAMP[colors[ch]]
            rows = CLOTHES[{"g": "r", "b": "r"}.get(ch, ch.lower())]
            layers.append(self.grid(rows, {"1": r[1], "2": r[2], "3": r[3], "p": RAMP["wood"][3]}, x, at(x + 3)))
            x += len(rows.strip("\n").split("\n")[0]) + 2
        return self.merge(layers)

    def brass_gear(self, cx: float, cy: float, r: float, teeth: int = 10, turn: float = 0.0, ramp: str = "brass", hole: bool = True) -> np.ndarray:
        """A toothed wheel with spokes."""
        b, img = RAMP[ramp], self.blank()
        dx, dy = self.xx + 0.5 - cx, self.yy + 0.5 - cy
        far, angle = steady.hypot(dx, dy), (np.degrees(steady.arctan2(dy, dx)) + turn) % (360 / teeth) / (360 / teeth)
        body = far < r - 1.6
        body |= (far < r) & (angle > 0.22) & (angle < 0.78)
        if hole and r > 7:
            spoke = (np.degrees(steady.arctan2(dy, dx)) + turn) % 72
            body &= ~((far > r * 0.32) & (far < r - 4) & (spoke > 16) & (spoke < 56))
        pixel.paint(img, body, b[2])
        pixel.paint(img, body & (dx + dy > r * 0.55), b[1])
        pixel.paint(img, body & (dx + dy < -r * 0.7), b[3])
        pixel.paint(img, body & (far > r * 0.2) & (far < r * 0.32), b[1])
        pixel.paint(img, far < max(1.2, r * 0.18), RAMP["iron"][1])
        return self.layer(img)

    def barrel_top(self, x: int, y: int, goods: str, heap: str = "") -> np.ndarray:
        """A half barrel full of something round."""
        w, g = RAMP["wood"], RAMP[goods]
        ink = {"1": w[1], "2": w[2], "3": w[3], "i": RAMP["iron"][1], "a": g[2], "b": g[3], "c": g[1]}
        return self.grid(heap or HALF_BARREL, ink, x, y)


CLOTHES = {
    "s": "2p222p2\n3322222\n3.222.2\n..222..\n..322..\n..221..",
    "t": "2p2p2\n32221\n32.21\n32.21\n32.21\n32.21\n21.11",
    "c": "2p2222p2\n33222221\n32222221\n32222221\n32222211\n21221111",
    "k": "2p.\n32.\n32.\n322\n.11",
    "d": ".2p2.\n32221\n.221.\n.322.\n32221\n32221\n3222111",
    "r": "p3\n22\n32\n.2\n23\n22\n.2\n21\n2.\n12\n.1",
}
HALF_BARREL = """
..abacba..
.bacbabac.
i22333222i
.23333221.
.i222222i.
.12222211.
"""


def both(paint, *words) -> tuple[np.ndarray, np.ndarray]:
    """A house by day, and its lights alone."""
    day, night = paint(False, *words), paint(True, *words)
    lights = night.copy()
    lights[(day == night).all(axis=2)] = 0
    return day, lights
