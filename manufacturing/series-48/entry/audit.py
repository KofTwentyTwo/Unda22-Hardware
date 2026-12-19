"""Inspect primary X2 artwork and Excellon independently of the generator.

Use KiCad 9 pcbnew plus Gerbonara 1.6.3. SPDX-License-Identifier: MIT
"""

import csv
import json
import math
import sys
import warnings
from collections import Counter
from importlib.metadata import version
from pathlib import Path
from xml.etree import ElementTree

import pcbnew as pcb
from check_handoff import check_bounds, check_drill, check_tracks, flash_map, location, rectangle, require
from gerbonara import LayerStack

BOARD_THICKNESS_MM = 1.6
COPPER_LAYERS = 2
SMALL_VIA_DRILL_MM = 0.45
BASE = Path(__file__).resolve().parents[1]
SIZE = {"SupplyPort": (42, 24), "AmpInlet": (42, 24), "Desk48": (36, 71.65), "Rack48": (112, 26), "Entry48": (54, 108)}


def _read_artwork(folder: Path) -> LayerStack:
   """Verify revision, stack and nominal outline before inspecting the artwork."""
   name = folder.name
   fab = folder / "fabrication"
   job = json.loads((fab / f"{name}-job.gbrjob").read_bytes())
   props = job["GeneralSpecs"]
   revision = "02" if name == "Entry48" else "01"
   require(props["ProjectId"]["Name"] == name and props["ProjectId"]["Revision"] == revision, "Revision")
   require(props["BoardThickness"] == BOARD_THICKNESS_MM and props["LayerNumber"] == COPPER_LAYERS and props["Finish"] == "ENIG", "Stack")
   require([x["Thickness"] for x in job["MaterialStackup"] if x["Type"] == "Copper"] == ([0.07, 0.07] if name == "Entry48" else [0.105, 0.105]), "Copper")
   with warnings.catch_warnings(record=True) as notes:
      warnings.simplefilter("always")
      stack = LayerStack.open(fab)
      list(stack.drill_layers)
   for note in notes:
      require("G90 header statement found after end of header" in str(note.message), str(note.message))
   rectangle(stack, 0, 0, *SIZE[name])
   return stack


def _via_drills(board: pcb.BOARD) -> dict[tuple[float, float], float]:
   """Index via drill diameters by the plotted hole center."""
   return {location(track): pcb.ToMM(track.GetDrillValue()) for track in board.GetTracks() if isinstance(track, pcb.PCB_VIA)}


def inspect(folder: Path) -> str:
   """Check the actual drill, net, pad, paste and track records for this board."""
   name = folder.name
   board = pcb.LoadBoard(str(folder / f"{name}.kicad_pcb"))
   stack = _read_artwork(folder)
   pads, pth, npth, contacts, paste = {}, {}, {}, {}, {}
   with (folder / "contacts.csv").open(encoding="utf-8") as f:
      spec = Counter((row["Reference"], row["Pin"], ("" if row["Net"].startswith("unconnected-") else "/") + row["Net"], float(row["X_mm"]), -float(row["Y_mm"])) for row in csv.DictReader(f))
   for fp in board.GetFootprints():
      for pad in fp.Pads():
         point = location(pad)
         require(point not in pads, "Duplicate land")
         pads[point] = pad
         if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
            npth[point] = pcb.ToMM(pad.GetDrillSize().x)
            continue
         if pad.IsOnLayer(pcb.F_Paste):
            paste[point] = pad
         if pad.GetNumber():
            contacts[point] = (fp.GetReference(), pad.GetNumber(), pad.GetNetname())
         if pad.GetDrillSize().x:
            pth[point] = pcb.ToMM(pad.GetDrillSize().x)
   require(Counter((*contact, *pt) for pt, contact in contacts.items()) == spec, "Placement ledger")
   vias = _via_drills(board)
   check_drill(stack.drill_pth, pth | vias, "Plated")
   check_drill(stack.drill_npth, npth, "Unplated")
   for side in ("top", "bottom"):
      copper = stack[side, "copper"]
      check_tracks(board, copper, side)
      flashes = flash_map(copper)
      masks = flash_map(stack[side, "mask"])
      wanted = set(contacts if side == "top" else pth)
      require(set(flashes) == wanted | set(vias), side + " copper")
      require(set(masks) == wanted | set(npth), side + " mask")
      for xy in masks:
         check_bounds(masks[xy], pads[xy], side, mask=True)
      for pt in wanted:
         check_bounds(flashes[pt], pads[pt], side)
         attrs = flashes[pt].attrs
         require((*attrs[".P"][:2], attrs[".N"][0]) == contacts[pt], f"Wrong X2 net {pt}")
      for pt, drill in vias.items():
         require(math.isclose(flashes[pt].aperture.diameter, drill + (0.55 if drill == SMALL_VIA_DRILL_MM else 0.7)), "Via copper")
   if paste:
      stencil = flash_map(stack["top", "paste"])
      require(stencil.keys() == paste.keys(), "Stencil")
      for pt, pad in paste.items():
         check_bounds(stencil[pt], pad, "top")
   xml = (folder / "checks/net.xml").read_text(encoding="utf-8")
   require("<!" not in xml and "\x00" not in xml, "Unsafe XML")
   doc = ElementTree.fromstring(xml)  # noqa: S314 - UTF-8 without declarations
   nodes = [(node.attrib["ref"], node.attrib["pin"], net.attrib["name"]) for net in doc.findall("nets/net") for node in net.findall("node")]
   require(len(nodes) == len(set(nodes)) and set(nodes) == set(contacts.values()), "Schematic to X2")
   return f"{name} | {len(nodes)} pins | {len(contacts)} lands | {len(pth) + len(vias)} plated | {len(npth)} NPTH | {len(paste)} stencil apertures"


if __name__ == "__main__":
   require(version("gerbonara") == "1.6.3", "Gerbonara version")
   for project in SIZE:
      path = BASE / ("entry" if project == "Entry48" else "bridge") / project
      result = inspect(path)
      (path / "checks/CAM.txt").write_text(result + "\n", encoding="utf-8", newline="\n")
      sys.stdout.write(result + "\n")
