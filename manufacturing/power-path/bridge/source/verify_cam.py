"""Read the plotted Amp boards as a fabricator would, with independent mechanical limits."""

import argparse
import json
import logging
import math
import warnings
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import pcbnew as pcb
from check_handoff import check_bounds, check_drill, check_tracks, flash_map, index, location, rectangle, require, table
from gerbonara import LayerStack
from gerbonara.apertures import CircleAperture
from gerbonara.graphic_objects import Flash, Line

HOME = Path(__file__).resolve().parents[1]
PORT = "AmpPort"
RACK = "AmpRack"
DESK = "AmpDesk"
Point = tuple[float, float]
Pin = tuple[str, str, str]
LANDS = {
   PORT: [(25.05, 14.75), (31.55, 8.25), (11.3, 14.75), (45.3, 8.25)],
   RACK: [(11.75, 6.75), (18.25, 13.25), (231.75, 6.75), (238.25, 13.25)],
   DESK: [(12.75, 6.75), (19.25, 13.25), (12.75, 54.4), (19.25, 60.9)],
}
BORES = {
   PORT: [(20.8, 3.9, 3.4), (35.8, 19.1, 2.4), (2.3, 3, 2.85), (54.3, 3, 2.85), (2.3, 20, 2.85), (54.3, 20, 2.85), (19.7, 19.1, 2.4)],
   RACK: [(7.5, 17.6, 3.4), (22.5, 2.4, 2.4), (227.5, 17.6, 3.4), (242.5, 2.4, 2.4), (6.4, 2.4, 2.4), (226.4, 2.4, 2.4)],
   DESK: [(8.5, 17.6, 3.4), (23.5, 2.4, 2.4), (8.5, 65.25, 3.4), (23.5, 50.05, 2.4), (7.4, 2.4, 2.4), (7.4, 50.05, 2.4)],
}
OUTLINE = {PORT: (56.6, 23), RACK: (250, 20), DESK: (32, 67.65)}
FILES = {
   "F_Cu.gtl": "Copper,L1,Top",
   "B_Cu.gbl": "Copper,L2,Bot",
   "F_Mask.gts": "SolderMask,Top",
   "B_Mask.gbs": "SolderMask,Bot",
   "F_Silkscreen.gto": "Legend,Top",
   "B_Silkscreen.gbo": "Legend,Bot",
   "Edge_Cuts.gm1": "Profile",
}
NETS = ("/AMP_12", "/AMP_RET")
TOL = 1e-6
LOG = logging.getLogger(__name__)


def pins(name: str) -> dict[Point, Pin]:
   """Use the installed contact assignments without borrowing the PCB generator."""
   refs = [("J1", "1"), ("J1", "2"), *([("W1", "1"), ("W2", "1")] if name == PORT else [("J2", "1"), ("J2", "2")])]
   return {(x, -y): (ref, pin, net) for (x, y), (ref, pin), net in zip(LANDS[name], refs, NETS * 2, strict=True)}


def job(folder: Path) -> None:
   """Check the exact file set, project, copper, dielectric, plotting units and polarity."""
   name = folder.name
   fab = folder / "fabrication"
   description = json.loads((fab / f"{name}-job.gbrjob").read_bytes())
   spec = description["GeneralSpecs"]
   require(spec["ProjectId"]["Name"] == name and spec["ProjectId"]["Revision"] == "01", "Job identity")
   require((spec["BoardThickness"], spec["LayerNumber"], spec["Finish"]) == (1.6, 2, "ENIG"), "Stack")
   require(spec["Size"] == dict(zip(("X", "Y"), [v + 0.1 for v in OUTLINE[name]], strict=True)), "Profile bounding box")
   stack = description["MaterialStackup"]
   expected = [("SolderMask", 0.01), ("Copper", 0.105), ("Dielectric", 1.39), ("Copper", 0.105), ("SolderMask", 0.01)]
   require([(layer["Type"], layer["Thickness"]) for layer in stack if "Thickness" in layer] == expected and [layer.get("Material") for layer in stack if layer["Type"] == "Dielectric"] == ["FR4"], "Material stack")
   layers = index(description["FilesAttributes"], "Path")
   require(layers.keys() == {f"{name}-{suffix}" for suffix in FILES}, "Job layers")
   require({p.name for p in fab.iterdir()} == layers.keys() | {f"{name}-{suffix}" for suffix in ("job.gbrjob", "PTH.drl", "NPTH.drl")}, "Unexpected or missing fabrication file")
   for suffix, function in FILES.items():
      filename = f"{name}-{suffix}"
      entry = layers[filename]
      data = (fab / filename).read_text()
      sign = "Negative" if "Mask" in function else "Positive"
      require((entry["FileFunction"], entry["FilePolarity"]) == (function, sign), f"Job layer {filename}")
      role = function.replace("SolderMask", "Soldermask").replace("Profile", "Profile,NP")
      require(f"%TF.FileFunction,{role}*%" in data and (function == "Profile" or f"%TF.FilePolarity,{sign}*%" in data), f"Plot layer {filename}")
      require("%MOMM*%" in data and "%FSLAX46Y46*%" in data and data.rstrip().endswith("M02*"), f"Units or incomplete plot {filename}")
   for kind, plated in (("PTH", "Plated"), ("NPTH", "NonPlated")):
      data = (fab / f"{name}-{kind}.drl").read_text()
      require(f"TF.FileFunction,{plated},1,2,{kind}" in data and "\nMETRIC\n" in data and "\n%\nG90\nG05\n" in data and data.rstrip().endswith("M30"), "Drill metadata")


def assembly(folder: Path, board: pcb.BOARD) -> dict[Point, pcb.PAD]:
   """Compare polarity, MPN-free bare variant, pad coordinates and manual datum placements."""
   name = folder.name
   bom = table(folder / "BOM.csv")
   require(bom == [{"Reference": "PCB", "Quantity": "1", "Design": name, "Revision": "01", "Process": "FR4 105um both faces ENIG", "Population": "Bare only", "Alternate": "None"}], "Bare BOM")
   coords = table(folder / "contacts.csv")
   direct = {(float(row["Land_X_mm"]), -float(row["Land_Y_mm"])): (row["Reference"], row["Contact"], "/" + row["Net"]) for row in coords}
   require(direct == pins(name) and len(direct) == len(coords), "Contact ledger")
   sites = index(table(folder / "placement.csv"), "Reference")
   pads = {}
   for fp in board.GetFootprints():
      ref = fp.GetReference()
      row = sites.pop(ref)
      require((row["Side"], row["Fit"], row["Part"], float(row["Rotation_deg"])) == ("Top", "Bare", fp.GetValue(), 0), f"Placement {ref}")
      require((fp.GetLayer(), fp.GetOrientationDegrees(), location(fp)) == (pcb.F_Cu, 0, (float(row["X_mm"]), -float(row["Y_mm"]))), f"CAD datum {ref}")
      for pad in fp.Pads():
         pt = location(pad)
         require(pt not in pads and pad.GetShape() == pcb.PAD_SHAPE_CIRCLE, "Unexpected land")
         pads[pt] = pad
         if pt in direct:
            require((ref, pad.GetNumber(), pad.GetNetname()) == direct[pt] and pad.GetAttribute() == pcb.PAD_ATTRIB_PTH, f"Pin identity {pt}")
         else:
            require(pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH and not pad.GetNetname(), f"Insulated mounting hole {pt}")
   require(not sites, "Unmatched placement")
   return pads


def shapes(stack: LayerStack) -> None:
   """Reject clear islands, hidden negative artwork and extra objects."""
   wanted = {(side, kind) for side in ("top", "bottom") for kind in ("copper", "mask", "silk")} | {("mechanical", "outline")}
   require(stack.graphic_layers.keys() == wanted, "Layer set")
   for (_, kind), layer in stack.graphic_layers.items():
      require(layer.objects, "Empty artwork")
      if kind == "silk":
         continue
      allowed = {"copper": (Line, Flash), "mask": (Flash,), "outline": (Line,)}[kind]
      for element in layer.objects:
         require(isinstance(element, allowed) and element.polarity_dark, "Unexpected object or polarity")
         require(isinstance(element.aperture, CircleAperture) and not element.aperture.hole_dia, "Unexpected aperture")
         if kind == "outline":
            require(math.isclose(element.aperture.diameter, 0.1), "Route centerline width")


def layer_check(stack: LayerStack, board: pcb.BOARD, pads: dict[Point, pcb.PAD], name: str, side: str) -> None:
   """Match every copper stroke, X2 contact identity and mask opening to the drill plan."""
   copper = stack[side, "copper"]
   check_tracks(board, copper, side)
   lands = flash_map(copper)
   masks = flash_map(stack[side, "mask"])
   require(lands.keys() == pins(name).keys() and masks.keys() == pads.keys(), f"{side} land or mask count")
   for pt, pad in pads.items():
      check_bounds(masks[pt], pad, side, mask=True)
      if pt not in lands:
         require(math.isclose(masks[pt].aperture.diameter, pcb.ToMM(pad.GetDrillSize().x)), "NPTH mask")
         continue
      land = lands[pt]
      ref, pin, net = pins(name)[pt]
      require(land.attrs[".P"] == (ref, pin) and land.attrs[".N"] == (net,), f"{side} X2 net {pt}")
      check_bounds(land, pad, side)
      diameter = 7.5 if ref.startswith("J") else 3.2
      require(math.isclose(land.aperture.diameter, diameter) and math.isclose(masks[pt].aperture.diameter, diameter + 0.2), f"{side} aperture {pt}")


def expected_segments(name: str) -> Counter:
   """Define the full path in plot coordinates including all four narrow ends."""
   result = Counter()
   for i, net in enumerate(NETS):
      (a, b), (c, d) = LANDS[name][i::2]
      points = [(a, -b), (c, -d)]
      widths = [3.6]
      if name != PORT:
         points[1:1] = [(29, -b), (221, -b)] if name == RACK else [(a, -24), (a, -43.65)]
         widths = [3.6, 6.0, 3.6]
      for start, end, width in zip(points[:-1], points[1:], widths, strict=True):
         result[net, tuple(sorted((start, end))), width] += 1
   return result


def head_gap(name: str, tracks: list[Line]) -> float:
   """Find the closest plotted copper to a centered key or insulating fastener envelope."""
   gaps = []
   for x, y, drill in BORES[name]:
      radius = 2.25 if math.isclose(drill, 2.85) else 2
      for point, (ref, _, _) in pins(name).items():
         gaps.append(math.dist((x, -y), point) - radius - (3.75 if ref.startswith("J") else 1.6))
      for tr in tracks:
         start, end = sorted([(tr.x1, tr.y1), (tr.x2, tr.y2)])
         nearest = (min(max(x, start[0]), end[0]), min(max(-y, start[1]), end[1]))
         gaps.append(math.dist((x, -y), nearest) - radius - tr.aperture.diameter / 2)
   return min(gaps)


def verify(folder: Path) -> str:
   """Reopen one fab set without writing or regenerating its input files."""
   name = folder.name
   job(folder)
   board = pcb.LoadBoard(str(folder / f"{name}.kicad_pcb"))
   pads = assembly(folder, board)
   pth = {pt: 3.6 if ref.startswith("J") else 1.5 for pt, (ref, _, _) in pins(name).items()}
   npth = {(x, -y): size for x, y, size in BORES[name]}
   require({point: pcb.ToMM(pad.GetDrillSize().x) for point, pad in pads.items()} == pth | npth, "Drill coordinates")
   with warnings.catch_warnings(record=True) as notes:
      warnings.simplefilter("always")
      stack = LayerStack.open(folder / "fabrication")
      list(stack.drill_layers)
   for note in notes:
      require("G90 header statement found after end of header" in str(note.message), str(note.message))
   shapes(stack)
   rectangle(stack, 0, 0, *OUTLINE[name])
   check_drill(stack.drill_npth, npth, "NPTH")
   check_drill(stack.drill_pth, pth, "PTH")
   gaps = []
   for side in ("top", "bottom"):
      layer_check(stack, board, pads, name, side)
      tracks = [stroke for stroke in stack[side, "copper"].objects if isinstance(stroke, Line)]
      routes = Counter((tr.attrs[".N"][0], tuple(sorted(((tr.x1, tr.y1), (tr.x2, tr.y2)))), tr.aperture.diameter) for tr in tracks)
      require(routes == expected_segments(name), "Rail width, continuity or net")
      gaps.append(head_gap(name, tracks))
   require(min(gaps) >= 0.45 - TOL, "Fastener clearance")
   return (
      f"{name} 01 | KiCad {pcb.GetBuildVersion()} and Gerbonara {version('gerbonara')}\n"
      f"{OUTLINE[name][0]} x {OUTLINE[name][1]} mm centerline, FR4, ENIG, 105 um Cu on both faces. Bare only.\n"
      f"{len(pth)} plated and {len(npth)} nonplated bores. Verified centers, tools, pads, X2 pin identities, mask and placement.\n"
      f"{len(board.GetTracks())} rail strokes verified by net, layer, width and endpoints. Minimum nominal clearance to centered key or head {min(gaps):.3f} mm.\n"
      f"{len(notes)} Excellon G90 post-header advisories. Absolute metric mode precedes all drill positions.\n"
      "Supplier preview, legend review, plated finish, electrical contact and physical fit remain open. HOLD. No power.\n"
   )


if __name__ == "__main__":
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--write", action="store_true")
   args = parser.parse_args()
   logging.basicConfig(level=logging.INFO)
   for project in OUTLINE:
      text = verify(HOME / project)
      target = HOME / project / "checks/CAM.txt"
      if args.write:
         target.write_text(text, encoding="utf-8", newline="\n")
      else:
         require(target.read_text(encoding="utf-8") == text, "Stale CAM report")
      LOG.info("%s", text.rstrip())
