#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("validate_skill_family.py")
SPEC = importlib.util.spec_from_file_location("validate_skill_family", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class SkillFamilyValidatorTests(unittest.TestCase):
    def test_empty_root_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = MODULE.validate(Path(tmp))
            self.assertFalse(result["ok"])
            self.assertTrue(result["errors"])

    def test_required_tokens_are_stable(self):
        self.assertIn("ai-manjus-production-lite", MODULE.REQUIRED)
        self.assertIn("actual tail frame", MODULE.REQUIRED["ai-manjus-production-human-gates"])
        self.assertIn("H3 is not applicable", MODULE.REQUIRED["ai-manjus-picture-drama"])

    def test_import_regex_extracts_contract_path(self):
        text = "- `references/director-previs-workflow.md` (asset fields)"
        self.assertEqual(MODULE.IMPORT_RE.findall(text), ["references/director-previs-workflow.md"])


if __name__ == "__main__":
    unittest.main()
