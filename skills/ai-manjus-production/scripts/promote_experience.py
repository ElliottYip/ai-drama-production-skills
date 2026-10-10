#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from model_behavior_lib import DEFAULT_DB, load_records, write_records

parser = argparse.ArgumentParser()
parser.add_argument("experience_id")
parser.add_argument("--db", type=Path, default=DEFAULT_DB)
parser.add_argument("--reproductions", type=int, required=True)
parser.add_argument("--mitigation-verified", action="store_true")
parser.add_argument("--confidence", type=float, required=True)
args = parser.parse_args()
if args.reproductions < 2 or not args.mitigation_verified or args.confidence < 0.85:
    raise SystemExit("promotion denied: need >=2 reproductions, verified mitigation, confidence >=0.85")
records = load_records(args.db)
target = next((row for row in records if row["id"] == args.experience_id), None)
if not target:
    raise SystemExit(f"unknown experience: {args.experience_id}")
target["status"] = "confirmed"
target["confidence"] = args.confidence
target["reproductions"] = args.reproductions
if target["id"].startswith("MB-CAND-"):
    target["candidate_id"] = target["id"]
write_records(records, args.db)
print(json.dumps(target, ensure_ascii=False, indent=2))
