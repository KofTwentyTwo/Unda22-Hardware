# Electrical architecture

The [module register](system.json) stores the number of bays, proposed Power header and allocated milliamps in that order. These are Rev A interface budgets. The adapter supplies nominal 12 V DC. Adding the individual branch allocations gives 3.50 A. That sum says nothing about simultaneous startup, rated speaker power or measured listening performance.

| Module | Implementation in this repository | External work |
| --- | --- | --- |
| [Core](boards/Core/README.md) | Headphone driver, fixed feed and relay | USB DAC, volume hardware, display, sequencing, DC fault protection and speaker output path |
| [VU](boards/VU/README.md) | Stereo driver, trim and grounded 649 Ω dummy loads | Select, mount and calibrate real moving coils |
| [Power](boards/Power/README.md) | Low-voltage distribution with individual fuses | External regulated isolated supply, harnesses, fault and load testing |
| Spectrum | 24-band display concept and portable decay logic | Stereo input, analyzer, controller, display and firmware |
| Scope | Waveform and stereo vectorscope concept | Synchronous stereo sampling, controller and display |
| Player | Standalone transport concept | Linux single-board computer, local Unda22 engine, DC conversion, audio and cooling |
| Amp | Two-channel speaker amplifier concept | Select amplifier, prove heat rejection and qualify loads |
| Monitor | Passive stereo pair concept | Drivers, crossover, cabinet and acoustic measurements |

## How the pieces connect

The [integration register](integration/README.md) controls the BENCH-01 interfaces and test limits. Keep the samples unpowered pending inspection and separate approval. Core-A accepts stereo line level. USB is the intended finished interface and requires a DAC. Player is intended to generate music offline. Its proposed audio connection to Core is still under evaluation.

J3 on Core is a passive fixed-level tap. A single VU driver is the first planned load. Buffer the feed before promising simultaneous operation with Spectrum and Scope. The proposed controlled output to Amp is a separate design task. Monitor takes speaker wire from Amp. A power cable never carries stereo audio in this proposal. No proprietary backplane is required to make the first pair useful.

The Power board has a common return. J2–J6 are dedicated low-current feeds. J7 is a distinct amplifier branch. Each compatible box has **one** short DC lead and separate signal wiring. The six fuses do not guarantee selective disconnection. Inrush, startup, grounding, reverse connection, short circuit and a current-limiting supply must be tested. Do not connect the prototype to headphones, speakers or production equipment.

The 350 mA Core bench limit is below the J2 fuse rating. A branch fuse is not an adjustable bench current limit. The 650 mA Player allocation is a design constraint for board selection. Do not infer that a particular Linux computer fits that budget. Attach no mains voltage to a module or printed part.

The [rack bridge and two breakout coupons](boards/interconnect/README.md)
test a face-to-face connection over 220 mm without connecting it to any module.
Keep power, speaker loads and adapters away from this fixture.

## Configuration planning

Run `python software/stack.py rack` or `python software/stack.py "VU+Core/Spectrum+Scope"`. The result calculates bay pitch, allocated branch currents and occupied Power headers. It does not model electrical compatibility. The 19-inch carrier requires ears and ventilation in addition to the 440 mm grid.
