"""Unda22 SD2 distribution board and SD1 faces, original manufacturing source.

Generator code MIT. Generated hardware CERN-OHL-P-2.0.
The assembly list selects fitted parts. The bare board is common.
"""

import csv
import json
import sys
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import drawing
import pcbnew

TITLE = "Distribution"
P1_PORTS = 3
VH_PITCH = 3.96
LIB = "SD1"
WIDTH, HEIGHT = 92, 122
ROOT = Path(sys.argv[1]) if __name__ == "__main__" else Path()
BRANCHES = ("CORE", "VU", "METER", "SPECTRUM", "PLAYER")
HOLD = "Engineering study only    /    No build or power approval"
Point = tuple[float, float]
Pad = tuple[int, float, float, float, float, float]
Box = tuple[float, float, float, float]
PRIMARY = "AUX48 AUX_F P48 PRI"
V = "BUS12"
G = "RET12"
L = "AUX3V3"
RUN = "RUN"
TI = "https://www.ti.com/lit/ds/symlink/"
JST = "https://www.jst-mfg.com/product/pdf/eng/e"
TRACO = "https://www.tracopower.com/products/ten40n.pdf"
LITTELFUSE = "https://www.littelfuse.com/assetdocs/fuse-452-and-454-datasheet?assetguid=8C87AA93-80A7-4EA8-8749-A19BA03901C2"
YAGEO = "https://www.yageo.com/en/Product/Index/rchip"
DIO = "https://www.diodes.com/part/view/"


def uid(key: str) -> str:
   """Use coordinate and reference stable drawing IDs."""
   return str(uuid5(NAMESPACE_URL, "urn:unda22:distribution:sd1:" + key))


def mm(x: float) -> str:
   """Round generated coordinates to fabrication precision."""
   return f"{x:.5f}".rstrip("0").rstrip(".") or "0"


def xy(x: float, y: float) -> str:
   """Write a KiCad point."""
   return f"{mm(x)} {mm(y)}"


def write(name: str, body: str) -> None:
   """Save deterministic text with portable line endings."""
   here = ROOT / name
   here.parent.mkdir(exist_ok=True, parents=True)
   here.write_text(body + "\n", encoding="utf8", newline="\n")


@dataclass(frozen=True)
class Package:
   """Original footprint in board top view with centroid origin."""

   pins: str
   pads: list[Pad]
   body: Box
   court: Box
   pin1: bool = False


@dataclass(frozen=True)
class Component:
   """Catalog and placement fields shared by all outputs."""

   ref: str
   kind: str
   name: str
   manufacturer: str
   mpn: str
   url: str
   nets: list[str]
   at: Point
   angle: int
   fit: str
   spec: str


def chip(pins: str, pitch: float, w: float, h: float, width: float, height: float, polarized: bool = False) -> Package:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
   """Derive symmetrical chip lands and inspection limits."""
   x, y = max(width, pitch + w) / 2 + 0.2, max(height, h) / 2 + 0.2
   return Package(pins, [(1, -pitch / 2, 0, w, h, 0), (2, pitch / 2, 0, w, h, 0)], (-width / 2, -height / 2, width / 2, height / 2), (-x, -y, x, y), polarized)


def gull(pins: str, spacing: float, pitch: float, w: float, h: float, body: Point) -> Package:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
   """Assign gull-wing pins counterclockwise from the upper left."""
   count = len(pins.split())
   pads = []
   for s, n in ((-1, (count + 1) // 2), (1, count // 2)):
      for i in range(n):
         y = (1 - 2 * i / (n - 1)) * pitch * ((count + 1) // 2 - 1) / 2 * s
         pads.append((len(pads) + 1, s * spacing / 2, y, w, h, 0))
   x, y = body[0] / 2, body[1] / 2
   return Package(pins, pads, (-x, -y, x, y), (-(spacing + w) / 2 - 0.25, -y - 0.3, (spacing + w) / 2 + 0.25, y + 0.3), True)


def header(pins: str, pitch: float, drill: float, pad: Point, length: float, edge: Point) -> Package:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
   """Top-entry keyed connectors with pin one to the left."""
   count = len(pins.split())
   pads = [(i + 1, pitch * (i - (count - 1) / 2), 0, *pad, drill) for i in range(count)]
   if pitch == VH_PITCH:
      pads.append((0, -3.48, -3.4, 1.45, 1.45, 1.45))
   x = length / 2
   return Package(pins, pads, (-x, -edge[0], x, edge[1]), (-x - 0.5, -edge[0] - 0.5, x, edge[1] + 0.5), True)


def rpw() -> Package:
   """Construct TI RPW0010A lands including the corner extensions."""
   pads = []
   for sign in (-1, 1):
      for pin, y in enumerate((-0.7, -0.225, 0.225, 0.7), 1):
         k = pin if sign < 0 else 11 - pin
         corner = pin in (1, 4)
         pads.append((k, sign * 0.9, y, 0.6, 0.30 if corner else 0.25, 0))
         if corner:
            pads.append((k, sign * 0.725, 0.875 if y > 0 else -0.875, 0.25, 0.65, 0))
      pads.append((5 if sign < 0 else 6, sign * 0.25, 0, 0.30, 2.40, 0))
   return Package("<EN <OVLO ~PG <PGTH *IN >OUT DVDT *GND ILM ITIMER", pads, (-1, -1, 1, 1), (-1.41, -1.41, 1.41, 1.41), True)


# TRACO page 6 is a bottom view. Reflect Y to put +Vin at lower left.
PACKAGES = {
   "TEN40N": Package("*VIN *VIN- REMOTE !VOUT !VOUT- TRIM", [(i, x, y, 2.6, 2.6, 1.50) for i, (x, y) in enumerate(((-22.86, 7.62), (-22.86, 2.54), (-22.86, -7.62), (22.86, 10.16), (22.86, 0), (22.86, -10.16)), 1)], (-25.4, -12.7, 25.4, 12.7), (-26, -13.3, 26, 13.3), True),
   "Fuse452": chip("_ _", 4.91, 1.96, 3.15, 6.10, 2.69),
   "SMB": chip("K A", 4.30, 2.1, 2.6, 5.4, 3.7, True),
   "SMA": chip("K A", 4.0, 1.8, 1.8, 5.2, 2.8, True),
   "LED0805": chip("K A", 2.0, 1.0, 1.4, 2, 1.25, True),
   "R0603": chip("_ _", 1.60, 0.85, 0.95, 1.60, 0.80),
   "R0805": chip("_ _", 2, 1, 1.4, 2, 1.25),
   "R1206": chip("_ _", 3, 1.35, 1.8, 3.2, 1.6),
   "C0603": chip("_ _", 1.60, 0.85, 0.95, 1.60, 0.80),
   "C0805": chip("_ _", 2, 1, 1.4, 2, 1.25),
   "C1206": chip("_ _", 3, 1.55, 1.8, 3.2, 1.6),
   "C1210": chip("_ _", 3, 1.60, 2.8, 3.2, 2.5),
   "RPW0010A": rpw(),
   "SO8": gull("S S S G D D D D", 5.4, 1.27, 1.55, 0.60, (3.9, 4.9)),
   "DBV5": gull("*GND *IN !OUT NC NC", 2.5, 0.95, 1.2, 0.60, (1.6, 2.9)),
   "DDC6": gull("~OUTA *GND <INA+ <INB- *VDD ~OUTB", 2.5, 0.95, 1.2, 0.60, (1.6, 2.9)),
   "TS8": gull("*VIN <PB_N ONT *GND ~INT_N ~EN PDT <KILL_N", 2.50, 0.65, 1.05, 0.37, (1.6, 2.9)),
   "DBV6": gull("<B *GND <A >Y *VCC <C", 2.5, 0.95, 1.2, 0.60, (1.6, 2.9)),
   "VOS618": gull("A K E C", 6.25, 1.27, 1.25, 0.9, (4.4, 2.6)),
   "VH2": header("!AUX !PRI", 3.96, 1.70, (2.7, 2.7), 9.8, (4.5, 5.2)),
   "XH4": header("KEY_N RET KEY LED_V", 2.50, 0.95, (1.7, 1.95), 12.40, (3.4, 2.6)),
   "XH3": header("!VIN KEY RET", 2.50, 0.95, (1.7, 1.95), 9.90, (3.4, 2.6)),
   "XH2": header("C E", 2.50, 0.95, (1.7, 1.95), 7.40, (3.4, 2.6)),
   "PH4": header("PB_N RET INT_N STOP_N", 2, 0.75, (1.2, 1.75), 9.9, (2, 2.5)),
   "PH3": header("INHIBIT RET PG", 2, 0.75, (1.2, 1.75), 7.9, (2, 2.5)),
   "PH2": header("OUT RET", 2, 0.75, (1.2, 1.75), 5.9, (2, 2.5)),
   "Mount": Package("", [(0, 0, 0, 3.40, 3.40, 3.40)], (-3.6, -3.6, 3.6, 3.6), (-3.85, -3.85, 3.85, 3.85)),
   "Probe": Package("TP", [(1, 0, 0, 1.6, 1.6, 0)], (-0.8, -0.8, 0.8, 0.8), (-1.1, -1.1, 1.1, 1.1)),
   "Link": chip("TRIM SELECT", 0.95, 0.65, 1.0, 1.6, 1.0),
}
PARTS: dict[str, Component] = {}
ROUTES: list[tuple[str, str, float, list[Point]]] = []
VIAS: list[tuple[str, Point]] = []
LABELS: list[tuple[str, float, float, float]] = []

# Entries use exact order codes. Manufacturer families and derating are in README.
R_VALUES = {
   "6k49": "6K49",
   "3k32": "3K32",
   "47k": "47K",
   "470k": "470K",
   "100k": "100K",
   "680": "680R",
   "7k5": "7K5",
   "1M": "1M",
   "2M": "2M",
   "2M2": "2M2",
   "240k": "240K",
   "4k7": "4K7",
   "3k3": "3K3",
   "5k76": "5K76",
   "10k": "10K",
   "97k6": "97K6",
   "1k": "1K",
   "220k": "220K",
   "100": "100R",
   "1k5": "1K5",
}
CAPS = {
   "100n": ("0603", "GRM188R71H104KA93D", "100 nF 50 V X7R 10%"),
   "4u7": ("1206", "GRM31CR71H475KA12L", "4.7 uF 50 V X7R 10%"),
   "1u": ("0805", "GRM21BR71H105KA12L", "1 uF 50 V X7R 10%"),
   "10u": ("1210", "GRM32ER71H106KA12L", "10 uF 50 V X7R 10%"),
   "1u100": ("1210", "GRM32ER72A105KA35L", "1 uF 100 V X7R 10%"),
   "3n3": ("0603", "GRM1885C1H332JA01D", "3.3 nF 50 V C0G 5%"),
   "47n": ("0603", "GRM188R71H473KA61D", "47 nF 50 V X7R 10%"),
}


def put(ref: str, kind: str, nets: str, at: Point, angle: int, name: str, vendor: str, mpn: str, url: str, fit: str = "12", spec: str = "") -> None:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
   """Capture every electrical and assembly attribute once."""
   if ref in PARTS or len(PACKAGES[kind].pins.split()) != len(nets.split()):
      raise ValueError(ref)
   if url == YAGEO:
      url = "https://yageogroup.com/component-documentation/download/specsheet/" + mpn
   PARTS[ref] = Component(ref, kind, name, vendor, mpn, url, nets.split(), at, angle, fit, spec)


def res(n: int, value: str, nets: str, at: Point, angle: int = 0, fit: str = "12", size: str = "0603") -> None:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
   """Populate a chip resistor or a precision divider."""
   if value in {"280k", "301k", "10kp"}:
      code = {"280k": "280K", "301k": "301K", "10kp": "10K"}[value]
      put(f"R{n}", "R0603", nets, at, angle, value.removesuffix("p"), "Yageo", "RT0603BRD07" + code + "L", YAGEO, fit, "0.1% 25 ppm/K 100 mW")
   else:
      watts = {"0603": "100", "0805": "125", "1206": "250"}[size]
      put(f"R{n}", "R" + size, nets, at, angle, value, "Yageo", "RC" + size + "FR-07" + R_VALUES[value] + "L", YAGEO, fit, "1% " + watts + " mW")


def cap(n: int, value: str, nets: str, at: Point, angle: int = 0, fit: str = "12") -> None:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
   """Select a ceramic capacitor."""
   size, code, spec = CAPS[value]
   put(f"C{n}", "C" + size, nets, at, angle, value, "Murata", code, "https://www.murata.com/en-eu/api/pdfdownloadapi?cate=luCeramicCapacitorsSMD&partno=" + code, fit, spec)


def connector(n: int, kind: str, nets: str, at: Point, fit: str = "12") -> None:
   """All shrouds mount on the top face."""
   mpn = {"VH2": "B2P-VH-FB-B", "XH4": "B4B-XH-A", "XH3": "B3B-XH-A", "XH2": "B2B-XH-A", "PH2": "B2B-PH-K-S", "PH3": "B3B-PH-K-S", "PH4": "B4B-PH-K-S"}[kind]
   put(f"J{n}", kind, nets, at, 0, mpn, "JST", mpn + "(LF)(SN)", JST + kind[:2] + ".pdf", fit, "Top entry. See harness table.")


def trail(net: str, width: float, *pts: Point, layer: str = "F.Cu") -> None:
   """Preserve hand-routed vertices for deterministic regeneration."""
   ROUTES.append((net, layer, width, list(pts)))


def via(net: str, pt: Point) -> None:
   """Drill a plated through via without paste."""
   VIAS.append((net, pt))


def tap(net: str, a: Point, b: Point, w: float = 0.35) -> None:
   """Escape an SMT pad to its reference plane."""
   trail(net, w, a, b)
   via(net, b)


def silk(msg: str, x: float, y: float, h: float = 1.0) -> None:
   """Apply legend in component view."""
   LABELS.append((msg, x, y, h))


def probe(n: int, net: str, pt: Point) -> None:
   """Provide an exposed 1.6 mm pad with no stencil opening."""
   put(f"TP{n}", "Probe", net, pt, 0, net, "", "", "", "", "Test pad")


def trim_bank() -> None:
   """Put a resistor between each supply rail and the paste-free links."""
   trail("TRIM", 0.25, (68.86, 5.84), (68.86, 4.94), (71.4, 2.4), (81.65, 2.4))
   raise_values = ("2M", "1M", "470k", "240k")
   for i, value in enumerate((*raise_values, "2M2", "2M2")):
      x = 72.9 + 1.75 * i
      select = f"SEL{i + 1}"
      end = G if i < len(raise_values) else V
      put(f"SJ{i + 1}", "Link", "TRIM " + select, (x, 2.875), -90, "OPEN", "", "", "", "", "P2 calibration only. No paste.")
      res(65 + i, value, select + " " + end, (x, 5.45), -90, "2")
      trail(select, 0.25, (x, 3.35), (x, 4.65))
      tap(end, (x, 6.25), (x, 7.4))
      silk(str(i + 1), x, 0.98, 0.8)
   silk("P2 TRIM", 75.1, 8.6, 0.8)


def sources() -> None:  # noqa: PLR0915 - Keep the CAD operations grouped by physical function
   """Place the two mutually exclusive input assemblies and isolated feed."""
   for index, pt in enumerate(((5, 5), (87, 5), (5, 117), (87, 117)), 1):
      put(f"H{index}", "Mount", "", pt, 0, "3.4 NPTH", "", "", "", "", "M3 insulated")
   connector(1, "XH3", "ADAPTER - RET12", (81, 13), "1")
   connector(2, "VH2", "AUX48 PRI", (10, 14.5), "2")
   for n, net, pt in [(1, "ADAPTER DIRECT", (81, 19.5)), (2, "AUX48 AUX_F", (9.5, 22.5))]:
      put(f"F{n}", "Fuse452", net, pt, 0, "T2A", "Littelfuse", "0452002.MRL", LITTELFUSE, str(n), "125 V 2 A time-delay")
   put("D1", "SMB", "P48 AUX_F", (10, 28), 0, "B3100B", "Diodes Inc.", "B3100B-13-F", DIO + "B3100B", "2", "100 V 3 A")
   put("U1", "TEN40N", "P48 PRI - BUS12 RET12 TRIM", (46, 16), 0, "TEN 40-4812N", "Traco Power", "TEN 40-4812N", TRACO, "2", "36-75 V isolated 12 V 3.33 A. Calibrate per serial.")
   trim_bank()
   put("Q1", "SO8", "BUS12 BUS12 BUS12 RET12 DIRECT DIRECT DIRECT DIRECT", (81, 26.5), 0, "AO4407A", "Alpha & Omega Semiconductor", "AO4407A", "https://www.aosmd.com/res/datasheets/AO4407A.pdf", "1", "-30 V P-FET. Drain toward adapter.")
   cap(1, "1u100", "P48 PRI", (17.6, 21.9), 90, "2")
   cap(2, "1u100", "P48 PRI", (17.6, 16.3), -90, "2")
   res(1, "47k", "P48 PRI", (16, 28), -90, "2", "1206")
   res(2, "47k", "P48 PRI", (18.8, 28), -90, "2", "1206")
   # Dedicated primary plane. No low-voltage copper in this rectangle.
   trail("AUX48", 1.3, (8.02, 14.5), (8.02, 21.525), (7.045, 22.5))
   trail("AUX_F", 1.3, (11.955, 22.5), (11.955, 27.805), (12.15, 28))
   trail("P48", 1.4, (7.85, 28), (7.85, 31), (8.85, 32), (19.5, 32), (21, 30.5), (21, 25.76), (23.14, 23.62))
   trail("P48", 1.3, (23.14, 23.62), (17.82, 23.62), (17.6, 23.4))
   trail("P48", 0.55, (16, 26.5), (18.8, 26.5), (21, 26.5))
   trail("P48", 0.8, (17.6, 14.8), (19.75, 14.8), (19.75, 22.93), (19.06, 23.62))
   tap("PRI", (17.6, 17.8), (15.55, 17.8), 0.65)
   tap("PRI", (17.6, 20.4), (15.55, 20.4), 0.65)
   trail("PRI", 0.6, (16, 29.5), (18.8, 29.5))
   via("PRI", (17.4, 29.5))
   # F1 and the P-channel device disappear together on Power 2.
   trail("ADAPTER", 1.4, (78.5, 13), (78.5, 19.455), (78.545, 19.5))
   trail("DIRECT", 1.3, (83.455, 19.5), (83.455, 23.35), (83.7, 23.595), (83.7, 28.405))
   trail(V, 1.0, (78.3, 24.595), (78.3, 27.135))
   for y in (24.595, 25.865, 27.135):
      tap(V, (78.3, y), (76.8, y), 0.58)
   tap(G, (78.3, 28.405), (76.8, 28.405))
   cap(3, "10u", "BUS12 RET12", (73.9, 24.66), 90)
   cap(4, "10u", "BUS12 RET12", (73.9, 30.3), -90)
   trail(V, 1.5, (68.86, 26.16), (73.9, 26.16), (73.9, 28.8))
   tap(G, (73.9, 23.16), (73.9, 21.45), 0.7)
   tap(G, (73.9, 31.8), (73.9, 33.5), 0.7)
   for x in (70.9, 71.95):
      via(V, (x, 26.16))
   res(3, "4k7", "BUS12 RET12", (63, 31.45), 0, "12", "0805")
   res(4, "4k7", "BUS12 RET12", (63, 34), 0, "12", "0805")
   trail(V, 0.5, (62, 31.45), (62, 34))
   trail(G, 0.5, (64, 31.45), (64, 34))
   via(V, (62, 32.725))
   via(G, (64, 32.725))
   for n, net, pt in [(1, "P48", (26, 32)), (2, "PRI", (30, 32)), (3, V, (52, 32)), (4, G, (56, 32))]:
      probe(n, net, pt)
   trail("P48", 0.55, (26, 32), (22.5, 32), (21, 30.5))
   for net, x in [("PRI", 30), (V, 52), (G, 56)]:
      tap(net, (x, 32), (x, 33.5))
   silk("J2  +48   -", 11.6, 7.8)
   silk("J1", 87.8, 11.2, 0.8)
   for x, text in ((78.5, "+"), (81, "X"), (83.5, "-")):
      silk(text, x, 9, 0.9)
   silk("P2  T2A", 3.3, 22.5, 0.8)
   silk("D1 K", 3.3, 28, 0.8)
   silk("P1  T2A", 88, 19.5, 0.8)
   silk("Q1", 87, 26)
   silk("U1   P2 ONLY", 46, 1.9)
   silk("PRI", 34, 32)
   silk("+", 24.3, 32)
   silk("12", 49.6, 32)
   silk("0", 58, 32)
   silk("ONE INPUT ONLY", 82.8, 31, 0.85)
   silk("SD2    DISTRIBUTION    /    HOLD", 30, 116.3, 1.1)


def channel(i: int, name: str) -> None:  # noqa: PLR0915 - Keep the CAD operations grouped by physical function
   """Route an independent current breaker, bleeder, lamp and inhibit port."""
   y0 = 42 + 16 * i
   base = (i + 1) * 10
   option = "12" if i < P1_PORTS else "2"
   eno, ov, pg, pgth, out, slew, ilm, led = [f"{name}_{s}" for s in ("EN", "OV", "PG", "DET", "12", "SLEW", "ILM", "LED")]

   def p(x: float, y: float) -> Point:
      return 64 + x, y0 + y

   def r(num: int, value: str, nets: str, pt: Point, angle: int = 0, size: str = "0603") -> None:  # noqa: PLR0913, PLR0917 - Keep the CAD operations grouped by physical function
      res(base + num, value, nets, pt, angle, option, size)

   put(f"U{base}", "RPW0010A", " ".join((eno, ov, pg, pgth, V, out, slew, G, ilm, "-")), p(0, 0), 0, "TPS259474L", "Texas Instruments", "TPS259474LRPWR", TI + "tps25947.pdf", option, "True reverse blocking, latch-off breaker")
   cap(base, "4u7", "BUS12 RET12", p(-1.75, -3.6), 180, option)
   cap(base + 1, "4u7", out + " RET12", p(-1.25, 3.6), 180, option)
   cap(base + 2, "3n3", slew + " RET12", p(3.35, 0.85), 0, option)
   r(0, "3k32" if name == "PLAYER" else "6k49", ilm + " RET12", p(3.35, -0.85))
   r(1, "97k6", ov + " BUS12", p(-5.6, -1.6), 90)
   r(2, "10k", ov + " RET12", p(-7.4, -1.6), 90)
   r(3, "47k", pgth + " " + out, p(-5.6, 1.9), -90)
   r(4, "5k76", pgth + " RET12", p(-7.4, 1.9), -90)
   r(5, "47k", pg + " AUX3V3", p(-11, 1.025), -90)
   r(6, "470k", eno + " RUN", p(-18.8, -5.25), 180)
   r(7, "1M", eno + " RET12", p(-17.2, 2.3))
   r(8, "3k3", out + " RET12", p(9, 4.6), -90, "0805")
   r(9, "4k7", out + " " + led, p(12, 2.6), 90, "0805")
   put(f"D{base}", "SMA", out + " RET12", p(5, 5.6), -90, "B130", "Diodes Inc.", "B130-13-F", DIO + "B130", option, "30 V negative transient catch")
   put(f"D{base + 1}", "LED0805", "RET12 " + led, p(12, -1.7), -90, "GREEN", "Kingbright", "APT2012SGC", "https://www.kingbrightusa.com/images/catalog/spec/apt2012sgc.pdf", option, "Rail present only")
   connector(base, "PH2", out + " RET12", p(19, 3.6), option)
   connector(base + 1, "PH3", eno + " RET12 " + pg, p(-16, -1.65), option)
   # IN and OUT escape in opposite directions from the exposed stripes.
   trail(V, 0.3, p(-0.25, 0), p(-0.25, -2.25))
   trail(V, 1.0, p(-0.25, -2.15), p(-0.25, -3.6))
   for x in (-0.75, 0.25):
      tap(V, p(x, -3.6), p(x, -5.2), 0.65)
   tap(G, p(-3.25, -3.6), p(-3.25, -5.2), 0.65)
   trail(out, 0.3, p(0.25, 0), p(0.25, 2.25))
   trail(out, 1, p(0.25, 2.15), p(0.25, 3.6))
   trail(out, 1.1, p(0.25, 3.6), p(18, 3.6))
   tap(G, p(-2.75, 3.6), p(-4.05, 3.6), 0.55)
   # Compact quiet return for the slew and current setting components.
   trail(ilm, 0.18, p(0.9, -0.225), p(1.4, -0.225), p(2.025, -0.85), p(2.55, -0.85))
   trail(slew, 0.18, p(0.9, 0.7), p(1.55, 0.7), p(1.7, 0.85), p(2.55, 0.85))
   trail(G, 0.18, p(0.9, 0.225), p(1.65, 0.225), p(1.875, 0), p(5.1, 0))
   via(G, p(5.1, 0))
   for y in (-0.85, 0.85):
      trail(G, 0.3, p(4.15, y), p(5.1, y), p(5.1, 0))
   # Voltage limits and power-good feedback from the actual output.
   trail(ov, 0.18, p(-0.9, -0.225), p(-3, -0.225), p(-3.575, -0.8), p(-7.4, -0.8))
   tap(V, p(-5.6, -2.4), p(-5.6, -3.65))
   tap(G, p(-7.4, -2.4), p(-7.4, -3.65))
   trail(pgth, 0.18, p(-0.9, 0.7), p(-2.7, 0.7), p(-3.1, 1.1), p(-7.4, 1.1))
   trail(out, 0.25, p(-5.6, 2.7), p(-5.6, 4.75), p(-4.6, 5.75), p(-0.5, 5.75), p(0.25, 5), p(0.25, 3.6))
   tap(G, p(-7.4, 2.7), p(-7.4, 4))
   trail(pg, 0.18, p(-0.9, 0.225), p(-13, 0.225), p(-14, -0.775), p(-14, -1.65))
   tap(L, p(-11, 1.825), p(-11, 3.1))
   trail(L, 0.3, p(-11, 3.1), p(-22, 3.1), layer="B.Cu")
   trail(eno, 0.18, p(-0.9, -0.7), p(-1.45, -0.7), p(-2.25, -1.5), p(-2.25, -1.65))
   via(eno, p(-2.25, -1.65))
   trail(eno, 0.22, p(-2.25, -1.65), p(-3.5, -2.9), p(-16.75, -2.9), p(-18, -1.65), layer="B.Cu")
   trail(eno, 0.25, p(-18, -5.25), p(-18, 2.3))
   tap(G, p(-16.4, 2.3), p(-15.2, 2.3))
   trail(RUN, 0.3, p(-19.6, -5.25), p(-20.8, -5.25))

   tap(G, p(5, 7.6), p(6.75, 7.6), 0.7)
   tap(G, p(9, 5.6), p(10.5, 5.6), 0.5)
   trail(led, 0.35, p(12, 1.6), p(12, -0.7))
   tap(G, p(12, -2.7), p(12, -4.2))
   silk(f"J{base}   +  -", 82, y0 + 7.25)
   silk(f"J{base + 1}  I   0   G", 48, y0 + 4.6, 0.85)
   silk(f"{name}  {650 if name == 'PLAYER' else (200 if name == 'VU' else 350)}mA", 83.5, y0 - 1.25, 0.82)
   silk(f"U{base}", 68, y0 - 4.3)
   silk("K", 71.55, y0 + 3.6, 0.85)
   silk("K", 77.6, y0 - 2.7, 0.85)
   silk("1", 62.5, y0 - 1.95, 0.8)


def controller() -> None:  # noqa: PLR0915 - Keep the CAD operations grouped by physical function
   """Default-off pushbutton latch, common rail monitor and isolated Amp permit."""
   put("U2", "DBV5", "RET12 BUS12 AUX3V3 - -", (23, 44), 0, "TLV70433", "Texas Instruments", "TLV70433DBVR", TI + "tlv704.pdf", spec="3.3 V logic LDO")
   cap(5, "1u", "BUS12 RET12", (18.75, 44), 180)
   cap(6, "4u7", "AUX3V3 RET12", (20.25, 47.75), 180)
   tap(G, (17.75, 44), (16.5, 44))
   tap(G, (18.75, 47.75), (17.35, 47.75))
   tap(G, (21.75, 43.05), (21.75, 41.85))
   trail(V, 0.35, (19.75, 44), (21.75, 44))
   via(V, (20.65, 44))
   tap(L, (21.75, 44.95), (21.75, 46.1), 0.35)
   trail(L, 0.4, (21.75, 46.1), (21.75, 47.75))
   trail(L, 0.45, (21.75, 46.1), (34, 46.1), (34, 40), (42, 40), (42, 109.1), layer="B.Cu")
   trail(L, 0.45, (34, 46.1), (34, 104), layer="B.Cu")
   trail(RUN, 0.3, (40, 36.75), (40, 100.75), layer="F.Cu")
   for i in range(5):
      y = 36.75 + 16 * i
      trail(RUN, 0.3, (40, y), (43.2, y))
   # Front lamps draw a limited supply. PB_N is shared with the service socket.
   connector(4, "XH4", "PB_N RET12 - LED_V", (9, 52))
   res(63, "100", "LED_V AUX3V3", (18, 52), 0, "12", "1206")
   res(64, "100k", "PB_N AUX3V3", (13, 57))
   trail("PB_N", 0.25, (5.25, 52), (5.25, 72.75), (6.5, 74))
   trail("PB_N", 0.25, (5.25, 57), (12.2, 57))
   trail(L, 0.25, (13.8, 57), (18, 57), (19.5, 55.5), (19.5, 52))
   trail("LED_V", 0.3, (12.75, 52), (16.5, 52))
   trail(L, 0.35, (19.5, 52), (21.75, 49.75), (21.75, 47.75))
   silk("J4  FACE", 9, 47)
   silk("1", 3.5, 54)
   # Monitor bus independently of all downstream power-good indications.
   put("U3", "DDC6", "RUN RET12 LO HI AUX3V3 RUN", (23, 60), 0, "TPS3700", "Texas Instruments", "TPS3700DDCR", TI + "tps3700.pdf", spec="0.4 V dual window comparator")
   cap(7, "100n", "AUX3V3 RET12", (27, 60))
   res(5, "280k", "LO BUS12", (19, 60.95), 180)
   res(6, "10kp", "LO RET12", (19, 63.55), 180)
   res(7, "301k", "HI BUS12", (27, 62.25))
   res(8, "10kp", "HI RET12", (27, 64.85))
   trail(RUN, 0.25, (21.75, 59.05), (21.75, 57.6), (24.25, 57.6), (24.25, 59.05))
   trail(RUN, 0.3, (24.25, 57.6), (40, 57.6))
   tap(G, (21.75, 60), (20.5, 60))
   trail("LO", 0.25, (21.75, 60.95), (19.8, 60.95), (19.8, 63.55))
   trail("HI", 0.25, (24.25, 60.95), (24.9, 60.95), (26.2, 62.25), (26.2, 64.85))
   trail(L, 0.3, (24.25, 60), (26.2, 60))
   via(L, (25.25, 60))
   trail(L, 0.32, (25.25, 60), (26.5, 58.75), (34, 58.75), layer="B.Cu")
   tap(G, (27.8, 60), (29, 60))
   for x, y, net, d in [(18.2, 60.95, V, -1), (18.2, 63.55, G, -1), (27.8, 62.25, V, 1), (27.8, 64.85, G, 1)]:
      tap(net, (x, y), (x + 1.25 * d, y))
   # KILL_N, EN and the monitor are wired together. Every drive is open-drain.
   put("U4", "TS8", "AUX3V3 KEY_N ONT RET12 INT_N RUN PDT RUN", (23, 76), 0, "LTC2954-1", "Analog Devices", "LTC2954ITS8-1#TRPBF", "https://www.analog.com/media/en/technical-documentation/data-sheets/2954fb.pdf", spec="Active-high pushbutton controller")
   cap(8, "100n", "AUX3V3 RET12", (19, 73.1), 180)
   cap(9, "47n", "ONT RET12", (19, 76.325), 180)
   cap(60, "1u", "PDT RET12", (28, 75.675))
   res(9, "7k5", "RUN AUX3V3", (31, 72.2))
   res(60, "7k5", "INT_N AUX3V3", (31, 80))
   res(61, "1k", "KEY_N PB_N", (14, 74), 180)
   connector(3, "PH4", "PB_N RET12 INT_N RUN", (8, 79))
   trail(L, 0.3, (21.75, 75.025), (21.75, 73.1), (19.8, 73.1))
   via(L, (20.85, 73.1))
   trail(L, 0.35, (20.85, 73.1), (20.85, 75), (24, 78.15), (34, 78.15), layer="B.Cu")
   tap(G, (18.2, 73.1), (17, 73.1))
   tap(G, (18.2, 76.325), (17, 76.325))
   tap(G, (21.75, 76.975), (21.75, 78.2))
   trail("KEY_N", 0.2, (21.75, 75.675), (21.15, 75.675), (20.675, 75.2), (16, 75.2), (14.8, 74))
   trail("PB_N", 0.25, (13.2, 74), (6.5, 74), (5, 75.5), (5, 79))
   trail("ONT", 0.22, (21.75, 76.325), (19.8, 76.325))
   trail("PDT", 0.22, (24.25, 75.675), (27, 75.675))
   tap(G, (29, 75.675), (30.3, 75.675))
   for y in (72.2, 80):
      tap(L, (31.8, y), (33, y))
      trail(L, 0.3, (33, y), (34, y), layer="B.Cu")
   trail(RUN, 0.25, (24.25, 75.025), (24.25, 72.2), (30.2, 72.2))
   via(RUN, (26, 72.2))
   trail(RUN, 0.25, (26, 72.2), (14, 72.2), (11, 75.2), (11, 79), layer="B.Cu")
   trail(RUN, 0.25, (24.25, 76.325), (25.7, 76.325), (26, 76.625))
   via(RUN, (26, 76.625))
   trail(RUN, 0.3, (26, 72.2), (26, 76.625), layer="B.Cu")
   trail(RUN, 0.25, (24.25, 72.2), (24.25, 70), (40, 70))
   trail("INT_N", 0.25, (24.25, 76.975), (24.25, 80), (30.2, 80))
   trail("INT_N", 0.25, (24.25, 80), (23.25, 81), (10, 81), (9, 80), (9, 79))
   # Isolated permit option. Amp side supplies and senses only its own 3.3 V.
   put("U5", "DBV6", "RET12 RET12 INT_N LIGHT AUX3V3 RUN", (28, 100), 180, "LVC1G97", "Texas Instruments", "SN74LVC1G97DBVR", TI + "sn74lvc1g97.pdf", "2", "Schmitt AND, B grounded. Permit = RUN and INT_N")
   cap(61, "100n", "AUX3V3 RET12", (26.75, 104), 180, "2")
   res(62, "680", "LIGHT OPTO", (23.5, 99.05), 180, "2")
   put("U6", "VOS618", "OPTO RET12 AMP_E AMP_C", (17.5, 98.415), 180, "VOS618A-3", "Vishay", "VOS618A-3X001T", "https://www.vishay.com/docs/83465/vos618a.pdf", "2", "Floating permit transistor")
   connector(5, "XH2", "AMP_C AMP_E", (7, 98.415), "2")
   trail("AMP_C", 0.3, (5.75, 98.415), (5.75, 100.5), (12.925, 100.5), (14.375, 99.05))
   trail("AMP_E", 0.3, (8.25, 98.415), (8.885, 97.78), (14.375, 97.78))
   trail("OPTO", 0.25, (20.625, 99.05), (22.7, 99.05))
   tap(G, (20.625, 97.78), (21.825, 97.78))
   trail("LIGHT", 0.3, (24.3, 99.05), (26.75, 99.05))
   tap(G, (29.25, 100), (30.55, 100))
   trail(G, 0.3, (29.25, 100), (29.25, 100.95))
   trail("INT_N", 0.25, (30.2, 80), (31.5, 81.3), (31.5, 98.75), (31.2, 99.05), (29.25, 99.05))
   trail(RUN, 0.3, (26.75, 100.95), (27.15, 100.95), (28.1, 101.9), (38.85, 101.9), (40, 100.75))
   trail(L, 0.32, (26.75, 100), (25.5, 100), (25.5, 101.4), (27.55, 103.45), (27.55, 104))
   via(L, (28.8, 104))
   trail(L, 0.32, (27.55, 104), (28.8, 104))
   trail(L, 0.32, (28.8, 104), (34, 104), layer="B.Cu")
   tap(G, (25.95, 104), (24.75, 104))
   for n, net, pt, pad in [(5, L, (29, 46.1), (29, 46.1)), (6, RUN, (37, 70), (37, 70)), (7, "INT_N", (27, 80), (27, 80)), (8, G, (12, 44), (13.4, 44))]:
      probe(n, net, pt)
      if net == L:
         tap(L, pt, (29, 47.5))
         trail(L, 0.35, (29, 47.5), pt, layer="B.Cu")
      elif net == G:
         tap(G, pt, pad)
   for msg, x, y in [("U2   LOGIC", 23, 40), ("U3   WINDOW", 23, 54), ("U4   STANDBY", 23, 68), ("U5", 28, 96), ("U6", 18, 96), ("J3  KEY", 8, 84), ("1", 3.5, 75.8), ("J5 AMP", 7, 103), ("C   E", 7, 93), ("3V3", 29, 43.75), ("RET", 12, 42), ("RUN", 37, 68), ("INT", 27, 82.25), ("P2 ONLY", 15.5, 108)]:
      silk(msg, x, y)


def pcb_net(part: Component, pin: int) -> str:
   """Reproduce KiCad local net names, including every intentional no-connect."""
   net = part.nets[pin - 1]
   if net == "-":
      key = PACKAGES[part.kind].pins.split()[pin - 1].lstrip("<>*!~")
      return f"unconnected-({part.ref}-{key}-Pad{pin})"
   return "/" + net


def nets() -> list[str]:
   """Build a stable ordered list of all copper nets."""
   return ["", *sorted({pcb_net(c, i) for c in PARTS.values() for i in range(1, len(c.nets) + 1)})]


def stencil() -> list[str]:
   """Segment the TI power stripe paste and reduce the four corner apertures."""
   pads = []

   def aperture(x: float, y: float, w: float, h: float) -> None:
      pads.append(f'(pad "" smd roundrect(at {xy(x, y)})(size {xy(w, h)})(layers "F.Paste")(roundrect_rratio .12))')

   for x in (-1, 1):
      for y in (-1, 1):
         aperture(x * 0.25, y * 0.63, 0.28, 1.06)
         aperture(x * 0.90, y * 0.6875, 0.60, 0.275)
         aperture(x * 0.7125, y * 0.875, 0.225, 0.65)
         aperture(x * 0.90, y * 0.225, 0.60, 0.25)
   return pads


def footprint(kind: str, part: Component | None = None) -> str:  # noqa: PLR0912 - Keep the CAD operations grouped by physical function
   """Match local footprint and board pad placement, pitch, mask, paste and body."""
   pkg = PACKAGES[kind]
   rot = part.angle if part else 0
   ref = part.ref if part else "REF**"
   value = part.name if part else kind
   if part:  # noqa: SIM108 - Different prologues for board and library
      base = f'(footprint "{LIB}:{kind}"(layer "F.Cu")(uuid "{uid("board." + ref)}")(at {xy(*part.at)} {rot})(path "/{uid(ref)}")'
   else:
      base = f'(footprint "{kind}"(version 20240108)(generator "pcbnew")(layer "F.Cu")'
   data = [base]
   data.append(f'(property "Reference" "{ref}"(at 0 0 {rot})(layer "F.Fab")(effects(font(size .65 .65)(thickness .1))))')
   data.append(f'(property "Value" "{value}"(at 0 1.3 {rot})(layer "F.Fab")(effects(font(size .7 .7)(thickness .1))(hide yes)))')
   attr = "through_hole" if pkg.pads[0][-1] else "smd"
   if kind in ("Mount", "Probe", "Link"):
      attr += " exclude_from_pos_files exclude_from_bom"
   data.append(f"(attr {attr})")
   for layer, bounds in (("F.Fab", pkg.body), ("F.CrtYd", pkg.court)):
      x, y, u, v = bounds
      data.append(f'(fp_rect(start {xy(x, y)})(end {xy(u, v)})(stroke(width .05)(type solid))(fill none)(layer "{layer}"))')
   if pkg.pin1:
      _, x, y, *_ = pkg.pads[0]
      cx = x * 0.73
      data.append(f'(fp_circle(center {xy(cx, y)})(end {xy(cx + 0.1, y)})(stroke(width .1)(type solid))(fill solid)(layer "F.Fab"))')
   if kind == "RPW0010A":
      data.extend(stencil())
   for pin, x, y, w, h, drill in pkg.pads:
      code = str(pin) if pin else ""
      shape = "rect"
      if drill:
         typ = "thru_hole" if pin else "np_thru_hole"
         section = f'(drill {mm(drill)})(layers "*.Cu" "*.Mask")'
         if pin != 1:
            shape = "oval" if w != h else "circle"
      else:
         typ = "smd"
         section = '(layers "F.Cu" "F.Mask")' if kind in ("RPW0010A", "Probe", "Link") else '(layers "F.Cu" "F.Mask" "F.Paste")'
         if kind == "RPW0010A":
            shape = "roundrect"
            section += f"(roundrect_rratio {mm(0.05 / min(w, h))})"
         if kind == "Probe":
            shape = "circle"
      if part and pin:
         name = pcb_net(part, pin)
         section += f'(net {nets().index(name)} "{name}")'
      data.append(f'(pad "{code}" {typ} {shape}(at {xy(x, y)} {rot})(size {xy(w, h)}){section})')
   return "\n".join(data) + ")"


LAYERS = """(layers (0 "F.Cu" signal) (1 "In1.Cu" power) (2 "In2.Cu" power) (31 "B.Cu" signal)
(34 "B.Paste" user)(35 "F.Paste" user)(36 "B.SilkS" user "B.Silkscreen")(37 "F.SilkS" user "F.Silkscreen")
(38 "B.Mask" user)(39 "F.Mask" user)(44 "Edge.Cuts" user)
(46 "B.CrtYd" user "B.Courtyard")(47 "F.CrtYd" user "F.Courtyard")
(48 "B.Fab" user)(49 "F.Fab" user))"""
STACK = """(setup(pad_to_mask_clearance 0)
(stackup(layer "F.SilkS"(type "Top Silk Screen"))(layer "F.Paste"(type "Top Solder Paste"))
(layer "F.Mask"(type "Top Solder Mask")(thickness .01))
(layer "F.Cu"(type "copper")(thickness .035))
(layer "dielectric 1"(type "prepreg")(thickness .2)(material "FR4")(epsilon_r 4.5)(loss_tangent .02))
(layer "In1.Cu"(type "copper")(thickness .035))
(layer "dielectric 2"(type "core")(thickness 1.04)(material "FR4")(epsilon_r 4.5)(loss_tangent .02))
(layer "In2.Cu"(type "copper")(thickness .035))
(layer "dielectric 3"(type "prepreg")(thickness .2)(material "FR4")(epsilon_r 4.5)(loss_tangent .02))
(layer "B.Cu"(type "copper")(thickness .035))(layer "B.Mask"(type "Bottom Solder Mask")(thickness .01))
(layer "B.Paste"(type "Bottom Solder Paste"))(layer "B.SilkS"(type "Bottom Silk Screen"))
(copper_finish "ENIG")(dielectric_constraints no)))"""
SECONDARY = [(50, 3), (82, 3), (82, 10), (90, 10), (90, 110), (82, 110), (82, 118), (10, 118), (10, 110), (18, 110), (18, 89), (2, 89), (2, 39), (50, 39)]
RULES = {
   "min_clearance": 0.15,
   "min_track_width": 0.15,
   "min_copper_edge_clearance": 0.5,
   "min_hole_clearance": 0.22,
   "min_hole_to_hole": 0.30,
   "min_via_annular_width": 0.15,
   "min_via_diameter": 0.65,
   "min_through_hole_diameter": 0.30,
   "min_text_height": 0.8,
   "min_text_thickness": 0.12,
   "min_silk_clearance": 0.12,
   "solder_mask_to_copper_clearance": 0.10,
}


def zone(net: str, layer: str, outline: list[Point]) -> str:
   """Bind each domain to its own filled copper polygon."""
   pts = "".join(f"(xy {xy(*v)})" for v in outline)
   return f'(zone(net {nets().index("/" + net)})(net_name "/{net}")(layer "{layer}")(uuid "{uid("plane." + net)}")(hatch edge .5)(connect_pads yes(clearance .3))(min_thickness .25)(fill yes(thermal_gap .3)(thermal_bridge_width .3))(polygon(pts {pts})))'


def pcb() -> None:
   """Generate each editable board and refill it in KiCad."""
   options = ("1", "2") if TITLE == "Distribution" else ()
   for name in sorted({p.kind for p in PARTS.values()}):
      write(f"{LIB}.pretty/{name}.kicad_mod", footprint(name))
   revision = "SD2" if options else "SD1"
   data = [f'(kicad_pcb(version 20240108)(generator "pcbnew")(general(thickness 1.6))(paper "A4")(title_block(title "Unda22 {TITLE}")(rev "{revision}")(comment 1 "{revision}    /    {HOLD}"))', LAYERS, STACK]
   data.extend(f'(net {i} "{n}")' for i, n in enumerate(nets()))
   for op in options:
      # Scratch files contain only populated pads and the outline, never copper routes.
      subset = [*data, *(footprint(p.kind, p) for p in PARTS.values() if op in p.fit or (op == "2" and p.kind == "Link"))]
      subset.append(f'(gr_rect(start 0 0)(end {WIDTH} {HEIGHT})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))')
      write("build/Power" + op + ".kicad_pcb", "\n".join(subset) + ")")
   data.extend(footprint(p.kind, p) for p in PARTS.values())
   data.append(f'(gr_rect(start 0 0)(end {WIDTH} {HEIGHT})(stroke(width .1)(type solid))(fill none)(layer "Edge.Cuts"))')
   for msg, x, y, h in LABELS:
      data.append(f'(gr_text "{msg}"(at {xy(x, y)})(layer "F.SilkS")(effects(font(size {h} {h})(thickness .13))))')
   for n, layer, w, pts in ROUTES:
      for a, b in pairwise(pts):
         data.append(f'(segment(start {xy(*a)})(end {xy(*b)})(width {w})(layer "{layer}")(net {nets().index("/" + n)}))')
   for n, pt in VIAS:
      data.append(f'(via(at {xy(*pt)})(size .68)(drill .30)(layers "F.Cu" "B.Cu")(net {nets().index("/" + n)}))')
   if options:
      data.extend((zone("PRI", "In1.Cu", [(4, 10), (18, 10), (18, 4), (34, 4), (34, 34), (4, 34)]), zone(G, "In1.Cu", SECONDARY), zone(V, "In2.Cu", SECONDARY)))
   else:
      data.append(zone(G, "B.Cu", [(0.8, 5), (17, 5), (17, 0.8), (WIDTH - 7, 0.8), (WIDTH - 7, HEIGHT - 0.8), (17, HEIGHT - 0.8), (17, 14), (0.8, 14)]))
   project = {
      "meta": {"filename": TITLE + ".kicad_pro", "version": 1},
      "board": {"design_settings": {"rules": RULES, "rule_severities": dict.fromkeys(("missing_courtyard", "npth_inside_courtyard", "pth_inside_courtyard", "footprint_type_mismatch", "footprint_filters_mismatch"), "warning")}},
      "net_settings": {"classes": [{"name": "Default", "clearance": 0.15, "track_width": 0.2, "via_diameter": 0.68, "via_drill": 0.30}]},
   }
   write(TITLE + ".kicad_pro", json.dumps(project, indent=2))
   write(TITLE + ".kicad_pcb", "\n".join(data) + ")")
   board_path = str(ROOT / (TITLE + ".kicad_pcb"))
   pcbnew.KIID.SeedGenerator(0x22D1)
   board = pcbnew.LoadBoard(board_path)
   pcbnew.ZONE_FILLER(board).Fill(board.Zones())
   pcbnew.SaveBoard(board_path, board)
   inventory(board)


def build() -> None:
   """Emit one common board and two population maps."""
   if TITLE == "Distribution":
      sources()
      controller()
      for i, name in enumerate(BRANCHES):
         channel(i, name)
   for table, ext in (("fp", "pretty"), ("sym", "kicad_sym")):
      write(table + "-lib-table", "(" + table + '_lib_table(version 7)(lib(name "SD1")(type "KiCad")(uri "$' + "{KIPRJMOD}/SD1." + ext + '")(options "")(descr "Unda22 SD1")))')
   drawing.draw(TITLE, PARTS, PACKAGES, BRANCHES, uid, write)
   pcb()


def inventory(board: pcbnew.BOARD) -> None:
   """Set both assembly options explicitly and export all physical pin assignments."""
   sorted_parts = sorted(PARTS.values(), key=lambda p: (p.ref.rstrip("0123456789"), int(p.ref.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))))
   with (ROOT / "BOM.csv").open("w", encoding="utf8", newline="") as f:
      out = csv.writer(f, lineterminator="\n")
      out.writerow(("Reference", "Power1", "Power2", "Value", "Manufacturer", "MPN", "Footprint", "Specification", "Source"))
      for c in sorted_parts:
         if c.mpn:
            out.writerow((c.ref, *("FIT" if opt in c.fit else "DNP" for opt in ("1", "2")), c.name, c.manufacturer, c.mpn, c.kind, c.spec, c.url))
   with (ROOT / "pins.csv").open("w", encoding="utf8", newline="") as f:
      out = csv.writer(f, lineterminator="\n")
      out.writerow(("Reference", "Pin", "Function", "Net"))
      for c in sorted_parts:
         for i, (pin, net) in enumerate(zip(PACKAGES[c.kind].pins.split(), c.nets, strict=True), 1):
            out.writerow((c.ref, i, pin.lstrip("~*<>!"), net if net != "-" else "NC"))
   for op in ("1", "2"):
      if TITLE != "Distribution" and not TITLE.endswith(op):
         continue
      path = ROOT / "assembly" / ("Power" + op)
      path.mkdir(exist_ok=True, parents=True)
      with (path / "placement.csv").open("w", encoding="utf8", newline="") as f:
         out = csv.writer(f, lineterminator="\n")
         out.writerow(("Reference", "MPN", "Side", "Package", "X_mm", "Y_mm", "Rotation_deg", "Process"))
         for c in sorted_parts:
            if op in c.fit:
               out.writerow((c.ref, c.mpn, "Top", c.kind, *map(mm, c.at), c.angle, "THT" if PACKAGES[c.kind].pads[0][-1] else "SMT"))
   (ROOT / "build").mkdir(exist_ok=True)
   with (ROOT / "build" / "land-map.csv").open("w", encoding="utf8", newline="") as f:
      out = csv.writer(f, lineterminator="\n")
      out.writerow(("Reference", "Pin", "Net", "X", "Y", "Drill", "Paste"))
      for fp in board.GetFootprints():
         for pad in fp.Pads():
            pt = pad.GetPosition()
            out.writerow((fp.GetReference(), pad.GetNumber(), pad.GetNetname(), mm(pcbnew.ToMM(pt.x)), mm(pcbnew.ToMM(pt.y)), mm(pcbnew.ToMM(pad.GetDrillSize().x)), int(pad.IsOnLayer(pcbnew.F_Paste))))
      for item in board.GetTracks():
         if isinstance(item, pcbnew.PCB_VIA):
            pt = item.GetPosition()
            out.writerow(("VIA", "", item.GetNetname(), mm(pcbnew.ToMM(pt.x)), mm(pcbnew.ToMM(pt.y)), mm(pcbnew.ToMM(item.GetDrillValue())), 0))


if __name__ == "__main__":
   build()
