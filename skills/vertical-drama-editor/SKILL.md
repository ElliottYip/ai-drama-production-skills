---
name: vertical-drama-editor
description: Assemble QC-approved AI-drama shots into a 9:16 episode with aligned TTS dialogue, captions, music, sound effects, and export manifests. Use when a vertical-drama episode has approved video assets and a shared script/voice profile but needs an edit decision list, subtitles, or final exports.
---

# Vertical Drama Editor

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

Own only `EDIT_LOCKED`. Edit approved sources; never invent missing plot facts or unplanned dialogue.

## Minimal input

Read the director receipt, QC-passed clips, official `DIA-*` source, locked audio manifest, bridge list and audio bible. Do not read the novel or provider prompts unless diagnosing a declared generation failure.

## Required output

Write the edit list, bridge list, audio timeline, SRT/ASS, subtitle reconciliation report, export manifest and preview inside `06_剪辑工程/E##/`; final candidates go only to `07_成片/`.

## 隔离诊断预览

测试批次结束、停止或进入 `capability_blocked` 时，即使正式覆盖不完整，也必须自动输出诊断预览。它不是 `EDIT_LOCKED` 成片，可读取该批次全部 provider 输出，但必须：

- 每段烧录 `shot_id`、`admitted/rejected/quarantined/blocked`、媒体 SHA256 前缀和简短原因；整片持续显示 `DIAGNOSTIC — NOT FOR FINAL` 水印。
- 写入 `06_剪辑工程/E##/diagnostic/`，并生成逐段索引 JSON；不得写入 `07_成片/`，不得出现在正式 EDL 或可复用资产清单。
- rejected/quarantined 只用于让用户看见模型结果和失败位置，不能因进入诊断预览而晋升为 admitted。
- 使用原始审核音轨，或在已验证音频哈希时贴回锁定对白；必须标明音频来源。未知人声不得伪装成正式对白。

诊断预览属于批次终态的必需回执。没有完整正式成片时，不能只返回日志或状态 JSON。

## Edit lock checks

1. Every cut establishes context, reveals a required fact, shows choice, or delivers consequence. Preserve cause/effect and allow each spoken line to finish before its cut-safe tail.
2. Use only QC-passed `VID-*`. Missing story evidence returns to Story/Direction; the editor may use only pre-approved `BRG-*`.
3. Official audio and subtitle text come from `DIA-*`. Build a machine-readable ledger: `DIA → audio → timeline in/out → subtitle cue → rendered verification`.
4. The `DIA-*` sets in script, official audio, timeline and captions must be exactly equal. Missing, duplicate, empty, truncated or out-of-shot items are blocking.
5. Preserve H3 diegetic ambience and physical continuity. Normal environment beds do not duck for speech; only competing music/alarms/transients may locally yield.
6. Export 9:16 preview, then run silent, audio-only and full-view checks against the director's cold-viewer recap. Report gaps; do not patch them invisibly.
7. Treat every interval outside registered `DIA-*` windows as speech-forbidden unless a declared `SFX-*` vocalization exists. Run VAD/ASR or complete human listening on the final mix; unknown language, hallucinated speech, extra speakers or speech residue is blocking.
8. Never use an H3 combined track as ambience merely because its prompt said “no dialogue”. Accept it only after no-speech verification, source separation QC, or an independently generated ambience-only pass. Otherwise replace it with approved `AMB/SFX-*` stems.
9. Silent viewing must also verify physical geography: scale, ingress/egress, driving position, screen direction and character path. Spatial impossibility returns to Direction/Generation, not advisory QC.

The edit receipt contains source hashes, DIA set comparison, duration, narrative checks, unresolved items, approval and artifact paths.
