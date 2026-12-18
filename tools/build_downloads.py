"""Package the mechanical studies and controlled board review files reproducibly."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "website/downloads"
LEGAL = ("LICENSE", "LICENSING.md", "LICENSES/CC-BY-4.0.txt", "LICENSES/CERN-OHL-P-2.0.txt")
COMMON = ("mechanical/cad", "design/industrial/*.json", "design/industrial/README.md", "design/industrial/family.svg")
FORMATS = {".py", ".ps1", ".stl", ".step", ".dxf", ".csv", ".json", ".md", ".txt", ".svg", ".scad"}


def collect(*patterns: str) -> dict[str, Path]:
   """Require input matches and exclude caches, archives and unrelated media."""
   files = {}
   for pattern in patterns:
      paths = [p for hit in ROOT.glob(pattern) for p in (hit.rglob("*") if hit.is_dir() else [hit]) if p.is_file() and (p.name == "LICENSE" or p.suffix.lower() in FORMATS)]
      if not paths:
         raise FileNotFoundError(pattern)
      for path in paths:
         files[path.relative_to(ROOT).as_posix()] = path
   return files


def member_info(name: str) -> ZipInfo:
   """Use a fixed host identifier, timestamp and file mode on both Unix and Windows."""
   meta = ZipInfo(name)
   meta.create_system = 3
   meta.external_attr = 0o100644 << 16
   return meta


def archive(path: Path, files: dict[str, Path], note: str) -> None:
   """Normalize ZIP metadata and verify the member list, checksums and CRCs before replacing."""
   path.parent.mkdir(parents=True, exist_ok=True)
   temp = path.with_suffix(".zip.tmp")
   entries = files | collect(*LEGAL)
   sums = []
   with ZipFile(temp, "w") as bundle:
      for name, source in sorted((entries | {"READ-FIRST.txt": None}).items()):
         data = source.read_bytes() if source else ("UNDA22 / ENGINEERING REVIEW ONLY / HOLD\n" + note + "\nNo order, energization or release authorized. See LICENSING.md.\n").encode()
         bundle.writestr(member_info(name), data, compress_type=ZIP_DEFLATED)
         sums.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
      bundle.writestr(member_info("SHA256SUMS"), "".join(sums))
   with ZipFile(temp) as bundle:
      if bundle.testzip() or set(bundle.namelist()) != {*entries, "READ-FIRST.txt", "SHA256SUMS"}:
         raise ValueError(path)
      for member in bundle.read("SHA256SUMS").decode().splitlines():
         digest, name = member.split("  ", 1)
         if hashlib.sha256(bundle.read(name)).hexdigest() != digest:
            raise ValueError(name)
   temp.replace(path)
   logging.getLogger(__name__).info("%s / %d source files", path.name, len(entries))


def build() -> None:
   """Prepare all six local downloads without relying on previous archives or a render cache."""
   logging.basicConfig(level=logging.INFO)
   legacy = "Archived geometry. Use the U-Case study for current fit checks."
   archive(SITE / "Series-A-fit.zip", collect("mechanical/fit-study", "mechanical/rail-study", "manufacturing/print-files", *COMMON), legacy)
   panels = collect("design/legacy/panels")
   archive(SITE / "Unda22-panels.zip", {p.name: p for p in panels.values()}, legacy)
   samples = collect("manufacturing/u-case/1-bay/rail-gauge-*.stl", "manufacturing/u-case/controls/fit-strip.stl")
   if {p.name for p in samples.values()} != {"rail-gauge-1.4.stl", "rail-gauge-1.6.stl", "fit-strip.stl"}:
      raise ValueError("Unexpected gauge set")
   archive(SITE / "Unda22-print-samples.zip", {p.name: p for p in samples.values()}, "Print at 1:1 in millimetres. Check rail and control fits before printing a case.")
   archive(SITE / "Unda22-stock-case.zip", collect("manufacturing/u-case", "mechanical/u-case", "tools/check_u_case.py", *COMMON), "See manufacturing/u-case/README.md for the unpowered fit sequence.")
   archive(SITE / "Unda22-dock.zip", collect("manufacturing/dock", "mechanical/dock", "mechanical/u-case/*/rear-blank.step", *COMMON), "See manufacturing/dock/README.md. Connector openings are provisional.")
   covers = collect("media/film/dock_parts.py", "mechanical/cad/requirements.txt", "design/industrial/*.json", "mechanical/dock/rack-3.step", "mechanical/dock/carrier.step")
   covers["slice-estimates.csv"] = ROOT / "manufacturing/bridge-covers/slice-estimates.csv"
   covers["README.md"] = ROOT / "manufacturing/bridge-covers/README.md"
   for ext, folder in (("step", "mechanical"), ("stl", "manufacturing")):
      covers[f"desk/desk-5.{ext}"] = ROOT / f"{folder}/dock/desk-5.{ext}"
      for part in ("left", "right", "bridge"):
         covers[f"rack/{part}.{ext}"] = ROOT / f"{folder}/bridge-covers/{part}.{ext}"
   for mark in ("Unda22-white.svg", "Unda22-symbol-white.svg"):
      covers[f"marks/{mark}"] = ROOT / "website/brand" / mark
   archive(SITE / "Unda22-bridge-covers.zip", covers, "Cover fit samples only. See README.md. Marks are for internal layout review.")


if __name__ == "__main__":
   build()
