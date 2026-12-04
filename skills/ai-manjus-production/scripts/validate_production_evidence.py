#!/usr/bin/env python3
"""Block generation when required retrieval, voice-master, or prompt evidence is absent."""
import argparse, hashlib, json
from pathlib import Path
import subprocess, sys

def sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def load(path: Path):
    if not path.is_file() or path.is_symlink(): raise ValueError(f'missing evidence: {path}')
    return json.loads(path.read_text(encoding='utf-8'))

def approved_receipt(path: Path, kind: str):
    data=load(path)
    if data.get('kind') != kind or data.get('approved') is not True:
        raise ValueError(f'invalid {kind} receipt: {path}')
    if not data.get('input_hashes') or not data.get('artifacts'):
        raise ValueError(f'incomplete {kind} receipt: {path}')
    return data

p=argparse.ArgumentParser()
p.add_argument('manifest',type=Path)
args=p.parse_args()
try:
    m=load(args.manifest.resolve())
    root=Path(m.get('project_root',args.manifest.resolve().parent)).resolve()
    story_path=(root/m['story_rag_receipt']).resolve()
    story=load(story_path)
    if story.get('kind')!='screenplay_rag_bundle' or story.get('approved') is not True:
        raise ValueError(f'invalid screenplay_rag_bundle receipt: {story_path}')
    story_validator=Path(__file__).resolve().parents[2] / 'screenplay-director-rag/scripts/validate_application_receipt.py'
    check=subprocess.run([sys.executable,str(story_validator),str(story_path)],capture_output=True,text=True)
    if check.returncode: raise ValueError(f'screenplay RAG bundle failed: {check.stdout.strip() or check.stderr.strip()}')
    for key,kind in [('behavior_match_receipt','model_behavior_match'),('h3_rag_receipt','h3_prompt_rag')]:
        approved_receipt((root/m[key]).resolve(),kind)
    vm_path=(root/m['voice_pipeline_receipt']).resolve()
    voice_validator=Path(__file__).with_name('validate_voice_pipeline_receipt.py')
    voice_check=subprocess.run([sys.executable,str(voice_validator),str(vm_path)],capture_output=True,text=True)
    if voice_check.returncode: raise ValueError(f'voice pipeline failed: {voice_check.stdout.strip() or voice_check.stderr.strip()}')
    prompts=load((root/m['prompt_validation_receipt']).resolve())
    if prompts.get('approved') is not True or not prompts.get('shots'):
        raise ValueError('prompt validation not approved')
    for shot in prompts['shots']:
        if not shot.get('validator_pass') or not shot.get('camera_contract') or not shot.get('rag_source_ids'):
            raise ValueError(f"incomplete prompt evidence: {shot.get('shot_id')}")
except (OSError,KeyError,json.JSONDecodeError,ValueError) as exc:
    print(json.dumps({'ok':False,'error':str(exc)},ensure_ascii=False)); raise SystemExit(2)
print(json.dumps({'ok':True,'episode':m.get('episode'),'revision':m.get('revision')},ensure_ascii=False,indent=2))
