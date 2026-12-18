"""Draw P2 with KiCad 9 symbols adapted from the Unda22 P1.1 generator.

SPDX-License-Identifier: MIT
Hardware generated from this file is CERN-OHL-P-2.0.
"""

import csv
import sys
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

BASE = Path(__file__).resolve().parent
TITLE = "AmpCut"
TABLE = '(sym_lib_table\n  (lib (name "Cut")(type "KiCad")(uri "$' + '{KIPRJMOD}/Cut.kicad_sym")(options "")(descr "Unda22 P2"))\n)\n'

# Pin numbers follow list order. Hyphens mark deliberate no-connects.
# X1-X4 are electrical boundaries. Model the cold bridge separately.
NETS = {
   "X1": "RAW RTN",
   "R1": "PROT KP KM CUT_IN",
   "Q1": "RAW RAW RAW DG MID MID MID MID",
   "Q2": "PROT PROT PROT HG MID MID MID MID",
   "Q3": "TS TS TS FAST_G CUT_IN CUT_IN CUT_IN CUT_IN",
   "Q4": "TS TS TS FAST_G SW_OUT SW_OUT SW_OUT SW_OUT",
   "L1": "SW_OUT TX -",
   "X2": "TX RTN",
   "X3": "RX RX_RTN",
   "L2": "RX LOAD -",
   "X4": "LOAD RX_RTN",
   "U1": "DG RAW - EN KILL EN EN - RTN - RTN - RTN HG PROT MID - - MID CSP - MID PUMP MID -",
   "U2": "V5 - LIMIT RTN V5 FAULT_N KM KP",
   "U3": "BIAS - RTN RTN V5",
   "U4": "ARM_OK V5 KEY_CLK V5 RUN KILL RTN - ARM_OK V5 BOOT KEY_CLK SAFE_N V5",
   "U5": "POR_N RTN V5 CT AUX_MON V5",
   "U6": "FAULT_N RTN UV_MON OV_MON V5 FAULT_N",
   "U7": "POR_N FAULT_N SAFE_N RUN SAFE_N FAST_CMD RTN KEY_BUF KEY_N KEY_N KEY_CLK KEY_DELAY KEY_DELAY V5",
   "U8": "VDRV - RTN FAST_IN RTN FAST_G TGUP TS BST - RTN",
   "U9": "VDRV FB - RTN DRV_IN - - DRV_IN RTN",
   "U10": "READY RTN FAST_CMD - AUX_MON V5",
   "U11": "FAULT_N RTN V5 - DRV_MON V5",
   "D1": "PRE - BIAS",
   "D2": "RAW RTN",
   "D3": "RTN PROT RTN",
   "D4": "RTN SW_OUT RTN",
   "D5": "RX_RTN LOAD RX_RTN",
   "D6": "DRV_IN DRV_PRE",
   "D7": "TX RTN",
   "D8": "RX RX_RTN",
   "D9": "VDRV - BST",
   "D10": "DRV_IN VDRV",
   "D11": "SW_OUT RTN",
   "S1": "RTN SW",
   "R2": "LIMIT LIM_TRIM",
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
   "R13": "READY EN",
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
   "R24": "LIM_TRIM RTN",
   "R25": "V5 READY",
   "R26": "FAST_CMD FAST_IN",
   "R27": "FAST_IN RTN",
   "R28": "VDRV DRV_MON",
   "R29": "DRV_MON RTN",
   "R30": "VDRV FB",
   "R31": "FB RTN",
   "R32": "RAW DRV_PRE",
   "R33": "TGUP FAST_G",
   "R34": "SW_OUT RTN",
   "R35": "LOAD RX_RTN",
   "R36": "CUT_IN DAMP_A",
   "R37": "SW_OUT DAMP_B",
   "R38": "RAW DRV_PRE",
   "R39": "TS DAMP_TS",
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
   "C20": "DRV_IN RTN",
   "C21": "VDRV RTN",
   "C22": "VDRV RTN",
   "C23": "VDRV RTN",
   "C24": "V5 RTN",
   "C25": "V5 RTN",
   "C26": "TX RTN",
   "C27": "RX RX_RTN",
   "C28": "DAMP_A RTN",
   "C29": "DAMP_B RTN",
   "C30": "BST TS",
   "C31": "DAMP_TS RTN",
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
   "U8": "*VCC VCCUV *GND INP OVLO ~TGDN >TGUP TS BST NC *EP",
   "U9": ">OUT FB ~PG *GND EN NC >DELAY IN *EP",
   "L": "IN OUT TAB",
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
   ("U8", 10): "no_connect",
   ("U9", 1): "power_out",
   ("U9", 6): "no_connect",
   ("L", 3): "no_connect",
   ("D1", 2): "no_connect",
   ("U3", 2): "no_connect",
   ("U3", 5): "power_out",
}
FIELDS = {"X1": "J7 side", "X2": "Span send", "X3": "Span receive", "X4": "Amp input"}


def uid(name: str) -> str:
   """Derive portable drawing IDs from semantic references."""
   return str(uuid5(NAMESPACE_URL, "urn:unda22:amp-guard:p2:" + name))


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
   values = {"Reference": ref, "Value": row.get("Value", kind), "Footprint": "", "Datasheet": row.get("Source", ""), "MPN": row.get("MPN", ""), **{k: row.get(k, "") for k in ("Manufacturer", "Package", "Function")}}
   return "\n".join(f'(property "{k}" "{v}" {at(x, pos + 2 * i)} {font(1.45)} ' + ("(hide yes)" if i > 1 else "") + ")" for i, (k, v) in enumerate(values.items()))


def kind_of(ref: str) -> str:
   """Share identical symbol definitions."""
   if ref in ("U10", "U11"):
      return "U5"
   if ref.startswith("D"):
      return "D1" if ref in ("D1", "D9") else "D3" if ref in ("D3", "D4", "D5") else "D2"
   return {"L": "L", "X": "Feed" if ref == "X1" else "Port", "Q": "NFET", "R": "Shunt" if ref == "R1" else "R", "C": "C", "S": "S"}.get(ref[0], ref)


def contacts(kind: str) -> list[tuple[int, str, int, int]]:
   """Place multi-pin packages in counterclockwise top-view order."""
   names = PINS[kind].split()
   half = (len(names) + 1) // 2
   extent = 6 if kind in ("R", "C", "S") else 12
   return [(i + 1, name, -extent if i < half else extent, (2 * min(i, 2 * half - i - 1) - half + 1) * (3 if kind == "U1" else 4) // 2) for i, name in enumerate(names)]


def pin_details(kind: str, number: int, raw: str) -> tuple[str, str]:
   """Determine visible pin function and native ERC direction."""
   base = "input" if kind.startswith("U") else "passive"
   default = {">": "output", "~": "open_collector", "*": "power_in"}.get(raw[0], base)
   return raw.lstrip("~>*"), TYPES.get((kind, number), default)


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
      function, ptype = pin_details(kind, number, raw)
      name = "~" if simple else function
      length = 5.5 if kind == "C" else 3 if simple else 4
      body += f'\n(pin {ptype} line {at(x, -y, 0 if x < 0 else 180)} (length {mm(length)}) (name "{name}" {font()}) (number "{number}" {font(1.1)}))'
   ref = {"Shunt": "R", "Port": "X", "Feed": "X", "NFET": "Q"}.get(kind, kind[0])
   return f'''(symbol "{kind}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
{props(ref, kind, {}, 0, 0)}
(symbol "{kind}_1_1" {body}))'''


def read_bom(path: Path = BASE / "BOM.csv") -> dict[str, dict[str, str]]:
   """Reject missing or duplicate items before drawing."""
   items = {ref: {"Value": name} for ref, name in FIELDS.items()}
   with path.open(encoding="utf8", newline="") as stream:
      reader = csv.DictReader(stream)
      if reader.fieldnames != ["Refs", "Quantity", "Value", "Manufacturer", "MPN", "Package", "Function", "Source"]:
         raise ValueError("Invalid BOM fields")
      for row in reader:
         if None in row or not all(row.values()):
            raise ValueError("Invalid or incomplete BOM item")
         refs = row["Refs"].split()
         if not refs or len(refs) != int(row["Quantity"]) or not row["Source"].startswith("https://") or any('"' in value or "\n" in value for value in row.values()):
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
   footer = 297
   drawn: set[str] = set()
   parts: list[str] = []

   def note(s: str, x: int, y: int, height: float = 1.45) -> None:
      parts.append(f'(text "{s}" (exclude_from_sim no) {at(x, y)} {font(height, "left")} (uuid "{uid(s)}"))')

   def rule(y: int) -> None:
      end = 447 if y == footer else 571.5
      parts.append(f'(polyline (pts (xy 20.32 {mm(y)}) (xy {end} {mm(y)})) (stroke (width 0.35)(type default))(fill (type none))(uuid "{uid("rule" + str(y))}"))')

   def place(ref: str, x: int, y: int) -> None:
      if ref in drawn:
         raise ValueError(ref)
      drawn.add(ref)
      kind = kind_of(ref)
      boundary = "no" if ref in FIELDS else "yes"
      pins: list[str] = []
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
      parts.append(f'''(symbol (lib_id "Cut:{kind}") {at(x, y)} (unit 1)
(exclude_from_sim no)(in_bom {boundary})(on_board {boundary})(dnp no)(uuid "{uid(ref)}")
{props(ref, kind, items[ref], x, y)}
{" ".join(pins)}
(instances (project "{TITLE}" (path "/{root}" (reference "{ref}")(unit 1)))))''')

   note("UNDA22    /    AMP BRANCH    /    FAST DISCONNECT", 16, 15, 2.6)
   note("P2    /    1.600 A TOTAL    /    ISOLATED DC    /    HOLD", 338, 15, 1.9)
   rule(19)
   columns = (40, 95, 150, 205, 260, 315, 370, 425)
   note("01     POWER     /     Q1 and Q2 share MID.   C13 to C16 feed the shunt.   Q3 and Q4 share TS.   Keep KP and KM separate from force current.", 16, 24, 1.7)
   for x, refs in zip(columns, ("X1 D2 C1 C2", "Q1 C13 C14 R17", "Q2 C15 C16 D3", "R1 R36 C28 -", "Q3 R37 C29 -", "Q4 D4 R34 D11", "L1 D7 C26 -", "X2 R39 C31 -"), strict=True):
      for ref, y in zip(refs.split(), (40, 59, 74, 89), strict=True):
         if ref != "-":
            place(ref, x, y)
   note("X2 to X3 requires a separate unpowered mating span.   Route TX to RX and RTN to RX_RTN together.", 183, 88)
   note("Do not bridge the returns elsewhere.   No live insertion or external drive.", 183, 93)
   rule(98)
   note("02     RECEIVER     /     Keep L2 ahead of all useful load and bulk.   X1 to X4 denote circuit boundaries only.", 16, 103, 1.7)
   for ref, x in zip(("X3", "D8", "C27", "L2", "D5", "R35", "X4"), columns[:-1], strict=True):
      place(ref, x, 115)
   rule(124)
   headings = ("03   SLOW RAMP", "04   CURRENT TRIP", "05   CONTROL BIAS", "06   ARM LATCH", "07   SUPERVISION", "08   INTERLOCK", "09   FAST SWITCH", "10   DRIVER BIAS")
   groups = (
      "U1 C3 R3 C4 R23",
      "U2 R2 R24 R12 C8",
      "U3 R4 C5 C6 C7 R5 D1",
      "U4 C9 S1 R15 R16 C12 R19",
      "U6 C11 R8 R9 R10 R11",
      "U7 C19 R22 C18",
      "U8 R33 C23 C30 R26 R27 D9",
      "U9 R32 R38 D6 C20 R30 R31 C21 C22 D10",
   )
   for x, head, group in zip(columns, headings, groups, strict=True):
      note(head, x - 22, 129, 1.7)
      ic, *support = group.split()
      place(ic, x, 157 if ic == "U1" else 150)
      for i, ref in enumerate(support):
         place(ref, x, (186 if ic == "U1" else 174) + i * (11 if ic == "U9" else 12))
   for x, head, group in ((40, "11   RAMP DELAY", "U10 C24 R25 R13 R14"), (150, "12   LOGIC RESET", "U5 C10 R6 R7 R18"), (260, "13   DRIVER RESET", "U11 C25 R28 R29")):
      note(head, x - 22, 240, 1.7)
      ic, *support = group.split()
      place(ic, x, 256)
      for i, ref in enumerate(support):
         place(ref, x + 55, 250 + 13 * i)
   place("R20", 150, 275)
   place("R21", 150, 289)
   place("C17", 260, 289)
   note("01     Verify all rails discharged.", 348, 271)
   note("02     Confirm independent lockout and mute.", 348, 276)
   note("03     Require healthy V5, RAW and VDRV.", 348, 281)
   note("04     Confirm FAST_G to TS before Q2 ramp.", 348, 286)
   rule(footer)
   note("Only arm with discharged rails.   U2 and U11 pull FAULT_N low on trip.   U7 cuts FAST_IN directly.   U10 holds U1 off during fast enhancement.", 16, 302)
   note("U8 exposed pad to RTN.   U1 pad isolated.   L1 and L2 stabilizer pads isolated.   Separate source cutoff and discharge verification required.", 16, 307)
   note("Schematic study only.   HOLD fabrication and power.", 16, 312)
   if drawn != NETS.keys():
      raise ValueError(drawn ^ NETS.keys())
   blocks = [symbol(k) for k in PINS]
   lib = "(kicad_symbol_lib (version 20241209)(generator kicad_symbol_editor)\n" + "\n".join(blocks) + ")\n"
   cached = "\n".join(s.replace('(symbol "', '(symbol "Cut:', 1) for s in blocks)
   sheet = f'''(kicad_sch (version 20250114)(generator eeschema)(uuid "{root}")(paper "A2")
(title_block (title "Unda22    /    Amp branch") (date "2026-12-18")(rev "P2")(company "Unda22") (comment 1 "Design study only    /    No build or power approval"))
(lib_symbols {cached})
{chr(10).join(parts)}
(sheet_instances (path "/" (page "1")))(embedded_fonts no))
'''
   return {"AmpCut.kicad_pro": '{"meta":{"filename":"AmpCut.kicad_pro","version":1}}\n', "sym-lib-table": TABLE, "Cut.kicad_sym": lib, "AmpCut.kicad_sch": sheet}


if __name__ == "__main__":
   target = Path(sys.argv[1])
   target.mkdir(parents=True, exist_ok=True)
   for filename, content in design().items():
      (target / filename).write_text(content, encoding="utf8", newline="\n")
