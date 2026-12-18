"""Confirm that single errors in real handoff files invalidate the review."""

import shutil
import tempfile
import unittest
from pathlib import Path

from verify_cam import HOME, RACK, verify


class PlotTests(unittest.TestCase):
   """Exercise the saved rack set. Keep every fault confined to a temporary directory."""

   def test_fabrication_faults(self) -> None:
      """Reject a moved key, swapped identity, narrow return, erased rail or small mask."""
      scenarios = [
         ("fabrication/AmpRack-NPTH.drl", "T2C3.400", "T2C2.400", "NPTH diameter"),
         ("fabrication/AmpRack-F_Cu.gtl", "%TO.P,J1,1", "%TO.P,J1,2", "X2 net"),
         ("fabrication/AmpRack-B_Cu.gbl", "6.000000*%", "5.900000*%", "plotted tracks"),
         ("fabrication/AmpRack-F_Cu.gtl", "%LPD*%", "%LPC*%", "polarity"),
         ("fabrication/AmpRack-B_Mask.gbs", "7.700000", "7.400000", "mask size"),
         ("fabrication/AmpRack-job.gbrjob", '"Thickness": 0.105', '"Thickness": 0.035', "Material stack"),
         ("contacts.csv", "AMP_RET", "AMP_12", "Contact ledger"),
         ("BOM.csv", "Bare only", "Populated", "Bare BOM"),
         ("placement.csv", "Top,15.000", "Top,15.100", "CAD datum"),
      ]
      with tempfile.TemporaryDirectory() as path:
         folder = Path(path) / RACK
         shutil.copytree(HOME / RACK, folder)
         verify(folder)
         for target, old, new, error in scenarios:
            with self.subTest(target=target):
               file = folder / target
               original = file.read_text(encoding="utf-8")
               self.assertIn(old, original)
               file.write_text(original.replace(old, new, 1), encoding="utf-8")
               try:
                  with self.assertRaisesRegex(ValueError, error):
                     verify(folder)
               finally:
                  file.write_text(original, encoding="utf-8")


if __name__ == "__main__":
   unittest.main()
