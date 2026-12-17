# Unda22 rear dock • first mechanical study

[Dimensions](dimensions.csv) · [Slicer estimates](slice-estimates.csv) · [Dock geometry](../../design/industrial/dock.json) · [STEP](../../mechanical/dock/) · [CAD source](../../mechanical/cad/dock.py)

Use these parts to try an **unpowered** layout on a bench. The plugs, contacts, cable routes, retainer clips, legends and speaker terminals in the images are installation studies. Mounting hardware, adapter inserts, contact ratings, isolation, wiring, a schematic and pin assignments still need engineering. There is no energized connection procedure in this package.

## From one meter to a stack

1. Start with a 108 mm case and the [meter plate](Meter-rear.stl). Its inward-facing port sits 16 mm from the end of the case. Turn the plate 180° in its own plane to switch sides. Keep the connector's key upright by indexing the insert separately. Add the [small adapter shell](meter-adapter.stl) to study the placement of a stereo input and a DC inlet for independent use. Its retainer and strain relief need development.
2. Place two cases side by side on 110 mm centers. The two port centers sit 17 mm either side of the seam center. Test the [carrier](carrier.stl) above the rear screws. Its four 2.7 mm clearances fall on a 52 × 17 mm rectangle. The 2.7 mm holes in the panels are clearances too. Test captive backing hardware and retention in scrap before loading the panel. Each row carries its own connectors and can be serviced separately.
3. Select the cover by actual row count. The [single](desk-1.stl) through [five-row](desk-5.stl) desktop covers assume 44.2 mm bodies and 3.45 mm pads, or 47.65 mm per row. A five-row unit stands 238.25 mm. Each cover is 61.6 mm wide and 18 mm deep. Its installed back surface is 20.3 mm beyond the rear lip, or 189.9 mm from the front lip. Leave further space for the plug bodies and cable bends. The [rack cover](rack-3.stl) instead uses 44.45 mm per row and needs a separate load-bearing frame. Never lift a stack by this dock.
4. Confirm room for the top and bottom retaining lugs. The end fasteners, clips, cable lanes and floating inserts in the render are illustrative. Confirm the actual harness can fit and bend without pinching. Verify removal without transferring lever loads to the electrical contacts. There is no provision for plugging the assembly under power.

## Rear view of the full desk configuration

| From top | Left from the rear | Right from the rear | What the dock needs to do |
| --- | --- | --- | --- |
| 1 | Player | Player | Link the two halves behind the common front. Route a stereo source to Core |
| 2 | Scope | VU | Supply separate fixed-level meter feeds |
| 3 | Core | Spectrum | Leave the USB-C opening accessible. Buffer the fixed feeds and provide a separate variable stereo output |
| 4 | Amp | Amp | Route a dedicated DC pair and the variable stereo signal. Leave the two speaker pairs outside the dock |
| 5 | Power | Power | Feed five low-current branches plus Amp from the external DC supply |

The full standalone scene shows one external supply lead and two stereo-system speaker cables, one per channel. A computer source adds its own USB lead. This arrangement assumes compatible branch loads, the proposed buffered audio interfaces and a working speaker amplifier. The nine small contact groups in the full illustration are reserved envelopes. They are not a connector recommendation. Amp and Power need distinct electrical keying and load verification. Do not join supply outputs. Wider four-column layouts require two carriers per row and an additional interconnect between pairs. That link and partially filled row supports remain open.

## Fit checks

- [Player](Player-rear.stl) matches the eight-hole **paired** 108 mm cases. [Power](Power-rear.stl) and [Amp](Amp-rear.stl) need one continuous 218 mm case each. [Core](Core-rear.stl) fits a single body. VU, Scope and Spectrum use the same meter part. Retain the original U-Case blanks until the plug geometry is settled.
- The CAD verifies the module port positions at ±17 mm in the illustrated stack, a 10.8 × 21.6 mm connector opening, the carrier mounting pattern, single-solid exports and mesh volume. An assumed 15 mm rear body leaves 8.5 mm before the bare board envelope in the modeled trays. Solder tails, wires, fasteners, housing tolerances, a live circuit, heat, load and signal integrity have not been verified.
- All 13 STLs sliced in Bambu Studio using the X1 Carbon 0.4 mm, Generic PETG and 0.16 mm reference profile, 3 wall loops, textured PEI. One five-row shell estimates 52.03 g. Print a short carrier and the single plate first. Print the cover outer face down. Inspect warping over the full length. No G-code is included.
- Regenerate in Python 3.12 with [the dependencies](../../mechanical/cad/requirements.txt) and `python mechanical/cad/dock.py` at the package root. The package includes the three unmodified rear STEP blanks used by the generator. Rerun slicing after changing any part.
