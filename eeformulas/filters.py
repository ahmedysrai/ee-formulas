"""Filters. Each function returns the frequency that names the filter."""

import math

from .registry import formula


@formula("RC low-pass cutoff", r"f_c = \frac{1}{2\pi RC}", "Hz", r="ohm", c="F")
def rc_lowpass(r, c):
    return 1 / (2 * math.pi * r * c)


@formula("RC high-pass cutoff", r"f_c = \frac{1}{2\pi RC}", "Hz", r="ohm", c="F")
def rc_highpass(r, c):
    return 1 / (2 * math.pi * r * c)


@formula("Two RC stages in a row", r"f_{-3dB} = \frac{0.374}{2\pi RC}", "Hz", r="ohm", c="F")
def two_rc_cutoff(r, c):
    """Two identical low-pass stages with no buffer between them.

    The second stage loads the first. Multiplying two ideal stages gives
    0.644 / (2 pi R C), which is wrong for this circuit.
    """
    return math.sqrt((math.sqrt(53) - 7) / 2) / (2 * math.pi * r * c)


@formula("Sallen-Key low-pass", r"f_0 = \frac{1}{2\pi\sqrt{R_1 R_2 C_1 C_2}}", "Hz",
         r1="ohm", r2="ohm", c1="F", c2="F")
def sallen_key(r1, r2, c1, c2):
    """Unity gain. c1 is the feedback capacitor, c2 goes to ground."""
    return 1 / (2 * math.pi * math.sqrt(r1 * r2 * c1 * c2))


def sallen_key_q(r1, r2, c1, c2):
    return math.sqrt(r1 * r2 * c1 * c2) / (c2 * (r1 + r2))


@formula("Twin-T notch", r"f_n = \frac{1}{2\pi RC}", "Hz", r="ohm", c="F")
def twin_t(r, c):
    """Series arms r and c, shunt arms r/2 and 2c."""
    return 1 / (2 * math.pi * r * c)
