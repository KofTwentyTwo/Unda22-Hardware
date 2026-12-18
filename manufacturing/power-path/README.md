# POWER-01 · Dedicated amplifier supply

**Hold for fabrication, power and production.** This engineering package
investigates the Amp branch that exceeded the loss limit in
[DOCK-02](../desk-bridge/README.md). It contains two alternative passive
fixtures and a **separate** protection schematic. The protection simulation
fails. No sample, release, supplier acceptance or test authorization exists.

[Drawing](bridge/layout.svg) · [Joint section](interfaces/interface.svg) ·
[Assembly BOM](assembly.csv) · [Loop results](loop.csv) ·
[Protection](protection/README.md) · [Inspection](inspection/README.md) ·
[Review](review.md)

## One route at a time

From behind the equipment the proposed current path runs from a future
Power board, through the guard, an AP-01 input port, one rigid span and
the second AP-01 at Amp. The return runs beside it all the way back.
The disconnected fixture stops at the four W probe points. There is no
electrical or mechanical adaptation to an existing product.

| Variant | Position of J1 → J2 from the rear | Span | Common hardware |
| --- | --- | --- | --- |
| Desk | Lower Power → upper Amp, 47.65 mm centers | [AD-01](bridge/AmpDesk/) | Two [AP-01s](bridge/AmpPort/), two seats, four posts, 16 screws |
| Rack | Left Power → right Amp, 220 mm centers | [AR-01](bridge/AmpRack/) | Same parts, arranged horizontally |

Use the single chosen variant plus the rows marked Both in the
[assembly list](assembly.csv). Each board has a local KiCad project, bare
board BOM, feature positions, STEP, inspection views, IPC netlist, Gerbers
and drill files. The [joint BOM](interfaces/BOM.csv) supplies the hardware
details. The [guard BOM](protection/BOM.csv) is for schematic analysis only.
No guard PCB, pick-and-place job, harness or powered configuration exists.
Do not bridge two sources, combine supply and signal returns or rely on the
enclosure for fault current. Exclude mains and live insertion.

### Product interfaces that must change

- **Power end.** Route from the protected branch boundary on a future
  board. The [A1 J7 harness](../../hardware/boards/Power/README.md) is
  excluded. [JST VH, p. 1](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf)
  allows 20 mΩ per contact after its test. Replacing *all* 15 mΩ reserve
  with that 40 mΩ pair gives 201.123 mV on the desk and 223.797 mV in the
  rack at the one-face corner, before any extra leads. This sensitivity
  alone rejects reusing that connector under these assumptions.
- **Rack.** Put the dedicated crossing on the bottom Amp and Power row.
  The [older top crossover](../../design/industrial/rack-bridge.md) would
  add at least 88.9 mm vertical travel at each end in the three-row system,
  or 355.6 mm for both conductors. These runs, transfers and their losses
  are absent here. A bottom cover, insulated feedthroughs, strain relief,
  retention, case clearance, signal routing and cooling must be designed
  together. The shell sweep tests only the local openings.
- **Mechanical fit.** The [keyed seats](interfaces/README.md) use three
  guides at each end. Two guides alone allowed reversed polarity on a
  wrong-face partial approach. Inspect the third guide and both faces before
  engagement. No preload value or electrical rating is established for the
  [mechanical spacers](https://www.we-online.com/components/products/datasheet/970080354.pdf).
  Obtain written process limits for the [bare boards](bridge/README.md).
- **Hot fit.** The geometry applies at 20 ±2 °C. For illustration,
  [Isola 370HR](https://www.isola-group.com/pcb-laminates-prepreg/370hr-laminate-prepreg/0/)
  lists typical in-plane expansion of 13–14 ppm/K. A free 220 mm span
  across 65 K grows 0.186–0.200 mm. Fixed cold seats with centered expansion
  would see 0.093–0.100 mm per end, already above the 0.03 mm translation
  allocation. Evaluate a floating seat and test differential expansion,
  contact pressure and insulation over life. No laminate has been selected.

## Where the voltage goes

The [system contract](../../hardware/system.json) allows 1.60 A total at
the J7 boundary including the guard's auxiliary current. At the lowest
12.10 V inlet minus 0.40 V board loss, 11.70 V remains. A 0.20 V branch
budget gives 125 mΩ and a proposed 11.50 V receiver floor. Allocate 40 mΩ
for copper, 40 mΩ for four complete joints, 30 mΩ for the guard with
local wiring and terminations, and 15 mΩ in reserve. The full allocation
has **zero** additional margin. The separate P1.1 estimate uses 29.575 mΩ
inside the 30 mΩ allowance. Its 199.32 mV boundary calculation reserves
the entire 40 mΩ for copper regardless of layout.

[Reconstruction](checks/loss.py) checks both plotted copper layers against
the expected pins, endpoints and widths. Both rails and both ports contribute
111 mm of 3.60 mm track plus 39.30 mm desk or 384 mm rack of 6.00 mm
track. The 20 °C model uses 105 µm copper and 0.017241 Ω·mm²/m resistivity.
At 85 °C it assumes 0.00393/K, 90 µm and widths reduced by 0.15 mm.
One-face cases credit only one layer. Both faces must still pass inspection.
Count twelve complete barrel traversals at 1.70 mm, 25 µm wall and
minimum bore, plus an unverified 4 mΩ spreading allowance in copper.
Examine the upper-bound corner with the full 30 mΩ guard allocation.

| One-face sensitivity | Copper incl. barrels and spreading | Total drop | Margin to 200 mV |
| --- | --- | --- | --- |
| Desk | 15.702 mΩ | 161.123 mV | 38.877 mV |
| Rack | 29.873 mΩ | 183.797 mV | 16.203 mV |

Each complete post includes two clamped interfaces and must stay at
or below 10 mΩ with uncertainty. The [model](loop.csv) rejects 15 mΩ
even where the desk total looks acceptable. For future cold inspection,
measure post limits independently. W-to-W already includes the joints.
Do not add them again. No modeled figure establishes temperature rise,
actual contact life, startup stability, fault energy or audio performance.

## Why release is blocked

The [guard simulation](protection/results.txt) predicts a −2.326 V excursion
in a 10 mΩ short against a −1 V absolute limit for
[U1 OUT](https://www.ti.com/lit/ds/symlink/lm74900-q1.pdf#page=5).
The schematic and numerical models are evidence for redesign. A clean ERC
cannot clear that failure. Resolve stored energy on both sides of the switch,
cutoff latency, clamp-loop inductance, shunt drift, return supervision and
the hot mechanical fit before layout release. Review actual worst-case
source and load bounds, containment, test access and independent shutdown.
The [37 review checks](review.md) remain tied to one ledger.

## Reproduce the review copy

Run at the repository root with Python 3.11 or newer. The offline checks
need only the standard library. See each study for the additional tools to
regenerate its engineering data.

~~~sh
python3 -B -m unittest discover -s manufacturing/power-path/bridge/source
python3 -B -m unittest discover -s manufacturing/power-path/protection
python3 -B -m unittest discover -s manufacturing/power-path/inspection
python3 -B -m unittest discover -s manufacturing/power-path/checks
python3 -B manufacturing/power-path/checks/kit.py --build
~~~

The [builder](checks/kit.py) checks the [ledger](POWER-01.sha256), review
digest, design inputs and all archive entries. It writes
`out/POWER-01/Unda22-POWER-01-HOLD.zip`. Keep operator data outside the kit.
Run [CAM](bridge/README.md), [mechanical replay](interfaces/README.md)
and [circuit verification](protection/README.md) in a disposable checkout.
Some reference documents linked above are available only in the full repository.
Any design change requires another review. Record a proposed ledger with
`--record` only after reviewing regenerated inputs. That invalidates the
previous decision record.
