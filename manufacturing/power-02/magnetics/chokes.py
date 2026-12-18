"""Screen the two POWER-02 windings and isolated receiver discharge. SPDX-License-Identifier: MIT."""

import csv
import sys
from math import atan2, exp, sqrt
from pathlib import Path

VOLTAGE_V = 12.45
CURRENT_A = 1.6
CAP_UF = 32.0
FLOOR_UH = 4.896
SEVERE_UH = 3.808
REVERSE_A = 35.0


def parts() -> tuple[dict[str, str], dict[str, str]]:
   """Keep the source and receiver rows in physical order."""
   with Path(__file__).with_name("BOM.csv").open(encoding="utf-8", newline="") as data:
      source, receiver = csv.DictReader(data)
   return source, receiver


def upper_uh(part: dict[str, str]) -> float:
   """Return the small-signal high corner in microhenries."""
   return float(part["L_uH"]) * (1 + float(part["Tolerance_pct"]) / 100)


def winding_mohm(part: dict[str, str], temp_c: float) -> float:
   """Extrapolate the published 20 C maximum using the project's copper slope."""
   return float(part["DCR20_max_mOhm"]) * (1 + 0.00393 * (temp_c - 20))


def first_peak(inductance_uh: float, resistance_mohm: float) -> tuple[float, float]:
   """Return reverse amperes and microseconds for an underdamped series discharge from zero current."""
   alpha = resistance_mohm / (2000 * inductance_uh)
   omega = sqrt(1 / (inductance_uh * CAP_UF) - alpha**2)
   peak_us = atan2(omega, alpha) / omega
   return VOLTAGE_V * sqrt(CAP_UF / inductance_uh) * exp(-alpha * peak_us), peak_us


def lossless_limit(inductance_uh: float, initial_uh: float) -> tuple[float, float]:
   """Bound current from initial stored energy and invert for allowable capacitance at 35 A."""
   initial = initial_uh * CURRENT_A**2
   current_a = sqrt((CAP_UF * VOLTAGE_V**2 + initial) / inductance_uh)
   cap_uf = (inductance_uh * REVERSE_A**2 - initial) / VOLTAGE_V**2
   return current_a, cap_uf


def report() -> str:
   """Produce deterministic engineering tables for the review notes."""
   source, receiver = parts()
   high_uh = upper_uh(receiver)
   lines = ["| Winding °C | L1 mΩ | L2 mΩ | Sum mΩ | Drop mV | Loss mW |", "| --- | --- | --- | --- | --- | --- |"]
   for temp_c in (20, 85, 125):
      first = winding_mohm(source, temp_c)
      second = winding_mohm(receiver, temp_c)
      total = first + second
      lines.append(f"| {temp_c} | {first:.4f} | {second:.4f} | {total:.4f} | {total * CURRENT_A:.3f} | {total * CURRENT_A**2:.3f} |")
   lines.extend(("", "| L2 µH | First peak A | Time µs | Energy bound A | C at 35 A, µF |", "| --- | --- | --- | --- | --- |"))
   for inductance in (high_uh, float(receiver["L_uH"]), FLOOR_UH, SEVERE_UH):
      peak, time_us = first_peak(inductance, 20 + 10)
      limit, cap = lossless_limit(inductance, high_uh)
      lines.append(f"| {inductance:.3f} | {peak:.3f} | {time_us:.3f} | {limit:.3f} | {cap:.3f} |")
   return "\n".join(lines) + "\n"


if __name__ == "__main__":
   sys.stdout.buffer.write(report().encode("utf-8"))
