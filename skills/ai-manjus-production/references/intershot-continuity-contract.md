# 跨镜连续性与尾帧续拍合同

相邻视频不是独立生成单元。先把每个镜头的尾态变成下一镜的物理前提，再编译 prompt。

## 1. Handoff 真相源

验证器接收一份整集 JSON，不接受单个 handoff 直接作为顶层。最小结构如下；`previous_end_snapshot` 与上一镜 `end_snapshot` 完全相同，`current_start_snapshot` 与下一镜 `start_snapshot` 完全相同：

```json
{
  "episode": "E01",
  "shots": [
    {
      "shot_id": "E01-S03",
      "end_snapshot": {
        "location_zone": "古董店柜台外侧",
        "characters": {"CHAR-LEAD": "门内一步，面向柜台", "CHAR-OWNER": "柜台内，面向瓷瓶"},
        "props": {"PROP-CART": "已停在柜台右端，双手已松开", "PROP-VASE": "柜台中央，未移动"},
        "action_phase": "推车放置动作已经完成",
        "screen_direction": "主角面向画面右侧",
        "camera_state": "门口方向中景"
      }
    },
    {
      "shot_id": "E01-S04",
      "start_snapshot": {
        "location_zone": "古董店柜台外侧",
        "characters": {"CHAR-LEAD": "门内一步，面向柜台", "CHAR-OWNER": "柜台内，面向瓷瓶"},
        "props": {"PROP-CART": "已停在柜台右端，双手已松开", "PROP-VASE": "柜台中央，未移动"},
        "action_phase": "推车放置动作已经完成",
        "screen_direction": "主角面向画面右侧",
        "camera_state": "门口方向中景"
      },
      "continuity_prompt_evidence": {
        "inherited_state": "主角仍在门内一步；推车已停在柜台右端且双手已经松开；老板仍在柜台内；瓷瓶仍在柜台中央",
        "camera_continuity": "镜头保持轴线同侧；主角继续面向画面右侧；门口背景留在身后",
        "endpoint": "结束时主角看向瓷瓶；推车仍在原处；所有人短暂停住"
      },
      "compiled_video_prompt": "这里必须是完整 provider prompt，并逐字包含 continuity_prompt_evidence 的每条可观察描述；不能只写保持连续。"
    }
  ],
  "handoffs": [
    {
      "from_shot_id": "E01-S03",
      "to_shot_id": "E01-S04",
      "link_type": "cut",
      "previous_end_snapshot": "复制 E01-S03.end_snapshot 的完整对象，不使用本字符串占位",
      "current_start_snapshot": "复制 E01-S04.start_snapshot 的完整对象，不使用本字符串占位",
      "carry_forward": ["location_zone", "characters.CHAR-LEAD", "characters.CHAR-OWNER", "props.PROP-CART", "props.PROP-VASE", "action_phase", "screen_direction"],
      "next_action_only": "主角只抬眼注意争执双方，不再接触推车",
      "forbidden_restarts": ["不得重新抬起推车", "不得再次把推车放上柜台", "老板不得无过程换到柜台外"],
      "bridge_beats": ["店内争执声继续", "主角视线从推车移向瓷瓶"],
      "rag_source_ids": ["CC-RS-SHAH-MAT:0001"],
      "serial_dependency": false
    }
  ]
}
```

上例为字段说明，字符串占位在真实 JSON 中必须替换为完整 snapshot 对象。避免双写漂移：`next_action_only`、`bridge_beats`、`forbidden_restarts` 只写在 handoff；`continuity_prompt_evidence` 只补充 `inherited_state`、`camera_continuity`、`endpoint`。`compiled_video_prompt` 必须逐字包含这两处真相源的所有可观察描述；验证器直接核对 prompt，不允许另写一个近义但不一致的副本。多镜头时，`shots` 按剪辑顺序排列，`handoffs` 必须恰好覆盖每一对相邻镜头。

项目模板位于 `assets/project-template/02_分镜与提示词/E##_跨镜连续性合同.json`。完成后依次运行：

```bash
python scripts/validate_intershot_continuity.py E##_跨镜连续性合同.json --stage plan
python scripts/validate_intershot_continuity.py E##_跨镜连续性合同.json --stage submit
```

`plan` 检查所有相邻镜头的状态与 prompt 证据；`submit` 额外检查 `continuous_extension` 的真实尾帧回执。第一镜不需要 handoff，之后每一对相邻镜头必须恰好有一个。

`continuous_extension` 在 `plan` 阶段只要求 `serial_dependency: true`；真实生成后再为对应 handoff 增加：

```json
"tail_frame_receipt": {
  "tail_frame_path": "/absolute/path/tail.png",
  "tail_frame_sha256": "...",
  "source_video_path": "/absolute/path/previous.mp4",
  "source_video_sha256": "...",
  "source_timestamp": 4.96,
  "pixel_qc_passed": true,
  "provider_input_sha256": "与 tail_frame_sha256 完全相同"
}
```

同时下一镜 shot 必须增加 `approved_first_frame_sha256`，且与 `tail_frame_sha256` 完全相同；此后才能运行 `--stage submit`。

`current_start_snapshot` 必须复制上一镜所有 `carry_forward` 的事实，不得换同义词掩盖不一致。允许切换景别和机位，但必须另写 `camera_change`，且新画面中的屏幕方向、视线和空间锚点仍可解释。

## 2. Prompt 编译

不要只写“保持上一镜连续”“人物站位不变”。把 handoff 编译成 provider 可观察的完整段落：

1. **既成状态**：地点、人物精确相对位置、身体朝向、视线、手部占用、关键物件位置/状态。
2. **动作阶段**：上一动作已完成、正在进行还是尚未开始。
3. **本镜唯一推进**：从当前阶段只做下一步，不回到动作起点。
4. **反应与桥接**：先听/看见什么，注意力如何转移，冲突如何接入。
5. **摄影连续性**：景别/机位变化、轴线、屏幕方向、背景锚点和镜头运动。
6. **显式禁止项**：针对本次 handoff 写 2–5 个可能的倒退、重复、瞬移或换位错误。
7. **准确终点**：为下一镜留下可见、静止、可验证的尾态。

这段可以详细，但只包含画面模型需要执行的物理事实；不写 `handoff`、`rag_source_ids`、审核理由或剧情摘要等内部元数据。RAG 只帮助设计 `bridge_beats`，不能取代项目资产、GEO 或上一镜真实尾态。

## 3. 普通切镜与长动作续段

### `cut` / `match_cut` / `bridge`

下一镜可使用批准的独立首帧，但它的像素观察必须与 `previous_end_snapshot` 的继承字段一致。人物或道具若换位，变化必须在上一镜尾部、下一镜开头或单独 bridge 中可见发生。

### `continuous_extension`

用于同一动作、同一表演或长镜头超过单次生成时长的情况：

1. 先生成并 QC 上一段，不得并行提交下一段。
2. 使用实际采用剪辑点的帧；默认取最后一帧，若尾部有坏帧则由 QC 选择更早的安全帧并记录时间码。
3. 保存 `tail_frame_path`、`tail_frame_sha256`、`source_video_sha256`、`source_timestamp`、提取命令和像素观察回执。
4. 下一段的 `approved_first_frame` 必须就是该尾帧；provider input receipt 必须记录相同 SHA256。
5. 下一段从 `action_phase` 当前进度继续。禁止重新起势、再次完成已完成动作、回到原站位或无过程改变手持物。
6. 保持身份、服装、光线、天气、镜头高度、焦段感、相机运动趋势和环境声床；只执行规划中的后续动作。

参考提取命令：

```bash
ffmpeg -sseof -0.04 -i previous.mp4 -frames:v 1 -update 1 tail.png
```

命令只是默认值；正式合同以被采用的剪辑安全帧时间码为准。

## 4. 阻断条件

- 上一镜尾态和下一镜起态的继承字段不相等。
- prompt 没有编译既成状态、动作阶段、本镜推进、摄影连续性或显式禁止项。
- 已完成动作在下一镜重新开始、撤销或重复完成。
- 人物、推车、瓷瓶、门窗等无可见过程换位或变状态。
- `continuous_extension` 使用重新生成的“相似首帧”，或尾帧哈希与 provider receipt 不一致。
- 下一镜在上一镜未完成前并行提交，导致无法获得真实尾帧。
- RAG 案例覆盖了项目真实空间、资产或动作状态。
