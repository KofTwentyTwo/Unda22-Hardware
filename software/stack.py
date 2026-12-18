"""Print a planning sheet. All branch currents are allocations, never measurements."""

import argparse
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
spec = json.loads((root / "hardware/system.json").read_text())
grid = json.loads((root / "design/industrial/dock.json").read_text())


MAX_WIDTH = 4


def plan(rows: list[list[str]]) -> dict[str, object]:
   """Assign unique module feeds and return physical pitches for the selected rows."""
   entries = spec["modules"]
   used = set()
   outputs = {}
   widest = 0
   if not rows:
      raise ValueError("Pick at least one row")
   for row in rows:
      if not row:
         raise ValueError("Empty row")
      width = 0
      for name in row:
         if name == "Vent":
            width += 2
            continue
         if name not in entries:
            raise ValueError("Unknown part " + name)
         bays, port, ma = entries[name]
         if not bays:
            raise ValueError("Monitor sits outside the carrier")
         if name in used:
            raise ValueError("Duplicate module needs a separately validated feed")
         used.add(name)
         width += bays
         if port:
            outputs[port] = [name, ma]
      if width > MAX_WIDTH:
         raise ValueError("Row exceeds four bays")
      widest = max(width, widest)
   total = sum(x[1] for x in outputs.values())
   if total > spec["budget_mA"]:
      raise ValueError("Power budget exceeded")
   return {
      "rows": rows,
      "pitch_mm": [grid["pitch"] * widest, round(grid["rackStep"] * len(rows), 2)],
      "desk_pitch_mm": [grid["pitch"] * widest, round(grid["deskStep"] * len(rows), 2)],
      "power_authorized": False,
      "shared_power": "Power" in used,
      "allocation_mA": total,
      "power_ports": dict(sorted(outputs.items())) if "Power" in used else {},
      "status": "Planning only. Pitch includes row spacing. Shared power and energization remain on hold.",
   }


if __name__ == "__main__":
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("layout", help="Use dorm, bench, shelf, stack, rack or Core+VU/Spectrum+Scope")
   layout = parser.parse_args().layout
   rows = spec["layouts"].get(layout) or [r.split("+") for r in layout.split("/")]
   try:
      sys.stdout.write(json.dumps(plan(rows), indent=2) + "\n")
   except ValueError as exc:
      parser.error(str(exc))
