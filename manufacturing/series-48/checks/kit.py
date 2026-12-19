"""Seal a reviewed file list and assemble a deterministic desktop review kit. MIT.

The kit has no ready-for-order target. A seal establishes file identity only.
"""

import argparse
import csv
import hashlib
import io
import logging
import os
from collections import Counter
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from contracts import AMP, GAINS, LEVEL, MODES, REPO, ROOT, evidence, population, require, rows
from export import OUT, fingerprint

TOTAL_FIT, PRINTED_FIT = 19, 17
SEAL = ROOT / "source.sha256"
TARGET = REPO / "out/SERIES-48"
FIT = REPO / "out/S48-fit"
COMMON = (
   "LICENSE",
   "LICENSING.md",
   "LICENSES/CERN-OHL-P-2.0.txt",
   "LICENSES/CC-BY-4.0.txt",
   "hardware/boards/check_handoff.py",
   "manufacturing/u-case/controls.md",
   "manufacturing/u-case/README.md",
   "design/industrial/u-case-1.json",
   "design/industrial/series-a.json",
   "mechanical/cad/u_case.py",
   "mechanical/cad/requirements.txt",
   "mechanical/u-case/1-bay/rear-blank.step",
   "mechanical/u-case/2-bay/rear-blank.step",
   "manufacturing/u-case/quote-only-cover-201x160-2mm.dxf",
)
IGNORE = ("build", "out", "__pycache__", "node_modules")


def sources() -> dict[str, bytes]:
   """Read source and original dependencies, excluding temporary work."""
   files = {REPO / name for name in COMMON}
   for base in (ROOT, LEVEL, REPO / "manufacturing/u-case/controls", REPO / "mechanical/u-case/controls"):
      for folder, subfolders, items in os.walk(base):
         subfolders[:] = [s for s in subfolders if s not in IGNORE and not s.startswith(".") and not s.endswith("-backups")]
         for name in items:
            p = Path(folder) / name
            if name.startswith((".", "~")) or p == SEAL or p.suffix in (".log", ".kicad_prl", ".lck", ".tmp", ".pyc"):
               continue
            require(not p.is_symlink() and p.resolve().is_relative_to(base), "Unexpected source link")
            files.add(p)
   return {p.relative_to(REPO).as_posix(): p.read_bytes() for p in sorted(files, key=lambda p: p.as_posix())}


def digest(data: bytes) -> str:
   """Hash the exact exported bytes."""
   return hashlib.sha256(data).hexdigest()


def inventory(files: dict[str, bytes]) -> bytes:
   """List content hashes using paths relative to the archive root."""
   return "".join(f"{digest(files[n])}  {n}\n" for n in sorted(files)).encode()


def variants() -> bytes:
   """Keep the alternative populations apart by assembly ID."""
   table = io.StringIO(newline="")
   writer = csv.writer(table, lineterminator="\n")
   writer.writerow(["Assembly", "Board", "Ref", "Population", "Manufacturer", "Part", "Status"])
   for mode, boards in MODES.items():
      for gain in tuple(GAINS) if AMP[0] in boards else (None,):
         assembly = mode + ("-" + gain if gain else "")
         for (board, ref), data in sorted(population(mode, gain).items()):
            writer.writerow([assembly, board, ref, *data, "HOLD"])
   return table.getvalue().encode()


def quantities(populations: bytes) -> bytes:
   """Count a single complete configuration per column and omit unpopulated lines."""
   counts: dict[tuple[str, str], Counter[str]] = {}
   choices: dict[str, int] = {}
   for row in csv.DictReader(io.StringIO(populations.decode())):
      if row["Population"] == "DNP":
         continue
      require(row["Population"] == "FIT" and row["Status"] == "HOLD", "Unexpected assembly state")
      name = row["Assembly"]
      brand = row["Manufacturer"]
      maker = "Texas Instruments" if brand == "TI" else brand
      key = maker, row["Part"]
      counts.setdefault(key, Counter())[name] += 1
      choices[name] = choices.get(name, 0) + 1
   totals = {"Power1": 98, "Power2": 199, **{f"{mode}-{gain}": n for mode, n in (("Standalone", 278), ("Desk48", 444), ("Rack48", 444)) for gain in GAINS}}
   require(choices == totals, "Review count change against unit manifests")
   table = io.StringIO(newline="")
   writer = csv.writer(table, lineterminator="\n")
   writer.writerow(["Manufacturer", "Part", *totals, "Kind", "Status"])
   for (maker, code), values in sorted(counts.items()):
      kind = "Harness item" if maker == "Unda22" else "Component"
      writer.writerow([maker, code, *(values[name] for name in totals), kind, "HOLD"])
   return table.getvalue().encode()


def engineering(files: dict[str, bytes]) -> None:
   """Include local inspection and fit exports only on explicit request."""
   require((OUT / "inputs.sha256").read_text(encoding="utf8") == fingerprint(), "Rerun checks/export.py")
   for name, count in (("A48", 13), ("AmpInput", 12), ("AmpPanel", 10)):
      plots = sorted((OUT / name).glob(name + "-*"))
      require(len(plots) == count, "Review CAM set " + name)
      for plot in plots:
         files[f"inspection/{name}/{plot.name}"] = plot.read_bytes()
   for filename in ("checked.txt", "inputs.sha256"):
      files["inspection/" + filename] = (OUT / filename).read_bytes()
   items = rows(FIT / "parts.csv")
   require(len(items) == TOTAL_FIT and sum(r["Material"] == "polymer" for r in items) == PRINTED_FIT, "Mechanical study set")
   files["fit/parts.csv"] = (FIT / "parts.csv").read_bytes()
   for r in items:
      name = r["Part"]
      require(Path(name).name == name and name.replace("-", "").isalnum(), "Unsafe part name")
      for suffix in (".step", ".stl") if r["Material"] == "polymer" else (".step",):
         files["fit/" + name + suffix] = (FIT / (name + suffix)).read_bytes()


def package(full: bool, update: bool) -> None:
   """Check the seal and read back the complete archive."""
   evidence()
   files = sources()
   seal = inventory(files)
   if update:
      SEAL.write_bytes(seal)
   require(SEAL.read_bytes() == seal, "Source change. Review evidence before resealing.")
   files[SEAL.relative_to(REPO).as_posix()] = seal
   files["START-HERE.txt"] = (
      b"Unda22 Series 48  /  02  /  HOLD\n\nEngineering review only. No fabrication, order, energization or release.\n"
      b"Read manufacturing/series-48/README.md and review.md first.\n"
      b"The population index contains mutually exclusive alternatives. Never sum across assemblies.\n"
      b"For board-only review use the specified variant stencils. No approved machine rotations.\n"
      b"Fit samples, external source, harnesses, mechanical items and qualification are separate.\n"
   )
   files["variants-HOLD.csv"] = variants()
   files["quantities-HOLD.csv"] = quantities(files["variants-HOLD.csv"])
   if full:
      engineering(files)
   files["SHA256SUMS"] = inventory(files)
   TARGET.mkdir(exist_ok=True, parents=True)
   name = "Unda22-S48-HOLD.zip" if full else "Unda22-S48-source-HOLD.zip"
   path = TARGET / name
   with ZipFile(path, "w") as z:
      for key, data in sorted(files.items()):
         item = ZipInfo(key, (2026, 12, 19, 0, 0, 0))
         item.create_system = 3
         item.external_attr = 0o100644 << 16
         z.writestr(item, data, compress_type=ZIP_DEFLATED, compresslevel=9)
   with ZipFile(path) as z:
      require(z.testzip() is None and sorted(files) == sorted(z.namelist()), "ZIP integrity")
      require(all(z.read(n) == content for n, content in files.items()), "ZIP contents")
   for table in ("variants-HOLD.csv", "quantities-HOLD.csv"):
      (TARGET / table).write_bytes(files[table])
   (TARGET / (name + ".sha256")).write_bytes((digest(path.read_bytes()) + "  " + name + "\n").encode())
   logging.basicConfig(level=logging.INFO)
   logging.getLogger(__name__).info("%s %d files, verified %s", name, len(files), digest(path.read_bytes()))


if __name__ == "__main__":
   p = argparse.ArgumentParser(description=__doc__)
   p.add_argument("--seal", action="store_true", help="Refresh evidence hashes after source review")
   p.add_argument("--engineering", action="store_true", help="Include locally regenerated fit models and reviewed Amp CAM")
   args = p.parse_args()
   package(args.engineering, args.seal)
