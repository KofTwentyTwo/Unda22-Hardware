# Unda22 industrial design

The [stock U-Case study](../../manufacturing/u-case/README.md) is the current mechanical proposal. It uses the [guide and plate dimensions](u-case-1.json) and inherits the controls, screen widths and horizontal spacing in [Series A](series-a.json). Both ends, button caps, dial, internal supports and trays are printed. An aluminum rail kit supplies the structure and covers. Hardware, switches, sockets, shafts, display windows and electronics are separate components.

On the U-Case the centerline is 22.1 mm above the case bottom. The display outline is 5 mm in from the sides and 6.6 mm from top and bottom. The end plate is 3 mm thick, with a 1.8 mm raised lip. Screw holes are on 101 × 37.2 mm centers per 108 mm kit. The U-Case study takes precedence over the earlier body dimensions below. Keep the through openings free of paint until the fit has been checked.

## Rear panels

The [dock register](dock.json) sets inward-facing port centers 17 mm either side of the two-bay centerline. Use one reversible meter panel, a row carrier and a removable central cover. Keep the external power input, USB-C port and speaker posts clear of the cover. The snap-on meter adapter occupies the dock port during standalone use. The [fit study](../../manufacturing/dock/README.md) explains the two pitches, reserved port envelopes and retention details still to resolve.

See the [desk and rack renderings](pcb-views/index.html) with the PCBs exposed and covered. For four bays across, compare [three rack arrangements](rack-bridge.html), the [PCB bridge study](pcb-bridge.html) and [fit notes and cable sources](rack-bridge.md). The horizontal bridge and side exits are pending fit trials.

## Earlier Series A envelope

A listener should find the same resistance, fingertip radius and actuation point every time they reach for a control. One shared dial and one shared pushbutton serve the whole system. Change the legend to give a control another job. Do not scale, recolor, relight or substitute the physical part on a single module.

The [Series A register](series-a.json) controls the drawing dimensions. Keep an approved physical control sample, a color chip and a print with its build direction together as the reference for later suppliers. None has been approved yet.

## Front elevation

The origin is the lower left of each panel. The display bay is 108 × 41 mm on a 110 × 44.45 mm grid. A double module is 218 mm wide. Use a 4 mm face and reserve 150 mm for the body behind the front datum. Feet, knobs, power and cable bends need their own clearance.

The main bezel starts 5 mm from each edge. Its 98 × 31 mm outline has a 1 mm lip and 1.2 mm corner radius. VU divides it into two 47 mm openings with a 4 mm bridge. Align the outside of those openings with the other bezels. Use the same left bay on Player. The smaller Core level readout is a control indication.

| Part | Center from bay left | Height above bottom | Applications |
| --- | ---: | ---: | --- |
| J01 | 13 mm | 20.50 mm | Core headphones |
| B01 | 13, 32, 54.5 mm | 20.50 mm | Player transport |
| B01 | 32 mm | 20.50 mm | Core mute |
| B01 | 13 mm | 20.50 mm | Power standby |
| K01 | 87 mm | 20.50 mm | Core and Player level |

Player controls start in the second bay. Both knobs land 197 mm from the stack's left edge. Every button has the same legend height and aperture. Only the glyph and word change. Orient legends to the user on both the desk and rack.

## What the hand meets

**K01** is a printed graphite dial with 40 broad ribs, a blind D socket and one 1 mm index recess for paint fill. Grip diameter is 24.62 mm. The visible depth is 13.02 mm. Use the same 270° arc and 25 scale marks. Round the knurl crests enough to avoid a sharp edge. Aim for a smooth, damped motion without clicks or loose end play. At assembly, align the index with the actual stop. A control that can rotate forever needs a different sensing strategy before it can use this indexed part.

**B01** is a printed 10.56 mm cap in an 11.16 mm aperture. Give the barrel a guided, nonmetallic bearing and a soft return stop. A finger should feel the switch release through the cap without a metallic clack or a scrape. Use an ivory transfer for the glyph after validating the switch and travel. Match Play, Stay, Move, Mute and Power, including their resting projection of 2.235 mm nominal. Keep any state lamp separate from the cap.

**J01** uses a [REAN NYS230](https://www.rean-connectors.com/en/product/nys230-1) 6.35 mm stereo jack, nickel washer and hex nut. The [manufacturer drawing](https://www.rean-connectors.com/media/14498/download/NYS230.pdf?v=1) is the dimensional reference. Relieve the rear of the 4 mm face to a local 2.50 mm web. Try a 10.10 mm through bore and a 20.70 mm rear clearance pocket. Verify washer seating, insertion, lead dress, plug clearance, nut access and sleeve-to-chassis continuity on a physical sample. Check grounding before connecting boards.

**Face and case.** Use matte dark polymer with a consistent edge radius, generous returns and a fine build texture. A second filament color on the raised lip is optional. Fit the same grip and button cap on every unit. Assess the completed control mechanism for torque and wobble. The plastic cap by itself cannot establish either.

## Qualification plan

The values below are design targets. Use finished parts with printed caps, bearings, production shafts and switches installed. Record the instrument, serial number, room temperature and individual readings.

| Test | Method | Target |
| --- | --- | --- |
| Damping | Measure starting and running torque at 10, 50 and 90% of travel in both directions at 6 rpm | 12–18 mN·m running, ≤22 mN·m to start |
| Wobble | Indicator on the grip through a slow sweep | ≤0.10 mm total indicated runout |
| Actuation | Force gauge at cap center and near four edges. Record the stroke to actuation and release | 1.6–2.4 N, 0.60–0.90 mm stroke, ≥0.45 N release |
| Return | Cycle adjacent modules mounted side by side. Check at rest and during a long press | No sticking, metal contact, chatter or visible lean |
| Finish | Compare faces in daylight and grazing light, rotate units between bays | Consistent surface texture, legible marks, flush edges |
| Endurance | Repeat the force, torque, finish and return checks after 10,000 operations on a sample | Inside the same bands with no loose fasteners or exposed metal |

An out-of-band observation requires a mechanical change or a documented revision to the shared standard. Recheck every module affected. Current face studies reserve space for the controls. Their stem, bushing, bearing, harness and fastening details still need sample parts and a tolerance study.
