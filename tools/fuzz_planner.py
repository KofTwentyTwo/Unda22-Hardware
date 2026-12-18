"""Exercise the planner against independent, fixed design limits."""

import logging
import runpy
from collections.abc import Iterator
from itertools import permutations, product
from pathlib import Path

PLAN = runpy.run_path(str(Path(__file__).resolve().parents[1] / "software/stack.py"))["plan"]
LOADS = {"Core": ("J2", 350), "VU": ("J3", 200), "Spectrum": ("J4", 350), "Scope": ("J5", 350), "Player": ("J6", 650), "Amp": ("J7", 1600)}
WIDTHS = dict.fromkeys(("Core", "VU", "Spectrum", "Scope"), 1) | dict.fromkeys(("Player", "Amp", "Power", "Vent"), 2)
MAX_WIDTH = 4


def layouts() -> Iterator[list[list[str]]]:
   """Mutate names, widths and row boundaries, then permute full-load cases."""
   yield []
   yield [[]]
   for length in range(1, 5):
      for row in product([*WIDTHS, "Monitor", "Unknown", ""], repeat=length):
         yield [list(row)]
         yield [list(row[:1]), list(row[1:])]
   for combo in permutations([*LOADS, "Power"]):
      yield [[module] for module in combo]


def check(rows: list[list[str]]) -> None:
   """Reject either a false acceptance or a silent drop of load."""
   names = [name for row in rows for name in row if name != "Vent"]
   widths = [sum(WIDTHS.get(name, MAX_WIDTH + 1) for name in row) for row in rows]
   valid = bool(widths) and min(widths) > 0 and max(widths) <= MAX_WIDTH and len(set(names)) == len(names)
   try:
      result = PLAN(rows)
   except ValueError:
      if valid:
         raise
      return
   ports = {port: [name, ma] for name, (port, ma) in LOADS.items() if name in names}
   expected = (sum(ma for _, ma in ports.values()), "Power" in names, ports if "Power" in names else {}, [max(widths, default=0) * 110, round(len(rows) * 44.45, 2)])
   actual = tuple(result[key] for key in ("allocation_mA", "shared_power", "power_ports", "pitch_mm"))
   if result["power_authorized"] or result["desk_pitch_mm"] != [max(widths, default=0) * 110, round(len(rows) * 47.65, 2)]:
      raise ValueError(rows)
   if not valid or actual != expected:
      raise ValueError((rows, actual, expected))


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   count = 0
   for layout in layouts():
      count += 1
      check(layout)
   logging.getLogger(__name__).info("Validated %d layouts", count)
