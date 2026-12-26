"""Every formula carries its title, equation and units, so tools can list it."""

from dataclasses import dataclass

FORMULAS = {}


@dataclass(frozen=True)
class Info:
    slug: str
    chapter: str
    title: str
    tex: str
    units: dict
    gives: str


def formula(title, tex, gives, **units):
    """Register a function. The keywords name each argument's unit."""

    def register(function):
        slug = function.__name__.replace("_", "-")
        chapter = function.__module__.rsplit(".", 1)[-1]
        function.info = Info(slug, chapter, title, tex, units, gives)
        FORMULAS[slug] = function
        return function

    return register
