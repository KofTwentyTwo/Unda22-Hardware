"""Draw one editable A2 sheet and the local symbol library. MIT."""

from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
   from design import Component, Package

TYPES = {">": "output", "~": "open_collector", "*": "power_in", "!": "power_out", "<": "input"}
FRAME = "(stroke(width .22)(type default))(fill(type none))"


def textfont(size: float = 1.1, align: str = "") -> str:
   """Align stubs outside of the pin rectangles."""
   return f"(effects(font(size {size} {size}))" + (f"(justify {align})" if align else "") + ")"


def pos(x: float, y: float, rot: int = 0) -> str:
   """Use an integer 50 mil schematic grid."""
   return f"(at {x * 1.27:.4f} {y * 1.27:.4f} {rot})"


def body(kind: str, pkg: "Package") -> tuple[str, list[tuple[int, int, int]], int]:
   """Make schematic symbols with real pin names, roles and branch connections."""
   inputs = pkg.pins.split()
   count = len(inputs)
   half = (count + 1) // 2
   passive = kind.startswith(("R0", "R1", "C0", "C1", "Fuse", "SM", "LED", "Link"))
   width = 4 if passive else 11
   height = 1 if passive else max(2, half * 2)
   positions = []
   art = f"(rectangle(start {-width * 1.27} {height * 1.27})(end {width * 1.27} {-height * 1.27}){FRAME})"
   length = 3
   if kind == "Link":
      art = "".join(f"(rectangle(start {x} -1.27)(end {x + 3.81} 1.27){FRAME})" for x in (-5.08, 1.27))
   if kind.startswith(("C0", "C1")):
      art = "".join(f"(polyline(pts(xy {x} 1.905)(xy {x} -1.905)){FRAME})" for x in (-0.635, 0.635))
      length = 6.5
   if kind.startswith(("SM", "LED")):
      art = f"(polyline(pts(xy 1.905 1.905)(xy -1.905 0)(xy 1.905 -1.905)(xy 1.905 1.905)){FRAME})(polyline(pts(xy -1.905 1.905)(xy -1.905 -1.905)){FRAME})"
      length = 5.5
   for idx, pin in enumerate(inputs):
      number = idx + 1
      typ = TYPES.get(pin[0], "passive")
      name = pin.lstrip("><~*!") if not passive else "~"
      left = idx < half
      x = (-1 if left else 1) * (width + 3)
      y = (2 * (idx if left else count - idx - 1) - half + 1) * 2
      positions.append((number, x, y))
      art += f'(pin {typ} line {pos(x, -y, 0 if left else 180)}(length {length * 1.27:.4f})(name "{name}" {textfont()})(number "{number}" {textfont(1)}))'
   symbol = f'(symbol "{kind}"(pin_names(offset .8))(exclude_from_sim no)(in_bom yes)(on_board yes)(property "Reference" "X" {pos(0, height + 3)} {textfont()})(property "Value" "{kind}" {pos(0, height + 1)} {textfont()})(symbol "{kind}_1_1" {art}))'
   return symbol, positions, height


def draw(project: str, parts: dict[str, "Component"], packages: dict[str, "Package"], branches: tuple[str, ...], uid: Callable[[str], str], write: Callable[[str, str], None]) -> None:  # noqa: PLR0912, PLR0913, PLR0915, PLR0917 - Keep the CAD operations grouped by physical function
   """Render all pin-labelled functions in the same order as the PCB."""
   art = []
   done = set()
   symbols = {k: body(k, packages[k]) for k in sorted({c.kind for c in parts.values()})}
   root = uid("root")
   if project == "Distribution":
      # Explicit KiCad power flag identifies the external feed after fuse and diode.
      symbols["PWR_FLAG"] = (
         '(symbol "PWR_FLAG"(power)(pin_numbers hide)(pin_names(offset 0) hide)(in_bom no)(on_board no)(property "Reference" "#FLG" (at 0 0 0)(effects(font(size 1 1))(hide yes)))(property "Value" "PWR_FLAG" (at 0 4 0)(effects(font(size 1 1))))(symbol "PWR_FLAG_1_1"(polyline(pts(xy 0 1.27)(xy -1.27 2.54)(xy 0 3.81)(xy 1.27 2.54)(xy 0 1.27))(stroke(width .18)(type default))(fill(type none)))(pin power_out line(at 0 0 90)(length 1.27)(name "pwr" (effects(font(size 1 1))))(number "1" (effects(font(size 1 1)))))))',
         [],
         0,
      )
      art.append(
         f'(symbol(lib_id "SD1:PWR_FLAG"){pos(95, 50)}(unit 1)(exclude_from_sim no)(in_bom no)(on_board no)(dnp no)(uuid "{uid("flag")}")(property "Reference" "#FLG01" {pos(95, 50)}(effects(font(size 1 1))(hide yes)))(property "Value" "PWR_FLAG" {pos(95, 46)}(effects(font(size 1 1))))(pin "1"(uuid "{uid("flag.1")}"))(instances(project "{project}"(path "/{root}" (reference "#FLG01")(unit 1)))))'
      )
      art.append(f'(wire(pts(xy 106.68 63.50)(xy 120.65 63.50))(stroke(width 0)(type default))(uuid "{uid("flag.line")}"))(label "P48" {pos(84, 50)} {textfont(1.05, "left bottom")}(uuid "{uid("flag.label")}"))')

   def place(ref: str, x: int, y: int) -> None:
      if ref in done:
         raise ValueError(ref)
      done.add(ref)
      part = parts[ref]
      _, pins, h = symbols[part.kind]
      pinlist = []
      for (num, dx, dy), net in zip(pins, part.nets, strict=True):
         key = f"{ref}/{num}"
         pinlist.append(f'(pin "{num}"(uuid "{uid(key)}"))')
         px, py = x + dx, y + dy
         if net == "-":
            art.append(f'(no_connect(at {px * 1.27:.4f} {py * 1.27:.4f})(uuid "{uid("nc." + key)}"))')
            continue
         sign = -1 if dx < 0 else 1
         end = px + sign * 10
         orient = "left bottom" if dx < 0 else "right bottom"
         art.append(f'(wire(pts(xy {px * 1.27:.4f} {py * 1.27:.4f})(xy {end * 1.27:.4f} {py * 1.27:.4f}))(stroke(width 0)(type default))(uuid "{uid("wire." + key)}"))')
         art.append(f'(label "{net}" {pos(end, py, 0 if dx < 0 else 180)} {textfont(1.05, orient)}(uuid "{uid("label." + key)}"))')
      fitted = "yes" if part.mpn else "no"
      fields = [f'(property "Reference" "{ref}" {pos(x, y - h - 3)} {textfont(1.18)})', f'(property "Value" "{part.name}" {pos(x, y - h - 1.25)} {textfont(1.03)})']
      for prop, val in (("Footprint", "SD1:" + part.kind), ("Datasheet", part.url), ("Manufacturer", part.manufacturer), ("MPN", part.mpn), ("Fit", part.fit)):
         fields.append(f'(property "{prop}" "{val}" {pos(x, y)} (effects(font(size 1 1))(hide yes)))')
      art.append(f'(symbol(lib_id "SD1:{part.kind}") {pos(x, y)}(unit 1)(exclude_from_sim no)(in_bom {fitted})(on_board yes)(dnp no)(uuid "{uid(ref)}"){" ".join(fields)}{" ".join(pinlist)}(instances(project "{project}"(path "/{root}"(reference "{ref}")(unit 1)))))')

   def note(msg: str, x: int, y: int, h: float = 1.5) -> None:
      art.append(f'(text "{msg}"(exclude_from_sim no) {pos(x, y)} {textfont(h, "left")}(uuid "{uid(str(y) + msg)}"))')

   def rule(y: int) -> None:
      art.append(f'(polyline(pts(xy 19.05 {y * 1.27:.4f})(xy 572.77 {y * 1.27:.4f}))(stroke(width .3)(type default))(fill(type none))(uuid "{uid("line" + str(y))}"))')

   if project == "Distribution":
      note("UNDA22     /     SD2     /     SMALL OUTPUTS", 16, 14, 2.5)
      note("ONE POPULATION ONLY     •     SEE BOM FOR DNP     •     COLD MATE     •     HOLD", 247, 14, 1.65)
      rule(18)
      note("P2     /     PROTECTED AUX INPUT   +   ISOLATED MODULE", 16, 22)
      note("P1    /    EXTERNAL REGULATED 12 V", 258, 22)
      note("COMMON BUS", 390, 22)
      for x, refs in [(42, "J2 F2 D1"), (95, "C1 C2"), (142, "R1 R2"), (275, "J1 F1"), (393, "C3 C4"), (432, "R3 R4")]:
         for j, ref in enumerate(refs.split()):
            place(ref, x, 30 + 10 * j)
      place("U1", 206, 39)
      place("Q1", 339, 39)
      note("1 = +VIN      2 = PRI      3 = OPEN      4 = +12      5 = RET12      6 = TRIM", 166, 51, 1.1)
      note("PIN 2 VACANT     •     POSITIVE ON PIN 1", 254, 51, 1.1)
      rule(54)
      note("P2    /    OPEN LINKS AT ASSEMBLY    •    CALIBRATE TO 12.080 V    •    SEE TRIM TABLE", 16, 57)
      note("SJ1-4 RAISE    /    SJ5-6 LOWER    /    NEVER BOTH", 310, 57)
      for i in range(6):
         place(f"SJ{i + 1}", 47 + 74 * i, 63)
         place(f"R{65 + i}", 47 + 74 * i, 71)
      rule(74)
      note("BIAS", 16, 78)
      note("BUS MONITOR", 106, 78)
      note("STANDBY  /  OFF REQUEST", 201, 78)
      note("P2    /    ISOLATED PERMIT", 357, 78)
      for x, y, ref in [(41, 72, "U2"), (132, 72, "U3"), (226, 74, "U4"), (284, 72, "J3"), (379, 72, "U5"), (429, 72, "U6"), (429, 91, "J5")]:
         place(ref, x, y + 20)
      for x, refs in [(84, "C5 C6 R63 R64"), (175, "R5 R6 R7 R8"), (330, "R9 R60 R61 C60")]:
         for j, ref in enumerate(refs.split()):
            place(ref, x, 85 + 9 * j)
      for x, ref in [(41, "J4"), (226, "C8"), (278, "C9"), (382, "C61"), (429, "R62")]:
         place(ref, x, 101 if ref == "R62" else 110)
      place("C7", 132, 110)
      rule(118)
      for col, caption in enumerate(("LATCH-OFF BREAKER", "INHIBIT   /   PG", "LIMITS", "SLEW   /   BYPASS", "PG SENSE", "CLAMP   /   LOAD", "RAIL LAMP")):
         note(caption, (17, 96, 162, 222, 287, 344, 407)[col], 122, 1.4)
      for i, name in enumerate(branches):
         b = (i + 1) * 10
         y = 142 + 32 * i
         note(f"{i + 1:02}    {name}    /    " + ("BOTH" if "1" in parts[f"U{b}"].fit else "P2"), 18, y - 14, 1.4)
         place(f"U{b}", 48, y + 1)
         for x, refs in zip((114, 178, 239, 300, 361, 425), ((f"J{b + 1}", f"R{b + 6}", f"R{b + 7}"), (f"R{b}", f"R{b + 1}", f"R{b + 2}"), (f"C{b + 2}", f"C{b}", f"C{b + 1}"), (f"R{b + 3}", f"R{b + 4}", f"R{b + 5}"), (f"D{b}", f"R{b + 8}", f"J{b}"), (f"R{b + 9}", f"D{b + 1}")), strict=True):
            for j, ref in enumerate(refs):
               place(ref, x, y - 8 + j * 9)
         note(("350 mA", "200 mA", "350 mA", "350 mA", "650 mA")[i], 417, y + 11)
         rule(y + 15)
      for i in range(8):
         place(f"TP{i + 1}", 38 + 55 * i, 292)
      for i in range(4):
         place(f"H{i + 1}", 40 + 38 * i, 306)
      note("METER     /     P1  SECOND METER     •     P2  SCOPE", 190, 303)
      note("PG IS LOCAL.    LAMPS INDICATE VOLTAGE ONLY.", 190, 308)
      note("J5 OPENS ON OFF REQUEST.    AMP MUST LATCH MUTE.", 190, 313)
   else:
      note("UNDA22    /    " + project + "    /    STANDBY AND STATUS", 16, 16, 2.3)
      note("J4   /   1 PB    2 RET    3 EMPTY    4 LED FEED", 16, 25)
      place("SW1", 43, 37)
      place("W1", 101, 37)
      for i in range(6):
         place(f"H{i + 1}", 155 + 26 * i, 37)
      for i, name in enumerate(branches):
         n = i + 1
         y = 62 + 26 * i
         note(name, 16, y - 10, 1.6)
         for ref, x in zip((f"W{n + 1}", f"R{n * 2}", f"Q{n}", f"D{n}", f"R{n * 2 - 1}"), (47, 110, 169, 233, 291), strict=True):
            place(ref, x, y)
      note("W2 ONWARD     /    PG ONLY     /    SOLDER LEADS FROM REAR", 16, 189)
      note("3.3 V LOGIC    /    HOLD     /     TEST WITH DUMMY LOADS ONLY AFTER REVIEW", 16, 195)
   if done != set(parts):
      raise ValueError(done ^ set(parts))
   library = "\n".join(buf[0] for buf in symbols.values())
   write("SD1.kicad_sym", "(kicad_symbol_lib(version 20241209)(generator kicad_symbol_editor)\n" + library + ")")
   lib = "\n".join(buf[0].replace('(symbol "', '(symbol "SD1:', 1) for buf in symbols.values())
   paper, title, date, revision = ("A2", "Small-module distribution", "2026-12-19", "SD2") if project == "Distribution" else ("A3", project, "2026-12-18", "SD1")
   header = f'(kicad_sch(version 20250114)(generator eeschema)(uuid "{root}")(paper "{paper}")(title_block(title "Unda22   /   {title}")(date "{date}")(rev "{revision}")(company "Unda22")(comment 1 "No fabrication or power approval"))(lib_symbols {lib})'
   write(project + ".kicad_sch", header + "\n" + "\n".join(art) + '\n(sheet_instances(path "/"(page "1")))(embedded_fonts no))')
