"""Regenerate, check all P1 pins, then screen ngspice traces. SPDX-License-Identifier: MIT."""

import math
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import pairwise

# Physical thresholds are kept beside their checks with units in the report.
# ruff: noqa: PLR2004
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from corners import AMP, C_LOAD, R_OTHER, R_SHUNT_PATH, TOTAL, TRIP, V_REG, envelope
from schematic import BASE, NETS, design, read_bom
from stress import Stress, suite


def require(condition: bool, message: str) -> None:
   """Fail closed with a useful diagnostic even under optimized Python."""
   if not condition:
      raise ValueError(message)


def run(work: Path, *args: str) -> str:
   """Run locally installed engineering tools on repository inputs only."""
   tool = shutil.which(args[0])
   if not tool:
      raise FileNotFoundError(args[0])
   reply = subprocess.run([tool, *args[1:]], cwd=work, capture_output=True, text=True, timeout=90, check=False)  # noqa: S603
   log = reply.stdout + reply.stderr
   require(reply.returncode == 0, log)
   return log


def inspect_sheet(work: Path) -> None:
   """Compare every exported connection, part number and value with the source."""
   for name, body in design().items():
      require((BASE / name).read_text(encoding="utf8") == body, f"Stale file {name}")
      (work / name).write_text(body, encoding="utf8")
   run(work, "kicad-cli", "sch", "erc", "--severity-all", "--exit-code-violations", "--output", "erc.txt", "AmpGuard.kicad_sch")
   run(work, "kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "--output", "pins.xml", "AmpGuard.kicad_sch")
   doc = ElementTree.parse(work / "pins.xml")  # noqa: S314 - fresh local KiCad export
   pins = {}
   for net in doc.findall("nets/net"):
      net_name = net.attrib["name"]
      for pin in net.findall("node"):
         key = (pin.attrib["ref"], pin.attrib["pin"])
         require(key not in pins, f"Duplicate {key}")
         pins[key] = "-" if net_name.startswith("unconnected-") else net_name.removeprefix("/")
   expected = {(ref, str(i)): net for ref, nets in NETS.items() for i, net in enumerate(nets.split(), 1)}
   require(expected == pins, f"Net difference {expected.items() ^ pins.items()}")
   actual = {c.attrib["ref"]: (c.findtext("value"), c.findtext("fields/field[@name='MPN']")) for c in doc.findall("components/comp")}
   bom = {r: (part["Value"], part.get("MPN", "")) for r, part in read_bom().items()}
   require(actual == bom, f"Part difference {actual.items() ^ bom.items()}")
   sys.stdout.write(f"KiCad ERC clean. Compared {len(pins)} pins on {len(actual)} references, including two boundaries.\n")


def cases() -> dict[str, dict[str, float]]:
   """Use distinct corners for nuisance trip, failure to interrupt and peak stress."""
   limits = envelope()
   hot = dict(vin=11.70, after=11.70, rs=R_SHUNT_PATH, vreg=V_REG, rother=R_OTHER, ith=limits["selected_early_A"], storage=564e-6, sink=0, bulk=C_LOAD, delay=30e-6, normal=AMP, fault=AMP, shorted=0, uv=limits["uv_fall_max_V"], ov=limits["ov_rise_min_V"], slew=limits["fast_V_per_s"])  # noqa: C408
   cold = dict(hot, vin=12.45, after=12.45, rs=0.010, vreg=0.0036, rother=0.021, ith=limits["selected_late_A"], slew=limits["slow_V_per_s"], uv=limits["uv_fall_min_V"], ov=limits["ov_rise_max_V"])
   return {
      "hot": hot,
      "prior_bulk": dict(hot, bulk=470e-6),
      "cold": cold,
      "edge": dict(cold, fault=1.751),
      "overload": dict(hot, ith=limits["selected_late_A"], fault=2.20),
      "brownout": dict(hot, after=10.2, sink=4, delay=100e-6),
      "overvoltage": dict(cold, after=13.8, delay=100e-6, fault=0.020),
      "reverse": dict(cold, after=11.35, sink=100, storage=1e-9, normal=0.020, fault=0.020),
      "reverse_missed": dict(cold, after=11.8, sink=100, storage=1e-9, normal=0.020, fault=0.020),
      "short": dict(cold, shorted=1),
      "stuck_on": dict(cold, shorted=1, delay=1),
      "too_much_bulk": dict(hot, bulk=1200e-6),
   }


def read_trace(path: Path) -> list[list[float]]:
   """Reject empty, truncated, non-finite or out-of-order simulation results."""
   with path.open(encoding="ascii") as stream:
      hdr = next(stream).split()
      require(hdr == ["time", "v(j7)", "v(raw)", "v(rail)", "v(sense)", "v(trip)", "v(rev)", "v(watts)", "v(ctl)"], str(hdr))
      rows = [list(map(float, line.split())) for line in stream]
   require(bool(rows) and rows[0][0] == 0 and math.isclose(rows[-1][0], 0.053), "Incomplete transient")
   previous = -1e-8
   for row in rows:
      require(len(row) == len(hdr) and all(map(math.isfinite, row)) and 0 < row[0] - previous <= 0.51e-6, "Corrupt trace")
      previous = row[0]
   return rows


def check_event(name: str, params: dict[str, float], before_trip: list[list[float]]) -> None:
   """Check the intended pre-trip threshold and reject competing triggers."""
   if name == "edge":
      require(max(r[4] for r in before_trip) >= TRIP, name + " below 110%")
   if name in ("overvoltage", "brownout"):
      require(max(r[4] for r in before_trip) < params["ith"], name + " overcurrent first")
      require(max(r[6] for r in before_trip) < 1, name + " reverse first")
      if name == "overvoltage":
         require(min(r[2] for r in before_trip) >= params["uv"] and before_trip[-1][2] > params["ov"], name)
      else:
         require(max(r[2] for r in before_trip) <= params["ov"] and before_trip[-1][2] < params["uv"], name)


def summarize(name: str, params: dict[str, float], rows: list[list[float]]) -> str:
   """Check expected behavior, including failures that must remain visible."""
   pre = [r for r in rows if 0.048 < r[0] < 0.050]
   event = [r for r in rows if r[0] >= 0.050]
   peak = max(r[4] for r in rows if r[0] < 0.045)
   level = min(r[3] for r in pre)
   late = [r for r in rows if r[0] > 0.052]
   if name == "too_much_bulk":
      require(peak > params["ith"] and level < 1 and rows[-1][5] > 1, name)
      return f"{name:16s} {peak:8.4f}  REJECT   Inrush trip as expected"
   ceiling = 0.83 if name == "prior_bulk" else 0.20
   require(0.08 < peak < ceiling and 11.50 <= level <= 12.45 and max(r[5] for r in pre) < 1, name + " startup")
   if not name.startswith("reverse"):
      require(all(AMP <= r[4] <= TOTAL and 0 < r[1] - r[3] <= 0.200 for r in pre), name + " load")
   exposure = sum((a[7] + b[7]) * (b[0] - a[0]) * 500 for a, b in pairwise(event))
   high = max(r[4] for r in event)
   low = min(r[4] for r in event)
   start = f"{name:16s} {peak:8.4f} {level:8.4f} {high:9.3f} {low:9.3f} {exposure:9.3f}"
   if name in ("hot", "cold", "prior_bulk"):
      require(all(r[5] < 1 and r[6] < 1 and AMP <= r[4] <= TOTAL for r in event), name)
      return start + "   steady"
   if name in ("short", "stuck_on"):
      faultpk = max(r[8] * r[3] / 0.1 for r in event)
      require(faultpk > high, name + " missing local discharge")
      start += f"   faultpk {faultpk:.3f} A"
   if name == "stuck_on":
      require(max(r[4] for r in late) > AMP and high > 4 and min(r[1] for r in event) < 5, name)
      return start + "   REJECT   re-energizes"
   if name == "reverse_missed":
      require(low < -16 and all(r[6] < 1 and r[4] > 0.02 for r in late), name)
      return start + "   REJECT   reverse pulse without sustained detection"
   if name == "reverse":
      require(low < -16 and all(r[6] > 1 and abs(r[4] - 0.007) < 1e-5 for r in late), name)
      return start + f"   reverse off {(next(r[0] for r in event if r[6] > 1) - 0.050) * 1e6:.2f} us"
   trip = next(r[0] for r in event if r[5] > 1)
   require(all(r[5] > 1 and abs(r[4] - 0.007) < 1e-5 for r in late), name + " did not stay off")
   require(0 < trip - 0.050 < 0.010, name + " time")
   if name in ("edge", "overload", "short"):
      require(high >= params["ith"], name + " comparator")
   if name == "short":
      require(high > 4, name + " missing upstream discharge")
   before_trip = [r for r in event if r[0] < trip]
   check_event(name, params, before_trip)
   return start + f"   off {(trip - 0.050) * 1e6:.2f} us"


def simulate(work: Path) -> None:
   """Run each case in isolation with an explicit parameter file and fresh trace."""
   sys.stdout.write("case             start_A    pre_V    maxJ7_A   minJ7_A   feed_mJ   after 50ms\n")
   for name, params in cases().items():
      case = work / name
      case.mkdir()
      shutil.copyfile(BASE / "branch.cir", case / "branch.cir")
      (case / "case.inc").write_text("".join(f".param {key}={value:.12g}\n" for key, value in params.items()), encoding="ascii")
      log = run(case, "ngspice", "-b", "branch.cir")
      require(not any(x in log.lower() for x in ("error", "abort", "failed", "warning")), log)
      rows = read_trace(case / "trace.txt")
      sys.stdout.write(summarize(name, params, rows) + "\n")


def interrupt_case(work: Path, name: str, case: Stress) -> tuple[float, ...]:
   """Use isolated decks and reject partial, failed, or invalid transient data."""
   temp = work / name
   temp.mkdir()
   shutil.copyfile(BASE / "interrupt.cir", temp / "interrupt.cir")
   (temp / "case.inc").write_text(case.parameters(), encoding="ascii")
   log = run(temp, "ngspice", "-b", "interrupt.cir")
   require(not any(x in log.lower() for x in ("error", "abort", "failed", "warning")), name + log)
   metrics = {k: float(v) for k, v in re.findall(r"(?m)^([a-z0-9]+)\s+=\s+([-+.0-9e]+)", log)}
   values = tuple(metrics[k] for k in ("j7pk", "fwdpk", "rawpk", "protmin", "freepk", "rawmin", "restored", "residual", "faultpk", "kpmin", "kmmin"))
   require(all(map(math.isfinite, values)) and values[0] > 4 and values[1] > 4 and values[8] > 4, name)
   return values


def interruption(work: Path) -> None:
   """Preserve negative controls and label endpoint violations without granting clearance."""
   scenarios = suite()
   sys.stdout.write("interrupt         Lin  Lout  lag  fall fault   J7_A  link_A faultpk_A   RAW_V   PROTmin_V    D2_A    D3_A  RAWmin_V   KPmin_V   KMmin_V restored_V residual_V\n")
   records = {}
   with ThreadPoolExecutor(max_workers=4) as pool:
      jobs = {key: pool.submit(interrupt_case, work, key, p) for key, p in scenarios.items()}
      for name, job in jobs.items():
         p = scenarios[name]
         result = job.result()
         records[name] = result
         peak, link, raw, prot, free, rawmin, recovery, residual, faultpk, kpmin, kmmin = result
         tvs = max(0, raw - 15.9) * p.tvs_a / 5.6
         baseline = p.tvs_a < 100
         floor = -0.3 if baseline else -1.0
         flags = []
         if prot <= floor:
            flags.append("OUT")
         if rawmin < 3:
            flags.append("RAW")
         if min(kpmin, kmmin) <= -0.3:
            flags.append("U2")
         if tvs > p.tvs_a:
            flags.append("TVS")
         if not baseline and free > (60 if p.rd == 6 else 120):
            flags.append("D3")
         if abs(recovery - 12.45) > 0.01 or abs(residual) > 0.01:
            flags.append("recovery")
         status = "REJECT " + ",".join(flags) if flags else "study only"
         sys.stdout.write(f"{name:16s} {p.linp:4.2f} {p.loutp:5.2f} {p.lag:4} {p.opening:5} {p.fault_r:5} {peak:6.2f} {link:7.2f} {faultpk:9.2f} {raw:7.3f} {prot:11.5f} {tvs:7.2f} {free:7.2f} {rawmin:9.4f} {kpmin:9.4f} {kmmin:9.4f} {recovery:11.5f} {residual:10.5f}  {status}\n")
         if baseline:
            require(("OUT" in flags) == (name not in ("near_min", "near_max")), name + " P1 controls changed")
         if name.endswith("_fine"):
            coarse = records[name.removesuffix("_fine")]
            require(all(math.isclose(a, b, abs_tol=0.002, rel_tol=0.005) for a, b in zip(coarse, result, strict=True)), name + " did not converge")
   require(records["grid03"][3] < -2 and records["long_lead"][3] < -3 and records["new_match"][3] < -1, "Re-evaluate P1.1 OUT failures")
   require(max(records["limit01"][-2:]) < -0.3 and records["limit01"][8] > 300, "Check shunt common-mode and fault peak")
   require(records["limit01"][3] < -1 and records["limit01"][1] > 50, "Re-evaluate limited source pulse")
   require(abs(records["low_loss"][3] + 1.2885) < 0.002 and abs(records["low_fault"][3] + 0.4341) < 0.002, "Independent controls changed")


if __name__ == "__main__":
   with TemporaryDirectory(prefix="p1-") as folder:
      directory = Path(folder)
      inspect_sheet(directory)
      for metric, number in envelope().items():
         sys.stdout.write(f"{metric} {number:.6f}\n")
      interruption(directory)
      simulate(directory)
      sys.stdout.write("P1.1 FAILS transient limits. HOLD fabrication and power.\n")
