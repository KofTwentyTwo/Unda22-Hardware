"""Compare the volatile U4 latch with a proposed independent fixture. SPDX-License-Identifier: MIT."""

from dataclasses import dataclass

RELEASE_MS = 1500
PRESS_MS = 200


@dataclass(frozen=True)
class Pins:
   """Sample the logic pins after settling, with optional raw S1 closing early."""

   boot: bool = False
   released: bool = True
   safe: bool = True
   raw_closed: bool = False


class Cycle:
   """Evaluate one supervised attempt beginning at valid rails, before BOOT."""

   def __init__(self, *, verified: bool = False, delay_ms: int = 12) -> None:
      """Require separate, fresh authorization for the hypothetical fixture contact."""
      self.blocked = not verified
      self.delay = delay_ms
      self.arm = False
      self.fast = False
      self.enable = False
      self.previous = Pins()
      self.now = -1.0
      self.since = 0.0
      self.pressed: float | None = None

   def sample(self, ms: float, pins: Pins) -> None:
      """Apply recognized input edges. Keep independent lockout separate from local logic."""
      if ms < self.now or ms < 0:
         raise ValueError(ms)
      self.now = ms
      early_press = (ms < RELEASE_MS or not self.previous.boot) and (pins.raw_closed or not pins.released)
      if not pins.safe or early_press or (self.previous.boot and not pins.boot):
         self.blocked = True
      if self.previous.released and not pins.released:
         self.pressed = ms
      if not pins.safe:
         self.arm = False
      elif pins.boot and not self.previous.boot:
         self.arm = pins.released
      if not self.arm:
         self.fast = False
      elif pins.released and not self.previous.released and not self.fast:
         self.fast = True
         self.since = ms
         if self.pressed is None or ms - self.pressed < PRESS_MS:
            self.blocked = True
      self.enable = self.fast and ms - self.since >= self.delay
      self.previous = pins
