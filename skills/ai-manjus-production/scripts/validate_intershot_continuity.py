#!/usr/bin/env python3
"""Validate adjacent-shot state handoffs and tail-frame continuation receipts."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


LINK_TYPES = {"cut", "match_cut", "bridge", "continuous_extension"}
SNAPSHOT_KEYS = {"location_zone", "characters", "props", "action_phase", "screen_direction", "camera_state"}
PROMPT_KEYS = {"inherited_state", "camera_continuity", "endpoint"}


def get_path(data: dict[str, Any], path: str) -> Any:
    value: Any = data
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise ValueError(f"missing carry_forward path: {path}")
        value = value[part]
    return value


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_prompt(handoff: dict[str, Any], shot: dict[str, Any]) -> None:
    evidence = shot.get("continuity_prompt_evidence")
    if not isinstance(evidence, dict):
        raise ValueError(f"{shot['shot_id']}: missing continuity_prompt_evidence")
    missing = PROMPT_KEYS - evidence.keys()
    if missing:
        raise ValueError(f"{shot['shot_id']}: incomplete prompt evidence: {sorted(missing)}")
    for key in PROMPT_KEYS:
        if evidence[key] in (None, "", []):
            raise ValueError(f"{shot['shot_id']}: empty prompt evidence: {key}")
    prompt = shot.get("compiled_video_prompt", "")
    if len(prompt.strip()) < 180:
        raise ValueError(f"{shot['shot_id']}: continuity prompt is too short to encode observable handoff")
    phrases: list[str] = []
    for key in PROMPT_KEYS:
        value = evidence[key]
        phrases.extend(value if isinstance(value, list) else [value])
    absent = [phrase for phrase in phrases if phrase not in prompt]
    if absent:
        raise ValueError(f"{shot['shot_id']}: prompt omits continuity evidence: {absent}")
    handoff_phrases = [handoff["next_action_only"], *handoff["bridge_beats"], *handoff["forbidden_restarts"]]
    absent_handoff = [phrase for phrase in handoff_phrases if phrase not in prompt]
    if absent_handoff:
        raise ValueError(f"{shot['shot_id']}: prompt omits handoff truth: {absent_handoff}")


def validate_tail_frame(handoff: dict[str, Any], shot: dict[str, Any], stage: str) -> None:
    if handoff["link_type"] != "continuous_extension":
        return
    if stage == "plan":
        if not handoff.get("serial_dependency", False):
            raise ValueError(f"{shot['shot_id']}: continuous_extension must declare serial_dependency=true")
        return
    receipt = handoff.get("tail_frame_receipt")
    if not isinstance(receipt, dict):
        raise ValueError(f"{shot['shot_id']}: missing tail_frame_receipt at submit stage")
    required = {"tail_frame_path", "tail_frame_sha256", "source_video_path", "source_video_sha256", "source_timestamp", "pixel_qc_passed", "provider_input_sha256"}
    missing = required - receipt.keys()
    if missing:
        raise ValueError(f"{shot['shot_id']}: incomplete tail frame receipt: {sorted(missing)}")
    tail = Path(receipt["tail_frame_path"])
    video = Path(receipt["source_video_path"])
    if not tail.is_file() or not video.is_file():
        raise ValueError(f"{shot['shot_id']}: tail frame or source video is missing")
    if sha256(tail) != receipt["tail_frame_sha256"] or sha256(video) != receipt["source_video_sha256"]:
        raise ValueError(f"{shot['shot_id']}: tail frame/source video hash mismatch")
    if receipt["provider_input_sha256"] != receipt["tail_frame_sha256"]:
        raise ValueError(f"{shot['shot_id']}: provider input is not the verified tail frame")
    if not receipt["pixel_qc_passed"]:
        raise ValueError(f"{shot['shot_id']}: tail frame pixel QC did not pass")
    if shot.get("approved_first_frame_sha256") != receipt["tail_frame_sha256"]:
        raise ValueError(f"{shot['shot_id']}: approved first frame differs from prior tail frame")


def validate(document: dict[str, Any], stage: str) -> dict[str, Any]:
    shots = document.get("shots", [])
    handoffs = document.get("handoffs", [])
    if not shots:
        raise ValueError("shots is empty")
    by_id = {shot.get("shot_id"): shot for shot in shots}
    if None in by_id or len(by_id) != len(shots):
        raise ValueError("shot_id is missing or duplicated")
    expected_pairs = {(shots[n - 1]["shot_id"], shots[n]["shot_id"]) for n in range(1, len(shots))}
    actual_pairs = {(h.get("from_shot_id"), h.get("to_shot_id")) for h in handoffs}
    if actual_pairs != expected_pairs:
        raise ValueError(f"handoff pairs differ: expected={sorted(expected_pairs)} actual={sorted(actual_pairs)}")
    for handoff in handoffs:
        source = by_id[handoff["from_shot_id"]]
        target = by_id[handoff["to_shot_id"]]
        if handoff.get("link_type") not in LINK_TYPES:
            raise ValueError(f"{target['shot_id']}: unsupported link_type")
        previous = handoff.get("previous_end_snapshot")
        current = handoff.get("current_start_snapshot")
        if not isinstance(previous, dict) or not isinstance(current, dict):
            raise ValueError(f"{target['shot_id']}: missing snapshots")
        for name, snapshot in (("previous", previous), ("current", current)):
            missing = SNAPSHOT_KEYS - snapshot.keys()
            if missing:
                raise ValueError(f"{target['shot_id']}: {name} snapshot missing {sorted(missing)}")
        if previous != source.get("end_snapshot"):
            raise ValueError(f"{target['shot_id']}: handoff previous snapshot differs from prior shot endpoint")
        if current != target.get("start_snapshot"):
            raise ValueError(f"{target['shot_id']}: handoff current snapshot differs from current shot start")
        carry = handoff.get("carry_forward", [])
        if not carry:
            raise ValueError(f"{target['shot_id']}: carry_forward is empty")
        mismatches = [path for path in carry if get_path(previous, path) != get_path(current, path)]
        if mismatches:
            raise ValueError(f"{target['shot_id']}: inherited state mismatch: {mismatches}")
        for key in ("next_action_only", "forbidden_restarts", "bridge_beats"):
            if handoff.get(key) in (None, "", []):
                raise ValueError(f"{target['shot_id']}: missing {key}")
        validate_prompt(handoff, target)
        validate_tail_frame(handoff, target, stage)
    return {"ok": True, "stage": stage, "shots": len(shots), "handoffs": len(handoffs)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contract", type=Path)
    parser.add_argument("--stage", choices=["plan", "submit"], default="plan")
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.contract.read_text()), args.stage)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
