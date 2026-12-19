"""Generate the protection and keyed interconnect boards. Coordinates in mm.

SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, replace
from itertools import pairwise
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parents[1]
LIB = "Primary48"
FONT = "(effects(font(size 1.27 1.27)))"
OFF = "(effects(font(size 1 1))(hide yes))"
LAYERS = """(layers (0 "F.Cu" signal) (31 "B.Cu" signal)
(34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)
(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")
(48 "B.Fab" user)(49 "F.Fab" user))"""
STACK = """(setup(pad_to_mask_clearance 0)
(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))(layer "F.Cu"(type "copper")(thickness 0.07))
(layer "dielectric 1"(type "core")(thickness 1.46)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))
(layer "B.Cu"(type "copper")(thickness 0.07))(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))
(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))
(copper_finish "ENIG")(dielectric_constraints no)))"""
Point = tuple[float, float]
DDF8_LAST_LEFT_PIN = 4
MS10_FIRST_RIGHT_PIN = 6
SPLIT_PASTE_THRESHOLD_MM = 5


def uid(key: str) -> str:
   """Keep references stable and independent of the checkout."""
   return str(uuid5(NAMESPACE_URL, "Unda22/Series48/01/" + key))


def pair(x: float, y: float) -> str:
   """Format a coordinate pair for the KiCad file."""
   return f"{x:.5f} {y:.5f}"


def write(file: Path, content: str) -> None:
   """Write a UTF-8 design file with one final newline."""
   file.write_text(content.strip() + "\n", encoding="utf-8", newline="\n")


def table(file: Path, rows: list) -> None:
   """Write the header and data rows with consistent CSV line endings."""
   with file.open("w", encoding="utf-8", newline="") as out:
      csv.writer(out, lineterminator="\n").writerows(rows)


@dataclass(frozen=True)
class Land:
   """Represent a footprint pad and optional drill in local millimetres."""

   number: int
   x: float
   y: float
   w: float
   h: float
   bore: float = 0


def two(span: float, width: float, height: float, drill: float = 0) -> list[Land]:
   """Center two equal lands on the horizontal axis at the given pitch."""
   return [Land(i + 1, (i - 0.5) * span, 0, width, height, drill) for i in range(2)]


# Land geometry is specified at component rotation zero. The tab and short
# center lead on the TO-263 share drain pin 2. No paste across the web.
SOT23 = (4.1, 3.5, [Land(1, -1.1, -0.95, 1.1, 0.65), Land(2, -1.1, 0.95, 1.1, 0.65), Land(3, 1.1, 0, 1.1, 0.65)])
DBV = [Land(1, -1.3, -0.95, 1.1, 0.6), Land(2, -1.3, 0, 1.1, 0.6), Land(3, -1.3, 0.95, 1.1, 0.6), Land(4, 1.3, 0.95, 1.1, 0.6)]
LANDS = {
   "DBV5B": (4.3, 3.6, [*DBV, Land(5, 1.3, -0.95, 1.1, 0.6)]),
   "DBV6": (4.3, 3.6, [*DBV, Land(5, 1.3, 0, 1.1, 0.6), Land(6, 1.3, -0.95, 1.1, 0.6)]),
   "DBZ3": (4.1, 3.5, [Land(1, -1.05, -0.95, 1.3, 0.6), Land(2, -1.05, 0.95, 1.3, 0.6), Land(3, 1.05, 0, 1.3, 0.6)]),
   "NMOS3": SOT23,
   "MKDS": (11, 9.6, two(5.08, 3.4, 3.4, 1.3)),
   "VH": (11.2, 10.2, [*two(3.96, 2.7, 2.7, 1.7), Land(0, -3.48, -3.4, 1.45, 1.45, 1.45)]),
   "XT30F": (11.5, 6.5, two(5, 3.4, 3.4, 1.8)),
   "XT30M": (11.5, 6.5, two(5, 3.4, 3.4, 1.8)),
   "Tab": (6, 6, [Land(1, 0, 0, 4.6, 4.6, 2.1)]),
   "DDF8": (4, 2.95, [Land(i, -1.3 if i <= DDF8_LAST_LEFT_PIN else 1.3, (i - 2.5 if i <= DDF8_LAST_LEFT_PIN else 6.5 - i) * 0.65, 1.05, 0.45) for i in range(1, 9)]),
   "MS10": (6.5, 3.8, [Land(i, -2.15 if i < MS10_FIRST_RIGHT_PIN else 2.15, (i - 3 if i < MS10_FIRST_RIGHT_PIN else 8 - i) * 0.5, 1.5, 0.30) for i in range(1, 11)]),
   "D2PAK": (
      20.8,
      12,
      [
         Land(1, -7.65, -2.54, 4.6, 1.2),
         Land(2, -7.65, 0, 4.6, 1.2),
         Land(2, 1.5, 0, 9.4, 10.8),
         Land(3, -7.65, 2.54, 4.6, 1.2),
      ],
   ),
   "SMC": (11, 6.8, two(6.8, 3.3, 3)),
   "SF2410": (8, 4.2, two(4.91, 1.96, 3.15)),
   "Nano2": (9, 4.5, two(5.1, 2.8, 3.2)),
   "WSLP": (8.6, 4.4, two(5.6, 2.1, 3.6)),
   "R0805": (4, 2.1, two(1.9, 1.1, 1.45)),
   "R2512": (8.6, 4.5, two(5.9, 1.5, 3.4)),
   "C1210": (5.2, 3.6, two(3.2, 1.6, 2.8)),
   "C1206": (5.2, 2.8, two(3.2, 1.6, 1.9)),
   "Radial": (8, 8, two(2.5, 1.8, 1.8, 0.9)),
   "TP": (2.7, 2.7, [Land(1, 0, 0, 2, 2, 1)]),
   "Fix": (7.6, 7.6, [Land(0, 0, 0, 3.4, 3.4, 3.4)]),
}
PIN_NAMES = {
   "DBV5B": "OUT GND VS IN+ IN-",
   "DBV6": "OUT V- IN+ IN- REF V+",
   "DBZ3": "K A A_OR_FLOAT",
   "NMOS3": "G S D",
   "DDF8": "EN GND NC VCAP SOURCE GATE NC NC",
   "MS10": "VIN UV OV RETRY GND ~{SHDN} ~{FAULT} VOUT SENSE GATE",
   "D2PAK": "G D S",
   "SMC": "K A",
   "Radial": "+ -",
   "XT30F": "RTN DC",
   "XT30M": "RTN DC",
   "MKDS": "DC RTN",
   "VH": "DC RTN",
}
DIRECTIONS = {
   "MS10": "passive input input passive passive input open_collector passive input output",
   "DBV5B": "output passive passive input input",
   "DBV6": "output passive input input output passive",
}


@dataclass(frozen=True)
class Item:
   """Describe a component, its pin-ordered connections and its placement."""

   ref: str
   kind: str
   value: str
   maker: str
   part: str
   nets: str
   x: float
   y: float
   angle: int = 0

   def pads(self) -> list[Land]:
      """Transform local coordinates exactly in quarter turns."""
      result = []
      for land in LANDS[self.kind][2]:
         x, y, w, h = land.x, land.y, land.w, land.h
         for _ in range(self.angle // 90):
            x, y, w, h = y, -x, h, w
         result.append(Land(land.number, x, y, w, h, land.bore))
      return result

   def pin(self, n: int) -> Point:
      """Return the absolute board coordinates of a numbered pad."""
      land = next(p for p in self.pads() if p.number == n)
      return self.x + land.x, self.y + land.y

   @property
   def key(self) -> str:
      """Combine the footprint family and KiCad rotation angle."""
      return self.kind + "_" + str(self.angle)

   def symbol(self) -> str:
      """Generate the local schematic library symbol for this item."""
      names = PIN_NAMES.get(self.kind, " ".join(["~"] * len(self.nets.split()))).split()
      directions = DIRECTIONS.get(self.kind, " ".join(["passive"] * len(names))).split()
      y = 1.27 * (len(names) + 1)
      head = f'(symbol "{LIB}:{self.key}"(pin_names(offset 1.0))(in_bom yes)(on_board yes)'
      head += f'(property "Reference" "{self.ref[0]}"(at 0 {y + 5.08} 0){FONT})(property "Value" "{self.key}"(at 0 {y + 2.54} 0){FONT})'
      head += f'(symbol "{self.key}_1_1"(rectangle(start -8.89 {y})(end 8.89 -{y})(stroke(width 0.25)(type default))(fill(type background)))'
      for i, (name, typ) in enumerate(zip(names, directions, strict=True), 1):
         head += f'(pin {typ} line(at -13.97 {y - 2.54 * i:.4f} 0)(length 5.08)(name "{name}"{FONT})(number "{i}"{FONT}))'
      return head + "))"

   def sheet(self, name: str, x: float, y: float) -> str:
      """Place the symbol, pin labels and unconnected markers on the sheet."""
      scope = name + "/" + self.ref
      h = 1.27 * (len(self.nets.split()) + 1)
      populate = "no" if self.kind in ("Fix", "TP", "Tab") else "yes"
      lines = [
         f'(symbol(lib_id "{LIB}:{self.key}")(at {pair(x, y)} 0)(unit 1)(exclude_from_sim no)(in_bom {populate})(on_board yes)(dnp no)(uuid "{uid(scope)}")',
         f'(property "Reference" "{self.ref}"(at {pair(x, y - h - 5.08)} 0){FONT})',
         f'(property "Value" "{self.value}"(at {pair(x, y - h - 2.54)} 0){FONT})',
         f'(property "Footprint" "{LIB}:{self.key}"(at {pair(x, y)} 0){OFF})',
         f'(property "MPN" "{self.part}"(at {pair(x, y)} 0){OFF})',
         f'(instances(project "{name}"(path "/{uid(name)}"(reference "{self.ref}")(unit 1)))))',
      ]
      for i, net in enumerate(self.nets.split(), 1):
         if net.startswith("unconnected-"):
            lines.append(f'(no_connect(at {pair(x - 13.97, y - h + 2.54 * i)})(uuid "{uid(scope + str(i))}"))')
            continue
         a, b = pair(x - 13.97, y - h + 2.54 * i), pair(x - 21.59, y - h + 2.54 * i)
         lines += [
            f'(wire(pts(xy {a})(xy {b}))(stroke(width 0)(type default))(uuid "{uid(scope + str(i))}"))',
            f'(label "{net}"(at {b} 180)(effects(font(size 1.27 1.27))(justify right bottom))(uuid "{uid(scope + net + str(i))}"))',
         ]
      return "\n".join(lines)

   def footprint(self, design: Board | None = None) -> str:
      """Oriented footprint names prevent ambiguous placement rotations."""
      if design:
         scope = design.name + "/" + self.ref
         body = f'(footprint "{LIB}:{self.key}"(layer "F.Cu")(uuid "{uid(scope + "/pcb")}")(at {pair(self.x, self.y)})(path "/{uid(scope)}")'
      else:
         body = f'(footprint "{self.key}"(version 20240108)(generator "pcbnew")(layer "F.Cu")'
      body += f'(property "Reference" "{self.ref if design else "REF**"}"(at 0 0)(layer "F.Fab"){OFF})'
      body += f'(property "Value" "{self.value if design else self.key}"(at 0 1.27)(layer "F.Fab"){OFF})'
      width, height, source = LANDS[self.kind]
      if self.angle % 180:
         width, height = height, width
      attr = "through_hole" if source[0].bore else "smd"
      if self.kind in ("Fix", "Tab", "TP"):
         attr += " exclude_from_pos_files exclude_from_bom"
      body += f"(attr {attr})"
      for layer, reduction in [("F.CrtYd", 0), ("F.Fab", 0.3)]:
         a, b = width / 2 - reduction, height / 2 - reduction
         body += f'(fp_rect(start {pair(-a, -b)})(end {pair(a, b)})(stroke(width 0.05)(type solid))(fill none)(layer "{layer}"))'
      for land in self.pads():
         pin = land.number
         number = str(pin or "")
         where = pair(land.x, land.y)
         size = pair(land.w, land.h)
         net = design.net(self.nets.split()[pin - 1]) if design and pin else ""
         if land.bore:
            shape = "thru_hole" if pin else "np_thru_hole"
            body += f'(pad "{number}" {shape} circle(at {where})(size {size})(drill {land.bore})(layers "*.Cu" "*.Mask"){net})'
            continue
         paste = '"F.Paste"'
         if self.kind == "D2PAK" and min(land.w, land.h) > SPLIT_PASTE_THRESHOLD_MM:
            paste = ""
            for sx in (-1, 1):
               for sy in (-1, 1):
                  xy = pair(land.x + sx * land.w / 4, land.y + sy * land.h / 4)
                  body += f'(pad "" smd rect(at {xy})(size {pair(land.w * 0.43, land.h * 0.43)})(layers "F.Paste"))'
         body += f'(pad "{number}" smd rect(at {where})(size {size})(layers "F.Cu" {paste} "F.Mask"){net})'
      return body + ")"


class Board:
   """Collect placed items, routed copper and markings for a single project."""

   def __init__(self, name: str, width: float, height: float, items: list[Item]) -> None:
      """Index unique references and reserve net zero for unassigned items."""
      self.name, self.w, self.h = name, width, height
      self.items = {item.ref: item for item in items}
      if len(self.items) != len(items):
         raise ValueError("Duplicate reference")
      self.nets = ["", *sorted({s for it in items for s in it.nets.split()})]
      self.features: list[str] = []

   def net(self, name: str) -> str:
      """Format the net index and KiCad sheet-qualified name."""
      prefix = "" if name.startswith("unconnected-") else "/"
      return f'(net {self.nets.index(name)} "{prefix}{name}")'

   def wire(self, name: str, width: float, *route: Point, layer: str = "F") -> None:
      """Connect each successive pair of distinct routing points."""
      for a, b in pairwise(route):
         if a != b:
            self.features.append(f'(segment(start {pair(*a)})(end {pair(*b)})(width {width})(layer "{layer}.Cu")(net {self.nets.index(name)}))')

   def via(self, name: str, pt: Point, size: float = 1, drill: float = 0.45) -> None:
      """Add a plated via spanning both copper layers."""
      self.features.append(f'(via(at {pair(*pt)})(size {size})(drill {drill})(layers "F.Cu" "B.Cu")(net {self.nets.index(name)}))')

   def legend(self, label: str, x: float, y: float, size: float = 1) -> None:
      """Place a front silkscreen label at its center."""
      self.features.append(f'(gr_text "{label}"(at {pair(x, y)})(layer "F.SilkS")(effects(font(size {size} {size})(thickness .15))))')

   def save(self, root: Path) -> None:
      """Write the project, local libraries, BOM and placement records."""
      name = self.name
      folder = root / name
      lib = folder / (LIB + ".pretty")
      lib.mkdir(parents=True, exist_ok=True)
      all_items = list(self.items.values())
      unique = {it.key: it for it in all_items}
      for key, it in unique.items():
         write(lib / (key + ".kicad_mod"), it.footprint())
      symbols = "\n".join(it.symbol() for it in unique.values())
      write(folder / (LIB + ".kicad_sym"), '(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n' + symbols.replace(f'symbol "{LIB}:', 'symbol "') + ")")
      for scope, ext in (("sym", "kicad_sym"), ("fp", "pretty")):
         write(folder / (scope + "-lib-table"), f'({scope}_lib_table(version 7)(lib(name "{LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{LIB}.{ext}")(options "")(descr "Series 48 connection library")))')
      paper = "A2" if name == "Entry48" else "A3"
      revision = "02" if name == "Entry48" else "01"
      sch = [
         f'(kicad_sch(version 20231120)(generator "eeschema")(uuid "{uid(name)}")(paper "{paper}")',
         f'(title_block(title "Unda22 / {name}")(rev "{revision}")(comment 1 "ENGINEERING HOLD - NO ORDER OR POWER"))',
         f"(lib_symbols {symbols})",
      ]
      for i, it in enumerate(all_items):
         sch.append(it.sheet(name, 60.96 + 68.58 * (i % 5), 45.72 + 35.56 * (i // 5)))
      sch.append('(sheet_instances(path "/"(page "1"))))')
      write(folder / (name + ".kicad_sch"), "\n".join(sch))
      stack = STACK if name == "Entry48" else STACK.replace("thickness 0.07", "thickness 0.105").replace("thickness 1.46", "thickness 1.39")
      board = [
         '(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.6))(paper "A4")',
         f'(title_block(title "Unda22 / {name}")(rev "{revision}")(comment 1 "HOLD"))',
         LAYERS,
         stack,
         f'(gr_rect(start 0 0)(end {self.w} {self.h})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))',
         '(net 0 "")',
         *(self.net(n) for n in self.nets[1:]),
         *(item.footprint(self) for item in all_items),
         *self.features,
         ")",
      ]
      write(folder / (name + ".kicad_pcb"), "\n".join(board))
      clearance = 0.19 if name == "Entry48" else 0.50
      rules = {
         "min_clearance": clearance,
         "min_track_width": 0.2,
         "min_hole_clearance": 0.3,
         "min_copper_edge_clearance": 0.6,
         "min_via_annular_width": 0.2,
         "min_through_hole_diameter": 0.35,
         "min_silk_clearance": 0.15,
         "min_text_height": 0.9,
         "min_text_thickness": 0.15,
      }
      warn = dict.fromkeys(("footprint_filters_mismatch", "missing_courtyard", "npth_inside_courtyard", "pth_inside_courtyard", "footprint_type_mismatch"), "warning")
      project = {
         "meta": {"filename": name + ".kicad_pro", "version": 1},
         "board": {"design_settings": {"rules": rules, "rule_severities": warn}},
         "net_settings": {"classes": [{"name": "Default", "clearance": clearance, "track_width": 0.25, "via_diameter": 1, "via_drill": 0.45}], "meta": {"version": 3}},
      }
      write(folder / (name + ".kicad_pro"), json.dumps(project, indent=3))
      fitted = [i for i in all_items if i.kind not in ("Fix", "Tab", "TP")]
      table(folder / "BOM.csv", [["Reference", "Value", "Manufacturer", "MPN", "Footprint", "Quantity"]] + [[i.ref, i.value, i.maker, i.part, i.key, 1] for i in fitted])
      table(folder / "placement.csv", [["Reference", "Footprint", "X_mm", "Y_mm", "Side", "CCW_from_base_deg"]] + [[i.ref, i.key, i.x, i.y, "Top", i.angle] for i in fitted])
      table(folder / "contacts.csv", [["Reference", "Pin", "Net", "X_mm", "Y_mm", "Hole_mm"]] + [[i.ref, pad.number, i.nets.split()[pad.number - 1], round(i.x + pad.x, 5), round(i.y + pad.y, 5), pad.bore] for i in all_items for pad in i.pads() if pad.number])


def screws(points: list[Point]) -> list[Item]:
   """Create numbered M3 mounting holes at the requested centers."""
   return [Item(f"H{i}", "Fix", "M3 clearance", "", "", "", *pt) for i, pt in enumerate(points, 1)]


def interconnect(name: str) -> Board:
   """Select the exposed contact on the unpowered side only."""
   male = Item("J1", "XT30M", "XT30UPB-M", "AMASS", "XT30UPB-M", "RTN BUS48", 0, 0)
   female = Item("J2", "XT30F", "XT30UPB-F", "AMASS", "XT30UPB-F", "RTN BUS48", 0, 0)
   if name in ("SupplyPort", "AmpInlet"):
      dc = name == "SupplyPort"
      plug = replace(female if dc else male, ref="J1", x=21, y=12)
      mounts = screws([(4.5, 4.5), (37.5, 4.5), (4.5, 19.5), (37.5, 19.5)])
      pcb = Board(name, 42, 24, [plug, Item("W1", "Tab", "RETURN", "", "", "RTN", 9, 12), Item("W2", "Tab", "DC48", "", "", "BUS48", 33, 12), *mounts])
      for pin, x, sign, net in [(1, 9, 1, "RTN"), (2, 33, -1, "BUS48")]:
         for side in ("F", "B"):
            pcb.wire(net, 5.5, (x, 12), (x + sign * 7, 12), layer=side)
            pcb.wire(net, 3.4, (x + sign * 7, 12), plug.pin(pin), layer=side)
      pcb.legend("SOURCE F" if dc else "AMP M", 21, 4)
      pcb.legend("-    48 V    +", 21, 16.8)
      pcb.legend("01  HOLD", 21, 20.8)
      return pcb
   rack = name == "Rack48"
   w, h = (112, 26) if rack else (36, 71.65)
   mounts = screws([(5, 5), (w - 5, 5), (5, h - 5), (w - 5, h - 5)])
   a = replace(male, x=18, y=13 if rack else 12)
   b = replace(female, x=w - 18, y=13 if rack else h - 12)
   pcb = Board(name, w, h, [a, b, *mounts])
   for pin, layer, net in [(1, "B", "RTN"), (2, "F", "BUS48")]:
      x, y = a.pin(pin)
      end_x, end_y = b.pin(pin)
      if rack:
         # Each inner pad exits directly. The outer pad first moves clear
         # of the other plated hole. Wide rails overlap for low loop area.
         direction = 1 if pin == 1 else -1
         yy = y + direction * 6.5
         pcb.wire(net, 3.4, (x, y), (x, yy), layer=layer)
         pcb.wire(net, 3.4, (end_x, y), (end_x, yy), layer=layer)
         pcb.wire(net, 7.6, (x, yy), (30, yy), (34, y), layer=layer)
         pcb.wire(net, 7.6, (end_x, yy), (w - 30, yy), (w - 34, y), layer=layer)
         pcb.wire(net, 20, (34, y), (w - 34, y), layer=layer)
      else:
         pcb.wire(net, 3.4, (x, y), (x, y + 5), layer=layer)
         pcb.wire(net, 3.4, (x, end_y), (x, end_y - 5), layer=layer)
         pcb.wire(net, 7, (x, y + 5), (18, y + 10), layer=layer)
         pcb.wire(net, 7, (x, end_y - 5), (18, end_y - 10), layer=layer)
         pcb.wire(net, 15, (18, y + 10), (18, end_y - 10), layer=layer)
   for item, txt in [(a, "IN M"), (b, "OUT F")]:
      pcb.legend(txt, item.x, item.y - 5.4)
      pcb.legend("-      +", item.x, item.y + 5.4)
   pcb.legend("UNDA22  /  " + name.upper(), w / 2, h / 2 - 2, 1.1)
   pcb.legend("48 V   01   HOLD", w / 2, h / 2 + 2)
   return pcb


BRIDGES = ("SupplyPort", "AmpInlet", "Desk48", "Rack48")
