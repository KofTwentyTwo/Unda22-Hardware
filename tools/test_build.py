"""Exercise non-destructive failure cases against the actual review snapshot."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify_build as review


class BuildMutationTests(unittest.TestCase):
   """Confirm that plausible stale exports and wrong parts stop a review."""

   def test_snapshot_mutations(self) -> None:
      """Substitute in-memory manufacturing defects without touching the originals."""
      inputs = review.inputs()
      with tempfile.TemporaryDirectory() as workspace:
         target = Path(workspace) / "changed"
         for path, old, new in (
            ("Core/fabrication/Core-A-F_Cu.gtl", b"", b"M02*\n"),
            ("Core/Placement.csv", b"top,smt", b"top,manual"),
            ("VU/BOM.csv", b",OPA4197ID,fit", b",OPA1688IDR,fit"),
            ("Power/fabrication/Unda22-Power-PTH.drl", b"C1.600", b"C1.100"),
            ("DockCoupon/contacts.csv", b"AMP_12", b"PLAYER_12"),
         ):
            key = "hardware/boards/" + path
            original = inputs[key].read_bytes()
            self.assertIn(old, original)
            target.write_bytes(original.replace(old, new, 1) if old else new)
            with self.subTest(path=path), patch.object(review, "inputs", return_value=inputs | {key: target}), self.assertRaises(ValueError):
               review.check_manifest()

   def test_substitution(self) -> None:
      """Ensure an incompatible IC fails even before hash checking."""
      reader = review.rows

      def replace_ic(path: Path) -> list[dict[str, str]]:
         entries = reader(path)
         if path.name == "BOM.csv":
            for item in entries:
               if item["mpn"] == "OPA4197ID":
                  item["mpn"] = "OPA1688IDR"
         return entries

      with patch.object(review, "rows", side_effect=replace_ic), self.assertRaisesRegex(ValueError, "schematic part"):
         review.parts("VU")

   def test_mapping(self) -> None:
      """A physically reversed signal row must stop the continuity review."""
      with patch.object(review, "PAIR", tuple(range(1, 11))), self.assertRaisesRegex(ValueError, "pin map"):
         review.check_contacts()
