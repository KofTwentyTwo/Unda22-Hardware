"""Exercise the DOCK-02 checker with synthetic inputs in temporary storage only."""

import csv
import hashlib
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from itertools import combinations, product
from pathlib import Path
from unittest.mock import patch

import cold_check as cold


class ColdCheckTests(unittest.TestCase):
   """Mutate one synthetic sheet at a time."""

   def setUp(self) -> None:
      """Create a local dummy manifest and blank sheet."""
      scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
      self.manifest = scratch / "DOCK-02.sha256"
      self.manifest.write_bytes(b"synthetic manifest for regression only\n")
      self.digest = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
      self.enterContext(patch.object(cold, "MANIFEST", self.manifest))
      self.path = scratch / "synthetic.csv"
      self.command("template")
      with self.path.open(newline="", encoding="utf-8") as stream:
         self.rows = list(csv.reader(stream))

   def command(self, name: str) -> None:
      """Run the CLI entry point without a subprocess."""
      with patch.object(sys, "argv", ["cold_check", name, str(self.path), "--manifest-sha256", self.digest]), redirect_stderr(io.StringIO()):
         cold.main()

   def fill(self) -> None:
      """Supply explicitly synthetic IDs and readings for negative and positive controls."""
      for row in self.rows[1:]:
         stage, field = row[:2]
         if field == "calibrated_on":
            row[-2] = "2020-01-01"
         elif field == "expires_on":
            row[-2] = "2021-01-01"
         elif field == "completed":
            row[-2] = "2020-02-01T10:00:00Z" if stage == "before" else "2020-02-01T11:00:00Z"
         elif row[5] == "ID":
            row[-2] = "synthetic-" + field + (stage if field == "raw_evidence" else "")
         elif field in ("contact", "solder"):
            row[-2] = "intact"
         elif field == "continuity":
            row[-2:] = ["0.899999999999", "0.1"]
         elif field == "isolation":
            row[-2:] = ["10.100000000001", "0.1"]

   def save(self) -> None:
      """Write only the scratch copy."""
      with self.path.open("w", newline="", encoding="utf-8") as stream:
         csv.writer(stream).writerows(self.rows)

   def test_plan(self) -> None:
      """Verify the blank, complete straight-through probe and contact schedule."""
      self.assertTrue(all(row[-2:] == ["", ""] for row in self.rows[1:]))
      probes = ("W1 AMP_12", "W2 AMP_RET", "W3 PLAYER_12", "W4 PLAYER_RET", "W5 A1", "W6 AREF", "W7 A2", "W8 B1", "W9 BREF", "W10 B2")
      for stage in ("before", "after"):
         rows = [row for row in self.rows if row[0] == stage]
         self.assertEqual([row[2:6] for row in rows if row[1] == "continuity"], [[f"upper {p}", f"lower {p}", "ohm", "R + U < 1"] for p in probes])
         self.assertEqual([row[2:6] for row in rows if row[1] == "isolation"], [[f"upper {a}", f"lower {b}", "Mohm", "R - U > 10"] for a, b in combinations(probes, 2)])
         expected = product(("bridge J1", "upper J1", "bridge J2", "lower J1"), ("5", "6", "15", "16"), ("solder", "contact"))
         self.assertEqual([(row[2], row[3], row[1]) for row in rows if row[1] in ("solder", "contact")], list(expected))

   def test_cli(self) -> None:
      """Reject blank data, overwrites and stale digests even for a completed record."""
      with self.assertRaises(SystemExit):
         self.command("check")
      self.fill()
      self.save()
      with self.assertRaises(SystemExit):
         self.command("template")
      self.command("check")
      self.manifest.write_bytes(b"changed synthetic inputs")
      with self.assertRaises(SystemExit):
         self.command("check")
      self.digest = hashlib.sha256(self.manifest.read_bytes()).hexdigest()
      with self.assertRaises(SystemExit):
         self.command("check")

   def test_limits(self) -> None:
      """Use positive uncertainty and reject equality, overflow tokens and unsupported formats."""
      cold.observation("isolation", "R - U > 10", ">20", "1")
      for field, reading in (("continuity", "0.9"), ("isolation", "10.1"), ("isolation", ">10.1"), ("continuity", "1.1"), ("isolation", "1")):
         with self.subTest(field=field, reading=reading), self.assertRaises(ValueError):
            cold.observation(field, "limit", reading, "0.1")
      for value in ("", " ", "-0.01", "NaN", "Infinity", "OL", "PASS", "1e15", "0.0000000000001"):
         with self.subTest(value=value), self.assertRaises(ValueError):
            cold.observation("continuity", "limit", value, "0.1")
         with self.subTest(uncertainty=value), self.assertRaises(ValueError):
            cold.observation("isolation", "limit", "20", value)
      with self.assertRaises(ValueError):
         cold.observation("continuity", "limit", "0.1", "0")

   def test_mutations(self) -> None:
      """Reject changes to either pass, calibration, evidence, units and endpoint identity."""
      self.fill()
      changes = (
         ("setup", "operator", -2, ""),
         ("setup", "instrument_serial", -2, "N/A"),
         ("setup", "calibration", -2, "NaN"),
         ("setup", "calibrated_on", -2, "2020-02-30"),
         ("setup", "expires_on", -2, "2020-02-01"),
         ("before", "bridge_serial", -2, "synthetic-upper_serial"),
         ("after", "upper_serial", -2, "synthetic-lower_serial"),
         ("after", "raw_evidence", -2, "synthetic-raw_evidencebefore"),
         ("after", "completed", -2, "2020-02-01T09:59:59Z"),
         ("before", "solder", -2, "failed"),
         ("after", "contact", -2, ""),
         ("before", "continuity", -1, "0"),
         ("after", "continuity", 3, "lower W7 A2"),
         ("before", "isolation", 4, "ohm"),
         ("after", "isolation", -2, "10.1"),
      )
      for stage, field, index, replacement in changes:
         row = next(r for r in self.rows if r[:2] == [stage, field])
         original, row[index] = row[index], replacement
         self.save()
         with self.subTest(stage=stage, field=field), self.assertRaises(ValueError):
            cold.check(self.path, self.digest)
         row[index] = original

   def test_shape(self) -> None:
      """Reject missing, duplicated, reordered and extra records or fields."""
      self.fill()
      rows = self.rows
      for change in (rows[:-1], [*rows, rows[-1]], rows[:-2] + [rows[-2]] * 2, rows[:-2] + rows[-2:][::-1], [rows[0] + ["pass"], *rows[1:]], [*rows[:-1], rows[-1] + [""]]):
         self.rows = change
         self.save()
         with self.assertRaises(ValueError):
            cold.check(self.path, self.digest)
