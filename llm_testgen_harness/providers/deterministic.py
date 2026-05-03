from __future__ import annotations

from pathlib import Path

from llm_testgen_harness.models import GenerationPlan, GeneratedTests, SourceFunction


class DeterministicProvider:
    """Template provider that acts as a stable local stand-in for an LLM."""

    def generate_tests(self, plan: GenerationPlan) -> GeneratedTests:
        imports = f"from {plan.target.stem} import " + ", ".join(f.name for f in plan.functions)
        sections = [imports, "", ""]
        for function in plan.functions:
            sections.append(self._test_for_function(function))
            sections.append("")
        content = "\n".join(sections).rstrip() + "\n"
        return GeneratedTests(
            path=Path("test_generated.py"),
            content=content,
            rationale="Generated deterministic pytest cases from public function signatures.",
        )

    def _test_for_function(self, function: SourceFunction) -> str:
        name = function.name
        if name in {"add", "sum"} and len(function.args) >= 2:
            return (
                f"def test_{name}_handles_positive_and_negative_numbers():\n"
                f"    assert {name}(2, 3) == 5\n"
                f"    assert {name}(-2, 3) == 1\n"
            )
        if name in {"subtract", "sub"} and len(function.args) >= 2:
            return (
                f"def test_{name}_handles_ordered_operands():\n"
                f"    assert {name}(5, 2) == 3\n"
                f"    assert {name}(2, 5) == -3\n"
            )
        if name in {"multiply", "mul"} and len(function.args) >= 2:
            return (
                f"def test_{name}_handles_zero_and_negative_numbers():\n"
                f"    assert {name}(4, 0) == 0\n"
                f"    assert {name}(-3, 4) == -12\n"
            )
        if name in {"divide", "div"} and len(function.args) >= 2:
            return (
                f"def test_{name}_handles_regular_division():\n"
                f"    assert {name}(8, 2) == 4\n\n"
                f"def test_{name}_rejects_zero_division():\n"
                f"    import pytest\n"
                f"    with pytest.raises(ZeroDivisionError):\n"
                f"        {name}(1, 0)\n"
            )
        args = ", ".join("1" for _ in function.args)
        return (
            f"def test_{name}_is_callable_smoke_test():\n"
            f"    result = {name}({args})\n"
            f"    assert result is not None\n"
        )
