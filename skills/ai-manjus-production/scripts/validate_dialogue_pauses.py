#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument("audio",type=Path)
parser.add_argument("--max-internal-ms",type=int,default=350)
parser.add_argument("--noise-db",type=float,default=-38)
parser.add_argument("--ffmpeg",default="ffmpeg")
args=parser.parse_args()
cp=subprocess.run([args.ffmpeg,"-hide_banner","-i",str(args.audio),"-af",f"silencedetect=noise={args.noise_db}dB:d=0.10","-f","null","-"],capture_output=True,text=True)
events=[]
for match in re.finditer(r"silence_start: ([0-9.]+)|silence_end: ([0-9.]+) \| silence_duration: ([0-9.]+)",cp.stderr):
    if match.group(1) is not None: events.append({"start":float(match.group(1))})
    else:
        for item in reversed(events):
            if "end" not in item:
                item.update({"end":float(match.group(2)),"duration":float(match.group(3))});break
internal=[x for x in events if x.get("start",0)>0.08 and x.get("duration",0)*1000>args.max_internal_ms]
result={"audio":str(args.audio),"max_internal_ms":args.max_internal_ms,"silences":events,"violations":internal,"approved":not internal}
print(json.dumps(result,ensure_ascii=False,indent=2))
raise SystemExit(0 if result["approved"] else 2)
