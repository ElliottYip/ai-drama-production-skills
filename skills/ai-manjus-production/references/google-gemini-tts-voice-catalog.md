# Google Gemini TTS 声音目录与选角规则

来源：Google Gemini API speech-generation 与 Google Cloud Gemini-TTS 文档。提交前仍需检查 provider 当前 schema；Google 特征标签不等于年龄保证。

## 30 个预置声音

| Voice | Gender | Google trait |
|---|---|---|
| Achernar | Female | Soft |
| Achird | Male | Friendly |
| Algenib | Male | Gravelly |
| Algieba | Male | Smooth |
| Alnilam | Male | Firm |
| Aoede | Female | Breezy |
| Autonoe | Female | Bright |
| Callirrhoe | Female | Easy-going |
| Charon | Male | Informative |
| Despina | Female | Smooth |
| Enceladus | Male | Breathy |
| Erinome | Female | Clear |
| Fenrir | Male | Excitable |
| Gacrux | Female | Mature |
| Iapetus | Male | Clear |
| Kore | Female | Firm |
| Laomedeia | Female | Upbeat |
| Leda | Female | Youthful |
| Orus | Male | Firm |
| Puck | Male | Upbeat |
| Pulcherrima | Female | Forward |
| Rasalgethi | Male | Informative |
| Sadachbia | Male | Lively |
| Sadaltager | Male | Knowledgeable |
| Schedar | Male | Even |
| Sulafat | Female | Warm |
| Umbriel | Male | Easy-going |
| Vindemiatrix | Female | Gentle |
| Zephyr | Female | Bright |
| Zubenelgenubi | Male | Casual |

## 总控筛选

1. 性别是硬过滤；`audio_profile` 不得用于纠正选错的基础 voice。
2. trait 是候选排序信号：动作主角优先 `Clear / Smooth / Even`；权威命令可试 `Firm`；疲惫近讲可试 `Breathy`；受损或年长感才试 `Gravelly`。
3. `Informative` 优先调度员/旁白；`Upbeat / Excitable / Lively` 不默认用于危机短剧；`Friendly / Easy-going / Casual` 需与人物关系匹配。
4. Google trait 不描述全部年龄、共鸣位置或中文听感。总控必须生成 3 个同句候选并试听，不能仅看标签自动锁定。
5. 用户否定的 voice 进入该角色 `rejected_provider_voices`，后续不得再次自动选择。

## 表演控制

Gemini TTS 支持自然语言提示控制 style、tone、accent、pace。稳健提示包含：

- Audio Profile：角色核心声音身份、年龄感、职业与质感；
- Scene：物理环境和情绪氛围；
- Director's Notes：呼吸、节奏、咬字、强弱和口音；
- Sample Context：说话前发生了什么；
- Transcript：只放实际台词；
- Audio tags：控制局部语气或非语言声音。

原生 Google Gemini TTS 可在 transcript 中使用英文 tags。Google 文档列出的常见 tags 包括：

`[amazed] [crying] [curious] [excited] [sighs] [gasp] [giggles] [laughs] [mischievously] [panicked] [sarcastic] [serious] [shouting] [tired] [trembling] [whispers]`

标签不是封闭枚举；可以测试 `[reluctantly]`、`[very fast]`、`[very slow]` 等自然语言标签。一次短句只使用 1–2 个核心表演意图，避免互相冲突。此规则只适用于已验证会消费标签而不会朗读标签的接口。

## KIE wrapper 当前约束

KIE 的 `google/gemini-3-1-flash-tts` 当前把部分导演控制收敛为枚举：

- `style`: `Vocal Smile | Newscaster | Whisper | Empathetic | Promo/Hype | Deadpan`
- `pace`: `Natural | Rapid Fire | The Drift | Staccato`
- `accent`: `Neutral | American (Gen) | American (Valley) | American (South) | British (RP) | British (Brixton) | Transatlantic | Australian`

角色所需情绪不在枚举时，选择最近且不冲突的枚举，把精确表演写进 `audio_profile`、`scene` 和 `sample_context`，再生成候选试听。KIE wrapper 的 `dialogue_turns[].text` 只允许最终台词；不得写 transcript audio tag。只有独立能力测试证明某版 KIE schema 会消费标签且不会朗读，才可对该已记录版本例外启用。
