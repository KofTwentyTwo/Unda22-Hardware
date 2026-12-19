"""Check the Entry48 analog trip model with ngspice 45.2. SPDX-License-Identifier: MIT."""

import csv
import math
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOLD_HIGH = 4.7
NOMINAL_R9 = 44200
NOMINAL_R10 = 100000
DROP_DELAY = 50e-6
UV_MIN = 0.4925
COMP_MAX = 1.30
FAULT_LOADS = (10, 15, 47.04 / 3.09, 17)


@dataclass(frozen=True)
class Corner:
   """Bound sensor output, reference, RC components and output-low voltage."""

   slope: float
   offset: float
   threshold: float
   low: float
   r9: float
   r10: float
   cap: float

   @property
   def ratio(self) -> float:
      """Refer comparator feedback to the current-amplifier output."""
      return self.r9 / self.r10

   @property
   def tau(self) -> float:
      """Both resistors charge C7 during sensing and holding."""
      return self.r9 * self.cap / (1 + self.ratio)

   @property
   def pickup(self) -> float:
      """Return the DC trip threshold in amperes through RS1."""
      return (self.threshold * (1 + self.ratio) - self.low * self.ratio - self.offset) / self.slope

   @property
   def held(self) -> float:
      """Minimum final comparator input with INA output clamped to zero."""
      return HOLD_HIGH * self.ratio / (1 + self.ratio)

   def opening(self, amps: float) -> float:
      """Predict isolation for an ideal constant current and an uncharged C7."""
      target = (self.slope * amps + self.offset + self.low * self.ratio) / (1 + self.ratio)
      if target <= self.threshold:
         return math.inf
      return -self.tau * math.log1p(-self.threshold / target) + DROP_DELAY


EARLY = Corner(0.2 * 1.02 * 1.0025, 0.025, 1.180, 0.2, NOMINAL_R9 * 0.9975, NOMINAL_R10 * 1.0025, 1.32e-6)
NOMINAL = Corner(0.2, 0, 1.242, 0, NOMINAL_R9, NOMINAL_R10, 2.2e-6)
LATE = Corner(0.2 * 0.98 * 0.9975, -0.025, COMP_MAX, 0, NOMINAL_R9 * 1.0025, NOMINAL_R10 * 0.9975, 3.08e-6)
CASES = {"early": EARLY, "nominal": NOMINAL, "late": LATE}


def run(deck: str, keys: list[str]) -> list[float]:
   """Run one disposable deck and reject failed measurements."""
   binary = shutil.which("ngspice")
   if not binary:
      raise FileNotFoundError("ngspice 45.2 required")
   with tempfile.TemporaryDirectory() as scratch:
      path = Path(scratch) / "check.cir"
      path.write_text(deck, encoding="ascii")
      response = subprocess.run([binary, "-n", "-b", path.name], cwd=scratch, text=True, capture_output=True, check=False, timeout=120)  # noqa: S603
   raw = response.stdout + response.stderr
   values = {key: float(value) for key, value in re.findall(r"^(\w+)\s*=\s*([-+\d.eE]+)", raw, re.M) if key in keys}
   if response.returncode or set(keys) != set(values) or not all(map(math.isfinite, values.values())) or "aborted" in raw.lower():
      raise ValueError(raw[-1800:])
   return [values[k] for k in keys]


def dc(corner: Corner, amps: float) -> list[float]:
   """Simulate a closed loop with the measured current removed after opening."""
   template = (ROOT / "disconnect.cir.in").read_text(encoding="ascii")
   for key, value in {**vars(corner), "amps": amps}.items():
      template = template.replace("@" + key, f"{value:.12g}")
   result = run(template, ["isolated", "finalavg", "finaluv", "residual", "letthrough"])
   if not math.isclose(result[0], corner.opening(amps), abs_tol=20e-6) or result[1] < COMP_MAX or result[2] >= UV_MIN or result[3] != 0:
      raise ValueError(f"Trip time, latch or UV mismatch: {corner} {amps} {result}")
   return result


def rack(watts: int, limit: int) -> list[float]:
   """Replay the 2 µH, 20 Hz source waveform through all three pre-trip networks."""
   source = (ROOT.parent / "simulation/rack.cir.in").read_text(encoding="ascii").split(".tran")[0]
   for key, value in {"watts": watts, "limit": limit, "eta": 0.85, "hz": 20, "uh": 2, "volts": 47.04, "house": "2+12.45*2.00/.85"}.items():
      source = source.replace("@" + key, str(value))
   lines = [source, ".tran 5u 1 0 5u uic", ".meas tran peak max par('-i(Vref)') from=0.9 to=1", ".meas tran mean avg par('-i(Vref)') from=0.9 to=1"]
   for name, c in CASES.items():
      lines += [
         f"B{name} ina{name} 0 V=max(0,min(4.6,-i(Vref)*{c.slope}+({c.offset})))",
         f"R9{name} ina{name} a{name} {c.r9}",
         f"V{name} lo{name} 0 {c.low}",
         f"R10{name} lo{name} a{name} {c.r10}",
         f"C7{name} a{name} 0 {c.cap} ic=0",
         f".meas tran {name} max v(a{name}) from=0.9 to=1",
      ]
   return run("\n".join([*lines, ".end", ""]), ["peak", "mean", *CASES])


def save(name: str, header: str, rows: list[list]) -> None:
   """Write units and preserve failed corners in the analysis records."""
   with (ROOT / (name + ".csv")).open("w", encoding="utf8", newline="") as stream:
      csv.writer(stream, lineterminator="\n").writerows([header.split(), *[[f"{v:.7f}" if isinstance(v, float) else v for v in row] for row in rows]])


def main() -> None:
   """Recreate the constant-current and audio-load studies."""
   trips = [[name, c.pickup, c.tau, amps, c.opening(amps), *dc(c, amps)] for (name, c), amps in product(CASES.items(), FAULT_LOADS)]
   save("disconnect", "Corner Pickup_A Tau_s Step_A Predicted_s Simulated_s Held_V UV_V Residual_A I2t_A2s", trips)
   sweeps = []
   for watts, limit in ((85, 10), (100, 17), (150, 17)):
      peak, mean, *maxima = rack(watts, limit)
      for (name, c), maximum in zip(CASES.items(), maxima, strict=True):
         sweeps.append([watts, limit, peak, mean, name, maximum, c.threshold, c.threshold - maximum, "TRIP" if maximum >= c.threshold else "BELOW_TRIP"])
   save("waveform", "W_per_channel Clamp_A Source_peak_A Source_mean_A Corner Average_peak_V Threshold_V Margin_V Screen", sweeps)


if __name__ == "__main__":
   main()
