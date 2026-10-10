# 模型行为经验库（自动生成视图）

> 不要手工编辑本文件。真相源是 `knowledge/model-behaviors.jsonl`，由 `scripts/render_model_behavior_memory.py` 生成。
>
> confirmed 且置信度≥0.85的记录可用于 AUTO_FIX；candidate 只能触发 MICRO_TEST；deprecated 不召回。

## 使用边界

- 这里只记录模型或编译器的可复现失败。
- 正常生产流程写在合同/schema/scripts，不写成经验。
- 项目审美和偏好写在项目圣经，不进全局经验。
- 单次随机失败保留为candidate，不直接增加硬规则。

## 已确认

### MB-001: `speech_too_slow`

- status: `confirmed`
- provider/model: `Qwen3-TTS / 12Hz-1.7B-CustomVoice`
- stage: `audio`
- trigger: `{'scene_emotion': ['urgent', 'emergency'], 'punctuation_any': ['……', '...', '......']}`
- mitigation: `replace_ellipsis_with_semantic_breaks`
- confidence: `0.96`
- last_verified: `2026-08-12`
- regression_test: `test_urgent_ellipsis`
- evidence:
  - 末日房车 E01: 1.87字/秒；改写后3.04秒

### MB-002: `chinese_semantics_corrupted`

- status: `confirmed`
- provider/model: `MiniMax H3 / Ref2VA-FL2VA-pruned_int8`
- stage: `video`
- trigger: `{'reference_audio': True, 'final_audio_source': 'h3_combined'}`
- mitigation: `use_reference_wav_for_motion_then_restore_same_locked_wav_and_quarantine_h3_speech`
- confidence: `0.99`
- last_verified: `2026-08-12`
- regression_test: `test_h3_reference_audio_ownership`
- evidence:
  - 末日房车 E01: H3输出ASR为随机同音汉字，用户确认像中文但不是中文

### MB-003: `voice_misidentified_as_narrator_or_person`

- status: `confirmed`
- provider/model: `story-audio-compiler / v1`
- stage: `story`
- trigger: `{'voice_route': 'system_or_unanchored_offscreen', 'addresses_visible_character': True}`
- mitigation: `bind_fact_to_natural_speaker_and_require_source_anchor_before_first_reply`
- confidence: `0.97`
- last_verified: `2026-08-12`
- regression_test: `test_offscreen_reply_requires_source_anchor`
- evidence:
  - 末日房车 E01: 用户认为旁白在与主角说话
  - 借脸 E01: 电话角色以干声混入，听感像无来源旁白

### MB-004: `subtitle_overflow_or_bad_reading_rhythm`

- status: `confirmed`
- provider/model: `ASS subtitle compiler / v1`
- stage: `edit`
- trigger: `{'subtitle_split': 'uniform_time', 'long_dialogue': True}`
- mitigation: `split_by_semantic_phrase_then_measure_rendered_font_bounds`
- confidence: `0.98`
- last_verified: `2026-08-12`
- regression_test: `test_subtitle_render_width`
- evidence:
  - 末日房车 E01: 用户反馈字幕溢出

### MB-005: `random_bgm_starts_and_stops`

- status: `confirmed`
- provider/model: `edit-audio-compiler / v1`
- stage: `edit`
- trigger: `{'music_scope': 'per_shot'}`
- mitigation: `default_music_none_or_one_episode_level_continuous_stem`
- confidence: `0.99`
- last_verified: `2026-08-12`
- regression_test: `test_episode_music_scope`
- evidence:
  - 末日房车 E01: 用户确认分镜级BGM断裂

### MB-007: `stale_duration_and_pace_false_failure`

- status: `confirmed`
- provider/model: `tts-qc-compiler / v1`
- stage: `qc`
- trigger: `{'audio_replaced_after_manifest': True, 'derived_metrics_source': 'manifest'}`
- mitigation: `recompute_duration_and_chars_per_second_from_locked_dialogue_and_current_wav`
- confidence: `0.99`
- last_verified: `2026-08-12`
- regression_test: `test_replaced_wav_recomputes_metrics`
- evidence:
  - 借脸 E01: 旧manifest导致误判；重算10.08s/3.17字每秒后通过

## 候选

### MB-CAND-006: `leading_nonlexical_voice`

- status: `candidate`
- provider/model: `Qwen3-TTS / 12Hz-1.7B-CustomVoice`
- stage: `audio`
- trigger: `{'emotion_any': ['urgent', 'surprised', 'breathless'], 'forbid_leading_nonlexical': False}`
- mitigation: `require_first_audible_event_to_be_first_character_and_forbid_breath_laugh_sigh_filler`
- confidence: `0.68`
- last_verified: `2026-08-12`
- regression_test: `sample_qwen_leading_nonlexical_10`
- evidence:
  - 借脸 E01: 首轮ASR在正文前出现哈哈；定向重试后消失

### MB-CAND-008: `model_ignores_exact_pause_duration`

- status: `candidate`
- provider/model: `Qwen3-TTS / 12Hz-1.7B-CustomVoice`
- stage: `audio`
- trigger: `{'precise_pause_instruction': True, 'pause_contract_required': True}`
- mitigation: `measure_current_wav_and_compress_only_excess_silence_without_time_stretching_voiced_audio`
- confidence: `0.72`
- last_verified: `2026-08-12`
- regression_test: `test_pause_contract_compilation`
- evidence:
  - 借脸 E01: 指令句间约0.25秒，实际出现0.74/0.52/0.91/1.33秒静音；编译后收敛到0.12-0.24秒且ASR语义保留
# 本批新增候选经验（2026-08-13）

- `stage=storyboard/assets/generation`, `trigger=same_location_dialogue_coverage`：若镜头编译只读取 `visible_speaker`/对话双方而不读取场景 `present_cast`，图片和视频模型会在同一空间内持续删除未说话角色，造成“两人变三人再变两人”的低级连续性错误。修复必须回到结构化分镜增加 `present_cast/entry/exit/offscreen_reason` 并做集合守恒；不能靠视频 prompt 临时追加“第三人在场”。状态：candidate，已由《一眼破局》E01 复现，等待三人版首帧与视频验证后升级。
- `stage=voice`, `provider=Qwen3-TTS-1.7B-CustomVoice`, `trigger=short_drama_dialogue_emotional_acting`：锁定预设音色和文字指令可以保证中文与角色性别，但不保证生活化韵律；单次输出可能语气平、停连机械、情绪像播报。正式 Voice lock 必须每角色至少 3 个情绪候选，并由连续视听模型按“真人对话感/情境动机/句内重音”选样；ASR 正确不能替代表演通过。状态：candidate。
- `stage=storyboard/previs`, `trigger=multi_party_transaction_role_ambiguity`：多人交易若直接从双人近景开始，只靠称呼或字幕交代身份，观众会分不清谁卖、谁买、谁拥有场所；即使台词事实正确也会降低剧情可懂性。修复应在首个建立镜头用功能区、货权动作、验货/付款动作和可见入口建立权力关系，再进入近景覆盖。状态：candidate，已由《一眼破局》E01 用户观看复现，等待重制版验证后升级。
- `stage=assets/first_frame`, `provider=Nano Banana`, `trigger=independent_multi_view_location_refs`：多张独立生成的“同类场景”即使名称和风格相同，也不会自动形成同一物理布景；地板、门窗、桌柜和固定摆设会跨镜漂移。必须选定一张无人物 `LOC-MASTER`，由它派生各机位并逐项 QC 固定元素；仅上传单张桌面角度或在 prompt 写“同一场景”不足以锁场景。状态：candidate，已由《一眼破局》E01 v05 首帧整组复现，等待单母版派生版验证后升级。
- `stage=first_frame/rework`, `provider=Nano Banana`, `trigger=full_regeneration_for_local_prop_error`：当已合格首帧只需修正手持物或单一道具归属时，从原子参考整图重生会同时改坏窗户、桌型、房间比例和机位。应以上一张场景合格图为编辑底图，仅允许局部变化，并对背景固定元素做前后比对。状态：candidate，已由《一眼破局》E01 S03 v06→v07 复现，等待局部编辑版验证后升级。
- `stage=edit`, `trigger=ass_font_family_only`：ASS 只写中文字体族名但导出机找不到字体时会出现全方块。正式烧录必须绑定可读的实际字体文件或 `fontsdir`，渲染后 OCR/像素检查至少一条中文；不能只检查字幕文本集合。状态：candidate。
- `stage=audio`, `trigger=synthetic_placeholder_ambience`：低电平噪声与正弦波只能做预演占位，不能记为正式环境声/Foley。正式成片必须使用批准环境资产、Stable Audio/MMAudio/FoleyCrafter 或已验证无人声 H3 companion，并做可听响度/瞬态检查。状态：candidate。
- `stage=audio/deployment`, `trigger=code_without_weights`：发现 Stable Audio 工程目录或 ComfyUI 的 MMAudio Python 模块不能证明音效服务可用；若无完整权重、执行入口和非静音 WAV 回执，必须标记 `UNAVAILABLE`，不能按“服务器已部署音效”继续剪辑。状态：candidate，已在 2026-08-13 服务器核对复现。
