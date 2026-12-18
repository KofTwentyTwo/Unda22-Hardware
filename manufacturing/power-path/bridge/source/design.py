"""Generate the three bare PCBs for the two passive Amp path studies."""

import json
from dataclasses import dataclass
from pathlib import Path

from interconnect import generate as lib

HERE = Path(__file__).resolve().parents[1]
DOCK = json.loads((HERE.parents[2] / "design/industrial/dock.json").read_bytes())
RACK = "AmpRack"
DESK = "AmpDesk"
PORT = "AmpPort"
PROFILE = DOCK["bridge"]
PROFILES = {
   RACK: (PROFILE["width"], PROFILE["height"], [(15, 10), (15 + PROFILE["centers"], 10)]),
   DESK: (32, 20 + DOCK["deskStep"], [(16, 10), (16, 10 + DOCK["deskStep"])]),
   PORT: (PROFILE["breakoutWidth"], PROFILE["breakoutHeight"], [(28.3, 11.5)]),
}
NETS = {"1": "AMP_12", "2": "AMP_RET"}
LANDS = {"Clamp": (7.5, 3.6), "Terminal": (3.2, 1.5)}
RULES = {
   "min_clearance": 0.40,
   "min_track_width": 3.6,
   "min_copper_edge_clearance": 0.60,
   "min_hole_clearance": 0.50,
   "min_hole_to_hole": 0.60,
   "min_via_annular_width": 0.30,
   "min_silk_clearance": 0.15,
   "min_text_height": 1,
   "min_text_thickness": 0.15,
   "solder_mask_to_copper_clearance": 0.10,
}
SEVERITIES = dict.fromkeys(("missing_courtyard", "npth_inside_courtyard", "pth_inside_courtyard", "footprint_type_mismatch", "footprint_filters_mismatch"), "warning")
STACK = """(setup (pad_to_mask_clearance 0)
(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))(layer "F.Cu"(type "copper")(thickness 0.105))
(layer "dielectric 1"(type "core")(thickness 1.39)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))
(layer "B.Cu"(type "copper")(thickness 0.105))(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))
(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))
(copper_finish "ENIG")(dielectric_constraints no)))"""


@dataclass(frozen=True)
class Feature:
   """Keep the footprint datum distinct from the actual pad locations."""

   ref: str
   key: str
   at: lib.Point
   pins: dict[str, str]

   def offsets(self) -> dict[str, lib.Point]:
      """Mirror only Y at the interface between opposing component faces."""
      if self.key.startswith("Clamp"):
         y = 3.25 if self.key == "ClampPort" else -3.25
         return {"1": (-3.25, y), "2": (3.25, -y)}
      return {"1" if self.pins else "": (0, 0)}

   def dimensions(self) -> tuple[float, float]:
      """Return pad diameter and finished bore diameter."""
      if self.pins:
         return LANDS["Clamp" if self.key.startswith("Clamp") else "Terminal"]
      size = float(self.key.removeprefix("Hole"))
      return size, size

   def footprint(self, project: str = "") -> str:
      """Use the same pad definition in the library and in the connected board."""
      base = f'(footprint "{lib.LIB}:{self.key}" (layer "F.Cu")(uuid "{lib.uid(project + "/fp/" + self.ref)}")(at {lib.pair(*self.at)})(path "/{lib.uid(project + "/" + self.ref)}")' if project else f'(footprint "{self.key}"(version 20240108)(generator "pcbnew")(layer "F.Cu")'
      parts = [
         base,
         f'(property "Reference" "{self.ref if project else "REF**"}"(at 0 0)(layer "F.Fab"){lib.OFF})',
         f'(property "Value" "{self.key}"(at 0 1.27)(layer "F.Fab"){lib.OFF})',
         "(attr through_hole exclude_from_pos_files exclude_from_bom)",
      ]
      diameter, drill = self.dimensions()
      kind = "thru_hole" if self.pins else "np_thru_hole"
      court = diameter / 2 + 0.30 if self.pins else 2.30
      for pin, (x, y) in self.offsets().items():
         net = lib.net_record(self.pins[pin]) if project and pin else ""
         exposed = "(solder_mask_margin 0.10)" if pin else ""
         parts.append(f'(pad "{pin}" {kind} circle(at {lib.pair(x, y)})(size {diameter} {diameter})(drill {drill})(layers "*.Cu" "*.Mask"){exposed}{net})')
         for layer, radius in (("F.CrtYd", court), ("F.Fab", diameter / 2)):
            parts.append(f'(fp_circle(center {lib.pair(x, y)})(end {lib.pair(x + radius, y)})(stroke(width .05)(type solid))(fill none)(layer "{layer}"))')
      return "\n".join(parts) + ")"


def features(project: str) -> list[Feature]:
   """Separate the large locating key and the small anti-rotation pin."""
   side = -1 if project == PORT else 1
   items = []
   for index, (x, y) in enumerate(PROFILES[project][2]):
      items.extend(
         [
            Feature(f"J{index + 1}", "ClampPort" if project == PORT else "ClampBridge", (x, y), NETS),
            Feature(f"H{2 * index + 1}", "Hole3.4", (x - 7.5, y + side * 7.6), {}),
            Feature(f"H{2 * index + 2}", "Hole2.4", (x + 7.5, y - side * 7.6), {}),
            Feature(f"H{7 + index}", "Hole2.4", (x - 8.6, y - side * 7.6), {}),
         ]
      )
   if project == PORT:
      items.extend([Feature("W1", "Terminal", (11.3, 14.75), {"1": "AMP_12"}), Feature("W2", "Terminal", (45.3, 8.25), {"1": "AMP_RET"})])
      for i, (x, y) in enumerate(((2.3, 3), (54.3, 3), (2.3, 20), (54.3, 20)), 3):
         items.append(Feature(f"H{i}", "Hole2.85", (x, y), {}))
   return items


def traces(project: str) -> list[str]:
   """Duplicate each straight conductor on both faces with no intermediate vias."""
   tracks = []
   for layer in ("F", "B"):
      for sign, name in ((-1, "AMP_12"), (1, "AMP_RET")):
         offset = sign * 3.25
         if project == PORT:
            y = 11.5 - offset
            tracks.extend(lib.route(name, layer, 3.6, [(28.3 + offset, y), (28.3 + 17 * sign, y)]))
            continue
         points = [(x, 10 + offset) for x in (15 + offset, 29, 221, 235 + offset)] if project == RACK else [(16 + offset, y) for y in (10 + offset, 24, 43.65, 57.65 + offset)]
         for start, end, width in zip(points[:-1], points[1:], (3.6, 6, 3.6), strict=True):
            tracks.extend(lib.route(name, layer, width, [start, end]))
   return tracks


def legends(project: str) -> list[str]:
   """Mark polarity at every landing on both faces, with rear legends readable when installed."""
   labels = []
   for i, (x, y) in enumerate(PROFILES[project][2]):
      sign = -1 if project == PORT else 1
      labels += [("+", x - 9, y - sign * 3.25), ("R", x + 9, y + sign * 3.25)]
      if project != PORT:
         labels.append(("J1 IN" if i == 0 else "J2 AMP", x - 0.5, y + sign * 8))
   if project == PORT:
      labels += [("W1  +", 11.3, 18.5), ("W2  R", 45.3, 4.5), ("AP-01", 11.3, 8.0), ("COLD", 45.3, 15.0), ("J1", 28.3, 20.5)]
   elif project == RACK:
      labels += [("UNDA22     AR-01     220 mm", 125, 6), ("NO POWER", 125, 14)]
   else:
      labels += [("UNDA22   AD-01", 16, 30), ("47.65 mm", 16, 34), ("NO POWER", 16, 38)]
   result = [lib.text(label, x, y) for label, x, y in labels]
   angle = 0 if project == PORT else 180
   result.extend(f'(gr_text "{label}"(at {lib.pair(x, y)} {angle})(layer "B.SilkS")(effects(font(size 1 1)(thickness .15))(justify mirror)))' for label, x, y in labels)
   return result


def schematic(project: str, items: list[Feature]) -> None:
   """Save local symbols and passive pin labels at the two physical boundaries."""
   folder = HERE / project
   symbols = []
   placed = []
   seen = set()
   for feature in items:
      if feature.key not in seen:
         symbols.append(lib.symbol(feature.key, feature.ref[0], list(feature.pins)))
         lib.write(folder / f"{lib.LIB}.pretty/{feature.key}.kicad_mod", feature.footprint())
         seen.add(feature.key)
      at = {"J1": (88.9, 69.85), "J2": (203.2, 69.85), "W1": (203.2, 57.15), "W2": (203.2, 85.09)}[feature.ref] if feature.pins else (25.4 + 35.56 * (int(feature.ref[1:]) - 1), 134.62)
      placed.append(lib.schematic_item(project, feature.ref, feature.key, list(feature.pins), feature.pins, at).replace("(in_bom yes)", "(in_bom no)"))
   note = "W1 = POSITIVE    W2 = DEDICATED RETURN    /    NO HARNESS" if project == PORT else "J1 = SOURCE END    J2 = AMP END    /    NO LIVE MATING"
   for y, message in ((28, "UNDA22     /     " + project + "     01     /     UNPOWERED"), (37, note), (105, "BARE LANDS ONLY    /    1 = AMP_12    2 = AMP_RET    /    KEEP CLEAR OF CHASSIS"), (156, "H1 = LARGE INDEX    H2 AND H7 = SMALL GUIDES AT J1    /    SEE MECHANICAL DRAWING")):
      placed.append(f'(text "{message}"(at 148 {y} 0)(effects(font(size 1.8 1.8)(thickness 0.3)))(uuid "{lib.uid(project + str(y))}"))')
   header = f'(kicad_sch(version 20231120)(generator "eeschema")(uuid "{lib.uid(project)}")(paper "A4")(title_block(title "Unda22 / {project}")(rev "01")(comment 1 "Unpowered fit and continuity study"))'
   lib.write(folder / f"{project}.kicad_sch", header + "\n(lib_symbols " + "\n".join(symbols) + ")\n" + "\n".join(placed) + '\n(sheet_instances(path "/"(page "1"))))')
   lib.write(folder / f"{lib.LIB}.kicad_sym", '(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n' + "\n".join(symbols).replace(f'symbol "{lib.LIB}:', 'symbol "') + ")")
   for kind, suffix in (("fp", "pretty"), ("sym", "kicad_sym")):
      lib.write(folder / f"{kind}-lib-table", f'({kind}_lib_table(version 7)(lib(name "{lib.LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{lib.LIB}.{suffix}")(options "")(descr "Amp study")))')


def generate(project: str) -> None:
   """Export a self-contained project, unpopulated PCB BOM and mechanical feature coordinates."""
   folder = HERE / project
   (folder / f"{lib.LIB}.pretty").mkdir(parents=True, exist_ok=True)
   width, height, _ = PROFILES[project]
   items = features(project)
   content = [
      f'(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.60))(paper "A4")(title_block(title "Unda22 {project}")(rev "01")(comment 1 "UNPOWERED"))',
      lib.LAYERS,
      STACK,
      f'(gr_rect(start 0 0)(end {lib.pair(width, height)})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))',
      '(net 0 "")',
      '(net 1 "/AMP_12")',
      '(net 2 "/AMP_RET")',
   ]
   contacts = ["Reference,Contact,Net,Land_X_mm,Land_Y_mm"]
   placements = ["Reference,Part,Side,X_mm,Y_mm,Rotation_deg,Fit"]
   for item in items:
      content.append(item.footprint(project))
      x, y = item.at
      placements.append(f"{item.ref},{item.key},Top,{x:.3f},{y:.3f},0,Bare")
      for pin, (dx, dy) in item.offsets().items():
         if pin:
            contacts.append(f"{item.ref},{pin},{item.pins[pin]},{x + dx:.3f},{y + dy:.3f}")
   content.extend(traces(project) + legends(project))
   lib.write(folder / f"{project}.kicad_pcb", "\n".join(content) + ")")
   settings = {
      "meta": {"filename": f"{project}.kicad_pro", "version": 1},
      "board": {"design_settings": {"rules": RULES, "rule_severities": SEVERITIES, "drc_exclusions": []}},
      "net_settings": {"classes": [{"name": "Default", "clearance": 0.40, "track_width": 3.6, "via_diameter": 1.6, "via_drill": 0.6}], "meta": {"version": 3}},
   }
   lib.write(folder / f"{project}.kicad_pro", json.dumps(settings, indent=3))
   lib.write(folder / "contacts.csv", "\n".join(contacts))
   lib.write(folder / "placement.csv", "\n".join(placements))
   lib.write(folder / "BOM.csv", f"Reference,Quantity,Design,Revision,Process,Population,Alternate\nPCB,1,{project},01,FR4 105um both faces ENIG,Bare only,None")
   schematic(project, items)


if __name__ == "__main__":
   lib.NETS[:] = ["", *NETS.values()]
   lib.LIB = "AmpPath"
   for name in PROFILES:
      generate(name)
