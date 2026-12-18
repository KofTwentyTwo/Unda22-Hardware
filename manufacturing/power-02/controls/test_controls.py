"""Check P2 allocations, failed alternatives and lockout traces. SPDX-License-Identifier: MIT."""

import csv
import json
import unittest
from itertools import product
from math import exp
from pathlib import Path

from sequencer import Cycle, Pins
from study import AMP, AUX, C0G, CEILING, GENERAL, RAMPED, TOTAL, TRIP, bootstrap, drive, key, power, threshold

P2 = Path(__file__).resolve().parents[1]
READY = Pins(boot=True)
PRESSED = Pins(boot=True, released=False)


class Budgets(unittest.TestCase):
   """Keep the J7 limit and the two detector boundaries distinct."""

   def test_settings(self) -> None:
      """Tie the selected detector parts to the P2 BOM and shared branch."""
      system = json.loads((P2.parents[1] / "hardware/system.json").read_text(encoding="utf8"))
      self.assertEqual(system["modules"]["Amp"], [2, "J7", 1000 * TOTAL])
      self.assertFalse(system["distribution"]["shared_power_authorized"])
      with (P2 / "circuit/BOM.csv").open(encoding="utf8", newline="") as source:
         parts = {ref: row["MPN"] for row in csv.DictReader(source) for ref in row["Refs"].split()}
      self.assertEqual(parts["R1"], "WSK2512R0100BEA")
      self.assertEqual(parts["R2"], "TNPW080520K0BEEA")
      self.assertEqual(parts["R24"], "TNPW0805866RBEEA")
      self.assertEqual(parts["U2"], "INA301A3IDGKR")
      self.assertEqual(parts["R32"], "CRCW2512200RFKEG")
      self.assertEqual(parts["R38"], parts["R32"])
      self.assertEqual(parts["C31"], parts["C26"])

   def test_trip(self) -> None:
      """Check conservative simulation endpoints and reject drift or a stale BOM."""
      self.assertAlmostEqual(TRIP, 1.10 * TOTAL)
      self.assertGreater(threshold(-1), 1.605)
      self.assertLess(threshold(1), 1.735)
      self.assertGreater(threshold(1, limit=21000) + AUX, TRIP)
      for shift in (0.01, 0.055):
         self.assertLess(threshold(-1, shift=shift), TOTAL)
         self.assertGreater(threshold(1, shift=shift) + AUX, TRIP)
      self.assertLess(threshold(-1, error=210e-6), TOTAL)
      with self.assertRaises(ValueError):
         threshold(0)

   def test_power(self) -> None:
      """Reject concurrent full loading and capacitive ramp at the allocation."""
      e = power()
      self.assertAlmostEqual(AMP + AUX, TOTAL)
      self.assertLess(e["V5_running_held_key_A"], 0.007)
      self.assertLess(e["R17_A"], 0.003)
      self.assertLess(e["R34_R35_A"], 0.0015)
      self.assertGreater(e["aux_input_resistors_cold_A"], AUX)
      self.assertLess(e["driver_feed_short_W_each"], 1)
      self.assertGreater(2 * e["driver_feed_short_W_each"], 0.75)
      self.assertLess(RAMPED, CEILING)
      self.assertAlmostEqual(RAMPED * 1e6, 85.515405)
      self.assertLess(e["muted_ramp_ceiling_A"], TOTAL)
      self.assertGreater(AMP + AUX + CEILING * e["fast_ramp_V_per_s"], TRIP)
      self.assertGreater(e["slow_gate_600nC_ms"], 45)
      self.assertLess(max(e["PROT_decay_s"], e["SW_isolated_decay_s"], e["LOAD_decay_s"]), 1.1)

   def test_start_and_collapse(self) -> None:
      """Keep the 10 V gate assumption and regulator headroom visible."""
      v = drive()
      self.assertLess(v["V5_release_max_V"], 4.85)
      self.assertGreater(v["V5_fall_min_V"], 2.7)
      self.assertLess(v["VDRV_release_max_V"], v["VDRV_min_V"])
      self.assertLess(v["VDRV_min_V"], 10)
      self.assertGreater(v["VDRV_fall_min_V"], 7.5)
      self.assertGreater(v["U9_min_input_V"], v["VDRV_max_V"] + 0.5)
      self.assertGreater(v["U3_min_input_V"], 6.5)
      self.assertGreater(v["EN_high_min_V"], 1.05)
      self.assertLess(v["EN_low_max_V"], 0.41)
      self.assertGreater(v["FAST_IN_high_min_V"], 2.2)
      self.assertLess(v["FAST_IN_low_max_V"], 1.3)
      self.assertLess(v["FAST_IN_2V_collapse_V"], 1.3)
      self.assertEqual(bootstrap(0), 14)
      self.assertLess(bootstrap(-4.6), 15)
      self.assertGreater(bootstrap(-6), 15)


def started(delay_ms: int = 12) -> Cycle:
   """Apply a complete deliberate press and release in a fresh supervised cycle."""
   cycle = Cycle(verified=True, delay_ms=delay_ms)
   cycle.sample(8, READY)
   cycle.sample(1600, PRESSED)
   cycle.sample(1900, READY)
   return cycle


class Lockout(unittest.TestCase):
   """Distinguish local logic from the independent lockout requirement."""

   def test_key(self) -> None:
      """Bound arbitrary 5 ms bounce by an uninterrupted opposite drive."""
      e = key()
      self.assertLess(e["key_rise_5ms_max_V"], 2.31)
      self.assertGreater(e["key_fall_5ms_min_V"], 1.99)
      self.assertLess(max(e["key_rise_max_ms"], e["key_fall_max_ms"]), 180)
      self.assertLess(e["BOOT_earliest_ms"], 5)
      decay = exp(-1 / (22 * (1 - GENERAL) * (1 - C0G)))
      leakage = 2e-6 * 220000 * (1 + GENERAL)
      for levels in product((0.0, 5.15), repeat=5):
         rising, falling = 0.33 + leakage, 4 - leakage
         for value in levels:
            rising = rising * decay + (value + leakage) * (1 - decay)
            falling = falling * decay + (value - leakage) * (1 - decay)
            self.assertLess(rising, 2.31)
            self.assertGreater(falling, 1.99)

   def test_held(self) -> None:
      """Reject a held S1 at BOOT even after a later key cycle."""
      c = Cycle(verified=True)
      c.sample(0, Pins(released=False))
      c.sample(8, PRESSED)
      for ms, pins in ((2000, READY), (2400, PRESSED), (2700, READY)):
         c.sample(ms, pins)
         self.assertFalse(c.fast)
      self.assertTrue(c.blocked)

   def test_early_press(self) -> None:
      """Expose local acceptance if KEY_CLK still reads released at BOOT."""
      c = Cycle(verified=True)
      c.sample(0, Pins(raw_closed=True))
      c.sample(8, Pins(boot=True, raw_closed=True))
      c.sample(35, PRESSED)
      c.sample(335, READY)
      self.assertTrue(c.fast)
      self.assertTrue(c.blocked)

   def test_delay(self) -> None:
      """Check both delay extremes and the intervening fast-only interval."""
      for delay in (12, 28):
         c = started(delay)
         c.sample(1900 + delay - 0.001, READY)
         self.assertTrue(c.fast)
         self.assertFalse(c.enable)
         c.sample(1900 + delay, READY)
         self.assertTrue(c.enable)
         self.assertFalse(c.blocked)

   def test_brief_request(self) -> None:
      """A short filtered press can command Q3 and Q4 before U10 release."""
      c = Cycle(verified=True)
      c.sample(8, READY)
      c.sample(1600, PRESSED)
      c.sample(1650, READY)
      self.assertTrue(c.fast and c.blocked)
      c.sample(1651, Pins(boot=True, safe=False))
      c.sample(1700, READY)
      self.assertFalse(c.enable or c.fast)

   def test_fault(self) -> None:
      """A recognized fault before, during or after ramp must dominate release."""
      for ms in (1900, 1900.001, 1912, 2000):
         c = started()
         c.sample(ms, Pins(boot=True, safe=False))
         for i, pins in enumerate((READY, PRESSED, READY)):
            c.sample(ms + 250 * (i + 1), pins)
            self.assertFalse(c.fast or c.enable or c.arm)
            self.assertTrue(c.blocked)

   def test_brownout(self) -> None:
      """A new POR can rearm U4 but cannot grant a new fixture authorization."""
      for held in (True, False):
         c = started()
         c.sample(2000, Pins(safe=False))
         c.sample(2500, Pins(released=not held))
         c.sample(2508, Pins(boot=True, released=not held))
         c.sample(4500, PRESSED)
         c.sample(4800, READY)
         self.assertEqual(c.fast, not held)
         self.assertTrue(c.blocked)
      self.assertTrue(Cycle().blocked)
