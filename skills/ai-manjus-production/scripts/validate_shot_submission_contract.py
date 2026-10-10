#!/usr/bin/env python3
import argparse, hashlib, json, sys
from pathlib import Path

BASE_FIELDS = ("initial_prop_state", "initial_hand_contact", "active_hand_count", "final_prop_state")
OBSERVED_FIELDS = ("active_prop", "initial_prop_state", "initial_hand_contact", "active_hand_count")
AMBIGUOUS_PERFORMER_ACTIONS = {"accept", "accepts", "acceptance_reaction", "receive", "take"}


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def validate_action_contract(action, present_cast):
    errors=[]
    subject_type=action.get("action_subject_type")
    if subject_type not in {"prop","performer"}:
        return [{"code":"MISSING_OR_INVALID_ACTION_SUBJECT_TYPE","value":subject_type}]
    missing=[x for x in BASE_FIELDS if x not in action]
    if missing: errors.append({"code":"MISSING_ACTION_FIELDS","fields":missing})
    motion=action.get("prop_motion_expected")
    initial=action.get("initial_prop_state"); final=action.get("final_prop_state")
    if subject_type=="performer":
        performer=action.get("active_performer"); performer_action=action.get("performer_action")
        if not performer: errors.append({"code":"MISSING_ACTIVE_PERFORMER"})
        elif performer not in present_cast: errors.append({"code":"ACTIVE_PERFORMER_OUT_OF_SCOPE","value":performer})
        if not performer_action or performer_action in AMBIGUOUS_PERFORMER_ACTIONS:
            errors.append({"code":"ABSTRACT_OR_MISSING_PERFORMER_ACTION","value":performer_action})
        if motion!="none": errors.append({"code":"PERFORMER_ACTION_REQUIRES_STATIC_PROP","value":motion})
        if initial!=final: errors.append({"code":"STATIC_PROTECTED_PROP_STATE_CHANGED","initial":initial,"final":final})
    else:
        if not action.get("active_prop"): errors.append({"code":"MISSING_ACTIVE_PROP"})
        if not action.get("action"): errors.append({"code":"MISSING_PROP_ACTION"})
        if motion not in {"none","once"}: errors.append({"code":"MISSING_OR_INVALID_PROP_MOTION","value":motion})
        elif motion=="none" and initial!=final: errors.append({"code":"STATIC_PROP_STATE_CHANGED","initial":initial,"final":final})
        elif motion=="once" and initial==final:
            orientation_changed=(action.get("initial_prop_orientation") is not None and action.get("final_prop_orientation") is not None and action.get("initial_prop_orientation")!=action.get("final_prop_orientation"))
            if not orientation_changed: errors.append({"code":"PROP_MOVES_ONCE_WITHOUT_OBSERVABLE_CHANGE","state":initial})
    return errors

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("contract")
    ap.add_argument("--first-frame-observation")
    ap.add_argument("--first-frame-image")
    ap.add_argument("--output")
    a=ap.parse_args()
    d=json.loads(Path(a.contract).read_text()); errors=[]
    allowed=set(d.get("present_cast",[]))|set(d.get("visible_props",[]))|{d.get("location")}
    allowed.discard(None)
    supplied=set(d.get("uploaded_entities",[]))|set(d.get("conditioned_entities",[]))
    extra=sorted(supplied-allowed)
    if extra: errors.append({"code":"OUT_OF_SHOT_ASSET","entities":extra})
    action=d.get("action_contract",{})
    errors.extend(validate_action_contract(action,d.get("present_cast",[])))

    observed={}
    observation_hash_ok=False
    if not a.first_frame_observation or not a.first_frame_image:
        errors.append({"code":"MISSING_FIRST_FRAME_OBSERVATION","required":["--first-frame-observation","--first-frame-image"]})
    else:
        observation_path=Path(a.first_frame_observation)
        image_path=Path(a.first_frame_image)
        if not observation_path.is_file():
            errors.append({"code":"FIRST_FRAME_OBSERVATION_NOT_FOUND","path":str(observation_path)})
        if not image_path.is_file():
            errors.append({"code":"FIRST_FRAME_IMAGE_NOT_FOUND","path":str(image_path)})
        if observation_path.is_file() and image_path.is_file():
            observation=json.loads(observation_path.read_text())
            observed=observation.get("observed",{})
            actual_image_sha256=file_sha256(image_path)
            receipt_image_sha256=observation.get("image_sha256")
            contract_image_sha256=d.get("first_frame_sha256")
            if not contract_image_sha256:
                errors.append({"code":"MISSING_FIRST_FRAME_SHA256"})
            if receipt_image_sha256!=actual_image_sha256 or contract_image_sha256!=actual_image_sha256:
                errors.append({
                    "code":"FIRST_FRAME_HASH_MISMATCH",
                    "actual":actual_image_sha256,
                    "observation":receipt_image_sha256,
                    "contract":contract_image_sha256,
                })
            else:
                observation_hash_ok=True
            required_observed=[key for key in OBSERVED_FIELDS if key!="active_prop" or action.get("active_prop") is not None]
            missing_observed=[key for key in required_observed if key not in observed]
            if missing_observed:
                errors.append({"code":"MISSING_FIRST_FRAME_OBSERVED_FIELDS","fields":missing_observed})
            for key in required_observed:
                if key in action and key in observed and observed[key]!=action[key]:
                    errors.append({"code":"FIRST_FRAME_ACTION_MISMATCH","field":key,"expected":action[key],"observed":observed[key]})
    if action.get("action") in {"lift_place_release","approach_lift_place_release"} and action.get("initial_hand_contact") is not False:
        errors.append({"code":"ACTION_START_ALREADY_HELD"})
    first_frame_error_prefixes=("FIRST_FRAME","ACTION_START","ACTIVE_HAND","MISSING_ACTION","MISSING_FIRST_FRAME")
    out={
        "schema":"shot-submission-contract-v3",
        "contract_sha256":file_sha256(a.contract),
        "checks":{
            "asset_scope":not extra,
            "first_frame_observation_hash_bound":observation_hash_ok,
            "first_frame_action_start":not any(e["code"].startswith(first_frame_error_prefixes) for e in errors),
        },
        "errors":errors,
        "submit_allowed":not errors,
    }
    text=json.dumps(out,ensure_ascii=False,indent=2)+"\n"
    if a.output: Path(a.output).write_text(text)
    else: print(text,end="")
    return 0 if out["submit_allowed"] else 2
if __name__=="__main__": sys.exit(main())
