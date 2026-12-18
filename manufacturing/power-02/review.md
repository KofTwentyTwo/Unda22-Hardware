# POWER-02 engineering review

## Scope

Engineering record dated 2026-12-18. Owner James Maes. Human review pending.
Standards baseline KofTwentyTwo v1.2.1 at
`89affd269314c5207069f61e73ea54002bf211d7`. Parent
`d25bad330aa6e31189f61ee036c116028a9d3cc3`. Identify all inputs with the
[ledger](POWER-02.sha256). This is a schematic and simulation study
with zero physical samples, no fabrication files and no accepted deviation.
Preserve the earlier kits and their decisions. The alternative model is
outside the proposed population.

Keep all equipment isolated from power and loads. No orders, hot plugs,
stacked supplies, powered tests, speakers or mains. A charged local bank
is a separate fault source even with the external adapter removed.
No independent protection or first-power fixture has been accepted.

Manifest SHA-256 = 6827f9b3abdcd3f793deb99d292db949240e1ac28e638663cc0f992e423c2a66

## Review index

| Requirement | Through | Check | State | Record |
| --- | --- | --- | --- | --- |
| K22-HW-01 | Prototype | Build identity and limits | Evidence | KIT |
| K22-HW-02 | Prototype | Mating interfaces | Open | FIT, protected source and both receiver options missing |
| K22-HW-03 | Prototype | Hazards and obligations | Open | RISK, protection and hazard review |
| K22-PCB-01 | Prototype | Editable sources | Open | CAD, active board and libraries required |
| K22-PCB-02 | Prototype | Parts and footprints | Open | CAD, confirm lands and ratings |
| K22-PCB-03 | Prototype | Stack and design rules | Open | CAD, supplier stack and rules |
| K22-PCB-04 | Prototype | Current and signal paths | Blocked | LOSS, transient failures and routing open |
| K22-PCB-05 | Prototype | Fit and test access | Open | FIT, no placement or probes |
| K22-PCB-06 | Prototype | ERC, DRC and parity | Open | CAD, schematic only, board parity outstanding |
| K22-PCB-07 | Prototype | Supplier handoff | Open | CAD, supplier and CAM handoff missing |
| K22-EE-01 | Prototype | Port states | Blocked | GUARD, power states and independent lockout |
| K22-EE-02 | Prototype | Rail budgets | Blocked | LOSS, rail excursions in normal use |
| K22-EE-03 | Prototype | Fault protection | Blocked | GUARD, internal short damage |
| K22-EE-04 | Prototype | Stress and sequencing | Blocked | GUARD, start and discharge hazards |
| K22-EE-05 | Prototype | Signal and interference budget | Open | AUDIO, repeat with actual converter and grounding |
| K22-EE-06 | Prototype | Firmware trust boundary | NA | KIT - Analysis only, branch circuits have no firmware |
| K22-ID-01 | Prototype | Family datums | Open | FIT, new boards and trays unplaced |
| K22-ID-02 | Prototype | Shared parts and alignment | Open | FIT, branch indicators and insert alignment |
| K22-ID-03 | Prototype | Tolerance limits | Open | FIT, full tolerance chain |
| K22-ID-04 | Prototype | Stock and process | Open | FIT, extrusion and insulation process |
| K22-ID-05 | Prototype | Control feel and readability | Open | FIT, label, mute, standby and level feel |
| K22-ID-06 | Prototype | Support and service path | Open | FIT, retain covers and terminals |
| K22-HW-10 | Power | As-built sample | Open | LAB, no serials or samples |
| K22-PCB-10 | Power | Unpowered board inspection | Open | LAB, inspect unpowered assembly |
| K22-EE-10 | Power | First-power setup | Blocked | GUARD, no permitted setup |
| K22-ID-10 | Power | Mechanical inspection | Open | FIT, inspect mating and ingress |
| K22-HW-20 | Qualification | Measured test matrix | Open | LAB, qualification matrix and instruments |
| K22-PCB-20 | Qualification | As-built performance | Open | LAB, measured board performance |
| K22-EE-20 | Qualification | Power, faults and thermal | Blocked | GUARD, overload, fault and thermal results |
| K22-EE-21 | Qualification | Signal and compatibility | Open | AUDIO, compatibility, noise and immunity |
| K22-ID-20 | Qualification | Fit, wear and interaction | Open | FIT, wear and service |
| K22-ID-21 | Qualification | Approved family sample | Open | FIT, approved master sample missing |
| K22-HW-30 | Production | Lot and change control | Open | LAB, lot and change control |
| K22-HW-31 | Production | Rebuild and publication | Open | KIT, independent production rebuild and publication |
| K22-PCB-30 | Production | Fabrication and assembly acceptance | Open | LAB, yield and pilot acceptance |
| K22-EE-30 | Production | Electrical screening | Blocked | GUARD, electrical limits unresolved |
| K22-ID-30 | Production | Assembly, packaging and service | Open | FIT, installation, packaging and service |

## Evidence register

These calculations and independent engineering reviews are preliminary.
Any new hardware, changed assumptions or material revisions require review
of all affected hazards and a new record. No automated result signs a gate.

| Record ID | Method and conditions | Acceptance limit and rule | Result and source | Disposition and follow-up |
| --- | --- | --- | --- | --- |
| KIT | Rebuild from the [manifest](POWER-02.sha256) with [kit.py](checks/kit.py) | Same input digests, stable archive and all four gates held | [Tests](checks/test_kit.py) cover substitutions and packaging | Independent release verification is open |
| CAD | KiCad 9.0.8 rebuild of the [circuit](circuit/README.md) and [BOM](circuit/BOM.csv) | Zero ERC messages and exact component, pin and net agreement | [Report](circuit/results.txt) identifies 99 populated items, 327 pins and 54 named nets | Layout, DRC, board parity, CAM and footprint verification outstanding |
| LOSS | [One-face DC model](README.md#loss-allocation) at 85 °C and [winding study](magnetics/README.md) | ≤200 mV at 1.60 A, every sublimit respected, loading and uncertainty included | Calculated 171.043 and 193.717 mV. Existing header or increased post loss rejected. No measured result | Review noise, loss, incremental inductance, contacts and heat under actual load |
| GUARD | [Control study](controls/README.md) and [115 simulations](simulation/README.md) under interrupted and normal operation | No crossed limits, inadvertent arming, restart or nuisance trip | [Rows](simulation/results.csv) include switch overvoltage, TS stress and ordinary load failures. BOOT can accept a press during reset | Reject P2. Include faults upstream of L1, periodic load and brownout through the whole redesign |
| AUDIO | [Receiver model](demand/README.md) and synthetic signal limits | Maintain X4 voltage and charge margin without exceeding total J7 draw | 1.1 A step trips. 6 W per channel coherent 20 Hz demand exceeds proposed energy reserve | Require complete Amp, mute, charger, noise and distortion measurements |
| FIT | Inspect [case](../../design/industrial/u-case-1.json) and [rear datums](../../design/industrial/dock.json) against both intended interfaces | Alignment, isolation, no interference, no simultaneous sources | No integrated placement. Amp tray, exclusive source insert, Power panel and rear routes unresolved | Prove dimensions, controls, retention, cooling, access and wear on samples |
| RISK | Review fault energy, heat, polarity, reverse flow, short circuit, return loss and human access | No hazardous energy path, unsafe reset or accessible conductor | Energy remains available on both sides of a trip. Cables, service and electrical safeguards unqualified | Independent safety, interference, compliance and market review required |
| LAB | Inspect traceable samples against calibrated limits, fixtures and procedures | Accepted build, lot, raw results, uncertainty and independent decisions | Zero units, no samples or measurements | Obtain separate approvals before any physical action |

## Decision log

No fabrication, payment, connection to a source or shipment is authorized.

| Stage | Hold or authorized action, quantity and conditions | Manifest hash | Human reviewer and date | Open items, owner and next check |
| --- | --- | --- | --- | --- |
| Prototype | Hold, zero orders | 6827f9b3abdcd3f793deb99d292db949240e1ac28e638663cc0f992e423c2a66 | Pending | Maintainer to obtain CAD, FIT, hazard and process reviews |
| Power | Hold, zero powered samples | 6827f9b3abdcd3f793deb99d292db949240e1ac28e638663cc0f992e423c2a66 | Pending | Maintainer to reject P2, redesign GUARD and obtain independent review |
| Qualification | Hold | 6827f9b3abdcd3f793deb99d292db949240e1ac28e638663cc0f992e423c2a66 | Pending | Maintainer to establish measured LAB, thermal, wear and fault matrix |
| Production | Hold | 6827f9b3abdcd3f793deb99d292db949240e1ac28e638663cc0f992e423c2a66 | Pending | Maintainer to review lot control, yield, screening and service evidence |
