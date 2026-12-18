"""Write or check a disconnected POWER-01 span record offline."""

import argparse
import csv
import hashlib
import logging
import re
from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path

LOG = logging.getLogger(__name__)
LEDGER = Path(__file__).resolve().parents[1] / "POWER-01.sha256"
HEADER = ("stage", "check", "point", "unit", "criterion", "observation", "uncertainty")
SPANS = {"AmpDesk": ("AD-01", "lower", "upper"), "AmpRack": ("AR-01", "left", "right")}
TOOLS = ("four-wire", "isolation", "temperature", "geometry")
RAILS = {"W1 AMP_12": ("P11", "P21"), "W2 AMP_RET": ("P12", "P22")}
POSTS = ("P11", "P12", "P21", "P22")
STAGES = ("initial", "refit")
DIRECTIONS = ("S1 to S2", "S2 to S1")
POST_LIMIT = 10
LOOP_LIMIT = 80
ISOLATION_MIN = 10
DATE = "YYYY-MM-DD"
STAMP = "YYYY-MM-DDThh:mm:ssZ"
INVALID_IDS = {"na", "n/a", "none", "null", "nan", "unknown", "tbd", "pending", "pass", "fail", "true", "false", "ok", "0"}
Key = tuple[str, str, str]


def electrical(stage: str) -> Iterator[tuple[str, ...]]:
   """Keep isolation, whole rails and overlapping post readings separate."""
   for seat in ("S1", "S2"):
      yield stage, "isolation", f"{seat} W1 to W2", "Mohm", f"R - U > {ISOLATION_MIN}"
      for probe in ("W1", "W2"):
         yield stage, "isolation", f"{seat} {probe} to isolated metal", "Mohm", f"R - U > {ISOLATION_MIN}"
   for direction in DIRECTIONS:
      for rail, posts in RAILS.items():
         yield stage, "span", f"{rail} {direction}", "mohm", f"guarded loop <= {LOOP_LIMIT}"
         for post in posts:
            yield stage, "post", f"{post} {rail} {direction}", "mohm", f"R + U <= {POST_LIMIT}"


def plan(span: str) -> Iterator[tuple[str, ...]]:
   """Generate the fixed instructions and bind the sheet to this review ledger."""
   revision, source, load = SPANS[span]
   ledger = LEDGER.read_bytes()
   if not ledger.strip():
      raise ValueError("empty POWER-01 ledger")
   yield "setup", "POWER-01", span, "SHA256", hashlib.sha256(ledger).hexdigest()
   for item in ("sample", "operator", "fixture", "lot_map", "incoming_evidence", "setup_evidence"):
      yield "setup", item, "", "", "ID"
   for tool in TOOLS:
      for item, rule in (("instrument", "ID"), ("certificate", "ID"), ("calibrated", DATE), ("expires", DATE)):
         yield "setup", item, tool, "UTC" if rule == DATE else "", rule
   for stage in STAGES:
      if stage == "refit":
         yield stage, "removal_evidence", "", "", "ID"
      yield stage, "started", "", "UTC", STAMP
      yield stage, "disconnected", "all sources removed and discharged", "", "verified"
      yield stage, "ambient", "fixture", "degC", "18 <= R +/- U <= 22"
      yield stage, "serial", revision, "", "ID"
      yield stage, "orientation", revision, "", "F.Cu facing ports"
      for seat, position, guides in (("S1 IN", source, "H1 H2 H7"), ("S2 AMP", load, "H3 H4 H8")):
         for part in ("AP-01", "SEAT-01"):
            yield stage, "serial", f"{seat} {part}", "", "ID"
         yield stage, "position", seat, "", position
         yield stage, "orientation", seat, "", "F.Cu facing bridge"
         yield stage, "guides", f"{seat} H1 H2 H7 to bridge {guides}", "", "all intact"
         yield stage, "polarity", seat, "", "W1 AMP_12 W2 AMP_RET"
      yield stage, "engagement", "both ends before metal contact", "", "six guides engaged"
      for post in POSTS:
         yield stage, "hardware_id", post, "", "ID"
         yield stage, "joint", f"{post} both faces and witness marks", "", "intact"
         yield stage, "gap", post, "mm", "7.873 <= R +/- U <= 8.127"
      yield from electrical(stage)
      yield stage, "raw_evidence", "", "", "ID"
      yield stage, "completed", "", "UTC", STAMP


def template(path: Path, span: str) -> None:
   """Resolve the ledger before exclusively creating a blank UTF-8 CSV."""
   rows = list(plan(span))
   with path.open("x", encoding="utf-8", newline="") as stream:
      writer = csv.writer(stream, lineterminator="\n")
      writer.writerow(HEADER)
      writer.writerows((*row, "", "") for row in rows)


def number(value: str) -> Decimal:
   """Bound operands to keep guard-band sums exact under default decimal precision."""
   if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,12})?", value):
      raise ValueError("expected an unsigned decimal")
   return Decimal(value)


def upper(field: str, value: str, uncertainty: str) -> Decimal:
   """Check both limits where applicable and return the upper uncertainty bound."""
   reading = number(value.removeprefix(">") if field == "isolation" else value)
   margin = number(uncertainty)
   low, high = reading - margin, reading + margin
   if margin <= 0:
      raise ValueError("positive uncertainty required")
   if field == "isolation" and low <= ISOLATION_MIN:
      raise ValueError("insufficient isolation")
   if field in ("post", "span") and (reading <= 0 or (field == "post" and high > POST_LIMIT)):
      raise ValueError("invalid resistance or post above limit")
   if field == "ambient" and not (Decimal("18") <= low and high <= Decimal("22")):
      raise ValueError("outside ambient range")
   if field == "gap" and not (Decimal("7.873") <= low and high <= Decimal("8.127")):
      raise ValueError("outside gap range")
   return high


def entry(field: str, rule: str, value: str) -> None:
   """Validate IDs, date syntax and literal observations."""
   if field == "POWER-01":
      if value:
         raise ValueError("keep the ledger row unchanged")
   elif rule == "ID":
      if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", value) or value.lower() in INVALID_IDS:
         raise ValueError("traceable ID required")
   elif rule in (DATE, STAMP):
      if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}" + (r"T[0-9]{2}:[0-9]{2}:[0-9]{2}Z" if rule == STAMP else ""), value):
         raise ValueError(f"expected {rule}")
   elif value != rule:
      raise ValueError(f"missing or failed check, expected {rule}")


def reconcile(data: dict[Key, str], spans: dict[tuple[str, str], Decimal]) -> None:
   """Compare both sweeps against the same traceable sample and calibration windows."""
   identities = {(field, point): value for (stage, field, point), value in data.items() if stage == "initial" and field in ("serial", "hardware_id")}
   if len({value.lower() for value in identities.values()}) != len(identities) or any(data["refit", *key] != value for key, value in identities.items()):
      raise ValueError("duplicate, changed or swapped serial or hardware ID")
   evidence = [value.lower() for (_, field, _), value in data.items() if field.endswith("_evidence")]
   if len(set(evidence)) != len(evidence):
      raise ValueError("reused evidence ID")
   times = [datetime.fromisoformat(data[stage, event, ""]) for stage in STAGES for event in ("started", "completed")]
   if not (times[0] < times[1] < times[2] < times[3] <= datetime.now(UTC)):
      raise ValueError("sweeps overlap, are out of order or are in the future")
   for tool in TOOLS:
      if not (date.fromisoformat(data["setup", "calibrated", tool]) <= times[0].date() and times[-1].date() < date.fromisoformat(data["setup", "expires", tool])):
         raise ValueError(f"{tool} calibration does not cover both sweeps")
   for stage in STAGES:
      loop = sum(max(spans[stage, f"{rail} {direction}"] for direction in DIRECTIONS) for rail in RAILS)
      if loop > LOOP_LIMIT:
         raise ValueError(f"{stage} W-to-W loop upper bound {loop} mOhm exceeds {LOOP_LIMIT} mOhm")


def check(path: Path, span: str) -> None:
   """Reject changed fixed cells, incomplete observations and out-of-limit records."""
   data: dict[Key, str] = {}
   spans: dict[tuple[str, str], Decimal] = {}
   with path.open(encoding="utf-8-sig", newline="") as stream:
      reader = csv.reader(stream, strict=True)
      if tuple(next(reader, [])) != HEADER:
         raise ValueError("unexpected header")
      for line, fixed in enumerate(plan(span), 2):
         row = next(reader, [])
         if len(row) != len(HEADER) or tuple(row[:-2]) != fixed:
            raise ValueError(f"row {line} missing or changed, expected {fixed}")
         stage, field, point, unit, rule = fixed
         value, uncertainty = row[-2:]
         try:
            if unit in ("mohm", "Mohm", "degC", "mm"):
               high = upper(field, value, uncertainty)
               if field == "span":
                  spans[stage, point] = high
            else:
               if uncertainty:
                  raise ValueError("unexpected uncertainty")
               entry(field, rule, value)
               data[stage, field, point] = value
         except ValueError as error:
            raise ValueError(f"row {line} ({stage} {field} {point}) {error}") from error
      if next(reader, None) is not None:
         raise ValueError("unexpected trailing row")
   reconcile(data, spans)


def main() -> None:
   """Keep the physical decision on hold regardless of the recorded result."""
   parser = argparse.ArgumentParser(description=__doc__)
   parser.add_argument("command", choices=("template", "check"))
   parser.add_argument("span", choices=SPANS)
   parser.add_argument("path", type=Path)
   args = parser.parse_args()
   try:
      if args.command == "template":
         template(args.path, args.span)
      else:
         check(args.path, args.span)
         LOG.info("Cold record within proposed limits. HOLD for human evidence review. No power authorization.")
   except (OSError, ValueError, csv.Error) as error:
      parser.error(f"HOLD: {error}")


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO, format="%(message)s")
   main()
