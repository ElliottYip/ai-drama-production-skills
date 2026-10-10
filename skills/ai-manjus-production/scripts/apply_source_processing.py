#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

PROFILES={
    "SRC-PHONE-SPEAKER-v01": "highpass=f=280,lowpass=f=3400,acompressor=threshold=-24dB:ratio=4:attack=5:release=80,acrusher=bits=12:mix=0.10,volume=0.88",
    "SRC-RADIO-v01": "highpass=f=350,lowpass=f=3000,acompressor=threshold=-26dB:ratio=6:attack=2:release=60,acrusher=bits=10:mix=0.16,volume=0.86",
    "SRC-INTERCOM-v01": "highpass=f=240,lowpass=f=3800,acompressor=threshold=-25dB:ratio=5:attack=4:release=100,aecho=0.8:0.35:35:0.10,volume=0.84",
    "SRC-RECORDING-v01": "highpass=f=120,lowpass=f=6000,acompressor=threshold=-22dB:ratio=3:attack=8:release=120,volume=0.9",
    "SRC-BEHIND-DOOR-v01": "lowpass=f=1800,highpass=f=90,volume=0.72"
}

parser=argparse.ArgumentParser()
parser.add_argument("input",type=Path)
parser.add_argument("output",type=Path)
parser.add_argument("--profile",required=True,choices=sorted(PROFILES))
parser.add_argument("--ffmpeg",default="ffmpeg")
args=parser.parse_args()
args.output.parent.mkdir(parents=True,exist_ok=True)
subprocess.run([args.ffmpeg,"-y","-hide_banner","-loglevel","error","-i",str(args.input),"-af",PROFILES[args.profile],"-ac","1","-c:a","pcm_s16le",str(args.output)],check=True)
print(args.output)
