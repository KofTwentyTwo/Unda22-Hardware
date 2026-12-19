"""Bound hypothetical Entry48 UV retries with a charged bank and a powered monitor.

All internal quantities are SI. This is a fault witness, without a controller
or adapter macro-model or a MOSFET temperature model. SPDX-License-Identifier: MIT
"""

import math
from collections.abc import Iterator
from dataclasses import astuple, dataclass
from itertools import product

from monitor import EARLY, LATE, NOMINAL, Corner, save

VIN = (45.0, 47.04, 50.4)
CAP = (1056e-6, 1320e-6, 1705.58e-6)
SLEW = (20e-6 / (39e-9 * 1.05), 35e-6 / 39e-9, 60e-6 / (39e-9 * 0.95))
WAIT = (22e-3, 32e-3, 45e-3)
SHORT_DWELL = (50e-6, 1e-3, 10e-3)
LOAD = (3.0, 0.3, 0.0)
LIMIT = (10.0, 12.5)
CORNERS = tuple(Corner(*p) for p in product(*zip(astuple(EARLY), astuple(LATE), strict=True)))
FORWARD_MIN = 0.030 / 0.00204


@dataclass(frozen=True)
class Fault:
   """Use a finite resistance ramp or a prescribed bolted-short current pulse."""

   ohms: float
   limit: float
   vin: float = VIN[1]
   wait: float = WAIT[1]
   capacitance: float = CAP[1]
   slew: float = SLEW[1]
   dwell: float = 0

   @property
   def out(self) -> float:
      """Return bank voltage at the assumed source collapse."""
      return self.ohms * (self.limit - self.capacitance * self.slew)

   @property
   def residual(self) -> float:
      """Account for finite bank discharge during the UV recovery wait."""
      return self.out * math.exp(-self.wait / (self.ohms * self.capacitance)) if self.ohms else 0

   def pulse(self, start: float) -> tuple[float, float, float]:
      """Integrate pass loss from the specified starting voltage to collapse."""
      if not self.ohms:
         power = self.vin * self.limit
         return self.dwell, power * self.dwell, power
      stop = self.out
      time = (stop - start) / self.slew
      bank = self.capacitance * (self.vin * (stop - start) - (stop**2 - start**2) / 2)
      load = (self.vin * (stop**2 - start**2) / 2 - (stop**3 - start**3) / 3) / (self.slew * self.ohms)
      crest = max(start, min(stop, (self.vin - self.ohms * self.capacitance * self.slew) / 2))
      power = (self.vin - crest) * (self.capacitance * self.slew + crest / self.ohms)
      return time, bank + load, power

   def peaks(self, c: Corner) -> tuple[float, float]:
      """Solve the driven first-order RC exactly at first and periodic pulse ends."""
      scale = 1 + c.ratio
      idle = (max(0, c.offset) + c.low * c.ratio) / scale
      final = (self.limit * c.slope + c.offset + c.low * c.ratio) / scale
      gradient = self.slew * c.slope / (self.ohms * scale) if self.ohms else 0

      def response(duration: float) -> float:
         """Find peak above the idle bias for a pulse starting at idle."""
         decay = math.exp(-duration / c.tau)
         return (final - idle - gradient * c.tau) * -math.expm1(-duration / c.tau) + gradient * duration * decay

      first = self.out / self.slew if self.ohms else self.dwell
      repeat = first - self.residual / self.slew
      steady = response(repeat) / -math.expm1(-(repeat + self.wait) / c.tau)
      return idle + response(first), idle + steady


@dataclass(frozen=True)
class Screen:
   """Retain first-attempt and repetitive stresses separately."""

   fault: Fault
   first_s: float
   first_j: float
   peak_w: float
   period_s: float
   repeat_j: float
   mean_w: float
   initial_v: float
   periodic_v: float
   min_margin_v: float

   def row(self, label: str, count: int) -> list:
      """Export the stimulus with each summary extreme to permit independent replay."""
      f = self.fault
      return [
         label,
         count,
         f.ohms,
         f.limit,
         f.vin,
         f.wait * 1e3,
         f.capacitance * 1e6,
         f.slew,
         f.out,
         f.residual,
         self.first_s * 1e3,
         self.first_j,
         self.peak_w,
         self.period_s * 1e3,
         self.repeat_j,
         self.mean_w,
         self.initial_v,
         self.periodic_v,
         self.min_margin_v,
         "RETRY_POSSIBLE" if self.min_margin_v > 0 else "CHECK_LATCH",
      ]


def screen(f: Fault) -> Screen:
   """Screen only subsystems where UV may precede either current threshold."""
   if not (0 < f.limit < FORWARD_MIN and f.ohms >= 0 and f.wait > 0 and f.vin > f.out >= 0):
      raise ValueError("Outside sub-breaker collapse model")
   if (f.ohms == 0) != (f.dwell > 0) or (f.ohms and not f.out):
      raise ValueError("Specify a rectangular dwell only for a bolted short")
   first, energy, peak = f.pulse(0)
   repeat, heat, _ = f.pulse(f.residual)
   period = repeat + f.wait
   margin = min(c.threshold - max(f.peaks(c)) for c in CORNERS)
   return Screen(f, first, energy, peak, period, heat, heat / period, *f.peaks(NOMINAL), margin)


def sweep(ohms: float, limit: float) -> Iterator[Screen]:
   """Treat the collapse point and immediate input recovery as hypotheses."""
   for vin, wait in product(VIN, WAIT):
      if ohms:
         for cap, slew in product(CAP, SLEW):
            yield screen(Fault(ohms, limit, vin, wait, cap, slew))
      else:
         for dwell in SHORT_DWELL:
            yield screen(Fault(ohms, limit, vin, wait, dwell=dwell))


def summary() -> list[list]:
   """Keep nominal rows and extrema from every resistance and clamp group."""
   rows = []
   for ohms, limit in product(LOAD, LIMIT):
      results = list(sweep(ohms, limit))
      for label, result in (
         ("Reference", results[len(results) // 2]),
         ("MaxFirstEnergy", max(results, key=lambda s: s.first_j)),
         ("MaxMeanHeat", max(results, key=lambda s: s.mean_w)),
         ("MinTripMargin", min(results, key=lambda s: s.min_margin_v)),
      ):
         rows.append(result.row(label, len(results)))
   return rows


HEADER = "Selection Cases Ohm Clamp_A Vin_V Wait_ms Bank_uF Slew_V_s Collapse_V Restart_V First_ms First_J Peak_W Period_ms Repeat_J Mean_W FirstAverage_V PeriodicAverage_V MinMargin_V Finding"


if __name__ == "__main__":
   save("retry", HEADER, summary())
