"""Compare passive damping branches for one balanced A48-01 bridge.

The half-circuit keeps the original RF and snubber shunts. Each added
branch returns to PGND inside the amplifier on its own filtered leg.
All voltages and currents are RMS. All component values use SI units.

SPDX-License-Identifier: MIT
"""

import csv
import math
import sys
from dataclasses import dataclass
from itertools import product

OPEN = 1e9
LOADS = (4, 8, OPEN)
REFERENCE = 1000
ULTRASONIC = range(20000, 100001, 50)
DECK_GRID = tuple(10 * 10 ** (n / 120) for n in range(601))
TEST_INPUT = 0.1


def front(hz: float) -> float:
   """Return the magnitude from the differential source to the ideal switches."""
   s = math.tau * hz * 1j
   die = 1 / (1 / 20000 + s * 100e-12)
   branch = 1 / (s * 10e-6) + 100 + die
   return abs(11.885022274 * die / branch / (1 + 47 * (1 / 100000 + 1 / branch)))


@dataclass(frozen=True)
class Filter:
   """Represent one leg with its optional series damper and differential cable."""

   name: str
   resistance: float = 0
   capacitance: float = 0
   inductance: float = 0
   winding: float = 10e-6
   film: float = 1e-6
   cable: float = 0

   def admittance(self, hz: float) -> complex:
      """Return just the added branch admittance."""
      if not self.capacitance:
         return 0j
      s = math.tau * hz * 1j
      return 1 / (self.resistance + s * self.inductance + 1 / (s * self.capacitance))

   def transfer(self, hz: float, load: float) -> float:
      """Include twice the differential admittance in the balanced half-circuit."""
      s = math.tau * hz * 1j
      shunt = 1 / (0.0048 + 1 / (s * self.film)) + s * 1e-9 + 1 / (3.3 + 1 / (s * 10e-9))
      shunt += self.admittance(hz) + 2 * (1 / load + s * self.cable)
      return abs(1 / (1 + (0.109 + s * self.winding) * shunt))

   def gain(self, hz: float, load: float) -> float:
      """Return the full differential source-to-posts voltage gain in dB."""
      return 20 * math.log10(front(hz) * self.transfer(hz, load))

   def peak(self, load: float, grid: range | tuple[float, ...] = ULTRASONIC) -> tuple[float, float]:
      """Find the largest sampled rise in dB above this load's 1 kHz gain."""
      reference = self.gain(REFERENCE, load)
      return max((self.gain(hz, load) - reference, hz) for hz in grid)

   def loss(self, hz: float, output: float) -> float:
      """Sum both new resistors in one channel at a given differential voltage."""
      return 2 * self.resistance * abs(self.admittance(hz) * output / 2) ** 2

   def idle(self, load: float, last: int = 99) -> tuple[float, float]:
      """Sum mean squares for the opposite 48 V, 450 kHz, 10 ns edge ramps."""
      volts_sq = watts = 0.0
      for n in range(1, last + 1, 2):
         hz = n * 450000
         edge = math.pi * hz * 10e-9
         source = 2 * math.sqrt(2) * 48 / (math.pi * n) * math.sin(edge) / edge
         output = source * self.transfer(hz, load)
         volts_sq += output**2
         watts += self.loss(hz, output)
      return math.sqrt(volts_sq), watts

   def corners(self) -> list["Filter"]:
      """Sweep matched component endpoints, with and without a cable surrogate."""
      resistance = (0.95, 1.05) if self.resistance else (1.0,)
      capacitance = (0.90, 1.10) if self.capacitance else (1.0,)
      inductance = (0.80, 1.20) if self.inductance else (1.0,)
      samples = product(resistance, capacitance, inductance, (8e-6, 12e-6), (0.9e-6, 1.1e-6), (0, 5e-9))
      return [Filter(self.name, self.resistance * r, self.capacitance * c, self.inductance * coil, winding, film, cable) for r, c, coil, winding, film, cable in samples]


BASE = Filter("A48")
RC = Filter("RC", 5.6, 1e-6)
RLC = Filter("RLC", 10, 220e-9, 47e-6)


def main() -> None:
   """Emit one CSV row per design and load, keeping the source tree read-only."""
   writer = csv.writer(sys.stdout, lineterminator="\n")
   writer.writerow(["Design", "Load_ohm", "Gain_1k_dB", "Rise_20k_dB", "Peak_dB", "Peak_Hz", "Corner_max_dB", "Corner_Hz", "Tone_max_W", "Tone_Hz", "Idle_V", "Idle_mW", "At_10V_50k_W", "Target_1k_W", "Target_20k_W", "Corner_target_20k_W"])
   for design in (BASE, RC, RLC):
      samples = design.corners()
      worst = max(sample.peak(OPEN) for sample in samples)
      for load in LOADS:
         gain = design.gain(REFERENCE, load)
         idle, watts = design.idle(load)
         tone = max((design.loss(hz, TEST_INPUT * 10 ** (design.gain(hz, load) / 20)), hz) for hz in ULTRASONIC) if design.resistance else (0.0, "")
         target = math.sqrt({4: 600, 8: 800, OPEN: 0}[load])
         losses = (design.loss(REFERENCE, target), design.loss(20000, target), max(sample.loss(20000, target) for sample in samples)) if target else ("", "", "")
         values = (gain, design.gain(20000, load) - gain, *design.peak(load), *(worst if load == OPEN else ("", "")), *tone, idle, 1000 * watts, design.loss(50000, 10), *losses)
         writer.writerow([design.name, load, *(f"{value:.6f}" if isinstance(value, float) else value for value in values)])


if __name__ == "__main__":
   main()
