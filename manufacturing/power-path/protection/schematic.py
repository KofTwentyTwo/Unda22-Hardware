"""Build the original P1 schematic and local symbol library with Python 3.12+.

SPDX-License-Identifier: MIT
Hardware generated from this file is CERN-OHL-P-2.0.
"""

import csv
import sys
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

BASE = Path(__file__).resolve().parent
TITLE = "AmpGuard"
LIB = "Guard"
TABLE = '(sym_lib_table\n  (lib (name "Guard")(type "KiCad")(uri "$' + '{KIPRJMOD}/Guard.kicad_sym")(options "")(descr "Unda22 P1"))\n)\n'

# Pin numbers follow list order. Hyphens mark deliberate no-connects.
# X1 and X2 are boundary nodes, not an additional pair of connectors.
NETS = {
   "X1": "J7_IN RTN",
   "R1": "J7_IN KP KM RAW",
   "Q1": "RAW RAW RAW DG MID MID MID MID",
   "Q2": "PROT PROT PROT HG MID MID MID MID",
   "X2": "PROT RTN",
   "U1": "DG RAW - EN KILL EN EN - RTN - RTN - RTN HG PROT MID - - MID CSP - MID PUMP MID -",
   "U2": "V5 - LIMIT RTN V5 FAULT_N KM KP",
   "U3": "BIAS - RTN RTN V5",
   "U4": "ARM_OK V5 KEY_CLK V5 - KILL RTN - ARM_OK V5 BOOT KEY_CLK SAFE_N V5",
   "U5": "POR_N RTN V5 CT AUX_MON V5",
   "U6": "FAULT_N RTN UV_MON OV_MON V5 FAULT_N",
   "U7": "POR_N FAULT_N SAFE_N POR_N POR_N EN_SRC RTN KEY_BUF KEY_N KEY_N KEY_CLK KEY_DELAY KEY_DELAY V5",
   "D1": "PRE - BIAS",
   "D2": "RAW RTN",
   "D3": "RTN PROT RTN",
   "S1": "RTN SW",
   "R2": "LIMIT RTN",
   "R3": "HG SLEW",
   "R4": "RAW PRE",
   "R5": "V5 RTN",
   "R6": "V5 AUX_MON",
   "R7": "AUX_MON RTN",
   "R8": "RAW UV_MON",
   "R9": "UV_MON RTN",
   "R10": "RAW OV_MON",
   "R11": "OV_MON RTN",
   "R12": "V5 FAULT_N",
   "R13": "EN_SRC EN",
   "R14": "EN RTN",
   "R15": "SW KEY_N",
   "R16": "KEY_N V5",
   "R17": "PROT RTN",
   "R18": "V5 POR_N",
   "R19": "V5 KILL",
   "R20": "V5 CT",
   "R21": "POR_N BOOT",
   "R22": "KEY_BUF KEY_DELAY",
   "R23": "MID CSP",
   "C1": "RAW RTN",
   "C2": "MID RTN",
   "C3": "PUMP MID",
   "C4": "SLEW RTN",
   "C5": "BIAS RTN",
   "C6": "BIAS RTN",
   "C7": "V5 RTN",
   "C8": "V5 RTN",
   "C9": "V5 RTN",
   "C10": "V5 RTN",
   "C11": "V5 RTN",
   "C12": "KEY_N RTN",
   "C13": "PROT RTN",
   "C14": "PROT RTN",
   "C15": "PROT RTN",
   "C16": "PROT RTN",
   "C17": "BOOT RTN",
   "C18": "KEY_DELAY RTN",
   "C19": "V5 RTN",
}
# A '>' prefix means output, '~' means open drain and '*' means supply input.
PINS = {
   "Port": "1+ 2-",
   "Feed": "1+ 2-",
   "Shunt": "I+ V+ V- I-",
   "NFET": "S S S G D D D D",
   "U1": ">DGATE A SW UVLO OV EN SLEEP NC TMR >IMON ILIM ~FLT *GND >HGATE OUT SLEEP_OV NC ISCP CS- CS+ NC VS >CAP C EP",
   "U2": "*VS >OUT LIMIT *GND RESET ~ALERT_N IN- IN+",
   "U3": "IN NC *GND *GND >OUT",
   "U4": "CLR1_N D1 CLK1 PRE1_N >Q1 >Q1_N *GND >Q2_N >Q2 PRE2_N CLK2 D2 CLR2_N *VCC",
   "U5": "~RST_N *GND MR_N CT SENSE *VDD",
   "U6": "~OUTA *GND INA+ INB- *VDD ~OUTB",
   "U7": "1A 1B >1Y 2A 2B >2Y *GND >3Y 3A 3B >4Y 4A 4B *VCC",
   "D1": "A NC K",
   "D2": "K A",
   "D3": "A1 K A2",
   "R": "_ _",
   "C": "_ _",
   "S": "_ _",
}
# Native pin types for special cases, including the passive supply return boundary.
TYPES = {
   ("Feed", 1): "power_out",
   ("Feed", 2): "power_out",
   **{("U1", i): "no_connect" for i in (8, 17, 21, 25)},
   ("D1", 2): "no_connect",
   ("U3", 2): "no_connect",
   ("U3", 5): "power_out",
}
FIELDS = {"X1": "J7 side", "X2": "Amp side"}


def uid(name: str) -> str:
   """Derive portable drawing IDs from semantic references."""
   return str(uuid5(NAMESPACE_URL, "urn:unda22:amp-guard:p1:" + name))


def mm(n: float) -> str:
   """Use the 50 mil schematic grid."""
   return str(round(n * 1.27, 4))


def at(x: float, y: float, a: int = 0) -> str:
   """Return KiCad location and rotation."""
   return f"(at {mm(x)} {mm(y)} {a})"


def font(h: float = 1.27, justify: str = "") -> str:
   """Describe lettering and alignment."""
   return f"(effects (font (size {h} {h})) " + (f"(justify {justify})" if justify else "") + ")"


def props(ref: str, kind: str, row: dict[str, str], x: int, y: int) -> str:
   """Keep the orderable part and datasheet with each component."""
   pos = y - 24 if kind == "U1" else y - ((len(PINS[kind].split()) + 1) // 2 - 1) * 2 - 6
   values = {"Reference": ref, "Value": row.get("Value", kind), "Footprint": "", "Datasheet": row.get("Source", ""), "MPN": row.get("MPN", "")}
   return "\n".join(f'(property "{k}" "{v}" {at(x, pos + 2 * i)} {font(1.45)} ' + ("(hide yes)" if i > 1 else "") + ")" for i, (k, v) in enumerate(values.items()))


def kind_of(ref: str) -> str:
   """Share identical symbol definitions."""
   return {"X": "Feed" if ref == "X1" else "Port", "Q": "NFET", "R": "Shunt" if ref == "R1" else "R", "C": "C", "S": "S"}.get(ref[0], ref)


def contacts(kind: str) -> list[tuple[int, str, int, int]]:
   """Place multi-pin packages in counterclockwise top-view order."""
   names = PINS[kind].split()
   half = (len(names) + 1) // 2
   extent = 6 if kind in ("R", "C", "S") else 12
   return [(i + 1, name, -extent if i < half else extent, (2 * min(i, 2 * half - i - 1) - half + 1) * (3 if kind == "U1" else 4) // 2) for i, name in enumerate(names)]


def symbol(kind: str) -> str:
   """Generate a pin block or passive drawing from the original pin tables."""
   simple = kind in ("R", "C", "S")
   frame = "(stroke (width 0.254)(type default))(fill (type none))"
   h = mm(19.5 if kind == "U1" else 2 * ((len(PINS[kind].split()) + 1) // 2))
   body = f"(rectangle (start -10.16 {h})(end 10.16 -{h}) {frame})"
   if kind == "R":
      body = f"(rectangle (start -3.81 1.27)(end 3.81 -1.27) {frame})"
   if kind == "C":
      body = "".join(f"(polyline (pts (xy {x} 2.54)(xy {x} -2.54)){frame})" for x in ("-0.635", "0.635"))
   if kind == "S":
      body = f"(polyline (pts (xy -3.81 0)(xy 3.81 2.54)){frame})"
   for number, raw, x, y in contacts(kind):
      base = "input" if kind.startswith("U") else "passive"
      default = {">": "output", "~": "open_collector", "*": "power_in"}.get(raw[0], base)
      ptype = TYPES.get((kind, number), default)
      name = "~" if simple else raw.lstrip("~>*")
      length = 5.5 if kind == "C" else 3 if simple else 4
      body += f'\n(pin {ptype} line {at(x, -y, 0 if x < 0 else 180)} (length {mm(length)}) (name "{name}" {font()}) (number "{number}" {font(1.1)}))'
   ref = {"Shunt": "R", "Port": "X", "Feed": "X", "NFET": "Q"}.get(kind, kind[0])
   return f'''(symbol "{kind}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
{props(ref, kind, {}, 0, 0)}
(symbol "{kind}_1_1" {body}))'''


def read_bom() -> dict[str, dict[str, str]]:
   """Reject missing or duplicate items before drawing."""
   items = {ref: {"Value": name} for ref, name in FIELDS.items()}
   with (BASE / "BOM.csv").open(encoding="utf8", newline="") as stream:
      for row in csv.DictReader(stream):
         refs = row["Refs"].split()
         if len(refs) != int(row["Quantity"]) or not row["MPN"] or not row["Source"].startswith("https://"):
            raise ValueError(row["Refs"])
         for ref in refs:
            if ref in items:
               raise ValueError(f"Duplicate {ref}")
            items[ref] = row
   if items.keys() != NETS.keys():
      raise ValueError(items.keys() ^ NETS.keys())
   return items


def design() -> dict[str, str]:  # noqa: PLR0915 - one ordered drawing
   """Lay out the single-sheet schematic, assigning every pin exactly once."""
   items = read_bom()
   root = uid("sheet")
   footer = 200
   drawn = set()
   parts = []

   def note(s: str, x: int, y: int, height: float = 1.45) -> None:
      parts.append(f'(text "{s}" (exclude_from_sim no) {at(x, y)} {font(height, "left")} (uuid "{uid(s)}"))')

   def rule(y: int) -> None:
      end = 285 if y == footer else 398.78
      parts.append(f'(polyline (pts (xy 20.32 {mm(y)}) (xy {end} {mm(y)})) (stroke (width 0.35)(type default))(fill (type none))(uuid "{uid("rule" + str(y))}"))')

   def place(ref: str, x: int, y: int) -> None:
      if ref in drawn:
         raise ValueError(ref)
      drawn.add(ref)
      kind = kind_of(ref)
      boundary = "no" if ref in FIELDS else "yes"
      pins = []
      for (n, _, dx, dy), net in zip(contacts(kind), NETS[ref].split(), strict=True):
         key = f"{ref}.{n}"
         pins.append(f'(pin "{n}" (uuid "{uid(key)}"))')
         px, py = x + dx, y + dy
         if net == "-":
            parts.append(f'(no_connect (at {mm(px)} {mm(py)}) (uuid "{uid(key + "nc")}"))')
            continue
         end = px + (-10 if dx < 0 else 10)
         parts.append(f'(wire (pts (xy {mm(px)} {mm(py)})(xy {mm(end)} {mm(py)})) (stroke (width 0)(type default))(uuid "{uid(key + "wire")}"))')
         orient = 0 if dx < 0 else 180
         align = "left bottom" if dx < 0 else "right bottom"
         parts.append(f'(label "{net}" {at(end, py, orient)} {font(1.3, align)} (uuid "{uid(key + "label")}"))')
      parts.append(f'''(symbol (lib_id "Guard:{kind}") {at(x, y)} (unit 1)
(exclude_from_sim no)(in_bom {boundary})(on_board {boundary})(dnp no)(uuid "{uid(ref)}")
{props(ref, kind, items[ref], x, y)}
{" ".join(pins)}
(instances (project "{TITLE}" (path "/{root}" (reference "{ref}")(unit 1)))))''')

   note("UNDA22    /    AMP   •   J7 PROTECTION", 16, 15, 2.6)
   note("P1.1    /      1.60 A TOTAL      /      DC ONLY      /      HOLD", 205, 15, 1.9)
   rule(19)
   note("01     HIGH SIDE     /     Q1 and Q2 share their drains.   Kelvin pairs KP and KM carry sense current only.", 16, 24, 1.7)
   columns = (42, 103, 164, 225, 286)
   for ref, x in zip(("X1", "R1", "Q1", "Q2", "X2"), columns, strict=True):
      place(ref, x, 41)
   note("X1 and X2 denote internal circuit boundaries.   Keep a dedicated return.   No live mating or additional source.", 16, 52)
   rule(56)
   columns = (40, 90, 140, 190, 240, 290)
   for i, head in enumerate(("02   GATE CONTROL", "03   CURRENT TRIP", "04   BIAS", "05   MANUAL ARM", "06   SUPERVISION", "07   INTERLOCK")):
      note(head, columns[i] - 22, 59, 1.7)
   for ref, x in zip(("U1", "U2", "U3", "U4", "U6", "U7"), columns, strict=True):
      place(ref, x, 86)
   groups = ("C1 C2 C3 R3 C4 R23 R17", "R2 C8 R12 R13 R14 D2 D3", "R4 D1 C5 C6 C7 R5 C13 C14", "C9 S1 R15 R16 C12 R19 C15 C16", "U5 R6 R7 C10 R8 R9 R10 R11", "C11 C19 R18 R20 R21 C17 R22 C18")
   for x, refs in zip(columns, groups, strict=True):
      for i, ref in enumerate(refs.split()):
         place(ref, x, 109 if ref == "U5" else 113 + i * 12 - i // 3)
   rule(footer)
   note("U2 and U6 lock out U4 via SAFE_N.   S1 is a local fixture control.   KILL high forces OV shutdown.", 16, 205)
   note("Keep U1 exposed pad isolated.    R17 can discharge only connected capacitance.", 16, 210)
   note("Schematic study only.    Independent source clamp and timed cutoff required.", 16, 215)
   if drawn != NETS.keys():
      raise ValueError(drawn ^ NETS.keys())
   blocks = [symbol(k) for k in PINS]
   lib = "(kicad_symbol_lib (version 20241209)(generator kicad_symbol_editor)\n" + "\n".join(blocks) + ")\n"
   cached = "\n".join(s.replace('(symbol "', '(symbol "Guard:', 1) for s in blocks)
   sheet = f'''(kicad_sch (version 20250114)(generator eeschema)(uuid "{root}")(paper "A3")
(title_block (title "Unda22    /    Amp branch") (date "2026-12-18")(rev "P1.1")(company "Unda22") (comment 1 "Design study only    /    No build or power approval"))
(lib_symbols {cached})
{chr(10).join(parts)}
(sheet_instances (path "/" (page "1")))(embedded_fonts no))
'''
   return {"AmpGuard.kicad_pro": '{"meta":{"filename":"AmpGuard.kicad_pro","version":1}}\n', "sym-lib-table": TABLE, "Guard.kicad_sym": lib, "AmpGuard.kicad_sch": sheet}


if __name__ == "__main__":
   target = Path(sys.argv[1])
   target.mkdir(parents=True, exist_ok=True)
   for filename, content in design().items():
      (target / filename).write_text(content, encoding="utf8", newline="\n")
