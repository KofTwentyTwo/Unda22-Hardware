# Amp contact interface 01

**Hold fabrication, power and production.** This is a disconnected mechanical
and resistance fixture. The posts are commercially available mechanical parts.
Their joint resistance, current capacity, acceptable preload and service life
are unknown. No physical observations are recorded. Electrical, mechanical
and manufacturing reviewers must accept both ends against the same revision.

[Contact drawing](interface.svg) · [Joint hardware](BOM.csv) · [Seat model](seat.step) · [CAD checks](fit.csv) · [Board sources](../bridge/)

![AmpPort and bridge mating faces, single bolted joint and inspection pattern](interface.svg)

## Two identical ports, one span

Use one [AD-01](../bridge/AmpDesk/) **or** one [AR-01](../bridge/AmpRack/)
and two [AP-01](../bridge/AmpPort/) boards. The BOM covers the shared hardware
for one complete span. Add the three bare boards separately. No solder, paste,
washers, lugs, wire jumpers or electronics on these joints. Mark one AP-01
and its seat S1 IN and the other S2 AMP. Record serials on a work card.
P11 means bridge J1 pole 1. C11a is its port-side screw and C11b the exposed
bridge-side screw. Number ear clamps clockwise from the installed upper left.

Look into each F.Cu face, origin at the outline's upper left, X right and
Y down. All dimensions are mm. Keep the port facing the operator. Turn the
bridge 180° about X so its F.Cu faces the port. Locally (x, y) becomes (x, −y).
Z increases into the fixture. Both ends approach along +Z without sliding.

| Bridge | J1 IN on F.Cu → installed source center | J2 AMP on F.Cu → installed load center |
| --- | --- | --- |
| AD-01, 32 × 67.65 | (16, 10) → (0, +23.825) lower | (16, 57.65) → (0, −23.825) upper |
| AR-01, 250 × 20 | (15, 10) → (−110, 0) left | (235, 10) → (+110, 0) right |

Installed centers use the span midpoint. Both ports put J1 at (28.30, 11.50).
The [drawing](interface.svg) shows pole and key offsets. Preserve all three
insulating guides at **each** end. One large guide sits upper left and two
small guides sit below the centerline. An earlier two-guide proposal allowed
a wrong-face quarter-turn at one end. The third guide blocks that assembly.
Reject any old two-guide part or missing pin before **every** approach.

| Installed port | Bridge | Post | Intended current path in a future assembly |
| --- | --- | --- | --- |
| S1 W1 → J1.1 | J1.1 AMP_12 | P11 | Protected Power branch out |
| S2 J1.1 → W1 | J2.1 AMP_12 | P21 | Into Amp load |
| S2 W2 → J1.2 | J2.2 AMP_RET | P22 | Dedicated load return |
| S1 J1.2 → W2 | J1.2 AMP_RET | P12 | Back to Power return |
| S1 H1, H2, H7 | H1, H2, H7 respectively | None | Ø3.40, Ø2.40, Ø2.40 NPTH for PEEK guides |
| S2 H1, H2, H7 | H3, H4, H8 respectively | None | Ø3.40, Ø2.40, Ø2.40 NPTH for PEEK guides |
| Each AP-01 H3–H6 | No bridge mate | None | Four isolated M2.5 ear screws |

The passive path conducts in both directions. The keys reject a polarity
flip. An exchanged host can still seat. The endpoints are identical test coupons.
Do not connect a source, load or signal. A product requires distinct,
non-interchangeable source and load carriers, circuit protection and positive
verification of the fitted configuration. The old two-Ø2.4 pattern, FX23L
power contacts, BENCH-01 boards and DOCK-02 hardware are incompatible.
Nothing here can detect a missing return or prevent backfeed.

## Connection choice and evidence

The [Würth 970080354 drawing](https://www.we-online.com/components/products/datasheet/970080354.pdf)
rev 001.003 p. 1 specifies nickel over brass, 5 across flats, length 8
and an 8 long internal M3 thread. [DigiKey 732-12838-ND](https://www.digikey.com/en/products/detail/w%C3%BCrth-elektronik/970080354/9488542)
identifies the orderable part. Require measured selection under the limits
below. The general drawing tolerance alone cannot close this gap.
The intended path is ENIG face → brass post → ENIG face. Conductive screws
and plated bores can provide a parallel path. Insulate and guard them as
live parts. Take no resistance credit for thread or screw conduction.

The [NBK M3](https://www.nbk1560.com/en-US/products/specialscrew/nedzicom/lowsmallheadscrew/SSHS/SSHS-M3/SSHS-M3-5/?SelectedLanguage=en-US)
and [M2.5](https://www.nbk1560.com/en-US/products/specialscrew/nedzicom/lowsmallheadscrew/SSHS-SD/SSHS-M2.5-SD/SSHS-M2.5-6-SD/)
catalogs list 0.60 and 0.36 N·m screw limits respectively. **No assembly
torque has been set.** Establish a lower qualified window with instrumented
sacrificial samples, including brass strip, board crushing, PEEK pullout,
residual preload after creep, vibration loosening and removal torque.
Use witness marks outside the contact area. Reject fretting, damaged plating,
slipped marks and loose hardware. Quarantine a failed joint before retightening.

For a rated detachable alternative,
[Samtec UMPT-02-02.5-L-V-S-TR](https://www.digikey.com/en/products/detail/samtec-inc/UMPT-02-02-5-L-V-S-TR/14670334)
and [UMPS-02-05.5-L-V-S-W-TR](https://www.digikey.com/en/models/14670302)
give an [8 mm stack](https://suddendocs.samtec.com/catalog_english/umps.pdf#page=2)
at 2 mm pitch. The [family rating](https://suddendocs.samtec.com/catalog_english/umpt.pdf#page=1)
for two loaded −L contacts is 16.3 A per contact. [UMPX rev C](https://suddendocs.samtec.com/productspecs/umpx.pdf#page=4)
p. 4 permits final vertical-pair offsets of 0.05 X and 0.10 Y. Even the
fixture's 0.12 radial limit can violate either, before placement error at
two ends. Page 2 specifies a 1 mΩ **change** in low-level resistance,
insufficient to bound initial absolute drop at 1.60 A. Revisit with
independently floating seats, verified layout, weld-tab access and loaded
test data. It cannot substitute on these lands.

## Machine and inspect the seats

Machine two SEAT-01 workholders from [unfilled natural PEEK](https://www.ensingerplastics.com/en/shapes/tecapeek-natural).
Each uses one blank. Leave all three guides integral. Reference the two
ear supports at Z = 0 and the blank center in XY. The underside is +6.60. Use the
drawing's installed A coordinates. Tap four M2.5 × 0.45 through holes at
(±26, ±8.5). The STEP shows major diameters only. Use Ø8.40 through wells
under the post heads and Ø6.60 through probe windows centered on W1
(−17, +3.25) and W2 (+17, −3.25). No conductive inserts. Deburr and inspect
the thin web. Keep chips, oil, masking residue and coating off all bearings.

Machine the central channel between X ±22 through the full Y extent,
44.00 ±0.10 wide, centered within 0.05, 0.30 ±0.03 deep. Leave the integral
guides standing inside this relief. Gauge the port's underside projections
including copper, mask, legend and bow to ≤0.20 from the clamped ear support
plane, leaving ≥0.07 free. Require flat seating on all four ears. Inspect
for flex under clamp load and reject any underside interference.

Use the following **proposed acceptance limits**, including uncertainty at
20 ±2 °C. Check every part on a surface plate with optical inspection,
micrometers, calibrated pins, thread gauges and a height indicator. Sort
the posts and screws without filing or replating them. Stop if any
combination cannot meet all limits together.

| Feature | Required range and worst case |
| --- | --- |
| Seat | 56.60 × 23.00 × 6.60, each ±0.05. Flat within 0.03. Windows ±0.05 diameter, centers within 0.05 radial. Minimum web between Ø8.40 wells 0.642. |
| Guides | One Ø3.00 and two Ø2.00, all ±0.02. Tips 10.80 ±0.05 above the ear plane. Limit radial and axial tip break to 0.10. Bound center error including lean to 0.03 radial over full height. Keep Ø4 clear around each axis. |
| Alignment | All NPTH and PTH finished diameters ±0.05. Allow 0.04 board registration, 0.03 guide error and 0.05 total measured setup, temperature, skew and reseating movement per guide. Radial play ≥(3.35 − 3.02)/2 − 0.12 = 0.045 on all three guides. The larger pin exceeds the wrong bore by ≥0.53 diametrally. |
| Engagement | Board pad faces 1.60 ±0.10 apart with ≤0.03 extra mask per side. Gauge the port mating surface ≤1.73 above the ear plane including bow. Minimum guide lead 10.75 − 1.73 − 8.127 − 0.10 = 0.793. Limit axial mismatch among all pins and posts to 0.25 throughout approach for ≥0.543 remaining. |
| Post seats | Length 8.00 ±0.05, end parallelism ≤0.02, set spread ≤0.02. Local gap 7.873–8.127 including ±0.04 seating and ±0.037 combined bow, compression and gauge error. Require full contact at all four posts. |
| Contact faces | SW 5.00 ±0.10. Ø7.50 copper, ≥7.40 exposed, Ø7.70 ±0.10 mask with ≤0.05 radial registration. Limit post displacement including eccentricity to 0.25 from pad and bore centers. Minimum edge reserve 0.505, radial bearing 0.375 before breaks. Require ≥0.20 uninterrupted flat bearing after breaks. Check both ends. |
| M3 | Ø3.60 PTH, shank ≤3, radial offset ≤0.20, residual ≥0.075. Head ≤Ø6.10 × 1.40, centered to 0.25. Length 5 ±0.10 through a 1.50–1.70 pad stack gives 3.20–3.60 gross penetration each, ≥0.75 between tips. |
| Ears | Ø2.85 NPTH, shank ≤2.50, relative offset ≤0.10. Head ≤Ø4 × 1.40. Allow 0.20 total edge and centering error for 0.10 edge reserve. Measure clamped grip at each ear independently including mask and legend. Require 1.30–1.55. Length 6 ±0.10 gives 4.35–4.80 gross penetration with ≥1.75 recess. |

The nominal copper-free ear grip is 1.39 core + 2 × 0.01 mask = 1.41.
A 6.10 screw then penetrates 4.69, leaving 1.86 at minimum seat depth.
For both screw sizes, measure the loss of effective engagement from tip and
mouth chamfers, incomplete threads and runout. Limit their combined axial
loss to 1.20. Require at least 2.00 of fully formed M3 overlap (four pitches)
and 3.15 for M2.5 (seven pitches). Verify on sectioned scrap and with thread
gauges. These geometric trial limits still require preload and strength tests.

The [computed table](fit.csv) separates drawing limits from nominal geometry.
Adjacent nominal pole axes are 9.192 apart. With 0.10 combined relative
position loss and Ø7.80 openings, ≥1.292 remains. Verify actual copper,
mask and head separation on both faces. Keep foreign metal ≥1.0 clear of
exposed conductors throughout assembly and service. This is a fixture
clearance target, with no insulation certification.

### Single-end rotation and reversal

Within the 0.05 setup budget, reserve 0.03 radial for translation, pitch
error, temperature and reseating, and 0.02 for rotation about the midpoint.
Limit absolute yaw to 0.009° rack, 0.030° desk and 0.090° for each port.
The largest guide radius times the angle in radians bounds its displacement.
Measure every axis. A loose clearance fit alone cannot set these limits.

The reversal check uses only the central 20 × 20 at one end. Each guide
tip contains a circle 0.12 inside its nominal radius after tip and diameter
tolerances. At every 0.5° step, the program finds the deepest of 12 points
on each circle into the board, allowing 0.15 edge loss and maximum-sized
openings. One obstructed point suffices. It subtracts 0.20 combined relative
position error and the arc moved between a sample and the nearest 0.25°
boundary, at most 0.051. Overlap remains ≥0.30 for every wrong-face angle
and for correct-face rotations of 5° through 355°. The solid check repeats
the original reflected X/Y swap at all four bridge ends. Both diagonal pins
clear and the added pin collides. Outside the allowed setup, including
smaller yaw errors missed by the blocking test, damaged pins, larger shifts,
tilt or flex, stop before contact. Do not rely on the pins alone.

## Sequence for a separately authorized cold sample

1. Disconnect and remove every energy source. Verify discharge and retain
   both seats in a rigid, insulating, adjustable workholder at the centers
   above. Set them optically. Do not use screw clearances to set pitch.
   Support the full span independently, leaving 40 straight access below
   each window and above each head. Keep probes and drivers within Ø4 and
   Ø5 respectively. Use insulated tooling. Account for all fasteners.
2. Lower each port over the guides. Fit the four ear screws diagonally.
   Install the four conductive posts using their underside screws before
   adding the bridge. Verify equal heights, post centering and clean seats.
   Retain each post against rotation. Remove tools and verify isolation.
3. Match J1 IN and J2 AMP and check all six guides engage before the
   posts touch. Keep the bridge parallel. Stop for drag or tilt. Neither rail has
   guaranteed first-make or last-break. Seat without drawing the boards
   together with screws. Secure both return clamps and then both feed clamps
   incrementally under the reviewed preload procedure. Check gaps, marks,
   continuity, polarity and inter-rail and chassis isolation at both ends.
4. For removal, support the bridge. Remove the feed screws then returns.
   Lift straight, clear every guide and count all parts. Repeat once on an
   approved trial to assess reseating. No cycle rating is established.
   Recheck after removal. Never mix used hardware between serials.

The [existing shells](../../bridge-covers/README.md) are checked separately
as envelopes. The modeled port pad faces stand 0.095 proud of each ear
surface, putting the inner contact plane 1.505 above the seat. The nominal
desk head clearance is 1.095. Reserve 0.225 for port projection, 0.10 for
the bridge, 0.127 for gap, 0.10 for head, 0.03 for mask and 0.35 combined
mounting and bow for 0.163 remaining. The card clears a side wall by 0.70 nominal.
Reserve 0.50 combined profile, registration and bow for 0.20. Rack bridge
sweep to the upright is 1.20, to the cap returns 1.24. Verify the true
motion with the chassis and retainers. The seats lack carrier mounting
and cover retention features and the workholder has open probe windows.
No cover, back guard or chassis installation is approved.

## Electrical hold and validation

The [system budget](../../../hardware/integration/README.md) permits one
isolated inlet, 12.10–12.45 V at Power J1, ≤0.40 V board loss, ≤0.20 V
downstream round trip. At 1.60 A this leaves 125 mΩ downstream. Require
each complete clamped post including its **two** interfaces ≤10 mΩ
with uncertainty, at temperature and after wear. That is ≤16 mV and
25.6 mW per post, ≤40 mΩ, 64 mV and 102.4 mW total across the four.
The remaining 85 mΩ covers both boards' terminations, bridge, protection
and all other series losses. These are requirements, with zero measurements.

Use isolated four-wire sensing across opposing exposed annuli near the
same post. Aim a ≤Ø0.10 sense tip 3.50 radially from the hole axis after
confirming head clearance optically. Force current through the W points
of that rail. Probe W rings 1.15 radially off center through the underside.
Check both polarities at low level on the detached passive sample. Include
barrel and spreading effects in the reading. Do not subtract unverified
parasitics or add overlapping readings to a measured W-to-W loss.
A later loaded test requires separate power approval, protected dummy loads,
temperature logging and an isolated fixture. Repeat after thermal, humidity,
vibration and wear exposure. A cold continuity result cannot establish the
1.60 A limit.

Keep the [protection design](../protection/) physically separate. Before any
product trial require insulated barriers over **both** faces, captured
hardware, disabled and discharged vacant outputs, return integrity sensing,
backfeed protection and independent latching shutdown. Never parallel sources
or bond AMP_RET to signal, speakers or chassis. Inhibit on loss of reference,
unseated port, reversal, hot contact or failed supervision. An open return
can divert current through other equipment, and a loose contact can overheat
below the trip current. Verify fault timing, energy, source limits, stored
charge, transient bounds and thermal stops on a protected surrogate before
considering an assembled test. No live insertion, automatic restart or
fault injection here.

## Reproduce

Use the [CAD pins](../../../mechanical/cad/requirements.txt) and Python 3.12.
Run from the checkout root in the CAD environment.

~~~powershell
$work = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
python -B manufacturing/power-path/interfaces/fit.py $work --verify-boards --compare
~~~

The script reopens the seat and both simplified assembly STEP files. It
checks the native KiCad STEP outlines and 31 bore locations at mid-depth.
KiCad represents pads 0.005 beyond each track face and barrels 0.025 inside
each plated bore radially. This explains the 1.610 overall and the smaller
modeled holes. The 1.60 drawing and finished hole requirements govern.
Review the idealized AmpDesk-fit.step and AmpRack-fit.step in the scratch
directory. The port model uses raised central envelopes and separate ear
grip. It omits individual coating solids, thread forms and deflection. The report and
seat compare byte for byte. No process capability, tapping, clamp force,
electrical or physical fit result follows from this geometry.
