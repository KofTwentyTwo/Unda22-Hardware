"""Inspect, bind and reproduce the two cold POWER-01 variants. No release operation."""

import argparse
import csv
import hashlib
import logging
import math
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from loss import BRIDGE, KIT, ROOT, SPANS, report, require

MANIFEST = KIT / "POWER-01.sha256"
REVIEW = KIT / "review.md"
OUT = ROOT / "out/POWER-01/Unda22-POWER-01-HOLD.zip"
SHARED = (
   "LICENSE",
   "LICENSING.md",
   "LICENSES/CERN-OHL-P-2.0.txt",
   "LICENSES/CC-BY-4.0.txt",
   "design/industrial/dock.json",
   "design/industrial/u-case-1.json",
   "hardware/system.json",
   "hardware/boards/Power/BOM.csv",
   "hardware/boards/check_handoff.py",
   "hardware/boards/interconnect/generate.py",
   "mechanical/cad/requirements.txt",
   "mechanical/dock/desk-2.step",
   "mechanical/bridge-covers/left.step",
   "mechanical/bridge-covers/right.step",
)
POSTS = {"970080354": 4, "SSHS-M3-5": 8, "SSHS-M2.5-6-SD": 8, "SEAT-01": 2}
FIT_ROWS = 60
LOG = logging.getLogger(__name__)


def rows(path: Path) -> list[dict[str, str]]:
   """Read with stable delimiters on either platform."""
   with path.open(encoding="utf-8", newline="") as src:
      return list(csv.DictReader(src))


def assembly(path: Path) -> None:
   """Reconcile the physical order codes, variant counts and native board records."""
   expected = {}
   for name, quantity, variant in (("AmpDesk", 1, "Desk"), ("AmpRack", 1, "Rack"), ("AmpPort", 2, "Both")):
      bom = BRIDGE / name / "BOM.csv"
      (part,) = rows(bom)
      require((part["Design"], part["Revision"], part["Quantity"], part["Population"]) == (name, "01", "1", "Bare only"), name + " board BOM")
      expected[name] = (variant, quantity, bom.relative_to(KIT).as_posix())
      checks = bom.parent / "checks"
      require("ERC messages: 0  Errors 0  Warnings 0" in (checks / "ERC.txt").read_bytes().decode(), name + " ERC")
      drc = (checks / "DRC.txt").read_bytes().decode()
      require(all(f"Found 0 {kind}" in drc for kind in ("DRC violations", "unconnected pads", "Footprint errors")), name + " DRC")
      require((checks / "CAM.txt").read_bytes().startswith(f"{name} 01 |".encode()), name + " CAM review")
   parts = POSTS.copy()
   references = set()
   for part in rows(KIT / "interfaces/BOM.csv"):
      key = part["Part"]
      refs = part["Reference"].split()
      require(parts.pop(key, None) == int(part["Quantity_per_span"]) == len(set(refs)) == len(refs) and not references.intersection(refs), "Seat or joint count")
      references.update(refs)
      expected[key] = ("Both", len(refs), "interfaces/BOM.csv")
   require(not parts, "Missing joint hardware")
   for item in rows(path):
      require(item["Status"] == "hold" and expected.pop(item["Design"], None) == (item["Variant"], int(item["Quantity"]), item["Source"]), "Assembly variant, quantity or authorization")
   require(not expected, "Incomplete assembly")


def fit(path: Path) -> None:
   """Require every recorded floor including the asymmetric key and cover sweeps."""
   data = rows(path)
   names = {(r["Group"], r["Check"]) for r in data}
   require(len(names) == len(data) == FIT_ROWS, "Missing or repeated fit")
   for row in data:
      value = float(row["Calculated_mm"])
      require(math.isfinite(value) and value >= float(row["Floor_mm"]) > 0, f"Fit {row['Check']}")
   for span in SPANS:
      for end in ("J1", "J2"):
         require((span + " " + end, "Guide radial room (-8.6, 7.6)") in names, "Missing third guide")


def inputs() -> dict[str, Path]:
   """Collect both studies and the exact shared dependencies needed to reproduce them."""
   sources = [ROOT / name for name in SHARED]
   for path in KIT.rglob("*"):
      if path in (MANIFEST, REVIEW) or "__pycache__" in path.parts or path.suffix == ".kicad_prl" or path.is_relative_to(KIT / "protection/build"):
         continue
      require(not path.is_symlink() and path.resolve().is_relative_to(ROOT), "Indirect input")
      if path.is_file():
         require(not path.name.startswith((".", "~")) and path.suffix.lower() not in {".zip", ".bak", ".log", ".lck", ".tmp", ".pyc"}, f"Unexpected input {path}")
         sources.append(path)
   for path in sources:
      require(path.resolve() == path and path.is_file(), f"Invalid input {path}")
   return {p.relative_to(ROOT).as_posix(): p for p in sorted(sources, key=Path.as_posix)}


def ledger(files: dict[str, Path]) -> bytes:
   """Bind each relative path as well as the exact bytes."""
   return "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {name}\n" for name, p in files.items()).encode()


def verify(*, record: bool = False) -> dict[str, Path]:
   """Exclude the decision record that references the ledger hash."""
   assembly(KIT / "assembly.csv")
   fit(KIT / "interfaces/fit.csv")
   require(report().encode() == (KIT / "loop.csv").read_bytes(), "Review changed loop model")
   files = inputs()
   content = ledger(files)
   digest = hashlib.sha256(content).hexdigest()
   if record:
      MANIFEST.write_bytes(content)
      LOG.info("Proposed new ledger. Review required.")
   else:
      require(content == MANIFEST.read_bytes(), "Inputs changed since review")
      review = REVIEW.read_bytes().decode()
      require(f"Manifest SHA-256 = {digest}" in review.splitlines(), "Review belongs to another revision")
      for stage in ("Prototype", "Power", "Qualification", "Production"):
         require(any(row.startswith(f"| {stage} | Hold") and f"| {digest} | Pending |" in row for row in review.splitlines()), f"Missing hold for {stage}")
   LOG.info("%s files, manifest %s", len(files), digest)
   return files


def build(path: Path) -> None:
   """Publish only an uncompressed, verified and deterministic local review copy."""
   files = verify()
   data = {name: p.read_bytes() for name, p in files.items()}
   expected = "".join(f"{hashlib.sha256(raw).hexdigest()}  {name}\n" for name, raw in data.items()).encode()
   require(expected == MANIFEST.read_bytes(), "Input changed during build")
   for source in (MANIFEST, REVIEW):
      data[source.relative_to(ROOT).as_posix()] = source.read_bytes()
   data["READ-FIRST.txt"] = b"Unda22 POWER-01 HOLD. Read manufacturing/power-path/README.md. No fabrication, power or shipment.\n"
   path.parent.mkdir(parents=True, exist_ok=True)
   with TemporaryDirectory(dir=path.parent) as work:
      tmp = Path(work) / path.name
      with ZipFile(tmp, "w") as archive:
         for name, raw in sorted(data.items()):
            item = ZipInfo(name)
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, raw)
      with ZipFile(tmp) as archive:
         require(archive.namelist() == sorted(data) and all(archive.read(n) == raw for n, raw in data.items()), "Archive mismatch")
      tmp.replace(path)
   LOG.info("%s SHA-256 %s", path.name, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   parser = argparse.ArgumentParser(description=__doc__)
   mode = parser.add_mutually_exclusive_group()
   mode.add_argument("--record", action="store_true", help="Write a proposed ledger. Invalidate the prior review.")
   mode.add_argument("--build", action="store_true", help="Recheck and create the HOLD archive")
   options = parser.parse_args()
   if options.build:
      build(OUT)
   else:
      verify(record=options.record)
