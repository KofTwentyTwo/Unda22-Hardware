"""Build the two unpowered rack-interconnect review boards. All coordinates are millimeters."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

BOARDS = Path(__file__).resolve().parents[1]
PINS = [str(pin) for pin in range(1, 21)] + ["P1", "P2", "P3", "P4"]
POWER = ["AMP_12", "AMP_RET", "PLAYER_12", "PLAYER_RET"]
CHANNELS = ["A1", "AREF", "A2", "B1", "BREF", "B2"]
NETS = ["", *POWER, *CHANNELS]
BRIDGE = "RackBridge"
FIXTURE = "DockCoupon"
HEADER = "FX23L-20P-0.5SV8"
SOCKET = "FX23L-20S-0.5SV"
LIB = "Unda22Dock"
STYLE = "(effects (font (size 1.27 1.27)))"
OFF = "(effects (font (size 1.27 1.27))(hide yes))"
LAYERS = """(layers (0 "F.Cu" signal) (31 "B.Cu" signal)
(34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)
(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")
(48 "B.Fab" user)(49 "F.Fab" user))"""
Point = tuple[float, float]


def uid(key: str) -> str:
   """Use a stable identity across the schematic, board and placement records."""
   return str(uuid5(NAMESPACE_URL, "Unda22/Rack-01/" + key))


def write(path: Path, text: str) -> None:
   """Keep the generated design reviewable across hosts."""
   path.write_text(text.strip() + "\n", encoding="utf-8", newline="\n")


def pair(x: float, y: float) -> str:
   """Preserve micron grid positions in the native files."""
   return f"{x:.5f} {y:.5f}"


def pin_map(reverse: bool) -> dict[str, str]:
   """Fan the outer pins in opposite order at the far end of the bridge."""
   mapping = dict(zip(PINS[-4:], POWER, strict=True))
   for offset, bank in ((0, "A"), (10, "B")):
      for number, line in ((1, "2" if reverse else "1"), (5, "REF"), (6, "REF"), (10, "1" if reverse else "2")):
         mapping[str(offset + number)] = bank + line
   return mapping


def signal_point(pin: int, is_header: bool) -> Point:
   """The header and receptacle pin-one rows face opposite directions in CAD."""
   x = ((pin - 1) % 10 - 4.5) * 0.5
   row = 1 if (pin <= 10) == is_header else -1
   return x, row * (3.15 if is_header else 4.75)


def power_point(pin: int, is_header: bool) -> Point:
   """Local P labels identify physical guide-post lands in the mating drawing."""
   x = -4.75 if pin in (1, 3) else 4.75
   row = 1 if (pin in (1, 2)) == is_header else -1
   return x, row * (2.375 if is_header else 4.675)


def net_record(name: str) -> str:
   """Write local sheet names only for the electrically routed contacts."""
   if name.startswith("unconnected-"):
      return f'(net {NETS.index(name)} "{name}")'
   return f'(net {NETS.index(name)} "/{name}")' if name else ""


def pad(number: str, position: Point, size: Point, drill: float, net: str) -> str:
   """Describe an SMT land, plated pin or unplated mounting clearance."""
   if drill:
      kind = "thru_hole" if number else "np_thru_hole"
      section = f'(drill {drill})(layers "*.Cu" "*.Mask")'
      shape = "circle"
   else:
      section = '(layers "F.Cu" "F.Paste" "F.Mask")'
      kind = "smd"
      shape = "rect"
   return f'(pad "{number}" {kind} {shape} (at {pair(*position)})(size {pair(*size)}){section}{net_record(net)})'


def footprint(key: str, connections: dict[str, str], ref: str, center: Point, project: str) -> str:
   """Derive each footprint from its controlled pad table, also used for the local library."""
   local = not ref
   mount = key.startswith("Hole")
   header = key == HEADER
   connector = key in (HEADER, SOCKET)
   if local:
      base = f'(footprint "{key}" (version 20240108)(generator "pcbnew")(layer "F.Cu")'
   else:
      base = f'(footprint "{LIB}:{key}" (layer "F.Cu")(uuid "{uid(project + "/fp/" + ref)}")(at {pair(*center)})(path "/{uid(project + "/" + ref)}")'
   body = [base]
   body.append(f'(property "Reference" "{ref or "REF**"}" (at 0 0)(layer "F.Fab"){OFF})')
   body.append(f'(property "Value" "{key}" (at 0 1.27)(layer "F.Fab"){OFF})')
   if connector:
      body.append("(attr through_hole)")
      width, height = (9.35, 3.8) if header else (10.5, 5.25)
      for number in range(1, 21):
         point = signal_point(number, header)
         body.append(pad(str(number), point, (0.30, 1.9 if header else 1.8), 0, connections.get(str(number), "")))
      for number in range(1, 5):
         name = f"P{number}"
         body.append(pad(name, power_point(number, header), (1.6, 1.6), 1.2, connections.get(name, "")))
      for side in (-1, 1):
         body.append(pad("", (side * ((14.9 if header else 17.2) + 2.45) / 2, 0), (2.45, 3.2), 0, ""))
      body.append(f'(fp_circle(center -3.4 {4.7 if header else -6.1})(end -3.16 {4.7 if header else -6.1})(stroke(width .16)(type solid))(fill solid)(layer "F.SilkS"))')
      court = (10.3, 4.5) if header else (11.4, 6.0)
   elif key == "RK09712200HA":
      width, height = 4.75, 4.775
      court = (5.0, 5.05)
      body.append("(attr through_hole)")
      for offset, y in ((0, -0.225), (3, -2.725)):
         for col, x in enumerate((-2.5, 0, 2.5), 1):
            n = str(offset + col)
            body.append(pad(n, (x, y), (1.8, 1.8), 1.0, connections.get(n, "")))
   elif mount:
      diameter = float(key.removeprefix("Hole"))
      width = height = diameter / 2
      court = (2.05, 2.05) if diameter == 2.4 else (2.3, 2.3)
      body.append("(attr through_hole exclude_from_pos_files exclude_from_bom)")
      body.append(pad("", (0, 0), (diameter, diameter), diameter, ""))
   else:
      width = height = 1.05
      court = (1.15, 1.15)
      body.append("(attr through_hole exclude_from_pos_files)")
      body.append(pad("1", (0, 0), (2.1, 2.1), 1.1, connections.get("1", "")))
   for layer, (dx, dy) in (("F.CrtYd", court), ("F.Fab", (width, height))):
      if layer == "F.CrtYd" and mount:
         body.append(f'(fp_circle(center 0 0)(end {dx} 0)(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd"))')
         continue
      if layer == "F.CrtYd" and key == SOCKET:
         outline = [(-11.4, -5.5), (-5.7, -5.5), (-5.7, -6), (5.7, -6), (5.7, -5.5), (11.4, -5.5), (11.4, 5.5), (5.7, 5.5), (5.7, 6), (-5.7, 6), (-5.7, 5.5), (-11.4, 5.5)]
         vertices = "".join(f"(xy {pair(*point)})" for point in outline)
         body.append(f'(fp_poly(pts {vertices})(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd"))')
         continue
      body.append(f'(fp_rect(start {pair(-dx, -dy)})(end {pair(dx, dy)})(stroke(width 0.05)(type solid))(fill none)(layer "{layer}"))')
   return "\n".join(body) + ")"


def symbol(key: str, prefix: str, pins: list[str]) -> str:
   """Give every signal, power post and fixture terminal an explicit symbol pin."""
   upper = max(2.54, 1.27 * (len(pins) + 1))
   content = [
      f'(symbol "{LIB}:{key}" (pin_names hide)(in_bom yes)(on_board yes)',
      f'(property "Reference" "{prefix}"(at 0 {upper + 5.08} 0){STYLE})',
      f'(property "Value" "{key}"(at 0 {upper + 2.54} 0){STYLE})',
      f'(symbol "{key}_1_1"(rectangle(start -6.35 {upper})(end 6.35 -{upper})(stroke(width .25)(type default))(fill(type background)))',
   ]
   for i, pin in enumerate(pins):
      content.append(f'(pin passive line(at -11.43 {upper - (i + 1) * 2.54} 0)(length 5.08)(name "~"{STYLE})(number "{pin}"{STYLE}))')
   return "\n".join(content) + "))"


def schematic_item(project: str, ref: str, key: str, pins: list[str], mapping: dict[str, str], at: Point) -> str:
   """Use identical reference paths for PCB parity and no-connect unused positions."""
   x, y = at
   upper = max(2.54, 1.27 * (len(pins) + 1))
   content = [
      f'(symbol(lib_id "{LIB}:{key}")(at {pair(x, y)} 0)(unit 1)(exclude_from_sim no)(in_bom {"yes" if not key.startswith("Hole") else "no"})(on_board yes)(dnp no)(uuid "{uid(project + "/" + ref)}")',
      f'(property "Reference" "{ref}"(at {pair(x, y - upper - 5.08)} 0){STYLE})',
      f'(property "Value" "{key}"(at {pair(x, y - upper - 2.54)} 0){STYLE})',
      f'(property "Footprint" "{LIB}:{key}"(at {pair(x, y)} 0){OFF})',
      f'(instances(project "{project}"(path "/{uid(project)}"(reference "{ref}")(unit 1)))))',
   ]
   for i, pin in enumerate(pins):
      point = x - 11.43, y - upper + (i + 1) * 2.54
      identity = uid(project + "/" + ref + "/" + pin)
      if not mapping.get(pin):
         content.append(f'(no_connect(at {pair(*point)})(uuid "{identity}"))')
         continue
      end = point[0] - 7.62, point[1]
      content.append(f'(wire(pts(xy {pair(*point)})(xy {pair(*end)}))(stroke(width 0)(type default))(uuid "{identity}"))')
      content.append(f'(label "{mapping[pin]}"(at {pair(*end)} 180)(effects(font(size 1.27 1.27))(justify right bottom))(uuid "{uid(identity)}"))')
   return "\n".join(content)


def text(value: str, x: float, y: float, size: float = 1) -> str:
   """Mark the actual/revisioned test article on the assembly side."""
   return f'(gr_text "{value}" (at {pair(x, y)})(layer "F.SilkS")(effects(font(size {size} {size})(thickness .15))))'


def route(name: str, layer: str, width: float, points: list[Point]) -> list[str]:
   """Emit straight track sections with no implicit connections or shared returns."""
   return [f'(segment(start {pair(*a)})(end {pair(*b)})(width {width})(layer "{layer}.Cu")(net {NETS.index(name)}))' for a, b in zip(points[:-1], points[1:], strict=True) if a != b]


def bridge_tracks() -> list[str]:
   """Route two independent DC pairs underneath the two stereo lanes."""
   tracks: list[str] = []
   for index, name in enumerate(POWER, 1):
      px, py = power_point(index, True)
      lane = (4.45 if px < 0 else 0.725) * (1 if py > 0 else -1)
      tracks += route(name, "B", 1.6 if px < 0 else 1.2, [(15 + px, 10 + py), (15 + px, 10 + lane), (235 + px, 10 + lane), (235 + px, 10 + py)])
   for offset, sign, bank in ((0, 1, "A"), (10, -1, "B")):
      for number, lane, line in ((1, 5.0, "1"), (5, 4.50, "REF"), (10, 3.75, "2")):
         x, y = signal_point(number + offset, True)
         tracks += route(bank + line, "F", 0.25, [(15 + x, 10 + y), (15 + x, 10 + sign * lane), (235 - x, 10 + sign * lane), (235 - x, 10 + y)])
      for center in (15, 235):
         tracks += route(bank + "REF", "F", 0.25, [(center - 0.25, 10 + sign * 3.15), (center + 0.25, 10 + sign * 3.15)])
   return tracks


def save_design(project: str, board: list[str], items: list[str], types: dict[str, tuple[str, list[str]]]) -> None:
   """Keep the local library, board and connections in one project."""
   directory = BOARDS / project
   library = directory / f"{LIB}.pretty"
   library.mkdir(parents=True, exist_ok=True)
   symbols = []
   for part, (prefix, pins) in types.items():
      symbols.append(symbol(part, prefix, pins))
      write(library / f"{part}.kicad_mod", footprint(part, {}, "", (0, 0), project))
   schematic = f'(kicad_sch(version 20231120)(generator "eeschema")(uuid "{uid(project)}")(paper "A4")(title_block(title "Unda22 / {project}")(rev "01")(comment 1 "Unpowered first article - wiring and fit verification only"))'
   schematic += "\n(lib_symbols " + "\n".join(symbols) + ")\n" + "\n".join(items) + '\n(sheet_instances(path "/"(page "1"))))'
   write(directory / f"{project}.kicad_sch", schematic)
   write(directory / f"{project}.kicad_pcb", "\n".join(board) + ")")
   write(directory / f"{LIB}.kicad_sym", '(kicad_symbol_lib(version 20231120)(generator "kicad_symbol_editor")\n' + "\n".join(symbols).replace(f'symbol "{LIB}:', 'symbol "') + ")")
   for kind, suffix in (("fp", "pretty"), ("sym", "kicad_sym")):
      write(directory / f"{kind}-lib-table", f'({kind}_lib_table(version 7)(lib(name "{LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{LIB}.{suffix}")(options "")(descr "Fixture library")))')
   project_file = {
      "meta": {"filename": project + ".kicad_pro", "version": 1},
      "board": {
         "design_settings": {
            "rules": {"min_clearance": 0.18, "min_track_width": 0.20, "min_hole_clearance": 0.25, "min_copper_edge_clearance": 0.45, "min_via_annular_width": 0.15, "min_through_hole_diameter": 0.3},
            "rule_severities": {"missing_courtyard": "warning", "npth_inside_courtyard": "warning", "pth_inside_courtyard": "warning", "footprint_type_mismatch": "warning"},
         }
      },
      "net_settings": {"classes": [{"name": "Default", "clearance": 0.18, "track_width": 0.25, "via_diameter": 0.84, "via_drill": 0.4}], "meta": {"version": 3}},
   }
   write(directory / f"{project}.kicad_pro", json.dumps(project_file, indent=3))


def generate(project: str) -> None:
   """Regenerate the native project, local libraries and variant records for one assembly."""
   directory = BOARDS / project
   library = directory / f"{LIB}.pretty"
   library.mkdir(parents=True, exist_ok=True)
   bridge = project == BRIDGE
   key = HEADER if bridge else SOCKET
   width, height = (250.0, 20.0) if bridge else (56.6, 23.0)
   board = [
      f'(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.6))(paper "A4")(title_block(title "Unda22 {project}")(rev "01")(comment 1 "FIT / COLD TEST ONLY"))',
      LAYERS,
      '(setup (pad_to_mask_clearance 0)(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))(layer "F.Cu"(type "copper")(thickness 0.035))(layer "dielectric 1"(type "core")(thickness 1.51)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))(layer "B.Cu"(type "copper")(thickness 0.035))(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))(copper_finish "ENIG")(dielectric_constraints no)))',
      f'(gr_rect(start 0 0)(end {pair(width, height)})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))',
   ]
   del NETS[11:]
   board += [f'(net {i} "{"/" if name else ""}{name}")' for i, name in enumerate(NETS)]
   types: dict[str, tuple[str, list[str]]] = {key: ("J", PINS), "Hole2.4": ("H", [])}
   items: list[str] = []
   centers = [15.0, 235.0] if bridge else [28.3]
   placements = ["Reference,Part,Side,X_mm,Y_mm,Rotation_deg"]
   contact_rows = ["Reference,Contact,Net,Land_X_mm,Land_Y_mm"]
   holes: list[tuple[float, float, str]] = []
   for index, cx in enumerate(centers):
      cy = height / 2
      ref = f"J{index + 1}"
      mapping = pin_map(index == 1)
      populated = mapping.copy()
      for pin in PINS:
         if pin not in populated:
            unused = f"unconnected-({ref}-Pad{pin})"
            NETS.append(unused)
            populated[pin] = unused
            board.append(net_record(unused))
      board.append(footprint(key, populated, ref, (cx, cy), project))
      items.append(schematic_item(project, ref, key, PINS, mapping, (76.2 + index * 101.6, 88.9)))
      placements.append(f"{ref},{key},Top,{cx},{cy},0")
      for pin in PINS:
         x, y = power_point(int(pin[1:]), bridge) if pin.startswith("P") else signal_point(int(pin), bridge)
         contact_rows.append(f"{ref},{pin},{mapping.get(pin, 'NC')},{cx + x:.3f},{cy + y:.3f}")
      for side in (-1, 1):
         holes.append((cx + side * 7.5, cy + side * (-7.6 if bridge else 7.6), "Hole2.4"))
   if bridge:
      board.extend(bridge_tracks())
      board += [text("UNDA22    /    RB-01    /    COLD TEST ONLY", 125, 2.5, 1.4), text("J1", 3, 10), text("J2", 247, 10), text("220 mm    /    HOST FACES THIS SIDE", 125, 17.5)]
   else:
      types.update({"Wire": ("W", ["1"]), "Hole2.85": ("H", [])})
      board += [text("DC-01", 5.8, 11.5), text("COLD", 50.8, 11.5)]
      for side in (-1, 1):
         for row in (-1, 1):
            holes.append((28.3 + 26 * side, 11.5 + 8.5 * row, "Hole2.85"))
      for index, name in enumerate([*POWER, *CHANNELS], 1):
         ref = f"W{index}"
         if index <= 4:
            x, y = power_point(index, False)
            dx, dy = 17 if x > 0 else -17, y
            # Keep both diagonals outside the M2 head envelope, including registration allowance.
            direction = 1 if x > 0 else -1
            inner = 11.5 + (3.175 if y > 0 else -3.175)
            board.extend(route(name, "B", 1.6, [(28.3 + x, 11.5 + y), (28.3 + x + 1.5 * direction, inner), (28.3 + dx - 1.5 * direction, inner), (28.3 + dx, 11.5 + dy)]))
            board.append(text(name, 28.3 + dx, 11.5 + dy + (2.6 if dy > 0 else -2.6), 0.85))
         else:
            pos = (index - 5) % 3
            sign = -1 if index <= 7 else 1
            dx, dy = (pos - 1) * 3.1, sign * 9
            pin = (1, 5, 10)[pos] + (10 if sign > 0 else 0)
            x, y = signal_point(pin, False)
            board.extend(route(name, "F", 0.25, [(28.3 + x, 11.5 + y), (28.3 + x, 11.5 + sign * 6.25), (28.3 + dx, 11.5 + sign * (6.25 + abs(dx - x))), (28.3 + dx, 11.5 + dy)]))
            if pos == 1:
               board.extend(route(name, "F", 0.25, [(28.05, 11.5 + y), (28.55, 11.5 + y)]))
         center = (28.3 + dx, 11.5 + dy)
         board.append(footprint("Wire", {"1": name}, ref, center, project))
         items.append(schematic_item(project, ref, "Wire", ["1"], {"1": name}, (147.32 + (index - 1) // 5 * 55.88, 49.53 + (index - 1) % 5 * 24.13)))
         contact_rows.append(f"{ref},1,{name},{center[0]:.3f},{center[1]:.3f}")
      board += [text("A1  R  A2", 28.3, 5.10, 0.80), text("B1  R  B2", 28.3, 17.90, 0.80)]
   for index, (x, y, kind) in enumerate(holes, 1):
      ref = f"H{index}"
      board.append(footprint(kind, {}, ref, (x, y), project))
      items.append(schematic_item(project, ref, kind, [], {}, (49.53 + (index - 1) * 30.48, 162.56)))
   save_design(project, board, items, types)
   write(directory / "placement.csv", "\n".join(placements))
   write(directory / "contacts.csv", "\n".join(contact_rows))
   order = "2001-5" if bridge else "2301-9"
   write(directory / "BOM.csv", f"Reference,Quantity,Manufacturer,MPN,HRS_number,Mounting,Drawing\n{'J1 J2' if bridge else 'J1'},{len(centers)},Hirose,{key},CL0573-{order}-00,Top SMT and four plated power leads,https://www.hirose.com/en/product/p/CL0573-{order}-00")


def level_card() -> None:
   """Support the two pot gangs on a solderable substrate, with a laced six-wire exit."""
   project = "LevelCard"
   part = "RK09712200HA"
   width, height = 18.5, 18.5
   directory = BOARDS / project
   pins = ["1", "2", "3", "4", "5", "6"]
   harness = ["LINE_L", "WIP_L", "LOW_L", "LOW_R", "WIP_R", "LINE_R"]
   NETS[:] = ["", *harness]
   netmap = dict(zip(pins, [harness[i] for i in (2, 1, 0, 3, 4, 5)], strict=True))
   board = [
      f'(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.6))(paper "A4")(title_block(title "Unda22 {project}")(rev "01")(comment 1 "FIT / COLD TEST ONLY"))',
      LAYERS,
      '(setup (pad_to_mask_clearance 0)(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))(layer "F.Mask"(type "Top Solder Mask")(thickness 0.01))(layer "F.Cu"(type "copper")(thickness 0.035))(layer "dielectric 1"(type "core")(thickness 1.51)(material "FR4")(epsilon_r 4.5)(loss_tangent 0.02))(layer "B.Cu"(type "copper")(thickness 0.035))(layer "B.Mask"(type "Bottom Solder Mask")(thickness 0.01))(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))(copper_finish "ENIG")(dielectric_constraints no)))',
      f'(gr_rect(start 0 0)(end {pair(width, height)})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))',
   ]
   board.extend(f'(net {i} "{"/" if name else ""}{name}")' for i, name in enumerate(NETS))
   board.append(footprint(part, netmap, "RV1", (9.25, 14.225), project))
   items = [schematic_item(project, "RV1", part, pins, netmap, (76.2, 88.9))]
   traces = [
      [(11.75, 14), (14.15, 11.6), (14.15, 5.55), (15.5, 4.2), (15.5, 2.2)],
      [(9.25, 14), (8, 12.75), (8, 2.2)],
      [(6.75, 14), (4.35, 11.6), (4.35, 5.55), (3, 4.2), (3, 2.2)],
      [(6.75, 11.5), (6.75, 5.55), (5.5, 4.3), (5.5, 2.2)],
      [(9.25, 11.5), (9.25, 5.55), (10.5, 4.3), (10.5, 2.2)],
      [(11.75, 11.5), (11.75, 5.55), (13, 4.3), (13, 2.2)],
   ]
   wires = ["J4,Wire,Net,Pot_pin,Pad_X_mm,Pad_Y_mm"]
   for i, (name, points) in enumerate(zip(harness, traces, strict=True), 1):
      ref = f"W{i}"
      board.extend(route(name, "F" if i <= 3 else "B", 0.25, points))
      board.append(footprint("Wire", {"1": name}, ref, points[-1], project))
      board.append(text(str(i), points[-1][0], 4.7, 0.9))
      items.append(schematic_item(project, ref, "Wire", ["1"], {"1": name}, (144.78, 40.64 + 20.32 * (i - 1))))
      pot = next(key for key, val in netmap.items() if val == name)
      wires.append(f"{i},{ref},{name},{pot},{points[-1][0]},2.2")
   for i, x in enumerate((1.8, 16.7), 1):
      ref = f"H{i}"
      board.append(footprint("Hole1.7", {}, ref, (x, 7.5), project))
      items.append(schematic_item(project, ref, "Hole1.7", [], {}, (45.72 + i * 30.48, 162.56)))
   board += [text("LEVEL 01", 9.25, 7.3), text("1", 5.6, 15.8), text("RV1", 9.25, 16.9)]
   save_design(project, board, items, {part: ("RV", pins), "Wire": ("W", ["1"]), "Hole1.7": ("H", [])})
   write(directory / "placement.csv", f"Reference,Part,Side,X_mm,Y_mm,Rotation_deg,Assembly\nRV1,{part},Top,9.25,14.225,0,manual")
   write(directory / "BOM.csv", f"Reference,Quantity,Manufacturer,MPN,Assembly,Drawing\nRV1,1,Alps Alpine,{part},manual,https://tech.alpsalpine.com/e/products/detail/RK09712200HA/")
   write(directory / "contacts.csv", "\n".join(wires))


if __name__ == "__main__":
   generate(BRIDGE)
   generate(FIXTURE)
   level_card()
