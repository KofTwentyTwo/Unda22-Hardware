"""Negative product checks. SPDX-License-Identifier: MIT."""

import csv
import io
import json
import unittest

from contracts import ROOT, alignment, evidence, pins, population, rows, validate_mode, verify_pins
from kit import quantities, variants


class Integration(unittest.TestCase):
   """Exercise real component manifests and rejected alternatives."""

   def test_desktop_evidence(self) -> None:
      """Require eleven reviewed projects and eight assemblies."""
      evidence()

   def test_quantity_columns(self) -> None:
      """Exclude duplicate main fuses, omitted taps and the alternate input gain."""
      records = {r["Part"]: r for r in csv.DictReader(io.StringIO(quantities(variants()).decode()))}
      self.assertEqual(records["SF-2410F1500T-2"]["Desk48-A4"], "1")
      self.assertEqual(records["0454002.MR"]["Standalone-A8"], "0")
      self.assertEqual(records["TNPW080520K0BEEA"]["Rack48-A4"], "2")
      self.assertEqual(records["TNPW080520K0BEEA"]["Rack48-A8"], "0")
      self.assertEqual(records["TPA3255DDVR"]["Power2"], "0")

   def test_polarity(self) -> None:
      """Swap terminals at each end."""
      for card in ("SupplyPort", "AmpInlet", "Desk48", "Rack48", "A48", "Entry48"):
         bank = pins(card)
         bank["J1", 1], bank["J1", 2] = bank["J1", 2], bank["J1", 1]
         with self.assertRaisesRegex(ValueError, "J1"):
            verify_pins(card, bank)

   def test_disabled_blocker(self) -> None:
      """Bypass the reverse FET and related protection."""
      for ref, pin, net in (("Q3", 3, "VIN"), ("F1", 2, "VIN"), ("C4", 2, "RTN"), ("Q2", 1, "REV_G")):
         bank = pins("Entry48")
         bank[ref, pin] = net
         with self.assertRaisesRegex(ValueError, ref):
            verify_pins("Entry48", bank)

   def test_permission_and_fault(self) -> None:
      """Break the permit and brownout paths."""
      for card, ref, pin, new in (("Distribution", "J5", 2, "RET12"), ("AmpPanel", "W1", 3, "AGND"), ("AmpInput", "J5", 2, "LOOP_IN"), ("A48", "U4", 6, "RESET_N")):
         bank = pins(card)
         bank[ref, pin] = new
         with self.assertRaisesRegex(ValueError, ref):
            verify_pins(card, bank)

   def test_alternate_source(self) -> None:
      """Populate conflicting supply combinations."""
      for mode, board, ref in (("Standalone", "Entry48", "J3"), ("Desk48", "Distribution", "J1"), ("Power1", "Distribution", "U1"), ("Standalone", "AmpInlet", "J1")):
         gain = None if mode == "Power1" else "A8"
         selected = population(mode, gain)
         selected[board, ref] = ("FIT", "wrong", "wrong")
         with self.assertRaises(ValueError):
            validate_mode(mode, gain, selected)

   def test_wrong_gain(self) -> None:
      """Mix the two gain populations."""
      parts = population("Rack48", "A4")
      parts["AmpInput", "R12"] = population("Rack48", "A8")["AmpInput", "R12"]
      with self.assertRaisesRegex(ValueError, "Gain"):
         validate_mode("Rack48", "A4", parts)

   def test_legacy_carrier(self) -> None:
      """Move the terminal behind the level control."""
      data = json.loads((ROOT / "mechanical/register.json").read_text())
      data["Amp"]["rotations_deg"]["Entry48"] = 0
      with self.assertRaisesRegex(ValueError, "orientation"):
         alignment(data)

   def test_disconnected_bleed(self) -> None:
      """Distinguish connected, undocked and failed bleeds."""
      results = {r["Function"]: float(r["High"]) for r in rows(ROOT / "simulation/protection.csv")}
      self.assertGreater(results["Undocked_50.4_to_1"], 94)
      self.assertAlmostEqual(results["Undocked_single_open"], 2 * results["Undocked_50.4_to_1"], places=4)
      self.assertGreater(results["OCP_forward_normal"], 17)

   def test_budget(self) -> None:
      """Check the independent DC bridge allowance."""
      data = rows(ROOT / "simulation/bridge.csv")
      self.assertEqual(len(data), 12)
      for r in data:
         self.assertAlmostEqual(float(r["At10A_mV"]), 10 * float(r["Loop_mOhm"]), places=4)
         self.assertLessEqual(float(r["At10A_mV"]), 200)
