"""Edge cases that the sweeps do not reach."""

import pytest

from eeformulas import ac, dc, mains, signals, timing


def test_unloaded_divider_is_the_default():
    assert dc.voltage_divider(10, 1000, 1000) == 5


def test_overdamped_circuit_has_no_overshoot():
    assert timing.rlc_overshoot(500, 10e-3, 1e-6) == 0.0


def test_full_duty_pwm_is_dc():
    assert ac.pwm_rms(5, 1.0) == 5


def test_balanced_load_has_no_neutral_current():
    assert mains.neutral_current(7, 7, 7) == 0.0


def test_tone_at_the_sample_rate_looks_like_dc():
    assert signals.alias_frequency(1000, 1000) == 0


def test_skin_depth_of_copper_at_mains_frequency():
    assert signals.skin_depth(50) == pytest.approx(9.22e-3, rel=1e-3)
