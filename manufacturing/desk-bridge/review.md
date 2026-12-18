# DOCK-02 engineering review

## Scope

Two-row desktop fit and continuity study, dated 2026-12-18. Owner James Maes.
Human review pending. One DB-01, two DC-01 and one FRAME-02 form a single
trial fixture. No samples or lot numbers exist. The [assembly BOM](assembly.csv)
defines the hardware. The [interface drawing](README.md), [process limits](process.md)
and [inspection sequence](inspection/README.md) apply to this configuration only.

KofTwentyTwo v1.2.1 with hardware profiles merged at
`89affd269314c5207069f61e73ea54002bf211d7`. The parent hardware revision
is `410fe0535b094cd65e0b3cd8b8c0c93aeb019074`. The
[input ledger](DOCK-02.sha256) identifies this revision separately from the
commit containing this record. BENCH-01 has an unchanged ledger. DOCK-02
reuses its coupon with a different bridge, mapping, spacer arrangement and
workholder. Recheck every interface on actual samples. No earlier decision
or exception transfers. Hardware reviews by automated agents are engineering
checks only.

No supply, signal source, module, load or harness may be connected. Verify
individual joints and orientation. Avoid forced mating, sharp edges,
contamination and probe slip. Incorrect orientation or a damaged solder joint
can escape a simple continuity test. The conductors have no overcurrent,
sequencing or reverse-current protection. The Amp calculation fails. No
live operating mode or powered test is proposed for this fixture.

Manifest SHA-256 = d403a4c86a994a833f569250ba18b0e75cce5b89c3b4173b2be521425caca3ec

## Review index

| Requirement | Through | Check | State | Record |
| --- | --- | --- | --- | --- |
| K22-HW-01 | Prototype | Build identity and limits | Evidence | DB |
| K22-HW-02 | Prototype | Mating interfaces | Open | DB, supplier and physical mating confirmation |
| K22-HW-03 | Prototype | Hazards and obligations | Open | PROCESS, hazard and market review |
| K22-PCB-01 | Prototype | Editable sources | Evidence | DB |
| K22-PCB-02 | Prototype | Parts and footprints | Open | PROCESS, real part and footprint check |
| K22-PCB-03 | Prototype | Stack and design rules | Evidence | CAM |
| K22-PCB-04 | Prototype | Current and signal paths | Blocked | LOSS, Amp exceeds the downstream allocation |
| K22-PCB-05 | Prototype | Fit and test access | Open | FIT, check real probe paths |
| K22-PCB-06 | Prototype | ERC, DRC and parity | Evidence | CAM |
| K22-PCB-07 | Prototype | Supplier handoff | Open | PROCESS, supplier acceptance and secondary solder trial |
| K22-EE-01 | Prototype | Port states | Evidence | PASSIVE |
| K22-EE-02 | Prototype | Rail budgets | Blocked | LOSS, Amp exceeds the downstream allocation |
| K22-EE-03 | Prototype | Fault protection | Blocked | PASSIVE, protection absent |
| K22-EE-04 | Prototype | Stress and sequencing | Open | No energized conditions defined |
| K22-EE-05 | Prototype | Signal and interference budget | Open | No live signal or interference qualification |
| K22-EE-06 | Prototype | Firmware trust boundary | NA | PASSIVE - No controller or firmware is fitted |
| K22-ID-01 | Prototype | Family datums | Evidence | FIT |
| K22-ID-02 | Prototype | Shared parts and alignment | Evidence | FIT |
| K22-ID-03 | Prototype | Tolerance limits | Open | FIT, gauge actual tolerance stack |
| K22-ID-04 | Prototype | Stock and process | Open | PROCESS, spacer and print inspection |
| K22-ID-05 | Prototype | Control feel and readability | Open | FIT, inspect orientation marks and service handling |
| K22-ID-06 | Prototype | Support and service path | Open | FIT, verify insertion, retention and access |
| K22-HW-10 | Power | As-built sample | Open | COLD, as-built sample needed |
| K22-PCB-10 | Power | Unpowered board inspection | Open | COLD, calibrated inspections outstanding |
| K22-EE-10 | Power | First-power setup | Blocked | LOSS, no protected powered setup |
| K22-ID-10 | Power | Mechanical inspection | Open | FIT, actual measurements outstanding |
| K22-HW-20 | Qualification | Measured test matrix | Open | COLD, qualification matrix outstanding |
| K22-PCB-20 | Qualification | As-built performance | Open | No board sample |
| K22-EE-20 | Qualification | Power, faults and thermal | Blocked | LOSS, power path rejected |
| K22-EE-21 | Qualification | Signal and compatibility | Open | Live signal compatibility outstanding |
| K22-ID-20 | Qualification | Fit, wear and interaction | Open | FIT, measured insertion and wear |
| K22-ID-21 | Qualification | Approved family sample | Open | FIT, family sample approval |
| K22-HW-30 | Production | Lot and change control | Open | PROCESS, lot control |
| K22-HW-31 | Production | Rebuild and publication | Open | ARCHIVE, release review |
| K22-PCB-30 | Production | Fabrication and assembly acceptance | Open | PROCESS, process and yield data |
| K22-EE-30 | Production | Electrical screening | Open | COLD, production test limits |
| K22-ID-30 | Production | Assembly, packaging and service | Open | FIT, packaging and service review |

## Evidence register

The following checks use the DOCK-02 design identified above. Engineering
records dated 2026-12-18 belong to the project maintainer. Sample,
calibration and measurement uncertainty are absent for these calculations.
Instrument identities, lot data and a named human decision remain open.

| Record ID | Method and conditions | Acceptance limit and rule | Result and source | Disposition and follow-up |
| --- | --- | --- | --- | --- |
| DB | Compare order codes, orientations, contact map and schematic to explicit coordinates | 2 headers, 2 sockets, 10 distinct circuits and 12 unused signal positions per half | [Assembly](assembly.csv), [map](DeskBridge/contacts.csv), [verification](source/paths.py) | Design checked. Confirm parts and physical keys |
| CAM | KiCad 9.0.8 ERC, DRC and parity, Gerbonara 1.6.3, D-356 comparison | Zero rule issues or missing connections, match plotted and drilled data | [ERC](DeskBridge/checks/ERC.txt), [DRC](DeskBridge/checks/DRC.txt), [CAM](DeskBridge/checks/CAM.txt), [test export](DeskBridge/checks/DeskBridge.d356). 82 strokes and 59 test file records. Two G90 header advisories, absolute drill positions matched | Nominal data checked. Confirm supplier interpretation and inspect physical boards |
| PROCESS | [Job comparison and assembly limits](process.md) | Ø1.20–1.30 finished plated holes, Ø1.60–1.70 lands and accepted process for all posts | No supplier confirmation. 16 posts lack paste and may sit below the far surface | Hold for written tolerances, solder trial and first article |
| LOSS | Trace lengths, widths and four modeled contact crossings with two coupons | ≤200 mV including all downstream losses | [Model](budget.csv). At 20 mΩ per contact, Amp gives 203.771 mV desktop and 411.649 mV rack. Player gives 82.749 and 167.232 mV. No thermal or transient allowance | Amp path rejected. Rework distribution and qualify all branches |
| FIT | [Fixture solid](fixture/frame.step), [sweeps](fixture/fit.csv) and [view](fixture/setup.svg) | Meet the stated nominal CAD floors. Check 20 W and 16 post approaches plus insertion | 43 nominal checks passed. [Mechanical limits](fixture/README.md) include separate shell study. Only the frame has a print model in this kit | Verify printed dimensions, ledge, solder space, seating, tooling, fastener fit and retention |
| COLD | [Procedure and record checker](inspection/README.md) | Per sweep 10 paths below 1 Ω and 45 pairs above 10 MΩ including uncertainty, repeat after refit | Synthetic checker tests only. No readings, serials, images or calibration | Physical records and human review required |
| PASSIVE | Inspect the [schematic](DeskBridge/checks/Schematic.pdf) and fitted parts | No active control or update surface | Passive copper and mating connectors only | Reassess with any module, test equipment interface or controller |
| ARCHIVE | [Build tool](source/kit.py) validates the input ledger and compares each archive entry with its source | Exact byte match to recorded inputs and portable ZIP headers | Local engineering package only. No released lot configuration | Rebuild independently and keep the decision separate |

## Decision log

The same digest applies to each row. These entries record the current
holds. No human approval, shipment, submission to a board house or
authorization to fabricate is implied.

| Stage | Hold or authorized action, quantity and conditions | Manifest hash | Human reviewer and date | Open items, owner and next check |
| --- | --- | --- | --- | --- |
| Prototype | Hold, zero orders | d403a4c86a994a833f569250ba18b0e75cce5b89c3b4173b2be521425caca3ec | Pending | Maintainer to resolve PROCESS, FIT and safety review |
| Power | Hold, zero powered samples | d403a4c86a994a833f569250ba18b0e75cce5b89c3b4173b2be521425caca3ec | Pending | Maintainer to keep fixture passive and redesign LOSS before a separate powered build |
| Qualification | Hold | d403a4c86a994a833f569250ba18b0e75cce5b89c3b4173b2be521425caca3ec | Pending | Maintainer to review actual samples, COLD and a qualification matrix |
| Production | Hold | d403a4c86a994a833f569250ba18b0e75cce5b89c3b4173b2be521425caca3ec | Pending | Maintainer to approve a future design, process capability and lot controls |
