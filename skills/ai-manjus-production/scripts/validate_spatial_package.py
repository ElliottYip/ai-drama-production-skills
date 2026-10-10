#!/usr/bin/env python3
from __future__ import annotations
import argparse,json
from pathlib import Path

REQ_CAM={'camera_id','position','height_m','lens_mm','look_direction','axis_side','shot_size','fov_cone_deg','duty'}
REQ_ACT={'actor_id','zone','frame_region','body_orientation','eyeline_target','business_action','hand_occupancy'}
def main():
 p=argparse.ArgumentParser();p.add_argument('blocking',type=Path);p.add_argument('contract',type=Path);p.add_argument('--provider-receipt',type=Path);a=p.parse_args()
 b=json.loads(a.blocking.read_text());c=json.loads(a.contract.read_text());errors=[]
 s=next((x for x in b.get('setups',[]) if x.get('setup_id')==c.get('setup_id')),None)
 if not s:errors.append('contract setup missing from blocking plan')
 else:
  if set(s.get('camera',{}))<REQ_CAM:errors.append('camera fields incomplete')
  for x in s.get('actors',[]):
   if set(x)<REQ_ACT:errors.append(f"actor fields incomplete: {x.get('actor_id')}")
  if c.get('camera_id')!=s.get('camera',{}).get('camera_id'):errors.append('camera id mismatch')
  if c.get('axis_of_action')!=b.get('axis_of_action'):errors.append('axis mismatch')
 if c.get('blocking_plan_is_provider_input') is not False:errors.append('blocking plan must not be ordinary provider input')
 if c.get('stage')=='first-frame' and 'End state:' in c.get('provider_text',''):errors.append('first-frame contract leaks end state')
 for prop in (s or {}).get('props',[]):
  if prop.get('narrative_critical'):
   if not prop.get('reference_asset_id','').startswith('ATOM-PROP-') or not prop.get('reference_sha256'):errors.append(f"critical prop lacks atomic reference: {prop.get('prop_id')}")
   if prop.get('first_required_segment') and not prop.get('visible_before_required_action'):errors.append(f"critical prop not established before action: {prop.get('prop_id')}")
 if a.provider_receipt:
  r=json.loads(a.provider_receipt.read_text());route=r.get('control_type')
  for x in r.get('input_assets',[]):
   name=str(x.get('asset_id',''))+' '+str(x.get('path',''))
   if any(k in name.upper() for k in ('BLOCKING-PLAN','GEO-START','GEO-MOTION')) and route not in {'depth','pose','trajectory','layout'}:errors.append('director floor plan uploaded as ordinary reference')
 print(json.dumps({'ok':not errors,'errors':errors},ensure_ascii=False,indent=2));raise SystemExit(bool(errors))
if __name__=='__main__':main()
