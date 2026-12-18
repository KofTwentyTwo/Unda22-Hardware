"""Fail closed on stale parts lists, unsafe contact substitutions or ambiguous CAM exports."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
BOARDS = ROOT / "hardware/boards"
ARTICLES = {"Core": ("Core-A", "A1", 1), "Power": ("Unda22-Power", "A1", 1), "VU": ("Unda22-VU", "B", 1), "RackBridge": ("RackBridge", "01", 1), "DockCoupon": ("DockCoupon", "01", 2), "LevelCard": ("LevelCard", "01", 1)}
CONTACTS = ("AMP_12", "AMP_RET", "PLAYER_12", "PLAYER_RET", "A1", "AREF", "A2", "B1", "BREF", "B2")
PAIR = (1, 2, 3, 4, 7, 6, 5, 10, 9, 8)
CONTACT_PINS = ("P1", "P2", "P3", "P4", "1", "5", "10", "11", "15", "20")
PIN_COUNT = 24
ROW_LENGTH = 10
TOLERANCE = 1e-5


def require(ok: bool, why: str) -> None:
   """Report violations even when Python runs in optimized mode."""
   if not ok:
      raise ValueError(why)


def netlist(data: bytes) -> ElementTree.Element:
   """Permit only UTF-8 KiCad exports with no DTDs, entities or external declarations."""
   xml = data.decode("utf-8")
   require("<!" not in xml and "\x00" not in xml, "Unexpected declaration")
   return ElementTree.fromstring(xml)  # noqa: S314 - DTDs and non-UTF-8 input rejected above.


def rows(path: Path) -> list[dict[str, str]]:
   """Read a complete table, rejecting short, extra or empty rows."""
   entries = []
   with path.open(encoding="utf-8-sig", newline="") as stream:
      for item in csv.DictReader(stream, strict=True):
         require(None not in item, str(path))
         entries.append({key.lower(): value for key, value in item.items()})
   require(bool(entries) and all(None not in entry.values() for entry in entries), str(path))
   return entries


def parts(name: str) -> list[dict[str, str]]:
   """Normalize fitted and fixture records without rolling up distinct substitutions."""
   folder = BOARDS / name
   variant = ARTICLES[name]
   documents = list((folder / "checks").glob("*.xml"))
   require(len(documents) == 1, name + " exported XML")
   xml = documents[0].read_bytes()
   require(b"<!" not in xml, "Unexpected XML declaration")
   schematic = {c.attrib["ref"]: c for c in netlist(xml).findall("./components/comp")}
   placed = {}
   records = []
   for row in rows(folder / "BOM.csv"):
      refs = row.get("refs") or row.get("references") or row["reference"]
      state = row.get("assembly", "smt")
      manufacturer = row["manufacturer"].strip()
      mpn = (row.get("part number") or row.get("mpn", "")).strip()
      qty = int(row["quantity"])
      require(qty > 0 and state in {"bare", "exclude", "fixture", "smt", "manual", "fit"}, str(row))
      if state != "bare":
         require(bool(manufacturer and mpn), f"{name} missing part {refs}")
      if state not in {"fixture", "exclude"}:
         require(len(refs.split()) == qty, f"{name} quantity {refs}")
         for ref in refs.split():
            require(ref not in placed, f"{name} duplicate {ref}")
            if state != "bare":
               component = schematic[ref]
               if name == "Core":
                  require(component.findtext('fields/field[@name="Part"]') == manufacturer + " " + mpn, ref + " schematic part")
               elif name in {"VU", "Power"}:
                  require(component.findtext('fields/field[@name="MPN"]') == mpn, ref + " schematic part")
               else:
                  require(component.findtext("value") == mpn, ref + " fixture part")
               if name == "VU":
                  require(component.findtext("footprint") == "Unda22:" + row["package"], ref + " package")
            placed[ref] = (state, mpn)
      if state != "bare":
         records.append({"board": name, "revision": variant[1], "copies": str(variant[2]), "references": refs, "assembly": state, "manufacturer": manufacturer, "mpn": mpn, "each": str(qty), "study_qty": str(0 if state == "exclude" else qty * variant[2])})
   for position in rows(folder / ("Placement.csv" if name in ("Core", "Power") else "placement.csv")):
      ref = position["reference"]
      state, mpn = placed.pop(ref)
      require(position["side"].lower() == "top" and position.get("assembly", "smt") == state and position.get("part number", position.get("part", mpn)) == mpn, f"{name} placement {ref}")
   if name in {"Core", "Power", "VU"}:
      machine = rows(folder / "SMT.csv")
      expected = {"Core": 21, "Power": 15, "VU": 50}[name]
      require(len(machine) == expected and len({p["ref"] for p in machine}) == expected, name + " machine file")
   require(not placed, f"{name} missing placements {placed}")
   return records


def check_board(name: str) -> None:
   """Confirm the selected revision and the complete files named by its Gerber job."""
   stem, revision, _ = ARTICLES[name]
   folder = BOARDS / name
   for ext in ("pro", "pcb", "sch"):
      require((folder / f"{stem}.kicad_{ext}").stat().st_size > 0, name)
   for key in ("drc", "erc"):
      report = key if name == "Power" else key.upper()
      data = (folder / f"checks/{report}.txt").read_text(encoding="utf-8-sig")
      tokens = ["Found 0 DRC violations", "Found 0 unconnected pads", "Found 0 Footprint errors"] if key == "drc" else ["ERC messages: 0  Errors 0  Warnings 0"]
      require(all(token in data for token in tokens) and "excluded" not in data.lower(), name + " " + key)
   fab = folder / "fabrication"
   job = fab / f"{stem}-job.gbrjob"
   data = json.loads(job.read_bytes())
   identity = data["GeneralSpecs"]["ProjectId"]
   require((identity["Name"], identity["Revision"]) == (stem, revision), f"{name} revision")
   expected = {job.name, f"{stem}-PTH.drl", f"{stem}-NPTH.drl"}
   for layer in data["FilesAttributes"]:
      path = layer["Path"]
      require(Path(path).name == path and path not in expected and (fab / path).read_bytes().rstrip().endswith(b"M02*"), str(path))
      expected.add(path)
   require(expected == {p.name for p in fab.iterdir()}, f"{name} extra or missing plots")
   for drill in fab.glob("*.drl"):
      require(drill.read_bytes().rstrip().endswith(b"M30"), drill.name)
   require((folder / "checks/CAM.txt").is_file(), name + " CAM")


def check_contacts() -> None:
   """Reconcile mechanical datums, mirrored row numbering, NC isolation and the far-end swap."""
   dock = json.loads((ROOT / "design/industrial/dock.json").read_bytes())
   geometry = dock["bridge"]
   for key, value in {"centers": 220, "width": 250, "height": 20, "board": 1.6, "mated": 8, "spacerX": 7.5, "spacerY": 7.6, "spacerBore": 2.4, "breakoutWidth": 56.6, "breakoutHeight": 23}.items():
      require(geometry[key] == value, key)
   power_lands = {"P1": (-4.75, -1), "P2": (4.75, -1), "P3": (-4.75, 1), "P4": (4.75, 1)}
   for name in ("RackBridge", "DockCoupon"):
      header = name == "RackBridge"
      folder = BOARDS / name
      xml = (folder / "checks/connectivity.xml").read_bytes()
      require(b"<!" not in xml, "Unexpected XML declaration")
      export = netlist(xml)
      pins = {(node.get("ref"), node.get("pin")): net.attrib["name"].lstrip("/") for net in export.findall("./nets/net") for node in net.findall("node")}
      lands = rows(folder / "contacts.csv")
      require(len(pins) == len(lands) == (2 * PIN_COUNT if header else PIN_COUNT + len(CONTACTS)), name + " pin count")
      for land in lands:
         ref, pin = land["reference"], land["contact"]
         net = pins.pop((ref, pin))
         require(land["net"] == ("NC" if net.startswith("unconnected-") else net), name + " netlist " + ref + " " + pin)
         if ref.startswith("W"):
            require(not header and net == CONTACTS[int(ref[1:]) - 1], ref)
            continue
         mapping = dict(zip(CONTACT_PINS, (CONTACTS[n - 1] for n in PAIR) if ref == "J2" else CONTACTS, strict=True))
         mapping.update({"6": "AREF", "16": "BREF"})
         require(net == mapping.get(pin, f"unconnected-({ref}-Pad{pin})"), name + " pin map " + ref + " " + pin)
         if pin.startswith("P"):
            dx, side = power_lands[pin]
            dy = side * (2.375 if header else 4.675)
         else:
            dx = ((int(pin) - 1) % 10 - 4.5) / 2
            dy = (-1 if int(pin) <= ROW_LENGTH else 1) * (3.15 if header else 4.75)
         x, y = ({"J1": 15, "J2": 235}[ref] + dx, 10 - dy) if header else (28.3 + dx, 11.5 + dy)
         require(abs(float(land["land_x_mm"]) - x) < TOLERANCE and abs(float(land["land_y_mm"]) - y) < TOLERANCE, name + " land " + ref + " " + pin)
      require(not pins, name + " pin omissions")


def check_level() -> None:
   """Check all six harness paths from the support through both J4 wiring returns."""
   card = BOARDS / "LevelCard"
   xml = (card / "checks/connectivity.xml").read_bytes()
   core = (BOARDS / "Core/checks/Connectivity.xml").read_bytes()
   require(b"<!" not in xml + core, "Unexpected XML declaration")
   nets = {net.attrib["name"].lstrip("/"): {(n.attrib["ref"], n.attrib["pin"]) for n in net.findall("node")} for net in netlist(xml).findall("./nets/net")}
   j4 = {n.attrib["pin"]: net.attrib["name"].lstrip("/") for net in netlist(core).findall("./nets/net") for n in net.findall("node") if n.attrib["ref"] == "J4"}
   for row, pin, num in zip(rows(card / "contacts.csv"), "321456", "123456", strict=True):
      net = row["net"]
      require(row["j4"] == num and row["pot_pin"] == pin and row["wire"] == "W" + num, "Level harness")
      require(nets[net] == {("W" + num, "1"), ("RV1", pin)} and j4[num] == ("GND" if num in "34" else net), "Volume direction " + num)


MANIFEST = ROOT / "hardware/BENCH-01.sha256"


def inputs() -> dict[str, Path]:
   """Collect exactly the build sources and outputs, without local caches or legacy archives."""
   files = {}
   for directory in ("hardware", "mechanical/cad", "mechanical/dock", "mechanical/bridge-covers", "mechanical/u-case", "manufacturing/dock", "manufacturing/bridge-covers", "manufacturing/u-case", "design/industrial", "firmware", "software"):
      for path in sorted((ROOT / directory).rglob("*")):
         if not path.is_file() or path == MANIFEST or path.suffix.lower() in {".log", ".zip", ".pyc", ".bak", ".kicad_prl", ".tmp", ".jpg", ".html", ".lck"} or path.name.startswith("~") or any(d.startswith(".") or d.endswith("-backups") for d in path.relative_to(ROOT).parts):
            continue
         require(path.resolve().is_relative_to(ROOT) and not path.is_symlink(), str(path))
         files[path.relative_to(ROOT).as_posix()] = path
   return files


def check_manifest(*, record: bool = False) -> None:
   """Bind all verification reports to the exact exports with an explicit review action."""
   data = "".join(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {key}\n" for key, path in sorted(inputs().items()))
   if record:
      MANIFEST.write_text(data, encoding="utf-8", newline="\n")
   expected = MANIFEST.read_text(encoding="utf-8")
   if data != expected:
      diff = set(data.splitlines()) ^ set(expected.splitlines())
      raise ValueError("Design differs from the reviewed manifest: " + ", ".join(sorted({line[66:] for line in diff})[:10]))


def verify() -> list[dict[str, str]]:
   """Require a coherent set of six designs before preparing a review kit."""
   check_contacts()
   check_level()
   records = []
   for board in ARTICLES:
      check_board(board)
      records.extend(parts(board))
   return records


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--record", action="store_true", help="Refresh after full external CAD, simulation and CAM review")
   args = parser.parse_args()
   logging.getLogger(__name__).info("Checked %d part records", len(verify()))
   check_manifest(record=args.record)
