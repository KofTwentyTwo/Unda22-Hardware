"""Bind the P2 engineering review and build a local HOLD copy. SPDX-License-Identifier: MIT."""

import argparse
import csv
import hashlib
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

KIT = Path(__file__).resolve().parents[1]
ROOT = KIT.parents[1]
MANIFEST = KIT / "POWER-02.sha256"
REVIEW = KIT / "review.md"
OUT = ROOT / "out/POWER-02/Unda22-POWER-02-HOLD.zip"
SHARED = (
   "LICENSE",
   "LICENSING.md",
   "LICENSES/CERN-OHL-P-2.0.txt",
   "LICENSES/CC-BY-4.0.txt",
   "hardware/system.json",
   "design/industrial/u-case-1.json",
   "design/industrial/dock.json",
   "hardware/boards/Power/BOM.csv",
   "hardware/integration/README.md",
   "manufacturing/power-path/loop.csv",
   "manufacturing/power-path/POWER-01.sha256",
)
LOG = logging.getLogger(__name__)
J7_MA = 1600
ALLOWED_MV = 200
MAX_MOHM = 125
PASSIVE_MOHM = 32
POST_MOHM = 10
GUARD_MOHM = 30
PAIR_MOHM = 6
CHOKES_MOHM = 1.4 + 3.8
RESERVE_MOHM = 10


def require(valid: bool, msg: str) -> None:
   """Reject incomplete or mismatched evidence with optimizations enabled."""
   if not valid:
      raise ValueError(msg)


def drop(copper: float, post: float = POST_MOHM, reserve: float = RESERVE_MOHM) -> float:
   """Calculate a positive round trip at the full total current in mV."""
   require(min(copper, post, reserve) > 0, "Invalid allocation")
   return (copper + 4 * post + GUARD_MOHM + PAIR_MOHM + CHOKES_MOHM + reserve) * J7_MA / 1000


def budget() -> None:
   """Check the 85 °C one-face sensitivities, individual ceilings and exclusions."""
   spec = json.loads((ROOT / "hardware/system.json").read_bytes())
   require(spec["modules"]["Amp"] == [2, "J7", J7_MA], "J7 allocation")
   require(sum(x[2] for x in spec["modules"].values()) == spec["budget_mA"], "Shared allocation")
   require(drop(PASSIVE_MOHM) <= ALLOWED_MV == MAX_MOHM * J7_MA / 1000, "Ceiling")
   with (ROOT / "manufacturing/power-path/loop.csv").open(encoding="ascii", newline="") as src:
      data = [r for r in csv.DictReader(src) if r["case"] == "one_face"]
   require(sorted(r["span"] for r in data) == ["AmpDesk", "AmpRack"], "Missing bridge")
   for r in data:
      copper = float(r["copper_total_mohm"])
      require(r["copper_C"] == "85" and r["faces_counted"] == "1" and 0 < copper <= PASSIVE_MOHM, "Copper")
      require(float(r["guard_incl_joints_mohm"]) == GUARD_MOHM and float(r["per_post_mohm"]) == POST_MOHM, "Legacy sensitivity")
      require(drop(copper) <= ALLOWED_MV < drop(copper, reserve=40), "Recheck header exclusion")
      LOG.info("%s one-face %.3f mV. Unverified.", r["span"], drop(copper))


def inputs() -> dict[str, Path]:
   """Collect the circuit, calculations and the exact shared dependencies needed to reproduce them."""
   sources = [ROOT / name for name in SHARED]
   for path in KIT.rglob("*"):
      if path in (MANIFEST, REVIEW) or "__pycache__" in path.parts or path.suffix == ".kicad_prl" or path.is_relative_to(KIT / "circuit/build"):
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
   budget()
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
   data["READ-FIRST.txt"] = b"Unda22 POWER-02 HOLD. Read manufacturing/power-02/README.md. No fabrication, power or shipment.\n"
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
