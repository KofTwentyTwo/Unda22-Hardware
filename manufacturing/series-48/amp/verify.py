"""Review the A48 KiCad project and its two bounded models in a disposable work tree."""

# SPDX-License-Identifier: MIT
import argparse
import csv
import json
import logging
import math
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

import pcbnew

HERE = Path(__file__).resolve().parent
SRC = HERE / "A48"
LOG = logging.getLogger(__name__)
BOARD = "A48.kicad_pcb"
SCHEMATIC = "A48.kicad_sch"
EXPECTED_PARTS = 95
EXPECTED_PINS = 281
INPUTS = "LIN+ LIN- PGND RIN+ RIN- PGND 12V PGND RUN_H FAULT_N CLIP_OTW_N PGND"
TPA = """G_AB 12V PGND PGND INA INB OC FREQ NC NC DVDD PGND PGND AVDD START INC IND RESET_N FAULT_N VBG CLIP_OTW_N G_CD
BST_D BST_C PGND PGND SW_D SW_D PVDD PVDD PVDD SW_C PGND PGND SW_B PVDD PVDD PVDD SW_A SW_A PGND PGND BST_B BST_A"""
UV = "PVDD NC UV{n} NC NC {clamp} NC PGND CT{n} NC NC NC PGND NC"
PIN_LIMIT_MM = 0.002
PLATE_HEIGHT = 4.0
X_MIN, X_MAX, Y_MIN, Y_MAX = 45, 101, 45, 67
BOARD_BUDGET = 24.4
COPPER_LAYERS = 4
PASTE_FLASHES = 242
WAVEFORM_LIMIT = 3
TEST_FREQUENCY = 1000
REFERENCE = {
   "U1": TPA,
   "U2": "PGND PVDD ENABLE RON FB FAULT_N BST SW PGND",
   "U3": UV.format(n=3, clamp="ENABLE"),
   "U4": UV.format(n=4, clamp="FAULT_N"),
   "J1": "PVDD PGND",
   "J2": INPUTS,
   "J3": "LEFT+ LEFT-",
   "J4": "RIGHT+ RIGHT-",
   "H5": "PGND",
   "H6": "PGND",
   "R5": "RUN_H RESET_N",
   "R6": "RESET_N PGND",
   "R3": "OC PGND",
   "R4": "FREQ PGND",
   "R23": "PVDD ENABLE",
   "R24": "PVDD UV3",
   "R25": "UV3 PGND",
   "R26": "PVDD UV4",
   "R27": "UV4 PGND",
   "R20": "SW RAMP",
   "R21": "12V FB",
   "R22": "FB PGND",
   "L5": "SW 12V",
   "C45": "BST SW",
   "C46": "RAMP 12V",
   "C47": "RAMP FB",
}
LANDMARKS = {
   "H1": (5, 5),
   "H2": (140, 5),
   "H3": (140, 87),
   "H4": (5, 87),
   "H5": (50, 56),
   "H6": (96, 56),
   "U1": (73, 56),
   "J1": (128, 6),
   "J2": (42, 84),
   "J3": (53, 6),
   "J4": (93, 6),
}
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
type Nets = dict[tuple[str, int], str]
type Report = list[str]


def require(ok: bool, reason: str) -> None:
   """Fail even when optimizations remove Python assertions."""
   if not ok:
      raise ValueError(reason)


def rows(path: Path) -> list[dict[str, str]]:
   """Read a local CAD table with header names intact."""
   with path.open(encoding="utf-8", newline="") as f:
      return list(csv.DictReader(f))


def run(root: Path, *args: str) -> str:
   """Run installed CAD tools with explicit arguments and no shell."""
   tool = shutil.which(args[0])
   if not tool or args[0] not in ("kicad-cli", "ngspice"):
      raise ValueError("Missing or unexpected tool " + args[0])
   env = os.environ.copy()
   if args[0] == "ngspice":
      # The decks only use native elements. No host code-model loads.
      env["SPICE_SCRIPTS"] = str(root)
      (root / "spinit").write_text("* A48 native elements\n", encoding="utf-8")
   proc = subprocess.run([tool, *args[1:]], cwd=root, env=env, capture_output=True, text=True, check=False, timeout=180)  # noqa: S603
   report = proc.stdout + proc.stderr
   require(proc.returncode == 0 and "Error:" not in report and "Error opening" not in report, report)
   return report


def cad(root: Path, report: Report) -> None:
   """Refill all copper zones, check parity and export the circuit to XML."""
   version = run(root, "kicad-cli", "version").strip()
   require(version == "9.0.8", "Use KiCad 9.0.8")
   rules = json.loads((root / "A48.kicad_pro").read_bytes())["board"]["design_settings"]
   require(not rules["drc_exclusions"] and "ignore" not in rules["rule_severities"].values(), "Inspect changed rule severities and exclusions")
   board = pcbnew.LoadBoard(str(root / BOARD))
   require(board.GetCopperLayerCount() == COPPER_LAYERS, "Four-layer stack")
   for ref, coords in LANDMARKS.items():
      footprint = board.FindFootprintByReference(ref)
      require(footprint is not None, ref)
      at = footprint.GetPosition()
      require((pcbnew.ToMM(at.x), pcbnew.ToMM(at.y)) == coords, "Board datum " + ref)
   pcbnew.ZONE_FILLER(board).Fill(board.Zones())
   pcbnew.SaveBoard(str(root / BOARD), board)
   run(root, "kicad-cli", "sch", "erc", "--severity-all", "--exit-code-violations", "--output", "ERC.txt", SCHEMATIC)
   run(root, "kicad-cli", "pcb", "drc", "--schematic-parity", "--severity-all", "--exit-code-violations", "--output", "DRC.txt", BOARD)
   run(root, "kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", "test.xml", SCHEMATIC)
   run(root, "kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "-o", "top.csv", BOARD)
   report.append(f"KiCad {version} refilled. ERC, DRC, parity clean. {len(board.Zones())} zones. No DRC exclusions.")


def contract(nets: Nets) -> None:
   """Check pin-to-net assignments against TI maps and the agreed harness."""
   expected = REFERENCE.copy()
   for i, (letter, speaker, signal) in enumerate(zip("ABCD", ["LEFT-", "LEFT+", "RIGHT-", "RIGHT+"], ["LIN+", "LIN-", "RIN+", "RIN-"], strict=True)):
      expected[f"L{i + 1}"] = f"SW_{letter} {speaker}"
      expected[f"C{i + 9}"] = f"BST_{letter} SW_{letter}"
      expected[f"C{i + 21}"] = f"{signal} AC{letter}"
      expected[f"R{i + 11}"] = f"AC{letter} IN{letter}"
      expected[f"C{i + 29}"] = f"{speaker} PGND"
      expected[f"C{i + 33}"] = f"{speaker} PGND"
      expected[f"C{i + 37}"] = f"{speaker} Z{letter}"
      expected[f"R{i + 15}"] = f"Z{letter} PGND"
   for n in range(1, 9):
      expected[f"C{n}"] = "PVDD PGND"
   for ref, spec in expected.items():
      for pin, name in enumerate(spec.split(), 1):
         require(nets.get((ref, pin)) == name, f"{ref}.{pin} must be on {name}")


def placement(root: Path, report: Report) -> dict[str, str]:
   """Reconcile the native placement export against all fitted parts and dimensions."""
   records = rows(root / "placement.csv")
   places = {row["Ref"]: row for row in records}
   require(len(records) == len(places), "Duplicate placement")
   for ref, (x, y) in LANDMARKS.items():
      row = places[ref]
      require((float(row["X_mm"]), float(row["Y_mm"])) == (x, y), f"Mechanical datum {ref}")
   raised = []
   for ref, row in places.items():
      x, y, w, h, z = (float(row[k]) for k in ("X_mm", "Y_mm", "Body_W_mm", "Body_D_mm", "Height_budget_mm"))
      if int(row["Angle_ccw_deg"]) % 180:
         w, h = h, w
      require(z < BOARD_BUDGET, f"Cover clash {ref}")
      if x + w / 2 > X_MIN and x - w / 2 < X_MAX and y + h / 2 > Y_MIN and y - h / 2 < Y_MAX:
         require(z < PLATE_HEIGHT, f"Spreader plate clash {ref}")
         raised.append(z)
   order = {}
   for group in rows(root / "BOM.csv"):
      designators = group["Refs"].split()
      require(len(set(designators)) == len(designators) == int(group["Count"]), "Quantity " + group["Refs"])
      for ref in designators:
         require(ref not in order and group["MPN"] == places[ref]["MPN"], "Code " + ref)
         order[ref] = group
   top = rows(root / "top.csv")
   require(len(top) == len(order) == EXPECTED_PARTS and set(order) == {r["Ref"] for r in top}, "Assembly population")
   for r in top:
      ref = r["Ref"]
      row = places[ref]
      require((r["Val"], r["Package"], r["Side"]) == (order[ref]["Value"], order[ref]["Footprint"], "top"), "Assembly type " + ref)
      require((float(r["PosX"]), -float(r["PosY"]), float(r["Rot"]) % 360) == (float(row["X_mm"]), float(row["Y_mm"]), float(row["Angle_ccw_deg"])), "Assembly position " + ref)
   report.append(f"{len(top)} parts. {len(places)} placements including mechanical features. Maximum component budget under plate {max(raised):.2f} mm.")
   return {ref: row["MPN"] for ref, row in places.items()}


def reconcile(root: Path, report: Report) -> None:
   """Read the locally exported schematic, rather than trusting input tables."""
   codes = placement(root, report)
   tree = ET.parse(root / "test.xml")  # noqa: S314
   names = {c.attrib["ref"]: c.findtext("fields/field[@name='MPN']") for c in tree.findall("components/comp")}
   require(names == codes, "Schematic MPN mismatch")
   nets: Nets = {}
   for node in tree.findall("nets/net"):
      label = node.attrib["name"].removeprefix("/")
      for pin in node.findall("node"):
         key = (pin.attrib["ref"], int(pin.attrib["pin"]))
         require(key not in nets, "Duplicated pin " + str(key))
         nets[key] = "NC" if label.startswith("unconnected-") else label
   pinmap = rows(root / "pins.csv")
   require(len(nets) == len(pinmap) == EXPECTED_PINS, "Unexpected pin count")
   require(nets == {(r["Ref"], int(r["Pin"])): r["Net"] for r in pinmap}, "Pin table differs from native schematic")
   contract(nets)
   report.append(f"{len(nets)} schematic contacts agree with the pin table. Bridge, bias, UV, AC, LC and harness maps checked.")


def ipcd(root: Path) -> None:
   """Check the tooling netlist after Y inversion and IPC-D-356 end truncation."""
   pins = {(r["Ref"], int(r["Pin"])): r for r in rows(root / "pins.csv")}
   for line in (root / "pads.d356").read_text(encoding="ascii").splitlines():
      if not line.startswith(("317", "327")) or line[20:26].strip() == "VIA":
         continue
      key = (line[20:26].strip(), int(line[27:31].strip()))
      row = pins.pop(key)
      name = row["Net"]
      if name == "NC":
         require("PAD" in line[3:20] and not line[3:20].startswith("/"), "NC " + str(key))
      else:
         require(line[3:20].strip() == "/" + name, "IPC net " + str(key))
      position = re.search(r"X([+-]\d{6})Y([+-]\d{6})", line)
      if not position:
         raise ValueError("Missing coordinate " + line)
      x, y = map(int, position.groups())
      require(abs(0.00254 * x - float(row["X_mm"])) < PIN_LIMIT_MM and abs(0.00254 * y + float(row["Y_mm"])) < PIN_LIMIT_MM, "IPC location " + str(key))
   require(not pins, "Missing IPC contacts")


def cam(root: Path, report: Report) -> None:
   """Reopen review-only CAM outputs, including drill split and profile centerline."""

   def export(kind: str, *options: str) -> str:
      return run(root, "kicad-cli", "pcb", "export", kind, *options, BOARD)

   export("gerbers", "--layers", LAYERS, "--no-protel-ext", "-o", "cam/")
   export("drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th", "-o", "cam/")
   export("ipcd356", "-o", "pads.d356")
   ipcd(root)
   generated = root / "cam"
   job = json.loads((generated / "A48-job.gbrjob").read_bytes())
   files = {item["Path"] for item in job["FilesAttributes"]}
   require(files == {"A48-" + layer.replace(".", "_") + ".gbr" for layer in LAYERS.split(",")}, "Gerber set")
   for name in files:
      data = (generated / name).read_text(encoding="utf-8")
      require("%MOMM*%" in data and data.rstrip().endswith("M02*"), name)
   edges = (generated / "A48-Edge_Cuts.gbr").read_text(encoding="utf-8")
   require(re.findall(r"^X.*", edges, re.MULTILINE) == ["X0Y0D02*", "X145000000Y0D01*", "X145000000Y-92000000D01*", "X0Y-92000000D01*", "X0Y0D01*"], "Profile differs")
   paste = (generated / "A48-F_Paste.gbr").read_text(encoding="utf-8").count("D03*")
   require(paste == PASTE_FLASHES, "Check stencil and U2 EP windows")
   for kind, count in (("PTH", 172), ("NPTH", 4)):
      data = (generated / f"A48-{kind}.drl").read_text(encoding="ascii")
      require("METRIC" in data and len(re.findall(r"^X", data, re.MULTILINE)) == count, kind + " count")
   result = export("step", "-o", "shape.step")
   require(result.count("Adding component ") == EXPECTED_PARTS and "warning" not in result.lower(), "Inspect STEP and KiCad 9 model libraries")
   report.append(f"{len(files)} Gerbers. Profile centerline 145 x 92 mm. {paste} paste flashes. 172 PTH with vias, 4 NPTH. IPC pin map and STEP export checked.")


def load_screen(root: Path, report: Report) -> None:
   """Read each ngspice sweep and check gain at the exact 1 kHz sample."""
   run(root, "ngspice", "-n", "-b", str(HERE / "bridge.cir"))
   for load in ("4", "8", "1e9"):
      sweep = [tuple(map(float, line.split())) for line in (root / ("load" + load + ".dat")).read_text().splitlines()[1:]]
      gain = next(g for f, g, _ in sweep if f == TEST_FREQUENCY)
      peak = max(sweep, key=lambda point: point[1])
      report.append(f"{load} ohm   1 kHz gain {gain:.4f} dB   sampled peak {peak[1] - gain:+.3f} dB at {peak[0]:.0f} Hz relative to 1 kHz.")
      if load == "1e9":
         continue
      target = {"4": 150, "8": 100}[load]
      ratio = 10 ** (gain / 20)
      drive = math.sqrt(target * float(load)) / ratio
      power = (2.392 * ratio) ** 2 / float(load)
      require(math.isclose(gain, {"4": 20.97056, "8": 21.20098}[load], abs_tol=0.001), "Check model values")
      report.append(f"  {target} W needs {drive:.4f} Vrms differential. At 2.392 Vrms requested {power:.2f} W before clipping, rating and thermal limits.")
   result = run(root, "ngspice", "-n", "-b", str(HERE / "carrier.cir"))
   for name, unit in (("ripple_a", "A pp"), ("ripple_v", "V pp"), ("load_v", "Vrms"), ("snubber_w", "W")):
      value = re.search(rf"^{name}\s*=\s*(\S+)", result, re.MULTILINE)
      if not value or not 0 < float(value.group(1)) < WAVEFORM_LIMIT:
         raise ValueError("Inspect carrier model " + name)
      report.append(f"48 V PWM   {name}   {float(value.group(1)):.6f} {unit}")


def checks(out: Path | None) -> Report:
   """Write evidence only to a new output folder on explicit request."""
   report = ["Unda22 A48-01   •   engineering review, no release"]
   with TemporaryDirectory(prefix="a48-") as path:
      work = Path(path) / "A48"
      shutil.copytree(SRC, work, ignore=shutil.ignore_patterns("*.lck", "*-backups", "*.kicad_prl"))
      cad(work, report)
      reconcile(work, report)
      cam(work, report)
      load_screen(work, report)
      if out:
         out.mkdir(parents=True, exist_ok=False)
         for name in ("ERC.txt", "DRC.txt"):
            shutil.copyfile(work / name, out / name)
         (out / "analysis.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
   return report


if __name__ == "__main__":
   logging.basicConfig(format="%(message)s", level=logging.INFO)
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--reports", type=Path, help="new directory for ERC, DRC and analysis text")
   for entry in checks(parser.parse_args().reports):
      LOG.info("%s", entry)
