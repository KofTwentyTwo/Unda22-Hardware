# FRAME-02 · Two-row desktop bench fixture

**Hold for human review. Unpowered fit and continuity only.** This is a
standalone workholder for DOCK-02. The separate desk shell study uses two
existing carriers. The shell intersects the workholder. Keep both setups
independently supported and disconnected from modules, harnesses and supplies.

[Editable model](fixture.py) · [Print STEP](frame.step) · [Bed-oriented STL](frame.stl) · [CAD results](fit.csv) · [Assembly parts list](../assembly.csv)

![Rear assembly, inverted probe map and section through the fasteners](setup.svg)

## Views and datums

All dimensions are in mm. Read the [A4 drawing](setup.svg) with the semicircular
notch up. The bench assembly origin is halfway between sockets on the coupon
backing plane. From the rear, X goes right, Y down and Z into the frame.
The print files rotate the whole frame 180° about X and put its base at Z = 0.

| Feature | Installed location or limit |
| --- | --- |
| DC-01 sockets | (0, −23.825) and (0, +23.825). Seat the left edge at X = −28.30 and each top edge 11.50 above its axis. W1 is upper left on both. |
| Backing | Two 40 × 10.4 windows per card run from 1.6 to 12 either side of the axis. The 3.2 center rib supports the connector. The outer 8.3 per side backs the ears. |
| Ear clamps | Four per card at X ±26, Y ±8.5 from the socket. Ø2.85 coupon, Ø3.20 frame, 4.00 bearing thickness, 5.30 across flats × 4.20 deep hex pockets below. |
| DB-01 | Turn about X. Component-side J1 (16, 57.65) becomes the **upper** mate, J2 (16, 10) the lower. B.Cu faces the operator at Z = −11.20. |
| Bridge guides | X ±16.25 at Y ±7.50 and a top stop at Y = −34.075. The 0.25 nominal clearance allows insertion. These are coarse guides. |
| Spacers | Relative to each installed axis use (−7.50, −7.60) and (+7.50, +7.60). Ø2.40 NPTH on both boards. Opposing M2 × 5 screws enter 3.40 each, leaving 1.20 between tips nominal. |

Use one **FRAME** and the exact **DB, DC, SPACER, CLAMP, FOOT and NUT** lines
in the [assembly list](../assembly.csv), including the fitted connectors.
Follow the [manufacturing sheet](../process.md) for SP-02 and the fasteners.
The DOCK-02 analysis allows a **Ø4.00 × 1.40 maximum M2 head** on the outer
faces only. This change from the [rack cover study](../../bridge-covers/README.md)
requires separate approval. The spacers between faces stay within Ø3.50,
including eccentricity. The rack limits and parts remain unchanged.

## Bench sequence for an approved trial

1. Inspect the clean print on a flat surface, including the underside of every
   nut pocket roof. Reject burrs, sag, rocking, cracked webs and trapped debris.
   Confirm the bores, head sizes and actual thread lengths with the mating
   hardware on scrap before loading cards. Establish the tightening limit for
   each joint on scrap. No torque or allowable mating force has been qualified.
2. Start with inspected, unmated boards. Gauge the upper card **1.60 below**
   its final position against temporary slips at both top stops, X aligned.
   Lower the card onto removable **0.50 ±0.05** slips under its two ears.
   Withdraw the top gauges. Keep the back lifted to avoid scraping masked
   tracks on the rib. Translate upward 1.60 under the ledge, remove both
   ear slips, then lower straight onto the backing. Lower the bottom card
   directly. Bias each card gently against the left and two upper stops.
   Hold the nuts from below while starting the four ear screws from above.
   Tighten progressively across diagonals. Verify that the heads sit entirely
   on the ears, nuts seat flat and tips remain inside the pockets. Remove any
   temporary nut support. Do not use the clearance holes to set pitch.
3. Fit the four insulating spacers with CLAMP screws from below. Check the
   support path, marks, orientation, actual centers and face gaps. The holes
   alone permit a half-turn error. Center a dummy first, using measured shims
   at the top and side guides if needed. Verify the actual plug and socket
   axes optically at both ends before engagement. Support the bridge at both
   rows, approach straight and parallel, then start the four outer screws.
   Never pull the connectors together with screws. Remove the gauges and
   remeasure after seating. Inspect all eight bridge power joints from this
   face before turning over. Stop for drag, tilt, flex or binding.
4. Support the frame by both side rails and turn about **Y**, keeping the notch
   up. The rails stand 3.40 above the bridge heads and 0.50 above the guide
   tips nominal. Check stable seating. W1 is now upper right on **each**
   coupon. The [contact table](../../../hardware/boards/DockCoupon/contacts.csv)
   uses the opposite view. All 20 W annuli and eight coupon power joints remain
   accessible without releasing either board. Use a straight approach, within
   Ø4 centered on a W hole or Ø3 centered on a post, for the first 40 of reach.
   For the nominal Ø1.10 hole and Ø2.10 land, aim a ≤Ø0.20 tip 0.80 radially
   off center on the exposed ring. Verify the actual target under magnification.
   Inspect one joint at a time. Solder heat and rework in PETG are unqualified.
5. Follow the [cold inspection record](../inspection/README.md). For refit,
   turn upright, support both ends, remove the four outer screws and lift
   the bridge straight off. Repeat the datum and continuity checks on refit.
   After final removal, remove the spacers, support the nuts, release each
   coupon and reverse its loading motion. Lift the upper card 0.50, slide
   down 1.60 and withdraw straight. Quarantine the sample and preserve
   actual readings and photos on any deviation.

## Proposed inspection limits

These are **unmeasured trial limits**. Record the part IDs, print lot, profile,
orientation, ambient conditions, instrument IDs, calibration, uncertainty,
operator and actual readings on both rows before and after each seating.
Use calibrated optical measurement for axes and edges, a flat reference with
indicator for bow and a depth gauge or gauge blocks for the stack. Include
measurement uncertainty inside every limit. Hold an inconclusive result.

| Check | Budget and stop condition |
| --- | --- |
| Upper card travel | Bound each underside land, solder and tail to Ø2.20 × 0.80 maximum including uncertainty. Limit opening, rib and ledge errors to 0.10 inward, relative joint or board-edge registration error to 0.05, and travel error including skew to 0.05 throughout. After this 0.20 combined allowance require ≥0.15 to the ledge, ≥0.175 to the rib and ≥0.10 at the far window. Check the 0.50 lift clears warp and tracks before moving. |
| In-plane location | Gauge differential stop position within 0.05 of 47.65 and relative left-stop alignment within 0.05. Require actual socket pitch 47.65 ±0.10 and relative X error ≤0.10 after seating. Limit total mating-axis offset at **each** end to 0.15 including placement, skew and reseating. Confirm clearance over the whole approach. |
| Bridge guides | Target 0.25 per side and above. Gauge 0.10–0.40 per face with the dummy centered. Smallest gap allows 0.15 combined edge, print and position change. Use actual center measurements to resolve the remaining play. |
| Support and separation | Inspect seating lands and rib coplanarity within 0.05 unloaded. Require an 8.00 ±0.127 face gap at all four seats. Allocate ±0.050 to spacer length, ±0.040 total to end seating and ±0.037 to local bow, compression and measurement error. Check for rocking and rising load during insertion. |
| Connector side | At the spacer axes, bound the finished connector envelope to 10.80 total height, ≤5.40 from center per side. Allow 0.15 combined relative displacement and 0.10 extra intrusion for local features. Require 7.60 − 5.40 − 1.75 − 0.15 − 0.10 = **0.20** minimum free space. Check both sides including fillets. Ø4 spacers would fail this budget. |
| Outer faces | M2 screws have 0.20 radial float in nominal NPTH. Limit actual head and spacer displacement to 0.15 from nominal including runout. M2 head to routed tracks is 0.60 minimum nominal. Reserve 0.10 for copper growth and registration to leave 0.35. Check the pads and solder separately. Verify positive thread engagement and no tip contact. |
| Ears and tools | FOOT heads ≤Ø4.00 × 1.50. The nominal edge reserve is 2.30 − 2.00 = 0.30. Limit head displacement plus edge error to 0.20 for ≥0.10 bearing margin. Use straight driver shafts ≤Ø5 for FOOT and ≤Ø4.5 for CLAMP. Gauge nut seating and screw projection individually. |

The [CAD report](fit.csv) compares calculated minima to regression floors.
The first 2.00 drop proposal would foul the rib by 0.025 and the window
edge by 0.10 with the full joint envelope. The revised 1.60 path sweeps
all 28 underside cylinders through the entire approach and translation,
including full tail depth even during the lifted move. The upper edge clears
the ledge by 0.35 nominal. The upper joints clear the rib by 0.375 and the
lower joints clear the window by 0.30 before the allowances above.
The driver-to-stop clearance is 2.3631. A first estimate of 3.50
considered the side rail alone. The stop is closer. The shape checks cover
plate drops, the upper slide, axial bridge travel, nominal solid contacts and
tool access. Connector solids are combined keepout envelopes. Pin wipe,
individual guides, thread form, solder quality, loading, printer accuracy,
thermal movement, wear and creep still require physical review.

## Independent shell study

The check imports [desk-2](../../../mechanical/dock/desk-2.step) and
[carrier](../../../mechanical/dock/carrier.step) at the
[assembly B datums](../../../design/industrial/dock.json). Set the shell
outside 15.50 behind the coupon backing plane. Sweep the installed envelopes
parallel to Z through the entire shell, including both lugs. The bridge,
outer M2 heads and coupons clear by 2.30, 0.90 and 0.70 respectively.
The lug edges clear the bridge by 2.50 and the coupons by 1.00 in plan.
Both carrier seats touch the modeled 0.50 washers. The M2 × 18 retainers
enter 3.50 nominal with 0.20 to the boss end. Check real insert depth,
washer compression and screw reach before considering installation.

The rear M2 heads have only 0.25 radial room in the carrier. Limit combined
head offset, carrier registration and bore error to 0.15 to keep 0.10 clear.
Reserve the [dock's](../../dock/README.md) 0.20 bow, 0.15 edge and 0.15
position budgets against the 0.70 coupon gap. Verify ≥0.20 after installation.
The modeled solder allowance is Ø2.20 × 0.80 per post or W land. This leaves
1.50 above the bridge joints and at least 0.90 behind the coupon joints.
Confirm all actual joints, fastener insulation, support, tool access and
retention on a separate supported mock-up. The bench FOOT screw lengths
apply only to FRAME-02. The shell carries no structural load.

## Reproduction

Use Python 3.12 with [the CAD pins](../../../mechanical/cad/requirements.txt).
From the checkout root in that environment run the following in PowerShell.

~~~powershell
$scratch = Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
python -B manufacturing/desk-bridge/fixture/fixture.py $scratch --compare --assembly
~~~

The program uses the generated KiCad board syntax, rejects changed mates or
holes, reopens STEP and STL and checks single-solid validity, mesh winding,
watertightness, dimensions and volume. It normalizes the STEP time and
compares **frame.step**, **frame.stl** and **fit.csv** byte for byte. Omit
the comparison for a new candidate and review all differences. The optional
**bench.step** includes the boards and simplified hardware for inspection.
Gold cylinders mark the 36 maximum joint and probe envelopes. Leave the W
lands bare. Only the individual frame is a print part.

On 2026-12-18, Python 3.12.16 on Windows with CadQuery 2.8.0 and trimesh
5.2.5 reproduced all three files in a second directory. The offline Bambu
Studio 02.09.02.65 trial used the [dock profile hashes](../../../mechanical/cad/slice_trials.ps1),
X1 Carbon 0.4, Generic PETG, 0.16 Optimal, 3 walls and 15% infill. Load
the STL at 100%, base down, auto-orientation off. The estimate was 151
layers, 36.44 g and 4,863 s with no slicer warning. Inspect the 5.30 hex
socket roofs and ledge on a sample. No print, order or physical test occurred.
