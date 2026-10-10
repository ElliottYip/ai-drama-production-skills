#!/usr/bin/env python3
"""Join calibrated AV review, deterministic hard gate and structural auxiliary review."""
import argparse,hashlib,json,os,tempfile
from pathlib import Path

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 return h.hexdigest()
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=path.name+'.')
 try:
  with os.fdopen(fd,'w',encoding='utf-8') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
  os.replace(tmp,path)
 finally:
  if os.path.exists(tmp):os.unlink(tmp)

p=argparse.ArgumentParser();p.add_argument('project',type=Path);p.add_argument('--calibration',type=Path,required=True);p.add_argument('--av',type=Path,required=True);p.add_argument('--structure',type=Path,required=True);p.add_argument('--hard-gate',type=Path,required=True);args=p.parse_args()
try:
 project=args.project.resolve();state_path=project/'00_项目上下文/生产状态.json';state=json.loads(state_path.read_text());manifest_path=project/'09_导演预演/E01_previs_manifest.json';manifest=json.loads(manifest_path.read_text());media=Path(manifest['media_path']).resolve()
 cal=json.loads(args.calibration.read_text());av=json.loads(args.av.read_text());hard=json.loads(args.hard_gate.read_text());structure=args.structure.resolve()
 if cal.get('result',{}).get('calibration_pass') is not True or not cal['result'].get('audio_observed') or not cal['result'].get('continuous_video_observed'):raise ValueError('AV reviewer calibration did not pass')
 if av.get('video_sha256')!=sha(media) or av.get('result',{}).get('verdict')!='pass' or av['result'].get('blocking_issues'):raise ValueError('candidate AV review did not pass')
 if not av['result'].get('audio_observed') or not av['result'].get('continuous_video_observed'):raise ValueError('candidate AV review did not observe both streams')
 if hard.get('approved') is not True or hard.get('previs_sha256')!=sha(media):raise ValueError('deterministic hard gate did not pass or media mismatch')
 if not structure.is_file() or (project/'09_导演预演').resolve() not in structure.parents:raise ValueError('structural auxiliary review is missing')
 proof={'episode':state['episode'],'revision':state['revision'],'author_agent_id':'root-controller','reviewer_agent_id':f"kie:{av.get('model')}",'review_job_id':av.get('request_id'),'input_envelope_sha256':sha(args.av),'media_path':str(media),'media_sha256':sha(media),'manifest_path':str(manifest_path.resolve()),'manifest_sha256':sha(manifest_path),'raw_review_path':str(args.av.resolve()),'raw_review_sha256':sha(args.av),'calibration_path':str(args.calibration.resolve()),'calibration_sha256':sha(args.calibration),'structural_review_path':str(structure),'structural_review_sha256':sha(structure),'hard_gate_path':str(args.hard_gate.resolve()),'hard_gate_sha256':sha(args.hard_gate),'checks':{'calibration_pass':True,'continuous_video_observed':True,'audio_observed':True,'av_verdict':'pass','blocking_issues':[],'deterministic_hard_gate':True,'structure_review_authority':'partial_auxiliary_only'},'approved':True}
 proof_path=project/'00_项目上下文/预演批准证明.json';write(proof_path,proof);state.update({'author_agent_id':'root-controller','state':'PREVIS_APPROVED','current_gate':'asset_and_voice_lock','previs_attestation_sha256':sha(proof_path)});write(state_path,state)
 print(json.dumps({'ok':True,'state':'PREVIS_APPROVED','proof':str(proof_path),'proof_sha256':sha(proof_path)},ensure_ascii=False,indent=2))
except (OSError,KeyError,ValueError,json.JSONDecodeError) as e:print(json.dumps({'ok':False,'error':str(e)},ensure_ascii=False));raise SystemExit(2)
