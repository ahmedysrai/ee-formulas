"""Draw every picture from the same checks the tests run.

    python -m pictures.make            all cards, the sheet and the animation
    python -m pictures.make vswr       one or more cards
"""

import math
import sys
from functools import cache
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter

from eeformulas.checks import CHAPTERS, load
from eeformulas.registry import FORMULAS
from eeformulas.units import show

from .schematics import draw
from .style import DOT, FAINT, GRID, INK, LINE, MUTED, SURFACE

OUT = Path(__file__).resolve().parent.parent / "docs" / "img"
CHECKS = load()
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": FAINT, "grid.color": GRID, "mathtext.fontset": "cm",
    "font.family": "DejaVu Sans",
})


@cache
def run(slug):
    check = CHECKS[slug]()
    return check, [check.measure(x) for x in check.xs]


def dense(check, count=400):
    low, high = min(check.xs), max(check.xs)
    if check.xlog:
        return [low * (high / low) ** (k / count) for k in range(count + 1)]
    return [low + (high - low) * k / count for k in range(count + 1)]


def gap_text(check, measured):
    """How far the dots are from the line, in words."""
    predicted = [check.predict(x) for x in check.xs]
    if check.bound:
        worst = min(m / p - 1 for m, p in zip(measured, predicted))
        return f"simulation is up to {-100 * worst:.0f}% below the formula"
    if check.ylabel.endswith("(dB)"):
        return f"largest gap {max(abs(m - p) for m, p in zip(measured, predicted)):.2f} dB"
    worst = max(abs(m - p) for m, p in zip(measured, predicted)) / max(map(abs, predicted))
    if worst < 1e-4:
        return "largest gap under 0.01% of full scale"
    return f"largest gap {100 * worst:.2f}% of full scale"


def _plain_number(value, _=None):
    for scale, prefix in ((1e9, "G"), (1e6, "M"), (1e3, "k")):
        if abs(value) >= scale:
            return f"{value / scale:g}{prefix}"
    if value and abs(value) < 1e-3:
        for scale, prefix in ((1e-6, "u"), (1e-9, "n"), (1e-12, "p")):
            if abs(value) >= scale * 0.999:
                return f"{value / scale:g}{prefix}"
    return f"{value:g}"


@FuncFormatter
def _two_and_five(value, _=None):
    """Label only the 2x and 5x ticks between decades, so they do not collide."""
    lead = round(value / 10 ** math.floor(math.log10(value)), 6)
    return _plain_number(value) if lead in (2, 5) else ""


def plot(ax, slug, small=False, shown=None, legend=True):
    """The formula as a line, the simulation as dots on top of it."""
    check, measured = run(slug)
    shown = len(check.xs) if shown is None else shown
    xs = dense(check)
    if check.naive:
        label, shortcut = check.naive
        ax.plot(xs, [shortcut(x) for x in xs], color=MUTED, lw=1.4, ls=(0, (4, 3)),
                label=label)
    ax.plot(xs, [check.predict(x) for x in xs], color=LINE, lw=2, label="formula")
    ax.plot(check.xs[:shown], measured[:shown], "o", color=DOT, ms=4.5 if small else 8,
            mec=SURFACE, mew=1 if small else 1.5, label="simulation", zorder=5,
            clip_on=False)
    values = measured + [check.predict(x) for x in xs]
    if check.naive:
        # let a runaway shortcut leave the frame instead of squashing the data
        limit = 2.2 * max(values)
        values += [min(check.naive[1](x), limit) for x in xs]
    low, high = min(values), max(values)
    if check.xlog:
        ax.set_xscale("log")
    if check.ylog:
        ax.set_yscale("log")
        low = max(low, high / 1e5)
        ax.set_ylim(low / 1.4, high * 1.4)
    else:
        pad = (high - low or abs(high) or 1) * 0.1
        if check.bound is None and high - low < 1e-3 * abs(high):
            pad = abs(high) * 0.5
        ax.set_ylim(min(low - pad, 0 if low >= 0 and low < 0.35 * high else low - pad),
                    high + pad)
    for axis, log, span in ((ax.xaxis, check.xlog, max(check.xs) / (min(check.xs) or 1)),
                            (ax.yaxis, check.ylog, high / (low or 1))):
        axis.set_major_formatter(FuncFormatter(_plain_number))
        if log:
            minor = _two_and_five if span < 40 else NullFormatter()
            axis.set_minor_formatter(minor)
    ax.grid(True, lw=0.8)
    ax.tick_params(length=0, labelsize=7 if small else 9, which="both")
    ax.tick_params(which="minor", labelsize=6 if small else 8)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    if not small:
        ax.set_xlabel(check.xlabel, fontsize=10)
        ax.set_ylabel(check.ylabel, fontsize=10)
    if legend:
        handles, labels = ax.get_legend_handles_labels()
        order = sorted(range(len(labels)), key=lambda i: labels[i] not in ("formula",))
        ax.legend([handles[i] for i in order], [labels[i] for i in order], frameon=False,
                  fontsize=9, loc="lower left", bbox_to_anchor=(0, 1.0), ncols=3,
                  borderaxespad=0.2, labelcolor=INK)


def card(slug):
    info = FORMULAS[slug].info
    check, measured = run(slug)
    fig = plt.figure(figsize=(10, 4.6), dpi=120)
    fig.text(0.03, 0.935, info.title, fontsize=17, weight="bold")
    fig.text(0.03, 0.815, f"${info.tex.strip('$')}$", fontsize=16, color=INK)
    fig.text(0.97, 0.945, CHAPTERS[info.chapter], fontsize=10, color=MUTED, ha="right")
    draw(slug, fig.add_axes((0.04, 0.12, 0.40, 0.60)))
    plot(fig.add_axes((0.52, 0.15, 0.45, 0.66)), slug)
    foot = [check.setup, gap_text(check, measured)]
    if check.spot:
        name, value, measure, unit = check.spot
        foot.append(f"{name}: formula {show(value, unit)}, simulation {show(measure(), unit)}")
    fig.text(0.03, 0.035, "   |   ".join(t for t in foot if t), fontsize=9, color=MUTED)
    fig.savefig(OUT / f"{slug}.png")
    plt.close(fig)


def sheet():
    """All formulas on one page: five to a row, one chapter per row."""
    fig = plt.figure(figsize=(20, 25), dpi=100)
    fig.text(0.03, 0.981, f"{len(FORMULAS)} electrical formulas, each raced against a "
             "simulation", fontsize=30, weight="bold")
    fig.text(0.03, 0.967, "blue line: the formula      orange dots: the simulation      "
             "dashed: the shortcut that gets it wrong", fontsize=16, color=MUTED)
    top, height = 0.948, 0.943 / len(CHAPTERS)
    for row, (chapter, title) in enumerate(CHAPTERS.items()):
        slugs = [s for s, f in FORMULAS.items() if f.info.chapter == chapter]
        y = top - row * height
        fig.text(0.03, y - 0.008, title.upper(), fontsize=14, color=DOT, weight="bold")
        fig.add_artist(plt.Line2D([0.03, 0.97], [y, y], color=GRID, lw=1.2))
        for column, slug in enumerate(slugs):
            info = FORMULAS[slug].info
            x = 0.03 + column * 0.19
            fig.text(x, y - 0.024, info.title, fontsize=12.5, weight="bold")
            size = 12 if len(info.tex) < 70 else 9.5
            fig.text(x, y - 0.043, f"${info.tex.split(',;')[0].strip('$')}$", fontsize=size)
            ax = fig.add_axes((x + 0.022, y - height + 0.017, 0.142, height - 0.072))
            plot(ax, slug, small=True, legend=False)
    fig.savefig(OUT / "sheet.png")
    plt.close(fig)


def animation():
    """Six formulas at once while the simulation results land on the lines."""
    from PIL import Image

    picks = ["boost-output", "opamp-bandwidth", "two-rc-cutoff", "rectifier-ripple",
             "pwm-rms", "series-impedance"]
    captions = {
        "boost-output": "Boost: past 90% duty the output falls",
        "opamp-bandwidth": "Gain of -1 gives half the bandwidth you expect",
        "two-rc-cutoff": "Two RC stages: you can't just multiply",
        "rectifier-ripple": "I/(2fC) overstates the ripple",
        "pwm-rms": "10 V PWM at 10% heats like 3.2 V, not 1 V",
        "series-impedance": "Series RLC impedance, dead on",
    }
    steps = 24
    frames = []
    for step in range(steps + 1):
        fig, axes = plt.subplots(2, 3, figsize=(12, 6.4), dpi=90)
        fig.subplots_adjust(left=0.055, right=0.98, bottom=0.07, top=0.83, hspace=0.42,
                            wspace=0.24)
        fig.text(0.02, 0.945, "Does the formula survive the simulator?", fontsize=19,
                 weight="bold")
        fig.text(0.02, 0.895, "blue: formula    orange: simulation    dashed: the shortcut",
                 fontsize=11, color=MUTED)
        for ax, slug in zip(axes.flat, picks):
            total = len(run(slug)[0].xs)
            plot(ax, slug, small=True, legend=False, shown=math.ceil(total * step / steps))
            ax.set_title(captions[slug], fontsize=10.5, color=INK, loc="left", pad=6)
        fig.canvas.draw()
        frames.append(Image.frombytes("RGBA", fig.canvas.get_width_height(),
                                      fig.canvas.buffer_rgba()).convert("RGB"))
        plt.close(fig)
    palette = frames[-1].quantize(colors=64)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    times = [120] * steps + [3500]
    frames[0].save(OUT / "demo.gif", save_all=True, append_images=frames[1:], duration=times,
                   loop=0)


def social():
    """The 1280 x 640 image for the repository's social preview."""
    fig = plt.figure(figsize=(12.8, 6.4), dpi=100)
    fig.text(0.05, 0.86, f"{len(FORMULAS)} electrical formulas", fontsize=44, weight="bold")
    fig.text(0.05, 0.775, "each raced against a simulation", fontsize=26, color=MUTED)
    picks = [("boost-output", "boost converter"), ("two-rc-cutoff", "two RC stages"),
             ("series-impedance", "series RLC")]
    for k, (slug, caption) in enumerate(picks):
        ax = fig.add_axes((0.055 + k * 0.32, 0.11, 0.27, 0.53))
        plot(ax, slug, small=True, legend=False)
        ax.tick_params(labelsize=10, which="both")
        ax.set_title(caption, fontsize=17, color=INK, loc="left", pad=8)
    fig.savefig(OUT / "social.png")
    plt.close(fig)


def main(names):
    OUT.mkdir(parents=True, exist_ok=True)
    for slug in names or FORMULAS:
        card(slug)
        print(slug, flush=True)
    if not names:
        animation()
        sheet()
        social()
        print("demo.gif, sheet.png, social.png")


if __name__ == "__main__":
    main(sys.argv[1:])
