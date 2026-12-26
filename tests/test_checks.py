"""Every formula against its circuit simulation or numerical experiment."""

from functools import cache

import pytest

from eeformulas.checks import load
from eeformulas.registry import FORMULAS

CHECKS = load()


@cache
def run(slug):
    check = CHECKS[slug]()
    return check, [check.measure(x) for x in check.xs]


def test_no_formula_is_without_a_check():
    assert sorted(FORMULAS) == sorted(CHECKS)


@pytest.mark.parametrize("slug", sorted(CHECKS))
def test_formula_matches_measurement(slug):
    check, measured = run(slug)
    for x, value in zip(check.xs, measured):
        assert check.agrees(x, value), f"x={x}: formula {check.predict(x)}, got {value}"


@pytest.mark.parametrize("slug", sorted(CHECKS))
def test_named_value_matches_measurement(slug):
    check, _ = run(slug)
    if check.spot:
        _, value, measure, _ = check.spot
        assert measure() == pytest.approx(value, rel=0.001)


@pytest.mark.parametrize("slug", sorted(CHECKS))
def test_shortcut_really_is_wrong(slug):
    """A picture may only call a shortcut wrong if the simulation disagrees with it."""
    check, measured = run(slug)
    if check.naive:
        _, shortcut = check.naive
        assert max(abs(shortcut(x) / value - 1) for x, value in zip(check.xs, measured)) > 0.2
