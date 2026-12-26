import pytest

from eeformulas.cli import main
from eeformulas.registry import FORMULAS


def test_compute_with_positions_and_names(capsys):
    assert main(["rc-lowpass", "10k", "100n"]) == 0
    assert "159.2 Hz" in capsys.readouterr().out
    assert main(["rc-lowpass", "c=100n", "r=10k"]) == 0
    assert "159.2 Hz" in capsys.readouterr().out


def test_optional_input(capsys):
    assert main(["boost-output", "5", "90%", "50", "0.5"]) == 0
    assert "25 V" in capsys.readouterr().out
    assert main(["boost-output", "5", "90%", "50"]) == 0
    assert "50 V" in capsys.readouterr().out


def test_list_names_every_formula(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert all(slug in out for slug in FORMULAS)


@pytest.mark.parametrize(
    "words, message",
    [
        (["lowpass", "1", "2"], "Did you mean rc-lowpass"),
        (["rc-lowpass", "10k"], "missing c"),
        (["rc-lowpass", "10k", "0"], "no finite answer"),
        (["rc-lowpass", "ten", "1n"], "cannot read"),
        (["pwm-rms", "5", "50"], "fraction from 0 to 1"),
        (["rc-lowpass", "1", "2", "3"], "too many"),
    ],
)
def test_mistakes_get_a_plain_message(capsys, words, message):
    assert main(words) == 2
    assert message in capsys.readouterr().err


def test_show_and_verify(capsys):
    assert main(["show", "two-rc-cutoff"]) == 0
    assert "loads the first" in capsys.readouterr().out
    assert main(["verify", "two-rc-cutoff"]) == 0
    assert "all agree" in capsys.readouterr().out
