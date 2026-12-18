# POWER-02 · Split link inductors · 2026-12-18

**Hold for fabrication and power.** The receiver can discharge back through
L2 after the Power switch opens. Its predicted current exceeds the ordinary
30 A thermal rating. The higher saturation figure cannot qualify that pulse.

## Selection for desk and rack

The [winding BOM](BOM.csv) details the two rows already in the
[circuit BOM](../circuit/BOM.csv). Count one of each per system. Both are
shielded [WE-HCF](https://www.we-online.com/en/components/products/HC-INDUCTORS-WE-HCF)
6.8 µH parts. The **B suffix belongs only on L1**.

| Position, pin 1 → 2 | Würth Elektronik data, p. 1 | 20 °C range | Typical 10% / 30% loss | Distributor listing |
| --- | --- | --- | --- | --- |
| Power after disconnect, SW_OUT → TX | [7443640680B rev 004.000](https://www.we-online.com/components/products/datasheet/7443640680B.pdf) | 5.44–8.16 µH | 31.9 / 36.3 A | [DigiKey 732-13634-ND](https://www.digikey.com/en/products/detail/w%C3%BCrth-elektronik/7443640680B/9950733) |
| Amp before reservoir, RX → LOAD | [7443640680 rev 006.000](https://www.we-online.com/components/products/datasheet/7443640680.pdf) | 5.78–7.82 µH | 49.8 / 55 A | [DigiKey 732-5625-ND](https://www.digikey.com/en/products/detail/w%C3%BCrth-elektronik/7443640680/4865750) |

Both specifications are dated 2024-11-15. Use their 100 kHz, 10 mA
tolerances and maximum DCRs. Both list 250 V operating voltage. Typical
self-resonance is 18.8 MHz for L1 and 17 MHz for L2. Fast edge behavior
requires measured impedance and layout parasitics. Catalog stock can
change. L1 saves resistance. L2 trades 1.67 mΩ at 20 °C for extra typical
bias margin during reverse discharge. No substitutions are qualified.

Use **4.896 µH minimum incremental inductance** as a proposed requirement
in both directions through 20 A for L1 and 35 A for L2. This is 90% of
the lower L1 tolerance corner, below 90% of the L2 corner (5.202 µH).
The 3.808 µH challenge uses 70% of the lower L1 corner for either part.
Neither assumption is a supplier limit. Use 8.16 and 7.82 µH respectively
as high sensitivities. Stored energy at the two proposed current limits
is then 1.632 and 4.790 mJ respectively by ½LI². Evaluate these stress
cases independently.

## Copper and receiver fault screens

Extrapolate each 20 °C maximum by 1 + 0.00393 × (T − 20) as in the
[bridge study](../../power-path/README.md). Reserve 1.4 + 3.8 = 5.2 mΩ
for the windings, or 8.32 mV at 1.60 A. Budget solder, pads and routing
separately. The first table uses 1.60 A DC. Core loss, ripple, neighboring
heat and enclosure rise remain open. The 125 °C row tests sensitivity at
the operating ceiling.

| Winding °C | L1 mΩ | L2 mΩ | Sum mΩ | Drop mV | Loss mW |
| --- | --- | --- | --- | --- | --- |
| 20 | 0.9700 | 2.6400 | 3.6100 | 5.776 | 9.242 |
| 85 | 1.2178 | 3.3144 | 4.5322 | 7.251 | 11.602 |
| 125 | 1.3703 | 3.7294 | 5.0997 | 8.159 | 13.055 |

| L2 µH | First peak A | Time µs | Energy bound A | C at 35 A, µF |
| --- | --- | --- | --- | --- |
| 7.820 | 24.034 | 24.380 | 25.236 | 61.673 |
| 6.800 | 25.689 | 22.703 | 27.062 | 53.612 |
| 4.896 | 30.011 | 19.195 | 31.893 | 38.564 |
| 3.808 | 33.770 | 16.876 | 36.164 | 29.966 |

The second table isolates a 32 µF capacitor at 12.45 V (2.480 mJ)
discharging through L2 into an RX short. First peak uses zero initial
current, fixed L, 20 mΩ ESR and a 10 mΩ fault. With α = R/(2L) and
ω = √(1/(LC) − α²), peak time is atan2(ω, α)/ω and peak reverse current
is V√(C/L) exp(−αt). Omit winding loss, clamps, source, load and parasitics.

The last two columns remove all loss and allow initial current up to
1.60 A. Bound twice the initial energy by CV² + 7.82 µH × (1.60 A)².
Divide by the assumed incremental L floor and take the square root, or
solve for C at 35 A. **The 3.808 µH case fails** at 32 µF. More charge
or another source invalidates this isolated bound. A short at LOAD
bypasses L2 entirely, giving an idealized initial 415 A from 12.45 V
across 30 mΩ before ESL. See the [coupled model](../simulation/link.cir).

For L1, a sustained 12.45 V across 4.896 µH gives 2.543 A/µs.
From a 1.85 A crossing that leaves 7.138 µs to 20 A. Count delay through
the point where winding current stops rising. Recalculate with the
actual threshold and winding voltage waveform.
An open winding interrupts delivery and a shorted one defeats the ramp
limit. Independent protection must contain either fault.

## Fit and evidence still needed

- Each part occupies at most 28 × 27 × 18.5 mm. Reserve a preliminary
  32 × 32 mm area on each board, subject to land and tool checks. Use
  the marked winding start for pin 1 and an isolated support pad for
  pin 3. Verify each pattern and seating against its own drawing.
- The [continuous two-bay body](../../../design/industrial/u-case-1.json)
  is 218 × 44.2 × 160 mm. The [Power tray](../../u-case/README.md)
  leaves 30 − 4 − 1.6 = 24.4 mm above the board. Its 22 mm allocation
  leaves 3.5 mm above the bare part for assembly variation. Amp has no
  registered tray. Apply 22 mm provisionally and verify board placement,
  retention, bow, rear access, vent clearance, vibration and audible noise
  in both installations. No populated fit has been demonstrated.
- Obtain pulse and repetition limits for the exact parts. The 50 K rise
  ratings are 47.5 and 30 A. The 59.2 and 34.95 A performance figures
  assume 40 mm wide, 1 mm thick test copper with an ambient range
  of −40 to +75 °C. Do not credit them here. Component operating limits
  are −40 to +125 °C including self-heating. Review the handling
  cautions on p. 8 of each data sheet.
- Before relying on the model, require lot and temperature evidence for
  incremental L over the full bias and pulse range, including recovery.
  Check four-wire DCR with uncertainty against the hot allocations and
  verify closed-case temperatures with ripple at full load. Reject any
  crossing of the proposed L floors, resistance allocations or temperature
  limits after uncertainty. Record fixture, waveform, calibration, raw
  readings and lot. No samples or physical results exist.

Run from the repository root with Python and the standard library.

```sh
python3 -B manufacturing/power-02/magnetics/chokes.py
python3 -B -m unittest discover -s manufacturing/power-02/magnetics
```
