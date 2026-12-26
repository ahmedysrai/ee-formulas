from functools import cache

from .. import timing
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import geomspace, interpolate, linspace


@check(timing.rc_charge)
def rc_charge():
    @cache
    def run():
        c = Circuit()
        c.voltage("in", GROUND, 5.0)
        c.resistor("in", "out", 10_000)
        c.capacitor("out", GROUND, 100e-9)
        trace = c.transient(5e-3, 1e-6)
        return trace.t, trace.v("out")

    return Check(linspace(0.25, 5, 14), lambda ms: timing.rc_charge(5, 1e4, 1e-7, ms / 1000),
                 lambda ms: interpolate(*run(), ms / 1000), "time (ms)", "capacitor (V)",
                 "5 V, 10 kohm, 100 nF")


@check(timing.rl_current)
def rl_current():
    @cache
    def run():
        c = Circuit()
        c.voltage("in", GROUND, 12.0)
        c.resistor("in", "a", 100)
        coil = c.inductor("a", GROUND, 0.1)
        trace = c.transient(5e-3, 1e-6)
        return trace.t, trace.i(coil)

    return Check(linspace(0.25, 5, 14),
                 lambda ms: 1000 * timing.rl_current(12, 100, 0.1, ms / 1000),
                 lambda ms: 1000 * interpolate(*run(), ms / 1000), "time (ms)",
                 "current (mA)", "12 V, 100 ohm, 100 mH")


@check(timing.charging_loss)
def charging_loss():
    def measure(r):
        tau = r * 100e-6
        c = Circuit()
        c.voltage("in", GROUND, 10.0)
        part = c.resistor("in", "out", r)
        c.capacitor("out", GROUND, 100e-6)
        dt = tau / 1000
        current = c.transient(12 * tau, dt).i(part)
        power = [r * i**2 for i in [10.0 / r, *current]]
        return 1000 * dt * (sum(power) - (power[0] + power[-1]) / 2)

    return Check(geomspace(10, 10_000, 7), lambda r: 1000 * timing.charging_loss(100e-6, 10),
                 measure, "series resistance (ohm)", "heat in resistor (mJ)",
                 "100 uF charged to 10 V", xlog=True)


@check(timing.astable_555)
def astable_555():
    def measure(r_b):
        r_a, farads = 10_000, 100e-9
        discharging = False
        starts = []

        def comparators(t, volts):
            nonlocal discharging
            v = volts.get("cap", 0.0)
            if not discharging and v >= 10 / 3:
                discharging = True
                starts.append(t)
            elif discharging and v <= 5 / 3:
                discharging = False
            return discharging

        c = Circuit()
        c.voltage("vcc", GROUND, 5.0)
        c.resistor("vcc", "dis", r_a)
        c.resistor("dis", "cap", r_b)
        c.capacitor("cap", GROUND, farads)
        c.switch("dis", GROUND, comparators)
        period = (r_a + 2 * r_b) * farads
        c.transient(8 * period, period / 3000)
        return (len(starts) - 2) / (starts[-1] - starts[1])

    return Check(geomspace(1000, 100_000, 7),
                 lambda r_b: timing.astable_555(10_000, r_b, 100e-9), measure,
                 "R_b (ohm)", "frequency (Hz)", "R_a = 10 kohm, C = 100 nF", tol=0.01,
                 xlog=True, ylog=True)


@check(timing.rlc_overshoot)
def rlc_overshoot():
    def measure(r):
        c = Circuit()
        c.voltage("in", GROUND, 1.0)
        c.resistor("in", "a", r)
        c.inductor("a", "out", 10e-3)
        c.capacitor("out", GROUND, 1e-6)
        return 100 * (max(c.transient(4e-3, 0.5e-6).v("out")) - 1)

    return Check(linspace(10, 180, 9), lambda r: timing.rlc_overshoot(r, 10e-3, 1e-6),
                 measure, "resistance (ohm)", "overshoot (%)", "10 mH, 1 uF",
                 floor=0.05)
