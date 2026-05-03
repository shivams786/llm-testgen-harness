from __future__ import annotations

import ast
import re

from llm_testgen_harness.models import EvalReport, GeneratedTests, GenerationPlan, PytestResult


class EvaluationAgent:
    def evaluate(
        self,
        plan: GenerationPlan,
        generated: GeneratedTests,
        pytest_result: PytestResult,
    ) -> EvalReport:
        checks = {
            "syntax": self._syntax_score(generated.content),
            "function_coverage": self._coverage_score(plan, generated.content),
            "assertion_density": self._assertion_score(generated.content),
            "pytest_result": 1.0 if pytest_result.passed else 0.35,
        }
        score = round(sum(checks.values()) / len(checks), 3)
        notes = self._notes(checks, pytest_result)
        return EvalReport(
            score=score,
            checks=checks,
            notes=notes,
            artifacts={"generated_tests": str(generated.path)},
        )

    def _syntax_score(self, content: str) -> float:
        try:
            ast.parse(content)
        except SyntaxError:
            return 0.0
        return 1.0

    def _coverage_score(self, plan: GenerationPlan, content: str) -> float:
        if not plan.functions:
            return 0.0
        hits = sum(1 for function in plan.functions if re.search(rf"\b{function.name}\(", content))
        return hits / len(plan.functions)

    def _assertion_score(self, content: str) -> float:
        tests = max(content.count("def test_"), 1)
        assertions = content.count("assert ") + content.count("pytest.raises")
        return min(assertions / tests, 1.0)

    def _notes(self, checks: dict[str, float], pytest_result: PytestResult) -> list[str]:
        notes: list[str] = []
        if checks["syntax"] < 1:
            notes.append("Generated tests are not valid Python.")
        if checks["function_coverage"] < 1:
            notes.append("Some public functions were not exercised by generated tests.")
        if not pytest_result.passed:
            notes.append("Pytest failed; triage report should distinguish product bugs from bad tests.")
        if not notes:
            notes.append("Generated tests passed the configured quality checks.")
        return notes
