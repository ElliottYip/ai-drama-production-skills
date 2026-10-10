#!/usr/bin/env python3
"""Validate a blind-review receipt and atomically advance project previs state."""

from __future__ import annotations

import argparse
import hashlib
import json
import fcntl
import os
import shutil
import subprocess
import tempfile
import re
from pathlib import Path

QUESTIONS = {f"q{i}" for i in range(1, 10)}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def probe_media(path: Path) -> dict:
    candidates = [Path("/opt/homebrew/bin/ffprobe"), Path("/usr/local/bin/ffprobe"), Path("/usr/bin/ffprobe")]
    ffprobe = next((item for item in candidates if item.is_file()), None)
    if ffprobe is None:
        trusted_ffmpeg = Path.home() / ".local/bin/ffmpeg"
        if not trusted_ffmpeg.is_file():
            raise ValueError("trusted ffprobe/ffmpeg binary is unavailable")
        proc = subprocess.run(
            [str(trusted_ffmpeg), "-hide_banner", "-i", str(path), "-f", "null", "-"],
            capture_output=True, text=True, check=False,
        )
        report = proc.stderr
        if "mov,mp4,m4a,3gp,3g2,mj2" not in report:
            raise ValueError("animatic must use an MP4 container")
        if "Video:" not in report or "Audio:" not in report:
            raise ValueError("animatic must contain video and audio streams")
        match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", report)
        if not match:
            raise ValueError("animatic duration is unavailable")
        duration = int(match.group(1)) * 3600 + int(match.group(2)) * 60 + float(match.group(3))
        if duration <= 0 or proc.returncode != 0:
            raise ValueError("animatic is not fully decodable positive-duration media")
        return {"format": {"format_name": "mp4", "duration": duration},
                "streams": [{"codec_type": "video"}, {"codec_type": "audio"}]}
    proc = subprocess.run(
        [str(ffprobe), "-v", "error", "-show_entries", "format=duration,format_name:stream=codec_type",
         "-of", "json", str(path)], capture_output=True, text=True, check=False,
    )
    if proc.returncode:
        raise ValueError("animatic is not ffprobe-readable media")
    info = json.loads(proc.stdout)
    types = {item.get("codec_type") for item in info.get("streams", [])}
    if "video" not in types or "audio" not in types:
        raise ValueError("animatic must contain video and audio streams")
    if "mp4" not in info.get("format", {}).get("format_name", "").split(","):
        raise ValueError("animatic must use an MP4 container")
    if float(info.get("format", {}).get("duration", 0)) <= 0:
        raise ValueError("animatic duration must be positive")
    return info


def validate(data: dict, project_root: Path, state: dict) -> dict:
    required = {"episode", "revision", "author_agent_id", "reviewer_agent_id", "review_job_id",
                "fork_turns", "input_envelope_sha256", "raw_review_path", "raw_review_sha256",
                "media_path", "media_sha256", "manifest_path", "manifest_sha256", "answers",
                "blocking_issues", "verdict"}
    missing = sorted(required - set(data))
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    if state.get("state") != "PREVIS_RENDERED":
        raise ValueError("current project state must be PREVIS_RENDERED")
    if state.get("episode") != data["episode"] or state.get("revision") != data["revision"]:
        raise ValueError("receipt episode/revision does not match current state")
    if state.get("author_agent_id") != data["author_agent_id"]:
        raise ValueError("author identity does not match controller state")
    if data["author_agent_id"] == data["reviewer_agent_id"]:
        raise ValueError("author and reviewer must be different")
    if data["fork_turns"] != "none" or not str(data["review_job_id"]).strip():
        raise ValueError("review must come from a fresh subagent job")

    media = Path(data["media_path"]).resolve()
    manifest = Path(data["manifest_path"]).resolve()
    raw_review = Path(data["raw_review_path"]).resolve()
    allowed = (project_root / "09_导演预演").resolve()
    for item in (media, manifest, raw_review):
        if item.is_symlink() or not item.is_file() or allowed not in item.parents:
            raise ValueError("review artifacts must be regular files under 09_导演预演")
    if media.suffix.lower() != ".mp4" or media.name != f"{data['episode']}_previs.mp4":
        raise ValueError("unexpected animatic filename")
    for path, key in ((media, "media_sha256"), (manifest, "manifest_sha256"),
                      (raw_review, "raw_review_sha256")):
        if sha256(path) != data[key]:
            raise ValueError(f"hash mismatch: {key}")
    probe_media(media)
    manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
    if manifest_data.get("episode") != data["episode"] or manifest_data.get("revision") != data["revision"]:
        raise ValueError("manifest episode/revision mismatch")
    if manifest_data.get("media_sha256") != data["media_sha256"]:
        raise ValueError("manifest is not bound to animatic")

    answers = data["answers"]
    if not isinstance(answers, dict) or set(answers) != QUESTIONS:
        raise ValueError("exactly answers q1..q9 are required")
    normalized = [str(answers[q]).strip() for q in sorted(QUESTIONS)]
    if any(len(value) < 12 for value in normalized) or len(set(normalized)) < 7:
        raise ValueError("blind-review answers are empty, trivial, or duplicated")
    if not isinstance(data["blocking_issues"], list):
        raise ValueError("blocking_issues must be a list")
    if data["verdict"] != "pass" or data["blocking_issues"]:
        raise ValueError("blind review did not pass")
    return {
        "episode": data["episode"], "revision": data["revision"],
        "author_agent_id": data["author_agent_id"], "reviewer_agent_id": data["reviewer_agent_id"],
        "review_job_id": data["review_job_id"], "input_envelope_sha256": data["input_envelope_sha256"],
        "media_sha256": data["media_sha256"], "manifest_sha256": data["manifest_sha256"],
        "raw_review_sha256": data["raw_review_sha256"], "media_path": str(media),
        "manifest_path": str(manifest), "raw_review_path": str(raw_review),
    }


def atomic_write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.flush(); os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name): os.unlink(temp_name)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("project_root", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    state_path = args.project_root / "00_项目上下文/生产状态.json"
    attest_path = args.project_root / "00_项目上下文/预演批准证明.json"
    lock_path = args.project_root / "00_项目上下文/.生产状态.lock"
    try:
        data = json.loads(args.receipt.read_text(encoding="utf-8"))
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        with lock_path.open("a+") as lock:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            state = json.loads(state_path.read_text(encoding="utf-8"))
            result = validate(data, args.project_root.resolve(), state)
            if attest_path.exists():
                raise ValueError("previs attestation already exists for this project revision")
            atomic_write(attest_path, result)
            state["state"] = "PREVIS_APPROVED"
            state["previs_attestation_sha256"] = sha256(attest_path)
            atomic_write(state_path, state)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False)); return 2
    print(json.dumps({"ok": True, "state": "PREVIS_APPROVED", **result}, ensure_ascii=False, indent=2)); return 0


if __name__ == "__main__":
    raise SystemExit(main())
