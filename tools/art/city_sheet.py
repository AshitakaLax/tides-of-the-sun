"""The page of Brass Quay: a tile page that packs its objects closely, knows about lights, and keeps to
256 colors. A phone may refuse a picture taller than 4096 pixels, so there is a check for that too."""

from __future__ import annotations

import numpy as np

import palette
import pixel
from tiles import Page, T

TALLEST = 4096


def settle(img: np.ndarray, limit: int) -> np.ndarray:
    """Merges the shades that nobody can tell apart until the picture fits an indexed PNG. The rarer
    shade of the closest pair takes on the other one. Colors of the ramps give way last."""
    flat = img.reshape(-1, 4)
    solid = flat[:, 3] > 0
    colors, index, count = np.unique(flat[solid][:, :3], axis=0, return_inverse=True, return_counts=True)
    index = index.reshape(-1)
    named = {pixel.rgb(shade) for ramp in palette.RAMPS.values() for shade in ramp}
    weight = count.astype(float) * np.array([20.0 if tuple(int(v) for v in c) in named else 1.0 for c in colors])
    goal = np.arange(len(colors))
    c = colors.astype(float)
    # The eye is keenest for green and dullest for blue.
    far = np.sqrt((((c[:, None] - c[None]) * np.array([0.9, 1.2, 0.8])) ** 2).sum(axis=2))
    far[np.tril_indices(len(c))] = np.inf
    alive = len(colors)
    while alive > limit:
        cost = far + 1.5 * np.log1p(np.minimum(weight[:, None], weight[None]))
        a, b = np.unravel_index(int(np.argmin(cost)), cost.shape)
        keep, gone = (a, b) if weight[a] >= weight[b] else (b, a)
        goal[goal == gone] = keep
        weight[keep] += weight[gone]
        far[gone, :] = far[:, gone] = np.inf
        alive -= 1
    out = flat.copy()
    out[solid, :3] = colors[goal[index]]
    return out.reshape(img.shape)


class CityPage(Page):
    def __init__(self) -> None:
        super().__init__()
        self.loose: list[tuple[str, np.ndarray]] = []

    def thing(self, name: str, pictures: list[list[np.ndarray]] | np.ndarray, states: list[str] | None = None) -> None:
        """An object as in `Page.thing`. Its place on the sheet is found when the page is saved."""
        rows = [[pictures]] if isinstance(pictures, np.ndarray) else pictures
        h, w = rows[0][0].shape[:2]
        entry: dict = {"at": [0, 0], "size": [w // T, h // T]}
        if len(rows[0]) > 1:
            entry["frames"] = len(rows[0])
        if states:
            entry["states"] = states
        self.info["objects"][name] = entry
        self.loose.append((name, np.vstack([np.hstack(r) for r in rows])))

    def light(self, name: str, pictures: list[list[np.ndarray]] | np.ndarray, states: list[str] | None = None) -> None:
        """A light: neither night nor the Static dims it. Most of such a picture is empty, so rows on
        top and pairs of columns at the sides are left out: things stand on the middle of their foot."""
        rows = [[pictures]] if isinstance(pictures, np.ndarray) else pictures
        while all(not one[:T, :, 3].any() for row in rows for one in row):
            rows = [[one[T:] for one in row] for row in rows]
        while all(one.shape[1] > 2 * T and not one[:, :T, 3].any() and not one[:, -T:, 3].any() for row in rows for one in row):
            rows = [[one[:, T:-T] for one in row] for row in rows]
        self.thing(name, rows, states)
        self.info["objects"][name]["glow"] = True

    def _pack(self) -> None:
        """The tallest things first, each in the highest gap that is wide enough."""
        if self.x:
            self.new_row()
        first = self.y
        taken = np.zeros((1024, 16), bool)
        spots = []
        for name, img in sorted(self.loose, key=lambda one: (-one[1].shape[0], -one[1].shape[1], one[0])):
            h, w = img.shape[0] // T, img.shape[1] // T
            assert w <= 16 and img.shape[0] % T == 0 and img.shape[1] % T == 0, name
            y, x = next((y, x) for y in range(1024) for x in range(17 - w) if not taken[y:y + h, x:x + w].any())
            taken[y:y + h, x:x + w] = True
            self.info["objects"][name]["at"] = [x, first + y]
            spots.append((img, x, y))
        deep = int(np.nonzero(taken.any(axis=1))[0][-1]) + 1
        board = pixel.new(16 * T, deep * T)
        for img, x, y in spots:
            pixel.over(board, img, x * T, y * T)
        self.rows += [board[y:y + T] for y in range(0, deep * T, T)]

    def save(self, name: str) -> None:
        self._pack()
        img = settle(np.vstack(self.rows), 250)
        assert img.shape[0] <= TALLEST, "%d rows are too many for a phone" % len(self.rows)
        self.rows = [img[y:y + T] for y in range(0, img.shape[0], T)]
        super().save(name)
