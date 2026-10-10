#!/usr/bin/env python3
"""Validate that all three screenplay RAG layers changed current project artifacts."""
import argparse, hashlib, json
from pathlib import Path

LAYERS={"scene","dialogue_zh","shortform_beat"}
ALLOWED_SOURCES={
 "scene":{"ZH-MIT-DRAMA-SCENE-COVERAGE"},
 "dialogue_zh":{"ZH-MIT-DRAMA-DIALOGUE"},
 "shortform_beat":{"ZH-MIT-SHORT-DRAMA-BEATS"},
}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

p=argparse.ArgumentParser();p.add_argument('receipt',type=Path);a=p.parse_args()
try:
 d=json.loads(a.receipt.read_text()); root=Path(d['project_root']).resolve()
 if d.get('kind')!='screenplay_rag_bundle':raise ValueError('wrong receipt kind')
 rows=d.get('layers',[])
 if {x.get('layer') for x in rows}!=LAYERS:raise ValueError('receipt must contain exactly scene, dialogue_zh and shortform_beat')
 for x in rows:
  if not x.get('query'):raise ValueError(f"{x.get('layer')}: missing query")
  if x.get('status')=='NO_EVIDENCE':raise ValueError(f"{x['layer']}: NO_EVIDENCE")
  if not x.get('source_ids') or not x.get('abstract_mechanism') or not x.get('target_anchors'):raise ValueError(f"{x['layer']}: incomplete application evidence")
  if not set(x['source_ids']) <= ALLOWED_SOURCES[x['layer']]:raise ValueError(f"{x['layer']}: source crossed responsibility boundary")
  retrieval=(root/x['retrieval_artifact']).resolve()
  if not retrieval.is_file() or sha(retrieval)!=x.get('retrieval_sha256'):raise ValueError(f"{x['layer']}: missing or stale raw retrieval artifact")
  raw=json.loads(retrieval.read_text())
  if not isinstance(raw,list) or len(raw)!=3:raise ValueError(f"{x['layer']}: production retrieval must contain embedding Top 3")
  if [hit.get('embedding_rank') for hit in raw] != [1,2,3] or any(not hit.get('embedding_backend') or not isinstance(hit.get('embedding_score'),(int,float)) for hit in raw):
   raise ValueError(f"{x['layer']}: missing embedding ranking evidence")
  hit_docs={hit.get('document_id') for hit in raw}; hit_chunks={hit.get('chunk_id') for hit in raw}
  if not set(x['source_ids'])<=hit_docs:raise ValueError(f"{x['layer']}: claimed source was not retrieved")
  if set(x.get('retrieved_chunk_ids',[]))!=hit_chunks:raise ValueError(f"{x['layer']}: receipt must account for all embedding Top 3 chunks")
  if any(x['layer'] not in hit.get('rag_layers',[]) for hit in raw):raise ValueError(f"{x['layer']}: raw retrieval crossed layer")
  before=(root/x['before_artifact']).resolve()
  if not before.is_file() or sha(before)!=x.get('before_sha256'):raise ValueError(f"{x['layer']}: missing or stale before snapshot")
  target=(root/x['target_artifact']).resolve()
  if not target.is_file() or sha(target)!=x.get('after_sha256'):raise ValueError(f"{x['layer']}: stale or missing target artifact")
  if x.get('before_sha256')==x.get('after_sha256'):raise ValueError(f"{x['layer']}: retrieval was not applied")
  applications=x.get('applications',[])
  if not applications:raise ValueError(f"{x['layer']}: no chunk-to-target application map")
  for app in applications:
   if app.get('chunk_id') not in x['retrieved_chunk_ids'] or not app.get('mechanism') or app.get('target_anchor') not in x['target_anchors']:
    raise ValueError(f"{x['layer']}: invalid application mapping")
  dispositions=x.get('top3_dispositions',[])
  if {item.get('chunk_id') for item in dispositions}!=hit_chunks:raise ValueError(f"{x['layer']}: Top 3 disposition ledger incomplete")
  disposition_by_chunk={item['chunk_id']:item for item in dispositions}
  top1=raw[0]['chunk_id']
  if disposition_by_chunk[top1].get('disposition')!='applied' or top1 not in {app.get('chunk_id') for app in applications}:
   raise ValueError(f"{x['layer']}: embedding Top 1 must be applied")
  for item in dispositions:
   if item.get('disposition') not in {'applied','rejected'} or not item.get('reason'):
    raise ValueError(f"{x['layer']}: every Top 3 item needs applied/rejected reason")
  if x['layer']=='dialogue_zh' and not (x.get('language')=='zh' or x.get('cross_language_mechanism') is True):raise ValueError('dialogue_zh lacks Chinese evidence classification')
except (OSError,KeyError,json.JSONDecodeError,ValueError) as e:
 print(json.dumps({'ok':False,'error':str(e)},ensure_ascii=False));raise SystemExit(2)
print(json.dumps({'ok':True,'layers':sorted(LAYERS)},ensure_ascii=False,indent=2))
