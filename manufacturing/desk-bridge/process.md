# DOCK-02 manufacturing review sheet

**HOLD. Request for engineering review only.** Proposed quantity is one
unpowered fixture. No supplier has accepted these limits. Resolve differences
against the controlled data and issue a new review before procurement.

## Bare boards

Use one [DB-01 job](DeskBridge/fabrication/) and two identical copies of the
[DC-01 job](../../hardware/boards/DockCoupon/fabrication/). Read each X2 job,
profile and both metric Excellon files together. Retain separate plated and
nonplated tools. Overall dimensions follow the centerline of the profile.
All dimensions below are in mm. Look into F.Cu with the upper left as origin,
+X right and +Y down. Angles are local to these land patterns.

| Feature | DeskBridge 01 | DockCoupon 01 |
| --- | --- | --- |
| Outline | 32 × 67.65 | 56.60 × 23 |
| Connector centers at 0° | J1 (16, 57.65), J2 (16, 10) | J1 (28.30, 11.50) |
| Power posts per connector | X ±4.75, Y ±2.375 | X ±4.75, Y ±4.675 |
| Hold-down centers | X ±8.675, Y 0 | X ±9.825, Y 0 |
| Signal lands per row | 10 on 0.50 pitch, 0.30 × 1.90 at Y ±3.15 | 10 on 0.50 pitch, 0.30 × 1.80 at Y ±4.75 |
| Ø2.40 nonplated at each center | (−7.5, +7.6), (+7.5, −7.6) | (−7.5, −7.6), (+7.5, +7.6) |
| Other drills per board | None | Four Ø2.85 nonplated at X ±26, Y ±8.5 and ten Ø1.10 plated W points |
| Optical targets | (2.5, 2.5), (29.5, 2.5), (2.5, 65.15), Ø1 copper, Ø2 mask opening, no paste | Request tooling rails with panel targets |

Offsets are relative to each connector, except the absolute connector centers
and optical targets. For the board pair request 1.60 FR-4 with two nominal
35 µm copper layers, ENIG, mask on both faces, and legends as plotted. No
internal planes. Ask the fabricator to return finished thickness, bow, twist,
registration, mask expansion, smallest retained web, plating and outline
tolerances for review against the [fixture](fixture/README.md).

1. Require finished unrelated copper spacing ≥0.18, track width ≥0.20,
   copper-to-profile ≥0.45 and copper-to-unrelated-hole clearance ≥0.25.
   The desk signal runs are 0.22 with 0.25 reference straps. Both boards
   carry the isolated pairs on 1.60 wide B.Cu tracks. Request etched test
   features and actual minimums. Do not gang mask openings without review.
2. Use the [Hirose catalog](https://info.hirose.com/hubfs/Hirose%20Electric%20Downloadable%20FX23L_Catalog_en_FX23_FX23L_CAT%20October%202024.pdf?hsLang=en)
   pages 15 and 18. Require **finished** power holes Ø1.20 to 1.30 and
   lands Ø1.60 to 1.70. The worst concentric annular ring is 0.15 before
   drill registration. Request actual minimum annulus and breakout limits.
   Nominal adjacent signal gap is only 0.20. Require simultaneous compliance
   with the land pattern and isolation limits after etch. Independent
   extremes of pitch and pad width can violate that condition.
3. A centered finished target of Ø1.25 ±0.05 would meet the hole interval.
   [PCBWay](https://www.pcbway.com/capabilities.html) lists a standard
   ±0.075 plated-hole tolerance. [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities)
   lists +0.13/−0.08. Neither default establishes compliance. Request written
   process capability, CAM redlines and a first-article dimensional report.
   Reject silent drill substitutions or post-plating rework.
4. Require bare-board electrical test against the independent connectivity
   exports. Inspect all loose boards for edge damage, shorts to inactive
   lands, straps, fastener clearance, missing mask and solderability.
   Retain the panel layout, serial map and reports for all three boards.

## Assembly review

Compare the [placement file](DeskBridge/placement.csv) and
[coupon placements](../../hardware/boards/DockCoupon/placement.csv)
with physical samples on full-size prints. Confirm the assembly origin,
pin 1, orientation marks, tray suffix, nozzle, stencil and panel support.
Check both supplier drawings and the FX23L assembly guideline ETAD-F0887-00,
rev 4, pp. 27–31 and 34–39, via the [header](https://www.hirose.com/en/product/p/CL0573-2001-5-00)
and [socket](https://www.hirose.com/en/product/p/CL0573-2301-9-00) records.
Preserve the floating mechanism. Keep coating and adhesive away from it.

- The present plots assume a **0.12 stencil** and 1:1 signal openings
  0.30 ±0.03 wide. There are 20 signals and two hold-downs per half,
  88 top apertures total. A 0.15 stencil needs a revised paste pattern.
- **No paste on the 16 power posts.** Tails projecting 1.35 ±0.25 may
  finish recessed in a 1.60 board. Get a documented selective solder trial
  with suitable access, thermal profile, fill criteria and inspection of
  all 16 joints. A pin-in-paste proposal needs new apertures, volume
  analysis, process validation and fresh exports. Neither process is approved.
- Inspect each toe, strap and tab under magnification. Record images and
  solder height against the fixture envelope. Obtain the assembler's
  method for inspecting hidden fill and checking individual contacts.
  Reject bridges, skew, board bow, incomplete joints and impaired float.

## SP-02 spacer detail

Machine four equal insulating spacers from unfilled natural PEEK. The two
seating faces define length. Request Ø3.40 ±0.05, length 8.00 ±0.05, through
thread M2 × 0.4, faces parallel within 0.02, thread axis centered within
0.025 radial of the outside cylinder. Break sharp edges by at most 0.10.
Keep faces flat and burr-free. These are proposed drawing limits. Request a
machinability review and inspection record for OD, concentricity, face
parallelism, thread fit and length. No conductive insert.

Use [the listed hardware](assembly.csv). Check actual M2 head Ø≤4 and
height ≤1.4. At nominal board thickness, two opposed 5 screws engage 3.40
each, leaving 1.20 between tips. For each spacer check the measured gap
`length − (screw1 − board1) − (screw2 − board2)` is positive. Verify thread
engagement, tip clearance, material creep and retention before setting any
torque. The printed foot takes an M2.5 × 8 with head Ø≤4, height ≤1.5,
and a 5 across-flats × 2 nut. No washers are assumed. Measure each lot and
validate the tool path and thread projection on scrap before fitting boards.

## Mechanical and electrical stop conditions

Set aside temporary tooling separately from the installed BOM. Prepare a
dummy board, matched 1.60 top gauges and two removable 0.50 ±0.05 ear
slips. Confirm the measured clearances in the fixture procedure before
sliding the upper coupon. Gauge the full motion with the solder envelope.

Reconcile the tolerance stack at both connector centers, including actual
heights, alignment, screw eccentricity, board flatness and the print.
The local face spacing limit is 8 ±0.127. Hold if measured seating would
exceed the limit or need force. The screws must never pull a connector
into engagement. Observe the [setup drawing](fixture/setup.svg) and
[inspection sequence](inspection/README.md). Preserve serials, component
lots, actual dimensions, process records, calibrated readings, photographs
and every nonconformance. Review any substitution or rework as a change to
this build. No signal, load, external power or production test is authorized.
