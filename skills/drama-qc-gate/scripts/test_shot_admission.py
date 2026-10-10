import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parent / "shot_admission.py"


class ShotAdmissionTest(unittest.TestCase):
    def run_gate(self, visual, technical_overrides=None):
        payload={
            "thresholds":{"max_background_translation_px":6,"max_scale_change_percent":1,"max_rotation_deg":0.5,"max_low_motion_frames":11,"max_exact_duplicate_frames":2},
            "technical_qc":{"decodable":True,"duration_ok":True,"sha256_bound":True,"max_background_translation_px":1,"max_scale_change_percent":0.1,"max_rotation_deg":0.1,"internal_cut_count":0,"longest_low_motion_frames":2,"exact_duplicate_run_frames":0,"push_return":False},
            "visual_qc":visual,
        }
        payload["technical_qc"].update(technical_overrides or {})
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/"in.json").write_text(json.dumps(payload))
            result=subprocess.run(["python3",str(SCRIPT),str(root/"in.json"),"--output",str(root/"out.json")])
            return result.returncode,json.loads((root/"out.json").read_text())

    def test_reviewer_failure_stays_in_quarantine_without_generation_reject(self):
        code,receipt=self.run_gate({"review_status":"failed","failure_code":"reviewer_http_524"})
        self.assertEqual(code,3)
        self.assertEqual(receipt["decision"]["next_state"],"quarantine_qc")
        self.assertIsNone(receipt["decision"]["prop_lock_pass"])
        self.assertIsNone(receipt["decision"]["action_pass"])

    def test_complete_good_review_is_admitted(self):
        code,receipt=self.run_gate({"review_status":"complete","prop_identity_stable":True,"prop_count_stable":True,"extra_person_hand_or_object":False,"action_occurs_once":True,"final_support_correct":True})
        self.assertEqual(code,0)
        self.assertTrue(receipt["admitted"])

    def test_natural_low_motion_performance_can_be_admitted(self):
        code,receipt=self.run_gate({
            "review_status":"complete","prop_identity_stable":True,"prop_count_stable":True,
            "extra_person_hand_or_object":False,"action_occurs_once":True,"final_support_correct":True,
            "performance_hold_natural":True,"natural_micro_motion":True,
            "motion_continuity_before_after":True,
        },{"longest_low_motion_frames":14})
        self.assertEqual(code,0)
        self.assertTrue(receipt["decision"]["fixed_camera_pass"])
        self.assertTrue(receipt["admitted"])

    def test_low_motion_without_semantic_review_stays_in_quarantine(self):
        code,receipt=self.run_gate({
            "review_status":"complete","prop_identity_stable":True,"prop_count_stable":True,
            "extra_person_hand_or_object":False,"action_occurs_once":True,"final_support_correct":True,
        },{"longest_low_motion_frames":14})
        self.assertEqual(code,3)
        self.assertEqual(receipt["decision"]["next_state"],"quarantine_qc")
        self.assertIsNone(receipt["decision"]["fixed_camera_pass"])

    def test_low_motion_followed_by_discontinuity_is_rejected(self):
        code,receipt=self.run_gate({
            "review_status":"complete","prop_identity_stable":True,"prop_count_stable":True,
            "extra_person_hand_or_object":False,"action_occurs_once":True,"final_support_correct":True,
            "performance_hold_natural":True,"natural_micro_motion":True,
            "motion_continuity_before_after":True,
        },{"longest_low_motion_frames":14,"low_motion_followed_by_discontinuity":True})
        self.assertEqual(code,2)
        self.assertFalse(receipt["decision"]["fixed_camera_pass"])
        self.assertFalse(receipt["admitted"])

    def test_exact_duplicate_run_is_rejected(self):
        code,receipt=self.run_gate({
            "review_status":"complete","prop_identity_stable":True,"prop_count_stable":True,
            "extra_person_hand_or_object":False,"action_occurs_once":True,"final_support_correct":True,
        },{"exact_duplicate_run_frames":3})
        self.assertEqual(code,2)
        self.assertFalse(receipt["decision"]["fixed_camera_pass"])


if __name__=="__main__": unittest.main()
