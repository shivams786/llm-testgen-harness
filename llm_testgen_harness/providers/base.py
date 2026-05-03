from __future__ import annotations

from typing import Protocol

from llm_testgen_harness.models import GenerationPlan, GeneratedTests


class LLMProvider(Protocol):
    def generate_tests(self, plan: GenerationPlan) -> GeneratedTests:
        """Generate pytest tests for a planned target."""
