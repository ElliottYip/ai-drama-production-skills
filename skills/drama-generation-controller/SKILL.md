---
name: drama-generation-controller
description: Execute approved KIE/H3 generation, compile and verify provider workflows, cache runtime capabilities by hash, monitor jobs, and archive outputs without changing story or edit intent.
---

# Drama Generation Controller

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

只负责 provider 能力、workflow 编译、提交、监控和下载。读取批准请求，不加载小说或改写镜头意图。

## 提交合同

1. 运行上游 generation gate，解析锁定资产、首帧、尾帧和音频 SHA256。
2. 用 `scripts/validate_h3_runtime_contract.py` 做一次机械核验；运行时合同必须绑定 `shot-submission-contract-v3` 的合同 SHA，并包含真实 `shot_control`、首尾帧存在性和 workflow 接线。旧 schema 或哈希不一致不得提交。
3. 记录 job_id、prompt_id、workflow/模型版本、耗时、输出路径和 SHA256。Provider completed 只转 `quarantine_qc`。

## H3 能力缓存

以 `router_sha256 + workflow_sha256 + conditioning_node_sha256` 为缓存键。哈希未变时直接读取能力表，不重新搜索代码：

```json
{"<Picture N>":"runtime_reference_if_wired","<Video N>":"runtime_reference_if_wired","<Audio N>":"runtime_reference_if_wired","[Shot N]":"soft_structure","[Static shot]":"soft_text","[Close-up]":"soft_text"}
```

Picture/Video/Audio 只有资产文件、Load 节点和对应 conditioning 连线真实存在时才是 runtime reference；标签文字本身不是证据。

## Workflow 硬断言

- FL2VA：H3 尾帧必须锚定模型合法生成网格的末帧；精确时长交付使用保留两端点的等距重采样。提交前验证 `delivery_resample_source_last_frame == model_conditioned_tail_frame`、`endpoint_inclusive=true` 且 `delivered_last_frame == delivery_resample_target_length - 1`；生成后像素 QC 再核对交付末帧确为指定尾帧。不要直接比较两个不同时间轴的原始帧索引。失败 BLOCK。
- Video reference：文件、Load 节点和 motion-conditioning 连线缺一项即 BLOCKED，不根据 Prompt 中的 `<Video 1>` 推断。
- Reference audio 同理；`native_audio=false` 只断开最终 mux，不删除口型/表演条件。

## Prompt

保持一个镜头、一个动作主体、一个连续动作。先运行 `scripts/h3_shot_policy.py validate-action`：人物表演与道具动作必须分型，抽象 `accept/receive/take` 不能代替可观察动作。用同一脚本编译状态句和选择控制模式：静态受保护道具写 `remains ... throughout`；真正发生可观察变化时才写 `changes once from X to Y`。可保留 `[Static shot]` 作为软提示；不要不断追加摄影禁止词。

固定机位属于硬验收时，或镜头包含已接触道具、多手关系、道具状态变化时，必须使用真实首尾帧 `first_last/FL2VA`，不得只用 `first_frame` 加软摄影标签。首尾帧缺失即返回输入修复。

## 证据对应的定向修复

生成重试必须写入 `retry_of_media_sha256`、失败证据、`changed_fields`、`unchanged_fields` 和预期作用。只接受与失败类型相交的硬变量变化：

- 镜头漂移、切镜或 push-return：修改首尾帧及其对齐、控制模式、时长或摄影合同；只改 Prompt 或 seed 无效。
- 人物、手或道具增删/换身份：修改参考资产集合、裁切、首帧、尾帧、接触关系或本镜可见资产范围；不得只追加否定词。
- 动作重复、初态或最终支撑错误：修改动作起点首帧、目标尾帧、手数、动作合同或拆分方案；不得把同一动作换一种措辞重试。
- 冻帧、时长、编码或重采样失败：修改 workflow、时间轴、时长或交付映射；不得修改剧情 Prompt 伪装成技术修复。
- Provider/容器故障：可重试同一请求；审核 524、超时或无效 JSON 只重跑同一媒体哈希的 QC。

每镜只允许一次基线和一次定向生成修复。提交前机械比较新旧请求；若 `changed_fields` 不包含该失败类型允许的硬变量，拒绝重试且不消耗 provider。第二次仍失败时标记 `capability_blocked`，自动停止其依赖链并触发诊断预览，不创建第三次生成。

## Operator

状态只用 `submitted → generating → quarantine_qc → admitted/rejected → editing → final_qc → completed`；修复中的节点记录 `repairing`，达到止损条件记录 `capability_blocked`。完成事件自动触发下一阶段，不等待聊天确认。用 `scripts/h3_shot_policy.py route-failure` 分类失败并执行上面的硬变量映射。Operator 必须创建并消费修复信号，不能只写 `contract_repair_or_generating` 后等待聊天。

同一 `node_id + media_sha256 + status` 只写一次状态事件；任何 user override 都只记录一次并立即撤销其释放状态，转回同一媒体哈希的准入复核，不得改变 `admitted` 或 suppress blocker。Watcher 断线后按最后持久事件恢复，禁止以高频重复日志充当监控。批次进入终态或 `capability_blocked` 后自动发出诊断预览信号。
