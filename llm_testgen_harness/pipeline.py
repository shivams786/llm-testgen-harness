from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from llm_testgen_harness.agents.bug_filer import BugFilingAgent
from llm_testgen_harness.agents.evaluator import EvaluationAgent
from llm_testgen_harness.agents.generator import TestGenerationAgent
from llm_testgen_harness.agents.planner import PlanningAgent
from llm_testgen_harness.agents.pytest_runner import PytestRunnerAgent
from llm_testgen_harness.agents.triage import FailureTriageAgent
from llm_testgen_harness.instrumentation import EventLogger
from llm_testgen_harness.models import EvalReport, TriageReport
from llm_testgen_harness.providers import DeterministicProvider


def _json_default(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if is_dataclass(value):
        return asdict(value)
    return repr(value)


class HarnessPipeline:
    def __init__(self, workdir: Path) -> None:
        self.workdir = workdir
        self.logger = EventLogger(workdir / "events.jsonl")
        self.planner = PlanningAgent()
        self.generator = TestGenerationAgent(DeterministicProvider())
        self.runner = PytestRunnerAgent()
        self.evaluator = EvaluationAgent()
        self.triage_agent = FailureTriageAgent()
        self.bug_filer = BugFilingAgent()

    def run(self, target: Path, test_name: str = "test_generated.py") -> tuple[EvalReport, TriageReport]:
        target = target.resolve()
        self.workdir.mkdir(parents=True, exist_ok=True)

        with self.logger.span("planner", target=target):
            plan = self.planner.plan(target)
            self.logger.event("planner.output", plan=plan)

        with self.logger.span("generator", test_name=test_name):
            generated = self.generator.generate(plan, self.workdir, test_name)
            self.logger.event("generator.output", generated=generated)

        with self.logger.span("pytest", test_path=generated.path):
            pytest_result = self.runner.run(target, generated.path)
            self.logger.event("pytest.output", result=pytest_result)

        with self.logger.span("evaluator"):
            eval_report = self.evaluator.evaluate(plan, generated, pytest_result)
            self._write_json("eval_report.json", eval_report)
            self.logger.event("evaluator.output", report=eval_report)

        with self.logger.span("triage"):
            triage = self.triage_agent.triage(pytest_result)
            bug_report = self.bug_filer.draft(generated, pytest_result, triage)
            if bug_report:
                triage = TriageReport(
                    status=triage.status,
                    summary=triage.summary,
                    suspected_causes=triage.suspected_causes,
                    next_actions=triage.next_actions,
                    bug_report=bug_report,
                )
            self._write_json("triage_report.json", triage)
            self.logger.event("triage.output", report=triage)

        return eval_report, triage

    def _write_json(self, name: str, value: Any) -> None:
        path = self.workdir / name
        path.write_text(
            json.dumps(value, default=_json_default, indent=2, sort_keys=True),
            encoding="utf-8",
        )
