# 音频桥接调度

## One shared sound plan

`00_项目上下文/音频圣经与桥接表.md` is the only place that defines BGM, SFX, ambience, and bridge assets. Prompts and edit plans cite IDs; do not write unnamed “紧张 BGM” or “一声音效”.

### 剧集级音乐模式

- 默认 `music_mode: none`。末日短剧可以只用雨声、警报、机械声、引擎和房间底噪建立压力。
- 如使用 BGM，必须在剧集声音计划中选择一条连续 `MUS-*` stem，并定义整集 `in / development / out`；不得由单个分镜决定开关。
- 相邻镜头禁止无动机地“这镜有 BGM、下一镜没有”。音乐停止必须对应明确的剧情事件（揭示、冲击、切黑），并在时间线上保留停止理由。
- 分镜 prompt 不生成 BGM；视频模型只生成合理的画内环境声。最终音乐统一在剪辑阶段配置。

| ID type | Purpose | Example |
|---|---|---|
| `MUS-*` | licensed/approved music stem or cue | `MUS-TENSION-01` |
| `SFX-*` | discrete effect | `SFX-METAL-HIT-01` |
| `AMB-*` | room/weather/vehicle ambience | `AMB-RAIN-SERVICE-01` |
| `BRG-*` | reusable edit bridge recipe | `BRG-RAIN-TO-ENGINE-01` |

## Per-shot audio fields

Every `E##-S##` record carries:

```text
audio_in: AMB-RAIN-SERVICE-01
dialogue: DIA-E01-003 / VOICE-LY-01
bgm: MUS-TENSION-01@0.25
accent: SFX-METAL-HIT-01@DIA-E01-003:end
audio_out: BRG-RAIN-TO-ENGINE-01
```

当 `dialogue` 是电话、对讲机、广播、录音或隔门对话时，必须额外声明 `source_anchor` 和 `source_processing_profile`。锨点在该声源第一句之前对观众可感知，处理效果持续到该声源结束。字幕中写角色名不能代替声源设计。

## Bridge recipes

Use a named recipe for every editorial bridge; specify the source, destination, overlap, curve, and dialogue priority.

| Bridge type | Use | Default rule |
|---|---|---|
| `J-cut` | next-scene sound arrives before picture cut | 0.3–1.2s lead; do not mask current dialogue |
| `L-cut` | current sound continues after picture cut | 0.3–1.0s tail; use for reactions/emotion |
| `sound-match` | same rain, engine, alarm, impact, or tone joins different images | retain one continuous ambience bed, change perspective with EQ/level |
| `music-sting` | reveal, reversal, cliffhanger | short accent then leave dialogue headroom |
| `music-riser` | build toward cut | end at cut or impact; never keep an arbitrary loop under a reveal |
| `hard-stop` | threat, shock, cliffhanger | cut music with intent; retain only one motivated room tone if needed |

## Prompt rule

Video prompts may state one to two *diegetic* audible events, for example: “distant rain on metal roof; truck engine idling off screen.” They must not ask the video model to create score, precise transitions, or final dialogue mix. Put that intent in `BRG-*` and the edit plan.

## Mix guardrails

1. Dialogue is always intelligible, but continuous diegetic ambience stays level-stable through spoken lines. Do not automatically duck rain, wind, engine beds, cabin tone, crowd bed, or room tone merely because dialogue starts.
2. Create dialogue headroom with source balance, EQ or dynamic EQ, and peak limiting. Duck BGM and only genuinely competing transient/dense events such as alarms, impacts, sirens, or foreground machinery when intelligibility requires it.
3. Use a consistent recurring motif for each story pressure, not random music per shot.
4. Keep one primary sound event per beat; do not stack alert, impact, score hit, and spoken reveal at the same frame.
5. QC each bridge for click/pop, abrupt ambience reset, audible ambience pumping at speech boundaries, masked dialogue, and wrong emotional cue.

## H3 diegetic audio as a stem

H3 can generate rain, vehicle, footsteps, doors and other diegetic sound, but the standard decoded output is a combined speech-plus-environment track.

1. If the H3 speech track is approved and no external clean voice is needed, retain the combined H3 track.
2. If clean external dialogue replaces H3 speech, do not simply discard the H3 track and lose all ambience.
3. Prefer an H3 ambience-only companion pass with no visible speech and no reference dialogue; extract its audio as an `AMB-*`/`SFX-*` stem.
4. Source separation is an alternative only after checking that speech residue and ambience pumping are acceptable.
5. Mix clean dialogue above the H3 ambience stem while keeping continuous H3 ambience at a constant gain across the line. Do not use dialogue-triggered sidechain compression on rain/engine/room-tone beds by default. Use static gain plus EQ/dynamic EQ if the stem masks consonants; reserve 3–8 dB ducking for BGM or discrete competing events. Inspect the final mix, not only the isolated files.
6. A combined H3 track that fails dialogue ASR is quarantined in full. It cannot be retained quietly as ambience because unintelligible speech residue remains a blocking extra voice. Generate an ambience-only companion pass, use an approved `AMB-*`, or extract only a verified speech-free tail and loop/crossfade it.
