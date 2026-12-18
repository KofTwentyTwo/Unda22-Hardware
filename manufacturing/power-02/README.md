# POWER-02 · A second disconnect for the amplifier

**Engineering hold — reject P2 for fabrication, power or release.** An internal
short exceeds switch and driver limits. Some ordinary load changes trip the
supply. The controls can accept an early press or lose lockout. Leave
[Power A1](../../hardware/boards/Power/README.md) J7 empty and keep the
[bridge fixtures](../power-path/README.md) isolated. No prototype exists.

[KiCad study](circuit/README.md) · [Candidate BOM](circuit/BOM.csv) ·
[Detection](controls/README.md) · [Winding selection](magnetics/README.md) ·
[Transients](simulation/README.md) · [Amp demand](demand/README.md) ·
[Review record](review.md)

## A first purchase must work alone

Power is optional DC distribution. A future standalone Amp needs stereo
line inputs, a local level control and mute, and a protected DC input.
An isolated external supply would feed a keyed standalone insert. A docked
unit would exchange that insert for a dedicated supply and return from Power.
Make the two sources mechanically exclusive. Keep the receiver protection
and mute in the Amp in both modes. The standalone input needs equivalent
source protection even if its lead is very short. Never connect a raw
adapter directly to X3 or X4. No such insert or source supervisor exists.

For the other active modules, preserve a compatible independent DC option
and a usable signal connection when the dock is absent. USB data cannot
backfeed the branch. The passive speakers connect only to an appropriate
amplifier. Keep mains outside the system. The diagram, requirements and
limits below describe only a proposed low-voltage Amp branch.

## One protected pair

The intended path starts at the [Power DC input](../../hardware/integration/README.md).
Allocate 12.10–12.45 V there, up to 0.40 V board loss to J7, and up to
0.20 V round-trip downstream. The load must see 11.50–12.45 V in normal
operation. Use **1.60 A for the whole branch**, including control and bias.
All six device allocations already consume the [3.50 A budget](../../hardware/system.json).
Verify distribution overhead, charging current, source capacity and
interactions with the five other branches separately.

| Section | Proposed interface | Remaining work |
| --- | --- | --- |
| Power | J7 allocation → X1 → slow ramp → PROT reservoir → R1 → fast pair → L1 → X2 | New direct landing, independent input cutoff and retained lockout. Exclude A1 harness |
| Desk or rack | X2 TX/RTN → two ports on one rigid span → X3 RX/RX_RTN | One 47.65 mm vertical span or one 220 mm bottom-row crossing. Rework carriers and covers, prove contact and insulation margins |
| Amp | X3 → L2 → X4 LOAD/RX_RTN → protected receiver | Exposed capacitance ≤32 µF including wiring. Require mute during charging, proven reverse isolation and a local disconnect |
| Listening | Fixed stereo source → Amp level and mute → two speaker pairs of terminals | No supply current through audio common, chassis or speaker leads. No Amp or speaker rating yet |

The [circuit](circuit/AmpCut.kicad_sch) has four boundaries and 99 candidate
parts. It excludes the passive bridge, receiver electronics after X4,
standalone adapter, chassis and protection fixture. No footprints, active
PCB, harness, Gerbers, measured loss, production order or approved lab
procedure are supplied. Separate active and return paths must be evaluated
for incorrect seating, reversed contacts, missing return and live plugs.
Inhibit power until verified. No live mating or automatic recovery.

## Loss allocation

The [worksheet](checks/kit.py) keeps the original 30 mΩ protection allowance
including R1, first pair and joints. Reserve 6 mΩ for Q3/Q4, 5.2 mΩ for
the two windings, 32 mΩ for passive copper, 40 mΩ for four posts and
10 mΩ for the remaining interconnect. That totals 123.2 mΩ or 197.12 mV
at 1.60 A. Only 2.88 mV remains at the allocation limit. These are
proposed ceilings. A [MOSFET](https://www.ti.com/lit/ds/symlink/csd17573q5b.pdf#page=3)
specified at a particular gate voltage and temperature needs actual hot
loss evidence. The transient model deliberately varies that resistance.

Using the prior [one-face calculations](../power-path/loop.csv) at 85 °C
gives 171.043 mV on the desk and 193.717 mV in the rack. Replacing the
10 mΩ reserve with the old 40 mΩ header pair alone exceeds 200 mV on both.
A 15 mΩ post also fails the individual 10 mΩ limit. Test both directions
with four-wire measurements, repeat after refitting and heating, include
uncertainty and reject any individual crossing. The passive assembly has
no authority for use with this circuit.

## Why this is on hold

1. The local fast pair isolates the upstream reservoir in the modeled
   receiver short. The stored energy at X4 is still available to the
   fault. A 100 mΩ fault ahead of L1 exceeds the 30 V switch limit.
   An [extra input experiment](simulation/README.md#alternative-input-experiment)
   improves that fault but fails others. Redesign the source and the
   reservoir protection together before routing a board.
2. The [threshold study](controls/README.md) needs tighter shunt control,
   an independent upstream current monitor, proven delay under small
   overload and a separate lockout that survives rail collapse. Verify
   loaded gate voltages, sequencing and interrupted current at every node.
3. Keep the proposed 1.4 A, 3 ms ramp as a [demand experiment](demand/README.md).
   Its isolated energy bank is hypothetical. Simulate regulation, shutdown,
   local fault energy, reverse current, ripple and thermal limits before
   selecting the Amp supply. Test music and sustained tones independently.
4. Require a new physical review for either configuration. Prove the
   sources cannot coexist, control loss forces mute, and unplugging the
   headphones cannot suddenly enable speakers. Keep all fault, noise,
   immunity, thermal, fit and product qualification gates open.

## Rebuild the engineering record

Run in the repository root using Python 3.13. The six suites use the
standard library. See [contribution commands](../../CONTRIBUTING.md).
The archive under `out/POWER-02` is a local HOLD copy. Reproduce CAD
and transients with KiCad 9.0.8 and ngspice 45.2 on Linux.

~~~sh
python3 -B manufacturing/power-02/checks/kit.py --build
python3 -B manufacturing/power-02/circuit/verify.py
python3 -B manufacturing/power-02/controls/study.py
python3 -B manufacturing/power-02/magnetics/chokes.py
python3 -B manufacturing/power-02/demand/demand.py
python3 -B manufacturing/power-02/simulation/run.py --replay
~~~

The [ledger](POWER-02.sha256) binds the study and selected input files.
It excludes the human decision record, build outputs and independent
earlier kits. Use the full checkout for external links and optional
audio. Original hardware, code and documentation follow the
[repository licenses](../../LICENSING.md).
