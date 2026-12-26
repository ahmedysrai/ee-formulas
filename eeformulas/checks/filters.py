import math

from .. import filters
from ..sim import GROUND
from . import Check, check
from .tools import crossing, filter_gain, geomspace, peak_frequency

R, C = 10_000, 100e-9


def _half_power(build, low=1.0, high=1e6):
    return crossing(lambda f: filter_gain(build, f), 1 / math.sqrt(2), low, high)


def _low_pass(circuit):
    circuit.resistor("in", "out", R)
    circuit.capacitor("out", GROUND, C)


def _high_pass(circuit):
    circuit.capacitor("in", "out", C)
    circuit.resistor("out", GROUND, R)


@check(filters.rc_lowpass)
def rc_lowpass():
    fc = filters.rc_lowpass(R, C)
    return Check(geomspace(10, 3000, 13), lambda f: 1 / math.hypot(1, f / fc),
                 lambda f: filter_gain(_low_pass, f), "frequency (Hz)", "gain",
                 "10 kohm, 100 nF", xlog=True, ylog=True,
                 spot=("cutoff", fc, lambda: _half_power(_low_pass), "Hz"))


@check(filters.rc_highpass)
def rc_highpass():
    fc = filters.rc_highpass(R, C)
    return Check(geomspace(10, 3000, 13), lambda f: 1 / math.hypot(1, fc / f),
                 lambda f: filter_gain(_high_pass, f), "frequency (Hz)", "gain",
                 "10 kohm, 100 nF", xlog=True, ylog=True,
                 spot=("cutoff", fc, lambda: _half_power(_high_pass), "Hz"))


def _two_stages(circuit):
    circuit.resistor("in", "mid", R)
    circuit.capacitor("mid", GROUND, C)
    circuit.resistor("mid", "out", R)
    circuit.capacitor("out", GROUND, C)


@check(filters.two_rc_cutoff)
def two_rc_cutoff():
    f1 = filters.rc_lowpass(R, C)

    def loaded(f):
        x = f / f1
        return 1 / math.hypot(1 - x**2, 3 * x)

    return Check(geomspace(10, 1000, 13), loaded, lambda f: filter_gain(_two_stages, f),
                 "frequency (Hz)", "gain", "10 kohm, 100 nF, twice", xlog=True, ylog=True,
                 naive=("two ideal stages multiplied", lambda f: 1 / (1 + (f / f1) ** 2)),
                 spot=("cutoff", filters.two_rc_cutoff(R, C),
                       lambda: _half_power(_two_stages), "Hz"))


@check(filters.sallen_key)
def sallen_key():
    values = (10_000, 10_000, 20e-9, 10e-9)
    f0 = filters.sallen_key(*values)
    q = filters.sallen_key_q(*values)

    def build(circuit):
        r1, r2, c1, c2 = values
        circuit.resistor("in", "a", r1)
        circuit.resistor("a", "b", r2)
        circuit.capacitor("a", "out", c1)
        circuit.capacitor("b", GROUND, c2)
        circuit.opamp("b", "out", "out")

    def expected(f):
        x = f / f0
        return 1 / math.hypot(1 - x**2, x / q)

    # with these values Q is 0.707, so the gain at f0 is also the -3 dB point
    return Check(geomspace(100, 10_000, 13), expected, lambda f: filter_gain(build, f),
                 "frequency (Hz)", "gain", "10 k, 10 k, 20 nF, 10 nF", xlog=True, ylog=True,
                 spot=("f0", f0, lambda: _half_power(build), "Hz"))


@check(filters.twin_t)
def twin_t():
    fn = filters.twin_t(R, C)

    def build(circuit):
        circuit.resistor("in", "r", R)
        circuit.resistor("r", "out", R)
        circuit.capacitor("r", GROUND, 2 * C)
        circuit.capacitor("in", "c", C)
        circuit.capacitor("c", "out", C)
        circuit.resistor("c", GROUND, R / 2)

    def expected(f):
        x = f / fn
        return abs(1 - x**2) / math.hypot(1 - x**2, 4 * x)

    def notch():
        return peak_frequency(lambda f: -filter_gain(build, f), 10, 3000)

    return Check(geomspace(10, 2500, 25), expected, lambda f: filter_gain(build, f),
                 "frequency (Hz)", "gain", "R = 10 kohm, C = 100 nF", xlog=True, floor=1e-4,
                 spot=("notch", fn, notch, "Hz"))
