"""Export inspected Amp CAM for local review using the project checkers.

SPDX-License-Identifier: MIT
"""

import hashlib
import importlib.util
import logging
import shutil
import sys
import tempfile
from pathlib import Path
from types import ModuleType

from contracts import BOARDS
from netread import RETAINED, inspect_boards

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT.parents[1] / "out/S48-inspection"


def verifier(folder: str) -> ModuleType:
   """Load each board verifier only in the CAD environment."""
   path = ROOT / folder / "verify.py"
   spec = importlib.util.spec_from_file_location("s48_" + folder, path)
   if spec is None or spec.loader is None:
      raise ImportError(str(path))
   module = importlib.util.module_from_spec(spec)
   sys.path.insert(0, str(path.parent))
   try:
      spec.loader.exec_module(module)
   finally:
      sys.path.pop(0)
   return module


def fingerprint() -> str:
   """Record board sources with the CAM export."""
   paths = [p for name in ("amp/A48", "input/AmpInput", "input/AmpPanel") for p in (ROOT / name).rglob("*") if p.is_file() and p.suffix not in (".kicad_prl", ".lck")]
   paths += [ROOT / name / "verify.py" for name in ("input", "amp")]
   paths += [ROOT / "checks" / name for name in ("contracts.py", "netread.py", "export.py")]
   for name in RETAINED:
      folder = BOARDS[name]
      paths.extend([folder / f"{name}.kicad_pcb", folder / "checks" / f"{name}.d356", folder / ("pins.csv" if name in ("Distribution", "Face1", "Face2") else "contacts.csv")])
   return "".join(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.relative_to(ROOT).as_posix() + "\n" for p in sorted(paths, key=lambda x: x.as_posix()))


def export() -> None:
   """Recreate checked artwork outside the source tree."""
   stage = verifier("amp")
   front = verifier("input")
   stamp = fingerprint()
   if front.manifest() != (ROOT / "input/checks/inputs.sha256").read_text(encoding="utf8"):
      raise ValueError("Review input changes")
   with tempfile.TemporaryDirectory() as tmp:
      path = Path(tmp)
      folder = path / "A48"
      report = [inspect_boards()]
      shutil.copytree(stage.SRC, folder, ignore=shutil.ignore_patterns("*.lck", "*.kicad_prl"))
      stage.cad(folder, report)
      stage.reconcile(folder, report)
      stage.cam(folder, report)
      for board in ("AmpInput", "AmpPanel"):
         report.extend(front.check_project(path / board, False))
      if fingerprint() != stamp:
         raise ValueError("Source changed during export")
      OUT.mkdir(exist_ok=True, parents=True)
      for board in ("A48", "AmpInput", "AmpPanel"):
         shutil.copytree(path / board / "cam", OUT / board, dirs_exist_ok=True)
      (OUT / "checked.txt").write_text("\n".join(report) + "\n", encoding="utf8")
      (OUT / "inputs.sha256").write_text(stamp, encoding="utf8")
      logging.basicConfig(level=logging.INFO)
      logging.getLogger(__name__).info("%s", "\n".join(report))


if __name__ == "__main__":
   export()
