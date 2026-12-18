"""Screen P2's two current boundaries and control paths. SPDX-License-Identifier: MIT."""

import sys
from math import exp, log

TOTAL = 1.600
TRIP = 1.760
AUX = 0.020
AMP = TOTAL - AUX
MUTED = 0.020
DT = 45
PRECISION = 0.001 + DT * 25e-6
GENERAL = 0.010 + DT * 100e-6
C0G = 0.050 + DT * 30e-6
R_LIMIT = 20000 + 866
LOCAL = 50.6e-6 + 1.3e-6
SENT = 1.3e-6 + 2 * 100e-9 * (1 + C0G)
TS_SNUBBER = 100e-9 * (1 + C0G)
RECEIVER = 32e-6
RAMPED = LOCAL + SENT + TS_SNUBBER + RECEIVER
CEILING = 100e-6


def threshold(sign: int, *, limit: float = R_LIMIT, shift: float = 0.002, error: float = 150e-6) -> float:
   """Stack adverse signs for the earliest (-1) or latest (+1) rising trip at R1."""
   if sign not in (-1, 1):
      raise ValueError(sign)
   reference = 80e-6 * (1 + sign * 0.01) * limit * (1 + sign * 0.001) ** 2 * (1 + sign * DT * 25e-6)
   gain = 100 * (1 - sign * 0.002) * (1 - sign * DT * 10e-6)
   offset = (35 + DT * 0.5 + 10 * 0.15 + 5) * 1e-6 + 2 * 10 ** (-110 / 20)
   shunt = 0.010 * (1 - sign * 0.001) * (1 - sign * DT * 35e-6) * (1 - sign * shift)
   return ((reference + sign * 0.009) / gain + sign * (offset + error)) / shunt


def power() -> dict[str, float]:
   """Separate auxiliary cold charge, muted ramp and fully driven demand."""
   fast = 75e-6 / (47e-9 * (1 - C0G))
   slow = 39e-6 / (47e-9 * (1 + C0G))
   scale = 1 / (1 - GENERAL)
   logic = 5.15 * scale * (1 / 4700 + 1 / 3770 + 1 / 2500 + 1 / 35000 + 1 / 27000)
   logic += 5.15 / (110000 * (1 - PRECISION)) + (700 + 3 * 6 + 13 + 2 * 2 + 25) * 1e-6
   decay = (1 + GENERAL) * log(12.6 / 0.5)
   return {
      "V5_running_held_key_A": logic,
      "R17_A": 12.6 * scale / 4700,
      "R34_R35_A": 12.6 * scale * (1 / 100000 + 1 / 10000),
      "aux_input_resistors_cold_A": 12.45 * scale * (1 / 470 + 1 / 100),
      "driver_feed_short_W_each": 12.45**2 * scale / 200,
      "useful_A": AMP,
      "combined_uF": RAMPED * 1e6,
      "fast_ramp_V_per_s": fast,
      "muted_ramp_known_A": RAMPED * fast + MUTED + AUX,
      "muted_ramp_ceiling_A": CEILING * fast + MUTED + AUX,
      "slow_gate_600nC_ms": 2 + 1000 * (22.45 / slow + 600e-9 / 39e-6),
      "PROT_decay_s": 4700 * LOCAL * decay,
      "SW_isolated_decay_s": 100000 * SENT * decay,
      "LOAD_decay_s": 10000 * (RECEIVER + SENT) * decay,
   }


def divider(reference: float, top: float, bias: float, sign: int) -> float:
   """Find the monitored rail at the reference with opposing 10 kΩ divider errors."""
   upper = top * (1 + sign * PRECISION)
   return reference * (1 + upper / (10000 * (1 - sign * PRECISION))) + sign * bias * upper


def drive() -> dict[str, float]:
   """Calculate control levels under valid V5 and an illustrative INP load."""
   low, high = 1 - GENERAL, 1 + GENERAL
   top = 25000 * high
   enable = (4.85 - 300e-9 * 10000 * high - 560e-9 * top) * 10000 * low / (top + 10000 * low)
   inp = (4 - 10e-6 * 1000 * high) * 1500 * low / (1000 * high + 1500 * low)
   off = (0.33 + 10e-6 * 1000 * high) * 1500 * high / (1000 * low + 1500 * high)
   tau_ns = 600 * high * 20e-12 * 1e9
   return {
      "V5_fall_min_V": divider(0.405 * 0.98, 100000, 50e-9, -1),
      "V5_release_max_V": divider(0.405 * 1.02 * 1.03, 100000, 50e-9, 1),
      "VDRV_fall_min_V": divider(0.405 * 0.98, 210000, 25e-9, -1),
      "VDRV_release_max_V": divider(0.405 * 1.02 * 1.03, 210000, 25e-9, 1),
      "VDRV_min_V": divider(1.193 * 0.98, 75000, 0.1e-6, -1),
      "VDRV_max_V": divider(1.193 * 1.02, 75000, 0.1e-6, 1),
      "U9_min_input_V": 11.70 - 0.57 - 0.002 * 100 * high,
      "U3_min_input_V": 11.70 - 1.10 - 0.007 * 470 * high,
      "EN_high_min_V": enable,
      "EN_low_max_V": (0.4 + 560e-9 * 15000 * high) * 10000 * high / (15000 * low + 10000 * high),
      "FAST_IN_high_min_V": inp,
      "FAST_IN_low_max_V": off,
      "FAST_IN_2V_collapse_V": (2 + 10e-6 * 1000 * high) * 1500 * high / (1000 * low + 1500 * high),
      "FAST_IN_fall_ns": tau_ns * log((5.15 - off) / (1.3 - off)),
      "FAST_IN_rise_ns": tau_ns * log(inp / (inp - 2.2)),
   }


def bootstrap(ts_min: float) -> float:
   """Screen high BST minus TS with stored charge or ideal D9 recharge at negative TS."""
   return max(14.0, drive()["VDRV_max_V"] - ts_min)


def key() -> dict[str, float]:
   """Bound single transitions from settled levels and the earliest cold BOOT."""
   fast = (1 - GENERAL) * (1 - C0G)
   slow = (1 + GENERAL) * (1 + C0G)
   leak = 2e-6 * 220000 * (1 + GENERAL)
   decay = exp(-5 / (22 * fast))
   high, low = 4 - leak, 0.33 + leak
   start = 0.4 + 1e-6 * 100000 * (1 + GENERAL)
   final = 5.15 + (1e-6 * 127000 + 1e-6 * 27000) * (1 + GENERAL)
   return {
      "key_rise_5ms_max_V": low * decay + (5.15 + leak) * (1 - decay),
      "key_fall_5ms_min_V": 4 * decay - leak,
      "key_rise_max_ms": 22 * slow * log(high / (high - 3.44)),
      "key_fall_max_ms": 22 * slow * log((5.15 - low) / (1.21 - low)),
      "BOOT_earliest_ms": 12.7 * fast * log((final - start) / (final - 1.7)),
   }


def results() -> dict[str, float]:
   """Keep failure controls in the same report as the conditional window."""
   return {
      "early_A": threshold(-1),
      "late_A": threshold(1),
      "late_J7_A": threshold(1) + AUX,
      "legacy_R2_early_A": threshold(-1, limit=21000),
      "legacy_R2_late_J7_A": threshold(1, limit=21000) + AUX,
      "one_percent_early_A": threshold(-1, shift=0.01),
      "one_percent_late_J7_A": threshold(1, shift=0.01) + AUX,
      "solder_early_A": threshold(-1, shift=0.055),
      "solder_late_J7_A": threshold(1, shift=0.055) + AUX,
      "BST_TS_at_TS_minus6_V": bootstrap(-6),
      "TS_recharge_floor_V": drive()["VDRV_max_V"] - 15,
      **power(),
      **drive(),
      **key(),
   }


if __name__ == "__main__":
   for label, value in results().items():
      sys.stdout.write(f"{label} {value:.6f}\n")
