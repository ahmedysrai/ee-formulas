"""Read and write values with SI prefixes, as they appear on a schematic."""

import math

PREFIXES = {
    "p": 1e-12, "n": 1e-9, "u": 1e-6, "\u00b5": 1e-6, "m": 1e-3,
    "": 1.0, "k": 1e3, "M": 1e6, "G": 1e9,
}
UNITS = ("ohm", "Ohm", "Hz", "F", "H", "V", "A", "W", "s", "m")


def parse(text):
    """Turn '4.7k', '100nF', '4k7' or '2.2e-6' into a float.

    'm' on its own is milli and 'M' is mega. A trailing unit is ignored, so
    '10mH' is 0.01 and '50Hz' is 50. A percentage such as '40%' is 0.4.
    """
    s = text.strip()
    if s.endswith("%"):
        return parse(s[:-1]) / 100
    for unit in UNITS:
        if s.endswith(unit) and len(s) > len(unit):
            body = s[: -len(unit)]
            # '5m' means 5 milli, not 5 metres with no number left over
            if unit == "m" and not body[-1:].isalpha():
                continue
            s = body
            break
    try:
        return float(s)
    except ValueError:
        pass
    for prefix, scale in PREFIXES.items():
        if not prefix or prefix not in s:
            continue
        head, _, tail = s.partition(prefix)
        # '4k7' puts the prefix where the decimal point goes
        number = f"{head}.{tail}" if tail else head
        try:
            return float(number) * scale
        except ValueError:
            break
    raise ValueError(f"cannot read a value from {text!r}")


def show(value, unit="", digits=4):
    """Format a float with an SI prefix: show(1.592e-4, 's') -> '159.2 us'."""
    if unit in ("", "%", "dB", "x") or value == 0 or not math.isfinite(value):
        text = f"{value:.{digits}g}"
        return f"{text} {unit}".rstrip()
    exponent = 3 * math.floor(math.log10(abs(value)) / 3)
    exponent = max(-12, min(9, exponent))
    mantissa = value / 10**exponent
    if abs(float(f"{mantissa:.{digits}g}")) >= 1000 and exponent < 9:
        mantissa /= 1000
        exponent += 3
    prefix = {-12: "p", -9: "n", -6: "u", -3: "m", 0: "", 3: "k", 6: "M", 9: "G"}[exponent]
    return f"{mantissa:.{digits}g} {prefix}{unit}"
