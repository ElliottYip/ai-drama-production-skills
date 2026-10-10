# Qwen3-TTS 中文漫剧生产适配

仅在选用 Qwen3-TTS 时读取。这里记录 provider 行为和适配策略，不承载通用剧情或导演规则。

## 已核验能力

- 官方 `CustomVoice` 接口支持固定 speaker、中文语言和自然语言 `instruct`；列表输入是批推理接口，不代表列表各项共享一条连续生成状态。
- 官方 `Voice Clone` 支持复用 voice clone prompt。ICL 模式要求准确 `ref_text`；仅 speaker embedding 的 `x_vector_only_mode` 与 ICL 是不同路线。
- 社区 ComfyUI 节点普遍把 Custom Voice、Voice Design、Voice Clone 分成独立节点，并支持保存/复用 voice prompt。这证明可以做可复用角色声线，但不等于任意情绪下音色必然稳定。

## 生产默认

1. 优先 `1.7B-CustomVoice` 固定 speaker。先用同一场景台词做三候选试镜，锁定 speaker、基础 instruct、采样参数和 seed 策略。
2. 把角色当集台词先编译成 `performance_plan`，再按场景和说话目标组成 8–25 秒块。不要逐句独立生成；不要强迫整集长文本一次生成。
3. 每块使用“基础声线 + 当前刺激 + 说话目标 + 单一情绪弧 + 目标语速”的结构化 instruct。可播台词只放 `text`，不得把导演说明或标签混进 transcript。
4. 先做中文口语规范化：为每条保存 `display_text` 与 `spoken_text`。金额、数字、单位、日期、英文缩写在 `spoken_text` 中改成自然读法。
5. 拼成唯一角色母带后再切 `DIA-*`。同一切片同时喂给 H3 和最终剪辑，避免参考音频与成片配音不同源。

## 自动重试与对齐

- 每个场景块最多自动生成 3 次。正文错读/漏读时只换 seed；附加笑声、叹词或语气词时，先移除会诱发该表演的情绪措辞并把指令收敛为单一行动目标，再换 seed。不要在负面指令中枚举“呵呵”等具体可发声文本，避免反向诱发。
- 每次尝试先审整块：逐字中文、单说话人、无提示词朗读、无未知语言、无额外非语言发声、音色和表演。合格块才进入切片。
- 多句块优先使用中文 ASR 词级时间戳确定句界，再在相邻静音谷内微调。无词级时间戳时可以生成多个静音谷候选，但必须对每个最终 `DIA-*` 做逐条 ASR 和邻句污染检查，并根据“上一句多词/下一句漏词”自动移动边界。仅凭最低能量点不得放行。
- 切片审核发现问题时先修对齐，不重生已通过的场景块；只有块内本身含错词或附加发声时才重生整块。
- 同一块 3 次仍无法通过，自动切换下一 provider/model，不继续消耗 Qwen seed。审核服务超时只拆小审核批次，不改变音频，也不算生成失败。

## 必检故障

- 开头 0–2 秒音色/性别漂移；
- 克隆模式重复参考音频尾词；
- 长段末尾语速加快、节奏漂移或突然截断；
- 重复、口吃、附加词、未知语言；
- 情绪指令生效但角色音色明显改变；
- 未返回 EOS 或超过按文本长度计算的硬超时。

任一故障不得靠时间拉伸、降噪或剪掉有效字掩盖。重做整个场景块并重新合成母带；连续失败则换 speaker、模型或 provider。

## 来源边界

- 官方仓库与接口：`https://github.com/QwenLM/Qwen3-TTS`
- 官方 Voice Clone 实现：`https://github.com/QwenLM/Qwen3-TTS/blob/main/qwen_tts/inference/qwen3_tts_model.py`
- 官方仓库中的长输入/EOS 讨论：`https://github.com/QwenLM/Qwen3-TTS/discussions/211`
- 官方仓库中的 ICL 参考尾词泄漏报告：`https://github.com/QwenLM/Qwen3-TTS/issues/341`
- 官方仓库中的短句起音音色漂移报告：`https://github.com/QwenLM/Qwen3-TTS/issues/343`
- ComfyUI 社区实现仅作为节点结构参考：`https://github.com/DarioFT/ComfyUI-Qwen3-TTS`、`https://github.com/PGCRT/ComfyUI-QWEN3_TTS`

社区 issue 是风险证据，不是官方承诺。任何 workaround 必须在本机真实中文样本上通过声音审核后才能升级为默认行为。
