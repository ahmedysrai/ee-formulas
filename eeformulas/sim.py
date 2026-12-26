"""A small circuit simulator, used to check the formulas against something else.

Modified nodal analysis with DC, AC and transient solutions. It knows
resistors, capacitors, inductors (with coupling), sources, diodes, switches and
controlled sources. Plain Python: the circuits here have a handful of nodes.

Sign convention: the current of a two-terminal part is positive when it flows
from its first node to its second, through the part. A source delivering power
therefore reports a negative current.
"""

import cmath
import math

GROUND = "0"
THERMAL_VOLTAGE = 0.025852  # kT/q at 300 K
GMIN = 1e-12


class Part:
    def __init__(self, kind, a, b, **values):
        self.kind, self.a, self.b = kind, a, b
        self.__dict__.update(values)


class Circuit:
    def __init__(self):
        self.parts = []
        self.couplings = []  # (inductor, inductor, mutual inductance)

    def _add(self, kind, a, b, **values):
        part = Part(kind, a, b, **values)
        self.parts.append(part)
        return part

    def resistor(self, a, b, ohms):
        return self._add("R", a, b, value=ohms)

    def capacitor(self, a, b, farads, volts=0.0):
        return self._add("C", a, b, value=farads, start=volts)

    def inductor(self, a, b, henries, amps=0.0):
        return self._add("L", a, b, value=henries, start=amps)

    def couple(self, first, second, k):
        self.couplings.append((first, second, k * math.sqrt(first.value * second.value)))

    def voltage(self, plus, minus, value):
        """A voltage source: a number, a complex phasor (AC) or a function of time."""
        return self._add("V", plus, minus, value=value)

    def current(self, a, b, value):
        """A current source driving current from a, through itself, into b."""
        return self._add("I", a, b, value=value)

    def diode(self, anode, cathode, drop=0.0, on_ohms=1e-3):
        """An ideal switch-like diode with an optional fixed forward drop."""
        return self._add("D", anode, cathode, drop=drop, on_ohms=on_ohms)

    def junction(self, anode, cathode, i_sat=1e-14, ideality=1.0):
        """An exponential (Shockley) diode, such as an LED."""
        return self._add("J", anode, cathode, i_sat=i_sat, vt=ideality * THERMAL_VOLTAGE)

    def switch(self, a, b, closed, on_ohms=1e-3, off_ohms=1e9):
        """A switch driven by closed(t, volts), where volts are the last solution."""
        return self._add("S", a, b, closed=closed, on_ohms=on_ohms, off_ohms=off_ohms)

    def vcvs(self, plus, minus, sense_plus, sense_minus, gain):
        return self._add("E", plus, minus, sp=sense_plus, sm=sense_minus, gain=gain)

    def vccs(self, a, b, sense_plus, sense_minus, gm):
        return self._add("G", a, b, sp=sense_plus, sm=sense_minus, gain=gm)

    def opamp(self, plus, minus, out, gain=1e6, gbw=None):
        """An op-amp with finite gain and, if gbw is given, a single pole."""
        if gbw is None:
            return self.vcvs(out, GROUND, plus, minus, gain)
        inner = f"{out}__pole"
        self.vccs(GROUND, inner, plus, minus, 1.0)
        self.resistor(inner, GROUND, gain)
        self.capacitor(inner, GROUND, 1 / (2 * math.pi * gbw))
        return self.vcvs(out, GROUND, inner, GROUND, 1.0)

    def _layout(self):
        nodes, branches = {}, {}
        for p in self.parts:
            for n in (p.a, p.b, getattr(p, "sp", GROUND), getattr(p, "sm", GROUND)):
                if n != GROUND:
                    nodes.setdefault(n, len(nodes))
        for p in self.parts:
            if p.kind in ("V", "E", "L"):
                branches[p] = len(nodes) + len(branches)
        return nodes, branches

    def dc(self):
        """Operating point with capacitors open and inductors shorted."""
        return _Solver(self).solve("dc", t=0.0)

    def ac(self, freq):
        """Phasor solution at one frequency in Hz."""
        return _Solver(self).solve("ac", w=2 * math.pi * freq)

    def transient(self, t_stop, dt, skip=0.0):
        """Step from the initial conditions to t_stop, keeping results after skip."""
        solver = _Solver(self)
        trace = Trace(solver)
        state = {p: (0.0, p.start) for p in self.parts if p.kind == "L"}  # (v, i)
        state.update({p: (p.start, 0.0) for p in self.parts if p.kind == "C"})
        volts = {n: 0.0 for n in solver.nodes}
        volts[GROUND] = 0.0
        last_switches = None
        for step in range(1, round(t_stop / dt) + 1):
            t = step * dt
            switches = tuple(bool(p.closed(t, volts)) for p in solver.switches)
            # The trapezoidal rule rings after a sudden change, so take one
            # backward Euler step whenever a switch or diode flips.
            method = "trap" if step > 1 and switches == last_switches else "euler"
            diodes = solver.diode_states
            sol = solver.solve(method, t=t, dt=dt, state=state, switches=switches)
            if method == "trap" and solver.diode_states != diodes:
                solver.diode_states = diodes
                sol = solver.solve("euler", t=t, dt=dt, state=state, switches=switches)
                method = "euler"
            last_switches = switches
            volts = sol.volts
            for p, (v_old, i_old) in list(state.items()):
                v = volts[p.a] - volts[p.b]
                if p.kind == "L":
                    i = sol.current(p)
                elif method == "trap":
                    i = 2 * p.value / dt * (v - v_old) - i_old
                else:
                    i = p.value / dt * (v - v_old)
                state[p] = (v, i)
            if t > skip:
                trace.t.append(t)
                trace.samples.append(sol)
        return trace


class Solution:
    def __init__(self, solver, x, volts, currents):
        self.solver, self.x, self.volts, self._currents = solver, x, volts, currents

    def v(self, plus, minus=GROUND):
        return self.volts[plus] - self.volts[minus]

    def current(self, part):
        if part in self.solver.branches:
            return self.x[self.solver.branches[part]]
        if part.kind == "R":
            return self.v(part.a, part.b) / part.value
        return self._currents[part]


class Trace:
    def __init__(self, solver):
        self.solver, self.t, self.samples = solver, [], []

    def v(self, plus, minus=GROUND):
        return [s.volts[plus] - s.volts[minus] for s in self.samples]

    def i(self, part):
        return [s.current(part) for s in self.samples]


class _Solver:
    def __init__(self, circuit):
        self.circuit = circuit
        self.nodes, self.branches = circuit._layout()
        self.size = len(self.nodes) + len(self.branches)
        self.switches = [p for p in circuit.parts if p.kind == "S"]
        self.diodes = [p for p in circuit.parts if p.kind == "D"]
        self.junctions = [p for p in circuit.parts if p.kind == "J"]
        self.diode_states = (False,) * len(self.diodes)
        self.junction_volts = {p: 0.6 for p in self.junctions}
        self.cache = {}

    def solve(self, mode, t=0.0, w=0.0, dt=0.0, state=None, switches=None):
        if mode == "ac" and (self.diodes or self.junctions or self.switches):
            raise ValueError("AC analysis needs a linear circuit")
        if switches is None:
            switches = tuple(bool(p.closed(t, {})) for p in self.switches)
        on = self.diode_states
        for _ in range(200):
            x, settled = self._linear(mode, t, w, dt, state, switches, on)
            volts = {n: x[i] for n, i in self.nodes.items()}
            volts[GROUND] = 0.0
            flipped = self._diode_check(volts, on)
            if flipped == on and settled:
                break
            on = flipped
        else:
            raise ArithmeticError("diodes did not settle")
        self.diode_states = on
        return Solution(self, x, volts, self._currents(volts, on, switches))

    def _diode_check(self, volts, on):
        """Turn diodes on or off until their voltage and current agree."""
        result = list(on)
        for k, p in enumerate(self.diodes):
            v = volts[p.a] - volts[p.b]
            result[k] = v > p.drop
        return tuple(result)

    def _currents(self, volts, on, switches):
        out = {}
        for p, is_on in zip(self.diodes, on):
            v = volts[p.a] - volts[p.b]
            out[p] = (v - p.drop) / p.on_ohms if is_on else v * GMIN
        for p, closed in zip(self.switches, switches):
            out[p] = (volts[p.a] - volts[p.b]) / (p.on_ohms if closed else p.off_ohms)
        for p in self.junctions:
            out[p] = p.i_sat * math.expm1(min((volts[p.a] - volts[p.b]) / p.vt, 80))
        return out

    def _linear(self, mode, t, w, dt, state, switches, on):
        """Solve one linearised system. Returns (x, junctions converged)."""
        key = (mode, w, dt, switches, on)
        cached = None if self.junctions else self.cache.get(key)
        matrix = None if cached else [[0j if mode == "ac" else 0.0] * self.size
                                      for _ in range(self.size)]
        rhs = [0j if mode == "ac" else 0.0] * self.size
        nodes = self.nodes

        def add(row, col, value):
            if matrix is not None and row is not None and col is not None:
                matrix[row][col] += value

        def conductance(a, b, g):
            add(a, a, g)
            add(b, b, g)
            add(a, b, -g)
            add(b, a, -g)

        def inject(a, b, amps):
            """A source pushing current out of node a and into node b."""
            if a is not None:
                rhs[a] -= amps
            if b is not None:
                rhs[b] += amps

        diode_on = dict(zip(self.diodes, on))
        closed = dict(zip(self.switches, switches))
        for i in nodes.values():
            add(i, i, GMIN)
        for p in self.circuit.parts:
            a, b = nodes.get(p.a), nodes.get(p.b)
            k = self.branches.get(p)
            if k is not None:  # KCL entries for the unknown branch current
                add(a, k, 1)
                add(b, k, -1)
                add(k, a, 1)
                add(k, b, -1)
            if p.kind == "R":
                conductance(a, b, 1 / p.value)
            elif p.kind == "C":
                if mode == "ac":
                    conductance(a, b, 1j * w * p.value)
                elif mode != "dc":
                    v_old, i_old = state[p]
                    g = (2 if mode == "trap" else 1) * p.value / dt
                    conductance(a, b, g)
                    inject(b, a, g * v_old + (i_old if mode == "trap" else 0.0))
            elif p.kind == "L":
                self._inductor(p, k, mode, w, dt, state, add, rhs)
            elif p.kind == "V":
                value = p.value
                if callable(value):
                    value = value(t)
                rhs[k] += value
            elif p.kind == "I":
                inject(a, b, p.value(t) if callable(p.value) else p.value)
            elif p.kind == "E":
                add(k, nodes.get(p.sp), -p.gain)
                add(k, nodes.get(p.sm), p.gain)
            elif p.kind == "G":
                for row, sign in ((a, 1), (b, -1)):
                    add(row, nodes.get(p.sp), sign * p.gain)
                    add(row, nodes.get(p.sm), -sign * p.gain)
            elif p.kind == "D":
                if diode_on[p]:
                    conductance(a, b, 1 / p.on_ohms)
                    inject(b, a, p.drop / p.on_ohms)
                else:
                    conductance(a, b, GMIN)
            elif p.kind == "S":
                conductance(a, b, 1 / (p.on_ohms if closed[p] else p.off_ohms))
            elif p.kind == "J":
                v = self.junction_volts[p]
                e = math.exp(min(v / p.vt, 80))
                g = p.i_sat / p.vt * e + GMIN
                conductance(a, b, g)
                inject(a, b, p.i_sat * (e - 1) - g * v)

        if cached is None:
            cached = _factor(matrix)
            if not self.junctions:
                self.cache[key] = cached
        x = _substitute(cached, rhs)

        settled = True
        for p in self.junctions:
            v_new = (x[nodes[p.a]] if p.a in nodes else 0.0) - (
                x[nodes[p.b]] if p.b in nodes else 0.0)
            v_old = self.junction_volts[p]
            v_next = _limit(v_new, v_old, p)
            settled &= abs(v_next - v_old) < 1e-9
            self.junction_volts[p] = v_next
        return x, settled

    def _inductor(self, p, k, mode, w, dt, state, add, rhs):
        mutual = [(b if a is p else a, m) for a, b, m in self.circuit.couplings if p in (a, b)]
        if mode == "dc":
            return
        if mode == "ac":
            add(k, k, -1j * w * p.value)
            for other, m in mutual:
                add(k, self.branches[other], -1j * w * m)
            return
        scale = (2 if mode == "trap" else 1) / dt
        v_old, i_old = state[p]
        add(k, k, -scale * p.value)
        rhs[k] -= scale * p.value * i_old + (v_old if mode == "trap" else 0.0)
        for other, m in mutual:
            add(k, self.branches[other], -scale * m)
            rhs[k] -= scale * m * state[other][1]


def _limit(v_new, v_old, p):
    """Keep Newton steps on an exponential diode from overshooting."""
    v_crit = p.vt * math.log(p.vt / (math.sqrt(2) * p.i_sat))
    if v_new > v_crit and abs(v_new - v_old) > 2 * p.vt:
        step = 1 + (v_new - v_old) / p.vt
        return v_old + p.vt * math.log(step) if step > 0 else v_crit
    return v_new


def _factor(matrix):
    """LU decomposition with partial pivoting, in place."""
    n = len(matrix)
    order = list(range(n))
    for col in range(n):
        pivot = max(range(col, n), key=lambda r: abs(matrix[r][col]))
        if matrix[pivot][col] == 0:
            raise ArithmeticError("singular circuit: is a node floating or a source shorted?")
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        order[col], order[pivot] = order[pivot], order[col]
        head = matrix[col]
        for r in range(col + 1, n):
            row = matrix[r]
            if row[col]:
                factor = row[col] / head[col]
                row[col] = factor
                for c in range(col + 1, n):
                    row[c] -= factor * head[c]
    return matrix, order


def _substitute(lu, rhs):
    matrix, order = lu
    x = [rhs[i] for i in order]
    n = len(x)
    for r in range(1, n):
        row = matrix[r]
        for c in range(r):
            if row[c]:
                x[r] -= row[c] * x[c]
    for r in range(n - 1, -1, -1):
        row = matrix[r]
        for c in range(r + 1, n):
            if row[c]:
                x[r] -= row[c] * x[c]
        x[r] /= row[r]
    return x


def magnitude_db(z):
    return 20 * math.log10(abs(z))


def phase_degrees(z):
    return math.degrees(cmath.phase(z))
