from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SourceFunction:
    name: str
    args: list[str]
    docstring: str | None
    line: int


@dataclass(frozen=True)
class SourceInventory:
    path: Path
    module_name: str
    functions: list[SourceFunction]


@dataclass(frozen=True)
class GenerationPlan:
    target: Path
    strategy: str
    functions: list[SourceFunction]
    risks: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class GeneratedTests:
    path: Path
    content: str
    rationale: str


@dataclass(frozen=True)
class PytestResult:
    exit_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    test_path: Path

    @property
    def passed(self) -> bool:
        return self.exit_code == 0


@dataclass(frozen=True)
class EvalReport:
    score: float
    checks: dict[str, float]
    notes: list[str]
    artifacts: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class TriageReport:
    status: str
    summary: str
    suspected_causes: list[str]
    next_actions: list[str]
    bug_report: dict[str, Any] | None = None
