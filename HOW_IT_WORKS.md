# How this works

## The idea

A formula typed into code is easy to get wrong in a way that a unit test misses, because the test is usually the same formula typed again. Here each formula is compared with a number that was obtained without it: a circuit is built and solved, or a signal is generated and measured. The sweep, the tolerance and the drawing data live in one place, `eeformulas/checks`.

## The simulator

`sim.py` uses modified nodal analysis. The unknowns are the node voltages and the currents through voltage sources, inductors and controlled voltage sources.

- DC leaves capacitors out and treats inductors as shorts.
- AC solves the same matrix with complex admittances.
- Time stepping uses the trapezoidal rule. After a switch or diode changes state it takes one backward Euler step, because the trapezoidal rule rings after a jump.
- Switch-like diodes are turned on or off until voltage and current agree. Exponential diodes use Newton iteration with a step limit.
- The matrix is factored once per switch state and reused, which is what keeps the converter sweeps fast in plain Python.

It is tested on its own in `tests/test_sim.py` against closed-form answers.

## How close is close

Most checks must agree within 0.5%. The wider ones are:

| Check | Allowed | Why |
|---|---|---|
| Buck ripple, boost output, PWM ripple | 2% | the formula assumes small ripple and time is stepped |
| 555, op-amp bandwidth, skin depth, VSWR | 1% | step or slice size, finite open-loop gain |
| ADC signal to noise | 1 dB | the 6.02 N + 1.76 rule is statistical and is 1 dB off at 2 bits |
| Rectifier ripple | 60% to 100% of the formula | `I / (2 f C)` assumes the capacitor discharges for the whole half cycle |

A card may only draw a "wrong shortcut" line if a test confirms that the shortcut is more than 20% off somewhere in the sweep.

## Choices that could have gone another way

- The formulas have no dependencies, so `pip install` is quick and an agent can use it anywhere. matplotlib and schemdraw are only needed to redraw the pictures.
- I wrote a small simulator instead of calling SPICE. It keeps the install to one command, and it is short enough to read. The cost is that it knows only ideal and very simple parts.
- Values are SI floats. The command line reads `4k7`, `100n` and `40%`.

## Limits

- The project is simulation based. A match shows the algebra fits the drawn circuit with ideal parts.
- Converter formulas assume continuous conduction. Nothing warns you if your light load leaves that region.
- Three-phase formulas assume sine waves. Harmonics add to the neutral current and the formula does not see them.
- The 555 check models the chip as two thresholds and a switch.
