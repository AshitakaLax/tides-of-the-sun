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
