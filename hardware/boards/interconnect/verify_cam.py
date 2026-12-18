"""Verify the complete rack bridge and coupon plots against KiCad and the physical jig."""

import argparse
import math
import warnings
from collections import Counter
from pathlib import Path

import pcbnew as pcb
from check_handoff import check_drill, flash_map, location, rectangle, require, table, verify_job
from gerbonara import LayerStack
from gerbonara.graphic_objects import Flash, Line


def line_key(net, start, end, width):
   """Normalize direction and coordinates for a complete copper stroke comparison."""
   return net, tuple(sorted((tuple(round(x, 5) for x in start), tuple(round(x, 5) for x in end)))), round(width, 5)


def head_check(a, b, width, drills):
   """Guard an OD 4.0 fastener and at least 0.30 radial margin on both outer layers."""
   for x, y in drills:
      u, v = b[0] - a[0], b[1] - a[1]
      t = max(0, min(1, ((x - a[0]) * u + (y - a[1]) * v) / (u * u + v * v)))
      gap = math.hypot(a[0] + u * t - x, a[1] + v * t - y) - width / 2 - 2
      require(gap >= 0.30 - 1e-6, f"Fastener/copper gap {gap:.3f} at {x},{y}")


def verify(name):
   """Inspect manufacturing data and trace every plotted segment back to the board."""
   folder = Path(name)
   fab = folder / "fabrication"
   bridge = name == "RackBridge"
   verify_job(fab, name, "01")
   board = pcb.LoadBoard(str(folder / f"{name}.kicad_pcb"))
   with warnings.catch_warnings(record=True) as notes:
      warnings.simplefilter("always")
      stack = LayerStack.open(fab)
      list(stack.drill_layers)
   for note in notes:
      require("G90 header statement found after end of header" in str(note.message), str(note.message))
   level = name == "LevelCard"
   width, height = (18.5, 18.5) if level else (250, 20) if bridge else (56.6, 23)
   rectangle(stack, 0, 0, width, height)
   npth, pth, smd, pins, placements = {}, {}, set(), {}, {}
   for fp in board.GetFootprints():
      ref = fp.GetReference()
      if ref.startswith("J") or ref == "RV1":
         placements[ref] = (fp.GetValue(), location(fp), fp.GetOrientationDegrees(), fp.GetLayer())
      for pad in fp.Pads():
         pt = location(pad)
         if pad.GetAttribute() == pcb.PAD_ATTRIB_NPTH:
            npth[pt] = pcb.ToMM(pad.GetDrillSize().x)
            continue
         number = pad.GetNumber()
         pins[pt] = (ref, number, pad.GetNetname())
         if pad.GetAttribute() == pcb.PAD_ATTRIB_SMD:
            smd.add(pt)
         else:
            pth[pt] = pcb.ToMM(pad.GetDrillSize().x)
            require(pth[pt] == (1.1 if ref.startswith("W") else 1.0 if level else 1.2), f"{pt} plated bore")
   positions = table(folder / "placement.csv")
   require(len(positions) == len(placements) == (2 if bridge else 1), "SMT placement count")
   for item in positions:
      require(item["Side"] == "Top" and placements.pop(item["Reference"]) == (item["Part"], (float(item["X_mm"]), -float(item["Y_mm"])), float(item["Rotation_deg"]), pcb.F_Cu), "Placement mismatch")
   holes = {(cx + s * 7.5, round(-height / 2 + (1 if bridge else -1) * s * 7.6, 5)): 2.4 for cx in ([15, 235] if bridge else [28.3]) for s in [-1, 1]}
   if level:
      holes = {(1.8, -7.5): 1.7, (16.7, -7.5): 1.7}
   elif not bridge:
      holes.update({(x, y): 2.85 for x in [2.3, 54.3] for y in [-3, -20]})
   require(npth == holes, "Mount pattern and face-to-face orientation")
   check_drill(stack.drill_pth, pth, "PTH")
   check_drill(stack.drill_npth, npth, "NPTH")
   for side, layer in (("top", pcb.F_Cu), ("bottom", pcb.B_Cu)):
      copper = stack.graphic_layers[side, "copper"]
      flashes = flash_map(copper)
      mask = flash_map(stack.graphic_layers[side, "mask"])
      expected = set(pth) | (smd if side == "top" else set())
      require(flashes.keys() == expected and mask.keys() == expected | set(npth), f"{side} copper and mask")
      for pt, obj in flashes.items():
         require((obj.attrs[".P"][0], (obj.attrs[".P"][1:] or ("",))[0], (obj.attrs[".N"] or ("",))[0]) == pins[pt], f"Pad {pt}")
      traces = Counter()
      for trace in board.GetTracks():
         if trace.GetLayer() != layer:
            continue
         a, b = pcb.ToMM(trace.GetStart()), pcb.ToMM(trace.GetEnd())
         head_check((a[0], -a[1]), (b[0], -b[1]), pcb.ToMM(trace.GetWidth()), npth)
         traces[line_key(trace.GetNetname(), (a[0], -a[1]), (b[0], -b[1]), pcb.ToMM(trace.GetWidth()))] += 1
      plotted = Counter()
      for obj in copper.objects:
         if not isinstance(obj, Flash):
            require(isinstance(obj, Line), "Unexpected Gerber copper")
            plotted[line_key(obj.attrs[".N"][0], (obj.x1, obj.y1), (obj.x2, obj.y2), obj.aperture.diameter)] += 1
      require(traces == plotted, f"Track disagreement {side} {traces - plotted}")
   paste = flash_map(stack.graphic_layers["top", "paste"]) if not level else {}
   top = flash_map(stack.graphic_layers["top", "copper"])
   require(paste.keys() == smd and all(paste[p].bounding_box() == top[p].bounding_box() for p in smd), "Paste data")
   return (
      f"{name} 01 / {width} x {height} mm / FR4 ENIG 1.60 mm / two 35 um copper layers\n"
      f"{len(pins)} pads including mechanical tabs, {len(smd)} paste flashes, {len(pth)} plated and {len(npth)} nonplated drills.\n"
      f"{len(board.GetTracks())} straight copper segments compared by endpoints, width, net and layer. Mask flash centers checked.\nMinimum 0.30 mm nominal clearance from OD 4 fastener to each trace.\n"
      f"{len(notes)} G90 advisories after Excellon headers. Absolute drill positions matched.\n"
      "Unpowered study only. Supplier review, physical mating, insulation and continuity outstanding.\n"
   )


if __name__ == "__main__":
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--write", action="store_true")
   for project in ("RackBridge", "DockCoupon", "LevelCard"):
      result = verify(project)
      output = Path(project) / "checks/CAM.txt"
      if parser.parse_args().write:
         output.write_text(result, encoding="utf-8", newline="\n")
      require(output.read_text() == result, "Stale CAM report")
