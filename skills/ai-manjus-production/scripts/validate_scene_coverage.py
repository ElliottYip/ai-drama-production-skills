#!/usr/bin/env python3
"""Validate scene-block coverage independently from provider segment length."""
import argparse
import hashlib
import json
import re
from pathlib import Path

BAD_MOVES = re.compile(r"orbit|arc|spin|rotate|rotation|绕拍|环绕|旋转|镜头呼吸|dutch", re.I)
ALLOWED_CUTS = {"information_location_change", "prop_ownership_change", "listener_consequence", "power_shift", "spatial_reorientation"}
INSERT_TYPES = {"evidence_closeup", "reaction_closeup", "action_insert"}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fail(message):
    print(json.dumps({"ok": False, "error": message}, ensure_ascii=False))
    raise SystemExit(2)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("plan", type=Path)
    p.add_argument("--stage", choices=["plan", "submit"], default="plan")
    args = p.parse_args()
    try:
        data = json.loads(args.plan.read_text())
        if data.get("kind") != "scene_coverage_plan":
            raise ValueError("wrong kind")
        blocks = data.get("scene_blocks", [])
        if not blocks:
            raise ValueError("no scene blocks")
        for block in blocks:
            bid = block["scene_block_id"]
            for key in ("location_id", "dramatic_transaction", "present_cast", "dialogue_ids", "setups", "segments", "visual_evidence_coverage"):
                if key not in block:
                    raise ValueError(f"{bid}: missing {key}")
            setups = block["setups"]
            masters = [s for s in setups if s.get("type") == "master"]
            if len(masters) != 1:
                raise ValueError(f"{bid}: exactly one master setup required")
            if block.get("scene_mode") in {"dialogue_transaction", "continuous_dialogue", "interview", "negotiation"} and len(setups) > 2:
                raise ValueError(f"{bid}: dialogue scene has more than two logical setups")
            setup_ids = {s["setup_id"] for s in setups}
            for setup in setups:
                movement = setup.get("camera_movement", "")
                if BAD_MOVES.search(movement):
                    raise ValueError(f"{bid}/{setup['setup_id']}: inappropriate camera movement {movement}")
                if not setup.get("camera_duty") or not setup.get("axis_side"):
                    raise ValueError(f"{bid}/{setup['setup_id']}: camera duty/axis missing")
            covered = []
            previous_by_setup = {}
            for segment in block["segments"]:
                sid = segment["segment_id"]
                setup_id = segment.get("setup_id")
                if setup_id not in setup_ids:
                    raise ValueError(f"{bid}/{sid}: unknown setup")
                covered.extend(segment.get("covers_dia_ids", []))
                previous = previous_by_setup.get(setup_id)
                if previous:
                    if segment.get("continuation_of") != previous["segment_id"] or segment.get("first_frame_source") != "actual_tail_frame":
                        raise ValueError(f"{bid}/{sid}: provider split must be a tail-frame continuation")
                    if args.stage == "submit":
                        tail = Path(segment.get("tail_frame_path", ""))
                        if not tail.is_file() or sha(tail) != segment.get("tail_frame_sha256"):
                            raise ValueError(f"{bid}/{sid}: missing or stale actual tail frame")
                previous_by_setup[setup_id] = segment
            if sorted(covered) != sorted(block["dialogue_ids"]):
                raise ValueError(f"{bid}: DIA coverage is missing or duplicated")
            for insert in block.get("inserts", []):
                if insert.get("type") not in INSERT_TYPES:
                    raise ValueError(f"{bid}: invalid insert type")
                if insert.get("cut_trigger") not in ALLOWED_CUTS or not insert.get("narrative_payload"):
                    raise ValueError(f"{bid}/{insert.get('insert_id')}: unmotivated insert")
                if insert.get("return_to_setup_id") not in setup_ids:
                    raise ValueError(f"{bid}/{insert.get('insert_id')}: insert has no return setup")
            evidence_ids = {e.get("evidence_id") for e in block["visual_evidence_coverage"]}
            if None in evidence_ids or len(evidence_ids) != len(block["visual_evidence_coverage"]):
                raise ValueError(f"{bid}: invalid visual evidence coverage")
            if block.get("required_visual_evidence_ids") and set(block["required_visual_evidence_ids"]) != evidence_ids:
                raise ValueError(f"{bid}: required visual evidence is not exactly covered")
    except (OSError, KeyError, json.JSONDecodeError, ValueError) as exc:
        fail(str(exc))
    print(json.dumps({"ok": True, "stage": args.stage, "scene_blocks": len(blocks)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
