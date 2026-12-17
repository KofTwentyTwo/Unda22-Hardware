# Enclosure procurement

**Current recommendation** — [U-Case 1 sample and printed inserts](u-case/README.md). The [supplier comparison](u-case/sourcing.md) covers stock enclosures, US options, alternative rail systems and fabrication services. Start there. Keep its 160 mm guide set separate from the tubing experiments below.

The [rear dock kit](dock/README.md) replaces the rear blanks for the illustrated two-column stack. Check the single-row fit before printing a full cover. The rack cover has different spacing.

## Earlier Series A sample purchasing and inspection

Start with one unpowered Core. The [cut list](cut-list.csv) is a set of alternatives for quoting. The stock profiles have separate part files. Do not order every line for one build.

| Trial | What it tests | First print |
| --- | --- | --- |
| [Hammond 1455L](../mechanical/rail-study/README.md) | Feel of anodizing and how a printed carrier travels in integral guides. Try with the stock ends removed. | [Rail coupon](../mechanical/rail-study/slot-gauge-12mm.stl) |
| [S101-US](../mechanical/README.md) | US stock for a Core with a printed front chamber and slide-in tray | [Bore gauge](../mechanical/fit-study/S101-US/gauge-12mm.stl) |
| S100 | Common metric body for Core and VU with more headroom | [Bore gauge](../mechanical/fit-study/S100/gauge-12mm.stl) |
| D200 | One double-width cavity for the 152 mm Power board | [Bore gauge](../mechanical/fit-study/D200/gauge-12mm.stl) |

For a matched family I would sample S100 and D200 together. Both are 40 mm tall under a 41 mm face, so the shoulder at the top and bottom can be 0.5 mm on every module. The single and double widths leave different side margins. Match the metal finish using physical coupons. Color and grain can vary with mill, alloy, temper and surface preparation. Use a one-piece printed front and collar. The rear, grip and button are printed, too.

## Request for quotation

> Please quote one sample, then lots of 10 and 50, for the selected stock code in the cut list. For plain tube, target 110.0 mm finished length, square and burr-free at both ends. Please state achievable length tolerance, squareness, outside and opening tolerances, inside and outside corner radii, twist and straightness. Please include a dimensioned section, alloy and temper, minimum quantity, lead time, packing, shipping and separate pricing for cutting and finishing. If the length tolerance requires machining, please quote the oversize blank and facing separately. For anodized samples please specify finish and coating allowance. Leave the parts undrilled for the fit trial.

Measure a sample before ordering finished parts. Log supplier, lot, caliper readings at each end and middle, maximum diagonal difference, gauge size as printed, slide force, looseness and any witness marks. Repeat after finishing. For the case with rails, check for trapped burrs, end screws and carrier retention separately. An extrusion price excludes the board, connector work, face, controls, secondary machining and assembly.

## Alternatives screened

- [Lincoln Binns](https://lincolnbinns.com/custom-enclosures/custom-aluminium-enclosures/custom-e-case-enclosures.html) offers factory-cut sections, custom carrier plates and brushed end plates. The [range drawing, page 2](https://lincolnbinns.com/mwdownloads/download/link/id/180) shows a 108.5 × 30 E-Case B for a 100 mm carrier. Its 18.6 mm component allowance needs checking after any printed offsets. E-Case C is 45 mm tall, over the 44.45 mm row pitch.
- [Takachi EXS106-31](https://www.takachi-enclosure.com/products/EXS) has 88.7 mm usable width. That rules out a 92 mm VU board in this orientation. The 46 mm tall variant also exceeds the pitch.
- [Protocase](https://www.protocase.com/products/electronic-enclosures/extruded-aluminum-enclosures/) offers custom width and length with 43.688 mm high 1U side rails. Consider this for a rack carrier. Check top, bottom, rack ears and loaded clearance in a separate assembly.

## Before a powered prototype

Each [board folder](../hardware/README.md) has its own electrical tests and limitations. Record revision, BOM substitutions, inspection, mechanical retention, grounding, insulation, fault protection, airflow and thermal measurements together. Keep plastic away from hot components and isolate solder tails from the shell. Qualify the headphone path on dummy loads first. Select and test thermal paths for the speaker amp and Linux Player separately. These parts are fit samples.
