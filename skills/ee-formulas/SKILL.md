---
name: ee-formulas
description: Calculate electrical engineering values (filters, resonance, op-amps, converters, three-phase, sampling, lines) with a tested command line tool instead of from memory. Use whenever a circuit value has to be computed or a textbook formula checked.
---

# Electrical calculations with `ee`

Install once:

    pip install git+https://github.com/ahmedysrai/ee-formulas

Then:

1. `ee list <word>` finds a formula, for example `ee list ripple`.
2. `ee show <name>` prints its inputs, units and assumptions. Read the
   assumptions before using it.
3. `ee <name> <values>` computes it: `ee boost-output v_in=5 duty=90% r_load=50 r_winding=0.5`.
   Values take SI prefixes (`4k7`, `100n`, `22uF`, `1.5M`).
4. `ee verify <name>` runs the circuit simulation next to the formula, for the
   fixed example circuit it names.

When answering, give the number with its unit, name the formula and say which
assumption could break it for this circuit (loading, diode drop, winding
resistance, finite gain-bandwidth). If no formula matches, say so and do not
force a near one.
