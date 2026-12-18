# P1.1 · Amp branch protection study · 2026-12-18

**Hold fabrication, power and production.** This schematic study for issue 4
leaves J7 empty on [Power A1](../../../hardware/boards/Power/README.md).
**The revised circuit fails the short-circuit screen.** The output reaches
−2.326 V against U1's −1 V absolute limit in a 10 mΩ fault example.
The real amplifier, disconnect fixture, wiring and source remain unqualified.
No mains, additional external leads, live mating or parallel supply.

[KiCad project](AmpGuard.kicad_pro) · [Schematic](AmpGuard.kicad_sch) ·
[Candidate BOM](BOM.csv) · [Analysis and simulation results](results.txt)

## Ports and limits

X1 and X2 denote internal electrical boundaries. No extra connector pair
is allowed for in the loss estimate. On a **future Power revision**
route directly from F7 at the electrical J7 boundary. The 9 mΩ local
allocation excludes BENCH-01 headers and adapters. Place P1.1 before any future [contact span](../interfaces/README.md).
Keep each supply beside its dedicated return. Use the pin numbers on the
mating parts. Recheck polarity and engagement, including offset insertion.

| Boundary | Pin 1 | Pin 2 | Condition |
| --- | --- | --- | --- |
| X1, Power J7 | J7_IN from F7 | RTN to J7.2 | Isolated DC, 11.70–12.45 V normal at J7 pads |
| X2, protected pair | PROT to future Amp positive | RTN from Amp return | 11.50–12.45 V target at receiver after all losses |
| Control | Internal fixture switch S1 | No external signals | Default off, manual arm only after supervision |

Per the [shared contract](../../../hardware/integration/README.md), **1.600 A
total** includes the circuit. Reserve 7 mA for control, bias and leakage and
3 mA for R17. A proposed 1.590 A useful load needs Amp owner approval.
No allowance for audio crest current above that budget. During startup
require ≤20 mA useful current until independently confirmed in regulation.
No mute, good-rail flag or load sequencer has been implemented. Limit the
receiver and wiring to **32 µF effective maximum** with C13–C16 installed.
The two boundaries, returns and discharged state all need physical inspection.

## Current and shutdown

R1 precedes the switches and control supply. Connect force pads 1 and 4 in
series, sense pads 2 and 3 as separate Kelvin traces to U2 pins 8 and 7.
These are P1 pad assignments for the [WSK2512](https://www.vishay.com/docs/30108/wsk2512.pdf)
I1, E1, E2 and I2 terminals. Review against the page 3 drawing before layout.
At 1.6 A, 10 mΩ develops 16 mV and dissipates 25.6 mW vs 1 W at 70 °C.
Measure the extra resistance of the force connections separately.

[INA301A3](https://www.ti.com/lit/ds/symlink/ina301.pdf) sections 6.5 and 7
give 100 V/V gain, 79.2–80.8 µA programming current and active-low
open-drain alert. R2 sets a nominal 1.68 V comparator level or 1.68 A.
RESET high retains the alert. The [corner calculation](corners.py) combines
0.1% initial R1 and R2, 35 and 25 ppm/K respectively, 0–70 °C component
temperature, gain error 0.2% plus 10 ppm/K, 35 µV offset plus 0.5 µV/K,
2 V common-mode deviation with 110 dB rejection, ±150 mV rail error and
5 µV input linearity allowance. It uses ±9 mV comparator uncertainty as a
sensitivity assumption, twice the 25 °C offset specification. Result
**1.635–1.725 A** before unbounded aging, thermoelectric gradients, bias
effects and noise. R2 uses [TNPW e3](https://www.vishay.com/docs/28758/tnpw_e3.pdf).
The published 1 µs delay at 1 mV overdrive does not bound a slow crossing
near 1.760 A. Demonstrate complete interruption within **10 ms** of the
110% threshold including switch turn-off, and no trip at 1.600 A.

WSK2512 page 3 permits ±(0.5% + 0.5 mΩ) change in the solder heat test
and ±(1% + 0.5 mΩ) under load life. These are test limits. Actual shifts
are unknown. Adding the former ±5.5% alone moves the trip range to
**1.550–1.826 A** and the high sense resistance to 10.576 mΩ before
force-terminal extras. Reject uncontrolled substitution or service drift.
For the load and fault models impose an additional **±1% total** after
assembly through service, yielding 1.619–1.743 A. This requires selection,
post-assembly Kelvin calibration, force-path measurement ≤10.200 mΩ,
verified lifetime drift and actual trip tests at both temperature extremes.
No such supplier or assembly guarantee is in hand.

The [TPS7B6950](https://www.ti.com/lit/ds/symlink/tps7b69-q1.pdf)
feeds the logic through R4 and [D1](https://assets.nexperia.com/documents/data-sheet/BAS16.pdf).
D1 isolates the reservoir on input loss. R5 provides >1 mA at 4.85 V.
At 7 mA through R4, assuming 1.1 V diode loss, RAW ≥11.65 V leaves
>7.2 V for the regulator against 6.5 V required for ±3% output.
Verify diode drop, effective C5+C6 >100 nF, C7 plus bypass 2.2–100 µF,
ESR 1 mΩ–2 Ω at 10 kHz, control draw including S1 held and ramp behavior.

- [U5](https://www.ti.com/lit/ds/symlink/tps3808.pdf) monitors V5 with
  100 kΩ / 10 kΩ, release ≤4.702 V in the model. R20 ties CT to V5
  through 100 kΩ for 180–420 ms reset. [U6](https://www.ti.com/lit/ds/symlink/tps3700.pdf)
  monitors RAW independently. Falling low trip 10.785–11.253 V and rising
  high trip 12.852–13.230 V detect gross faults. Neither enforces the
  receiver operating window. Require source regulation and separate mute.
- U2 and U6 drive FAULT_N low. [U7](https://www.ti.com/lit/ds/symlink/sn74hcs08.pdf)
  combines it with POR_N to asynchronously clear both halves of
  [U4](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf) in sequence.
  U4.2 samples a released key only at BOOT, a delayed rising edge from
  U5 via R18, R21 and C17. A held key then blocks arming. A qualified
  press followed by release clocks U4.1 to run. Any subsequent recognized
  fault clears ARM_OK and forces KILL high. Recovery of RAW with V5
  healthy cannot clock BOOT. Require full isolated shutdown, discharge,
  diagnosis and a fresh power cycle with S1 released before a new arm.
- [S1](https://omronfs.omron.com/en_US/ecb/products/pdf/en-b3u.pdf) specifies
  5 ms bounce. P1 could cross both thresholds during a 1 ms bounce.
  U7.3 buffers active-low KEY_N. R22/C18 give 22 ms nominal into U7.4.
  From settled levels, 5 ms toward the opposite rail reaches at most
  1.794 V rising or at least 2.690 V falling. Compare U7's 4.5 and 6 V
  entries of 2.31 V minimum rising and 1.99 V maximum falling. The
  sensitivity includes ±1.45% R, ±5.135% C, 2 µA total leakage and
  4.00/0.30 V drive limits. Verify at actual rail voltages. Require
  ≥200 ms stable released and pressed intervals for fixture evaluation.
  Test key transitions during BOOT, partial cycles, logic clamp currents
  on supply loss, asynchronous clear width and recovery, stuck controls,
  brownout and rail sequencing. These remain outside the ideal logic test.
- A stuck control, open alert, shorted shunt, shorted Q2 or lost RTN
  can defeat protection. A V5 brownout may create another BOOT edge.
  Retain independent normally open, latched upstream cutoff and all Power A1
  trial limits including 4 A clamp, 3.60 A total trip and 10 ms shutdown.
  F7 alone cannot enforce this. No unattended or automatic restart.

## Switches, losses and stored energy

P1 used [LM74800-Q1](https://www.ti.com/lit/ds/symlink/lm7480-q1.pdf)
with OV grounded. Sections 7.5–7.6 specify 168 mA minimum HGATE sink
under OV and 3–6 µs EN deglitch. No loaded EN turn-off bound follows.

P1.1 uses [LM74900-Q1](https://www.ti.com/lit/ds/symlink/lm74910-q1.pdf)
sections 5, 6 and 8 with opposed
[CSD17573Q5B](https://www.ti.com/lit/ds/symlink/csd17573q5b.pdf) switches.
Sources 1–3 face RAW and PROT respectively, gates 4, drains 5–8 and drain
lands at MID. Keep U1 pad isolated. C3 connects CAP to VS using
[100 nF C0G](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA6P2C0G1H104J250AA)
nominal per table 5-1. Verify pump range and bias with actual capacitors.
Keep C1–C3 close. R13/R14 scale buffered POR_N to 1.35 V nominal for EN,
SLEEP and UVLO. Section 8.4.2 recommends tying SLEEP to EN. Avoid sleep
bypass. KILL drives OV high on faults with valid logic. OV rises at
0.585–0.63 V. The 7 µs maximum OV deglitch and 128 mA minimum sink
under OV still require loaded gate and simultaneous loss-of-bias tests.

R13/R14 use [CRCW](https://www.vishay.com/docs/20035/dcrcwe3.pdf)
±1% plus 100 ppm/K over 45 K. Stack EN, SLEEP and UVLO leakage magnitudes
of 200, 160 and 200 nA in the adverse direction. At 4.00 V driven high
the 27 kΩ / 10 kΩ divider reaches only **1.054296 V minimum**, 4.296 mV
above the 1.05 V high requirement. At 0.30 V driven low the maximum
is 0.086921 V, below the 0.41 V falling threshold minimum. On loss of
bias an uncontrolled 2 V high could still leave 0.556169 V, below the
0.60 V minimum rising EN threshold yet above guaranteed shutdown on
the way down. Require a sequenced shutdown, validation of U5 and U7
during brownout and more margin before accepting this divider. A change
to the ratio must preserve both rising and falling behavior.

U2 implements trip. Disable U1 OCP and SCP with TMR and ILIM grounded,
IMON and ISCP open. CS− senses MID and R23 feeds CS+ from MID. **Obtain
TI confirmation before layout.** Table 5-1 says 50–100 mΩ while section
6.5 uses 50 Ω for RSET. R23 provisionally uses 51 Ω. Unused SW is
open because section 8.4 describes an internal A-to-SW switch, while the
pin table calls for a short to a VSNS pin absent from this package.
Check any reverse conduction through sensing pins.

Q1 regulates forward drop to 3.6–13.4 mV. Fast reverse detection is
−16 to −5 mV. The 0.95 µs maximum applies to TI's specified step and 10 nF.
Actual reverse charge, slow reversal, leakage and return to forward mode
need testing. This design cannot tolerate a reversed J7 input at U2 or
prevent signal-ground, powered-output or Power A1 inlet backfeed.

| Full-load term | Allocation or modeled value |
| --- | ---: |
| Q1 regulation equivalent at 1.6 A | 8.375 mΩ |
| Q2 at assumed twice 1 mΩ maximum at 25 °C and 10 V gate drive | 2.000 mΩ |
| R1 force path budget | 10.200 mΩ |
| Remaining local wiring, both legs, joints and terminations | 9.000 mΩ |
| P1.1 subtotal against 30 mΩ | 29.575 mΩ |
| All span copper / all contacts / reserve | 40 / 40 / 15 mΩ |
| Conditional total at 1.6 A | 199.32 mV |

The 0.68 mV arithmetic margin disappears with 1 mΩ additional resistance.
Count every physical segment once, including local board spreading and
return. Any added contacts require a fresh budget. These are allocations only. Verify installed hot,
aged losses end to end. No span or harness is cleared.

R3 and C4 follow U1 section 8, equation 2. Gate current 39–75 µA into
[47 nF C0G](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA6M2C0G1H473J200AA)
gives 789–1682 V/s ignoring transistor gate charge. Allow 15.8 ms for the
slow voltage ramp plus unbounded enable, gate and settling delays.
Charging C4 high to 22.45 V at 39 µA plus 2 ms delay takes 30.44 ms
ignoring R3 drop. P1's full loading by 24 ms lacked gate margin. Adding
250 nC takes this to 36.85 ms, while 600 nC reaches 45.83 ms. Both
are sensitivities. The transistor's 64 nC maximum at 4.5 V, 15 V VDS
and 35 A cannot establish gate charge to 10 V here. Require independent
confirmation of 10 V drive and hot resistance before full load.
At 100 µF combined, the fast estimate with 30 mA overhead is 198.2 mA.
Check linear-mode SOA from actual current, VDS, duration and temperature.
At 12.6 V the original 470 µF sensitivity stores 37.31 mJ.
The 100 µF model bound stores 7.94 mJ. Replace P1's polarized 56 µF
bulk with four parallel [10 µF X7R](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA6M3X7R1C106K200AB)
at Q2 source to avoid reverse bias of a polarized capacitor. Nominal
40 µF times 1.10 tolerance times 1.15 temperature factor gives 50.6 µF.
Measure bias, aging, mounting inductance and ESR. The 16 µF simulation
point is a sensitivity, without a guaranteed minimum. Verify voltage
including overshoot against 16 V rating. R17 takes
up to 1.54 s to reach 0.5 V assuming no feed and intact return.
A detached receiver needs its own discharge path. Verify both ends below
0.5 V. At 12.6 V and 4 A for 10 ms the source plus Power's 564 µF high
corner and 100 µF load account for 0.557 J before other reservoirs, wiring
and overshoot. This excludes uncontrolled faults.

## Transient review

The [branch model](branch.cir) imposes 2 ms gate delay, 45–46 ms
load application and a disturbance at 50 ms after manual arm. Hot uses
the full passive allocations. Cold uses 21 mΩ excluding the shunt and
regulated drop. A behavioral trip integrates 30 µs above threshold or
100 µs for the voltage studies, then retains shutdown. Feed energy
integrates positive RAW path power from 50–53 ms. The 0.1 Ω fault reaches
79.7 A at J7 and 123.35 A at the fault with 564 µF lumped at J7. A stuck
switch restores power after fault removal. Excessive 1200 µF bulk trips
during startup. The edge case applies 1.751 A useful load and checks
≥1.760 A total before opening. To isolate OV, lower useful demand to
20 mA as the supply rises. Keeping full demand would trip on current
during charging. Both voltage cases require a threshold violation before
opening and reject competing current and reverse trips.

Reverse assumes 1 mΩ fully enhanced, −16 mV threshold, 2 µs persistence
and no re-entry within the trace. With a stiff sinking source stepping
from 12.45 to 11.35 V the model reaches −33.6 A. A smaller step to
11.80 V reaches −19.8 A without sustained detection. These screens cannot
bound reverse charge. Test direction changes, differential slew, leakage,
pin limits and power sequencing before relying on backfeed protection.

### Interruption and recovery

The [interruption deck](interrupt.cir) and [case definitions](stress.py)
use a 12.45 V source, 20 mΩ slope and 4 A ceiling upstream of 564 µF.
Include 20 or 5 mΩ reservoir ESR, [F7 estimate](../../../hardware/integration/remote.cir)
42.9 mΩ, R1 at 10.2 mΩ and 4 mΩ fully conducting switch equivalent.
A 7.7 Ω load and 32 µF receiver with 20 mΩ ESR sit across the fault.
Fault conductance rises in 100 ns beginning at 10 µs and falls in 100 ns
beginning at 150 µs. No restart is commanded.

- Preserve six P1 controls with [SMCJ13A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_smcj_datasheet.pdf?assetguid=37388813-0d6d-4329-969b-1aa8b7614ac1)
  modeled from 15.9 V to 21.5 V at 69.8 A and [SSC54](https://www.vishay.com/docs/88885/ssc53l.pdf)
  approximated by 0.35 V plus 14 mΩ with 1 pH numerical series inductance.
  At 5 A and 25 °C the vendor maximum is 0.49 V. Neither model nor
  specification supports protecting the old −0.3 V limit during conduction.
  P1 defaults are 60 mΩ loop and 44.8 µF local with 30 mΩ ESR.
- P1.1 D2 [5.0SMDJ13A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_5_0smdj_datasheet.pdf?assetguid=2b2f4a8c-2e81-4894-8d41-3d748bb79e68)
  uses the same endpoints at 233 A. Reverse the current for negative RAW
  with a sensitivity of 0.7 V plus 43 mΩ reaching 5 V at 100 A. TVS
  surge references apply to specified vendor pulse shapes only.
- D3 [STPS60L45CW](https://www.st.com/resource/en/datasheet/stps60l45c.pdf)
  has anodes 1/3 to RTN and live common cathode 2 and tab to PROT.
  Route both legs symmetrically. Interpolate 25 °C pulse maxima of 0.55 V
  at 30 A and 0.73 V at 60 A per die as 0.37 V plus 3 mΩ combined, 6 mΩ
  on one leg. Sweep clamp inductance 1, 10 and 30 nH. At rated reverse
  voltage leakage can reach 1.5 mA per die at 25 °C. The 7 mA total
  control and leakage allowance needs hot verification with actual bias.
- The 96 grid cases assume 16 µF local with 1 mΩ ESR, 20 mΩ span,
  10 nH D3 path and balanced diodes. Sweep each inductance independently
  at 0.25 or 1 µH, lag from fault at 8, 30 or 100 µs, fall at 0.1, 0.5,
  10 or 30 µs and fault at 10 or 100 mΩ. Fall is linear **conductance**.
  In a 0.5 µs ramp resistance exceeds 100 mΩ only in the last 20 ns.
  Five repeats reduce maximum timestep from 10 ns to 2 ns. Require
  agreement within 0.5% or 2 mV/2 mA on J7, span, fault and D3 peaks,
  RAW maximum and minimum, PROT minimum, both Kelvin minima and final
  RAW and receiver voltages. D2 current is derived from RAW maximum
  and the TVS slope. It has no separate convergence test.

| Case | J7 peak A | Span peak A | Fault peak A | RAW peak V | PROT minimum V |
| --- | ---: | ---: | ---: | ---: | ---: |
| P1 long_loop | 50.79 | 47.52 | 100.61 | 19.751 | −0.370 |
| P1 low_fault, 10 mΩ | 79.33 | 86.30 | 382.40 | 20.816 | −0.434 |
| P1 low_loss, 8 µs lag, 20 mΩ path, 10 mΩ local ESR | 95.88 | 123.83 | 384.38 | 23.330 | −1.289 |
| P1.1 new_match, same path, ESR, lag and capacitance | 95.88 | 123.83 | 384.38 | 18.173 | −1.286 |
| P1.1 grid03, 0.25 µH each, 8 µs lag, 0.5 µs fall | 104.33 | 88.14 | 384.38 | 18.270 | −2.326 |
| P1.1 long_lead, grid03 with 30 nH D3 path | 104.33 | 88.14 | 384.38 | 18.270 | −3.529 |
| Hypothetical limiter, limit01 | 10.75 | 83.25 | 384.38 | 13.962 | −1.662 |

The zero-volt ammeter measures the fault itself. The 32 µF remote
reservoir discharges locally through its assumed 20 mΩ ESR and the
fault. Peaks need not occur together. No capacitor ESL or fault contact
inductance is included, so the fault figures are sensitivities only.

**Read REJECT as a failed screen.** OUT flags the controller absolute
floor, RAW flags a supply proxy below 3 V, TVS and D3 flag extrapolation
beyond positive clamp data. U2 flags either Kelvin input at or below
−0.3 V. Recovery flags RAW more than 10 mV from
12.45 V or receiver more than 10 mV from zero at 500 µs. These are
study thresholds. Other rows remain unqualified. In grid03 D3 reaches
132.91 A, beyond the balanced interpolation range. Once a device leaves
its supported range the numbers illustrate stress only. The lumped
switch omits MID, body-diode behavior, actuator dynamics, actual
bias loss, package coupling, ground bounce and MOSFET SOA.

### Open redesign

The 24 `limit` cases relocate the hypothetical current clamp after
the charged bus, leaving 1 µF upstream of F7. Compare immediate 4 A
compliance and 25 A ceilings for 0.4 or 5 µs before limiting to 4 A.
No such stage exists in P1.1. Even limit01 fails because stored charge
still feeds the span. In limit01, KP and KM reach −2.6972 and −2.7430 V.
[INA301 section 6.1](https://www.ti.com/lit/ds/symlink/ina301.pdf#page=4)
gives a −0.3 V absolute common-mode floor. Its 5 mA current-limited
exception cannot be credited to direct Kelvin traces. Revisit input
protection with its effect on error and response time. Do not credit
this source change toward protection.

Before layout, develop a bounded interrupting stage **between charged
local capacitance and the inductive span** with its own adjacent
freewheel path. Reopen the 30 mΩ budget for that stage, qualify
worst-case cut time, cap discharge, package inductance and source
compliance together, and repeat the failure controls. Verify all
simultaneous pin differentials, 30 V VDS, ±20 V VGS, hot linear-mode
SOA, return failure and shunt pulse stress. Review independent upstream
shutdown against single faults. No fault injection on a populated board.

## Reproduce

From this directory with Python 3.14, KiCad 9.0.8 and ngspice 45.2 on PATH
run the following in a disposable checkout.

```sh
python3 -m unittest discover
python3 verify.py
python3 schematic.py build
kicad-cli sch export pdf --output build/Guard.pdf build/AmpGuard.kicad_sch
```

[Source](schematic.py) and BOM regenerate the project including original
symbols. [Verifier](verify.py) compares regenerated files, checks all ERC
severities, pin nets, values and MPNs and runs 140 interruption and 12 branch
SPICE cases. Ten unit tests cover source and arithmetic without CAD tools.
A successful verifier run means the model reproduced the expected
outcomes, including the [failed screens](results.txt). Physical behavior,
layout, lands, fit, DRC, board parity, CAM, supplier validation, fixture,
thermal and assembled tests remain open.
No changes to BENCH-01 approvals or quantities.
