"""Create SOLID fit models for the S48 carriers, faces and heat path.

Dimensions in mm. Both front and rear panels viewed from outside.
Tray coordinates are measured from the left looking from the front,
then from the rear towards the listener. SPDX-License-Identifier: MIT
"""

import csv
import json
import logging
import re
import sys
from pathlib import Path

import cadquery as cq
import trimesh

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "mechanical/cad"))
import u_case as stock  # noqa: E402

OUT = REPO / "out/S48-fit"
CASES = stock.case
REG = json.loads((HERE / "register.json").read_text(encoding="utf-8"))
SHAPES = []
PIN = stock.pin
RECT = stock.rect
SINGLE_BAY_MM = 108
DOUBLE_BAY_MM = 218
MIN_BOARD_GAP_MM = 3
MAX_STEP_VOLUME_ERROR_MM3 = 0.015
CONTACT_X_MM, CONTACT_Y_MM = 6, 3.2
MIN_PAD_X_MM, MIN_PAD_Y_MM = 6.72, 3.85


def require(condition: bool, reason: str) -> None:
   """Stop generation if a fit or export check fails."""
   if not condition:
      raise ValueError(reason)


def export(name: str, part: cq.Workplane, polymer: bool = True) -> None:
   """Verify the STEP round trip, check polymer meshes and record dimensions."""
   solid = part.val()
   require(len(part.solids().vals()) == 1 and solid.isValid(), name + " solid")
   file = OUT / (name + ".step")
   cq.exporters.export(part, str(file))
   data = file.read_text(encoding="utf-8")
   file.write_text(re.sub(r"(?<=Model',')\d{4}-[\dT:-]+", "2026-12-19T00:00:00", data), encoding="utf-8", newline="\n")
   rebuilt = cq.importers.importStep(str(file)).val()
   require(rebuilt.isValid() and abs(rebuilt.Volume() - solid.Volume()) < MAX_STEP_VOLUME_ERROR_MM3, name + " STEP")
   if polymer:
      stl = OUT / (name + ".stl")
      cq.exporters.export(part, str(stl), tolerance=0.015, angularTolerance=0.08)
      mesh = trimesh.load_mesh(stl)
      require(mesh.is_volume and mesh.is_watertight and len(mesh.split()) == 1, name + " mesh")
      mesh.apply_translation(-mesh.bounds[0])
      mesh.export(stl)
   box = solid.BoundingBox()
   SHAPES.append([name, "polymer" if polymer else "aluminum", *(round(x, 3) for x in (box.xlen, box.ylen, box.zlen, solid.Volume()))])


def blank(bays: int) -> cq.Workplane:
   """Import the stock panel for the given case width."""
   src = REPO / "mechanical/u-case" / f"{bays}-bay" / "rear-blank.step"
   return cq.importers.importStep(str(src))


def face(model: str) -> None:
   """Cut the front controls and verify the mounting pattern."""
   width = REG[model]["body"]
   plate = blank(1 if width == SINGLE_BAY_MM else 2)
   holes = []
   if model == "Amp":
      # Extend the shared Core pocket and countersink pattern by exactly one pitch.
      orig = stock.system["panel"]["controlX"]
      controls = stock.system["controls"]["core"]
      try:
         stock.system["panel"]["controlX"] = [x + CASES["pitch"] for x in orig]
         stock.system["controls"]["core"] = [None, *controls[1:]]
         plate = stock.controls(plate, "Core", width)
      finally:
         stock.system["panel"]["controlX"] = orig
         stock.system["controls"]["core"] = controls
      holes = [142, 164.5, 197, 197 - 9.15, 197 + 9.15]
      for i in range(27):
         x = 10 + i * 3.8
         plate = plate.cut(RECT(x - width / 2, 0, 1.8, 19, 10, 0.8, -1))
         holes.append(x)
   else:
      plate = plate.cut(PIN(13 - width / 2, 0, stock.button["pocketDiameter"]))
      holes = [13, *REG[model]["lamps"]]
      for x in holes[1:]:
         plate = plate.cut(PIN(x - width / 2, 0, 3))
   require(all(not plate.val().isInside((x - width / 2, 0, 1)) for x in holes), "Front alignment")
   for x in (3.5, width - 3.5):
      for y in (-18.6, 18.6):
         require(not plate.val().isInside((x - width / 2, y, 1)), "Corner")
   if width == DOUBLE_BAY_MM:
      require(all(plate.val().isInside((x, z, 1)) for x in (-4.5, 4.5) for z in (-18.6, 18.6)), "Center fastener")
   export(model + "-front", plate)


def carrier(model: str) -> None:
   """Build the carrier and check board separation and mounting clearance."""
   row = REG[model]
   width = row["body"]
   rail = width - CASES["body"]["carrierReduction"] - CASES["sizes"][0 if width == SINGLE_BAY_MM else 1]["allowance"]
   t = CASES["tray"]["railThickness"]
   depth = CASES["tray"]["depth"]
   items = list(row["boards"].items())
   tray = RECT(0, depth / 2, rail, depth, t, 1)
   for i, (name, (x, y, w, d, edge)) in enumerate(items):
      require(min(x - (width - rail) / 2, (width + rail) / 2 - x - w, y, depth - y - d) > 1, name + " edge")
      for other, (xx, yy, ww, dd, _) in items[:i]:
         gap = max(x - xx - ww, xx - x - w, y - yy - dd, yy - y - d)
         require(gap >= MIN_BOARD_GAP_MM, name + " against " + other)
      cx = x + w / 2 - width / 2
      tray = tray.cut(RECT(cx, y + d / 2, w - 20, d - 20, 4, 3, -1))
      for px in [x + edge, x + w - edge]:
         for py in [y + edge, y + d - edge]:
            tx = px - width / 2
            tray = tray.union(PIN(tx, py, 7.2, t - 0.15, 4.15))
            tray = tray.cut(PIN(tx, py, 2.5))
            require(not tray.val().isInside((tx, py, 0.8)), "Pilot")
      if name == "A48":
         for ax in (50, 96):
            require(not tray.val().isInside((x + ax - width / 2, y + 56, 1)), "Heat clamp underside")
   export(model + "-tray", tray)


def inlet_holes(part: cq.Workplane, center: float, depth: float, *, open_throat: bool) -> cq.Workplane:
   """Index the carrier and removable blank without approximating the supplier latch."""
   data = REG["Inlet48"]
   if open_throat:
      w, h = data["window"]
      part = part.cut(RECT(center, 0, w, h, depth + 2, 0.65, -1))
   for dx, z in data["holes"]:
      part = part.cut(PIN(center + dx, z, data["bore"], -1, depth + 2))
      require(not part.val().isInside((center + dx, z, 1)), "Inlet mount")
      require(part.val().isInside((center - dx, -z, 1)), "Inlet orientation")
   require(part.val().isInside((center, 0, 1)) != open_throat, "Inlet window")
   return part


def inlet_cassette() -> None:
   """Reserve the connector and straight wire volume up to the first board edge."""
   data = REG["Inlet48"]
   for name in ("Amp", "Power2"):
      nearest = min(pos[1] for pos in REG[name]["boards"].values())
      straight = data["stand_off"] + 3 + nearest - data["body_allowance"]
      require(straight > data["free_lead"], "Inlet straight wire clearance")
   for name, depth, throat in (("Inlet48-duct", data["stand_off"], True), ("Inlet48-blank", data["coupon"], False)):
      panel = RECT(0, 0, data["width"], data["height"], depth, 1.3)
      export(name, inlet_holes(panel, 0, depth, open_throat=throat))


def rear(model: str, rack: bool = False, standalone: bool = False) -> None:
   """Dock ends. The DC and control harnesses pass to a separate captive terminal plate."""
   width = REG[model]["body"]
   plate = blank(1 if width == SINGLE_BAY_MM else 2)
   if model == "Amp":
      # Pomona 3770 body, flat at top of 9.53 mm opening, 8.89 high.
      for x in (88, 107.05, 132, 151.05):
         p = x - width / 2
         flat = PIN(p, 0, 9.53).intersect(RECT(p, -0.32, 12, 8.89, 10, 0, -1))
         plate = plate.cut(flat)
      for x in (176, 196):
         plate = plate.cut(PIN(x - width / 2, 0, 10))
   else:
      # Rear ports expose insulated service inserts. Header bodies remain internal.
      for x in REG[model]["rear_inserts"]:
         plate = plate.cut(RECT(x - width / 2, 0, 12, 15, 10, 1, -1))
      if model == "Power1":
         plate = plate.cut(RECT(REG[model]["adapter_x"] - width / 2, 0, 17, 10, 10, 1, -1))
   if standalone:
      require(model == "Amp" and not rack, "Standalone panel")
   if standalone or model == "Power2":
      plate = inlet_holes(plate, REG[model]["adapter_x"] - width / 2, 6, open_throat=True)
   if not standalone and width == DOUBLE_BAY_MM:
      p = (181 if rack else 37) - width / 2
      # Keep the optocoupler loop separate from both port lands. Face
      # the two feedthroughs toward the common seam in the rack.
      feed = p + (27 if rack else -27)
      plate = plate.cut(PIN(feed, 0, 6.4))
      require(not plate.val().isInside((feed, 0, 1)), "Permit feedthrough")
      # Asymmetric locating peg in the insulating support.
      plate = plate.cut(PIN(p - 6.5, 7.5, 2.5))
      for dx in (-16.5, 16.5):
         for z in (-7.5, 7.5):
            plate = plate.cut(PIN(p + dx, z, 3.4))
      for dx in (-12, 12):
         plate = plate.cut(RECT(p + dx, 0, 6, 13, 10, 1, -1))
   suffix = "-standalone" if standalone else "-rack" if rack else ""
   export(model + suffix + "-rear", plate)


def hardware() -> None:
   """Build the two spreader studies, port spacer, lamp baffle and guards."""
   # Machining study only. Positive Z goes up from A48 top copper.
   # Top face 23.8 leaves 0.6 mm to the nominal ceiling for an interface.
   pad = RECT(0, 0, 56, 22, 19.8, 1, 4)
   pad = pad.union(RECT(0, 0, CONTACT_X_MM, CONTACT_Y_MM, 2.9, 0.2, 1.25))
   for sign in (-1, 1):
      x = sign * 23
      pad = pad.union(PIN(x, 0, 6.5, 0, 4.1))
      pad = pad.cut(PIN(x, 0, 2.5, -1, 13))
   export("A48-spreader", pad, False)
   require(CONTACT_X_MM < MIN_PAD_X_MM and CONTACT_Y_MM < MIN_PAD_Y_MM, "Top pad")
   # Alternative on independent springs. Machined body moves with the die.
   # No annular seats. Preserve >=4 mm under the flat at the lowest position.
   spreader = RECT(0, 0, 56, 22, 19.55, 1, 3.1)
   spreader = spreader.union(RECT(0, 0, CONTACT_X_MM, CONTACT_Y_MM, 3.25, 0.2, 0))
   for x in (-23, 23):
      spreader = spreader.cut(PIN(x, 0, 3.6, -1, 25))
   export("A48-floating-study", spreader, False)
   # Polarized spacer, between the terminal card and the printed panel.
   frame = RECT(0, 0, 42, 24, 4, 1)
   frame = frame.cut(RECT(0, 0, 32, 11, 7, 1, -1))
   for x in (-16.5, 16.5):
      for z in (-7.5, 7.5):
         frame = frame.cut(PIN(x, z, 3.4))
   frame = frame.union(PIN(-6.5, 7.5, 2.1, -1.2, 1.4))
   export("Port-spacer", frame)
   # Four independent light wells align with AmpPanel, centered on B01's axis.
   baffle = RECT(0, 0, 24.6, 12.6, 10.2, 0.7)
   for x in (-5.6, 5.6):
      for y in (-2.8, 2.8):
         baffle = baffle.cut(RECT(x, y, 9.6, 4.2, 12.2, 0.5, -1))
   export("Amp-baffle", baffle)
   for name, w, h in [("Rack48", 112, 26), ("Desk48", 36, 71.65)]:
      # Outer surface faces print bed. Shoulder screws retain through the PCB.
      wing = 14 if name == "Desk48" else 0
      shell = RECT(-wing / 2, 0, w + 5 + wing, h + 5, 7.4, 2.2)
      shell = shell.cut(RECT(-wing / 2, 0, w + 1 + wing, h + 1, 7, 1, 2))
      for x in (5 - w / 2, w / 2 - 5):
         for y in (5 - h / 2, h / 2 - 5):
            shell = shell.union(PIN(x, y, 7, 1.8, 3.8)).cut(PIN(x, y, 3.4))
      export(name + "-guard", shell)


if __name__ == "__main__":
   OUT.mkdir(exist_ok=True, parents=True)
   for device in ("Amp", "Power1", "Power2"):
      face(device)
      carrier(device)
      rear(device)
   rear("Power2", rack=True)
   rear("Amp", standalone=True)
   hardware()
   inlet_cassette()
   with (OUT / "parts.csv").open("w", encoding="utf8", newline="") as dest:
      writer = csv.writer(dest, lineterminator="\n")
      writer.writerow(["Part", "Material", "Width_mm", "Depth_mm", "Height_mm", "Volume_mm3"])
      writer.writerows(SHAPES)
   logging.basicConfig(format="%(message)s", level=logging.INFO, stream=sys.stdout)
   logging.getLogger(__name__).info("Reimported %d solid STEP files. Polymer meshes closed. No physical inspection.", len(SHAPES))
