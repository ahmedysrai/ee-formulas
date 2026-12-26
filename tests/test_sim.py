"""The simulator has to be right before it can check anything else."""

import math

import pytest

from eeformulas.sim import GROUND, Circuit


def test_dc_divider():
    c = Circuit()
    c.voltage("in", GROUND, 10.0)
    c.resistor("in", "out", 1000)
    bottom = c.resistor("out", GROUND, 3000)
    sol = c.dc()
    assert sol.v("out") == pytest.approx(7.5)
    assert sol.current(bottom) == pytest.approx(2.5e-3)


def test_source_current_is_negative_when_delivering():
    c = Circuit()
    source = c.voltage("a", GROUND, 5.0)
    c.resistor("a", GROUND, 100)
    assert c.dc().current(source) == pytest.approx(-0.05)


def test_ac_rc_at_corner():
    c = Circuit()
    c.voltage("in", GROUND, 1.0)
    c.resistor("in", "out", 1000)
    c.capacitor("out", GROUND, 1e-6)
    out = c.ac(1 / (2 * math.pi * 1e-3)).v("out")
    assert abs(out) == pytest.approx(1 / math.sqrt(2))
    assert math.degrees(math.atan2(out.imag, out.real)) == pytest.approx(-45)


def test_transient_rc_matches_exponential():
    c = Circuit()
    c.voltage("in", GROUND, 1.0)
    c.resistor("in", "out", 1000)
    c.capacitor("out", GROUND, 1e-6)
    trace = c.transient(3e-3, 1e-6)
    for t, v in zip(trace.t[::500], trace.v("out")[::500]):
        assert v == pytest.approx(1 - math.exp(-t / 1e-3), abs=1e-4)


def test_lc_tank_keeps_its_energy():
    c = Circuit()
    cap = c.capacitor("a", GROUND, 1e-6, volts=1.0)
    coil = c.inductor("a", GROUND, 1e-3)
    period = 2 * math.pi * math.sqrt(1e-3 * 1e-6)
    trace = c.transient(20 * period, period / 400)
    energy = [0.5 * cap.value * v**2 + 0.5 * coil.value * i**2
              for v, i in zip(trace.v("a"), trace.i(coil))]
    # only the single backward Euler start-up step loses anything
    assert energy[-1] == pytest.approx(energy[0], rel=1e-6)
    assert energy[0] == pytest.approx(0.5e-6, rel=2e-2)


def test_ideal_diode_half_wave():
    c = Circuit()
    c.voltage("in", GROUND, lambda t: math.sin(2 * math.pi * 50 * t))
    c.diode("in", "out")
    c.resistor("out", GROUND, 1000)
    out = c.transient(0.04, 1e-4).v("out")
    assert sum(out) / len(out) == pytest.approx(1 / math.pi, rel=1e-3)


def test_junction_diode_satisfies_both_equations():
    c = Circuit()
    c.voltage("in", GROUND, 5.0)
    r = c.resistor("in", "d", 1000)
    d = c.junction("d", GROUND, i_sat=1e-12)
    sol = c.dc()
    assert sol.current(r) == pytest.approx(sol.current(d), rel=1e-6)
    assert 0.5 < sol.v("d") < 0.7


def test_coupled_coils_act_as_a_transformer():
    c = Circuit()
    c.voltage("p", GROUND, 1.0)
    primary = c.inductor("p", GROUND, 10.0)
    secondary = c.inductor("s", GROUND, 40.0)
    c.couple(primary, secondary, 0.999999)
    c.resistor("s", GROUND, 1000)
    assert abs(c.ac(1000).v("s")) == pytest.approx(2.0, rel=1e-4)


def test_opamp_pole_sets_unity_gain_frequency():
    c = Circuit()
    c.voltage("in", GROUND, 1.0)
    c.opamp("in", GROUND, "out", gain=1e5, gbw=1e6)
    c.resistor("out", GROUND, 1000)
    assert abs(c.ac(1e6).v("out")) == pytest.approx(1.0, rel=1e-4)


def test_floating_loop_is_reported():
    c = Circuit()
    c.voltage("a", GROUND, 1.0)
    c.voltage("a", GROUND, 2.0)
    with pytest.raises(ArithmeticError):
        c.dc()
