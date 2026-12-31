"""Ellie in battle from b14 on: as always, with the wooden charm that Caelen carved on a cord at her neck."""

from __future__ import annotations

import make_battle_ellie as ellie
import pixel

# The same charm as his: pale wood from the pier, with a dark line cut into it.
CHARM = """
.xx.
xZpw
xpww
.wv.
"""


def main() -> None:
    ellie.INK["Z"] = "#ecc792"
    ellie.NECK.append(CHARM)
    pixel.save(pixel.sheet(ellie.poses(), 4), "characters/ellie/battle_ellie_charm.png")


if __name__ == "__main__":
    main()
