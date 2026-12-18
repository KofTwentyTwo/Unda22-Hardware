"""Check P2 energy limits with synthetic loads. SPDX-License-Identifier: MIT."""

import math
import unittest
from pathlib import Path
from struct import pack

import demand


class DemandTests(unittest.TestCase):
   """Keep source, local bus, audio and failure cases distinct."""

   def test_separate_limits(self) -> None:
      """Keep charge within the muted budget and source overhead outside the useful allocation."""
      self.assertAlmostEqual(demand.X4_LIMIT_A + 0.020, 1.600)
      self.assertLess(demand.study()["charge_current_mA"], 1000 * demand.X4_MUTED_A)
      self.assertAlmostEqual(demand.study()["exposed_total_mJ"], 2.48004)
      self.assertLess(demand.study()["exposed_window_mJ"], 0.37)
      self.assertGreater(demand.study()["peak_without_buffer_A"], demand.X4_LIMIT_A)

   def test_two_channels(self) -> None:
      """Show which of supply power and output voltage first limits a sine."""
      self.assertAlmostEqual(demand.channel_w(4), 6.1479)
      self.assertLess(demand.channel_w(4, demand.X4_LIMIT_A), 7)
      self.assertAlmostEqual(math.sqrt(2 * 8 * demand.channel_w(8)), 8.55)
      self.assertEqual(demand.channel_w(8), demand.channel_w(8, demand.X4_LIMIT_A))
      self.assertAlmostEqual(demand.study()["low_line_loss_W"] + 2 * demand.channel_w(4), 16.1)
      self.assertLess(demand.study()["minimum_charger_efficiency_12W"], demand.CHARGER)

   def test_bass_integral(self) -> None:
      """Compare the closed form against numerical integration over one power period."""
      count = 50000
      dt = 0.025 / count
      loads = (24 * math.sin(2 * math.pi * 20 * i * dt) ** 2 / 0.88 for i in range(count))
      excess = sum(max(0, watts - demand.SUPPLY_W) * dt for watts in loads)
      self.assertAlmostEqual(demand.tone_j(6, 20), excess, places=8)
      self.assertGreater(excess, demand.USABLE_J)
      self.assertLess(demand.tone_j(6, 40) + demand.RAMP_J, demand.USABLE_J)
      self.assertLess(demand.tone_j(5, 20) + demand.RAMP_J, demand.USABLE_J)

   def test_tone_edges(self) -> None:
      """No reservoir can compensate for a sustained average power shortfall."""
      self.assertEqual(demand.tone_j(3, 20), 0)
      self.assertEqual(demand.tone_j(6.2, 1000), math.inf)
      self.assertAlmostEqual(demand.tone_j(6, 20), 50 * demand.tone_j(6, 1000))

   def test_ramp_and_recovery(self) -> None:
      """Check energy conservation during turn-on, recovery and sudden removal."""
      results = demand.study()
      self.assertAlmostEqual(results["peak_deficit_mJ"] + results["ramp_mJ"], results["peak_delayed_mJ"])
      self.assertAlmostEqual(results["recovery_silent_ms"] * demand.SUPPLY_W, results["peak_deficit_mJ"])
      self.assertGreater(results["recovery_12W_average_ms"], 180)
      self.assertLess(results["turn_down_lossless_mJ"], results["turn_down_headroom_mJ"])

   def test_charge_and_cut(self) -> None:
      """Check maximum fault charge separately from minimum mute time."""
      results = demand.study()
      self.assertAlmostEqual(results["charge_s"], 18.9)
      self.assertAlmostEqual(results["fault_energy_J"], 1.089)
      self.assertGreater(results["bypassed_charger_J"], results["fault_energy_J"])
      self.assertAlmostEqual(results["mute_reserve_ms"], 1.2738)
      self.assertAlmostEqual(11 * math.exp(-results["bleed_100ohm_to_0.5V_s"] / 1.8), 0.5)

   def test_stereo_bursts(self) -> None:
      """Preserve channel balance and allow recovery between separated bursts."""
      high = pack("<ii", -100, 100)
      low = pack("<ii", 0, 0)
      mean, peak, debt = demand.music(high * 3 + low * 10 + high)
      self.assertAlmostEqual(mean, 24 * 4 / 14)
      self.assertAlmostEqual(peak, 24)
      self.assertAlmostEqual(debt, 3 * (24 / 0.88 - demand.SUPPLY_W) / 44100)
      self.assertAlmostEqual(demand.music(pack("<ii", 100, -50))[1], 15)

   def test_unusable_audio(self) -> None:
      """Refuse empty, partial and silent frames."""
      for pcm in (b"", bytes(7), bytes(8)):
         with self.assertRaises(ValueError):
            demand.music(pcm)

   def test_review_table(self) -> None:
      """Require the published sensitivity table to follow the calculation."""
      self.assertIn(demand.tone_table(), Path(__file__).with_name("README.md").read_text(encoding="utf-8"))
