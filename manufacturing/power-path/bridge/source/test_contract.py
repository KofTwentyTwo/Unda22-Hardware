"""Compare the installed interfaces, keyed orientation and IPC records with only Python."""

import csv
import json
import math
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
DOCK = json.loads((HERE.parents[2] / "design/industrial/dock.json").read_bytes())
PORT = HERE / "AmpPort"
BRIDGES = (HERE / "AmpRack", HERE / "AmpDesk")
NETS = ("AMP_12", "AMP_RET")
Point = tuple[float, float]


def table(path: Path) -> list[dict[str, str]]:
   """Read one headered PCB table."""
   with path.open(encoding="utf-8", newline="") as stream:
      return list(csv.DictReader(stream))


def position(row: dict[str, str], prefix: str = "") -> Point:
   """Return an unmirrored, component-side center."""
   return float(row[prefix + "X_mm"]), float(row[prefix + "Y_mm"])


def footprint(folder: Path, ref: str) -> dict[str, Point]:
   """Measure both posts and three insulating guide axes from one physical datum."""
   sites = {row["Reference"]: row for row in table(folder / "placement.csv")}
   x, y = position(sites[ref])
   points = {row["Net"]: position(row, "Land_") for row in table(folder / "contacts.csv") if row["Reference"] == ref}
   for key in ("H1", "H2") if ref == "J1" else ("H3", "H4"):
      row = sites[key]
      points[row["Part"]] = position(row)
   locator = sites["H7" if ref == "J1" else "H8"]
   points[locator["Part"] + "_offset"] = position(locator)
   return {key: (round(a - x, 4), round(b - y, 4)) for key, (a, b) in points.items()}


def ipc_expected(folder: Path) -> set[str]:
   """Quantize the drawn terminal lands and machined guide bores to 0.1 mil."""
   records = set()
   for row in table(folder / "contacts.csv"):
      ref, pin, net = row["Reference"], "-" + row["Contact"], "/" + row["Net"]
      x, y = position(row, "Land_")
      drill, pad = ("1417", "2953") if ref.startswith("J") else ("0591", "1260")
      records.add(f"317{net:<14}   {ref:<6}{pin:<5} D{drill}PA00X{round(x / 0.00254):+07d}Y{round(-y / 0.00254):+07d}X{pad}Y0000R000S0")
   for row in table(folder / "placement.csv"):
      ref = row["Reference"]
      if ref.startswith("H"):
         x, y = position(row)
         bore = {"Hole3.4": "1339", "Hole2.4": "0945", "Hole2.85": "1122"}[row["Part"]]
         records.add(f"367N/C              {ref:<6}      D{bore}UA00X{round(x / 0.00254):+07d}Y{round(-y / 0.00254):+07d}X{bore}Y0000R000S0")
   return records


class BoardContractTests(unittest.TestCase):
   """Keep the physical terminal identity independent from CAD and layer numbering."""

   def test_component_side_and_wrong_orientation(self) -> None:
      """A full seating requires Y inversion, while a half turn swaps the two different keys."""
      expected = {"AMP_12": (-3.25, 3.25), "AMP_RET": (3.25, -3.25), "Hole3.4": (-7.5, -7.6), "Hole2.4": (7.5, 7.6), "Hole2.4_offset": (-8.6, 7.6)}
      self.assertEqual(footprint(PORT, "J1"), expected)
      for folder in BRIDGES:
         for ref in ("J1", "J2"):
            points = footprint(folder, ref)
            facing = {key: (x, -y) for key, (x, y) in points.items()}
            reversed_end = {key: (-x, y) for key, (x, y) in points.items()}
            self.assertEqual(facing, expected)
            self.assertNotEqual(points, expected)
            self.assertEqual(reversed_end["Hole3.4"], expected["Hole2.4"])
            self.assertEqual(reversed_end["AMP_12"], expected["AMP_RET"])
            self.assertGreater(3.0 - 0.02, 2.4 + 0.05)

   def test_wrong_face_at_one_end(self) -> None:
      """A quarter turn with the wrong side out defeats the original two keys alone."""
      for board in BRIDGES:
         for ref in ("J1", "J2"):
            points = footprint(board, ref)
            nominal = {k: (x, -y) for k, (x, y) in points.items()}
            wrong = {k: (y, x) for k, (x, y) in nominal.items()}
            self.assertEqual(wrong["AMP_12"], nominal["AMP_RET"])
            for key in ("Hole3.4", "Hole2.4"):
               self.assertLess(math.dist(wrong[key], nominal[key]), 0.2)
            offset = nominal["Hole2.4_offset"]
            self.assertGreater(min(math.dist(offset, hole) for hole in wrong.values()), 6.0)
            self.assertGreater(10 - abs(offset[0]), 1.01 + 0.12)
            large = nominal["Hole3.4"]
            self.assertGreater(abs(math.dist(large, nominal["Hole2.4"]) - math.dist(large, offset)), 6.0)

   def test_rear_pitch(self) -> None:
      """The desk source is at the bottom after turning the bridge over X."""
      for board, end0, step in zip(BRIDGES, [(15, 10), (16, 10)], [(DOCK["bridge"]["centers"], 0), (0, DOCK["deskStep"])], strict=True):
         datum = {r["Reference"]: position(r) for r in table(board / "placement.csv")}
         self.assertEqual(datum["J1"], end0)
         self.assertEqual(datum["J2"], (end0[0] + step[0], end0[1] + step[1]))
      sites = {r["Reference"]: position(r) for r in table(PORT / "placement.csv")}
      self.assertEqual(sites["W1"], (11.3, 14.75))
      self.assertEqual(sites["W2"], (45.3, 8.25))

   def test_probe_paths(self) -> None:
      """Both schematic nets must match the terminal schedule and D-356 physical records."""
      for board in (PORT, *BRIDGES):
         raw = (board / "checks/connectivity.xml").read_text(encoding="utf-8")
         nets = re.findall(r'<net code="\d+" name="/([^"]+)"[^>]*>(.*?)</net>', raw, re.DOTALL)
         self.assertEqual(len(nets), len(NETS))
         for i, (net, body) in enumerate(nets, 1):
            self.assertEqual(net, NETS[i - 1])
            remote = (f"W{i}", "1") if board == PORT else ("J2", str(i))
            expected = [("J1", str(i)), remote]
            self.assertCountEqual(re.findall(r'<node ref="([^"]+)" pin="(\d+)" pintype="passive"/>', body), expected)
            self.assertCountEqual([(r["Reference"], r["Contact"]) for r in table(board / "contacts.csv") if r["Net"] == net], expected)
         records = (board / f"checks/{board.name}.d356").read_text(encoding="ascii").splitlines()
         self.assertEqual(records[:3], ["P  CODE 00", "P  UNITS CUST 0", "P  arrayDim   N"])
         self.assertEqual(records[-1], "999")
         self.assertCountEqual(records[3:-1], ipc_expected(board))

   def test_active_rules(self) -> None:
      """Keep checks enabled and establish the lower limits behind the CAD reports."""
      for board in (PORT, *BRIDGES):
         settings = json.loads((board / f"{board.name}.kicad_pro").read_bytes())["board"]["design_settings"]
         self.assertEqual(settings["drc_exclusions"], [])
         self.assertTrue(set(settings["rule_severities"].values()) <= {"warning", "error"})
         for rule, value in {"min_clearance": 0.4, "min_track_width": 3.6, "min_copper_edge_clearance": 0.6, "min_hole_clearance": 0.5, "min_silk_clearance": 0.15}.items():
            self.assertGreaterEqual(settings["rules"][rule], value)
         self.assertIn("ERC messages: 0  Errors 0  Warnings 0", (board / "checks/ERC.txt").read_text())
         report = (board / "checks/DRC.txt").read_text()
         for category in ("DRC violations", "unconnected pads", "Footprint errors"):
            self.assertIn(f"** Found 0 {category} **", report)
         self.assertIn("Gerbonara 1.6.3", (board / "checks/CAM.txt").read_text())
