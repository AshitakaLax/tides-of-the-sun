"""Shared drawing helpers for every art tool.

Pictures are RGBA numpy arrays with hard edges: alpha is 0 or 255, and every color comes
from a named ramp, so a finished picture always saves as an indexed PNG without loss.
Light comes from the top left. Outlines are dark shades of a color, never black.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets"


def rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def new(width: int, height: int) -> np.ndarray:
    return np.zeros((height, width, 4), dtype=np.uint8)


def paint(img: np.ndarray, mask: np.ndarray, color: str) -> None:
    img[mask] = (*rgb(color), 255)


def put(img: np.ndarray, x: int, y: int, color: str) -> None:
    if 0 <= x < img.shape[1] and 0 <= y < img.shape[0]:
        img[y, x] = (*rgb(color), 255)


def rect(img: np.ndarray, x: int, y: int, w: int, h: int, color: str) -> None:
    img[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0)] = (*rgb(color), 255)


def grid(img: np.ndarray, x: int, y: int, rows: str, colors: dict[str, str]) -> None:
    """Stamps hand-placed pixels. `.` is transparent."""
    for dy, row in enumerate(rows.strip("\n").split("\n")):
        for dx, ch in enumerate(row):
            if ch != "." and ch != " ":
                put(img, x + dx, y + dy, colors[ch])


def shape(width: int, height: int, draw, scale: int = 8) -> np.ndarray:
    """A hard-edged mask: `draw(d, s)` paints it large, and a pixel counts when half covered."""
    big = Image.new("L", (width * scale, height * scale), 0)
    draw(ImageDraw.Draw(big), scale)
    a = np.asarray(big, dtype=np.float32).reshape(height, scale, width, scale).mean(axis=(1, 3))
    return a >= 127.5


def poly(width: int, height: int, points: list[tuple[float, float]]) -> np.ndarray:
    return shape(width, height, lambda d, s: d.polygon([(x * s, y * s) for x, y in points], fill=255))


def disc(width: int, height: int, cx: float, cy: float, r: float) -> np.ndarray:
    yy, xx = np.mgrid[0:height, 0:width]
    return (xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2 <= r * r


def shift(mask: np.ndarray, dx: int, dy: int) -> np.ndarray:
    out = np.zeros_like(mask)
    h, w = mask.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = \
        mask[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def grow(mask: np.ndarray, corners: bool = False) -> np.ndarray:
    out = mask | shift(mask, 1, 0) | shift(mask, -1, 0) | shift(mask, 0, 1) | shift(mask, 0, -1)
    if corners:
        out |= shift(mask, 1, 1) | shift(mask, -1, 1) | shift(mask, 1, -1) | shift(mask, -1, -1)
    return out


def over(base: np.ndarray, top: np.ndarray, x: int = 0, y: int = 0) -> None:
    h, w = top.shape[:2]
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, base.shape[1]), min(y + h, base.shape[0])
    part = top[y0 - y:y1 - y, x0 - x:x1 - x]
    solid = part[..., 3] > 0
    base[y0:y1, x0:x1][solid] = part[solid]


def outline(img: np.ndarray, line_of: dict[tuple[int, int, int], str], fallback: str = "#2f1b2e") -> np.ndarray:
    """A copy with a one-pixel line around the picture, in the dark shade of whatever it touches."""
    out = img.copy()
    solid = img[..., 3] > 0
    for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1)):  # an earlier side is painted over by a later one
        edge = shift(solid, dx, dy) & ~solid
        for y, x in zip(*np.nonzero(edge)):
            near = tuple(int(v) for v in img[y - dy, x - dx, :3])
            put(out, int(x), int(y), line_of.get(near, fallback))
    return out


INNER = 128  # alpha of a line that shows only where the layer covers another one


def inner_line(img: np.ndarray, line_of: dict[tuple[int, int, int], str]) -> np.ndarray:
    """A layer whose outline separates it from what lies beneath, but adds nothing outside the figure."""
    out = outline(img, line_of)
    out[(img[..., 3] == 0) & (out[..., 3] > 0), 3] = INNER
    return out


def stack(layers: list[np.ndarray], line_of: dict[tuple[int, int, int], str]) -> np.ndarray:
    """Layers from back to front, then one outline around the whole figure."""
    out = np.zeros_like(layers[0])
    for layer in layers:
        show = (layer[..., 3] == 255) | ((layer[..., 3] == INNER) & (out[..., 3] > 0))
        out[show] = layer[show]
        out[show, 3] = 255
    return outline(out, line_of)


def move(img: np.ndarray, dx: int, dy: int) -> np.ndarray:
    out = np.zeros_like(img)
    over(out, img, dx, dy)
    return out


def flip(img: np.ndarray) -> np.ndarray:
    return img[:, ::-1].copy()


def sheet(rows: list[list[np.ndarray]], columns: int) -> np.ndarray:
    """Frames in a grid without gaps. Short rows end in empty frames."""
    h, w = rows[0][0].shape[:2]
    out = new(w * columns, h * len(rows))
    for r, row in enumerate(rows):
        for c, frame in enumerate(row):
            over(out, frame, c * w, r * h)
    return out


def save(img: np.ndarray, path: str | Path, scale: int = 1) -> None:
    """Writes an indexed PNG. Entry 0 is transparent when the picture has clear pixels."""
    path = Path(path)
    if not path.is_absolute():
        path = ASSETS / path
    path.parent.mkdir(parents=True, exist_ok=True)
    if scale > 1:
        img = img.repeat(scale, axis=0).repeat(scale, axis=1)
    if set(np.unique(img[..., 3])) - {0, 255}:
        raise ValueError(f"{path}: half-transparent pixels")
    flat = img.reshape(-1, 4).copy()
    flat[flat[:, 3] == 0] = 0
    colors, index = np.unique(flat, axis=0, return_inverse=True)
    if len(colors) > 256:
        raise ValueError(f"{path}: {len(colors)} colors")
    out = Image.fromarray(index.reshape(img.shape[:2]).astype(np.uint8), "P")
    out.putpalette(colors[:, :3].astype(np.uint8).tobytes(), "RGB")
    clear = {"transparency": 0} if colors[0, 3] == 0 else {}
    out.save(path, optimize=False, compress_level=9, **clear)


def load(path: str | Path) -> np.ndarray:
    path = Path(path)
    return np.asarray(Image.open(path if path.is_absolute() else ASSETS / path).convert("RGBA")).copy()
