#!/usr/bin/env python3
import argparse, hashlib, json, sys
from pathlib import Path

SOFT={"[Shot N]":"soft_structure","[Static shot]":"soft_text","[Close-up]":"soft_text"}
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def first_last_required(control):
    action=control.get("action_contract",{})
    return any((
        control.get("fixed_camera_required") is True,
        action.get("initial_hand_contact") is True,
        isinstance(action.get("active_hand_count"),int) and action.get("active_hand_count",0)>1,
        action.get("initial_prop_state")!=action.get("final_prop_state"),
    ))


def main():
    ap=argparse.ArgumentParser(); ap.add_argument("input"); ap.add_argument("--cache"); ap.add_argument("--output"); a=ap.parse_args(); d=json.loads(Path(a.input).read_text()); errors=[]
    hashes={k:d[k] for k in ("router_sha256","workflow_sha256","conditioning_node_sha256") if k in d}; cache_key=hashlib.sha256(json.dumps(hashes,sort_keys=True).encode()).hexdigest()
    cached=False; capabilities=None
    if a.cache and Path(a.cache).exists():
        c=json.loads(Path(a.cache).read_text()); cached=c.get("cache_key")==cache_key; capabilities=c.get("capabilities") if cached else None
    if capabilities is None:
        wiring=d.get("runtime_wiring",{}); capabilities={"<Picture N>":"runtime_reference_if_wired","<Video N>":"runtime_reference_if_wired","<Audio N>":"runtime_reference_if_wired",**SOFT};
        if a.cache: Path(a.cache).write_text(json.dumps({"cache_key":cache_key,"hashes":hashes,"capabilities":capabilities},ensure_ascii=False,indent=2)+"\n")
    submission=d.get("submission_gate")
    if not submission:
        errors.append({"code":"MISSING_SUBMISSION_GATE"})
    else:
        if submission.get("schema")!="shot-submission-contract-v3":
            errors.append({"code":"STALE_SUBMISSION_GATE_SCHEMA","expected":"shot-submission-contract-v3","actual":submission.get("schema")})
        if submission.get("submit_allowed") is not True:
            errors.append({"code":"SUBMISSION_GATE_NOT_PASSED"})
        if submission.get("contract_sha256")!=d.get("contract_sha256"):
            errors.append({"code":"SUBMISSION_CONTRACT_HASH_MISMATCH"})
    control=d.get("shot_control")
    if not control:
        errors.append({"code":"MISSING_SHOT_CONTROL"})
    else:
        mode=control.get("mode")
        if mode not in {"first_frame","first_last"}:
            errors.append({"code":"INVALID_SHOT_CONTROL_MODE","mode":mode})
        if control.get("first_frame_exists") is not True:
            errors.append({"code":"FIRST_FRAME_NOT_WIRED"})
        if first_last_required(control) and mode!="first_last":
            errors.append({"code":"FIRST_LAST_CONTROL_REQUIRED"})
        if mode=="first_last" and control.get("last_frame_exists") is not True:
            errors.append({"code":"LAST_FRAME_NOT_WIRED"})

    t=d.get("fl2va_timeline")
    if control and control.get("mode")=="first_last" and not t:
        errors.append({"code":"MISSING_FL2VA_TIMELINE"})
    if t:
        required=("model_conditioned_tail_frame","delivery_resample_source_last_frame","delivery_resample_target_length","delivered_last_frame","endpoint_inclusive")
        missing=[name for name in required if name not in t]
        if missing:
            errors.append({"code":"FL2VA_TIMELINE_MAPPING_INCOMPLETE","missing":missing})
        else:
            conditioned=t["model_conditioned_tail_frame"]
            source_last=t["delivery_resample_source_last_frame"]
            target_length=t["delivery_resample_target_length"]
            delivered_last=t["delivered_last_frame"]
            if source_last!=conditioned or t["endpoint_inclusive"] is not True:
                errors.append({"code":"FL2VA_CONDITIONED_TAIL_DISCARDED","conditioned":conditioned,"delivery_source_last":source_last})
            if not isinstance(target_length,int) or isinstance(target_length,bool) or target_length<2 or delivered_last!=target_length-1:
                errors.append({"code":"FL2VA_DELIVERY_INDEX_INVALID","target_length":target_length,"delivered_last":delivered_last})
    v=d.get("video_reference")
    if v and not all(v.get(x) for x in ("file_exists","load_node_exists","motion_conditioning_link_exists")): errors.append({"code":"VIDEO_REFERENCE_NOT_WIRED"})
    audio=d.get("audio_reference")
    if audio and not all(audio.get(x) for x in ("file_exists","load_node_exists","conditioning_link_exists")):
        errors.append({"code":"AUDIO_REFERENCE_NOT_WIRED"})
    out={"schema":"h3-runtime-contract-v3","cache_key":cache_key,"cache_hit":cached,"capabilities":capabilities,"errors":errors,"submit_allowed":not errors}
    text=json.dumps(out,ensure_ascii=False,indent=2)+"\n"; Path(a.output).write_text(text) if a.output else print(text,end="")
    return 0 if not errors else 2
if __name__=="__main__": sys.exit(main())
