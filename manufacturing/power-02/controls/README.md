# P2 · Current detection and arming · 2026-12-18

**Hold fabrication and power.** The [circuit](../circuit/schematic.py)
can accept a press during reset and can rearm after a brownout. The independent
cutoff, key interlock and receiver mute described below are missing. Keep
Power A1 J7 empty. All figures are calculations or test assumptions.

## Two different currents

The [system](../../../hardware/system.json) allocates **1.600 A total at J7**.
U2 sees R1 after the PROT reservoir. For forward steady operation, assume
0–20 mA can bypass R1. To avoid nuisance trips at 1.600 A and detect 1.760 A
total, require a rising R1 threshold strictly between **1.600 and 1.740 A**.
This conservative check allows the entire overhead to be upstream. In
reality some is sensed. Require interruption within 10 ms of the total
crossing and separate fast fault containment. Capacitor currents invalidate
the DC conversion during transients. A fault ahead of R1 can be invisible.

| J7 running allocation | mA | Check |
| --- | ---: | --- |
| U3 and V5 network | 7 | 5.738 mA estimate with S1 held |
| U1 | 1 | 0.75 mA quiescent maximum at 12 V, EN at 2 V |
| U9 and driver network | 2 | U8 typical 225 µA total under its test conditions |
| R17 before R1 | 3 | 2.720 mA at 12.6 V |
| R34 and R35 after R1 | 1.5 | 1.406 mA combined at 12.6 V |
| Other bias, leakage, ripple and reserve | 5.5 | Unproven |
| Useful receiver including peaks | 1580 | Proposed, requires Amp owner acceptance |

The V5 estimate adds the running divider and pull currents at 5.15 V,
700 µA for U2, 6 µA each for U5/U10/U11, 13 µA for
[U6](https://www.ti.com/lit/ds/symlink/tps3700.pdf), 2 µA each for U4/U7
and 25 µA for [U3](https://www.ti.com/lit/ds/symlink/tps7b69-q1.pdf)
at its light-load test point. Check actual draw including LIMIT, resets,
switching, temperature and regulator ground current. The six
[D3–D5 dice](https://www.st.com/resource/en/datasheet/stps60l45c.pdf#page=2)
alone allow 9 mA combined at 45 V and 25 °C. That test limit cannot
establish 12 V hot leakage. Include D2/D7/D8/D11, input currents and all
other parallel paths. Reject operation above either current budget.

## Detector error and delay

[U2 §6.5](https://www.ti.com/lit/ds/symlink/ina301.pdf#page=5) gives
100 V/V for A3. R2 + R24 at 20,866 Ω times 80 µA sets 1.66928 V,
nominally 1.66928 A through 10 mΩ. [The worksheet](study.py) stacks
opposing errors over 0–70 °C, up to 45 K from 25 °C.

- [R1](https://www.vishay.com/docs/30108/wsk2512.pdf) and
  [LIMIT resistors](https://www.vishay.com/docs/28758/tnpw_e3.pdf)
  start at ±0.1% with 35 and 25 ppm/K respectively. **Assume** extra
  ±0.20% R1 and ±0.10% LIMIT change over assembly and service. Require
  four-wire selection, hot and cold measurements, lifetime evidence and
  separate verification of the 10.2 mΩ force path.
- Use 79.2–80.8 µA, gain ±0.2% plus 10 ppm/K, 35 µV input offset plus
  0.5 µV/K, 2 V common-mode change at 110 dB rejection, 0.15 V supply
  change at 10 µV/V and 5 µV nonlinearity allowance. Assume ±9 mV at
  the comparator, twice its 25 °C limit. Add **±150 µV input-referred**
  for bias mismatch, gradients, noise, pickup and dynamics. Neither
  added allowance is guaranteed. Hysteresis affects release.

| Rising threshold sensitivity | Earliest R1 | Latest J7 including 20 mA | Result |
| --- | ---: | ---: | --- |
| Selected assumptions | 1.605036 A | 1.754377 A | Conditional |
| Prior 21 kΩ setting with selected assumptions | 1.615542 A | 1.765315 A | Late |
| P2 with ±1% extra shunt shift | 1.592323 A | 1.768392 A | Both fail |
| P2 with ±5.5% solder-test shift | 1.524404 A | 1.851649 A | Both fail |

Require uncertainty inside both margins. R1 lists 0.5–5 nH. At 5 nH,
0.03 A/µs alone gives 150 µV before filtering if fully coupled to Kelvin.
Evaluate actual Kelvin pickup, load steps, ringing and noise over time.
Direct resistive sensing in a simulation omits this effect. At the late
corner only about 56 µV excess shunt voltage remains at 1.760 A total.
The 1 µs U2 test at 1 mV overdrive cannot bound that crossing.
Verify both sense pins stay above −0.3 V and in their operating range.
Above 50 mV differential A3 leaves the specified measurement range.

## Startup and shutdown

1. **Cold, inhibited.** Require an independent, normally open upstream
   contact with manual lockout, independent J7 current supervision and a
   guarded fixture-only S1. An authorized operator must isolate, diagnose,
   verify both returns, discharge all reservoirs below 0.5 V and verify
   negligible differential across the fast pair before a new attempt.
   Even 0.5 V across an assumed 20 mΩ gives 25 A in a resistive example.
   Never accept a timer alone. R17, R34 and R35 decay estimates from
   12.6 V are 0.799, 0.495 and 1.098 s respectively for the modeled
   capacitances, no external feed and intact paths. Inspect detached
   ends and extra capacitance separately. TS has no dedicated bleed.
   Require explicit evidence of C31 and bootstrap discharge.
2. **Validate bias.** At 11.70 V RAW, assumed diode losses of
   [1.10 V](https://assets.nexperia.com/documents/data-sheet/BAS16.pdf)
   and [0.57 V](https://assets.nexperia.com/documents/data-sheet/PMEG4010CEJ.pdf)
   leave 7.262 V at U3 and 10.927 V at
   [U9](https://www.ti.com/lit/ds/symlink/tps7a16.pdf#page=6).
   U9 at ±2%, ±0.1 µA feedback and adverse resistor ratios gives
   9.893–10.390 V. Only 37 mV remain above the high estimate plus
   0.5 V. Verify drops, stability, reverse bias, bootstrap and gate
   voltage. R4 and the parallel 200 Ω feed resistors can draw 153 mA
   together at cold charge, excluding direct bypass inrush. A sustained
   DRV_PRE short at 12.45 V gives 0.787 W each against
   [1 W at 70 °C](https://www.vishay.com/docs/20035/dcrcwe3.pdf).
   A single 100 Ω 2010 would exceed 0.75 W. Verify board thermal limits
   and independent shutdown even below trip.
3. **Qualify S1.** [TPS3808 §§6.5–6.6](https://www.ti.com/lit/ds/symlink/tps3808.pdf#page=6)
   gives U5 reset release in 180–420 ms. V5 falling minimum and rising
   maximum are 4.344 and 4.704 V with 50 nA shared sense bias. U11
   monitors VDRV at 8.691 and 9.404 V with 25 nA. Require S1 released
   through reset, BOOT and ≥1.5 s of valid rails. U4.2 samples KEY_CLK
   high on BOOT. A fresh press and release then clocks U4.1. Require
   ≥200 ms stable key intervals. Block any early press independently.
4. **Close Q3/Q4 first.** FAST_CMD requires RUN and SAFE_N.
   R26/R27 give FAST_IN ≥2.366 V high and ≤0.207 V low assuming ±10 µA
   input load. Compare [U8 p. 3](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc7001.pdf#page=3)
   at 2.2 and 1.3 V. U10 MR sees undivided FAST_CMD. CT open gives
   12–28 ms before release at the specified reset load. U10 and
   R25/R13/R14 give EN ≤0.167 V low and ≥1.352 V high versus
   [U1](https://www.ti.com/lit/ds/symlink/lm74910-q1.pdf#page=7)
   at 0.41 and 1.05 V. Verify actual timing, differential gate drive
   and conduction **before** that earliest U1 ramp. U10 cannot verify
   Q3/Q4 enhancement. A brief command can connect charged nodes.
5. **Ramp muted.** C13–16 at 50.6 µF, C28/C29 at 1.3 µF each,
   C26/C27/C31 at 105.135 nF each and receiver plus wiring ≤32 µF total
   85.515405 µF. Limit all ramped capacitance to 100 µF. U1 at 75 µA
   into minimum C4 gives 1682 V/s, approximately 184 mA known or 209 mA
   at ceiling including 20 mA muted demand and 20 mA overhead. Resolve
   auxiliary charging before ramp. Check LC peaks and gate charge.
   At 39 µA, high C4, 22.45 V, 600 nC added and 2 ms delay, allow
   45.83 ms after EN in this example. Keep muted until independently
   verified in regulation with gate and thermal margins.
6. **Trip and retain.** RESET high latches U2. U2, U6 or U11 asserting
   FAULT_N, or loss of POR_N, clears SAFE_N. U7 drops FAST_CMD directly,
   U4 clears ARM_OK then RUN, KILL rises and U10 pulls READY low.
   Latch the independent contact open on faults, loss of supervision or
   brownout. Neither key activity nor restored rails may reset it.
   Verify actual interruption, body diode paths, lost reference, stuck
   controls, unpowered pin currents and mute before permitting any trial.

## Bootstrap stress

Check [U8 p. 2](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc7001.pdf#page=2)
simultaneously. TS has a −6 V absolute floor and a 0 V operating floor.
BST must stay between −0.3 and 150 V and BST minus TS between −0.3 and
15 V. Screen the high differential using the larger of 14 V retained
charge and 10.390 V minus TS with ideal D9 recharge. At TS = −6 V this
gives **16.390 V**, a failed screen. Avoid TS below −4.610 V even in
that simplified absolute-limit check. For the BST minimum use the
**lowest** retained differential before recharge. A discharged C30 gives
BST equal to TS in that instant. Check cold start, bias loss, actual
diode recovery, ringing, pump behavior and gate charge on the same trace.
The static 14 V test value cannot bound those transients.

## What the tests expose

[S1](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3u.pdf) specifies
5 ms bounce. With ±1.45% R22, ±5.135% C18, ±2 µA leakage and settled
4.00/0.33 V drive limits, 5 ms gives ≤1.817 V rising or ≥2.690 V
falling against [U7](https://www.ti.com/lit/ds/symlink/sn74hcs08.pdf#page=5)
2.31/1.99 V using 4.5 and 6 V entries. Check actual rail thresholds.
Modeled transitions take up to 80.8/54.3 ms. R18/R21/C17 can produce
BOOT about 3.4 ms after POR release. A closing S1 can still read released
then. A new BOOT after V5 loss can also restore ARM_OK.

[The trace model](sequencer.py) tracks local commands separately from
the proposed fixture lockout. It assumes recognized, settled inputs.
[U4](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf#page=6) at 4.5 V
requires 11 ns clear, 12 ns clock pulse, 9 ns data setup and 5 ns clear
recovery. Check coincident transitions and supervisor pulse rejection.
Two U7 delays of 13 ns, an illustrative 18.4 ns INP fall at 20 pF
and U8's 70 ns propagation limit at 1 nF do not bound the loaded pair.
At 2 V uncontrolled logic high the divider predicts 1.220 V. Faster
collapse, partial rail recovery and loss of driver bias remain unproven.

Run from the repository root with Python 3.13. Eleven tests include the
failed drift, early press and brownout cases. No physical results exist.

```sh
python -B manufacturing/power-02/controls/study.py
python -B -m unittest discover -s manufacturing/power-02/controls
```
