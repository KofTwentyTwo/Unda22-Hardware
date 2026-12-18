# Unda22 · Four-bay rack bridge

[Compare the three rear views](rack-bridge.html) · [Current dock](../../manufacturing/dock/README.md) · [Board allocations](../../hardware/system.json)

This is a routing proposal for an unpowered fit trial. The [existing model](dock.json) has no side windows or horizontal bridge. Its reserved contact blocks do not specify a mating connector. The sketches show individual circuits as lines. They are not a pinout or wiring instructions.

## Common rack geometry

A 440 mm field has four 110 mm bays between the ears. Measure from the left edge of the field when standing behind the rack. The removable docks sit at 110 and 330 mm. Each covers two adjacent bays. Their module port centers are at 93, 127, 313 and 347 mm. Keep the same module orientation used in the paired stack. Rotate the reversible meter plate and index its insert separately where needed.

Fit two **rack** covers and a third removable piece that spans the top row. The covers are each 61.6 mm wide. The straight gap between them is 158.4 mm. The bridge needs overlapping ends or clips and exits through the two inner cover walls. In the wired option, free cable length depends on where the headers sit and where the wires bend. Neither 158.4 mm nor 220 mm is a cut length. For that option, split the bridge into an audio channel and a DC channel. Give each end a small board with separately keyed headers so the horizontal section can be replaced without opening a module.

The carrier supports the cases and the dock across the vent. The plastic bridge takes no rack load. The 44.2 mm bodies leave only 0.25 mm nominal clearance per 44.45 mm rack row. Check a physical carrier before assuming a shelf will fit between rows. Keep desktop pads off the rack assemblies. Check ventilation with the cover and bracket in place.

## Choose the order before making a harness

| Example, from the front | Inside the horizontal span | At the sides |
| --- | --- | --- |
| 1U · Power / VU / Core | Two individually protected DC pairs from Power to Core and VU | The short fixed stereo feed stays with Core and VU. USB and DC remain accessible. This is the first sample. |
| 1U · VU / Scope / Spectrum / Core | Two separate buffered stereo feeds for Scope and VU | Spectrum is next to Core. Provide four DC feeds from adapters or a Power unit elsewhere. No room for Power in this row. |
| [3U · Full rack](../../hardware/system.json) | Player to Core and Core to Amp on separate stereo lines. Independent DC pairs for Player and Amp | Core and the three meters share one side. The Player jumper stays on the other side. Speaker cables leave Amp directly. |

In the 1U sample, placing Core in the opposite pair can put USB at about 251 mm from the rear left edge. This falls inside the span. Keep the order above or offset the bridge after a plug clearance check. A layout that fits by width alone may need another bridge position. The two stereo links in the full rack carry signals in opposite directions. The four-single setup needs both links in the same direction. For the wired trial, provide removable, labeled patch leads at the ends for those assignments. Never parallel source outputs. A different module order may require a different harness.

## PCB option for the next fit trial

[Inspect the PCB bridge and its depth](pcb-bridge.html). Keep the rack carrier as the structural support. Place one vertical circuit board in each two-bay dock. A removable horizontal board plugs onto both from the rear. All three can be passive. For a fixed single-row kit, one continuous PCB could replace all three. Over the four port centers the minimum center-to-center span is 254 mm, plus the connector bodies, edge clearance and mounting features. A continuous board ties the kit to that layout.

For the modular option, try a 250 × 20 mm bridge with connector centers 220 mm apart. It overlaps each dock and needs new inner cover openings. The drawings are routing and depth studies. They do not define a footprint, pin assignment or production assembly.

- Carry two independent point-to-point stereo paths and two independent DC feeds, each with a return. In the full rack, stereo runs from Player to Core and from Core to Amp. The two DC feeds serve Player and Amp. Keep the amplifier current out of the audio returns. Allow for extra contacts for controls and grounds. Preserve individual branch protection in Power.
- The same straight-through bridge can serve other layouts if the dock boards assign its endpoints. In the Power / VU / Core row, the DC feeds serve Core and VU and the audio stays local. For four singles, two buffered meter signals cross in the same direction. Use keyed, layout-specific dock boards for the first revision. A passive bridge alone cannot detect a module or switch between sources. Never connect two driven outputs.
- A fully cable-free interconnect also needs board-mounted mating connectors on each module. The present rear ports are mechanical placeholders. The existing Rev A boards still need wiring or redesigned I/O boards. Desk and rack boards use different row pitches. The external supply, speaker leads and optional computer USB cable remain.
- For a fit sample, evaluate [Hirose FX23L](https://www.hirose.com/en/product/series/FX23L) between the dock and bridge PCBs. The 20-signal version adds four power contacts. Each end would use FX23L-20P-0.5SV8 and FX23L-20S-0.5SV. These are bridge parts only. Verify the specific mating pair, contact temperatures, current capacity with all circuits loaded and insertion forces before selection. Follow the [Hirose design guide, sections 3-8, 4-3 and 5-2](https://www.hirose.com/en/product/document?documentid=0001357708&documenttype=Guideline&lang=en&series=FX23) for common orientation, parallel mating and spacer tolerances. Provide guides, positive stops and independent fasteners. Disconnect power before fitting or removal.
- In the [scene model](../../media/film/studio.py), the rear cover face is 22.1 mm from the panel and the carrier projects 6.6 mm. Subtract the [2 mm cover wall](../../mechanical/cad/dock.py) to get 13.5 mm between nominal surfaces. Two assumed 1.6 mm boards and an 8 mm mating height leave 2.3 mm before supports, keepouts and tolerance. Rework the existing clip, screw and plug volumes. Check a two-end sample at full separation before ordering boards. Increase depth if needed.
- Verify alignment on the rack bracket, including at the vent. After layout, check voltage drop, heating, crosstalk and hum with the amplifier loaded, the meters operating and USB connected. Keep the fixed meter buffers and volume-controlled amplifier feed in Core. The passive bridge provides neither function.

## Inspect the rendered assemblies

The [desk and rack gallery](pcb-views/index.html) shows the same ink, polymer ends, rail shapes and controls as the film. Select PCB, Covered, Front or Detail. Bridge off reveals the two candidate sockets. The desk has a five-row board on 47.65 mm centers. In the 3U rack there are two 44.45 mm pitch boards behind the four-bay frame. The horizontal board is 250 × 20 × 1.6 mm with connector centers 220 mm apart. The walnut surround is a presentation choice.

The existing rack covers intersect that board. The [cover study](../../media/film/dock_parts.py) makes handed side openings and a separate 256 mm cap. It checks the solid board envelope against both shells and the cap. The nominal tightest clearance between the board and cap returns is 0.69 mm. This check excludes solder, connectors, thermal expansion, clips, mounting tolerances and flex. The visualization uses a placeholder rear connector and illustrative PCB artwork. The actual circuits still require layout, electrical tests and a physical fit sample. The original downloadable cover files are unchanged.

To reproduce the images, follow the [film environment setup](../../media/film/README.md). From `media/film`, run `python dock_parts.py` in the [CAD environment](../../mechanical/cad/requirements.txt), then switch to the Blender Python environment. Keep `UNDA_RENDER_WORK` set to the same absolute directory throughout. Render with `python dock_study.py --set rack --shot open --frames 3101 --width 3200 --samples 56 --quality OPENIMAGEDENOISE --folder pcb-views`. The [render script](../../media/film/dock_study.py) takes `desk` and `rack` for the set and `open`, `closed`, `front` or `detail` for the shot. Use `removed` with the rack for the board-off view. The gallery uses the full-size JPEG exports. Keep lossless PNG masters outside the repository. [Scene and materials credits](../../website/notes/film.md).

## Cable option for bench work

These are existing PCB connector families and candidate bridge parts. None has been qualified for blind mating to the module ports.

| Purpose | Source | Sample quantity or use |
| --- | --- | --- |
| Two 1U power jumpers | [JST ASXHSXH22K254](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASXHSXH22K254/9961919) and [XHP-2](https://www.digikey.com/en/products/detail/jst-sales-america-inc/XHP-2/555485) | Four 254 mm, 22 AWG, double-ended pre-crimped wires and four two-position housings. Each jumper needs two wires and two housings. Mark both ends for polarity and branch since these wires are black. Matching board headers are additional. |
| Amp branch across the 3U bridge | [JST ASVHSVH16K254](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASVHSVH16K254/9924198) and [VHR-2N](https://www.digikey.com/en/products/detail/jst-sales-america-inc/VHR-2N/608624) | Two 254 mm, 16 AWG pre-crimped wires and two housings. Trial for the horizontal segment only. The vertical sections need separate leads. |
| Stereo audio | [Mogami W2330 from Redco](https://www.redco.com/Mogami-W2330.html) | One shielded run per channel. Plan two runs for a stereo feed, four for two feeds. Trial solder pads with a jacket clamp and a service loop. Confirm shield termination and noise on the bench. |
| Production | [PCBWay Assembly](https://www.pcbway.com/quotesmt.aspx) under Additional Options, Cable Wire Harness Assembly | Request a quote after measuring one first article. Send a dimensioned harness drawing, contact and housing part numbers, wire spec, connector face views, pin table, labels, strain relief and continuity / shorts test requirements. |

The 254 mm jumpers let us try different header spacing. Check latch access and slack with string before committing. The [JST XH drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) shows a 9.8 mm mounted height. The [upright VH](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf) takes 16.5 mm. A 2 mm face in the existing 18 mm shell leaves at most 16 mm inside the shell before any board, plugs or keepouts. Trial a [side-entry S2P-VH](https://www.digikey.com/en/products/detail/jst-sales-america-inc/S2P-VH/9924227) on a new bridge board. Check its footprint, mating direction and wire bends. Increase cover depth if needed.

The [Core board](../../hardware/boards/Core/README.md) has one passive fixed tap. Start with [one VU](../../hardware/boards/VU/README.md). Three simultaneous meters require buffering and Amp needs a separate volume-controlled output. The [Power board](../../hardware/boards/Power/README.md) allocates Amp its own branch. The actual amplifier and power budget still need validation. For this study leave all power disconnected. Verify keying, polarity, continuity, isolation between unrelated nets and strain relief before any electrical evaluation.
