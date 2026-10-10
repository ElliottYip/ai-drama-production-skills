#!/usr/bin/env python3
import hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path

SCRIPT=Path(__file__).with_name('validate_voice_pipeline_receipt.py')
def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()

class VoicePipelineTest(unittest.TestCase):
  def fixture(self, root):
    aud=root/'aud.wav'; master=root/'master.wav'; clip=root/'clip.wav'
    for path,payload in [(aud,b'audition'),(master,b'master'),(clip,b'clip')]: path.write_bytes(payload)
    base={'audition_text_sha256':'a','scene_sha256':'b','performance_intent_sha256':'c'}
    candidates=[]
    for idx in range(3):
      candidates.append(base|{'candidate_id':f'C{idx}','provider':'local','model':'Qwen3-TTS-12Hz-1.7B-CustomVoice','voice_id':f'v{idx}','audio_path':str(aud),'audio_sha256':digest(aud),'chinese_exact':True,'single_speaker':True,'acoustic_pass':True,'performance_pass':True})
    return {'kind':'voice_pipeline_receipt','approved':True,'cast_locks':[{'character_id':'R','candidates':candidates,'winner_candidate_id':'C0','review':{'audio_observed':True}}], 'episode_masters':[{'character_id':'R','provider':'local','model':'Qwen3-TTS-12Hz-1.7B-CustomVoice','voice_id':'v0','audition_audio_sha256':digest(aud),'generation_mode':'scene_block_master','generation_blocks':[{'block_id':'B1','request_id':'job','seed':7,'attempt_count':1,'dia_ids':['D'],'single_line_scene':True,'normalized_text_sha256':'n','locked_recipe_sha256':'r','asr_exact':True,'onset_timbre_pass':True,'tail_repeat_pass':True,'pace_stability_pass':True,'eos_or_bounded_stop':True,'slice_post_asr_pass':True,'alignment_method':'post_slice_asr_iterative'}],'master_path':str(master),'master_sha256':digest(master),'performance_plan':[{'dia_id':'D','preceding_event':'e','opponent_stimulus':'o','speaking_goal':'g','emotion_arc':'a-b','target_chars_per_second':[3,5],'display_text':'一百元','spoken_text':'一百元'}],'slices':[{'dia_id':'D','path':str(clip),'sha256':digest(clip),'start_sec':0,'end_sec':1,'asr_exact':True,'single_speaker':True,'pace_pass':True,'pause_pass':True,'acoustic_pass':True}],'timbre_consistency_pass':True,'audible_performance_review':{'audio_observed':True,'pass':True}}]}
  def invoke(self,data,path):
    path.write_text(json.dumps(data)); return subprocess.run([sys.executable,str(SCRIPT),str(path)],capture_output=True,text=True)
  def test_valid(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d); self.assertEqual(self.invoke(self.fixture(root),root/'r.json').returncode,0)
  def test_rejects_provider_mode_mismatch(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d); data=self.fixture(root); data['episode_masters'][0]['generation_mode']='continuous_master'
      self.assertEqual(self.invoke(data,root/'r.json').returncode,2)
  def test_rejects_isolated_per_sentence_blocks(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d); data=self.fixture(root); master=data['episode_masters'][0]
      master['performance_plan'].append(master['performance_plan'][0] | {'dia_id':'D2'})
      master['slices'].append(master['slices'][0] | {'dia_id':'D2'})
      master['generation_blocks']=[master['generation_blocks'][0] | {'single_line_scene':False}, master['generation_blocks'][0] | {'block_id':'B2','request_id':'job2','dia_ids':['D2'],'single_line_scene':False}]
      self.assertEqual(self.invoke(data,root/'r.json').returncode,2)
  def test_rejects_inaudible_winner(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d); data=self.fixture(root); data['cast_locks'][0]['review']['audio_observed']=False
      self.assertEqual(self.invoke(data,root/'r.json').returncode,2)
  def test_rejects_context_mismatch(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d); data=self.fixture(root); data['cast_locks'][0]['candidates'][1]['scene_sha256']='other'
      self.assertEqual(self.invoke(data,root/'r.json').returncode,2)

if __name__=='__main__': unittest.main()
