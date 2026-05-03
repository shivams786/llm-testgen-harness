from __future__ import annotations

import argparse
import sys
from pathlib import Path

from llm_testgen_harness.pipeline import HarnessPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="testgen-harness",
        description="Generate pytest tests, run them, evaluate quality, and triage failures.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    run = subparsers.add_parser("run")
    run.add_argument("--target", required=True, type=Path)
    run.add_argument("--workdir", default=Path(".generated"), type=Path)
    run.add_argument("--test-name", default="test_generated.py")
    run.add_argument("--min-score", default=0.0, type=float)
    run.add_argument("--keep-going", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "run":
        pipeline = HarnessPipeline(args.workdir)
        eval_report, triage = pipeline.run(args.target, args.test_name)
        print(f"score={eval_report.score:.3f} status={triage.status}")
        print(f"eval_report={args.workdir / 'eval_report.json'}")
        print(f"triage_report={args.workdir / 'triage_report.json'}")
        if eval_report.score < args.min_score:
            return 2
        if triage.status == "failed" and not args.keep_going:
            return 1
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
