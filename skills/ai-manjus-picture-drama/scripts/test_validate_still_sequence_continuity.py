#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


PATH = Path(__file__).with_name("validate_still_sequence_continuity.py")
SPEC = importlib.util.spec_from_file_location("still_validator", PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


def image(image_id: str) -> dict:
    return {key: (["x"] if key in {"character_ids", "source_asset_ids", "negative_constraints"} else {"x": "y"} if key in {"prop_state", "screen_positions"} else "x") for key in MODULE.IMAGE_FIELDS} | {"image_id": image_id}


class StillValidatorTests(unittest.TestCase):
    def test_valid_pair(self):
        handoff = {key: ["x"] for key in MODULE.HANDOFF_FIELDS} | {
            "from_image": "I01", "to_image": "I02", "continuity_mode": "travel_bridge"
        }
        result = MODULE.validate({"images": [image("I01"), image("I02")], "handoffs": [handoff]})
        self.assertTrue(result["ok"], result)

    def test_missing_handoff_fails(self):
        result = MODULE.validate({"images": [image("I01"), image("I02")], "handoffs": []})
        self.assertFalse(result["ok"])

    def test_wrong_pair_fails(self):
        handoff = {key: ["x"] for key in MODULE.HANDOFF_FIELDS} | {
            "from_image": "I02", "to_image": "I01", "continuity_mode": "reaction_cut"
        }
        result = MODULE.validate({"images": [image("I01"), image("I02")], "handoffs": [handoff]})
        self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
