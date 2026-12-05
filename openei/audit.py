"""
Structured audit logging for task execution and replay.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, is_dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, Iterable, List


def _jsonable(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return _jsonable(asdict(value))
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return value


class AuditLogger:
    """Append-only JSONL audit logger."""

    def __init__(self, path: str | Path = "logs/openei_audit.jsonl", enabled: bool = True) -> None:
        self.path = Path(path)
        self.enabled = enabled

    def write(self, event_type: str, payload: Dict[str, Any]) -> None:
        if not self.enabled:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "event_type": event_type,
            "timestamp": time.time(),
            "payload": _jsonable(payload),
        }
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def read_events(self, *, missing_ok: bool = True) -> List[Dict[str, Any]]:
        try:
            source = self.path.open(encoding="utf-8")
        except FileNotFoundError:
            if missing_ok:
                return []
            raise

        events = []
        with source:
            for number, line in enumerate(source, 1):
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"第 {number} 行不是有效的 JSON：{exc.msg}") from exc
                if not isinstance(event, dict):
                    raise ValueError(f"第 {number} 行的审计事件必须是 JSON 对象")
                events.append(event)
        return events


def replay_events(path: str | Path, *, missing_ok: bool = True) -> Iterable[Dict[str, Any]]:
    logger = AuditLogger(path, enabled=False)
    yield from logger.read_events(missing_ok=missing_ok)
