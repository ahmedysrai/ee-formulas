"""Resistive circuits."""

import math

from .registry import formula


@formula("Resistors in parallel", r"R = \frac{R_1 R_2}{R_1 + R_2}", "ohm", r1="ohm", r2="ohm")
def parallel(r1, r2):
    return r1 * r2 / (r1 + r2)


@formula("Voltage divider with a load", r"V_o = V_i\,\frac{R_b \parallel R_L}{R_t + R_b \parallel R_L}",
         "V", v_in="V", r_top="ohm", r_bottom="ohm", r_load="ohm")
def voltage_divider(v_in, r_top, r_bottom, r_load=math.inf):
    """Leave r_load out and you get the unloaded divider."""
    bottom = r_bottom if math.isinf(r_load) else parallel(r_bottom, r_load)
    return v_in * bottom / (r_top + bottom)


@formula("Current divider", r"I_1 = I\,\frac{R_2}{R_1 + R_2}", "A", i_total="A", r1="ohm",
         r2="ohm")
def current_divider(i_total, r1, r2):
    """Current through r1. The other resistor goes on top, which is easy to get backwards."""
    return i_total * r2 / (r1 + r2)


@formula("Power into a load", r"P_L = \frac{V^2 R_L}{(R_s + R_L)^2}", "W", v="V",
         r_source="ohm", r_load="ohm")
def load_power(v, r_source, r_load):
    """Largest when r_load equals r_source, where half the power is lost in the source."""
    return v**2 * r_load / (r_source + r_load) ** 2


@formula("Delta to star", r"R_a = \frac{R_{ab} R_{ca}}{R_{ab} + R_{bc} + R_{ca}}", "ohm",
         r_ab="ohm", r_bc="ohm", r_ca="ohm")
def delta_to_star(r_ab, r_bc, r_ca):
    """The star resistor at terminal a that replaces a delta."""
    return r_ab * r_ca / (r_ab + r_bc + r_ca)
