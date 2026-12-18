"""Check the proposed port assignments and model results against exported schematics."""

import csv
import math
import unittest
from pathlib import Path
from xml.etree import ElementTree

import derive

HERE = Path(__file__).resolve().parent


def pins(name: str) -> dict[tuple[str, str], str]:
   """Read the net for each physical terminal."""
   path = next((HERE.parent / "boards" / name / "checks").glob("*.xml"))
   data = path.read_bytes()
   if b"<!" in data or b"\x00" in data:
      raise ValueError(path)
   doc = ElementTree.fromstring(data.decode("utf-8"))  # noqa: S314 - Local export, UTF-8 and declaration checks above.
   return {(node.attrib["ref"], node.attrib["pin"]): net.attrib["name"].lstrip("/") for net in doc.findall("./nets/net") for node in net.findall("node")}


def samples(filename: str) -> list[list[float]]:
   """Reject missing or nonfinite sweep data."""
   data = [[float(entry) for entry in line.split()] for line in (HERE / filename).read_text().splitlines()[1:]]
   if not data or not all(math.isfinite(v) for row in data for v in row):
      raise ValueError(filename)
   return data


class Bench(unittest.TestCase):
   """Check only the proposed circuits, no authority to apply power."""

   def test_ports(self) -> None:
      """Compare both endpoints and ensure unused and blocked connections stay that way."""
      terms = {name: pins(name) for name in ("Core", "VU", "Power")}
      with (HERE / "ports.csv").open(newline="") as stream:
         table = list(csv.DictReader(stream))
      self.assertEqual(len(table), 8)
      expected = {("1", "J2", "1"), ("2", "J2", "2"), ("3", "J3", "1"), ("2", "J3", "2")}
      for row in table:
         for end in ("From", "To"):
            board, connector = row[end].split(".")
            self.assertEqual(terms[board][connector, row[end + "_pin"]], row[end + "_net"])
         if row["From"] == "Power.J2" or row["From"] == "Power.J3":
            self.assertEqual(row["Disposition"], "blocked")
         else:
            self.assertEqual(row["From"], "Core.J3")
            self.assertEqual(row["To"].split(".")[0], "VU")
            expected.remove((row["From_pin"], row["To"].split(".")[1], row["To_pin"]))
      self.assertFalse(expected)
      self.assertEqual(terms["VU"]["J3", "2"], "GND")
      self.assertEqual(terms["Power"]["J1", "3"], "GND")
      self.assertTrue(terms["Power"]["J1", "2"].startswith("unconnected-"))

   def test_remote(self) -> None:
      """Enforce both the guaranteed arithmetic allocation and the modeled voltage window."""
      limits = derive.SPEC["distribution"]
      self.assertFalse(limits["shared_power_authorized"])
      self.assertEqual(limits["independent_bench_limits_mA"], {"Core": 350, "VU": 50})
      low, high = limits["load_window_V"]
      self.assertEqual([low, high], [11.4, 12.6])
      vmin, vmax = limits["power_J1_V"]
      self.assertGreaterEqual(vmin - limits["branch_loop_drop_max_V"] - limits["board_drop_max_V"], low + 0.0999)
      self.assertLessEqual(vmax, high - 0.1499)
      self.assertEqual(derive.power(), (HERE / "remote.cir").read_text())
      data = samples("remote.txt")
      self.assertEqual(len(data), 8)
      for i, (vin, current, heat, _, *nodes) in enumerate(data):
         self.assertAlmostEqual(vin, vmin + i * 0.05)
         self.assertLess(current, 3.55)
         self.assertLess(heat, 0.55)
         self.assertEqual(len(nodes), 12)
         for port, load in zip(nodes[:6], nodes[6:], strict=True):
            self.assertLess(vin - port, limits["board_drop_max_V"])
            self.assertAlmostEqual(port - load, limits["branch_loop_drop_max_V"], places=5)
            self.assertLessEqual(low, load)
            self.assertLessEqual(load, high)
      self.assertAlmostEqual(vin, vmax)

   def test_signal(self) -> None:
      """Cross-check the complete AC sweep with the impedance of the passive network."""
      self.assertEqual(derive.signal(), (HERE / "response.cir").read_text())
      data = samples("response.txt")
      self.assertEqual(len(data), 401)
      for index, (freq, tap, channel) in enumerate(data):
         self.assertAlmostEqual(math.log10(freq), 1 + index / 100)
         receiver = 2200 + 47000 + 1 / (2j * math.pi * freq * 470e-9)
         core = 32000 + 1 / (2j * math.pi * freq * 2.2e-6)
         line = 1 / (1 + 100 * (1 / 10000 + 1 / core + 1 / (100 + receiver)))
         for value, voltage in ((tap, line * receiver / (100 + receiver)), (channel, line * 47000 / (100 + receiver))):
            self.assertAlmostEqual(value, 20 * math.log10(abs(voltage)), places=5)


if __name__ == "__main__":
   unittest.main()
