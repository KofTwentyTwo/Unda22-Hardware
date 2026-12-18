"""Rebuild AmpCut and audit KiCad 9 exports in a disposable directory.

SPDX-License-Identifier: MIT
"""

import csv
import logging
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from schematic import BASE, FIELDS, NETS, TITLE, contacts, design, kind_of, pin_details, read_bom

LOG = logging.getLogger(__name__)
SHEET = TITLE + ".kicad_sch"
BOM_FIELDS = ("Value", "Manufacturer", "MPN", "Package", "Function", "Source")
Connections = dict[tuple[str, str], tuple[str, str, str]]


def kicad(work: Path, *args: str) -> str:
   """Use a local CAD executable and surface any failed checks."""
   tool = shutil.which("kicad-cli")
   if not tool:
      raise FileNotFoundError("kicad-cli")
   result = subprocess.run([tool, *args], cwd=work, text=True, capture_output=True, check=False, timeout=90)  # noqa: S603 - fixed CAD commands on local sources
   report = result.stdout + result.stderr
   if result.returncode:
      detail = work / "erc.txt"
      raise ValueError(report + (detail.read_text(encoding="utf8") if detail.exists() else ""))
   return report.strip()


def expected_connections() -> Connections:
   """Count deliberate no-connects and check the electrical pin types too."""
   expected: Connections = {}
   for ref, nets in NETS.items():
      kind = kind_of(ref)
      for (number, raw, _, _), net in zip(contacts(kind), nets.split(), strict=True):
         name, direction = pin_details(kind, number, raw)
         if net == "-" and direction != "no_connect":
            direction += "+no_connect"
         expected[ref, str(number)] = (net, "" if name == "_" else name, direction)
   return expected


def export_connections(doc: ElementTree.Element) -> Connections:
   """Preserve every pin, rejecting repeated nodes and joined no-connects."""
   found: Connections = {}
   seen: set[str] = set()
   for net in doc.findall("nets/net"):
      name = net.attrib["name"]
      nodes = net.findall("node")
      isolated = name.startswith("unconnected-")
      if name in seen or not nodes or isolated != (len(nodes) == 1):
         raise ValueError(f"Invalid net {name}")
      seen.add(name)
      for node in nodes:
         key = (node.attrib["ref"], node.attrib["pin"])
         if key in found:
            raise ValueError(f"Duplicate pin {key}")
         found[key] = ("-" if isolated else name.removeprefix("/"), node.get("pinfunction", ""), node.attrib["pintype"])
   return found


def inspect_netlist(path: Path) -> str:
   """Match the complete KiCad export, including the four electrical ports."""
   doc = ElementTree.parse(path).getroot()  # noqa: S314 - fresh local KiCad export
   found = export_connections(doc)
   expected = expected_connections()
   if found != expected:
      raise ValueError(f"Pin differences {found.items() ^ expected.items()}")
   refs: set[str] = set()
   items = read_bom()
   for part in doc.findall("components/comp"):
      ref = part.attrib["ref"]
      if ref in refs or ref not in items:
         raise ValueError(f"Unexpected part {ref}")
      refs.add(ref)
      props = {p.attrib["name"] for p in part.findall("property")}
      if any((tag in props) != (ref in FIELDS) for tag in ("exclude_from_bom", "exclude_from_board")) or "dnp" in props:
         raise ValueError(f"Incorrect population {ref}")
      if part.findtext("value") != items[ref]["Value"] or part.findtext("fields/field[@name='MPN']") != items[ref].get("MPN", ""):
         raise ValueError(f"Part mismatch {ref}")
   if refs != items.keys():
      raise ValueError(f"Missing parts {items.keys() - refs}")
   nets = {net for net, _, _ in found.values()} - {"-"}
   return f"{len(found)} pins, {len(nets)} named nets, {len(refs)} references including {len(FIELDS)} electrical boundaries"


def inspect_bom(path: Path) -> str:
   """Check a separate ungrouped KiCad BOM against all populated source rows."""
   expected: Counter[tuple[str, ...]] = Counter((ref, *(row[key] for key in BOM_FIELDS)) for ref, row in read_bom().items() if ref not in FIELDS)
   with path.open(encoding="utf-8-sig", newline="") as stream:
      exported = csv.reader(stream)
      if tuple(next(exported)) != ("Refs", *BOM_FIELDS):
         raise ValueError("Invalid exported BOM header")
      found = Counter(tuple(row) for row in exported)
   if found != expected:
      raise ValueError(f"BOM differences {expected - found} {found - expected}")
   return f"{found.total()} populated items, values, manufacturers, MPNs, packages, functions and source URLs"


def inspect_sheet(work: Path) -> str:
   """Require byte-for-byte regeneration before comparing ERC, XML and CSV."""
   for name, body in design().items():
      raw = body.encode("utf8")
      if (BASE / name).read_bytes() != raw:
         raise ValueError(f"Stale file {name}")
      (work / name).write_bytes(raw)
   version = kicad(work, "version")
   if not version.startswith("9."):
      raise ValueError(f"Expected KiCad 9, found {version}")
   kicad(work, "sch", "erc", "--severity-all", "--exit-code-violations", "--output", "erc.txt", SHEET)
   erc = (work / "erc.txt").read_text(encoding="utf8").strip().splitlines()
   kicad(work, "sch", "export", "netlist", "--format", "kicadxml", "--output", "pins.xml", SHEET)
   pins = inspect_netlist(work / "pins.xml")
   kicad(work, "sch", "export", "bom", "--fields", "Reference,Value,Manufacturer,MPN,Package,Function,Datasheet", "--labels", ",".join(("Refs", *BOM_FIELDS)), "--exclude-dnp", "--output", "parts.csv", SHEET)
   bom = inspect_bom(work / "parts.csv")
   return "\n".join((f"AmpCut P2 / KiCad {version} / regenerated project matches", *erc[1:], pins, bom, "Schematic checks only. HOLD fabrication and power."))


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO, format="%(message)s")
   with TemporaryDirectory(prefix="ampcut-") as temp:
      LOG.info("%s", inspect_sheet(Path(temp)))
