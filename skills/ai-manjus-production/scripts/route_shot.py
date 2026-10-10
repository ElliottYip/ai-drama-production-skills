#!/usr/bin/env python3
"""Validate one shot contract and choose deterministic H3/audio routes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


VOICE_TYPES = {
    "visible_dialogue",
    "offscreen_dialogue",
    "radio_dialogue",
    "narration",
    "reaction_only",
}


def visual_mode(contract: dict[str, Any], *, audio: bool) -> str:
    if contract.get("approved_first_frame"):
        return "first_frame_audio" if audio else "first_frame_visual"
    if contract.get("reference_image_ids"):
        return "reference_image_audio" if audio else "reference_image_visual"
    if contract.get("identity_lock_required") or contract.get("composition_lock_required"):
        raise ValueError("identity/composition lock requires an approved first frame or reference image")
    if audio:
        raise ValueError("visible reference-audio dialogue requires an approved visual reference")
    return "text_visual"


def route(contract: dict[str, Any]) -> dict[str, Any]:
    required = [
        "shot_id", "story_purpose", "viewer_learns", "start_state",
        "single_beat", "end_state", "voice_type", "speaker_visible",
        "exact_words_required", "voice_consistency_required", "video_duration",
    ]
    missing = [key for key in required if contract.get(key) in (None, "")]
    if missing:
        raise ValueError("missing required fields: " + ", ".join(missing))

    voice_type = contract["voice_type"]
    if voice_type not in VOICE_TYPES:
        raise ValueError(f"unsupported voice_type: {voice_type}")

    reference_audio = contract.get("reference_audio_file")
    if reference_audio and not Path(reference_audio).is_file():
        raise ValueError(f"reference_audio_file does not exist: {reference_audio}")

    if voice_type == "visible_dialogue":
        if not contract["speaker_visible"]:
            raise ValueError("visible_dialogue requires speaker_visible=true")
        if reference_audio:
            audio_route = "reference_audio"
            video_mode = visual_mode(contract, audio=True)
        elif contract["exact_words_required"] or contract["voice_consistency_required"]:
            raise ValueError("exact/voice-consistent visible dialogue requires validated reference audio")
        else:
            audio_route = "native_text_speech"
            video_mode = "native_text_speech"
    elif voice_type in {"offscreen_dialogue", "radio_dialogue", "narration"}:
        if contract["speaker_visible"]:
            raise ValueError(f"{voice_type} requires speaker_visible=false")
        if not reference_audio:
            raise ValueError(f"{voice_type} requires a rendered audio file for post_audio")
        audio_route = "post_audio"
        video_mode = visual_mode(contract, audio=False)
    else:
        if contract.get("dialogue_ids"):
            raise ValueError("reaction_only cannot contain dialogue_ids")
        audio_route = "none"
        video_mode = visual_mode(contract, audio=False)

    speech_end = contract.get("speech_end")
    if voice_type != "reaction_only":
        if speech_end is None:
            raise ValueError("spoken shots require speech_end")
        needed = float(speech_end) + float(contract.get("tail_silence", 0)) + float(contract.get("editorial_tail", 0))
        if float(contract["video_duration"]) + 1e-6 < needed:
            raise ValueError(f"video_duration {contract['video_duration']}s is shorter than required {needed:.2f}s")

    return {
        "shot_id": contract["shot_id"],
        "video_mode": video_mode,
        "audio_route": audio_route,
        "cut_safe_point": contract.get("cut_safe_point"),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contract", type=Path)
    args = parser.parse_args()
    try:
        result = route(json.loads(args.contract.read_text(encoding="utf-8")))
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps({"ok": True, **result}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
