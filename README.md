# LLM-Powered Test Generation and Pytest Evaluation Harness

This project is a small, end-to-end example of an AI-native quality engineering workflow. It coordinates multiple agents to inspect Python source code, generate pytest tests, execute those tests, analyze failures, score output quality, and prepare a bug report when generated tests expose a problem.

The default provider is deterministic and offline-friendly so the pipeline can be tested in CI without an API key. The package is structured so a real LLM provider can be added behind the same interface.

## What It Demonstrates

- Multi-agent pipeline: planning, test generation, pytest execution, log analysis, failure triage, and bug filing.
- Evaluation harness: scores generated tests for syntax validity, behavioral coverage signals, pytest pass rate, and failure usefulness.
- Instrumentation: structured JSONL events make each agent step visible and debuggable.
- Recovery paths: invalid tests, pytest failures, and suspicious pass results are surfaced instead of hidden.

## Quickstart

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .
testgen-harness run --target examples/sample_project/calculator.py --workdir .generated
```

The command writes generated tests, event logs, an eval report, and a triage report under `.generated/`.

## CLI

```bash
testgen-harness run --target path/to/module.py --workdir .generated
```

Useful options:

- `--test-name`: generated test filename.
- `--min-score`: fail the command if the evaluation score is below this value.
- `--keep-going`: finish report generation even when pytest fails.

## Project Layout

- `llm_testgen_harness/agents`: focused agents for planning, generation, pytest execution, triage, bug reports, and evals.
- `llm_testgen_harness/providers`: LLM provider protocol plus deterministic local provider.
- `examples/sample_project`: intentionally simple target module with a known bug to show triage behavior.
- `tests`: unit tests for the harness.

## Known Limits

The built-in provider uses static analysis and templates rather than model calls. That makes it stable for demos and CI, but it will miss many semantic edge cases. A production version should add a real model provider, sandbox generated code more strictly, and track longitudinal eval metrics across many repositories.
