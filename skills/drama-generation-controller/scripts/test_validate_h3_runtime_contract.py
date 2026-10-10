import json
import subprocess
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parent / "validate_h3_runtime_contract.py"


class Fl2vaRuntimeContractTest(unittest.TestCase):
    def run_validator(self, timeline):
        payload = {
            "router_sha256": "r",
            "workflow_sha256": "w",
            "conditioning_node_sha256": "c",
            "contract_sha256": "contract",
            "submission_gate": {"schema": "shot-submission-contract-v3", "submit_allowed": True, "contract_sha256": "contract"},
            "shot_control": {
                "mode": "first_last",
                "fixed_camera_required": True,
                "first_frame_exists": True,
                "last_frame_exists": True,
                "action_contract": {
                    "initial_prop_state": "supported_inside_tray",
                    "initial_hand_contact": False,
                    "active_hand_count": 0,
                    "final_prop_state": "supported_inside_tray",
                },
            },
            "fl2va_timeline": timeline,
        }
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            output_path = Path(directory) / "output.json"
            input_path.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run(
                ["python3", str(SCRIPT), str(input_path), "--output", str(output_path)],
                capture_output=True,
                text=True,
            )
            return result.returncode, json.loads(output_path.read_text())

    def test_accepts_inclusive_delivery_mapping_from_model_tail(self):
        code, receipt = self.run_validator({
            "model_conditioned_tail_frame": 157,
            "delivery_resample_source_last_frame": 157,
            "delivery_resample_target_length": 144,
            "delivered_last_frame": 143,
            "endpoint_inclusive": True,
        })
        self.assertEqual(code, 0)
        self.assertTrue(receipt["submit_allowed"])

    def test_rejects_mapping_that_discards_the_conditioned_tail(self):
        code, receipt = self.run_validator({
            "model_conditioned_tail_frame": 157,
            "delivery_resample_source_last_frame": 143,
            "delivery_resample_target_length": 144,
            "delivered_last_frame": 143,
            "endpoint_inclusive": True,
        })
        self.assertEqual(code, 2)
        self.assertFalse(receipt["submit_allowed"])

    def test_rejects_legacy_raw_index_equality_without_delivery_mapping(self):
        code, receipt = self.run_validator({
            "conditioned_tail_frame": 143,
            "delivered_last_frame": 143,
        })
        self.assertEqual(code, 2)
        self.assertFalse(receipt["submit_allowed"])

    def test_rejects_fixed_camera_contract_without_first_last_mode(self):
        payload = {
            "router_sha256": "r",
            "workflow_sha256": "w",
            "conditioning_node_sha256": "c",
            "contract_sha256": "contract",
            "submission_gate": {"schema": "shot-submission-contract-v3", "submit_allowed": True, "contract_sha256": "contract"},
            "shot_control": {
                "mode": "first_frame",
                "fixed_camera_required": True,
                "first_frame_exists": True,
                "last_frame_exists": False,
                "action_contract": {
                    "initial_prop_state": "supported_inside_tray",
                    "initial_hand_contact": False,
                    "active_hand_count": 0,
                    "final_prop_state": "supported_inside_tray",
                },
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            input_path = Path(directory) / "input.json"
            output_path = Path(directory) / "output.json"
            input_path.write_text(json.dumps(payload), encoding="utf-8")
            result = subprocess.run(
                ["python3", str(SCRIPT), str(input_path), "--output", str(output_path)],
                capture_output=True,
                text=True,
            )
            receipt = json.loads(output_path.read_text())

        self.assertEqual(result.returncode, 2)
        self.assertIn("FIRST_LAST_CONTROL_REQUIRED", {e["code"] for e in receipt["errors"]})

    def test_rejects_stale_v1_submission_receipt(self):
        payload = {
            "router_sha256": "r", "workflow_sha256": "w", "conditioning_node_sha256": "c",
            "contract_sha256": "contract",
            "submission_gate": {"schema": "shot-submission-contract-v1", "submit_allowed": True, "contract_sha256": "contract"},
            "shot_control": {"mode": "first_frame", "fixed_camera_required": False, "first_frame_exists": True,
                "action_contract": {"initial_prop_state": "supported", "initial_hand_contact": False, "active_hand_count": 0, "final_prop_state": "supported"}}
        }
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/"in.json").write_text(json.dumps(payload))
            result=subprocess.run(["python3",str(SCRIPT),str(root/"in.json"),"--output",str(root/"out.json")])
            receipt=json.loads((root/"out.json").read_text())
        self.assertEqual(result.returncode,2)
        self.assertIn("STALE_SUBMISSION_GATE_SCHEMA",{e["code"] for e in receipt["errors"]})


if __name__ == "__main__":
    unittest.main()
