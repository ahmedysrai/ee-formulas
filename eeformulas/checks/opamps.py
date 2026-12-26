import math

from .. import opamps
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import crossing, geomspace, linspace

OPEN_LOOP = 1e5


def _inverting(r_f, r_in, gbw=None):
    c = Circuit()
    c.voltage("in", GROUND, 1.0)
    c.resistor("in", "n", r_in)
    c.resistor("n", "out", r_f)
    c.opamp(GROUND, "n", "out", gain=OPEN_LOOP, gbw=gbw)
    return c


@check(opamps.inverting_gain)
def inverting_gain():
    return Check(geomspace(1000, 1e6, 10), lambda r_f: -opamps.inverting_gain(r_f, 10_000),
                 lambda r_f: -_inverting(r_f, 10_000).dc().v("out"), "R_f (ohm)",
                 "gain, sign flipped", "R_in = 10 kohm, open-loop gain 1e5", xlog=True,
                 ylog=True)


@check(opamps.noninverting_gain)
def noninverting_gain():
    def measure(r_f):
        c = Circuit()
        c.voltage("in", GROUND, 1.0)
        c.resistor("out", "n", r_f)
        c.resistor("n", GROUND, 10_000)
        c.opamp("in", "n", "out", gain=OPEN_LOOP)
        return c.dc().v("out")

    return Check(linspace(1000, 100_000, 10),
                 lambda r_f: opamps.noninverting_gain(r_f, 10_000), measure, "R_f (ohm)",
                 "gain", "R_g = 10 kohm")


@check(opamps.summing_output)
def summing_output():
    def measure(v1):
        c = Circuit()
        c.voltage("a", GROUND, v1)
        c.voltage("b", GROUND, 0.5)
        c.resistor("a", "n", 10_000)
        c.resistor("b", "n", 22_000)
        c.resistor("n", "out", 47_000)
        c.opamp(GROUND, "n", "out", gain=OPEN_LOOP)
        return c.dc().v("out")

    return Check(linspace(-1, 1, 9),
                 lambda v1: opamps.summing_output(v1, 0.5, 47_000, 10_000, 22_000), measure,
                 "V1 (V)", "output (V)", "V2 = 0.5 V, 10 k, 22 k, 47 k", floor=1e-3)


@check(opamps.difference_output)
def difference_output():
    def measure(v_plus):
        c = Circuit()
        c.voltage("p", GROUND, v_plus)
        c.voltage("m", GROUND, 1.0)
        c.resistor("m", "n", 10_000)
        c.resistor("n", "out", 47_000)
        c.resistor("p", "q", 10_000)
        c.resistor("q", GROUND, 47_000)
        c.opamp("q", "n", "out", gain=OPEN_LOOP)
        return c.dc().v("out")

    return Check(linspace(0, 2, 9),
                 lambda vp: opamps.difference_output(vp, 1.0, 10_000, 47_000), measure,
                 "V+ (V)", "output (V)", "V- = 1 V, 10 k and 47 k", floor=1e-3)


@check(opamps.opamp_bandwidth)
def opamp_bandwidth():
    def measure(gain):
        c = _inverting(gain * 10_000, 10_000, gbw=1e6)

        def response(f):
            return abs(c.ac(f).v("out"))

        return crossing(response, response(0.01) / math.sqrt(2), 10, 1e8)

    return Check(geomspace(1, 100, 9),
                 lambda g: opamps.opamp_bandwidth(1e6, g * 10_000, 10_000), measure,
                 "signal gain, Rf/Rin", "bandwidth (Hz)", "1 MHz op-amp", tol=0.01,
                 xlog=True, ylog=True,
                 naive=("GBW divided by signal gain", lambda g: 1e6 / g))
