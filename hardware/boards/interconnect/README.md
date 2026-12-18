# Rack interconnect 01 • BENCH-01

**Fabrication on hold. Unpowered test article only.** One [RackBridge](../RackBridge/)
and two identical [DockCoupon](../DockCoupon/) assemblies form one fixture.
They allow a face-to-face mating and continuity test through the branded
[rack cover](../../../manufacturing/bridge-covers/README.md). The W lands
are probe points. Do not attach supplies, modules, harnesses or signal sources.
A production carrier needs keyed ports, a defined source direction, disconnect
protection, return paths and individual fault qualification.

## Manufacturing drawing

| Item | RackBridge RB-01 | DockCoupon DC-01 |
| --- | --- | --- |
| Centerline outline in mm | 250 × 20 | 56.6 × 23 |
| Origin looking at component side | Upper left, X right, Y down | Same |
| Population at 0° in mm | J1 (15, 10), J2 (235, 10) | J1 (28.3, 11.5) |
| Connector | [Hirose FX23L-20P-0.5SV8](https://www.hirose.com/en/product/p/CL0573-2001-5-00) | [Hirose FX23L-20S-0.5SV](https://www.hirose.com/en/product/p/CL0573-2301-9-00) |
| Power lead holes at each origin | X ±4.75, Y ±2.375 | X ±4.75, Y ±4.675 |
| Hold-down pad centers | X ±8.675, Y 0 | X ±9.825, Y 0 |
| Signal rows on 0.50 pitch | Y ±3.15, 0.30 × 1.90 | Y ±4.75, 0.30 × 1.80 |
| Spacer centers relative to each origin | (−7.5, +7.6), (+7.5, −7.6) | (−7.5, −7.6), (+7.5, +7.6) |
| Other holes | None | Four Ø2.85 NPTH at X ±26, Y ±8.5 relative to J1. Ten Ø1.10 plated probe points |
| Files | [BOM](../RackBridge/BOM.csv), [placements](../RackBridge/placement.csv), [schematic](../RackBridge/checks/Schematic.pdf), [CAM](../RackBridge/checks/CAM.txt) | [BOM](../DockCoupon/BOM.csv), [placements](../DockCoupon/placement.csv), [schematic](../DockCoupon/checks/Schematic.pdf), [CAM](../DockCoupon/checks/CAM.txt) |

Both boards use 1.60 mm FR-4, two layers of 35 µm nominal copper, ENIG, mask
both sides and white top markings. Route the centerline of the 0.10 outline.
Read each Gerber job and separate metric plated and unplated Excellon files
together. Request minimum finished 0.18 mm isolation, 0.20 mm traces and
0.45 mm copper-to-edge. The bridge has two 1.6 mm and two 1.2 mm tracks on B.Cu for the isolated pairs. Each coupon uses four 1.6 mm traces on B.Cu. F.Cu has six 0.25 mm signal traces. No internal planes.
Check the narrow mask webs and etch tolerance, panel support for the long
board, fiducials on rails, flatness, insertion and stencil with the assembler.
Confirm the projected pad and lead orientation on a 1:1 print using actual parts.

Use [Hirose's FX23L patterns](https://info.hirose.com/hubfs/Hirose%20Electric%20Downloadable%20FX23L_Catalog_en_FX23_FX23L_CAT%20October%202024.pdf?hsLang=en) on pages 15 and 18.
The four power posts per connector need Ø1.20 finished plated holes and Ø1.60
lands, each +0.10/−0.00 mm. Submit explicit unilateral tolerances to the
fabricator. Ø2.40 holes are nonplated. Hold-downs use 2.45 × 3.20 lands.
The 1:1 signal paste openings require a **0.12 mm stencil** with aperture
width 0.30 ±0.03 mm. A 0.15 mm stencil would require a revised paste export.
The board has no paste over the plated holes. Review the reflow profile
and secondary selective solder sequence with the supplier. Verify each
post fillet, hole fill and solder height under the cover. The 16 leads can
finish recessed in the boards at 1.35 ±0.25 mm projection. Require written
confirmation of the secondary process or a reviewed through-hole reflow stencil.
See the [Hirose design guide](https://www.hirose.com/en/product/document?clcode=&documentid=0001357708&documenttype=Guideline&lang=en&productname=&series=FX23L#page=27)
pages 27–31 and 39. Do not assume standard
pick-and-place angles, paste volume or through-hole fill.

## Fit and electrical identity

Place identical coupons facing outward and fixture their centers 220 mm apart.
Turn the bridge about its long horizontal axis, keeping J1 at the left.
Use a local fixture limit of 8 ±0.127 mm for the face gap at both ends. With W1 upper left from the rear,
align the pin-one dots and manufacturer orientation marks before engagement.
The holes also permit a 180° rotation. Support both
ends straight and parallel. No levering or forced engagement. Use the
[spacer and cover constraints](../../../manufacturing/bridge-covers/README.md)
including the Ø4 maximum head and shank envelope. Obtain supplier tolerances,
record assembled height and bow and verify all clearances and retention.
Use four 8 mm M2 insulating spacers with low heads ≤3.5 mm in diameter. Check actual eccentricity and copper clearance with a gauge.
The published float cannot compensate for arbitrary frame errors.

The [bridge lands](../RackBridge/contacts.csv) and [coupon lands](../DockCoupon/contacts.csv)
are component-side coordinates. P1 through P4 are local labels for the four
physical corner posts. Viewed on the coupon, P1 and P2 run across the upper
row from left to right, P3 and P4 across the bottom. Test on the unmated
parts first. Compare all contacts against their tables including each unused
signal and both mechanical tabs. Probe from B.Cu on an open clearance fixture with access below both coupons.
The bridge obscures some W lands after mating. Then record these **end-to-end** paths.

| Left W | Left contact | Role | Right contact | Right W |
| --- | --- | --- | --- | --- |
| 1 | P1 | AMP_12 | P1 | 1 |
| 2 | P2 | AMP_RET | P2 | 2 |
| 3 | P3 | PLAYER_12 | P3 | 3 |
| 4 | P4 | PLAYER_RET | P4 | 4 |
| 5 | 1 | A1 | 10 | 7 |
| 6 | 5 and 6 | AREF | 5 and 6 | 6 |
| 7 | 10 | A2 | 1 | 5 |
| 8 | 11 | B1 | 20 | 10 |
| 9 | 15 and 16 | BREF | 15 and 16 | 9 |
| 10 | 20 | B2 | 11 | 8 |

Two permutations avoid trace crossovers. The far end must account for them.
There is no galvanic connection between the returns on this fixture. Reference
pairs on each bank are strapped. Inspect their individual joints before mating
because the paired measurement can conceal an open contact. Use a compensated
low-level ohmmeter. Proposed screening limits are <1 Ω on each mapped path
and >10 MΩ across each of the 45 unrelated pairs using a meter on its low
voltage range. Check again after removal and refit. Record instrument, sample
IDs and actual readings. These checks establish continuity only. They cannot
qualify current, voltage loss, isolation under fault, noise, hot plugging or
connector life.

## Reproduction

Use KiCad 9.0.8, its Python bindings and Gerbonara 1.6.3. From the repository
root in a disposable checkout run `bash hardware/boards/interconnect/export.sh`.
To review existing plots change into `hardware/boards` and run
`python3 -m interconnect.verify_cam`. The independent parser compares drill
tools and positions, mask centers, paste, aperture identities, copper strokes,
net names and the actual outline. `python3 tools/verify_build.py` from the
root checks the physical mapping against the exported schematics and
mechanical datums. The checks do not establish fit or vendor approval.
