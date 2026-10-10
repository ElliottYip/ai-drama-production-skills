#!/usr/bin/env python3
"""Validate stable IDs, paths, hashes, atomic refs and critical-prop establishment."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("registry", type=Path)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--episode", default=None)
    args = parser.parse_args()

    data = json.loads(args.registry.read_text(encoding="utf-8"))
    assets = {item["asset_id"]: item for item in data.get("assets", [])}
    errors: list[str] = []
    for asset_id, item in assets.items():
        path = args.project_root / item.get("canonical_path", "")
        if item.get("status") != "locked":
            errors.append(f"{asset_id}: status is not locked")
        if not path.is_file():
            errors.append(f"{asset_id}: missing canonical_path {path}")
        elif sha256(path) != item.get("sha256"):
            errors.append(f"{asset_id}: canonical hash mismatch")
        atom = item.get("atomic_reference")
        if atom:
            atom_path = args.project_root / atom.get("path", "")
            if not atom_path.is_file():
                errors.append(f"{asset_id}: missing atomic reference {atom_path}")
            elif sha256(atom_path) != atom.get("sha256"):
                errors.append(f"{asset_id}: atomic reference hash mismatch")

    bindings = data.get("episode_bindings", [])
    if args.episode:
        bindings = [b for b in bindings if b.get("episode") == args.episode]
        if not bindings:
            errors.append(f"missing episode binding: {args.episode}")
    for binding in bindings:
        for asset_id in binding.get("visible_asset_ids", []):
            if asset_id not in assets:
                errors.append(f"{binding.get('episode')}: unregistered visible asset {asset_id}")
                continue
            asset = assets[asset_id]
            if asset.get("kind") == "character" and not asset.get("atomic_reference"):
                errors.append(f"{asset_id}: visible character has no atomic reference")
            if asset.get("kind") == "location" and asset_id.startswith("LOC-VIEW-") and not asset.get("atomic_reference"):
                errors.append(f"{asset_id}: visible location view is not provider-ready")
        for asset_id, prop in binding.get("critical_props", {}).items():
            asset = assets.get(asset_id)
            if not asset:
                errors.append(f"{binding.get('episode')}: unregistered critical prop {asset_id}")
                continue
            if not asset.get("atomic_reference"):
                errors.append(f"{asset_id}: critical prop has no atomic reference")
            if not prop.get("established_before_action") or not prop.get("first_establishing_frame"):
                errors.append(f"{asset_id}: critical prop not established before action")
            for key in ("owner_at_start", "initial_position", "scale", "initial_state"):
                if not prop.get(key):
                    errors.append(f"{asset_id}: missing {key}")

    if data.get("default_generation_policy", {}).get("geo_enabled") is not False:
        errors.append("default GEO policy must be false")
    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"PASS: {len(assets)} locked assets; {len(bindings)} episode binding(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
