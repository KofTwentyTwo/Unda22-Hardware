# BENCH-01 engineering handoff

**Hold for fabrication, first power and production.** No unit exists for
inspection. This record proposes one small unpowered study. It does not
describe a complete headphone interface or authorize a purchase.

## What to review

| PCB and links | Quantity | Engineering change | First outstanding decision |
| --- | --- | --- | --- |
| [Core A1](../hardware/boards/Core/manufacturing.md) · [BOM](../hardware/boards/Core/BOM.csv) | 1 | Analog driver, level input, test points, corrected IC lands, 0.15 mm legend | Confirm relay, jack, supported pot, harnesses, discharge and independent shutdown |
| [LevelCard 01](../hardware/boards/LevelCard/README.md) · [BOM](../hardware/boards/LevelCard/BOM.csv) | 1 | Supported six-terminal volume control and strain relief | Gauge formed lugs, shaft clocking and both ends of travel |
| [VU B](../hardware/boards/VU/manufacturing.md) · [BOM](../hardware/boards/VU/BOM.csv) | 1 | Grounded outputs, series protection sections, grounded input startup model | Confirm dummy-load fixture, isolation from supply wiring and real winding parameters |
| [Power A1](../hardware/boards/Power/manufacturing.md) · [BOM](../hardware/boards/Power/BOM.csv) | 1 | Low-voltage fused distributor, revised Q1 and C2 lands and insulation constraints | Confirm protected external source, Q1 insulation, load bank, thermal and hardware trip tests |
| [RackBridge 01](../hardware/boards/interconnect/README.md) · [BOM](../hardware/boards/RackBridge/BOM.csv) | 1 | Routed 220 mm connector span, two DC pairs and two signal banks | Review recessed posts, solder process and gauge setup |
| [DockCoupon 01](../hardware/boards/interconnect/README.md) · [BOM](../hardware/boards/DockCoupon/BOM.csv) | 2 | Two identical breakout boards, ten paths and revised fastener clearance | Prove independent contact access, assembled fit and actual pin mapping |

The [37-row review](hardware-review.md) binds the [build manifest](../hardware/BENCH-01.sha256)
to this scope. Quantity seven is a planning quantity. The assembly tables
cover electronics per variant. Mechanical hardware and consumables are listed
in the [controls](../manufacturing/u-case/controls.md), [stock study](../manufacturing/u-case/README.md),
[dock](../manufacturing/dock/README.md) and [cover](../manufacturing/bridge-covers/README.md)
records. Wire cut lengths, crimp pull force, insulating pieces, inserts, bond
materials, all vendor substitutions and final yields still need approval.

## Independent review and corrections

1. **Board interchange.** KiCad 9.0.8 all-severity ERC and DRC with schematic
   parity ran on all six projects. Inspect each board's `checks` folder, including
   `CAM.txt`, alongside its `fabrication` folder. The independent Gerbonara 1.6.3
   comparison covers the closed profile, separate drill files, pad identities,
   mask and paste locations, straight routed strokes and filled polygon boundaries.
   The check does not qualify the fabricator or predict assembly yield.
2. **Input faults.** The earlier VU limiter could be bypassed by a ground fault.
   Revision B returns each dummy to ground and distributes resistance in series.
   A fast start still exceeds the quiet-transient limit when input capacitor
   charging is included. The proposed controlled ramp has simulation evidence
   only. See [measurements](../hardware/boards/VU/checks/measurements.csv).
   Loss of supply, wrong wiring after the limiter, actual meter ballistics and
   chassis faults remain unqualified.
3. **Interfaces.** The [electrical register](../hardware/integration/README.md)
   defines both sides of the passive tap, two separate signal returns, tentative
   branch limits and the low-line failure. No shared DC or signal connection is
   cleared. The 100 mA initial Core fixture needs controlled slew. An ordinary
   fuse does not implement the timed cutoff. Never plug headphones into a test setup.
4. **Control and rack fit.** The [family drawing](../design/industrial/family.svg)
   uses a shared 300° dial and printed face system. A measured shim takes up
   the VU axial gap. The washer clears the cover lug by 0.50 mm nominal and
   the PCB clears the cap return by 1.24 mm. The breakouts route around the
   M2 heads. The desk pitch is 47.65 mm and rack pitch 44.45 mm. A 44.20 mm
   body leaves only 0.25 mm before tolerances. Check finished metal, restraint,
   stacked heat and actual plugs. Older gallery and film assets are illustrative.
5. **Data integrity.** Negative tests exercise an incorrect VU part number,
   missing copper, placement changes, the wrong Power drill and connector swaps.
   Candidate manufacturing files have no supplier acceptance. Use a new record
   when any tracked design, populated option, process or fixture changes.

## Rebuild the review package

From a clean checkout run the [contribution tests](../CONTRIBUTING.md), then
`python tools/build_review.py`. Find the review archive and assembly, fixture
and exclusion BOMs in `out/BENCH-01`. The assembly file retains board references
and counts both coupons. Do not combine fixture lines with board population
or convert excluded lines into an order. The archive includes source, per-board
placement files, assembly views, Gerber jobs, drills, model data, drawings and
license notices. Use the archive for engineering review only. Do not upload it
to a manufacturer or distribute it as a production package.

For a changed design, regenerate in a disposable checkout per board instructions,
review all content changes and run the CAM comparison again. Use
`python3 ../check_handoff.py` inside Core, Power and VU, then
`python3 -m interconnect.verify_cam` from `hardware/boards`. Re-run CAD fit
and slicer checks after mechanical changes. Only after these reviews, use
`python tools/verify_build.py --record` to propose a new snapshot. Preserve old
records in version control and create the new stage decisions independently.
CI verifies the snapshot and never refreshes it.

## Separate DOCK-02 study

The [desktop build](../manufacturing/desk-bridge/README.md) adds one short
bridge and reuses two copies of the original coupon. Its
[decision record](../manufacturing/desk-bridge/review.md),
[fixture](../manufacturing/desk-bridge/fixture/README.md) and
[inspection procedure](../manufacturing/desk-bridge/inspection/README.md)
apply only to the two-row desktop assembly. It has its own manifest.
The [route model](../manufacturing/desk-bridge/budget.csv) puts the Amp over
200 mV on both desk and rack at the initial catalog contact limit. Exclude
that power path pending redesign. There is no measured result for either
branch. All BENCH-01 gates and quantities above remain unchanged.

## Separate POWER-01 study

The [dedicated Amp branch](../manufacturing/power-path/README.md)
addresses the failed dock budget with a separate feed and return. The new
[loss model](../manufacturing/power-path/loop.csv) excludes the old J7
connector and requires a lower rack crossing. It does not qualify either
previous kit or the existing covers. The [P1.1 study](../manufacturing/power-path/protection/README.md)
fails a simulated short. Keep every source and load disconnected. The
[decision record](../manufacturing/power-path/review.md) covers only the
new passive variants and the electrically separate schematic study.

## Remaining product work

Core still needs a DAC, USB interface, hardware DC fault supervisor, sequenced
mute, measured audio performance, isolated multi-meter distribution and
volume-controlled amplifier feed. There are no validated designs for a powered
desk or rack backplane, complete Spectrum or Scope, standalone Player electronics,
stereo power amplifier, passive monitors or production power supply. Panel
firmware is portable logic only. A production review also needs applicable market
requirements, a tested first article, safety and EMC evidence, a verified supplier
build, measured acceptance limits, lot traceability, packaging and service procedures.

## Series 48 integration

[Series 48 revision 02](../manufacturing/series-48/README.md) adds eleven routed
projects and reuses the LevelCard. The 48 V entry, bridge and amplifier form a
separate electrical system. Never connect them to BENCH-01 or POWER-01. Power 1
and Power 2 use the same small-output board with different populations. The
original Core and VU boards still need their own current limits and sequencing.
The [power study](../manufacturing/series-48/supply.md) compares two amplifier
loads, bass storage, input protection and adapter options. The local stage
includes DC monitoring. Independent speaker isolation, fault-safe restart,
power supply and heat removal remain open.
The [review record](../manufacturing/series-48/review.md) tracks failed and
unverified requirements. No procurement, fabrication or power approval follows
from passing the source checks.

## Repository scope

Unda22-Hardware is public. This engineering preview stays in the Internal
tier until the project moves to Product before its first public release.
See the [scope rules](https://git.kof22.com/KofTwentyTwo/standards/src/branch/main/policies/README.md)
and [merged inventory change](https://git.kof22.com/KofTwentyTwo/standards/pulls/68).
BENCH-01 uses KofTwentyTwo v1.2.1 and the original pre-merge hardware profile snapshot at
`2d66d0e40609a0c6d81d90ca694c8bc8fced46e3`.

The maintainer confirmed coverage for automated CodeQL analysis on Gitea.
See the [scan scope and limitations](../CONTRIBUTING.md#codeql) and
[threat model](security/threat-model.md). Review the
[badge requirements](security/best-practices.md) before release.
Publication of the sources leaves the manufacturing and power holds in place.
