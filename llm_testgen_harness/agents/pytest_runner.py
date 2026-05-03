from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from llm_testgen_harness.models import PytestResult


class PytestRunnerAgent:
    def run(self, target: Path, test_path: Path) -> PytestResult:
        started = time.perf_counter()
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            [str(target.parent.resolve()), env.get("PYTHONPATH", "")]
        ).strip(os.pathsep)
        process = subprocess.run(
            [sys.executable, "-m", "pytest", str(test_path.resolve()), "-q"],
            cwd=str(test_path.parent),
            env=env,
            text=True,
            capture_output=True,
            timeout=30,
            check=False,
        )
        exit_code = process.returncode
        if exit_code != 0 and "No module named pytest" in process.stderr:
            exit_code = 4
        return PytestResult(
            exit_code=exit_code,
            stdout=process.stdout,
            stderr=process.stderr,
            duration_seconds=time.perf_counter() - started,
            test_path=test_path,
        )
