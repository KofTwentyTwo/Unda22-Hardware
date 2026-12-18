# Core A1 • BENCH-01

**On hold.** The candidate scope is one unpowered fit sample. No board, panel, production harness or fixture has been accepted. The project name Core-A is retained for existing links. Check A1 on the schematic, Gerber job and board, then BENCH-01 on the top legend. Do not mix the earlier board with this placement or probe map.

## Proposed fabrication

Use [fabrication/](fabrication/) as a set. Read the [layer map](fabrication/Core-A-job.gbrjob) from the top, with F.Cu nearest the components. Route a single 80 × 70 mm rectangle on the Edge.Cuts centerline. The job bounding box includes 0.10 mm stroke. No scoring, slots, panel breakaways, controlled impedance or inner layers. Use separate plated and nonplated drills in absolute mm. See [drill tools](checks/Drills.txt) and [file comparison](checks/CAM.txt).

The candidate is 1.60 mm FR-4, 35 µm finished copper per side, green liquid photoimageable mask both sides, ENIG and white top legend. Retain tented vias. Check the actual stack, incoming thickness, copper and finish with the supplier. The KiCad dielectric values are planning assumptions. The [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities) consulted 2026-12-17 provide the two-layer 1 oz comparison below. This is a process reference, pending a written quote and drawing review.

| Feature in mm | Published process | A1 design |
| --- | --- | --- |
| Trace / gap | 0.10 / 0.10 | 0.32 / 0.20 minimum rules |
| Copper to routed edge | 0.20 | 0.50 rule, return recessed 1.0 at perimeter and 8 at corners |
| Drill / aspect ratio | 0.15 minimum on two layers | 0.40 via drill, nominal 4 to 1 at 1.6 thickness |
| Plated component annulus | 0.25 preferred | 0.35 minimum nominal, vias 0.225 |
| Pad holes / hole-to-track | 0.45 gap / 0.35 recommended | 0.45 / 0.35 rules |
| Green mask | 0.10 web, 0.09 to neighboring traces | U1 +0.07 per side, others 1:1, 0.10 mask-to-copper rule |
| Legend text height / stroke | 1.00 / 0.15 | 1.00 / 0.15 rules, 0.15 silk clearance |

Request an actual CAM preview with the mask web intact and all reference marks legible. The catalog permits ±0.20 mm routing, ±10% thickness and through-hole size +0.13/−0.08 mm with ±0.075 mm location. Its general tolerances do not guarantee the [JST XH drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf#page=2). Get a supplier commitment on finished XH diameter and pitch or revise the drill drawing. Gauge all critical parts on a representative coupon before authorizing the board. Compare the four Ø3.2 mm NPTHs and the assembled envelope to the actual tray and insulating fasteners. Record the selected supplier, accepted stack, tool compensation, proof, hashes and human disposition with the order record.

## Population and orientation

The [BOM](BOM.csv) and [placement](Placement.csv) use exactly one role per board feature. Fit all 21 smt and 12 manual items on top. Leave bare features as fabricated. Fixture rows are external materials, with no substitution authorized. W6 and W7 quantities mean three and six wire cuts respectively. The mandatory [LevelCard BENCH-01 PCB](../LevelCard/) carries RV1. Purchase RV1 only on its BOM. Solder all six potentiometer pins into that PCB. Connect its six output pads to W4 with W7, numbered at both ends per the J4 net order. Keep the two low returns separate. Confirm end stops and wiper continuity before connecting J4. Do not attach wires to the potentiometer pins. Release wire lengths only after strain-relief and bend checks on the actual panel. No firmware or programming step applies.

[Placement.csv](Placement.csv) uses footprint origins relative to the rear-left corner, X right and Y toward the front. [SMT.csv](SMT.csv) uses KiCad absolute mm, X right and Y rearward, matching the Gerbers. Convert to machine X = 100 + placement X and Y = −65 − placement Y. Angles are counterclockwise from the KiCad footprint as seen from above. Confirm U1 at (140, −99), 180°, with pin 1 toward the front right. The 49 front paste flashes follow the pad apertures. No bottom stencil. Agree stencil thickness and reflow profile with the assembler. For automatic placement obtain a reviewed panel, fiducials, feeder zero and stencil proof first. The proposed single-board trial uses manual alignment and optical inspection of every joint.

| Component | Inspect against the drawing and actual part |
| --- | --- |
| U1 | Use the [TI D0008A land pattern](https://www.ti.com/lit/ds/symlink/opa1688.pdf#page=40) in [Core.pretty](Core.pretty/SOIC-8_OPA1688.kicad_mod). Eight 1.55 × 0.60 mm lands at 1.27 mm pitch and 5.40 mm row spacing. Specify 0.05 mm corner radius, matching paste and 0.07 mm mask relief per side. Pin 1 next to the dot. |
| J1–J4 | Pin 1 left, keyed entry above. XH J1 holes Ø1.00, other XH Ø0.95. Label J2 SOURCE and J3 FIXED. Check orientation with each plug installed. |
| J5 | Pin 1 EN toward rear, pin 2 GND. Check the [unkeyed housing](https://www.harwin.com/products/M20-1060200) and [loose crimp](https://www.harwin.com/products/M20-1180042) on the Samtec post. A reversed lead can short the controller. Check continuity and de-energize before mating. |
| J6 | Bare through holes Ø0.85. Use [24 AWG stranded leads](https://www.alphawire.com/products/wire/hook-up-wire/premium/3050) and verify tip, sleeve and ring on an inserted fixture plug. |
| D1 / D2 | Band on pad 1, front on D1 and left on D2. |
| K1 | [G6K-2P bottom view](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf#page=6), Ø0.85 holes on 2.54 pitch, mark rear. Check pin 1 positive, 8 switched return, unpowered continuity 3–2 and 6–7. Exclude the Y variant. |
| Q1 | Pin 1 base toward front right, pin 2 emitter rear right, pin 3 collector left. |
| C1 / C3 / C6 / C7 | Positive pad 1 left, right, rear and rear respectively. Check the negative sleeves and clearance under the lid. |
| C4 / C5 | Nonpolar 2.2 µF, 5 mm pitch, 7.2 × 5 mm nominal case. Inspect the real case and lead fit before freezing suppliers. |

## Fixture access and limits

Support the board at all four bosses. Inspect underside tails and trim to ≤2 mm below the board with the joint intact. Propose insulated 1.5 mm crown probes centered on the 2 mm lands with 1 mm holes. Verify probe support, access and repeatability before use. Coordinates follow Placement.csv. TP1 at (11,28) samples VCC after D1, TP2 at (5,28) is ground and TP3 at (24.7,27.7) is BIAS. Use a J5 breakout for EN and a strain-relieved J6 breakout for left and right dummy loads. Inspect J1 pin 1 to TP1 in diode mode, check TP2 to all intended returns and exclude shorts before any power decision.

The external fixture must limit Core input to 350 mA maximum and maintain 11.40–12.60 V at J1. After separate approval only, start with the 100 mA ceiling and 200 ms ramp. Prove the timed cutoff on a dummy load first. The Power board's 1 A fuse cannot impose either requirement. Leave Power disconnected. Follow the [bench sequence and stop conditions](README.md#proposed-first-bench-session-after-a-separate-power-decision). Quarantine any unexpected result with lot, sample ID, readings and photos. Reworked or substituted assemblies require a fresh review.

## Legend artwork

The minimum plotted line width is 0.15 mm, checked from the circular Gerber apertures during export. Review the supplier image for mask clipping and legibility of diode bands, capacitor polarity, connector numbers and pin 1 marks before accepting fabrication. The [Core.pretty](Core.pretty/) library includes KiCad Community 9.0.7 footprints with 0.12 mm strokes increased to 0.15 mm, distributed with [CC BY-SA 4.0 and KiCad exception](Core.pretty/KiCad-license.txt). The OPA1688 footprint is project specific.

## Regeneration

In a disposable checkout, run `bash source/check.sh` here. It overwrites generated CAD, drawings and results from [design.py](source/design.py), [layout.py](source/layout.py), [schematic.py](source/schematic.py), the project rules, Core.pretty and checked-in models. The optional `python3 source/models.py` regenerates capacitor envelopes. Use KiCad and pcbnew 9.0.8, official symbols, footprints and STEP libraries 9.0.7, Python 3.14, ngspice 45.2, Gerbonara 1.6.3 and cadquery-ocp-novtk 8.0.1.1.0. Set the KiCad 9 library paths to the matching installation. The [KiCad library license](https://www.kicad.org/libraries/license/) applies to library content.

The script refills the ground plane, includes all ERC and DRC severities, checks parity, exports machine data and reads STEP and CAM back. Run `python3 ../check_handoff.py` for the read-only comparison. The netlist uses relative project paths. Compare source, placement and simulation files byte-for-byte. For repeat plots normalize only creation timestamps and compare layer functions, geometry, nets and drill tables. Review rendered drawings and STEP placement separately. Preserve original supplier files and their exact hashes.
