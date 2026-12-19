# Entry48 revision 02 · sustained overload disconnect

**Engineering hold, 2026-12-19.** No fabrication, power, hot mating or production
approval. These are calculations and behavioral simulations. A second analog
channel now commands both pass FETs off for forward overloads below the
[LTC4368-2](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4368.pdf#page=3)
prompt threshold. It shares RS1, U1, Q1/Q2 and the return with the prompt
breaker. A single failure can disable both functions.

## What changed

[Source](build.py) generates the [schematic](Entry48/Entry48.kicad_sch),
[PCB](Entry48/Entry48.kicad_pcb), [parts](Entry48/BOM.csv),
[placements](Entry48/placement.csv) and [contacts](Entry48/contacts.csv).
The 54 × 108 mm outline, M3 holes, J1/J2/J3, 70 µm copper, two-layer stack
and all high-current routes are unchanged. Follow the [wiring and orientation
record](../interfaces.md). Fit 38 parts for Power 2, 36 for standalone with
F2 and J3 omitted. The four bridge boards remain revision 01.

| Part and evidence | Connection and design check |
| --- | --- |
| U3 [INA293B3](https://www.ti.com/lit/ds/symlink/ina293.pdf#page=3) | Pins 4/5 sense positive/negative. The B pinout puts supply on 3. Take separate 0.24 mm tracks to both RS1 sense branches at x = 33.4 mm. Gain 100 V/V across [2 mΩ](https://www.vishay.com/docs/30122/wslp.pdf) gives 0.200 V/A. Pin 1 drives R9. Common mode −4 to 110 V, one direction only. |
| U4 [TLV3012B](https://www.ti.com/lit/ds/symlink/tlv3012.pdf#page=8) | Push-pull pin 1 starts low during POR. Tie REF 5 to IN− 4. IN+ 3 sees R9 from U3, R10 feedback and C7 to RTN. High TRIP drives Q4 through 1 kΩ. R13 pulls its gate down. Use the B version with input tolerance during power loss. |
| U5 [LM4040A50I](https://www.ti.com/lit/ds/symlink/lm4040.pdf#page=17) | [10 kΩ R11](https://yageogroup.com/component-documentation/download/specsheet/RC2512FK-0710KL) feeds MON5 from VIN, upstream of Q1. Pin 1 is cathode, 2 and 3 to RTN. C8 and C9 bypass U4 and U3. R5/R6 now divide MON5 by two to ENABLE. Loss of MON5 pulls SHDN low. This divider cannot detect all partial brownouts. |
| Q4 [2N7002P](https://assets.nexperia.com/documents/data-sheet/2N7002P.pdf#page=6) | Pins 1/2/3 are gate, source, drain. Q4 sinks UV at U1 pad 2, preserving the fast gate discharge. Lower R1/R2 to 40.2 kΩ and 499 Ω. [UV rising](../simulation/protection.csv) screens at 41.594–44.624 V with 0–10 µA extra leakage. The 10 µA number is specified at 60 V drain, zero gate, 150 °C. Confirm actual leakage at 0.2 V gate and ~0.5 V drain. |
| [R9](https://www.digikey.com/en/products/detail/yageo/RT0805BRD0744K2L/1075902), R10, [C7](https://www.digikey.com/en/products/detail/kemet/C1206C225K5RACTU/2215529) | 44.2 kΩ, 100 kΩ and 2.2 µF X7R. Monitor positive current averaged by an RC network. It cannot enforce RMS heating or I²t limits for arbitrary pulse trains. |

U3/U4 use the TI DBV land sizes 1.1 × 0.6 mm on 2.6 mm rows, U5 DBZ
1.3 × 0.6 mm on 2.1 mm rows. Pitch is 0.95 mm. Q4 uses enlarged
1.1 × 0.65 mm SOT-23 lands on 2.2 mm rows and a 90° rotation. Review
the delta against [Nexperia figure 19](https://assets.nexperia.com/documents/data-sheet/2N7002P.pdf#page=12),
corner radii, paste, mask registration and component orientation with the
assembler. Oriented library footprints already include the stated rotation.
Inspect Kelvin errors from the two-terminal shunt, return gradients and the
additional sense branches. Verify U1 and U3 pickup separately.

## Calculated limits and retained failures

For r = R9/R10, τ = C7 × R9/(1+r). The U3 output at trip is
(1+r) × threshold − r × TRIP-low. Nominal τ is 67.43 ms. With TRIP at
4.7 V and U3 at zero the lowest feedback voltage is 1.4356 V, above the
1.30 V upper threshold. The latch holds after the fault current disappears
while MON5 remains valid. Shorting R10, opening R10, losing U5 or opening
RS1 invalidates this analysis.

* Screen effective RS1 at ±2%, combined U3 gain error at ±0.25% and
  output offset at ±25 mV. The latter includes ±50 µV input, up to
  0.5 µV/°C drift, and allowance for layout, supply and common-mode error.
  Require actual installed values to meet these allocations.
* Allow ±0.25% on each precision resistor and effective C7 of 1.32–3.08 µF
  after tolerance, bias, temperature and aging. Use 1.180–1.300 V for U4
  including the 1.223–1.260 V reference at 25 °C, 100 ppm/°C drift,
  9 mV offset, up to 8 mV hysteresis and additional supply, common-mode,
  ground and leakage error. Use 0–0.2 V output low and ≥4.7 V high.
  These are validation limits. TI specifies output swing at 5 V and 5 mA.
* The 128 endpoint combinations give **7.755–9.731 A DC** through RS1
  with 8.955 A nominal. Reserve 20 mA for upstream bias. Keep the 10 A
  allocation as a ceiling. Loads near 8 A can trip on some assemblies.
  The prompt breaker remains approximately 19.61–30.61 A at normal output.
  Neither F1 nor a 17 A source limiter clears a sustained 15 A load by design.

[Closed-loop ngspice steps](disconnect.csv) start with an empty C7, powered
monitor, 50.4 V on the UV divider and an imposed DC current until isolation.
The [deck](disconnect.cir.in) models a 40 Ω Q4, a 180 pF effective gate load
and a lumped 50 µs delay from the UV fault to current removal. U1, MOSFETs
and the source are behavioral. Times include the assumed delay. The
15.223 A case uses 47.04 V / (3 Ω + 90 mΩ) as its current stimulus.

| Current through RS1 | Early ms | Nominal ms | Late ms | Late A²s |
| --- | ---: | ---: | ---: | ---: |
| 10 A | 62.61 | 152.34 | 340.46 | 34.05 |
| 15 A | 30.93 | 61.33 | 98.10 | 22.07 |
| 15.223 A | 30.28 | 59.88 | 95.59 | 22.15 |
| 17 A | 25.97 | 50.50 | 79.62 | 23.01 |

All twelve cases held UV near 46 mV at 590 ms, with zero simulated load
current throughout 400–600 ms. At 15 A the late case could pass about
74.2 J from a 50.4 V source before opening. Local capacitors can add
[2.17 J](../simulation/protection.csv). Check actual downstream discharge,
wire, connector, PCB neck and fuse withstand, DC interrupt ability and branch
selectivity. A load below threshold can dissipate hundreds of watts indefinitely.

The [audio sweep](waveform.csv) feeds the [rack model](../simulation/rack.cir.in)
source current into all three untripped RC networks. It assumes 47.04 V open,
2 µH, full auxiliary demand, two in-phase 20 Hz channels and 85% efficiency.
Take maxima over 0.9–1 s. Positive margin means AVERAGE remained below the
threshold. This run keeps the load connected to show crossing severity.

| W per channel | Clamp A | Source peak / mean A | Early / nominal / late margin mV |
| --- | ---: | ---: | ---: |
| 85 | 10 | 9.42 / 5.07 | +321 / +503 / +606 |
| 100 | 17 | 10.98 / 5.85 | +200 / +389 / +497 |
| 150 | 17 | 16.25 / 8.45 | **−206** / +7 / +130 |

A single 16.25 A, 10 ms pulse after steady 5 A passes the calculated
endpoint screen. Repeated full-power demand can trip. The 8.45 A mean
alone exceeds early pickup, and 7 mV nominal margin cannot support a
production claim. The [10.07 A RMS](../simulation/rack.csv) study also
exceeds the 10 A thermal allocation. Retain 85 W per channel as a derated
investigation only. The 17 A cases are stress simulations.

## Startup fault and automatic restart

**Reject any source that can restart a shorted or collapsed feed on its own.**
The 15 A step assumes continuous current after the switches have turned on.
An existing fault during startup can repeatedly heat Q1 without crossing
either current threshold. Grounding RETRY latches a forward overcurrent
event. A cleared UV event permits a new gate ramp after the input returns
to the valid window. See [LTC4368 Figure 5 and pp. 11–14](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4368.pdf#page=11)
and the [22/32/45 ms turn-on delays at the specified test point](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4368.pdf#page=4).

[The startup calculation](retry.py) assumes a 3 Ω load before enable,
47.04 V at VIN and 1320 µF initially discharged. With slew
S = 35 µA / 39 nF = 897.44 V/s, current I = C × S + Vout / R reaches
10 A at 26.446 V after 29.469 ms. Assume the adapter then collapses
below 39.97 V, UV opens immediately and removing the load lets VIN
recover above 44.624 V. The [UV thresholds](../simulation/protection.csv)
apply at VIN. Collapse is an imposed source response, independent of Vout.

Integrating (VIN − Vout) × I over that ramp gives **5.0004 J** and
a 213.3 W peak including charging. During a 32 ms wait the bank discharges
through the load to 8.18 mV. Resuming from that voltage gives a 61.46 ms
cycle, 4.9999 J per repeat and **81.35 W mean pass loss** if cycling
persists. With MON5 maintained, nominal AVERAGE peaks at 0.2903 V on
the first attempt and 0.4854 V at periodic equilibrium, below 1.242 V.
The exact first-order RC response uses increasing current during each
ramp and zero current during each wait. It carries C7 voltage between
attempts. A [numerical regression](test_retry.py) independently steps
40 attempts and checks the energy and voltages.

[Selected extremes](retry.csv) cover 378 combinations of input, clamp,
ramp and wait, each with 128 monitor corners. Positive MinMargin means
even the closest modeled monitor misses the fault. Every case is a hold.

| Fault | Source clamp | Largest first pulse | Highest mean pass loss | Closest monitor margin |
| --- | ---: | ---: | ---: | ---: |
| 3 Ω | 10 A | 9.995 J | 128.45 W | 295 mV |
| 3 Ω | 12.5 A | 13.279 J | 142.78 W | 12.7 mV |
| 0.3 Ω | 10 A | 1.487 J | 53.69 W | 896 mV |
| 0.3 Ω | 12.5 A | 2.302 J | 78.85 W | 795 mV |
| Bolted short, imposed 10 ms pulse | 10 A | 5.040 J | 157.50 W | 532 mV |
| Bolted short, imposed 10 ms pulse | 12.5 A | 6.300 J | 196.88 W | 390 mV |

* Sweep 45/47.04/50.4 V and all three gate delays. For finite R, sweep
  [1056/1320/1705.58 µF](../simulation/startup.csv) and 488.40/897.44/1619.43 V/s
  from 20/35/60 µA gate estimates and +5/0/−5% C2. Ignore gate-charge
  dead time, source recovery delay, other loads, wiring, ESR, switching
  transients and thermal feedback. Both clamps through a 2.04 mΩ shunt
  stay below even the 30 mV low-output breaker screen.
* For zero ohms prescribe a 50 µs, 1 ms or 10 ms rectangular pulse at
  full VIN and clamp current before interruption. Bank and slew columns
  are unused for these rows. Actual source collapse, current overshoot,
  protection delay and downstream bank discharge require separate evidence.
  Longer exposures and larger energies are possible. A real regulator
  could hold current without reaching UV.
* Assign all pass loss to Q1 for screening. [Infineon diagrams 3 and 4](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb020n10n5lf-datasheet-en.pdf#page=6)
  show single-pulse SOA at 25 °C case, zero duty and transient thermal
  impedance. The 29.47 ms ramp exceeds the plotted 10 ms pulse duration.
  At 35 °C ambient, 81.35 W mean would require total junction-to-ambient
  resistance below 1.42 K/W just to stay under [150 °C maximum junction
  temperature](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb020n10n5lf-datasheet-en.pdf#page=3)
  on average, before ripple or margin. The 40 K/W datasheet PCB example
  uses 6 cm² copper in still air. Obtain hot linear-mode SOA, case
  temperature, thermal impedance and actual VDS/ID versus time for both
  devices. Neither joules alone nor average temperature clears a pulse.

**Upstream acceptance requirement.** Independent hardware must remove
source current and latch the feed off on every short, fault current limit,
stalled ramp or supply collapse, including at first enable and after
brownout. Prove one bounded first attempt within the hot SOA and conductor
limits, then zero further attempts even if the source, UV or MON5 recovers.
Interrupt before the earliest possible restart and within the independently
verified first-pulse limit, whichever comes first. Do not use 22 ms as a
permitted fault duration. Reject hiccup, automatic current-limit recovery,
unattended rearm on power restoration and credible faults that escape
detection. Require deliberate reset after isolation, verified discharge
and fault clearance. A two-wire supply that cannot distinguish a fault
from a valid load needs additional independent protection. No qualifying
implementation or test record exists here. Keep power on hold.

## Supply, fault and recovery gates

1. **Monitor bias.** Allocate 4.90–5.10 V for MON5. At 45 V and +2% R11,
   ≥3.91 mA is available. Allow U3 2.25 mA, U4 3.6 µA, divider 0.261 mA,
   signal loads 0.25 mA and U5 95 µA minimum. At 60 V and −2% R11,
   even a short draws ≤6.13 mA and dissipates ≤0.368 W in R11 against
   1 W at 70 °C. [R1](https://yageogroup.com/component-documentation/download/specsheet/RT0805BRD0740K2L)
   dissipates ≤63.4 mW at 50.4 V and ≤89.8 mW at 60 V against
   [103 mW derated at 85 °C](https://yageogroup.com/content/datasheet/asset/file/pyu-rt_1-to-0-01_rohs_l#page=6).
   Check hotspots. U5 open can overvolt MON5. U5 short can cause slow shutdown.
   Neither condition is independently protected.
2. **Gate turnoff.** [U1](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4368.pdf#page=4)
   lists 30 mA minimum fast sink versus 40 µA slow minimum under specified
   test conditions. Allow 3 mA for possible C2 backfeed through R7.
   [Q1/Q2](https://www.infineon.com/assets/row/public/documents/24/49/infineon-ipb020n10n5lf-datasheet-en.pdf#page=4)
   list 195 nC typical each at 10 V. Assuming 300 nC each gives 22.3 µs
   at 27 mA. Allow 2 µs UV propagation and 6 µs fast turnoff in the
   50 µs budget. Verify remaining comparator, Q4 and switching delays,
   actual charge at 13.1 V drive, Miller coupling and overshoot. U4's
   4 µs specification uses a 100 mV overdrive step. A slow ramp can differ.
3. **Linear operation.** As a separate stress bound, assume a stiff supply
   and uninterrupted ramp despite the protection. A 3 Ω load during a
   0.4884 V/ms ramp to 50.4 V can impose 212 W peak and 14.56 J on the
   pass device from load current alone. Integrate Vout × (Vin − Vout) / R
   for 103.2 ms. Charging the bank adds up to 2.17 J. Prove hot safe
   operating area over the complete waveform and repetitive starts.
   A near-short, source foldback or UV cycling can reset the latch or
   bypass this timing screen. Require independent source shutdown.
4. **Rearm.** Q4 clamps UV while MON5 stays up. A reset requires source
   isolation and discharge of MON5, C7 and the input and output banks.
   Treat any power loss as possible automatic rearm. Verify residual voltage,
   fault removal and safe muting before a controlled restart. No elapsed
   time alone proves discharge. Check latch dropout through all line dips
   and prebiased restarts. U1 RETRY stays grounded for prompt forward faults.
5. **Transient rejection.** [U2](https://www.ti.com/lit/ds/symlink/lm74500-q1.pdf#page=4)
   sees FUSED before Q3 and D1. The [SMCJ51A](https://www.littelfuse.com/assetdocs/tvs-diodes-smcj-datasheet?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1)
   clamp point is 82.4 V at 18.2 A. Reject a source permitting 76.8 V
   unless independent upstream protection confines the actual SOURCE and
   EN waveforms to the ±60 V design envelope including ringing, with all
   pin-specific limits respected. Check backfeed, charged reversal and
   inductive turnoff. Q3 alone provides no reverse-current cutoff.

## Reproduction and acceptance

Run in a disposable repository copy under `manufacturing/series-48` with
KiCad 9.0.8, pcbnew, Gerbonara 1.6.3 and ngspice 45.2.

```sh
bash entry/export.sh
python3 -B entry/monitor.py
python3 -B entry/retry.py
python3 -B -m unittest discover -s entry
uvx --offline ruff check entry
uvx --offline ruff format --check entry
```

[ERC](Entry48/checks/ERC.txt) and [DRC including parity](Entry48/checks/DRC.txt)
were clean. [Independent CAM](Entry48/checks/CAM.txt) compared X2, Excellon,
stencil, installed coordinates and schematic. The tests also check monitor
pins in IPC-D-356. Future controlled qualification needs actual trip limits
including recovery, ≤100 ms at 15 A and ≤350 ms at 10 A from a cold filter,
continued isolation after current removal, no false trips at the derated
load and evidence for every fault gate above. Quarantine any missing
component, alternate pinout, assembly departure or missed threshold.
[System review](../review.md) governs physical authorization.
