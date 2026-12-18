# Unda22 hardware · first design review

Start with Core and headphones. Add one meter or all three. [Watch the covers fit](../assets/rear-dock.mp4) on a desk and in a rack. These notes cover what still needs verification before manufacturing.

## Revision A

The hardware repository requires project access during review. Initial electronic designs exist for the Core analog stage, VU and 12 V Power distributor. All three need physical verification. The USB DAC, control sequencer and production enclosures remain in development.

The 24.62 mm K01 dial, 10.56 mm B01 button, both end panels and the internal carriers are printed. The stock U-Case 1 has extruded aluminum rails and sheet covers. The 6.35 mm headphone jack passes through a 3 mm web. [Download the fit kit](../downloads/Unda22-stock-case.zip) and try the two rail gauges before printing a full carrier.

## Make one purchase count

Prototype Core and VU together. Either should work with an existing system, independently of the shared supply, chassis or Windows app. Test the combination of a factory-built Core, a home-built VU and a listener’s own amplifier.

## Proposed release sequence

| Step | What a listener gains | What must work first |
| --- | --- | --- |
| 1 · Core and VU | Headphone listening and two real needles | Measure output, noise, distortion and channel balance across headphone loads. Test startup mute, cable changes and sleep. Verify VU from an ordinary line source. |
| 2 · Spectrum and Scope | Frequency, time and stereo views | Feed all three meters. Test tones, impulses, mono, hard pans and reversed polarity. Check for noise at full brightness. |
| 3 · Player | Blue Hour without a laptop | Test offline startup, recovery, control timing, heat and fan noise during an eight-hour session. |
| 4 · Amp and Power | Passive speakers and fewer adapters | Measure power, thermal limits, noise and protection with representative speaker loads. Publish validated stack combinations. |
| 5 · Monitor | A matched pair to build or buy | Measure direct and off-axis response, impedance, pair matching and the effect of a nearby wall. |

## Keep the connections understandable

- **Core** starts with USB playback, DAC and headphone amplifier. Decide later on recording inputs. Prototype a variable output for Amp and an independent fixed-level meter feed. Check audio quality with all meters attached.
- **Meters** start with line inputs. Scope needs two time-aligned waveforms. Test an analog or digital feed before specifying the common connector.
- **Player** creates the music locally. The dock routes its stereo signal to Core. Check who controls volume when changing outputs.
- **Power** starts with individual adapters. Prototype an external supply feeding the distribution board. The dock carries one DC branch per module, including a separate pair for Amp. Verify grounding, protection and fault behavior before sharing a build.

## Behind the stack

In the [desk view](../assets/gallery/desk-closed.jpg), the left and right speaker cables leave at the outside edges of Amp. The third cable feeds Power. Using a computer adds a USB cable to Core. [Remove the cover](../assets/gallery/desk-open.jpg) to see one board connecting all five rows. DC branches run beside separate audio lines. Power supplies Amp on a dedicated pair.

Each visual module uses the same rear plate. Turn it half a turn for the opposite column. For a single meter, the [standalone adapter](../assets/gallery/adapter.jpg) replaces the dock and takes a stereo source and power. The [fit samples](../downloads/Unda22-dock.zip) reserve space for these connectors. Pin assignments, keying, current capacity, signal isolation, retention and clearances still need validation. The layout planner checks space. The original download covers the paired desk layout and a plain three-row rack shell. Its wiring study predates the PCB bridge.

In the [3U rack](../assets/gallery/rack-closed.jpg), two upright boards sit 220 mm apart. A [250 × 20 mm bridge](../assets/gallery/rack-open.jpg) mates with [two sockets](../assets/gallery/rack-removed.jpg) across the top row. The covers have openings in their inner walls and a separate 256 mm cap. The cap adds 2.4 mm beyond the uprights. Allow 22.7 mm from the rear lip before cable clearance.

Use the [PCB cover samples](../downloads/Unda22-bridge-covers.zip) for an unpowered fit check. The models show the nominal envelopes. The tightest clearance to the cap returns is 0.69 mm before tolerances. Check the printed parts, support, connector alignment and cap retention on the bench. The connector shapes and traces are illustrative. The passive boards need layout, matching module connectors and electrical tests. Each board set must match the row spacing and module order.

## Check the fit at full scale

Leave 5 mm at the sides and 6.6 mm above and below the primary display on each 108 × 44.2 mm bay. Player, Spectrum and Scope have a 98 × 31 mm outer bezel with a 1 mm lip and 1.2 mm outside corner radius. The two VU bezels are each 47 × 31 mm with a central 4 mm bridge. Their outside edges coincide with the screens above and below. The corresponding glass areas are 96 × 29 mm and 45 × 29 mm. These numbers describe the visible fronts. Choose parts and verify mechanical tolerances before specifying cutouts.

The Player's left bay follows the same rule as a single case. In its right bay, the controls sit 13, 32, 54.5 and 87 mm from the bay origin at a common height of 22.1 mm above the case bottom. This puts both knobs on the same vertical line, 197 mm from the left of the desk stack. Use **Check alignment** on the cover to inspect the front elevation.

Reserve a 110 mm column per bay. The [rear dock](../downloads/Unda22-dock.zip) aligns the connector openings along the center seam. Its desk carriers repeat every 47.65 mm with the 3.45 mm pads. The rack uses a separate 44.45 mm pitch. The stock rails are 44.2 mm high and 160 mm long. The 108 and 218 mm bodies measure 169.6 mm over the printed ends. A single rack unit leaves 0.25 mm for variation. Verify with hardware before specifying a rack. Add clearance for cables, controls, feet, mounts and airflow.

| Arrangement | Grid | Use |
| --- | --- | --- |
| Single row | 4 × 1 · 440 × 47.65 mm with pads | Four single modules, two doubles or one double and two singles |
| Desk tower | 2 × 5 · 220 × 238.25 mm with pads | Player / VU + Scope / Spectrum + Core / Amp / Power |
| Rack | 4 × 3 · 440 × 133.35 mm | Player + VU + Scope / vented blank + Spectrum + Core / Amp + Power |

Try removable desktop cheeks and a metal carrier spanning 482.6 mm with ears. Test deflection, fit and ventilation with two spare bays above Amp. Monitor sits separately on stands.

## Carry forward the existing app

The Windows player measures 24 frequency bands and two VU levels before volume control. Use the same tones to compare physical and digital meters. Document how the digital reference maps to analog input voltage.

The native C interface separates music generation from device I/O. Map the three hardware buttons to Play / Pause, Stay here / Release and Move on. The composition engine already works offline. A future model could handle optional requests. Distinguish the 3:12 recording, Windows preview and proposed standalone Player.

Project references include the [player guide](https://git.kof22.com/KofTwentyTwo/Unda22/src/commit/799eaa985a10ac1f59cbc4d308b9c302016c9e32/docs/Windows-player.md), [roadmap](https://git.kof22.com/KofTwentyTwo/Unda22/src/commit/799eaa985a10ac1f59cbc4d308b9c302016c9e32/docs/Unda22-roadmap.md) and [native interface](https://git.kof22.com/KofTwentyTwo/Unda22/src/commit/799eaa985a10ac1f59cbc4d308b9c302016c9e32/include/unda22/engine.h).

## What counts as an open build

Have an independent builder reproduce one revision from the package. Include editable schematics, PCB layouts, Gerbers, drill and placement files, a parts list with tested substitutes, enclosure CAD, printable parts, firmware source, recovery instructions, assembly photos and calibration checks. Separate PCBWay ordering from bench assembly.

Publish revision marks and a compatibility table for fit, power and signals. Specify licenses for hardware, firmware and documentation. Identify boards needing factory assembly and parts owners can replace.
