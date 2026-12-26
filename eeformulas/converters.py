"""Switching converters, rectifiers and filtered PWM. Continuous conduction assumed."""

from .registry import formula


@formula("Buck converter output", r"V_o = D V_i - (1-D) V_d", "V", v_in="V", duty="",
         v_diode="V")
def buck_output(v_in, duty, v_diode=0.0):
    return duty * v_in - (1 - duty) * v_diode


@formula("Buck inductor ripple", r"\Delta I = \frac{V_i D (1-D)}{L f}", "A", v_in="V", duty="",
         l="H", f="Hz")
def buck_ripple(v_in, duty, l, f):
    """Peak to peak. Worst at 50 percent duty."""
    return v_in * duty * (1 - duty) / (l * f)


@formula("Boost converter output",
         r"V_o = \frac{V_i}{1-D}\cdot\frac{1}{1 + r_L/((1-D)^2 R)}", "V", v_in="V", duty="",
         r_load="ohm", r_winding="ohm")
def boost_output(v_in, duty, r_load, r_winding=0.0):
    """With any winding resistance the output falls again at high duty."""
    off = 1 - duty
    return v_in / off / (1 + r_winding / (off**2 * r_load))


@formula("Rectifier ripple", r"\Delta V \approx \frac{I}{2 f C}", "V", i_load="A",
         f_mains="Hz", c="F")
def rectifier_ripple(i_load, f_mains, c):
    """Full-wave rectifier into a capacitor. An upper bound, not an equality."""
    return i_load / (2 * f_mains * c)


@formula("Ripple of filtered PWM", r"\Delta V \approx \frac{V D (1-D)}{f R C}", "V", v="V",
         duty="", r="ohm", c="F", f="Hz")
def pwm_dac_ripple(v, duty, r, c, f):
    """PWM into an RC filter, used as a cheap DAC. Needs f much larger than 1/RC."""
    return v * duty * (1 - duty) / (f * r * c)
