"""The README must not drift away from the code."""

import re
from pathlib import Path

from eeformulas.cli import compute
from eeformulas.registry import FORMULAS

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text()


def test_every_formula_is_listed():
    assert all(f"`ee show {slug}`" in README for slug in FORMULAS)


def test_links_to_files_resolve():
    for target in re.findall(r"\]\(([^)#:]+)\)", README):
        assert (ROOT / target).exists(), target


def test_the_headline_command_prints_what_is_shown():
    assert compute("boost-output", ["5", "90%", "50", "0.5"]) in README
