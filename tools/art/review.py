"""Contact sheets for looking at art. Writes only where it is told to, never into the repo.

    python tools/art/review.py OUT.png SCALE FRAME_W FRAME_H FILE [FILE ...]

Each file is shown enlarged on a mid-tone board, and once more at real size beside it.
"""

from __future__ import annotations

import sys

import numpy as np

import pixel

BACK, BACK2 = "#6f8f86", "#7c9b8f"


def enlarge(img: np.ndarray, scale: int) -> np.ndarray:
    return img.repeat(scale, axis=0).repeat(scale, axis=1)


def contact(files: list[str], out: str, scale: int, fw: int, fh: int) -> None:
    parts = []
    for name in files:
        art = pixel.load(name)
        h, w = art.shape[:2]
        base = pixel.new(w, h)
        for y in range(0, h, fh):
            for x in range(0, w, fw):
                pixel.rect(base, x, y, fw, fh, BACK if (x // fw + y // fh) % 2 else BACK2)
        pixel.over(base, art)
        both = pixel.new(w * scale + w + 12, h * scale)
        pixel.rect(both, 0, 0, both.shape[1], both.shape[0], BACK)
        pixel.over(both, enlarge(base, scale))
        pixel.over(both, art, w * scale + 6, 6)
        parts.append(both)
    wide = sum(p.shape[1] + 8 for p in parts)
    tall = max(p.shape[0] for p in parts)
    page = pixel.new(wide, tall)
    pixel.rect(page, 0, 0, wide, tall, "#2b2a40")
    x = 0
    for p in parts:
        pixel.over(page, p, x, 0)
        x += p.shape[1] + 8
    pixel.save(page, out)


if __name__ == "__main__":
    contact(sys.argv[5:], sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
