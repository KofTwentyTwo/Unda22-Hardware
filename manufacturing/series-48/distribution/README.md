# SD1 · Power 1 and Power 2 small outputs

**Engineering review only, 18 December 2026. Hold ordering, fabrication and energization.** The simulated voltage margin fails a converter sensitivity case. **J10 and J20 are dummy-load ports only. Do not attach Core A1 or VU B.** No sample, qualification, hardware test, thermal result, supplier process or mains interface is approved.

Open [Distribution](cad/Distribution.kicad_pro) and either [Face1](Face1/Face1.kicad_pro) or [Face2](Face2/Face2.kicad_pro) in KiCad 9.0.8. Each has local libraries and a schematic, PCB, BOM, pin table, placement, fabrication plots, drill data, assembly view, IPC-D-356, ERC, DRC and independent artwork checks.

**Select exactly one population.** The common schematic shows both options. [BOM](cad/BOM.csv) FIT and DNP columns govern, with separate [Power1](cad/assembly/Power1/) and [Power2](cad/assembly/Power2/) stencils and placements. Never populate both inputs. Use the corresponding face board and its own BOM, stencil and placement. [Pin table](cad/pins.csv) lists all physical pins. All connectors are internal, cold-mate only. Labels and harness retention must prevent interchangeable branch and control plugs reaching the wrong circuit.

## Feed and distribution

* Power 1 uses an external isolated regulated 12.00–12.25 V at J1 with source shutdown at 2 A. J1 [XHP-3](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf), SXH-001T-P0.6, 22 AWG, pin 1 positive, 2 vacant, 3 RET12. F1 feeds the drain of [AO4407A](https://www.aosmd.com/res/datasheets/AO4407A.pdf). This protects against cold reversed input only. An already live BUS12 can feed back through Q1. Do not parallel supplies.
* Power 2 takes protected 45–50.4 V from Entry48 J3 to J2, [VHR-2N](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf), SVH-21T-P1.1, 20 AWG, straight through, pin 1 positive, 2 PRI. F2 and [B3100B](https://www.diodes.com/part/view/B3100B) feed U1 [TEN 40-4812N](https://www.tracopower.com/products/ten40n.pdf), 36–75 V in, isolated 12 V 3.33 A out. Pins 1/2 input positive/return, 3 remote open, 4/5 output positive/return, 6 trim open. Treat separation as functional. Never bond PRI, shield, case, Amp return or scope ground to RET12. The dedicated Amp feed stays off this PCB.
* Both options use a [Littelfuse 0452002.MRL](https://www.littelfuse.com/assetdocs/fuse-452-and-454-datasheet?assetguid=8C87AA93-80A7-4EA8-8749-A19BA03901C2), 2 A time delay, 50 A breaking at 125 VDC. Verify prospective fault current, clearing energy and upstream coordination. The series fuses do not impose a 2 A peak limit.
* J2 total effective capacitance must measure ≤100 µF including 2 × 1 µF 100 V X7R and the unspecified converter input filter. Require ≤2 V/ms upstream, giving ≤0.20 A capacitive current. Allow 1.5 A converter startup plus 0.10 A reserve, 1.8 A total estimate. Reject >2 A startup or >1 A sustained. No local active limiter. At 24.9 W and assumed 85% efficiency, 44 V at U1 implies 0.67 A plus bleeds and 4.4 W converter heat. Verify derating in the closed enclosure. R1/R2 give a conditional 9.31 s to 1 V at 100 µF and 50.4 V with both intact. Confirm actual discharge.
* Standby controls the small outputs and requests Amp mute. U1 and the primary feed remain live. Never treat standby as isolation.

| Header | Power 1 allocation | Power 2 allocation | Dummy-load budget |
| --- | --- | --- | --- |
| J10 | Core | Core | 350 mA |
| J20 | VU | VU | 200 mA |
| J30 | One other meter | Scope | 350 mA |
| J40 | DNP | Spectrum | 350 mA |
| J50 | DNP | Player | 650 mA |

The three external budgets total **0.900 A**, the five total **1.900 A**. Reserve 35 mA for common bleeds, monitoring, LDO, control, optocoupler, face, eFuse bias and pull-ups combined. Reserve 8 mA per switched rail for its 3.3 kΩ bleed, 52.76 kΩ detector and lamp. Even a shorted lamp draws through 4.7 kΩ, giving <6.73 mA combined at 12.45 V and −1% resistance. This totals **0.959 A and 1.975 A** or 11.94 W and 24.59 W at 12.45 V. The 2 A secondary design allowance leaves 25 mA in Power 2. Measure actual overhead, startup and dynamic peaks. No capacity for additional accessories is assigned.

[PH](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) PHR-2 and SPH-002T-P0.5S, 24 AWG. Pin 1 switched positive, 2 RET12. Keep each complete contact and wire loop ≤160 mΩ. Never inject external power. The cables, external mating hardware, retention and signal-side backfeed paths require separate verification.

Each [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) has reverse blocking, latching overcurrent trip and open ITIMER for minimum delay. RILM 6.49 kΩ gives about 0.514 A, Player 3.32 kΩ about 1.004 A. These trips exceed normal load ceilings. OVLO is nominally 12.91 V. The 3.3 nF slew capacitor targets 20 ms to 12 V. For representative dummy loads allow ≤100 µF external per port plus local 4.7 µF. Require loads to wait for PG and at least 75 ms from enable. No downstream delay circuit is provided. Simultaneous charging at a screening 1.3 V/ms adds about 0.684 A. Validate actual slew, capacitive load and [B130](https://www.diodes.com/part/view/B130) negative catch at cable release against eFuse absolute limits. The green lamp senses the switched rail. PG rising at about 10.99 V indicates a locally enabled output only.

J11/21/31/41/51 PHR-3 serve the corresponding branch. Pin 1 accepts an open-drain inhibit to pin 2 RET12, pin 3 carries PG to the face. Use J3.4 for global shutdown. Individual inhibits leave RUN asserted, even when all are active. **They do not request Amp mute.** Require independent Amp mute and lockout for branch service.

### RUN and permit corrections

Use the six-pad U5 board and the corresponding assembly files together. Earlier five-pad U5 layouts and stencils are incompatible. U5 is now [SN74LVC1G97DBVR](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10). Pins 1 and 2 go to RET12. Pin 3 is INT_N, 4 drives LIGHT, 5 is AUX3V3 and 6 is RUN. Table 7-1 with B low implements RUN AND INT_N. The [Schmitt inputs](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=13) have no slew-rate requirement. The previous [LVC1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf#page=5) specified 10 ns/V and [AUP1G08](https://www.ti.com/lit/ds/symlink/sn74aup1g08.pdf#page=6) still limits slew to 200 ns/V. With 200 pF total per line even a 7.5 kΩ pull-up gives about 1.15 µs/V locally near 2 V from a 3.3 V bias. Do not substitute either five-pin gate.

R9 and R60 use 7.5 kΩ. R16/26/36/46/56 use 470 kΩ with 1 MΩ EN pulldowns. With ±5% bias, 1% resistors, ≤15 µA total parasitic load per control net and all five clamped, RUN ≥ (3.135 − 7575 × 15 µA) / (1 + 5 × 7575 / 465300) = **2.794 V** and INT_N ≥3.021 V. [TI's threshold table](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=5) lists VT+ maximum 1.87 V at 3.0 V and 2.74 V at 4.5 V, VT− minimum 0.84 V and 1.41 V respectively. Use the wider 2.74/0.84 V envelope for screening and confirm actual thresholds across 3.135–3.465 V. The two test voltages alone do not guarantee interpolation. The smallest calculated high margin to this screen is 54 mV. Allow ≤0.5 µA external leakage at each released clamp plus 0.1 µA eFuse EN leakage within the overall allocation. Even using this lowest RUN, an independently released EN remains ≥1.695 V versus 1.223 V maximum rising threshold. Limit clamp low to 0.4 V.

The all-off sink bound is 3.465 / 7425 + 15 µA = 482 µA, below the [LTC2954 EN 500 µA test point](https://www.analog.com/media/en/technical-documentation/data-sheets/2954fb.pdf#page=3) for 0.4 V low. INT_N has a 3 mA low-level test point at 0.4 V. The offline check covers 8 and 32 static combinations. The [RC model](permit.cir) assumes 200 pF total per control net and all five inhibits active. Its Schmitt switches cross the screening threshold after 5.33 µs on RUN and 3.40 µs on INT_N. The model tracks a shutdown request, release and subsequent stop. It excludes device propagation, collector delay, cable coupling, supply startup and brownout. Measure actual line capacitance, edge timing and pickup, leakage and Amp response. A persistent inhibit or an all-clamped board leaves permission dependent only on RUN and INT_N.

### Existing board incompatibilities

* [Core A1](../../../hardware/boards/Core/README.md) needs an external **350 mA hard maximum** at J1. Its first bench sequence calls for a separate 100 mA ceiling, 200 ms ramp and timed independent shutdown. The 6.49 kΩ breaker trips around 514 mA. Core C1 alone is 220 µF before C2, bias, driver and relay charging. Keep Core J5 low during startup and reset and ≥5 seconds after stable power, with controlled mute before removal. Core requires its own 3.3 V push-pull sequencer. SD1 PG and the unrelated floating SD1 J5 cannot drive Core J5.
* [VU B](../../../hardware/boards/VU/README.md) requires its own 50 mA bench ceiling and 4 V/s ramps in both directions. Its 100 µF C1 has ±20% tolerance, ahead of other loads. The 200 mA allocation cannot enforce this test profile. The passive Core tap may remain live during VU shutdown.
* The existing J1 headers use XH and the SD1 branches use PH. Omit adapters. A future interface needs separately qualified current limiting, ramp and latch-off, output sensing after cable loss, the Core enable delay and defined signal muting. Verify first with dummy loads and include added voltage drops in the cable budget. Never raise a bench limit to force startup.

## Hardware control and face wiring

[TLV70433](https://www.ti.com/lit/ds/symlink/tlv704.pdf) feeds 3.3 V bias. [TPS3700](https://www.ti.com/lit/ds/symlink/tps3700.pdf) and [LTC2954-1](https://www.analog.com/media/en/technical-documentation/data-sheets/2954fb.pdf) share RUN and KILL. Nominal BUS12 rising thresholds are 11.60 and 12.44 V, falling about 11.44 and 12.27 V. Divider, reference and hysteresis errors preclude a guaranteed connector voltage window. No firmware. Hold B01 about 0.33 s to start, about 6.46 s to force shutdown. A short press while on requests shutdown. A future supervisor would have to terminate RUN after a graceful stop. Verify the 512 ms KILL blanking interval, brownout restart and held-key behavior.

| Connection | Pin order and service |
| --- | --- |
| J3 PHR-4 | 1 PB_N momentary to return, 2 RET12, 3 INT_N output, 4 RUN open-drain sink only. No external voltage. |
| J4 XHP-4 | 1 PB_N, 2 RET12, 3 vacant, 4 LED_V through 100 Ω to 3.3 V. Rear-solder to W1 pins 1/2/3 respectively, omitting vacant J4.3. |
| W2 through W4 or W6 | One 24 AWG lead each to J11.3 onward in branch order. Provide strain relief. Each PG drives a [PMV16XN](https://assets.nexperia.com/documents/data-sheet/PMV16XN.pdf) with 470 kΩ pulldown and a red lamp through 1.5 kΩ. Check brightness with all lit. |
| J5 XHP-2, Power 2 | 1 floating collector, 2 emitter straight to [AmpInput J5](../input/README.md). No shared return or jumper. |

U5 requires RUN and INT_N high to drive the [VOS618A-3](https://www.vishay.com/docs/83465/vos618a.pdf#page=3) through R62, 680 Ω ±1%. Using U5's 2.4 V output test minimum at 3 V and −16 mA and a 1.5 V LED drop gives 1.31 mA. The shorted LED bound is 5.15 mA. Vishay tests 0.4 V maximum saturation at 1 mA LED and 250 µA collector current. The 1.5 V forward drop entry is at 50 mA. Confirm transfer and low-current LED voltage over temperature and aging. The Amp side draws about 70 µA. Require ≥2.5 V allowed and ≤0.5 V inhibited there. **The signal can return after button release. Amp must latch mute on any loss and require deliberate local re-arm.** Test open and short faults. Neither PG nor the optocoupler confirms a valid audio stream or successful Player shutdown.

## Physical and assembly review

Top view with rear up, x right, y down. SD1 is 92 × 122 mm with four insulated M3 holes Ø3.4 at x 5/87 and y 5/117. Branch centers x 83 and y 45.6 + 16 n mm, n from 0. Target 1.6 mm ENIG FR4, four 35 µm copper layers, top parts, segregated return planes In1, BUS12 In2, back signals. Require supplier stack and thermal review. Verify U1 orientation against the bottom-view drawing, lead trim to ≤2 mm below board, insulation, harness bend, connector access and assembled height ≤24.4 mm. Confirm RPW0010A corner lands, paste windows, mask registration, vias, polarity and rotations against physical samples before any release.

Face1/Face2 are 90/136 × 19 mm two-layer FR4 at x 4 and z 12.6 lower left, viewed from outside. M2 holes Ø2.3 at board x 2.9/15.1/(width−4), y 2.6/16.4. [SKRAAME010](https://tech.alpsalpine.com/e/products/detail/SKRAAME010/) center on front x 13, lamps x 38/61/84 and additionally 107/130 for Power 2, all z 22.1 mm. Verify switch travel, lamp optics, front metal clearance and rear lead restraint.

## Electrical evidence and hold points

[ngspice results](simulation.txt) use [ideal ramp and resistive paths](distribution.cir) with full delayed concurrent allocations. Core is represented only by 220.1 µF at the connector and a delayed dummy current. Other slots use 100 µF each. This intentionally exceeds SD1's assumed capacitance on Core. Power 1 assumes 12.00 V less 50 mV and 180 mΩ shared. Power 2 assumes 11.80 V less 50 mV and 30 mΩ shared. Each path adds 45 mΩ switch, 20 mΩ copper and 160 mΩ harness. Estimated minima are 11.699 V Power 1 and **11.544 V Player** Power 2. Peak secondary draws are 0.953 and 1.964 A. One second after individual release, meter and Player fall to 0.541 and 0.534 V with Core still powered.

**The 11.50–12.45 V provisional requirement remains unproven.** Combining U1 accuracy, line, load, 40 K temperature change and half typical ripple gives 12 × (1 − 0.028) − 0.075 = 11.589 V. Holding switches on there predicts **11.383 V Player and 11.451 V Core**, both failing. U3 might prevent starting. This is a sensitivity case. Published transients can also exceed the margin. Neither case models converter dynamics, monitor response, inrush limiting, fault clearing or stability. Resolve by qualifying the complete source and loads or redesigning regulation before release.

With only the represented capacitors at the far end, Power 2 already demands 129.2 mA on Core and 58.7 mA on VU during the nominal ramp. The start.cir sensitivity case forces 12.45 V behind a 9.58 ms ramp with 264.11 and 120 µF respectively. Peak demands are 342.5 and 155.6 mA, with 0.983 A aggregate during charge. An additional 10 mA coincident Core load would exceed 350 mA. These are illustrative demands without the input diodes, electrolytic ESR, remaining board loads or regulator intervention. The assumed delayed dummy currents cannot represent either complete board.

### Converter redesign study

Changing only the trim cannot cover the stacked span. Player needs approximately 11.706 V upstream under load and the unloaded path must stay ≤12.45 V. The stacked 11.589–12.411 V span would require ≥117 mV lift at the bottom but permits only 39 mV at the top. Cable shortening alone also cannot recover the stacked case.

A candidate **new Power 2 PCB** could retain isolation using [TEN 40-4815N](https://www.tracopower.com/products/ten40n.pdf#page=1), 24 V at 1.67 A, and follow it with [TPSM63606](https://www.ti.com/lit/ds/symlink/tpsm63606.pdf#page=16). **Never populate a 24 V converter on SD1.** Its outputs feed BUS12 directly. TI Table 8-1 suggests 110 kΩ over 10 kΩ, 1.7–2.2 MHz and ≥12 µF effective output capacitance. Start at 2 MHz with 0.1% divider parts. Recheck switching limits, ripple, compensation, ceramic bias loss, thermal layout, fault containment against a shorted buck and independent output shutdown.

The post.cir study requires 12.00 ±0.240 V at the regulator including all errors under load. Allocate 120 mV feedback, 23 mV divider, 24 mV line and load combined and 73 mV to residual temperature, ripple and transients. These are design targets. TI's accuracy test conditions and typical regulation entries do not guarantee this total. At the assumed 11.760 V floor, simulated Player is **11.554 V**. Require measured compliance at both extremes and confirm U3 hysteresis margin. A 24.59 W secondary at assumed 90% buck and 85% converter efficiencies requires 27.32 W from the intermediate rail, about 1.14 A at 24 V, and 32.15 W upstream, about 0.733 A at 44 V including bleeds. Combined switching loss rises to about 7.56 W. The new arrangement needs fresh thermal, mechanical, protection and EMC qualification and still needs separate Core/VU interfaces.

After separate authorization only, use isolated instrumentation and dummy loads. Verify unpowered fit, polarity, return separation, continuity, cold mating and discharge first. TP1/2 are P48/PRI, TP3/4 BUS12/RET12, TP5 bias, TP6 RUN, TP7 INT_N, TP8 RET12. Check no-load, full simultaneous load, start, each inhibit, trip and recovery, branch backfeed, plug loss, brownouts, button timing, Amp latch and hot enclosure across both input limits. Stop on any unexpected enable, re-arm, return bond, overcurrent, excessive temperature or running output outside 11.50–12.45 V. Record actual cable-end waveforms, startup current, idle power, noise and component temperatures before considering system integration.

## Reproduction

Run from this directory in Linux with KiCad 9.0.8 and matching pcbnew, Python, ngspice 45.2 and uv. Generation targets must be empty. Review fresh outputs separately before replacing hand edits.

```sh
bash export.sh build/main
bash faces.sh build/front
for folder in build/main build/front/Face1 build/front/Face2; do
   uv run --no-project --with gerbonara==1.6.3 --with shapely==2.2.0 --with defusedxml==0.7.1 python -B verify.py "$folder"
done
bash simulate.sh > build/simulation.txt
diff -u simulation.txt build/simulation.txt
python3 -B -m unittest discover -s . -p test_distribution.py -v
```

All three projects passed all-severity KiCad ERC and DRC including schematic parity. [Main CAM](cad/checks/CAM.txt), [Face1](Face1/checks/CAM.txt) and [Face2](Face2/checks/CAM.txt) use plotted copper unions and drill axes against schematic netlists. Main projected primary-to-secondary gap measures 5.0 mm and permit-to-secondary 3.0 mm in nominal artwork. These checks cannot establish manufactured insulation, physical pin mapping or regulatory compliance. Ten offline checks inspect the delivered tables, reports and stored simulation including the failing case.

© 2026 James Maes. Hardware CERN-OHL-P-2.0, software MIT, documentation CC BY 4.0.
