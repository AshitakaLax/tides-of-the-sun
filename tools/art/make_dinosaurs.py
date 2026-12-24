"""The four baby dinosaurs that walk about: Biscuit, Crumb and Toast, and Professor.

They are real animals with feathers, hips and claws, seen as small as they are: a raptor comes up to
Kate's belt. Biscuit is on her portrait, teal with a swept crest. Crumb is round and has his mouth
open in case. Toast sleeps, mostly while walking. Professor stops to think.

`saurians.py` has the parts of the raptors, which `make_props_mistwood.py` uses for their mischief.
"""

from __future__ import annotations

import pixel
import saurians


def main() -> None:
    for name in saurians.RAPTORS:
        pixel.save(pixel.sheet(saurians.raptor_rows(name), 5), f"people/raptor_{name}.png")
    pixel.save(pixel.sheet(saurians.professor_rows(), 5), "people/dino_professor.png")


if __name__ == "__main__":
    main()
