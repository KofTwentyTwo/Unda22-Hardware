# Amp 48 · LEVEL and MUTE A1

**Hold for review, 19 December 2026.** This fixed-source input design uses
two original boards, Core's K01 and a local B01 pushbutton. Neither board
accepts 48 V. Do not order, connect, energize or use with listeners. No
sample, supplier process, live insertion, protection or audio result is approved.

| Editable authority | Population and placement | Role |
| --- | --- | --- |
| [AmpInput schematic](AmpInput/AmpInput.kicad_sch) and [PCB](AmpInput/AmpInput.kicad_pcb) | [Pin-mapped BOM](AmpInput/BOM.csv) and [origins](AmpInput/placement.csv) | Stereo level return, differential drive, 3.3 V logic and hardware mute |
| [AmpPanel schematic](AmpPanel/AmpPanel.kicad_sch) and [PCB](AmpPanel/AmpPanel.kicad_pcb) | [Pin-mapped BOM](AmpPanel/BOM.csv) and [origins](AmpPanel/placement.csv) | Momentary switch, cable continuity loop and four independent lamps |
| [LevelCard 01](../../../hardware/boards/LevelCard/README.md) | [Potentiometer BOM](../../../hardware/boards/LevelCard/BOM.csv) and [contacts](../../../hardware/boards/LevelCard/contacts.csv) | Shared six-terminal 10 kΩ dual audio taper control |
| [Assembly choices](assembly-variants.csv) and [cables](harness.csv) | Select one attenuation and one permit assembly per build | A8 is the schematic population. A4 and A4L replace only R12 and R22 |

Open each local `.kicad_pro` separately in KiCad 9.0.8. Project libraries
are local to each board. Edit the KiCad files directly and keep their
tables synchronized. No firmware, level telemetry, variable source assumption
or remotely controlled gain is involved.

## How much signal the stage receives

The [RK09712200HA](https://tech.alpsalpine.com/e/products/detail/RK09712200HA/)
tracks go from the line to AGND. Each wiper has 100 kΩ to AGND. A series
resistor and 1 µF [WIMA film capacitor](https://www.wima.de/en/our-product-range/metallized-capacitors/mks-2/)
feed 23.7 kΩ to MID with a 47 pF RF shunt. The [OPA197](https://www.ti.com/lit/ds/symlink/opa197.pdf#page=4)
buffers half of BIAS12. Each [OPA1656](https://www.ti.com/lit/ds/symlink/opa1656.pdf#page=3)
follows one biased signal and inverts it about MID at unity gain. Two 47 Ω
resistors isolate each driver pair. A48 already has input coupling capacitors.
Expect nominal 6 V DC on each J2 signal at 12 V bias. These pins cannot
serve as external line outputs.

At full rotation, the A8 midband differential ratio before source and output
loading is `2 × 23.7 / (15.4 + 23.7)`. The [TPA3255 data sheet, sections 7.5 and 9](https://www.ti.com/lit/ds/symlink/tpa3255.pdf#page=7)
gives 20 kΩ input resistance, inverting 21.5 dB gain and a 7 V peak-to-peak
swing entry. A48 corrects output polarity. The front model gives **2.3853 Vrms
differential at J2**, 2.3734 at the chip and 22.987 dB including ideal chip gain
for a 2.000 Vrms, 100 Ω source at 1 kHz. Each op amp swings about ±1.69 V
around MID. The conservative differential screen gives 6.71 V peak-to-peak
at the chip. Confirm TI's per-pin interpretation before relaxing it.

The [loaded sweep](checks/inspection.txt) feeds the differential voltage **before**
the 47 Ω resistors into [A48's bridge model](../amp/bridge.cir), which already
includes them. Inputs are RMS at full clockwise LEVEL. Output is the linear
demand with nominal cold resistances, before clipping, supply, protection or
thermal constraints. Both boards have the same audio pinout in either build.

| Fit at R12 and R22 | Load | Net gain | Requested per channel at 2.000 V / 100 Ω | Source for target through 100 Ω |
| --- | ---: | ---: | ---: | ---: |
| A8, 15.4 kΩ | 8 Ω | 22.756 dB | 27.467 V, 94.30 W | 2.0595 V for 100 W |
| A8, 15.4 kΩ | 4 Ω | 22.525 dB | 26.748 V, 178.86 W | 1.8315 V for 150 W |
| A4, 20.0 kΩ | 4 Ω | 21.561 dB | 23.939 V, 143.27 W | 2.0465 V for 150 W |
| A4L, 30.1 kΩ | 4 Ω | 19.759 dB | 19.453 V, 94.61 W | 2.056 V for 100 W |

A8 falls short of 100 W at the specified input. The 100 W sensitivity is
2.0320 V with a near-zero source impedance. A4 uses two
[Vishay TNPW080520K0BEEA](https://www.vishay.com/docs/28758/tnpw_e3.pdf)
in place of TNPW080515K4BEEA. With a 1 mΩ source A4 requests 147.10 W at
4 Ω, or 148.515 W if R12/R14 fall and R13/R15 rise 0.25% (and similarly
on the right). This corner omits IC gain variation and load uncertainty.
For the first 4 Ω fixture prefer A4L with two
[30.1 kΩ resistors](https://www.digikey.com/en/products/detail/vishay-dale/TNPW080530K1BEEA/1857116).
This brings 4 Ω drive near A8's 8 Ω demand with the same 2 V source. It
requests 97.05 W with the 1 mΩ source and 98.087 W in the resistor corner.
The [linear model](checks/inspection.txt) also shows how far the source
could exceed that demand. The 150 W sensitivity is 2.5184 V through 100 Ω.

**All three variants can exceed their design loads.** A hotter source, shorted wiper,
lost low return or load dip can overdrive the speaker. Require separate
qualified voltage, current, DC-fault and thermal protection. Never infer a
safe position from knob marks. Startup commands silence. The first accepted
press enables the physical knob setting, which may already be maximum.
There is no minimum-level interlock.

## Harness and command contract

Use [JST XH, vertical, 2.50 mm pitch](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf).
View AmpInput from above, panel toward the bottom, pin 1 square at left.
Mate by pin number at both ends. De-energize and verify discharge before
changes. Keying distinguishes circuit counts here. A matching family plug
elsewhere can carry the wrong voltage. Keep all connections internal,
positively retained, labeled and strain relieved. Block substitutions and
shifted plugs in the enclosure. No hot-plug, reverse or short tolerance
has been established.

| AmpInput | Other end and pin order | Electrical state |
| --- | --- | --- |
| J1 | White left RCA center, left sleeve, red right RCA center, right sleeve | 2 Vrms nominal single-ended source per channel, ≤100 Ω. Both sleeves meet AGND. Model uses 7.38 kΩ nominal full-level load at 1 kHz, allow 6 kΩ minimum for both channels independently. No source DC intended |
| J2 | [A48 J2](../amp/A48/pins.csv) straight 1–12. 1/2 LIN+/−, 3 AGND, 4/5 RIN+/−, 6 AGND, 7 BIAS12, 8 AGND, 9 RUN_H, 10 FAULT_N, 11 CLIP_OTW_N, 12 AGND | 7 receives 11.4–12.6 V, 100 mA continuous allocation. 9 drives 3.3 V logic through 47 Ω with 47 kΩ local pulldown. 10/11 are inputs using stage DVDD pulls only. Pin 10 also receives A48-02 open-drain interlock status. AGND meets PGND on A48. Never connect either speaker terminal here |
| J3 | Panel W1 straight 1–8. Key, ground, loop out, loop in, MUTE, RUN, HOLD, WARN anodes | Momentary closure to ground, 47 kΩ pullup. Pins 3/4 joined only on panel. Each LED current limited by 1.50 kΩ on AmpInput, ≤2.25 mA even into a short at 3.366 V |
| J4 | LevelCard W1–W6 straight. RV1 lands 3, 2, 1, 4, 5, 6 | Left CW, wiper, low, right low, wiper, CW. Keep separate low wires. No DC bias intentionally applied |
| J5 | [Distribution J5](../distribution/design.py) pin 1 floating collector, 2 emitter for Power 2. Controlled local 1–2 jumper for standalone only | 3.3 V via R91 1 kΩ and panel loop, 47 kΩ pulldown at emitter. About 69 µA closed. Require ≥2.5 V permitted, ≤0.5 V inhibited. Never join branch and Amp returns through this cable |

The [TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf) pair
clamps to AGND at J1. Verify ESD at the chassis entry, shield termination,
hum with interconnected devices, residual injection while unpowered, ground
offset, disconnected RCA, lead flex and cable pickup near the bridge. Keep
line pairs together and away from switch nodes, hot parts and 48 V wiring.
J5 senses the isolated permission signal only. No Core route-change or
headphone detection reaches this board. Those upstream paths still need a
gate and explicit rearm. A broken key or welded permission line is not
diagnosed by this circuit.

## Hardware mute

1. [TPS70933](https://www.ti.com/lit/ds/symlink/tps709.pdf#page=3) pin 3
   floats by design. Pin 4 has no connection. V3 powers the latch and gates.
   [TPS389001](https://www.ti.com/lit/ds/symlink/tps3890.pdf#page=3) monitors
   BIAS12 through 86.6 kΩ and 10 kΩ. Below 11.109 V nominal or whenever MR_N
   falls it pulls AmpInput's local RESET_N low. The two [AHC14](https://www.ti.com/lit/ds/symlink/sn74ahc14.pdf)
   stages generate HOLD and asynchronous CLEAR_N. At 1 µF nominal CT, inhibit
   lasts about 1.07 s after both inputs recover. With ≥0.60 µF effective,
   1.17 V and 1.35 µA give ≥0.52 s analytically. Verify capacitance under
   bias, temperature and aging. A slow divider sweep using ±1% thresholds,
   ±100 nA and ±0.25% independent resistors gives a 10.940 V falling floor
   and 11.348 V rising ceiling. Only 52 mV remains below 11.4 V.
2. [LVC1G97](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf#page=10)
   with B grounded selects FAULT_OK when PERMIT is high. Loss of the panel
   loop or J5 permit asserts the supervisor even during the initial fault
   mask. Restoring permission alone does not clock the latch.
3. B01 discharges C62 through 10 kΩ. Release charges it through 57 kΩ.
   U6 shapes a press into one rising edge. [LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf#page=4)
   samples `MUTE AND CLIP_OTW_N` from the [AHC132](https://www.ti.com/lit/ds/symlink/sn74ahc132.pdf).
   A running press clears the command, even during a warning. A warning
   blocks starting. A held button through recovery supplies no fresh edge.
4. TI section 11.2 describes the normal low FAULT pulse on RESET release. U7
   ignores FAULT only while RUN and EARLY are both high. R63/C63 give a
   33 ms time constant, about 30 ms at the assumed 60% rising threshold.
   This is a timing assumption. A persistent fault then clears RUN, with
   no automatic restart. Confirm precharge and PPSC timing, actual Schmitt
   thresholds and worst recovery. A short fault wholly inside the mask,
   a shorted-high status or failed logic may escape.
5. [A48-02](../amp/README.md#brownout-and-rearm) adds a local latch.
   U4, buck PGOOD and both post-filter DC windows revoke it through
   SAFE_N and U9 even during panel blanking. U13/U12 report that low
   at J2.10. U14 isolates the raw status pull-ups from the 3.3 V latch.
   U8 reports a rejected request through U13/U12,
   so a cleared trip cannot silently resume a held RUN command. Recovery
   needs RUN low and a new edge after release of the U15 inhibit.
   A short interruption of J2.9 in the initial mask can otherwise become
   a second RUN edge. Verify the 5 ms assertion, 7 ms gap and held key
   against both real boards, plus short pulses and partial power.
   The [paired tests](../amp/test_brownout.py)
   distinguish this path from an early, transient U1 startup fault.
   The [window detector](../amp/README.md#detecting-an-open-run-wire) at the
   far end now recognizes a sustained open J2.9. With 1 ms assumed response
   the held command is rejected on reconnection, including an initially
   open wire. A shorter initial break or a forced valid low can evade
   this protection. Require independent authorization for these cases.
   The RUN lamp still indicates the panel request alone. A welded-high
   command after arming defeats ordinary mute until a local trip.
   The J2.10 and J2.11 pulls remain on the stage. Opening a conductor
   can leave the receiving input floating. Require supervised continuity
   and a defined inactive response. A shorted output transistor needs
   an independent speaker disconnect.

At 3 V supply [U8](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf#page=7)
specifies 2.4 V minimum high at 16 mA. R81/R82 (47 Ω and 47 kΩ)
drive R50 (10 kΩ), the U16 divider, R64 (39 kΩ to stage V3) and a [Schmitt buffer](https://www.ti.com/lit/ds/symlink/sn74lvc2g17.pdf#page=5).
The [paired load deck](../amp/dc.cir) gives 2.386 V at J2.9 for 5 µA
receiver leakage and initial resistor tolerances. The A48-02 interface
target is ≥2.30 V high and ≤0.25 V low. The estimated resistive sink
plus input leakage is under 100 µA when driven low. At that test current
U8 specifies ≤0.1 V low. R81 adds under 5 mV. An open line rests near
0.63 V with the stage powered. Verify off-state current into the panel
and into an unpowered stage through R64. Allow 86 mV for wiring
and offsets at that conservative high corner. Local U11 drives bridge
RESET through 100 Ω and 4.7 kΩ with a calculated 2.339 V high at
100 µA sinking. Check thresholds at the actual logic rails, cable errors,
independent loss of either logic supply, startup pulse duration and
≥250 ms reset after valid PVDD. The Schmitt thresholds are specified
at discrete test supplies. No measured noise margin follows from the model.

Budget ≤45 mA continuous for this candidate. Four OPA1656 channels allow
20 mA quiescent at the published 5 mA corner. Reserve 4 mA for midpoint,
divider and AC drive, 10 mA for LEDs, logic, regulator and key, and 11 mA
for tolerances and abnormal command loading. At 12.6 V that is 0.567 W.
Direct bias capacitance is 20.3 µF nominal, plus 10.5 µF behind the LDO,
10 µF at DIV and signal and timer capacitors. A 12.1 V ramp over 1.75 ms
into the direct nominal capacitance alone implies 140 mA. No local inrush
limit or fuse is fitted. Verify the complete buck startup, cable faults,
backfeed and discharge. A steady allocation cannot establish peak margin.

## Fit and assembly

Use the [shared controls](../../u-case/controls.md) and [S48 tray register](../mechanical/register.json).
All dimensions below are mm. X increases from the listener's left, Z from
the body bottom. Depth behind the inner panel is nominal on a 159 tray.

- AmpInput spans X13–131, depth 3–34. Convert KiCad placement to body X
  with `13 + x` and depth with `34 − y`. Four Ø3.2 NPTH on 109 × 22 centers
  match 4.5 corner offsets. The J2 row center is X53.5, depth 30.4. Allow
  24.4 above the PCB before tolerances. Check vertical XH engagement and
  wire bend with covers fitted. Check solder tails against the 4 mm bosses.
- AmpPanel is vertical with its populated face toward the listener. X =
  `133.6 + x`, Z = `31.6 − y`. The switch portion retains the 16.8 × 19
  backing gauge and four Ø2.4 holes on 12.2 × 13.8 centers. Its extension
  makes 46 × 19 overall. [SW1 drawing 3](https://tech.alpsalpine.com/cms.media/product_catalog_ta_02_skra_en_bb2b1bdede.pdf#page=3)
  uses 2.75 × 1 pads, ±2.875 and ±2.0 centers, top pair common. B01 center
  is X142/Z22.1. The PCB plane is 9.7 aft of the web. Verify the follower,
  1.96 N key, 0.5 travel, lead entry, anti-flex support and retention.
- [Status mask proof](status.svg) is 24.6 × 12.6 at 1:1, dark field with
  white denoting clear strokes on a diffuser. Use [four wells](../mechanical/fit.py)
  behind the X164.5/Z22.1 window. [Kingbright LED](https://www.kingbrightusa.com/images/catalog/SPEC/APT2012SURCK.pdf)
  cathodes are pad 1, toward the viewer's left. The 0.75 high bodies leave
  nominal 0.65 to the baffle. Its 10.2 total depth includes 1.9 inside
  the 3 mm web and 8.3 projecting aft. Assume a 1 mm diffuser and 0.1
  adhesive at the face. Verify that stack, solder fillets,
  light leakage, adhesive, alignment and visibility. A dark face is ambiguous.
- K01 center is X197/Z22.1. Nominal LevelCard spans X187.75–206.25 and
  depth 7.7–26.2. Turn leads upward and left before the rear edge. Check
  the complete sweep, card orientation, support and clearance to Entry48,
  especially its 48 V terminal. Neither wiring nor assembly order is proven.
- Rear-view X176 takes [white left](https://www.rean-connectors.com/media/15033/download/NYS367-9.pdf?v=1),
  X196 takes [red right](https://www.rean-connectors.com/media/15025/download/NYS367-2.pdf?v=1).
  The drawings give M8 × 0.75, Ø15.5 flange, 12 AF and 13 lug radius.
  Keep the 10 mm holes provisional pending collar, thread, nut, isolation,
  insertion and plug-envelope measurements.

| Lamp | Body X / Z | Meaning while lit |
| --- | --- | --- |
| MUTE | 158.9 / 24.9 | Local RUN latch clear |
| RUN | 170.1 / 24.9 | Local request only. Actual speaker output unknown |
| HOLD | 158.9 / 19.3 | Supervisor inhibit, including wait or missing permission |
| WARN | 170.1 / 19.3 | Raw clip or temperature warning. Brief pulses may be invisible |

## Checks and remaining holds

Both boards use proposed 1.60 FR-4, 35 µm outer copper, ENIG, 0.20 tracks,
0.15 clearance, 0.40 copper edge, 0.65/0.30 vias. AmpInput adds two 18 µm
internal AGND planes. AmpPanel uses bottom ground. Top SMT, front mask
expansion 0.04 and top paste. Verify TI DSE pin 1 length and 0.5 pitch,
0.95 finished XH holes, 0.90 film leads, 1.10 wire holes, tenting, mask
web, pad sizes, class, drill tolerance and hand solder access with a supplier.
The origin tables use component-side x right and y down. No panelization,
tooling, fiducials, factory stencil or supplier CAM preview is approved.

Run here with Python, KiCad 9.0.8 CLI and matching pcbnew bindings, and
ngspice 45.2. The [host checks](test_input.py) use only Python's standard
library. [Verification](verify.py) copies projects, refills, runs all
severities and parity, reconciles XML and BOM, and reads Gerber X2 and
separate Excellon outputs in a disposable directory. It checks pad/net
locations, paste centers, drills and outline. Independent copper imaging,
mask/paste size checks and supplier review remain open.

~~~sh
python3 -B -m unittest -v test_input
python3 -B verify.py
~~~

Use `python3 -B verify.py --record` only when updating reviewed inputs.
[Normalized hashes](checks/inputs.sha256) cover design and verification
sources. [Results](checks/inspection.txt) and the [raw KiCad reports](checks/)
record the checks. The first parity run caught reversed symbol numbering
on R13/R23 and C12/C22. Corrected symbols now match the board. A first
ngspice run attempted optional XSPICE libraries at unavailable system paths.
The reproducible [linear deck](line.cir) uses only built-in elements and
an isolated startup file. The 121-point AC sweep checks the one-pole model
against ideal complex algebra, assuming 200 pF wiper and 100 pF output leads.
No semiconductor noise, nonlinear, thermal, rail, fault or stability
simulation follows from that check.

Before any separately authorized sample work, require unpowered orientation
and continuity checks, actual nut and body gauges, tooling access, strain
relief and an independent safe-stop procedure. Reject reversed channels,
unexpected continuity or loss of control. TP1–TP9 map in BOM order to AGND,
bias, V3, MID, supervisor reset, RUN, permit, fault and warning. For later
controlled fixture review require safe mute on every interruption, a fresh
press after each recovery, ≤0.25 dB relative change from 1 kHz over 20 Hz
to 20 kHz in the input path, and channel matching, transient, distortion,
EMC, cable loading and temperature records before accepting limits. Keep
bridge outputs isolated. Every physical and production decision remains
on hold under [project readiness](../../../docs/readiness.md).

Original hardware CERN-OHL-P-2.0, scripts MIT and documentation CC BY 4.0
under [Unda22 terms](../../../LICENSING.md). Standards reference for this
review is `9418967c2089db826832201a52b3aacdc7b1f53e`.
