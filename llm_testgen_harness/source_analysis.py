from __future__ import annotations

import ast
from pathlib import Path

from llm_testgen_harness.models import SourceFunction, SourceInventory


def inventory_source(path: Path) -> SourceInventory:
    module = ast.parse(path.read_text(encoding="utf-8"))
    functions: list[SourceFunction] = []

    for node in module.body:
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            args = [
                arg.arg
                for arg in node.args.args
                if arg.arg not in {"self", "cls"}
            ]
            functions.append(
                SourceFunction(
                    name=node.name,
                    args=args,
                    docstring=ast.get_docstring(node),
                    line=node.lineno,
                )
            )

    return SourceInventory(
        path=path,
        module_name=path.stem,
        functions=functions,
    )
