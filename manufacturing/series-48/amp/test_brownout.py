"""Exercise the A48-02 latch alongside the unmodified AmpInput A1 panel model.

SPDX-License-Identifier: MIT
"""

import math
import sys
import unittest
from dataclasses import dataclass, field
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from input.test_input import INHIBIT_MS, MAIN, SCHMITT_HIGH, SCHMITT_LOW, Sequencer, approach, indexed, nets, records

STAGE = Path(__file__).resolve().parent / "A48"
PINS = {(p["Ref"], int(p["Pin"])): p["Net"] for p in records(STAGE / "pins.csv")}
PARTS = {ref: row["Value"] for row in records(STAGE / "BOM.csv") for ref in row["Refs"].split()}
DIP_V = 42.6
WINDOW_HIGH_V = 0.404
WINDOW_MODEL_V = 0.397
OPEN_STEPS = 10  # 1 ms assumed detection allocation, including propagation.
STARTUP_STEPS = 20  # 2 ms of simulated AVDD startup.
RECOVERY_MS = INHIBIT_MS + 100
RELEASE_MS = (180.0, 300.0, 420.0)  # U15 CT pulled up. TI TPS3808 section 6.6.
IDLE_MS = max(RELEASE_MS) + 10


def falling_limit(side: int) -> float:
   """Pair opposite 1% references with 0.1% divider errors and 100 nA leakage."""
   top = 523000 * (1 + side * 0.001)
   bottom = 10000 * (1 - side * 0.001)
   return 0.8 * (1 + side * 0.01) * (1 + top / bottom) + side * top * 100e-9


@dataclass
class Delay:
   """Model a Schmitt input and normalized RC voltage in 0.1 ms steps."""

   tau: float
   voltage: float = 0.0
   high: bool = False

   def step(self, cmd: bool) -> bool:
      """Return a rising edge only after the previous state was low."""
      self.voltage = approach(self.voltage, cmd, self.tau)
      rising = not self.high and self.voltage >= SCHMITT_HIGH
      if rising or self.voltage <= SCHMITT_LOW:
         self.high = rising
      return rising


@dataclass
class Stage:
   """Ideal gate sequencing, excluding sub-step glitches, propagation and metastability."""

   arm: Delay = field(default_factory=lambda: Delay(0.1))
   sample: Delay = field(default_factory=lambda: Delay(10))
   watch: Delay = field(default_factory=lambda: Delay(68))
   armed: bool = False
   missed: bool = True
   hold: float = 20.0
   gap_delay: float = 300.0
   gap_hold: float = field(init=False)
   previous_cmd: bool = False
   open_steps: int = 0

   def __post_init__(self) -> None:
      """Both supervisors start in reset, with distinct release delays."""
      self.gap_hold = self.gap_delay

   def step(self, run: bool, *, trip: bool = False, fault: bool = False, live: bool = True, warning: bool = False, disconnected: bool = False) -> bool:  # noqa: PLR0913 - independent electrical stimuli
      """Return an asserted J2.10 fault for this interval."""
      cmd = run and live and not disconnected
      # Test a one ms qualification allocation, not a guaranteed comparator delay.
      self.open_steps = self.open_steps + 1 if disconnected and live else 0
      # Assume U15 detects a falling CMD resolved at this time step.
      # interlock.cir screens the shorter analog SENSE excursion separately.
      if not live or self.open_steps >= OPEN_STEPS or (self.previous_cmd and not cmd):
         self.gap_hold = self.gap_delay
      else:
         self.gap_hold = max(0.0, self.gap_hold - 0.1)
      self.previous_cmd = cmd
      clock = self.arm.step(cmd)
      sample = self.sample.step(cmd)
      self.watch.step(cmd)
      if sample:
         self.missed = False
      # MATCH_N falls before the delayed ARM_CLK, even without a U1 startup fault.
      if fault or trip or (cmd and not self.armed):
         self.missed = True
      unsafe = trip or (self.watch.high and self.missed)
      self.hold = 20.0 if unsafe or not live else max(0.0, self.hold - 0.1)
      if self.hold or self.gap_hold or not cmd:
         self.armed = False
      elif clock:
         self.armed = not warning
      rejected = cmd and not self.armed
      if rejected:
         self.missed = True
      return unsafe or fault or rejected

   def advance(self, ms: float, run: bool = True, **kwargs: bool) -> None:
      """Hold an external command independently of panel feedback."""
      for _ in range(round(10 * ms)):
         self.step(run, **kwargs)


def running() -> Stage:
   """Let POR settle and model the normal FAULT pulse on RESET release."""
   stage = Stage()
   stage.advance(IDLE_MS, False)
   stage.advance(2, fault=True)
   stage.advance(100)
   return stage


class Brownout(unittest.TestCase):
   """Check electrical assumptions against fitted values and the verified contact tables."""

   def test_open_limits(self) -> None:
      """Distinguish driven levels and open J2.9 at resistor and leakage corners."""
      self.assertEqual([PARTS[f"R{i}"] for i in range(64, 69)], ["39k", "100k", "22k1", "56k", "4k7"])
      self.assertEqual([PARTS[f"C{i}"] for i in range(74, 77)], ["100n", "100n", "10n"])
      self.assertEqual([PARTS["U16"], PARTS["U17"]], ["TPS3700", "SN74LVC1G14"])
      for v3, a, b, c, d, ia, ib in product((3.234, 3.366), *[(-1, 1)] * 6):
         up, down = 39000 * (1 + a * 0.01), 10000 * (1 + b * 0.001)
         top, bottom = 100000 * (1 + c * 0.001), 22100 * (1 + d * 0.001)
         fraction = bottom / (top + bottom)
         # U11 and U16 input bounds at their specified points, assumed constant.
         run = (v3 / up - ia * 5.025e-6 - ib * 15e-9 * fraction) / (1 / up + 1 / down + 1 / (top + bottom))

         error = ib * 15e-9 * top
         self.assertGreater(run, 0.57)  # U16.A released above 0.404 V.
         self.assertLess(run, 0.69)  # U11 below 0.8 V.
         self.assertLess((run - error) * fraction, 0.3)  # U16.B released below 0.387 V.
         self.assertGreater((2.30 - error) * fraction, 0.404)
         self.assertGreater(0.387 / fraction + error, 2.13)  # Above U11 rising max at 3 V.
         self.assertLess(0.404 / fraction + error, 2.24)  # Below the 2.30 V high target.
         self.assertLess(v3 / up + 5.025e-6 + 15e-9, 100e-6)
         self.assertLess(0.1 + 100e-6 * 47.047, 0.25)  # U16.A asserted below 0.387 V.

   def test_resistive_return(self) -> None:
      """Reproduce a 28 kΩ return with both dividers, then restore a held high."""
      # Compare the first divider with the fitted one, nominal values.
      for bottom, unsafe in ((56000, True), (22100, False)):
         panel = 3.3 * 47000 / 47047
         source = 28000 + 47 * 47000 / 47047
         line = (3.3 / 39000 + panel / source) / (1 / 39000 + 1 / 10000 + 1 / (100000 + bottom) + 1 / source)
         divided = line * bottom / (100000 + bottom)
         self.assertGreater(line, 0.404)
         self.assertLess(line, 1.3)  # CMD still low on a rising line at U11's 3 V test point.
         self.assertEqual(divided > WINDOW_HIGH_V, unsafe)
         if not unsafe:
            self.assertLess(divided, 0.387)
         for delay in RELEASE_MS:
            stage = Stage(gap_delay=delay)
            stage.advance(IDLE_MS, False, disconnected=True)
            # An invalid window receiving CMD low acts like a continued opening.
            stage.advance(500, False, disconnected=divided < WINDOW_MODEL_V)
            stage.advance(1)
            self.assertEqual(stage.armed, unsafe)

   def test_open_filter(self) -> None:
      """Screen nuisance pulses and delayed cutoff using effective C and threshold limits."""
      for v3, p, s, leak, od, cap, threshold in product((3.234, 3.366), (-1, 1), (-1, 1), (-1, 1), (0, 600e-9), (6e-9, 11.5e-9), (1.5, 1.87)):
         pull, series = 56000 * (1 + 0.01 * p), 4700 * (1 + 0.01 * s)
         final = v3 - od * pull - 5e-6 * leak * (pull + series)
         self.assertGreater(final, threshold)
         self.assertLess(0.25 + 5e-6 * series, 0.84)
         self.assertLess(v3 / pull + v3 / series, 0.003)
         for initial in (0, 0.28):
            trip = (pull + series) * cap * math.log((final - initial) / (final - threshold))
            self.assertGreater(trip, 0.0001)
            self.assertLess(trip, 0.0008)

   def test_power_loss_isolation(self) -> None:
      """Limit the contribution of each timing capacitor to a hard zero-volt clamp."""
      for ref in ("R61", "R62", "R63"):
         self.assertEqual(PARTS[ref], "820")
         self.assertLess(3.366 / (int(PARTS[ref]) * 0.99), 0.0042)

   def test_monitor_and_harness(self) -> None:
      """Bind logic and RC states to their board pins and both harness ends."""
      main = indexed(MAIN)
      self.assertEqual(nets(main["J2"])[8:11], [PINS["J2", i] for i in (9, 10, 11)])
      self.assertEqual(nets(main["U6"])[4], PINS["U12", 4])
      self.assertEqual(nets(main["U6"])[8], PINS["U14", 3])
      self.assertEqual(nets(main["R81"]), ["RUN", PINS["U11", 1]])
      self.assertEqual(PINS["U3", 6], PINS["U2", 3])
      for net, path in {
         "SAFE_N": "U2.6 U4.6 U5.1 U5.7 U6.1 U6.7 U8.11 U9.3 U13.3 R53.2 TP7.1",
         "FAULT_N": "U1.19 U12.4 U14.1 J2.10 TP5.1",
         "CLIP_OTW_N": "U1.21 U14.3 J2.11 TP6.1",
         "WARN_V3_N": "U14.4 U7.2",
         "FAULT_V3_N": "U14.6 U7.13",
         "CLEAR_N": "U7.1 U8.6 U9.1 U15.1 R52.2 TP8.1",
         "RESET_N": "U1.18 R5.2 R6.1 TP4.1",
         "ARMED": "U7.5 U11.3 TP9.1",
         "DRIVE": "U11.4 R5.1",
         "MATCH_N": "U8.8 R57.2 U13.6",
         "STATUS_OK": "U13.4 U12.2",
         "GAP": "R58.2 C72.1 U15.5",
         "EDGE": "R59.2 C72.2",
         "WAIT_CT": "R60.1 U15.4",
         "RUN_H": "J2.9 U11.1 R50.1 R64.2 R65.1 U16.3",
         "OPEN": "U16.1 U16.6 R67.2 R68.1",
         "RUN_DIV": "R65.2 R66.1 U16.4",
         "FILTER": "U17.2 C76.1 R68.2",
         "LINE_OK": "U17.4 U15.3",
         "CMD": "U11.6 U8.1 U8.2 U8.9 R54.1 R55.1 R56.1 R59.1",
         "STOP": "U8.3 U8.4 U8.5 R51.2",
         "ARM_CLK": "U7.3 R61.2",
         "ARM_RC": "R54.2 C66.1 R61.1",
         "SAMPLE": "U7.11 R62.2",
         "SAMPLE_RC": "R55.2 C67.1 R62.1",
         "WATCH": "U8.12 R63.2",
         "WATCH_RC": "R56.2 C68.1 R63.1",
         "LOCKED": "U7.6 U8.10",
         "MISSED": "U7.8 U8.13",
      }.items():
         self.assertEqual({f"{r}.{pin}" for (r, pin), label in PINS.items() if label == net}, set(path.split()), net)
      for number, top, bottom, timer, sense in ((3, "R24", "R25", "C49", "C50"), (4, "R26", "R27", "C52", "C53")):
         self.assertEqual([PARTS[ref] for ref in (f"U{number}", top, bottom, timer, sense)], ["TPS3760A012", "523k", "10k", "470n", "10n"])
         self.assertEqual(PINS[timer, 1], PINS[f"U{number}", 9])
         self.assertEqual(PINS[sense, 1], PINS[f"U{number}", 3])
      self.assertEqual([PARTS[k] for k in ["R5", "R6", "R50", "R51", "R52", "R53", "R54", "R55", "R56", "C66", "C67", "C68"]], ["100", "4k7", "10k", "10k", "10k", "10k", "10k", "10k", "68k", "10n", "1u", "1u"])
      self.assertEqual([PARTS[f"U{i}"] for i in range(11, 16)], ["SN74LVC2G17", "SN74LVC1G07", "SN74LVC1G97", "SN74LVC2G17", "TPS3808G33"])
      self.assertEqual([PARTS[k] for k in ("R57", "R58", "R59", "R60", "C72")], ["4k7", "4k7", "820", "100k", "10n"])
      self.assertEqual(PINS["U13", 1], "PGND")
      self.assertEqual([PINS[r, pin] for r, pin in (("R57", 1), ("R58", 1), ("R60", 2), ("U15", 6))], ["V3"] * 4)

   def test_two_sided_detector(self) -> None:
      """Check both pole pairs and opposite comparator inputs on each physical bridge."""
      for j, prefix in enumerate(("L", "R")):
         comp = f"U{5 + j}"
         self.assertEqual(PARTS[comp], "LM393B")
         self.assertEqual([PINS[comp, p] for p in (2, 3, 6, 5)], [prefix + s for s in ("P2", "NB", "N2", "PB")])
         for k in range(2):
            base = 30 + 10 * j + 5 * k
            self.assertEqual([PARTS[f"R{i}"] for i in range(base, base + 5)], ["100k", "10k", "100k", "4k7", "270k"])
            self.assertEqual(PINS[f"R{base}", 1], PINS[f"J{3 + j}", k + 1])
            cap = f"C{54 + 3 * j + k}"
            self.assertEqual(PARTS[cap], ("10u", "1u")[k])
            self.assertEqual([PINS[cap, n] for n in (1, 2)], [f"{prefix}{pol}{k + 1}" for pol in "PN"])
      # At balance the two branches have equal bias injection. Solving
      # x_high = x_low + (Vaux - x_low)*4.7/274.7 cancels shared loading.
      trip = (12 * 11 - 24) * 4.7 / (270 + 4.7 / 2)
      self.assertAlmostEqual(trip, 1.864, delta=0.001)
      self.assertGreater((2.4 - 101 * 100e-6) * 4653 / (4653 + 101), 2.33)

   def test_split_threshold_recovery(self) -> None:
      """A rail dip or DC trip inside startup blanking must reach the panel after blanking."""
      self.assertLess(falling_limit(-1), DIP_V)
      self.assertGreater(falling_limit(1), DIP_V)
      for onset in (1, 15, 120):
         for duration in (5, 50, 338, 598, 860):
            panel = Sequencer()
            panel.advance(RECOVERY_MS)
            stage = Stage()
            stage.advance(IDLE_MS, False)
            panel.advance(12, pressed=True)
            self.assertTrue(panel.run)
            for t in range((onset + duration + 150) * 10):
               trip = onset * 10 <= t < (onset + duration) * 10
               status = stage.step(panel.run, trip=trip, fault=t < STARTUP_STEPS)
               panel.advance(0.1, fault=status, pressed=True)
               if t >= onset * 10:
                  self.assertFalse(stage.armed)
            self.assertFalse(panel.run)
            panel.advance(RECOVERY_MS, pressed=True)
            stage.advance(RECOVERY_MS, False)
            self.assertFalse(panel.run)
            panel.advance(200)
            panel.advance(12, pressed=True)
            stage.advance(1, panel.run)
            self.assertTrue(stage.armed)

   def test_stuck_high(self) -> None:
      """Ignore a maintained command at power-up and after any qualified trip."""
      cold = Stage()
      cold.advance(1000)
      self.assertFalse(cold.armed)
      for cause in ({"live": False}, {"trip": True}, {"fault": True}):
         stage = running()
         self.assertTrue(stage.armed)
         stage.advance(5, **cause)
         self.assertFalse(stage.armed)
         stage.advance(1000)
         self.assertFalse(stage.armed)
         stage.advance(IDLE_MS, False)
         stage.advance(100)
         self.assertTrue(stage.armed)

   def test_run_wire_reconnect(self) -> None:
      """Open only J2.9 in the startup mask, leaving key and status connected."""
      for delay in RELEASE_MS:
         with self.subTest(delay_ms=delay):
            stage = Stage(gap_delay=delay)
            panel = Sequencer()
            panel.advance(RECOVERY_MS)
            stage.advance(RECOVERY_MS, False)
            for _ in range(120):
               panel.advance(0.1, pressed=True)
               if panel.run:
                  break
            self.assertTrue(panel.run)
            for t in range(50):  # Five ms from the actual panel RUN edge.
               status = stage.step(panel.run, fault=t < STARTUP_STEPS)
               panel.advance(0.1, pressed=True, fault=status)
            self.assertTrue(stage.armed)
            for _ in range(70):
               status = stage.step(panel.run, disconnected=True)
               panel.advance(0.1, pressed=True, fault=status)
               self.assertFalse(stage.armed)
            self.assertTrue(panel.run and panel.key and panel.early)
            for _ in range(round(RECOVERY_MS * 10)):
               status = stage.step(panel.run)
               panel.advance(0.1, pressed=True, fault=status)
               self.assertFalse(stage.armed, "Rejoining J2.9 armed without a new press")
            self.assertFalse(panel.run)
            self.assertTrue(panel.key)

   def test_forced_low(self) -> None:
      """A short to ground cleared after the hold can masquerade as a valid low then high."""
      for delay in RELEASE_MS:
         for idle in (delay - 1, delay + 1):
            stage = Stage(gap_delay=delay)
            stage.advance(IDLE_MS, False)
            stage.advance(5)
            self.assertTrue(stage.armed)
            stage.advance(idle, False)
            stage.advance(1)
            self.assertEqual(stage.armed, idle > delay)

   def test_long_open(self) -> None:
      """Keep MR low throughout a qualified open, even after the edge timer expires."""
      for delay in RELEASE_MS:
         stage = Stage(gap_delay=delay)
         stage.advance(IDLE_MS, False)
         stage.advance(5)
         self.assertTrue(stage.armed)
         stage.advance(delay + 100, disconnected=True)
         self.assertFalse(stage.armed)
         stage.advance(delay + 100)
         self.assertFalse(stage.armed)
         stage.advance(IDLE_MS, False)
         stage.advance(100)
         self.assertTrue(stage.armed)

   def test_detection_limit(self) -> None:
      """An open at assertion shorter than qualification still passes the first rising edge."""
      stage = Stage()
      stage.advance(IDLE_MS, False)
      stage.advance(0.2, disconnected=True)
      stage.advance(10)
      self.assertTrue(stage.armed)

   def test_initial_open(self) -> None:
      """Verify a held request when J2.9 has been open since before the press."""
      for delay in RELEASE_MS:
         with self.subTest(delay_ms=delay):
            stage = Stage(gap_delay=delay)
            panel = Sequencer()
            panel.advance(RECOVERY_MS)
            stage.advance(RECOVERY_MS, False, disconnected=True)
            for _ in range(120):
               panel.advance(0.1, pressed=True, fault=stage.step(False, disconnected=True))
               if panel.run:
                  break
            self.assertTrue(panel.run)
            for _ in range(120):  # J2.9 was already open. Reconnect 12 ms after RUN.
               panel.advance(0.1, pressed=True, fault=stage.step(panel.run, disconnected=True))
            self.assertTrue(panel.run and panel.key and panel.early)
            self.assertFalse(stage.armed)
            for _ in range(round(RECOVERY_MS * 10)):
               panel.advance(0.1, pressed=True, fault=stage.step(panel.run))
               self.assertFalse(stage.armed)
            self.assertFalse(panel.run)
            self.assertTrue(panel.key)
            panel.advance(200)
            panel.advance(12, pressed=True)
            stage.advance(1, panel.run)
            self.assertTrue(stage.armed)

   def test_manual_stop_and_warn(self) -> None:
      """A press off mutes unconditionally. A warning at the next clock inhibits play."""
      stage = running()
      self.assertTrue(stage.armed)
      stage.advance(IDLE_MS, False)
      self.assertFalse(stage.armed)
      stage.advance(2, warning=True)
      stage.advance(500)
      self.assertFalse(stage.armed)

   def test_raw_startup_fault(self) -> None:
      """A raw fault ending before SAMPLE is indistinguishable from normal AVDD startup."""
      for start, expected in ((1, True), (8, False), (14, False), (90, False)):
         stage = Stage()
         stage.advance(IDLE_MS, False)
         stage.advance(start)
         stage.advance(5, fault=True)
         stage.advance(200)
         self.assertEqual(stage.armed, expected)
      self.assertLess(-10 * math.log(1 - SCHMITT_HIGH), -68 * math.log(1 - SCHMITT_HIGH))


if __name__ == "__main__":
   unittest.main()
