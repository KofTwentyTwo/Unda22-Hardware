# LevelCard 01 • BENCH-01

One unpowered pot terminal support. **On hold for supplier hole fit, the actual
shaft stack and harness inspection.** Use with [Core A1](../Core/README.md).
The costed control appears once in this [BOM](BOM.csv). The six leads, XHP-6
and crimp contacts appear in the Core fixture BOM. Obtain the nut, spacer,
anti-rotation support and metal hub per [controls](../../../manufacturing/u-case/controls.md).

## Orientation

Follow [Alps Alpine RK09712200HA](https://tech.alpsalpine.com/e/products/detail/RK09712200HA/)
drawings and soldering instructions. All six terminals must be supported by
and soldered to the substrate before use. Fit from the top. In the
[assembly drawing](checks/Assembly.svg), look down on the pot, with its
shaft toward the bottom edge. Wire numbers refer to Core J4. W pads are not
separate fitted components. See the [pin map](contacts.csv),
[schematic](checks/Schematic.pdf) and [manual placement](placement.csv).

| Core J4 | Card end | RV1 land | Terminal |
| --- | --- | --- | --- |
| 1 | W1 | 3 | Front gang, clockwise |
| 2 | W2 | 2 | Front wiper |
| 3 | W3 | 1 | Front low |
| 4 | W4 | 4 | Rear low, circled 1 |
| 5 | W5 | 5 | Rear wiper, circled 2 |
| 6 | W6 | 6 | Rear clockwise, circled 3 |

Keep the two low returns separate until J4. Route the labeled 24 AWG wires
towards the rear and lace the bundle through the two Ø1.70 mm nonplated holes.
Cover edges where they could abrade insulation. Clamp the bundle to the frame.
Confirm bending room, pull strength and access with the actual assembled pot.
Keep the card clear of the moving grip and the sleeve tab of the phones jack.

## Fabrication and checks

One 18.50 × 18.50 mm rectangular outline, 1.60 mm FR-4, two 35 µm nominal
copper layers, mask both sides, white top legend and ENIG. Metric separate
drills, 0.25 traces, 0.18 minimum copper clearance. Hand solder, no stencil.
Nominal lead bores **Ø1.00 +0.10/−0.00 mm finished**, lands Ø1.80. The terminal
pattern is 2.50 mm pitch, 5.00 across each gang, 2.50 row pitch, ±0.10 mm.
The wire bores are Ø1.10. Require a hole gauge and a formed terminal sample.

The nominal mounting plane is Y = 19.00 mm at the shaft, 5.00 past the
front pin row. The front edge stops 0.50 short of this plane to clear the
printed spacer. The shaft centerline is 6.50 above the component plane.
Verify the fully counterclockwise flat and clockwise travel against the actual
indexed K01 dial before applying marks. Check both card orientations. The
nominal D-flat may require rotating the entire pot and card 180° around
the shaft with the terminals upwards to center the dial. Never reverse
the wiper wiring to compensate for a clocking error.

Check each isolated card wire to its intended land at <1 Ω with compensated
probes before installing RV1. With RV1 fitted check the two tracks separately,
wipers reaching the correct ends, nominal 10 kΩ end-to-end and monotonically
increasing low-to-wiper resistance clockwise. Record actual end resistances,
taper, gang error and stop angles. No energized functional authorization.

Generate with the [interconnect projects](../interconnect/README.md). The
[CAM check](checks/CAM.txt) compares tracks, paste count, lands and drills.
Verify the [fabrication job](fabrication/LevelCard-job.gbrjob) and drills
against supplier previews before accepting a build.
