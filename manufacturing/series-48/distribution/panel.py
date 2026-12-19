"""Generate either small-rail button and indicator board. MIT."""

import sys
from dataclasses import replace
from pathlib import Path

import design as d


def face(option: str, folder: Path) -> None:
   """Use the B01 switch and lens datums of the corresponding front."""
   if option not in {"1", "2"}:
      raise ValueError(option)
   d.ROOT = folder
   d.TITLE = "Face" + option
   d.WIDTH = 90 if option == "1" else 136
   d.HEIGHT = 19
   d.BRANCHES = d.BRANCHES[: 3 if option == "1" else 5]
   d.LAYERS = d.LAYERS.replace('(1 "In1.Cu" power) (2 "In2.Cu" power)', "")
   d.STACK = d.STACK[: d.STACK.index('(layer "dielectric 1"')] + '(layer "dielectric 1"(type "core")(thickness 1.51)(material "FR4")(epsilon_r 4.5)(loss_tangent .02))' + d.STACK[d.STACK.index('(layer "B.Cu"') :]
   d.PACKAGES.update(
      {
         "Mount": d.Package("", [(0, 0, 0, 2.3, 2.3, 2.3)], (-2, -2, 2, 2), (-2.25, -2.25, 2.25, 2.25)),
         "Switch": d.Package("A1 A2 B1 B2", [(i + 1, x, y, 2.75, 1, 0) for i, (x, y) in enumerate(((-2.875, -2), (2.875, -2), (-2.875, 2), (2.875, 2)))], (-3.4, -3.1, 3.4, 3.1), (-4.5, -3.35, 4.5, 3.35), True),
         "Wire": d.Package("PG", [(1, 0, 0, 1.8, 1.8, 1.1)], (-1, -1, 1, 1), (-1.1, -1.1, 1.1, 1.1)),
         "Cable": d.Package("KEY_N RET LED", [(i + 1, 0, (i - 1) * 2.5, 1.8, 1.8, 1.1) for i in range(3)], (-1, -3.5, 1, 3.5), (-1.1, -3.6, 1.1, 3.6), True),
         "SOT23": d.Package("G S D", [(1, -1.25, -0.95, 1.2, 0.65, 0), (2, -1.25, 0.95, 1.2, 0.65, 0), (3, 1.25, 0, 1.2, 0.65, 0)], (-0.7, -1.52, 0.7, 1.52), (-2.05, -1.75, 2.05, 1.75), True),
      }
   )
   for i, (x, y) in enumerate(((2.9, 2.6), (15.1, 2.6), (2.9, 16.4), (15.1, 16.4), (d.WIDTH - 4, 2.6), (d.WIDTH - 4, 16.4)), 1):
      d.put(f"H{i}", "Mount", "", (x, y), 0, "M2 NPTH", "", "", "", "", "")
   d.put("SW1", "Switch", "PB_N PB_N RET12 RET12", (9, 9.5), 0, "STANDBY", "Alps Alpine", "SKRAAME010", "https://tech.alpsalpine.com/e/products/detail/SKRAAME010/", spec="B01 1.96 N, 0.5 mm travel")
   d.put("W1", "Cable", "PB_N RET12 LED_V", (19.5, 9.5), 0, "J4", "Unda22", "SD1-W3", "", spec="Direct solder 24 AWG rear. Match J4.1/2/4.")
   d.trail("PB_N", 0.35, (6.125, 7.5), (11.875, 7.5), (12.375, 7), (19.5, 7))
   d.trail(d.G, 0.45, (6.125, 11.5), (15.5, 11.5), (17.5, 9.5), (19.5, 9.5))
   d.trail(d.G, 0.45, (17.5, 9.5), (17.5, 15.5), (d.WIDTH - 16.25, 15.5))
   d.trail("LED_V", 0.4, (19.5, 12), (21.7, 12), (21.7, 2), (d.WIDTH - 9, 2))
   d.silk("1", 17.5, 7, 0.8)
   d.silk("+", 18.25, 13.25, 0.8)
   d.silk("B01", 9, 4, 0.85)
   d.silk("SD1." + option, 9, 15, 0.85)
   for n, name in enumerate(d.BRANCHES, 1):
      lamp = 34 + (n - 1) * 23
      pg = name + "_PG"
      sink = f"K{n}"
      anode = f"A{n}"
      d.put(f"W{n + 1}", "Wire", pg, (lamp - 8.5, 5.5), 0, "PG", "Unda22", "SD1-W1", "", spec=f"Direct solder 24 AWG rear. Match J{10 * n + 1}.3.")
      d.put(f"Q{n}", "SOT23", pg + " RET12 " + sink, (lamp - 5, 9.5), 0, "PMV16XN", "Nexperia", "PMV16XN,215", "https://assets.nexperia.com/documents/data-sheet/PMV16XN.pdf", spec="20 V N-FET")
      d.put(f"D{n}", "LED0805", sink + " " + anode, (lamp, 9.5), 0, "RED", "Kingbright", "APT2012SURCK", "https://www.kingbrightusa.com/images/catalog/SPEC/APT2012SURCK.pdf", spec="630 nm, cathode left")
      d.res(n * 2 - 1, "1k5", anode + " LED_V", (lamp + 1, 6), 90)
      d.res(n * 2, "470k", pg + " RET12", (lamp - 10, 9.35), -90)
      d.trail(pg, 0.25, (lamp - 8.5, 5.5), (lamp - 8.5, 8.55))
      d.trail(pg, 0.25, (lamp - 10, 8.55), (lamp - 6.25, 8.55))
      d.trail(sink, 0.25, (lamp - 3.75, 9.5), (lamp - 1, 9.5))
      d.trail(anode, 0.25, (lamp + 1, 9.5), (lamp + 1, 6.8))
      d.trail("LED_V", 0.25, (lamp + 1, 5.2), (lamp + 1, 2))
      d.trail(d.G, 0.3, (lamp - 6.25, 10.45), (lamp - 6.25, 15.5))
      d.trail(d.G, 0.3, (lamp - 10, 10.15), (lamp - 10, 15.5))
      d.silk(f"W{n + 1}", lamp - 5.5, 5.5, 0.85)
      d.silk(name, lamp, 12.5, 0.85)
      d.silk("K", lamp - 1.25, 7.75, 0.8)
   for ref, c in d.PARTS.items():
      if c.mpn:
         d.PARTS[ref] = replace(c, fit=option)
   d.build()


if __name__ == "__main__":
   face(sys.argv[1], Path(sys.argv[2]))
