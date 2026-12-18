"""Screen loaded and interrupted states for POWER-02. SPDX-License-Identifier: MIT."""

import argparse
import csv
import hashlib
import math
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, replace
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

HOME = Path(__file__).resolve().parent
CIRCUIT = (HOME / "link.cir").read_text(encoding="ascii")


@dataclass(frozen=True)
class Case:
   """Use the engineering units encoded in params, including ns for dt."""

   node: str = "rx"
   vin: float = 12.45
   explore: bool = False
   aux: float = 0
   pickup: float = 0
   lin: float = 0.25
   esr: float = 20
   rup: float = 4
   rprox: float = 1
   cprox: float = 16
   rsh: float = 10.2
   lsh: float = 5
   tsesl: float = 1
   ctsn: float = 100
   esl: float = 2
   damp: float = 100
   snub: float = 1
   coss: float = 1
   ron: float = 2
   knee: float = 0.37
   rd: float = 3
   stray: float = 10
   choke: float = 4.896
   choke2: float = 4.896
   clamp: int = 1
   rw: float = 1.4
   rw2: float = 3.8
   ls: float = 5
   tap: float = 100
   lspan: float = 0.25
   rspan: float = 20
   rload: float = 20
   cap: float = 32
   lesl: float = 2
   cbuf: float = 0
   rbuf: float = 1.0
   use: float = 7.9
   start: float = 10
   rise: float = 1
   step: float = 0
   sine: float = 0
   hz: float = 7500
   fault: int = 1
   edge: float = 0.1
   hold: float = 140
   rf: float = 10
   lag: float = 2
   fall: float = 0.1
   up_lag: float = 8
   trip: float = 1.85
   stuck: int = 0
   endtime: float = 250
   dt: float = 10

   def params(self) -> str:
      """Map each study input to exactly one SPICE parameter."""
      values = asdict(self)
      values.pop("node")
      values.pop("explore")
      result = []
      for scale, keys in (("m", "aux esr rup rprox rsh damp ron rd rw rw2 rspan rload rf"), ("u", "cbuf lin cprox snub choke choke2 lspan cap start rise edge hold lag fall up_lag endtime"), ("n", "pickup lesl tsesl ctsn ls tap esl lsh coss stray dt"), ("", "vin knee use rbuf step sine hz clamp fault trip stuck")):
         for key in keys.split():
            result.append(f".param {key}={values.pop(key)}{scale}\n")
      if values:
         raise ValueError(values)
      return "".join(result)


def model_for(p: Case) -> str:
   """Derive the exact deck, including the optional unbuilt input experiment."""
   model = CIRCUIT.replace("@FAULT@", p.node)
   if not p.cbuf:
      model = "\n".join(line for line in model.splitlines() if not line.startswith(("Rdam ", "Cdam "))) + "\n"
   if p.explore:
      extra = (HOME / "alternative.inc").read_text(encoding="ascii").strip()
      model = model.replace("Lsh km cut {lsh}", extra).replace("v(km,cut)", "v(km,pri0)")
      model = model.replace("Rf7 bus j7 42.9m", "Bf7 bus j7 I=min(2.5,v(bus,j7)/42.9m)\nCf7 j7 0 100n")
   return model


def solve(name: str, p: Case) -> dict[str, float]:
   """Execute one isolated batch and refuse incomplete transient results."""
   if p.node not in ("rx", "tx", "load", "sw", "cut", "ts", "prot"):
      raise ValueError("fault")
   with TemporaryDirectory() as folder:
      wd = Path(folder)
      (wd / "case.inc").write_text(p.params(), encoding="ascii")
      model = model_for(p)
      (wd / "link.cir").write_text(model, encoding="ascii")
      tool = shutil.which("ngspice")
      if not tool:
         raise FileNotFoundError("ngspice")
      out = subprocess.run([tool, "-b", "link.cir"], cwd=wd, capture_output=True, text=True, timeout=90, check=False)  # noqa: S603 -- fixed simulator command and model in a private directory
   log = out.stdout + "\n" + out.stderr
   if out.returncode or any(word in log.lower() for word in ("warn", "error", "failed", "abort")):
      raise ValueError(name + " " + log[-1800:])
   row = {k: float(v) for k, v in re.findall(r"(?m)^([a-z0-9]+)\s+=\s+([-+.0-9e]+)", log)}
   names = MEASURES
   if not all(k in row and math.isfinite(row[k]) for k in names):
      raise ValueError(name, log[-1500:])
   return {k: row[k] for k in names}


def trials() -> dict[str, Case]:
   """Repeat every interruption at the two exposed ends and the local load."""
   base = Case()
   hard = replace(base, esl=6, stray=30, lsh=15, snub=0.45, coss=0.5, cprox=50.6, lin=1, esr=5, rf=0.1, dt=5)
   high = replace(base, choke=8.16, choke2=7.82, lspan=1, rspan=78, damp=120, cprox=50.6, stray=30, esl=5, rf=100)
   faults = {
      "base": base,
      "quiet": replace(base, use=1e6),
      "hard": hard,
      "high": high,
      "low": replace(base, choke=3.808, choke2=3.808, rload=1, rf=1, use=1e6),
      "lag4": replace(base, lag=4, fall=0.5, lin=1, esr=5),
      "lag8": replace(base, lag=8, fall=0.5, lin=1),
      "slow": replace(base, fall=2, up_lag=30),
      "stuck": replace(base, stuck=1),
      "bounce": replace(base, hold=18, lspan=1, rspan=75, stray=30, esl=5),
      "split": replace(base, cap=10, cbuf=22),
      "flat": replace(base, lesl=0.001),
      "long_edge": replace(hard, edge=1),
   }
   all_cases = {f"{node}_{label}": replace(p, node=node) for node in ("rx", "tx", "load") for label, p in faults.items()}
   all_cases["rx_no_d11"] = replace(hard, clamp=0)
   all_cases["rx_no_ts"] = replace(hard, ctsn=0.01, ls=2)
   all_cases["rx_long_path"] = replace(hard, tsesl=6, ls=30)
   all_cases["rx_short_pulse"] = replace(base, hold=1)
   all_cases["load_short_pulse"] = replace(base, node="load", hold=1)
   for node in ("rx", "load"):
      all_cases[node + "_pickup"] = replace(base, node=node, pickup=0.5)
   for label in ("rx_base", "load_base", "rx_hard", "tx_bounce", "load_hard"):
      all_cases[label + "_fine"] = replace(all_cases[label], dt=2)
   step = replace(base, vin=11.802, aux=15.8, fault=0, use=1e6, trip=1.605, hold=300, dt=50, choke=8.16, choke2=7.82, rspan=80, lspan=1, rup=19.8, ron=3)
   for suffix, p in (("rack", step), ("light", replace(step, vin=12.45, rspan=20)), ("split", replace(step, cap=10, cbuf=22))):
      for rise in (1, 100, 500, 1000, 3000):
         all_cases[f"{suffix}_ramp_{rise}"] = replace(p, rise=rise, step=1.58, endtime=2 * rise + 540)
   for ma in (750, 900, 1100, 1350):
      all_cases[f"rack_pulse_{ma}"] = replace(step, rise=1, step=ma / 1000, endtime=542)
   for current in (1.4, 1.5, 1.54):
      all_cases[f"rack_reserve_{round(current * 1000)}"] = replace(step, rise=3000, step=current, endtime=6540)
   all_cases["rack_ramp_pickup"] = replace(all_cases["rack_ramp_3000"], pickup=0.5)
   all_cases["rack_ramp_5000"] = replace(step, rise=5000, step=1.58, endtime=10540)
   for point in ("sw", "cut", "ts", "prot"):
      all_cases[point + "_inside"] = replace(base, node=point, rf=100, dt=2)
   all_cases["sw_inside_fine"] = replace(all_cases["sw_inside"], dt=0.5)
   wave = replace(step, use=15, choke=6.8, choke2=6.8, rspan=20, lspan=0.25, ron=2, sine=0.15, endtime=1800)
   for kind, src in (("lo", 11.802), ("hi", 12.45)):
      for hz in (2500, 5000, 7500, 10000, 15000):
         for scheme, cap in (("bare", 32), ("damped", 10)):
            all_cases[f"{kind}_{scheme}_{hz}"] = replace(wave, vin=src, hz=hz, cap=cap, cbuf=32 - cap)
      all_cases[kind + "_bare_7500_fine"] = replace(wave, vin=src, dt=10)
   for name in ("sw_inside", "ts_inside", "cut_inside", "prot_inside", "rx_base", "load_base", "rx_hard", "rx_stuck", "rx_lag8", "hi_damped_7500", "lo_damped_7500", "rack_reserve_1400", "sw_inside_fine"):
      all_cases["alt_" + name] = replace(all_cases[name], explore=True)
   return all_cases


MEASURES = tuple(line.split()[2] for line in CIRCUIT.splitlines() if line.startswith(".meas"))
SUMMARY = HOME / "results.csv"
Readings = dict[str, float]
Results = dict[str, Readings]


SUPPLY_LIMIT = 4
OUT_MINUS_RAW_CEILING = 5
LOAD_TRANSIENT = 16
L1_LIMIT = 20
SPIKE_LIMIT = 24
L2_LIMIT = 35
OUT_MINUS_RAW_FLOOR = -65
INA_FLOOR = -0.3
TS_FLOOR = -4.61
OFF = 0.01
ON = 0.99
X4_MIN = 11.50
NORMAL_MAX = 12.45
J7_MAX = 1.6
J7_MIN = 11.70


def flags(p: Case, r: Readings) -> str:
   """Reject crossed screens. An unflagged sensitivity never grants a release."""

   def peak(positive: str, negative: str) -> float:
      return max(r[positive], -r[negative])

   signals = {
      "BUS": bool(p.fault) and r["inpk"] > SUPPLY_LIMIT,
      "U1": r["protlo"] < -1 or r["diffhi"] > OUT_MINUS_RAW_CEILING or r["difflo"] < OUT_MINUS_RAW_FLOOR,
      "U2": min(r["kpsense"], r["protlo"]) < INA_FLOOR,
      "TS": r["tslo"] < TS_FLOOR,
      "VDS": max(r["q3hi"], r["q4hi"]) > SPIKE_LIMIT,
      "L1": peak("l1pk", "l1neg") > L1_LIMIT,
      "L2": peak("l2pk", "l2neg") > L2_LIMIT,
      "POST": max(peak("txhi", "txlo"), peak("rxhi", "rxlo")) > SPIKE_LIMIT,
      "CUT": bool(p.fault) and r["endgate"] > OFF,
      "LOAD": bool(p.fault) and (r["loadlo"] < -1 or r["loadhi"] > LOAD_TRANSIENT),
      "TRIP": not p.fault and r["endgate"] < ON,
      "DROOP": not p.fault and r["loadlo"] < X4_MIN,
      "RISE": not p.fault and r["loadhi"] > NORMAL_MAX,
      "PEAK": not p.fault and r["inpk"] > J7_MAX,
      "FEED": not p.fault and (r["jlow"] < J7_MIN or r["jhigh"] > NORMAL_MAX),
   }
   return "+".join(key for key, bad in signals.items() if bad) or "unqualified"


def check_rows(data: Results) -> None:
   """Enforce coverage and finite measurements. Compare paired timestep runs."""
   if list(data) != list(trials()):
      raise ValueError("Missing, duplicated or reordered trials")
   for name, row in data.items():
      if tuple(row) != MEASURES or not all(map(math.isfinite, row.values())):
         raise ValueError(f"{name} missing or nonfinite measurement")
      if name.endswith("_fine"):
         compare(name, data[name.removesuffix("_fine")], row)
   if len(set(trials().values())) != len(trials()):
      raise ValueError("Repeated parameters")


def compare(name: str, expected: Readings, actual: Readings) -> None:
   """Require 1% or an absolute floor in V, A, s, J or dimensionless timer units."""
   for key, value in expected.items():
      floor = {"timeon": 2e-8, "energyd11": 1e-7, "faultenergy": 1e-7, "endgate": 0.001}.get(key, 0.02)
      if not math.isclose(actual[key], value, rel_tol=0.01, abs_tol=floor):
         raise ValueError(f"{name} {key} drifted from {value} to {actual[key]}")


def render(data: Results) -> str:
   """Regenerate study labels and case fingerprints from the source deck."""
   check_rows(data)
   output = StringIO()
   writer = csv.writer(output, lineterminator="\n")
   writer.writerow(["name", "case_sha256", "flags", *MEASURES])
   for name, p in trials().items():
      r = data[name]
      fingerprint = hashlib.sha256((model_for(p) + p.params()).encode("ascii")).hexdigest()
      writer.writerow([name, fingerprint, flags(p, r), *(format(r[k], ".8g") for k in MEASURES)])
   return output.getvalue()


def load_results(source: Path = SUMMARY) -> Results:
   """Verify stored data without requiring the simulator."""
   recorded = source.read_bytes().decode("ascii")
   data = {r["name"]: {key: float(r[key]) for key in MEASURES} for r in csv.DictReader(StringIO(recorded))}
   if render(data) != recorded:
      raise ValueError("Stale transient study")
   return data


def run_all() -> Results:
   """Keep trial order fixed, including when tests run concurrently."""
   with ThreadPoolExecutor(max_workers=6) as pool:
      jobs = {name: pool.submit(solve, name, p) for name, p in trials().items()}
      return {name: job.result() for name, job in jobs.items()}


def main() -> None:
   """Check frozen data by default and optionally repeat all simulations."""
   parser = argparse.ArgumentParser(description=__doc__)
   choice = parser.add_mutually_exclusive_group()
   choice.add_argument("--replay", action="store_true", help="Require ngspice and compare measurements and screen decisions")
   choice.add_argument("--export", type=Path, help="Write a new candidate CSV for review at a previously unused path")
   args = parser.parse_args()
   if args.export:
      text = render(run_all())
      with args.export.open("x", encoding="ascii", newline="") as stream:
         stream.write(text)
      return
   data = load_results()
   if args.replay:
      fresh = run_all()
      check_rows(fresh)
      for name, p in trials().items():
         compare(name, data[name], fresh[name])
         if flags(p, data[name]) != flags(p, fresh[name]):
            raise ValueError(f"Changed result for {name}")
   sys.stdout.write(f"POWER-02 | {len(data)} cases | {len(MEASURES)} measurements per case | HOLD\n")


if __name__ == "__main__":
   main()
