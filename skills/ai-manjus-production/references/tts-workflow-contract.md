# TTS 生产工作流合同

TTS 是一个可替换 provider 的两阶段编译器，不是“逐句调用某个模型”。总控只提交角色、情境、表演目标和精确台词；provider adapter 负责翻译 schema，审核门负责决定是否可用。

## 阶段 A：VOICE_CAST_LOCKED

1. 从角色资产、演员脸、年龄、职业、阶层、当集压力与关系中生成 `voice_brief`。
2. 选择至少 3 个基础音色候选。候选必须性别正确、使用同一句 `audition_text`、同一 `scene`、同一 `performance_intent`；不得用不同文案比较音色。
3. 每条候选保存 provider、model、voice ID、请求 ID、请求体哈希、WAV 哈希、时长、字/秒、ASR、说话人数和削波/静音检查。
4. 经校准的可听审核模型连续听完候选，比较中文准确性、角色贴脸、真人对话感、情绪、重音、语速和机器人韵律。`audio_observed=true` 才有选声权。
5. 只有硬门通过的候选可以成为 winner；写入 `VOICE-*`。winner WAV、请求参数和哈希是角色声音身份的一部分。
6. 一组没有合格候选时自动换 provider/模型/候选，不从不合格者中硬选。

## 阶段 B：EPISODE_MASTER_LOCKED

1. 同一角色当集所有 `DIA-*` 按剧情顺序编译成一份 `performance_plan`。每句都包含：前置事件、对手刺激、说话目标、情绪起点/转折/终点、目标字/秒与允许停顿。
2. 用锁定的 provider/model/voice recipe 生成该角色整集母带。生成拓扑由 capability 决定：`continuous_master` 允许一次连续请求；`scene_block_master` 按同一场景/意图切成短块，再顺序拼成唯一母带。禁止逐句独立抽样后冒充母带。
3. transcript 只出现可播台词。导演说明只能进入 provider 的 scene/context/instruct 字段；若接口没有独立指令字段，adapter 必须返回 `UNSUPPORTED`，不得把说明塞进台词。
4. 根据 provider 时间戳或可检测边界切为 `DIA-*`。切片只派生自该母带，不二次 TTS；记录 master hash、切片起止、切片 hash。
5. 每个切片执行：中文 ASR、单说话人、无附加/重复、实际字/秒、内部静音、削波；整集执行声纹/音色一致性和可听表演审核。
6. 失败路由：`continuous_master` 失败则重做整集母带；`scene_block_master` 只重做失败块，但必须重新合成新 master revision 并使旧切片全部失效。只有可证明的过长纯静音可以在不拉伸可听语音的前提下压缩。

### Qwen3-TTS 的默认编译模式

选择 Qwen3-TTS 时完整读取 `references/qwen3-tts-production.md`。默认使用 `scene_block_master`，而非整集一次长生成：

- 每块是同一场景、同一说话目标下的连续台词，目标 8–25 秒；不得按镜头或单句拆散。只有角色在该场景确实仅一句时允许单句块。
- 所有块复用锁定的 speaker/voice prompt、基础声线说明、语言和采样 recipe；情绪指令只描述该块的单一表演弧，不堆叠互相冲突的形容词。
- 为每块保存 `block_id`、覆盖的 `DIA-*`、request ID、seed、规范化前后文本、输出哈希、ASR、首尾重复检查、真实时长和字/秒。
- 先把数字、金额、单位、英文缩写等编译为 `spoken_text`；字幕继续使用 `display_text`。ASR 对比 `spoken_text`。
- 检测开头串入参考音频尾词、短句起音音色/性别漂移、结尾加速、重复、未知语言和无 EOS 超时。失败时换 seed 或重做整个场景块；不得只补一条孤立句。
- 场景块生成审核与 DIA 对齐审核是两个独立门：前者负责正文/声音/表演，后者负责切字和邻句污染。能量谷只能辅助移动已知词界，不能单独签发切片 PASS。
- CustomVoice 预置声线优先用于稳定连续角色；Voice Clone 仅在确需指定音色且干净参考音频、准确参考文本及克隆专项验收齐全时启用。

## 视频与剪辑的唯一音频所有权

- 画内对白：同一批准切片既是 H3 `reference_audio`，也是剪辑回贴的最终对白。
- 画外/电话/广播：同一切片经声源处理后后贴；不交给 H3 生成声音。
- H3 输出人声永不自动取得最终所有权。全轨 VAD+ASR 发现计划窗口外人声、伪中文或未知语言时隔离整条 H3 音轨。
- 字幕只从锁定 `DIA-*` 生成，不从 ASR 反推正文。

## Provider 路由

Provider 是可插拔实现，必须声明 capability：`separate_director_context`、`generation_mode`、`stable_voice_id`、`voice_clone`、`emotion_control`、`timestamps`、`text_normalization` 和时长/超时边界。不满足本集合同的 provider 不得被选中。

- Gemini/KIE：适合预置音色试镜与自然语言场景控制；严格把 transcript 与 director context 分开。
- Qwen3-TTS：可离线批处理，但批处理不等于一条连续母带。按场景块生成并统一合成；只有可听表演优于其他候选时才锁定，不能因为本地免费成为默认。
- MiniMax Speech：有可用 API key 且 adapter/schema 验证通过后加入候选；没有凭据时状态为 `UNAVAILABLE`，不得写成已测试。
- 其他模型：先登记 capability 和许可，再参加相同盲选；模型名不能绕过硬门。

## 唯一回执

每集保存一个 `voice_pipeline_receipt.json`，包含 `cast_locks` 和 `episode_masters`。运行 `scripts/validate_voice_pipeline_receipt.py`；通过后才允许生产门读取切片。
