"""Verify the POWER-02 choke selection and fault screens. SPDX-License-Identifier: MIT."""

import csv
import math
import unittest
from pathlib import Path

import chokes


class ChokeTests(unittest.TestCase):
   """Catch suffix swaps, stale tables and overconfident transient claims."""

   def test_two_distinct_windings(self) -> None:
      """Lock the order, package suffix and direction of each part."""
      source, receiver = chokes.parts()
      for part, identity in ((source, ("L1", "7443640680B", "Power", "SW_OUT", "TX")), (receiver, ("L2", "7443640680", "Amp", "RX", "LOAD"))):
         self.assertEqual(tuple(part[key] for key in ("Refs", "MPN", "Module", "Pin1", "Pin2")), identity)
         self.assertEqual((part["Quantity"], part["Pin3"]), ("1", "Isolated support"))
         self.assertTrue(part["Source"].endswith("/" + part["MPN"] + ".pdf"))
      self.assertAlmostEqual(chokes.upper_uh(source), 8.16)
      self.assertAlmostEqual(chokes.upper_uh(receiver), 7.82)
      self.assertAlmostEqual(chokes.FLOOR_UH, 6.8 * 0.8 * 0.9)
      self.assertAlmostEqual(chokes.SEVERE_UH, 6.8 * 0.8 * 0.7)

   def test_circuit_bom(self) -> None:
      """Reconcile each selected winding to the orderable circuit row."""
      with (Path(__file__).resolve().parents[1] / "circuit" / "BOM.csv").open(encoding="utf-8", newline="") as data:
         windings = [row for row in csv.DictReader(data) if row["Refs"].startswith("L")]
      self.assertEqual(len(windings), 2)
      for part in chokes.parts():
         row = next(item for item in windings if item["Refs"] == part["Refs"])
         for key in ("MPN", "Quantity", "Manufacturer", "Source"):
            self.assertEqual(row[key], part[key])

   def test_copper_budget(self) -> None:
      """Check the individual hot allocations as well as the loop sum."""
      source, receiver = chokes.parts()
      self.assertAlmostEqual(chokes.winding_mohm(source, 20), 0.97)
      self.assertAlmostEqual(chokes.winding_mohm(receiver, 20), 2.64)
      self.assertLess(chokes.winding_mohm(source, 125), 1.4)
      self.assertLess(chokes.winding_mohm(receiver, 125), 3.8)
      self.assertAlmostEqual(sum(chokes.winding_mohm(part, 85) for part in (source, receiver)), 4.5321745)

   def test_quarter_cycle(self) -> None:
      """At zero resistance all initial capacitor energy reaches L at a quarter cycle."""
      peak, time_us = chokes.first_peak(6.8, 0)
      self.assertAlmostEqual(6.8 * peak**2, 32 * 12.45**2)
      self.assertAlmostEqual(time_us, math.pi * math.sqrt(6.8 * 32) / 2)

   def test_receiver_risk(self) -> None:
      """Keep the thermal rating conflict and the failed low-inductance control visible."""
      receiver = chokes.parts()[1]
      peak, time_us = chokes.first_peak(chokes.FLOOR_UH, 30)
      self.assertAlmostEqual(peak, 30.011172, places=5)
      self.assertAlmostEqual(time_us, 19.195453, places=5)
      self.assertGreater(peak, float(receiver["IR50K_A"]))
      bound, ceiling = chokes.lossless_limit(chokes.FLOOR_UH, 7.82)
      self.assertLess(bound, 35)
      self.assertGreater(ceiling, 32)
      bound, ceiling = chokes.lossless_limit(chokes.SEVERE_UH, 7.82)
      self.assertGreater(bound, 35)
      self.assertLess(ceiling, 32)
      self.assertAlmostEqual(ceiling * 12.45**2 + 7.82 * 1.6**2, 3.808 * 35**2)

   def test_review_tables(self) -> None:
      """Fail when an input changes without a new review of the numbers."""
      notes = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
      self.assertIn(chokes.report(), notes)
