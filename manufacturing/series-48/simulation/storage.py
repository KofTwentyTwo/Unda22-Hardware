"""Screen ideal bass bursts, recharge and startup bounds. No hardware I/O. MIT."""

import itertools
import math
import shutil
import tempfile
from pathlib import Path

from link import dump
from run import render, solve

CAPS = (1320, 1880, 4000, 10000, 15000, 22000, 27000, 33000, 40000, 47000)
BASE_UF = 1320
MAX_V = 50.4
START_A = 1.6 + 0.010 + MAX_V / 4653
FAST_V_MS = 60e-6 / (39e-9 * 0.95) / 1000
MAX_AMP_OTHER_UF = 1593.46 - BASE_UF * 1.2
MAX_OTHER_UF = MAX_AMP_OTHER_UF + 12 + 0.12 + 100


def startup(nominal_uf: int) -> list:
   """Calculate worst positive tolerance, capacitor current demand and bleed time."""
   local = (nominal_uf * 1.2 + MAX_AMP_OTHER_UF) * 1e-6
   total = (nominal_uf * 1.2 + MAX_OTHER_UF) * 1e-6
   return [nominal_uf, nominal_uf * 0.80, total * 1e6, 0.5 * total * MAX_V**2, START_A + total * FAST_V_MS * 1000, local * 15150 * math.log(MAX_V)]


def burst(nominal_uf: int, hz: int, limit: float, window: str) -> str:
   """Compare a single half-cycle from idle with repeated in-phase full output."""
   deck = render(150, hz, limit, 2)
   if "cap=1056u" not in deck or window not in ("First", "Repeated"):
      raise ValueError("Review capacitor sweep template")
   deck = deck.replace("cap=1056u", f"cap={nominal_uf * 0.8:.10g}u")
   if window == "First":
      # The DC demand has two maxima per sinusoidal audio cycle.
      before, after = deck.split(".tran ")
      timing, rest = after.split("\n", 1)
      step = timing.split()[0]
      end = 0.5 / hz
      measures = [line.split(" from=")[0] + f" from=0 to={end:.10g}" if line.startswith(".meas") else line for line in rest.splitlines()]
      return before + f".tran {step} {end:.10g} 0 {step} uic\n" + "\n".join(measures) + "\n"
   return deck


def main() -> None:
   """Keep electrical successes and failures, including current and stored energy."""
   binary = shutil.which("ngspice")
   if not binary:
      raise FileNotFoundError("ngspice 45.2 required")
   results = []
   with tempfile.TemporaryDirectory() as scratch:
      path = Path(scratch) / "bass.cir"
      for nominal, limit, hz, window in itertools.product(CAPS, (10, 12.5), (20, 40, 80), ("First", "Repeated")):
         measured, status = solve(binary, path, burst(nominal, hz, limit, window))
         results.append([nominal, limit, hz, window, measured[0], measured[4], measured[-1], status])
   dump("bass", "Nominal_uF Limit_A Hz Window RailMin_V BrickPeak_A BankRMS_A RailScreen", results)
   dump("startup", "Nominal_uF MinBank_uF MaxTotal_uF Stored_J FastRampDemand_A Unplugged_to_1V_s", [startup(c) for c in CAPS])


if __name__ == "__main__":
   main()
