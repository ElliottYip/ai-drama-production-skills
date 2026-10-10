#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

KINDS={"dialogue","narration","source_voice","ambience","transient_sfx","synchronized_foley","music"}
ROUTES={"dry_locked_voice","source_processed_voice","stable_audio_sfx","licensed_library","mmaudio","foleycrafter","h3_companion","none"}
SERVICE_ROUTES={"stable_audio_sfx","mmaudio","foleycrafter"}

parser=argparse.ArgumentParser(description="Compile one episode audio-event contract into generation-ready tasks.")
parser.add_argument("input",type=Path);parser.add_argument("--output",type=Path);args=parser.parse_args()
payload=json.loads(args.input.read_text(encoding="utf-8"));capabilities=set(payload.get("service_capabilities",[]));compiled=[];failures=[]
for event in payload.get("events",[]):
    row=dict(event);event_id=row.get("event_id");kind=row.get("kind");route=row.get("route")
    for field in ("event_id","kind","timeline","validation"):
        if field not in row: failures.append({"event_id":event_id,"reason":f"missing_required_field:{field}"})
    if kind not in KINDS: failures.append({"event_id":event_id,"reason":"invalid_kind"})
    timeline=row.get("timeline",{});start=timeline.get("in");end=timeline.get("out")
    if not isinstance(start,(int,float)) or not isinstance(end,(int,float)) or (isinstance(start,(int,float)) and isinstance(end,(int,float)) and end<=start):
        failures.append({"event_id":event_id,"reason":"invalid_timeline"})
    validation=row.get("validation",{})
    if not validation.get("speech_policy") or not validation.get("continuity_policy"):
        failures.append({"event_id":event_id,"reason":"validation_requires_speech_and_continuity_policy"})
    if route in {None,"auto"}:
        route={"dialogue":"dry_locked_voice","narration":"dry_locked_voice","source_voice":"source_processed_voice","ambience":"stable_audio_sfx","transient_sfx":"licensed_library","synchronized_foley":"mmaudio","music":"none"}.get(kind);row["route"]=route
    if route not in ROUTES: failures.append({"event_id":event_id,"reason":"invalid_route"})
    if kind=="source_voice" and (not row.get("source_profile") or not row.get("source_anchor")):
        failures.append({"event_id":event_id,"reason":"source_voice_requires_profile_and_anchor"})
    if kind=="music" and payload.get("music_mode","none")=="none" and route!="none":
        failures.append({"event_id":event_id,"reason":"music_forbidden_by_episode_mode"})
    if route=="h3_companion" and validation.get("speech_policy")!="no_speech":
        failures.append({"event_id":event_id,"reason":"h3_companion_requires_no_speech_validation"})
    if kind=="synchronized_foley" and not row.get("video_path"):
        row["state"]="blocked_until_video_exists"
    elif route in SERVICE_ROUTES and route not in capabilities:
        row["state"]="blocked_until_service_ready"
    else:
        row["state"]="ready"
    compiled.append(row)
result={"approved":not failures,"ready_for_generation":not failures and all(x["state"]=="ready" for x in compiled),"service_capabilities":sorted(capabilities),"failures":failures,"events":compiled}
text=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
if args.output: args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text,encoding="utf-8")
print(text,end="");raise SystemExit(0 if result["approved"] else 2)
