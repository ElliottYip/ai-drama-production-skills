#!/usr/bin/env python3
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT=Path(__file__).with_name("validate_voice_source_anchors.py")

class VoiceAnchorTests(unittest.TestCase):
    def run_payload(self,payload):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"timeline.json";path.write_text(json.dumps(payload))
            return subprocess.run(["python3",str(SCRIPT),str(path)],capture_output=True,text=True)

    def test_unanchored_offscreen_reply_fails(self):
        cp=self.run_payload({"dialogues":[{"dia_id":"DIA-1","route":"post_audio_phone","addresses_visible_character":True}]})
        self.assertEqual(cp.returncode,2)

    def test_phone_anchor_passes(self):
        cp=self.run_payload({"dialogues":[{"dia_id":"DIA-1","route":"post_audio_phone","addresses_visible_character":True,"source_anchor":{"type":"phone","first_visible_at":1.0,"audible_cue_at":1.1,"dialogue_at":1.4,"processing_profile":"SRC-PHONE-SPEAKER-v01","persists_through_dialogue":True}}]})
        self.assertEqual(cp.returncode,0,cp.stdout+cp.stderr)

    def test_late_anchor_fails(self):
        cp=self.run_payload({"dialogues":[{"dia_id":"DIA-1","route":"post_audio_phone","addresses_visible_character":True,"source_anchor":{"type":"phone","first_visible_at":2.0,"audible_cue_at":1.1,"dialogue_at":1.4,"processing_profile":"SRC-PHONE-SPEAKER-v01","persists_through_dialogue":True}}]})
        self.assertEqual(cp.returncode,2)

if __name__=="__main__": unittest.main()
