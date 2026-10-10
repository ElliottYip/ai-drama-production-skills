#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("timeline", type=Path)
args = parser.parse_args()
payload = json.loads(args.timeline.read_text(encoding="utf-8"))
failures=[]
for item in payload.get("dialogues", []):
    if not item.get("addresses_visible_character"):
        continue
    if item.get("route") in {"visible_reference_audio", "visible_native_speech"}:
        continue
    anchor=item.get("source_anchor") or {}
    required=["type","first_visible_at","audible_cue_at","dialogue_at","processing_profile"]
    missing=[key for key in required if anchor.get(key) is None]
    if missing:
        failures.append({"dia_id":item.get("dia_id"),"reason":"missing_source_anchor_fields","fields":missing})
        continue
    if anchor["first_visible_at"] > anchor["dialogue_at"] or anchor["audible_cue_at"] > anchor["dialogue_at"]:
        failures.append({"dia_id":item.get("dia_id"),"reason":"source_anchor_not_before_dialogue"})
    if not anchor.get("persists_through_dialogue", False):
        failures.append({"dia_id":item.get("dia_id"),"reason":"source_processing_not_persistent"})
result={"approved":not failures,"failures":failures,"checked":len(payload.get("dialogues",[]))}
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if result["approved"] else 2)
