# Unda22 rear dock • first mechanical study

[Dimensions](dimensions.csv) · [Slicer estimates](slice-estimates.csv) · [Dock geometry](../../design/industrial/dock.json) · [STEP](../../mechanical/dock/) · [CAD source](../../mechanical/cad/dock.py)

Use only for supported, unpowered mechanical trials. Electrical engagement, insert pullout, loaded frame deflection, cable routing and thermal performance require separate validation. The earlier gallery predates these retention features.

## From one meter to a stack

1. Start with a 108 mm case and the [meter plate](Meter-rear.stl). Its inward-facing port sits 16 mm from the end of the case. Turn the plate 180° in its own plane to switch sides. Keep the connector's key upright by indexing the insert separately. Add the [small adapter shell](meter-adapter.stl) to study the placement of a stereo input and a DC inlet for independent use. Its retainer and strain relief need development.
2. Align cases on 110 centers. Port centers sit ±17 from the pair center. The Ø2.85 clearances fall on 52 × 17 centers. Use four M2.5 fasteners per row with backing nuts and head OD ≤4.5. Select length against the actual stack and lock the nuts clear of wiring. The carrier projects 6.6 from the web.
3. Select the cover by actual row count. The [single](desk-1.stl) through [five-row](desk-5.stl) desktop covers assume 44.2 mm bodies and 3.45 mm pads, or 47.65 mm per row. A five-row unit stands 238.25 mm. Each cover is 61.6 mm wide and 18 mm deep. Its installed back surface is 20.3 mm beyond the rear lip, or 189.9 mm from the front lip. Leave further space for the plug bodies and cable bends. The [rack cover](rack-3.stl) instead uses 44.45 mm per row and needs a separate load-bearing frame. Never lift a stack by this dock.
4. Install two M2 × 3 brass inserts into the exposed end carriers from the PCB side using the Ø2.9 pilots. Prove the pilot and pullout in scrap. Fit a 0.50 installed resilient washer between each lug and the carrier and secure with M2 × 18 low-profile screws. The 1.0 head recess leaves 3.5 penetration into the 3.7 boss. Measure actual reach to avoid bottoming. The lug ends 15 from the outside cover, leaving 22.1 − 15 − 6.6 = 0.50. Remove these screws before pulling a shell straight rearward.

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
- Six shell checks intersect every seated carrier with the cover. The minimum nominal gap is 0.50. The 11.8 × 22.6 shroud openings clear the illustrative 11.18 × 21.95 body. The 15 mm internal bodies leave 8, 3.5 and 30 beyond Core, VU and Power rear board edges at maximum float. Check mated cable bends in the actual assembly.
- All 14 STLs sliced in Bambu Studio 02.09.02.65 with the X1 Carbon 0.4 mm, Generic PETG, 0.16 mm reference profile, 3 walls and textured PEI. The five-row shell estimates 51.64 g. Print exterior down.
- Regenerate from the rear blanks using Python 3.12 and [the pinned dependencies](../../mechanical/cad/requirements.txt) with `python mechanical/cad/dock.py`.

## Rack plates and service

Use two matched [1U](../../mechanical/dock/rack-frame-1U.step) or [3U](../../mechanical/dock/rack-frame-3U.step) 2 mm steel plates, one between each printed end and the extrusions. Deburr and insulate as required. The 482.6 width, 465.1 slot centers and 10.4 × 7.2 slots are fit targets. Check the actual [rail interface](https://www.rittal.com/imf/none/3_2824/7827201_Technika_v_detailu_EN/) before fabrication. Support both plates on a depth-matched metal fixture. Do not rely on a single set of ears or an interleaved shelf. Use [Vent-rear](Vent-rear.stl) across the empty pair with four mount points and backing nuts. Fasten it independently to the fixture. Fit the ends with screws that maintain the original measured engagement through 6.8 mm pads including frame thickness. Rack depth over lips is 173.6. Shim the tray stops at each end by the measured frame thickness so float remains between 0.5 and 1.5.

The [supplier section](https://lincolnbinns.com/mwdownloads/download/link/id/231) gives 44.2 ±0.1. At 44.45 pitch, 0.15 remains with the largest body. Limit relative positioning error to 0.05 and measured differential deflection to 0.05 for 0.05 residual. Use a fixture to set pitch rather than relying on clearance holes. Fit each row separately and verify the gap loaded. On desks select compressed feet to set 47.65 pitch. Gauge outer carrier centers to within 0.15 total of the shell pattern. The 36 internal height over a 34.8 carrier leaves 0.6 per end. Allow at most 0.20 inward bow and 0.15 edge error after finishing, leaving 0.10 with the position allowance. Reject anything outside those limits.

Support each case and disconnect the leads before service. Remove the cap, shells, bridge and affected carrier screws in that order. Support adjacent units before releasing the end screws of a middle case. Check rails, extraction clearance, frame stiffness, anti-tip restraint, ventilation, fastener torque and actual tool access on a loaded fixture. No load rating is established.
