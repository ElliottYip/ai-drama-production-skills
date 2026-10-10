#!/usr/bin/env python3
import argparse
import json
from datetime import date
from pathlib import Path

from model_behavior_lib import DEFAULT_DB, load_records, write_records

parser = argparse.ArgumentParser()
parser.add_argument("observation", type=Path, help="JSON object containing provider/model/stage/trigger/effect/mitigation/evidence")
parser.add_argument("--db", type=Path, default=DEFAULT_DB)
args = parser.parse_args()
payload = json.loads(args.observation.read_text(encoding="utf-8"))
records = load_records(args.db)
numeric = [int(row["id"].split("-")[-1]) for row in records]
payload.update({
    "id": f"MB-CAND-{max(numeric, default=0)+1:03d}",
    "status": "candidate",
    "confidence": float(payload.get("confidence", 0.5)),
    "last_verified": payload.get("last_verified", date.today().isoformat()),
})
records.append(payload)
write_records(records, args.db)
print(json.dumps(payload, ensure_ascii=False, indent=2))
