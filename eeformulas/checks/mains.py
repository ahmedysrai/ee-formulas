import cmath
import math

from .. import mains
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import geomspace, linspace

W50 = 2 * math.pi * 50


def _star_source(circuit, v_line):
    """Three RMS phasors, 120 degrees apart, as nodes a, b and c."""
    phase = v_line / math.sqrt(3)
    return [circuit.voltage(n, GROUND, cmath.rect(phase, math.radians(-120 * k)))
            for k, n in enumerate("abc")]


@check(mains.three_phase_power)
def three_phase_power():
    r = 50.0

    def measure(x):
        c = Circuit()
        _star_source(c, 400)
        loads = []
        for n in "abc":
            loads.append(c.resistor(n, f"{n}x", r))
            c.inductor(f"{n}x", "star", x / W50)
        sol = c.ac(50)
        return sum(r * abs(sol.current(p)) ** 2 for p in loads)

    def predict(x):
        z = math.hypot(r, x)
        return mains.three_phase_power(400, 400 / math.sqrt(3) / z, r / z)

    return Check(linspace(1, 120, 10), predict, measure, "load reactance per phase (ohm)",
                 "power (W)", "400 V, 50 ohm per phase")


@check(mains.delta_power)
def delta_power():
    def measure(r):
        c = Circuit()
        _star_source(c, 400)
        loads = [c.resistor(p, q, r) for p, q in ("ab", "bc", "ca")]
        sol = c.ac(50)
        return sum(r * abs(sol.current(p)) ** 2 for p in loads) / 1000

    return Check(geomspace(20, 500, 9), lambda r: mains.delta_power(400, r) / 1000, measure,
                 "each resistor (ohm)", "power (kW)", "400 V supply", xlog=True, ylog=True,
                 naive=("same resistors in star", lambda r: 400**2 / r / 1000))


@check(mains.neutral_current)
def neutral_current():
    def measure(i_c):
        c = Circuit()
        _star_source(c, 400)
        phase = 400 / math.sqrt(3)
        for n, amps in zip("abc", (10.0, 6.0, i_c)):
            if amps > 0:
                c.resistor(n, "star", phase / amps)
        neutral = c.resistor("star", GROUND, 1e-6)
        return abs(c.ac(50).current(neutral))

    return Check(linspace(0, 16, 17), lambda i_c: mains.neutral_current(10, 6, i_c), measure,
                 "phase C current (A)", "neutral current (A)", "A = 10 A, B = 6 A")


@check(mains.reflected_impedance)
def reflected_impedance():
    def measure(ratio):
        c = Circuit()
        source = c.voltage("p", GROUND, 1.0)
        primary = c.inductor("p", GROUND, 10 * ratio**2)
        secondary = c.inductor("s", GROUND, 10.0)
        c.couple(primary, secondary, 0.9999999)
        c.resistor("s", GROUND, 8)
        return 1 / abs(c.ac(1000).current(source))

    return Check(geomspace(1, 30, 9), lambda n: mains.reflected_impedance(8, n, 1), measure,
                 "turns ratio N1/N2", "seen at primary (ohm)", "8 ohm on the secondary",
                 xlog=True, ylog=True)


@check(mains.pf_capacitor)
def pf_capacitor():
    watts, volts, pf_now = 2000, 230, 0.7
    z = volts / (watts / (volts * pf_now))
    r, x = z * pf_now, z * math.sin(math.acos(pf_now))

    def lag(farads):
        """Angle by which the supply current lags, with the capacitor fitted."""
        c = Circuit()
        source = c.voltage("in", GROUND, volts)
        c.resistor("in", "a", r)
        c.inductor("a", GROUND, x / W50)
        c.capacitor("in", GROUND, farads)
        return -cmath.phase(-c.ac(50).current(source))

    def measure(target):
        low, high = 0.0, 1e-3
        for _ in range(50):
            mid = (low + high) / 2
            if lag(mid) > math.acos(target):
                low = mid
            else:
                high = mid
        return 1e6 * low

    return Check(linspace(0.75, 0.99, 9),
                 lambda t: 1e6 * mains.pf_capacitor(watts, volts, 50, pf_now, t), measure,
                 "target power factor", "capacitor (uF)", "2 kW at pf 0.7, 230 V 50 Hz")
