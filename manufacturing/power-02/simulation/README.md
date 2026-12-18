# P2 · Interruption and listening loads

**Reject powered use.** [The circuit](../circuit/README.md) survives some
isolated checks in this behavioral model. An internal short still overstresses
Q3 and the gate driver. Ordinary demand can trip the supply or push X4 outside
its operating window. No measured results, current rating or safe operating
area clearance follow from this study.

## What changed

The [previous interruption runs](../../power-path/protection/README.md)
showed that opening the source leaves the reservoir connected to the fault.
P2 puts R1 and an opposed switch pair *after* that reservoir and adds one
choke at either end of the cable-free span. D11 conducts on positive SW_OUT
excursions. C31 and R39 damp TS. The [source](link.cir) and [case
definitions](run.py) are separate from the KiCad netlist. Every result is a
sensitivity to assumed parts, waveforms and response delays.

| [Result key](results.csv) | Calculated behavior | Consequence |
| --- | --- | --- |
| `load_base` | 10 mΩ X4 short. J7 reaches 2.599 A, PROT stays above 12.119 V. Fault current reaches 354 A with 352 A of local capacitor current at its own peak | Separately contain local energy. Peaks need not coincide |
| `load_flat` | Dropping capacitor loop inductance from 2 nH to 1 pH raises the modeled peak to 382 A | Geometry and ESR matter. Neither value specifies a safe test current |
| `rx_base` and `rx_split` | L2 reaches −28.08 A. Splitting the 32 µF reduces the magnitude to 18.57 A | A separate return path and reverse qualification are still required |
| `rx_hard`, `rx_no_d11` and `rx_no_ts` | Q4 peaks at 16.50 V with both changes and 32.25 V without D11 conduction. TS drops to −6.74 V with C31 reduced to 10 pF and a 2 nH clamp path | Keep D11 and TS damping under investigation. The hard case still fails the post screen |
| `sw_inside` and finer repeat | 100 mΩ before L1 gives Q3 37.95 V and TS −8.87 V. At 0.5 ns the peaks are 37.93 V and −8.89 V | **Reject P2** even with the revised outer clamps |
| `ts_inside`, `cut_inside` and `prot_inside` | TS short gives Q3 42.58 V. The two earlier shorts draw over 72 A at J7 despite the 4 A source ceiling | Cbulk is downstream of that ceiling. PROT faults bypass R1 |
| `rx_stuck` and `tx_lag8` | Failed pair leaves KM below −0.85 V. With 8 µs lag, TX short drives L1 above 20 A | Independent interruption and loss of bias remain unresolved |
| `load_short_pulse` | Opening the 1 µs fault produces a 67.52 V X4 sensitivity | Characterize local ESL, release and clamp placement before layout |
| `rack_pulse_1100` | A 1.1 A demand rise in 1 µs rings into a trip | The detector cannot distinguish every normal step from a short |
| `rack_ramp_3000` and `rack_reserve_1400` | At 3 ms, 1.58 A useful draws 1.609 A at J7. The 1.4 A case draws 1.428 A and X4 stays above 11.535 V | Take the smaller demand to the [isolated reservoir study](../demand/README.md) |
| `lo_bare_7500` and `hi_bare_7500` | Adding 150 mA peak at 7.5 kHz to a 15 Ω load gives 11.310 V low and 12.743 V high across two source levels without a trip | Test periodic demand as well as startup and DC. Even the damped high case reaches 12.499 V |

## Alternative input experiment

The 13 `alt_` cases add the [extra winding and flyback path](alternative.inc)
after R1, immediately ahead of CUT_IN, and an ideal instantaneous 2.5 A
forward ceiling at the 42.9 mΩ F7 element with 100 nF on the J7 side.
The same element permits reverse flow. L0 is a hypothetical 4.896 µH
winding with 1.4 mΩ resistance, returning current from CUT_IN to PROT via
a diode and 5 nH. This changes both the source and the discharge loop.
Neither change is fitted or counted in the P2 BOM or DC allocation.

Q3 falls to 12.54 V and TS to −1.41 V for the corresponding SW_OUT short.
However, KM still reaches −0.587 V for the CUT_IN short and −0.911 V with
the pair stuck on. J7 exceeds 4 A on a PROT short because of downstream
storage. The 7.5 kHz high case reaches 12.55 V. Reject this alternative too.
A real limiter needs its own delay, power loss, linear-mode, reverse flow,
discharge, return-loss and retry analysis. Re-evaluate which side of R1
supplies the flyback current. No limit in this model establishes survivability.

## Reproduction and interpretation

Use Python 3.13+ from the repository root. A normal check verifies labels,
ordered case coverage, finite measurements, deck and input fingerprints,
and the nine timestep pairs. A replay uses ngspice 45.2 in private directories.
Export creates a new file and refuses to overwrite an existing study.

~~~sh
python3 -B -m unittest discover -s manufacturing/power-02/simulation
python3 -B manufacturing/power-02/simulation/run.py
python3 -B manufacturing/power-02/simulation/run.py --replay
work=$(mktemp -d)
python3 -B manufacturing/power-02/simulation/run.py --export "$work/new.csv"
~~~

The 115 rows include negative controls and numerical repeats. 68 trip
at least one screen, 47 are unqualified. There is no passing category.
The 51 measurements per row use V, A, seconds and joules. `timeon` is
the integral of normalized switch conductance after event start. With a
complete linear fall, add half the fall duration to estimate turn-off time.
`endgate` is the final commanded fraction. `peakwait` is the maximum timer
state in µs-equivalent volts, including elapsed time after the latch.
`energyd11` counts positive avalanche only. `faultenergy` integrates the
fault element. Neither covers every semiconductor or thermal loss. The
timestep comparison allows 1% or 20 mV / 20 mA, 20 ns, 0.1 µJ, 0.001 gate
fraction or 0.02 timer units. Replays must also reproduce the flags.

- Initial state is steady, fully on. Source is 12.45 V, 20 mΩ slope,
  4 A ceiling then 564 µF. J7 is before the 0.25 µH feed to X1. The
  forward path through Q1/Q2 is a single switched resistor. It has no
  autonomous reverse detection or gate model. Return inductance and
  resistance are lumped into series elements. Switches omit PCB coupling.
- A typical 7.9 Ω initial load has 32 µF across it with 20 mΩ ESR.
  `split` and `damped` put 10 µF there and 22 µF behind 1 Ω. The latter
  ignores ESL. Capacitance, winding, contact and freewheel assumptions
  are sensitivity inputs. See [magnetics](../magnetics/README.md).
  50 pF pad and 1 nF junction terms approximate local high-frequency paths.
  No transmission lines, arc, package extraction, nonlinear charge model,
  avalanche rating, thermal or audio distortion model is included.
- A fault begins at 10 µs, with a linear conductance transition of 100 ns
  each way and release starting after 140 µs unless overridden. Very low
  resistance makes the final part of release especially abrupt. Peaks
  at the posts and X4 depend strongly on this idealization. Verify the
  actual short fixture, release slew and differential voltage at the pins.
- Default R1 is 10.2 mΩ. The late sensitivity requires 1.85 A, 1 mA
  transition range, 2 µs sustained detection, rapid timer decay below
  threshold and a 0.1 µs linear conductance fall. Upstream opening starts
  another 8 µs after detection. These delays are assumptions. The earliest
  load-trip sensitivity uses 1.605 A. Only `pickup` runs couple 0.5 nH
  of the series inductance into sensing. See [timing](../controls/README.md).
- Load tests start with a 1 MΩ standby load or 15 Ω periodic load.
  Low source 11.802 V offsets nominal droop to about 11.70 V at J7.
  Ramp and sine tests add 15.8 mA auxiliary current alongside bleeds.
  Fault cases omit this auxiliary draw. The 80 mΩ span is a stress
  sensitivity above the tighter [P2 allocation](../README.md).
  Periodic demand spans 2.5–15 kHz. These inputs do not model an Amp.

## Screens

- `U1` screens PROT below −1 V or PROT minus RAW outside −65 to +5 V.
  RAW substitutes for the omitted MID node. Only OUT to ground is a
  direct screen. Measure OUT and VS simultaneously against the
  [LM74900-Q1 limits](https://www.ti.com/lit/ds/symlink/lm74900-q1.pdf#page=5).
  `U2` screens either sense pin below
  [−0.3 V](https://www.ti.com/lit/ds/symlink/ina301.pdf#page=4).
- `TS` screens the −4.61 V [bootstrap proxy](../controls/README.md).
  The [LTC7001](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc7001.pdf#page=2)
  lists −6 V at TS and 15 V across BST–TS. `VDS` flags positive
  excursions above a proposed 24 V for the
  [30 V MOSFETs](https://www.ti.com/lit/ds/symlink/csd17573q5b.pdf#page=3).
  Separately verify every gate, source, drain, bootstrap and sense pair.
- Proposed review thresholds include `L1` 20 A, `L2` 35 A, `POST`
  24 V absolute magnitude and fault `LOAD` outside −1 to 16 V.
  `BUS` highlights fault draw beyond the 4 A source ceiling at J7.
  `CUT` flags final conduction above 1% during fault runs. `TRIP` flags
  final conduction below 99% during normal runs. `DROOP` and `RISE`
  check 11.50–12.45 V at X4, `FEED` checks 11.70–12.45 V at J7 and
  `PEAK` checks 1.60 A in normal use. These are design screens. No
  semiconductor, connector or receiver is qualified by these numbers.
