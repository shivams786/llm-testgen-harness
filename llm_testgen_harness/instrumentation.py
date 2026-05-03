from __future__ import annotations

import json
import time
import uuid
from contextlib import contextmanager
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any, Iterator


def _json_default(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if is_dataclass(value):
        return asdict(value)
    return repr(value)


class EventLogger:
    """Append-only JSONL logger for agent observability."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run_id = str(uuid.uuid4())

    def event(self, name: str, **payload: Any) -> None:
        record = {
            "ts": time.time(),
            "run_id": self.run_id,
            "event": name,
            "payload": payload,
        }
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, default=_json_default, sort_keys=True) + "\n")

    @contextmanager
    def span(self, name: str, **payload: Any) -> Iterator[None]:
        start = time.perf_counter()
        self.event(f"{name}.start", **payload)
        try:
            yield
        except Exception as exc:
            self.event(f"{name}.error", error=repr(exc))
            raise
        finally:
            self.event(f"{name}.finish", duration_seconds=time.perf_counter() - start)
