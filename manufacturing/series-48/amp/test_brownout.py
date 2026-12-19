"""Test the A48 rail monitors with the AmpInput command latch on a live logic rail."""

# SPDX-License-Identifier: MIT
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from input.test_input import INHIBIT_MS, MAIN, Sequencer, indexed, nets, records

STAGE = Path(__file__).resolve().parent / "A48"
PINS = {(p["Ref"], int(p["Pin"])): p["Net"] for p in records(STAGE / "pins.csv")}
DIP_V = 42.6
DIP_MS = 50  # Exceeds 5% of the longest modeled CTR delay, per TPS3760 section 8.3.4.
RECOVERY_MS = INHIBIT_MS + 100


def falling_limit(side: int) -> float:
   """Pair opposite 1% references with 0.1% divider errors and 100 nA leakage."""
   top = 523000 * (1 + side * 0.001)
   bottom = 10000 * (1 - side * 0.001)
   return 0.8 * (1 + side * 0.01) * (1 + top / bottom) + side * top * 100e-9


def arm(*, early: bool = False) -> Sequencer:
   """Issue one physical button press and allow the simulated latch to settle."""
   panel = Sequencer()
   panel.advance(RECOVERY_MS)
   panel.advance(12, pressed=True)
   if not early:
      panel.advance(200)
   return panel


class Brownout(unittest.TestCase):
   """Exercise a U4-only trip with U2 PGOOD and U1 FAULT both released."""

   def test_monitor_and_harness(self) -> None:
      """Tie the simulated path to the actual monitor, harness and reset nets."""
      main = indexed(MAIN)
      self.assertEqual(nets(main["J2"])[8:10], [PINS["J2", 9], PINS["J2", 10]])
      self.assertEqual(nets(main["U6"])[4], PINS["U4", 6])
      self.assertEqual(nets(main["R81"]), ["RUN", PINS["R5", 1]])
      self.assertEqual(PINS["U3", 6], PINS["U2", 3])
      self.assertEqual({key for key, net in PINS.items() if net == "FAULT_N"}, {("U1", 19), ("U2", 6), ("U4", 6), ("J2", 10), ("TP5", 1)})
      self.assertEqual({key for key, net in PINS.items() if net == "RESET_N"}, {("U1", 18), ("R5", 2), ("R6", 1), ("TP4", 1)})
      parts = {ref: row["Value"] for row in records(STAGE / "BOM.csv") for ref in row["Refs"].split()}
      for number, top, bottom, timer, sense in ((3, "R24", "R25", "C49", "C50"), (4, "R26", "R27", "C52", "C53")):
         self.assertEqual([parts[ref] for ref in (f"U{number}", top, bottom, timer, sense)], ["TPS3760A012", "523k", "10k", "470n", "10n"])
         self.assertEqual(PINS[timer, 1], PINS[f"U{number}", 9])
         self.assertEqual(PINS[sense, 1], PINS[f"U{number}", 3])

   def test_split_threshold_recovery(self) -> None:
      """Reproduce the original restart, then vary rail recovery and time of trip."""
      buck_inhibited = falling_limit(-1) > DIP_V
      rail_trip = falling_limit(1) > DIP_V
      self.assertFalse(buck_inhibited)
      self.assertTrue(rail_trip)
      old = arm()
      old.advance(DIP_MS, fault=buck_inhibited)
      self.assertFalse(old.run and not rail_trip, "The old clamp asserted RESET without revoking RUN")
      old.advance(598, fault=buck_inhibited)
      self.assertTrue(old.run, "The previous local RESET clamp left RUN asserted on release")
      for early in (False, True):
         for hold in (338, 598, 860):
            with self.subTest(early=early, hold_ms=hold):
               panel = arm(early=early)
               self.assertTrue(panel.run)
               self.assertEqual(panel.early, early)
               # Exercise the open-drain U4 signal alone while BIAS12 stays at 12 V.
               asserted = rail_trip and PINS["U4", 6] == PINS["J2", 10]
               panel.advance(DIP_MS, fault=asserted)
               self.assertFalse(panel.run, "Trip must persist past startup blanking")
               panel.advance(hold, fault=asserted)
               self.assertFalse(panel.run)
               panel.advance(RECOVERY_MS)
               self.assertFalse(panel.run, "Rail recovery supplied no new KEY edge")
               panel.advance(20, pressed=True)
               self.assertTrue(panel.run, "A fresh press after recovery should arm the latch")

   def test_held_key(self) -> None:
      """Reject a key pressed during U4 inhibit and held past the recovery delay."""
      panel = arm()
      panel.advance(DIP_MS, fault=True)
      panel.advance(338, fault=True, pressed=True)
      panel.advance(RECOVERY_MS, pressed=True)
      self.assertFalse(panel.run)
      panel.advance(200)
      panel.advance(20, pressed=True)
      self.assertTrue(panel.run)

   def test_brief_running_trip(self) -> None:
      """A short U4 assertion during normal operation must revoke RUN even with no CTR extension."""
      panel = arm()
      panel.advance(5, fault=PINS["U4", 6] == PINS["J2", 10])
      self.assertFalse(panel.run)
      panel.advance(RECOVERY_MS)
      self.assertFalse(panel.run)

   def test_short_masked_pulse(self) -> None:
      """Expose the remaining timing risk if U4 cannot hold through startup blanking."""
      panel = arm(early=True)
      panel.advance(5, fault=PINS["U4", 6] == PINS["J2", 10])
      panel.advance(RECOVERY_MS)
      self.assertTrue(panel.run, "A 5 ms pulse wholly inside the assumed startup mask is missed")


if __name__ == "__main__":
   unittest.main()
