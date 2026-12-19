"""Check a UV restart counterexample without powering hardware. SPDX-License-Identifier: MIT."""

import csv
import math
import unittest
from itertools import product

from monitor import NOMINAL, ROOT
from retry import CORNERS, HEADER, LIMIT, LOAD, Fault, screen, summary, sweep


def integrate(fault: Fault) -> tuple[float, float, float]:
   """Independently step the capacitor, ramp loss and filter over 40 attempts."""
   monitor = 0.0
   start = 0.0
   first_heat = first_peak = 0.0
   steps = 4000
   for cycle in range(40):
      stop = fault.ohms * (fault.limit - fault.capacitance * fault.slew)
      dt = (stop - start) / fault.slew / steps
      heat = 0.0
      fraction = -math.expm1(-dt / NOMINAL.tau)
      for n in range(steps):
         out = start + (n + 0.5) * dt * fault.slew
         amps = fault.capacitance * fault.slew + out / fault.ohms
         heat += amps * (fault.vin - out) * dt
         monitor += (amps * NOMINAL.slope / (1 + NOMINAL.ratio) - monitor) * fraction
      if not cycle:
         first_heat, first_peak = heat, monitor
      peak = monitor
      monitor *= math.exp(-fault.wait / NOMINAL.tau)
      start = stop * math.exp(-fault.wait / (fault.ohms * fault.capacitance))
   return first_heat, first_peak, peak


class RetryTests(unittest.TestCase):
   """Require both the missed latch and heat penalty to stay visible."""

   def test_recovery(self) -> None:
      """Check the exact nominal 3 Ω witness against numerical integration."""
      s = screen(Fault(3, 10))
      self.assertAlmostEqual(s.fault.out, 26.44615, places=4)
      self.assertAlmostEqual(s.first_s, 0.02946857, places=7)
      self.assertAlmostEqual(s.first_j, 5.00043, places=5)
      self.assertAlmostEqual(s.mean_w, 81.35317, places=4)
      self.assertAlmostEqual(s.periodic_v, 0.485409, places=6)
      self.assertGreater(s.fault.residual, 0)
      for actual, expected in zip(integrate(s.fault), (s.first_j, s.initial_v, s.periodic_v), strict=True):
         self.assertAlmostEqual(actual, expected, places=6)

   def test_envelope(self) -> None:
      """Keep every tested limiter below the prompt threshold and RC pickup."""
      results = [r for ohms, limit in product(LOAD, LIMIT) for r in sweep(ohms, limit)]
      self.assertEqual(len(results) * len(CORNERS), 48384)
      self.assertGreater(min(r.min_margin_v for r in results), 0)
      self.assertLess(min(r.min_margin_v for r in results), 0.013)
      self.assertGreater(max(r.first_j for r in results), 13)
      self.assertGreater(max(r.mean_w for r in results), 190)
      self.assertLess(max(r.fault.limit * 0.00204 for r in results), 0.030)
      self.assertLess(max(r.fault.out for r in results), 39.97)
      self.assertGreater(min(r.fault.vin for r in results), 44.624)

   def test_short(self) -> None:
      """Keep a prescribed hard-short pulse separate from the capacitor ramps."""
      s = screen(Fault(0, 10, dwell=0.001))
      self.assertAlmostEqual(s.first_j, 0.4704)
      self.assertAlmostEqual(s.period_s, 0.033)
      self.assertGreater(s.min_margin_v, 1)
      with self.assertRaises(ValueError):
         screen(Fault(0, 10))
      with self.assertRaises(ValueError):
         screen(Fault(3, 17))

   def test_record(self) -> None:
      """Require the evidence to reproduce including all selected extrema."""
      with (ROOT / "retry.csv").open(encoding="utf-8", newline="") as stream:
         report = list(csv.reader(stream))
      self.assertEqual(report[0], HEADER.split())
      self.assertEqual(report[1:], [[f"{x:.7f}" if isinstance(x, float) else str(x) for x in row] for row in summary()])
