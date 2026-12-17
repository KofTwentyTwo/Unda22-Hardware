# Unda22 • stock rail fit kit

This is a bench fit study for the [Lincoln Binns U-Case 1](https://lincolnbinns.com/u-case-1.html). Buy the extruded rails and aluminum covers. Print the front and rear ends, board carrier, dial and button. Keep the original fasteners and end plates with the sample for measuring. The model uses the [manufacturer section](https://lincolnbinns.com/mwdownloads/download/link/id/231). No physical fit, load, thermal, acoustic or electrical tests have taken place.

[Source comparison, sample parts and supplier questions](sourcing.md) · [Model sizes](dimensions.csv) · [Slicer estimates](slice-estimates.csv) · [STEP files](../../mechanical/u-case/) · [Machine-readable dimensions](../../design/industrial/u-case-1.json)

## First sample

1. Order one clear silver U1S-108X160 if delivery is acceptable. The 160 mm length refers to rails. The body is 108 × 44.2 mm. Two printed ends at 4.8 mm each give 169.6 mm over the lips. Allow extra space for controls, screw heads, cable bends and feet.
2. Print [the 1.6 mm strip](1-bay/rail-gauge-1.6.stl) and [the 1.4 mm strip](1-bay/rail-gauge-1.4.stl). Run each through both ends of the same matching slot pair in the assembled case. At 99.3 mm width the nominal allowance on a 100 mm carrier is 0.7 mm total. Measure the first layer, edges, opposing slots and actual profile. Check the strip stays captive when pushed sideways. Do not force it. If only 1.4 passes, revise the full carrier before printing.
3. Print [the rear blank](1-bay/rear-blank.stl) flat side down. Overlay the supplied plate. Confirm the four Ø3.5 through holes on 101 × 37.2 mm centers. Confirm screw head seating and engagement through each 4.8 mm pad. Check the manufacturer's screw specification against the printed thickness. Stop if the head bears on the rim, if threads barely engage, or if tightening distorts the ends. The rear is undrilled for connectors until a harness is qualified.
4. Print the [Core tray](1-bay/Core-tray.stl) and [front](1-bay/Core-front.stl). The full-length tray slides in from one end and is captured between the two end plates. Its runners are 1.6 mm thick. The 159 mm length leaves 1 mm end play before tolerances. Check for binding, flex and rattle. The nominal boss height is 4 mm above the runners. Use an unpopulated board or coupon. Confirm solder-tail clearance, headroom, connector alignment and wire access. Ø2.5 mm pilots are fit trials for M3 thread forming in printed plastic. Test in scrap first.
5. Use the [control strip](controls/fit-strip.stl). Read from the notched end with the notch on the left. The three B01 holes are 10.96, 11.16 and 11.36 mm. The D-shaft trials are 6.0, 6.2 and 6.4 mm. Measure the actual shaft and flat. Print [K01](controls/K01.stl) shaft end down and [B01](controls/B01.stl) flange down. The 24.62 mm grip has 40 ribs. The 10.56 mm button has 0.30 mm radial clearance before tolerances. The pots, switches, spring return, travel and torque still need qualification. The proposed 300° potentiometer does not match the 270° scale. Do not mark the scale yet.

The earphone opening is a provisional 10.1 mm bore through a 3 mm web for [REAN NYS230](https://www.rean-connectors.com/en/product/nys230-1). Check loaded plate flex, nut access, contact clearance and plug insertion. Verify electrical isolation and grounding expressly. Polymer will not bond the jack to the case. The 25 × 13 mm Core window and larger display openings reserve space. Actual glass, bezels, moving coils and switch supports are still to be selected.

## Choose the correct family

| Directory | Rails | Use |
| --- | --- | --- |
| [1-bay](1-bay/) | One 108 mm kit | Core, VU, Scope, Spectrum and matching trial trays for Core and VU |
| [paired](paired/) | Two 108 mm kits, 2 mm gap | Shared eight-hole Player front and rear. Test on the desk with support. The covers and center walls remain intact. Allow for a rear jumper. These printed plates are not lifting or rack brackets |
| [2-bay](2-bay/) | One continuous 218 mm body, custom width or narrowed covers | Player, Power or Amp. The 152 mm Power board uses this continuous cavity. The 228 mm stock kit is too wide in its supplied form |

A 110 mm pitch gives four bays in 440 mm before rack ears. The 44.2 mm rail leaves 0.25 mm per 44.45 mm rack pitch. Use independent side support for the rack and verify actual height, tolerance accumulation, loading, screw access and ventilation. There is no allowance here for an interleaved shelf or desktop feet in a 1U row. Separate desk spacers and rack mounts need testing.

The 98 × 31 mm screen envelope stays 5 mm from each side of a single bay. The 44.2 mm stock rail places it 6.6 mm from top and bottom. Two 47 mm VU apertures have a 4 mm bridge. The left Player screen and matching single bay are registered together. The dial center is at 87 mm on Core or 197 mm on Player, measured from the left system datum. Front and rear panels print outer face up with a 3 mm flat web and a 1.8 mm raised perimeter. Print a single material first. A light-colored rim is optional on dual-color machines.

## Manufacturing data

The [cover DXF](quote-only-cover-201x160-2mm.dxf) is one full-size closed rectangle in millimeters. Request two pieces only for the continuous 218 mm version. Confirm rail engagement, actual plate thickness, kerf, flatness, length and finish before placing an order. Rails are purchased parts. This package contains no invented extrusion geometry.

All 21 STL files were sliced individually with Bambu Studio 02.09.02.65 using an X1 Carbon 0.4 mm reference profile, Generic PETG, textured PEI bed, 0.16 mm layers, 0.20 mm first layer, 3 wall loops and 15% sparse infill. No printer was contacted. Estimates exclude physical setup, color changes, losses and reprints. The Core front, rear, tray and two controls total about 43 g. Use local profiles for any real print. No machine commands are distributed.

| Tray | Bare PCB | Hole centers | Assumed tallest part | Nominal remaining height |
| --- | --- | --- | ---: | ---: |
| Core | 80 × 70 | 72 × 62 | 16 | 8.4 |
| VU | 92 × 99 | 82 × 89 | 17 | 7.4 |
| Power | 152 × 62 | 142 × 52 | 19 | 5.4 |

All dimensions in mm. The height budget uses the supplier's 30 mm lowest-slot allowance, less 4 mm bosses, a 1.6 mm board and the assumed component height. Harnesses, mated connectors, solder tails, warpage and airflow need physical checks. Leave the samples unpowered. Any eventual amp heat path must be engineered separately.

To regenerate from the project root use Python 3.12 and [these dependencies](../../mechanical/cad/requirements.txt). Run `python mechanical/cad/u_case.py` then `python tools/check_u_case.py`. The controls reuse K01 and the fit strip from the Series A STEP sources. Rerun slicing if any CAD changes. The optional [render script](../../mechanical/cad/render_fit.py) requires Blender's bpy Python module, tested with 5.2.6. It only loads the printable STL geometry.
