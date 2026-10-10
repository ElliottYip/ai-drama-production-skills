#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from model_behavior_lib import decision_for, load_records, match_records

parser = argparse.ArgumentParser()
parser.add_argument("context", type=Path, help="JSON production context")
parser.add_argument("--provider")
parser.add_argument("--model-version")
parser.add_argument("--stage")
parser.add_argument("--db", type=Path)
args = parser.parse_args()
context = json.loads(args.context.read_text(encoding="utf-8"))
records = load_records(args.db) if args.db else load_records()
matches = match_records(records, context, args.provider, args.model_version, args.stage)
print(json.dumps({"matches": [{**row, "decision": decision_for(row)} for row in matches]}, ensure_ascii=False, indent=2))
