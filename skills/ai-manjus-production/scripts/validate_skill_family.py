#!/usr/bin/env python3
"""Validate the installed AI drama skill family without importing skill code."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


REQUIRED = {
    "ai-manjus-production-lite": [
        "canonical_parent: ai-manjus-production",
        "screenplay-director-rag",
        "validate_intershot_continuity.py",
        "continuous_extension",
        "actual tail frame",
    ],
    "ai-manjus-production-human-gates": [
        "canonical_parent: ai-manjus-production",
        "GATE-1",
        "GATE-2",
        "GATE-3",
        "GATE-4",
        "validate_intershot_continuity.py",
        "actual tail frame",
    ],
    "ai-manjus-picture-drama": [
        "canonical_parent: ai-manjus-production",
        "screenplay-director-rag",
        "validate_still_sequence_continuity.py",
        "H3 is not applicable",
        "video tail-frame continuation is not applicable",
    ],
}

IMPORT_RE = re.compile(r"`((?:references|scripts|knowledge)/[^`]+)`")


def validate(root: Path) -> dict:
    errors: list[str] = []
    core = root / "ai-manjus-production"
    for rel in (
        "SKILL.md",
        "references/skill-family-architecture.md",
        "references/intershot-continuity-contract.md",
        "scripts/validate_intershot_continuity.py",
        "knowledge/skill-family-manifest.json",
    ):
        if not (core / rel).is_file():
            errors.append(f"missing core file: {rel}")

    manifest_path = core / "knowledge/skill-family-manifest.json"
    manifest: dict = {}
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text())
            if manifest.get("canonical_core") != "ai-manjus-production":
                errors.append("manifest canonical_core mismatch")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"invalid manifest: {exc}")

    for skill, tokens in REQUIRED.items():
        skill_dir = root / skill
        skill_md = skill_dir / "SKILL.md"
        branch_contract = skill_dir / "references/branch-contract.md"
        agent = skill_dir / "agents/openai.yaml"
        for file in (skill_md, branch_contract, agent):
            if not file.is_file():
                errors.append(f"{skill}: missing {file.relative_to(skill_dir)}")
        corpus = "\n".join(
            p.read_text(errors="replace") for p in (skill_md, branch_contract) if p.is_file()
        )
        for token in tokens:
            if token not in corpus:
                errors.append(f"{skill}: missing contract token {token!r}")

        if branch_contract.is_file():
            branch_text = branch_contract.read_text(errors="replace")
            local_section = branch_text.split("## Explicit exclusions", 1)[0]
            local_marker = "Also read local:"
            canonical_text, _, local_text = local_section.partition(local_marker)
            for rel in sorted(set(IMPORT_RE.findall(canonical_text))):
                if not (core / rel).is_file():
                    errors.append(f"{skill}: unresolved canonical import {rel}")
            for rel in sorted(set(IMPORT_RE.findall(local_text))):
                if not (skill_dir / rel).is_file():
                    errors.append(f"{skill}: unresolved local import {rel}")

    for sibling in manifest.get("required_knowledge", []):
        if not (root / sibling / "SKILL.md").is_file():
            errors.append(f"missing required knowledge skill: {sibling}")

    optional = manifest.get("optional_knowledge", {})
    if isinstance(optional, dict):
        for sibling, fallback in optional.items():
            if (root / sibling / "SKILL.md").is_file():
                continue
            match = re.search(r"fallback:\s*ai-manjus-production/(.+)$", str(fallback))
            if not match or not (core / match.group(1)).is_file():
                errors.append(f"optional knowledge {sibling}: invalid fallback {fallback!r}")

    picture_validator = root / "ai-manjus-picture-drama/scripts/validate_still_sequence_continuity.py"
    if not picture_validator.is_file():
        errors.append("picture branch: missing still continuity validator")

    return {"ok": not errors, "errors": errors}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skills-root", type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.skills_root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
