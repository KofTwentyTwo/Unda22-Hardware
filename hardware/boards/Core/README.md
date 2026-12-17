# Unda22 Core  /  Rev A

**Bench prototype for dummy loads only.** Drive two grounded loads from a regulated 12 V source and a low-impedance stereo line input. This board contains the analogue headphone driver, a fixed line tap and relay mute. A source or DAC, volume control, enable sequencer, power supply and panel hardware are external. No hardware has been built or tested.

Open [Core-A.kicad_pro](Core-A.kicad_pro) with KiCad 9 and its standard libraries. The [schematic](Core-A.pdf), [placement drawing](checks/Assembly.pdf), [STEP assembly](checks/Core-A.step), [parts list](BOM.csv), [Gerbers and drills](fabrication/) and [test results](checks/) accompany the editable project.

## Connections

Pin numbers follow the footprint. Look for the square or rounded rectangular pad at pin 1. On the top view the source and power connectors sit on the rear edge. J6 faces the front.

| Ref | Connector | Pin order from 1 | Use |
| --- | --- | --- | --- |
| J1 | JST XH 2 | +12 V, ground | Isolated regulated 12 V DC, ±5%, external current limit 350 mA maximum. D1 blocks reversed input polarity. |
| J2 | JST XH 3 | left, ground, right | Single-ended line input from a DC-free source. Use up to 2 Vrms per channel and source impedance below 100 Ω. |
| J3 | JST XH 3 | left, ground, right | Fixed passive tap via R13 and R14. Feed a high-impedance meter or line input. |
| J4 | JST XH 6 | L clockwise, L wiper, L low, R low, R wiper, R clockwise | Fit an external dual 10 kΩ audio-taper control. Use short shielded leads. Both low ends return to the board. |
| J5 | 2.54 mm header | enable, ground | Drive low to mute. A 3.3 V push-pull output enables K1 after settling. The controller must supply about 1.2 mA. |
| J6 | Solder pads | tip L, sleeve ground, ring R | Wire three short insulated leads to the NYS230. Anchor them to the chassis and sleeve each tab. |

At 47 kΩ load J3 delivers about 0.9979 of J2. A 1.228 Vrms input gives 1.225 Vrms nominal on the tap. Calibrate the meter with its actual input attached. The tap follows the source even with board power off. At full volume the source sees about 6.56 kΩ per channel at midband with the 47 kΩ meter connected. J3 has no independent buffer and must never drive headphones. A fixed preamp or an external line driver must meet the same loading requirements.

### Panel and mechanical fit

- Board outline is 80 × 70 mm on 1.6 mm FR-4, with two copper layers. Request 35 μm copper, both solder masks and top legend. The profile centerline is authoritative. The Gerber job includes the 0.1 mm plotted stroke in its bounding box. The design uses at least 0.32 mm traces and a 0.20 mm net clearance rule.
- From the rear-left corner, the four Ø3.2 mm NPTH centers are (4,4), (76,4), (4,66) and (76,66) mm, with positive Y toward the user. The KiCad origin offset is (100,65) mm. In STEP the origin is the rear-left corner and Y points rearward. J6 center is (40,64) mm in the board convention.
- Use insulating hardware and spacers that clear all solder tails. The largest capacitors are nominally 16 mm high. Reserve 24 mm above the board for component tolerances and harness bends, then check the real mated housings and lid. STEP includes capacitor body envelopes matched to the BOM and KiCad library models. Leads are illustrative. Harnesses, panel parts and fasteners are separate.
- J7 is the [REAN NYS230](https://www.rean-connectors.com/en/product/nys230-1), a stereo open-frame jack with nickel-plated nut and washer. The [factory section drawing](https://www.rean-connectors.com/media/14498/download/NYS230.pdf?v=1) specifies a 6.4 mm bore and a 3/8-32 bushing. A 2.5 mm panel is within the 3.5 mm limit. Check a nominal Ø10 mm trial panel hole, the 19 mm body and the 25 mm rear depth against a physical sample. Allow further space for the plug tip, contacts and wiring. The [REAN guide](https://www.rean-connectors.com/media/17956/download/REAN%202023%20Product%20Guide_2309_V1_EN.pdf?v=1#page=22) shows the 7 mm stem and 12.7 mm wrench flats.
- Use a continuity meter with an inserted TRS plug to identify all three terminals. The metal bushing can bond sleeve to a conductive front panel. Define the chassis bond deliberately and check for unwanted parallel returns through the source and supply. Keep the spring contacts clear of case metal. Use common-ground stereo TRS loads only.
- RV1 is off board. The [Alps Alpine RK09712200HA](https://tech.alpsalpine.com/e/products/detail/RK09712200HA/) is an electrical candidate with two 10 kΩ tracks, 15A taper, 20 mm flat shaft and 2–25 mN·m specified torque. Its travel is 300° ±5°. A centered 270° dial would leave about 15° of unmarked travel at each end. Qualify the shaft flat, bushing, knob, actual stops and channel tracking before fixing panel graphics. Terminate the PC pins with suitable strain relief or a separate support.

## Signal path and limits

The [TI OPA1688 datasheet](https://www.ti.com/lit/ds/symlink/opa1688.pdf) gives the SOIC pinout, 4.5–36 V supply range, headphone-drive application in §9.2.1 and stability guidance in §8.3.3. Rev A uses two unity-gain followers on one positive supply. The non-inverting inputs sit at half the protected rail. C4 and C5 block the volume-control DC path. R7 and R8 add 4.7 Ω of output isolation. C6 and C7 block the amplifier's DC bias. Their positive terminals face U1. The driver output resistance plus these resistors and K1 contacts can alter response with reactive loads. Measure that interaction before selecting headphones.

With 11.7 V after D1, R1 and R2 draw 8.6 mA total and dissipate about 50 mW each. C3 sees 340 Ω, giving a 0.34 s bias time constant. U1 consumes about 3.2 mA at idle by typical data. K1 adds about 8.9 mA when enabled. The estimated 32 Ω full-scale stereo rail demand is roughly 56 mA average plus tolerances. Inrush into C1 and the coupling capacitors must be tested on the intended supply.

The [Omron G6K-2P drawing, page 6](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf#page=6) is a bottom view. Use the plain 2P monostable 12 V part with 2.54 mm pitch. Its Y variant has different pin spacing. Coil positive goes to 1 and the switched return to 8. Commons 3 and 6 select 2 and 7 when de-energized, precharging the output capacitors through 220 Ω. The nominal precharge time constant is about 0.225 s. Energizing K1 connects 4 and 5 to the jack. R15 and R16 provide 470 Ω discharge paths even with the jack empty. R12 keeps Q1 off when the controller is disconnected. D2 clamps coil flyback.

**There is no onboard delay, brownout detector, output DC detector or independent fault disconnect.** The controller must hold EN low through startup and reset, keep it low for at least five seconds after stable power, and mute before shutdown or plug insertion. Power interruption timing, relay drop-out with D2, leakage and a failed coupling capacitor require bench validation. No-load jack DC can exceed loaded DC. The [1000 µF capacitor specification](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-lead/models/EEUFR1C102) lists up to 160 μA leakage at its test conditions. Even 160 μA through 470 Ω would be 75 mV. Do not infer safe switching from an ideal simulation.

### Calculation and ngspice results

At maximum volume and low source impedance, nominal driver gain is 22 / (22 + 10) = 0.6875. The input pole is near 2.26 Hz. For 32 Ω in parallel with 470 Ω, the 1000 µF output pole sees roughly 34.8 Ω including series resistance and a modeled 0.1 Ω contact. This gives about 4.58 Hz. At 2 Vrms input the midband driver swing is 1.375 Vrms. The 32 Ω case draws about 56 mA peak per amplifier including the bleeder.

| Resistive dummy load | Vrms at 1 kHz | mW at 1 kHz | 20 Hz relative to 1 kHz |
| --- | ---: | ---: | ---: |
| 32 Ω | 1.185 | 43.89 | −0.277 dB |
| 80 Ω | 1.285 | 20.63 | −0.106 dB |
| 300 Ω | 1.340 | 5.98 | −0.063 dB |
| 600 Ω | 1.350 | 3.04 | −0.059 dB |

The [AC sweeps](simulation/response.csv) model the board passives, ideal buffers, a 2 Vrms left source, grounded right input, maximum volume, 47 kΩ meter and closed output contacts. The [startup cases](simulation/settling.csv) model a quiet input with a 10 ms supply ramp, five more seconds of precharge and an imposed relay transfer. Predicted nominal residual at the load is about 5 μV peak. Increasing the 1000 µF parts by 20%, input film by 5%, and the bias and precharge resistors by 1% gives about 62 μV. This tests the passive settling calculation only. The decks omit actual silicon startup, contact bounce, relay dynamics, electrolyte leakage, ESR, noise, distortion, clipping, cable capacitance and thermal effects.

A first-order class-B estimate at full stereo 32 Ω is 2 × (11.7 × 0.056 / π − 1.375 × 0.056 / √2) + 11.7 × 0.0032 ≈ 0.35 W dissipated in U1. The TI SOIC reference thermal resistance of 116.1 °C/W implies roughly 40 °C rise under those reference conditions. The enclosure and actual PCB change that figure. Validate sustained stereo sine, idle, cable loading and hot ambient before declaring a power rating. The TI typical short-circuit current is not a guaranteed linear drive rating.

## First bench session

1. Inspect polarity on D1, D2, C1, C3, C6 and C7. Check U1 pin 1, Q1 orientation and K1's coil mark. Verify J1 polarity and confirm no hard rail short. Check J6 against the inserted plug, separately for each channel and sleeve.
2. Set volume to minimum. Connect two non-inductive 32 Ω dummy loads rated at least 1 W each, with a common sleeve. Hold EN at zero. Begin with a 12 V current-limited bench supply set to 100 mA. Monitor the rail during inrush. Disconnect if current stays near the limit.
3. Check C1 positive near the protected rail, C3 positive and U1 pins 1 and 7 near half that rail, and J6 near ground. Idle current should be near 12 mA with the relay off and 21 mA on. Record DC offset at the output capacitor negatives with K1 open to the jack.
4. After five seconds of stable voltage, drive J5 pin 1 high at 3.3 V. Capture both output transients on a DC-coupled scope. Investigate steady DC above 10 mV into either 32 Ω load, any oscillation or a significant switching impulse. This is a diagnostic threshold for the bench.
5. Apply a 100 mVrms 1 kHz tone one side at a time. Verify correct channel, increasing clockwise level and the unaffected fixed feed. At full volume expect roughly 59 mVrms into 32 Ω. Sweep 20 Hz–20 kHz, then test 80, 300 and 600 Ω loads. Increase toward 2 Vrms input only while monitoring current, clipping, high-frequency stability and temperature.
6. Remove the signal. Drive EN low at least 100 ms before removing 12 V. Confirm the contacts actually open before rail collapse. Repeat startup, rapid restart, loss of control, brownout, abrupt power loss, cable load and jack insertion using test fixtures. After shutdown, check all capacitors are discharged before handling.
7. Keep the build on dummy loads until the transient, thermal, short-circuit, DC fault, muting and safe volume behavior have been independently evaluated. Provide hardware protection for credible single faults before any listening test.

## Engineering files

- [ERC report](checks/ERC.txt) and [DRC with schematic parity](checks/DRC.txt) were generated with KiCad 9.0.8. [Drill summary](checks/Drills.txt) lists 54 plated and four non-plated holes. An [independent CAM import](checks/CAM.txt) confirmed copper and drill registration, X2 pad nets and paste locations. Gerbonara flags the location of G90 in the two KiCad drill files, with all drill coordinates read correctly. The [STEP and netlist check](checks/Verification.txt) confirms the assembly dimensions and 88 pin assignments. Review the actual fabrication preview before ordering.
- [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf), [onsemi MMBT3904](https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf), [Vishay SS14](https://www.vishay.com/docs/88746/ss12.pdf), [Panasonic 220 µF](https://na.industrial.panasonic.com/products/capacitors/aluminum-electrolytic-capacitors/aluminum-electrolytic-capacitors-radial-lead-type/series/83367/model/83695) and [WIMA MKS 2](https://www.wima.de/wp-content/uploads/media/e_WIMA_MKS_2.pdf) supply interface, polarity and body-size references. Confirm availability, suffixes and lead sizes with physical samples.
- The Python files in [source](source/) reproduce the project from design.py. Run in a working copy with KiCad 9 pcbnew, standard KiCad library paths, kicad-cli and ngspice. Run python3 source/layout.py, then bash source/check.sh and python3 source/simulate.py. Regeneration overwrites generated schematic and PCB edits. The model generator is optional because the STEP envelopes are included. The model and STEP checks use cadquery-ocp-novtk 8.0.1.1.0. The CAM check uses Gerbonara 1.6.3. The fit export uses kicad-cli pcb export step --user-origin 100x65mm -o checks/Core-A.step Core-A.kicad_pcb.
