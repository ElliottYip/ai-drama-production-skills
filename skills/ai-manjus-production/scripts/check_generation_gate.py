#!/usr/bin/env python3
"""Revalidate the persistent previs attestation before formal generation."""
import argparse, hashlib, json, subprocess
from pathlib import Path

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""): h.update(block)
    return h.hexdigest()

parser=argparse.ArgumentParser(); parser.add_argument("project_root",type=Path)
parser.add_argument("episode"); parser.add_argument("revision"); args=parser.parse_args()
try:
    proof_path=args.project_root/"00_项目上下文/预演批准证明.json"
    proof=json.loads(proof_path.read_text(encoding="utf-8"))
    if proof.get("episode")!=args.episode or proof.get("revision")!=args.revision:
        raise ValueError("formal generation blocked: previs attestation version mismatch")
    for path_key,hash_key in (("media_path","media_sha256"),("manifest_path","manifest_sha256"),
                              ("raw_review_path","raw_review_sha256")):
        path=Path(proof[path_key]); expected=proof[hash_key]
        if not path.is_file() or path.is_symlink() or digest(path)!=expected:
            raise ValueError(f"formal generation blocked: invalid {path_key}")
    required=["reviewer_agent_id","review_job_id","input_envelope_sha256"]
    if not all(proof.get(k) for k in required): raise ValueError("formal generation blocked: incomplete attestation")
except (OSError,KeyError,json.JSONDecodeError,ValueError) as exc:
    print(json.dumps({"ok":False,"error":str(exc)},ensure_ascii=False)); raise SystemExit(2)
print(json.dumps({"ok":True,"episode":args.episode,"revision":args.revision},ensure_ascii=False))
