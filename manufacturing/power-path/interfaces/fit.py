"""Build the cold J1/J2 fit study in rear coordinates, mm, +Z into the case."""

import argparse
import csv
import json
import math
import re
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DOCK = json.loads((ROOT / "design/industrial/dock.json").read_bytes())
type Point = tuple[float, float]
# Independent drawing. All offsets in installed (AmpPort) coordinates.
POLES = ((-3.25, 3.25), (3.25, -3.25))
KEYS = ((-7.5, -7.6, 3.0), (7.5, 7.6, 2.0), (-8.60, 7.60, 2.0))
PROBES = ((-17, 3.25), (17, -3.25))
EARS = tuple((x, y) for x in (-26, 26) for y in (-8.5, 8.5))
PORT = (56.6, 23)
PITCH = 47.65
SPAN = 220
PCB = 1.6
EAR = 1.39 + 2 * 0.01
PROUD = (PCB - EAR) / 2
PORT_FACE = PCB - PROUD
GAP = 8
STACK = PORT_FACE + GAP + PCB
PIN = 10.8
BASE = 6.6
EPS = 1e-6
MODEL_GAUGE = 0.002
PAD_PROJECTION = 0.005
BARREL = 0.025
CHECKS: list[tuple[str, str, str, str]] = []


def require(ok: bool, what: str) -> None:
   """Never skip a check under python -O."""
   if not ok:
      raise ValueError(what)


def margin(name: str, value: float, minimum: float, group: str = "Drawing") -> None:
   """Keep the unrounded result for the decision."""
   require(value + EPS >= minimum, f"{group} {name} = {value} below {minimum}")
   CHECKS.append((group, name, f"{value:.4f}", f"{minimum:.4f}"))


def blocking_depth(keys: tuple[tuple[float, float, float], ...], *, reflected: bool) -> float:
   """Bound solid board overlapping a guide tip throughout a single-end rotation.

   Use 12 compass points strictly inside each minimum tip. One point suffices
   to prove a collision. The central 20 mm square and its five bores are common
   to the three boards. Subtract worst-case shifts before comparing to zero.
   """
   holes = [(x, y, (d + 0.45) / 2) for x, y, d in KEYS] + [(x, y, 3.65 / 2) for x, y in POLES]
   rays = [(math.cos(i * math.pi / 6), math.sin(i * math.pi / 6)) for i in range(12)]
   angles = range(-360, 360) if reflected else range(10, 711)
   clearance = math.inf
   for half_degrees in angles:
      a = math.radians(half_degrees / 2)
      c, s = math.cos(a), math.sin(a)
      deepest = -math.inf
      for x, y0, d in keys:
         y = -y0 if reflected else y0
         for dx, dy in rays:
            u = c * x - s * y + (d / 2 - 0.12) * dx
            v = s * x + c * y + (d / 2 - 0.12) * dy
            edge = 10 - 0.15 - max(abs(u), abs(v))
            nearest = min(math.hypot(u - hx, v - hy) - radius for hx, hy, radius in holes)
            deepest = max(deepest, min(edge, nearest))
      clearance = min(clearance, deepest)
   # A fixed compass point translates with the key center between angular samples.
   arc = max(math.hypot(x, y) for x, y, _ in keys) * math.radians(0.25)
   return clearance - 0.20 - arc


def orientation() -> None:
   """Check correct assembly registration and deliberately wrong presentations."""
   margin("Wrong face at any rotation", blocking_depth(KEYS, reflected=True), 0.26, "Single end")
   margin("Correct face rotated 5 to 355 degrees", blocking_depth(KEYS, reflected=False), 0.30, "Single end")
   require(blocking_depth(KEYS[:2], reflected=True) < 0, "Missing-key regression no longer detects loss of rejection")
   for name, x, y, degrees in (("AmpRack", SPAN / 2, 0, 0.009), ("AmpDesk", 0, PITCH / 2, 0.030), ("AmpPort", 0, 0, 0.090)):
      reach = max(math.hypot(x + abs(u), y + abs(v)) for u, v, _ in KEYS)
      margin("Registration budget left after yaw", 0.02 - reach * math.radians(degrees), 0.001, name)


def limits() -> None:
   """Exercise signed worst cases from the interface drawing."""
   margin("Guide radial play after 0.12 offset", (3.35 - 3.02) / 2 - 0.12, 0.045)
   margin("Half-turn diametral interference", 2.98 - 2.45, 0.53)
   margin("Guide lead before posts including tip chamfer", 10.75 - 1.73 - 8.127 - 0.1, 0.79)
   margin("Guide lead after axial skew and tip break", 10.75 - 1.73 - 8.127 - 0.1 - 0.25, 0.54)
   margin("M3 shank radial play after 0.20 offset", (3.55 - 3) / 2 - 0.2, 0.075)
   margin("Post edge to copper edge", 7.4 / 2 - 5.1 / math.sqrt(3) - 0.25, 0.50)
   margin("Post bearing band before edge breaks", 4.9 / 2 - 3.65 / 2 - 0.25, 0.375)
   margin("Opposing screw tip gap", 7.95 - 2 * (5.1 - 1.5), 0.75)
   margin("M3 gross penetration", 4.9 - 1.7, 3.2)
   margin("M3 full overlap after 1.20 lead losses", 4.9 - 1.7 - 1.2, 2.0)
   margin("M2.5 radial play after 0.10 offset", (2.80 - 2.5) / 2 - 0.10, 0.05)
   margin("Ear edge reserve", 2.3 - 2 - 0.2, 0.10)
   margin("M2.5 gross penetration", 5.9 - 1.55, 4.35)
   margin("M2.5 full overlap after 1.20 lead losses", 5.9 - 1.55 - 1.2, 3.15)
   margin("M2.5 recess", 6.55 - (6.1 - 1.30), 1.75)
   margin("Seat channel after 0.20 protrusion", 0.30 - 0.03 - 0.20, 0.07)
   margin("Backing web between post wells", math.dist(*POLES) - 8.45 - 0.10, 0.64)
   margin("Opposite exposed mask openings", math.dist(*POLES) - 7.8 - 0.10, 1.29)
   margin("Large key bore to bridge profile", 10 - 7.6 - 3.45 / 2 - 0.15, 0.525)


def plate(size: Point, z: float, depth: float) -> cq.Shape:
   """Make a board or backing envelope at the local origin."""
   return cq.Workplane("XY", origin=(0, 0, z)).rect(*size).extrude(depth).val()


def pin(p: Point, dia: float, z: float, depth: float) -> cq.Shape:
   """Represent a hole, shank or swept volume."""
   return cq.Solid.makeCylinder(dia / 2, depth, (*p, z))


def cradle() -> cq.Shape:
   """Return one machined base, with M2.5 major diameters as thread envelopes."""
   piece = plate(PORT, 0, BASE).cut(plate((44, 25), -1, 1.30))
   for x, y, d in KEYS:
      piece = piece.fuse(pin((x, y), d, -PIN, PIN + 0.30))
   holes = [(p, 2.5) for p in EARS] + [(p, 6.6) for p in PROBES] + [(p, 8.4) for p in POLES]
   return piece.cut(*(pin(p, d, -1, BASE + 2) for p, d in holes)).clean()


def board(name: str, size: Point, axes: tuple[Point, ...], *, verify: bool) -> cq.Shape:
   """Create an ideal plate and optionally gauge drills in the native KiCad export."""
   port = name == "AmpPort"
   z = -PORT_FACE if port else -STACK
   holes = [(p, 2.85) for p in EARS] + [(p, 1.5) for p in PROBES] if port else []
   for x, y in axes:
      holes.extend([((x + u, y + v), 3.6) for u, v in POLES])
      holes.extend([((x + u, y + v), d + 0.4) for u, v, d in KEYS])
   if verify:
      path = HERE.parent / "bridge" / name / f"{name}.step"
      raw = cq.importers.importStep(str(path)).val()
      bounds = raw.BoundingBox()
      expected = (*size, PCB + 2 * PAD_PROJECTION)
      require(raw.isValid() and all(math.isclose(a, b, abs_tol=MODEL_GAUGE) for a, b in zip((bounds.xlen, bounds.ylen, bounds.zlen), expected, strict=True)), f"{name} envelope")
      for (x, y), d in holes:
         p = (x + size[0] / 2, (y if not port else -y) - size[1] / 2)
         center = cq.Vertex.makeVertex(*p, (bounds.zmin + bounds.zmax) / 2)
         measured = raw.distance(center)
         radius = d / 2 - (BARREL if d in (1.5, 3.6) else 0)
         require(abs(measured - radius) < MODEL_GAUGE, f"{name} drill {p} Ø{d} radius {measured}")
   stock = plate(size, z, PCB)
   if port:
      # A central envelope covers the raised rails and W pads. Keep the
      # copper-free ears at their own grip rather than pad-to-pad thickness.
      rails = plate((40, 10.4), z, PCB)
      stock = plate(size, -EAR, EAR).fuse(rails, *(pin(p, 7.5, z, PCB) for p in POLES)).clean()
   return stock.cut(*(pin(p, d, z - 1, PCB + 2) for p, d in holes))


def screw(p: Point, *, upper: bool) -> cq.Shape:
   """Keep the two opposing M3 shanks and external heads separate."""
   if upper:
      return pin(p, 6, -STACK - 1.3, 1.3).fuse(pin(p, 3, -STACK, 5))
   return pin(p, 3, PROUD - 5, 5).fuse(pin(p, 6, PROUD, 1.3))


def write_step(piece: cq.Shape, path: Path) -> None:
   """Normalize the STEP timestamp and reopen the saved exchange file."""
   require(piece.isValid(), path.name)
   cq.exporters.export(piece, str(path))
   text = "\n".join(line.rstrip() for line in path.read_text(encoding="ascii").splitlines()) + "\n"
   path.write_text(re.sub(r"(?<=Model',')\d{4}-[\dT:-]+", "2026-12-18T00:00:00", text), encoding="ascii", newline="\n")
   saved = cq.importers.importStep(str(path)).val()
   require(saved.isValid() and len(saved.Solids()) == len(piece.Solids()) and math.isclose(saved.Volume(), piece.Volume()), path.name)


def end_parts(base: cq.Shape, card: cq.Shape) -> list[cq.Shape]:
   """Audit the repeated cradle and coupon stack at either end."""
   parts = [base, card]
   for p in EARS:
      parts.append(pin(p, 4, -EAR - 1.3, 1.3).fuse(pin(p, 2.5, -EAR, 6)))
   for p in POLES:
      prism = cq.Workplane("XY", origin=(*p, -PORT_FACE - GAP)).polygon(6, 5, circumscribed=True).extrude(GAP).val()
      post = prism.cut(pin(p, 3, -STACK, STACK))
      parts.extend((post, screw(p, upper=False), screw(p, upper=True)))
      margin(f"Lower screw to base {p}", base.distance(screw(p, upper=False)), 1.2, "Seat")
      margin(f"Back driver to base {p}", base.distance(pin(p, 5, PROUD + 1.3, 40)), 1.7, "Seat")
   for p in PROBES:
      margin(f"Underside probe to backing {p}", base.distance(pin(p, 4, PROUD, 40)), 1.3, "Seat")
   for i, obj in enumerate(parts):
      require(all(obj.intersect(other).Volume() < EPS for other in parts[:i]), f"Seat interference {i}")
   return parts


def assembly(out: Path, parts: list[cq.Shape], name: str, *, verify: bool) -> None:
   """Check bridge registration and axial cover clearance at both ends."""
   desk = name == "AmpDesk"
   size = (32, 67.65) if desk else (250, 20)
   axes = ((0, PITCH / 2), (0, -PITCH / 2)) if desk else ((-SPAN / 2, 0), (SPAN / 2, 0))
   span = board(name, size, axes, verify=verify)
   assembled = [span]
   body = ROOT / "mechanical"
   depth = DOCK["outer"] - BASE
   for axis, (x, y) in enumerate(axes, 1):
      delta = (x, y, 0)
      objects = [part.translate(delta) for part in parts]
      require(all(span.intersect(obj).Volume() < EPS for obj in objects), f"{name} J{axis} interference")
      assembled.extend(objects)
      if desk:
         shell = cq.importers.importStep(str(body / "dock/desk-2.step")).val().translate((0, 0, -depth))
      else:
         side = "left" if x < 0 else "right"
         shell = cq.importers.importStep(str(body / "bridge-covers" / f"{side}.step")).val().translate((x - 30.8, -19.8, -depth))
      group = f"{name} J{axis}"
      margin("Shell sweep to bridge", shell.distance(plate(size, -STACK, 40)), 2.3 if desk else 1.2, group)
      margin("Shell sweep to card", shell.distance(plate(PORT, -PORT_FACE, 40).translate(delta)), 0.7, group)
      for u, v in POLES:
         p = (x + u, y + v)
         margin(f"Shell sweep to M3 {p}", shell.distance(pin(p, 6, -STACK - 1.3, 40)), 1, group)
      for u, v, d in KEYS:
         margin(f"Guide radial room {(u, v)}", span.distance(pin((x + u, y + v), d, -PIN, PIN)), 0.2, group)
      # Single-end reflection swapping X and Y defeats the old diagonal pair.
      first, second, third = [span.intersect(pin((x + v, y + u), d, -PIN, PIN)).Volume() for u, v, d in KEYS]
      require(first < EPS and second < EPS and third > EPS, f"{name} J{axis} rejects diagonal reflection only with the third pin")
      for u, v in POLES:
         access = pin((x + u, y + v), 5, -STACK - 41.3, 40)
         require(all(obj.distance(access) > EPS for obj in objects if obj.BoundingBox().zmin > -STACK), "Driver obstruction")
   if not desk:
      cap = cq.importers.importStep(str(body / "bridge-covers/bridge.step")).val().translate((-136, -12.8, -depth - 3))
      margin("Cap sweep to bridge", cap.distance(plate(size, -STACK, 40)), 1.24, name)
      margin("Cap to assembled parts", min(cap.distance(obj) for obj in assembled), 1.24, name)
   write_step(cq.Compound.makeCompound(assembled), out / f"{name}-fit.step")


def main() -> None:
   """Regenerate in an external directory and check both build options."""
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("output", type=Path)
   parser.add_argument("--compare", action="store_true", help="Compare the cradle and fit table")
   parser.add_argument("--verify-boards", action="store_true", help="Also inspect native KiCad STEP files")
   args = parser.parse_args()
   out = args.output.resolve()
   require(not out.is_relative_to(ROOT), "Use an external scratch directory")
   out.mkdir(exist_ok=True, parents=True)
   require((DOCK["deskStep"], DOCK["bridge"]["centers"], DOCK["bridge"]["board"], DOCK["bridge"]["mated"], DOCK["carrierBack"]) == (PITCH, SPAN, PCB, GAP, BASE), "Dock register")
   limits()
   orientation()
   base = cradle()
   write_step(base, out / "seat.step")
   parts = end_parts(base, board("AmpPort", PORT, ((0, 0),), verify=args.verify_boards))
   for name in ("AmpDesk", "AmpRack"):
      assembly(out, parts, name, verify=args.verify_boards)
   with (out / "fit.csv").open("w", newline="", encoding="utf-8") as f:
      csv.writer(f, lineterminator="\n").writerows([("Group", "Check", "Calculated_mm", "Floor_mm"), *CHECKS])
   if args.compare:
      for name in ("seat.step", "fit.csv"):
         require((HERE / name).read_bytes() == (out / name).read_bytes(), f"Changed {name}")


if __name__ == "__main__":
   main()
