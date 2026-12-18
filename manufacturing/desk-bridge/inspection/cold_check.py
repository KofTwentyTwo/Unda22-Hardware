"""Create or check one unpowered DOCK-02 inspection record."""

import argparse
import csv
import hashlib
import logging
import re
from collections.abc import Iterator
from datetime import UTC, date, datetime
from decimal import Decimal
from itertools import combinations
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "DOCK-02.sha256"
LOGGER = logging.getLogger(__name__)
CONTINUITY_OHM = 1
ISOLATION_MOHM = 10
HEADER = ("stage", "check", "point_a", "point_b", "unit", "criterion", "observation", "uncertainty")
NETS = ("AMP_12", "AMP_RET", "PLAYER_12", "PLAYER_RET", "A1", "AREF", "A2", "B1", "BREF", "B2")
PROBES = tuple(f"W{i} {net}" for i, net in enumerate(NETS, start=1))
BOARDS = {"bridge_serial": "DeskBridge 01", "upper_serial": "DockCoupon 01 at J1", "lower_serial": "DockCoupon 01 at J2"}
CONNECTORS = ("bridge J1", "upper J1", "bridge J2", "lower J1")
PINS = ("5", "6", "15", "16")
PLACEHOLDERS = {"na", "n/a", "none", "null", "nan", "unknown", "tbd", "pending", "pass", "fail", "true", "false", "ok", "0"}


def plan(digest: str) -> Iterator[tuple[str, ...]]:
   """Specify the fixed cells in probing order, independently of the board generator."""
   yield "setup", "DOCK-02", "DeskBridge 01", "2x DockCoupon 01", "SHA-256", digest
   for field in ("sample", "operator", "instrument_serial", "calibration", "setup_evidence"):
      yield "setup", field, "", "", "", "ID"
   for field in ("calibrated_on", "expires_on"):
      yield "setup", field, "", "", "UTC", "YYYY-MM-DD"
   for stage in ("before", "after"):
      if stage == "after":
         yield stage, "refit_evidence", "", "", "", "ID"
      for board, revision in BOARDS.items():
         yield stage, board, revision, "", "", "ID"
      yield stage, "raw_evidence", "", "", "", "ID"
      for connector in CONNECTORS:
         for pin in PINS:
            for check in ("solder", "contact"):
               yield stage, check, connector, pin, "", "intact"
      for probe in PROBES:
         yield stage, "continuity", f"upper {probe}", f"lower {probe}", "ohm", f"R + U < {CONTINUITY_OHM}"
      for first, second in combinations(PROBES, 2):
         yield stage, "isolation", f"upper {first}", f"lower {second}", "Mohm", f"R - U > {ISOLATION_MOHM}"
      yield stage, "completed", "", "", "UTC", "YYYY-MM-DDThh:mm:ssZ"


def template(path: Path, digest: str) -> None:
   """Create a blank sheet without overwriting an existing inspection."""
   with path.open("x", newline="", encoding="utf-8") as stream:
      writer = csv.writer(stream, lineterminator="\n")
      writer.writerow(HEADER)
      writer.writerows((*fixed, "", "") for fixed in plan(digest))


def number(value: str) -> Decimal:
   """Bound both operands so addition and subtraction are exact at default precision."""
   if not re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,12})?", value):
      raise ValueError("expected a nonnegative decimal (up to 12 digits on each side)")
   return Decimal(value)


def observation(check: str, criterion: str, value: str, uncertainty: str) -> None:
   """Validate the observation and apply a strict guard band in the row's units."""
   if check in ("continuity", "isolation"):
      reading = number(value.removeprefix(">") if check == "isolation" else value)
      margin = number(uncertainty)
      if margin <= 0:
         raise ValueError("positive uncertainty required")
      if (check == "continuity" and reading + margin >= CONTINUITY_OHM) or (check == "isolation" and reading - margin <= ISOLATION_MOHM):
         raise ValueError(f"outside limit {criterion}")
   elif uncertainty:
      raise ValueError("unexpected uncertainty")
   elif check == "DOCK-02" and value:
      raise ValueError("unexpected manifest observation")
   elif criterion == "ID" and (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", value) or value.lower() in PLACEHOLDERS):
      raise ValueError("expected a traceable ID")
   elif criterion == "intact" and value != criterion:
      raise ValueError("missing or failed inspection")
   elif criterion.startswith("YYYY") and not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}" + (r"T[0-9]{2}:[0-9]{2}:[0-9]{2}Z" if check == "completed" else ""), value):
      raise ValueError(f"expected {criterion}")


def identities(data: dict[tuple[str, str], str]) -> None:
   """Require the same three serialized parts, independent records and valid dates."""
   serials = [data["before", board].lower() for board in BOARDS]
   if len(set(serials)) != len(BOARDS) or any(data["before", board] != data["after", board] for board in BOARDS):
      raise ValueError("duplicate, changed or swapped board serials")
   evidence = [value.lower() for (_, field), value in data.items() if field.endswith("_evidence")]
   if len(set(evidence)) != len(evidence):
      raise ValueError("duplicate evidence ID")
   start = date.fromisoformat(data["setup", "calibrated_on"])
   expiry = date.fromisoformat(data["setup", "expires_on"])
   before = datetime.fromisoformat(data["before", "completed"])
   after = datetime.fromisoformat(data["after", "completed"])
   if not (start <= before.date() and before < after <= datetime.now(UTC) and after.date() < expiry):
      raise ValueError("pass times out of order, in future or outside calibration")


def check(path: Path, digest: str) -> None:
   """Reject an incomplete, altered or out-of-limit sheet and identify the first error."""
   data = {}
   with path.open(newline="", encoding="utf-8-sig") as stream:
      reader = csv.reader(stream, strict=True)
      if tuple(next(reader, [])) != HEADER:
         raise ValueError("unexpected header")
      for line, fixed in enumerate(plan(digest), start=2):
         row = next(reader, [])
         if len(row) != len(HEADER) or tuple(row[:-2]) != fixed:
            raise ValueError(f"row {line}: expected {', '.join(fixed)} and two entry cells")
         stage, field = fixed[:2]
         try:
            observation(field, fixed[-1], *row[-2:])
         except ValueError as error:
            raise ValueError(f"row {line} ({stage} {field}): {error}") from error
         if fixed[-1] == "ID" or fixed[-1].startswith("YYYY"):
            data[stage, field] = row[-2]
      if next(reader, None) is not None:
         raise ValueError("unexpected trailing rows")
   identities(data)


def main() -> None:
   """Bind both commands to an independently supplied digest of the local manifest."""
   parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
   parser.add_argument("command", choices=("template", "check"))
   parser.add_argument("path", type=Path)
   parser.add_argument("--manifest-sha256", required=True)
   args = parser.parse_args()
   try:
      manifest = MANIFEST.read_bytes()
      digest = hashlib.sha256(manifest).hexdigest()
      if not manifest.strip() or args.manifest_sha256.lower() != digest:
         raise ValueError("missing content or wrong SHA-256 for DOCK-02.sha256")
      if args.command == "template":
         template(args.path, digest)
      else:
         check(args.path, digest)
         LOGGER.info("Both recorded sweeps meet the cold limits. Human evidence review required. No power authorization.")
   except (OSError, csv.Error, ValueError) as error:
      parser.error(f"HOLD: {error}")


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO, format="%(message)s")
   main()
