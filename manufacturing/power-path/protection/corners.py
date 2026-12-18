"""Component tolerance and stress envelopes for P1. SPDX-License-Identifier: MIT."""

from math import exp, log

TOTAL = 1.600
AMP = 1.590
TRIP = 1.760
DELTA_T = 45  # 0 to 70 C component range relative to 25 C
DT_R = 0.001 + 25e-6 * DELTA_T
DT_SH = 0.001 + 35e-6 * DELTA_T
DT_C = 0.05 + 30e-6 * DELTA_T
C_LOAD = 100e-6
R_FET_HOT = 0.002
R_SHUNT_PATH = 0.0102
R_JOINTS = 0.009
R_OTHER = R_FET_HOT + R_JOINTS + 0.040 + 0.040 + 0.015
V_REG = 0.0134


def threshold(sign: int, limit: float = 21000, shunt: float = 0.010, shift: float = 0) -> float:
   """Stack opposing errors for early (-1) and late (+1) comparator trips."""
   if sign not in (-1, 1):
      raise ValueError(sign)
   reference = (80e-6 + sign * 0.8e-6) * limit * (1 + sign * DT_R)
   # Double the 25 C comparator offset as an explicit sensitivity allowance.
   gain = 100 * (1 - sign * (0.002 + 10e-6 * DELTA_T))
   offset = (35 + 0.5 * DELTA_T + 10 * 0.15 + 5) * 1e-6 + 2 * 10 ** (-110 / 20)
   sense = (reference + sign * 0.009) / gain + sign * offset
   return sense / (shunt * (1 - sign * (DT_SH + shift)))


def divider(vref: float, top: float, bias: float, sign: int) -> float:
   """Return the input voltage for a 10 k bottom leg at the worst divider ratio."""
   upper = top * (1 + sign * DT_R)
   lower = 10000 * (1 - sign * DT_R)
   return vref * (1 + upper / lower) + sign * upper * bias


def enable(driver: float, sign: int) -> float:
   """Scale loaded U7.2 VOH/VOL with EN, SLEEP and UVLO input currents."""
   tolerance = 0.01 + 100e-6 * DELTA_T
   upper = 27000 * (1 - sign * tolerance)
   lower = 10000 * (1 + sign * tolerance)
   leakage = (200 + 160 + 200) * 1e-9
   return (driver + sign * leakage * upper) * lower / (upper + lower)


def bounce() -> dict[str, float]:
   """Bound a 5 ms full transition from a settled key, including dual input leakage."""
   rc = 220e3 * (1 - 0.0145) * 100e-9 * (1 - DT_C)
   leak = 2e-6 * 220e3 * (1 + 0.0145)
   decay = exp(-0.005 / rc)
   # Worst driver errors to 0.30 V low and 4.00 V high, full logic rails otherwise.
   return {
      "p1_key_release_1ms_V": 5 * exp(-0.001 / (3300 * 100e-9)),
      "p1_key_press_1ms_V": 5 * 3300 / 4300 * (1 - exp(-0.001 / (3300 * 1000 / 4300 * 100e-9))),
      "key_rise_5ms_max_V": (0.30 + leak) * decay + (5.15 + leak) * (1 - decay),
      "key_fall_5ms_min_V": (4.00 - leak) * decay - leak * (1 - decay),
      "key_HIGH_min_V": 4.00 - leak,
      "key_LOW_max_V": 0.30 + leak,
   }


def envelope() -> dict[str, float]:
   """Calculate explicit electrical bounds. Model inputs are recorded in README."""
   slow = 39e-6 / (47e-9 * (1 + DT_C))
   fast = 75e-6 / (47e-9 * (1 - DT_C))
   drop = V_REG + TOTAL * (R_SHUNT_PATH + R_OTHER)
   bleed = 4700 * (1 + 0.01 + 100e-6 * DELTA_T)
   return {
      "early_trip_A": threshold(-1),
      "late_trip_A": threshold(1),
      "solder_early_A": threshold(-1, shift=0.055),
      "solder_late_A": threshold(1, shift=0.055),
      "solder_force_min_budget_mohm": 10 * (1 + DT_SH + 0.055),
      "selected_early_A": threshold(-1, shift=0.01),
      "selected_late_A": threshold(1, shift=0.01),
      "enable_high_min_V": enable(4.0, -1),
      "enable_high_margin_mV": (enable(4.0, -1) - 1.05) * 1000,
      "enable_low_max_V": enable(0.3, 1),
      "enable_2V_collapse_max_V": enable(2.0, 1),
      **bounce(),
      "protection_mohm": (V_REG / TOTAL + R_SHUNT_PATH + R_FET_HOT + R_JOINTS) * 1000,
      "loop_drop_mV": drop * 1000,
      "load_min_V": 11.7 - drop,
      "uv_fall_min_V": divider(0.387, 270000, 25e-9, -1),
      "uv_fall_max_V": divider(0.400, 270000, 25e-9, 1),
      "uv_rise_max_V": divider(0.404, 270000, 25e-9, 1),
      "ov_rise_min_V": divider(0.396, 316000, 15e-9, -1),
      "ov_rise_max_V": divider(0.404, 316000, 15e-9, 1),
      "aux_fall_min_V": divider(0.405 * 0.98, 100000, 25e-9, -1),
      "aux_rise_max_V": divider(0.405 * 1.02 * 1.03, 100000, 25e-9, 1),
      "slow_V_per_s": slow,
      "fast_V_per_s": fast,
      "gate_10V_no_Qg_ms": 2 + 22.45 / slow * 1000,
      "gate_10V_250nC_ms": 2 + (22.45 / slow + 250e-9 / 39e-6) * 1000,
      "gate_10V_600nC_ms": 2 + (22.45 / slow + 600e-9 / 39e-6) * 1000,
      "ramp_max_ms": 12.45 / slow * 1000,
      "inrush_max_A": C_LOAD * fast + 0.020 + (TOTAL - AMP),
      "bulk_mJ": 0.5 * C_LOAD * 12.6**2 * 1000,
      "bleed_s": bleed * C_LOAD * log(12.6 / 0.5),
      "fault_source_plus_caps_J": 12.6 * 4 * 0.010 + 0.5 * (C_LOAD + 564e-6) * 12.6**2,
   }
