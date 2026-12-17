# Off-the-shelf cases and print services

Checked on 17 December 2026. Listed prices are indicative, in the seller's currency, with delivery, tax, stock and any modification charge to be confirmed. No order, supplier contact, CAD upload or quote submission has been made.

## What I would buy for the first build

One [Lincoln Binns U-Case 1](https://lincolnbinns.com/u-case-1.html), part **U1S-108X160**, plus the [1.6 mm test strip](1-bay/rail-gauge-1.6.stl) printed at home. The extruded 6063-T6 rails carry the PCB guides and mounting slots. A pair of 2 mm aluminum covers and self-tapping screws come with the kit. Save the supplied end plates as drilling templates. Our printed ends replace them. This avoids machining a first set of rails. The [dimensioned drawing](https://lincolnbinns.com/mwdownloads/download/link/id/231) specifies 44.2 mm height, 2 mm card slots and a width 8 mm greater than the nominal PCB width.

[KGA's price table](https://kgaenclosures.com/lincolnbinns/u-case1enclosures.php) lists the 160 mm deep kits below. The manufacturer configurator returned the same unit values. The base price displayed before selecting both dimensions is for a shorter variant.

| Route | Catalog parts | Outside width | Kit cost | What to modify |
| --- | --- | ---: | ---: | --- |
| Core or VU | 1 × U1S-108X160 | 108 mm | £13.10 | Replace the ends and add the matching tray |
| Player on two bodies | 2 × U1S-108X160 | 218 mm with a 2 mm gap | £26.20 | Print shared eight-hole ends. Link electronics at the rear |
| Standalone wide trial | 1 × U1S-168X160 | 168 mm | £18.37 | Can take a nominal 160 mm carrier. Would need new ends and tray, and leaves extra bay width |
| One continuous wide cavity | 1 × U1S-228X160 | 228 mm stock | £21.51 | Narrow both covers by 10 mm for a 218 mm body, or request a factory width |

The 228 mm case overlaps neighboring bays. On a 110 mm pitch, two bays with the normal gap occupy 218 mm. The [factory custom program](https://lincolnbinns.com/custom-enclosures/custom-aluminium-enclosures/custom-u-case-enclosures.html) supports different widths using its rail profile. Ask for **218 mm outside width**, 160 mm rail length, 210 mm nominal carrier, 201 mm nominal covers and no end plates. Confirm the final cover sizes against an actual kit before cutting. Standard panel ends, edges and finish can differ. A joined pair of narrow cases cannot pass a 152 mm board through its center walls.

## Other sources screened

| Source | What the supplier offers | Decision for this system |
| --- | --- | --- |
| [Hammond 1455L1602 at DigiKey US](https://www.digikey.com/en/products/detail/hammond-manufacturing/1455L1602/1090709) | Natural extrusion, plastic ends, US $32.62 at one in the listing consulted. [Section drawing](https://www.hammfg.com/files/parts/pdf/1455L1602.pdf) shows 103 × 30.51 mm, 160 mm long, 100 mm card guides | Best US sample for a slim, closed tube. Both the screw spacing and vertical envelope need different printed parts. Keep the four factory screw channels |
| [Hammond 1455R1601 at DigiKey US](https://www.digikey.com/en/products/detail/hammond-manufacturing/1455R1601/724256) | [Drawing](https://www.hammfg.com/files/parts/pdf/1455R1601.pdf) gives 165 × 30.51 mm and 160 mm card guides | Fits the Power board width on paper. Its height budget is tight and two L bodies are wider than one R |
| [Isel USA 10 × 42 side rail](https://www.isel-us.com/enclosure-extrusion/side-enclosure-extrusions) | [G122010 stock](https://www.isel-us.com/enclosure-extrusion/side-enclosure-extrusion/10-42-3m) in long lengths or custom cuts, M3 corners and built-in guides, covers up to 1.6 mm thick | Best US rail route. Cut four 160 mm rails to try both widths from one 1 m section. A different cover and end pattern is required. Confirm groove sizes against the supplier DXF and a sample before designing the inserts |
| [Lincoln Binns E-Case B and C](https://lincolnbinns.com/custom-enclosures/custom-aluminium-enclosures/custom-e-case-enclosures.html) | Closed sections, 100 mm carrier, factory length options | B allows 18.6 mm over a board and needs a low mount. The 45 mm C misses the 44.45 mm pitch. See the [section drawing](https://lincolnbinns.com/mwdownloads/download/link/id/180) |
| [Lincoln Binns UnioBox](https://lincolnbinns.com/blog/UnioBox-Range-of-Enclosures) | Related side-rail kits for 100 through 220 mm carriers | Smallest height in this range is 66 mm. Consider only for a taller module |
| [Takachi EXS106-31](https://www.takachi-enclosure.com/products/EXS) | Cut-to-length tube, 106 × 31 mm, 88.7 mm usable width | A candidate for the 80 mm Core board. Too narrow for 92 mm VU. The next height is 46 mm |
| [Bud EXN](https://www.budind.com/series/nema-ip-rated-boxes/exn-series-extruded-alumimum-enclosure/) | Gasketed extruded cases with integral card guides | Useful if sealing is needed. Substituting our own ends invalidates assumptions about the enclosure rating. No paired grid verified |
| [Fischer Elektronik](https://www.fischerelektronik.de/en/latest-news/news/releases/miniature-aluminium-casings-for-160mm-european-format-cards/) | Two interlocking extruded halves for 160 mm cards, natural or black | Another Power candidate. Request cross section and US delivery first |
| [Sorbus F1632](https://sorbusdesign.com/enclosures/aluprofiles/aluprofile-enclosures-170x40/) | 165 × 33 mm, four guides, 160 mm PCB, 26 mm interior | Low-profile alternative with the same wide-bay mismatch |
| [Protocase](https://www.protocase.com/products/electronic-enclosures/extruded-aluminum-enclosures/) | 43.688 mm 1U rail height, made to specified width and length, quantity one | Consider if purchasing a fabricated shell to size is preferable to modifying a kit. Check tolerances with the tray |
| [ModuShop Galaxy](https://modushop.biz/site/index.php?product_id=242&route=product%2Fproduct) | Hi-fi enclosures using side sections and metal panels | The GX243 size checked is 230 × 230 × 40 mm. More depth and width than this stack requires |

Plain [OnlineMetals rectangle tube](https://www.onlinemetals.com/en/buy/aluminum/1-5-x-4-x-0-125-aluminum-rectangle-tube-6061-t6-extruded/pid/20842) remains an alternative for a scratch build. It has no guide slots or corner screw channels.

## PCBWay and other fabrication options

| Supplier | Send for quotation | Important limits |
| --- | --- | --- |
| [PCBWay 3D printing](https://www.pcbway.com/rapid-prototyping/3d-printing/) | A pair of test strips and one control fit strip first. Request MJF HP PA12 in dark finish, with the actual finish and dimensional inspection specified. For home printing the examples use PETG | Their published general MJF tolerance is ±0.25 mm below 100 mm and ±0.25% above 100 mm. At 208.9 mm this is about ±0.52 mm. Ask about flatness and local hole tolerances separately |
| [PCBWay sheet cutting](https://www.pcbway.com/rapid-prototyping/Sheet-metal/sheet-cutting.html) | Two nominal 201 × 160 × 2 mm aluminum covers from the DXF after confirming the stock part | Specify 5005 to match the kit if available, otherwise request a 5052 sample. Compare thickness, cut edge, color and fit after anodizing. Prefer the donor covers if the finish needs to match |
| [PCBWay CNC](https://www.pcbway.com/rapid-prototyping/cnc-machining/CNC-Milling.html) | Repeatable finishing of sheet edges or future custom metal heat spreaders | I found no stock slotted U-Case equivalent with a dimensioned rail profile on PCBWay. Milling an entire box would lose the low-tooling advantage |
| [JLC3DP MJF](https://jlc3dp.com/capabilities/3d-printing-service/multi-jet-fusion) | A second quote for the same test parts in black PA12 | Published typical tolerance ±0.3 mm below 100 mm and ±0.4% above. At 208.9 mm this is about ±0.84 mm. A complete tray needs a measured trial |
| [JLCCNC](https://jlccnc.com/sheet-metal-fabrication) and [SendCutSend US](https://sendcutsend.com/materials/5052-aluminum/) | Alternate flat covers if the measured sheet gauge is available | Check actual stock thickness before sending a drawing. US sheet gauges are not necessarily equivalent to 2.0 mm |

At 1.6 mm nominal, a strip with a +0.25 mm thickness error is already 1.85 mm in a 2 mm slot. A 2 mm slot at 1.90 mm leaves 0.05 mm in that example. Print the smaller coupon too. Test both ends and full travel. A coupon checks cross section, while a full tray checks bow and twist.

## First print request

For comparable quotes, extract the three STL files in `Unda22-print-samples.zip` or select the same three files from the main kit. Upload individual models in millimeters to the chosen print service. No electronics or enclosure CAD is needed.

| Part | Quantity | Nominal size in mm | What to check after finishing |
| --- | ---: | --- | --- |
| [Rail gauge](1-bay/rail-gauge-1.6.stl) | 1 | 99.3 × 12 × 1.6 | Width, thickness and full sliding travel |
| [Thin rail gauge](1-bay/rail-gauge-1.4.stl) | 1 | 99.3 × 12 × 1.4 | Compare binding with the 1.6 mm strip |
| [Control strip](controls/fit-strip.stl) | 1 | 92 × 20 × 4 | Button and shaft fit after finishing |

> Please quote one of each supplied part in MJF PA12, black, with standard depowdering. Identify any extra finishing, minimum order, delivery and tax separately. Please confirm that both thin strips can be built without thickening, scaling or adding a coating. Flag flatness or tolerance concerns before production. Please price inspection of finished thickness at both ends and the center separately.

Print the same set locally in PETG if available. Record finished sizes by process and supplier. Confirm travel with a full-size tray in the chosen material before ordering repeated parts.

## Enclosure quote request

> Please quote one U1S-108X160 kit and an optional second identical kit. Separately quote one 218 mm outside-width U-Case 1 with the same 160 mm side extrusions, 210 mm carrier allowance, and top and bottom plates only. Please confirm actual cover size and thickness, end screw drawing and effective thread engagement with a 4.8 mm printed fixing pad, guide spacing, minimum groove depth and opening, remaining clearance with a tray in the lowest guide, lead time, US delivery and price breaks at 10 and 50. Please give the minimum sample order and identify any additional cutting or handling fees.
