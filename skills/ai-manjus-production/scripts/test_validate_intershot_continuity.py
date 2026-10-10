import importlib.util
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("validate_intershot_continuity.py")
SPEC = importlib.util.spec_from_file_location("validate_intershot_continuity", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(MODULE)


def snapshot():
    return {
        "location_zone": "古董店柜台外侧",
        "characters": {"LEAD": "门内一步，面向柜台", "OWNER": "柜台内，面向瓷瓶"},
        "props": {"CART": "已停在柜台右端，双手已松开", "VASE": "柜台中央，未移动"},
        "action_phase": "推车放置动作已经完成",
        "screen_direction": "主角面向画面右侧",
        "camera_state": "门口方向中景",
    }


def contract(link_type="cut"):
    state = snapshot()
    phrases = {
        "inherited_state": "主角仍在门内一步，推车已经停在柜台右端且双手已经松开，老板仍在柜台内，瓷瓶仍在柜台中央",
        "camera_continuity": "镜头保持在轴线同侧，主角继续面向画面右侧，门口背景留在身后",
        "endpoint": "结束时主角看向瓷瓶，推车仍停在原处，所有人短暂停住",
    }
    next_action = "主角只抬眼注意争执双方，不再接触推车"
    bridge_beats = ["争执声持续", "主角视线从推车转向瓷瓶"]
    forbidden_restarts = ["不得重新抬起推车", "不得再次把推车放上柜台", "老板不得无过程换到柜台外"]
    prompt = "。".join([phrases["inherited_state"], "推车放置动作已经完成", next_action, *bridge_beats, phrases["camera_continuity"], *forbidden_restarts, phrases["endpoint"], "写实电影长镜头，保持身份服装光线与空间比例；画面没有字幕文字标志音乐或剪切，人物只完成规定动作并在终点保持静止"])
    return {
        "shots": [
            {"shot_id": "S1", "end_snapshot": deepcopy(state)},
            {"shot_id": "S2", "start_snapshot": deepcopy(state), "continuity_prompt_evidence": phrases, "compiled_video_prompt": prompt},
        ],
        "handoffs": [{
            "from_shot_id": "S1", "to_shot_id": "S2", "link_type": link_type,
            "previous_end_snapshot": deepcopy(state), "current_start_snapshot": deepcopy(state),
            "carry_forward": ["location_zone", "characters.LEAD", "characters.OWNER", "props.CART", "props.VASE", "action_phase", "screen_direction"],
            "next_action_only": next_action, "forbidden_restarts": forbidden_restarts,
            "bridge_beats": bridge_beats, "serial_dependency": link_type == "continuous_extension",
        }],
    }


class ContinuityTests(unittest.TestCase):
    def test_cut_passes(self):
        self.assertTrue(MODULE.validate(contract(), "plan")["ok"])

    def test_prop_regression_fails(self):
        data = contract()
        data["shots"][1]["start_snapshot"]["props"]["CART"] = "主角重新拿在手里"
        data["handoffs"][0]["current_start_snapshot"] = deepcopy(data["shots"][1]["start_snapshot"])
        with self.assertRaisesRegex(ValueError, "inherited state mismatch"):
            MODULE.validate(data, "plan")

    def test_prompt_omission_fails(self):
        data = contract()
        data["shots"][1]["compiled_video_prompt"] = data["shots"][1]["compiled_video_prompt"].replace("不得重新抬起推车", "")
        with self.assertRaisesRegex(ValueError, "prompt omits"):
            MODULE.validate(data, "plan")

    def test_extension_requires_verified_tail_frame_at_submit(self):
        data = contract("continuous_extension")
        with self.assertRaisesRegex(ValueError, "missing tail_frame_receipt"):
            MODULE.validate(data, "submit")
        with tempfile.TemporaryDirectory() as td:
            tail, video = Path(td) / "tail.png", Path(td) / "source.mp4"
            tail.write_bytes(b"tail-frame"); video.write_bytes(b"source-video")
            tail_hash, video_hash = MODULE.sha256(tail), MODULE.sha256(video)
            data["handoffs"][0]["tail_frame_receipt"] = {
                "tail_frame_path": str(tail), "tail_frame_sha256": tail_hash,
                "source_video_path": str(video), "source_video_sha256": video_hash,
                "source_timestamp": 4.96, "pixel_qc_passed": True, "provider_input_sha256": tail_hash,
            }
            data["shots"][1]["approved_first_frame_sha256"] = tail_hash
            self.assertTrue(MODULE.validate(data, "submit")["ok"])


if __name__ == "__main__":
    unittest.main()
