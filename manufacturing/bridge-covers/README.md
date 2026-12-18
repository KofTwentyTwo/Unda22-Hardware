# Unda22 · PCB covers

Use these models to check the shape and spacing on an **unpowered** assembly. Each cover comes in STEP and STL at millimeter scale. There are four different parts. The graphite finish and printed marks in the images are surface treatments. The solids are plain.

## Desktop

The single `desk-5` shell spans five rows at 47.65 mm pitch. Use the same 61.6 × 230.2 × 18 mm shell as the desk fit kit. Center it on the seam. The two outer fasteners stay accessible. Place the horizon symbol over the name, both centered. In the rendering their centers sit 6.4 and 19.1 mm below the top row’s axis.

## 3U rack

Read left and right while looking directly at the **rear**. The two upright shells measure 61.6 × 128.5 × 18 mm each. The openings run through the inner returns so each shell can pass over a bridge. Use a separate frame to support the modules.

1. Space the upright centers 220 mm apart. Check the fit with a 250 × 20 × 1.6 mm dummy board centered across the top row, leaving the vent clear.
2. Check the left and right shells with their open sides facing each other. Allow for the 44.45 mm rack pitch. The original rack blank in the source directory will foul the bridge.
3. Check the separate 256 × 24.5 mm cap over the gap. The returns project into the space between shells. The narrowest nominal clearance between board and cap returns is 0.69 mm before manufacturing tolerances. Keep the mark and name together in the middle of the cap, symbol on the left.

The two white SVGs are brand references for a light ink on graphite. Proof the artwork against a physical sample before marking the parts. Check bed size, print shrinkage, tolerances, end clips, fasteners, board supports and removal access. The cap has no retention system yet. This study excludes wiring, connectors, component heights and electrical or thermal qualification.

## Regenerate the rack solids

Install the pinned CAD dependencies from `source/mechanical/cad/requirements.txt`. Set `UNDA_RENDER_WORK` to an absolute scratch directory. Run `python source/media/film/dock_parts.py` from the extracted directory. Inspect the generated STEP and STL files in the scratch directory under `pcb-parts`.
