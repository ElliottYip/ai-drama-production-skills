---
name: ai-manjus-production
description: Prepare an authorized AI vertical-drama project from source and screenplay through approved previs, locked assets/audio, and generation-ready shot contracts. Use for pre-generation orchestration; delegate provider workflow execution and generated-media QC to their dedicated skills.
---

# AI 漫剧生成前总控

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

只维护生成前真相源、阶段状态和提交许可。不编译 H3 workflow，不解释摄影标签能力，不计算视频指标，不实现 watcher，也不审生成结果。

## 生成前流水线

1. 确认授权、原文范围和改编边界。
2. 用 `ip-drama-adapter` 与 `screenplay-director-rag` 锁定剧本、唯一 `DIA-*` 和剧情事件。
3. 锁定结构化分镜、场景覆盖、相邻镜头 handoff 和导演预演；第一集预演未批准前不正式生成。
4. 将人物、服装、场景、关键道具和声音写入 registry，以稳定 ID、版本、路径和 SHA256 锁定。
5. 为每镜生成批准首帧、锁定音频和镜头合同；运行现有资产、声音、预演与连续性验证器。
6. 运行下面两个提交硬门。通过后交给 `drama-generation-controller`；生成后交给 `drama-qc-gate`。

## 唯一新增的两个提交硬门

运行：

```bash
python3 scripts/validate_shot_submission_contract.py <contract.json> \
  --first-frame-image <first-frame.png> \
  --first-frame-observation <first-frame-observation.json>
```

退出码非零不得调用 provider。

### 本镜资产闭世界

`allowed_entities = present_cast ∪ visible_props ∪ {location}`。上传资产和生成条件中的实体必须是其子集。本集其他锁定资产也不得进入本镜请求。首帧和锁定音频是输入载体，不作为额外剧情实体。

### 首帧动作起点

镜头合同先声明 `action_subject_type=prop|performer`。道具动作记录 `active_prop`、`prop_motion_expected=none|once`、起止支撑状态、初始手接触、手数和具体动作；人物表演记录 `active_performer` 与一个可观察身体动作，并把受保护道具声明为 `prop_motion_expected=none`。禁止把“接受、反应、准备”等抽象人物意图编译成道具移动。初态等于终态时，不得编译 `moves once`，除非另有可观察且不同的起止朝向。

同时记录实际首帧 `first_frame_sha256`。独立查看该哈希对应的真实图片，只输出首帧可观察字段到 `first-frame-observation.json`；验证器现场重算图片哈希后再与合同比较。不得把动作合同字段复制成 `first_frame_state` 充当观察结果。已手持不能再编译“接近并拿起”；双手持有不能编译为单手动作。失败立即 BLOCK 并返回首帧或镜头合同。

只接受 `shot-submission-contract-v3`。旧 schema、缺少首帧哈希或缺少独立观察回执时必须重新编译，不得沿用旧 PASS。

## Prompt 边界

镜头合同只表达一个镜头、一个动作主体、一个连续动作及必要的受保护道具状态。不要在总控层追加 `no orbit/no spin/no reframe` 等 provider 补丁；provider 能力和生成后违规由专门 Skill 处理。

允许导演合同声明有戏剧功能的表演停顿，例如听、判断、等待或施压；停顿不是必须填满的动作。不要为防低运动而增加无动机动作，也不要设置按秒动作配额。生成后由 `drama-qc-gate` 区分自然表演性静止与编码停住、精确重复或停住后跳变。

## 状态与回执

生成前状态只由确定性验证器推进。回执绑定 episode、revision、输入哈希、检查、失败责任方和 next_state。缺失或哈希过期即停止提交。总控只保留阶段级回执，不为每个机械检查写一份解释文档。

按需读取现有状态机、预演、连续性、资产和声音 references；不要预载全部文件。
