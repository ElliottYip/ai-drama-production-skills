#!/usr/bin/env python3
from __future__ import annotations

import argparse,json,re
from pathlib import Path
from model_behavior_lib import DEFAULT_DB,load_records

parser=argparse.ArgumentParser();parser.add_argument("--db",type=Path,default=DEFAULT_DB);args=parser.parse_args()
rows=load_records(args.db);failures=[];seen=set()
required={"id","status","provider","model_version","stage","trigger","effect","mitigation","confidence","evidence","last_verified","regression_test"}
for i,row in enumerate(rows,1):
    missing=sorted(required-set(row));
    if missing: failures.append({"line":i,"reason":"missing_fields","fields":missing})
    if row.get("id") in seen: failures.append({"line":i,"reason":"duplicate_id","id":row.get("id")})
    seen.add(row.get("id"))
    if not re.fullmatch(r"MB-(?:CAND-)?\d{3}",str(row.get("id",""))): failures.append({"line":i,"reason":"invalid_id"})
    if row.get("status") not in {"candidate","confirmed","deprecated"}: failures.append({"line":i,"reason":"invalid_status"})
    if not isinstance(row.get("confidence"),(int,float)) or not 0<=row.get("confidence",-1)<=1: failures.append({"line":i,"reason":"invalid_confidence"})
    if row.get("status")=="confirmed" and row.get("confidence",0)<0.85: failures.append({"line":i,"reason":"confirmed_below_threshold"})
result={"approved":not failures,"records":len(rows),"failures":failures}
print(json.dumps(result,ensure_ascii=False,indent=2));raise SystemExit(0 if result["approved"] else 2)
