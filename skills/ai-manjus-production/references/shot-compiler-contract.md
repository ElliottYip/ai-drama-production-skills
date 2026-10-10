# 镜头合同与 Provider 编译

## 1. 唯一镜头合同

每个镜头先写结构化合同，模型 prompt 不作为事实源。

```yaml
shot_id: E01-S03
story_purpose: 主角接受任务
viewer_learns: 主角决定前往坐标
start_state: 人物侧身靠近车门，嘴闭合
single_beat: 人物说完一句话并停在把手前
end_state: 人物闭嘴，手停在把手前
previous_endpoint: 上一镜头人物收到无线电
causal_handoff: 收到坐标后回应并准备上车
next_start_requirement: 下一镜头从手与把手的间隙开始
voice_type: visible_dialogue
audio_route: reference_audio
dialogue_ids: [DIA-E01-003]
audio_file: E01-S03.wav
speech_start: 0.4
speech_end: 3.7
tail_silence: 0.5
editorial_tail: 0.8
cut_safe_point: 4.2
bridge_in: BRG-RADIO-REACTION-01
bridge_out: BRG-HAND-TO-HANDLE-01
handoff_id: HND-E01-S02-S03
link_type: cut
continuity_prompt_segment: E01-S03-continuity.txt
```

除全片第一镜外，必须链接 `handoff_id`。不得生成缺少 `start_state`、`single_beat`、`end_state`、`voice_type`、`audio_route`、`cut_safe_point` 或经验证 `continuity_prompt_segment` 的镜头。完整 handoff 结构见 `intershot-continuity-contract.md`。

## 2. 语音类型与路径

| voice_type | 推荐 audio_route | 画面要求 |
|---|---|---|
| visible_dialogue | reference_audio；无真实音频时 native_text_speech | 可见口型，结束闭嘴 |
| offscreen_dialogue | reference_audio 或 offscreen_post_audio | 画面人物闭嘴 |
| radio_dialogue | reference_audio 或 offscreen_post_audio | 明确无线电来源，无可见口型 |
| narration | reference_audio 或 offscreen_post_audio | 无可见说话人 |
| reaction_only | none | 无语言，仅动作和环境声 |

一个镜头默认只有一个主语音类型。确需重叠时，在剪辑单中定义 J-cut/L-cut，不把两个声源交给同一 H3 prompt。

## 3. H3 编译规则

### reference_audio

请求体通过真实 audio socket 传入音频。H3 prompt 只写视觉执行：从 handoff 编译的精确既成状态、动作当前阶段、单一后续动作、反应/桥接、摄影连续性、针对性禁止动作、环境和闭嘴终点。连续性描述必须充分到无需查看内部合同也能执行，不能缩写成“保持连续”。

禁止在 prompt 中出现：

- 台词原文或引号中的中文句子；
- `DIA-*`、`voice_type`、`reference_audio` 等字段名；
- “准确说出”“复述 Audio 1”“旁白/对白类型”等元指令；
- 时间表、审核说明、story purpose 或剪辑字段。

最小模板：

```text
Single continuous cinematic shot using the approved character image. The visible speaker begins with a closed mouth, performs one restrained reaction, and moves the lips only in sync with the supplied reference audio. No additional speech or vocalization. When the supplied audio ends, the mouth closes and remains still for the final beat. End on [exact visual endpoint]. No subtitles, text, logos, music, or cuts.
```

旁白、无线电和画外对白使用相同原则，但把画面要求改为：`No visible person speaks; all visible mouths remain closed.`

### native_text_speech

仅当没有参考音频、由 H3 根据文字生成短句时，prompt 才包含一条准确台词。不得同时写另一段旁白或执行说明式中文。台词约 8–14 个汉字，结尾必须闭嘴。

### offscreen_post_audio

H3 prompt 不含台词，生成闭嘴人物、环境或反应镜头；剪辑单从音频清单添加旁白/无线电/画外对白。

## 4. 时长与剪辑

先测实际音频，再计算：

`video_duration >= speech_end + tail_silence + editorial_tail`

默认 `lead_silence` 0.3–0.5 秒，`tail_silence` 0.4–0.6 秒，`editorial_tail` 0.5–1.0 秒。剪辑只能落在 `cut_safe_point` 之后；若模型语音超过时长，延长或拆镜，不加速、不截断。

## 5. 编译自检

提交前检查：

1. H3 prompt 是否只含 provider 执行信息？
2. reference_audio prompt 是否完全没有台词原文和内部字段？
3. 上一镜头 end_state 是否能接当前 start_state？
4. 音频结束后是否有闭嘴尾点？
5. 剪辑单是否使用同一个 cut_safe_point？
6. handoff 的所有 `carry_forward` 是否在 prompt 中被写成可观察事实？
7. prompt 是否明确上一动作完成到哪里、本镜只继续哪一步、哪些动作不得重做或撤销？
8. `continuous_extension` 是否绑定上一段真实尾帧及相同 provider input SHA256？
