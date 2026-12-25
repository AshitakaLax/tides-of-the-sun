"""Sines, angles, powers and distances that are the same on every processor.

Numpy and Python work these out with whatever the processor offers, and the last digit may differ. A pixel that
lies exactly on an edge then changes sides, and CI finds a picture that is not the one in the repository.
Nine decimals are far more than a pixel needs and leave that digit out.
"""

from __future__ import annotations

import numpy as np

DECIMALS = 9


def _steady(function):
    def rounded(*values):
        return np.round(function(*values), DECIMALS)
    return rounded


sin, cos, arcsin, arctan2, exp, power, hypot = (
    _steady(f) for f in (np.sin, np.cos, np.arcsin, np.arctan2, np.exp, np.power, np.hypot))
