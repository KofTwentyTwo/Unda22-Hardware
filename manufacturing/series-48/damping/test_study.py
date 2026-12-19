"""Check the A48-01 passive model against the archived ngspice results and circuit identities.

SPDX-License-Identifier: MIT
"""

import math
import unittest

from study import BASE, DECK_GRID, OPEN, RC, RLC


class DampingTest(unittest.TestCase):
   """Check baseline parity, power accounting and sensitivity to detuning."""

   def test_bridge(self) -> None:
      """Recreate the deck's AC sampling before increasing frequency resolution."""
      for load, gain, rise, hz in ((4, 20.9706, 0.001, 246), (8, 21.2010, 2.597, 41368), (OPEN, 21.4357, 28.777, 50119)):
         with self.subTest(load=load):
            peak, frequency = BASE.peak(load, DECK_GRID)
            self.assertAlmostEqual(BASE.gain(1000, load), gain, delta=0.0001)
            self.assertAlmostEqual(peak, rise, delta=0.001)
            self.assertAlmostEqual(frequency, hz, delta=0.5)

   def test_carrier(self) -> None:
      """Compare steady-state Fourier RMS to the time-domain 4 ohm deck."""
      self.assertAlmostEqual(BASE.idle(4)[0], 0.532209, delta=0.0001)
      for design in (BASE, RC, RLC):
         volts, watts = design.idle(4)
         refined_volts, refined_watts = design.idle(4, last=199)
         self.assertAlmostEqual(volts, refined_volts, delta=1e-8)
         self.assertAlmostEqual(watts, refined_watts, delta=1e-8)

   def test_power(self) -> None:
      """At series resonance each resistor sees half the differential voltage."""
      hz = 1 / (math.tau * math.sqrt(RLC.inductance * RLC.capacitance))
      self.assertAlmostEqual(RLC.loss(hz, 10), 2 * 5**2 / 10)
      self.assertAlmostEqual(RC.loss(20000, math.sqrt(800)), 23.6572, delta=0.0001)
      self.assertAlmostEqual(RLC.loss(20000, math.sqrt(800)), 3.9370, delta=0.0001)

   def test_open_sweep(self) -> None:
      """Detect changes to both the nominal resonance and corner selection."""
      for design, nominal, worst, count in ((BASE, 28.810, 30.045, 8), (RC, 8.596, 9.913, 32), (RLC, 9.931, 15.805, 64)):
         with self.subTest(branch=design.name):
            samples = design.corners()
            self.assertEqual(len(samples), count)
            self.assertAlmostEqual(design.peak(OPEN)[0], nominal, delta=0.001)
            self.assertAlmostEqual(max(sample.peak(OPEN)[0] for sample in samples), worst, delta=0.001)
