# 结构化分镜与导演预演

正式生成前必须完成一份机器可读 storyboard 和一条低成本 animatic。目标不是判断画面精美，而是证明“剪在一起能讲清故事”。

## Structured storyboard

每集包含 `episode_question`、`required_prior_facts`、`trigger`、`protagonist_goal`、`motivation`、`stakes`、`result`、`hook`，以及按顺序排列的 shots。每镜至少包含：

- `shot_id`、`story_beat_id`、`story_purpose`
- `viewer_knows_before`、`viewer_knows_after`
- `character_goal`、`observable_action`、`visible_result`
- `character_ids`、`location_id`、`costume_ids`、`prop_ids`
- `start_state`、`end_state`、`screen_direction`、`spatial_transition`
- `handoff_id`、`link_type`、`previous_end_snapshot`、`current_start_snapshot`、`carry_forward`、`action_phase`、`next_action_only`、`forbidden_restarts`、`bridge_beats`
- 跨边界镜头另存 `visible_body_orientation`、`screen_motion_direction`、`background_anchor_change`、`camera_motion`、`forbidden_reverse_motion`；不得只用“向内/向外/深入某区”等抽象方向词
- `dialogue_ids`、`speaker_id`、`voice_type`
- `estimated_duration`、`speech_budget`、`transition_out`

这一阶段只允许使用资产 ID 和物理描述，不生成 KIE/H3 prompt。

每对相邻镜头都必须在 animatic 中实际演示 handoff，而不是只在表格里声明。逐对检查：上一镜最后可见站位/手持/道具/门窗/动作阶段，是否与下一镜第一可见状态一致；若切换地点，是否经历抵达理由、阈值动作、先听/先见、注意力转移和冲突进入。缺少机制时调用 `screenplay-director-rag`，记录来源并把机制改写为本项目 bridge beats。

## Animatic

用现有图、占位图或简单首帧，配临时中文对白、完整字幕和预计镜头时长，输出：

- `E##_previs.mp4`
- `E##_previs-manifest.json`
- 文件 SHA-256

临时声音可以粗糙，但说话人、文本、开始/结束时间必须正确。预演必须表现关键行动和桥接状态；不能用黑屏文字解释缺失剧情。

## Subagent 盲审

总控用 `fork_turns="none"` 启动未参与本集创作的 subagent，只提供 `E##_previs.mp4` 和空白问题。禁止提供剧本、小说、事件图、storyboard、prompt、作者总结或既有 QC。总控记录真实 subagent agent ID、review job ID、输入 envelope 哈希和原始输出哈希；这些字段不得由创作 Agent 自行指定。

审片者必须自由回答：

1. 主角与必要背景是什么？
2. 触发了什么，主角为什么现在行动？
3. 目标、阻碍和失败代价是什么？
4. 主角采取什么策略或选择？
5. 本集产生什么可见结果？
6. 结尾悬念从哪个结果自然产生？
7. 哪个时间码首次困惑或失去兴趣？
8. 空间、人物动线、车辆/道具比例是否连续？
9. 每句声音属于谁；是否有截断、重复、未知语言或额外人声？

回执写入 `E##_previs-review.json`。`approved=true` 仅当审片者能复述因果链，blocking issues 为空，并愿意继续观看。总控运行：

```bash
python scripts/validate_previs_receipt.py <project-root> E##_previs-review.json
```

验证失败不得进入正式资产、正式配音或 H3 生成。失败原因只能路由到 `story`、`storyboard` 或 `previs`。

预演还必须逐对回答：动作是否被重新开始或撤销，人物/关键道具是否瞬移换位，切换机位后屏幕方向是否自洽；计划拆成 `continuous_extension` 的相邻段是否明确串行尾帧依赖。任一项失败返回 Storyboard，不得寄希望于 provider 自动理解上下文。

若盲审明确指出背景、桥接、对白节奏或钩子问题，总控可把该问题转为 `screenplay-director-rag` 查询，检索后只重做对应责任阶段。不得把完整预演或审稿结论作为搜索词，也不得用案例中的新情节覆盖原故事；返工回执必须列出采用的 `source_id`、抽象机制与改写后的具体镜头/对白 ID。
