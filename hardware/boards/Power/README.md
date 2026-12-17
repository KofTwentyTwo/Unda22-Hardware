# Unda22 Power · Rev A

A low-voltage distribution board for six modules. **Engineering prototype, unbuilt and untested on the bench.** Use one regulated, isolated, short-circuit-protected 12 V DC adapter with a 5 A current limit. No mains wiring, batteries, automotive sources or powered output connections. Connect the harnesses with power off.

Open [the KiCad 9 project](Unda22-Power.kicad_pro), [schematic PDF](checks/Power.pdf) or [top assembly drawing](checks/Assembly.svg). [BOM.csv](BOM.csv) includes manufacturer links and the mating components at the board end of each cable. [Placement.csv](Placement.csv) uses footprint origins. [Gerbers and drills](Unda22-Power-RevA-Gerbers.zip) are prototype fabrication data. Check the stack, panel fit and component substitutions before ordering.

## Harness

J1 uses a polarized [JST VH](https://www.jst-mfg.com/product/pdf/eng/eVH.pdf) VHR-3N plug. Wire **1 red +12 V, 2 vacant, 3 black return**. J7 uses the two-way VHR-2N. Use SVH-41T-P1.1 terminals and 16 AWG flexible wire for both. Standard VH is specified at 10 A with 16 AWG. The unshrouded headers rely on the latch and correct alignment. Color-code and strain-relieve both cables to prevent offset insertion.

**Every output uses pin 1 positive and pin 2 return.** J2 through J6 accept [JST XH](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) XHP-2 plugs with SXH-001T-P0.6 terminals and 22 AWG wire, rated at 3 A. These five plugs interchange mechanically. Label both ends, especially Player. Follow the pin numbers molded into the plugs and check continuity through the far end. Route each supply with its own return. Keep amplifier current out of the signal harness.

| Rear port, left to right from above | Continuous load budget | Branch fuse | Calculated voltage at 12.00 V input |
|---|---:|---:|---:|
| J7 · future class D amp | 1.60 A | F7 · 2.5 A | 11.69 V |
| J2 · Core | 350 mA | F2 · 1 A | 11.71 V |
| J3 · analog VU | 200 mA | F3 · 1 A | 11.72 V |
| J4 · Spectrum | 350 mA | F4 · 1 A | 11.70 V |
| J5 · Scope | 350 mA | F5 · 1 A | 11.70 V |
| J6 · Player | 650 mA | F6 · 1.5 A | 11.67 V |

The 3.50 A total budget assumes all six loads are on simultaneously. Leave J7 empty until an amplifier has been validated within its 1.60 A continuous input budget, about 19 W electrical. The 12 V bus is shared. Every output follows the input voltage minus series losses. **Player requires a suitable local regulator.** Verify each module's input range including cable drop, startup dips and 12.6 V light-load operation.

## Circuit decisions

- F1 is a 5 A [Littelfuse 453](https://www.littelfuse.com/assetdocs/fuse-451-and-453-datasheet?assetguid=533cd5cc-956c-4243-867f-6ab5a62f6ba1) one-shot fuse ahead of Q1. All seven fuses are soldered, very fast acting and rated for 125 V DC. The data sheet gives 5 s maximum at twice rated current for these sizes. A 5 A adapter can fold back before F1 or F7 opens. Rely on supply short-circuit shutdown and correctly sized cables. Selective clearing and inrush tolerance require testing. A green LED shows voltage on the fused side, including any backfeed.
- Q1 is an [IRF4905PbF](https://www.infineon.com/assets/row/public/documents/24/49/infineon-irf4905-datasheet-en.pdf) P-channel device. Its drain faces F1, so the body diode starts forward power flow and blocks an initially reversed source. R1 pulls the gate down and [D1](https://www.onsemi.com/pdf/datasheet/1n4736at-d.pdf) limits gate-to-source voltage. **Insulate the live drain tab** from chassis hardware. This stage lacks overvoltage cutoff, hot-swap control and reverse-current isolation with a powered load. A charged C1 can feed the inlet through Q1. Prevent backfeed from USB or other supplies.
- [C1](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-lead/models/EEUFR1E471) and [C2](https://search.kemet.com/component-documentation/download/specsheet/C315C104K5R5TA) provide common bus bypass. R8 gives a nominal 4.7 s discharge time constant with C1 alone. Keep local decoupling at every module. The amp taps the bus before the lower-current loads. A shared return plane leaves scope for ground-loop hum and amplifier switching noise. Measure both under load.
- [Indicator LEDs](https://www.kingbrightusa.com/images/catalog/spec/wp710a10sgc.pdf) operate at approximately 2 mA through [4.7 kΩ resistors](https://www.vishay.com/docs/20035/dcrcwe3.pdf). Brightness at this current needs a visual check.

## Mechanical and fabrication notes

Use 1.6 mm two-layer FR-4 with at least 35 µm finished copper per side, plated through holes, front white silkscreen and solder mask on both sides. The front paste layer covers the seven fuses and eight resistors. No rear parts or rear legend. All power tracks are on top. The input is 2.95 mm wide, narrowing locally to 2.04 mm at Q1. The bus is 4 mm to the amp tap and 3 mm downstream. J7 uses 2.5 mm tracks. Other feed tracks are 1.35 mm. Ground is a solid rear pour with no thermal spokes. Use sufficient heat when hand-soldering returns.

The outline is **152 × 62 mm**. Four 3.2 mm unplated M3 holes sit 5 mm in from each edge, on 142 × 52 mm centers. The rear edge is the low-Y edge with J1 nearest the left. The rear-left corner is at KiCad document coordinates (70, 70) mm. Placement.csv measures from that corner, with X increasing to the right and Y toward the front. The Gerber and drill files share the absolute KiCad origin. The XH pin-1 row is 10.4 mm from the rear edge and the VH row is 14.6 mm from it. Keep space behind for access to the recessed latches and strain relief.

For the 218 × 150 × 41 mm envelope, allow 5 mm standoffs, the 1.6 mm PCB and a maximum installed component height of 22 mm, including upright Q1. That leaves 12.4 mm gross height margin. A candidate layout centered laterally with 45 mm to the rear and 43 mm forward leaves room for flexible leads. Confirm usable interior dimensions with lid, chassis returns, panel cutouts, plugs and cable bend radius. The design assumes internal harnesses. Provide a separate insulated, strain-relieved panel interface to the isolated adapter.

## Verification and first power

[KiCad ERC](checks/erc.txt) and [DRC with schematic parity](checks/drc.txt) passed. [Automated checks](checks/verification.txt) cover 68 pins, the Gerber outline, paste count, filled return and [drills](checks/drills.txt). The [ngspice DC sweep](checks/distribution.cir) models the routed positive traces at 70 °C, a 2 mΩ lumped return, nominal cold fuse resistances multiplied by 1.5, 40 mΩ for conducting Q1 and a 2 V LED approximation. These are sensitivity assumptions. In the raw sweep file, j1 is TP1 relative to return. Columns j2 to j7 correspond to the output pads. Connector contacts, wire resistance and dynamic loads are outside the model.

Across 11.4 to 12.6 V at J1 pads, calculated input stays below 3.515 A. The lowest output is 11.07 V at J6 at the low input. Q1 dissipates about 0.49 W under those assumptions. At the manufacturer's 62 °C/W junction-to-ambient reference that corresponds to about 31 °C rise. Enclosure temperature and mounting can change this significantly.

1. Unpowered, inspect the MOSFET pin order and tab, D1 stripe toward the bus, LED cathodes on square pads, C1 stripe on return and each fuse marking. Check continuity between all returns, J1 pin 2 isolation, each fuse and its matching output. Check for shorts after C1 settles.
2. With no loads connected, use an isolated bench supply limited to 100 mA. Ramp to +12 V. TP1 relative to TP2 should be close to 12 V, all green LEDs on, and settled current roughly 10–20 mA. Stop for excessive draw, reversed output voltage or abnormal heating.
3. With the supply off, wait until TP1 reads under 0.5 V. Test each branch separately with a programmable load, then combine all six at the listed budgets. Increase the current limit progressively to 4 A. Measure directly at J1 pads and each output. Investigate drops above 0.40 V, input above 3.55 A or abnormal temperature rise.
4. At full load for 30 minutes, log Q1, fuses, plugs and enclosure temperatures. Use electrically isolated probes. Stop on unstable readings, discoloration or case temperatures above 70 °C. Verify startup current and droop with each actual module individually and in combination. Check VU and Scope noise while stepping the amp load.
5. Confirm the chosen adapter's overload behavior with a controlled electronic load before system integration. Never short the populated board. Characterize fuse opening separately on a protected fixture if fault selectivity matters. Replace an open fuse with its specified value only after removing the fault.

To reproduce the checks, run `bash source/verify.sh` from this folder with KiCad 9.0.8, its Python pcbnew module, official libraries and ngspice 45.2 available. The optional generator scripts `source/layout.py` then `source/schematic.py` overwrite editable sources. Use a copy to regenerate. KiCad library footprints and symbols retain their original [library licensing](https://www.kicad.org/libraries/license/).
