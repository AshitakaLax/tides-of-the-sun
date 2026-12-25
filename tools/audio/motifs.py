"""Melodies that more than one track uses, now or in a later milestone.

Written in C major, 4/4, in the notation of score.py. Import them. Do not copy them.
"""

from __future__ import annotations

# Ellie's four notes: mi, re, sol, la. They open the tune of Verbena Cay and `mus_theme_ellie`,
# and they return in b26 (`mus_every_voice`, milestone 8). They go up and do not settle, like
# somebody leaving by an open door.
HOME = "E5:1.5 D5:.5 G5:2 | A5:1.5"

# The same four notes backwards, la, sol, re, mi, and then the home note. The way back.
HOME_RETURN = "A5:1.5 G5:.5 D5:1.5 E5:.5 | C5:3"

# Caelen's four notes are Ellie's upside down: sol, la, mi, re. Played together, the two never
# clash. One line of `mus_theme_caelen` returns in b20 and must start with these.
SHIELD = "G4:1.5 A4:.5 E4:2 | D4"

# The first eight bars of Verbena Cay. In b26 the five island tunes sound one after another and
# then together, so the opening tune of every later island must also fit over these chords.
VERBENA_CHORDS = "C | F | C | G | Am | F | C G7 | C"
VERBENA_TUNE = f"""{HOME} C6:.5 A5:1 G5:1 | E5:1.5 G5:1.5 E5:1 | D5:2.5 B4:.5 D5:.5 G5:.5 |
    C6:1.5 B5:.5 E5:2 | A5:1.5 G5:.5 F5:1 A5:1 | G5:1 E5:1 F5:.5 E5:.5 D5:1 | C5:3 -:1"""

# One tune for both dogs: quick for Champ, slow for Sophie. Phrases end in a double bark.
DOG_CHORDS_A = "C6 | C | F6 | C | Am | F | G7 | C"
DOG_TUNE_A = """C4:.5 G4:.5 E4:.5 A4:1 G4:.5 E4:1 | G4:.5 E4:.5 C4:1 -:.5 C4:.5! C4:1! |
    F4:.5 C5:.5 A4:.5 D5:1 C5:.5 A4:1 | G4:.5 A4:.5 E4:1 -:.5 C4:.5! C4:1! |
    A4:.5 E5:.5 C5:.5 A4:1 G4:.5 E4:1 | F4:.5 A4:.5 C5:1 -:.5 A4:.5! C5:1! |
    B4:.5 D5:.5 G4:.5 F4:1 D4:.5 B3:1 | E4:.5 D4:.5 C4:1 -:.5 C4:.5! C4:1!"""
DOG_CHORDS_B = "F | C | G | C | F | C/E | Dm7 | G"
DOG_TUNE_B = """A4:1.5 C5:1.5 A4:1 | G4:1.5 E4:1.5 C4:1 | D4:.5 G4:.5 B4:.5 D5:1 B4:.5 G4:1 |
    C5:1 G4:1 E4:1 -:1 | A4:1.5 C5:1.5 D5:1 | C5:1.5 G4:1.5 E4:1 |
    F4:.5 A4:.5 D5:.5 C5:1 A4:.5 F4:1 | G4:1 B4:1 D5:1 -:1"""

# The tune of Brass Quay. In every other bar its notes fall on the five strokes of the clave, and
# the first bar ends with a jump of a sixth, C to A. It fits over VERBENA_CHORDS and beside
# VERBENA_TUNE, as b26 needs. `mus_gullrest` plays it slowly.
PORT_BRASS_TUNE = """E5:.75 G5:.75 E5:1 C5:.5 A5:1 | C6:1 A5:.5 F5:1 G5:.5 A5:1 |
    E5:.75 G5:.75 E5:1 C5:.5 C6:1 | B5:1 A5:.5 G5:1 B5:.5 D6:1 | E6:.75 C6:.75 A5:1 C6:.5 B5:1 |
    C6:1 D6:.5 C6:1 A5:.5 F5:1 | E5:.5 G5:.5 C6:1 B5:.5 A5:.5 G5:.5 F5:.5 | E5:.75 D5:.75 C5:1.5 -:1"""

# Its second part, for the tres in the city and the accordion in Gullrest.
PORT_BRASS_CHORDS_B = "Am | E7 | Am | G | F | C/E | Dm7 | G7"
PORT_BRASS_TUNE_B = """A4:.75 C5:.75 E5:1 D5:.5 C5:1 | B4:.75 D5:.75 E5:1 D5:.5 B4:1 |
    C5:.75 E5:.75 A5:1 G5:.5 E5:1 | D5:1 E5:.5 D5:1 -:1.5 | F5:.75 A5:.75 C6:1 A5:.5 F5:1 |
    E5:.75 G5:.75 C6:1 G5:.5 E5:1 | D5:1 F5:.5 A5:1 G5:.5 F5:1 | D5:.5 F5:.5 B4:1 -:2"""

# Tessa jumps: every other bar starts with that sixth, C to A, D to B, F to D. She always lands on
# the home note, and then stamps the receipt with two short notes.
TESSA_CHORDS = "C | F | G7 | C | C | F | Dm7 G7 | C"
TESSA_TUNE = """C5:.5 A5:1! G5:.5 E5:.5 G5:.5 C6:1 | A5:.5 C6:1! A5:.5 F5:1 -:1 |
    D5:.5 B5:1! A5:.5 G5:.5 F5:.5 D5:1 | E5:.5 G5:.5 E5:.5 C5:.5 G4:1 -:1 |
    C5:.5 A5:1! G5:.5 E5:.5 G5:.5 C6:1 | F5:.5 D6:1! C6:.5 A5:.5 C6:.5 F5:1 |
    F5:.5 A5:.5 D5:1 B4:.5 D5:.5 G5:1 | E5:.5 D5:.5 C5:1 G5:.5! C6:.5! -:1"""

# Corin's jig, in six-eight, counted in eighths. The hook opens the tune and closes it. The first
# time it is followed by the same jump of a sixth. At the very end he only steps to D and stays
# there, while everybody else is already home. After b16 (`mus_theme_corin_minor`, milestone 6)
# the tune returns in minor WITHOUT that last note: play CORIN_TUNE_B without CORIN_LEAN.
CORIN_HOOK = "E5:2 G5:1 E5:1 D5:1 C5:1"
CORIN_LEAN = "D5:6"
CORIN_CHORDS_A = "C | F | C | G | C | F | C G7 | C"
CORIN_TUNE_A = f"""{CORIN_HOOK} | A5:2 F5:1 C6:2 A5:1 | G5:2 E5:1 C5:1 E5:1 G5:1 | D5:2 B4:1 G4:1 B4:1 D5:1 |
    {CORIN_HOOK} | A5:2 F5:1 C6:1 B5:1 A5:1 | G5:1 E5:1 C5:1 D5:1 F5:1 B4:1 | C5:3 -:3"""
CORIN_CHORDS_B = "Am | Em | F | C | Dm7 | G | C | Cadd9"
CORIN_TUNE_B = f"""C6:2 A5:1 E5:1 A5:1 C6:1 | B5:2 G5:1 E5:3 | A5:2 F5:1 C5:1 F5:1 A5:1 | G5:2 E5:1 C5:3 |
    F5:1 E5:1 D5:1 A5:2 F5:1 | G5:1 F5:1 D5:1 B5:2 G5:1 | {CORIN_HOOK} | {CORIN_LEAN}"""

# The tune of Mistwood goes up like the stone stairs there. Every bar takes three steps, waits, and
# jumps a fourth, and each stair begins higher than the last. It ends on the high C and does not come
# down again. It fits over VERBENA_CHORDS and beside the tunes of the other islands, as b26 needs.
# `mus_fernhollow` hums it.
MISTWOOD_TUNE = """G4:.5 C5:.5 E5:1.5 D5:.5 G5:1 | A4:.5 C5:.5 F5:1.5 E5:.5 A5:1 | G5:2.5 E5:.5 C5:1 | D5:3 -:1 |
    C5:.5 E5:.5 A5:1.5 G5:.5 E6:1 | C6:1.5 A5:.5 F5:1 A5:1 | G5:1 C6:1 D6:1.5 B5:.5 | C6:3 -:1"""

# Kate jumps over the note she wants and lands one step too high, on D, before she comes back to C.
# "Hi! I'm Kate!" are the first three notes, and the kazoo plays them. The tune after them has a rest
# only where somebody else has to breathe, and there the kazoo goes on talking.
KATE_HOOK = "E5:.5! G5:.5! D6:1! C6:1"
KATE_CHORDS = "C | C | Dm7 | G7 | F | C/E | Dm7 G7 | C"
KATE_TUNE = f"""{KATE_HOOK} G5:1 | G5:.5 E5:.5 A5:.5 G5:.5 C5:1 -:1 | F5:.5! A5:.5! E6:1! D6:1 A5:1 |
    B5:.5 A5:.5 G5:.5 F5:.5 D5:1 -:1 | A5:.5 B5:.5 C6:.5 A5:.5 F5:1 A5:1 | G5:.5 A5:.5 G5:.5 E5:.5 C5:1 E5:1 |
    D5:.5 F5:.5 A5:.5 C6:.5 B5:1 D6:1 | C6:1! G5:.5! G5:.5! C5:1! -:1"""
