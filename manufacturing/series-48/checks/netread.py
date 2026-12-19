"""Read the PCB net assignments independently of each board generator. MIT."""

import logging
import re
from importlib import import_module

from contracts import BOARDS, PinBank, pins, require

BOARD_TOTAL, IPC_TOTAL = 1324, 584
RETAINED = set(BOARDS) - {"AmpInput", "AmpPanel", "A48"}


def ipc_readback(name: str, contents: str, actual: PinBank) -> None:
   """Reconcile every numbered IPC-D-356 pad, including split MOSFET lands."""
   found = {}
   for row in contents.splitlines():
      if row[:3] not in ("317", "327") or row[20:26].strip() == "VIA":
         continue
      ref = row[20:26].strip()
      require(row[26:27] == "-" and row[27:31].strip().isdecimal(), f"IPC pad format {name}: {row}")
      key = ref, int(row[27:31])
      net = row[3:20].strip().removeprefix("/")
      require(key in actual and found.setdefault(key, net) == net, f"Unknown or conflicting IPC land {name} {key}")
      target = actual[key].upper()
      if target.startswith("UNCONNECTED-"):
         # KiCad keeps the tail of long names, adding #n for collisions.
         tail = re.sub(r"#\d+$", "", net)
         require(tail.endswith(f"PAD{key[1]})") and target.endswith(tail), f"IPC no-connect {name} {key}")
      else:
         require(net == target, f"IPC net {name} {key} {net} expected {target}")
   require(found.keys() == actual.keys(), f"Missing IPC contacts {name}")


def inspect_boards() -> str:
   """Validate actual PCB pad names including each individually isolated NC pin."""
   pcbnew = import_module("pcbnew")
   total, retained = 0, 0
   for name, folder in BOARDS.items():
      expected = pins(name)
      board = pcbnew.LoadBoard(str(folder / f"{name}.kicad_pcb"))
      actual = {}
      for part in board.GetFootprints():
         ref = part.GetReference()
         for pad in part.Pads():
            pin = pad.GetNumber()
            if not pin:
               continue
            key = ref, int(pin)
            net = pad.GetNetname().removeprefix("/")
            require(key in expected and actual.setdefault(key, net) == net, f"Unknown or conflicting PCB contact {name} {key}")
            target = expected[key]
            if target in {"NC", "NC3", "NC4"}:
               require(net.startswith(f"unconnected-({ref}-") and net.endswith(f"-Pad{pin})"), f"Connected NC pin {name} {key}")
            else:
               require(net == target, f"PCB net {name} {key} {net} expected {target}")
      require(actual.keys() == expected.keys(), f"Missing PCB contacts {name}")
      total += len(actual)
      if name in RETAINED:
         ipc_readback(name, (folder / "checks" / f"{name}.d356").read_text(encoding="ascii"), actual)
         retained += len(actual)
   require((total, retained) == (BOARD_TOTAL, IPC_TOTAL), "Review changed contact totals")
   return f"{total} PCB contacts across {len(BOARDS)} boards, {retained} contacts in {len(RETAINED)} retained IPC-D-356 files. Split lands counted once."


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   logging.getLogger(__name__).info("%s", inspect_boards())
