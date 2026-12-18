# BENCH-01 interface register

One Core A1 with its LevelCard, one VU B and one Power A1 are **separate bench
articles**. The [rack fixture](../boards/interconnect/README.md) is independent.
All are on hold. [Port assignments](ports.csv) are given by connector pin number,
not by wire color. Check the mating view on the actual housing, label both ends
with module, function and pin 1, and verify with a meter before connection.

## Fixed tap

Use only one high-impedance VU receiver. Keep Core's SOURCE and FIXED plugs
distinct and labeled. XHP-3 on Core J3 uses left, return and right in that order.
Use two shielded pairs up to 200 mm. Splice the two returns to one short
24 AWG pigtail at the source with an insulated, strain-relieved joint. One
conductor per crimp. Verify continuity to J2.2 and J3.2 separately before
terminating the VU end. Check all four conductors for <1 Ω end to end and
unrelated pairs for >10 MΩ in the detached harness, including each shield to
its signal. Never use the frame as a signal return. The split and cable assembly
need qualified wire, splice and retention records before use.

After a separate powered-test decision, use a DC-free source, ≤100 Ω external
impedance and ≤2 Vrms. Keep muted with either receiver off. The passive tap
remains connected with Core off. Do not attach multiple inputs, headphones,
speakers or an amplifier. Remove signal before loss of either rail. Prove that
the common signal reference does not carry supply return current through the
fixtures or grounded instruments. Use the [VU procedure](../boards/VU/README.md)
with 649 Ω dummy loads only. Observe the 20 µA stop on quiet transitions.

The [AC deck](response.cir) includes the full-volume 10 kΩ control, Core's
10 kΩ, 2.2 µF and 22 kΩ branch to an AC-stiff bias, the 100 Ω fixed tap and
the VU's 2.2 kΩ, 470 nF and 47 kΩ input. At 1 kHz this gives about 6.60 kΩ
loading at the source terminal. For a 100 Ω external source, the predicted
tap is −0.148 dB and the receiver node −0.546 dB relative to the unloaded
source. Both fall short of unity. Calibrate at the actual VU input. This
model omits noise, nonlinearities, ground currents, bandwidth of active
stages, source overload and powered-off protection.

## Distribution design budget

The [system contract](../system.json) distinguishes branch allocations from
individual test limits. The [Power board sensitivity](../boards/Power/checks/sweep.txt)
at 11.40 V predicts only 11.112 V at J2 before cabling. Core requires at least
11.40 V at its input. A generic 12 V ±5% source cannot guarantee that.

For a future shared supply the proposed window at the **Power J1 pads** is
12.10–12.45 V under line, load, lead and transient variation in normal
operation. Require ≤0.40 V total board drop and ≤0.20 V downstream round-trip
drop including all contacts, protection and returns. The arithmetic floor is
11.50 V, with 0.10 V reserve to 11.40. The no-load ceiling leaves 0.15 V to
12.60. Startup and shutdown pass through lower voltages and require independent
muting and supervision. The isolated regulated supply, transient response
and protection circuit have yet to be selected and tested.

| Port | Planned load | Allocation | Maximum downstream loop resistance at allocation | Modeled receiver at 12.10 V |
| --- | --- | --- | --- | --- |
| J2 | Core | 350 mA | 571 mΩ | 11.612 V |
| J3 | VU | 200 mA | 1,000 mΩ | 11.625 V |
| J4 | Spectrum | 350 mA | 571 mΩ | 11.601 V |
| J5 | Scope | 350 mA | 571 mΩ | 11.597 V |
| J6 | Player | 650 mA | 307 mΩ | 11.571 V |
| J7 | Amp | 1,600 mA | 125 mΩ | 11.589 V |

The [remote deck](remote.cir) derives from Power's actual routed loss model and
uses the full 0.20 V round-trip allocation on each simultaneously loaded branch.
The [eight DC points](remote.txt) predict 3.514 A including indicators and up
to 0.494 W for Q1. The chosen resistance assumptions do not establish the
worst case. Do not infer that a PCB bridge, connector or converter meets it.
For example, at 35 µm copper and assumed resistivity 0.01724 Ω·mm²/m, two
220 mm straight rails of 1.6 and 1.2 mm already total about 79 mΩ before
temperature, ends, contacts and protection. J7 would have under 46 mΩ left.

## Fault containment

Keep the wiring for the two blocked DC branches physically absent. Use a
single protected, isolated current-limited fixture per powered trial only
after review. No parallel adapters or live mating. Power's fuses cannot
enforce Core's 350 mA or VU's 50 mA maximum. Core's initial limit is 100 mA.
VU requires a controlled rise and fall of at most 4 V/s. A hard start
exceeded the modeled quiet-transition limit. A [TPS2660](https://www.ti.com/product/TPS2660)
has a published 100 mA minimum setting and cannot implement this VU limit.
Do not fit it as a universal cutout. Require independent timed hardware
shutdown, rail discharge and anti-backfeed proof before integrated work.
Validate interruption for a failed output and failed ground with protected
dummy loads only. No mains enters the stack.

## Reproduce

Use ngspice 45.2 and Python in a disposable checkout. From this directory run
`python3 derive.py` followed by `ngspice -b remote.cir` and
`ngspice -b response.cir`. Strip trailing spaces from its text tables.
Run `python3 -m unittest discover -s hardware/integration` from the project
root. Tests verify port identity, voltage margin and all 401 complex impedance
predictions against the [simulated response](response.txt).
