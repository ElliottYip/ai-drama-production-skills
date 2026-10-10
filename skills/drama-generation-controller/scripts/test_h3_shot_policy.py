import unittest

from h3_shot_policy import prop_state_sentence, route_failure, select_control_mode, validate_action_contract


class H3ShotPolicyTest(unittest.TestCase):
    def test_same_support_state_compiles_as_remains(self):
        sentence = prop_state_sentence({
            "active_prop": "inkstone",
            "prop_motion_expected": "none",
            "initial_prop_state": "supported_inside_tray",
            "final_prop_state": "supported_inside_tray",
        })
        self.assertEqual(sentence, "The inkstone remains supported_inside_tray throughout.")

    def test_real_state_transition_compiles_as_change(self):
        sentence = prop_state_sentence({
            "active_prop": "receipt",
            "prop_motion_expected": "once",
            "initial_prop_state": "supported_on_table",
            "final_prop_state": "supported_in_tray",
        })
        self.assertEqual(sentence, "The receipt changes once from supported_on_table to supported_in_tray.")

    def test_hard_fixed_camera_selects_first_last(self):
        result = select_control_mode({
            "fixed_camera_required": True,
            "action_contract": {
                "initial_prop_state": "supported_inside_tray",
                "initial_hand_contact": False,
                "active_hand_count": 0,
                "final_prop_state": "supported_inside_tray",
            },
        })
        self.assertEqual(result["mode"], "first_last")
        self.assertTrue(result["last_frame_required"])

    def test_camera_failure_routes_to_conditioning_repair(self):
        result = route_failure({
            "technical_pass": True,
            "fixed_camera_pass": False,
            "prop_lock_pass": True,
            "action_pass": True,
            "admitted": False,
        })
        self.assertEqual(result["route"], "camera_conditioning_repair")
        self.assertFalse(result["same_request_seed_retry_allowed"])
        self.assertEqual(result["next_state"], "repairing")

    def test_action_failure_routes_to_input_contract_repair(self):
        result = route_failure({
            "technical_pass": True,
            "fixed_camera_pass": True,
            "prop_lock_pass": True,
            "action_pass": False,
            "admitted": False,
        })
        self.assertEqual(result["route"], "input_contract_repair")
        self.assertFalse(result["same_request_seed_retry_allowed"])

    def test_reviewer_failure_retries_qc_not_generation(self):
        result = route_failure({
            "decision": {"technical_pass": True, "fixed_camera_pass": True},
            "qc_status": "review_failed",
            "reasons": ["reviewer_invalid_json"],
            "admitted": False,
        })
        self.assertEqual(result["route"], "qc_retry")
        self.assertEqual(result["next_state"], "quarantine_qc")
        self.assertFalse(result["generation_retry_consumed"])

    def test_rejects_same_state_moves_once_contract(self):
        errors = validate_action_contract({
            "action_subject_type": "prop",
            "active_prop": "inkstone",
            "prop_motion_expected": "once",
            "initial_prop_state": "supported_inside_tray",
            "final_prop_state": "supported_inside_tray",
        })
        self.assertIn("PROP_MOVES_ONCE_WITHOUT_OBSERVABLE_CHANGE", {e["code"] for e in errors})

    def test_accepts_concrete_performer_reaction_with_static_prop(self):
        errors = validate_action_contract({
            "action_subject_type": "performer",
            "active_performer": "Lu Chen",
            "performer_action": "single_small_head_nod",
            "active_prop": "inkstone",
            "prop_motion_expected": "none",
            "initial_prop_state": "supported_inside_tray",
            "final_prop_state": "supported_inside_tray",
        }, ["Lu Chen", "Han Lan"])
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
