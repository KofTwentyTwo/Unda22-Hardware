"""Exercise actual review inputs without mutating or authorizing the tracked kit."""

import csv
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

from kit import build, check_bom, check_fit, manifest
from paths import DESK, KIT, NETS, budget, expected, table, trace, verify_ipc, verify_pins


class DockTests(unittest.TestCase):
   """Recheck electrical identity and demonstrate that meaningful faults are caught."""

   def setUp(self) -> None:
      """Use only temporary copies for mutations."""
      scratch = tempfile.TemporaryDirectory()
      self.addCleanup(scratch.cleanup)
      self.root = Path(scratch.name)

   def test_real_budget(self) -> None:
      """Both amp paths exceed the allocation even with initial contact figures."""
      rows = list(csv.DictReader(budget().splitlines()))
      self.assertEqual(len(rows), 8)
      self.assertEqual([(r["route"], r["contact_each_mohm"]) for r in rows if r["outcome"] == "outside"], [(route, case) for route in ("DeskBridge", "RackBridge") for case in ("20", "30")])
      for row in rows:
         self.assertEqual(row["outcome"], "outside" if row["branch"] == "Amp" else "unverified")

   def test_bridge_identity(self) -> None:
      """Catch the rack channel permutation and the opposite installed end."""
      (self.root / "checks").mkdir()
      (self.root / "checks/connectivity.xml").write_bytes((DESK / "checks/connectivity.xml").read_bytes())
      for name in ("contacts.csv", "placement.csv", "BOM.csv"):
         (self.root / name).write_bytes((DESK / name).read_bytes())
      verify_pins(self.root, True)
      for name, old, new in (("contacts.csv", "J2,1,A1", "J2,1,A2"), ("placement.csv", "57.65", "10.0"), ("BOM.csv", "J1 J2,2", "J1 J2,1")):
         original = (DESK / name).read_text(encoding="utf-8")
         (self.root / name).write_text(original.replace(old, new), encoding="utf-8")
         with self.subTest(name=name), self.assertRaises(ValueError):
            verify_pins(self.root, True)
         (self.root / name).write_text(original, encoding="utf-8")

   def test_broken_trace(self) -> None:
      """A missing segment on any net breaks its component-to-component path."""
      original = (DESK / "DeskBridge.kicad_pcb").read_text(encoding="utf-8")
      board = self.root / f"{self.root.name}.kicad_pcb"
      for number, net in enumerate(NETS, 1):
         section = next(line for line in original.splitlines() if line.startswith("(segment") and line.endswith(f"(net {number}))"))
         board.write_text(original.replace(section, ""), encoding="utf-8")
         with self.subTest(net=net), self.assertRaises(ValueError):
            trace(self.root, expected(True))

   def test_ipc(self) -> None:
      """Reject incorrect IPC contacts, units, access, holes and alignment marks."""
      text = (DESK / "checks/DeskBridge.d356").read_text(encoding="ascii")
      for old, new in (("327/A1 ", "327/A2 "), ("CUST 0", "CUST 1"), ("X+005413", "X+005513"), ("D0472PA00", "D0472UA00"), ("X0118Y0748", "X0001Y0001"), ("A01X+005413", "A02X+005413"), ("D0945UA00", "D0945PA00"), ("FID3", "FID2")):
         bad = self.root / "bad.d356"
         self.assertIn(old, text)
         bad.write_text(text.replace(old, new, 1), encoding="ascii")
         with self.subTest(old=old), self.assertRaises(ValueError):
            verify_ipc(bad)

   def test_assembly(self) -> None:
      """A missing second coupon must invalidate both inventory and manifest."""
      path = self.root / "assembly.csv"
      data = (KIT / "assembly.csv").read_bytes()
      path.write_bytes(data)
      check_bom(path)
      before = manifest({"assembly.csv": path})
      path.write_bytes(data.replace(b"DC,2,board", b"DC,1,board"))
      with self.assertRaises(ValueError):
         check_bom(path)
      self.assertNotEqual(before, manifest({"assembly.csv": path}))
      self.assertEqual(len(table(path)), 9)

   def test_joint_sweep(self) -> None:
      """Insufficient, missing and weakened allowances must halt the handoff."""
      path = self.root / "fit.csv"
      data = (KIT / "fixture/fit.csv").read_bytes()
      row = b"Joint path after XY allowance,0.100,0.1000"
      self.assertIn(row, data)
      for changed in (row.replace(b"0.1000", b"0.0999"), row.replace(b"0.100,", b"0.050,"), row.replace(b"0.1000", b"inf"), b""):
         path.write_bytes(data.replace(row, changed))
         with self.subTest(changed=changed), self.assertRaises(ValueError):
            check_fit(path)

   def test_portable_package(self) -> None:
      """Keep host identifiers, file modes, compression and clocks out of the final hash."""
      archive = self.root / "trial.zip"
      build(archive)
      with ZipFile(archive) as trial:
         for info in trial.infolist():
            with self.subTest(member=info.filename):
               self.assertEqual(info.create_system, 3)
               self.assertEqual(info.external_attr, 0o100644 << 16)
               self.assertEqual(info.compress_type, ZIP_STORED)
               self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
