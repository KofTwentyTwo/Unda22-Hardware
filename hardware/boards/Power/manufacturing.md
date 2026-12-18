# Power A1 • BENCH-01

**On hold.** Scope proposed for review is one unpowered fit sample with all six fused branches populated. No supplier order, energized trial, integrated system or production run has been approved. Identify A1 on the schematic, job and board, plus BENCH-01 on the top legend. Earlier drill files are incompatible with the A1 Q1 and C2 land patterns.

## Proposed fabrication

Use [fabrication/](fabrication/) as one set. Check the [job](fabrication/Unda22-Power-job.gbrjob) against the copper, mask, white top legend, top paste, Edge.Cuts centerline and separate metric PTH and NPTH files. The profile is 152 × 62 mm. The job includes the 0.05 mm plotted outline stroke. Route as one rectangle without slots, scores or breakaways. Top is the component side. There are no inner layers or controlled impedance requirements.

The candidate process is 1.60 mm FR-4, green liquid photoimageable mask both sides, tented via, ENIG and at least 35 µm finished copper on each face. The [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) consulted 2026-12-17 give a two-layer 1 oz reference. Obtain a written stack commitment. A nominal copper weight alone cannot guarantee minimum finished thickness. KiCad dielectric fields are planning assumptions.

| Feature in mm | Published process | A1 design |
| --- | --- | --- |
| Trace / gap | 0.10 / 0.10 | 0.50 / 0.25 minimum rules |
| Routed edge to copper | 0.20 | 0.50 rule, return recessed 1.0 at edges and 10 at corners |
| Drill / aspect ratio | 0.15 minimum on two layers | 0.60 via drill, nominal 2.67 to 1 at 1.6 thickness |
| PTH ring | 0.25 preferred | 0.30 minimum nominal |
| Pad holes / hole-to-track | 0.45 gap / 0.35 recommended | 0.45 / 0.35 rules |
| Green mask | 0.10 web, 0.09 to nearby copper | 1:1 pad openings and 0.10 mask-to-copper rule |
| Legend text height / stroke | 1.00 / 0.15 | 1.00 / 0.15 rules, 0.15 silk clearance |

The catalog allows ±10% board thickness, ±0.20 mm routed size, +0.13/−0.08 mm hole diameter and ±0.075 mm hole location. Cross-check the [actual drills](checks/drills.txt) against the supplier preview. Get written finished-hole and pitch tolerances for the [VH](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf#page=4) and [XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf#page=2) headers. In particular, JST shows VH Ø1.65–1.75 mm with ±0.05 mm pitch. Applying the standard hole tolerance directly to the A1 Ø1.70 target could give 1.62–1.83 mm. Require a conforming process and representative gauge parts. Check registration, mask webs, outline strokes and all critical connector and polarity marks in supplier CAM. Save the proof, agreed changes, tool table, hashes and human disposition before any order.

## Critical parts

| Reference | Assembly and inspection |
| --- | --- |
| Q1 | Fit [IRF4905PbF PG-TO220-3-U05, page 8](https://www.infineon.com/assets/row/public/documents/24/49/infineon-irf4905-datasheet-en.pdf#page=8) with tab toward the rear. Pads from left to right are gate, fused drain and protected source. The drain tab is live. Keep the tab isolated from metal, wiring, the enclosure and fasteners. |
| C2 | [KEMET C315C104K5R5TA](https://search.kemet.com/component-documentation/download/specsheet/C315C104K5R5TA), nonpolar. The local 2.54 mm land pattern uses Ø0.90 holes for a lead up to 0.61 mm. Check lead forming on the actual lot. |
| C1 / D1 | C1 positive is left at pin 1. D1 cathode band is right toward the bus. Check the stripe and rating before soldering. |
| F1–F7 | Reconcile markings and fuse resistance by circuit. [Littelfuse 453](https://www.littelfuse.com/assetdocs/fuse-451-and-453-datasheet?assetguid=533cd5cc-956c-4243-867f-6ab5a62f6ba1#page=4) lands are 1.96 × 3.15 mm with 2.95 mm gap. F1 is 5 A, F2–F5 1 A, F6 1.5 A and F7 2.5 A. |
| J1 / J7 | Side-entry VH headers face the rear, pin 1 right. J1 pin 2 has no cable contact and no board connection. Inspect latch alignment and offset insertion with real VHR housings. |
| J2–J6 / D2–D7 | Side-entry XH headers face the rear with pin 1 right. LED cathodes are the right-hand square pads. Mark both cable ends by branch. |

The [Q1 footprint](Power.pretty/TO-220-3_IRF4905.kicad_mod) has three Ø1.60 mm holes and 2.20 × 2.40 mm lands on 2.54 mm centers. The maximum 1.01 × 0.61 mm lead section has a 1.18 mm diagonal. A lower-limit Ø1.52 finished hole gives 0.17 mm radial margin before position errors. This alone cannot accommodate every independent lead and drill displacement. Gauge the three pins together on a representative minimum-hole coupon with actual lot pitch and registration. Reject forced insertion, inadequate barrel fill, contact with the shoulder, or annular breakout. Do not redrill plated holes.

Set the package bottom 4.50 ±0.20 mm above the board using a removable gauge. A 4.06 mm maximum shoulder leaves at least 0.24 mm. A 16.51 mm maximum body gives 21.21 mm maximum installed height at the high end of that lift. Verify tilt, tab movement and the 22 mm installed limit with the actual lid. The [STEP model](checks/Power-A1.step) contains all 32 fitted references. Q1, C2, both VH headers and all fuses use local clearance models. The model excludes plugs, cable sweeps and fasteners.

## Build and inspect

The [BOM](BOM.csv) includes 15 smt and 17 manual insertions. Fit both groups on top. Bare rows are unpopulated board features. Fixture materials cover board-end cable hardware only. Far ends, wire lengths, strain relief, isolated source and load fixtures require their own inspection. No substitutions, firmware or programming step are specified.

[Placement.csv](Placement.csv) gives footprint origins from the rear left with Y forward. [SMT.csv](SMT.csv) and Gerbers use absolute KiCad millimeters with Y rearward. Machine X = 70 + placement X and Y = −70 − placement Y. Angles are counterclockwise as viewed from above. Confirm F1 at (91, −94.5), −90°, pad 1 toward the rear. Use J1 as a manual orientation witness. The 30 top paste apertures are 1:1 with the lands. There is no bottom stencil. Confirm stencil thickness and thermal profile with the assembler. Hand-align the single trial and inspect every joint. Automated placement would require a reviewed panel, fiducials, feeder orientation and stencil proof.

Support four insulating bosses and keep solder tails ≤2 mm below the board with sound joints. Confirm housing access, no exposed metal path to Q1's tab and correct cable polarity. Use insulated 1.5 mm crown probes on the 2 mm lands with 1 mm holes. TP1 at (55,45) is BUS_12V and TP2 at (65,45) is return in placement coordinates. Confirm continuity to C1 and the supply side of F2–F7, then check each branch independently. Exclude unintended shorts and verify J1 pin 2 isolation. Inspect grounded joint wetting on the solid rear plane. Quarantine any mismatch with lot, sample ID, readings and photos. Rework requires reinspection.

[Bench limits and stop conditions](README.md#verification-and-proposed-bench-sequence-after-a-separate-power-decision) apply only after a separate power review. Use independent dummy loads. Keep Core disconnected until J1 at Core can stay within 11.40–12.60 V with a separate 350 mA maximum current limit. Power's branch fuse cannot provide that limit.

## Legend artwork

The minimum plotted line width is 0.15 mm, checked from the circular Gerber apertures during export. Review the supplier image for mask clipping and legibility of diode bands, capacitor polarity, connector numbers and pin 1 marks before accepting fabrication. The [Power.pretty](Power.pretty/) library includes KiCad Community 9.0.7 footprints with 0.12 mm strokes increased to 0.15 mm, distributed with [CC BY-SA 4.0 and KiCad exception](Power.pretty/KiCad-license.txt). The C315 and TO-220 footprints are project specific. The Connector_Power alias addresses the JST parts in the same library.

## Regeneration

Run `bash source/verify.sh` here in a disposable checkout. It overwrites generated files using [parts.py](source/parts.py), [layout.py](source/layout.py), [schematic.py](source/schematic.py), the project rules, local [footprints](Power.pretty/) and models. The optional `python3 source/model.py` rebuilds local STEP envelopes. Use KiCad and pcbnew 9.0.8, official KiCad symbol, footprint and 3D libraries 9.0.7, Python 3.14, ngspice 45.2, Gerbonara 1.6.3 and cadquery-ocp-novtk 8.0.1.1.0. Set KiCad 9 library paths to the matching installation. KiCad content retains its [library license](https://www.kicad.org/libraries/license/).

The script refills the return, checks all ERC and DRC severities and schematic parity, then exports machine files and verifies STEP, DC estimates and CAM data. Run `python3 ../check_handoff.py` for the read-only [CAM comparison](checks/CAM.txt). The XML netlist uses portable library paths. Compare CAD, placements, BOM and simulation tables byte-for-byte between clean builds. Normalize only timestamps in fabrication plots. Inspect rendered drawings and STEP placement separately. Retain exact supplier file hashes.
