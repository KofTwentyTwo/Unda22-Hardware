"""Exercise P2 exclusions and ledger integrity. SPDX-License-Identifier: MIT."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from kit import ALLOWED_MV, KIT, MANIFEST, PASSIVE_MOHM, REVIEW, ROOT, budget, build, drop, inputs, ledger, verify


class ReviewTests(unittest.TestCase):
   """Bind release holds, polarity-sensitive inputs and reproducibility."""

   def test_budget(self) -> None:
      """Aging contacts and extra headers can consume the entire margin."""
      budget()
      self.assertAlmostEqual(drop(PASSIVE_MOHM), 197.12)
      self.assertGreater(drop(29.872974, post=15), ALLOWED_MV)
      self.assertGreater(drop(15.701835, reserve=40), ALLOWED_MV)
      self.assertLess(drop(29.872974), ALLOWED_MV)
      with self.assertRaises(ValueError):
         drop(-1.0)

   def test_contents(self) -> None:
      """Treat the engineering judgment as a separate record tied to the inputs."""
      files = verify()
      self.assertEqual(ledger(files), MANIFEST.read_bytes())
      self.assertNotIn(REVIEW, files.values())
      self.assertNotIn(MANIFEST, files.values())
      for item in ("simulation/results.csv", "simulation/alternative.inc", "circuit/BOM.csv", "circuit/AmpCut.kicad_sch", "demand/demand.py", "magnetics/chokes.py", "controls/study.py"):
         self.assertIn(KIT / item, files.values())
      self.assertIn(ROOT / "hardware/system.json", files.values())
      renamed = inputs()
      renamed["fake"] = renamed.pop(next(iter(renamed)))
      self.assertNotEqual(ledger(renamed), MANIFEST.read_bytes())

   def test_archive(self) -> None:
      """Ensure local handoffs are reproducible and explicit about the hold."""
      with TemporaryDirectory() as folder:
         a, b = (Path(folder) / name for name in ("first.zip", "second.zip"))
         build(a)
         build(b)
         self.assertEqual(a.read_bytes(), b.read_bytes())
         with ZipFile(a) as src:
            self.assertIn(b"POWER-02 HOLD", src.read("READ-FIRST.txt"))
            self.assertEqual(src.read(REVIEW.relative_to(ROOT).as_posix()), REVIEW.read_bytes())
