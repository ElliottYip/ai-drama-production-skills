#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

REQ_CAM=('position','height_m','lens_mm','look_direction','axis_side','shot_size','duty')
REQ_ACT=('zone','body_orientation','eyeline_target','business_action','hand_occupancy')

def need(d,keys,label):
    miss=[k for k in keys if d.get(k) in (None,'',[])]
    if miss: raise ValueError(f'{label}: missing {miss}')

def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('--setup-id',required=True);p.add_argument('--stage',choices=['first-frame','video'],required=True);p.add_argument('--output',type=Path);a=p.parse_args()
    d=json.loads(a.input.read_text()); setup=next((x for x in d['setups'] if x['setup_id']==a.setup_id),None)
    if not setup: raise ValueError('setup not found')
    cam=setup['camera'];need(cam,REQ_CAM,'camera')
    actors=setup['actors'];
    for x in actors:need(x,REQ_ACT,f"actor {x.get('actor_id')}")
    frame=', '.join(f"{x['actor_id']} at {x['frame_region']}" for x in actors)
    actor_text='; '.join(f"{x['actor_id']} is in {x['zone']}, body {x['body_orientation']}, looking at {x['eyeline_target']}, {x['business_action']}, hands {x['hand_occupancy']}" for x in actors)
    text=(f"Camera is at {cam['position']}, {cam['height_m']} metres above the floor, using a {cam['lens_mm']}mm lens, looking {cam['look_direction']} from the {cam['axis_side']} side of the action axis in a {cam['shot_size']}. "
          f"Its narrative duty is {cam['duty']}. The horizon remains level. Frame layout: {frame}. Actors: {actor_text}. "
          f"Background anchors: {', '.join(setup['background_anchors'])}. Props: "+'; '.join(f"{x['prop_id']} belongs to {x['owner']} at {x['position']}, scale {x['scale']}, state {x['state']}" for x in setup.get('props',[]))+'.')
    if a.stage=='video': text+=' End state: '+setup['end_state']+'.'
    out={'scene_block_id':d['scene_block_id'],'setup_id':a.setup_id,'stage':a.stage,'camera_id':cam['camera_id'],'axis_of_action':d['axis_of_action'],'provider_text':text,'forbidden_future_states':setup.get('forbidden_future_states',[]),'blocking_plan_is_provider_input':False}
    s=json.dumps(out,ensure_ascii=False,indent=2)+'\n';
    if a.output:a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(s)
    else:print(s,end='')
if __name__=='__main__':main()
