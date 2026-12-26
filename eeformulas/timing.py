"""Things that take time: charging, ringing and oscillating."""

import math

from .registry import formula


@formula("Capacitor charging", r"v(t) = V\,(1 - e^{-t/RC})", "V", v="V", r="ohm", c="F", t="s")
def rc_charge(v, r, c, t):
    return v * -math.expm1(-t / (r * c))


@formula("Inductor current rise", r"i(t) = \frac{V}{R}(1 - e^{-tR/L})", "A", v="V", r="ohm",
         l="H", t="s")
def rl_current(v, r, l, t):
    return v / r * -math.expm1(-t * r / l)


@formula("Heat lost charging a capacitor", r"E_R = \frac{1}{2} C V^2", "J", c="F", v="V")
def charging_loss(c, v):
    """Energy burnt in the series resistor. Its value does not appear."""
    return 0.5 * c * v**2


@formula("555 astable frequency", r"f = \frac{1}{\ln 2\,(R_a + 2R_b)\,C}", "Hz", r_a="ohm",
         r_b="ohm", c="F")
def astable_555(r_a, r_b, c):
    """Ideal 555: thresholds at one and two thirds of the supply."""
    return 1 / (math.log(2) * (r_a + 2 * r_b) * c)


@formula("Step response overshoot", r"M_p = e^{-\pi\zeta/\sqrt{1-\zeta^2}},\;"
         r"\zeta = \frac{R}{2}\sqrt{\frac{C}{L}}", "%", r="ohm", l="H", c="F")
def rlc_overshoot(r, l, c):
    """Overshoot of the capacitor voltage in a series RLC circuit, in percent."""
    zeta = r / 2 * math.sqrt(c / l)
    if zeta >= 1:
        return 0.0
    return 100 * math.exp(-math.pi * zeta / math.sqrt(1 - zeta**2))
