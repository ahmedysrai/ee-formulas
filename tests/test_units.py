import pytest

from eeformulas.units import parse, show


@pytest.mark.parametrize(
    "text, value",
    [
        ("10k", 10e3), ("4k7", 4700.0), ("100n", 100e-9), ("100nF", 100e-9),
        ("10mH", 10e-3), ("5m", 5e-3), ("1M", 1e6), ("50Hz", 50.0),
        ("330ohm", 330.0), ("2.2e-6", 2.2e-6), ("-12", -12.0), ("22uF", 22e-6),
        ("40%", 0.4),
    ],
)
def test_parse(text, value):
    assert parse(text) == pytest.approx(value)


def test_parse_rejects_words():
    with pytest.raises(ValueError):
        parse("ten")


def test_show():
    assert show(1.592e-4, "s") == "159.2 us"
    assert show(159.15, "Hz") == "159.2 Hz"
    assert show(999999.0, "Hz") == "1 MHz"
    assert show(0.0, "V") == "0 V"
    assert show(74.0, "dB") == "74 dB"
