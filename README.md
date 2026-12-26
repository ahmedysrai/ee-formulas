# ee-formulas

**40 electrical engineering formulas, each raced against a simulation. The picture shows who won.**

[![tests](https://github.com/ahmedysrai/ee-formulas/actions/workflows/tests.yml/badge.svg)](https://github.com/ahmedysrai/ee-formulas/actions/workflows/tests.yml)

![Formula lines in blue with simulation results landing on them as orange dots](docs/img/demo.gif)

```
$ uvx --from git+https://github.com/ahmedysrai/ee-formulas ee boost-output 5 90% 50 0.5

Boost converter output: 25 V
  from v_in=5 V  duty=0.9  r_load=50 ohm  r_winding=500 mohm
```

Or `pip install git+https://github.com/ahmedysrai/ee-formulas` and type `ee`. It needs Python 3.10 or newer and nothing else.

## Six shortcuts that lose

| Shortcut | The circuit | Shortcut says | Simulator says |
|---|---|---|---|
| Boost output is `Vin / (1 - D)` | 5 V in, 95% duty, 0.5 ohm winding, 50 ohm load | 100 V | [20 V](#power-converters) |
| Amplifier bandwidth is `GBW / gain` | 1 MHz op-amp, inverting gain of -1 | 1 MHz | [500 kHz](#op-amps) |
| A divider gives `Vin / 2` | 10 V, two 10 kohm, 1 kohm load | 5 V | [0.83 V](#dc-circuits) |
| PWM acts like its average | 10 V pulses at 10% duty, heating a resistor | 1 V | [3.16 V](#ac-and-resonance) |
| Two RC filters multiply | 10 kohm and 100 nF, twice, no buffer | -3 dB at 102 Hz | [59.6 Hz](#filters) |
| Ripple is `I / (2 f C)` | 0.5 A, 1000 uF, 50 Hz full wave | 5 V | [3.8 V](#power-converters) |

The last one is a textbook approximation that errs on the safe side. The first five give the wrong answer for the circuit as drawn.

## All 40 on one sheet

![All forty formulas on one page, each with its plot](docs/img/sheet.png)

## Every formula, with its circuit

Open a chapter to see its cards, each with the simulated circuit, the formula as a line and the simulation as dots.

### DC circuits

<details>
<summary>5 formulas: Resistors in parallel, Voltage divider with a load, Current divider, Power into a load, Delta to star</summary>

![Resistors in parallel](docs/img/parallel.png)

`ee show parallel`

![Voltage divider with a load](docs/img/voltage-divider.png)

`ee show voltage-divider`

![Current divider](docs/img/current-divider.png)

`ee show current-divider`

![Power into a load](docs/img/load-power.png)

`ee show load-power`

![Delta to star](docs/img/delta-to-star.png)

`ee show delta-to-star`

</details>

### Charging and ringing

<details>
<summary>5 formulas: Capacitor charging, Inductor current rise, Heat lost charging a capacitor, 555 astable frequency, Step response overshoot</summary>

![Capacitor charging](docs/img/rc-charge.png)

`ee show rc-charge`

![Inductor current rise](docs/img/rl-current.png)

`ee show rl-current`

![Heat lost charging a capacitor](docs/img/charging-loss.png)

`ee show charging-loss`

![555 astable frequency](docs/img/astable-555.png)

`ee show astable-555`

![Step response overshoot](docs/img/rlc-overshoot.png)

`ee show rlc-overshoot`

</details>

### AC and resonance

<details>
<summary>5 formulas: Capacitive reactance, Series RLC impedance, RMS of a PWM signal, LC resonance, Series RLC bandwidth</summary>

![Capacitive reactance](docs/img/reactance.png)

`ee show reactance`

![Series RLC impedance](docs/img/series-impedance.png)

`ee show series-impedance`

![RMS of a PWM signal](docs/img/pwm-rms.png)

`ee show pwm-rms`

![LC resonance](docs/img/resonant-frequency.png)

`ee show resonant-frequency`

![Series RLC bandwidth](docs/img/rlc-bandwidth.png)

`ee show rlc-bandwidth`

</details>

### Filters

<details>
<summary>5 formulas: RC low-pass cutoff, RC high-pass cutoff, Two RC stages in a row, Sallen-Key low-pass, Twin-T notch</summary>

![RC low-pass cutoff](docs/img/rc-lowpass.png)

`ee show rc-lowpass`

![RC high-pass cutoff](docs/img/rc-highpass.png)

`ee show rc-highpass`

![Two RC stages in a row](docs/img/two-rc-cutoff.png)

`ee show two-rc-cutoff`

![Sallen-Key low-pass](docs/img/sallen-key.png)

`ee show sallen-key`

![Twin-T notch](docs/img/twin-t.png)

`ee show twin-t`

</details>

### Op-amps

<details>
<summary>5 formulas: Inverting amplifier, Non-inverting amplifier, Summing amplifier, Difference amplifier, Bandwidth of an inverting amplifier</summary>

![Inverting amplifier](docs/img/inverting-gain.png)

`ee show inverting-gain`

![Non-inverting amplifier](docs/img/noninverting-gain.png)

`ee show noninverting-gain`

![Summing amplifier](docs/img/summing-output.png)

`ee show summing-output`

![Difference amplifier](docs/img/difference-output.png)

`ee show difference-output`

![Bandwidth of an inverting amplifier](docs/img/opamp-bandwidth.png)

`ee show opamp-bandwidth`

</details>

### Mains and three phase

<details>
<summary>5 formulas: Three-phase power, Power of a delta load, Neutral current, Impedance through a transformer, Power factor correction</summary>

![Three-phase power](docs/img/three-phase-power.png)

`ee show three-phase-power`

![Power of a delta load](docs/img/delta-power.png)

`ee show delta-power`

![Neutral current](docs/img/neutral-current.png)

`ee show neutral-current`

![Impedance through a transformer](docs/img/reflected-impedance.png)

`ee show reflected-impedance`

![Power factor correction](docs/img/pf-capacitor.png)

`ee show pf-capacitor`

</details>

### Power converters

<details>
<summary>5 formulas: Buck converter output, Buck inductor ripple, Boost converter output, Rectifier ripple, Ripple of filtered PWM</summary>

![Buck converter output](docs/img/buck-output.png)

`ee show buck-output`

![Buck inductor ripple](docs/img/buck-ripple.png)

`ee show buck-ripple`

![Boost converter output](docs/img/boost-output.png)

`ee show boost-output`

![Rectifier ripple](docs/img/rectifier-ripple.png)

`ee show rectifier-ripple`

![Ripple of filtered PWM](docs/img/pwm-dac-ripple.png)

`ee show pwm-dac-ripple`

</details>

### Sampling, noise and lines

<details>
<summary>5 formulas: Alias frequency, Ideal ADC signal to noise, Sampled noise on a capacitor, Skin depth, Standing wave ratio</summary>

![Alias frequency](docs/img/alias-frequency.png)

`ee show alias-frequency`

![Ideal ADC signal to noise](docs/img/adc-snr.png)

`ee show adc-snr`

![Sampled noise on a capacitor](docs/img/ktc-noise.png)

`ee show ktc-noise`

![Skin depth](docs/img/skin-depth.png)

`ee show skin-depth`

![Standing wave ratio](docs/img/vswr.png)

`ee show vswr`

</details>

## Use it

```
ee                                  list everything
ee rc-lowpass 10k 100n              RC low-pass cutoff: 159.2 Hz
ee resonant-frequency l=10uH c=4n7  values in any order when you name them
ee show two-rc-cutoff               equation, inputs and assumptions
ee verify rectifier-ripple          formula and simulation side by side
ee verify                           all 40
```

In Python:

```python
from eeformulas.filters import rc_lowpass
from eeformulas.converters import boost_output

rc_lowpass(10e3, 100e-9)          # 159.15 Hz
boost_output(5, 0.9, 50, 0.5)     # 25.0 V
```

## For coding agents

[`skills/ee-formulas`](skills/ee-formulas/SKILL.md) is a skill file that tells a coding agent to run `ee` instead of doing circuit arithmetic from memory, and to say which assumption could break the answer. Copy the folder into your agent's skills directory.

## How the race works

Each formula has a check in [`eeformulas/checks`](eeformulas/checks). Nearly every check builds the circuit and measures the same quantity without using the formula:

```python
# two RC stages with no buffer, then find where the gain is 3 dB down
def _two_stages(circuit):
    circuit.resistor("in", "mid", R)
    circuit.capacitor("mid", GROUND, C)
    circuit.resistor("mid", "out", R)
    circuit.capacitor("out", GROUND, C)
```

The simulator is [`eeformulas/sim.py`](eeformulas/sim.py), written for this repo: DC, AC and time-stepping analysis with diodes, switches, op-amps and coupled coils. Two checks are numerical experiments with no circuit: the alias frequency comes from a Fourier transform of real samples, and the ADC noise from quantising a sine. The tests run every check, and the pictures are drawn from the same code.

A match means the formula is right for the circuit in the drawing, with those parts. The parts are ideal unless the card says otherwise, so a real board adds tolerance, parasitics and temperature on top. [HOW_IT_WORKS.md](HOW_IT_WORKS.md) has the details.

## Add a formula

1. Write the function in `eeformulas/<chapter>.py` with `@formula(...)`.
2. Write its check in `eeformulas/checks/<chapter>.py`. Do not call the formula inside `measure`.
3. Draw the circuit in `pictures/schematics.py`.

Then:

```
pip install -e ".[dev,pictures]"
pytest
python -m pictures.make <name>
```

A formula that a simulation can prove wrong is the most welcome kind.

## Licence

MIT
