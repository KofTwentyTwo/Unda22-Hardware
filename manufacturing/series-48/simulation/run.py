"""Recreate the precharged rack sweeps with ngspice 45.2. SPDX-License-Identifier: MIT."""

import itertools
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from link import MIN_V, RAIL_MIN, ROOT, dump

KEYS = ["vlow", "vhigh", "linepk", "linerms", "inputpk", "inputrms", "cmin"]


def render(watts: float, hz: float, limit: float, uh: float) -> str:
   """Use full power cycles, wait two cycles before taking measurements."""
   text = (ROOT / "rack.cir.in").read_text(encoding="ascii")
   mapping = {"watts": watts, "eta": 0.85, "hz": hz, "limit": limit, "uh": uh, "dt": min(2e-6, 1 / hz / 1000), "start": 2 / hz, "end": 4 / hz}
   for name, value in mapping.items():
      text = text.replace("@" + name, f"{value:.10g}")
   return text


def main() -> None:
   """Run all rack cases and record failures without extrapolation."""
   binary = shutil.which("ngspice")
   if not binary:
      raise FileNotFoundError("ngspice 45.2 required")
   rows = []
   with tempfile.TemporaryDirectory() as work:
      for case in itertools.product((75, 85, 90, 95, 100, 150), (20, 1000), (10, 17), (0.25, 2)):
         path = Path(work) / "link.cir"
         path.write_text(render(*case), encoding="ascii")
         response = subprocess.run([binary, "-b", path.name], capture_output=True, cwd=work, check=False, timeout=60, text=True)  # noqa: S603
         raw = response.stdout + response.stderr
         pairs = re.findall(r"^(\w+)\s*=\s*([-+\d.eE]+)", raw, re.M)
         found = {name: float(value) for name, value in pairs if name in KEYS}
         if response.returncode or found.keys() != set(KEYS) or "aborted" in raw.lower():
            raise ValueError(raw[-1800:])
         low = found["vlow"]
         status = "OUTSIDE_MODEL" if low < MIN_V else "BELOW_45V" if low < RAIL_MIN else "IN_WINDOW"
         values = [None] * len(KEYS) if low < MIN_V else [found[k] for k in KEYS]
         rows.append([*case, *values, status])
   dump("rack", "W_ch Hz Limit_A L_uH RailMin_V RailMax_V LinePeak_A LineRMS_A BrickPeak_A BrickRMS_A BankMin_V Screen", rows)


if __name__ == "__main__":
   main()
