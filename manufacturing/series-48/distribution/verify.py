"""Inspect SD2 and SD1 face X2 artwork and plotted connectivity outside KiCad. MIT."""

import csv
import json
import logging
import sys
import warnings
from collections import Counter, defaultdict
from importlib.metadata import version
from pathlib import Path

from defusedxml import ElementTree
from gerbonara import LayerStack
from gerbonara.apertures import CircleAperture, ObroundAperture
from gerbonara.graphic_objects import Flash, Line, Region
from gerbonara.rs274x import GerberFile
from shapely import LineString, Point, Polygon, STRtree, box, get_parts, union_all
from shapely.geometry.base import BaseGeometry
from trim import check_network

MIN_PRIMARY_MM, MIN_PERMIT_MM = 4.0, 2.5
LAYERS = ("top", "inner_1", "inner_2", "bottom")
Pos = tuple[float, float]
Rows = list[dict[str, str]]


def require(ok: bool, what: str) -> None:
   """Stop on mismatched CAM, even under optimized Python."""
   if not ok:
      raise ValueError(what)


def table(path: Path) -> Rows:
   """Read one ordered CSV including its units."""
   with path.open(encoding="utf8", newline="") as file:
      return list(csv.DictReader(file))


def check_job(folder: Path) -> None:
   """Verify job identity, layer function, positive copper and metric coordinates."""
   job = json.loads((folder / "Distribution-job.gbrjob").read_bytes())
   g = job["GeneralSpecs"]
   require((g["ProjectId"]["Name"], g["ProjectId"]["Revision"], g["BoardThickness"], g["LayerNumber"], g["Finish"]) == ("Distribution", "SD2", 1.6, 4, "ENIG"), "Wrong revision or board process")
   stack = [row["Thickness"] for row in job["MaterialStackup"] if "Thickness" in row]
   require(stack == [0.01, 0.035, 0.2, 0.035, 1.04, 0.035, 0.2, 0.035, 0.01], "Stackup")
   attrs = job["FilesAttributes"]
   require([row["FileFunction"] for row in attrs] == ["Copper,L1,Top", "Copper,L2,Inr", "Copper,L3,Inr", "Copper,L4,Bot", "Legend,Top", "SolderMask,Top", "SolderMask,Bot", "Profile"], "Layer order or role")
   require({p.name for p in folder.iterdir()} == {row["Path"] for row in attrs} | {"Distribution-job.gbrjob", "Distribution-PTH.drl", "Distribution-NPTH.drl"}, "Unexpected file set")
   for row in attrs:
      text = (folder / row["Path"]).read_text()
      role = row["FileFunction"].replace("SolderMask", "Soldermask").replace("Profile", "Profile,NP")
      sign = "Negative" if "mask" in role else "Positive"
      require("%MOMM*%" in text and f"%TF.FileFunction,{role}*%" in text and row["FilePolarity"] == sign and text.rstrip().endswith("M02*"), row["Path"])
   for kind, material in [("PTH", "Plated"), ("NPTH", "NonPlated")]:
      text = (folder / f"Distribution-{kind}.drl").read_text()
      require(f"TF.FileFunction,{material},1,4,{kind}" in text and "\nMETRIC\n" in text and "\n%\nG90\nG05" in text and text.strip().endswith("M30"), "Drill units, plating or coordinates")


def area(obj: Line | Flash | Region) -> BaseGeometry:
   """Reconstruct actual positive copper, preserving obrounds and conservatively boxing rounded rects."""
   require(obj.polarity_dark, "Unexpected knockout")
   if isinstance(obj, Line) and isinstance(obj.aperture, CircleAperture):
      return LineString([(obj.x1, obj.y1), (obj.x2, obj.y2)]).buffer(obj.aperture.diameter / 2)
   if isinstance(obj, Region):
      return Polygon(obj.outline).buffer(0)
   if isinstance(obj, Flash):
      if isinstance(obj.aperture, CircleAperture):
         return Point(obj.x, obj.y).buffer(obj.aperture.diameter / 2)
      (x0, y0), (x1, y1) = obj.bounding_box()
      if isinstance(obj.aperture, ObroundAperture):
         radius = min(x1 - x0, y1 - y0) / 2
         return LineString([(x0 + radius, y0 + radius), (x1 - radius, y1 - radius)]).buffer(radius)
      return box(x0, y0, x1, y1)
   raise ValueError(type(obj))


def inspect_copper(stack: LayerStack, root: Path, lands: Rows, layers: tuple[str, ...] = LAYERS) -> str:
   """Flood-fill every copper layer and join them only at plotted PTH drill axes."""
   polygons = []
   indices = {}
   for side in layers:
      copper = stack[side, "copper"].objects
      fill = get_parts(union_all([area(o) for o in copper]))
      indices[side] = (len(polygons), STRtree(fill))
      polygons.extend(fill)

   def island(side: str, x: float, y: float) -> int:
      base, tree = indices[side]
      hits = tree.query(Point(x, y), predicate="intersects")
      require(len(hits) == 1, f"Missing or ambiguous land {side} {x} {y}")
      return base + int(hits[0])

   parents = list(range(len(polygons)))

   def group(i: int) -> int:
      while i != parents[i]:
         i = parents[i]
      return i

   for d in stack.drill_pth.objects:
      top = group(island("top", d.x, d.y))
      for side in layers[1:]:
         parents[group(island(side, d.x, d.y))] = top
   pinmap = {}
   ids = {}
   reverse = {}
   for o in stack["top", "copper"].objects:
      if isinstance(o, Flash):
         net = o.attrs[".N"][0]
         where = group(island("top", o.x, o.y))
         require(ids.setdefault(net, where) == where, f"Open on {net}")
         require(reverse.setdefault(where, net) == net, f"Short involving {net} and {reverse.get(where)} at {o.x} {o.y}")
         if ".P" in o.attrs:
            key = o.attrs[".P"]
            require(pinmap.setdefault(key, net) == net, f"Pad mismatch {key}")
   sch = ElementTree.parse(root / "build" / "nets.xml")
   xml = {(n.get("ref"), n.get("pin")): net.get("name") for net in sch.findall("./nets/net") for n in net.findall("node") if not n.get("ref").startswith("#")}
   require(pinmap == xml, "X2 pin map differs from ERC schematic")
   from_board = {(p["Reference"], p["Pin"]): p["Net"] for p in lands if p["Pin"]}
   require(pinmap == from_board, "Map differs from PCB")
   domains = defaultdict(list)
   for i, p in enumerate(polygons):
      require(group(i) in reverse, "Floating copper island")
      net = reverse[group(i)]
      key = "primary" if net in {"/AUX48", "/AUX_F", "/P48", "/PRI", "unconnected-(U1-REMOTE-Pad3)"} else ("amp" if net in {"/AMP_C", "/AMP_E"} else "secondary")
      domains[key].append(p)
   if layers != LAYERS:
      return f"{len(polygons)} copper islands and {len(reverse)} joined nets, {len(pinmap)} X2 contacts agree"
   low = union_all(domains["secondary"])
   primary = union_all(domains["primary"]).distance(low)
   permit = union_all(domains["amp"]).distance(low)
   require(primary >= MIN_PRIMARY_MM and permit >= MIN_PERMIT_MM, "Isolation corridor")
   return f"{len(polygons)} layer islands, {len(reverse)} joined nets including NC, {len(pinmap)} unique X2 pin identities\nPrimary to secondary gap {primary:.3f} mm, permit to secondary {permit:.3f} mm"


def inspect_drills(stack: LayerStack, lands: Rows) -> str:
   """Check units, scale, profile, key pin side and every mask/drill center."""
   outline = stack["mechanical", "outline"].objects
   corners = {(0, 0), (92, 0), (92, -122), (0, -122)}
   require(len(outline) == len(corners) and {(o.x1, o.y1) for o in outline} == corners and {(o.x2, o.y2) for o in outline} == corners, "Profile")
   pth = Counter((d.x, d.y, d.aperture.diameter) for d in stack.drill_pth.objects)
   npth = Counter((d.x, d.y, d.aperture.diameter) for d in stack.drill_npth.objects)
   require(npth == Counter([(6.52, -11.1, 1.45), *((x, y, 3.4) for x in (5, 87) for y in (-5, -117))]), "Mounts or VH key")
   wanted = Counter((float(p["X"]), -float(p["Y"]), float(p["Drill"])) for p in lands if float(p["Drill"]))
   require((pth + npth) == wanted, "Missing, unscaled or extra hole")
   for side in ("top", "bottom"):
      holes = Counter((f.x, f.y) for f in stack[side, "mask"].objects)
      target = Counter((float(p["X"]), -float(p["Y"])) for p in lands if p["Reference"] != "VIA" and (p["Pin"] or float(p["Drill"])) and (side == "top" or float(p["Drill"])))
      require(holes == target, f"Mask {side}")
   return f"92 x 122 mm profile, {sum(pth.values())} plated and {sum(npth.values())} unplated holes, both mask center sets agree"


def inspect_variants(root: Path, lands: Rows) -> list[str]:
   """Reconcile option identities, exact parts, placement origins and actual paste."""
   results = []
   bom = {row["Reference"]: row for row in table(root / "BOM.csv")}
   pinlist = defaultdict(list)
   for p in table(root / "pins.csv"):
      pinlist[p["Reference"]].append(p["Net"])
   check_network(bom, pinlist)
   links = [land for land in lands if land["Reference"].startswith("SJ")]
   expected_links = {(f"SJ{i + 1}", str(p), round(72.9 + 1.75 * i, 2), y, "/" + ("TRIM" if p == 1 else f"SEL{i + 1}"), "0") for i in range(6) for p, y in ((1, 2.4), (2, 3.35))}
   require({(p["Reference"], p["Pin"], float(p["X"]), float(p["Y"]), p["Net"], p["Paste"]) for p in links} == expected_links and len(links) == len(expected_links), "SD2 selection lands")
   results.append("U1 and R65-R70 checked, six open SJ links with no paste")
   positions = {row["Ref"]: row for row in table(root / "build" / "raw-positions.csv")}
   require(bom.keys() == positions.keys(), "Raw position list mismatch")
   for option in ("Power1", "Power2"):
      folder = root / "assembly" / option
      pop = {ref for ref, row in bom.items() if row[option] == "FIT"}
      group = {row["Reference"]: row for row in table(folder / "placement.csv")}
      require(pop == group.keys() and len(pop) == len(table(folder / "placement.csv")), "Variant position list mismatch")
      for ref, slot in group.items():
         raw = positions[ref]
         require(raw["Side"] == "top" and (float(raw["PosX"]), -float(raw["PosY"]), float(raw["Rot"]), raw["Package"], bom[ref]["MPN"]) == (float(slot["X_mm"]), float(slot["Y_mm"]), float(slot["Rotation_deg"]), slot["Package"], slot["MPN"]), f"Position {ref}")
      stencil = GerberFile.open(folder / f"{option}-F_Paste.gtp")
      paste = Counter((o.attrs[".C"][0], o.x, o.y) for o in stencil.objects)
      expected = Counter((p["Reference"], float(p["X"]), -float(p["Y"])) for p in lands if p["Reference"] in pop and p["Paste"] == "1")
      require(expected == paste, f"Stencil {option}")
      results.append(f"{option} fitted parts {len(pop)}, paste flashes {sum(paste.values())}, orientation and placement coordinates agree")
   return results


def inspect(root: Path) -> str:
   """Read the fabrication set with an independent CAM parser."""
   folder = root / "fabrication"
   panel = root.name in ("Face1", "Face2")
   if not panel:
      check_job(folder)
   lands = table(root / "build" / "land-map.csv")
   # KiCad writes the explicit absolute command immediately after the Excellon header.
   # Reject a missing or altered command above. Gerbonara warns on this placement.
   with warnings.catch_warnings():
      warnings.filterwarnings("ignore", message='.*"G90": G90 header statement found after end of header', category=SyntaxWarning)
      stack = LayerStack.open(folder)
   if panel:
      return face_check(stack, root, lands)
   return "\n".join(
      (
         f"Gerbonara {version('gerbonara')}, Shapely {version('shapely')}",
         inspect_drills(stack, lands),
         inspect_copper(stack, root, lands),
         *inspect_variants(root, lands),
         "Limits: nominal geometric connectivity, drill axes and paste centers. Physical pin orientation, stencil process, stack, return current and physical integrity remain for review.",
      )
   )


def face_check(stack: LayerStack, root: Path, lands: Rows) -> str:
   """Reconcile a two-layer front panel with the common B01 and lens geometry."""
   data = inspect_copper(stack, root, lands, ("top", "bottom"))
   option = root.name[-1]
   width, count = (90, 3) if option == "1" else (136, 5)
   views = table(root / "build" / "raw-positions.csv")
   slots = {r["Ref"]: (float(r["PosX"]), -float(r["PosY"])) for r in views}
   require(slots["SW1"] == (9, 9.5), "B01 datum")
   for n in range(count):
      require(slots[f"D{n + 1}"] == (34 + 23 * n, 9.5), "Indicator alignment")
   actual = Counter((o.x, o.y, o.aperture.diameter) for o in stack.drill_npth.objects)
   require(actual == Counter((x, y, 2.3) for x in (2.9, 15.1, width - 4) for y in (-2.6, -16.4)), "Panel hole pattern")
   wanted = Counter((float(p["X"]), -float(p["Y"]), float(p["Drill"])) for p in lands if float(p["Drill"]))
   require(wanted == actual + Counter((o.x, o.y, o.aperture.diameter) for o in stack.drill_pth.objects), "Panel holes")
   outline = stack["mechanical", "outline"].objects
   require({(o.x1, o.y1) for o in outline} == {(0, 0), (width, 0), (0, -19), (width, -19)}, "Panel profile")
   bom = {r["Reference"]: r for r in table(root / "BOM.csv")}
   placement = {r["Reference"]: r for r in table(root / "assembly" / ("Power" + option) / "placement.csv")}
   require(slots.keys() == bom.keys() == placement.keys(), "Panel BOM")
   for r in views:
      p = placement[r["Ref"]]
      require((float(p["X_mm"]), float(p["Y_mm"])) == slots[r["Ref"]] and float(r["Rot"]) == float(p["Rotation_deg"]) and r["Package"] == p["Package"] and p["MPN"] == bom[r["Ref"]]["MPN"], "Position, part or angle")
   paste = Counter((o.attrs[".C"][0], o.x, o.y) for o in stack["top", "paste"].objects)
   require(paste == Counter((r["Reference"], float(r["X"]), -float(r["Y"])) for r in lands if r["Paste"] == "1"), "Panel stencil")
   return f"{root.name} • Gerbonara {version('gerbonara')} and Shapely {version('shapely')}\n{width} x 19 mm panel, six NPTH and {count + 3} lead holes, switch and {count} LED centers agree\n{data}\n{len(slots)} assembly positions, {sum(paste.values())} paste flashes checked. Polarity and physical seating remain open."


if __name__ == "__main__":
   path = Path(sys.argv[1])
   report = inspect(path)
   (path / "checks" / "CAM.txt").write_text(report + "\n", encoding="utf8", newline="\n")
   logging.basicConfig(level=logging.INFO)
   logging.getLogger(__name__).info("%s", report)
