# Unda22 stereo VU driver · Rev A

This is an unbuilt two-channel bench prototype for a regulated 12 V DC supply. It accepts fixed-level unbalanced audio. Each driver measures the average absolute signal and drives a bare moving-coil meter. Calibration uses **1.228 Vrms at 1 kHz for 0 VU**. A linear 100 µA movement places 0 VU at 70.79% of travel and +3 VU at full scale. Actual meter damping, artwork, panel openings and mechanical fit need verification with the chosen movements.

## Open and inspect

Open [Unda22-VU.kicad_pro](Unda22-VU.kicad_pro) in KiCad 9. The local libraries, [schematic](Unda22-VU.kicad_sch), [PCB](Unda22-VU.kicad_pcb), [schematic PDF](Unda22-VU-schematic.pdf), [assembly PDF](Unda22-VU-assembly.pdf), [BOM](BOM.csv) and [body placement](placement.csv) accompany the project. The assembly PDF shows the board in its upper-left corner. The assembly drawing and placement table use the component side.

The [fabrication archive](Unda22-VU-RevA-fabrication.zip) mirrors the [fabrication directory](fabrication). It contains Gerbers for two copper and two mask layers, top and blank bottom legend, top paste, an Edge.Cuts profile, the Gerber job and separate plated and nonplated Excellon files. Use a 1.6 mm FR-4 stack with nominal 35 µm copper. The 92 × 99 mm rectangle has its rear-left corner at KiCad (0, 0). Positive y points toward the meters. The four 3.2 mm holes are centered at x = 5 or 87 mm and y = 5 or 94 mm. Allow at least 4 mm beneath for trimmed leads and standoffs. The tallest selected part envelope is 17 mm above the PCB. Check harness bends under the lid.

All components mount on top. Only U1 and U2 use surface mounting. The SOIC pin-1 mark faces the rear left. Fit each axial diode with its band on the left square pad. Both electrolytics have their positive lead on the left. The 10.16 mm resistor footprints take horizontal metal-film parts. Select 5 mm pitch polyester film capacitors within the BOM envelope, preferably 5% for C102 and C202. Verify the actual lead diameters and case sizes against the drawing before procurement. Connector entries named Wire_5.08 are direct solder lands with 1.35 mm finished holes. Provide chassis strain relief. TP1 through TP7 are plated probe holes.

## Wiring

| Connection | Pad 1 | Pad 2 | Use |
|---|---|---|---|
| J1 | +12 V | GND | JST B2B-XH-A, no boss, vertical |
| J2, J3 | Signal | GND | Left and right fixed-level line outputs |
| J4, J5 | Meter positive | MID | Left and right 100 µA DC movements |
| J6, J7 | LED anode | GND | One optional warm-white LED per meter |

Use a keyed XHP-2 at each end of the power lead and four SXH-001T-P0.6 contacts on suitable 24 AWG stranded wire. Wire pin 1 to pin 1 and verify polarity by continuity. The square pad identifies pin 1 on each connector. Allow 50 mA for the board during bench testing. Typical estimated steady draw with both LEDs is approximately 22–24 mA, including the divider and amplifiers. The 200 mA system allocation provides margin. D1 blocks reversed supply polarity. A current-limited supply is required for the bench test.

Use short shielded line cables fed from a common-ground line driver with source impedance below 200 Ω. Keep them away from the supply harness. Limit sine input to 2 Vrms during initial evaluation and mute before switching power. Speaker outputs, bridged outputs and mains connections are outside the design.

**Both movement terminals must remain insulated from the chassis, ground and LED leads.** MID sits near 6 V. Grounding MID can damage the meters. Choose passive 100 µA full-scale DC movements, nominal 1 kΩ coil resistance, 0.5–1.5 kΩ acceptable subject to recalibration. Confirm polarity and the manufacturer's allowed pulse current before fitting. A movement with an internal rectifier or active driver requires a different interface. For the 108 × 41 mm front panel, check the combined bezel width, depth, terminals and lighting clearance against the actual panel drawing. No particular meter model has been fit-tested.

## Circuit

R1, R2 and C2 establish a bypassed half-supply reference. D2 discharges the reference toward the protected rail during turn-off. The feedback networks and movements inject some DC into MID. A shift of a few tenths of a volt under signal is expected. C103 and C203 bypass the ICs locally.

Both channels share the same reference numbering pattern. The following expressions use the left channel. R101, C101 and R102 give approximately 48 kΩ midband input impedance and a 7.05 Hz high-pass corner with a low-impedance source. U1A buffers this signal. Relative to MID, let x be its output. U1B and the two 1N4148s produce −max(x, 0). U1C sums x and twice the half-wave term with inversion to recover |x|. Use 0.1% parts for R103 through R107 and their right-channel equivalents. C105 and C106 provide high-frequency feedback.

R108 and C102 form an 82 ms low-pass section. U1D sets the gain to 1 + (12 kΩ + RV1) / 10 kΩ, nominally 2.2 to 4.7. RV1 pins 2 and 3 are tied so a wiper fault leaves a feedback path. R111 limits coil current. A first-order estimate for a midband sine is

    Iavg = Vrms × (47 / 48) × (2√2 / π) × gain / (56.2 kΩ + Rcoil)

For a 1 kΩ coil the calculated RV setting is 15.41 kΩ at 1.228 Vrms. A 2 Vrms source can typically be assigned 0 VU near the low-gain end. The lowest gain required for that alignment falls just outside the conservative range in some tolerance combinations. Available positive output swing compresses the top of the scale near +3 VU. A 6 V differential across 57.2 kΩ gives approximately 105 µA. A fault or power transient can exceed full scale. The resistor alone cannot guarantee protection under every fault. Confirm current on a dummy load first. This circuit provides a sine-calibrated average reading. It carries no true-RMS or standardized VU ballistics claim.

## Bring-up and calibration

1. With power off, inspect the IC pins, diode bands, capacitor polarity, header orientation, mounting hardware and harness continuity. Check for shorts between VIN, VCC, MID and GND. Start both trimmers near minimum resistance between pins 1 and 2. Use a nonconductive adjustment tool.
2. Leave the meters and lighting disconnected. Fit a 1.00 kΩ 0.1% dummy resistor across each meter connector. Short each line input to its own return. Set a regulated supply to 12.0 V and 50 mA limit, then power J1. Brief capacitor charging is expected. Stop if current limiting persists, a component heats or rail polarity is wrong.
3. Wait at least 3 seconds. Measure TP1 near 11.5–11.9 V and TP3 near half of TP1 relative to TP2. At idle, target below 1 mV across each dummy resistor. Check power-up and power-down peaks before connecting delicate movements. Use a differential probe or two ground-referenced scope channels with subtraction. Attach grounded scope clips only to TP2 or another GND point.
4. Apply a 1 kHz sine to one channel at a time, increasing gradually to 1.228 Vrms measured at the board. TP4 and TP5 show the left and right full-wave waveforms above MID. Expect roughly 1.70 V peak and 1.08 V mean above MID. TP6 and TP7 are the respective driver outputs. Adjust RV1 and RV2 for 70.8 mV DC across each 1 kΩ dummy, or about 4.05 V between the driver and MID. Turning clockwise should increase gain. Verify roughly 7.1 mV at −20 dB and check the quiet channel for unwanted motion.
5. Power down, verify rail discharge and replace each dummy with a verified movement. Start at low signal, repeat calibration at the dial's 0 VU mark and stop before the pointer strikes its end stop. Confirm idle position, transient behavior and needle settling with tone bursts. Use a single diffuse white LED rated at least 10 mA on each optional lighting output. R112 and R212 supply approximately 4 mA each for a 3 V LED.

## Verification record

KiCad 9.0.8 reported [zero ERC issues](checks/ERC.txt) and [zero DRC violations, unconnected pads or schematic parity issues](checks/DRC.txt). The [drill report](checks/drill.txt) details the plated holes and the four nonplated mounting holes. Electrical and physical verification of assembled hardware remains outstanding.

An [independent calculation](checks/verification.txt) checked 4,096 combinations of resistor and input capacitor tolerance endpoints, coil resistance and source impedance for each sensitivity. The 1.228 Vrms target needed 14.17–16.84 kΩ trim with ideal active stages. The 2 Vrms target needed 0.20–1.85 kΩ. The nominal input network contributes 0.51 dB loss at 20 Hz relative to the passband. This calculation excludes detector bandwidth and meter dynamics.

The [two-channel ngspice deck](checks/stereo.cir) uses the same connection table as the PCB. The [transient log](checks/transient.log) records a 1 kHz sine at 1.228 Vrms left and 0.1228 Vrms right, 1 kΩ loads, 15.4064 kΩ trims and a 12 V supply. Values are modeled averages from 490 to 500 ms unless stated otherwise.

| Check | Modeled result |
|---|---|
| Left and right current | 70.55 µA and 7.046 µA |
| Left current near 82 and 300 ms | 44.70 µA and 68.90 µA |
| Left absolute signal above MID | 1.082 V mean |
| Protected rail and MID | 11.737 V and 5.950 V |
| Left LED current | 3.97 mA |
| Shutdown peak MID above VCC | 0.208 V |

The op amps use a single dominant pole, 10 MHz gain-bandwidth, 20 V/µs slew limit and approximate rail clipping. The diode models are generic. Initial bias is preset. The [separate shutdown model](checks/shutdown.cir) uses a resistive IC load and a generic Schottky model. Its [result](checks/shutdown.log) is a design check at nominal temperature. Accuracy across temperature, startup, op-amp stability with board parasitics, component spread, needle damping, channel isolation and electromagnetic compatibility require bench evaluation.

The editable project can be used directly. For regeneration, work in a copy. Run `bash source/release.sh` with KiCad 9 CLI and its pcbnew Python bindings available. This replaces generated CAD, BOM and fabrication files using the saved routes. Run `python3 source/route.py` first only if rebuilding those routes. Run `python3 source/model.py` to regenerate the stereo deck and `ngspice -b -o checks/transient.log checks/stereo.cir` or `ngspice -b -o checks/shutdown.log checks/shutdown.cir` to repeat the simulations. Run `python3 source/checks.py` afterward to check the numerical results, audit CAD reports, count drilled holes and rebuild the fabrication archive.

## Manufacturer references

The [TI OPA4197 datasheet](https://www.ti.com/lit/ds/symlink/opa4197.pdf) establishes the SOIC-14 pinout, supply range and nominal AC parameters. [Vishay 1N4148](https://www.vishay.com/docs/81857/1n4148.pdf) and [Vishay 1N5819](https://www.vishay.com/docs/88525/1n5817.pdf) provide diode dimensions, ratings and polarity. [Bourns 3296W](https://www.bourns.com/docs/product-datasheets/3296.pdf) defines the trim code, pin pattern and wiper direction. The [JST XH family drawing](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) specifies the matching housing, contacts, wire range and header footprint.
