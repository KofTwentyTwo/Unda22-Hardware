# DOCK-02 • Two-row desktop dock

**HOLD for fabrication, power and production.** This is a passive fit and
continuity study for a removable PCB between two desktop rows. There are
no active modules or sources in this assembly. Nothing has been fabricated,
mated or measured. See the [decision record](review.md).

## What fits where

Use one [DeskBridge 01](DeskBridge/), two identical
[DockCoupon 01 boards](../../hardware/boards/DockCoupon/), one
[printed fixture](fixture/README.md) and the remaining items on the
[assembly BOM](assembly.csv). The fixture holds the receptacles at the
47.65 mm desk pitch. A 44.45 mm rack row and the 220 mm horizontal
RackBridge use different geometry. The production housings, cover, rails
and modules are excluded from this bench assembly.

![Desk fixture, bridge installation and probe positions](fixture/setup.svg)

The [assembly plot](DeskBridge/checks/Assembly.svg) shows the **component
side**. J1 is at (16, 57.65) and J2 at (16, 10) in mm. Turn the board about
the horizontal X axis to face the sockets. From the installed rear J1 is
upper and J2 lower. Compare the actual connector keys, orientation marks,
back legend and coupon W1 before engagement. The hole pattern alone permits
a wrong rotation. Follow the [manufacturing sheet](process.md).

## End-to-end map

Both coupons have one J1. Each upper W point maps straight through to the
same lower W number. The rack fixture interchanges two channel pairs.
**Do not use its test matrix here.** P numbers are local names for corner
posts, numbered from the upper left across each row on the coupon face.

| Upper and lower W | Contact on every half | Separate circuit |
| --- | --- | --- |
| 1 | P1 | AMP_12 |
| 2 | P2 | AMP_RET |
| 3 | P3 | PLAYER_12 |
| 4 | P4 | PLAYER_RET |
| 5 | 1 | A1 |
| 6 | 5 and 6 | AREF |
| 7 | 10 | A2 |
| 8 | 11 | B1 |
| 9 | 15 and 16 | BREF |
| 10 | 20 | B2 |

Signal contacts 2–4, 7–9, 12–14 and 17–19 are unused. Inspect each
strapped pin separately before mating. No common chassis or ground is
provided. Compare the [schematic](DeskBridge/checks/Schematic.pdf),
[bridge lands](DeskBridge/contacts.csv) and
[coupon lands](../../hardware/boards/DockCoupon/contacts.csv).
The [cold check](inspection/README.md) calls for ten mapped paths and
45 unrelated pairs, then a removal and repeat. Record all readings,
guard bands, evidence IDs and serials. Tests of the software use synthetic data.

## What the copper can carry

**Exclude the Amp feed from the present bridge design.** Its 1.60 A
planning current allows 125 mΩ for the [allocated 200 mV loop drop](https://git.kof22.com/KofTwentyTwo/Unda22-Hardware/src/commit/410fe0535b094cd65e0b3cd8b8c0c93aeb019074/hardware/integration/README.md#distribution-design-budget). The
[routed comparison](budget.csv) includes the two breakouts and one bridge
from W to W, outbound and return. These are calculated screens at nominal
dimensions, without measured contact, temperature or process data.

| Path | Load assumption | Copper alone | Drop with 20 mΩ per contact | Drop with 30 mΩ per contact |
| --- | --- | --- | --- | --- |
| Desktop Amp | 1.60 A | 47.357 mΩ | 203.771 mV | 267.771 mV |
| Rack Amp | 1.60 A | 177.281 mΩ | 411.649 mV | 475.649 mV |
| Desktop Player | 0.65 A | 47.306 mΩ | 82.749 mV | 108.749 mV |
| Rack Player | 0.65 A | 177.281 mΩ | 167.232 mV | 193.232 mV |

[The calculator](source/paths.py) sums each segment's length divided by
its width times 0.01724 Ω·mm²/m divided by 0.035 mm, giving mΩ. Add four
contact crossings for a round trip. The
[Hirose catalog](https://info.hirose.com/hubfs/Hirose%20Electric%20Downloadable%20FX23L_Catalog_en_FX23_FX23L_CAT%20October%202024.pdf?hsLang=en#page=3)
lists 20 mΩ maximum initially at 100 mA and 30 mΩ after the 100-cycle
durability test. These values illustrate sensitivity. They do not predict
resistance at either load. The calculation omits spreading, barrels, solder,
fuses, switches, protection, external wiring and heating. The Player remains
unqualified even where its nominal result is below 200 mV.

Even ideal contacts would leave the rack's modeled copper 52.281 mΩ over
the Amp allowance. On the desk, the initial contact case leaves 45 mΩ
for the entire remaining loop, short of the 47.357 mΩ in copper alone.
At 30 mΩ per contact only 5 mΩ remains. Thicker copper by itself is a
poor remedy for the present interface.

For the next design, retain one external inlet. Evaluate a dedicated
protected supply and return on the dock PCB with a separate low-resistance
power connector for Amp. Keep its current out of the signal references.
Budget both contact pairs, protective devices and finished copper together
before selecting the connector or freezing the panel. Re-evaluate the
entire loop at low line, at temperature, under load steps and after wear.
This fixture cannot select source direction, prevent backfeed, interrupt a
fault, support hot plugging or qualify audio performance.

## Reproduce the review

From the checkout or extracted kit root, use Python 3.11 or later.
The checks read the original KiCad reports, validate independent pin and
placement data, follow the routed segments and compare the manifest.
They have no authority to approve a physical build.

```sh
python3 -m unittest discover -s manufacturing/desk-bridge/source
python3 -m unittest discover -s manufacturing/desk-bridge/inspection
python3 manufacturing/desk-bridge/source/kit.py --build
```

The output is `out/DOCK-02/Unda22-DOCK-02-HOLD.zip`. It uses fixed timestamps
and file modes, stable member order and no compression. Compare its SHA-256
across hosts for the same checkout. Also compare the SHA-256 of
[the input ledger](DOCK-02.sha256) with the independent review record.
The ledger covers this directory except the ledger itself and the decision
record, plus the coupon and the shared files enumerated in [kit.py](source/kit.py).
The rack PCB and contact map are for comparison only. Cross-references in
shared dock, cover and licensing documents may lead outside the extracted
files. Use the [parent checkout](https://git.kof22.com/KofTwentyTwo/Unda22-Hardware/src/commit/410fe0535b094cd65e0b3cd8b8c0c93aeb019074)
for those references. BENCH-01 remains a separate build with its original
evidence.

For a fresh [CAM comparison](DeskBridge/checks/CAM.txt) use KiCad 9.0.8,
its matching Python bindings and Gerbonara 1.6.3. On Linux run the first
two checks below from the root. The last command regenerates DB-01 and its reports.
Use a disposable copy. Export dates and report metadata can change.

```sh
export PYTHONPATH="hardware/boards${PYTHONPATH:+:$PYTHONPATH}"
python3 manufacturing/desk-bridge/source/verify_cam.py
python3 manufacturing/desk-bridge/source/cam_faults.py
bash manufacturing/desk-bridge/source/export.sh
```

Regenerate the mechanical files using the [CAD instructions](fixture/README.md).
Review all changes to artwork, numbers, machining requirements, test limits
and physical interfaces before proposing a new ledger with `kit.py --record`.
Preserve the old build in version control and start a new decision record
for the new digest. CI cannot generate or approve that decision.
