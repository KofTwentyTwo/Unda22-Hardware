# A48-01 open-load damping study

**Keep the engineering hold.** Both passive branches reduce the modeled
open-load resonance. The RC branch alone would dissipate 47.3 W across
two channels at the 20 kHz stress point, exceeding the [Amp study's
45 W total loss assumption](../amp/README.md). The tuned RLC branch
uses less power but leaves a 15.81 dB peak at one sampled corner. Neither
is ready for adoption. No board or BOM change, physical measurement,
fabrication or power authorization follows from this calculation.

## Circuit and method

The [linear deck](../amp/bridge.cir) drives two equal, opposite legs.
Each sees half the differential speaker impedance. The model keeps the
input network, ideal 21.5 dB gain, 109 mΩ path, 10 µH winding, 1 µF film
with 4.8 mΩ ESR, 1 nF bypass and existing 3.3 Ω plus 10 nF snubber.
Each candidate adds one separate series branch from **each filtered
leg to local PGND** in parallel with those shunts. This means four
branches for stereo. J3 and J4 remain separate floating pairs.

- **RC** uses 5.6 Ω and 1 µF per leg. The capacitive reactance at 50 kHz
  is 3.18 Ω, small enough for the resistor to draw appreciable current.
- **RLC** uses 10 Ω, 47 µH and 220 nF per leg. Series resonance near
  49.5 kHz concentrates damping around the nominal peak.

These are trial values for low-inductance power resistors, film capacitors
and a separate power inductor. The [existing BOM](../amp/A48/BOM.csv)
lists 0.25 W snubber resistors. Neither candidate fits that power class.
The study assigns zero parasitic loss to the added L and C.

## Gain and sensitivity

All rises refer to the same configuration's 1 kHz differential gain.
Open means 1 GΩ. The sweep samples 20–100 kHz at 50 Hz intervals.

| Filter | 1 kHz gain into 4 / 8 Ω | 20 kHz rise into 4 / 8 Ω | 8 Ω peak | Open peak | Largest sampled open corner |
| --- | --- | --- | --- | --- | --- |
| A48 | 20.971 / 21.201 dB | −0.38 / +0.88 dB | +2.60 dB | +28.81 dB at 50.05 kHz | +30.05 dB at 48.10 kHz |
| RC | 20.973 / 21.204 dB | −0.19 / +1.42 dB | +1.72 dB | +8.60 dB at 40.95 kHz | +9.91 dB at 35.15 kHz |
| RLC | 20.971 / 21.202 dB | −0.22 / +1.15 dB | +2.16 dB | +9.93 dB at 42.90 kHz | +15.81 dB at 64.15 kHz |

The original 120 points per decade give +28.777 dB at 50,119 Hz.
Finer sampling accounts for the difference. The 1 kHz changes are too
small to resolve the input drive shortfall.

Both legs track together. The sweep combines both endpoints of the
existing ±20% winding and ±10% film tolerances with 0 or 5 nF across
the posts. Trial parts add ±5% R, ±10% C and, where present, ±20% L.
This gives 8, 32 and 64 combinations respectively. The largest RLC peak
uses 8 µH, 0.9 µF, no cable capacitance and a 9.5 Ω, 56.4 µH, 242 nF
branch. The main resonance shifts up while the damper tunes down.
Endpoints do not bound mismatched legs, intermediate values, speaker
impedance, magnetic saturation, temperature or common-mode response.

## Additional resistor heat

Every entry sums **both new resistors per channel**. For a differential
sine of V rms each branch sees V/2, so total heat is
`2 × R × (V / (2 × |Zbranch|))²`. These are separate operating points.

| Differential output stress | RC | RLC |
| --- | ---: | ---: |
| 24.49 Vrms into 4 Ω at 1 kHz / 20 kHz | 0.066 / 17.74 W | 0.006 / 2.95 W |
| 28.28 Vrms into 8 Ω at 1 kHz / 20 kHz | 0.088 / 23.66 W | 0.008 / 3.94 W |
| Largest sampled corner at 28.28 Vrms, 20 kHz | 27.06 W | 5.41 W |
| 10 Vrms at 50 kHz | 6.75 W | 5.00 W |

The 1 kHz voltages correspond to the 150 W and 100 W design targets.
Repeating those voltages at 20 kHz tests heating only. Available swing,
current and continuous power remain unverified. With **100 mVrms
differential input** before the 47 Ω source resistors and an open load,
the largest added heat over the sweep is 0.611 W at 41.70 kHz for RC
and 0.614 W at 45.30 kHz for RLC. Twice the drive gives four times the
heat while the model remains linear.

For the [idle deck](../amp/carrier.cir), the calculation sums mean squares
of odd harmonics through the 99th. The differential source alternates
between ±48 V at 450 kHz. Harmonic n has RMS magnitude
`2√2 × 48 / (πn)` times the 10 ns edge factor `sin(πfτ)/(πfτ)`.
Only the output filter acts on this source.

| Filter | 4 Ω carrier residual | Added heat into 4 Ω | Added heat open |
| --- | ---: | ---: | ---: |
| A48 | 0.5322 Vrms | 0 mW | 0 mW |
| RC | 0.5232 Vrms | 24.343 mW | 25.755 mW |
| RLC | 0.5336 Vrms | 0.082 mW | 0.085 mW |

The RLC carrier estimate assumes an ideal inductor even above its
unknown self-resonance. A decision requires actual component impedances,
DC bias and AC stress, thermal derating, fault response, layout and
loop stability evidence. Establish allowable ultrasonic input and
open-load voltage limits before selecting a damper. Include source
bandwidth and output protection in the next comparison. Neither
branch provides a guaranteed voltage limit.

## Reproduction

Run from the checkout root with Python 3.13 and its standard library.
The script writes nine CSV rows to stdout. Blank fields denote
inapplicable conditions. The tests compare against the [archived
ngspice results](../amp/checks/analysis.txt).

```sh
python -B manufacturing/series-48/damping/study.py
python -B -m unittest discover -s manufacturing/series-48/damping
```

Python 3.13.17 passed all four tests. Baseline 1 kHz gains agree within
0.0001 dB, sampled peaks within 0.001 dB and idle residual within
0.0001 Vrms (0.532212 calculated versus 0.532209 archived). Doubling
the harmonic range through the 199th changed 4 Ω residual and added heat
by less than 10⁻⁸ V and 10⁻⁸ W respectively. No new ngspice or physical
test was run.

2026-12-18 · James Maes, Unda22 Hardware · [License scope](../../../LICENSING.md).
Software under MIT and documentation under CC BY 4.0.
