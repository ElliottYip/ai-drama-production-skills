import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("route_shot.py")
SPEC = importlib.util.spec_from_file_location("route_shot", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


def base_contract():
    return {
        "shot_id": "E01-S03",
        "story_purpose": "accept task",
        "viewer_learns": "he will go",
        "start_state": "mouth closed",
        "single_beat": "speaks once",
        "end_state": "mouth closed",
        "voice_type": "visible_dialogue",
        "speaker_visible": True,
        "exact_words_required": True,
        "voice_consistency_required": True,
        "video_duration": 5.0,
        "speech_end": 3.4,
        "tail_silence": 0.5,
        "editorial_tail": 0.8,
        "cut_safe_point": 3.9,
        "approved_first_frame": "IMG-E01-S03-v01",
        "reference_image_ids": [],
        "identity_lock_required": True,
        "composition_lock_required": True,
        "dialogue_ids": ["DIA-E01-003"],
    }


class RouteShotTests(unittest.TestCase):
    def test_visible_exact_dialogue_requires_audio(self):
        with self.assertRaisesRegex(ValueError, "requires validated reference audio"):
            MODULE.route(base_contract())

    def test_visible_reference_audio_routes_to_first_frame_audio(self):
        with tempfile.NamedTemporaryFile(suffix=".wav") as handle:
            contract = base_contract()
            contract["reference_audio_file"] = handle.name
            result = MODULE.route(contract)
        self.assertEqual(result["audio_route"], "reference_audio")
        self.assertEqual(result["video_mode"], "first_frame_audio")

    def test_narration_routes_to_post_audio(self):
        with tempfile.NamedTemporaryFile(suffix=".wav") as handle:
            contract = base_contract()
            contract.update({
                "voice_type": "narration",
                "speaker_visible": False,
                "reference_audio_file": handle.name,
            })
            result = MODULE.route(contract)
        self.assertEqual(result["audio_route"], "post_audio")
        self.assertEqual(result["video_mode"], "first_frame_visual")

    def test_rejects_truncated_speech(self):
        with tempfile.NamedTemporaryFile(suffix=".wav") as handle:
            contract = base_contract()
            contract["reference_audio_file"] = handle.name
            contract["video_duration"] = 4.0
            with self.assertRaisesRegex(ValueError, "shorter than required"):
                MODULE.route(contract)


if __name__ == "__main__":
    unittest.main()
