import math

from .. import converters
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import geomspace, linspace, pwm

FSW = 100_000
STEPS = 100  # time steps per switching period


def _mean(values):
    return sum(values) / len(values)


def _buck(duty, v_diode):
    c = Circuit()
    c.voltage("in", GROUND, 12.0)
    c.switch("in", "sw", pwm(FSW, duty))
    c.diode(GROUND, "sw", drop=v_diode)
    coil = c.inductor("sw", "out", 100e-6)
    c.capacitor("out", GROUND, 10e-6)
    c.resistor("out", GROUND, 5)
    trace = c.transient(150 / FSW, 1 / FSW / STEPS, skip=130 / FSW)
    return trace, coil


@check(converters.buck_output)
def buck_output():
    return Check(linspace(0.1, 0.9, 9), lambda d: converters.buck_output(12, d, 0.7),
                 lambda d: _mean(_buck(d, 0.7)[0].v("out")), "duty cycle", "output (V)",
                 "12 V in, 0.7 V diode, 100 kHz",
                 naive=("D times Vin", lambda d: 12 * d))


@check(converters.buck_ripple)
def buck_ripple():
    def measure(duty):
        trace, coil = _buck(duty, 0.0)
        current = trace.i(coil)
        return max(current) - min(current)

    return Check(linspace(0.1, 0.9, 9),
                 lambda d: converters.buck_ripple(12, d, 100e-6, FSW), measure, "duty cycle",
                 "ripple current, pk-pk (A)", "12 V, 100 uH, 100 kHz", tol=0.02)


@check(converters.boost_output)
def boost_output():
    def measure(duty):
        c = Circuit()
        c.voltage("in", GROUND, 5.0)
        c.resistor("in", "a", 0.5)  # winding resistance of the inductor
        c.inductor("a", "sw", 100e-6)
        c.switch("sw", GROUND, pwm(FSW, duty))
        c.diode("sw", "out")
        c.capacitor("out", GROUND, 10e-6)
        c.resistor("out", GROUND, 50)
        return _mean(c.transient(600 / FSW, 1 / FSW / STEPS, skip=550 / FSW).v("out"))

    return Check([0.1, 0.3, 0.5, 0.7, 0.8, 0.85, 0.9, 0.93, 0.95],
                 lambda d: converters.boost_output(5, d, 50, 0.5), measure, "duty cycle",
                 "output (V)", "5 V in, 0.5 ohm winding, 50 ohm load", tol=0.02,
                 naive=("Vin / (1 - D)", lambda d: 5 / (1 - d)))


@check(converters.rectifier_ripple)
def rectifier_ripple():
    def measure(farads):
        c = Circuit()
        c.voltage("in", GROUND, lambda t: abs(17 * math.sin(2 * math.pi * 50 * t)))
        c.diode("in", "out")  # abs() plus one ideal diode is an ideal bridge
        c.capacitor("out", GROUND, farads)
        c.current("out", GROUND, 0.5)
        v = c.transient(0.06, 5e-6, skip=0.05).v("out")
        return max(v) - min(v)

    return Check(geomspace(1000e-6, 10_000e-6, 8),
                 lambda f: converters.rectifier_ripple(0.5, 50, f), measure,
                 "capacitance (F)", "ripple, pk-pk (V)", "0.5 A load, 17 V peak, 50 Hz",
                 bound=(0.6, 1.0), xlog=True, ylog=True)


@check(converters.pwm_dac_ripple)
def pwm_dac_ripple():
    def measure(duty):
        c = Circuit()
        c.voltage("s", GROUND, 3.3)
        c.voltage("g", GROUND, 0.0)
        c.switch("s", "pin", pwm(10_000, duty))
        c.switch("g", "pin", lambda t, v: not pwm(10_000, duty)(t, v))
        c.resistor("pin", "out", 10_000)
        c.capacitor("out", GROUND, 100e-9)
        v = c.transient(100e-4, 1e-6, skip=90e-4).v("out")
        return 1000 * (max(v) - min(v))

    return Check(linspace(0.1, 0.9, 9),
                 lambda d: 1000 * converters.pwm_dac_ripple(3.3, d, 1e4, 1e-7, 1e4), measure,
                 "duty cycle", "ripple, pk-pk (mV)", "3.3 V, 10 kHz, 10 kohm, 100 nF",
                 tol=0.02)
