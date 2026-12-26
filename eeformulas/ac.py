"""Sine waves, impedance and resonance."""

import math

from .registry import formula


@formula("Capacitive reactance", r"X_C = \frac{1}{2\pi f C}", "ohm", f="Hz", c="F")
def reactance(f, c):
    return 1 / (2 * math.pi * f * c)


@formula("Series RLC impedance",
         r"|Z| = \sqrt{R^2 + \left(\omega L - \frac{1}{\omega C}\right)^2}", "ohm",
         f="Hz", r="ohm", l="H", c="F")
def series_impedance(f, r, l, c):
    w = 2 * math.pi * f
    return math.hypot(r, w * l - 1 / (w * c))


@formula("RMS of a PWM signal", r"V_{rms} = V_p \sqrt{D}", "V", v_peak="V", duty="")
def pwm_rms(v_peak, duty):
    """For a pulse from 0 to v_peak. The average is v_peak * duty, which is smaller."""
    return v_peak * math.sqrt(duty)


@formula("LC resonance", r"f_0 = \frac{1}{2\pi\sqrt{LC}}", "Hz", l="H", c="F")
def resonant_frequency(l, c):
    return 1 / (2 * math.pi * math.sqrt(l * c))


@formula("Series RLC bandwidth", r"\Delta f = \frac{R}{2\pi L}", "Hz", r="ohm", l="H")
def rlc_bandwidth(r, l):
    """Width between the two -3 dB points. The capacitor only moves the centre."""
    return r / (2 * math.pi * l)
