import json
from pathlib import Path
from uuid import uuid4

from llm_testgen_harness.pipeline import HarnessPipeline


def test_pipeline_generates_reports_and_triages_failure() -> None:
    target = Path("examples/sample_project/calculator.py")
    workdir = Path(".test-runs") / f"pipeline-{uuid4().hex}"
    eval_report, triage = HarnessPipeline(workdir).run(target)

    assert (workdir / "test_generated.py").exists()
    assert (workdir / "events.jsonl").exists()
    assert (workdir / "eval_report.json").exists()
    assert (workdir / "triage_report.json").exists()
    assert eval_report.checks["syntax"] == 1.0
    assert eval_report.checks["function_coverage"] == 1.0
    assert triage.status == "failed"
    assert triage.bug_report is not None
    assert "Expected exception was not raised by the implementation." in triage.suspected_causes

    report = json.loads((workdir / "triage_report.json").read_text(encoding="utf-8"))
    assert "bug_report" in report
