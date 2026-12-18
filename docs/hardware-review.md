# BENCH-01 engineering review

## Scope

Unda22 hardware study dated 2026-12-17. Owner James Maes, maintainer review
pending. No samples, lots or production variants exist. See [readiness](readiness.md)
for quantities, intended use, exclusions, hazards, prior design corrections
and test methods. [Build files](../hardware/BENCH-01.sha256) identify the
actual design revision independently of the commit containing this review.
Standards baseline v1.2.1 with proposal `2d66d0e40609a0c6d81d90ca694c8bc8fced46e3`.
No exception or approval. All checks affected by the changed interfaces require
retest. Independent document and CAD reviews are automated assistance.

Manifest SHA-256 = 8a87f5516eb3b99dcf2c4e5fa0d4eb72b4f56609c4928e65e83e895640bd00d5

## Review index

| Requirement | Through | Check | State | Record |
| --- | --- | --- | --- | --- |
| K22-HW-01 | Prototype | Build identity and limits | Evidence | Identity |
| K22-HW-02 | Prototype | Mating interfaces | Evidence | Circuits |
| K22-HW-03 | Prototype | Hazards and obligations | Open | Hazard review and jurisdiction |
| K22-PCB-01 | Prototype | Editable sources | Evidence | Sources |
| K22-PCB-02 | Prototype | Parts and footprints | Open | Vendor gauges and manufacturer drawing approval |
| K22-PCB-03 | Prototype | Stack and design rules | Evidence | Sources |
| K22-PCB-04 | Prototype | Current and signal paths | Blocked | Circuits. Current and return behavior unverified |
| K22-PCB-05 | Prototype | Fit and test access | Open | Physical probes and connector access |
| K22-PCB-06 | Prototype | ERC, DRC and parity | Evidence | CAM |
| K22-PCB-07 | Prototype | Supplier handoff | Open | Supplier DFM and solder process |
| K22-EE-01 | Prototype | Port states | Evidence | Circuits |
| K22-EE-02 | Prototype | Rail budgets | Blocked | Circuits. Low-line failure and unknown load transients |
| K22-EE-03 | Prototype | Fault protection | Blocked | Circuits. Timed trip and backfeed prevention |
| K22-EE-04 | Prototype | Stress and sequencing | Blocked | Circuits. VU hard start exceeds limit |
| K22-EE-05 | Prototype | Signal and interference budget | Open | Noise, crosstalk and transient limits |
| K22-EE-06 | Prototype | Firmware trust boundary | Open | Production controller and update paths |
| K22-ID-01 | Prototype | Family datums | Evidence | Geometry |
| K22-ID-02 | Prototype | Shared parts and alignment | Evidence | Geometry |
| K22-ID-03 | Prototype | Tolerance limits | Open | Tolerance stack and actual parts |
| K22-ID-04 | Prototype | Stock and process | Open | Supplier finish and process approval |
| K22-ID-05 | Prototype | Control feel and readability | Open | Shaft feel, fitted dial and visibility |
| K22-ID-06 | Prototype | Support and service path | Open | Carrier loading, retention and servicing |
| K22-HW-10 | Power | As-built sample | Open | Serialized sample |
| K22-PCB-10 | Power | Unpowered board inspection | Open | Physical inspection record |
| K22-EE-10 | Power | First-power setup | Blocked | Circuits. Protected bench fixtures unavailable |
| K22-ID-10 | Power | Mechanical inspection | Open | Measured clearances |
| K22-HW-20 | Qualification | Measured test matrix | Open | Instrumented samples |
| K22-PCB-20 | Qualification | As-built performance | Open | Assembled-board limits |
| K22-EE-20 | Qualification | Power, faults and thermal | Open | Rail and thermal margins |
| K22-EE-21 | Qualification | Signal and compatibility | Open | Audio, interference and fault tests |
| K22-ID-20 | Qualification | Fit, wear and interaction | Open | Wear, retention and impact tests |
| K22-ID-21 | Qualification | Approved family sample | Open | Approved reference unit |
| K22-HW-30 | Production | Lot and change control | Open | Lot controls and traceability |
| K22-HW-31 | Production | Rebuild and publication | Open | Repeatable supplier build and rights review |
| K22-PCB-30 | Production | Fabrication and assembly acceptance | Open | Inspection and yield data |
| K22-EE-30 | Production | Electrical screening | Open | Validated end-of-line fixtures |
| K22-ID-30 | Production | Assembly, packaging and service | Open | Shipping, repair and packaging evidence |

## Evidence register

| Record | Evidence and decision criterion | Result and limitations |
| --- | --- | --- |
| Identity | [BENCH-01](readiness.md) and [manifest](../hardware/BENCH-01.sha256) | Engineering review only. One each except two coupons. No order. |
| Sources | [Six KiCad designs](../hardware/boards/) and board rules, stack, BOM, placement, [cold fixture](../hardware/boards/interconnect/README.md) | Editable sources and manufacturing exports. Confirm process tolerances before any order. |
| CAM | [Core](../hardware/boards/Core/checks/CAM.txt), [Power](../hardware/boards/Power/checks/CAM.txt), [VU](../hardware/boards/VU/checks/CAM.txt), [level](../hardware/boards/LevelCard/checks/CAM.txt), [bridge](../hardware/boards/RackBridge/checks/CAM.txt), [coupon](../hardware/boards/DockCoupon/checks/CAM.txt) | Six projects with zero reported ERC, DRC, unconnected or parity violations. Plot comparisons passed. No physical inspection. |
| Circuits | [Interfaces and limits](../hardware/integration/README.md), [VU simulation](../hardware/boards/VU/checks/verification.txt) | The original low-line supply misses Core's minimum and hard VU startup exceeds 20 µA. Revised models pass selected conditions. No calibrated measurements. |
| Geometry | [Control and enclosure measurements](../design/industrial/README.md), [assembly gauge checks](../tools/check_u_case.py), [control trial](../manufacturing/u-case/controls.md) | Shared nominal CAD data. 26 printable case pairs checked. Manufacturing and load tolerances require samples. |

## Decision log

All holds apply to the manifest above. No human release, bench or order decision
has been recorded. A new revision needs a new evidence review.

| Stage | Status | Owner and next record |
| --- | --- | --- |
| Prototype | Hold | Maintainer and supplier to review process, contacts, parts, mounting and hazardous failures |
| Power | Hold | Electrical reviewer to inspect the unpowered sample and independent protection fixtures |
| Qualification | Hold | Engineering owner to review measurements, interoperability, thermal and abuse testing |
| Production | Hold | Maintainer to review first article, disposition of all limits, repeatability and lot controls |
