"""Searching and measuring helpers shared by the checks."""

import math

from ..sim import GROUND, Circuit


def geomspace(low, high, count):
    step = (high / low) ** (1 / (count - 1))
    return [low * step**k for k in range(count)]


def linspace(low, high, count):
    return [low + (high - low) * k / (count - 1) for k in range(count)]


def peak_frequency(response, low=1.0, high=1e7):
    """Golden-section search for the maximum of response(f) on a log axis."""
    a, b = math.log(low), math.log(high)
    ratio = (math.sqrt(5) - 1) / 2
    while b - a > 1e-7:
        c, d = b - ratio * (b - a), a + ratio * (b - a)
        if response(math.exp(c)) > response(math.exp(d)):
            b = d
        else:
            a = c
    return math.exp((a + b) / 2)


def crossing(response, level, low, high):
    """Frequency between low and high where response(f) crosses level."""
    rising = response(low) < level
    for _ in range(60):
        mid = math.sqrt(low * high)
        if (response(mid) < level) == rising:
            low = mid
        else:
            high = mid
    return math.sqrt(low * high)


def interpolate(t, values, when):
    for k in range(1, len(t)):
        if t[k] >= when:
            share = (when - t[k - 1]) / (t[k] - t[k - 1])
            return values[k - 1] + share * (values[k] - values[k - 1])
    return values[-1]


def pwm(frequency, duty):
    """A switch control that is closed for the first `duty` of every period."""
    return lambda t, volts: (t * frequency - 1e-9) % 1.0 < duty


def filter_gain(build, f):
    """Output voltage for 1 V in, for a circuit built between nodes in and out."""
    circuit = Circuit()
    circuit.voltage("in", GROUND, 1.0)
    build(circuit)
    return abs(circuit.ac(f).v("out"))
