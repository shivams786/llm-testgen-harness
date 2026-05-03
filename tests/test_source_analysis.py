from pathlib import Path

from llm_testgen_harness.source_analysis import inventory_source


def test_inventory_source_finds_public_functions() -> None:
    inventory = inventory_source(Path("examples/sample_project/calculator.py"))

    assert inventory.module_name == "calculator"
    assert [function.name for function in inventory.functions] == [
        "add",
        "subtract",
        "multiply",
        "divide",
    ]
