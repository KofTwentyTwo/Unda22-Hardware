"""Regenerate the two-row unpowered desk fixture with the BENCH-01 FX23L library."""

import json
from pathlib import Path

from interconnect import generate as lib

ROOT = Path(__file__).resolve().parents[3]
KIT = Path(__file__).resolve().parents[1]
PROJECT = "DeskBridge"
BOARD = KIT / PROJECT
WIDTH = 32.0
PITCH = json.loads((ROOT / "design/industrial/dock.json").read_bytes())["deskStep"]
HEIGHT = PITCH + 20
X = WIDTH / 2
TOP = 10.0
BOTTOM = TOP + PITCH
CENTERS = {"J1": (X, BOTTOM), "J2": (X, TOP)}
MARKS = [(2.5, 2.5), (29.5, 2.5), (2.5, HEIGHT - 2.5)]


def board_header() -> list[str]:
   """Use the reviewed rack material specification with the desk profile."""
   return [
      f'(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.6))(paper "A4")(title_block(title "Unda22 {PROJECT}")(rev "01")(comment 1 "UNPOWERED DESK FIXTURE"))',
      lib.LAYERS,
      '(setup (pad_to_mask_clearance 0)(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))'
      '(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))(layer "F.Cu"(type "copper")(thickness 0.035))'
      '(layer "dielectric 1"(type "core")(thickness 1.51)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))'
      '(layer "B.Cu"(type "copper")(thickness 0.035))(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))'
      '(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))(copper_finish "ENIG")(dielectric_constraints no)))',
      f'(gr_rect(start 0 0)(end {lib.pair(WIDTH, HEIGHT)})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))',
   ]


def signals() -> list[str]:
   """Fan through the throat between the signal row and first post, without vias."""
   traces = []
   for sign, bank in ((1, "A"), (-1, "B")):
      for i, (pad, lane, line) in enumerate(((-2.25, -3.59, "1"), (-0.25, -3.16, "REF"), (2.25, -2.73, "2"))):
         # A and B use opposite sides. Rotate B by 180 degrees around board center.
         name = bank + ({"1": "2", "REF": "REF", "2": "1"}[line] if sign < 0 else line)
         start = TOP + 4.85 + 0.65 * i
         row = BOTTOM + (1 - i) * 0.70
         bend = 23.5 + i * 0.6
         spread = (2 - i) * 0.60
         pts = [
            (pad, TOP + 3.15),
            (pad, start),
            (lane, start + pad - lane),
            (lane, bend),
            (lane - spread, bend + spread),
            (lane - spread, HEIGHT - bend - spread),
            (lane, HEIGHT - bend),
            (lane, row - 0.35),
            (lane + 0.35, row),
            (pad - 0.35, row),
            (pad, row + 0.35),
            (pad, BOTTOM + 3.15),
         ]
         traces.extend(lib.route(name, "F", 0.22, [(X + sign * x, y if sign > 0 else HEIGHT - y) for x, y in pts]))
      for cy in (TOP, BOTTOM):
         y = cy + sign * 3.15
         traces.extend(lib.route(bank + "REF", "F", 0.25, [(X - 0.25, y), (X + 0.25, y)]))
   return traces


def posts() -> list[str]:
   """Keep all four post paths isolated on the back layer."""
   tracks = []
   for side, amp, player in ((-1, "AMP_12", "PLAYER_12"), (1, "AMP_RET", "PLAYER_RET")):
      inner = [(4.75, TOP + 2.375), (2, TOP + 5.125), (2, BOTTOM - 0.375), (4.75, BOTTOM + 2.375)]
      outer = [(4.75, TOP - 2.375), (6.75, TOP - 0.375), (6.75, TOP + 3.25), (4.1, TOP + 5.9), (4.1, BOTTOM - 3.025), (4.75, BOTTOM - 2.375)]
      for name, path in ((amp, inner), (player, outer)):
         tracks.extend(lib.route(name, "B", 1.6, [(X + side * x, y) for x, y in path]))
   return tracks


def legends() -> list[str]:
   """Distinguish installed orientation from component-side assembly orientation."""
   lines = [lib.text("UNDA22", X, 28.5, 1.6), lib.text("DB-01", X, 32.0, 1.2), lib.text("COLD ONLY", X, 35), lib.text("47.65 mm", X, 38)]
   for ref, (_, cy) in CENTERS.items():
      lines.append(lib.text(ref, 3.0, cy))
      lines.append(lib.text("UPPER" if ref == "J1" else "LOWER", X, cy + (7 if ref == "J1" else -7)))
   for label, y in (("J1   TOP", BOTTOM), ("J2   BASE", TOP), ("UNDA22   DB-01", HEIGHT / 2 - 1.75), ("NO POWER", HEIGHT / 2 + 1.75)):
      lines.append(f'(gr_text "{label}" (at {lib.pair(X, y)} 180)(layer "B.SilkS")(effects(font(size 1 1)(thickness .15))(justify mirror)))')
   return lines


def fiducial(index: int = 0, position: lib.Point = (0, 0)) -> str:
   """Define an asymmetric set of copper targets, open mask and no paste."""
   key = "Optical_1mm"
   top = f'(footprint "{lib.LIB}:{key}" (layer "F.Cu")(uuid "{lib.uid(PROJECT + "/F" + str(index))}")(at {lib.pair(*position)})' if index else f'(footprint "{key}" (version 20240108)(generator "pcbnew")(layer "F.Cu")'
   return (
      top
      + f'(property "Reference" "FID{index}" (at 0 0)(layer "F.Fab"){lib.OFF})'
      + f'(property "Value" "{key}" (at 0 1.27)(layer "F.Fab"){lib.OFF})'
      + "(attr smd board_only exclude_from_pos_files exclude_from_bom)"
      + '(fp_circle(center 0 0)(end 1.5 0)(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd"))'
      + '(pad "" smd circle(at 0 0)(size 1 1)(layers "F.Cu" "F.Mask")(solder_mask_margin 0.5)(clearance 0.6)))'
   )


def generate() -> None:
   """Write one self-contained project and explicit supplier coordinates."""
   lib.BOARDS = KIT
   lib.NETS[:] = ["", *lib.POWER, *lib.CHANNELS]
   board = board_header()
   board.extend(f'(net {i} "{"/" if name else ""}{name}")' for i, name in enumerate(lib.NETS))
   mapping = lib.pin_map(False)
   items = []
   contacts = ["Reference,Contact,Net,Land_X_mm,Land_Y_mm"]
   placements = ["Reference,Part,Side,X_mm,Y_mm,Rotation_deg"]
   symbols = {lib.HEADER: ("J", lib.PINS), "Hole2.4": ("H", [])}
   for i, (ref, center) in enumerate(CENTERS.items()):
      populated = mapping.copy()
      for pin in lib.PINS:
         if pin not in populated:
            net = f"unconnected-({ref}-Pad{pin})"
            lib.NETS.append(net)
            populated[pin] = net
            board.append(lib.net_record(net))
         x, y = lib.power_point(int(pin[1:]), True) if pin.startswith("P") else lib.signal_point(int(pin), True)
         contacts.append(f"{ref},{pin},{mapping.get(pin, 'NC')},{X + x:.3f},{center[1] + y:.3f}")
      board.append(lib.footprint(lib.HEADER, populated, ref, center, PROJECT))
      items.append(lib.schematic_item(PROJECT, ref, lib.HEADER, lib.PINS, mapping, (76.2 + i * 101.6, 88.9)))
      placements.append(f"{ref},{lib.HEADER},Top,{X},{center[1]},0")
      for side in (-1, 1):
         number = 2 * i + (1 if side < 0 else 2)
         hole = f"H{number}"
         board.append(lib.footprint("Hole2.4", {}, hole, (X + side * 7.5, center[1] - side * 7.6), PROJECT))
         items.append(lib.schematic_item(PROJECT, hole, "Hole2.4", [], {}, (45.72 + number * 38.1, 157.48)))
   board.extend(signals() + posts() + legends())
   board.extend(fiducial(i, point) for i, point in enumerate(MARKS, 1))
   lib.save_design(PROJECT, board, items, symbols)
   lib.write(BOARD / f"{lib.LIB}.pretty/Optical_1mm.kicad_mod", fiducial())
   lib.write(BOARD / "placement.csv", "\n".join(placements))
   lib.write(BOARD / "contacts.csv", "\n".join(contacts))
   lib.write(BOARD / "BOM.csv", f"Reference,Quantity,Manufacturer,MPN,HRS_number,Mounting,Drawing\nJ1 J2,2,Hirose,{lib.HEADER},CL0573-2001-5-00,Top SMT and four plated power leads,https://www.hirose.com/en/product/p/CL0573-2001-5-00")


if __name__ == "__main__":
   generate()
