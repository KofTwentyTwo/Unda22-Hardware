"""Negative product checks. SPDX-License-Identifier: MIT."""

import csv
import io
import json
import unittest

from contracts import ROOT, alignment, evidence, pins, population, rows, validate_mode, verify_pins
from kit import quantities, variants
from netread import ipc_readback


class Integration(unittest.TestCase):
   """Exercise real component manifests and rejected alternatives."""

   def test_desktop_evidence(self) -> None:
      """Require eleven reviewed projects and eleven assemblies."""
      evidence()

   def test_quantity_columns(self) -> None:
      """Exclude duplicate main fuses, omitted taps and the alternate input gain."""
      records = {r["Part"]: r for r in csv.DictReader(io.StringIO(quantities(variants()).decode()))}
      self.assertEqual(records["SF-2410F1500T-2"]["Desk48-A4"], "1")
      self.assertEqual(records["0454002.MR"]["Standalone-A8"], "0")
      self.assertEqual(records["TNPW080520K0BEEA"]["Rack48-A4"], "2")
      self.assertEqual(records["TNPW080530K1BEEA"]["Rack48-A4L"], "2")
      self.assertEqual(records["TNPW080515K4BEEA"]["Rack48-A4L"], "0")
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

   def test_overload_and_monitor_paths(self) -> None:
      """Reject a swapped shunt, bypassed shutdown and open local DC protection."""
      for board, ref, pin, bad in (("Entry48", "U3", 4, "BUS48"), ("Entry48", "Q4", 3, "RTN"), ("Entry48", "R10", 1, "MON5"), ("A48", "U5", 1, "FAULT_N"), ("A48", "U9", 3, "V3"), ("A48", "R5", 1, "RUN_H")):
         bank = pins(board)
         bank[ref, pin] = bad
         with self.assertRaisesRegex(ValueError, ref):
            verify_pins(board, bank)

   def test_parts_and_calibration(self) -> None:
      """Reject gain drift, monitor substitutions and the wrong trim population."""
      for mode, board, ref in (("Power1", "Distribution", "R65"), ("Power2", "Distribution", "R70"), ("Power2", "Entry48", "R9"), ("Standalone", "AmpInput", "R12")):
         gain = "A4L" if mode == "Standalone" else None
         bill = population(mode, gain)
         bill[board, ref] = ("FIT", "sample", "wrong")
         with self.assertRaises(ValueError):
            validate_mode(mode, gain, bill)

   def test_inlet_register(self) -> None:
      """A 48 V fixture may not invade the adjacent outlet or the free lead zone."""
      for key in ("width", "stand_off", "holes", "coupon"):
         data = json.loads((ROOT / "mechanical/register.json").read_text(encoding="utf8"))
         data["Inlet48"][key] = {"width": 28, "stand_off": 20, "holes": [[0, 11.5], [0, -11.5]], "coupon": 3}[key]
         with self.assertRaisesRegex(ValueError, "Inlet"):
            alignment(data)

   def test_stress_envelope(self) -> None:
      """A good 1 kHz rail must not conceal the same build's bass or low-line failure."""
      data = rows(ROOT / "simulation/envelope.csv")
      cases = {(r["Case"], int(r["W_ch"]), int(r["Hz"])): r for r in data}
      self.assertEqual(len(cases), 96)
      self.assertEqual(len(data), len(cases))
      for hz in (20, 40, 80, 200, 1000, 5000, 10000, 20000):
         self.assertEqual(cases["Rack", 100, hz]["Screen"], "IN_WINDOW")
         self.assertAlmostEqual(float(cases["Rack", 100, hz]["BankRMS_A"]) / 4, float(cases["Rack", 100, hz]["EqualShare_A"]), places=5)
      self.assertEqual(cases["Rack", 150, 20]["Screen"], "OUTSIDE_MODEL")
      self.assertEqual(cases["Rack", 150, 20]["RailMin_V"], "")
      self.assertEqual(cases["Rack", 150, 1000]["Screen"], "IN_WINDOW")
      self.assertEqual(cases["LowLine", 100, 20]["Screen"], "BELOW_45V")
      self.assertGreater(float(cases["Pulse", 150, 20]["BrickPeak_A"]), 16)

   def test_capacitor_tradeoffs(self) -> None:
      """Require both the initial crest and repeated case, plus the opposite tolerance at startup."""
      bass = rows(ROOT / "simulation/bass.csv")
      cases = {(int(r["Nominal_uF"]), float(r["Limit_A"]), int(r["Hz"]), r["Window"]): r for r in bass}
      self.assertEqual(len(cases), 120)
      self.assertEqual(len(bass), len(cases))
      for phase in ("First", "Repeated"):
         for amps, failed, within in ((10, 33000, 40000), (12.5, 22000, 27000)):
            self.assertLess(float(cases[failed, amps, 20, phase]["RailMin_V"]), 45)
            self.assertGreater(float(cases[within, amps, 20, phase]["RailMin_V"]), 45)
      table = {int(r["Nominal_uF"]): r for r in rows(ROOT / "simulation/startup.csv")}
      self.assertEqual(len(table), 10)
      for cap, r in table.items():
         self.assertAlmostEqual(float(r["MinBank_uF"]), cap * 0.8)
         self.assertAlmostEqual(float(r["Stored_J"]), 0.5 * (cap * 1.2 + 121.58) * 1e-6 * 50.4**2, places=5)
      self.assertGreater(float(table[27000]["FastRampDemand_A"]), 54)
      self.assertGreater(float(table[27000]["Unplugged_to_1V_s"]), 1900)
      values = {r["Function"]: float(r["High"]) for r in rows(ROOT / "simulation/protection.csv")}
      self.assertEqual(float(table[1320]["FastRampDemand_A"]), values["Charge_plus_start"])
      self.assertEqual(float(table[1320]["Stored_J"]), values["Stored_energy"])
      self.assertGreater(values["UV_rise"], 44.6)
      self.assertLess(values["UV_rise"], 45)

   def test_status_isolation(self) -> None:
      """Prevent direct raw DVDD connections and disappearance of the gap detector."""
      for ref, pin, net in (("U7", 2, "CLIP_OTW_N"), ("U7", 13, "FAULT_N"), ("U8", 8, "FAULT_N"), ("U14", 2, "V3"), ("U15", 5, "V3"), ("R60", 1, "NC"), ("C72", 2, "CMD"), ("R62", 2, "SAMPLE_RC"), ("U16", 4, "RUN_H"), ("U15", 3, "NC"), ("U17", 2, "V3")):
         bank = pins("A48")
         bank[ref, pin] = net
         with self.assertRaisesRegex(ValueError, ref):
            verify_pins("A48", bank)
      for ref in ("U14", "R58", "R60", "C72", "R61", "R62", "R63", "U16", "U17", "R64", "R65", "R66", "R67", "R68", "C76"):
         parts = population("Standalone", "A4L")
         parts["A48", ref] = ("DNP", "wrong", "wrong")
         with self.assertRaisesRegex(ValueError, ref):
            validate_mode("Standalone", "A4L", parts)

   def test_net_readback(self) -> None:
      """Reject a reversed bus, a missing pad and a conflicting duplicate."""
      name = "Rack48"
      sample = (ROOT / "bridge" / name / "checks" / f"{name}.d356").read_text(encoding="ascii")
      bank = pins(name)
      ipc_readback(name, sample, bank)
      for broken in ("", sample.replace("/RTN", "/BAD", 1), sample + sample.replace("/BUS48", "/WRONG", 1)):
         with self.assertRaisesRegex(ValueError, "IPC"):
            ipc_readback(name, broken, bank)

   def test_budget(self) -> None:
      """Check the independent DC bridge allowance."""
      data = rows(ROOT / "simulation/bridge.csv")
      self.assertEqual(len(data), 12)
      for r in data:
         self.assertAlmostEqual(float(r["At10A_mV"]), 10 * float(r["Loop_mOhm"]), places=4)
         self.assertLessEqual(float(r["At10A_mV"]), 200)
