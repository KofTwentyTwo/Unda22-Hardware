# Series 48 · interface control 02

**All mating and configuration changes are cold service operations.** No hot
connection, automatic detection, unprotected bench wiring, mixed-voltage dock or
two-source installation is defined. External power comes from an isolated,
enclosed, qualified DC supply. No AC wiring enters any unit. Neither the adapter
nor a rear power insert has passed qualification. All harness assignments below
are for design review.

## Source routing

* **Standalone Amp.** Use the standalone rear, one Entry48 at 180° inside Amp,
  no AmpInlet and no bridge. The adapter insert feeds Entry48 J1. Leave both F2
  and J3 off. Entry48 J2 goes directly to A48 J1. Use only the controlled local
  1–2 link at AmpInput J5. A line source and speakers complete the signal path.
  No Core, Player, USB connection or Power chassis is needed.
* **Power 1.** The distinct 12 V insert goes to SD2 J1. Use the Power1 population,
  stencil and Face1. No Entry48, converter, J2, Amp permit, J40, J50 or Amp feed.
  Supply 12.00–12.25 V at this connector with 2 A shutdown. Three module budgets
  total 900 mA before board overhead. A Core used alone needs its own protected
  12 V supply and control sequencer. USB audio is not a power specification.
* **Power 2.** One Entry48 inside Power 2, J1 fed by the 48 V insert, J2 to
  SupplyPort and J3 to SD2 J2 through F2. Populate Power2 with Face2 and leave
  SD2 J1 off. The isolated DC converter supplies only the five small ports.
  Power 2 standby can leave the full primary rail present at its outlet.
* **Docked Amp.** Remove the standalone input, Entry48 and local permission link.
  Install the dock rear, AmpInlet and a retained insulated permit pair. Use
  exactly one Desk48 or Rack48 from Power 2. The DC path through the bridge is
  rigid PCB copper. Permission still uses a separate wire pair under the cover.
  Line audio and speaker pairs stay outside this connection. No shared audio
  bus or cable-free connection to the small modules is implemented here.

### Harness map

Pin numbers are component pin numbers. Check both ends in the same electrical
order with the assemblies disconnected. Use a keyed fixture, strain relief,
insulated conductors, circuit-specific identifiers and segregated routing.
Gauge and part candidates are in [external.csv](external.csv).

| From | To | Assignment in source order |
| --- | --- | --- |
| 48 V source-only cable socket → 48 V insert | Entry48 J1 | Cavity 1 through to 1 RAW positive, 2 through to 2 RTN. Use mold marks and [fixture checks](supply.md) |
| Entry48 J2, standalone | A48 J1 | 1 BUS48 to PVDD, 2 RTN to PGND |
| Entry48 J2, Power 2 | SupplyPort | 1 BUS48 to W2, 2 RTN to W1 |
| SupplyPort J1 | Desk48 or Rack48 J1 | Female to male, 1 RTN and 2 BUS48 |
| Desk48 or Rack48 J2 | AmpInlet J1 | Female to male, 1 RTN and 2 BUS48 |
| AmpInlet | A48 J1 | **W2 to 1, W1 to 2**. The terminal blocks and the bridge reverse the pin numbering |
| Entry48 J3 | SD2 J2 | 1 AUX48, 2 RTN to PRI. No connection to RET12 |
| 12 V insert | SD2 J1 | 1 ADAPTER, 2 empty, 3 RET12 |
| SD2 J4 | Face1 or Face2 W1 | 1 → 1 button, 2 → 2 return, **4 → 3** LED supply. J4.3 empty |
| SD2 J11/21/31/41/51 | Face W2/3/4/5/6 | Pin 3 PG, one lead each. Power 1 stops at J31 |
| SD2 J10/20/30/40/50 | Small DC inserts | 1 switched 12 V, 2 RET12. Use dummy loads only |
| SD2 J5 | AmpInput J5 | 1 floating collector → LOOP_IN, 2 emitter → PERMIT. No power, shield or ground conductor |
| RCA white and red | AmpInput J1 | Left center, left sleeve, right center, right sleeve |
| LevelCard W1…W6 | AmpInput J4 | 1…6 through, corresponding to RV1 pins 3, 2, 1, 4, 5, 6 |
| AmpInput J3 | AmpPanel W1 | Eight straight, button pair, two-wire presence loop and four status leads |
| AmpInput J2 | A48 J2 | Twelve straight. L+, L−, ground, R+, R−, ground, local 12 V from A48, ground, RUN_H, FAULT_N, CLIP_OTW_N, ground |
| A48 J3 and J4 | Left and right posts | Pin 1 positive, pin 2 negative. **Four driven nodes. No post may be grounded or shared** |

SD2 J3 is an internal service interface. Keep it separate from audio connectors.
Follow the [distribution wiring and interlocks](distribution/README.md).
Individual branch inhibits cannot command Amp mute. An open permit or detected
fault must clear Amp RUN_H. Restoring permission must leave the system muted until
a new button edge. A static short, stuck RUN, open fault wire, DC at a post,
a held button and a pulse inside startup blanking require independent tests.
A passive potentiometer provides no proof of minimum volume at rearm.

RET12 is separate on the PCB. A single-ended source can connect its return to
Amp PGND through an RCA sleeve. Do not claim end-to-end isolation. Require an
approved grounding architecture or isolated audio interface, including USB,
shield, case, analyzer and service connections. The legacy Core's J3 is a fixed
tap, not a volume-controlled speaker feed. Its J5 relay enable is incompatible
with an SD2 PG or inhibit pin.

## Mechanical register

All dimensions are millimeters. Use [U-Case stock and drawing controls](../u-case/README.md).
Every enclosure is 44.2 high and 160 deep. Power 1 uses a 108 body. A two-bay
body is 218 continuously across, with four corner screws. The 228 stock width
requires the custom 201 × 160 × 2 covers and verified rail engagement.
Keep the printed fronts, rears and inner supports separate from the aluminum
rails, covers, heat path and metal controls. Retain the shared K01 and B01
family details and compare to the [control construction](../u-case/controls.md).

* Tray X grows to the right looking from the front. Y starts at the rear and
  grows toward the listener. Placement uses the [register](mechanical/register.json).
  Rotating standalone Entry48 puts J2 at (171.38, 25) facing rear and J1 at
  (181.54, 120) facing forward. The LevelCard envelope ends 26.2 behind the
  front and the next board begins at 33. That leaves 6.8 nominal before
  tolerances. Route the supply above the tray, away from the potentiometer,
  with a secured bend and access for each screw. The space between boards
  cannot be assumed to accommodate insulated leads or a screwdriver.
* The front origin is left looking from outside. AmpPanel starts at X133.6.
  SW1 is at 142. The four LED centers are X164.5 ±5.6 and Z22.1 ±2.8.
  The light wells are 10.2 deep. K01 is at X197. Face1 and Face2 start at X4.
  Their button is at X13 and lamp centers start at X38 on 23 pitch. Verify
  travel, web thickness, lens bond, baffle compression and light bleed.
* Rear X starts at the left looking at the back. Right +/− posts are X88
  and 107.05. Left +/− are X132 and 151.05. Use top flats on the four 9.53
  bores. Left and right RCA are X176 and 196 with provisional 10 mm cuts.
  Gauge collar, insulating shoulders, lug swing, antirotation and wire bend
  before accepting any bore. Rear components mirror the front coordinate frame.
* The [48 V inlet fixture](supply.md) uses a separate 1.6 mm plate at X37
  on the standalone Amp or X141 on Power 2. Preserve 29.6 behind the face web
  plus mating, grip and lead space. Only the uncut blocking plate and duct
  are exported. The 12 V source and branch openings have different geometry.
* Both port boards face out. Their W1 is rear left. Align the spacer peg with
  the asymmetric recess. The spacer indexes the printed support only. A symmetric
  PCB still needs an orientation gauge. Rotate the bridge about its horizontal
  axis so its component face points inward, preserving X and reversing Y.
  Desk J1 is lower on Power and J2 above on Amp, both at local X37. The 47.65
  center pitch needs 3.45 between bodies. It is **not** the 44.45 rack pitch.
  For rack use Power 2 at rear left X181 and Amp at rear right local X37.
  The body origins are 220 apart. The 76 span crosses only this seam.
* Separate Ø6.4 insulated permit feedthroughs use rear X10 on Amp and desk Power,
  X208 on rack Power. The desk guard has an extended wing. These are fit shapes.
  The grommet, clamp, cable corridor, inner contact shroud, screw stack,
  extraction tool, blanking cover and keyed adapter insert still require design.
  Neither cosmetic guard is a load-bearing part or a proven touch barrier.
  Bodies need their own supports and rack carrier. No electrical connector
  carries the rack or stack weight. Fit strain, float, stock tolerances, rear
  tool space and live-contact inaccessibility must be proven together.
