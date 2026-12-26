"""The `ee` command.

ee                          list every formula
ee rc-lowpass 10k 100n      compute one (values in order, or r=10k c=100n)
ee show rc-lowpass          equation, inputs and assumptions
ee verify boost-output      run the simulation next to the formula
"""

import inspect
import math
import sys

from .checks import CHAPTERS, load
from .registry import FORMULAS
from .units import parse, show

# importing the checks also imports every formula module
CHECKS = load()
FRACTIONS = ("duty", "pf", "pf_now", "pf_target")


class Usage(Exception):
    pass


def find(slug):
    if slug in FORMULAS:
        return FORMULAS[slug]
    close = [s for s in FORMULAS if slug.lower() in s]
    hint = f" Did you mean {', '.join(close)}?" if close else " Run `ee` for the list."
    raise Usage(f"no formula called {slug!r}.{hint}")


def signature(function):
    """'r c' or 'v_in r_top r_bottom [r_load]'."""
    names = []
    for name, p in inspect.signature(function).parameters.items():
        names.append(name if p.default is p.empty else f"[{name}]")
    return " ".join(names)


def read_arguments(function, words):
    parameters = inspect.signature(function).parameters
    values, position = {}, list(parameters)
    for word in words:
        name, equals, text = word.partition("=")
        if not equals:
            free = [n for n in position if n not in values]
            if not free:
                raise Usage(f"too many values; inputs are: {signature(function)}")
            name, text = free[0], word
        if name not in parameters:
            raise Usage(f"no input called {name!r}; inputs are: {signature(function)}")
        try:
            values[name] = parse(text)
        except ValueError as error:
            raise Usage(str(error)) from None
        if name in FRACTIONS and not 0 <= values[name] <= 1:
            raise Usage(f"{name} is a fraction from 0 to 1; write {text}% if you meant percent")
    missing = [n for n, p in parameters.items() if p.default is p.empty and n not in values]
    if missing:
        raise Usage(f"missing {', '.join(missing)}; inputs are: {signature(function)}")
    return values


def compute(slug, words):
    function = find(slug)
    info = function.info
    values = read_arguments(function, words)
    try:
        result = function(**values)
    except (ZeroDivisionError, ValueError, OverflowError):
        raise Usage("there is no finite answer for those values") from None
    if isinstance(result, complex) or not math.isfinite(result):
        raise Usage("there is no finite answer for those values")
    given = "  ".join(f"{n}={show(v, info.units.get(n, ''))}" for n, v in values.items())
    return f"{info.title}: {show(result, info.gives)}\n  from {given}"


def listing(word=""):
    lines = []
    for chapter, title in CHAPTERS.items():
        rows = [f"  {s:22s} {signature(f)}" for s, f in FORMULAS.items()
                if f.info.chapter == chapter and word.lower() in f"{s} {f.info.title}".lower()]
        if rows:
            lines += [title, *rows]
    if not lines:
        raise Usage(f"nothing matches {word!r}")
    return "\n".join(lines)


def describe(slug):
    function = find(slug)
    info = function.info
    units = ", ".join(f"{n} [{u or 'no unit'}]" for n, u in info.units.items())
    parts = [info.title, f"  equation (LaTeX): {info.tex}",
             f"  inputs: {units}", f"  result: {info.gives or 'no unit'}"]
    if function.__doc__:
        parts.append("  " + inspect.getdoc(function).replace("\n", "\n  "))
    return "\n".join(parts)


def verify(slug):
    """Run one check and return (table, whether every point agrees)."""
    find(slug)
    check = CHECKS[slug]()
    lines = [f"{slug}  ({check.setup})" if check.setup else slug,
             f"  {check.xlabel[:30]:>30s} {'formula':>12s} {'simulation':>12s}"]
    good = True
    for x in check.xs:
        predicted, measured = check.predict(x), check.measure(x)
        agrees = check.agrees(x, measured)
        good &= agrees
        mark = "" if agrees else "  <- disagrees"
        lines.append(f"  {x:30.4g} {predicted:12.4g} {measured:12.4g}{mark}")
    if check.bound:
        lines.append("  the formula is an upper bound here, so the simulation sits below it")
    return "\n".join(lines), good


def main(argv=None):
    words = sys.argv[1:] if argv is None else argv
    try:
        if not words or words[0] == "list":
            print(listing(" ".join(words[1:])))
        elif words[0] in ("-h", "--help", "help"):
            print(__doc__.strip())
        elif words[0] == "show" and len(words) == 2:
            print(describe(words[1]))
        elif words[0] == "verify":
            failed = []
            for slug in words[1:] or FORMULAS:
                table, good = verify(slug)
                print(table, flush=True)
                if not good:
                    failed.append(slug)
            if failed:
                print(f"disagreement in: {', '.join(failed)}")
                return 1
            print(f"{len(words[1:] or FORMULAS)} checked, all agree")
        else:
            print(compute(words[0], words[1:]))
    except Usage as error:
        print(f"ee: {error}", file=sys.stderr)
        return 2
    return 0
