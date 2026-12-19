# Series 48 · design review and release gates

**Revision 02, 2026-12-19. Engineering hold.** Owner for decisions and physical
sign-off is the Unda22 maintainer. Hardware, layout, manufacturing, safety and
test reviewers still need to be assigned and sign their respective records.
The independent desk reviews here used separate AI reviewers. Nothing in these
files is a human approval. The first intended deliverable is an unpowered
engineering sample after closure of the design gates. No ordering or first
power is authorized.

## Design decisions

The 12 V amplifier branch cannot support the new goal. Retire that electrical
path from this study. Use [A48](amp/README.md), a local line stage and a
dedicated 48 V route with short rear spans. Keep high-current conductors off SD2,
the headphone path and all meter interconnects. Use a shared protected entry in
one location only. Require a physically distinct standalone or dock rear.
Electronics in this revision are hardwired. No firmware, updater, mains input
or network service is in scope. Treat every port and service fixture as capable
of externally applying voltage.

The audio targets remain **2 × 100 W into 8 Ω** and **2 × 150 W into 4 Ω**,
both driven at 1 kHz with THD+N ≤0.1%. Verify with independent noninductive
loads, differential audio measurement, declared 20 Hz–20 kHz bandwidth and
switching residue reported separately. Do not label continuous power until the
test interval, temperature, load, region-specific rating procedure and test
report have been approved. A product rating requires reactive, open, asymmetric
and short-load tests, clipping recovery, idle noise, channel balance, crosstalk,
pop, rail disturbance, EMI and steady-state temperature evidence as well.

## What the load study found

The [source and storage decision](supply.md) is to retain the four 330 µF
parts. With a 12.5 A ideal limit, use 100 W per channel as a rail test case
and separate A8 and A4L input assemblies. No commercial source has passed.
At 150 W per channel the first sampled 20 Hz bank that holds the rail is
27,000 µF. Its 54 A calculated charge demand would defeat the startup design.
The 17 A case also conflicts with the monitor and input thermal budget.

[The rack model](simulation/rack.cir.in) assumes 47.04 V at low line before
droop, 45 mΩ common path including 10 mΩ allocated to Q3, 45 mΩ onward to Amp,
0.25 or 2 µH, 1056 µF local capacitance, 20 mΩ bank ESR, precharge, 85%
conversion efficiency, 4.5 W local overhead, 2 W fixed upstream overhead and
12.45 V × 2 A at 85% on the auxiliary branch. These are assumptions, including
the loop resistance. An ideal current clamp has no foldback or recovery dynamics.
Each channel draws a simultaneous sine. At equal output watts the model does not
distinguish speaker impedance. It tests input demand only.

* [48 ngspice cases](simulation/rack.csv) include the failures. At 2 µH and 10 A
  clamp, 100 and 150 W per channel at 1 kHz give 46.24 and 45.54 V minimum.
  At 20 Hz, 85 W gives 46.22 V and 9.42 A peak. 90 W gives 46.18 V and
  9.94 A. 95 W gives 44.64 V, failing the 45 V floor. The 100 and 150 W cases
  fall outside the model below 40 V. Their numeric outputs are deliberately blank.
* A **simulated** 17 A limit gives 45.61 V minimum at 150 W per channel and
  20 Hz. Supply demand is 16.25 A peak and 10.07 A RMS. The Amp leg alone
  reaches 15.57 A peak and 9.51 A RMS. This exceeds the source allocation
  and needs actual pulse-duration and thermal qualification. Do not fit a
  higher-current adapter to solve the overload problem.
* Retain the higher output goal. For an initial 10 A investigation use 85 W
  per channel as the lower-frequency test case with more current margin.
  A qualified hardware limiter, source envelope and verified thermal performance
  would still be required. Neither assembly option enforces such a limit.
  The [Fosi 48 V adapter family](https://fosiaudio.com/products/power-supply-adapter-48v-5a-10a)
  is a sourcing lead only. No exact adapter meeting the pulse, fault, connector
  and leakage requirements has been accepted.
* The [independent Python calculation](simulation/link.py) folds both loops
  into a single 90 mΩ term. Its efficiency assumptions are 90% for 8 Ω and
  87% for 4 Ω. Compare trends only. The [bridge screen](simulation/bridge.csv)
  budgets just the two port PCBs, two mating interfaces and one bridge.
  At 90 µm finished copper, 90 °C and 1.8 mΩ per contact, desk and rack drop
  122.79 and 147.26 mV at 10 A. The rack result leaves 52.74 mV before
  the 200 mV **bridge-only** bound. The complete source loop still needs
  four-wire measurements at cold and hot limits including fuses, shunt,
  terminations and harnesses.

## Protection record

The [component BOM](entry/Entry48/BOM.csv) and [contact table](entry/Entry48/contacts.csv)
define the actual circuit. Nominal material is 1.6 mm ENIG with 70 µm copper
per side for Entry48 and 105 µm per side for all four high-current link boards.
The thickness and layout rules need supplier sign-off. The oriented library
suffix is already applied to pad geometry. Placement CCW angles are relative
to the base land pattern. Do not rotate pre-oriented lands a second time.

* Independent review found a reversed source could heat D1 continuously through
  F1. The revised circuit places [LM74500-Q1](https://www.ti.com/lit/ds/symlink/lm74500-q1.pdf#page=3)
  and a [150 V IPB048N15N5LF](https://www.infineon.com/part/IPB048N15N5LF)
  ahead of D1. The source of Q3 faces F1, its drain feeds VIN. U2 EN follows
  SOURCE. C4 returns to SOURCE. The predicted Q3 loss at 10 A is 0.48 W at
  4.8 mΩ or 1 W at an assumed hot 10 mΩ. Recheck gate charge, actual junction
  temperature and cold reversal. This device alone cannot stop forward current.
* **Open transient gate.** U2 sees FUSED ahead of the
  [SMCJ51A](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1).
  The 82.4 V clamp point exceeds U2's ±65 V absolute limit. Require a verified
  input envelope within ±60 V at the device including ringing, or redesign the
  front end. Check loaded unplug, prebias, charged reverse transitions, shorts,
  failed Q3, TVS fault, harness inductance and source OVP together. No hot mating.
* [LTC4368-2](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4368.pdf)
  controls opposing [Q1/Q2](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb020n10n5lf-datasheet-en.pdf)
  with RETRY grounded for forward-current latch. UV and OV can recover, and
  reverse-current behavior differs from forward latch. A 39 nF
  [C0G capacitor](https://www.mouser.com/catalog/specsheets/Knowles_9-3-2025_Datasheet%201210J1K00393JCTVM2.pdf)
  and 22 kΩ set the ramp study. C6 adds local high-frequency bypass and
  [C3](https://www.digikey.com/en/products/detail/panasonic-industry/EEU-FC2A100/285721)
  uses the 2.5 mm pitch 10 µF 100 V part. Check the downstream bank, wiring,
  shunt Kelvin pickup, timer and startup load against the hot MOSFET safe
  operating area. A single pulse graph at room temperature cannot clear this.
* [Calculated limits](simulation/protection.csv) use ±0.25% per UV/OV resistor
  including provisional drift, ±10 nA input leakage, the specified comparator
  ranges and ±2% total for the [2 mΩ shunt](https://www.vishay.com/docs/30122/wslp.pdf).
  Include up to 10 µA extra Q4 sink current on the 40.2 kΩ / 499 Ω divider.
  Expected UV rising is 41.59–44.62 V, UV falling 39.97–42.00 V and OV rising
  50.70–52.77 V. Require 45–50.4 V at A48 in normal service. Check actual
  tolerance, loss of divider reference, delays and overshoot at every device.
* **Sustained overload.** The forward breaker estimate is
  19.61–30.61 A, with different thresholds near zero output. A 3 Ω DC fault
  on a 47.04 V supply with 90 mΩ path could sustain 15.22 A below the breaker.
  Neither the [15 A fuse](https://www.bourns.com/docs/product-datasheets/sf-2410f-t.pdf)
  nor the [auxiliary fuse](https://www.digikey.com/en/products/detail/littelfuse-inc/0454002-MR/1984441)
  guarantees rapid isolation at its nominal rating. [Entry48 revision 02](entry/README.md)
  adds an analog latch through Q4 and UV. The modeled DC trip range is
  7.755–9.731 A. At 15 A the late case clears within 98.11 ms under the
  assumed gate delay. Check actual delay, latch retention, fault energy
  and branch selectivity.
* **Repeated startup.** [Retry analysis](entry/retry.csv) shows that a
  pre-existing 3 Ω fault on an automatically recovering 10 A supply can miss
  both current trips. One modeled attempt deposits about 5 J in the pass
  path. Repetition can average 81 W. Require source lockout, deliberate
  reset, a bounded first attempt and hot safe operating area evidence. The normal auxiliary budget is ≤1 A sustained and
  ≤2 A startup. Confirm copper necks, contact heating and fuse derating.
* The modeled connected bank stores up to 2.17 J under the stated capacitance
  and 50.4 V assumptions. Discharge through Entry R8 alone to 1 V is about
  32 s. **An unplugged Amp loses R8.** R28 and R29 give approximately 95 s
  with both working or 189 s with one open. These are estimates, never safe
  waiting times. Guard the inlet, block removal while energized, verify residual
  voltage and require a discharge fault strategy. No exposed male terminal
  is assumed dead.

## Independent review and open decisions

| Finding | Change made and remaining acceptance evidence |
| --- | --- |
| Brownout, status voltage and false rearm | A48 U4, PGOOD and the two DC windows drive SAFE_N and U9. U14 isolates the two DVDD signals and U13/U12 return a fault. A 5 ms command followed by a 7 ms interruption could rearm the previous latch. U15 adds an inhibit on a falling edge. The [timing tests](amp/test_brownout.py) cover this case. The [window detector](amp/README.md#detecting-an-open-run-wire) holds U15 in reset for a sustained open. With 1 ms assumed detection, an initially open wire rejoined after 12 ms and an interruption longer than the inhibit both stay muted. **A brief initial opening or a forced low followed by a high can still arm.** Require independent authorization, characterize detection delay and test all command and status faults |
| Resistive RUN connection | The first window divider could accept a 28 kΩ contact held for 500 ms before full reconnection. The revised 100 kΩ / 22.1 kΩ divider keeps that test muted. Verify U11 and U16 threshold ordering across real supplies and transitions. Short-to-ground and other faults still need independent supervision |
| Logic supply collapse | R61–R63 now separate the timing capacitors from the input clamps. Simulated capacitor discharge is below 4.15 mA per pin at −1% resistance and 3.366 V. Verify clamp current, actual gate delays and combined backfeed under partial power |
| DC on a speaker | The [detector simulation](amp/checks/analysis.txt) crosses after about 50 ms at ±48 V. Across 4 Ω that could deposit roughly 29 J before bridge shutdown. RESET cannot disconnect a shorted transistor. Require independent interruption of both floating channels and a verified load energy limit |
| Excessive demand at low impedance | A8 predicts 94.30 W at 8 Ω and 178.86 W at 4 Ω for 2 Vrms and 100 Ω source. A4 predicts 143.27 W and A4L 94.61 W at 4 Ω. These are linear requests. Add limiting, minimum-level rearm and a defined load envelope before rating |
| Open speaker resonance | [Filter study](damping/README.md) found +28.81 dB unloaded in a passive model. A candidate RC branch consumed 23.66 W per channel in one stress case. Neither proposed damper is adopted. Validate switching, reactive loads, ultrasonic stability, interference and hot inductance |
| Distribution enable edges | The five-pad AND gate failed its slew screen. Rerouted to six-pad [SN74LVC1G97](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10). Reviewer verified B low gives A AND C, all six contacts, both stencils and J5 polarity. 54 mV modeled high margin needs leakage, threshold, CTR, timing and temperature tests |
| Player voltage and startup | [SD2](distribution/README.md) adds a six-resistor trim bank on Power 2. The previous low case was 11.383 V. With calibration and allocated ripple and dynamics, the new low case is 11.513 V against 11.50 V required. A forced 600 mV dip still gives 11.274 V. Qualify the converter, thresholds, trim retention and each load. Core A1 needs a ≤350 mA limit plus sequencer. VU B first fixture needs 50 mA and controlled ramps. Use no direct connection |
| Housing and permits | Rotated Entry48, separated permission and power exits, added asymmetric spacer and standalone panel. Check 100% of rear harness polarity, button travel, card retention, lens alignment and unplug barriers. The [posts](https://www.pomonaelectronics.com/files/datasheets/binding-post-gold-plated.pdf), [terminals](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-15-2-508-1715721) and [bridge contacts](https://datasheet.lcsc.com/datasheet/pdf/c172c44cfb7744e1ae21813d451cbbb2.pdf?productCode=C99896#page=7) need exact plating, current curve, mating drawing and first-fit gauge |
| Heat path | 300 W out at 85% implies 52.94 W stage loss. A 35 °C ambient to 75 °C sink at this heat needs ≤0.756 K/W to ambient before other losses. Fixed spreader misses the die-contact budget. A floating boss study removes the hard seats and needs independent springs and bonding. At 25 µm, 5 W/(m·K) and 19.2 mm² the ideal interface alone is 0.26 K/W. No pressure, bond, spreading, lid TIM, enclosure or ambient path is qualified |

## Desktop verification

[Independent board readback](checks/netread.py) compared 1,324 distinct
PCB contact identities to the design tables across 11 boards. It checked
584 of those in the eight retained IPC-D-356 files, counting split lands
once. The A48 and input verifiers regenerate inspection files separately.
The six Series 48 host suites cover the input, local protection, sustained
overload, retry, distribution, damping, storage and assembly contracts.
Reimport of 19 STEP outputs and inspection of 17 polymer meshes passed.
The inlet plate is a solid blank. Separate part validity does not establish
assembly fit, repeatable retention or guarding.

## Gate record

Baseline [KofTwentyTwo hardware profiles](https://git.kof22.com/KofTwentyTwo/standards/src/commit/08e26905d35e77c8e7858ca7a576678330f52f7b/standards/hardware)
and v1.2.1 repository adoption apply. This is a gap assessment, with no
waivers. The human maintainer must record evidence and disposition by revision.

| Requirement | Current evidence | Stop condition |
| --- | --- | --- |
| HW-01–03, EE-01–06 | Revision, shared interface, failure analysis, power and signal models | No source fault envelope, safe independent speaker shutdown, full compatibility or approved market safety and EMC plan |
| PCB-01–07 | Eleven native projects, ERC, DRC, parity, CAM checks, component and placement tables | No signed supplier process, independent full copper and stencil release, all land comparisons, tolerance stack, fixture or assembly acceptance |
| ID-01–06 | Standard bodies, controls, register and two installation layouts | Missing closure of all fits, clearances, tactile and optical acceptance, process capability, thermal path and guarding |
| HW-10, PCB-10, ID-10, EE-10 | No sample or powered work | Unpowered first article, fixture, instrument ratings, calibrated limiting, isolation, thermal aborts, emergency stop and discharge plan need review before any energy source |
| HW-20, PCB-20, EE-20–21, ID-20–21 | No measurements | Require serial-numbered reports, raw data, tolerances, calibrated setup, all supported arrangements, production materials and independent acceptance |
| HW-30–31, PCB-30, EE-30, ID-30 | Review archive and reproducible input hashes only | Supplier DFM, lot sampling, end-of-line limits, golden assembly, labeling, packaging, service, field failure response and signed manufacturing release outstanding |

Any changed part, source, geometry, copper, stencil, contact finish, wiring or
calibration invalidates the affected evidence. Quarantine mixed revisions, bad
hashes, ambiguous polarity, missed operation, unintended enable, unexpected
return bond, voltage outside contract or excess temperature. Preserve failures
and link corrective actions before another review.
