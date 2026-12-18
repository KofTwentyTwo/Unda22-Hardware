# P2 · Amp demand at X4 · 2026-12-18

**Hold fabrication and power.** Carry **2 × 4 W into 8 Ω** forward as a
resistive simulation case. Reject **2 × 6 W into 4 Ω at 20 Hz** from
the proposed starting voltage. No Amp, charger, additional switch,
booster, mute or physical sample exists. These figures give no output
rating or safety assurance.

## Separate the two reservoirs

Use [X4.1 LOAD and X4.2 RX_RTN](../circuit/README.md) only. Keep wiring
plus exposed capacitance ≤32 µF including tolerance. Even the entire
12.45 → 11.50 V window yields only 0.364 mJ, zero at low line.
The [rack simulations](../simulation/results.csv) give 1.644 A at J7 and
a trip for a 1.10 A rise in 1 µs. A 3 ms rise to 1.580 A still peaks at
1.609 A. The 1.400 A case gives 1.428 A and 11.535 V minimum at X4.
These [commanded ramps](../simulation/run.py) omit the proposed charger.

Study a current-controlled step-down stage with reverse blocking between
X4 and a **local** 15 mF bank, assumed 12–18 mF effective. Require blocking
through operation, shutdown and loss of bias. Check body diodes and both
directions of fault current. An off-state block alone leaves operation
unresolved ([TI SLVA730](https://www.ti.com/lit/an/slva730/slva730.pdf)).
Retain the dedicated return. No galvanic isolation is assumed.

## Power and transient screen

- [P2](../controls/README.md) allows 1.600 A at J7 including 20 mA for
  protection and bias. The 1.580 A receiver maximum gives 18.17 W at 11.50 V. Model
  1.400 A, including 50 mA receiver idle, leaving 180 mA for variation
  and ripple. Verify both limits independently.
- Assume 90% conversion, then 88% bridge efficiency. Local supply power
  S = 11.50 × 1.350 × 0.90 = 13.9725 W allows 6.148 W/ch average
  (6.968 at 1.580 A). Assume differential peak swing of 90% of a
  9.5 V local floor. The sine limit of 8.55²/(2R) further caps 8 Ω
  at 4.569 W/ch. At 6 W/ch into 4 Ω, simultaneous peaks would demand
  2.685 A at X4 without buffering. Sustaining that sine requires at
  least 87.84% conversion before the bridge. At 1.400 A the assumed
  efficiencies imply 3.80–4.12 W receiver loss over the X4 range.
- Start at 10.5 V. [½C(V₁² − V₂²)](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc3351.pdf#page=30)
  gives 85.26 mJ before 9.8 V mute. Below target assume an immediate
  linear rise to full supply over 3 ms (0.45 A/ms), held until recovery.
  Each excursion can lose up to S × 1.5 ms = 20.96 mJ against full input.
  Above target use the same downward slew. At 12.45 V even lossless
  conversion adds at most 25.21 mJ against 64.5 mJ to 11 V. Recheck
  faster edges against the trip model and slower ramps against storage.
- Holding the 24 W stereo peak for 3 ms costs 60.86 mJ net, or 81.82 mJ
  with no response until the end. Ideal recovery at full supply requires
  4.36 ms in silence or 181 ms against 12 W constant stereo demand for
  the first case. Above the average ceiling no finite bank suffices.

For coherent equal sines, integrate positive excess of
`2 × W/ch × (1 + cos(4πft)) / 0.88 − S` over one power cycle.
Required capacitance includes the ramp and is **minimum effective**.

| W/ch | Hz | Full input mJ | With ramp mJ | Required mF | Margin mJ |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 20 | 22.03 | 42.99 | 6.05 | 42.27 |
| 5 | 20 | 60.21 | 81.17 | 11.42 | 4.09 |
| 6 | 20 | 104.35 | 125.30 | 17.64 | -40.04 |
| 6 | 40 | 52.17 | 73.13 | 10.29 | 12.13 |
| 6 | 60 | 34.78 | 55.74 | 7.85 | 29.52 |
| 6 | 1000 | 2.09 | 23.05 | 3.24 | 62.21 |

At 5 W/ch into 4 Ω, another 0.30 ms of delay consumes 4.19 mJ and
exhausts the 20 Hz margin. Reduce gain or limit bass before adding
capacitance. Check ESR, ripple, converter stability, reactive loads,
rail pumping, dropout, clipping, distortion and heat separately.
[TI SLOA068A §§3, 9](https://www.ti.com/lit/an/sloa068a/sloa068a.pdf)
describes differential measurement and the limits of resistive models.

## Startup and faults

1. Keep bulk disconnected and useful draw ≤20 mA during the P2 ramp.
   After regulation, assume muted linear precharge at 10 mA plus 5 mA
   bias. At 18 mF, zero leakage takes 18.9 s and the pass path loses
   1.361 J at high line. A 10 mA shunt stalls charging. Supervise
   timeout, voltage and handoff before slewing to idle and enabling audio.
2. Require independent hardware mute and local disconnect on lost X4,
   return, supervision, overvoltage, undervoltage or fault. At 24 W
   output without input the 9.8 → 9.5 V reserve lasts only 1.274 ms.
   Shorts bypass this timing argument. At 11 V the bank can hold
   1.089 J, or 1.395 J if a bypass fault charges it to 12.45 V.
   Failed blocking invalidates the [L2 analysis](../magnetics/README.md).
   Bound local short current, backfeed, interruption and failed switches.
3. Latch off without retry. A hypothetical switched 100 Ω bleed starts at
   1.21 W and reaches 0.5 V in 5.56 s at maximum capacitance. Verify
   discharge below 0.5 V independently before manual reset. R35 cannot
   drain an isolated bank. [Amp lacks a registered tray](../../../design/industrial/u-case-1.json).
   Fit, thermal margins and all physical checks remain open.

## Reproduce

Run the standard-library worksheet and nine synthetic checks from the
repository root with Python 3.13.

```sh
python -B manufacturing/power-02/demand/demand.py
python -B -m unittest discover -s manufacturing/power-02/demand
```

Optional music check from a full checkout with FFmpeg 9.1 and a binary
pipe. James Maes · KofTwentyTwo, *Blue Hour*, 192 s at 44.1 kHz stereo,
FLAC SHA-256 `1696594333ce7e868137954bc9d18f9f7a21c56cb396e2d36c8c3a7602daa3e7`.
The [script](demand.py) verifies decoded bytes and uses one gain mapping
the largest absolute sample to the peak of a 6 W/ch sine into 4 Ω.
Stereo mean is 1.8774 W and sample peak 22.9928 W. Accumulating
`(stereo W / 0.88 − S) / 44100` per frame, flooring the deficit at
zero, gives a 5.0683 mJ maximum, 26.0271 mJ including ramp.
This excludes intersample peaks and other recordings.

```sh
ffmpeg -v error -i website/downloads/blue-hour-24bit.flac -f s32le - | python -B manufacturing/power-02/demand/demand.py --blue-hour
```
