# Shared controls and display hardware · mechanical B

Use this stack on Core and Player. The same B01 barrel, guide, follower and switch apply to transport, mute and standby. Dimensions are millimeters unless noted. Quantities below are per control. They are unpowered fixture candidates. Supplier measurements and physical acceptance are outstanding.

## K01 level dial

| Item | Quantity | Detail |
| --- | ---: | --- |
| [Grip](controls/K01.stl) | 1 | Matte graphite PETG fit sample, Ø24.62, 40 ribs, 0.32 tapers, 1 wide engraved index |
| [Hub](../../mechanical/u-case/controls/K01-hub.step) | 1 | Turned brass, Ø14 × 10, finish the D bore to the measured shaft and tap the radial Ø2.5 pilot M3 × 0.5 |
| Set screw | 1 | M3 × 4 flat point, 1.5 hex key through the Ø2.5 grip access |
| [Spacer](controls/RV1-spacer.stl) | 1 | Recessed polymer support, 7.2 deep with 2.6 shoulder |
| RV1 | 1 | [Alps Alpine RK09712200HA](https://tech.alpsalpine.com/e/products/detail/RK09712200HA/), 20 long shaft, dual 10 kΩ, no detent |
| LevelCard | 1 | Solder all six RV1 lugs to the 18.5 mm square support PCB. Fit the XHP-6 harness with independent strain relief and check the board clears the spacer. |
| Fasteners | 1 set | M7 × 0.75 nut and washer within Ø12 × 3.2 combined, two M2 × 14 90° countersunk screws with heads ≤4.4, two Ø5 washers and two locking nuts |

1. Inspect [Alps drawing 2 on page 2](https://tech.alpsalpine.com/cms.media/product_catalog_rv_01_rk097_en_d953249ce7.pdf#page=2). Measure the shaft, shoulder, 12 long flat and 7 long threaded bush. The nominal Ø6 shaft is 4.5 across the flat. The [3 mm coupon](controls/fit-strip.stl), notch left, checks Ø6.0, 6.1 and 6.2 with respective across-flat sizes 4.5, 4.6 and 4.7. Inspect the finished metal bore independently.
2. Seat the potentiometer behind the spacer through its Ø7.3 hole. Fit the washer and nut inside the Ø14.4 pocket with a thin-wall driver. Leave the bush recessed. Bolt this assembly behind the 3 web using the two holes 18.3 apart. Keep screw heads flush within 0.05. Do not use the solder pins as a mechanical support. Secure a strain relief before attaching any harness.
3. Print the grip with the hub recess down. Clear any bridging sag, including along the index. Gauge the Ø14.3 pocket. Align the radial service hole with the threaded hole and bond the brass in a concentric jig, flush at the rear. A 0.15 nominal radial adhesive gap needs a coupon with the actual polymer, brass preparation and manufacturer cure schedule. Keep adhesive out of the socket and screw. Hold this operation until the adhesive and joint strength have been tested.
4. Fit the screw from inside the hub assembly before bonding, backed clear of the bore, or thread it from the outside of the bare hub before insertion. Install the completed grip on the shaft. Use a 0.62 feeler at the rear edge and clamp on the flat. Set and torque the fastener on a spare assembly first. Check for slip in both directions. Remove the feeler and verify instrumented runout.
5. The shaft tip sits 20 − 10.2 = 9.8 forward of the outer web. The hub ends at 10.62 and the pocket at 10.82. The 0.82 hub-end margin and 1.02 pocket margin accommodate a trial ±0.20 shaft projection error and ±0.10 grip setting error. The bush stops 3.2 behind the web, clearing its inner face by 0.2. Require ≥0.1 after measuring actual parts. Reject an assembly that rests on the bush, nut or shaft end.
6. Use the [300° proof](controls/K01-scale-300.dxf) only after measuring both mechanical stops. Its center is the shaft axis. Up is mid-travel and X is right. The thin marks run at 12.5° increments. Set the shaft to half its actual travel and clock the potentiometer in the support before locking its nut. If the stops differ from ±150° by more than 1°, sort the part or revise the common proof. Do not individually rescale panels.

The supplier specifies 300° ±5° and 2–25 mN·m. This range extends outside the family targets. Sort the assembled controls. Match metal bores to actual shafts with 0.015–0.05 diametral play, 0.02–0.06 additional across-flat space and ≤0.025 concentricity error between grip and hub measured as total indicated runout. The nominal model has Ø6.05 and 4.55 across the flat. Check the grip directly after clamp-up and cycling.

## B01 button

1. Print the flange down. Fit the wide key upward. The Ø10.56 barrel runs in an Ø11.16 bore. A Ø13.2 keyed flange is captured behind the web by the [guide](controls/B01-guide.stl). Fit four M2 threaded metal inserts, 3 long, into the guide from the rear. Validate their fit in the Ø2.9 trial holes before assembly. The [backing gauge](../../mechanical/u-case/controls/B01-backing-gauge.step) is 16.8 × 19 × 1.6 with four Ø2.4 holes on 12.2 × 13.8 centers. It defines the mechanical envelope for a later switch card.
2. Center the guide in a bore jig with a controlled 0.10 bondline, leaving both keys free. Hold the guide against the plate for the adhesive manufacturer's specified cure. Use a coupon to select the adhesive and to verify pull-off and creep before assembly. Preserve 0.15–0.40 radial barrel clearance under the full stroke. Inspect the guide pocket and key slots as well as the visible opening.
3. Trial [Alps SKRAAME010](https://tech.alpsalpine.com/e/products/category/tact-switch/sub/02/series/skra/) at 1.96 N nominal and 0.5 travel. Center the top actuator under a captive Ø4 silicone follower through the Ø7 guide opening. Use four 5.5 long spacers, OD ≤4, and four M2 × 10 screws. The switch mounting surface is 4.1 + 0.10 + 5.5 = 9.7 behind the inside of the panel. The follower spans 9.7 − 5.2 − 1.6 = 2.9 at rest.
4. Start with 2.95 free follower height and measure the preload. Select the material by measured compression, targeting 0.25 additional movement at actuation for 0.75 total. The guide stop allows 1.10 before tolerances. Verify full return without lost motion and check that the switch's allowed overtravel and force are respected. No specific elastomer, powered card or electrical function has been qualified.

## J01 and optical parts

Use [REAN NYS230](https://www.rean-connectors.com/media/14498/download/NYS230.pdf?v=1) and the supplied metal nut and washer in a straight Ø10.10 hole. Keep a 12.7 AF driver clear. Center the Ø19 body 13 from the left edge, then rotate and inspect every spring and solder tag against the actual rails at full insertion. The Ø19.2 maximum body envelope starts 3.4 from that edge. The supplier section leaves some local features undimensioned. Stop on any rail contact or insufficient insulating gap. Verify isolation and bonding separately. No chassis bond is provided by the polymer.

For each VU face use two [masks](1-bay/VU-mask.stl), [guides](1-bay/VU-guide.stl) and [rear retainers](1-bay/VU-retainer.stl). Seat each 1.0 mask on a 0.10 bondline inside the 1.2 deep rebate. The 38 × 17 optical opening frames the provisional [DER EE DE-1435](https://www.deree.com.tw/de-1435.html). Align the 39.6 × 18.6 guide bore behind it. Set a 0.10 mm tested adhesive film on the guide perimeter and hold alignment during cure. Fit four M2 × 3 brass inserts per guide. Slide the 39 × 18 × 33 body into the guide. Seat the movement against the mask at 1.90 mm forward of the inside panel. The retainer at 33.10 mm behind the panel leaves a nominal 2.00 mm axial gap behind the body. Measure this gap with the actual mask, bond lines and movement. Trial a compliant [perimeter shim](1-bay/VU-shim.dxf) with 39 × 18 outer and 35 × 15.5 clear, one per movement. Start with 2.20 mm free thickness for a 2.00 installed thickness. Use the retainer and four M2 × 4 screws. Do not tighten into the meter to compensate for an incorrect shim. Verify zero change, free pointer movement, seating without drift, adhesive strength and the permitted case load before accepting material or thickness. Leave the central 35 × 15.5 wiring opening unobstructed. The minimum front space is 41.5. Allow 8 for the terminals and lead bend beyond the body and check actual rear protrusions, lighting, zero adjustment and pointer sweep. Obtain a supplier section drawing before relying on the envelope.

## Bench acceptance

Use three samples of each assembled part and a shared physical reference. Start at 23 ±2 °C under 500 ±50 lux neutral light. Repeat after 10,000 cycles. Record serial, lot, setup, instrument resolution and calibration, individual readings and any rework. These are proposed acceptance tests. No samples have been measured.

| Test | Method and proposed limit |
| --- | --- |
| Dial feel | Sweep both ways at 6 rpm. At 10, 50 and 90% travel require 12–18 mN·m running, ≤22 mN·m starting. No scrape, clutch slip or clicks. |
| Dial motion | Check the smooth land on a 0.01 indicator through the sweep while avoiding the flutes. Verify radial runout at corresponding crest positions with a noncontact probe. Require ≤0.10 total indicated runout, grip gap 0.52–0.72 and projection 13.02 ±0.10. |
| Button | Measure center and four edge presses with a force and displacement gauge. Require 1.6–2.4 N, 0.60–0.90 travel, release ≥0.45 N, projection 2.235 ±0.10. No leaning, chatter, rotation or sticking. |
| Finish | Review front, grazing and ±30° seated views at 0.6 m. Reject missing marks, clipped scales, shadows hiding an index, illuminated gaps, visible layer tears or color differences between neighboring controls. Compare warm white and graphite against one master per finish. |
| Stop | Reject any failed limit, uncertain measurement overlapping a limit, cracked or drifting bond, loose insert or thread slip. Correct the shared design and repeat all affected assemblies. |

The full assembly check in `tools/check_u_case.py` uses both mask seats and both retained movements. The 0.8 corner radii leave 0.376 mm minimum nominal clearance between body and front opening. The mask overlaps each body by only 0.50 mm per side before tolerances. Reject a part with insufficient support, a stressed bezel or a displaced mask. Regenerate the trial cutting profile with `python mechanical/cad/vu_shim.py`.
