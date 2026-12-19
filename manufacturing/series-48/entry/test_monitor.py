"""Guard Entry48 pickup, latch, ramp and pin assignments. SPDX-License-Identifier: MIT."""

import csv
import math
import re
import unittest
from dataclasses import astuple
from itertools import product

from monitor import CASES, COMP_MAX, EARLY, FAULT_LOADS, LATE, ROOT, Corner


def rows(filename: str) -> list[dict[str, str]]:
   """Read a frozen report without importing CAD tools."""
   with (ROOT / filename).open(encoding="utf-8", newline="") as stream:
      return list(csv.DictReader(stream))


class MonitorTests(unittest.TestCase):
   """Check the independent trip command and retain the adverse audio case."""

   def test_node_roles(self) -> None:
      """Trace each active pin and positive-feedback path to IPC-D-356."""
      paths = {
         "U3": "CURRENT RTN MON5 SENSE BUS48",
         "U4": "TRIP RTN AVERAGE REF REF MON5",
         "U5": "MON5 RTN RTN",
         "Q4": "KILL RTN UV",
         "R5": "MON5 ENABLE",
         "R9": "CURRENT AVERAGE",
         "R10": "TRIP AVERAGE",
         "R11": "VIN MON5",
         "R12": "TRIP KILL",
         "R13": "KILL RTN",
         "C7": "AVERAGE RTN",
         "U1": "VIN UV OV RTN RTN ENABLE FAULT_N BUS48 SENSE GATE",
         "RS1": "SENSE BUS48",
      }
      ipc = (ROOT / "Entry48/checks/Entry48.d356").read_text(encoding="ascii")
      pins = {(ref, int(n)): net for net, ref, n in re.findall(r"^327/(\w+) +([A-Z]+\d+) +-([0-9]+) ", ipc, re.M) if ref in paths}
      expected = {(ref, n): net for ref, names in paths.items() for n, net in enumerate(names.split(), 1)}
      self.assertEqual(pins, expected)

   def test_population(self) -> None:
      """Reject incorrect INA pin variant, comparator, RC network or UV values."""
      parts = {row["Reference"]: row["MPN"] for row in rows("Entry48/BOM.csv")}
      expected = {
         "R1": "RT0805BRD0740K2L",
         "R2": "RT0805BRD07499RL",
         "R9": "RT0805BRD0744K2L",
         "R10": "RT0805BRD07100KL",
         "R11": "RC2512FK-0710KL",
         "C7": "C1206C225K5RACTU",
         "Q4": "2N7002P,215",
         "U3": "INA293B3IDBVR",
         "U4": "TLV3012BIDBVR",
         "U5": "LM4040A50IDBZR",
      }
      self.assertEqual({key: parts[key] for key in expected}, expected)

   def test_extremes(self) -> None:
      """Check all 128 combinations against the screens including bias reserve."""
      for params in product(*zip(astuple(EARLY), astuple(LATE), strict=True)):
         c = Corner(*params)
         self.assertGreaterEqual(c.pickup, EARLY.pickup)
         self.assertLessEqual(c.pickup, LATE.pickup)
         self.assertLess(c.pickup + 0.020, 10)
         self.assertGreater(c.held, COMP_MAX)
         self.assertLess(c.opening(15), 0.100)
         self.assertLess(c.opening(10), 0.350)
         self.assertGreater(c.pickup, 5 + (16.25 - 5) * -math.expm1(-0.010 / c.tau))

   def test_closed_loop(self) -> None:
      """Compare every DC simulation with the RC prediction and require a hold."""
      cases = rows("disconnect.csv")
      self.assertEqual(len(cases), len(FAULT_LOADS) * len(CASES))
      for row, (corner, amps) in zip(cases, product(CASES, FAULT_LOADS), strict=True):
         self.assertEqual(row["Corner"], corner)
         self.assertAlmostEqual(float(row["Step_A"]), amps, places=6)
         self.assertAlmostEqual(float(row["Simulated_s"]), CASES[corner].opening(amps), delta=20e-6)
         self.assertGreater(float(row["Held_V"]), COMP_MAX)
         self.assertLess(float(row["UV_V"]), 0.1)
         self.assertEqual(float(row["Residual_A"]), 0)

   def test_rack(self) -> None:
      """Keep an adverse early trip, nominal near-trip and derated case visible."""
      results = {(row["W_per_channel"], row["Corner"]): float(row["Margin_V"]) for row in rows("waveform.csv")}
      for corner in CASES:
         self.assertGreater(results["85", corner], 0.30)
         self.assertGreater(results["100", corner], 0.19)
      self.assertLess(results["150", "early"], 0)
      self.assertLess(abs(results["150", "nominal"]), 0.01)
      self.assertGreater(results["150", "late"], 0.10)
