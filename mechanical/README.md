# Mechanical studies

Start with the [stock U-Case kit](../manufacturing/u-case/README.md) for integral card guides. The [printed parts](../manufacturing/u-case/), [dimension register](../design/industrial/u-case-1.json) and [STEP models](u-case/) form one revision.

The [inset study](inset/) is an alternate concept for a smooth 150 mm long tube with graphite parts recessed 2 mm. Its own [register](../design/industrial/series-b.json), [print files](../manufacturing/inset/) and [generator](cad/inset.py) apply only to that 150 mm length. It requires drilling. The 110 mm tube study below has a printed projecting front.

## Earlier Series A cut stock

Start with an unpowered fit test. The proposal uses stock aluminum box section with a printed internal sled. The section has a smooth bore. The sled rests on the inside floor, and two short tongues enter each end against the roof. This avoids the cost of a dedicated extrusion die while we learn the real tolerances.

## Request one sample before a production order

| Code | Supplier and material | Outside × wall | Nominal opening | Printable sled width |
| --- | --- | --- | --- | --- |
| S100 | [IBL • afr606010004002 • 6060](https://shop.ibl-raimund.de/Alu/Profile/Rechteckrohr-AlMgSi0-5-6060/Rechteckrohr-AlMgSi0-5-F22-6060-Masse-100-x-40-x-2-mm.html) | 100 × 40 × 2 | 96 × 36 | 95.20 |
| S101-US | [OnlineMetals • 20842 • 6061-T6](https://www.onlinemetals.com/en/buy/aluminum/1-5-x-4-x-0-125-aluminum-rectangle-tube-6061-t6-extruded/pid/20842) | 101.60 × 38.10 × 3.175 | 95.25 × 31.75 | 94.45 |
| D200 | [DOLD • Alu6060-RERO-200x40x3,0-Z • 6060 T66](https://www.dold-mechatronik.de/Tube-rectangulaire-200x40x30mm-aluminium-EN-AW-6060-T66-AlMgSi05-3903kg-m-coupe-20-6000mm) | 200 × 40 × 3 | 194 × 34 | 193.20 |

Dimensions are in millimeters. The first choice for a US bench is S101-US for one Core. VU fits nominally with only 1.625 mm per side. S100 gives more clearance for the VU leads. D200 accommodates the 152 mm Power board in a single cavity. Two little tubes side by side would put a wall through that board. Confirm minimum quantity, shipping, straightness, internal corner radii, saw tolerance and alloy with the supplier. These are sourcing leads. No quote has been accepted and no purchase has been made.

**Saw note.** Request 110 mm finished length, square deburred ends, no twist. Ask whether ±0.2 mm is realistic before assigning it as a tolerance. For the US option ask for 4.331 inches or leave finishing stock and face to 110.0 mm locally. OnlineMetals listed a 12 inch piece at $41.18 before freight and tax. It yields two bodies with room for kerf and a short offcut, about $20.59 per shell if the offcut has no value. This is an illustrative stock cost from the [single-width listing](https://www.onlinemetals.com/en/buy/aluminum/1-5-x-4-x-0-125-aluminum-rectangle-tube-6061-t6-extruded/pid/20842), excluding the front, finishing and hardware. Ask for the price of two vendor cuts before choosing a method. No double-width price has been assumed.

## Try a case with built-in rails

For a test with an anodized commercial enclosure, see the [Hammond 1455L gauge, carrier and rear template](rail-study/README.md). The two internal systems have different cross sections. Use the matching files.

## Fit and assembly

The 150 mm body is a 4 mm face, a 32 mm control chamber, a 110 mm sleeve and a 4 mm rear blank. The front carrier has 11 mm tongues that overlap the sleeve. A control chamber as wide as the face clears the 19 mm headphone jack without shifting its center. On S100 the tube would otherwise start 6 mm in from the face edge. The jack body begins at 3.5 mm. The 2 mm side wall of the chamber leaves a nominal 1.5 mm gap at the body. Check terminal and cable orientation separately.

1. Measure the cut piece at both ends and in the middle. Check internal corner radii. The CAD uses a provisional 1.4 mm inside radius. Do not assume a square bore. Adjust the profile and regenerate if needed.
2. Print the corresponding **gauge-12mm.stl** first, standing on its end. The gauge is 12 mm long. It reserves a nominal 0.4 mm gap per side. Test the whole length. Check the opposite end with the same gauge. Prefer a rigid dimensionally stable material for the fit check. Refit after finishing.
3. Generate or print the correct **sled**, **front-carrier**, **rear-blank** and [face](fit-study/faces/) at 1:1 in millimeters. Prefer the combined module front in [bed-oriented files](../manufacturing/print-files/) for the full fit. Use the separate front ring and plate only for testing. Lay the bottom of the sled on the bed. Orient the face for its small counterbores. Use supports where required. Recheck shrinkage, elephant foot and hole diameters with the gauge. The combined front prints the face and returns together.
4. Fit an unpopulated board or dimensionally equivalent coupon. Use the four 2.5 mm pilots as trial locations for M3 fasteners in the printed bosses. Test thread engagement in scrap first. Check lead clipping, screw lengths, strain relief and exposure of conductive surfaces. Use the measured model for production holes. The supplied rear is deliberately undrilled.
5. Slide the sled into the tube, then seat the two carriers. The STEP sleeve has two underside pilot locations for the sled and four retention holes over the two carrier tongues, all Ø2.72 mm clearance candidates for M2.5. The printed holes are Ø2.02 mm pilot studies. Keep protruding screw heads out of the 44.45 mm pitch. Check access before drilling. The tube supplier supplies cuts. Secondary holes, milling, finish and venting are separate work.

The fit STEP assemblies represent each board as a rectangle with the correct thickness. The [dimensions report](fit-study/dimensions.json) is measured from nominal stock. Headroom excludes tongues, internal radii, wiring and connector mating height. The power output panel still needs its connector apertures. Reject an interference, particularly beneath a solder joint or near Power's tall headers. Never use a printed carrier as the sole heat sink, protective earth or safety barrier. Leave these fit studies unpowered. Heat, fault isolation, grounding and mechanical retention require qualification.

## Regenerate

Use Python 3.12 with [the CAD dependencies](cad/requirements.txt) in an isolated environment. From the repository root run `python mechanical/cad/series_a.py` then `python mechanical/cad/verify.py`. The generator checks that the board envelope and tray clear the nominal solid stock and end carriers. The verifier reads every STL, checks winding, watertightness and connected volume, then compares sled width to the shared register.

The [design register](../design/industrial/series-a.json) stores the panel, control and stock definitions. Each board row is width, depth, mounting center inset and estimated maximum component height above the board, all in millimeters. Axes run right, rearward and up, with the origin centered on the front bottom edge. A STEP assembly is the reliable way to view the relative positions. STL viewers may drop each piece to the bed independently.
