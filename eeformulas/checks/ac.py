import math

from .. import ac
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import crossing, geomspace, linspace, peak_frequency, pwm


def _impedance(parts, f):
    """Impedance between node in and ground of whatever parts() adds."""
    c = Circuit()
    source = c.voltage("in", GROUND, 1.0)
    parts(c)
    return 1 / abs(c.ac(f).current(source))


def _series_rlc(r, l, farads):
    """Voltage across R in a series RLC, as a function of frequency."""
    c = Circuit()
    c.voltage("in", GROUND, 1.0)
    c.capacitor("in", "a", farads)
    c.inductor("a", "out", l)
    c.resistor("out", GROUND, r)
    return lambda f: abs(c.ac(f).v("out"))


@check(ac.reactance)
def reactance():
    return Check(geomspace(50, 100_000, 10), lambda f: ac.reactance(f, 1e-6),
                 lambda f: _impedance(lambda c: c.capacitor("in", GROUND, 1e-6), f),
                 "frequency (Hz)", "reactance (ohm)", "C = 1 uF", xlog=True, ylog=True)


@check(ac.series_impedance)
def series_impedance():
    def parts(c):
        c.resistor("in", "a", 50)
        c.inductor("a", "b", 10e-3)
        c.capacitor("b", GROUND, 1e-6)

    return Check(geomspace(200, 12_000, 15),
                 lambda f: ac.series_impedance(f, 50, 10e-3, 1e-6),
                 lambda f: _impedance(parts, f), "frequency (Hz)", "|Z| (ohm)",
                 "50 ohm, 10 mH, 1 uF", xlog=True, ylog=True)


@check(ac.pwm_rms)
def pwm_rms():
    def measure(duty):
        # the RMS voltage is the DC voltage that heats a resistor just as much
        c = Circuit()
        c.voltage("s", GROUND, 10.0)
        c.switch("s", "out", pwm(1000, duty), on_ohms=1e-6)
        part = c.resistor("out", GROUND, 100)
        current = c.transient(3e-3, 1e-6).i(part)
        return math.sqrt(sum(100 * i**2 for i in current) / len(current) * 100)

    return Check(linspace(0.1, 0.9, 9), lambda d: ac.pwm_rms(10, d), measure, "duty cycle",
                 "heating voltage (V)", "0 to 10 V pulses",
                 naive=("using the average", lambda d: 10 * d))


@check(ac.resonant_frequency)
def resonant_frequency():
    return Check(geomspace(10e-9, 10e-6, 7), lambda c: ac.resonant_frequency(1e-3, c),
                 lambda c: peak_frequency(_series_rlc(10, 1e-3, c)), "capacitance (F)",
                 "peak (Hz)", "L = 1 mH", xlog=True, ylog=True)


@check(ac.rlc_bandwidth)
def rlc_bandwidth():
    def measure(r):
        response = _series_rlc(r, 10e-3, 1e-6)
        centre = peak_frequency(response)
        level = response(centre) / math.sqrt(2)
        low = crossing(response, level, centre / 1000, centre)
        high = crossing(response, level, centre, centre * 1000)
        return high - low

    return Check(linspace(10, 200, 10), lambda r: ac.rlc_bandwidth(r, 10e-3), measure,
                 "resistance (ohm)", "-3 dB width (Hz)", "10 mH, 1 uF")
