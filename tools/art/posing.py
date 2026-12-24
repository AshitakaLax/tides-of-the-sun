"""Special poses in the size of the map sprites, with room around them.

A pose is built from the same text grids as the map sprites, moved, leaned and combined with new
limbs. `Stage` works in pixels of the larger frame; its `at` is where the 16x24 or 24x24 map frame lies in it.
"""

from __future__ import annotations

import json

import numpy as np

import palette
import pixel
from rig import Rig

Spot = tuple[float, float, str]


class Stage(Rig):
    def __init__(self, width: int, height: int, ink: dict[str, str], at: tuple[int, int]) -> None:
        super().__init__(width, height)
        self.ink, self.at = ink, at

    def part(self, rows: str, x: float = 0, y: float = 0, line: bool = False) -> np.ndarray:
        """A grid at x and y of the map frame."""
        img = pixel.new(self.w, self.h)
        pixel.grid(img, self.at[0] + round(x), self.at[1] + round(y), rows, self.ink)
        return pixel.inner_line(img, palette.LINE_OF) if line else img

    def foot(self, rows: str, x: float = 0, up: int = 0) -> np.ndarray:
        """A grid whose last row stands just above the frame's bottom row, where the outline of the soles goes."""
        return self.part(rows, x, self.h - 1 - len(rows.strip("\n").split("\n")) - self.at[1] - up)

    def stroke_of(self, points: list[tuple[float, float]], color: str) -> np.ndarray:
        img = pixel.new(self.w, self.h)
        for a, b in zip(points, points[1:]):
            pixel.paint(img, self.stroke(a, b), color)
        return img

    def stack(self, layers: list[np.ndarray], over: list[Spot] | None = None) -> np.ndarray:
        out = pixel.stack(layers, palette.LINE_OF)
        pixel.over(out, self.dots(over or []))
        return out


def look(rows: str, eyes: str, lid: str = "b", half: str = "a") -> str:
    """A side view with its one eye open, soft (half shut) or shut to a short line. `lid` and `half` are the
    letters of the shut and the half shut lid. An eye of a single row has no half."""
    lines = rows.strip("\n").split("\n")
    spots = [y for y, row in enumerate(lines) if "X" in row]
    if eyes == "open" or not spots:
        return rows
    for y in spots:
        x = lines[y].index("X")
        mark = "XX" if y == spots[-1] and eyes == "shut" else "X" if y == spots[-1] else half if eyes == "soft" else lid
        lines[y] = lines[y][:x] + mark + lines[y][x + len(mark):]
    return "\n".join(lines)


def lean(img: np.ndarray, share: float, foot: int) -> np.ndarray:
    """Moves each row sideways by `share` of its height above `foot`. Whole pixels only, so nothing blurs."""
    out = np.zeros_like(img)
    for y in range(img.shape[0]):
        pixel.over(out, img[y:y + 1], int(np.floor((foot - y) * share + 0.5)), y)
    return out


def tilt(img: np.ndarray, share: float, pivot: int) -> np.ndarray:
    """Moves each column up or down by `share` of its distance to `pivot`: the nose down, the rump up."""
    out = np.zeros_like(img)
    for x in range(img.shape[1]):
        pixel.over(out, img[:, x:x + 1], x, int(np.floor((pivot - x) * share + 0.5)))
    return out


def save(who: str, states: list[tuple[str, list[np.ndarray]]], looks: list[str] | None = None) -> None:
    """The sheet, one row per animation, and the file that tells the game its frame size and rows.
    With `looks`, `states` holds the same animations once for each look, one look after the other."""
    rows = [frames for _, frames in states]
    h, w = rows[0][0].shape[:2]
    pixel.save(pixel.sheet(rows, max(map(len, rows))), f"characters/{who}/special.png")
    names = [name for name, _ in states]
    note = {"frame": [w, h], "states": names[:len(names) // len(looks)], "looks": looks} if looks else {"frame": [w, h], "states": names}
    info = json.dumps(note)
    (pixel.ASSETS / f"characters/{who}/special.json").write_text(info + "\n", encoding="utf-8")
