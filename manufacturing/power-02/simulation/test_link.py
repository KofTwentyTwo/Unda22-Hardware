"""Guard against lost faults and false optimistic screening. SPDX-License-Identifier: MIT."""

import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from run import SUMMARY, compare, flags, load_results, render, trials


class LinkTests(unittest.TestCase):
   """Use all checked ngspice results and recompute each classification."""

   def setUp(self) -> None:
      """Bind measured columns to current circuit and case fingerprints."""
      self.inputs = trials()
      self.data = load_results()

   def test_coverage(self) -> None:
      """Preserve exposed and internal faults, load profiles and convergence pairs."""
      self.assertEqual(len(self.inputs), 115)
      self.assertEqual({p.node for p in self.inputs.values()}, {"load", "tx", "rx", "sw", "prot", "cut", "ts"})
      self.assertEqual(sum(n.endswith("_fine") for n in self.inputs), 9)
      self.assertEqual(len(self.data["rx_base"]), 51)
      for name, p in self.inputs.items():
         self.assertLessEqual(p.cap + p.cbuf, 32)
         self.assertIn(self.data[name]["endgate"], (0.0, 1.0))
         if p.sine:
            self.assertFalse(p.fault)
            self.assertGreater(self.data[name]["loadlo"] / p.use, p.sine)

   def test_suppression(self) -> None:
      """Omitting D11 conduction or C31 defeats a different screen."""
      self.assertGreater(self.data["rx_no_d11"]["q4hi"], 30)
      self.assertLess(self.data["rx_no_ts"]["tslo"], -6)
      row = self.data["rx_hard"]
      self.assertLess(row["q4hi"], 24)
      self.assertGreater(row["tslo"], -4.61)
      self.assertGreater(row["rxhi"], 24)

   def test_local_energy(self) -> None:
      """Keep source and receiver currents distinct."""
      row = self.data["load_base"]
      self.assertGreater(row["protlo"], 12)
      self.assertLess(row["inpk"], 3)
      self.assertGreater(row["faultpk"], 350)
      self.assertGreater(row["cpeak"], 350)
      self.assertGreater(self.data["load_short_pulse"]["loadhi"], 16)
      self.assertLess(self.data["rx_low"]["l2neg"], -35)

   def test_internal_cut(self) -> None:
      """An internal short upstream of L1 bypasses link protection."""
      row = self.data["sw_inside_fine"]
      self.assertGreater(row["q3hi"], 30)
      self.assertLess(row["tslo"], -6)
      self.assertGreater(self.data["ts_inside"]["q3hi"], 30)
      self.assertGreater(self.data["prot_inside"]["inpk"], 70)
      self.assertLess(self.data["rx_stuck"]["kmlo"], -0.3)
      self.assertGreater(self.data["tx_lag8"]["l1pk"], 20)

   def test_receiver_demand(self) -> None:
      """Catch overcurrent, nuisance trips and rail excursions independently."""
      for name, expected in (("rack_pulse_1100", "TRIP"), ("rack_ramp_3000", "PEAK"), ("lo_bare_7500", "DROOP"), ("hi_bare_7500", "RISE"), ("hi_damped_7500", "RISE"), ("rack_reserve_1400", "unqualified")):
         self.assertIn(expected, flags(self.inputs[name], self.data[name]).split("+"))
      self.assertLess(self.data["lo_bare_7500"]["loadlo"], 11.4)
      self.assertGreater(self.data["hi_bare_7500"]["loadhi"], 12.6)
      self.assertLess(self.data["hi_bare_7500"]["inpk"], 1.6)
      self.assertEqual(self.data["hi_bare_7500"]["endgate"], 1)

   def test_alternative(self) -> None:
      """Separate the hypothetical choke and limited feed from the P2 circuit."""
      self.assertLess(self.data["alt_sw_inside"]["q3hi"], 15)
      self.assertLess(self.data["alt_cut_inside"]["kmlo"], -0.3)
      self.assertLess(self.data["alt_rx_stuck"]["kmlo"], -0.3)
      self.assertGreater(self.data["alt_hi_damped_7500"]["loadhi"], 12.45)
      self.assertTrue(all(p.explore == n.startswith("alt_") for n, p in self.inputs.items()))

   def test_corruption(self) -> None:
      """Do not accept a stale fingerprint, changed screen, missing case or NaN."""
      with TemporaryDirectory() as folder:
         p = Path(folder) / "candidate.csv"
         original = SUMMARY.read_bytes()
         for value in (original.replace(b"unqualified", b"qualified", 1), original.replace(b"rx_base,", b"rx_base,0", 1)):
            p.write_bytes(value)
            with self.assertRaises(ValueError):
               load_results(p)
      row = self.data["sw_inside"]
      with self.assertRaises(ValueError):
         compare("drift", row, {**row, "q3hi": 29.0})
      row["q3hi"] = math.nan
      with self.assertRaises(ValueError):
         render(self.data)
      del self.data["sw_inside"]
      with self.assertRaises(ValueError):
         render(self.data)
