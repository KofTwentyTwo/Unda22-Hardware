"""Exercise the POWER-01 checker with synthetic boundary values in temporary files."""

import csv
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import check_span as cold

BOUNDARIES = {"ambient": ("21.9", "0.1"), "gap": ("8.126", "0.001"), "isolation": (">10.100000000001", "0.1"), "post": ("9.9", "0.1"), "span": ("39.9", "0.1")}


class InspectionTests(unittest.TestCase):
   """Keep every test isolated from the real ledger and any physical records."""

   def setUp(self) -> None:
      """Use a synthetic ledger and new scratch file for each case."""
      scratch = Path(self.enterContext(tempfile.TemporaryDirectory()))
      self.ledger = scratch / "synthetic.sha256"
      self.ledger.write_bytes(b"test-only\n")
      self.enterContext(patch.object(cold, "LEDGER", self.ledger))
      self.path = scratch / "synthetic.csv"
      cold.template(self.path, "AmpDesk")
      with self.path.open(encoding="utf-8", newline="") as stream:
         self.rows = list(csv.reader(stream))

   def fill(self) -> None:
      """Supply boundary operands for mutation, keeping every ID explicitly synthetic."""
      for row in self.rows[1:]:
         stage, field, point, _, rule = row[:5]
         if field in BOUNDARIES:
            row[-2:] = BOUNDARIES[field]
         elif rule == "ID":
            tag = stage if field.endswith("_evidence") else ""
            row[-2] = f"test-{field}-{point}-{tag}".replace(" ", "_")
         elif rule == cold.DATE:
            row[-2] = "2000-01-01" if field == "calibrated" else "2000-01-03"
         elif rule == cold.STAMP:
            day = "01" if stage == "initial" else "02"
            hour = "00" if field == "started" else "01"
            row[-2] = f"2000-01-{day}T{hour}:00:00Z"
         elif field != "POWER-01":
            row[-2] = rule

   def validate(self, rows: list[list[str]]) -> None:
      """Check the scratch CSV through the file reader."""
      with self.path.open("w", encoding="utf-8", newline="") as stream:
         csv.writer(stream).writerows(rows)
      cold.check(self.path, "AmpDesk")

   def test_ledger_and_blank(self) -> None:
      """Reject blanks, overwrites, changed ledger, wrong span and absent ledger."""
      self.assertTrue(all(row[-2:] == ["", ""] for row in self.rows[1:]))
      with self.assertRaises(ValueError):
         cold.check(self.path, "AmpDesk")
      with self.assertRaises(FileExistsError):
         cold.template(self.path, "AmpDesk")
      self.fill()
      self.validate(self.rows)
      with self.assertRaises(ValueError):
         cold.check(self.path, "AmpRack")
      self.ledger.write_bytes(b"test-only-revision\n")
      with self.assertRaises(ValueError):
         cold.check(self.path, "AmpDesk")
      self.ledger.write_bytes(b"")
      with self.assertRaises(ValueError):
         cold.check(self.path, "AmpDesk")
      self.ledger.unlink()
      with self.assertRaises(FileNotFoundError):
         cold.check(self.path, "AmpDesk")

   def test_schedule(self) -> None:
      """Require the installed end order and complete joint map on both designs."""
      for span, positions in (("AmpDesk", ["lower", "upper"]), ("AmpRack", ["left", "right"])):
         for stage in ("initial", "refit"):
            rows = [row for row in cold.plan(span) if row[0] == stage]
            self.assertEqual([row[-1] for row in rows if row[1] == "position"], positions)
            self.assertEqual(sum(row[1] == "isolation" for row in rows), 6)
            for direction in ("S1 to S2", "S2 to S1"):
               self.assertEqual([row[2] for row in rows if row[1] == "span" and row[2].endswith(direction)], [f"W1 AMP_12 {direction}", f"W2 AMP_RET {direction}"])
               self.assertEqual([row[2] for row in rows if row[1] == "post" and row[2].endswith(direction)], [f"{joint} {direction}" for joint in ("P11 W1 AMP_12", "P21 W1 AMP_12", "P12 W2 AMP_RET", "P22 W2 AMP_RET")])

   def test_guard_bands(self) -> None:
      """Include equality for post, gap and total limits and exclude it for isolation."""
      self.fill()
      self.validate(self.rows)
      for row in self.rows[1:]:
         if row[1] in BOUNDARIES:
            original = row[-1]
            row[-1] = str(Decimal(original) + Decimal("0.000000000001"))
            with self.subTest(row=row[:3]), self.assertRaises(ValueError):
               self.validate(self.rows)
            row[-1] = original
      for field, reading in (("isolation", "10.1"), ("isolation", ">10.1"), ("gap", "7.872"), ("ambient", "18"), ("span", "0"), ("post", "0")):
         with self.subTest(field=field), self.assertRaises(ValueError):
            cold.upper(field, reading, "0.1")

   def test_worst_direction_per_rail(self) -> None:
      """Reject opposing maxima despite each direction separately summing to 80."""
      self.fill()
      for row in self.rows[1:]:
         if row[:2] == ["refit", "span"]:
            row[-2] = "40" if row[2] in ("W1 AMP_12 S1 to S2", "W2 AMP_RET S2 to S1") else "39.8"
      with self.assertRaisesRegex(ValueError, "refit W-to-W loop upper bound 80[.]2"):
         self.validate(self.rows)

   def test_structure(self) -> None:
      """Reject missing, extra, duplicated and reordered readings and changed headers."""
      self.fill()
      rows = self.rows
      for malformed in (rows[:-1], [*rows, rows[-1]], rows[:-2] + [rows[-2]] * 2, rows[:-2] + rows[-2:][::-1], [rows[0] + ["extra"], *rows[1:]], [*rows[:-1], rows[-1] + [""]]):
         with self.assertRaises(ValueError):
            self.validate(malformed)

   def test_mutations(self) -> None:
      """Refuse changes to calibration, identity, orientation and refit observations."""
      self.fill()
      changes = (
         ("setup", "operator", -2, ""),
         ("setup", "certificate", -2, "N/A"),
         ("setup", "calibrated", -2, "2000-01-02"),
         ("setup", "expires", -2, "2000-01-02"),
         ("initial", "serial", -2, "test-serial-S1_IN_AP-01-"),
         ("refit", "serial", -2, "test-changed"),
         ("refit", "hardware_id", -2, "test-replaced"),
         ("initial", "disconnected", -2, "false"),
         ("initial", "position", -2, "upper"),
         ("refit", "orientation", -2, "facing away"),
         ("refit", "guides", -2, "missing"),
         ("initial", "joint", -2, "loose"),
         ("refit", "polarity", -2, "reversed"),
         ("refit", "raw_evidence", -2, "test-raw_evidence--initial"),
         ("refit", "removal_evidence", -2, ""),
         ("refit", "started", -2, "2000-01-01T01:00:00Z"),
         ("refit", "completed", -2, "2000-02-30T01:00:00Z"),
         ("refit", "span", 3, "Mohm"),
         ("initial", "isolation", -2, "OL"),
         ("refit", "post", 2, "P12 W1 AMP_12 S1 to S2"),
         ("refit", "post", -1, "0"),
      )
      for stage, field, column, token in changes:
         row = next(r for r in self.rows if r[:2] == [stage, field])
         original, row[column] = row[column], token
         with self.subTest(field=field), self.assertRaises(ValueError):
            self.validate(self.rows)
         row[column] = original

   def test_numeric_syntax(self) -> None:
      """Reject ambiguous or unbounded arithmetic inputs."""
      for token in ("", " ", "-1", "+1", "NaN", "Infinity", "1e-3", "1.0000000000001", "1_", "1,0", ">1"):
         with self.subTest(token=token), self.assertRaises(ValueError):
            cold.upper("post", token, "0.1")
         with self.subTest(token=token), self.assertRaises(ValueError):
            cold.upper("post", "9", token)
