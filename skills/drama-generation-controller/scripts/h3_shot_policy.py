#!/usr/bin/env python3
"""Small deterministic policy helpers for H3 prompt/control compilation."""
from __future__ import annotations

import argparse
import json
import sys


PERFORMER_ACTIONS = {"performer_reaction", "dialogue_performance"}


def validate_action_contract(action: dict, present_cast: list[str] | None = None) -> list[dict]:
    """Reject mechanically contradictory action contracts before prompt compilation."""
    errors = []
    subject_type = action.get("action_subject_type", "prop")
    motion = action.get("prop_motion_expected")
    initial = action.get("initial_prop_state")
    final = action.get("final_prop_state")

    if subject_type not in {"prop", "performer"}:
        errors.append({"code": "INVALID_ACTION_SUBJECT_TYPE", "value": subject_type})
        return errors

    if subject_type == "performer":
        performer = action.get("active_performer")
        performer_action = action.get("performer_action")
        if not performer:
            errors.append({"code": "MISSING_ACTIVE_PERFORMER"})
        elif present_cast is not None and performer not in present_cast:
            errors.append({"code": "ACTIVE_PERFORMER_OUT_OF_SCOPE", "value": performer})
        if not performer_action or performer_action in {"accept", "accepts", "acceptance_reaction", "receive", "take"}:
            errors.append({"code": "ABSTRACT_OR_MISSING_PERFORMER_ACTION", "value": performer_action})
        if motion != "none":
            errors.append({"code": "PERFORMER_ACTION_REQUIRES_STATIC_PROP", "value": motion})
        if initial != final:
            errors.append({"code": "STATIC_PROTECTED_PROP_STATE_CHANGED", "initial": initial, "final": final})
    else:
        if not action.get("active_prop"):
            errors.append({"code": "MISSING_ACTIVE_PROP"})
        if motion not in {"none", "once"}:
            errors.append({"code": "MISSING_OR_INVALID_PROP_MOTION", "value": motion})
        elif motion == "none" and initial != final:
            errors.append({"code": "STATIC_PROP_STATE_CHANGED", "initial": initial, "final": final})
        elif motion == "once" and initial == final and not (
            action.get("initial_prop_orientation") != action.get("final_prop_orientation")
            and action.get("initial_prop_orientation") is not None
            and action.get("final_prop_orientation") is not None
        ):
            errors.append({"code": "PROP_MOVES_ONCE_WITHOUT_OBSERVABLE_CHANGE", "state": initial})
    return errors


def prop_state_sentence(action: dict) -> str:
    prop = action["active_prop"]
    initial = action["initial_prop_state"]
    final = action["final_prop_state"]
    if action.get("prop_motion_expected") == "none" or initial == final:
        return f"The {prop} remains {initial} throughout."
    return f"The {prop} changes once from {initial} to {final}."


def select_control_mode(payload: dict) -> dict:
    action = payload.get("action_contract", payload)
    reasons = []
    if payload.get("fixed_camera_required") is True:
        reasons.append("fixed_camera_hard_gate")
    if action.get("initial_hand_contact") is True:
        reasons.append("initial_hand_contact")
    if isinstance(action.get("active_hand_count"), int) and action.get("active_hand_count", 0) > 1:
        reasons.append("multi_hand_relation")
    if action.get("initial_prop_state") != action.get("final_prop_state"):
        reasons.append("prop_state_transition")
    if action.get("prop_motion_expected") == "once":
        reasons.append("observable_prop_motion")
    return {
        "mode": "first_last" if reasons else "first_frame",
        "reasons": reasons,
        "last_frame_required": bool(reasons),
    }


def route_failure(receipt: dict) -> dict:
    if receipt.get("admitted") is True:
        return {
            "route": "admitted",
            "same_request_seed_retry_allowed": False,
            "next_state": "admitted",
        }

    decision = receipt.get("decision", receipt)
    reasons = set(receipt.get("reasons", [])) | set(receipt.get("blocking_issues", []))
    qc_status = receipt.get("qc_status") or decision.get("qc_status")
    if qc_status in {"review_failed", "review_pending"} or reasons & {
        "reviewer_invalid_json", "reviewer_timeout", "reviewer_http_error", "reviewer_unavailable"
    }:
        return {
            "route": "qc_retry",
            "same_request_seed_retry_allowed": False,
            "next_state": "quarantine_qc",
            "generation_retry_consumed": False,
        }

    provider_failed = receipt.get("provider_failed") is True
    if provider_failed:
        return {
            "route": "provider_retry",
            "same_request_seed_retry_allowed": False,
            "next_state": "submitted",
            "generation_retry_consumed": True,
        }

    camera_failed = decision.get("fixed_camera_pass") is False
    prop_failed = decision.get("prop_lock_pass") is False
    action_failed = decision.get("action_pass") is False
    technical_failed = decision.get("technical_pass") is False

    if technical_failed and not camera_failed and not prop_failed and not action_failed:
        return {
            "route": "technical_behavior_repair",
            "same_request_seed_retry_allowed": False,
            "next_state": "repairing",
            "required_change": "repair_duration_or_motion_density_contract",
        }

    if camera_failed and not prop_failed and not action_failed:
        return {
            "route": "camera_conditioning_repair",
            "same_request_seed_retry_allowed": False,
            "next_state": "repairing",
            "required_change": "switch_to_first_last_with_approved_endpoint",
        }
    if prop_failed or action_failed:
        failed_axes = []
        if camera_failed:
            failed_axes.append("camera")
        if prop_failed:
            failed_axes.append("prop_lock")
        if action_failed:
            failed_axes.append("action")
        return {
            "route": "input_contract_repair",
            "same_request_seed_retry_allowed": False,
            "next_state": "repairing",
            "failed_axes": failed_axes,
            "required_change": "repair_first_or_last_frame_and_action_contract",
        }
    return {
        "route": "rejected",
        "same_request_seed_retry_allowed": False,
        "next_state": "rejected",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("state-line", "select-control", "route-failure", "validate-action"))
    args = parser.parse_args()
    payload = json.load(sys.stdin)
    if args.command == "state-line":
        result = {"sentence": prop_state_sentence(payload)}
    elif args.command == "select-control":
        result = select_control_mode(payload)
    elif args.command == "route-failure":
        result = route_failure(payload)
    else:
        errors = validate_action_contract(payload.get("action_contract", payload), payload.get("present_cast"))
        result = {"valid": not errors, "errors": errors}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result.get("valid", True) else 2


if __name__ == "__main__":
    raise SystemExit(main())
