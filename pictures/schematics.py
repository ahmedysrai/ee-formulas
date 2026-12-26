"""One small drawing per formula: the circuit that the check simulates."""

import math

import schemdraw
import schemdraw.elements as elm

from .style import DOT, FAINT, INK, LINE, MUTED

DRAWINGS = {}


def drawing(slug):
    def register(function):
        DRAWINGS[slug] = function
        return function

    return register


def draw(slug, ax):
    """Put the drawing for a formula on a matplotlib axis."""
    ax.set_axis_off()
    function = DRAWINGS[slug]
    if getattr(function, "plain", False):
        function(ax)
        return
    d = schemdraw.Drawing(canvas=ax, show=False)
    d.config(color=INK, unit=2.4, fontsize=10, lw=1.4)
    function(d)
    d.draw(show=False)
    ax.set_aspect("equal", adjustable="datalim")
    ax.margins(0.14)


def plain(function):
    """For pictures that are not circuits: drawn directly with matplotlib."""
    function.plain = True
    return function


def _ladder(d, series, shunt, source="$V_i$", output="$V_o$"):
    """Source, one series element, one shunt element, output terminal."""
    v = d.add(elm.SourceV().up().label(source))
    d.add(series.right().at(v.end))
    node = d.add(elm.Dot())
    d.add(shunt.down().toy(v.start).at(node.center))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))
    if output:
        d.add(elm.Line().right().at(node.center).length(1))
        d.add(elm.Dot(open=True).label(output, "right"))


@drawing("parallel")
def parallel(d):
    top = d.add(elm.Line().right().length(1.5))
    d.add(elm.Resistor().down().label("$R_1$"))
    bottom = d.add(elm.Line().left().length(1.5))
    d.add(elm.Line().right().at(top.end).length(2))
    d.add(elm.Resistor().down().label("$R_2$"))
    d.add(elm.Line().left().length(2))
    d.add(elm.Dot(open=True).at(top.start))
    d.add(elm.Dot(open=True).at(bottom.end))
    d.add(elm.Dot().at(top.end))
    d.add(elm.Dot().at(bottom.start))


@drawing("voltage-divider")
def voltage_divider(d):
    v = d.add(elm.SourceV().up().label("$V_i$").length(4.8))
    d.add(elm.Line().right().length(2))
    d.add(elm.Resistor().down().label("$R_t$"))
    mid = d.add(elm.Dot())
    d.add(elm.Resistor().down().label("$R_b$"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))
    d.add(elm.Line().right().at(mid.center).length(2))
    d.add(elm.Resistor().down().label("$R_L$", "bottom").color(DOT))
    d.add(elm.Line().left().length(2))


@drawing("current-divider")
def current_divider(d):
    i = d.add(elm.SourceI().up().label("$I$"))
    d.add(elm.Line().right().length(1.8))
    top = d.add(elm.Dot())
    d.add(elm.Resistor().down().label("$R_1$").color(DOT))
    d.add(elm.Line().left().tox(i.start))
    d.add(elm.Line().right().at(top.center).length(2))
    d.add(elm.Resistor().down().label("$R_2$", "bottom"))
    d.add(elm.Line().left().length(2))


@drawing("load-power")
def load_power(d):
    v = d.add(elm.SourceV().up().label("$V$"))
    d.add(elm.Resistor().right().label("$R_s$"))
    d.add(elm.Dot(open=True))
    d.add(elm.Line().right().length(0.8))
    d.add(elm.Resistor().down().label("$R_L$", "bottom").color(DOT))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))


def _star_and_delta(d):
    corners = [(1.8, 3.1), (0, 0), (3.6, 0)]
    for (p, q), name in zip(((0, 1), (1, 2), (2, 0)), ("$R_{ab}$", "$R_{bc}$", "$R_{ca}$")):
        d.add(elm.Resistor().endpoints(corners[p], corners[q])
              .label(name, "top" if p != 1 else "bottom"))
    for point, name, side in zip(corners, "abc", ("top", "left", "right")):
        d.add(elm.Dot(open=True).at(point).label(name, side))


@drawing("delta-to-star")
def delta_to_star(d):
    _star_and_delta(d)
    centre = (1.8, 1.05)
    d.add(elm.Line().endpoints((1.8, 3.1), centre).color(DOT).linestyle("--"))
    d.add(elm.Label().at((2.25, 1.55)).label("$R_a$").color(DOT))
    for point in ((0, 0), (3.6, 0)):
        d.add(elm.Line().endpoints(point, centre).color(FAINT).linestyle("--"))


@drawing("rc-charge")
def rc_charge(d):
    _ladder(d, elm.Resistor().label("R"), elm.Capacitor().label("C", "bottom"), "step V",
            "v(t)")


@drawing("rl-current")
def rl_current(d):
    v = d.add(elm.SourceV().up().label("step V"))
    d.add(elm.Resistor().right().label("R"))
    d.add(elm.CurrentLabelInline().at(d.elements[-1]).label("i(t)"))
    d.add(elm.Inductor2().down().label("L", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))


@drawing("charging-loss")
def charging_loss(d):
    _ladder(d, elm.Resistor().label("R: any value").color(DOT),
            elm.Capacitor().label("C", "bottom"), "V", None)


@drawing("astable-555")
def astable_555(d):
    chip = d.add(elm.Ic(pins=[elm.IcPin(name="DIS", side="left", slot="3/3", anchorname="dis"),
                              elm.IcPin(name="THR", side="left", slot="2/3", anchorname="thr"),
                              elm.IcPin(name="TRG", side="left", slot="1/3", anchorname="trg"),
                              elm.IcPin(name="OUT", side="right", slot="1/1",
                                        anchorname="out")],
                        size=(3.6, 3.8), pinspacing=1.1).label("555", "top"))
    join = (chip.dis[0] - 1.6, chip.dis[1])
    d.add(elm.Line().at(chip.dis).to(join))
    d.add(elm.Dot().at(join))
    d.add(elm.Resistor().at(join).up().label("$R_a$").length(2))
    d.add(elm.Vdd().label("$V_{cc}$"))
    low = (join[0], chip.trg[1])
    d.add(elm.Resistor().at(join).to((join[0], chip.thr[1] - 0.4)).label("$R_b$", "bottom"))
    d.add(elm.Line().to(low))
    d.add(elm.Dot())
    d.add(elm.Line().at(chip.trg).to(low))
    d.add(elm.Line().at(chip.thr).to((join[0], chip.thr[1])))
    d.add(elm.Capacitor().at(low).down().label("C", "bottom").length(1.8))
    d.add(elm.Ground())
    d.add(elm.Line().at(chip.out).right().length(0.8))
    d.add(elm.Dot(open=True).label("f", "right"))


def _series_rlc(d, source):
    v = d.add(elm.SourceSin().up().label(source))
    d.add(elm.Resistor().right().label("R"))
    d.add(elm.Inductor2().right().label("L"))
    d.add(elm.Capacitor().down().label("C", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))


@drawing("rlc-overshoot")
def rlc_overshoot(d):
    v = d.add(elm.SourceV().up().label("step"))
    d.add(elm.Resistor().right().label("R"))
    d.add(elm.Inductor2().right().label("L"))
    node = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))
    d.add(elm.Line().right().at(node.center).length(0.8))
    d.add(elm.Dot(open=True).label("$v_C$", "right"))


@drawing("reactance")
def reactance(d):
    v = d.add(elm.SourceSin().up().label("f"))
    d.add(elm.Line().right().length(2.4))
    d.add(elm.Capacitor().down().label("C", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))


@drawing("series-impedance")
def series_impedance(d):
    _series_rlc(d, "f")


@drawing("pwm-rms")
def pwm_rms(d):
    v = d.add(elm.SourcePulse().up().label("$0..V_p$\nduty D"))
    d.add(elm.Line().right().length(2.6))
    d.add(elm.Resistor().down().label("heats\nlike $V_{rms}$", "bottom").color(DOT))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))


@drawing("resonant-frequency")
def resonant_frequency(d):
    v = d.add(elm.SourceSin().up().label("sweep"))
    d.add(elm.Capacitor().right().label("C"))
    d.add(elm.Inductor2().right().label("L"))
    d.add(elm.Resistor().down().label("R", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))


@drawing("rlc-bandwidth")
def rlc_bandwidth(d):
    _series_rlc(d, "sweep")


@drawing("rc-lowpass")
def rc_lowpass(d):
    _ladder(d, elm.Resistor().label("R"), elm.Capacitor().label("C", "bottom"))


@drawing("rc-highpass")
def rc_highpass(d):
    _ladder(d, elm.Capacitor().label("C"), elm.Resistor().label("R", "bottom"))


@drawing("two-rc-cutoff")
def two_rc_cutoff(d):
    v = d.add(elm.SourceV().up().label("$V_i$"))
    for k in range(2):
        d.add(elm.Resistor().right().label("R").length(2))
        node = d.add(elm.Dot())
        d.add(elm.Capacitor().down().label("C", "bottom").color(DOT if k else INK))
        d.add(elm.Dot())
        d.here = node.center
    d.add(elm.Line().right().length(0.8))
    d.add(elm.Dot(open=True).label("$V_o$", "right"))
    d.add(elm.Line().at(v.start).right().length(4))
    d.add(elm.Ground().at(v.start))


@drawing("sallen-key")
def sallen_key(d):
    d.add(elm.Dot(open=True).label("$V_i$", "left"))
    d.add(elm.Resistor().right().label("$R_1$", "bottom").length(2))
    a = d.add(elm.Dot())
    d.add(elm.Resistor().right().label("$R_2$", "bottom").length(2))
    b = d.add(elm.Dot())
    op = d.add(elm.Opamp(leads=True).anchor("in2").at((b.center[0] + 0.6, b.center[1])))
    d.add(elm.Line().at(b.center).to(op.in2))
    d.add(elm.Capacitor().at(b.center).down().label("$C_2$", "bottom").length(1.8))
    d.add(elm.Ground())
    out = d.add(elm.Dot().at(op.out))
    d.add(elm.Line().at(out.center).up().length(2.1))
    d.add(elm.Capacitor().left().tox(a.center).label("$C_1$"))
    d.add(elm.Line().down().toy(a.center))
    d.add(elm.Line().at(op.in1).up().length(1.1))
    d.add(elm.Line().right().tox(out.center))
    d.add(elm.Dot())
    d.add(elm.Line().at(out.center).right().length(0.8))
    d.add(elm.Dot(open=True).label("$V_o$", "right"))


@drawing("twin-t")
def twin_t(d):
    start = d.add(elm.Dot().at((0, 0)))
    d.add(elm.Line().at(start.center).to((0, 1.3)))
    d.add(elm.Resistor().right().label("R").length(2.2))
    top = d.add(elm.Dot())
    d.add(elm.Resistor().right().label("R").length(2.2))
    d.add(elm.Line().down().toy(start.center))
    end = d.add(elm.Dot())
    d.add(elm.Capacitor().at(top.center).up().label("2C", "bottom").length(1.5))
    d.add(elm.Ground().flip())
    d.add(elm.Line().at(start.center).to((0, -1.3)))
    d.add(elm.Capacitor().right().label("C", "bottom").length(2.2))
    low = d.add(elm.Dot())
    d.add(elm.Capacitor().right().label("C", "bottom").length(2.2))
    d.add(elm.Line().up().toy(start.center))
    d.add(elm.Resistor().at(low.center).down().label("R/2", "bottom").length(1.5))
    d.add(elm.Ground())
    d.add(elm.Line().at(start.center).left().length(0.6))
    d.add(elm.Dot(open=True).label("$V_i$", "left"))
    d.add(elm.Line().at(end.center).right().length(0.6))
    d.add(elm.Dot(open=True).label("$V_o$", "right"))


def _inverting(d, rin="$R_{in}$", vin="$V_i$"):
    op = d.add(elm.Opamp(leads=True).anchor("in1").at((3, 0)))
    n = d.add(elm.Dot().at((2.4, 0)))
    d.add(elm.Line().at(n.center).to(op.in1))
    d.add(elm.Resistor().at(n.center).left().label(rin).length(2))
    d.add(elm.Dot(open=True).label(vin, "left"))
    d.add(elm.Line().at(n.center).up().length(1.4))
    d.add(elm.Resistor().right().tox(op.out).label("$R_f$"))
    d.add(elm.Line().down().toy(op.out))
    d.add(elm.Dot())
    d.add(elm.Line().right().length(0.8))
    d.add(elm.Dot(open=True).label("$V_o$", "right"))
    d.add(elm.Line().at(op.in2).down().length(0.5))
    d.add(elm.Ground())
    return op, n


@drawing("inverting-gain")
def inverting_gain(d):
    _inverting(d)


@drawing("opamp-bandwidth")
def opamp_bandwidth(d):
    op, _ = _inverting(d)
    d.add(elm.Label().at((op.in2[0] + 1.6, op.in2[1] - 0.9)).label("GBW = 1 MHz").color(DOT))


@drawing("summing-output")
def summing_output(d):
    _, n = _inverting(d, "$R_1$", "$V_1$")
    d.add(elm.Line().at(n.center).down().length(1.6))
    d.add(elm.Resistor().left().label("$R_2$", "bottom").length(2))
    d.add(elm.Dot(open=True).label("$V_2$", "left"))


@drawing("noninverting-gain")
def noninverting_gain(d):
    op = d.add(elm.Opamp(leads=True).flip().anchor("in2").at((3, 0)))
    n = d.add(elm.Dot().at((2.4, op.in1[1])))
    d.add(elm.Line().at(n.center).to(op.in1))
    d.add(elm.Line().at(n.center).down().length(0.8))
    low = d.add(elm.Dot())
    d.add(elm.Resistor().down().label("$R_g$", "bottom").length(2))
    d.add(elm.Ground())
    d.add(elm.Resistor().at(low.center).right().tox(op.out).label("$R_f$", "bottom"))
    d.add(elm.Line().up().toy(op.out))
    d.add(elm.Dot())
    d.add(elm.Line().right().length(0.8))
    d.add(elm.Dot(open=True).label("$V_o$", "right"))
    d.add(elm.Line().at(op.in2).left().length(1.8))
    d.add(elm.Dot(open=True).label("$V_i$", "left"))


@drawing("difference-output")
def difference_output(d):
    op, n = _inverting(d, "$R_1$", "$V_-$")
    d.elements.pop()  # the ground under the + input
    d.elements.pop()
    low = (n.center[0], op.in2[1] - 0.7)
    d.add(elm.Line().at(op.in2).to((op.in2[0], low[1])))
    d.add(elm.Line().to(low))
    node = d.add(elm.Dot())
    d.add(elm.Resistor().at(node.center).left().label("$R_1$", "bottom").length(2))
    d.add(elm.Dot(open=True).label("$V_+$", "left"))
    d.add(elm.Resistor().at(node.center).down().label("$R_2$", "bottom").length(1.8))
    d.add(elm.Ground())


def _three_phase(d, load):
    """Three supply terminals on the left, a star or delta of resistors on the right."""
    ends = [(2.2, 3.0), (2.2, 1.5), (2.2, 0.0)]
    for (x, y), name in zip(ends, "abc"):
        d.add(elm.Dot(open=True).at((0, y)).label(name, "left"))
        d.add(elm.Line().endpoints((0, y), (x, y)))
    load(d, ends)


@drawing("three-phase-power")
def three_phase_power(d):
    def star(d, ends):
        centre = (5.4, 1.5)
        for point in ends:
            d.add(elm.ResistorIEC().endpoints(point, centre))
        d.add(elm.Dot().at(centre).label("Z in\nstar", "right"))

    _three_phase(d, star)


@drawing("delta-power")
def delta_power(d):
    def delta(d, ends):
        d.add(elm.Resistor().endpoints((3, 3), (3, 1.5)).label("R", "bottom"))
        d.add(elm.Resistor().endpoints((3, 1.5), (3, 0)).label("R", "bottom"))
        d.add(elm.Line().endpoints((2.2, 3), (3, 3)))
        d.add(elm.Line().endpoints((2.2, 1.5), (3, 1.5)))
        d.add(elm.Line().endpoints((2.2, 0), (3, 0)))
        d.add(elm.Line().endpoints((3, 3), (4.8, 3)))
        d.add(elm.Resistor().endpoints((4.8, 3), (4.8, 0)).label("R", "bottom"))
        d.add(elm.Line().endpoints((4.8, 0), (3, 0)))

    _three_phase(d, delta)


@drawing("neutral-current")
def neutral_current(d):
    def star(d, ends):
        centre = (5.4, 1.5)
        for point, name in zip(ends, ("$I_a$", "$I_b$", "$I_c$")):
            d.add(elm.ResistorIEC().endpoints(point, centre).label(name))
        d.add(elm.Dot().at(centre))
        d.add(elm.Line().endpoints(centre, (5.4, -0.9)).color(DOT))
        d.add(elm.Line().endpoints((5.4, -0.9), (0, -0.9)).color(DOT).label("$I_N$", "bottom"))
        d.add(elm.Dot(open=True).at((0, -0.9)).label("n", "left"))

    _three_phase(d, star)


@drawing("reflected-impedance")
def reflected_impedance(d):
    t = d.add(elm.Transformer(t1=4, t2=4).label("$N_1 : N_2$"))
    d.add(elm.Line().at(t.p1).left().length(1))
    d.add(elm.Dot(open=True))
    d.add(elm.Line().at(t.p2).left().length(1))
    d.add(elm.Dot(open=True))
    d.add(elm.Line().at(t.s1).right().length(1))
    d.add(elm.Resistor().down().toy(t.s2).label("$Z_L$", "bottom"))
    d.add(elm.Line().left().tox(t.s2))
    mid = (t.p1[1] + t.p2[1]) / 2
    d.add(elm.Label().at((t.p1[0] - 1.6, mid)).label(r"$Z_{in} \rightarrow$").color(DOT))


@drawing("pf-capacitor")
def pf_capacitor(d):
    v = d.add(elm.SourceSin().up().label("230 V"))
    d.add(elm.Line().right().length(1.6))
    top = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom").color(DOT))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Line().at(top.center).right().length(2.2))
    d.add(elm.Resistor().down().label("R", "bottom").length(1.2))
    d.add(elm.Inductor2().down().label("L", "bottom").length(1.2))
    d.add(elm.Line().left().length(2.2))


def _switch(d):
    return d.add(elm.Switch().right().label("D"))


@drawing("buck-output")
def buck_output(d):
    v = d.add(elm.SourceV().up().label("$V_i$"))
    _switch(d)
    sw = d.add(elm.Dot())
    d.add(elm.Inductor2().right().label("L"))
    out = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Diode().at((sw.center[0], v.start[1])).up().toy(sw.center).label("$V_d$"))
    d.add(elm.Line().at(out.center).right().length(1.3))
    d.add(elm.Resistor().down().label("R", "bottom"))
    d.add(elm.Line().left().length(1.3))
    d.add(elm.Ground().at(v.start))


@drawing("buck-ripple")
def buck_ripple(d):
    buck_output(d)
    next(e for e in d.elements if isinstance(e, elm.Inductor2)).color(DOT)


@drawing("boost-output")
def boost_output(d):
    v = d.add(elm.SourceV().up().label("$V_i$"))
    d.add(elm.Resistor().right().label("$r_L$").color(DOT).length(2))
    d.add(elm.Inductor2().right().label("L").length(2))
    sw = d.add(elm.Dot())
    d.add(elm.Diode().right().length(1.8))
    out = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Switch().at(sw.center).down().toy(v.start).label("D", "bottom"))
    d.add(elm.Line().at(out.center).right().length(1.3))
    d.add(elm.Resistor().down().label("R", "bottom"))
    d.add(elm.Line().left().length(1.3))
    d.add(elm.Ground().at(v.start))


@drawing("rectifier-ripple")
def rectifier_ripple(d):
    v = d.add(elm.SourceSin().up().label("bridge\noutput"))
    d.add(elm.Diode().right())
    top = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom").color(DOT))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Line().at(top.center).right().length(2))
    d.add(elm.SourceI().down().label("I", "bottom"))
    d.add(elm.Line().left().length(2))
    d.add(elm.Ground().at(v.start))


@drawing("pwm-dac-ripple")
def pwm_dac_ripple(d):
    v = d.add(elm.SourcePulse().up().label("PWM"))
    d.add(elm.Resistor().right().label("R"))
    node = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom"))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))
    d.add(elm.Line().right().at(node.center).length(1))
    d.add(elm.Dot(open=True).label("analog\nout", "right"))


def _wave(ax, xs, ys, **style):
    ax.plot(xs, ys, color=style.pop("color", INK), lw=style.pop("lw", 1.4), **style)


@drawing("alias-frequency")
@plain
def alias_frequency(ax):
    t = [k / 600 for k in range(601)]
    _wave(ax, t, [math.cos(2 * math.pi * 9 * x) for x in t], color=MUTED, lw=1)
    _wave(ax, t, [math.cos(2 * math.pi * 1 * x) for x in t], color=LINE, lw=2)
    s = [k / 10 for k in range(11)]
    ax.plot(s, [math.cos(2 * math.pi * 9 * x) for x in s], "o", color=DOT, ms=7)
    ax.text(0.5, -1.45, "9 Hz sampled at 10 Hz\nlooks like 1 Hz", ha="center", va="top",
            color=INK, fontsize=10)
    ax.set_ylim(-2.3, 1.6)


@drawing("adc-snr")
@plain
def adc_snr(ax):
    t = [k / 600 for k in range(601)]
    y = [math.sin(2 * math.pi * x) for x in t]
    _wave(ax, t, y, color=MUTED, lw=1)
    _wave(ax, t, [(min(7, int((v + 1) * 4)) + 0.5) / 4 - 1 for v in y], color=LINE,
          lw=2)
    ax.text(0.5, -1.35, "3 bit: 8 steps", ha="center", va="top", color=INK, fontsize=10)
    ax.set_ylim(-2.0, 1.4)


@drawing("ktc-noise")
def ktc_noise(d):
    start = d.add(elm.Ground().at((0, -2.4)))
    d.add(elm.Line().at(start.start).up().length(2.4))
    d.add(elm.Resistor().right().label("R: any value").color(DOT).length(3))
    node = d.add(elm.Dot())
    d.add(elm.Capacitor().down().label("C", "bottom").length(2.4))
    d.add(elm.Ground())
    d.add(elm.Line().at(node.center).right().length(1))
    d.add(elm.Dot(open=True).label("$v_n$", "right"))


@drawing("skin-depth")
@plain
def skin_depth(ax):
    from matplotlib.patches import Circle

    radius = 1.0
    for k in range(60, 0, -1):
        r = radius * k / 60
        level = math.exp(-(radius - r) / 0.22)
        ax.add_patch(Circle((0, 0), r, color=DOT, alpha=1.0, lw=0))
        ax.add_patch(Circle((0, 0), r, color="#14161a", alpha=1 - level, lw=0))
    ax.add_patch(Circle((0, 0), radius, fill=False, color=INK, lw=1.4))
    ax.annotate("", (-1, 0), (-0.78, 0), arrowprops={"arrowstyle": "<->", "color": INK})
    ax.text(-0.72, 0, r"$\delta$", color=INK, va="center", fontsize=14)
    ax.text(0, -1.3, "current crowds into\nthe outer layer", ha="center", va="top",
            color=INK, fontsize=10)
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-2.0, 1.2)
    ax.set_aspect("equal", adjustable="datalim")


@drawing("vswr")
def vswr(d):
    v = d.add(elm.SourceSin().up())
    d.add(elm.Resistor().right().label("50"))
    d.add(elm.Coax(length=3.4).right().label("$Z_0 = 50$"))
    d.add(elm.Resistor().down().toy(v.start).label("$Z_L$", "bottom").color(DOT))
    d.add(elm.Line().left().tox(v.start))
    d.add(elm.Ground().at(v.start))
