"""SD2 calibration estimates for the TEN 40-4812N. No hardware access. MIT."""

import argparse
import csv
import math
import sys
from collections.abc import Mapping, Sequence
from typing import TextIO

# SJ1 is the least significant bit. SJ5 and SJ6 have equal resistance.
PARTS = ("2M", "1M", "470K", "240K", "2M2", "2M2")
KOHM = (2000, 1000, 470, 240, 2200, 2200)
OPTIONS = (*range(16), 16, 48)
TARGET_MV = 12080
RESIDUAL_MV = 16
MAX_UNCERTAINTY_MV = 2
OPEN_RANGE_MV = (11820, 12140)
DRIFT_MV = 2
RIPPLE_MV = 75
TRANSIENT_MV = 50


def check_network(bom: Mapping[str, Mapping[str, str]], pins: Mapping[str, Sequence[str]]) -> None:
   """Reject an unsafe converter or a selection terminal wired straight to a rail."""
   if bom["U1"]["MPN"] != "TEN 40-4812N" or pins["U1"] != ["P48", "PRI", "NC", "BUS12", "RET12", "TRIM"]:
      raise ValueError("U1 requires isolated 12 V and controlled trim")
   trim_nodes = {"U1"}
   for i, (suffix, end) in enumerate(zip(PARTS, ["RET12"] * 4 + ["BUS12"] * 2, strict=True)):
      resistor = f"R{65 + i}"
      link = f"SJ{i + 1}"
      trim_nodes.add(link)
      selected = f"SEL{i + 1}"
      if pins[link] != ["TRIM", selected] or pins[resistor] != [selected, end] or {ref for ref, nets in pins.items() if selected in nets} != {link, resistor}:
         raise ValueError("Incorrect routing " + link)
      item = bom[resistor]
      if link in bom or (item["Power1"], item["Power2"], item["MPN"], item["Footprint"]) != ("DNP", "FIT", "RC0603FR-07" + suffix + "L", "R0603"):
         raise ValueError("Incorrect part or variant " + resistor)
   if {ref for ref, nets in pins.items() if "TRIM" in nets} != trim_nodes:
      raise ValueError("Extra trim connection")


def delta_mv(code: int, values: tuple[float, ...] = KOHM) -> float:
   """Interpolate the vendor's two trim tables using parallel resistance in kΩ."""
   if code not in OPTIONS:
      raise ValueError("Invalid or mixed selection")
   if not code:
      return 0
   k = 1 / sum(1 / ohms for i, ohms in enumerate(values) if code & (1 << i))
   return -54960 / (k + 44.45) if code & 16 else 46440 / (k + 36)


def nearest(open_mv: float) -> int:
   """Recommend a first trial only for an in-range, untrimmed unit."""
   if not OPEN_RANGE_MV[0] <= open_mv <= OPEN_RANGE_MV[1]:
      raise ValueError("Outside the untrimmed screen")
   return min(OPTIONS, key=lambda code: abs(TARGET_MV - open_mv - delta_mv(code)))


def check_result(code: int, open_mv: float, final_mv: float, uncertainty_mv: float) -> None:
   """Reject unexpected links and apply a two-sided measurement guard band."""
   if code != nearest(open_mv):
      raise ValueError("Link selection does not match the open reading")
   if not 0 < uncertainty_mv <= MAX_UNCERTAINTY_MV or not abs(final_mv - TARGET_MV) + uncertainty_mv <= RESIDUAL_MV:
      raise ValueError("Calibration outside guard band")


def limits_mv() -> tuple[int, int]:
   """Round up static errors at the high calibrated voltage before adding allowances."""
   variation = math.ceil((TARGET_MV + RESIDUAL_MV) * (0.005 + 0.005 + 40 * 0.0002))
   spread = RESIDUAL_MV + variation + DRIFT_MV + RIPPLE_MV + TRANSIENT_MV
   return TARGET_MV - spread, TARGET_MV + spread


def write_table(file: TextIO) -> None:
   """List legal solder patterns and their estimated effect at nominal resistance."""
   out = csv.writer(file, lineterminator="\n")
   out.writerow(("Code_decimal", "Bridge_only", "Estimated_shift_mV"))
   for code in sorted(OPTIONS, key=delta_mv):
      links = [f"SJ{i + 1}" for i in range(len(PARTS)) if code & (1 << i)]
      out.writerow((code, " ".join(links) or "NONE", f"{delta_mv(code):.3f}"))


def main() -> None:
   """Print the review table, calculate SPICE limits or check one offline result."""
   parser = argparse.ArgumentParser(description=__doc__)
   mode = parser.add_mutually_exclusive_group()
   mode.add_argument("--limits", action="store_true")
   mode.add_argument("--estimate", type=float, metavar="OPEN_MV")
   mode.add_argument("--check", nargs=4, metavar=("CODE", "OPEN_MV", "FINAL_MV", "UNCERTAINTY_MV"))
   args = parser.parse_args()
   try:
      if args.limits:
         sys.stdout.write(" ".join(f"{mv / 1000:.3f}" for mv in limits_mv()) + "\n")
      elif args.estimate is not None:
         sys.stdout.write(f"Trial code {nearest(args.estimate)}. Verify on the individual assembly.\n")
      elif args.check:
         code, before, after, uncertainty = args.check
         check_result(int(code), float(before), float(after), float(uncertainty))
         sys.stdout.write("Set point within screen. HOLD for all other tests.\n")
      else:
         write_table(sys.stdout)
   except ValueError as error:
      parser.error(str(error))


if __name__ == "__main__":
   main()
