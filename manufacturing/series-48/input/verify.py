"""Recheck the two A1 projects and simulate in disposable copies. MIT, 2026-12-18."""

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

import pcbnew
from test_input import MAIN, PANEL, ROOT, SOURCE_RMS, STAGE_GAIN_DB, InputContract, indexed, nets, records, threshold, transfer

Point = tuple[int, int]
Drill = tuple[int, int, int]
Pad = tuple[str, str, str, int, int]
DIMS = {MAIN: (118, 31, 4), PANEL: (46, 19, 2)}
NM = 1_000_000
LOAD_TARGETS = {4: 150, 8: 100}
AC_POINTS = 121
AC_ERROR_LIMIT = 0.001
FLASH = re.compile(r"X(-?\d+)Y(-?\d+)D03\*")


def require(condition: bool, detail: str) -> None:
   """Keep acceptance checks active even under optimized Python."""
   if not condition:
      raise ValueError(detail)


def tool(work: Path, name: str, *args: str) -> str:
   """Use the local toolchain and reject process errors and model load failures."""
   executable = shutil.which(name)
   if not executable:
      raise FileNotFoundError(name)
   env = os.environ.copy()
   if name == "ngspice":
      # No XSPICE devices. Keep absolute paths from a system spinit out of a relocatable toolchain.
      (work / "spinit").write_text("* Linear elements and dependent sources only\n")
      env["SPICE_SCRIPTS"] = str(work)
   proc = subprocess.run([executable, *args], cwd=work, capture_output=True, text=True, check=False, env=env, timeout=180)  # noqa: S603 - fixed local CAD commands without a shell
   if proc.returncode or "error" in proc.stderr.lower():
      raise RuntimeError(f"{name} {args}\n{proc.stdout}\n{proc.stderr}")
   return proc.stdout.strip()


def coordinate(x: str, y: str) -> Point:
   """Convert KiCad Gerber 4.6 to PCB coordinates in nanometres."""
   return int(x), -int(y)


def copper(data: str) -> Counter[Pad]:
   """Count X2 component flashes with each pad, net and exact location."""
   require("%FSLAX46Y46*%" in data and "%MOMM*%" in data, "Expected absolute 4.6 mm")
   result: Counter[Pad] = Counter()
   ref = pin = net = ""
   for line in data.splitlines():
      if line.startswith("%TO.P,"):
         ref, pin = line[6:-2].split(",")[:2]
      elif line.startswith("%TO.N,"):
         net = line[6:-2]
      elif line == "%TD*%":
         ref = pin = net = ""
      elif ref and pin and (flash := FLASH.fullmatch(line)):
         result[(ref, pin, net, *coordinate(*flash.groups()))] += 1
   return result


def drills(data: str) -> Counter[Drill]:
   """Read metric Excellon hits by tool diameter and absolute centre."""
   require("METRIC" in data and "G90" in data, "Expected absolute metric drills")
   diameters = {}
   result: Counter[Drill] = Counter()
   tool_id = ""
   for line in data.splitlines():
      if match := re.fullmatch(r"(T\d+)C([0-9.]+)", line):
         diameters[match[1]] = round(float(match[2]) * NM)
      elif line in diameters:
         tool_id = line
      elif hit := re.fullmatch(r"X([-0-9.]+)Y([-0-9.]+)", line):
         result[(round(float(hit[1]) * NM), -round(float(hit[2]) * NM), diameters[tool_id])] += 1
   return result


def compare_netlist(work: Path) -> None:
   """Compare local schematic export with every BOM pin, value, MPN and land."""
   bom = indexed(work.name)
   xml = ElementTree.parse(work / "net.xml")  # noqa: S314 - locally generated KiCad netlist
   parts = {entry.attrib["ref"]: entry for entry in xml.findall("./components/comp")}
   require(parts.keys() == bom.keys(), "Schematic references differ from BOM")
   expected = {}
   for ref, node in parts.items():
      row = bom[ref]
      mpn = node.findtext("./fields/field[@name='MPN']") or ""
      require(row["MPN"] == mpn and node.findtext("value") == row["Value"], f"{ref} part mismatch")
      require(node.findtext("footprint") == "Series48:" + row["Land"], f"{ref} land mismatch")
      for number, net in enumerate(nets(row), 1):
         expected[(ref, str(number))] = net
   actual = {}
   for net_node in xml.findall("./nets/net"):
      for pin in net_node.findall("node"):
         key = (pin.attrib["ref"], pin.attrib["pin"])
         net = net_node.attrib["name"]
         actual[key] = "NC" + key[1] if net.startswith("unconnected-") else net.removeprefix("/")
   require(actual == expected, "Schematic pin map mismatch")


def cam_audit(work: Path, board: pcbnew.BOARD) -> list[str]:
   """Check X2 pin locations and paste, plated and nonplated drills and the profile."""
   name = work.name
   cam = work / "cam"
   width, height, layers = DIMS[name]
   placements = indexed(name, "placement.csv")
   specs = json.loads((cam / f"{name}-job.gbrjob").read_text())["GeneralSpecs"]
   require((specs["LayerNumber"], specs["BoardThickness"], specs["Finish"]) == (layers, 1.6, "ENIG"), "Job stack")
   front = Counter()
   paste = Counter()
   hits = {"PTH": Counter(), "NPTH": Counter()}
   references = set()
   for component in board.GetFootprints():
      ref = component.GetReference()
      references.add(ref)
      placement = placements[ref]
      location = component.GetPosition()
      origin = tuple(round(float(placement[f"Origin{axis}_mm"]) * NM) for axis in ("X", "Y"))
      require((location.x, location.y) == origin and component.GetOrientationDegrees() == float(placement["CCW_deg"]), f"{ref} placement")
      require(component.GetLayer() == pcbnew.F_Cu and placement["Face"] == "F", f"{ref} on unexpected side")
      for pad in component.Pads():
         point = pad.GetPosition()
         if pad.GetNumber():
            front[(ref, pad.GetNumber(), pad.GetNetname(), point.x, point.y)] += 1
         if pad.GetDrillSize().x:
            plating = "NPTH" if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH"
            hits[plating][(point.x, point.y, pad.GetDrillSize().x)] += 1
         else:
            paste[(point.x, point.y)] += 1
   require(references == placements.keys(), "Placement references")
   vias = [track for track in board.GetTracks() if isinstance(track, pcbnew.PCB_VIA)]
   for via in vias:
      point = via.GetPosition()
      hits["PTH"][(point.x, point.y, via.GetDrillValue())] += 1
   exported = copper((cam / f"{name}-F_Cu.gtl").read_text())
   require(exported == front, f"Copper mismatch {list((front - exported).items())[:3]} {list((exported - front).items())[:3]}")
   apertures = Counter(coordinate(x, y) for x, y in FLASH.findall((cam / f"{name}-F_Paste.gtp").read_text()))
   require(apertures == paste, "Paste aperture locations")
   for plating, expected in hits.items():
      actual = drills((cam / f"{name}-{plating}.drl").read_text())
      require(actual == expected, f"{plating} hit mismatch")
   edges = (cam / f"{name}-Edge_Cuts.gm1").read_text()
   profile = [coordinate(x, y) for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D0[12]\*", edges)]
   require(profile == [(0, 0), (width * NM, 0), (width * NM, height * NM), (0, height * NM), (0, 0)], "Outline centreline")
   return [
      f"{name} A1   {width} x {height} x 1.60 mm   {layers} layers   {len(references)} references",
      "ERC, refilled DRC and parity, schematic vs BOM, placement vs PCB passed",
      f"X2 pin flashes {front.total()}, paste {paste.total()}, PTH {hits['PTH'].total()} including {len(vias)} vias, NPTH {hits['NPTH'].total()}",
      "All exported counts, pin names, XY positions, drill diameters and closed profile match checkout.",
   ]


def check_project(folder: Path, record: bool) -> list[str]:
   """Run all KiCad checks in a disposable directory on newly refilled zones."""
   name = folder.name
   shutil.copytree(ROOT / name, folder)
   project = json.loads((folder / f"{name}.kicad_pro").read_text())
   settings = project["board"]["design_settings"]
   require(not settings["drc_exclusions"] and "ignore" not in settings["rule_severities"].values(), "Review excluded checks")
   pcb = f"{name}.kicad_pcb"
   sch = f"{name}.kicad_sch"
   board = pcbnew.LoadBoard(str(folder / pcb))
   pcbnew.ZONE_FILLER(board).Fill(board.Zones())
   pcbnew.SaveBoard(str(folder / pcb), board)
   tool(folder, "kicad-cli", "sch", "erc", "--severity-all", "--exit-code-violations", "-o", "ERC.rpt", sch)
   tool(folder, "kicad-cli", "pcb", "drc", "--schematic-parity", "--severity-all", "--exit-code-violations", "-o", "DRC.rpt", pcb)
   tool(folder, "kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", "net.xml", sch)
   compare_netlist(folder)
   layers = ("F.Cu,In1.Cu,In2.Cu" if name == MAIN else "F.Cu") + ",B.Cu,F.Paste,F.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
   tool(folder, "kicad-cli", "pcb", "export", "gerbers", "--layers", layers, "-o", "cam/", pcb)
   tool(folder, "kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm", "--excellon-separate-th", "-o", "cam/", pcb)
   result = cam_audit(folder, board)
   if record:
      for report in ("ERC.rpt", "DRC.rpt"):
         shutil.copyfile(folder / report, ROOT / "checks" / f"{name}-{report}")
   return result


def check_model(folder: Path) -> list[str]:
   """Compare the one-pole ngspice deck to ideal complex algebra over 10 Hz to 100 kHz."""
   shutil.copyfile(ROOT / "line.cir", folder / "line.cir")
   output = tool(folder, "ngspice", "-n", "-b", "line.cir")
   rows = [tuple(map(float, row.split())) for row in (folder / "response.dat").read_text().splitlines()[1:]]
   require(len(rows) == AC_POINTS and math.isclose(rows[-1][0], 100000), "Incomplete AC sweep")
   error = max(abs(model / expected - 1) for hz, *values in rows for model, expected in zip(values, transfer(hz), strict=True))
   require(error < AC_ERROR_LIMIT, f"Analytic mismatch {error}")
   mid = rows[60][2]
   gain = 20 * math.log10(mid / SOURCE_RMS) + STAGE_GAIN_DB
   result = [
      f"{output.splitlines()[-1]}, 121 points, 10 Hz to 100 kHz, maximum relative error {error:.7f} (limit 0.001)",
      "Hz           J2 Vrms      die Vrms    source load ohm   relative dB",
   ]
   result.extend(f"{hz:10.2f}   {jack:9.5f}    {die:9.5f}     {load:9.2f}      {20 * math.log10(die / mid):+.4f}" for hz, jack, die, load, _ in (rows[i] for i in (0, 9, 30, 60, 90, 99, 120)))
   result.extend(
      (
         f"Estimated net gain {gain:.4f} dB, ideal requested output {mid * 10 ** (STAGE_GAIN_DB / 20):.4f} Vrms at 1 kHz",
         f"Slow UVLO, estimated falling floor {threshold(1.15, -1):.4f} V > 10.8 V, rising ceiling {threshold(1.157, 1):.4f} V < 11.4 V",
         "Assumed effective CT >= 0.60 uF gives >= 0.52 s inhibit, criterion 0.30 s.",
      )
   )
   return result + paired_model(folder)


def sensitivity(folder: Path, series: int, source: float, *, high_gain: bool) -> float:
   """Return differential drive before the 47 ohm output resistors in the stage model."""
   tolerance = 0.0025 if high_gain else 0.0
   fitted = {
      "Rsrc": source,
      "R12": series * (1 - tolerance),
      "R13": 23700 * (1 + tolerance),
      "R14": 10000 * (1 - tolerance),
      "R15": 10000 * (1 + tolerance),
   }
   lines = (ROOT / "line.cir").read_text().splitlines()
   for number, line in enumerate(lines):
      tokens = line.split()
      if tokens[0] in fitted:
         lines[number] = " ".join([*tokens[:3], str(fitted[tokens[0]])])
   (folder / "option.cir").write_text("\n".join(lines) + "\n")
   tool(folder, "ngspice", "-n", "-b", "option.cir")
   values = (folder / "response.dat").read_text().splitlines()[61].split()
   require(math.isclose(float(values[0]), 1000), "Missing 1 kHz option data")
   drive = float(values[-1])
   if not high_gain:
      require(math.isclose(drive, transfer(1000, source=source, series_r=series)[-1], rel_tol=AC_ERROR_LIMIT), "Variant analytic check")
   return drive


def paired_model(folder: Path) -> list[str]:
   """Feed A48's 1 Vrms differential normalization exactly once at its source."""
   shutil.copyfile(ROOT.parent / "amp" / "bridge.cir", folder / "bridge.cir")
   tool(folder, "ngspice", "-n", "-b", "bridge.cir")
   gains = {}
   for load in (4, 8):
      result = (folder / f"load{load}.dat").read_text().splitlines()[1:]
      gains[load] = next(float(row.split()[1]) for row in result if math.isclose(float(row.split()[0]), 1000))
   lines = ["", "Loaded A48 model at 1 kHz, 2 Vrms source at full LEVEL. Values are linear demands.", "Build   source ohm    drive Vrms   load ohm   gain dB   output Vrms   W/ch   input for 100 W at 8 or 150 W at 4"]
   for row in records(ROOT / "assembly-variants.csv"):
      series = int(row["Resistance_ohm"])
      for source in (100.0, 0.001):
         drive = sensitivity(folder, series, source, high_gain=False)
         for load, gain in gains.items():
            voltage = drive * 10 ** (gain / 20)
            watts = voltage**2 / load
            target = LOAD_TARGETS[load]
            required = SOURCE_RMS * math.sqrt(target / watts)
            lines.append(f"{row['Assembly']:>4}    {source:10.3f}    {drive:10.4f}    {load:6}    {20 * math.log10(voltage / SOURCE_RMS):7.3f}   {voltage:10.3f}    {watts:6.2f}   {required:7.4f} Vrms")
   for name, series, limit in (("A4", 20000, LOAD_TARGETS[4]), ("A4L", 30100, 100)):
      corner = sensitivity(folder, series, 0.001, high_gain=True)
      power = (corner * 10 ** (gains[4] / 20)) ** 2 / 4
      require(power < limit, f"{name} high-gain resistor corner exceeds modeled {limit} W target")
      lines.append(f"{name} high-gain resistor corner at 1 mOhm source, 2.0 Vrms, 4 ohm load = {power:.3f} W/ch. No IC gain spread, clipping or limiting model.")
   return lines


def manifest() -> str:
   """Hash checked inputs with line endings normalized for cross-platform worktrees."""
   files = [ROOT / name for name in ("verify.py", "test_input.py", "line.cir", "assembly-variants.csv")]
   files.extend([ROOT.parent / "amp" / "bridge.cir", ROOT.parent / "amp" / "A48" / "pins.csv", ROOT.parents[2] / "hardware" / "boards" / "LevelCard" / "contacts.csv"])
   for name in (MAIN, PANEL):
      files.extend(path for path in (ROOT / name).rglob("*") if path.is_file() and path.suffix not in (".kicad_prl", ".lck"))
   return "".join(f"{hashlib.sha256(path.read_text(encoding='utf-8').encode()).hexdigest()}  {path.relative_to(ROOT.parents[2]).as_posix()}\n" for path in sorted(files, key=lambda x: x.as_posix()))


def main() -> None:
   """Run checks and optionally refresh the checked evidence."""
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--record", action="store_true", help="Update local evidence after a reviewed design change")
   record = parser.parse_args().record
   tests = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(InputContract))
   require(tests.wasSuccessful(), "Electrical host checks")
   checks = ROOT / "checks"
   if record:
      checks.mkdir(exist_ok=True)
   digest = manifest()
   if not record:
      require(digest == (checks / "inputs.sha256").read_text(), "Changed checked inputs. Review and refresh evidence.")
   with tempfile.TemporaryDirectory() as temp:
      work = Path(temp)
      version = tool(work, "kicad-cli", "version")
      result = [f"Unda22 48 V Amp   /   A1 input   /   HOLD   /   KiCad {version}", f"Host checks passed {tests.testsRun}", ""]
      for name in (MAIN, PANEL):
         result.extend(check_project(work / name, record))
         result.append("")
      result.extend(check_model(work))
   result.append("Calculations and CAD only. No supplier preview, physical build, power, thermal, acoustic or EMC qualification.")
   report = "\n".join(result) + "\n"
   if record:
      (checks / "inputs.sha256").write_text(digest)
      (checks / "inspection.txt").write_text(report)
   sys.stdout.write(report)


if __name__ == "__main__":
   main()
