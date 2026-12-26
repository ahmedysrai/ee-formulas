"""Mains power: three phase, transformers and power factor. Values are RMS."""

import math

from .registry import formula


@formula("Three-phase power", r"P = \sqrt{3}\,V_{LL} I_L \cos\varphi", "W", v_line="V",
         i_line="A", pf="")
def three_phase_power(v_line, i_line, pf):
    """Balanced load. v_line is measured line to line."""
    return math.sqrt(3) * v_line * i_line * pf


@formula("Power of a delta load", r"P_\Delta = \frac{3V_{LL}^2}{R} = 3P_Y", "W", v_line="V",
         r="ohm")
def delta_power(v_line, r):
    """Three resistors in delta take three times what the same three take in star."""
    return 3 * v_line**2 / r


@formula("Neutral current", r"I_N = \sqrt{I_a^2 + I_b^2 + I_c^2 - I_a I_b - I_b I_c - I_c I_a}",
         "A", i_a="A", i_b="A", i_c="A")
def neutral_current(i_a, i_b, i_c):
    """Three-phase four-wire with loads of the same power factor and no harmonics."""
    total = i_a**2 + i_b**2 + i_c**2 - i_a * i_b - i_b * i_c - i_c * i_a
    return math.sqrt(max(total, 0.0))


@formula("Impedance through a transformer", r"Z_{in} = \left(\frac{N_1}{N_2}\right)^2 Z_L",
         "ohm", z_load="ohm", n_primary="", n_secondary="")
def reflected_impedance(z_load, n_primary, n_secondary):
    return z_load * (n_primary / n_secondary) ** 2


@formula("Power factor correction", r"C = \frac{P(\tan\varphi_1 - \tan\varphi_2)}{2\pi f V^2}",
         "F", p="W", v="V", f="Hz", pf_now="", pf_target="")
def pf_capacitor(p, v, f, pf_now, pf_target):
    """Capacitor across a single-phase lagging load."""
    tan_now = math.tan(math.acos(pf_now))
    tan_target = math.tan(math.acos(pf_target))
    return p * (tan_now - tan_target) / (2 * math.pi * f * v**2)
