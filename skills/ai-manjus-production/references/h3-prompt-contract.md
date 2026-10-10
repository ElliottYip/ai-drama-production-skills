# H3 Provider Prompt 编译契约

只在镜头合同和路由结果通过后编译 H3 prompt。

## 导演门与双 Prompt-RAG 编译链

导演层是不可跳过的前置门，不属于下面两次提示词改写。批准的分镜先编译并锁定 `approved_shot_ir`；随后按顺序运行两层 Prompt RAG，禁止把两个语料库的 prose 直接拼接：

1. **Higgsfield Prompt RAG**：以 `approved_shot_ir` 为不可变输入，强制使用 `director-storyboard-github-v3/references/video-rag-v2/`；只检索 v2 通用 prompt-IR schema 加至多一个与当前问题直接相关的模块，把可迁移的方法编译为 `higgsfield_prompt_ir`。v1 抓取语料可用于研究证据，但不得作为本生产链的写入规则。该层可以细化已批准的可见动作、微表情、静止项、摄影执行、声音边界和镜间 bridge，但不得重新导演。
2. **MiniMax H3 Official RAG**：以 `higgsfield_prompt_ir` 为输入，使用官方检索证据编码为 full-reference 六段英文 provider prompt、稳定 reference labels、真实 task-type、speaker/audio relationship 与 soundscape；不得新增人物、动作、切点、运镜或声音事件。
3. 两层都必须分别 PASS。第一层验证 `higgsfield_prompt_ir` 对 `approved_shot_ir` 的字段保真和无越权增量；第二层运行 H3 `validate_prompt.py --mode full-reference`，并再次比较 provider prompt 与两个 IR 的语义集合。

`approved_shot_ir` 至少包含：`scene_block_id`、`shot_id`、`shot_count`、`present_cast`、`entry/exit`、`camera_axis/support/allowed_motion`、`action_start/action_end`、`prop_state_start/end`、`handoff_from/to`、`audio_route`、`motivated_cut_reason`。

`higgsfield_prompt_ir` 只允许展开：`reference_roles`、`subject_state`、`action_beats`、`performance`、`camera`、`lighting_material`、`sound`、`transition_bridge`、`targeted_exclusions`。每个展开项必须有 `source_ir_field`；没有来源的创意不得进入 H3 prompt。

上游 `Atomic-reference and request-scope gate` 必须已经锁定本镜闭世界集合。Higgsfield IR 与 H3 provider prompt 只做等值复核：任何新增、缺失或不一致都拒绝提交；提示词层不得自行扩大资产作用域。

### 融合冲突规则

- 优先级固定为：项目真相源与资产 registry > 批准 storyboard/`approved_shot_ir` > H3 provider 的能力与官方格式要求 > Higgsfield 可迁移的提示词方法 > 任一语料库示例中的具体创意。
- Higgsfield 的中文多段模板只是中间表示，不能取代 H3 官方六段英文外层格式。
- “一个主运镜”解释为**零个或一个已由导演批准的运镜**；`allowed_motion` 为空或 `static` 时必须固定机位，Higgsfield 不得为了丰富画面发明 push/pan/orbit/arc/spin。
- 固定机位拍摄移动主体时，合同必须允许主体自然偏离中心、改变画内大小或出画，并锁定可观察背景锚点；不得让“始终保持主体居中”这一隐含构图习惯诱发跟拍、推近、缩放或重新取景。生成后背景锚点明显漂移即按未批准运镜拒收。
- 端点只能来自 `approved_shot_ir.action_end` 或真实下一镜入口。不得套用“发明简单端点”或默认静止 1 秒；连续动作交接使用真实运动尾帧和 bridge，避免人为停顿。
- **真实尾帧续拍资格门**：下一段仍要使用的人物、手部和身份关键道具，必须在父段真实尾帧中清楚、未被重度遮挡且未卡在画缘；不得把只剩局部的推车、箱体、手持物或人物送进下一段让模型猜测重构。若动作会过早把关键主体推离画面，先降低本段位移或拆成动作阶段；只有最后一段才允许按导演合同出画。
- **首尾帧适用性是提交前硬门**：先比较固定建筑/背景锚点、机位几何与动作位移。若预制尾帧改变背景透视或构图，因而只能靠 pan/follow/orbit 等未批准运镜才能抵达；或首尾动作差相对片长过小，容易让模型提前抵达后冻帧，则拒绝首尾帧模式，改走硬首帧 I2V，并让下一段消费本段真实尾帧。禁止用文字提示去对抗冲突的图像条件。
- Higgsfield 的 GEO、floor plan、路线箭头、虚构米数/坐标、默认 15 秒节拍、病毒式/奢华风格、平台营销词和 vendor 参数均不迁移。
- 负面词只保留与已观察失败一一对应的短项；必须同时写清允许的主体、动作、机位与可见终态，禁止用不断堆叠否定词替代正向合同。
- 同一镜头若连续两次因同一种模型行为失败，停止继续加否定词；回到导演/路由层判断当前 conditioning 与摄影合同是否能力错配。只有用户意图与结构门允许时，才可形成新的 shot-contract revision（例如把不可稳定执行的绝对静机改为同轴、单一、可观察的受控运动）并重新生成；不得倒签合同放行旧违规素材。
- 连续主镜与有动机特写分别走各自 H3 检索路由；两份 Top-K 可登记在同一集回执，但不得同时注入同一个 prompt。
- 官方示例里的 push-in、旋转、BGM、人物或物件只演示格式，绝不自动迁移。

编译回执必须分别记录 `director_gate_receipt`、`higgsfield_rag_evidence`、`higgsfield_ir_validation`、`h3_official_rag_evidence`、`h3_prompt_validation`、`adopted_features`、`rejected_features` 与 `conflict_resolution`。缺任一层、任一层未 PASS、route 混用或 IR 出现无来源增量时拒绝提交。

## 视频模式

| video_mode | 使用条件 |
|---|---|
| `first_frame_audio` | 仅当当前 provider/schema 已实测同一 conditioning 节点同时支持硬首帧与参考音频时可用；不能由两条互斥节点路线拼装或靠 prompt 假设 |
| `first_frame_visual` | 有批准首帧；无可见说话，重点是动作/反应/旁白画面 |
| `reference_image_audio` | 需要身份参考但允许重新构图；可见人物说话且有参考音频 |
| `reference_image_visual` | 需要身份参考但允许重新构图；无可见说话 |
| `text_visual` | 无复用人物/道具的建立镜头或过场，且不需要构图锁定 |
| `native_text_speech` | 没有参考音频；仅一条极短人物对白；接受模型自行生成音色 |

使用真实首帧和末帧图片时，官方 task-type 写 `keyframe completion + reference generation`；附同一锁定音频时再加 `audio reuse`。只有实际提交并延续 `<Video N>` 时才能写 `video continuation`，仅使用上一段真实尾帧图片不属于 video continuation。

`continuous_extension` 是上述 first-frame 模式的来源约束，不是可并行选择的独立画面模式：它强制 `approved_first_frame` 来自上一视频实际尾帧，而不是新生成首帧。

## 当前 Raylight / MiniMax H3 能力边界（实测）

- `MiniMaxH3ImageToVideo(first_frame=...)` 把输入图作为真实第 0 帧，适合身份、站位、道具和构图必须锁定的连续短剧；当前节点没有参考音频 socket。
- `MiniMaxH3ReferenceToVideo(ref_images=..., ref_audios=...)` 可以消费参考音频，但 `ref_images` 只是软参考，不是硬首帧。复杂多人短剧实测会重构身份、服装、场景和站位，不能把它标成 `first_frame_audio`。
- 当前 Raylight 内核把 `minimax_keyframes` 与 `minimax_refs(audio)` 合并会产生序列 token 维度不一致；在修复内核并通过复杂多人 A/B 以前，不得使用自制 Hybrid 节点进入正式生产。
- 因此当前生产默认路由是：连续性优先镜头使用硬首帧 I2V；对白使用锁定 WAV 后期回贴，摄影尽量采用侧脸、3/4 侧脸、过肩或遮挡口部，并在首帧/动作 prompt 中预留自然说话表演。只有允许构图和身份漂移的简单镜头，才可单独试验 Ref2VA。
- 一条简单头像 PoC 的音频与口型通过，只证明音频链路可执行，不证明复杂短剧首帧能被保留。每个新镜头类型须分别验证“画面保持”和“声音保持”。

## audio_route

- `reference_audio`：真实音频 socket 是唯一语音源。prompt 不得包含台词原文、中文执行说明、字段名、引号内容、`DIA-*`、VOICE ID 或“准确说出/复述 Audio 1”。
- `native_text_speech`：仅此模式允许把一条准确短台词写入 prompt。
- `post_audio`：旁白、无线电、画外对白默认后期加入；H3 画面中所有可见嘴保持闭合。
- `none`：反应、动作、桥接镜头，无语言。

## reference_audio 最小模板

```text
Single continuous cinematic shot using the approved visual reference. [Exact inherited positions, body orientations, eyelines, hand occupancy and prop states from the previous endpoint]. [State whether the preceding action is completed or still in progress]. Continue only with [one next action and reaction/bridge beats]; do not [specific repeated, reversed or teleporting actions]. The visible speaker performs [one restrained action] while mouth movement follows only the supplied reference audio. Generate no additional speech or vocalization. When the supplied audio ends, the mouth closes and remains still. Camera continuity: [axis, screen direction, background anchors, framing/motion]. End on [exact visible endpoint for the next shot]. Preserve identity, wardrobe, weather and light continuity. No subtitles, text, logos, music or cuts.
```

若语音是旁白/无线电/画外对白，不应选择可见口型参考音频模式；使用 `post_audio`，视觉 prompt 写：

```text
No visible person speaks; every visible mouth remains closed. [One reaction/action]. End on [exact visual endpoint].
```

## 视觉模式模板

```text
[Style and approved references]. Inherited starting state: [precise positions, orientations, eyelines, hands, props and completed/in-progress action phase]. Continue only with [one action plus required attention/bridge beats]. Do not [2–5 shot-specific restarts, reversals, state changes or teleports]. Camera continuity: [axis, screen direction, background anchors, framing/motion]. Editorial endpoint: [visible stable cut point]. Diegetic ambience only: [up to two cues]. No dialogue, subtitles, readable text, logos, music or cuts.
```

## 编译禁止项

- 不写 `story_purpose`、`viewer_learns`、`voice_type`、`audio_route` 等内部字段。
- 不把完整分镜时间表、审核说明或剪辑推理塞进 prompt。
- 不让一镜完成多个因果事件。
- 不在 reference-audio prompt 里重复台词文本。
- 不用固定视频时长截断未完成语音。
- 不把 `Continuity: preserve everything`、`保持一致` 等空泛短句当连续性描述；必须展开继承状态、动作阶段、下一步、摄影关系与针对性禁止项。
- 不让已完成动作重新起势或重复完成，例如推车已经停上柜台后又被抬起、放下或拿回。
- 不让人物/道具无可见过程换位；切换机位不等于允许改变真实站位。
- `continuous_extension` 不使用重绘首帧，必须上传上一段经 QC 的真实尾帧。
