"""The page of Brass Quay: a tile page that knows about lights and keeps to 256 colors."""

from __future__ import annotations

import numpy as np

import palette
import pixel
from tiles import Page, T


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
    far += np.triu(np.full(far.shape, np.inf)).T + np.diag(np.full(len(c), np.inf))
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
    def light(self, name: str, pictures: list[list[np.ndarray]] | np.ndarray, states: list[str] | None = None) -> None:
        """A light: neither night nor the Static dims it."""
        self.thing(name, pictures, states)
        self.info["objects"][name]["glow"] = True

    def save(self, name: str) -> None:
        img = settle(np.vstack(self.rows), 250)
        self.rows = [img[y:y + T] for y in range(0, img.shape[0], T)]
        super().save(name)
