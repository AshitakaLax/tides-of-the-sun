"""Renders the note data of songs.py to assets/music/*.ogg and writes assets/music/loops.json."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import dsp
import songs
import synth


def make(index: int) -> tuple[str, float, float | None]:
    song = songs.SONGS[index]()
    sound, loop_start = synth.render(song)
    dsp.save(f"music/{song.name}", sound)
    return song.name, len(sound) / dsp.RATE, loop_start / dsp.RATE if song.loops else None


if __name__ == "__main__":
    loops = {}
    with ProcessPoolExecutor() as pool:
        for name, seconds, loop_start in pool.map(make, range(len(songs.SONGS))):
            if loop_start is not None:
                loops[name] = round(loop_start, 6)
            print(f"{name}: {seconds:.1f} s")
    dsp.save_loops("music/loops.json", loops)
