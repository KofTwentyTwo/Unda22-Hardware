"""Check extraction coverage and high-severity alerts in the pinned CodeQL SARIF reports."""

import json
import logging
import math
import sys
from pathlib import Path

LANGUAGES = {"python": "py", "cpp": "cpp", "javascript": "js", "csharp": "cs"}
HIGH = 7.0
MAX_SCORE = 10.0
LOG = logging.getLogger(__name__)


def sources(notes: list[dict], descriptor: str) -> set[str]:
   """Collect file identities reported by the extractor for one diagnostic."""
   return {location["physicalLocation"]["artifactLocation"]["uri"] for note in notes if note.get("descriptor", {}).get("id") == descriptor for location in note["locations"]}


def check_extraction(run: dict, prefix: str) -> None:
   """Require a successful analysis covering every file in this language's baseline."""
   (invocation,) = run["invocations"]
   if invocation["executionSuccessful"] is not True:
      raise ValueError("CodeQL invocation failed")
   notes = invocation["toolExecutionNotifications"]
   expected = sources(notes, f"{prefix}/baseline/expected-extracted-files")
   extracted = sources(notes, f"{prefix}/diagnostics/successfully-extracted-files")
   if not expected or expected - extracted:
      raise ValueError(f"{prefix} coverage incomplete or empty. Missing files {sorted(expected - extracted)!r}")
   LOG.info("%s covered all %d expected files", prefix, len(expected))
   for note in notes:
      if note.get("level") == "error":
         LOG.warning("%s extractor diagnostic %r", prefix, note["message"]["text"])


def blocks(rule: dict) -> bool:
   """Apply the numeric threshold even when SARIF describes a result as a warning."""
   properties = rule.get("properties", {})
   if "security-severity" not in properties:
      return rule.get("defaultConfiguration", {}).get("level") == "error"
   value = properties["security-severity"]
   if value is None or isinstance(value, bool):
      raise ValueError("Invalid CodeQL security severity")
   score = float(value)
   if not math.isfinite(score) or not 0 <= score <= MAX_SCORE:
      raise ValueError("Invalid CodeQL security severity")
   return score >= HIGH


def check(report: dict, prefix: str) -> int:
   """Reject missing or mismatched reports and count alerts that must stop a merge."""
   (run,) = report["runs"]
   driver = run["tool"]["driver"]
   if report["version"] != "2.1.0" or driver["name"] != "CodeQL":
      raise ValueError("Expected a CodeQL SARIF 2.1.0 report")
   check_extraction(run, prefix)
   rules = {rule["id"]: rule for rule in driver["rules"]}
   if not rules or len(rules) != len(driver["rules"]) or not isinstance(run["results"], list):
      raise ValueError("Invalid CodeQL rules or results")
   failures = 0
   for result in run["results"]:
      rule = rules[result["ruleId"]]
      blocked = blocks(rule) or ("security-severity" not in rule.get("properties", {}) and result.get("level") == "error")
      location = result.get("locations", [{}])[0].get("physicalLocation", {})
      LOG.log(logging.ERROR if blocked else logging.WARNING, "%s %r at %r line %s", prefix, rule["id"], location.get("artifactLocation", {}).get("uri"), location.get("region", {}).get("startLine"))
      failures += int(blocked)
   LOG.info("%s checked %d rules and found %d alerts (%d blocking)", prefix, len(rules), len(run["results"]), failures)
   return failures


def main(directory: Path) -> int:
   """Read exactly one report for each supported language in the repository."""
   failures = sum(check(json.loads((directory / f"{language}.sarif").read_bytes()), prefix) for language, prefix in LANGUAGES.items())
   return int(failures != 0)


if __name__ == "__main__":
   logging.basicConfig(level=logging.INFO)
   sys.exit(main(Path(sys.argv[1])))
