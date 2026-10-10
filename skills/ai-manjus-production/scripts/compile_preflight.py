#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from model_behavior_lib import decision_for, load_records, match_records

parser = argparse.ArgumentParser()
parser.add_argument("input", type=Path, help="JSON containing contexts[]")
parser.add_argument("--output", type=Path)
args = parser.parse_args()
payload = json.loads(args.input.read_text(encoding="utf-8"))
records = load_records()
results=[]
for item in payload.get("contexts", []):
    matches=match_records(records,item.get("context",{}),item.get("provider"),item.get("model_version"),item.get("stage"))
    results.append({"source_id":item.get("source_id"),"matches":[{"id":r["id"],"effect":r["effect"],"mitigation":r["mitigation"],"decision":decision_for(r)} for r in matches]})
decision="PASS_TO_PREVIS"
if any(m["decision"]=="MICRO_TEST" for row in results for m in row["matches"]): decision="MICRO_TEST"
elif any(m["decision"]=="AUTO_FIX" for row in results for m in row["matches"]): decision="AUTO_FIX"
result={"decision":decision,"results":results}
text=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
if args.output: args.output.write_text(text,encoding="utf-8")
print(text,end="")
