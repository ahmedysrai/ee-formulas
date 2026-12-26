"""Each formula has a check: the same quantity obtained some other way.

A check sweeps one input. predict(x) is what the formula says, measure(x) is
what comes out of a circuit simulation or a numerical experiment that does not
use the formula. The tests compare the two and the pictures plot them.
"""

import math
from collections.abc import Callable
from dataclasses import dataclass
from importlib import import_module

CHAPTERS = {
    "dc": "DC circuits",
    "timing": "Charging and ringing",
    "ac": "AC and resonance",
    "filters": "Filters",
    "opamps": "Op-amps",
    "mains": "Mains and three phase",
    "converters": "Power converters",
    "signals": "Sampling, noise and lines",
}
CHECKS: dict = {}


@dataclass
class Check:
    xs: list
    predict: Callable[[float], float]
    measure: Callable[[float], float]
    xlabel: str
    ylabel: str
    setup: str = ""
    tol: float = 0.005  # relative error allowed
    floor: float = 0.0  # absolute error allowed, for values near zero
    bound: tuple | None = None  # (low, high) of measured / predicted, for approximations
    naive: tuple | None = None  # (label, function) of a shortcut that goes wrong
    spot: tuple | None = None  # (name, formula value, function measuring it, unit)
    xlog: bool = False
    ylog: bool = False

    def agrees(self, x, measured):
        predicted = self.predict(x)
        if self.bound:
            low, high = self.bound
            return low <= measured / predicted <= high
        return math.isclose(measured, predicted, rel_tol=self.tol, abs_tol=self.floor)


def check(function):
    """Attach the decorated builder to a formula."""

    def register(builder):
        CHECKS[function.info.slug] = builder
        return builder

    return register


def load():
    """Import every chapter and return the check builders."""
    for chapter in CHAPTERS:
        import_module(f"{__name__}.{chapter}")
    return CHECKS
