import pytest

pytest.importorskip("schemdraw")

from eeformulas.registry import FORMULAS
from pictures import make
from pictures.schematics import DRAWINGS


def test_every_formula_has_a_drawing():
    assert sorted(DRAWINGS) == sorted(FORMULAS)


@pytest.mark.parametrize("slug", sorted(FORMULAS))
def test_card_is_committed(slug):
    assert (make.OUT / f"{slug}.png").stat().st_size > 10_000
