"""Regression tests for the CodeQL job's SARIF gate."""

import json
import tempfile
import unittest
from pathlib import Path

from check_codeql import LANGUAGES, check, main


def report(prefix: str = "py") -> dict:
   """Build one minimal, successful CodeQL invocation with complete extraction."""
   location = {"physicalLocation": {"artifactLocation": {"uri": "source"}}}
   notes = [{"descriptor": {"id": f"{prefix}/{kind}"}, "locations": [location]} for kind in ("baseline/expected-extracted-files", "diagnostics/successfully-extracted-files")]
   rule = {"id": "rule", "properties": {"security-severity": "7.0"}}
   driver = {"name": "CodeQL", "rules": [rule]}
   invocation = {"executionSuccessful": True, "toolExecutionNotifications": notes}
   run = {"invocations": [invocation], "tool": {"driver": driver}, "results": []}
   return {"version": "2.1.0", "runs": [run]}


class GateTests(unittest.TestCase):
   """Cover policy boundaries and partial scans with real job entry points."""

   def test_threshold(self) -> None:
      """A low SARIF level cannot mask high or critical security severity."""
      data = report()
      run = data["runs"][0]
      run["results"] = [{"ruleId": "rule", "level": "warning"}]
      for value, expected in (("6.9", 0), ("7.0", 1), ("10", 1)):
         with self.subTest(value=value), self.assertLogs("check_codeql"):
            run["tool"]["driver"]["rules"][0]["properties"]["security-severity"] = value
            self.assertEqual(check(data, "py"), expected)

   def test_bad_rule(self) -> None:
      """Do not accept unknown or malformed rule references and scores."""
      data = report()
      run = data["runs"][0]
      run["results"] = [{"ruleId": "missing"}]
      with self.assertRaises(KeyError):
         check(data, "py")
      run["results"] = [{"ruleId": "rule", "level": "error"}]
      properties = run["tool"]["driver"]["rules"][0]["properties"]
      for value in ("NaN", "broken", -1, True, None, 11):
         with self.subTest(value=value), self.assertRaises(ValueError):
            properties["security-severity"] = value
            check(data, "py")
      properties.clear()
      with self.assertLogs("check_codeql"):
         self.assertEqual(check(data, "py"), 1)

   def test_incomplete(self) -> None:
      """Fail if the invocation failed, omitted files or scanned another language."""
      data = report()
      invocation = data["runs"][0]["invocations"][0]
      with self.assertRaises(ValueError):
         check(data, "cpp")
      invocation["executionSuccessful"] = False
      with self.assertRaises(ValueError):
         check(data, "py")
      invocation["executionSuccessful"] = True
      invocation["toolExecutionNotifications"].pop()
      with self.assertRaises(ValueError):
         check(data, "py")

   def test_job(self) -> None:
      """Require four reports and fail the entire job on any blocking finding."""
      with tempfile.TemporaryDirectory() as scratch:
         path = Path(scratch)
         for language, prefix in LANGUAGES.items():
            (path / f"{language}.sarif").write_text(json.dumps(report(prefix)), encoding="utf-8")
         self.assertEqual(main(path), 0)
         data = report("cs")
         data["runs"][0]["results"] = [{"ruleId": "rule"}]
         last = path / "csharp.sarif"
         last.write_text(json.dumps(data), encoding="utf-8")
         with self.assertLogs("check_codeql"):
            self.assertEqual(main(path), 1)
         last.unlink()
         with self.assertRaises(FileNotFoundError):
            main(path)
