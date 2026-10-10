#!/usr/bin/env python3
"""Fail-closed validator for director -> Higgsfield IR -> MiniMax H3 prompt."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path


REQUIRED_DIRECTOR = {
    "shot_id", "present_cast", "visible_props", "location_id", "camera",
    "actions", "audio_route", "transition_bridge", "allowed_prompt_entities",
}
ALLOWED_HIGGS_FIELDS = {
    "reference_roles", "subject_state", "action_beats", "performance", "camera",
    "lighting_material", "sound", "transition_bridge", "targeted_exclusions",
}
H3_SECTIONS = [
    "subject_definitions", "summary", "retention_analysis",
    "detailed_description", "overall_soundscape", "non_diegetic_music",
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--director-ir", required=True, type=Path)
    parser.add_argument("--higgs-ir", required=True, type=Path)
    parser.add_argument("--h3-prompt", required=True, type=Path)
    parser.add_argument("--h3-validator", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    director = load_json(args.director_ir)
    higgs = load_json(args.higgs_ir)
    prompt = args.h3_prompt.read_text(encoding="utf-8")
    errors: list[str] = []

    missing = sorted(REQUIRED_DIRECTOR - set(director))
    if missing:
        errors.append(f"director_ir missing fields: {missing}")

    director_hash = sha256(args.director_ir)
    if higgs.get("source_director_sha256") != director_hash:
        errors.append("higgs_ir is not bound to the current director_ir sha256")
    if higgs.get("shot_id") != director.get("shot_id"):
        errors.append("shot_id changed between director_ir and higgs_ir")

    route = higgs.get("route", {})
    modules = route.get("issue_modules", [])
    if route.get("base_schema") is None or len(modules) > 1:
        errors.append("Higgsfield route must use one base schema and at most one issue module")

    scope = higgs.get("subject_scope", {})
    for key in ("present_cast", "visible_props", "location_id"):
        if scope.get(key) != director.get(key):
            errors.append(f"subject scope changed: {key}")

    fields = higgs.get("fields", {})
    unknown_fields = sorted(set(fields) - ALLOWED_HIGGS_FIELDS)
    if unknown_fields:
        errors.append(f"higgs_ir contains unsupported fields: {unknown_fields}")
    for name, item in fields.items():
        sources = item.get("source_ir_fields", []) if isinstance(item, dict) else []
        if not sources:
            errors.append(f"higgs_ir field {name} has no source_ir_fields")
        for source in sources:
            if source.split(".", 1)[0] not in director:
                errors.append(f"higgs_ir field {name} cites missing director field {source}")

    camera = fields.get("camera", {}).get("value", {})
    if camera != director.get("camera"):
        errors.append("camera contract changed in Higgsfield adaptation")

    action_ids = {item.get("action_id") for item in director.get("actions", [])}
    adapted_actions = fields.get("action_beats", {}).get("value", [])
    for action in adapted_actions:
        if action.get("action_id") not in action_ids:
            errors.append(f"unapproved action_id in Higgsfield adaptation: {action.get('action_id')}")

    section_positions = []
    for section in H3_SECTIONS:
        match = re.search(rf"(?m)^{re.escape(section)}:\s*$", prompt)
        if not match:
            errors.append(f"missing H3 section: {section}")
        else:
            section_positions.append(match.start())
    if section_positions and section_positions != sorted(section_positions):
        errors.append("H3 sections are out of official order")

    shot_count = len(re.findall(r"(?m)^\[Shot \d+\]", prompt))
    if shot_count != director.get("shot_count", 1):
        errors.append(f"shot count changed: expected {director.get('shot_count', 1)}, got {shot_count}")

    allowed_entities = set(director.get("allowed_prompt_entities", []))
    subject_definitions_body = prompt.split("summary:", 1)[0]
    defined_entities = set(re.findall(
        r"(?m)^<(?:Subject|Picture|Audio) \d+> is ([^,.;\n]+)",
        subject_definitions_body,
    ))
    unexpected = sorted(entity for entity in defined_entities if entity not in allowed_entities)
    if unexpected:
        errors.append(f"provider prompt defines out-of-shot entities: {unexpected}")

    forbidden_terms = director.get("forbidden_prompt_terms", [])
    for term in forbidden_terms:
        if re.search(re.escape(term), prompt, flags=re.IGNORECASE):
            errors.append(f"out-of-shot asset/name leaked into provider prompt: {term}")

    if director.get("camera", {}).get("allowed_motion") in (None, "static", []):
        if not re.search(r"locked (?:tripod|camera)|tripod[- ]locked|camera remains fixed", prompt, re.I):
            errors.append("static director contract lacks a positive locked-camera instruction")
        positive_motion = re.compile(
            r"(?:camera|shot) (?:slowly |gently )?(?:pushes|pulls|pans|tilts|orbits|arcs|spins|rotates|tracks|dollies)",
            re.I,
        )
        if positive_motion.search(prompt):
            errors.append("provider prompt adds positive camera motion to a static shot")

    for pattern in (r"\bGEO\b", r"floor[ -]?plan", r"\bzone\b", r"\b\d+(?:\.\d+)?\s*(?:m|metres?|meters?)\b"):
        if re.search(pattern, prompt, re.I):
            errors.append(f"prohibited spatial notation in provider prompt: {pattern}")

    if re.search(r"hold (?:still )?for (?:one|1(?:\.0+)?) second", prompt, re.I):
        errors.append("invented one-second endpoint hold detected")

    h3_run = subprocess.run(
        ["python3", str(args.h3_validator), "--mode", "full-reference", str(args.h3_prompt)],
        text=True,
        capture_output=True,
        check=False,
    )
    if h3_run.returncode != 0:
        errors.append("official H3 prompt validator failed")

    receipt = {
        "schema": "prompt-rag-chain-validation-v01",
        "shot_id": director.get("shot_id"),
        "director_ir": {"path": str(args.director_ir), "sha256": director_hash},
        "higgsfield_ir": {"path": str(args.higgs_ir), "sha256": sha256(args.higgs_ir)},
        "h3_prompt": {"path": str(args.h3_prompt), "sha256": sha256(args.h3_prompt)},
        "checks": {
            "director_to_higgsfield_ir": "PASS" if not [e for e in errors if not e.startswith("official H3")] else "FAIL",
            "h3_official_validator": "PASS" if h3_run.returncode == 0 else "FAIL",
            "h3_validator_stdout": h3_run.stdout.strip(),
            "h3_validator_stderr": h3_run.stderr.strip(),
        },
        "errors": errors,
        "result": "PASS" if not errors else "FAIL",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
    return 0 if not errors else 2


if __name__ == "__main__":
    raise SystemExit(main())
