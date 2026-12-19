"""Host checks for the AmpInput and AmpPanel A1 design. MIT, 2026-12-18."""

import csv
import math
import unittest
from dataclasses import dataclass
from itertools import pairwise, product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STAGE_GAIN_DB = 21.5
SOURCE_RMS = 2.0
STAGE_HEADER = "LIN+ LIN- AGND RIN+ RIN- AGND BIAS12 AGND RUN_H FAULT_N CLIP_OTW_N AGND"
MAIN = "AmpInput"
PANEL = "AmpPanel"
SCHMITT_LOW = 0.4
SCHMITT_HIGH = 0.6
INHIBIT_MS = 1070.025


def records(path: Path) -> list[dict[str, str]]:
   """Read one regular UTF-8 table."""
   with path.open(encoding="utf-8-sig", newline="") as source:
      return list(csv.DictReader(source))


def indexed(project: str, file: str = "BOM.csv") -> dict[str, dict[str, str]]:
   """Index an ungrouped table and reject duplicate references."""
   rows = records(ROOT / project / file)
   result = {row["Reference"]: row for row in rows}
   if len(result) != len(rows):
      raise ValueError(f"Duplicate reference in {project}/{file}")
   return result


def nets(row: dict[str, str]) -> list[str]:
   """Parse the pin-ordered single-part BOM and check numbering."""
   pairs = [item.split("=") for item in row["Pin map in order"].split()]
   if any(int(number) != index for index, (number, _) in enumerate(pairs, 1)):
      raise ValueError(f"Unexpected pin order for {row['Reference']}")
   return [label for _, label in pairs]


def transfer(hz: float, position: float = 1.0, track: float = 10000, source: float = 100, series_r: float = 15400) -> tuple[float, float, float, float]:
   """Model ideal op amps with the complete external AC loads, both legs."""
   jw = 2j * math.pi * hz
   low = max(1e-6, track * position)
   high = max(1e-3, track * (1 - position))
   shunt = 1 / (1 / 23700 + jw * 47e-12)
   branch = series_r + 1 / (jw * 1e-6) + shunt
   wiper = 1 / (1 / low + 1 / 100000 + 1 / branch + jw * 200e-12)
   line = 1 / (1 / (high + wiper) + jw * 10e-12)
   follower = SOURCE_RMS * line / (source + line) * wiper / (high + wiper) * shunt / branch
   chip = 1 / (1 / 20000 + jw * 100e-12)
   series = 1 / (jw * 10e-6) + 100 + chip
   leg = 1 / (1 / series + 1 / 100000 + jw * 100e-12)
   jack = 2 * follower * leg / (47 + leg)
   return abs(jack), abs(jack * chip / series), abs(line), 2 * abs(follower)


def threshold(reference: float, direction: int) -> float:
   """Bound divider corners with independent 0.1% and 60 K at 25 ppm/K."""
   delta = direction * (0.001 + 60 * 25e-6)
   top = 86600 * (1 + delta)
   bottom = 10000 * (1 - delta)
   return reference * (1 + direction * 0.01) * (1 + top / bottom) + direction * top * 100e-9


@dataclass
class Sequencer:
   """Nominal RC and discrete gate model with 0.1 ms time steps.

   Models relative timing on a live 3.3 V rail. Schmitt points of 0.6 and
   0.4 VCC are assumptions. No propagation delays or sample-level guarantees.
   """

   run: bool = False
   key: bool = False
   early: bool = True
   good: bool = False
   elapsed: float = 0.0
   button_v: float = 1.0
   mask_v: float = 0.0

   def advance(self, ms: float, *, pressed: bool = False, bias: float = 12.0, permit: bool = True, fault: bool = False, warning: bool = False) -> None:  # noqa: PLR0913 - independent physical inputs
      """Apply constant contact and rail levels for a finite interval."""
      for _ in range(round(ms * 10)):
         self.button_v = approach(self.button_v, not pressed, 10 if pressed else 57)
         rising = not self.key and self.button_v < SCHMITT_LOW
         if self.button_v < SCHMITT_LOW or self.button_v > SCHMITT_HIGH:
            self.key = self.button_v < SCHMITT_LOW
         self.mask_v = approach(self.mask_v, self.run, 33)
         if self.mask_v < SCHMITT_LOW or self.mask_v > SCHMITT_HIGH:
            self.early = self.mask_v < SCHMITT_LOW
         self.good = bias >= (1.15 if self.good else 1.157) * 9.66
         mr_n = permit and (not fault or (self.run and self.early))
         self.elapsed = self.elapsed + 0.1 if self.good and mr_n else 0.0
         if self.elapsed < INHIBIT_MS:
            self.run = False
         elif rising:
            self.run = not self.run and not warning


def approach(old: float, target: bool, tau_ms: float) -> float:
   """Exact first-order capacitor step over 100 microseconds."""
   return float(target) + (old - float(target)) * math.exp(-0.1 / tau_ms)


class InputContract(unittest.TestCase):
   """Cross-board wiring, control polarity, and timing tests."""

   def test_stage(self) -> None:
      """Verify the local J2 at both ends against the committed stage pin map."""
      self.assertEqual(nets(indexed(MAIN)["J2"]), STAGE_HEADER.split())
      rows = records(ROOT.parent / "amp" / "A48" / "pins.csv")
      stage = {int(row["Pin"]): row["Function"] for row in rows if row["Ref"] == "J2"}
      self.assertEqual(stage, dict(enumerate(STAGE_HEADER.replace("BIAS12", "12V_OUT").split(), 1)))

   def test_level_and_panel(self) -> None:
      """Check the LevelCard gang and polarity and the key, loop and lamp harness."""
      main = indexed(MAIN)
      panel = indexed(PANEL)
      self.assertEqual(nets(main["J1"]), ["L_CW", "AGND", "R_CW", "AGND"])
      self.assertEqual(nets(main["J4"]), ["L_CW", "L_W", "AGND", "AGND", "R_W", "R_CW"])
      contacts = records(ROOT.parents[2] / "hardware" / "boards" / "LevelCard" / "contacts.csv")
      self.assertEqual([int(row["Pot_pin"]) for row in sorted(contacts, key=lambda row: int(row["J4"]))], [3, 2, 1, 4, 5, 6])
      self.assertEqual(nets(main["J5"]), ["LOOP_IN", "PERMIT"])
      self.assertEqual(nets(panel["W1"]), [net.split("_")[0] if net.startswith("LOOP_") else net for net in nets(main["J3"])])
      self.assertEqual(nets(panel["SW1"]), ["KEY_N", "KEY_N", "AGND", "AGND"])
      for number, name in enumerate(("MUTE", "RUN", "HOLD", "WARN"), 1):
         self.assertEqual(nets(panel[f"D{number}"]), ["AGND", f"{name}_A"])
         self.assertEqual(nets(main[f"R{number}"]), [name, f"{name}_A"])

   def test_planes_and_axes(self) -> None:
      """Check proposed front datums in millimetres."""
      panel = indexed(PANEL, "placement.csv")
      axes = {"SW1": (142, 22.1), "D1": (158.9, 24.9), "D2": (170.1, 24.9), "D3": (158.9, 19.3), "D4": (170.1, 19.3)}
      for ref, (x, z) in axes.items():
         self.assertAlmostEqual(133.6 + float(panel[ref]["OriginX_mm"]), x)
         self.assertAlmostEqual(31.6 - float(panel[ref]["OriginY_mm"]), z)
      self.assertAlmostEqual(float(panel["H2"]["OriginX_mm"]) - float(panel["H1"]["OriginX_mm"]), 12.2)
      self.assertAlmostEqual(float(panel["H3"]["OriginY_mm"]) - float(panel["H1"]["OriginY_mm"]), 13.8)
      stage = indexed(MAIN, "placement.csv")["J2"]
      self.assertAlmostEqual(13 + float(stage["OriginX_mm"]), 53.5)
      self.assertAlmostEqual(34 - float(stage["OriginY_mm"]), 30.4)

   def test_logic_wiring(self) -> None:
      """Pin checks independent of the schematic-to-board comparison."""
      main = indexed(MAIN)
      expected = {
         "U4": "BIAS12 AGND NC3 NC4 V3",
         "U5": "SENSE AGND MR_N V3 CT RESET_N",
         "U6": "BTN_N KEY DELAY EARLY FAULT_N FAULT AGND WARN CLIP_OTW_N HOLD RESET_N CLEAR_N HOLD V3",
         "U7": "RUN EARLY BLANK_N FAULT BLANK_N FAULT_OK AGND NEXT_N MUTE CLIP_OTW_N NEXT NEXT_N V3 V3",
         "U8": "KEY NEXT MUTE AGND RUN CLEAR_N V3 V3",
         "U9": "AGND AGND FAULT_OK MR_N V3 PERMIT",
         "R51": "BIAS12 SENSE",
         "R52": "SENSE AGND",
         "R53": "V3 RESET_N",
         "R61": "V3 KEY_N",
         "R62": "KEY_N BTN_N",
         "R63": "RUN DELAY",
         "R81": "RUN RUN_H",
         "R82": "RUN_H AGND",
         "R91": "V3 LOOP_OUT",
         "R92": "PERMIT AGND",
         "C51": "CT AGND",
         "C62": "BTN_N AGND",
         "C63": "DELAY AGND",
      }
      for ref, mapping in expected.items():
         self.assertEqual(nets(main[ref]), mapping.split(), ref)
      for ref, expected_value in {"R51": "86K6", "R52": "10K0", "R61": "47K0", "R62": "10K0", "R63": "33K0", "C51": "1u", "C62": "1u", "C63": "1u"}.items():
         self.assertEqual(main[ref]["Value"], expected_value)
      for run, early, fault, permit, warning in product((False, True), repeat=5):
         blank_n = not (run and early)
         fault_ok = not (fault and blank_n)
         mr_n = fault_ok if permit else False
         next_n = not (not run and not warning)
         self.assertEqual(mr_n, permit and (not fault or (run and early)))
         self.assertEqual(not next_n, not run and not warning)

   def test_uvlo_margin(self) -> None:
      """Bound slow ramps only, with the stated ±100 nA input-current assumption."""
      self.assertGreater(threshold(1.15, -1), 10.8)
      self.assertLess(threshold(1.157, 1), 11.4)
      self.assertGreater(0.60 * 1.17 / 1.35, 0.300)

   def test_audio(self) -> None:
      """Check both channels, passband bounds, loading and monotonic level."""
      main = indexed(MAIN)
      for number, ch in enumerate(("L", "R"), 1):
         self.assertEqual(nets(main[f"U{number}"]), f"{ch}_BUF {ch}_BUF {ch}_AC AGND MID {ch}_INV {ch}_NEG BIAS12".split())
         for index, value in enumerate(("100K", "15K4", "23K7", "10K0", "10K0", "47R0", "47R0"), 1):
            self.assertEqual(main[f"R{number}{index}"]["Value"], value)
         self.assertEqual(main[f"C{number}1"]["Value"], "1u")
         self.assertEqual(main[f"C{number}2"]["Value"], "47p")
         self.assertEqual(nets(main[f"R{number}6"]), [ch + "_BUF", ch + "IN+"])
         self.assertEqual(nets(main[f"R{number}7"]), [ch + "_NEG", ch + "IN-"])
      _, die, _, _ = transfer(1000)
      self.assertAlmostEqual(STAGE_GAIN_DB + 20 * math.log10(die / SOURCE_RMS), 23.0, delta=0.05)
      for hz in (20, 100, 10000, 20000):
         self.assertLess(abs(20 * math.log10(transfer(hz)[1] / die)), 0.25)
      for track in (8000, 10000, 12000):
         sweep = [transfer(1000, i / 100, track) for i in range(101)]
         self.assertTrue(all(a[0] < b[0] for a, b in pairwise(sweep)))
         self.assertGreater(min(row[2] for row in sweep), 6000)
      self.assertLess(2 * math.sqrt(2) * transfer(1000, source=0)[1], 7)

   def test_assembly_options(self) -> None:
      """Require matched stereo substitutions and no gain change elsewhere."""
      main = indexed(MAIN)
      variants = records(ROOT / "assembly-variants.csv")
      self.assertEqual([row["Assembly"] for row in variants], ["A8", "A4", "A4L"])
      for row, value, ohms in zip(variants, ("15K4", "20K0", "30K1"), ("15400", "20000", "30100"), strict=True):
         self.assertEqual(row["Reference"], "R12 R22")
         self.assertEqual(row["Quantity"], "2")
         self.assertEqual(row["Fit value"], value)
         self.assertEqual(row["Resistance_ohm"], ohms)
         self.assertEqual(row["MPN"], "TNPW0805" + value + "BEEA")
         for ref in row["Reference"].split():
            self.assertEqual(main[ref]["Value"], row["Replace value"])
            self.assertEqual(main[ref]["Land"], row["Land"])
      for source in (0, 100):
         self.assertLess(transfer(1000, source=source, series_r=30100)[3], transfer(1000, source=source, series_r=20000)[3])
         self.assertLess(transfer(1000, source=source, series_r=20000)[3], transfer(1000, source=source)[3])

   def test_no_restart(self) -> None:
      """Require another rising button clock after each modeled interruption."""
      for cause in ({"bias": 0.0}, {"bias": 10.9}, {"fault": True}, {"permit": False}):
         state = Sequencer()
         state.advance(1200, pressed=True)
         self.assertFalse(state.run)
         state.advance(100)
         state.advance(80, pressed=True)
         self.assertTrue(state.run)
         state.advance(2, pressed=True, **cause)
         self.assertFalse(state.run)
         state.advance(1800, pressed=True)
         self.assertFalse(state.run)
         state.advance(100)
         state.advance(80, pressed=True)
         self.assertTrue(state.run)

   def test_mask_and_clip(self) -> None:
      """Startup fault, persistent fault, clip during arm, manual stop and bounce."""
      state = Sequencer()
      state.advance(1200)
      state.advance(30, warning=True, pressed=True)
      self.assertFalse(state.run)
      state.advance(120)
      for _ in range(4):
         state.advance(0.5, pressed=True)
         state.advance(0.5)
      state.advance(11, pressed=True)
      self.assertTrue(state.run)
      state.advance(2, pressed=True, fault=True)
      self.assertTrue(state.run)
      state.advance(120, warning=True)
      self.assertTrue(state.run)
      state.advance(50, pressed=True, warning=True)
      self.assertFalse(state.run)
      state.advance(120)
      state.advance(11, pressed=True)
      state.advance(50, pressed=True, fault=True)
      self.assertFalse(state.run)


if __name__ == "__main__":
   unittest.main()
