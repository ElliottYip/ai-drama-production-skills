#!/usr/bin/env python3
"""Validate audible casting and provider-aware episode voice masters."""
import argparse, hashlib, json
from pathlib import Path

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()

def file_with_hash(path_value, digest, label):
    path=Path(path_value)
    if not path.is_file() or path.is_symlink() or sha(path)!=digest:
        raise ValueError(f'{label}: missing or stale media')
    return path

def main():
    p=argparse.ArgumentParser(); p.add_argument('receipt',type=Path); args=p.parse_args()
    try:
        data=json.loads(args.receipt.read_text())
        if data.get('kind')!='voice_pipeline_receipt' or data.get('approved') is not True:
            raise ValueError('voice pipeline receipt not approved')
        cast=data.get('cast_locks',[]); masters=data.get('episode_masters',[])
        capability_path=Path(__file__).parent.parent/'knowledge'/'tts-provider-capabilities.json'
        capability_data=json.loads(capability_path.read_text())
        capabilities={(x['provider'],x['model']):x['capabilities'] for x in capability_data['providers']}
        if not cast or not masters: raise ValueError('cast_locks and episode_masters are required')
        locks={}
        for item in cast:
            cid=item['character_id']; candidates=item.get('candidates',[])
            if len(candidates)<3: raise ValueError(f'{cid}: fewer than three auditions')
            invariants={(x.get('audition_text_sha256'),x.get('scene_sha256'),x.get('performance_intent_sha256')) for x in candidates}
            if len(invariants)!=1: raise ValueError(f'{cid}: auditions are not same-text/same-context')
            if item.get('review',{}).get('audio_observed') is not True: raise ValueError(f'{cid}: winner was not audibly reviewed')
            winner=item.get('winner_candidate_id'); found=[x for x in candidates if x.get('candidate_id')==winner]
            if len(found)!=1: raise ValueError(f'{cid}: invalid winner')
            win=found[0]
            for flag in ('chinese_exact','single_speaker','acoustic_pass','performance_pass'):
                if win.get(flag) is not True: raise ValueError(f'{cid}: winner failed {flag}')
            file_with_hash(win['audio_path'],win['audio_sha256'],f'{cid} audition')
            locks[cid]=(win.get('provider'),win.get('model'),win.get('voice_id'),win['audio_sha256'])
        seen=set()
        for master in masters:
            cid=master['character_id']
            if cid in seen or cid not in locks: raise ValueError(f'{cid}: duplicate or missing cast lock')
            seen.add(cid)
            if (master.get('provider'),master.get('model'),master.get('voice_id'),master.get('audition_audio_sha256'))!=locks[cid]:
                raise ValueError(f'{cid}: master does not use locked voice recipe')
            provider_key=(master.get('provider'),master.get('model'))
            if provider_key not in capabilities: raise ValueError(f'{cid}: provider capability is not registered')
            mode=master.get('generation_mode')
            if mode!=capabilities[provider_key].get('generation_mode'):
                raise ValueError(f'{cid}: generation_mode does not match provider capability')
            plan=master.get('performance_plan',[]); slices=master.get('slices',[])
            order=[x.get('dia_id') for x in plan]
            if not order or order!=[x.get('dia_id') for x in slices] or len(set(order))!=len(order):
                raise ValueError(f'{cid}: DIA order mismatch')
            for row in plan:
                required=('preceding_event','opponent_stimulus','speaking_goal','emotion_arc','target_chars_per_second','display_text','spoken_text')
                if any(not row.get(key) for key in required): raise ValueError(f"{row.get('dia_id')}: incomplete performance plan")
            blocks=master.get('generation_blocks',[])
            if not blocks: raise ValueError(f'{cid}: generation_blocks are required')
            if mode=='continuous_master' and len(blocks)!=1:
                raise ValueError(f'{cid}: continuous_master must have exactly one block')
            block_order=[]; recipe_hashes=set()
            for block in blocks:
                if not block.get('block_id') or not block.get('request_id') or not block.get('seed'):
                    raise ValueError(f'{cid}: incomplete generation block identity')
                attempts=block.get('attempt_count')
                limit=capabilities[provider_key].get('max_automatic_attempts_per_block',1)
                if not isinstance(attempts,int) or attempts<1 or attempts>limit:
                    raise ValueError(f"{block.get('block_id')}: invalid attempt count")
                ids=block.get('dia_ids',[])
                if not ids: raise ValueError(f'{cid}: empty generation block')
                if mode=='scene_block_master' and len(ids)==1 and len(order)>1 and block.get('single_line_scene') is not True:
                    raise ValueError(f'{cid}: isolated per-line generation is forbidden')
                if block.get('asr_exact') is not True or block.get('onset_timbre_pass') is not True or block.get('tail_repeat_pass') is not True or block.get('pace_stability_pass') is not True or block.get('eos_or_bounded_stop') is not True:
                    raise ValueError(f"{block.get('block_id')}: generation fault gate failed")
                if block.get('slice_post_asr_pass') is not True:
                    raise ValueError(f"{block.get('block_id')}: final slices were not ASR verified")
                if len(ids)>1 and block.get('alignment_method') in (None,'energy_only'):
                    raise ValueError(f"{block.get('block_id')}: unsafe multi-line alignment")
                if not block.get('normalized_text_sha256') or not block.get('locked_recipe_sha256'):
                    raise ValueError(f"{block.get('block_id')}: missing text/recipe hash")
                recipe_hashes.add(block['locked_recipe_sha256']); block_order.extend(ids)
            if block_order!=order or len(recipe_hashes)!=1:
                raise ValueError(f'{cid}: block order or locked recipe mismatch')
            file_with_hash(master['master_path'],master['master_sha256'],f'{cid} master')
            for clip in slices:
                if clip.get('end_sec',0)<=clip.get('start_sec',0): raise ValueError(f"{clip.get('dia_id')}: invalid slice range")
                for flag in ('asr_exact','single_speaker','pace_pass','pause_pass','acoustic_pass'):
                    if clip.get(flag) is not True: raise ValueError(f"{clip.get('dia_id')}: failed {flag}")
                file_with_hash(clip['path'],clip['sha256'],clip['dia_id'])
            if master.get('timbre_consistency_pass') is not True or master.get('audible_performance_review',{}).get('audio_observed') is not True or master.get('audible_performance_review',{}).get('pass') is not True:
                raise ValueError(f'{cid}: episode timbre/performance not approved')
        if seen!=set(locks): raise ValueError('not every locked character has one episode master')
    except (OSError,KeyError,json.JSONDecodeError,ValueError) as exc:
        print(json.dumps({'ok':False,'error':str(exc)},ensure_ascii=False)); raise SystemExit(2)
    print(json.dumps({'ok':True,'characters':sorted(seen),'state':'EPISODE_MASTER_LOCKED'},ensure_ascii=False,indent=2))

if __name__=='__main__': main()
