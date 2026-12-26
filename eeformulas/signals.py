"""Sampling, noise, skin depth and lines."""

import math

from .registry import formula

BOLTZMANN = 1.380649e-23
MU_0 = 4e-7 * math.pi
COPPER = 1.68e-8  # ohm metre at 20 C


@formula("Alias frequency", r"f_a = |f - f_s\cdot\mathrm{round}(f/f_s)|", "Hz", f="Hz",
         f_sample="Hz")
def alias_frequency(f, f_sample):
    """Where a tone at f shows up after sampling at f_sample."""
    return abs(f - f_sample * round(f / f_sample))


@formula("Ideal ADC signal to noise", r"SNR = 6.02 N + 1.76\;\mathrm{dB}", "dB", bits="")
def adc_snr(bits):
    """Full-scale sine, quantisation noise only."""
    return 6.02 * bits + 1.76


@formula("Sampled noise on a capacitor", r"v_n = \sqrt{kT/C}", "V", c="F", temperature="")
def ktc_noise(c, temperature=300.0):
    """RMS thermal noise of an RC filter. The resistance cancels out."""
    return math.sqrt(BOLTZMANN * temperature / c)


@formula("Skin depth", r"\delta = \sqrt{\frac{\rho}{\pi f \mu_0 \mu_r}}", "m", f="Hz",
         resistivity="ohm", mu_r="")
def skin_depth(f, resistivity=COPPER, mu_r=1.0):
    """Depth at which the current density has fallen to 1/e. Copper by default."""
    return math.sqrt(resistivity / (math.pi * f * MU_0 * mu_r))


@formula("Standing wave ratio", r"VSWR = \max\left(\frac{Z_L}{Z_0}, \frac{Z_0}{Z_L}\right)",
         "x", z_load="ohm", z0="ohm")
def vswr(z_load, z0=50.0):
    """For a resistive load on a lossless line."""
    return max(z_load / z0, z0 / z_load)
