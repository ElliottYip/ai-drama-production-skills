# H3 适配包：总控输出合同

总控先输出结构化合同，再由路由器选择生成模式。H3 prompt 不是合同，也不得保存总控推理。

```yaml
shot_id: E##-S##
story_purpose: 本镜头完成的唯一叙事任务
viewer_learns: 观众新增的信息
start_state: 第一帧可见的人物/物体/光线状态
single_beat: 一个连续动作或反应
end_state: 最后一秒可剪的明确状态
previous_endpoint: 上一镜头结束状态
causal_handoff: 上一镜如何触发本镜
next_start_requirement: 下一镜第一帧必须承接什么

voice_type: visible_dialogue | offscreen_dialogue | radio_dialogue | narration | reaction_only
dialogue_ids: [DIA-*]
speaker_visible: true | false
exact_words_required: true | false
voice_consistency_required: true | false
reference_audio_file: path | null
speech_start: seconds | null
speech_end: seconds | null
tail_silence: seconds
editorial_tail: seconds
cut_safe_point: seconds
video_duration: seconds

identity_lock_required: true | false
composition_lock_required: true | false
approved_first_frame: IMG-* | null
reference_image_ids: [IMG-*]

video_mode: 由路由器写入
audio_route: 由路由器写入
bridge_in: BRG-* | null
bridge_out: BRG-* | null
sound_design: [AMB-*, SFX-*]
```

## 必须先通过的检查

1. `previous_endpoint → start_state → single_beat → end_state → next_start_requirement` 形成连续因果链。
2. 一镜只有一个主要动作、一个主语音类型。
3. 有语音时，镜头时长覆盖 `speech_end + tail_silence + editorial_tail`。
4. `reference_audio_file` 必须真实存在、非静音并通过基础转写；否则不能选择参考音频模式。
5. 生成器只消费路由结果和编译后的 provider prompt，不消费整份合同自然语言。

运行 `scripts/route_shot.py` 校验合同并生成 `video_mode`、`audio_route`；路由失败时禁止提交。
