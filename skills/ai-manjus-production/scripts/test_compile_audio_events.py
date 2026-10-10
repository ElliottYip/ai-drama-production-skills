#!/usr/bin/env python3
import json,subprocess,tempfile,unittest
from pathlib import Path
SCRIPT=Path(__file__).with_name("compile_audio_events.py")
class AudioEventTests(unittest.TestCase):
 def run_payload(self,p):
  with tempfile.TemporaryDirectory() as td:
   x=Path(td)/"x.json";x.write_text(json.dumps(p));return subprocess.run(["python3",str(SCRIPT),str(x)],capture_output=True,text=True)
 def test_unanchored_source_fails(self):
  self.assertEqual(self.run_payload({"events":[{"event_id":"D","kind":"source_voice","route":"auto"}]}).returncode,2)
 def test_phone_compiles(self):
  cp=self.run_payload({"events":[{"event_id":"D","kind":"source_voice","route":"auto","source_profile":"SRC-PHONE-SPEAKER-v01","source_anchor":{"type":"phone"},"timeline":{"in":1,"out":2},"validation":{"speech_policy":"registered_dialogue_only","continuity_policy":"continuous"}}]})
  self.assertEqual(cp.returncode,0,cp.stdout)
  self.assertEqual(json.loads(cp.stdout)["events"][0]["route"],"source_processed_voice")
 def test_foley_waits_for_video(self):
  cp=self.run_payload({"events":[{"event_id":"F","kind":"synchronized_foley","route":"auto","timeline":{"in":1,"out":2},"validation":{"speech_policy":"no_speech","continuity_policy":"frame_aligned"}}]})
  self.assertEqual(json.loads(cp.stdout)["events"][0]["state"],"blocked_until_video_exists")
 def test_sfx_waits_for_service(self):
  event={"event_id":"A","kind":"ambience","route":"auto","timeline":{"in":0,"out":4},"validation":{"speech_policy":"no_speech","continuity_policy":"episode_continuous"}}
  data=json.loads(self.run_payload({"events":[event]}).stdout)
  self.assertTrue(data["approved"]);self.assertFalse(data["ready_for_generation"])
  self.assertEqual(data["events"][0]["state"],"blocked_until_service_ready")
 def test_sfx_ready_when_capability_declared(self):
  event={"event_id":"A","kind":"ambience","route":"auto","timeline":{"in":0,"out":4},"validation":{"speech_policy":"no_speech","continuity_policy":"episode_continuous"}}
  data=json.loads(self.run_payload({"service_capabilities":["stable_audio_sfx"],"events":[event]}).stdout)
  self.assertTrue(data["ready_for_generation"])
 def test_missing_contract_fails(self):
  self.assertEqual(self.run_payload({"events":[{"event_id":"X","kind":"dialogue"}]}).returncode,2)
if __name__=="__main__":unittest.main()
