# Unda22 industrial design

The [U-Case geometry](u-case-1.json), [shared control register](series-a.json) and [dock register](dock.json) define **mechanical assembly B**. Revision A of the face family supplies horizontal control centers, grip sizes, cap projections and screen alignment. Its earlier 41 mm enclosures and the inset tube study have separate mating parts. Keep them out of this assembly.

All dimensions are in millimeters. The [front, section and rear installation drawing](family.svg) shows how the registers meet. The axis is 22.1 above the case bottom. Use the left outer face of each 108 mm body as the front-view origin, with X right and Z up. Use a fresh origin at the rear left when standing behind the unit. A through feature at front X maps to width minus X at the rear. The flat web, 3 thick, is the seating datum. The rim projects another 1.8.

| Front | Body and aperture | X positions from the left body edge |
| --- | --- | --- |
| VU | 108 with two 47 × 31 rebates, 4 center web | 28.5 and 79.5 |
| Scope, Spectrum | 108 with one 98 × 31 aperture | 54 |
| Player | Paired 108s on 110 centers, or one continuous 218 | Screen 54, PLAY 123, STAY 142, MOVE 164.5, LEVEL 197 |
| Core | 108 with a 25 × 13 control readout | PHONES 13, MUTE 32, readout 54.5, LEVEL 87 |
| Power | Continuous 218 with six Ø3 indicator apertures | Standby 13, lamps 84 through 134 at 10 pitch |
| Amp | Continuous 218 with two Ø3 indicators and 27 vents | Lamps 77 and 90, vents 105 through 203.8 at 3.8 pitch |

The display perimeter starts 5 from each side of a single bay and 6.6 from the top and bottom. Player uses the same left-bay geometry. Protect a 1 mm black internal mask around the large active pictures. The VU mask has a smaller optical opening for a physical movement. Inspect the four actual lit corners from the seated position before ordering glass. The Core readout is intentionally smaller.

## The shared control set

Fit the same K01 grip, brass hub, spacer, B01 barrel, guide and switch stack wherever each appears. Keep one physical master for each finish and control. Use [the assembly sequence and test limits](../../manufacturing/u-case/controls.md). The mechanical trial keeps the 24.62 diameter, 40 ribs, 13.02 dial projection, 10.56 button barrel and 2.235 resting projection. The scale proof has 25 marks on a nominal 300° arc. Register it to the measured stops before marking any panel. The original 270° proof does not apply to this candidate.

Put every button legend on the same horizontal line, 11.0 above the case bottom. Use the same centerline, letter size, cap mark, matte finish and warm white ink across all units. Reserve vertical space below the dial for LEVEL. The active phone jack is a [REAN NYS230](https://www.rean-connectors.com/en/product/nys230-1) with its supplied metal hardware. The panel has a straight Ø10.10 hole through the 3 mm web. The 2.5 mm relief is specific to the older 4 mm face.

## Installation

- [U-Case kit](../../manufacturing/u-case/README.md) covers extrusion, fasteners, display masks, trays, cable space and incoming inspection.
- [Rear dock](../../manufacturing/dock/README.md) gives the two row spacings, front and rear support plates, carrier hardware, reversible meter plate and positive cover retention.
- [PCB cap](../../manufacturing/bridge-covers/README.md) covers the removable board, spacers and retention hardware. Compare [the section](pcb-bridge.html) and [routing studies](rack-bridge.md).
- [Earlier renders](pcb-views/index.html) show surface treatment and arrangement. They predate the revised guides, spacer fasteners, rack plates and retained cap. Use the registered CAD dimensions for fabrication.

No physical master, load result, thermal result or electrical qualification has been accepted. All trial dimensions below apply only to a supported, unpowered fit assembly.
