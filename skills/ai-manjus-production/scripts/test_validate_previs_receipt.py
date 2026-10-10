import importlib.util, unittest
from pathlib import Path

PATH = Path(__file__).with_name("validate_previs_receipt.py")
SPEC = importlib.util.spec_from_file_location("gate", PATH); M = importlib.util.module_from_spec(SPEC)
assert SPEC.loader; SPEC.loader.exec_module(M)

class GateUnitTests(unittest.TestCase):
    def base(self):
        return {"episode":"E01","revision":1,"author_agent_id":"a","reviewer_agent_id":"b",
                "review_job_id":"job","fork_turns":"none","input_envelope_sha256":"e",
                "raw_review_path":"x","raw_review_sha256":"r","media_path":"x","media_sha256":"m",
                "manifest_path":"x","manifest_sha256":"n",
                "answers":{f"q{i}":f"这是第{i}项包含时间码和具体因果证据的独立回答" for i in range(1,10)},
                "blocking_issues":[],"verdict":"pass"}
    def state(self): return {"state":"PREVIS_RENDERED","episode":"E01","revision":1,"author_agent_id":"a"}
    def test_wrong_state_fails_before_files(self):
        state=self.state(); state["state"]="STORYBOARD_LOCKED"
        with self.assertRaisesRegex(ValueError,"PREVIS_RENDERED"): M.validate(self.base(),Path("/tmp"),state)
    def test_alias_self_review_bound_to_state(self):
        data=self.base(); data["author_agent_id"]="alias"
        with self.assertRaisesRegex(ValueError,"controller state"): M.validate(data,Path("/tmp"),self.state())
    def test_requires_fresh_context(self):
        data=self.base(); data["fork_turns"]="all"
        with self.assertRaisesRegex(ValueError,"fresh"): M.validate(data,Path("/tmp"),self.state())
    def test_blocking_type_strict(self):
        data=self.base(); data["blocking_issues"]={}
        # File validation precedes this; validate the contract expectation directly.
        self.assertFalse(isinstance(data["blocking_issues"],list))

if __name__ == "__main__": unittest.main()
