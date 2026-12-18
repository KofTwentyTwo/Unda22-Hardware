# Amp bridge PCBs • revision 01

**HOLD for fabrication, power and production.** This disconnected study uses
one bridge and two identical terminal boards. It tests a route for a future
protected branch from the shared DC inlet. There is no supply, protection,
load, signal reference, chassis connection or external cable here. Keep
BENCH-01 and DOCK-02 separate. Their apparent Amp contacts and spacers are
incompatible with this pattern.

![Full-size rack, desk and endpoint layouts with terminal offsets, section data and drill schedule](layout.svg)

## Pick one span

| Bare board | Per span | Top and back views | Circuit and coordinates | Inspect |
| --- | --- | --- | --- | --- |
| [AR-01 rack](AmpRack/) | One for the 220 mm horizontal route | [Front](AmpRack/checks/Front.svg) · [Rear](AmpRack/checks/Back.svg) | [Schematic](AmpRack/checks/AmpRack.svg) · [Lands](AmpRack/contacts.csv) | [STEP](AmpRack/AmpRack.step) · [CAM](AmpRack/checks/CAM.txt) |
| [AD-01 desktop](AmpDesk/) | One for the 47.65 mm vertical route | [Front](AmpDesk/checks/Front.svg) · [Rear](AmpDesk/checks/Back.svg) | [Schematic](AmpDesk/checks/AmpDesk.svg) · [Lands](AmpDesk/contacts.csv) | [STEP](AmpDesk/AmpDesk.step) · [CAM](AmpDesk/checks/CAM.txt) |
| [AP-01 port](AmpPort/) | Two for either route | [Front](AmpPort/checks/Front.svg) · [Back](AmpPort/checks/Back.svg) | [Schematic](AmpPort/checks/AmpPort.svg) · [Lands](AmpPort/contacts.csv) | [STEP](AmpPort/AmpPort.step) · [CAM](AmpPort/checks/CAM.txt) |

Use the [interface drawing and joint schedule](../interfaces/README.md) for
the two keyed seats and all retention hardware. Each board folder has its
own bare PCB BOM, native KiCad project, local symbols, footprints, inspection
plots and fabrication directory. `placement.csv` is a manual feature map
at 0° from the F.Cu upper left in mm. X points right and Y down. The J
datum sits midway between its lands. No parts are fitted on a bare board.
No paste, stencil or pick-and-place program applies. The Gerber job may list
paste in the material stack as a zero-thickness template layer.

## Match the ends

The [layout](layout.svg) shows F.Cu, facing the reader. Print at 100% on
landscape A4 and gauge the scale and board heights. Use coordinates for
inspection. Turn the bridge around X to face the ports, leaving X unchanged
and reversing local Y. From the installed rear, J1 IN faces the left rack
port or **lower** desk port. J2 AMP faces the right or upper port. Both
ports present F.Cu to the bridge. The bridge back plots show this installed
view. The port back plot looks directly at its underside after a left-right
flip.

| Separate path | Input port | Bridge path | Amp port |
| --- | --- | --- | --- |
| AMP_12, marked + | W1 → J1.1 | J1.1 → J2.1 | J1.1 → W1 |
| AMP_RET, marked R | W2 ← J1.2 | J1.2 ← J2.2 | J1.2 ← W2 |

The arrows describe intended current direction only. Both W lands are
probe points. No connection to active hardware is permitted. Check the
serial and role of each identical port independently. No return may pass
through the case, an instrument, the signal references or a speaker lead.

Fit **all three** insulating guides at each end. H1, H2, H7 at J1 and
H3, H4, H8 at J2 register with H1, H2, H7 on the respective port.
A half-turn tries to put the Ø3 pin through a Ø2.4 hole. The third
guide addresses a different error. In a wrong-face quarter-turn at one end
the two original guide axes miss their holes by just 0.141 mm, inside
nominal radial play, while the poles swap. The offset guide then lands
on solid board. Verify all six guides are intact, both ends engage together
and both posts align at each station before any screw engagement. Reject
a missing guide, partial fit, damaged plating or forced engagement. A
misaligned or tilted board can still touch metal. No live insertion or
single-ended installation is supported.

## Fabrication requests

These are engineering targets at 20 ±2 °C. No supplier has accepted
the stack, positional tolerances or plating. Before any order obtain a
dated process review, panel plan, coupon data, serialization method, test
coverage and independent supplier preview. Stop if any limit including
measurement uncertainty cannot be met. Preserve the review set unchanged
and evaluate proposed manufacturing edits in a new revision.

Process comparison on 2026-12-18 used
[PCBWay's published tolerances](https://www.pcbway.com/pcb_prototype/PCB_Manufacturing_tolerances.html).
For 3 oz outer copper the listed normal line and gap are 0.20 mm.
The 0.50 mm nominal rail gap leaves 0.30 mm against that value.
The same table allows ±0.08 mm on finished CNC holes and ±10% on
1.60 mm boards. Those ranges exceed the required ±0.05 and ±0.10 mm.
Standard service alone cannot establish fit. Require written acceptance
of the tighter limits and a measured coupon before relying on the process.

- Route the **centerline** of the 0.10 mm Edge.Cuts stroke. The Gerber job
  includes the stroke in Size and therefore reads 0.10 mm larger in both
  dimensions. Target profile ±0.10 mm. Support the full 250 mm span for
  routing and handling. Keep tabs, burrs and registration marks clear of
  finished edges, clamps, guides and probes. Review bow with the actual seats.
- Use two outer layers on FR-4 with 1.39 mm nominal dielectric and 105 µm
  nominal finished copper each face, 90 µm minimum. Pad face to pad face
  1.60 ±0.10 mm. Apply ENIG and solder mask on both faces. Allow 0.01 mm
  nominal additional mask, ≤0.03 mm per face. Require a supplier finish
  specification and validation of clamped wear, corrosion and creep.
- Use the paired metric PTH and NPTH files. All diameters on the
  [drill schedule](layout.svg) are finished dimensions ±0.05 mm. Require
  ≥25 µm copper wall in every PTH. Largest thickness to minimum plated
  hole ratio is about 1.70 / 1.45 = 1.17. Limit bore and land center errors
  to 0.04 mm radial against the common datum. No pad substitution or slots.
  Require Ø7.50 ±0.10 clamping lands, ≥7.40 exposed. Each W point has a
  Ø3.20 CAD flash inside the round end of its 3.60 track. Preserve that
  track on both faces. Inspect the combined copper and require an exposed
  outer diameter ≥3.20 around the finished probe hole. Specify mask openings
  Ø7.70 at J and Ø3.40 at W, both ±0.10 with ≤0.05 radial registration error.
  No mask, ink or solder on bearing faces. Keep NPTH bores clear.
- Mark the revision and polarity in white on both sides. Use X2 attributes
  and the IPC-D-356 file for a bare board electrical test of both nets.
  Check both faces optically. A single remaining track can pass continuity
  with the parallel track open. Check finished widths ≥3.45 and ≥5.85 mm
  on the 3.60 and 6.00 sections, isolation ≥0.40 mm, copper-to-profile
  ≥0.60 mm. The nominal parallel-track gap is 0.50. Require the etch
  process to preserve both the minimum width and the gap.
- The smallest nominal copper gap to the Ø4 guide envelope is 0.45 mm on
  AD-01 and 0.55 on AR-01 and AP-01. Reserve 0.12 for guide displacement
  and 0.10 for copper edge error, leaving at least 0.23. Keep other
  metal out of the joint area. Exposed screws, plated barrels and posts
  can all conduct. A production design still needs guards on both faces,
  positive retention, fault isolation, thermal tests and service review.

KiCad STEP uses negative Y down the board. The dielectric spans Z 0 to
1.39, F.Cu reaches +1.495 and B.Cu −0.105. STEP projects the pad faces
another 0.005 mm each, giving 1.610 total. It models plating 0.025 mm
inside the nominal hole radius. These are visualization offsets. Keep
the stated finished diameters and 1.60 mm pad stack on the shop drawing.
The STEP omits silk and mask. See the [fit checks](../interfaces/fit.csv)
for assembly limits.

## Review the files

The [generator](source/design.py) reads the [dock dimensions](../../../design/industrial/dock.json)
and reuses the project's [KiCad primitives](../../../hardware/boards/interconnect/generate.py).
The drawing is a separate, editable SVG. KiCad 9.0.8 produced zero ERC,
DRC, open-pad and schematic parity findings with all severities and
no project exclusions. The initial schematic included bare contacts in
the parts count. The corrected schematic and layout both exclude them.
These boards use explicit tracks and have no filled zones.

[Gerbonara inspection](source/verify_cam.py) verifies the stack, outline,
both mask and copper layers, X2 assignments, tracks, bores and feature
coordinates. The Excellon reader gives a G90 placement advisory per drill
file. The output specifies metric absolute mode before all positions and
every parsed hole matches the drawing. The inspection checks legend layer
identity only. Review the plotted letters and orientation visually.
The [fault tests](source/cam_faults.py) mutate copies of nine handoff
features. The [contract tests](source/test_contract.py) check both mating
orientations, pitch, rules, pin mapping and physical IPC records.

From the repository root use Python 3.11 or later. The last three commands
require KiCad 9.0.8 with matching `pcbnew`, Gerbonara 1.6.3 and GNU tools.
Run the export only in a disposable working copy.

```sh
python3 -m unittest discover -s manufacturing/power-path/bridge/source
export PYTHONPATH="hardware/boards${PYTHONPATH:+:$PYTHONPATH}"
python3 manufacturing/power-path/bridge/source/verify_cam.py
python3 manufacturing/power-path/bridge/source/cam_faults.py
bash manufacturing/power-path/bridge/source/export.sh
```

Compare native projects, placements, netlists and plots with the reviewed
copy. Export timestamps and STEP presentation entity order can vary.
Recheck any physical or electrical change, including location of each
insulating guide. This review does not establish contact resistance,
continuous current capability or supplier approval.
