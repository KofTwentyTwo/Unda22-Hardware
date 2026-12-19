# Series 48 · amp load and 48 V source decision

**02 · Design review only. No purchase, connection, fabrication or powered
testing.** Keep four 330 µF capacitors on A48. Evaluate A8 with 8 Ω loads
and A4L with 4 Ω loads first, at the same 2 V input. The linear estimates
are [94.30 and 94.61 W per channel](input/checks/inspection.txt) respectively.
Keep the higher-gain A4 assembly for research. Do not assign a continuous or
burst power rating from these calculations.

## What the target means

The [TPA3255](https://www.ti.com/product/TPA3255) drives two bridge-tied
speakers from an analog line stage. A Class D bridge switches its outputs
and the inductors and capacitors filter each driven pair. The volume control
and mute work locally with a stand-alone source. Speaker negatives are active.

The goal is 100 W per channel into 8 Ω and 150 W into 4 Ω with both channels
driven at 1 kHz and ≤0.1% THD+N. At 100 W into a resistive 8 Ω, output is
28.28 V RMS. Removing the fundamental should leave at most 28.3 mV RMS in
the specified measurement band. At 1% the allowance is 282.8 mV. See
[Audio Precision's definition](https://www.audioprecision.com/news/more-about-thdn-and-thd).
Record actual power at both thresholds, source amplitude, residual spectrum,
both loads, 20 Hz–20 kHz unweighted measurement bandwidth, analyzer floor,
carrier filter and test duration. Measure residual noise at idle and also
sweep at 1 W and 5 W. Clipping power alone cannot describe low-level quality.

For scale, these are published figures in W per channel. Test conditions
and power supplies differ. The Unda22 body is 218 × 160 × 44.2 mm without
projections. A change from 100 to 150 W **into the same load** is 1.76 dB
before compression. There is no inference about different speakers' output.

| Stereo amplifier | W × D × H in mm | 8 Ω | 4 Ω | Basis |
| --- | --- | ---: | ---: | --- |
| [WiiM Amp](https://www.wiimhome.com/langPdf/en/wiim_amp.pdf#page=8) | 217 × 190 × 64 | 60 | 120 | Maker rating |
| [WiiM Amp Ultra](https://www.wiimhome.com/wiim-amp-ultra) | 200 × 211 × 76 | 100 | 200 | Maker rating |
| [Topping PA7](https://www.audiophonics.fr/en/integrated-amplifiers/topping-pa7-amplifier-class-d-balanced-2x200w-4-ohm-black-p-17642.html) | 200 × 155 × 41 | 125 | 200 | Published below 1% THD+N |

## Source and audio load

[The input model](simulation/rack.cir.in) asks for fixed power into two
in-phase channels at 85% efficiency. Instantaneous demand has **two peaks
per audio cycle**. At 150 W each, the 48 V supply sees about 389 W average
load before cable loss but up to 742 W instantaneous demand including the
auxiliary load. This explains why the 600 W class is worth screening.
An ideal 12.5 A clamp is a thought experiment. Real adapter current limiting
may instead shut down or fold back.

[96 extended cases](simulation/envelope.csv) use the 2 µH loop,
1,056 µF low-tolerance bank, 20 mΩ ESR, 90 mΩ total loop and 47.04 V open
source except LowLine. Standalone removes only the small-port converter load,
retaining the conservative loop. The fixed overhead budgets remain 4.5 W on
A48 and 2 W upstream and need confirmation including the new logic.

| Source model | Per channel | Rail minimum at 20 Hz | Rail minimum at 1 kHz |
| --- | ---: | ---: | ---: |
| 12.5 A, loaded rack | 100 W | 46.08 V | 46.24 V |
| 12.5 A, loaded rack | 150 W | Below model floor | 45.82 V |
| 12.5 A, standalone | 150 W | Below model floor | 45.88 V |
| 12.5 A, 45.6 V open, loaded rack | 100 W | 44.61 V | 44.77 V |
| 17 A, loaded rack | 150 W | 45.61 V | 45.85 V |

At 100 W on the loaded rack, each of eight sampled frequencies from 20 Hz
to 20 kHz stays above 45 V with the ideal 12.5 A limit. At 150 W the rail
falls below 40 V at 20, 40 and 80 Hz. Numeric results there are discarded.
At 200 Hz the minimum is 43.95 V. Even with the higher limit, 150 W at
20 Hz demands 10.07 A RMS and can trip the [Entry48 latch](entry/waveform.csv)
at its early corner. A healthy rail alone does not clear a load.

At 150 W per channel and 1 kHz the ideal 12.5 A case puts 4.30 A RMS
through the bank. Equal division gives 1.08 A per part. The
[Panasonic rating](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-lead/models/EEUFR1J331)
of 1.582 A is at 100 kHz. Apply the manufacturer's
[frequency correction](https://media.digikey.com/pdf/Data%20Sheets/Panasonic%20Electronic%20Components/EEU-FR_Series.pdf#page=1)
to the actual spectrum including switching and harmonics. Verify imbalance,
aging, temperature, inductance and life separately.

## Would larger capacitors fix bass?

[120 precharged cases](simulation/bass.csv) compare one crest starting at a
zero crossing with two cycles measured after two cycles of settling. The
first crest spans 25 ms at 20 Hz. Use −20% capacitance for sag and +20% for
[charge and discharge](simulation/startup.csv). Hold ESR, lead inductance
and ideal source behavior fixed to isolate storage. First passing values are
discrete samples without engineering margin. Neither a loudspeaker model nor
a startup, limiter, thermal or clipping model is included in the rail result.

| Nominal bank | 20 Hz repeated, 12.5 A | Stored at high corner | Fast ramp demand |
| ---: | ---: | ---: | ---: |
| 1,320 µF fitted | Below model floor | 2.17 J | 4.38 A |
| 10,000 µF | 43.15 V | 15.40 J | 21.25 A |
| 22,000 µF | 44.95 V | 33.68 J | 44.57 A |
| 27,000 µF | 45.21 V | 41.31 J | 54.29 A |
| 40,000 µF | 45.59 V | 61.12 J | 79.55 A |

At 12.5 A the first sampled banks meeting the rail floor at 20, 40 and
80 Hz are 27,000, 15,000 and 10,000 µF for repeated sines. At 10 A,
40,000 µF clears 20 Hz by just 2 mV. Extra storage must recharge between
peaks. It cannot fix persistent demand above the adapter or cooling limit.

The fast-ramp column uses C × dV/dt plus startup load at the existing
1.619 V/ms upper estimate. It is a demand the source and protection would
oppose. At 27,000 µF, the calculated isolated Amp bleed to 1 V with both
resistors intact is over 32 minutes. **No calculated time establishes safe
access.** A large bank would need a separately reviewed charge path,
independent discharge and access interlock, hot MOSFET safe operating area
and new shock, fire, fault and fit analysis. Even four
[470 µF FR substitutes](https://www.digikey.com/en/products/detail/panasonic-electronic-components/EEU-FR1J471/3072295)
can reach 27 mm seated height against a 22 mm allocation and still fail
20 Hz. No substitution is approved.

## External power and inlet

* [TRUMPower TRM600-48](https://www.trumpower.com/library/trm600.pdf)
  offers 48 V, 12.5 A, 600 W and Class B emissions. **Reject the standard
  configuration.** The specified ±5% load and ±1% line tolerances do not
  guarantee this rail. Overvoltage trips at 160% or 76.8 V, above Entry48
  U2's 65 V absolute limit. The current trip setting of 20 A gives no
  usable pulse guarantee. Overcurrent and short protection can retry.
  The stock 48 and 56 V versions even share the same plug. The maker
  offers cable options. A cable change alone cannot fix the electrical risks.
* [OnLogic PS1000-1](https://static.onlogic.com/resources/spec-sheets/OnLogic-PS1000-1-Spec-Sheet-na.pdf#page=2)
  is marked commercial Class A and excluded from home use. Keep it out of
  this residential design.
* Require a factory-terminated isolated source, validated 45–50.4 V at A48
  under supported loads, ≤60 V magnitude at U2 including faults and ringing,
  adequate measured pulse response, latched shutdown before a second attempt
  into a fault and no automatic restart after collapse. Verify return-to-earth
  impedance, leakage, conducted noise and fault energy with the actual cord,
  board and enclosure. The [Entry48 study](entry/README.md) covers why an
  input breaker alone cannot be relied on during a failed ramp.

Use a single keyed **Molex Mega-Fit** candidate for the 48 V input only.
The vendor would furnish the source end with female contacts. No cable
modification or 56 V adapter is permitted. Reference numbers belong to
the [off-board BOM](external.csv). The two stationary contact numbers are
defined by the molding. Cavity 1 is RAW and cavity 2 is RTN end to end.

| Location | Housing | Tin terminals | Terminal position assurance |
| --- | --- | --- | --- |
| Product | [2138141102](https://www.molex.com/en-us/products/part-detail/2138141102) | 2 × [1054170334](https://www.molex.com/en-us/products/part-detail/1054170334) | 1 × [1054150002](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/105/105415/1054150002_sd.pdf) |
| Adapter | [2004561212](https://www.molex.com/en-us/products/part-detail/2004561212) | 2 × [0768230321](https://www.molex.com/en-us/products/part-detail/0768230321) | 1 × 1054150002 |

[Molex 1054171000-PS](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/105/105417/1054171000-PS-000.pdf)
gives a 17 A test entry for a fully populated single-row two-circuit pair
with 1.5 mm² tinned wire. Preserve at least 12.7 mm of straight unstressed
wire per [768232000-AS, sheet 12](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/applicationspecificationspdf/768/76823/768232000-AS-000.pdf#page=12).
Check derating, stripping, insulation diameter, crimp tools, section and pull,
terminal capture, cable strain, polarity, unmated access and temperature
rise. This component test cannot raise the system current allocation.

The [mechanical register](mechanical/register.json) locates the shared inlet
cassette at rear X37 on standalone Amp and X141 on Power 2. Both centers
are 22.1 mm above the body bottom. The 22.4 × 33 × 28 mm printed duct and
18.8 × 15 mm wiring throat use staggered Ø3.4 bores at (0, +11.5) and
(+4, −11.5). The 1.6 mm removable coupon fits the
[1.2–2.0 mm panel range](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/213/213814/2138141105_sd.pdf#page=1).
The conservative axial check leaves 16.57 mm between a 32.43 mm housing
allowance and first board edge. **The exported blank is solid.** Confirm the
stepped 2-circuit aperture and tolerance with a controlled vendor drawing
and physical gauge before cutting it. The rectangular wiring throat cannot
retain the connector. Require a separate fastener stack, nut clearance,
bend and lug sweep, insulation and touch barrier assessment. Block any
reverse insertion, exposure of live contacts or interchange with the 12 V
and bridge interfaces before release.
