"""Interruption sensitivity and failed controls for P1.1. SPDX-License-Identifier: MIT."""

from dataclasses import dataclass, replace
from itertools import product


@dataclass(frozen=True)
class Stress:
   """Time in us except dt in ns. L in uH except stray in nH, C in uF, R in mOhm."""

   local: float = 32
   proximal: float = 16
   linp: float = 0.25
   loutp: float = 0.25
   esr: float = 20
   prox_esr: float = 1
   lag: float = 8
   opening: float = 0.5
   tvs_a: float = 233
   knee: float = 0.37
   rd: float = 3
   stray: float = 10
   loop_r: float = 20
   fault_r: float = 10
   dt: float = 10
   bus_cap: float = 564
   burst: float = 4
   overshoot: float = 0

   def parameters(self) -> str:
      """Serialize the named fields using ngspice scale factors."""
      return "".join(
         f".param {k}={getattr(self, k)}{scale}\n"
         for scale, fields in (
            ("u", "local proximal linp loutp lag opening bus_cap overshoot"),
            ("n", "stray dt"),
            ("m", "esr prox_esr rd loop_r fault_r"),
            ("", "tvs_a knee burst"),
         )
         for k in fields.split()
      )


def suite() -> dict[str, Stress]:
   """Retain P1 failures, sweep independent inductances and challenge P1.1."""
   p1 = Stress(proximal=44.8, lag=30, prox_esr=30, tvs_a=69.8, knee=0.35, rd=14, stray=0.001, loop_r=60, fault_r=100)
   new = Stress()
   cases = {
      "remote_only": replace(p1, local=100, proximal=0.001),
      "near_min": p1,
      "near_max": replace(p1, proximal=67.2, esr=5),
      "long_loop": replace(p1, linp=1, loutp=1),
      "low_fault": replace(p1, fault_r=10),
      "low_loss": replace(p1, fault_r=10, lag=8, loop_r=20, prox_esr=10),
      "new_match": replace(new, proximal=44.8, prox_esr=10),
      "hot_loop": replace(new, esr=5, loop_r=60, fault_r=100, proximal=50.6, prox_esr=10),
      "short_lead": replace(new, stray=1),
      "long_lead": replace(new, stray=30),
      "one_leg": replace(new, rd=6),
      "zero_fault": replace(new, fault_r=0.1),
      "source_esr": replace(new, esr=5),
      "large_bulk": replace(new, proximal=50.6, prox_esr=10),
      "extra_loss": replace(new, loop_r=60),
   }
   for i, (lin, lout, lag, fall, fault) in enumerate(product((0.25, 1), (0.25, 1), (8, 30, 100), (0.1, 0.5, 10, 30), (10, 100)), 1):
      cases[f"grid{i:02d}"] = replace(new, linp=lin, loutp=lout, lag=lag, opening=fall, fault_r=fault)
   for i, (lin, lout, lag, overshoot) in enumerate(product((0.25, 1), (0.25, 1), (8, 30), (0, 0.4, 5)), 1):
      cases[f"limit{i:02d}"] = replace(new, linp=lin, loutp=lout, lag=lag, bus_cap=1, burst=25 if overshoot else 4, overshoot=overshoot)
   for name in ("low_loss", "new_match", "grid01", "long_lead", "grid25"):
      cases[name + "_fine"] = replace(cases[name], dt=2)
   return cases
