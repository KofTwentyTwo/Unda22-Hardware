"""Stage the three immutable Windows downloads, checking every byte before use."""

import hashlib
import shutil
import tempfile
import urllib.request
from pathlib import Path

DEST = Path(__file__).resolve().parents[2] / "website/downloads/1.0.0"
SOURCE = "https://git.kof22.com/KofTwentyTwo/Unda22/releases/download/v1.0.0/"


def verify(path: Path, expected: str) -> None:
   """Reject stale, truncated or substituted packages."""
   with path.open("rb") as file:
      if hashlib.file_digest(file, "sha256").hexdigest() != expected.lower():
         raise ValueError(f"Wrong SHA-256 for {path.name}")


def stage() -> None:
   """Reuse verified local copies and atomically install new ones."""
   for line in (DEST / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines():
      digest, name = line.split()
      if name != Path(name).name or not name.startswith("Unda22-stable"):
         raise ValueError("Invalid package name")
      target = DEST / name
      if target.exists():
         verify(target, digest)
         continue
      with tempfile.TemporaryDirectory(dir=DEST) as folder:
         part = Path(folder) / name
         with urllib.request.urlopen(SOURCE + name, timeout=120) as response, part.open("wb") as out:
            shutil.copyfileobj(response, out)
         verify(part, digest)
         part.replace(target)


if __name__ == "__main__":
   stage()
