"""Stage the three immutable Windows downloads, checking every byte before use."""

import hashlib
import shutil
import tempfile
import urllib.request
from pathlib import Path

DOWNLOADS = Path(__file__).resolve().parents[2] / "website/downloads"
VERSIONS = ("1.0.0", "1.0.2", "1.1.0", "1.1.1", "1.2.1")
PACKAGES = {"Unda22-stable-Setup.exe", "Unda22-stable.msi", "Unda22-stable-Portable.zip"}


def packages():
   """Keep old installer links valid and require all three files in each manifest."""
   for version in VERSIONS:
      dest = DOWNLOADS / version
      lines = (dest / "SHA256SUMS.txt").read_text(encoding="ascii").splitlines()
      entries = [line.split() for line in lines]
      if len(entries) != len(PACKAGES) or {name for _, name in entries} != PACKAGES:
         raise ValueError(f"Unexpected package list for {version}")
      for digest, name in entries:
         yield dest / name, digest, f"https://git.kof22.com/KofTwentyTwo/Unda22/releases/download/v{version}/{name}"


def verify(path: Path, expected: str) -> None:
   """Reject stale, truncated or substituted packages."""
   with path.open("rb") as file:
      if hashlib.file_digest(file, "sha256").hexdigest() != expected.lower():
         raise ValueError(f"Wrong SHA-256 for {path.name}")


def stage() -> None:
   """Reuse verified local copies and atomically install new ones."""
   for target, digest, url in packages():
      if target.exists():
         verify(target, digest)
         continue
      with tempfile.TemporaryDirectory(dir=target.parent) as folder:
         part = Path(folder) / target.name
         with urllib.request.urlopen(url, timeout=120) as response, part.open("wb") as out:
            shutil.copyfileobj(response, out)
         verify(part, digest)
         part.replace(target)


if __name__ == "__main__":
   stage()
