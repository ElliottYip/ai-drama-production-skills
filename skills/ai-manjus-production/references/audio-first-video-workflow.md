# 音频先行与中文音画同步

## 路径选择

| 路径 | 输入 | 适用 |
|---|---|---|
| 音频驱动口型节点 | 角色图或已有视频 + WAV/MP3 | 需要准确原文、固定角色声音、必须对口型；优先 Wan/InfiniteTalk、HuMo、Kling Lip Sync、Wav2Lip/LatentSync/MuseTalk 类专用节点 |
| H3 原生短句 | 首帧 + 一条短台词 | H3 中文发音可接受；一条 4–10 秒任务只放一句短台词，记录起始秒数和闭嘴终点 |
| H3 无对白 + 后期声音 | 首帧 + 环境声画面 | 侧脸、背影、手部、车辆、无线电、旁白；按音频波形剪辑，不要求口型 |

## 默认生产法

1. 从授权原文提取事实和对白，登记 `source_chapter`、`source_paragraph`、`DIA-*`、`verbatim/adapted`。
2. 先生成并锁定每句对白的实际音频时长；不要先生成正脸 H3 视频。
3. 总控将每句分为 `visible_dialogue`、`offscreen_dialogue`、`radio_dialogue`、`narration` 或 `reaction_only`，再运行 `scripts/route_shot.py`。
4. `visible_dialogue` 且要求逐字/音色一致时，优先使用同时通过“硬首帧保持 + 参考音频保持”两项实测的节点。若当前节点只能二选一，则复杂连续短剧优先硬首帧 I2V，并使用同一锁定 WAV 后期回贴；镜头设计改为侧脸、3/4 侧脸、过肩、遮挡或短正脸，以降低唇形误差。reference-audio H3 prompt 不重复台词文本。
5. `offscreen_dialogue`、`radio_dialogue` 和 `narration` 默认走 `post_audio`，画面人物闭嘴，剪辑以波形和 J-cut/L-cut 为准；`reaction_only` 不带语音。
6. 字幕以实际音频时间码为准，不以 prompt 的估计时间码为准。
7. `reference_audio` 的模型输出音轨属于待验中间产物。先对最终视频音轨逐句 ASR；若语义与 `DIA-*` 不一致，丢弃模型人声并按锁定 WAV 的原始起点回贴。可见说话镜必须保证驱动和回贴是同一文件、同一速度、同一起点。

## 对白尾部与口型

- 可见对白镜头只保留 0.3–0.6 秒闭嘴尾点；不要为凑 provider 固定时长留下 1–2 秒正脸空白。
- provider 最短时长长于有效镜头时，生成后在第一次稳定闭嘴点裁切，再接手部、车辆、环境或反应 `BRG-*`。
- QC 必须检查 `speech_end` 后的口部活动；若出现第二段连续开合，即使没有第二段声音也判为 `generation` 或 `edit` 返工。
- “prompt 写了闭嘴”不是证据；以成片口部运动和实际切点为准。

## H3 限制

先检查当前 provider/node 的真实 schema：只有出现 `audio_url`、`audio_file`、`audio_latent` 或明确的 audio input socket，才能启用 H3 音频驱动路径。工作流可以增加音频节点和 lipsync 节点，但不能靠未被后端消费的 JSON 字段改变模型能力。`native_audio` 布尔开关不等于外部参考音频。使用本地/ComfyUI H3 音频条件节点时，必须把音频 socket 作为唯一语音源，并使用 `h3-prompt-contract.md` 的 reference-audio 最小模板。

当前 Raylight 实测中，`MiniMaxH3ImageToVideo` 的 `first_frame` 是硬第 0 帧，但没有参考音频输入；`MiniMaxH3ReferenceToVideo` 能接参考音频，却只把图片当软参考。不要把后者包装成“硬首帧+音频”。自制 keyframe+reference-audio Hybrid 在采样器处出现 token 维度冲突，修复底层前不得进入生产。

Runware 的 MiniMax H3 文档另有 `inputs.referenceAudios`（最多 3 个）和 Audio-to-Video/continuation 能力描述；这证明“Runware 路径可以尝试音频参考”，但不等于当前 Generator API 或本机 ComfyUI 节点已经接通。先做 API capability probe，再做 3 条中文对白小样；不要直接把 Runware 字段复制到 Generator 请求。

## 禁止项

- 不把小说简介、目录或二次改编申请书当成原文正文。
- 不把外部长音频硬贴到已生成的正脸说话镜头。
- 不为了追求“全程 H3”而牺牲中文对白准确性。
- 不在没有真实音频时写死对白时间码。
- 不因 H3 已消费正确 WAV 就推定其输出仍是正确中文；输入 ASR 和输出 ASR 是两个独立关卡。
- 不把含错误人声的 H3 combined audio 当作环境声底床继续混用。
