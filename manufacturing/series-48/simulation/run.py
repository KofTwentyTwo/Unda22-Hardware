"""Recreate the precharged rack sweeps with ngspice 45.2. SPDX-License-Identifier: MIT."""

import itertools
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from link import MIN_V, RAIL_MIN, ROOT, dump

KEYS = ["vlow", "vhigh", "linepk", "linerms", "inputpk", "inputrms", "cmin"]
EXTRA = ["meanavg", "caprms"]
FREQUENCIES = (20, 40, 80, 200, 1000, 5000, 10000, 20000)
CASES = (("Rack", 47.04, 12.5), ("Standalone", 47.04, 12.5), ("LowLine", 45.6, 12.5), ("Pulse", 47.04, 17))
CANS = 4


def render(watts: float, hz: float, limit: float, uh: float, *, profile: str = "Rack") -> str:
   """Settle for two cycles or at least 2 ms, then sample two complete cycles."""
   text = (ROOT / "rack.cir.in").read_text(encoding="ascii")
   start = max(2, math.ceil(hz * 0.002)) / hz
   volts = {name: v for name, v, _ in CASES}[profile]
   mapping = {"watts": watts, "eta": 0.85, "hz": hz, "limit": limit, "uh": uh, "dt": min(2e-6, 1 / hz / 1000), "start": start, "end": start + 2 / hz, "volts": volts, "house": "2" if profile == "Standalone" else "2+12.45*2.00/.85"}
   for name, value in mapping.items():
      text = text.replace("@" + name, value if isinstance(value, str) else f"{value:.10g}")
   return text


def solve(binary: str, path: Path, deck: str) -> tuple[list, str]:
   """Require every measurement and suppress numeric results after denominator clipping."""
   path.write_text(deck, encoding="ascii")
   response = subprocess.run([binary, "-b", path.name], capture_output=True, cwd=path.parent, check=False, timeout=60, text=True)  # noqa: S603
   raw = response.stdout + response.stderr
   pairs = re.findall(r"^(\w+)\s*=\s*([-+\d.eE]+)", raw, re.M)
   keys = KEYS + EXTRA
   found = {name: float(value) for name, value in pairs if name in keys}
   if response.returncode or found.keys() != set(keys) or "aborted" in raw.lower() or not all(map(math.isfinite, found.values())):
      raise ValueError(raw[-1800:])
   low = found["vlow"]
   status = "OUTSIDE_MODEL" if low < MIN_V else "BELOW_45V" if low < RAIL_MIN else "IN_WINDOW"
   return ([None] * len(keys) if low < MIN_V else [found[k] for k in keys]), status


def main() -> None:
   """Retain the original 48 cases and compare peak, average and bank stress."""
   binary = shutil.which("ngspice")
   if not binary:
      raise FileNotFoundError("ngspice 45.2 required")
   rows, extended = [], []
   with tempfile.TemporaryDirectory() as work:
      path = Path(work) / "link.cir"
      for case in itertools.product((75, 85, 90, 95, 100, 150), (20, 1000), (10, 17), (0.25, 2)):
         values, status = solve(binary, path, render(*case))
         rows.append([*case, *values[: len(KEYS)], status])
      for (scenario, volts, current), watts, hz in itertools.product(CASES, (100, 125, 150), FREQUENCIES):
         values, status = solve(binary, path, render(watts, hz, current, 2, profile=scenario))
         per_can = None if values[-1] is None else values[-1] / CANS
         extended.append([scenario, volts, current, watts, hz, *values, per_can, status])
   dump("rack", "W_ch Hz Limit_A L_uH RailMin_V RailMax_V LinePeak_A LineRMS_A BrickPeak_A BrickRMS_A BankMin_V Screen", rows)
   dump("envelope", "Case Open_V Limit_A W_ch Hz RailMin_V RailMax_V LinePeak_A LineRMS_A BrickPeak_A BrickRMS_A BankMin_V BrickMean_A BankRMS_A EqualShare_A Screen", extended)


if __name__ == "__main__":
   main()
