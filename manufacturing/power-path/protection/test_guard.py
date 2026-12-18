"""Independent P1 invariants and negative cases. SPDX-License-Identifier: MIT."""

import json
import unittest
from collections import Counter

from corners import AMP, C_LOAD, TOTAL, TRIP, envelope, threshold
from schematic import BASE, NETS, design, read_bom
from stress import suite


class ProtectionChecks(unittest.TestCase):
   """Exercise local source and BENCH-01 cross-checks without CAD or SPICE."""

   def test_contract(self) -> None:
      """Enforce total consumption, both conductors and the power hold."""
      system = json.loads((BASE.parents[2] / "hardware/system.json").read_text(encoding="utf8"))
      self.assertEqual(system["modules"]["Amp"], [2, "J7", TOTAL * 1000])
      self.assertFalse(system["distribution"]["shared_power_authorized"])
      self.assertAlmostEqual(AMP + 0.010, TOTAL)
      limits = envelope()
      self.assertAlmostEqual(limits["protection_mohm"], 29.575)
      self.assertLess(limits["loop_drop_mV"], 1000 * system["distribution"]["branch_loop_drop_max_V"])
      self.assertGreater(limits["load_min_V"], 11.50)
      self.assertGreater(limits["loop_drop_mV"] + TOTAL, 200)

   def test_corners(self) -> None:
      """Reject a swapped current setting and excessive effective capacitance."""
      e = envelope()
      self.assertGreater(e["early_trip_A"], TOTAL)
      self.assertLess(e["late_trip_A"], TRIP)
      self.assertLess(threshold(-1, limit=20000), TOTAL)
      self.assertGreater(threshold(1, limit=22000), TRIP)
      self.assertLess(e["uv_rise_max_V"], 11.65)
      self.assertGreater(e["ov_rise_min_V"], 12.6)
      self.assertLess(e["aux_rise_max_V"], 4.85)
      self.assertGreater(e["aux_fall_min_V"], 2.7)
      self.assertLessEqual(4 * 10e-6 * 1.1 * 1.15 + 32e-6, C_LOAD)
      self.assertGreater(6 * 10e-6 * 1.1 * 1.15 + 32e-6, C_LOAD)
      self.assertLess(e["inrush_max_A"], 0.2)
      self.assertGreater(e["fast_V_per_s"] * 1200e-6, TRIP)
      self.assertAlmostEqual(e["bulk_mJ"], 7.938)
      self.assertLess(e["bleed_s"], 1.55)

   def test_selected_shunt(self) -> None:
      """A solder-test limit alone cannot justify trip or the force allocation."""
      e = envelope()
      self.assertLess(e["solder_early_A"], TOTAL)
      self.assertGreater(e["solder_late_A"], TRIP)
      self.assertGreater(e["solder_force_min_budget_mohm"], 10.2)
      self.assertGreater(e["selected_early_A"], TOTAL)
      self.assertLess(e["selected_late_A"], TRIP)

   def test_gate_charge(self) -> None:
      """Check the timing sensitivities against the old and revised load events."""
      e = envelope()
      self.assertGreater(e["gate_10V_no_Qg_ms"], 24)
      self.assertLess(e["gate_10V_250nC_ms"], 45)
      self.assertGreater(e["gate_10V_600nC_ms"], 45)

   def test_enable(self) -> None:
      """Distinguish driven levels from an uncontrolled falling rail."""
      e = envelope()
      self.assertGreater(e["enable_high_min_V"], 1.05)
      self.assertLess(e["enable_high_margin_mV"], 5)
      self.assertLess(e["enable_low_max_V"], 0.41)
      self.assertLess(e["enable_2V_collapse_max_V"], 0.6)
      self.assertGreater(e["enable_2V_collapse_max_V"], 0.41)
      self.assertEqual(NETS["R13"], "EN_SRC EN")
      self.assertEqual(NETS["R14"], "EN RTN")
      self.assertEqual(read_bom()["R13"]["MPN"], "CRCW120627K0FKEA")
      self.assertEqual(read_bom()["R14"]["MPN"], "CRCW120610K0FKEA")

   def test_debounce(self) -> None:
      """Reject the P1 1 ms bounce and check both settled P1.1 key levels."""
      e = envelope()
      self.assertLess(e["p1_key_release_1ms_V"], 0.9)
      self.assertGreater(e["p1_key_press_1ms_V"], 3.15)
      self.assertLess(e["key_rise_5ms_max_V"], 2.31)
      self.assertGreater(e["key_fall_5ms_min_V"], 1.99)
      self.assertGreater(e["key_HIGH_min_V"], 3.44)
      self.assertLess(e["key_LOW_max_V"], 1.21)

   def test_lockout(self) -> None:
      """Abstract U4 with asynchronous clear priority and well separated edges."""
      self.assertEqual(NETS["U4"], "ARM_OK V5 KEY_CLK V5 - KILL RTN - ARM_OK V5 BOOT KEY_CLK SAFE_N V5")
      self.assertEqual(NETS["U7"], "POR_N FAULT_N SAFE_N POR_N POR_N EN_SRC RTN KEY_BUF KEY_N KEY_N KEY_CLK KEY_DELAY KEY_DELAY V5")
      self.assertEqual(NETS["U5"], "POR_N RTN V5 CT AUX_MON V5")
      self.assertEqual(NETS["U6"], "FAULT_N RTN UV_MON OV_MON V5 FAULT_N")
      self.assertEqual(NETS["R21"], "POR_N BOOT")
      self.assertEqual(NETS["R22"], "KEY_BUF KEY_DELAY")
      for released in (False, True):
         arm_ok = False
         run = False
         last_key = released
         # One boot edge, a press/release, fault, return and another press/release.
         events = ((True, True, released), (True, False, False), (True, False, True), (False, False, True), (True, False, True), (True, False, False), (True, False, True))
         history = []
         for safe, boot_edge, key in events:
            if not safe:
               arm_ok = False
            elif boot_edge:
               arm_ok = key
            if not arm_ok:
               run = False
            elif key and not last_key:
               run = True
            last_key = key
            history.append(run)
         self.assertEqual(history, [False, False, released, False, False, False, False])

   def test_interruption_scenarios(self) -> None:
      """Require the independent loop sweep, short and clamp stress controls."""
      cases = suite()
      grid = [p for name, p in cases.items() if name.startswith("grid") and not name.endswith("_fine")]
      self.assertEqual(len({(p.linp, p.loutp, p.lag, p.opening, p.fault_r) for p in grid}), 96)
      self.assertEqual(cases["low_loss"].fault_r, 10)
      self.assertEqual(cases["low_loss"].lag, 8)
      self.assertEqual(cases["limit01"].bus_cap, 1)
      self.assertEqual(cases["long_lead"].stray, 30)
      self.assertLess(cases["grid01_fine"].dt, cases["grid01"].dt)

   def test_sense_and_switch(self) -> None:
      """Catch bypasses, a mirrored FET, a missing trip or inverted protection."""
      links = Counter(net for pins in NETS.values() for net in pins.split())
      self.assertEqual([links[k] for k in ("KP", "KM", "J7_IN", "FAULT_N")], [2, 2, 2, 5])
      self.assertEqual(NETS["R1"], "J7_IN KP KM RAW")
      self.assertEqual(NETS["U2"], "V5 - LIMIT RTN V5 FAULT_N KM KP")
      self.assertEqual(NETS["U1"], "DG RAW - EN KILL EN EN - RTN - RTN - RTN HG PROT MID - - MID CSP - MID PUMP MID -")
      self.assertEqual(NETS["Q1"], "RAW RAW RAW DG MID MID MID MID")
      self.assertEqual(NETS["Q2"], "PROT PROT PROT HG MID MID MID MID")
      self.assertEqual(NETS["D2"], "RAW RTN")
      self.assertEqual(NETS["D3"], "RTN PROT RTN")
      self.assertEqual(NETS["C13"], "PROT RTN")
      self.assertEqual(NETS["X2"], "PROT RTN")

   def test_sources(self) -> None:
      """Tie simulation-critical BOM entries to their programs and schematic."""
      items = read_bom()
      for ref, mpn in {"R1": "WSK2512R0100BEA", "R2": "TNPW080521K0BEEA", "C4": "CGA6M2C0G1H473J200AA", "C13": "CGA6M3X7R1C106K200AB", "U1": "LM74900QRGERQ1", "C3": "CGA6P2C0G1H104J250AA", "D3": "STPS60L45CW", "U7": "SN74HCS08PWR", "R22": "CRCW1206220KFKEA", "U2": "INA301A3IDGKR", "D2": "5.0SMDJ13A"}.items():
         self.assertEqual(items[ref]["MPN"], mpn)
      for filename, text in design().items():
         self.assertEqual((BASE / filename).read_text(encoding="utf8"), text, filename)
