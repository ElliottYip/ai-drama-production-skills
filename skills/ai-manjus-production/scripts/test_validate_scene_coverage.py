#!/usr/bin/env python3
import json, subprocess, sys, tempfile
from pathlib import Path

script = Path(__file__).with_name("validate_scene_coverage.py")
base = {"kind":"scene_coverage_plan","scene_blocks":[{"scene_block_id":"SC1","scene_mode":"dialogue_transaction","location_id":"LOC1","dramatic_transaction":"交易验货","present_cast":["A","B","C"],"dialogue_ids":["D1","D2"],"setups":[{"setup_id":"A","type":"master","camera_movement":"locked","camera_duty":"保住三人关系","axis_side":"north"}],"segments":[{"segment_id":"A1","setup_id":"A","covers_dia_ids":["D1"],"first_frame_source":"approved_scene_frame"},{"segment_id":"A2","setup_id":"A","covers_dia_ids":["D2"],"continuation_of":"A1","first_frame_source":"actual_tail_frame"}],"inserts":[{"insert_id":"I1","type":"evidence_closeup","cut_trigger":"information_location_change","narrative_payload":"看清裂纹","return_to_setup_id":"A"}],"required_visual_evidence_ids":["EV1"],"visual_evidence_coverage":[{"evidence_id":"EV1","carrier":"I1"}]}]}
with tempfile.TemporaryDirectory() as td:
    p=Path(td)/"p.json"; p.write_text(json.dumps(base,ensure_ascii=False))
    assert subprocess.run([sys.executable,str(script),str(p)],capture_output=True).returncode==0
    bad=json.loads(p.read_text()); bad["scene_blocks"][0]["setups"][0]["camera_movement"]="orbit 180 degrees"; p.write_text(json.dumps(bad,ensure_ascii=False))
    assert subprocess.run([sys.executable,str(script),str(p)],capture_output=True).returncode==2
print("2/2 scene coverage tests passed")
