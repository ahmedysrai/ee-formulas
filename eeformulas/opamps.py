"""Op-amp circuits."""

from .registry import formula


@formula("Inverting amplifier", r"G = -\frac{R_f}{R_{in}}", "x", r_f="ohm", r_in="ohm")
def inverting_gain(r_f, r_in):
    return -r_f / r_in


@formula("Non-inverting amplifier", r"G = 1 + \frac{R_f}{R_g}", "x", r_f="ohm", r_g="ohm")
def noninverting_gain(r_f, r_g):
    return 1 + r_f / r_g


@formula("Summing amplifier", r"V_o = -R_f\left(\frac{V_1}{R_1} + \frac{V_2}{R_2}\right)", "V",
         v1="V", v2="V", r_f="ohm", r1="ohm", r2="ohm")
def summing_output(v1, v2, r_f, r1, r2):
    return -r_f * (v1 / r1 + v2 / r2)


@formula("Difference amplifier", r"V_o = \frac{R_2}{R_1}(V_+ - V_-)", "V", v_plus="V",
         v_minus="V", r1="ohm", r2="ohm")
def difference_output(v_plus, v_minus, r1, r2):
    """Both input resistors are r1, both others r2."""
    return r2 / r1 * (v_plus - v_minus)


@formula("Bandwidth of an inverting amplifier", r"f_{-3dB} = \frac{GBW}{1 + R_f/R_{in}}", "Hz",
         gbw="Hz", r_f="ohm", r_in="ohm")
def opamp_bandwidth(gbw, r_f, r_in):
    """Set by the noise gain 1 + Rf/Rin, not by the signal gain Rf/Rin."""
    return gbw / (1 + r_f / r_in)
