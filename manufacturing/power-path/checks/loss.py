"""Reconstruct both emitted copper faces and account for the whole J7 loop."""

import argparse
import csv
import io
import json
import math
import re
from pathlib import Path
from typing import NamedTuple

KIT = Path(__file__).resolve().parents[1]
ROOT = KIT.parents[1]
BRIDGE = KIT / "bridge"
SPANS = {"AmpDesk": 47.65, "AmpRack": 220.0}
RAILS = ("AMP_12", "AMP_RET")
CURRENT_A = 1.6
CONTACTS = 4
RESERVE = 15.0
COPPER_LIMIT = 40.0
CONTACT_LIMIT = 10.0
GUARD_LIMIT = 30.0
DROP_LIMIT = 200.0
MIN_INLET = 12.10
BOARD_LIMIT = 0.40
LOW_J7 = MIN_INLET - BOARD_LIMIT
VH_AFTER_TEST = 2 * 20.0
COPPER_RHO = 0.017241
ALPHA = 0.00393
HEADER = ("span", "case", "copper_C", "faces_counted", "tracks_mohm", "barrels_mohm", "spreading_allowance_mohm", "copper_total_mohm", "per_post_mohm", "guard_incl_joints_mohm", "reserve_or_legacy_pair_mohm", "loop_mohm", "drop_mV", "remaining_mV", "low_receiver_V", "decision")
Point = tuple[int, int]
Segment = tuple[Point, Point, float]


def require(check: bool, reason: str) -> None:
   """Fail closed even under python -O."""
   if not check:
      raise ValueError(reason)


def pads_and_paths(name: str, net: str) -> tuple[dict[str, Point], list[Segment]]:
   """Express the production drawing separately from the KiCad generator, X/Y in nm."""
   require(net in RAILS, "Unknown polarity")
   first = net == RAILS[0]
   pin = "1" if first else "2"
   if name == "AmpPort":
      y = 14750000 if first else 8250000
      a = (25050000 if first else 31550000, y)
      b = (11300000 if first else 45300000, y)
      return {"J1," + pin: a, "W" + pin + ",1": b}, [(a, b, 3.6)]
   require(name in SPANS, "Unknown span")
   x = 12750000 if first else 19250000
   y = 6750000 if first else 13250000
   if name == "AmpDesk":
      a, b, c, d = (x, y), (x, 24000000), (x, 43650000), (x, y + 47650000)
   else:
      x -= 1000000
      a, b, c, d = (x, y), (29000000, y), (221000000, y), (x + 220000000, y)
   return {"J1," + pin: a, "J2," + pin: d}, [(a, b, 3.6), (b, c, 6.0), (c, d, 3.6)]


def drawing(name: str) -> tuple[dict, list]:
   """Derive the expected set once. Each element must be consumed exactly once."""
   expected = {}
   paths = []
   for rail in RAILS:
      pads, traces = pads_and_paths(name, rail)
      expected.update({key: (rail, p, 7.5 if key.startswith("J") else 3.2) for key, p in pads.items()})
      paths.extend((rail, *trace) for trace in traces)
   return expected, paths


def extract(name: str, side: str, data: str) -> list[Segment]:
   """Accept only these KiCad X2 flashes and strokes. Use their actual centerlines."""
   lines = data.splitlines()
   header = "L1,Top" if side == "F" else "L2,Bot"
   require(lines and lines[-1] == "M02*" and lines.count("M02*") == 1, "Missing or early termination")
   require([s for s in lines if s.startswith("%TF.FileFunction,")] == [f"%TF.FileFunction,Copper,{header}*%"], "Layer")
   for item in ("%MOMM*%", "%FSLAX46Y46*%", "%LPD*%", "%TF.FilePolarity,Positive*%"):
      require(lines.count(item) == 1, "Units or format")
   expected, paths = drawing(name)
   diameters = {}
   segments = []
   pin = net = ""
   width = 0.0
   pos = None
   for line in lines:
      if line.startswith(("%TF.", "%TA.", "G04 ")) or line in ("%MOMM*%", "%FSLAX46Y46*%", "G01*", "%LPD*%", "M02*"):
         continue
      if line == "%TD*%":
         net = pin = ""
      elif match := re.fullmatch(r"%ADD(\d+)C,([.\d]+)\*%", line):
         require(match[1] not in diameters, "Reused aperture")
         diameters[match[1]] = float(match[2])
      elif match := re.fullmatch(r"D(\d+)\*", line):
         width = diameters[match[1]]
      elif match := re.fullmatch(r"%TO\.P,([JW][12],[12])\*%", line):
         pin = match[1]
      elif match := re.fullmatch(r"%TO\.N,/(AMP_12|AMP_RET)\*%", line):
         net = match[1]
      elif match := re.fullmatch(r"X(\d+)Y-(\d+)D0([123])\*", line):
         point = (int(match[1]), int(match[2]))
         require(net in RAILS and width > 0, "Missing copper attribution")
         if match[3] == "3":
            require(expected.pop(pin, None) == (net, point, width), "Land, position or polarity")
         elif match[3] == "1":
            require((net, pos, point, width) in paths, "Unexpected route, net, width or break")
            paths.remove((net, pos, point, width))
            segments.append((pos, point, width))
         pos = point
      else:
         raise ValueError("Unreviewed plot command " + line)
   require(not expected and not paths, "Incomplete electrical image")
   return segments


def board(name: str) -> list[Segment]:
   """Require both rail layers to match before counting even one of them."""
   layers = []
   for side, suffix in (("F", "gtl"), ("B", "gbl")):
      path = BRIDGE / name / "fabrication" / f"{name}-{side}_Cu.{suffix}"
      layers.append(extract(name, side, path.read_text(encoding="ascii")))
   require(layers[0] == layers[1], "Copper face mismatch")
   return layers[0]


class Condition(NamedTuple):
   """Independent stress cases for the same route."""

   name: str
   hot: bool
   faces: int
   post: float
   guard: float
   extra: float
   decision: str


def loop(segments: list[Segment], case: Condition) -> list:
   """Compute one outbound and return path. Additional allowances are assumptions."""
   _, hot, faces, post, guard, extra, _ = case
   require(faces in (1, 2) and post > 0 and guard > 0 and extra >= RESERVE, "Invalid model inputs")
   temp, thick, loss = (85, 0.090, 0.15) if hot else (20, 0.105, 0)
   sheet = COPPER_RHO * (1 + ALPHA * (temp - 20))
   tracks = sum(math.dist(a, b) / 1e6 / (w - loss) for a, b, w in segments) * sheet / (thick * faces)
   # Charge one full barrel traversal for all four W ends and eight post lands.
   # Use thin-wall area at finished inner diameter, ignoring the extra wall annulus.
   barrels = sheet * 1.70 * (4 / 1.45 + 8 / 3.55) / (math.pi * 0.025)
   spreading = 4.0
   copper = tracks + barrels + spreading
   total = copper + CONTACTS * post + guard + extra
   drop = CURRENT_A * total
   inside = copper <= COPPER_LIMIT and post <= CONTACT_LIMIT and guard <= GUARD_LIMIT and extra <= RESERVE and drop <= DROP_LIMIT
   return [temp, faces, tracks, barrels, spreading, copper, post, guard, extra, total, drop, DROP_LIMIT - drop, LOW_J7 - drop / 1000, "unverified" if inside else "reject"]


def report() -> str:
   """Tie the allocation to the published system and protection study."""
   system = json.loads((ROOT / "hardware/system.json").read_bytes())
   require(system["modules"]["Amp"] == [2, "J7", 1600], "Amp allocation changed")
   rules = system["distribution"]
   require(rules["power_J1_V"] == [MIN_INLET, 12.45] and rules["board_drop_max_V"] == BOARD_LIMIT and rules["branch_loop_drop_max_V"] == DROP_LIMIT / 1000 and rules["shared_power_authorized"] is False, "Unreviewed power contract")
   register = json.loads((ROOT / "design/industrial/dock.json").read_bytes())
   require(register["deskStep"] == SPANS["AmpDesk"] and register["pitch"] * 2 == SPANS["AmpRack"], "Pitch mismatch")
   result = (KIT / "protection/results.txt").read_text(encoding="utf-8")
   readings = re.findall(r"^protection_mohm (\d+\.\d+)$", result, re.MULTILINE)
   require(len(readings) == 1, "Missing or ambiguous protection total")
   guard = float(readings[0])
   require(0 < guard <= GUARD_LIMIT, "Protection outside allocation")
   with (ROOT / "hardware/boards/Power/BOM.csv").open(encoding="utf-8", newline="") as source:
      original = {r["Part number"] for r in csv.DictReader(source) if r["Refs"] == "J7"}
   require(original == {"S2P-VH(LF)(SN)", "VHR-2N"}, "Review legacy VH sensitivity")
   stream = io.StringIO()
   writer = csv.writer(stream, lineterminator="\n")
   writer.writerow(HEADER)
   ports = board("AmpPort") * 2
   for span in SPANS:
      segments = ports + board(span)
      for case in (
         Condition("nominal", False, 2, 10.0, guard, RESERVE, "unverified"),
         Condition("hot", True, 2, 10.0, GUARD_LIMIT, RESERVE, "unverified"),
         Condition("one_face", True, 1, 10.0, GUARD_LIMIT, RESERVE, "unverified"),
         Condition("contact_drift", True, 1, 15.0, GUARD_LIMIT, RESERVE, "reject"),
         Condition("legacy_j7", True, 1, 10.0, GUARD_LIMIT, VH_AFTER_TEST, "reject"),
      ):
         values = loop(segments, case)
         require(values[-1] == case.decision, f"{span} {case} allocation changed")
         writer.writerow([span, case.name, *(f"{v:.6f}" if isinstance(v, float) else v for v in values)])
   return stream.getvalue()


if __name__ == "__main__":
   command = argparse.ArgumentParser(description=__doc__)
   command.add_argument("--write", action="store_true", help="Replace the proposed model table")
   target = KIT / "loop.csv"
   output = report().encode()
   if command.parse_args().write:
      target.write_bytes(output)
   else:
      require(target.read_bytes() == output, "Re-evaluate the path model")
