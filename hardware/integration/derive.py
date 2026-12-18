"""Derive a sensitivity deck for the proposed distribution contract and one Core-to-VU tap."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE.parent / "system.json").read_bytes())


def power() -> str:
   """Preserve the board's topology and parasitics and add the remote pair drop."""
   src = (HERE.parent / "boards/Power/checks/distribution.cir").read_text(encoding="utf-8")
   main, ctrl = src.split(".control")
   voltages = SPEC["distribution"]
   notes = ["* Full allocated loads, unqualified sensitivity deck, no fault model"]
   measures = []
   for port in range(2, 8):
      line = next(s for s in main.splitlines() if s.startswith(f"I{port} "))
      label, node, ground, milliamps = line.split()
      amps = int(milliamps[:-1]) / 1000
      if ground != "g" or not any(branch == f"J{port}" and ma == amps * 1000 for _, branch, ma in SPEC["modules"].values()):
         raise ValueError(line)
      main = main.replace(line, f"Rpair{port} {node} remote{port} {voltages['branch_loop_drop_max_V'] / amps:.12f}\n{label} remote{port} g {milliamps}")
      measures.append(f"let load{port} = v(remote{port})-v(g)")
   low, high = voltages["power_J1_V"]
   ctrl = ctrl.replace("dc Vs 11.4 12.6 0.6", f"dc Vs {low} {high} 0.05")
   ctrl = ctrl.replace("wrdata sweep.txt", "\n".join(measures) + "\nwrdata remote.txt").replace("j5 j6 j7\n", "j5 j6 j7 load2 load3 load4 load5 load6 load7\n")
   if "remote.txt" not in ctrl or f"dc Vs {low}" not in ctrl:
      raise ValueError("Power sweep format changed")
   return main + "\n".join(notes) + "\n.control" + ctrl


def signal() -> str:
   """Model one fixed, passive stereo tap channel with the grounded reference at AC."""
   return """Core A1 to VU B one-channel passive network, 1 V source
* Include 100 ohm external source, full-volume pot with Core input branch and tap.
Vsrc s 0 AC 1
Rsrc s line 100
Rpot line 0 10k
R3 line att 10k
C4 att vin 2.2u
R5 vin 0 22k
R13 line fixed 100
R101 fixed film 2.2k
C101 film ac 470n
R102 ac 0 47k
.control
set wr_vecnames
set wr_singlescale
ac dec 100 10 100000
let tap_db=db(v(fixed))
let input_db=db(v(ac))
wrdata response.txt tap_db input_db
quit
.endc
.end
"""


if __name__ == "__main__":
   for name, deck in (("remote", power()), ("response", signal())):
      (HERE / f"{name}.cir").write_text(deck, encoding="utf-8", newline="\n")
