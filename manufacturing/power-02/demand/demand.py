"""Screen the proposed P2 Amp receiver at X4. SPDX-License-Identifier: MIT."""

import argparse
import hashlib
import sys
from math import acos, inf, log, pi, sin
from struct import iter_unpack

X4_LOW_V, X4_HIGH_V = 11.50, 12.45
X4_LIMIT_A, X4_MUTED_A, X4_MAX_F = 1.580, 0.020, 32e-6
IDLE_A, RUN_A, RAMP_S = 0.050, 1.400, 0.003
CHARGE_A, MUTED_BIAS_A = 0.010, 0.005
CHARGER, BRIDGE, SWING = 0.90, 0.88, 0.90
SUPPLY_W = X4_LOW_V * (RUN_A - IDLE_A) * CHARGER
RAMP_J = SUPPLY_W * RAMP_S / 2
FLOOR_V, MUTE_V, TARGET_V, TOP_V = 9.5, 9.8, 10.5, 11.0
MIN_F, MAX_F = 0.015 * 0.8, 0.015 * 1.2
USABLE_J_PER_F = (TARGET_V**2 - MUTE_V**2) / 2
USABLE_J = MIN_F * USABLE_J_PER_F
PCM_HZ, FRAME_BYTES = 44100, 8
PCM_SHA256 = "8e10544a617872d155f7b452baa8fdd38545602e3a29d8edb138df4bc47c663a"


def channel_w(ohms: float, current_a: float = RUN_A) -> float:
   """Apply both the low-line power budget and the differential sine swing limit."""
   available_w = X4_LOW_V * (current_a - IDLE_A) * CHARGER * BRIDGE / 2
   return min(available_w, (SWING * FLOOR_V) ** 2 / (2 * ohms))


def tone_j(channel: float, hz: float) -> float:
   """Integrate one excess lobe at full available input for equal in-phase sine loads."""
   mean_w = 2 * channel / BRIDGE
   if mean_w > SUPPLY_W:
      return inf
   if 2 * mean_w <= SUPPLY_W:
      return 0.0
   edge = acos(SUPPLY_W / mean_w - 1)
   return (mean_w * sin(edge) + (mean_w - SUPPLY_W) * edge) / (2 * pi * hz)


def music(pcm: bytes) -> tuple[float, float, float]:
   """Return mean and peak stereo watts and maximum unrecovered local joules for 44.1 kHz s32le."""
   if not pcm or len(pcm) % FRAME_BYTES:
      raise ValueError("Expected complete stereo frames")
   peak = max(abs(sample) for (sample,) in iter_unpack("<i", pcm))
   if not peak:
      raise ValueError("Cannot normalize silence")
   scale = 12 / peak**2
   total_w = peak_w = debt_j = largest_j = 0.0
   for left, right in iter_unpack("<ii", pcm):
      stereo_w = (left**2 + right**2) * scale
      peak_w = max(peak_w, stereo_w)
      total_w += stereo_w
      debt_j = max(0.0, debt_j + (stereo_w / BRIDGE - SUPPLY_W) / PCM_HZ)
      largest_j = max(largest_j, debt_j)
   return total_w / (len(pcm) // FRAME_BYTES), peak_w, largest_j


def tone_table() -> str:
   """Show the maximum deficit with a separate allowance for an immediate linear ramp."""
   rows = ["| W/ch | Hz | Full input mJ | With ramp mJ | Required mF | Margin mJ |", "| ---: | ---: | ---: | ---: | ---: | ---: |"]
   for watts, hz in ((4, 20), (5, 20), (6, 20), (6, 40), (6, 60), (6, 1000)):
      full = tone_j(watts, hz)
      bound = full + RAMP_J
      rows.append(f"| {watts} | {hz} | {full * 1000:.2f} | {bound * 1000:.2f} | {bound * 1000 / USABLE_J_PER_F:.2f} | {(USABLE_J - bound) * 1000:.2f} |")
   return "\n".join(rows)


def study() -> dict[str, float]:
   """Compare the two stores and a rectangular 3 ms coincident stereo peak at 6 W/ch sine gain."""
   peak_w = 24 / BRIDGE
   deficit_j = peak_w * RAMP_S - RAMP_J
   return {
      "exposed_total_mJ": 500 * X4_MAX_F * X4_HIGH_V**2,
      "exposed_window_mJ": 500 * X4_MAX_F * (X4_HIGH_V**2 - X4_LOW_V**2),
      "receiver_headroom_mA": 1000 * (X4_LIMIT_A - RUN_A),
      "limit_input_W": X4_LOW_V * X4_LIMIT_A,
      "running_4ohm_W_per_channel": channel_w(4),
      "running_8ohm_W_per_channel": channel_w(8),
      "limit_4ohm_W_per_channel": channel_w(4, X4_LIMIT_A),
      "minimum_charger_efficiency_12W": 12 / (BRIDGE * X4_LOW_V * (RUN_A - IDLE_A)),
      "low_line_loss_W": X4_LOW_V * RUN_A - SUPPLY_W * BRIDGE,
      "high_line_loss_W": X4_HIGH_V * (RUN_A - (RUN_A - IDLE_A) * CHARGER * BRIDGE),
      "peak_without_buffer_A": IDLE_A + peak_w / (CHARGER * X4_LOW_V),
      "ramp_mJ": 1000 * RAMP_J,
      "peak_deficit_mJ": 1000 * deficit_j,
      "peak_delayed_mJ": 1000 * peak_w * RAMP_S,
      "recovery_silent_ms": 1000 * deficit_j / SUPPLY_W,
      "recovery_12W_average_ms": 1000 * deficit_j / (SUPPLY_W - 12 / BRIDGE),
      "usable_mJ": 1000 * USABLE_J,
      "turn_down_headroom_mJ": 500 * MIN_F * (TOP_V**2 - TARGET_V**2),
      "turn_down_lossless_mJ": 500 * X4_HIGH_V * (RUN_A - IDLE_A) * RAMP_S,
      "mute_reserve_ms": 500 * MIN_F * (MUTE_V**2 - FLOOR_V**2) / peak_w,
      "charge_current_mA": 1000 * (MUTED_BIAS_A + CHARGE_A),
      "charge_s": MAX_F * TARGET_V / CHARGE_A,
      "pass_loss_J": MAX_F * TARGET_V * (X4_HIGH_V - TARGET_V / 2),
      "fault_energy_J": MAX_F * TOP_V**2 / 2,
      "bypassed_charger_J": MAX_F * X4_HIGH_V**2 / 2,
      "bleed_100ohm_to_0.5V_s": 100 * MAX_F * log(TOP_V / 0.5),
   }


def main() -> None:
   """Run the self-contained study or check the optional decoded Blue Hour stream."""
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("--blue-hour", action="store_true", help="read decoded s32le stereo from stdin")
   if parser.parse_args().blue_hour:
      pcm = sys.stdin.buffer.read(192 * PCM_HZ * FRAME_BYTES + 1)
      if hashlib.sha256(pcm).hexdigest() != PCM_SHA256:
         parser.error("Expected the complete Blue Hour PCM stream documented in README.md")
      mean, peak, debt = music(pcm)
      sys.stdout.write(f"Stereo mean {mean:.4f} W, peak {peak:.4f} W, full input {debt * 1000:.4f} mJ, with ramp {(debt + RAMP_J) * 1000:.4f} mJ\n")
      return
   sys.stdout.write("".join(f"{name} = {value:.6f}\n" for name, value in study().items()))
   sys.stdout.write(tone_table() + "\n")


if __name__ == "__main__":
   main()
