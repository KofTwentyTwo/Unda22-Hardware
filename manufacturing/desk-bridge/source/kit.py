"""Validate and package one DOCK-02 engineering review without releasing a build."""

import argparse
import hashlib
import logging
import math
from pathlib import Path
from zipfile import ZipFile, ZipInfo

from paths import COUPON, DESK, HEADER, KIT, ROOT, SOCKET, budget, require, table

MANIFEST = KIT / "DOCK-02.sha256"
REVIEW = KIT / "review.md"
OUT = ROOT / "out/DOCK-02/Unda22-DOCK-02-HOLD.zip"
SHARED = (
   "LICENSE",
   "LICENSING.md",
   "LICENSES/CERN-OHL-P-2.0.txt",
   "LICENSES/CC-BY-4.0.txt",
   "hardware/system.json",
   "hardware/boards/check_handoff.py",
   "hardware/boards/interconnect/generate.py",
   "hardware/boards/interconnect/verify_cam.py",
   "hardware/boards/RackBridge/contacts.csv",
   "hardware/boards/RackBridge/RackBridge.kicad_pcb",
   "manufacturing/bridge-covers/README.md",
   "manufacturing/dock/README.md",
   "mechanical/cad/slice_trials.ps1",
   "mechanical/cad/requirements.txt",
   "design/industrial/dock.json",
   "design/industrial/u-case-1.json",
   "mechanical/dock/desk-2.step",
   "mechanical/dock/carrier.step",
)
PARTS = {
   "DB": (1, "DeskBridge 01"),
   "DC": (2, "DockCoupon 01"),
   "DB.J1+J2": (2, HEADER),
   "DC.J1": (2, SOCKET),
   "FRAME": (1, "FRAME-02"),
   "SPACER": (4, "SP-02"),
   "CLAMP": (8, "SPE-M2-5-LC"),
   "FOOT": (8, "SSHS-M2.5-8-SD"),
   "NUT": (8, "SHNS-M2.5"),
}
LOG = logging.getLogger(__name__)


def check_bom(path: Path) -> None:
   """Count each coupon and both halves of both mated pairs exactly once."""
   needed = PARTS.copy()
   for row in table(path):
      require(needed.pop(row["Item"]) == (int(row["Quantity"]), row["Part"]), "Assembly quantity or part")
      require(row["Status"] == "hold", "Unexpected release status")
      if not row["Drawing"].startswith("https://"):
         drawing = (KIT / row["Drawing"]).resolve()
         require(drawing.is_relative_to(ROOT) and drawing.is_file(), "Missing drawing")
   require(not needed, f"Missing items {sorted(needed)}")


def check_fit(path: Path) -> None:
   """Check the recorded CAD floors, including the full solder and card trajectory."""
   floors = {
      "Upper coupon drop to ledge": 0.35,
      "Upper joint sweep to rib": 0.375,
      "Lower joint sweep to window": 0.30,
      "Joint path after XY allowance": 0.10,
      "Ledge after XY allowance": 0.15,
      "M2 to DeskBridge tracks": 0.60,
      "Spacer to connector envelope": 0.45,
      "W access to frame": 1.0,
      "Power post access to frame": 1.57,
      "Bridge power post access to frame": 7.40,
   }
   seen = set()
   for row in table(path):
      name = row["nominal_CAD_check"]
      limit, result = float(row["minimum_mm"]), float(row["result_mm"])
      require(name and name not in seen and math.isfinite(result) and result >= limit > 0, f"Invalid fit measurement {name}")
      require(limit >= floors.get(name, 0), f"Reduced floor {name}")
      seen.add(name)
   require(floors.keys() <= seen, "Missing fit check")


def inputs() -> dict[str, Path]:
   """Include only the desktop kit, its coupon and named comparison dependencies."""
   files = [ROOT / part for part in SHARED]
   for folder in (KIT, COUPON):
      for path in folder.rglob("*"):
         if path in (MANIFEST, REVIEW) or "__pycache__" in path.parts or path.suffix == ".kicad_prl":
            continue
         require(not path.is_symlink() and path.resolve().is_relative_to(ROOT), "Indirect input")
         if path.is_file():
            require(not path.name.startswith((".", "~")) and path.suffix.lower() not in {".zip", ".bak", ".log", ".lck", ".tmp", ".pyc"}, f"Unexpected file {path}")
            files.append(path)
   for path in files:
      require(path.resolve() == path and path.is_file(), f"Invalid build input {path}")
   return {p.relative_to(ROOT).as_posix(): p for p in sorted(files, key=lambda f: f.as_posix())}


def manifest(files: dict[str, Path]) -> bytes:
   """Return an exact LF-terminated file ledger."""
   return "".join(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {name}\n" for name, path in files.items()).encode()


def verify(*, record: bool = False) -> dict[str, Path]:
   """Check the routing, fitted parts, reference data and review binding."""
   check_bom(KIT / "assembly.csv")
   check_fit(KIT / "fixture/fit.csv")
   for board in (DESK, COUPON):
      checks = board / "checks"
      require("ERC messages: 0  Errors 0  Warnings 0" in (checks / "ERC.txt").read_text(encoding="utf-8"), board.name + " ERC")
      drc = (checks / "DRC.txt").read_text(encoding="utf-8")
      require(all(f"Found 0 {kind}" in drc for kind in ("DRC violations", "unconnected pads", "Footprint errors")), board.name + " DRC")
      require((checks / "CAM.txt").read_text(encoding="utf-8").startswith(board.name + " 01"), board.name + " CAM")
   require((KIT / "budget.csv").read_bytes() == budget().encode(), "Regenerate and review the routed loss table")
   files = inputs()
   ledger = manifest(files)
   digest = hashlib.sha256(ledger).hexdigest()
   if record:
      MANIFEST.write_bytes(ledger)
      LOG.info("Review required for manifest %s", digest)
      return files
   require(ledger == MANIFEST.read_bytes(), "DOCK-02 files differ from the reviewed manifest")
   require(f"Manifest SHA-256 = {digest}" in REVIEW.read_text(encoding="utf-8").splitlines(), "Review refers to another build")
   LOG.info("Verified %d files for %s", len(files), digest)
   return files


def entry(name: str) -> ZipInfo:
   """Use one portable Unix file mode and the ZIP epoch, independent of the build host."""
   info = ZipInfo(name)
   info.create_system = 3
   info.external_attr = 0o100644 << 16
   return info


def build(path: Path) -> None:
   """Use identical filenames inside the kit and compare each archived byte."""
   files = verify()
   files.update({file.relative_to(ROOT).as_posix(): file for file in (MANIFEST, REVIEW)})
   path.parent.mkdir(parents=True, exist_ok=True)
   tmp = path.with_suffix(".zip.tmp")
   with ZipFile(tmp, "w") as archive:
      note = b"UNDA22 / DOCK-02 / HOLD\nRead manufacturing/desk-bridge/README.md first. No ordering, power or release.\n"
      archive.writestr(entry("READ-FIRST.txt"), note)
      for name, file in sorted(files.items()):
         archive.writestr(entry(name), file.read_bytes())
   with ZipFile(tmp) as archive:
      require(archive.testzip() is None and archive.read("READ-FIRST.txt") == note, "Bad review package")
      for name, file in files.items():
         require(archive.read(name) == file.read_bytes(), f"Archive mismatch {name}")
   tmp.replace(path)
   LOG.info("%s SHA-256 %s", path.name, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   parser = argparse.ArgumentParser(description=__doc__)
   command = parser.add_mutually_exclusive_group()
   command.add_argument("--record", action="store_true", help="Write a proposed manifest after reviewing source and outputs")
   command.add_argument("--build", action="store_true", help="Verify and package the reviewed inputs")
   options = parser.parse_args()
   if options.build:
      build(OUT)
   else:
      verify(record=options.record)
