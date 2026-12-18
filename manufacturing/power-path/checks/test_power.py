"""Exercise physical-path, allocation and change-control failures."""

import csv
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import kit
import loss


class PowerPathTests(unittest.TestCase):
   """Keep invalid inputs and engineering results out of release states."""

   def test_round_trip(self) -> None:
      """Check path sums independently, including four port legs."""
      for span, wide, mv in (("AmpDesk", 39.30, 161.122935), ("AmpRack", 384.0, 183.796759)):
         paths = loss.board("AmpPort") * 2 + loss.board(span)
         for width, length in ((3.6, 111), (6.0, wide)):
            distances = [abs(x - u) + abs(y - v) for (x, y), (u, v), w in paths if w == width]
            self.assertAlmostEqual(sum(distances) / 1e6, length)
         data = [r for r in csv.DictReader(io.StringIO(loss.report())) if r["span"] == span]
         rows = {r["case"]: r for r in data}
         self.assertAlmostEqual(float(rows["one_face"]["drop_mV"]), mv, places=5)
         self.assertAlmostEqual(float(rows["legacy_j7"]["drop_mV"]), mv + 40, places=5)
         self.assertEqual({k for k, v in rows.items() if v["decision"] == "reject"}, {"contact_drift", "legacy_j7"})
         self.assertLess(float(rows["hot"]["drop_mV"]), mv)
         self.assertEqual(len(data), 5)

   def test_mutations(self) -> None:
      """Reject missing strokes, polarity, aperture, coordinate, unit or layer edits."""
      plot = (kit.BRIDGE / "AmpRack/fabrication/AmpRack-F_Cu.gtl").read_bytes().decode()
      for before, after in (
         ("X221000000Y-6750000D01*", ""),
         ("AMP_12", "AMP_RET"),
         ("3.600000", "3.500000"),
         ("X11750000", "X11750001"),
         ("%MOMM*%", "%MOIN*%"),
         ("L1,Top", "L2,Bot"),
         ("%LPD*%", "%LPC*%"),
         ("%TO.P", "%TOXP"),
         ("M02*", "M02*\nM02*"),
      ):
         with self.subTest(edit=before), self.assertRaises(ValueError):
            loss.extract("AmpRack", "F", plot.replace(before, after, 1))

   def test_variant_controls(self) -> None:
      """Reject changed counts, active parts, variant substitution and dropped checks."""
      with tempfile.TemporaryDirectory() as root:
         path = Path(root) / "mutation.csv"
         sample = (kit.KIT / "assembly.csv").read_bytes()
         for before, after in ((b"AmpPort,2", b"AmpPort,1"), (b"hold", b"approved"), (b"Desk,", b"Rack,"), (b"970080354", b"unqualified")):
            path.write_bytes(sample.replace(before, after, 1))
            with self.subTest(edit=before), self.assertRaises(ValueError):
               kit.assembly(path)
         checks = (kit.KIT / "interfaces/fit.csv").read_bytes()
         for change in (checks.replace(b"0.0450", b"nan", 1), checks.replace(b"0.0450", b"0.0449", 1), checks.splitlines(keepends=True)[0]):
            path.write_bytes(change)
            with self.assertRaises(ValueError):
               kit.fit(path)

   def test_identity(self) -> None:
      """Reject stale bytes and reviews attached to another ledger."""
      sources = kit.verify()
      with tempfile.TemporaryDirectory() as directory:
         bad = Path(directory) / "bad"
         bad.write_bytes(b"stale\n")
         for field in ("MANIFEST", "REVIEW"):
            with self.subTest(field=field), patch.object(kit, "inputs", return_value=sources), patch.object(kit, field, bad), self.assertRaisesRegex(ValueError, "Inputs changed" if field == "MANIFEST" else "Review belongs"):
               kit.verify()
