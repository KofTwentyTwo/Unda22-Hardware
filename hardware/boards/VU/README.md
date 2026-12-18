# Unda22 stereo VU driver · PCB B · BENCH-01

**Hold fabrication and first power.** Proposed scope is one unpowered engineering sample. The board, wiring and fixture have no physical test record. The electrical plan uses two 649 Ω dummy resistors. Keep moving coils, lamps, headphones, speakers and powered accessories disconnected.

Open the [KiCad project](Unda22-VU.kicad_pro), [schematic](Unda22-VU.kicad_sch), [layout](Unda22-VU.kicad_pcb), [schematic PDF](Unda22-VU-schematic.pdf) or [assembly view](checks/assembly.png). The [manufacturing record](manufacturing.md) covers the purchasing list, positioning, footprint review, fabrication data and rebuild.

## Interface changes

**Do not reuse the Rev A meter harness, scale or 100 µA movements.** J4 and J5 now return to ground. The half-supply reference stays inside the instrument. The earlier lighting connections J6 and J7 have been removed. Both channels sense a common-ground line source, independently of any volume control. All connections are made unpowered.

| Board point | Pin 1 | Pin 2 | Proposed limits and mate |
| --- | --- | --- | --- |
| J1 | +12 V | GND | JST XHP-2, keyed vertical. Regulated isolated source. 11.0–12.6 V at the pins for analysis, 12.0 V with a 50 mA ceiling and 4 V/s ramps in both directions on the proposed fixture. |
| J2 and J3 | L and R respectively | GND | Soldered shielded pairs up to 200 mm. DC-free sine source, 0–2 Vrms per input, total source impedance ≤200 Ω. |
| J4 and J5 | L and R limited drive | GND | Soldered pairs up to 200 mm. Each feeds an isolated 649 Ω ±0.1% resistive dummy. Never inject an external voltage here. |
| TP1, TP2, TP3 | Protected VCC, GND, MID | — | TP2 is the probe reference. A ground clip on TP3 would short the bias. |
| TP4 and TP5 | L and R absolute value | — | Measure relative to MID by subtraction using two channels referenced to TP2. |
| TP6 and TP7 | L and R driver voltages | — | Upstream of current limiting. Use high-impedance probes only. |

The proposed Core J3 connection is pins 1, 2, 3 to VU J2.1, both input returns, J3.1 respectively. Only one receiver is considered. Each input presents about 49.2 kΩ in band. A 100 Ω tap gives 0.99797 of the source terminal voltage, so 1.2305 Vrms there gives about 1.228 Vrms at the VU input. With Core's original 10 kΩ control at maximum and 32 kΩ signal path, this combination loads each source channel by about 6.60 kΩ. Reconcile the actual Core assembly and any additional receivers before integration. The tap can remain live with Core off. Mute and disconnect the source when VU loses power. Check shield currents, lost returns and powered/unpowered loading separately.

The 200 mA system allocation and a fused Power output cannot enforce the 50 mA bench ceiling. Keep Power disconnected for first power. D1 provides series polarity protection. A 1 kΩ divider pair draws up to 6.3 mA nominal at 12.6 V. Eight channels at the [OPA4197 typical 1 mA per amplifier](https://www.ti.com/lit/ds/symlink/opa4197.pdf) give about 14 mA total at idle. Allow for resistor networks, both outputs, component variation and inrush. The 100 µF input capacitor alone needs 1.2 mC at 12 V. A 50 mA limit gives at least 24 ms of charging time, before accounting for other loads.

## Meter drive

The [DER EE DE-1435](https://www.deree.com.tw/de-1435.html) is the proposed 39 × 18 × 33 mm option. Request a vertical 500 µA DC movement with 650 Ω winding, custom plate and no lamp. Confirm the exact order code, bare winding, polarity, damping, terminal projection, insulation, overload limits and plate drawing. The listed 12 V, 55 mA lamp would exceed this board's entire bench current ceiling. No lamp driver is fitted.

The intended scale places 0 VU at **200 µA** and +3 VU at **282.5 µA**, about 40% and 56.5% of ideal linear travel. The unused upper travel makes room for excess signal and the passive current limit. Check readability with the actual movement before accepting that trade. The 1 kHz reference is 1.228 Vrms measured at the board. This is a sine-calibrated average detector. True RMS accuracy, standard VU ballistics and the panel fit remain unqualified.

For the left channel, R101, C101 and R102 set a nominal 6.88 Hz high-pass corner. U1A buffers the input around MID. U1B and D101/D102 create a negative half-wave. U1C adds this to the buffered input with the required weighting to recover an absolute value above MID. R108/R113 and C102/C107 average the signal. The split capacitance follows MID during rail changes and reduces output motion. R119 and R120 isolate stored charge from the amplifier input pins. Check input voltage and current transients against [TI §6.1](https://www.ti.com/lit/ds/symlink/opa4197.pdf#page=5) during brownout and rapid restart.

U1D subtracts MID. R110/R109 and R113/R108 are both 6.34. The filter time constant is (100 kΩ ∥ 634 kΩ) × 1.15 µF = 99.3 ms. The right channel is identical.

    Mean above MID ≈ Vrms × (47 / 49.2) × (2√2 / π)
    Driver voltage ≈ 6.34 × mean above MID
    Load current ≈ driver voltage / (31.38 kΩ + trim + load)

At 0 VU the ideal driver gives 6.696 V. A 649 Ω dummy requires about 1.451 kΩ trim. The 5 kΩ rheostat has its wiper strapped to pin 3 so a detached wiper leaves full resistance. Six separate 5.23 kΩ resistors follow it. Each intermediate node connects just two adjacent terminals. The [netlist check](source/checks.py) rejects additional connections.

| Modeled fault | Result or control |
| --- | --- |
| Driver at 12.6 V and zero trim | At −0.2% resistance guard the 649 Ω load takes 394.17 µA. |
| Any one limiting resistor shorted | 471.09 µA into 649 Ω. Even with zero load resistance, 12.6 V / (5 × 5.23 kΩ × 0.998) = 482.80 µA. This assumes five intact sections and a bounded rail. |
| Meter positive touches local GND | Grounding the output bypasses the dummy and leaves the resistor chain in the drive path. There is no return path from the MID capacitor through the dummy. |
| Open load or wiper | Open load current approaches zero. A nominal 5 kΩ fallback wiper path gives about 341 µA at the stuck rail. |
| 12.6 V forced onto a meter lead | **Stop.** An external fault after the chain can force 19.41 mA into 649 Ω. Segregate and insulate the pairs, prohibit interchangeable powered mates and obtain a reviewed keyed or captive harness. |
| Broken ground, reversed load, overvoltage, multiple bridges or bypass | Outside the calculated protection. Keep equipment disconnected and resolve before movement use. |

## Evidence and limits

[32,768 analytical corners](checks/verification.txt) give 782–1,987 Ω required trim and 9.574 V maximum driver demand at +3 dB. The low-line design allowance is 11.0 − 0.60 − 0.50 = 9.90 V, leaving 0.326 V. The diode and amplifier losses are engineering allowances to verify under load. The corner study uses ±0.2% resistor guard, ±5% input film, a 585–715 Ω trial load range, 0–200 Ω source and MID at 5.0–6.5 V. These are analysis parameters, including a provisional coil range.

The [simulation quantities](checks/measurements.csv) come from four generated ngspice decks. The [active stereo deck](checks/stereo.cir) at nominal bias gives 199.61 µA left and 19.94 µA right with a −20 dB right input. The left response reaches 126.0 µA at 99 ms and 190.0 µA at 300 ms. The [DC fault deck](checks/faults.cir) tests current limiting and miswire exposure.

### Quiet supply transitions

**Fast startup fails the 20 µA limit.** With both inputs grounded, C101 and C201 must charge as MID rises. Each 470 nF input and its 2.2 kΩ and 47 kΩ resistors have a time constant of 23.1 ms. The rectifier sees an error between the bias and the coupled input even with no sound. The [power envelope](checks/shutdown.cir) now includes both RC networks and adds the absolute tracking error to the imposed mean tone at each rectifier. This sum is a conservative approximation for the ideal mean with tone present. The earlier quiet estimates that omitted input charging are invalid.

At 12.6 V a 10 ms source command gives 56.33–61.76 µA startup and 11.95–15.17 µA shutdown across nominal and four averaging-capacitor variants. That deck also exercises low line, overload, a dip and restart. The separate [quiet fixture model](checks/ramp.cir) uses grounded inputs throughout, a 50 mA source ceiling and two 649 Ω dummies. It tests each direction after settling. Values below are model peaks in either channel at 12.0 V.

| Linear command time each way | Trim | Startup | Shutdown | Against 20 µA |
| --- | --- | --- | --- | --- |
| 10 ms | 5 kΩ | 50.84 µA | 11.51 µA | Startup fails |
| 10 ms | 1.451 kΩ | 56.23 µA | 12.72 µA | Startup fails |
| 1 s | 1.451 kΩ | 24.75 µA | 21.92 µA | Both fail |
| 3 s | 1.451 kΩ | 8.48 µA | 7.95 µA | Below in model |
| 3 s | 5 kΩ | 7.66 µA | 7.19 µA | Below in model |

The proposed controlled ramp is **4 V/s in both directions**. At 12.6 V in 3.15 s and near-zero trim, 16 runs with opposite input capacitance endpoints across the two channels give 32 channel cases. C1 and C2 vary ±20%, input and averaging films ±5%. The largest modeled startup and shutdown currents are 9.81 and 9.27 µA. These runs assume nominal resistors and ideal grounded inputs. Verify the entire ramp including the supply's turn-on threshold and any steps on enable or disable. Actual interrupted power, brownout, rapid restart and direct connection to Power remain blocked pending a separate protection and test review.

The active model uses generic diodes and single-pole amplifiers. The envelope drives ideal stages even below the permitted supply range. Both omit real silicon recovery, clamp currents, tolerance correlations, enclosure coupling, thermal behavior, cable parasitics and movement dynamics. Treat every result above as calculation or simulation.

## Proposed bench sequence after separate approval

1. Reconcile sample ID, actual parts and rework against BENCH-01. Check the [unpowered inspection](manufacturing.md), calibrated instruments, current limit and immediate disconnect. Qualify a programmable isolated supply with a representative passive load and capture both ramps before attaching this board. Reject steps, overshoot or uncontrolled enable and disable. No movement or system harness may be connected.
2. Use 20–25 °C ambient, two 649 Ω dummies and a prewired source that holds both inputs at ground when muted. Start at maximum measured trim resistance. After a separate sample-specific power decision, arm simultaneous supply and output captures. Set the isolated source to zero with a 50 mA ceiling. Ramp linearly to 12.0 V in 3.0 s. Hold at least 3 s after reaching the target. Disconnect if it stays in current limit beyond 250 ms, settles outside 10–22 mA after that hold, shows reversed polarity, oscillation or a component temperature above 50 °C.
3. Expect TP1 at 11.4–12.0 V, TP3 within 0.20 V of half TP1, and under 3 mV across either dummy at idle. Capture both currents from startup through discharge. Stop if quiet transitions exceed 20 µA, any output reaches 500 µA or a rail exceeds the stated device limits.
4. Starting at 0.1 Vrms and 1 kHz, increase one channel to 1.228 Vrms at its input. Adjust the trimmer for 129.8 ±1.3 mV across the measured 649 Ω dummy. Expect about 12.98 mV at −20 dB. Check the quiet channel stays under 3 mV. Repeat with both channels active, then check 1.735 Vrms gives 183.4 mV within 5%. Stop on compression below this point. Record the actual gain, noise, settling, temperature and calibration uncertainty.
5. For normal shutdown return both inputs to grounded mute, wait at least 3 s and verify idle. Ramp linearly from 12.0 V to zero in 3.0 s. Capture through discharge with the same 20 µA quiet stop. Disconnect power and verify TP1 and TP3 each below 0.5 V before handling. In an emergency disconnect immediately. Quarantine mismatches. Require separate controlled fixture plans for abnormal power loss, miswiring, injection and short tests. Do not inject 12 V onto a movement.
