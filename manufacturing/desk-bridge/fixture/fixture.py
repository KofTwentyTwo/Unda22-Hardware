"""Build the unpowered DOCK-02 frame and check the bench and shell separately.

Use rear-view coordinates in mm. X points right, Y down, Z into the case.
The two coupon backs lie at Z=0. Only the print exports rotate about X.
"""

import argparse
import csv
import json
import logging
import math
import re
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DOCK = json.loads((ROOT / "design/industrial/dock.json").read_bytes())
B = DOCK["bridge"]
PITCH = DOCK["deskStep"]
ROWS = (-PITCH / 2, PITCH / 2)
SIGNS = (-1, 1)
PCB = B["board"]
GAP = B["mated"]
STACK = 2 * PCB + GAP
SPACER = 3.5
HEAD = 4.0
HEAD_DEPTH = 1.4
BODY_HEIGHT = 10.8
WEB = 4.0
BASE = 8.2
RAIL = 16.0
WINDOW_WIDTH = 40
WINDOW_RADIUS = 1.5
UPPER_DROP = 1.60
LIFT = 0.50
XY_BUDGET = 0.20
LAND_OD = 2.20
TAIL = 0.80
PRINT_SIZE = (76, 86, BASE + RAIL)
POINTS = {f"W{i}": p for i, p in enumerate([(s * 17, t * 4.675) for t in SIGNS for s in SIGNS] + [(x, t * 9) for t in SIGNS for x in (-3.1, 0, 3.1)], 1)}
UNDERSIDE = [*POINTS.values(), *((s * 4.75, t * 4.675) for s in SIGNS for t in SIGNS)]
EPS = 1e-6
type Point = tuple[float, float]


def require(ok: bool, message: str) -> None:
   """Fail the run even with optimized Python."""
   if not ok:
      raise ValueError(message)


def ears(y: float) -> list[Point]:
   """Return the four carrier axes for one row."""
   return [(s * DOCK["post"], y + t * DOCK["postZ"]) for s in SIGNS for t in SIGNS]


def posts(y: float) -> list[Point]:
   """Return the installed M2 axes on one diagonal."""
   return [(s * B["spacerX"], round(y + s * B["spacerY"], 5)) for s in SIGNS]


def plate(center: Point, size: Point, z: float, depth: float, radius: float = 0) -> cq.Shape:
   """Make a rectangular envelope with optional corner radii."""
   obj = cq.Workplane("XY", origin=(*center, z)).rect(*size).extrude(depth)
   return (obj.edges("|Z").fillet(radius) if radius else obj).val()


def pin(center: Point, diameter: float, z: float, depth: float) -> cq.Shape:
   """Make a drilled feature or cylindrical envelope."""
   return cq.Solid.makeCylinder(diameter / 2, depth, (*center, z))


def hexagon(center: Point, flats: float, z: float, depth: float) -> cq.Shape:
   """Model a backing nut or its socket by the distance across flats."""
   return cq.Workplane("XY", origin=(*center, z)).polygon(6, flats, circumscribed=True).extrude(depth).val()


def frame() -> cq.Shape:
   """Back both coupon centers and ears while exposing both rows of solder lands."""
   body = plate((0, 0), PRINT_SIZE[:2], 0, BASE, 3)
   body = body.cut(plate((0, 0), (48, 10), -1, BASE + 2, 3), pin((0, -43), 6, -1, BASE + 2))
   # The 45 degree ledge projects over the upper card, leaving the bridge 0.25 free.
   stop = [(-41, 0), (-36.65, 0), (-36.65, -3), (-34.075, -5.575), (-34.075, -14.7), (-34.875, -15.5), (-41, -15.5)]
   body = body.fuse(cq.Workplane("YZ", origin=(9, 0, 0)).polyline(stop).close().extrude(4).val())
   for s in SIGNS:
      body = body.fuse(plate((s * 35, 0), (6, 82), -RAIL, RAIL, 1.5))
      for t in SIGNS:
         guide = cq.Workplane("XY", origin=(s * 18.25, t * 7.5, 0)).rect(4, 4).extrude(-15.5).edges("<Z").chamfer(0.8)
         body = body.fuse(guide.val())
   for y in ROWS:
      # Seat the left edge against one stop, the upper edge against two.
      body = body.fuse(plate((-30.15, y), (3.7, 5), -1.2, 1.2))
      for s in SIGNS:
         body = body.fuse(plate((s * 21.75, y - 13), (3.5, 3), -1.2, 1.2))
         body = body.cut(plate((0, y + s * 6.8), (WINDOW_WIDTH, 10.4), -1, BASE + 2, WINDOW_RADIUS))
      for p in ears(y):
         body = body.cut(pin(p, 3.2, -1, BASE + 2), hexagon(p, 5.3, WEB, BASE - WEB + 1))
   return body.clean()


@dataclass
class Board:
   """Store the transformed solid and minimum head and spacer margins to tracks."""

   solid: cq.Shape
   trace_gap: float


def trace_clearance(text: str, holes: list[Point], *, bridge: bool) -> float:
   """Check support lands, subtracting track half-width and hardware radius."""
   tracks = re.findall(r'\(segment\(start (.*?)\)\(end (.*?)\)\(width (.*?)\)\(layer "([FB]).Cu"\)', text)
   require(len(tracks) == text.count("(segment") and {row[-1] for row in tracks} == {"F", "B"}, "Unsupported routing format")
   gaps = []
   for start, end, width, side in tracks:
      x, y = map(float, start.split())
      u, v = map(float, end.split())
      dx, dy = u - x, v - y
      if not bridge and side == "B":
         # Both ends of each segment, including its cap, must stay in the same
         # convex, straight-sided portion of a window, clear of the rib and ears.
         r = float(width) / 2
         require((y - 11.5) * (v - 11.5) > 0 and all(abs(a - 28.3) + r < WINDOW_WIDTH / 2 - WINDOW_RADIUS and 1.6 + r < abs(b - 11.5) < 12 - r for a, b in ((x, y), (u, v))), "Trace under support")
      for h, k in holes:
         t = max(0, min(1, ((h - x) * dx + (k - y) * dy) / (dx**2 + dy**2)))
         gaps.append(math.hypot(h - x - t * dx, k - y - t * dy) - float(width) / 2 - (SPACER if side == "F" else HEAD) / 2)
   return min(gaps)


def board(*, bridge: bool) -> Board:
   """Read the generated KiCad subset and reject changed outlines, mates or drills."""
   path = HERE.parent / "DeskBridge/DeskBridge.kicad_pcb" if bridge else ROOT / "hardware/boards/DockCoupon/DockCoupon.kicad_pcb"
   text = path.read_text(encoding="utf-8")
   size = (32, 67.65) if bridge else (B["breakoutWidth"], B["breakoutHeight"])
   require(f"(general(thickness {PCB}))" in text and '(rev "01")' in text, path.name)
   require(text.count('(layer "Edge.Cuts")') == 1 and f"(gr_rect(start 0 0)(end {size[0]:.5f} {size[1]:.5f})" in text, "Board profile")
   # Coordinates below are installed. A half-turn about X reverses bridge Y.
   rows = ROWS if bridge else (0.0,)
   mates = {f"J{i}": (0, y) for i, y in enumerate(rows, 1)}
   npth = {p: B["spacerBore"] for y in rows for p in posts(y)}
   if not bridge:
      npth.update(dict.fromkeys(ears(0), 2.85))
   wires = {} if bridge else POINTS.copy()
   marks = {"FID1": (2.5, 2.5), "FID2": (29.5, 2.5), "FID3": (2.5, 65.15)} if bridge else {}
   connector_mpn = "FX23L-20P-0.5SV8" if bridge else "FX23L-20S-0.5SV"
   holes = []
   cuts = []
   for block in text.split('(footprint "Unda22Dock:')[1:]:
      kind, rest = block.split('"', 1)
      x, y = map(float, re.search(r"\(at ([^)]+)\)", rest).group(1).split())
      ref = re.search(r'\(property "Reference" "(\w+)"', rest).group(1)
      p = (round(x - size[0] / 2, 5), round((y - size[1] / 2) * (-1 if bridge else 1), 5))
      if kind == connector_mpn:
         require(mates.pop(ref) == p, ref + " alignment")
         for side in SIGNS:
            for row in SIGNS:
               dy = row * (2.375 if bridge else 4.675)
               require(f"thru_hole circle (at {side * 4.75:.5f} {dy:.5f})(size 1.60000 1.60000)(drill 1.2)" in rest, ref + " post")
               cuts.append(pin((p[0] + side * 4.75, p[1] + dy), 1.2, -1, PCB + 2))
      elif kind == "Wire":
         require(wires.pop(ref) == p and "(size 2.10000 2.10000)(drill 1.1)" in rest, ref + " land")
         cuts.append(pin(p, 1.1, -1, PCB + 2))
      elif kind == "Optical_1mm":
         require(marks.pop(ref) == (x, y) and 'smd circle(at 0 0)(size 1 1)(layers "F.Cu" "F.Mask")' in rest, ref + " mark")
      else:
         dia = npth.pop(p)
         require(f"np_thru_hole circle (at 0.00000 0.00000)(size {dia:.5f} {dia:.5f})(drill {dia})" in rest, ref + " bore")
         if dia == B["spacerBore"]:
            holes.append((x, y))
         cuts.append(pin(p, dia, -1, PCB + 2))
   require(not (mates or wires or npth or marks) and text.count("(drill ") == len(cuts), "Missing or unmodeled feature")
   solid = plate((0, 0), size, 0, PCB).cut(*cuts).translate((0, 0, -STACK if bridge else -PCB))
   return Board(solid, trace_clearance(text, holes, bridge=bridge))


class Trial:
   """Collect minima across both rows in one replayable nominal report."""

   def __init__(self) -> None:
      """Start a separate bench assembly and measurement table."""
      self.parts = cq.Assembly(name="DOCK-02")
      self.results: dict[str, tuple[float, float]] = {}

   def add(self, name: str, obj: cq.Shape, color: str) -> None:
      """Validate each part before adding it to the exchange model."""
      require(obj.isValid() and len(obj.Solids()) == 1 and obj.Volume() > 0, name)
      self.parts.add(obj, name=name, color=cq.Color(color))

   def record(self, name: str, distance: float, minimum: float) -> None:
      """Apply a CAD regression floor in mm, independent of physical tolerances."""
      require(distance >= minimum - EPS, f"{name} {distance:.6f} mm below {minimum}")
      if name not in self.results or self.results[name][0] > distance:
         self.results[name] = (distance, minimum)

   def write(self, path: Path) -> None:
      """Save numerical evidence separately from unmeasured acceptance limits."""
      with path.open("w", newline="", encoding="utf-8") as report:
         writer = csv.writer(report, lineterminator="\n")
         writer.writerow(["nominal_CAD_check", "minimum_mm", "result_mm"])
         for name, (value, limit) in sorted(self.results.items()):
            writer.writerow([name, f"{limit:.3f}", f"{value:.4f}"])


def check_register() -> None:
   """Guard against mixing the two rack and desk layouts."""
   case = json.loads((ROOT / "design/industrial/u-case-1.json").read_bytes())
   require(DOCK["assemblyRevision"] == case["assemblyRevision"] == "B", "Dock revision")
   require(math.isclose(PITCH, case["height"] + DOCK["pad"]) and math.isclose(PITCH, 47.65), "Row pitch")
   require((DOCK["post"], DOCK["postZ"], PCB, GAP) == (26, 8.5, 1.6, 8), "Seat pattern")
   require((B["spacerX"], B["spacerY"], B["spacerOD"], B["spacerBore"]) == (7.5, 7.6, 4, 2.4), "M2 dimensions")
   require((B["breakoutWidth"], B["breakoutHeight"]) == (56.6, 23), "DockCoupon dimensions")


def loading(trial: Trial, body: cq.Shape, y: float) -> None:
   """Sweep the card, socket and underside joints through loading and removal."""
   drop = UPPER_DROP if y < 0 else 0
   require(body.intersect(plate((0, y + drop), (56.6, 23), -40, 40)).Volume() < EPS, "Coupon drop sweep")
   height = PCB + LIFT + 0.05
   require(body.intersect(plate((0, y + drop / 2), (56.6, 23 + drop), -height, height)).Volume() < EPS, "Coupon seating sweep")
   if drop:
      # Test the central strip to isolate ledge clearance from intentional side contact.
      clearance = body.distance(plate((0, y + drop), (30, 23), -40, 40 - PCB))
      trial.record("Upper coupon drop to ledge", clearance, 0.35)
      trial.record("Ledge after XY allowance", clearance - XY_BUDGET, 0.15)
   trial.record("Socket loading to frame", body.distance(plate((0, y + drop / 2), (22.1, BODY_HEIGHT + drop), -40, 40 - PCB)), 1.6)
   for index, (x, dy) in enumerate(UNDERSIDE, 1):
      # The capsule extruded over the entire approach includes both the vertical
      # drop and the final translation at full tail depth. Keep the edge round.
      sweep = cq.Workplane("XY", origin=(x, y + dy + drop / 2, -40)).slot2D(LAND_OD + drop, LAND_OD, 90).extrude(40 + TAIL).val() if drop else pin((x, y + dy), LAND_OD, -40, 40 + TAIL)
      trial.add(f"coupon-limit-{ROWS.index(y) + 1}-{index}", pin((x, y + dy), LAND_OD, 0, TAIL), "gold")
      name, limit = ("Upper joint sweep to rib", 0.375) if dy < 0 else ("Lower joint sweep to window", 0.30)
      clearance = body.distance(sweep)
      trial.record(name, clearance, limit)
      trial.record("Joint path after XY allowance", clearance - XY_BUDGET, 0.10)


def bench(trial: Trial, body: cq.Shape, coupon: Board, bridge: Board) -> None:
   """Test both clamped boards, spacer stacks, drivers and axial probe paths."""
   trial.add("frame", body, "slategray")
   trial.add("DeskBridge", bridge.solid, "darkgreen")
   trial.record("M2 to DeskBridge tracks", bridge.trace_gap, 0.6)
   trial.record("M2 to DockCoupon tracks", coupon.trace_gap, 1.2)
   trial.record("Bridge insertion past guides", body.distance(plate((0, 0), (32, 67.65), -40, 40 - STACK + PCB)), 0.25)
   trial.record("Inverted rail to bridge screw tops", RAIL - STACK - HEAD_DEPTH, 3.4)
   trial.record("M2 opposing tip separation", STACK - 2 * 5, 1.2)
   trial.record("M2.5 beyond nut", 8 - PCB - WEB - 2, 0.4)
   trial.record("M2.5 tip setback from bench", BASE + PCB - 8, 1.8)
   for n, y in enumerate(ROWS, 1):
      card = coupon.solid.translate((0, y, 0))
      trial.add(f"DC-01-{n}", card, "seagreen")
      loading(trial, body, y)
      require(body.intersect(card).Volume() < EPS and body.distance(card) < EPS, "Seat clash or lift")
      # Test actual bearing under the connector, four ears and all three datum faces.
      for x, dy, z in [(0, 0, 0.1), (-28.4, 0, -0.6), *((20.5 * s, -11.6, -0.6) for s in SIGNS), *((24 * s, 8.5 * t, 0.1) for s in SIGNS for t in SIGNS)]:
         require(body.isInside((x, y + dy, z)), f"Missing support {x} {y + dy}")
      mate = plate((0, y), (22.1, BODY_HEIGHT), -STACK + PCB, GAP)
      trial.add(f"mated-envelope-{n}", mate, "wheat")
      for j, p in enumerate(ears(y)):
         head = pin(p, 4, -PCB - 1.5, 1.5)
         shank = pin(p, 2.5, -PCB, 8)
         nut = hexagon(p, 5, WEB, 2).cut(pin(p, 2.5, WEB - 1, 4))
         trial.add(f"clamp-{n}-{j}", head.fuse(shank), "ivory")
         trial.add(f"nut-{n}-{j}", nut, "ivory")
         require(body.intersect(nut).Volume() < EPS, "Nut pocket")
         trial.record("M2.5 shank to frame", shank.distance(body), 0.35)
         trial.record("M2.5 shank to coupon", shank.distance(card), 0.175)
         trial.record("M2.5 head to coupon edge", 28.3 - abs(p[0]) - 2, 0.30)
         trial.record("M2.5 driver to side rail", 32 - abs(p[0]) - 2.5, 3.5)
         trial.record("M2.5 driver incl stops", body.distance(pin(p, 5, -40, 40 - PCB - 1.5)), 2.35)
         trial.record("M2.5 head to bridge in plan", abs(p[0]) - 16 - 2, 8)
      backs, fronts = [], []
      for j, p in enumerate(posts(y)):
         spacer = pin(p, SPACER, -STACK + PCB, GAP).cut(pin(p, 2, -STACK, STACK))
         back = pin(p, HEAD, 0, HEAD_DEPTH)
         front = pin(p, HEAD, -STACK - HEAD_DEPTH, HEAD_DEPTH)
         backs.append(back)
         fronts.append(front)
         trial.add(f"spacer-{n}-{j}", spacer, "ivory")
         trial.add(f"back-{n}-{j}", back.fuse(pin(p, 2, -5, 5)), "ivory")
         trial.add(f"front-{n}-{j}", front.fuse(pin(p, 2, -STACK, 5)), "ivory")
         trial.record("Spacer to connector envelope", mate.distance(spacer), 0.45)
         trial.record("Spacer to bridge end", 67.65 / 2 - abs(p[1]) - SPACER / 2, 0.65)
         trial.record("M2 shank to boards", min(obj.distance(pin(p, 2, -STACK, STACK)) for obj in (card, bridge.solid)), 0.2)
         trial.record("M2 back driver to frame", body.distance(pin(p, 4.5, HEAD_DEPTH, 40)), 2.15)
         trial.record("M2 front driver to frame", body.distance(pin(p, 4.5, -40, 40 - STACK - HEAD_DEPTH)), 7)
      access(trial, body, y, backs, fronts)


def access(trial: Trial, body: cq.Shape, y: float, backs: list[cq.Shape], fronts: list[cq.Shape]) -> None:
   """Check axial tool travel on both exposed PCB backs, one site at a time."""
   for x, dy in POINTS.values():
      path = pin((x, y + dy), 4, 0, 40)
      trial.record("W access to frame", path.distance(body), 1)
      trial.record("W access to M2 heads", min(path.distance(h) for h in backs), 0.61)
   for s in SIGNS:
      for t in SIGNS:
         path = pin((s * 4.75, y + t * 4.675), 3, 0, 40)
         trial.record("Power post access to frame", path.distance(body), 1.57)
         trial.record("Power post access to M2 heads", min(path.distance(h) for h in backs), 0.51)
         path = pin((s * 4.75, y + t * 2.375), 3, -STACK - 40, 40)
         trial.add(f"bridge-limit-{ROWS.index(y) + 1}-{s}-{t}", pin((s * 4.75, y + t * 2.375), LAND_OD, -STACK - TAIL, TAIL), "gold")
         trial.record("Bridge power post access to frame", path.distance(body), 7.4)
         trial.record("Bridge power post access to M2 heads", min(path.distance(h) for h in fronts), 2.4)


def shell_fit(trial: Trial, body: cq.Shape) -> None:
   """Move the board stack axially through the actual shell with its molded lugs."""
   directory = ROOT / "mechanical/dock"
   offset = DOCK["outer"] - DOCK["carrierBack"]
   shell = cq.importers.importStep(str(directory / "desk-2.step")).val().translate((0, 0, -offset))
   carrier = cq.importers.importStep(str(directory / "carrier.step")).val()
   require(shell.isValid() and carrier.isValid() and shell.intersect(body).Volume() > EPS, "Separate setups expected")
   ret = DOCK["retainer"]
   require(math.isclose(offset - ret["lugEnd"], ret["washer"]), "Washer stack")
   trial.record("Shell sweep to bridge", shell.distance(plate((0, 0), (32, 67.65), -STACK, 40)), 2.3)
   for sign, y in zip(SIGNS, ROWS, strict=True):
      support = carrier.translate((0, y, 0))
      trial.record("Shell to carrier", shell.distance(support), 0.5)
      trial.record("Shell sweep to coupon", shell.distance(plate((0, y), (56.6, 23), -PCB, 40)), 0.7)
      axis = y + sign * ret["offset"]
      require(shell.isInside((0, axis - sign * 2.29, -1)) and not shell.isInside((0, axis - sign * 2.31, -1)), "Real lug edge")
      washer = pin((0, axis), 4, -ret["washer"], ret["washer"]).cut(pin((0, axis), 2.4, -1, 2))
      for seat in (shell, support):
         require(seat.distance(washer) < EPS and seat.intersect(washer).Volume() < EPS, "Retention seat")
      shank = pin((0, axis), 2, -offset + ret["seat"], ret["screwLength"])
      trial.record("Retainer shank to lug", shank.distance(shell), 0.3)
      trial.record("Retainer tip to boss end", 3.7 - shank.BoundingBox().zmax, 0.2)
      trial.record("Lug to coupon in plan", abs(axis - y) - 2.3 - 11.5, 1)
      trial.record("Lug to bridge in plan", abs(axis) - 2.3 - 67.65 / 2, 2.5)
      for p in posts(y):
         trial.record("Carrier to back head", support.distance(pin(p, HEAD, 0, HEAD_DEPTH)), 0.25)
         trial.record("Shell sweep to M2 heads", shell.distance(pin(p, HEAD, -STACK - HEAD_DEPTH, 40)), 0.9)
      for p in ears(y):
         trial.record("Carrier to M2.5 shank", support.distance(pin(p, 2.5, 0, 8)), 0.175)
         trial.record("Shell sweep to M2.5 heads", shell.distance(pin(p, 4, -PCB - 1.5, 40)), 1)
      for x, dy in UNDERSIDE:
         trial.record("Carrier to 2.2 mm solder envelope", support.distance(pin((x, y + dy), LAND_OD, 0, TAIL)), 0.9)
      for s in SIGNS:
         for t in SIGNS:
            trial.record("Shell sweep to bridge solder", shell.distance(pin((s * 4.75, y + t * 2.375), LAND_OD, -STACK - TAIL, 40)), 1.5)


def export(body: cq.Shape, folder: Path) -> None:
   """Round-trip the print geometry and normalize the STEP creation time."""
   part = body.rotate((0, 0, 0), (1, 0, 0), 180).translate((38, 43, BASE))
   step, stl = folder / "frame.step", folder / "frame.stl"
   cq.exporters.export(part, str(step))
   source = "\n".join(line.rstrip() for line in step.read_text(encoding="ascii").splitlines()) + "\n"
   step.write_text(re.sub(r"(?<=Model',')\d{4}-[\dT:-]+", "2026-12-18T00:00:00", source), encoding="ascii", newline="\n")
   solid = cq.importers.importStep(str(step)).val()
   require(solid.isValid() and len(solid.Solids()) == 1 and math.isclose(solid.Volume(), part.Volume()), "STEP round trip")
   cq.exporters.export(part, str(stl), tolerance=0.012, angularTolerance=0.07)
   mesh = trimesh.load_mesh(stl)
   require(mesh.is_volume and mesh.is_watertight and len(mesh.split()) == 1, "STL volume")
   require(math.isclose(mesh.volume, solid.Volume(), rel_tol=0.0004), "STL and STEP volume mismatch")
   require(all(abs(v) < EPS for v in mesh.bounds[0]) and all(math.isclose(v, d, abs_tol=1e-4) for v, d in zip(mesh.extents, PRINT_SIZE, strict=True)), "STL origin or size")


def main() -> None:
   """Build only into an external output directory."""
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("output", type=Path, help="Scratch directory outside the checkout")
   parser.add_argument("--assembly", action="store_true", help="Also export the bench assembly for inspection")
   parser.add_argument("--compare", action="store_true", help="Compare the three review artifacts byte for byte")
   args = parser.parse_args()
   folder = args.output.resolve()
   require(not folder.is_relative_to(ROOT), "Use a disposable directory outside the repository")
   folder.mkdir(exist_ok=True, parents=True)
   check_register()
   trial = Trial()
   body = frame()
   bench(trial, body, board(bridge=False), board(bridge=True))
   shell_fit(trial, body)
   export(body, folder)
   trial.write(folder / "fit.csv")
   if args.assembly:
      trial.parts.export(str(folder / "bench.step"))
   if args.compare:
      for name in ("frame.step", "frame.stl", "fit.csv"):
         require((folder / name).read_bytes() == (HERE / name).read_bytes(), f"Review changed {name}")
   logging.basicConfig(level=logging.INFO)
   logging.getLogger(__name__).info("DOCK-02 nominal CAD passed %d checks, 20 W access paths, 16 power post paths, two configurations", len(trial.results))


if __name__ == "__main__":
   main()
