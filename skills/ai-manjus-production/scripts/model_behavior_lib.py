#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "knowledge/model-behaviors.jsonl"


def load_records(path: Path = DEFAULT_DB) -> list[dict[str, Any]]:
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSONL at line {number}: {exc}") from exc
    return records


def write_records(records: Iterable[dict[str, Any]], path: Path = DEFAULT_DB) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in records),
        encoding="utf-8",
    )


def _get(context: dict[str, Any], key: str) -> Any:
    value: Any = context
    for part in key.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def trigger_matches(trigger: dict[str, Any], context: dict[str, Any]) -> bool:
    for key, expected in trigger.items():
        if key.endswith("_any"):
            actual = _get(context, key[:-4])
            actual_values = actual if isinstance(actual, list) else [actual]
            if not any(value in expected for value in actual_values):
                return False
            continue
        actual = _get(context, key)
        if isinstance(expected, list):
            actual_values = actual if isinstance(actual, list) else [actual]
            if not any(value in expected for value in actual_values):
                return False
        elif actual != expected:
            return False
    return True


def match_records(
    records: Iterable[dict[str, Any]],
    context: dict[str, Any],
    provider: str | None = None,
    model_version: str | None = None,
    stage: str | None = None,
) -> list[dict[str, Any]]:
    matched = []
    for row in records:
        if row.get("status") == "deprecated":
            continue
        if provider and row.get("provider") != provider:
            continue
        if model_version and row.get("model_version") != model_version:
            continue
        if stage and row.get("stage") != stage:
            continue
        if trigger_matches(row.get("trigger", {}), context):
            matched.append(row)
    return matched


def decision_for(row: dict[str, Any]) -> str:
    if row.get("status") == "confirmed" and row.get("confidence", 0) >= 0.85:
        return "AUTO_FIX"
    return "MICRO_TEST"
