"""Compare DOCK-02 fabrication files against KiCad plus independent geometric checks."""

import argparse
import logging
import math
import warnings
from pathlib import Path

import pcbnew as pcb
from check_handoff import check_bounds, check_drill, check_tracks, flash_map, location, rectangle, require, table, verify_job
from gerbonara import LayerStack
from gerbonara.apertures import CircleAperture, RectangleAperture
from gerbonara.graphic_objects import Flash, Line
from interconnect.verify_cam import head_check

FOLDER = Path(__file__).resolve().parents[1] / "DeskBridge"
HOLES = {(8.5, -65.25): 2.4, (23.5, -50.05): 2.4, (8.5, -17.6): 2.4, (23.5, -2.4): 2.4}
TARGETS = {(2.5, -2.5), (29.5, -2.5), (2.5, -65.15)}
POSTS = {(x, y): 1.2 for x in (11.25, 20.75) for y in (-60.025, -55.275, -12.375, -7.625)}
TAB_X = (7.325, 24.675)
PASTE_COUNT = 44
SIZE_TOLERANCE = 1e-6


def pin_size(pad: pcb.PAD) -> tuple[float, float]:
   """Use the FX23L header drawing, including both mechanical hold-down tabs."""
   point = location(pad)
   if point in HOLES:
      return 2.4, 2.4
   if point in TARGETS:
      return 1.0, 1.0
   if point in POSTS:
      return 1.6, 1.6
   if point[0] in TAB_X:
      return 2.45, 3.2
   return 0.30, 1.90


def validate_primitives(stack: LayerStack) -> None:
   """For these plots only copper can contain tracks and only silk uses clear polarity."""
   for (side, kind), layer in stack.graphic_layers.items():
      if kind == "silk":
         continue
      allowed = {"copper": (Flash, Line), "outline": (Line,), "mask": (Flash,), "paste": (Flash,)}[kind]
      for obj in layer.objects:
         require(isinstance(obj, allowed) and obj.polarity_dark, f"Unexpected object or polarity on {side} {kind}")
         require(getattr(obj.aperture, "hole_dia", None) is None, f"Unexpected hollow aperture on {side} {kind}")
         if isinstance(obj, Line):
            require(isinstance(obj.aperture, CircleAperture), f"Noncircular stroke on {side} {kind}")


def compare_layer(stack: LayerStack, board: pcb.BOARD, side: str) -> None:
   """Reconcile every stroke, pad, mask opening and top paste aperture."""
   copper = stack[side, "copper"]
   check_tracks(board, copper, side)
   front = side == "top"
   lands = flash_map(copper)
   masks = flash_map(stack[side, "mask"])
   paste = flash_map(stack[side, "paste"]) if front else {}
   require(not front or len(paste) == PASTE_COUNT, "Paste count")
   for fp in board.GetFootprints():
      for pad in fp.Pads():
         pt = location(pad)
         if not front and pt not in HOLES and pt not in POSTS:
            continue
         round_pad = pt in HOLES or pt in POSTS or pt in TARGETS
         shape = CircleAperture if round_pad else RectangleAperture
         size = pin_size(pad)
         require(math.dist(pcb.ToMM(pad.GetSize()), size) < SIZE_TOLERANCE, f"Land size {pt}")
         mask = masks.pop(pt)
         require(isinstance(mask.aperture, shape), f"Mask shape {pt}")
         check_bounds(mask, pad, side, mask=True)
         require(pcb.ToMM(pad.GetSolderMaskExpansion(pcb.F_Mask if front else pcb.B_Mask)) == (0.5 if pt in TARGETS else 0.0), "Mask expansion")
         if pt in HOLES:
            continue
         flash = lands.pop(pt)
         check_bounds(flash, pad, side)
         require(isinstance(flash.aperture, shape), f"Copper shape {pt}")
         require(flash.attrs[".P"] == (fp.GetReference(), pad.GetNumber()), f"X2 pin {pt}")
         require(flash.attrs[".N"] == ((pad.GetNetname(),) if pad.GetNetname() else ()), f"X2 net {pt}")
         if not round_pad:
            opening = paste.pop(pt)
            require(isinstance(opening.aperture, RectangleAperture), f"Paste shape {pt}")
            check_bounds(opening, pad, side)
   require(not lands and not masks and not paste, f"Unmatched {side} plots")


def verify() -> str:
   """Check the exact input files without rewriting them."""
   fab = FOLDER / "fabrication"
   verify_job(fab, "DeskBridge", "01")
   board = pcb.LoadBoard(str(FOLDER / "DeskBridge.kicad_pcb"))
   with warnings.catch_warnings(record=True) as notes:
      warnings.simplefilter("always")
      stack = LayerStack.open(fab)
      list(stack.drill_layers)
   for note in notes:
      require("G90 header statement found after end of header" in str(note.message), str(note.message))
   expected = {(side, layer) for side in ("top", "bottom") for layer in ("silk", "copper", "mask")}
   require(stack.graphic_layers.keys() == expected | {("top", "paste"), ("mechanical", "outline")}, "Layer set")
   validate_primitives(stack)
   rectangle(stack, 0, 0, 32, 67.65)
   check_drill(stack.drill_pth, POSTS, "PTH")
   check_drill(stack.drill_npth, HOLES, "NPTH")
   pads = [pad for fp in board.GetFootprints() for pad in fp.Pads()]
   for kind, holes in ((pcb.PAD_ATTRIB_NPTH, HOLES), (pcb.PAD_ATTRIB_PTH, POSTS)):
      require({location(pad): pcb.ToMM(pad.GetDrillSize().x) for pad in pads if pad.GetAttribute() == kind} == holes, "Board hole pattern")
   require({location(pad) for fp in board.GetFootprints() if fp.GetReference().startswith("FID") for pad in fp.Pads()} == TARGETS, "Optical targets")
   placements = {row["Reference"]: (row["Part"], (float(row["X_mm"]), -float(row["Y_mm"])), float(row["Rotation_deg"])) for row in table(FOLDER / "placement.csv")}
   for fp in board.GetFootprints():
      if fp.GetReference().startswith("J"):
         require(fp.GetLayer() == pcb.F_Cu and placements.pop(fp.GetReference()) == (fp.GetValue(), location(fp), fp.GetOrientationDegrees()), "Connector placement")
   require(not placements, "Unknown placement")
   for side in ("top", "bottom"):
      compare_layer(stack, board, side)
   for track in board.GetTracks():
      start, end = pcb.ToMM(track.GetStart()), pcb.ToMM(track.GetEnd())
      head_check((start[0], -start[1]), (end[0], -end[1]), pcb.ToMM(track.GetWidth()), HOLES)
   return (
      "DeskBridge 01 | 32 x 67.65 mm | 1.60 mm FR4 ENIG | 35 um copper on both sides\n"
      "Two top headers, four hold-downs, three optical targets, 44 paste openings, 8 plated and 4 unplated holes.\n"
      f"Gerbonara compared {len(board.GetTracks())} copper strokes with KiCad by layer, endpoints, width and X2 net.\n"
      "Land and mask sizes checked. Minimum 0.30 mm between traces and a centered 4 mm diameter fastener.\n"
      f"{len(notes)} Excellon G90 header advisories. All drill diameters and locations matched.\n"
      "Manual supplier review, assembled contact inspection, mating and measurements remain open. No power.\n"
   )


if __name__ == "__main__":
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--write", action="store_true")
   result = verify()
   if parser.parse_args().write:
      (FOLDER / "checks/CAM.txt").write_text(result, encoding="utf-8", newline="\n")
   logging.basicConfig(level=logging.INFO)
   logging.getLogger(__name__).info("%s", result.rstrip())
