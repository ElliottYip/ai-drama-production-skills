#!/usr/bin/env python3
import argparse
import json
import sys
from pathlib import Path


def write_receipt(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    d = json.loads(Path(a.input).read_text())
    t = d.get("thresholds", {})
    q = d.get("technical_qc", {})
    v = d.get("visual_qc", {})

    technical = bool(q.get("decodable") and q.get("duration_ok") and q.get("sha256_bound"))
    longest_low_motion = q.get("longest_low_motion_frames", q.get("longest_freeze_frames", 0))
    max_low_motion = t.get("max_low_motion_frames", t.get("max_freeze_frames", 2))
    exact_duplicate_run = q.get("exact_duplicate_run_frames", 0)
    max_exact_duplicate = t.get("max_exact_duplicate_frames", 2)
    low_motion_review_required = longest_low_motion > max_low_motion

    max_translation = q.get("max_background_translation_px", 1e9)
    max_scale = q.get("max_scale_change_percent", 1e9)
    max_rotation = q.get("max_rotation_deg", 1e9)
    hard_fixed_failure = bool(
        max_translation > t.get("camera_hard_failure_max_background_translation_px", 30)
        or max_scale > t.get("camera_hard_failure_max_scale_change_percent", 2)
        or max_rotation > t.get("camera_hard_failure_max_rotation_deg", 1)
        or q.get("internal_cut_count", 1) != 0
        or q.get("push_return", False)
        or q.get("encoder_stall", False)
        or q.get("low_motion_followed_by_discontinuity", False)
        or exact_duplicate_run > max_exact_duplicate
    )
    camera_review_band = bool(
        not hard_fixed_failure
        and (
            max_translation > t.get("max_background_translation_px", 6)
            or max_scale > t.get("max_scale_change_percent", 1)
            or max_rotation > t.get("max_rotation_deg", 0.5)
        )
    )
    camera_band = (
        "hard_failure"
        if hard_fixed_failure
        else "review_band"
        if camera_review_band
        else "pass"
    )

    review_status = v.get("review_status", "complete")
    missing_hold_review = low_motion_review_required and not hard_fixed_failure and any(
        key not in v
        for key in (
            "performance_hold_natural",
            "natural_micro_motion",
            "motion_continuity_before_after",
        )
    )
    if review_status != "complete" or missing_hold_review:
        fixed = False if hard_fixed_failure else None
        reason = v.get("failure_code", "reviewer_unavailable")
        if missing_hold_review:
            reason = "low_motion_semantics_missing"
        out = {
            "schema": "shot-admission-receipt-v2",
            "input_contract": d.get("input_contract", {}),
            "runtime": d.get("runtime", {}),
            "technical_qc": q,
            "visual_qc": v,
            "qc_status": "review_pending",
            "decision": {
                "technical_pass": technical,
                "fixed_camera_pass": fixed,
                "prop_lock_pass": None,
                "action_pass": None,
                "admitted": False,
                "next_state": "quarantine_qc",
            },
            "admitted": False,
            "reasons": [reason],
        }
        write_receipt(a.output, out)
        return 3

    hold_natural = bool(
        v.get("performance_hold_natural")
        and v.get("natural_micro_motion")
        and v.get("motion_continuity_before_after")
    )
    # A review-band camera is not an automatic pass.  It may proceed through
    # the same complete semantic review, but a sustained low-motion hold still
    # needs explicit natural-performance evidence.
    fixed = not hard_fixed_failure and (
        not low_motion_review_required or hold_natural
    )
    prop = bool(
        v.get("prop_identity_stable")
        and v.get("prop_count_stable")
        and not v.get("extra_person_hand_or_object")
    )
    action = bool(v.get("action_occurs_once") and v.get("final_support_correct"))
    admitted = technical and fixed and prop and action
    out = {
        "schema": "shot-admission-receipt-v2",
        "input_contract": d.get("input_contract", {}),
        "runtime": d.get("runtime", {}),
        "technical_qc": q,
        "visual_qc": v,
        "qc_status": "complete",
        "derived_qc": {
            "longest_low_motion_frames": longest_low_motion,
            "low_motion_review_required": low_motion_review_required,
            "exact_duplicate_run_frames": exact_duplicate_run,
            "hard_fixed_failure": hard_fixed_failure,
            "camera_band": camera_band,
        },
        "decision": {
            "technical_pass": technical,
            "fixed_camera_pass": fixed,
            "prop_lock_pass": prop,
            "action_pass": action,
            "admitted": admitted,
            "next_state": "admitted" if admitted else "rejected",
        },
        "admitted": admitted,
    }
    write_receipt(a.output, out)
    return 0 if admitted else 2


if __name__ == "__main__":
    sys.exit(main())
