from __future__ import annotations

import re

from llm_testgen_harness.models import PytestResult, TriageReport


class FailureTriageAgent:
    def triage(self, result: PytestResult) -> TriageReport:
        if result.passed:
            return TriageReport(
                status="passed",
                summary="Pytest completed successfully.",
                suspected_causes=[],
                next_actions=["Add the generated tests to the project test suite."],
            )

        combined = f"{result.stdout}\n{result.stderr}"
        suspected_causes = self._suspected_causes(combined)
        return TriageReport(
            status="failed",
            summary=self._failure_summary(combined),
            suspected_causes=suspected_causes,
            next_actions=[
                "Inspect the failing assertion and target implementation.",
                "Decide whether the generated expectation matches the intended behavior.",
                "Keep the failing case if it captures a real regression.",
            ],
        )

    def _failure_summary(self, output: str) -> str:
        failed = re.search(r"E\s+Failed: .+", output)
        if failed:
            return failed.group(0).removeprefix("E").strip()
        assertion = re.search(r"E\s+assert .+", output)
        if assertion:
            return assertion.group(0).strip()
        last_line = next((line for line in reversed(output.splitlines()) if line.strip()), "")
        return last_line or "Pytest failed without a visible assertion summary."

    def _suspected_causes(self, output: str) -> list[str]:
        causes: list[str] = []
        if "AssertionError" in output or "assert" in output:
            causes.append("Behavior mismatch between generated expectation and implementation.")
        if "DID NOT RAISE" in output:
            causes.append("Expected exception was not raised by the implementation.")
        if "ImportError" in output or "ModuleNotFoundError" in output:
            causes.append("Generated test import path or PYTHONPATH setup is wrong.")
        if "SyntaxError" in output:
            causes.append("Generated test file contains invalid Python.")
        if "No module named pytest" in output:
            causes.append("Pytest is not installed in the active Python environment.")
        return causes or ["Unknown pytest failure; inspect full stdout and stderr."]
