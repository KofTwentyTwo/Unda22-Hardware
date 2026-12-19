"""Audit SD1's deliverable PCB records and the declared sensitivity case. MIT."""

import csv
import math
import re
import unittest
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BOARD = ROOT / "cad"
PORTS = ("CORE", "VU", "METER", "SPECTRUM", "PLAYER")
CURRENTS = (0.35, 0.20, 0.35, 0.35, 0.65)


def table(file: Path) -> list[dict[str, str]]:
   """Read a generated list without importing the PCB generator."""
   with file.open(encoding="utf8", newline="") as fp:
      return list(csv.DictReader(fp))


def refs(file: Path) -> dict[str, dict[str, str]]:
   """Index each part exactly once."""
   source = table(file)
   result = {r["Reference"]: r for r in source}
   if len(result) != len(source):
      raise ValueError(file)
   return result


def pins(folder: Path) -> dict[str, list[str]]:
   """Reject repeated or skipped pins while extracting each pin-ordered net list."""
   result = defaultdict(list)
   for pin in table(folder / "pins.csv"):
      item = result[pin["Reference"]]
      if int(pin["Pin"]) != len(item) + 1:
         raise ValueError(pin)
      item.append(pin["Net"])
   return result


class Distribution(unittest.TestCase):
   """Spot independent wiring, assembly and budget regressions."""

   def setUp(self) -> None:
      """Read the common board once for each audit."""
      self.bom = refs(BOARD / "BOM.csv")
      self.net = pins(BOARD)

   def test_population(self) -> None:
      """Reject simultaneous feed, orphan channel or mixed stencil selections."""
      direct = {"J1", "F1", "Q1"}
      aux = {"J2", "F2", "D1", "C1", "C2", "R1", "R2", "U1"}
      consent = {"U5", "U6", "J5", "C61", "R62"}
      extra = set().union(*self.channel_parts(40, 50))
      for op, total, skip in [("Power1", 81, aux | consent | extra), ("Power2", 127, direct)]:
         assembly = BOARD / "assembly" / op
         selected = refs(assembly / "placement.csv")
         self.assertEqual(len(selected), total)
         self.assertEqual(selected.keys(), self.bom.keys() - skip)
         self.assertEqual(selected.keys(), {r for r, v in self.bom.items() if v[op] == "FIT"})
         self.assertEqual([p.name for p in assembly.glob("*.gtp")], [op + "-F_Paste.gtp"])
         for name, part in selected.items():
            self.assertEqual(part["MPN"], self.bom[name]["MPN"])
            self.assertTrue(self.bom[name]["Source"].startswith("https://"))

   @staticmethod
   def channel_parts(*bases: int) -> list[set[str]]:
      """List all components belonging to the independent branches."""
      return [{f"{prefix}{b + i}" for prefix, count in (("U", 1), ("J", 2), ("D", 2), ("R", 10), ("C", 3)) for i in range(count)} for b in bases]

   def test_barriers(self) -> None:
      """Keep the 48 V input, branch return and remote sense electrically separate."""
      nw = self.net
      for domain, bridge in [({"AUX48", "AUX_F", "P48", "PRI"}, "U1"), ({"AMP_C", "AMP_E"}, "U6")]:
         touching = {r for r, v in nw.items() if set(v) & domain and set(v) - domain - {"NC"}}
         self.assertEqual(touching, {bridge})
      self.assertEqual(nw["J2"], ["AUX48", "PRI"])
      self.assertEqual(nw["F2"], ["AUX48", "AUX_F"])
      self.assertEqual(nw["D1"], ["P48", "AUX_F"])
      self.assertEqual(nw["U1"], ["P48", "PRI", "NC", "BUS12", "RET12", "NC"])
      self.assertEqual(self.bom["U1"]["MPN"], "TEN 40-4812N")
      self.assertEqual(nw["J1"], ["ADAPTER", "NC", "RET12"])
      self.assertEqual(nw["F1"], ["ADAPTER", "DIRECT"])
      self.assertEqual(nw["Q1"], ["BUS12"] * 3 + ["RET12"] + ["DIRECT"] * 4)
      for fuse in ["F1", "F2"]:
         self.assertEqual(self.bom[fuse]["MPN"], "0452002.MRL")

   def test_control(self) -> None:
      """Check interrupt, wired enable, sense poles and floating permit polarity."""
      for ref, mapping in {
         "U2": "RET12 BUS12 AUX3V3 NC NC",
         "U3": "RUN RET12 LO HI AUX3V3 RUN",
         "U4": "AUX3V3 KEY_N ONT RET12 INT_N RUN PDT RUN",
         "U5": "RET12 RET12 INT_N LIGHT AUX3V3 RUN",
         "R62": "LIGHT OPTO",
         "U6": "OPTO RET12 AMP_E AMP_C",
         "J3": "PB_N RET12 INT_N RUN",
         "J4": "PB_N RET12 NC LED_V",
         "J5": "AMP_C AMP_E",
      }.items():
         self.assertEqual(self.net[ref], mapping.split(), ref)
      self.assertEqual([self.bom["R" + str(n)]["Value"] for n in range(5, 10)], ["280k", "10k", "301k", "10k", "7k5"])
      self.assertEqual([self.bom[x]["Value"] for x in ("C9", "C60", "R62", "R63")], ["47n", "1u", "680", "100"])
      self.assertEqual(self.bom["R9"]["MPN"], "RC0603FR-077K5L")
      self.assertEqual(self.bom["R60"]["MPN"], "RC0603FR-077K5L")

   def test_run_levels(self) -> None:
      """Bound every simultaneous inhibit pattern under the stated leakage contract."""
      for count in (3, 5):
         for mask in range(1 << count):
            on = count - mask.bit_count()
            pull = 7500 * 1.01
            trans = mask.bit_count() / (470000 * 0.99) + on / (1470000 * 0.99)
            run = (3.135 - pull * 15e-6) / (1 + pull * trans)
            self.assertGreater(run, 2.74)
            en = (run - 474700 * 0.6e-6) * 990000 / (990000 + 474700)
            if on:
               self.assertGreater(en, 1.223)
      self.assertLess(3.465 / (7500 * 0.99) + 15e-6, 0.0005)
      self.assertLess((0.4 + 474700 * 0.6e-6) * 1010000 / (1010000 + 465300), 1.076)

   def test_permit(self) -> None:
      """Check the three-input logic table, Schmitt margins and timed release record."""
      self.assertEqual(self.bom["U5"]["MPN"], "SN74LVC1G97DBVR")
      self.assertEqual(self.bom["U5"]["Footprint"], "DBV6")
      self.assertEqual([p["Function"] for p in table(BOARD / "pins.csv") if p["Reference"] == "U5"], ["B", "GND", "A", "Y", "VCC", "C"])
      # TI Table 7-1 is indexed by C B A, with pin B grounded here.
      table_cba = (0, 0, 1, 1, 0, 1, 0, 1)
      for run in (0, 1):
         for irq in (0, 1):
            self.assertEqual(table_cba[4 * run + irq], run and irq)
      self.assertGreater(3.135 - 7575 * 15e-6, 2.74)
      self.assertGreater((2.4 - 1.5) / (680 * 1.01), 0.001)
      self.assertLess(3.465 / (680 * 0.99), 0.016)
      data = (ROOT / "simulation.txt").read_text("utf8").split("permit.cir")[1]
      measured = {name: float(val) for name, val in re.findall(r"^(\w+)\s*=\s*([\de+.-]+)", data, re.MULTILINE)}
      self.assertGreater(measured["run_max"], 2.74)
      for key in ("run_delay", "irq_delay"):
         self.assertGreater(measured[key], 0)
         self.assertLess(measured[key], 6e-6)
      for key in ("low_request", "low_stop"):
         self.assertLess(measured[key], 0.4)
      for key in ("high_led_a", "resume_led_a"):
         self.assertGreater(measured[key], 0.001)

   def test_independent_breakers(self) -> None:
      """Check every eFuse, pull-down, detector, cap, clamp, bleed and breakout."""
      for i, (name, amps) in enumerate(zip(PORTS, CURRENTS, strict=True), 1):
         b = 10 * i
         with self.subTest(port=name):
            en, ov, pg, det, out, dv, ilm, led = [name + "_" + suffix for suffix in ("EN", "OV", "PG", "DET", "12", "SLEW", "ILM", "LED")]
            self.assertEqual(self.bom[f"U{b}"]["MPN"], "TPS259474LRPWR")
            self.assertEqual(self.bom[f"R{b + 6}"]["MPN"], "RC0603FR-07470KL")
            self.assertEqual(self.bom[f"R{b + 7}"]["Value"], "1M")
            self.assertEqual(self.net[f"U{b}"], [en, ov, pg, det, "BUS12", out, dv, "RET12", ilm, "NC"])
            self.assertEqual(self.net[f"J{b}"], [out, "RET12"])
            self.assertEqual(self.net[f"J{b + 1}"], [en, "RET12", pg])
            self.assertEqual(self.net[f"D{b}"], [out, "RET12"])
            self.assertEqual(self.net[f"D{b + 1}"], ["RET12", led])
            self.assertEqual(self.net[f"C{b + 2}"], [dv, "RET12"])
            self.assertEqual([self.bom[f"C{b + j}"]["Value"] for j in range(3)], ["4u7", "4u7", "3n3"])
            self.assertEqual([self.net[f"R{b + j}"] for j in range(10)], [[ilm, "RET12"], [ov, "BUS12"], [ov, "RET12"], [det, out], [det, "RET12"], [pg, "AUX3V3"], [en, "RUN"], [en, "RET12"], [out, "RET12"], [out, led]])
            resistor = self.bom[f"R{b}"]["Value"]
            self.assertEqual(resistor, "3k32" if name == "PLAYER" else "6k49")
            estimate = 3334 / (1000 * float(resistor.replace("k", ".")))
            self.assertGreater(0.85 * estimate / 1.01, amps + 0.008)
      self.assertAlmostEqual(sum(CURRENTS[:3]), 0.9)
      self.assertAlmostEqual(sum(CURRENTS), 1.9)

   def test_front_harness(self) -> None:
      """Match lamps and B01 switch to the board connectors in both face options."""
      for variant, count in [(1, 3), (2, 5)]:
         face = ROOT / f"Face{variant}"
         front = pins(face)
         place = refs(face / "assembly" / f"Power{variant}" / "placement.csv")
         self.assertEqual(place.keys(), refs(face / "BOM.csv").keys())
         self.assertEqual(front["W1"], [self.net["J4"][j] for j in (0, 1, 3)])
         self.assertEqual(front["SW1"], ["PB_N", "PB_N", "RET12", "RET12"])
         self.assertEqual(place["SW1"]["MPN"], "SKRAAME010")
         self.assertEqual(float(place["SW1"]["X_mm"]) + 4, 13)
         for n in range(1, count + 1):
            pg = self.net[f"J{10 * n + 1}"][2]
            self.assertEqual(front[f"W{n + 1}"], [pg])
            self.assertEqual(front[f"Q{n}"], [pg, "RET12", f"K{n}"])
            self.assertEqual(front[f"D{n}"], [f"K{n}", f"A{n}"])
            self.assertEqual(float(place[f"D{n}"]["X_mm"]) + 4, 38 + 23 * (n - 1))
            self.assertEqual(float(place[f"D{n}"]["Y_mm"]), 9.5)

   def test_reports(self) -> None:
      """Require clean all-severity KiCad reports alongside the plotted check."""
      for folder in (BOARD, ROOT / "Face1", ROOT / "Face2"):
         checks = folder / "checks"
         self.assertIn("ERC messages: 0  Errors 0  Warnings 0", (checks / "ERC.txt").read_text("utf8"))
         drc = (checks / "DRC.txt").read_text("utf8")
         for check in ("DRC violations", "unconnected pads", "Footprint errors"):
            self.assertIn("Found 0 " + check, drc)
         self.assertIn("X2", (checks / "CAM.txt").read_text("utf8"))

   def test_input_budget(self) -> None:
      """Check conditional charge, generation and discharge arithmetic only."""
      self.assertAlmostEqual(sum(CURRENTS[:3]) + 0.035 + 0.008 * 3, 0.959)
      self.assertAlmostEqual(sum(CURRENTS) + 0.035 + 0.008 * 5, 1.975)
      self.assertLess(12.45 * 0.001 / 0.99 * (1 / 3.3 + 1 / 52.76 + 1 / 4.7), 0.008)
      self.assertLess(12.45 * 1.975 / (0.85 * 0.90 * 44) + 50.4 / 23265, 1.0)
      self.assertLess(0.0001 * 2000 + 1.5 + 0.1, 2.0)
      self.assertLess(12.45 * 2 / (0.85 * 44) + 50.4 / 23500, 1.0)
      self.assertLess(100e-6 * 23500 * 1.01 * math.log(50.4), 10)
      self.assertLess(105.17e-6 * 3333 * math.log(12.45), 1.0)

   def test_ngspice_record(self) -> None:
      """Check the stored run and preserve the deliberately failing stack case."""
      nominal, adverse, post, start = re.split(r"(?:stack|post|start)\.cir", (ROOT / "simulation.txt").read_text("utf8"))

      def values(run: str) -> dict[str, float]:
         return {name: float(number) for name, number in re.findall(r"^(p[12]_\w+)\s*=\s*([\de+.-]+)", run, re.MULTILINE)}

      first = values(nominal)
      second = values(adverse)
      self.assertEqual(len(first), 16)
      self.assertGreater(first["p2_core_start_a"], 0.10)
      self.assertGreater(first["p2_vu_start_a"], 0.05)
      self.assertGreater(values(start)["p2_core_start_a"] + 0.010, 0.350)
      self.assertGreater(values(start)["p2_vu_start_a"], 0.15)
      self.assertGreater(values(post)["p2_player_min"], 11.55)
      self.assertEqual(first.keys(), second.keys())
      for name, value in first.items():
         if name.endswith(("_min", "_after")):
            self.assertGreaterEqual(value, 11.50)
            self.assertLessEqual(value, 12.45)
         if name.endswith("_residual"):
            self.assertLess(value, 1.0)
      self.assertGreater(first["p1_peak_a"], -0.959)
      self.assertGreater(first["p2_peak_a"], -1.975)
      self.assertLess(first["p2_player_min"] - 11.50, 0.05)
      self.assertLess(second["p2_player_min"], 11.50)
      self.assertLess(second["p2_core_min"], 11.50)


if __name__ == "__main__":
   unittest.main()
