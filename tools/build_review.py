"""Build the BENCH-01 engineering review package without enabling manufacture."""

import csv
import hashlib
import logging
from pathlib import Path

import verify_build as review
from build_downloads import ROOT, archive

OUT = ROOT / "out/BENCH-01"


def save_table(path: Path, rows: list[dict[str, str]]) -> None:
   """Export BOM references by article, keeping fixtures and excluded material separate."""
   with path.open("w", encoding="utf-8", newline="") as stream:
      table = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
      table.writeheader()
      table.writerows(rows)


def build() -> None:
   """Generate the engineering review kit, retaining independent source and fixture records."""
   parts = review.verify()
   review.check_manifest()
   digest = hashlib.sha256(review.MANIFEST.read_bytes()).hexdigest()
   if f"Manifest SHA-256 = {digest}" not in (ROOT / "docs/hardware-review.md").read_text(encoding="utf-8"):
      raise ValueError("Review index does not identify this build")
   OUT.mkdir(parents=True, exist_ok=True)
   files = review.inputs()
   files[review.MANIFEST.relative_to(ROOT).as_posix()] = review.MANIFEST
   for path in (
      "docs/readiness.md",
      "docs/hardware-review.md",
      "CONTRIBUTING.md",
      "README.md",
      "tools/check_design.py",
      "tools/check_u_case.py",
      "tools/verify_build.py",
      "tools/build_downloads.py",
      "tools/build_review.py",
      "tools/test_build.py",
      "tools/fuzz_planner.py",
      "media/film/dock_parts.py",
      "website/series-a.js",
      "website/dock.js",
      "website/u-case.js",
   ):
      files[path] = ROOT / path
   for label, roles in (("assembly", {"fit", "smt", "manual"}), ("fixture", {"fixture"}), ("excluded", {"exclude"})):
      path = OUT / f"{label}-BOM.csv"
      save_table(path, [row for row in parts if row["assembly"] in roles])
      files[path.name] = path
   archive(OUT / "Unda22-BENCH-01-HOLD.zip", files, "Six board designs, seven boards. See docs/readiness.md and docs/hardware-review.md. No energized configuration.\nBuild manifest SHA-256 " + digest)
   logging.getLogger(__name__).info("Manifest %s", digest)


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   build()
