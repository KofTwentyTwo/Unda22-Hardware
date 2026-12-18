# P2 · Amp branch disconnect · 2026-12-18

**Hold fabrication, power and production. Keep [Power A1](../../../hardware/boards/Power/README.md) J7 empty.**
This issue 4 study separates the slow ramp from the fast disconnect.
The downstream pair can interrupt forward current supplied by C13–C16.
Energy already across a fault remains available. A fast shutdown under load,
safe behavior through loss of bias and sufficient hot loss margin remain unproven.

[KiCad project](AmpCut.kicad_pro) · [Schematic](AmpCut.kicad_sch) ·
[Candidate BOM](BOM.csv) · [ERC and parity](results.txt) ·
[Control analysis](../controls/README.md) · [Inductors](../magnetics/README.md) ·
[Transient model](../simulation/link.cir)

## Boundaries

The four X symbols identify electrical endpoints. No extra connector or
adapter loss is assumed. Board changes would require a fresh design and review.
The physical [contact coupons](../../power-path/interfaces/README.md) stay
disconnected. This map identifies polarity for the corresponding future span.

| Boundary | Pin 1 | Pin 2 | Mating side |
| --- | --- | --- | --- |
| X1, input | RAW | RTN | F7 to J7.1, dedicated J7.2 return |
| X2, after L1 | TX | RTN | Source end W1/W2 to bridge J1.1/J1.2 |
| X3, before L2 | RX | RX_RTN | Bridge J2.1/J2.2 to receiver W1/W2 |
| X4, load | LOAD | RX_RTN | Future Amp positive and dedicated return |

Only the external two-conductor span connects TX to RX and RTN to RX_RTN.
Keep each pair together. Never use signal common, chassis or a speaker
terminal as a return. Inhibit power for missing, shifted, reversed or
partially seated contacts, an unverified return, an alternate feed or a
charged receiver. No live mating. There is no contact or return detector
on this sheet. X4 excludes the remote load, its mute circuit and all
receiver bulk, including any split capacitance tested in the model.

Use the [integration contract](../../../hardware/integration/README.md)
for isolated DC. X1 is 11.70–12.45 V normal. X4 needs 11.50–12.45 V.
Limit J7 to 1.600 A including controls, all leakage, bleeds and peaks.
The proposed useful ceiling is 1.580 A, pending Amp review. Limit useful
draw during ramp to 20 mA and external receiver plus wiring to 32 µF
effective. R17, R34 and R35 discharge PROT, SW_OUT and LOAD respectively
with their local returns intact. Check all rails below 0.5 V **and** negligible
differential across the pair before arm. Verify residual charge on TS, BST,
separated ports and any disconnected load independently.

## Two switch stages

[LM74900-Q1](https://www.ti.com/lit/ds/symlink/lm74910-q1.pdf)
U1, Q1/Q2 and R3/C4 retain the [P1.1](../../power-path/protection/README.md)
reverse controller and slow ramp. Sources face RAW and PROT, with common
drains at MID. U1 pin 15 sees PROT. Its exposed pad stays isolated. Carry
forward the unresolved TI questions about SW, R23 and unused current
protection pins. No U1 current trip is credited. D3 remains across PROT
to limit negative excursions of U1 OUT during local commutation or failure
of the second stage. Its wiring inductance can defeat that purpose.

The [four-terminal shunt](https://www.vishay.com/docs/30108/wsk2512.pdf)
now follows the local reservoir. Use force pads 1 and 4 from PROT to CUT_IN,
sense pads 2 and 3 to KP and KM and no shared force routing. Confirm the
pad convention against the drawing. [INA301A3](https://www.ti.com/lit/ds/symlink/ina301.pdf#page=15)
U2 senses KP at pin 8, KM at pin 7. RESET high latches the alert. R2 and
R24 in series set 1.66928 A nominal. U2 includes the CUT_IN snubber charging
current but misses RAW control draw, R17 and direct faults on PROT.
Do not infer J7 current from shunt voltage during transients. Verify both
sense inputs above their −0.3 V absolute floor and within the measurement
range, including differential pickup and common-mode steps.

Q3/Q4 use [CSD17573Q5B](https://www.ti.com/lit/ds/symlink/csd17573q5b.pdf#page=3)
pins 1–3 at TS, 4 at FAST_G, drains 5–8 and land at CUT_IN and SW_OUT
respectively. Their intrinsic diodes point outward from TS. They can
conduct in either direction while on. No immunity to a shorted channel,
externally powered X4, negative RAW, leakage or other backfeed paths follows.

## Bias, interlock and timing

- **U9** uses the adjustable [TPS7A1601](https://www.ti.com/lit/ds/symlink/tps7a16.pdf#page=4).
  R32 and R38 in parallel feed D6 from RAW. IN and EN see DRV_IN, isolated
  from a falling source. Feedback R30/R31 sets VDRV to 10.1405 V nominal.
  Ground pin 4 and the exposed pad. Leave PG, DELAY and NC open. C20 and
  C21/C22 must retain ≥0.1 µF at IN and ≥2.2 µF at OUT after derating.
  D10 returns OUT current to IN on collapse. Prove the **+0.3 V OUT−IN**
  absolute limit for every discharge and input step. The
  [PMEG4010CEJ](https://assets.nexperia.com/documents/data-sheet/PMEG4010CEJ.pdf#page=3)
  25 °C pulsed maximum is already 0.31 V at 10 mA. Neither this clamp nor
  the small calculated steady regulation margin establishes compliance.
  Check regulator stability, input surge, thermal limits and an IN-to-OUT
  short that could put RAW transients directly on the 15 V driver rail.
- **U8** follows [LTC7001 Rev G, pp. 2–4, 7 and 11–14](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc7001.pdf).
  Pin 1 has C23 to RTN. Leave VCCUV pin 2 open for 6.5–7.5 V rising UVLO.
  Ground 3, OVLO 5 and exposed pad 11. Leave 10 open. Pin 8 uses a short,
  wide Kelvin connection to the common sources. Pin 9 is BST. Pin 7
  TGUP charges the gates via R33. Pin 6 TGDN connects directly to both
  gates. Keep loads capacitive. Never force a gate externally.
- **Before ramp**, U5 supervises V5, U6 monitors the RAW window and U11
  monitors VDRV independently of U9 PG. Require an independent lockout,
  mute and discharge check with S1 released through BOOT and ≥1.5 s of
  stable rails. A subsequent qualified press and release sets U4.1 RUN.
  U7.2 requires RUN and SAFE_N. Its output drives U8 INP through R26/R27
  immediately and releases U10 MR. [U10](https://www.ti.com/lit/ds/symlink/tps3808.pdf#page=7)
  shares U5's V5 sense. Its open CT delay is 12–28 ms at the specified
  test load. Only then can R25/R13/R14 enable U1. Minimum calculated
  EN is 1.352 V high, improving the prior 4.3 mV margin over 1.05 V.
  Verify the actual delay and full enhancement of **both** devices before
  the earliest ramp. U10 measures elapsed time and voltage only. A late
  bootstrap or thermal recovery could hard-connect charged capacitance.
- **At trip**, FAULT_N or POR_N low forces U7.1 SAFE_N low. U7.2 removes
  FAST_CMD directly, independent of U1. U4 loses arm and run permission,
  KILL asserts OV and U10 removes READY. A retained U2 alert inhibits
  repeated cycling as current falls. Coincident EN and OV behavior under
  load is unbounded. Check supervisor pulse widths, simultaneous key
  activity, supply loss and restart. Local logic is volatile. A new BOOT
  can restore arm permission after brownout. The independent normally
  open, manually reset upstream cutoff and mute remain missing.

### Bootstrap and turn-off limits

D9 is a [silicon BAS16](https://assets.nexperia.com/documents/data-sheet/BAS16.pdf)
from VDRV to BST for initial charge. C30 is 1 µF nominal from BST to TS.
ADI requires at least 0.1 µF and more capacitance than combined gate charge
divided by 1 V. At an assumed 0.45 µF effective minimum, total gate charge
must be below 450 nC. The pair's 128 nC maximum at **4.5 V** cannot bound
charge at 10–14 V. At 1.3 µF and a constant 15 µA, charging through
12 V alone would take 1.04 s. The 15 µA value applies at TS = 20 V
and BST−TS = 10 V. Confirm actual pump current, D9 leakage, gate losses
and voltage before relying on the dwell. VDRV does not set the final
floating drive directly.

Monitor VCC, BST and BST−TS simultaneously. Keep TS within 0–135 V in
operation, above −6 V absolutely, BST above −0.3 V and BST−TS within
−0.3 to 15 V. At VDRV = 10.390 V with ideal D9 conduction, TS below
−4.610 V can overcharge the bootstrap. Review precharge and recovery
under negative TS explicitly. D4 sits on SW_OUT, one body diode away.
It cannot guarantee TS protection. Evaluate a direct TS clamp including
its separate current loop before layout. The transient model omits the
driver and bootstrap network.

At 12 V gate supply U8 specifies 4 Ω maximum sink. A crude linear RC
estimate with two 1.8 Ω internal gate resistances in parallel and two
9 nF inputs gives about 194 ns from 90% to 10%. The maximum 70 ns
propagation specification uses only 1 nF. Neither value bounds loaded
interruption at the actual supply. Include Miller current, unequal package
paths, source bounce, inductive overshoot, U2 overdrive, logic delay and
linear-mode SOA. Verify each VDS below 30 V and |VGS| below 20 V with
margin. A 2 mΩ hot switch assumption needs independent confirmation.

## Local energy paths

| Node | Components to local return | Design intent |
| --- | --- | --- |
| CUT_IN | R36 and C28 in series | Absorb voltage from shunt and force-path inductance |
| TS | R39 and C31 in series | Reduce common-source ringing |
| SW_OUT | R37 and C29 in series, D4, D11 | Freewheel L1 current and limit positive rebound at Q4 |
| TX and RX | D7/C26 and D8/C27 respectively | Limit contact-end excursions on interruption |
| LOAD | D5, R35 | Clamp negative swing at the receiver and discharge its bulk |

[STPS60L45CW](https://www.st.com/resource/en/datasheet/stps60l45c.pdf)
D3–D5 have anodes 1/3 to local return and live cathode 2 and tab to the
named rail. Route both legs symmetrically. Keep D4 immediately at Q4
ahead of L1 and D5 after L2. D2, D7, D8 and D11 use
[5.0SMDJ13A](https://www.littelfuse.com/assetdocs/littelfuse_tvs_diode_5_0smdj_datasheet.pdf?assetguid=2b2f4a8c-2e81-4894-8d41-3d748bb79e68)
cathodes at RAW, TX, RX and SW_OUT. Verify actual surge waveforms, reverse
leakage and return inductance. Keep both choke pin 3 lands isolated.
The two 6.8 µH parts have different saturation and DC resistance.

All three RC branches are populated study candidates. R36/R37/R39 are
100 mΩ [WSL2512](https://www.vishay.com/docs/30100/wsl.pdf). The family
inductance range alone is 0.5–5 nH. A 3 nH total loop target requires
verification of the exact part and mounting. Check pulse energy, pulse
width, peak current, repetition and capacitor bias on each branch.
C28/C29 use [1 µF X7R](https://product.tdk.com/en/search/capacitor/ceramic/mlcc/info?part_no=CGA6L2X7R1H105K160AA)
with 0.45–1.3 µF sensitivity. Each could store 103 µJ at 12.6 V.
C26/C27/C31 are 100 nF C0G. A contact short can discharge a local
capacitor without traversing either choke. An X4 short can consume the
full remote capacitor energy locally. Evaluate the actual fault loop
and arc exposure separately.

## Reproduce

Run in this directory with Python 3.13+ and KiCad 9.0.8 on PATH.

~~~sh
python3 -B -m unittest discover
python3 -B verify.py
work=$(mktemp -d)
python3 -B schematic.py "$work"
kicad-cli sch export pdf --output "$work/AmpCut.pdf" "$work/AmpCut.kicad_sch"
~~~

The [generator](schematic.py) and BOM recreate the project, schematic,
local symbol library and library table. The [verifier](verify.py) requires
byte equality, runs all ERC severities and compares the KiCad XML pins,
directions, functions, nets, population and independent CSV export.
Ten [tests](test_circuit.py) cover topology and corrupt inputs.
The [record](results.txt) excludes the machine timestamp. No PCB exists
for DRC, board parity or CAM inspection. Footprints, supplier validation,
qualification, measurements and fabrication decisions remain open.
See [license scope](../../../LICENSING.md) for the hardware, software
and documentation terms.
