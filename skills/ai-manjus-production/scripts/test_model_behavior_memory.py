#!/usr/bin/env python3
import unittest

from model_behavior_lib import decision_for, load_records, match_records, trigger_matches


class BehaviorMemoryTests(unittest.TestCase):
    def test_urgent_ellipsis(self):
        rows=match_records(load_records(),{"scene_emotion":"urgent","punctuation":["……"]},"Qwen3-TTS","12Hz-1.7B-CustomVoice","audio")
        self.assertEqual([r["id"] for r in rows],["MB-001"])
        self.assertEqual(decision_for(rows[0]),"AUTO_FIX")

    def test_offscreen_reply_requires_source_anchor(self):
        context={"voice_route":"system_or_unanchored_offscreen","addresses_visible_character":True}
        rows=match_records(load_records(),context,"story-audio-compiler","v1","story")
        self.assertEqual([r["id"] for r in rows],["MB-003"])

    def test_phone_with_anchor_does_not_match_unanchored(self):
        context={"voice_route":"post_audio_phone","addresses_visible_character":True,"source_anchor_verified":True}
        rows=match_records(load_records(),context,"story-audio-compiler","v1","story")
        self.assertEqual(rows,[])

    def test_candidate_requires_micro_test(self):
        rows=match_records(load_records(),{"emotion":"urgent","forbid_leading_nonlexical":False},"Qwen3-TTS","12Hz-1.7B-CustomVoice","audio")
        self.assertEqual(rows[0]["id"],"MB-CAND-006")
        self.assertEqual(decision_for(rows[0]),"MICRO_TEST")

    def test_trigger_nested_fields(self):
        self.assertTrue(trigger_matches({"route.kind":"phone"},{"route":{"kind":"phone"}}))


if __name__ == "__main__": unittest.main()
