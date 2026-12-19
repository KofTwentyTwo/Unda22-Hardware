"""Reproducible S48 load and protection screens. No hardware I/O.

SPDX-License-Identifier: MIT
"""

import csv
import itertools
import math
from pathlib import Path

LOW_LOAD = 4
MIN_V, RAIL_MIN, BRIDGE_MAX = 40, 45, 0.2
ROOT = Path(__file__).resolve().parent


def dump(name: str, header: str, rows: list) -> None:
   """Persist SI results at a fixed decimal precision."""
   with (ROOT / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
      writer = csv.writer(f, lineterminator="\n")
      writer.writerow(header.split())
      for row in rows:
         writer.writerow([f"{x:.6f}" if isinstance(x, float) else x for x in row])


def bridge_loss(name: str, um: float = 90, temp: float = 90, contact_mohm: float = 0.65) -> float:
   """Two terminal boards, both poles and both interfaces. Uniform strip screen."""
   sheet = 1.724e-5 * (1 + 0.00393 * (temp - 20)) / (um / 1000)
   # Charge only a single layer at the two port landings, ignore parallel copper.
   ports = 4 * (7 / 5.5 + 2.5 / 3.4)
   if name == "Rack48":
      span = 2 * 48 / 20 + 4 * 6.5 / 3.4 + (4 * 12 + 4 * math.hypot(4, 6.5)) / 7.6
   elif name == "Desk48":
      span = 2 * (27.65 / 15 + 10 / 3.4 + 2 * math.hypot(2.5, 5) / 7)
   else:
      raise ValueError(name)
   return (ports + span) * sheet + 4 * contact_mohm / 1000


def dividers(top: float, bottom: float, rising: bool, extra_sink: float = 0) -> tuple[float, float]:
   """Include production tolerance and additional relative temperature allowance."""
   values = []
   for a, b, threshold, leak in itertools.product((0.9975, 1.0025), (0.9975, 1.0025), (0.4925, 0.5075), (-1e-8, 1e-8 + extra_sink)):
      upper, lower = a * top, b * bottom
      for hysteresis in (0.020, 0.032) if rising else (0,):
         values.append((threshold + hysteresis) * (1 + upper / lower) + leak * upper)
   return min(values), max(values)


def supply(watts: float, ohms: int, hz: float, amps: float, eta: float | None = None) -> tuple[float, float, float | None, str]:
   """DC link into two equal in-phase sine loads, inverse power model above 40 V.

   The load capacitors are 4 x 330 uF minus tolerance. Assume all reserve
   capacitance is local to the Amp. Omit ESR and cable inductance here. The
   companion SPICE deck separately models these effects on the rack.
   """
   cap, source, loop = 0.001056, 47.04, 0.090
   if not (ohms in (4, 8) and amps > 0 and cap > 0 and hz > 0 and loop > 0):
      raise ValueError("Load model parameters")
   efficiency = eta or (0.87 if ohms == LOW_LOAD else 0.90)
   fixed = 4.5 + (12.45 * 2.0 / 0.85 + 2)
   mean = 2 * watts / efficiency
   dt = min(1 / (2 * hz * 256), 0.05 * loop * cap)
   steps = math.ceil(1 / (2 * hz * dt))
   dt = 1 / (2 * hz * steps)
   voltage = source
   low, crest, sum_sq, count = source, 0, 0, 0
   cycles = max(4, math.ceil(20 * loop * cap * 2 * hz) + 1)
   wave = [fixed + mean * (1 - math.cos(2 * math.pi * (i + 0.5) / steps)) for i in range(steps)]
   for turn in range(cycles):
      for power in wave:
         branch = min(amps, max(0, (source - voltage) / loop))
         voltage += dt * (branch - power / voltage) / cap
         low, crest = min(low, voltage), max(crest, branch)
         if voltage < MIN_V:
            return low, crest, None, "STOP_AT_40V"
         if turn == cycles - 1:
            sum_sq += branch**2
            count += 1
   return low, crest, math.sqrt(sum_sq / count), "IN_WINDOW" if low >= RAIL_MIN else "BELOW_45V"


def main() -> None:
   """Regenerate all resistive, load and protection screens."""
   rows = []
   for name, contact, thick in itertools.product(("Desk48", "Rack48"), (0.65, 1.3, 1.8), (90, 105)):
      r = bridge_loss(name, thick, 90, contact)
      rows.append([name, thick, 90, contact, 1e3 * r, 1e4 * r, 100 * r, "IN_BUDGET" if 10 * r <= BRIDGE_MAX else "OVER_200mV"])
   dump("bridge", "Board Cu_um Temp_C Contact_mOhm Loop_mOhm At10A_mV Heat_W Screen", rows)
   rows = []
   for (load, watts), frequency, current in itertools.product(((8, 100), (4, 150)), (20, 40, 80, 200, 1000), (10, 12, 15, 17)):
      low, peak, rms, verdict = supply(watts, load, frequency, current)
      rows.append([load, watts, frequency, current, low, peak, rms, verdict])
   dump("demand", "Ohm W_ch Hz Limit_A Min_V Peak_A RMS_A Screen", rows)
   rows = []
   for name, upper, lower, hyst in (("UV_fall", 40200, 499, False), ("UV_rise", 40200, 499, True), ("OV_rise", 100000, 976, False)):
      rows.append([name, *dividers(upper, lower, hyst, 10e-6 if name.startswith("UV_") else 0), "V"])
   max_c = (1593.46 + 12 + 0.12 + 100) * 1e-6
   min_r, max_r = 0.002 * 0.98, 0.002 * 1.02
   rows += [
      ["OCP_forward_normal", 0.040 / max_r, 0.060 / min_r, "A"],
      ["OCP_forward_at_zero", 0.030 / max_r, 0.070 / min_r, "A"],
      ["OCP_reverse_magnitude", 0.001 / max_r, 0.005 / min_r, "A"],
      ["Ramp_estimate", 20e-6 / (39e-9 * 1.05) / 1e3, 60e-6 / (39e-9 * 0.95) / 1e3, "V/ms"],
      ["Charge_plus_start", 0, max_c * 60e-6 / (39e-9 * 0.95) + 1.6 + 0.010 + 50.4 / 4653, "A"],
      ["Stored_energy", 0, 0.5 * max_c * 50.4**2, "J"],
      ["Discharge_50.4_to_1", 0, max_c * 4747 * math.log(50.4), "s"],
      ["Undocked_50.4_to_1", 0, 1593.46e-6 * 15150 * math.log(50.4), "s"],
      ["Undocked_single_open", 0, 1593.46e-6 * 30300 * math.log(50.4), "s"],
      ["Q3_loss_10A", 0.0048 * 10**2, 0.010 * 10**2, "W"],
      ["Q3_drop_17A", 0.0048 * 17, 0.010 * 17, "V"],
      ["Stage_heat_8ohm", 200 / 0.90 - 200, 200 / 0.85 - 200, "W"],
      ["Stage_heat_4ohm", 300 / 0.87 - 300, 300 / 0.85 - 300, "W"],
   ]
   dump("protection", "Function Low High Units", rows)


if __name__ == "__main__":
   main()
