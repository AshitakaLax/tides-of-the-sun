"""Tile sheets: placing tiles on a page, writing the .json beside it, and drawing ground edges.

The layout is fixed in docs/ASSET_LAYOUT.md. An edge tile starts from a field of distances: how far
each pixel is inside ground `a`. Painters turn distance into bands (foam, wet sand, shadow), so a
new pair of grounds needs only a new painter.
"""

from __future__ import annotations

import json
from typing import Callable

import numpy as np

import pixel
import steady

T = 16
PAD = 4  # edges are painted with a margin, so that lines and shadows run on into the next tile
N, NE, E, SE, S, SW, WEST, NW = 1, 2, 4, 8, 16, 32, 64, 128
CORNERS = ((NW, N, WEST), (NE, N, E), (SE, S, E), (SW, S, WEST))
MASKS = [m for m in range(256) if all(not m & c or (m & a and m & b) for c, a, b in CORNERS)]
assert len(MASKS) == 47


class Page:
    """Rows of 16 tiles, filled from the top."""

    def __init__(self) -> None:
        self.rows: list[np.ndarray] = []
        self.info: dict[str, dict] = {"tiles": {}, "edges": {}, "objects": {}}
        self.x = self.y = self.high = 0

    def _place(self, img: np.ndarray) -> list[int]:
        w, h = img.shape[1] // T, img.shape[0] // T
        assert img.shape[0] % T == 0 and img.shape[1] % T == 0 and w <= 16, img.shape
        if self.x + w > 16:
            self.new_row()
        while len(self.rows) < self.y + h:
            self.rows.append(pixel.new(16 * T, T))
        for i in range(h):
            pixel.over(self.rows[self.y + i], img[i * T:(i + 1) * T], self.x * T, 0)
        at = [self.x, self.y]
        self.x += w
        self.high = max(self.high, h)
        return at

    def new_row(self) -> None:
        self.x, self.y, self.high = 0, self.y + self.high, 0

    def ground(self, name: str, variants: list[np.ndarray]) -> None:
        self.info["tiles"][name] = {"at": self._place(np.hstack(variants)), "count": len(variants)}

    def animated(self, name: str, frames: list[np.ndarray]) -> None:
        self.info["tiles"][name] = {"at": self._place(np.hstack(frames)), "frames": len(frames)}

    def edge(self, name: str, paint: Callable[[int, int, int], np.ndarray], frames: int = 1) -> None:
        """`paint(mask, frame, number)` returns one padded tile."""
        if self.x:
            self.new_row()
        blocks = []
        for f in range(frames):
            block = pixel.new(16 * T, 3 * T)
            for i, m in enumerate(MASKS):
                tile = paint(m, f, i)
                pixel.over(block, tile[PAD:PAD + T, PAD:PAD + T], i % 16 * T, i // 16 * T)
            blocks.append(block)
        at = self._place(np.vstack(blocks))
        self.info["edges"][name] = {"at": at} | ({"frames": frames} if frames > 1 else {})
        self.new_row()

    def same_edge(self, name: str, other: str) -> None:
        """A second name for a block that serves two pairs of grounds."""
        self.info["edges"][name] = self.info["edges"][other]

    def thing(self, name: str, pictures: list[list[np.ndarray]] | np.ndarray, states: list[str] | None = None) -> None:
        """An object. `pictures` is one picture, or rows of states with their frames."""
        rows = [[pictures]] if isinstance(pictures, np.ndarray) else pictures
        h, w = rows[0][0].shape[:2]
        entry = {"at": self._place(np.vstack([np.hstack(r) for r in rows])), "size": [w // T, h // T]}
        if len(rows[0]) > 1:
            entry["frames"] = len(rows[0])
        if states:
            entry["states"] = states
        self.info["objects"][name] = entry

    def save(self, name: str) -> None:
        img = np.vstack(self.rows)
        pixel.save(img, f"tiles/{name}.png")
        lines = [f' "{part}": {{\n' + ",\n".join(f'  "{k}": {json.dumps(v)}' for k, v in entries.items()) + "\n }"
                 for part, entries in self.info.items()]
        (pixel.ASSETS / f"tiles/{name}.json").write_text("{\n" + ",\n".join(lines) + "\n}\n")
        print(f"{name}: {len(self.rows)} rows, {len(np.unique(img.reshape(-1, 4), axis=0))} colors")


class Bank:
    """The outline of a ground: how far it stays back from the tile's border, and how it wavers.

    `wave` is sixteen numbers that repeat along every border, so neighbors always meet."""

    def __init__(self, back: float, wave: list[float], corner: float) -> None:
        self.back, self.wave, self.corner = back, np.array(wave, dtype=float), corner
        self.cache: dict[int, np.ndarray] = {}

    def distance(self, mask: int) -> np.ndarray:
        """Pixels inside the ground, counted from its outline. Negative numbers are outside."""
        if mask in self.cache:
            return self.cache[mask]
        yy, xx = np.mgrid[-PAD:T + PAD, -PAD:T + PAD]
        along_x, along_y = self.back + self.wave[xx % T], self.back + np.roll(self.wave, 5)[yy % T]
        side = {N: yy + 0.5 - along_x, S: T - 0.5 - yy - np.roll(along_x, 7, axis=1), WEST: xx + 0.5 - along_y, E: T - 0.5 - xx - np.roll(along_y, 7, axis=0)}
        r = self.corner
        out = np.full(xx.shape, 99.0)
        for bit, d in side.items():
            if not mask & bit:
                out = np.minimum(out, d)
        for corner, a, b in CORNERS:
            da, db = side[a], side[b]
            if not mask & a and not mask & b:
                rounded = np.where((da < r) & (db < r), r - steady.hypot(np.maximum(r - da, 0), np.maximum(r - db, 0)), np.minimum(da, db))
                out = np.minimum(out, rounded)
            elif mask & a and mask & b and not mask & corner:
                ea, eb = -da, -db
                hole = np.where((ea < r) & (eb < r), r - steady.hypot(np.maximum(r - ea, 0), np.maximum(r - eb, 0)), np.minimum(ea, eb))
                out = np.minimum(out, -hole)
        self.cache[mask] = out
        return out


def wide(tile: np.ndarray) -> np.ndarray:
    """A tile repeated into the margin."""
    at = np.arange(-PAD, T + PAD) % T
    return tile[np.ix_(at, at)].copy()


def facing(inside: np.ndarray, dx: int, dy: int) -> np.ndarray:
    """Pixels of a shape whose neighbor at (dx, dy) lies outside it."""
    out = inside & ~pixel.shift(inside, -dx, -dy)
    if dy:
        out[-1 if dy > 0 else 0] = False
    if dx:
        out[:, -1 if dx > 0 else 0] = False
    return out
