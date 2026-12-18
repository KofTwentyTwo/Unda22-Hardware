# Unda22 • stock rail fit kit

This is a bench fit study for the [Lincoln Binns U-Case 1](https://lincolnbinns.com/u-case-1.html). Buy the extruded rails and aluminum covers. Print the front and rear ends, board carrier, dial and button. Keep the original fasteners and end plates with the sample for measuring. The model uses the [manufacturer section](https://lincolnbinns.com/mwdownloads/download/link/id/231). No physical fit, load, thermal, acoustic or electrical tests have taken place.

[Source comparison, sample parts and supplier questions](sourcing.md) · [Model sizes](dimensions.csv) · [Slicer estimates](slice-estimates.csv) · [STEP files](../../mechanical/u-case/) · [Machine-readable dimensions](../../design/industrial/u-case-1.json)

## First sample

1. Order one clear silver U1S-108X160 if delivery is acceptable. The 160 mm length refers to rails. The body is 108 × 44.2 mm. Two printed ends at 4.8 mm each give 169.6 mm over the lips. Allow extra space for controls, screw heads, cable bends and feet.
2. Print [the 1.6 mm strip](1-bay/rail-gauge-1.6.stl) and [the 1.4 mm strip](1-bay/rail-gauge-1.4.stl). Run each through both ends of the same matching slot pair in the assembled case. At 99.3 mm width the nominal allowance on a 100 mm carrier is 0.7 mm total. Measure the first layer, edges, opposing slots and actual profile. Check the strip stays captive when pushed sideways. Do not force it. If only 1.4 passes, revise the full carrier before printing.
3. Print [the rear blank](1-bay/rear-blank.stl) flat side down. Overlay the supplied plate. Confirm the four Ø3.5 through holes on 101 × 37.2 mm centers. Confirm screw head seating and engagement through each 4.8 mm pad. Check the manufacturer's screw specification against the printed thickness. Stop if the head bears on the rim, if threads barely engage, or if tightening distorts the ends. The rear is undrilled for connectors until a harness is qualified.
4. Print the [Core tray](1-bay/Core-tray.stl) and [front](1-bay/Core-front.stl). The full-length tray slides in from one end and is captured between the two end plates. Its runners are 1.6 mm thick. The 159 mm length leaves 1 mm end play before tolerances. Check for binding, flex and rattle. The nominal boss height is 4 mm above the runners. Use an unpopulated board or coupon. Confirm solder-tail clearance, headroom, connector alignment and wire access. Ø2.5 mm pilots are fit trials for M3 thread forming in printed plastic. Test in scrap first.
5. Use [the shared controls and display specification](controls.md). Print the [3 mm strip](controls/fit-strip.stl), notch left. The B01 holes are Ø10.96, 11.16 and 11.36. The D trials are Ø6.0, 6.1 and 6.2 with 4.5, 4.6 and 4.7 across the flat. Fit the RV1 spacer, retained metal hub, common keyed guide and actual switch fixture. The nominal 300° proof requires a measured stop check.

The earphone opening is Ø10.1 through a 3 mm web for [REAN NYS230](https://www.rean-connectors.com/en/product/nys230-1). Check contact and insulation clearances on a real extrusion. The VU trial uses separate masks, guides and screwed rear retainers. The other screens, final glass and optical coupling still need samples. The six upward-facing diagnostic LEDs on Power are on 19 mm pitch. The 10 mm front pattern needs separate indicators or light guides.

## Choose the correct family

| Directory | Rails | Use |
| --- | --- | --- |
| [1-bay](1-bay/) | One 108 mm kit | Core, VU, Scope, Spectrum and matching trial trays for Core and VU |
| [paired](paired/) | Two 108 mm kits, 2 mm gap | Shared eight-hole Player front and rear. Test on the desk with support. The covers and center walls remain intact. Allow for a rear jumper. These printed plates are not lifting or rack brackets |
| [2-bay](2-bay/) | One continuous 218 mm body, custom width or narrowed covers | Player, Power or Amp. The 152 mm Power board uses this continuous cavity. The 228 mm stock kit is too wide in its supplied form |

Four bays occupy a 440 mm field. See the [rack supports, tolerance checks and rear mounting procedure](../dock/README.md). Keep desktop pads off rack assemblies.

The 98 × 31 mm screen envelope stays 5 mm from each side of a single bay. The 44.2 mm stock rail places it 6.6 mm from top and bottom. Two 47 mm VU apertures have a 4 mm bridge. The left Player screen and matching single bay are registered together. The dial center is at 87 mm on Core or 197 mm on Player, measured from the left system datum. Front and rear panels print outer face up with a 3 mm flat web and a 1.8 mm raised perimeter. Print a single material first. A light-colored rim is optional on dual-color machines.

## Manufacturing data

The [cover DXF](quote-only-cover-201x160-2mm.dxf) is one full-size closed rectangle in millimeters. Request two pieces only for the continuous 218 mm version. Confirm rail engagement, actual plate thickness, kerf, flatness, length and finish before placing an order. Rails are purchased parts. This package contains no invented extrusion geometry.

All 26 printable parts were sliced individually using Bambu Studio 02.09.02.65, X1 Carbon 0.4 mm, Generic PETG, textured PEI, 0.16 mm layers, 0.20 mm first layer, 3 walls and 15% sparse infill. Core front, rear, tray, grip, spacer, cap and guide total 46.12 g. Estimates exclude losses, metal parts and assembly. No printer was contacted.

| Tray | Bare PCB | Hole centers | Above-board allowance | Nominal remaining height |
| --- | --- | --- | ---: | ---: |
| Core | 80 × 70 | 72 × 62 | 24 including harness | 0.4 |
| VU | 92 × 99 | 82 × 89 | 17 | 7.4 |
| Power | 152 × 62 | 142 × 52 | 22 | 2.4 |

Dimensions in mm. From the lowest guide, subtract 4 for bosses, 1.6 for the board and the stated allowance from 30. Core has very little reserve. Measure mated harness height, cover bow and tails. With the 159 tray in a 160 rail, the minimum front and rear spaces are respectively 66 and 23 for Core, 41.5 and 18.5 for VU, 52 and 45 for Power. Gauge 1.6 in a 2 ±0.1 slot. A finished +0.25 strip leaves just 0.05 at the tight extreme. Select actual pairs for 0.15–0.45 total sliding clearance over the full travel, gauge lateral capture and reject binding or rattle. Leave all samples unpowered.

Regenerate with Python 3.12 and [pinned dependencies](../../mechanical/cad/requirements.txt). Run `python mechanical/cad/u_case.py`, then `python tools/check_u_case.py`. The active geometry is independent of the archived controls. Use [the offline slicer](../../mechanical/cad/slice_trials.ps1) with external profile and scratch paths to refresh estimates after changes. No machine commands are distributed.
