"""Draws the window frame and button states used by every menu."""

from __future__ import annotations

import pixel

LINE, BRASS_D, BRASS, BRASS_L = "#0b1328", "#7a4f24", "#c9962f", "#f7dc8c"
DEEP, FILL, FILL_L = "#14234a", "#1b2f5e", "#27417a"


def window() -> None:
    """24x24, eight-pixel corners: a brass rim with a small bead at each corner."""
    img = pixel.new(24, 24)
    pixel.rect(img, 1, 0, 22, 24, LINE)
    pixel.rect(img, 0, 1, 24, 22, LINE)
    pixel.rect(img, 1, 1, 22, 22, BRASS)
    pixel.rect(img, 1, 1, 22, 1, BRASS_L)
    pixel.rect(img, 1, 1, 1, 22, BRASS_L)
    pixel.rect(img, 1, 22, 22, 1, BRASS_D)
    pixel.rect(img, 22, 1, 1, 22, BRASS_D)
    pixel.rect(img, 3, 3, 18, 18, LINE)
    pixel.rect(img, 4, 4, 16, 16, FILL)
    pixel.rect(img, 4, 4, 16, 1, FILL_L)
    pixel.rect(img, 4, 19, 16, 1, DEEP)
    bead = "\n".join([".LLL.", "LhbbL", "LbbdL", "LbddL", ".LLL."])
    colors = {"L": LINE, "h": BRASS_L, "b": BRASS, "d": BRASS_D}
    for x in (0, 19):
        for y in (0, 19):
            pixel.rect(img, x, y, 5, 5, LINE)
            pixel.grid(img, x, y, bead, colors)
    for x, y in ((0, 0), (23, 0), (0, 23), (23, 23)):
        img[y, x] = 0
    pixel.save(img, "ui/window.png")


def buttons() -> None:
    """16x16 each: resting, chosen, pressed. Turned-off buttons use the resting one."""
    for name, rim, light, fill, low in (
            ("button", "#33528c", "#4c73b0", "#1d3463", "#14234a"),
            ("button_focus", BRASS, BRASS_L, "#2c5590", "#1f3f74"),
            ("button_pressed", BRASS_D, BRASS, "#14234a", "#0f1b3a")):
        img = pixel.new(16, 16)
        pixel.rect(img, 1, 0, 14, 16, LINE)
        pixel.rect(img, 0, 1, 16, 14, LINE)
        pixel.rect(img, 1, 1, 14, 14, rim)
        pixel.rect(img, 1, 1, 14, 1, light)
        pixel.rect(img, 1, 1, 1, 14, light)
        pixel.rect(img, 2, 2, 12, 12, fill)
        pixel.rect(img, 2, 12, 12, 2, low)
        pixel.save(img, f"ui/{name}.png")


def divider() -> None:
    """A brass rule with a small sun in the middle, for title cards."""
    img = pixel.new(121, 9)
    for x in range(121):
        far = abs(x - 60)
        if 7 < far < 60:
            pixel.put(img, x, 4, BRASS if far < 40 else BRASS_D)
        if 7 < far < 30:
            pixel.put(img, x, 5, BRASS_D)
    pixel.grid(img, 56, 0, """
....h....
.b..h..b.
..bhhhb..
..hgggb..
hhhgggbbb
..hgggd..
..bbbdd..
.d..b..d.
....d....
""", {"h": BRASS_L, "b": BRASS, "d": BRASS_D, "g": "#f08c2a"})
    pixel.save(img, "ui/divider.png")


if __name__ == "__main__":
    window()
    buttons()
    divider()
    print("ui written")
