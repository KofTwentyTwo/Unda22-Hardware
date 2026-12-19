"""Review the A48 KiCad project and its bounded models in a disposable work tree."""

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
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

import pcbnew

HERE = Path(__file__).resolve().parent
SRC = HERE / "A48"
LOG = logging.getLogger(__name__)
BOARD = "A48.kicad_pcb"
SCHEMATIC = "A48.kicad_sch"
EXPECTED_PARTS = 170
EXPECTED_PINS = 503
EXPECTED_PLACEMENTS = 185
EXPECTED_VIAS = 267
INPUTS = "LIN+ LIN- PGND RIN+ RIN- PGND 12V PGND RUN_H FAULT_N CLIP_OTW_N PGND"
TPA = """G_AB 12V PGND PGND INA INB OC FREQ NC NC DVDD PGND PGND AVDD START INC IND RESET_N FAULT_N VBG CLIP_OTW_N G_CD
BST_D BST_C PGND PGND SW_D SW_D PVDD PVDD PVDD SW_C PGND PGND SW_B PVDD PVDD PVDD SW_A SW_A PGND PGND BST_B BST_A"""
UV = "PVDD NC UV{n} NC NC {clamp} NC PGND CT{n} NC NC NC PGND NC"
PIN_LIMIT_MM = 0.002
PLATE_HEIGHT = 4.0
X_MIN, X_MAX, Y_MIN, Y_MAX = 45, 101, 45, 67
BOARD_BUDGET = 24.4
COPPER_LAYERS = 4
PASTE_FLASHES = 461
WAVEFORM_LIMIT = 3
TEST_FREQUENCY = 1000
REFERENCE = {
   "U1": TPA,
   "U2": "PGND PVDD ENABLE RON FB SAFE_N BST SW PGND",
   "U3": UV.format(n=3, clamp="ENABLE"),
   "U4": UV.format(n=4, clamp="SAFE_N"),
   "U5": "SAFE_N LP2 LNB PGND LPB LN2 SAFE_N 12V",
   "U6": "SAFE_N RP2 RNB PGND RPB RN2 SAFE_N 12V",
   "U7": "CLEAR_N WARN_V3_N ARM_CLK V3 ARMED LOCKED PGND MISSED NC V3 SAMPLE V3 FAULT_V3_N V3",
   "U8": "CMD CMD STOP STOP STOP CLEAR_N PGND MATCH_N CMD LOCKED SAFE_N WATCH MISSED V3",
   "U9": "CLEAR_N PGND SAFE_N NC V3 V3",
   "U10": "12V PGND NC NC V3",
   "U11": "RUN_H PGND ARMED DRIVE V3 CMD",
   "U12": "NC STATUS_OK PGND FAULT_N V3",
   "U13": "PGND PGND SAFE_N STATUS_OK V3 MATCH_N",
   "U14": "FAULT_N PGND CLIP_OTW_N WARN_V3_N V3 FAULT_V3_N",
   "U15": "CLEAR_N PGND LINE_OK WAIT_CT GAP V3",
   "U16": "OPEN PGND RUN_H RUN_DIV V3 OPEN",
   "U17": "NC FILTER PGND LINE_OK V3",
   "R64": "V3 RUN_H",
   "R65": "RUN_H RUN_DIV",
   "R66": "RUN_DIV PGND",
   "R67": "V3 OPEN",
   "R68": "OPEN FILTER",
   "C74": "V3 PGND",
   "C75": "V3 PGND",
   "C76": "FILTER PGND",
   "R50": "RUN_H PGND",
   "R51": "V3 STOP",
   "R52": "V3 CLEAR_N",
   "R53": "V3 SAFE_N",
   "R54": "CMD ARM_RC",
   "R55": "CMD SAMPLE_RC",
   "R56": "CMD WATCH_RC",
   "C66": "ARM_RC PGND",
   "C67": "SAMPLE_RC PGND",
   "C68": "WATCH_RC PGND",
   "C69": "V3 PGND",
   "C70": "V3 PGND",
   "R57": "V3 MATCH_N",
   "C71": "V3 PGND",
   "R58": "V3 GAP",
   "R59": "CMD EDGE",
   "R60": "WAIT_CT V3",
   "C72": "GAP EDGE",
   "C73": "V3 PGND",
   "R61": "ARM_RC ARM_CLK",
   "R62": "SAMPLE_RC SAMPLE",
   "R63": "WATCH_RC WATCH",
   "J1": "PVDD PGND",
   "J2": INPUTS,
   "J3": "LEFT+ LEFT-",
   "J4": "RIGHT+ RIGHT-",
   "H5": "PGND",
   "H6": "PGND",
   "R5": "DRIVE RESET_N",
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
   vias = sum(isinstance(item, pcbnew.PCB_VIA) for item in board.GetTracks())
   require(vias == EXPECTED_VIAS, "Unexpected via count")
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
   report.append(f"KiCad {version} refilled. ERC, DRC, parity clean. {len(board.Zones())} zones. {vias} vias. No DRC exclusions.")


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
   for i, name in enumerate(("LP", "LN", "RP", "RN")):
      speaker = ("LEFT", "RIGHT")[i // 2] + "+-"[i % 2]
      for j, pair in enumerate((f"{speaker} {name}1", f"{name}1 PGND", f"{name}1 {name}2", f"{name}2 {name}B", f"{name}B 12V")):
         expected[f"R{30 + 5 * i + j}"] = pair
   for ref, spec in expected.items():
      for pin, name in enumerate(spec.split(), 1):
         require(nets.get((ref, pin)) == name, f"{ref}.{pin} must be on {name}")


def placement(root: Path, report: Report) -> dict[str, str]:
   """Reconcile the native placement export against all fitted parts and dimensions."""
   records = rows(root / "placement.csv")
   places = {row["Ref"]: row for row in records}
   require(len(records) == len(places) == EXPECTED_PLACEMENTS, "Duplicate or missing placement")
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
   report.append(f"{len(nets)} schematic contacts agree with the pin table. Bridge, bias, UV, AC, LC, interlock and harness maps checked.")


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
   for kind, count in (("PTH", 303), ("NPTH", 4)):
      data = (generated / f"A48-{kind}.drl").read_text(encoding="ascii")
      require("METRIC" in data and len(re.findall(r"^X", data, re.MULTILINE)) == count, kind + " count")
   result = export("step", "-o", "shape.step")
   require(result.count("Adding component ") == EXPECTED_PARTS and "warning" not in result.lower(), "Inspect STEP and KiCad 9 model libraries")
   report.append(f"{len(files)} Gerbers. Profile centerline 145 x 92 mm. {paste} paste flashes. 303 PTH with vias, 4 NPTH. IPC pin map and STEP export checked.")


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


def fault_screen(root: Path, report: Report) -> None:
   """Check differential input sign reversal, 20 Hz onset and conservative driver loads."""
   result = run(root, "ngspice", "-n", "-b", str(HERE / "dc.cir"))
   deck = (HERE / "dc.cir").read_text()
   biased = deck.replace("C54 lp1 ln1 10u", "C54 lp1 ln1 6u").replace("C55 lp2 ln2 1u", "C55 lp2 ln2 0.6u")
   require(biased.count("ln1 6u") == 1 and biased.count("ln2 0.6u") == 1, "Detector capacitance corner")
   (root / "corner.cir").write_text(biased)
   corner = run(root, "ngspice", "-n", "-b", "corner.cir")
   result += "\n" + corner.replace("music_margin", "corner_margin")
   report.append("Ideal differential detector inputs, no propagation, RESET ramp or output disconnect.")
   for name, start, lower, upper, unit in (
      ("corner_margin", 0, 0.02, 0.05, "V at comparator, 60% capacitance"),
      ("music_margin", 0, 0.02, 0.1, "V at comparator"),
      ("pos_trip", 4, 0.04, 0.06, "s after +48 V"),
      ("neg_trip", 8, 0.04, 0.06, "s after -48 V"),
      ("small_trip", 12, 0.30, 0.40, "s after +3 V"),
      ("run_min", 0, 2.3, 2.4, "V at J2.9"),
      ("reset_min", 0, 2.3, 2.4, "V at U1.18"),
   ):
      value = re.search(rf"^{name}\s*=\s*(\S+)", result, re.MULTILINE)
      require(value is not None, "Missing transient measurement " + name)
      measured = float(value.group(1)) - start
      require(lower < measured < upper, f"Transient regression {name} = {measured}")
      report.append(f"  {name}   {measured:.6f} {unit}   regression interval ({lower}, {upper})")


def interlock_screen(root: Path, report: Report) -> None:
   """Check passive edge detector and separate status domains without IC macro-models."""
   result = run(root, "ngspice", "-n", "-b", str(HERE / "interlock.cir"))
   result += "\n" + run(root, "ngspice", "-n", "-b", str(HERE / "open.cir"))
   report.append("Mid-level detector at 3.3 V. Ideal comparator switching, 200 pF line. U17 threshold 1.87 V rising and 0.84 V recovery screen.")
   report.append("CMD falling edge, V3 3.366 V. Ideal status switching, assumed 20 us qualification and 180 ms hold. No IC macro-models.")
   for name, lower, upper, unit in (
      ("open_cmd", 0.63, 0.65, "V at U16.3, open J2.9"),
      ("open_div", 0.11, 0.12, "V at U16.4, open J2.9"),
      ("dirty_cmd", 1.18, 1.21, "V at U16.3 with 28 kohm series contact"),
      ("dirty_div", 0.21, 0.22, "V at U16.4 with 28 kohm series contact"),
      ("dirty_mr", -0.01, 0.01, "V max on U15 MR during resistive restoration"),
      ("edge_filter", 0.23, 0.28, "V on U17.2 during a 50 us sink gap"),
      ("detect_pulse", 490, 530, "us from disconnection to U15 MR low"),
      ("restore_pulse", 55, 80, "us from reconnection to FILTER below 0.84 V"),
      ("restore_cmd", 3.25, 3.3, "V on J2.9 after reconnection"),
      ("gap_peak", 6.0, 6.5, "V at U15.5"),
      ("arm_bleed", 0.004, 0.0042, "A through R61 at rail collapse"),
      ("sample_bleed", 0.004, 0.0042, "A through R62 at rail collapse"),
      ("watch_bleed", 0.004, 0.0042, "A through R63 at rail collapse"),
      ("gap_low", 0.0, 0.8, "V at U15.5"),
      ("gap_pulse", 90, 110, "us below 2.87 V after 5 ms CMD"),
      ("short_pulse", 40, 60, "us below 2.87 V after 30 us CMD"),
      ("short_clock", 0.7, 1.0, "V peak at ARM_CLK after 30 us CMD"),
      ("reject_pulse", 90, 120, "us on FAULT_N without a U1 startup pulse"),
      ("rejoin_clock", 2.02, 3.37, "V minimum on ARM_CLK from 12.2 to 13 ms"),
      ("rejoin_fault", 0, 0.1, "V maximum on FAULT_N from 12.2 to 13 ms"),
      ("fault_high", 2.4, 2.6, "V assumed powered leakage"),
      ("warn_high", 2.7, 2.9, "V assumed powered leakage"),
      ("off_fault", 2.3, 2.4, "V with V3 absent"),
      ("off_warn", 2.6, 2.7, "V with V3 absent"),
   ):
      value = re.search(rf"^{name}\s*=\s*(\S+)", result, re.MULTILINE)
      require(value is not None, "Missing edge measurement " + name)
      measured = float(value.group(1)) * (1e6 if name.endswith("_pulse") else 1)
      require(lower < measured < upper, f"Interlock regression {name} = {measured}")
      report.append(f"  {name}   {measured:.6f} {unit}   regression interval ({lower}, {upper})")


def sequence_screen(report: Report) -> None:
   """Exercise the fitted latch and panel together, beyond the short SPICE transient."""
   suite = unittest.TestLoader().discover(str(HERE), pattern="test_brownout.py")
   result = unittest.TestResult()
   suite.run(result)
   require(result.wasSuccessful() and result.testsRun > 0 and not result.skipped, f"Interlock tests failed or incomplete {result.errors + result.failures}")
   report.append(f"{result.testsRun} interlock regressions matched, including known unsafe cases. Ideal gates, 0.1 ms resolution. Assume U15 detects falling CMD.")
   report.append("Held key, 2 ms startup FAULT, 5 ms RUN then J2.9 alone open 7 ms. No rearm for 180, 300 or 420 ms release delays.")
   report.append("Assume MR asserted by 1 ms of continuous open J2.9. No arm when initially open then rejoined after 12 ms, or after an open longer than the hold.")
   report.append("28 kohm series return for 500 ms followed by good contact. Original divider can arm. Revised divider keeps the stage muted at modeled thresholds.")
   report.append("FAILED safety cases. A forced valid low then high after the inhibit, or an initial open shorter than detection latency, can still arm without a fresh press.")


def checks(out: Path | None) -> Report:
   """Write evidence only to a new output folder on explicit request."""
   report = ["Unda22 A48-02   •   engineering review, no release"]
   with TemporaryDirectory(prefix="a48-") as path:
      work = Path(path) / "A48"
      shutil.copytree(SRC, work, ignore=shutil.ignore_patterns("*.lck", "*-backups", "*.kicad_prl"))
      cad(work, report)
      reconcile(work, report)
      cam(work, report)
      load_screen(work, report)
      fault_screen(work, report)
      interlock_screen(work, report)
      sequence_screen(report)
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
