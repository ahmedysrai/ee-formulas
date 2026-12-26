import cmath
import math

from .. import signals
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import geomspace


@check(signals.alias_frequency)
def alias_frequency():
    def measure(f):
        rate = 1000
        samples = [math.cos(2 * math.pi * f * n / rate + 0.3) for n in range(rate)]
        turn = [cmath.exp(-2j * math.pi * n / rate) for n in range(rate)]

        def strength(k):
            return abs(sum(s * turn[k * n % rate] for n, s in enumerate(samples)))

        return float(max(range(rate // 2 + 1), key=strength))

    return Check([100, 300, 480, 620, 800, 950, 1100, 1300, 1550, 1750, 2150, 2400],
                 lambda f: signals.alias_frequency(f, 1000), measure, "input tone (Hz)",
                 "appears at (Hz)", "sampled at 1 kHz", floor=0.5)


@check(signals.adc_snr)
def adc_snr():
    def measure(bits):
        count, levels = 65536, 2 ** int(bits)
        step = 2 / levels
        signal = noise = 0.0
        for n in range(count):
            x = math.sin(2 * math.pi * 1021 * n / count + 0.1)
            code = min(levels - 1, int((x + 1) / step))
            y = -1 + (code + 0.5) * step
            signal += x * x
            noise += (y - x) ** 2
        return 10 * math.log10(signal / noise)

    return Check(list(range(2, 17)), signals.adc_snr, measure, "bits",
                 "signal to noise (dB)", "full-scale sine", floor=1.0, tol=0.0)


@check(signals.ktc_noise)
def ktc_noise():
    r, kelvin = 10_000, 300.0

    def measure(farads):
        # integrate the resistor's 4kTR noise through the filter, over all f
        c = Circuit()
        c.voltage("in", GROUND, 1.0)
        c.resistor("in", "out", r)
        c.capacitor("out", GROUND, farads)
        corner, steps, total = 1 / (r * farads), 200, 0.0
        for k in range(steps):
            angle = (k + 0.5) / steps * math.pi / 2
            f = corner * math.tan(angle)  # maps 0..90 degrees onto 0..infinity
            width = corner / math.cos(angle) ** 2 * math.pi / 2 / steps
            total += 4 * signals.BOLTZMANN * kelvin * r * abs(c.ac(f).v("out")) ** 2 * width
        return 1e6 * math.sqrt(total)

    return Check(geomspace(1e-12, 1e-9, 8), lambda f: 1e6 * signals.ktc_noise(f, kelvin),
                 measure, "capacitance (F)", "noise (uV rms)", "300 K, any resistor",
                 xlog=True, ylog=True)


@check(signals.skin_depth)
def skin_depth():
    def measure(f):
        # A conductor cut into slices is a ladder: series mu*dz, shunt rho/dz.
        scale = math.sqrt(signals.COPPER / (f * signals.MU_0))
        dz, slices = scale / 20, 80
        c = Circuit()
        c.voltage("z0", GROUND, 1.0)
        for k in range(slices):
            c.inductor(f"z{k}", f"z{k + 1}", signals.MU_0 * dz)
            c.resistor(f"z{k + 1}", GROUND, signals.COPPER / dz)
        sol = c.ac(f)
        fall = [abs(sol.v(f"z{k}")) for k in range(slices)]
        k = next(i for i, v in enumerate(fall) if v < 1 / math.e)
        share = math.log(fall[k - 1] * math.e) / math.log(fall[k - 1] / fall[k])
        return 1000 * (k - 1 + share) * dz

    return Check(geomspace(50, 1e6, 9), lambda f: 1000 * signals.skin_depth(f), measure,
                 "frequency (Hz)", "skin depth (mm)", "copper", tol=0.01, xlog=True,
                 ylog=True)


@check(signals.vswr)
def vswr():
    def measure(load):
        per_wave, slices = 120, 70
        freq = 1e6
        delay = 1 / freq / per_wave
        c = Circuit()
        c.voltage("src", GROUND, 1.0)
        c.resistor("src", "n0", 50)
        for k in range(slices):
            c.inductor(f"n{k}", f"n{k + 1}", 50 * delay)
            c.capacitor(f"n{k}", GROUND, delay / 100)
            c.capacitor(f"n{k + 1}", GROUND, delay / 100)
        c.resistor(f"n{slices}", GROUND, load)
        sol = c.ac(freq)
        power = [abs(sol.v(f"n{k}")) ** 2 for k in range(slices + 1)]
        return math.sqrt(_extreme(power, max) / _extreme(power, min))

    return Check(geomspace(5, 500, 11), signals.vswr, measure, "load resistance (ohm)",
                 "VSWR", "50 ohm line", tol=0.01, xlog=True, ylog=True)


def _extreme(values, pick):
    """The largest or smallest value, refined with a parabola through its neighbours."""
    k = values.index(pick(values))
    if k in (0, len(values) - 1):
        return values[k]
    before, here, after = values[k - 1 : k + 2]
    bend = before - 2 * here + after
    return here - (before - after) ** 2 / (8 * bend) if bend else here
