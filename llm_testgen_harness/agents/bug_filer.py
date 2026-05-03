from __future__ import annotations

from llm_testgen_harness.models import GeneratedTests, PytestResult, TriageReport


class BugFilingAgent:
    def draft(self, generated: GeneratedTests, result: PytestResult, triage: TriageReport) -> dict[str, str]:
        if result.passed:
            return {}
        return {
            "title": f"Generated pytest failure in {generated.path.name}",
            "summary": triage.summary,
            "reproduction": f"python -m pytest {generated.path} -q",
            "evidence": (result.stdout + "\n" + result.stderr).strip()[-3000:],
        }
