#!/usr/bin/env python3
"""Validate still-image sequence handoffs for picture drama."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


IMAGE_FIELDS = {
    "image_id", "scene_id", "story_fact", "time_range", "location_id",
    "character_ids", "prop_state", "screen_positions", "gaze_targets",
    "camera_position", "screen_direction", "entry_state", "captured_instant",
    "exit_state", "source_asset_ids", "prompt", "negative_constraints",
}
HANDOFF_FIELDS = {
    "from_image", "to_image", "continuity_mode", "carry_forward",
    "changed_state", "transition_cause", "audio_bridge", "forbidden_jumps",
}
MODES = {"same_scene_progression", "reaction_cut", "insert", "travel_bridge", "time_bridge", "hard_reveal"}


def validate(data: dict) -> dict:
    errors: list[str] = []
    images = data.get("images")
    handoffs = data.get("handoffs")
    if not isinstance(images, list) or not images:
        return {"ok": False, "errors": ["images must be a non-empty list"]}
    if not isinstance(handoffs, list):
        return {"ok": False, "errors": ["handoffs must be a list"]}

    ids: list[str] = []
    for idx, image in enumerate(images):
        if not isinstance(image, dict):
            errors.append(f"images[{idx}] must be an object")
            continue
        missing = sorted(IMAGE_FIELDS - image.keys())
        if missing:
            errors.append(f"images[{idx}] missing: {', '.join(missing)}")
        image_id = image.get("image_id")
        if not isinstance(image_id, str) or not image_id:
            errors.append(f"images[{idx}].image_id invalid")
        else:
            ids.append(image_id)
        for field in ("story_fact", "captured_instant", "prompt"):
            if not str(image.get(field, "")).strip():
                errors.append(f"images[{idx}].{field} must be non-empty")

    if len(ids) != len(set(ids)):
        errors.append("image_id values must be unique")
    expected_pairs = list(zip(ids, ids[1:]))
    if len(handoffs) != len(expected_pairs):
        errors.append(f"expected {len(expected_pairs)} handoffs, got {len(handoffs)}")

    for idx, handoff in enumerate(handoffs):
        if not isinstance(handoff, dict):
            errors.append(f"handoffs[{idx}] must be an object")
            continue
        missing = sorted(HANDOFF_FIELDS - handoff.keys())
        if missing:
            errors.append(f"handoffs[{idx}] missing: {', '.join(missing)}")
        if idx < len(expected_pairs):
            pair = (handoff.get("from_image"), handoff.get("to_image"))
            if pair != expected_pairs[idx]:
                errors.append(f"handoffs[{idx}] expected {expected_pairs[idx]}, got {pair}")
        if handoff.get("continuity_mode") not in MODES:
            errors.append(f"handoffs[{idx}].continuity_mode invalid")
        for field in ("carry_forward", "changed_state", "transition_cause", "audio_bridge", "forbidden_jumps"):
            if handoff.get(field) in (None, "", [], {}):
                errors.append(f"handoffs[{idx}].{field} must be non-empty")

    return {"ok": not errors, "images": len(images), "handoffs": len(handoffs), "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    result = validate(json.loads(args.manifest.read_text()))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
