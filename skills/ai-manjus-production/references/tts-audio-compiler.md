# TTS 音频编译与验收

本文件只定义字段编译、声源处理和单项音频硬门。两阶段状态、候选比较、整集母带所有权及生产回执以 `tts-workflow-contract.md` 为唯一流程合同；不得在本文件另建平行流程。

## 编译顺序

1. 从 `VOICE-*` 读取角色性别、年龄带、音高、质感、语速、咬字和情绪边界。
2. 实时核对 provider schema；枚举字段只能使用 provider 支持值，自由表演指令放入 provider 指定的 prompt、context 或 audio tag。
3. 建立 `provider_voice_id → 性别/官方声音特征` 映射。描述性 `audio_profile` 不能覆盖基础音色的性别或核心音色。
4. 总控从 `VOICE-*` 和批准角色形象编译 `voice_casting`，先硬过滤性别，再按年龄感、职业、质感、咬字和情绪边界给出 3 个有理由的候选；禁止直接选择 provider 默认 voice。
5. 用同一句、同一导演意图、同一温度生成 3 条角色小样；先用 ASR/声学硬门剔除错误，再由经校准的音频审核模型比较音色贴脸度、性别/年龄、语速、口语感和情绪承载。自动选中后回写稳定 provider voice ID、样本路径与 SHA-256、目标字/秒区间；审核置信度不足时自动扩大候选或换模型，不把普通 Subagent 的文字猜测当作选声证据。
6. 每句生成后检测非静音、峰值、时长、字/秒、ASR 文本、重复片段和说话人数。对照批准小样做声纹/听感一致性检查；没有可靠声纹工具时必须逐角色抽听，不能把相同 `voice_name` 当作已锁声证据。失败只重生音频，不提交视频。

## 画外声源必须被听出来

画外声不等于旁白。只要画外声称呼、回应或命令画内人物，就必须有在第一句之前建立的 `source_anchor`，并将正式 WAV 编译为对应声源的声学效果。

```yaml
voice_route: post_audio_phone
addresses_visible_character: true
source_anchor:
  type: phone
  visual_prop_id: PROP-PHONE-01
  first_visible_at: 12.20
  audible_cue_id: SFX-PHONE-VIBRATE-01
  audible_cue_at: 11.95
  dialogue_at: 12.45
  processing_profile: SRC-PHONE-SPEAKER-v01
  persists_through_dialogue: true
```

### 声源处理档案

| Profile | 听感合同 |
|---|---|
| `SRC-PHONE-SPEAKER-v01` | 单声道；约 280–3400 Hz 窄带；手机扬声器压缩；轻微谐波失真/噪声；从手机画面位置定位；不能像近距离棚录干声 |
| `SRC-RADIO-v01` | 更窄的中频、明显限幅和轻微静电，需按键/开启提示 |
| `SRC-INTERCOM-v01` | 扬声器窄带、房间反射和稍高底噪，需可见对讲面板 |
| `SRC-RECORDING-v01` | 媒体播放器频响、启播/停播声和可见载体；不与当下人物自由对话 |
| `SRC-BEHIND-DOOR-v01` | 高频衰减、门体阻隔感和空间方向；开门后声学可随物理状态改变 |

变声不能单独证明声源。必须同时有可见载体/接听动作、第一句前的听觉提示，以及全程一致的声学处理。否则观众会把无来源干声默认理解为旁白。

## 总控选声输出

```yaml
voice_casting:
  character_id: CHAR-LUYE
  voice_id: VOICE-LUYE
  expected_gender: male
  age_impression: young_adult
  delivery: restrained_close_mic
  required_traits: [clear, smooth, even]
  avoid_traits: [upbeat, excitable, gravelly, newscaster]
  candidates:
    - {provider_voice_id: Algieba, reason: "male / smooth；更贴近年轻清瘦的电影感"}
    - {provider_voice_id: Iapetus, reason: "male / clear；短句咬字清楚"}
    - {provider_voice_id: Schedar, reason: "male / even；克制且不过度成熟"}
  audition_dialogue_id: DIA-E01-003
  selected_provider_voice_id: null
  approved_by_user: false
```

候选理由必须引用 provider 的真实性别与官方特征；“看起来可能贴脸”只是选角假设，最终以同句试听为准。

## 每句合同

```yaml
voice_id: VOICE-LUYE
provider: kie
model: google/gemini-3-1-flash-tts
provider_voice_id: Alnilam
expected_gender: male
style: Empathetic
pace: Natural
accent: Neutral
director_intent: "serious, restrained urgency, low voice"
temperature: 0.1
exact_dialogue: "能动。把坐标发我。"
expected_speaker_count: 1
expected_repeat_count: 1
asr_exact_match_required: true
approved_audition_sha256: "..."
target_chars_per_second: [3.5, 4.5]
pause_contract:
  max_internal_silence_ms: 350
  allowed_long_pause_after: []
  derived_from: natural_dialogue_rhythm
speaker_similarity_threshold: 0.75
```

`pause_contract` 是所有台词统一的节奏字段，不针对“背景交代”另增一套规则。生成后从当前 WAV 实测静音段；超标时优先重生，若文本、声纹和情绪均已通过，可仅压缩超标静音，不得对可听语音本体做整体变速。

## KIE Gemini 3.1 Flash TTS

- 先读取 `google-gemini-tts-voice-catalog.md`，组合 Google 官方 gender 与 trait；不要从星名猜性别、年龄或音色。
- `voice_name`、`style`、`pace`、`accent` 是枚举；提交前从当前 KIE schema 核对，不能把自由文本塞进枚举后静默回退。
- 原生 Google Gemini TTS 可在已验证的 transcript 语法中使用英文 audio tags；但 provider wrapper 必须单独做能力验证。KIE `google/gemini-3-1-flash-tts` 的 `dialogue_turns[].text` 默认只能包含最终可播台词，禁止放方括号标签、导演说明、角色名或字段名，避免把提示词朗读出来。
- KIE 路线把精确情绪写入 `audio_profile`、`scene`、`sample_context`，并用 `style`、`pace`、`accent` 的受支持枚举承载；不得通过污染 transcript 补足控制能力。
- `scene` 和 `sample_context` 只描述表演语境；台词正文只出现一次。需要严格短句时明确要求说一次且不添加词。
- 降低 temperature 只能减少随机性，不能代替 ASR/人工验收。

## 阻断条件

以下任一项出现时，不得把音频送入 H3：

- provider voice 性别或年龄带与 `VOICE-*` 不匹配；
- 情绪字段被 provider 拒绝、忽略或回退；
- ASR 出现错词、漏词、附加词或重复句；
- 实际说话人数不符；
- 音频静音、削波或背景噪声不可接受；
- 角色小样尚未通过自动试镜、ASR/声学硬门和校准音频审核。
- 实际字/秒超出角色批准区间，或为了赶时长在剪辑阶段拉伸/压缩语音；
- 未能证明本句与批准小样属于同一锁定声线，或人物形象与声音性别/年龄/气质明显不匹配。
- 画外声与画内人物互动，但未在第一句前建立并验证 `source_anchor`，或中途丢失对应声源的声学特征。
