from __future__ import annotations

from pathlib import Path

from llm_testgen_harness.models import GenerationPlan
from llm_testgen_harness.source_analysis import inventory_source


class PlanningAgent:
    def plan(self, target: Path) -> GenerationPlan:
        inventory = inventory_source(target)
        risks: list[str] = []
        if not inventory.functions:
            risks.append("No public functions found; generated tests may be empty.")
        for function in inventory.functions:
            if function.docstring is None:
                risks.append(f"{function.name} lacks a docstring, so expected behavior is inferred.")
        return GenerationPlan(
            target=target,
            strategy="Generate pytest tests for public top-level functions.",
            functions=inventory.functions,
            risks=risks,
        )
