from __future__ import annotations

import ast
from pathlib import Path

from llm_testgen_harness.models import GenerationPlan, GeneratedTests
from llm_testgen_harness.providers.base import LLMProvider


class TestGenerationAgent:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider

    def generate(self, plan: GenerationPlan, output_dir: Path, test_name: str) -> GeneratedTests:
        generated = self.provider.generate_tests(plan)
        ast.parse(generated.content)
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = (output_dir / test_name).resolve()
        output_path.write_text(generated.content, encoding="utf-8")
        return GeneratedTests(
            path=output_path,
            content=generated.content,
            rationale=generated.rationale,
        )
