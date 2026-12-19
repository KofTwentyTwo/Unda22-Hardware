"""System connector, variant and manufacturing evidence checks. SPDX-License-Identifier: MIT."""

import csv
import json
import logging
import math
from pathlib import Path

PinBank = dict[tuple[str, int], str]
Assembly = dict[tuple[str, str], tuple[str, str, str]]
SMALL_BRANCHES = 3
REVERSED = 180
J2_X_MM, J2_Y_MM = 171.38, 25
MIN_CONTROL_GAP = 6
DESK_RIGHT, RACK_LEFT = 58, 160
RAIL_MIN, RAIL_MAX = 45, 46
PEAK_MIN, PEAK_MAX = 16, 17
SWEEP_SIZE = 48
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
BOARDS = {
   k: ROOT / v
   for k, v in {
      "A48": "amp/A48",
      "AmpInput": "input/AmpInput",
      "AmpPanel": "input/AmpPanel",
      "Distribution": "distribution/cad",
      "Face1": "distribution/Face1",
      "Face2": "distribution/Face2",
      "Entry48": "entry/Entry48",
      **{n: "bridge/" + n for n in ("Desk48", "Rack48", "SupplyPort", "AmpInlet")},
   }.items()
}
LEVEL = REPO / "hardware/boards/LevelCard"
AMP = ("A48", "AmpInput", "AmpPanel", "LevelCard")
POWER = ("Distribution", "Face2", "Entry48", "SupplyPort")
MODES = {
   "Power1": ("Distribution", "Face1"),
   "Power2": POWER,
   "Standalone": (*AMP, "Entry48"),
   "Desk48": (*AMP, *POWER, "AmpInlet", "Desk48"),
   "Rack48": (*AMP, *POWER, "AmpInlet", "Rack48"),
}
# One entry board in a complete Amp system. One 2-pole DC bridge at most.
PINS = {
   "A48": {"J1": "PVDD PGND", "J2": "LIN+ LIN- PGND RIN+ RIN- PGND 12V PGND RUN_H FAULT_N CLIP_OTW_N PGND", "U4": "PVDD NC UV4 NC NC FAULT_N NC PGND CT4 NC NC NC PGND NC", "J3": "LEFT+ LEFT-", "J4": "RIGHT+ RIGHT-", "R28": "PVDD PGND", "R29": "PVDD PGND"},
   "AmpInput": {"J1": "L_CW AGND R_CW AGND", "J2": "LIN+ LIN- AGND RIN+ RIN- AGND BIAS12 AGND RUN_H FAULT_N CLIP_OTW_N AGND", "J3": "KEY_N AGND LOOP_OUT LOOP_IN MUTE_A RUN_A HOLD_A WARN_A", "J4": "L_CW L_W AGND AGND R_W R_CW", "J5": "LOOP_IN PERMIT"},
   "AmpPanel": {"W1": "KEY_N AGND LOOP LOOP MUTE_A RUN_A HOLD_A WARN_A"},
   "Entry48": {
      "J1": "RAW RTN",
      "F1": "RAW FUSED",
      "Q3": "REV_G VIN FUSED",
      "U2": "FUSED RTN unconnected-(U2-NC-Pad3) PUMP FUSED REV_G unconnected-(U2-NC-Pad7) unconnected-(U2-NC-Pad8)",
      "C4": "PUMP FUSED",
      "C5": "FUSED RTN",
      "D1": "VIN RTN",
      "Q1": "GATE VIN SOURCE",
      "Q2": "GATE SENSE SOURCE",
      "U1": "VIN UV OV RTN RTN ENABLE FAULT_N BUS48 SENSE GATE",
      "RS1": "SENSE BUS48",
      "R8": "BUS48 RTN",
      "C6": "BUS48 RTN",
      "J2": "BUS48 RTN",
      "F2": "BUS48 AUX48",
      "J3": "AUX48 RTN",
   },
   "Distribution": {"U5": "RET12 RET12 INT_N LIGHT AUX3V3 RUN", "U6": "OPTO RET12 AMP_E AMP_C", "J1": "ADAPTER NC RET12", "J2": "AUX48 PRI", "J4": "PB_N RET12 NC LED_V", "J5": "AMP_C AMP_E"},
}
for name in ("SupplyPort", "AmpInlet"):
   PINS[name] = {"J1": "RTN BUS48", "W1": "RTN", "W2": "BUS48"}
for name in ("Desk48", "Rack48"):
   PINS[name] = {"J1": "RTN BUS48", "J2": "RTN BUS48"}
for name in ("Face1", "Face2"):
   PINS[name] = {"W1": "PB_N RET12 LED_V"}
for index, label in enumerate(("CORE", "VU", "METER", "SPECTRUM", "PLAYER"), 1):
   PINS["Distribution"][f"J{index}0"] = label + "_12 RET12"
   PINS["Distribution"][f"J{index}1"] = f"{label}_EN RET12 {label}_PG"
   for face in ("Face1", "Face2") if index <= SMALL_BRANCHES else ("Face2",):
      PINS[face][f"W{index + 1}"] = label + "_PG"


def require(ok: bool, what: str) -> None:
   """Reject an unexpected engineering artifact."""
   if not ok:
      raise ValueError(what)


def rows(path: Path) -> list[dict[str, str]]:
   """Read an engineering table by column name."""
   with path.open(encoding="utf-8-sig", newline="") as f:
      return list(csv.DictReader(f))


def pins(name: str) -> PinBank:
   """Collect each pin and distinguish split tabs from shorted lands."""
   bank = {}
   if name.startswith("Amp") and name != "AmpInlet":
      for row in rows(BOARDS[name] / "BOM.csv"):
         for pair in row["Pin map in order"].split():
            index, net = pair.split("=", 1)
            bank[row["Reference"], int(index)] = net
   else:
      filename = "pins.csv" if name in ("A48", "Distribution", "Face1", "Face2") else "contacts.csv"
      for row in rows(BOARDS[name] / filename):
         key = row.get("Reference", row.get("Ref")), int(row["Pin"])
         require(bank.setdefault(key, row["Net"]) == row["Net"], f"Land conflict {name} {key}")
   return bank


def verify_pins(name: str, bank: PinBank) -> None:
   """Reject changes to either end of a harness or protection path."""
   for ref, nets in PINS[name].items():
      actual = {n: v for (r, n), v in bank.items() if ref == r}
      require(actual == dict(enumerate(nets.split(), 1)), f"Review {name} {ref} {actual}")


def population(mode: str, gain: str | None = None) -> Assembly:
   """Resolve a single population with explicit omit records."""
   boards = MODES[mode]
   require(gain in (("A8", "A4") if "A48" in boards else (None,)), "Specify exactly one input gain for Amp")
   variant = "Power1" if mode == "Power1" else "Power2"
   settings = {r["Assembly"]: r for r in rows(ROOT / "input/assembly-variants.csv")}
   parts = {}
   for board in boards:
      path = LEVEL if board == "LevelCard" else BOARDS[board]
      for r in rows(path / "BOM.csv"):
         if r.get("Mount") == "bare":
            continue
         refs = r.get("Reference", r.get("Refs")).split()
         require(len(refs) == int(r.get("Count", "1")), board + " BOM quantity")
         for ref in refs:
            state = r.get(variant, "FIT")
            if mode == "Standalone" and board == "Entry48" and ref in {"F2", "J3"}:
               state = "DNP"
            maker = r.get("Manufacturer", r.get("Maker"))
            mpn = r["MPN"]
            if board == "AmpInput" and ref in {"R12", "R22"}:
               require(mpn == settings["A8"]["MPN"], "Unexpected gain base")
               mpn = settings[gain]["MPN"]
            key = (board, ref)
            require(key not in parts and state in ("FIT", "DNP") and maker and mpn, f"Check MPN {key}")
            parts[key] = (state, maker, mpn)
   return parts


def validate_mode(mode: str, gain: str | None, parts: Assembly) -> None:
   """Require exclusivity at every power entry and gain control."""
   fitted = {k: v[2] for k, v in parts.items() if v[0] == "FIT"}

   def has(board: str, ref: str) -> bool:
      return (board, ref) in fitted

   small = mode == "Power1"
   amp = mode == "Standalone"
   dock = mode in ("Desk48", "Rack48")
   for port in ("J1", "J2"):
      require(has("Entry48", port) == (not small), "Entry path")
   for port in ("J3", "F2"):
      require(has("Entry48", port) == (not small and not amp), "Aux fuse and outlet")
   for ref in ("J2", "U1", "J5", "J40", "J50"):
      require(has("Distribution", ref) == (not small and not amp), f"48 V cross-fit {ref}")
   if dock or mode == "Power2":
      require(fitted["Distribution", "U5"] == "SN74LVC1G97DBVR", "Incorrect permit logic")
   require(has("Distribution", "J1") == small, "12 V direct input conflict")
   require(has("Face1", "SW1") == small and has("Face2", "SW1") == (not small and not amp), "Power face")
   require(has("SupplyPort", "J1") == (dock or mode == "Power2"), "Protected outlet")
   require(has("AmpInlet", "J1") == dock, "Dual source")
   for board in ("Desk48", "Rack48"):
      require(has(board, "J1") == (mode == board) and has(board, "J2") == (mode == board), "Bridge choice")
   if dock or amp:
      target = {"A4": "TNPW080520K0BEEA", "A8": "TNPW080515K4BEEA"}[gain]
      require(all(fitted["AmpInput", ref] == target for ref in ("R12", "R22")), "Gain mismatch")
      require(fitted["LevelCard", "RV1"] == "RK09712200HA", "Unqualified potentiometer")
   if not small:
      for ref, mpn in {"Q3": "IPB048N15N5LFATMA1", "U2": "LM74500QDDFRQ1", "C3": "EEU-FC2A100", "F1": "SF-2410F1500T-2", "RS1": "WSLP25122L000FEA"}.items():
         require(fitted["Entry48", ref] == mpn, f"Protection change {ref}")
   if dock:
      chain = [fitted[board, ref] for board, ref in (("SupplyPort", "J1"), (mode, "J1"), (mode, "J2"), ("AmpInlet", "J1"))]
      require(chain == ["XT30UPB-" + x for x in "FMFM"], "Mating mismatch")


def alignment(register: dict) -> None:
   """Compare registered rear edges, terminal offset and physical contact pitch."""
   amp = register["Amp"]
   require(amp["rotations_deg"]["Entry48"] == REVERSED, "Entry orientation")
   ex, ey, w, d, _ = amp["boards"]["Entry48"]
   require(ex + w - 39.62 == J2_X_MM and ey + d - 101 == J2_Y_MM and 159 - ey - d - 26.2 > MIN_CONTROL_GAP, "Check level relief")
   for card, span in (("Desk48", (0, 47.65)), ("Rack48", (220 + 37 - 181, 0))):
      rows_ = rows(BOARDS[card] / "contacts.csv")
      for pin in ("1", "2"):
         a, b = (next(r for r in rows_ if r["Reference"] == j and r["Pin"] == pin) for j in ("J1", "J2"))
         for field, dim in zip(("X_mm", "Y_mm"), span, strict=True):
            require(math.isclose(float(b[field]) - float(a[field]), dim), card + " pitch")
         require(float(a["X_mm"]) == (15.5 if pin == "1" else 20.5), "Polarity")
   p = register["Power2"]
   require(min(p["rear_inserts"]) - 6 > DESK_RIGHT and max(p["rear_inserts"]) + 6 < p["adapter_x"] - 8.5 and p["adapter_x"] + 8.5 < RACK_LEFT, "Port clearance")


def evidence() -> None:
   """Require the native projects, recorded checks and adverse simulation cases."""
   for name, folder in BOARDS.items():
      for suffix in ("pro", "sch", "pcb"):
         require((folder / f"{name}.kicad_{suffix}").is_file(), name + " missing native source")
      verify_pins(name, pins(name))
      for kind in ("ERC", "DRC"):
         report = folder / "checks" / (kind + ".txt")
         if name == "A48":
            report = folder.parent / "checks" / (kind + ".txt")
         if name in ("AmpInput", "AmpPanel"):
            report = folder.parent / "checks" / f"{name}-{kind}.rpt"
         text = report.read_text(encoding="utf8")
         tests = ("ERC messages: 0  Errors 0  Warnings 0",) if kind == "ERC" else ("Found 0 DRC violations", "Found 0 unconnected pads", "Found 0 Footprint errors")
         require(all(t in text for t in tests) and "Exclusions" in text, str(report))
   require([r["Pot_pin"] for r in rows(LEVEL / "contacts.csv")] == list("321456"), "Level pin order")
   alignment(json.loads((ROOT / "mechanical/register.json").read_text(encoding="utf8")))
   for mode, boards in MODES.items():
      for gain in ("A4", "A8") if "A48" in boards else (None,):
         validate_mode(mode, gain, population(mode, gain))
   rack = rows(ROOT / "simulation/rack.csv")
   require(len(rack) == SWEEP_SIZE, "Rack sweep incomplete")
   for r in rack:
      if r["W_ch"] == "150" and r["Hz"] == "20":
         if r["Limit_A"] == "10":
            require(r["Screen"] == "OUTSIDE_MODEL" and not r["RailMin_V"], "Retain failed corner")
         else:
            require(PEAK_MIN < float(r["BrickPeak_A"]) < PEAK_MAX and RAIL_MIN < float(r["RailMin_V"]) < RAIL_MAX, "Source budget")


if __name__ == "__main__":
   evidence()
   logging.basicConfig(level=logging.INFO)
   logging.getLogger(__name__).info("11 S48 projects, 8 population alternatives. Desktop evidence only. HOLD.")
