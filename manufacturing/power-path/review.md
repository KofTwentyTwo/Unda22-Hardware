# POWER-01 engineering review

## Scope

Engineering record dated 2026-12-18. Owner James Maes. Human review pending.
The [assembly schedule](assembly.csv) defines one cold fixture per trial, either
AD-01 desk or AR-01 rack with two AP-01 ports. Test both variants separately.
The P1.1 guard is a schematic-only study with zero physical units. No lots,
as-built records, instruments, calibrated readings or exceptions exist.

Standards baseline KofTwentyTwo v1.2.1 with hardware profiles at
`89affd269314c5207069f61e73ea54002bf211d7`. Product parent
`0e8b39303db01187f65a8374742dff5e4d9328f2`. The [input list](POWER-01.sha256) binds this design.
The [older dock's failure](../desk-bridge/review.md) prompted a dedicated
supply and return. Its J7 harness, contacts, support parts, cover route and
review decisions do not transfer. All interfaces, carriers, loading, operating
limits and faults need re-evaluation on the assembled system. Automated checks
and independent agent reviews provide engineering evidence only.

Disconnect every supply and load. No energized operation, simultaneous
sources, speakers, equipment interconnects or chassis current. Inspect for
pinch, burrs, probe slips, swarf, polarity errors and damaged insulation.
There is no safe first-power procedure for these files.

Manifest SHA-256 = 16a83f32156dc757ea893488b16c1eb88bbb3aca40b68abd230cba73999dada9

## Review index

| Requirement | Through | Check | State | Record |
| --- | --- | --- | --- | --- |
| K22-HW-01 | Prototype | Build identity and limits | Evidence | KIT |
| K22-HW-02 | Prototype | Mating interfaces | Open | FIT, check bolted interface, guards and probe reach |
| K22-HW-03 | Prototype | Hazards and obligations | Open | RISK, sample safety and market review |
| K22-PCB-01 | Prototype | Editable sources | Evidence | KIT |
| K22-PCB-02 | Prototype | Parts and footprints | Open | PARTS, physical qualification and P1.1 footprints |
| K22-PCB-03 | Prototype | Stack and design rules | Evidence | CAM |
| K22-PCB-04 | Prototype | Current and signal paths | Blocked | LOSS, old header rejected and installed route undefined |
| K22-PCB-05 | Prototype | Fit and test access | Open | FIT, probe, insulation and retention measurements |
| K22-PCB-06 | Prototype | ERC, DRC and parity | Evidence | CAM |
| K22-PCB-07 | Prototype | Supplier handoff | Open | PARTS, written hole and thickness limits outstanding |
| K22-EE-01 | Prototype | Port states | Open | GUARD, return loss, port states and brownout qualification |
| K22-EE-02 | Prototype | Rail budgets | Blocked | LOSS, adapter and complete installed path unproven |
| K22-EE-03 | Prototype | Fault protection | Blocked | GUARD, short exceeds transient limit |
| K22-EE-04 | Prototype | Stress and sequencing | Blocked | GUARD, stored energy and startup supervision |
| K22-EE-05 | Prototype | Signal and interference budget | Open | RISK, audio coupling and interference tests |
| K22-EE-06 | Prototype | Firmware trust boundary | NA | KIT - Passive copper and hardware logic only, no firmware |
| K22-ID-01 | Prototype | Family datums | Evidence | FIT |
| K22-ID-02 | Prototype | Shared parts and alignment | Evidence | FIT |
| K22-ID-03 | Prototype | Tolerance limits | Open | FIT, thermal travel and preload |
| K22-ID-04 | Prototype | Stock and process | Open | PARTS, material, plating and process qualification |
| K22-ID-05 | Prototype | Control feel and readability | Open | FIT, marks, key engagement and handling |
| K22-ID-06 | Prototype | Support and service path | Open | FIT, cover, access, carrier and restraint |
| K22-HW-10 | Power | As-built sample | Open | COLD, serials, lot records and calibrated inspection |
| K22-PCB-10 | Power | Unpowered board inspection | Open | COLD, bare board and joint inspection |
| K22-EE-10 | Power | First-power setup | Blocked | GUARD, independent protection and safe setup required |
| K22-ID-10 | Power | Mechanical inspection | Open | FIT, sample inspection |
| K22-HW-20 | Qualification | Measured test matrix | Open | COLD, complete qualification matrix and instruments |
| K22-PCB-20 | Qualification | As-built performance | Open | CAM, sample performance |
| K22-EE-20 | Qualification | Power, faults and thermal | Blocked | GUARD, measured interruption and thermal limits |
| K22-EE-21 | Qualification | Signal and compatibility | Open | RISK, compatibility and signal integrity |
| K22-ID-20 | Qualification | Fit, wear and interaction | Open | FIT, wear and service trials |
| K22-ID-21 | Qualification | Approved family sample | Open | FIT, approve family sample |
| K22-HW-30 | Production | Lot and change control | Open | PARTS, lot traceability and configuration control |
| K22-HW-31 | Production | Rebuild and publication | Open | KIT, independent release rebuild and publication review |
| K22-PCB-30 | Production | Fabrication and assembly acceptance | Open | PARTS, process capability and pilot yield |
| K22-EE-30 | Production | Electrical screening | Blocked | GUARD, screening limits and failure containment |
| K22-ID-30 | Production | Assembly, packaging and service | Open | FIT, assembly instructions, packaging and service |

## Evidence register

Evidence applies to this input digest only. Results are analytical, computational
or synthetic. The affected commissioning tests require new authority, fixtures,
measured uncertainty, independent review and recorded samples.

| Record ID | Method and conditions | Acceptance limit and rule | Result and source | Disposition and follow-up |
| --- | --- | --- | --- | --- |
| KIT | Check the [input ledger](POWER-01.sha256), counts, roles and review with [kit.py](checks/kit.py) | Both passive variants rebuild, all entries identical, no active parts in the fixture | [BOM](assembly.csv), [projects](bridge/README.md), [guard](protection/README.md) | Preserve holds, verify release independently |
| CAM | KiCad 9.0.8 parity, ERC, DRC and Gerbonara 1.6.3 comparison on three passive designs | Zero findings, all faces, drills and net identities match | [AD](bridge/AmpDesk/checks/CAM.txt), [AR](bridge/AmpRack/checks/CAM.txt), [AP](bridge/AmpPort/checks/CAM.txt). Review absolute-mode advisories | Supplier CAM preview and coupon required. No active layout |
| PARTS | Reconcile two [seats and joint sets](interfaces/BOM.csv) with three bare boards | [Plating, finished sizes and fabrication requirements](bridge/README.md) including ±0.05 mm holes | Published standard hole and thickness tolerances exceed limits. Post electrical rating absent | Written process capability, qualification, finish and lot data needed |
| FIT | [CAD replay](interfaces/README.md) at 20 ±2 °C with second and third keys, covers and bores | All 60 recorded floors and 31 design bore locations, wrong face rejected | [Nominal results](interfaces/fit.csv). Three-guide fit rejects the modeled two-guide reversal | Verify preload, guides, wear, differential movement, bottom rack crossing and actual cover |
| LOSS | [Full round trip](checks/loss.py) at 1.60 A with 30 mΩ protection, one face at 85 °C | ≤200 mV and every individual allocation met | [Model](loop.csv) 161.123 mV desk and 183.797 mV rack with a new direct connection. Both legacy header cases fail | No release without measurements on a complete revised assembly |
| GUARD | [P1.1](protection/README.md) ERC, net and device checks, startup and interruption sensitivities | Respect all pin limits, stop and latch within thermal and pulse limits | [Model](protection/results.txt) crosses U1 OUT minimum. Clamp and stored energy unresolved | Reject energized use. Redesign and check every corner on a protected surrogate |
| COLD | [Private inspection records](inspection/README.md) across both force directions and a refit | Each post ≤10 mΩ, complete passive loop ≤80 mΩ, isolation >10 MΩ with uncertainty | Checker exercised with synthetic inputs only | Verify sample identity, calibration, contact evidence and independent disposition |
| RISK | [System boundaries](README.md) and [hazards](interfaces/README.md) | No live contact, alternate returns, overheating, reverse connection or damage | Open fixture lacks guarding, return supervision and approved electrical protection | Resolve stored energy, mounting, service, EMC, supply isolation, compliance and disposal before release |

## Decision log

No fabrication, payment, connection to a source or shipment is authorized.

| Stage | Hold or authorized action, quantity and conditions | Manifest hash | Human reviewer and date | Open items, owner and next check |
| --- | --- | --- | --- | --- |
| Prototype | Hold, zero orders | 16a83f32156dc757ea893488b16c1eb88bbb3aca40b68abd230cba73999dada9 | Pending | Maintainer to obtain PARTS, FIT, hazard and process reviews |
| Power | Hold, zero powered samples | 16a83f32156dc757ea893488b16c1eb88bbb3aca40b68abd230cba73999dada9 | Pending | Maintainer to reject P1.1, redesign GUARD and obtain independent review |
| Qualification | Hold | 16a83f32156dc757ea893488b16c1eb88bbb3aca40b68abd230cba73999dada9 | Pending | Maintainer to establish measured COLD, thermal, wear and fault matrix |
| Production | Hold | 16a83f32156dc757ea893488b16c1eb88bbb3aca40b68abd230cba73999dada9 | Pending | Maintainer to review lot control, yield, screening and service evidence |
