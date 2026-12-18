"""Trace the coupon and bridge designs, then screen the proposed DC path budgets."""

import csv
import io
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[3]
KIT = Path(__file__).resolve().parents[1]
DESK = KIT / "DeskBridge"
COUPON = ROOT / "hardware/boards/DockCoupon"
RACK = ROOT / "hardware/boards/RackBridge"
NETS = ("AMP_12", "AMP_RET", "PLAYER_12", "PLAYER_RET", "A1", "AREF", "A2", "B1", "BREF", "B2")
PINS = dict(zip(("P1", "P2", "P3", "P4", "1", "5", "10", "11", "15", "20"), NETS, strict=True))
PINS.update({"6": "AREF", "16": "BREF"})
ALL = [str(n) for n in range(1, 21)] + ["P1", "P2", "P3", "P4"]
HEADER = "FX23L-20P-0.5SV8"
SOCKET = "FX23L-20S-0.5SV"
PITCH_MM = 47.65
MATED_MM = 8
DEGREE = 2
LAND_TOL = 1e-5
IPC_UNIT = 0.00254  # Millimetres in 0.0001 inch.
SEGMENT = re.compile(r'^\(segment\(start ([\d.]+) ([\d.]+)\)\(end ([\d.]+) ([\d.]+)\)\(width ([\d.]+)\)\(layer "([FB])\.Cu"\)\(net (\d+)\)\)$')
Point = tuple[float, float]
Contacts = dict[tuple[str, str], tuple[str, Point]]


def require(ok: bool, description: str) -> None:
   """Reject inconsistent evidence even under optimized Python."""
   if not ok:
      raise ValueError(description)


def table(path: Path) -> list[dict[str, str]]:
   """Read an exact CSV header and complete records."""
   with path.open(encoding="utf-8-sig", newline="") as stream:
      reader = csv.DictReader(stream, strict=True)
      columns = reader.fieldnames or []
      records = list(reader)
   require(len(columns) == len(set(columns)) and bool(records) and all(None not in r and None not in r.values() for r in records), path.name)
   return records


def schematic(folder: Path) -> dict[tuple[str, str], str]:
   """Read each unique board contact from KiCad's independent XML export."""
   xml = (folder / "checks/connectivity.xml").read_text(encoding="utf-8")
   require("<!" not in xml and "\x00" not in xml, "Unexpected XML declaration")
   nets = {}
   for net in ElementTree.fromstring(xml).findall("./nets/net"):  # noqa: S314 - DTDs, entities and non-UTF-8 input rejected.
      name = net.attrib["name"].removeprefix("/")
      for node in net.findall("node"):
         ref, pin = node.attrib["ref"], node.attrib["pin"]
         require((ref, pin) not in nets, f"Duplicate {ref}.{pin}")
         nets[ref, pin] = "NC" if name == f"unconnected-({ref}-Pad{pin})" else name
   return nets


def expected(bridge: bool) -> Contacts:
   """Independently project the two mating patterns in component-side coordinates."""
   points = {}
   centers = {"J1": (16.0, 57.65), "J2": (16.0, 10.0)} if bridge else {"J1": (28.3, 11.5)}
   for ref, (x, y) in centers.items():
      for pin in ALL:
         if pin.startswith("P"):
            dx = -4.75 if pin in ("P1", "P3") else 4.75
            dy = (1 if pin in ("P1", "P2") else -1) * (2.375 if bridge else 4.675)
         else:
            dx = ((int(pin) - 1) % 10 - 4.5) / 2
            dy = (1 if int(pin) in range(1, 11) else -1) * (3.15 if bridge else 4.75)
         points[ref, pin] = PINS.get(pin, "NC"), (round(x + dx, 5), round(y + (dy if bridge else -dy), 5))
   if not bridge:
      probes = [(11.3, 6.825), (45.3, 6.825), (11.3, 16.175), (45.3, 16.175)]
      probes += [(x, y) for y in (2.5, 20.5) for x in (25.2, 28.3, 31.4)]
      for index, (net, point) in enumerate(zip(NETS, probes, strict=True), 1):
         points[f"W{index}", "1"] = net, point
   return points


def verify_pins(folder: Path, bridge: bool) -> None:
   """Reject side, identity, origin, reference, assembly quantity and end swaps."""
   part = HEADER if bridge else SOCKET
   placements = table(folder / "placement.csv")
   refs = {"J1": (16, 57.65), "J2": (16, 10)} if bridge else {"J1": (28.3, 11.5)}
   (bom,) = table(folder / "BOM.csv")
   require(bom["Manufacturer"] == "Hirose" and bom["MPN"] == part and bom["Reference"].split() == list(refs) and int(bom["Quantity"]) == len(refs), "Connector BOM")
   require(bom["HRS_number"] == ("CL0573-2001-5-00" if bridge else "CL0573-2301-9-00"), "Ordering suffix")
   for row in placements:
      require(row["Side"] == "Top" and row["Part"] == part and float(row["Rotation_deg"]) == 0, "Placement polarity")
      require(refs.pop(row["Reference"]) == (float(row["X_mm"]), float(row["Y_mm"])), "Installed end")
   require(not refs, "Incomplete placement")
   lands = expected(bridge)
   require(schematic(folder) == {key: net for key, (net, _) in lands.items()}, f"{folder.name} schematic pin assignment")
   for row in table(folder / "contacts.csv"):
      net, point = lands.pop((row["Reference"], row["Contact"]))
      require(row["Net"] == net and math.dist(point, (float(row["Land_X_mm"]), float(row["Land_Y_mm"]))) < LAND_TOL, "Invalid contact")
   require(not lands, "Omitted contact")


def verify_ipc(path: Path) -> None:
   """Verify all D-356 records, including side, plating, drill and mechanical features."""
   wanted = set()

   def add(ref: str, pin: str, name: str, point: Point, geometry: tuple[str, str, str]) -> None:
      kind, access, pad = geometry
      number = f"-{pin}" if pin else ""
      x, y = point
      xy = f"X{round(x / IPC_UNIT):+07d}Y{round(-y / IPC_UNIT):+07d}"
      wanted.add(f"{kind}{name:<14}   {ref:<6}{number:<5}{access}{xy}{pad}")

   # Values use the nominal drawing dimensions, quantized to 0.1 mil.
   signal = ("327", "       A01", "X0118Y0748R000S2")
   post = ("317", " D0472PA00", "X0630Y0000R000S0")
   tab = ("327", "       A01", "X0965Y1260R000S2")
   hole = ("367", " D0945UA00", "X0945Y0000R000S0")
   target = ("327", "       A01", "X0394Y0000R000S2")
   for (ref, pin), (net, point) in expected(True).items():
      name = f"UNCONNECTED-({ref}-PAD{pin})"[-14:] if net == "NC" else "/" + net
      add(ref, pin, name, point, post if pin.startswith("P") else signal)
   for ref, row in (("J1", 57.65), ("J2", 10.0)):
      for x in (7.325, 24.675):
         add(ref, "", "N/C", (x, row), tab)
   for i, pos in enumerate(((8.5, 65.25), (23.5, 50.05), (8.5, 17.6), (23.5, 2.4)), 1):
      add(f"H{i}", "", "N/C", pos, hole)
   for i, pos in enumerate(((2.5, 2.5), (29.5, 2.5), (2.5, 65.15)), 1):
      add(f"FID{i}", "", "N/C", pos, target)
   lines = path.read_text(encoding="ascii").splitlines()
   require(lines[:3] == ["P  CODE 00", "P  UNITS CUST 0", "P  arrayDim   N"] and lines[-1] == "999", "IPC format")
   records = lines[3:-1]
   require(len(wanted) == len(records) and set(records) == wanted, "IPC dimensions, polarity, net, position or count")


def trace(board: Path, pads: Contacts) -> dict[str, float]:
   """Require continuous routed point graphs and accumulate geometric squares per net."""
   source = (board / f"{board.name}.kicad_pcb").read_text(encoding="utf-8")
   names = dict(re.findall(r'^\(net (\d+) "/(\w+)"\)', source, re.MULTILINE))
   require(set(names.values()) == set(NETS), "Unknown net")
   edges = {net: defaultdict(set) for net in NETS}
   squares = dict.fromkeys(NETS, 0.0)
   for line in source.splitlines():
      if not line.startswith("(segment"):
         continue
      match = SEGMENT.fullmatch(line)
      if not match:
         raise ValueError("Unreviewed track format")
      x, y, u, v, width, side, index = match.groups()
      a, b = (float(x), float(y)), (float(u), float(v))
      name = names[index]
      require(a != b and b not in edges[name][a] and side == ("B" if name in NETS[:4] else "F"), f"{name} routing")
      edges[name][a].add(b)
      edges[name][b].add(a)
      squares[name] += math.dist(a, b) / float(width)
   for net, graph in edges.items():
      required = {point for signal, point in pads.values() if signal == net}
      pending = {next(iter(required))}
      seen = set()
      while pending:
         point = pending.pop()
         if point not in seen:
            seen.add(point)
            pending.update(graph.get(point, ()))
      require(required <= seen and seen == set(graph), f"Disconnected {board.name} {net}")
      require(all(point in required or len(neighbors) == DEGREE for point, neighbors in graph.items()), f"Stub {net}")
   return squares


def budget() -> str:
   """Screen an assumed copper section and two mated connector pairs per round trip."""
   geometry = json.loads((ROOT / "design/industrial/dock.json").read_bytes())
   require(geometry["deskStep"] == PITCH_MM and geometry["bridge"]["mated"] == MATED_MM, "Dock register")
   system = json.loads((ROOT / "hardware/system.json").read_bytes())
   verify_pins(DESK, True)
   verify_pins(COUPON, False)
   verify_ipc(DESK / "checks/DeskBridge.d356")
   coupon = trace(COUPON, expected(False))
   desk = trace(DESK, expected(True))
   rack = {(r["Reference"], r["Contact"]): (r["Net"], (float(r["Land_X_mm"]), float(r["Land_Y_mm"]))) for r in table(RACK / "contacts.csv")}
   sheet_mohm = 0.01724 / 0.035
   dst = io.StringIO()
   writer = csv.writer(dst, lineterminator="\n")
   writer.writerow(["route", "branch", "current_mA", "copper_mohm", "contact_each_mohm", "loop_mohm", "drop_mV", "margin_to_200mV", "outcome"])
   for name, bridge in (("DeskBridge", desk), ("RackBridge", trace(RACK, rack))):
      for branch, supply, ref in (("Amp", "AMP_12", "AMP_RET"), ("Player", "PLAYER_12", "PLAYER_RET")):
         current = system["modules"][branch][2]
         require(current == {"Amp": 1600, "Player": 650}[branch], "Branch current")
         copper = sheet_mohm * sum(bridge[net] + 2 * coupon[net] for net in (supply, ref))
         for contact in (20, 30):
            total = copper + 4 * contact
            drop = current * total / 1000
            remaining = 200 - drop
            writer.writerow([name, branch, current, f"{copper:.3f}", contact, f"{total:.3f}", f"{drop:.3f}", f"{remaining:.3f}", "outside" if remaining < 0 else "unverified"])
   return dst.getvalue()
