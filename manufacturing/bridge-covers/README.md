# Unda22 · PCB covers

Use these models to check the shape and spacing on an **unpowered** assembly. Each cover comes in STEP and STL at millimeter scale. There are four different parts. The graphite finish and printed marks in the images are surface treatments. The solids are plain.

## Desktop

The single `desk-5` shell spans five rows at 47.65 mm pitch. Use the same 61.6 × 230.2 × 18 mm shell as the desk fit kit. Center it on the seam. The two outer fasteners stay accessible. Place the horizon symbol over the name, both centered. In the rendering their centers sit 6.4 and 19.1 mm below the top row’s axis.

## 3U rack

Read left and right while looking directly at the **rear**. The two upright shells measure 61.6 × 128.5 × 18 mm each. The openings run through the inner returns so each shell can pass over a bridge. Use a separate frame to support the modules.

1. Space the upright centers 220 mm apart. Check the fit with a 250 × 20 × 1.6 mm dummy board centered across the top row, leaving the vent clear.
2. Check the left and right shells with their open sides facing each other. Allow for the 44.45 mm rack pitch. The original rack blank in the source directory will foul the bridge.
3. Center the 272 × 25.6 × 19.74 cap over the top row. The board clears the cap returns by 1.24 and the shell sweep by 1.20 nominal. Use a 0.68 installed washer at each end. Secure the cap into two M2 × 3 brass inserts in the uprights with M2 × 6 low-profile screws at X ±132. Keep heads within Ø4 × 1.3. Check thread reach and pullout on scrap. Center the approved white mark and name on the graphite cap.

The two Ø2.4 standoff holes at each connector are at (−7.50, −7.60) and (+7.50, +7.60) in the rear view with Y down. Use 8 mm M2 spacers and low heads, maximum Ø3.5 heads, absolute maximum Ø4 spacer diameter. Use insulating hardware, gauge 8 ±0.127 separation at both ends and verify head seating away from traces. The 10.5 connector envelope leaves 7.6 − 5.25 − 2 = 0.35 to a maximum spacer. Allow ≤0.15 combined positional error and ≤0.10 footprint growth for 0.10 remaining. Fixture both boards, check fillets and guides under magnification and stop if alignment requires force. Fit boards, uprights and cap in order. Remove in reverse, pulling straight. The 0.68 cap gap allows 0.20 combined bow and 0.20 mounting error for 0.28 free space outside the seats. Verify physical retention, access, solder and flex. Recheck all gaps after installation.

## Regenerate the rack solids

Install pinned CAD dependencies from `mechanical/cad/requirements.txt`, set `UNDA_RENDER_WORK` to an absolute scratch directory and run `python media/film/dock_parts.py`. Inspect the solids under `pcb-parts`. The [three rack estimates](slice-estimates.csv) use the dock PETG profile. Rotate the 272 cap 45° in the bed plane to fit the reference bed. The Bambu Studio trial produced no warnings. No physical samples have been made.
