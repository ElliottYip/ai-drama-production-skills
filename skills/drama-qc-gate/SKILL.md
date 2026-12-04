---
name: drama-qc-gate
description: Run one hash-bound unified admission check for generated drama shots and a separate final-episode review. Use before any generated clip enters editing or an episode is released.
---

# Drama QC Gate

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

Provider completed 永远先进入 quarantine。每个正常镜头只运行一次 `scripts/shot_admission.py`，输出一个 `shot-admission-receipt.json`；逐帧曲线作为附件，仅失败时展开。

## 统一镜头准入

自动检查可解码/时长/媒体 SHA256、最大背景位移、缩放、旋转、内部切镜、精确重复帧、低运动区间和 push-return。不要把“低运动”命名为“冻帧”或直接等同失败。

固定机位采用三段式校准：背景位移不超过 6 px、缩放不超过 1%、旋转不超过 0.5° 时自动通过；超过自动通过线但背景位移不超过 30 px、缩放不超过 2%、旋转不超过 1°，且没有切镜、push-return、translation-return 或跟踪失败时，进入同一个 `review_band`，交给一次完整视觉审核，不得仅凭像素直接拒绝；超过硬拒线或出现上述明确断裂时才硬拒。具体数值必须绑定当前 calibration receipt，不得脱离校准自行放宽。

LLM 一次完整看视频或接触表，只返回：道具数量和身份是否稳定；是否新增人物、手或物体；动作是否只发生一次；最终支撑关系是否正确。

```json
{"technical_pass":true,"fixed_camera_pass":true,"prop_lock_pass":true,"action_pass":true,"admitted":true}
```

`admitted = technical_pass AND fixed_camera_pass AND prop_lock_pass AND action_pass`。任一失败即 rejected，禁止进入剪辑；不要为推镜、旋转、切镜和冻帧建立独立状态机。

用户确认、override、人工“算通过继续”不是 QC 结果，也不能绕过任一字段。历史 override 只能作为审计输入；发现后必须撤销其释放状态、保留原始回执，并按原媒体 SHA256 重新进入同一准入门。

## 硬拒绝与复核带

技术阈值必须绑定已批准正样本和已知违规负样本的 calibration receipt，不得把未经校准的单一像素/帧数阈值写成永久真理。

- 解码/哈希/时长失败、内部切镜、明显旋转或缩放、确定的 push-return、编码停住、超硬拒线精确重复帧，或低运动后发生跳变属于确定性硬拒绝。处于自动通过线与硬拒线之间的自然机位漂移进入 `review_band`，不得直接写拒绝回执；明确硬失败才不调用道具/动作语义审核。
- 单纯低运动不是失败。超过校准边界且无上述硬违规时进入 `review_band`；一次完整视觉复核只追加判断：停顿是否属于听、判断、等待或施压等连续表演，是否仍有自然呼吸/眼神/衣物或环境微动，停顿前后动作是否连续。三项通过即可把 `fixed_camera_pass` 判为 true；缺项保持 `null` 和 `quarantine_qc`。
- 不要求人物持续动作，不设置“每几秒必须动一下”的配额。有意义的表演性静止可以通过；整幅画面编码停住、精确重复或停住后突然切镜/跳变仍拒绝。
- `review_band` 仍写入同一个 `shot-admission-receipt.json`，不得建立第二套状态机。回执记录原始指标、校准版本、复核结论和证据时间戳。

审核服务超时、HTTP 524、空响应或无效 JSON 不属于素材语义失败。保持 `quarantine_qc`，把未审核字段记为未知并只重跑同一媒体哈希的审核；不得生成伪造的 false，也不得消耗 provider 生成重试。使用递增退避，最多三次或累计十五分钟，以先到者为准；仍不可用则写 `reviewer_unavailable`、停止该批次并触发隔离诊断预览，禁止无限循环。只有完整技术与语义 QC 都返回有效结果后，才计算 admitted。

回执只保留 `input_contract`、`runtime`、`technical_qc`、`visual_qc`、`decision`。剪辑器只消费 `decision.admitted=true` 且媒体哈希一致的文件。

策略或校准版本变化后，旧回执不得短路新门。先把旧 `shot-admission-receipt.json`、技术 QC 和语义失败记录移入同目录审计归档，再用同一媒体哈希重算；不得删除历史证据、不得把旧 `admitted=true` 继承到新策略。

## Final QC

镜头准入不替代最终成片的对白/字幕集合、ASR/VAD、环境声连续、完整视听和独立结构审核。最终审核单独执行，但不得回写镜头准入事实。
