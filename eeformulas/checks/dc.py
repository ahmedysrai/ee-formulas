from .. import dc
from ..sim import GROUND, Circuit
from . import Check, check
from .tools import geomspace, linspace


@check(dc.parallel)
def parallel():
    def measure(r2):
        c = Circuit()
        c.current(GROUND, "a", 1.0)  # 1 A in, so the voltage is the resistance
        c.resistor("a", GROUND, 1000)
        c.resistor("a", GROUND, r2)
        return c.dc().v("a")

    return Check(geomspace(100, 10_000, 9), lambda r2: dc.parallel(1000, r2), measure,
                 "R2 (ohm)", "resistance (ohm)", "R1 = 1 kohm", xlog=True)


@check(dc.voltage_divider)
def voltage_divider():
    def measure(load):
        c = Circuit()
        c.voltage("in", GROUND, 10.0)
        c.resistor("in", "out", 10_000)
        c.resistor("out", GROUND, 10_000)
        c.resistor("out", GROUND, load)
        return c.dc().v("out")

    return Check(geomspace(1000, 1e6, 10),
                 lambda load: dc.voltage_divider(10, 10_000, 10_000, load), measure,
                 "load resistance (ohm)", "output (V)", "10 V, two 10 kohm", xlog=True,
                 naive=("forgetting the load", lambda load: dc.voltage_divider(10, 1e4, 1e4)))


@check(dc.current_divider)
def current_divider():
    def measure(r2):
        c = Circuit()
        c.current(GROUND, "a", 0.01)
        first = c.resistor("a", GROUND, 1000)
        c.resistor("a", GROUND, r2)
        return 1000 * c.dc().current(first)

    return Check(geomspace(100, 10_000, 9),
                 lambda r2: 1000 * dc.current_divider(0.01, 1000, r2), measure,
                 "R2 (ohm)", "current through R1 (mA)", "10 mA in, R1 = 1 kohm", xlog=True)


@check(dc.load_power)
def load_power():
    def measure(load):
        c = Circuit()
        c.voltage("src", GROUND, 10.0)
        c.resistor("src", "out", 50)
        part = c.resistor("out", GROUND, load)
        sol = c.dc()
        return sol.v("out") * sol.current(part)

    return Check(geomspace(5, 500, 11), lambda load: dc.load_power(10, 50, load), measure,
                 "load resistance (ohm)", "power in load (W)", "10 V source, 50 ohm inside",
                 xlog=True)


@check(dc.delta_to_star)
def delta_to_star():
    def measure(r_bc):
        def between(p, q):
            # resistance seen across two terminals of the delta, third one open
            names = {p: "hot", q: GROUND}
            c = Circuit()
            c.current(GROUND, "hot", 1.0)
            for x, y, ohms in (("a", "b", 100), ("b", "c", r_bc), ("c", "a", 220)):
                c.resistor(names.get(x, "open"), names.get(y, "open"), ohms)
            return c.dc().v("hot")

        # in a star, R(a,b) = Ra + Rb, so three measurements give Ra
        return (between("a", "b") + between("c", "a") - between("b", "c")) / 2

    return Check(linspace(10, 1000, 10), lambda r_bc: dc.delta_to_star(100, r_bc, 220),
                 measure, "R_bc (ohm)", "star resistor R_a (ohm)",
                 "R_ab = 100 ohm, R_ca = 220 ohm")
