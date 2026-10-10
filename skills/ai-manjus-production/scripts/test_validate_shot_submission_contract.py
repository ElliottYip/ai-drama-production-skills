import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parent / "validate_shot_submission_contract.py"


class ShotSubmissionContractTest(unittest.TestCase):
    def run_validator(self, observed=None, observation_sha=None, contract_sha=None):
        image_bytes = b"independent-first-frame-pixels"
        actual_sha = hashlib.sha256(image_bytes).hexdigest()
        contract = {
            "present_cast": ["Han Lan"],
            "visible_props": ["inkstone"],
            "location": "old-store close-up",
            "conditioned_entities": ["Han Lan", "inkstone", "old-store close-up"],
            "first_frame_sha256": contract_sha if contract_sha is not None else actual_sha,
            "action_contract": {
                "action_subject_type": "prop",
                "active_prop": "inkstone",
                "prop_motion_expected": "once",
                "initial_prop_state": "supported_by_two_gloved_hands",
                "initial_hand_contact": True,
                "active_hand_count": 2,
                "final_prop_state": "supported_by_two_gloved_hands",
                "action": "inspect_once",
                "initial_prop_orientation": "front",
                "final_prop_orientation": "side_light",
            },
        }
        if observed is None:
            observed = {
                "active_prop": "inkstone",
                "initial_prop_state": "supported_by_two_gloved_hands",
                "initial_hand_contact": True,
                "active_hand_count": 2,
            }
        observation = {
            "image_sha256": observation_sha if observation_sha is not None else actual_sha,
            "observed": observed,
        }
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            contract_path = root / "contract.json"
            observation_path = root / "observation.json"
            image_path = root / "first-frame.png"
            output_path = root / "receipt.json"
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            observation_path.write_text(json.dumps(observation), encoding="utf-8")
            image_path.write_bytes(image_bytes)
            result = subprocess.run(
                [
                    "python3", str(SCRIPT), str(contract_path),
                    "--first-frame-observation", str(observation_path),
                    "--first-frame-image", str(image_path),
                    "--output", str(output_path),
                ],
                capture_output=True,
                text=True,
            )
            return result.returncode, json.loads(output_path.read_text())

    def test_accepts_hash_bound_independent_observation(self):
        code, receipt = self.run_validator()
        self.assertEqual(code, 0)
        self.assertTrue(receipt["submit_allowed"])
        self.assertTrue(receipt["checks"]["first_frame_observation_hash_bound"])

    def test_rejects_observation_with_wrong_image_hash(self):
        code, receipt = self.run_validator(observation_sha="wrong")
        self.assertEqual(code, 2)
        self.assertIn("FIRST_FRAME_HASH_MISMATCH", {e["code"] for e in receipt["errors"]})

    def test_rejects_observed_hand_count_mismatch(self):
        observed = {
            "active_prop": "inkstone",
            "initial_prop_state": "supported_by_two_gloved_hands",
            "initial_hand_contact": True,
            "active_hand_count": 1,
        }
        code, receipt = self.run_validator(observed=observed)
        self.assertEqual(code, 2)
        self.assertIn("FIRST_FRAME_ACTION_MISMATCH", {e["code"] for e in receipt["errors"]})

    def test_rejects_contract_without_independent_observation(self):
        contract = {
            "present_cast": ["Han Lan"],
            "visible_props": ["inkstone"],
            "location": "old-store close-up",
            "conditioned_entities": ["Han Lan", "inkstone", "old-store close-up"],
            "action_contract": {
                "action_subject_type": "prop",
                "active_prop": "inkstone",
                "prop_motion_expected": "once",
                "initial_prop_state": "supported_by_two_gloved_hands",
                "initial_hand_contact": True,
                "active_hand_count": 2,
                "final_prop_state": "supported_by_two_gloved_hands",
                "action": "inspect_once",
                "initial_prop_orientation": "front",
                "final_prop_orientation": "side_light",
            },
            "first_frame_state": {
                "active_prop": "inkstone",
                "initial_prop_state": "supported_by_two_gloved_hands",
                "initial_hand_contact": True,
                "active_hand_count": 2,
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            contract_path = Path(directory) / "contract.json"
            output_path = Path(directory) / "receipt.json"
            contract_path.write_text(json.dumps(contract), encoding="utf-8")
            result = subprocess.run(
                ["python3", str(SCRIPT), str(contract_path), "--output", str(output_path)],
                capture_output=True,
                text=True,
            )
            receipt = json.loads(output_path.read_text())
        self.assertEqual(result.returncode, 2)
        self.assertIn("MISSING_FIRST_FRAME_OBSERVATION", {e["code"] for e in receipt["errors"]})

    def test_rejects_same_state_moves_once_without_orientation_change(self):
        code, receipt = self.run_validator()
        self.assertEqual(code, 0)
        self.assertEqual(receipt["schema"], "shot-submission-contract-v3")

        image_bytes = b"independent-first-frame-pixels"
        actual_sha = hashlib.sha256(image_bytes).hexdigest()
        contract = {
            "present_cast": ["Lu Chen"], "visible_props": ["inkstone"], "location": "store",
            "conditioned_entities": ["Lu Chen", "inkstone", "store"], "first_frame_sha256": actual_sha,
            "action_contract": {
                "action_subject_type": "prop", "active_prop": "inkstone", "prop_motion_expected": "once",
                "initial_prop_state": "supported_inside_tray", "initial_hand_contact": False,
                "active_hand_count": 0, "final_prop_state": "supported_inside_tray", "action": "move_once"
            }
        }
        observation = {"image_sha256": actual_sha, "observed": {
            "active_prop": "inkstone", "initial_prop_state": "supported_inside_tray",
            "initial_hand_contact": False, "active_hand_count": 0
        }}
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/"c.json").write_text(json.dumps(contract)); (root/"o.json").write_text(json.dumps(observation)); (root/"f.png").write_bytes(image_bytes)
            result=subprocess.run(["python3",str(SCRIPT),str(root/"c.json"),"--first-frame-observation",str(root/"o.json"),"--first-frame-image",str(root/"f.png"),"--output",str(root/"r.json")])
            receipt=json.loads((root/"r.json").read_text())
        self.assertEqual(result.returncode,2)
        self.assertIn("PROP_MOVES_ONCE_WITHOUT_OBSERVABLE_CHANGE",{e["code"] for e in receipt["errors"]})

    def test_accepts_concrete_performer_action_with_static_prop(self):
        image_bytes=b"performer-frame"; actual_sha=hashlib.sha256(image_bytes).hexdigest()
        contract={
            "present_cast":["Lu Chen"],"visible_props":["inkstone"],"location":"store",
            "conditioned_entities":["Lu Chen","inkstone","store"],"first_frame_sha256":actual_sha,
            "action_contract":{
                "action_subject_type":"performer","active_performer":"Lu Chen","performer_action":"single_small_head_nod",
                "active_prop":"inkstone","prop_motion_expected":"none","initial_prop_state":"supported_inside_tray",
                "initial_hand_contact":False,"active_hand_count":0,"final_prop_state":"supported_inside_tray"
            }
        }
        observation={"image_sha256":actual_sha,"observed":{"active_prop":"inkstone","initial_prop_state":"supported_inside_tray","initial_hand_contact":False,"active_hand_count":0}}
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/"c.json").write_text(json.dumps(contract)); (root/"o.json").write_text(json.dumps(observation)); (root/"f.png").write_bytes(image_bytes)
            result=subprocess.run(["python3",str(SCRIPT),str(root/"c.json"),"--first-frame-observation",str(root/"o.json"),"--first-frame-image",str(root/"f.png"),"--output",str(root/"r.json")])
            receipt=json.loads((root/"r.json").read_text())
        self.assertEqual(result.returncode,0)
        self.assertTrue(receipt["submit_allowed"])


if __name__ == "__main__":
    unittest.main()
