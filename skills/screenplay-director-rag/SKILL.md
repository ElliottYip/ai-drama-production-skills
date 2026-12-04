---
name: screenplay-director-rag
description: Retrieve legally reusable screenplay and teleplay evidence for scene bridges, episode setup, dialogue rhythm, subtext, action-reaction, reversals, hooks, and visual exposition. Use while adapting a story, repairing a confusing transition, naturalizing dialogue, building a structured storyboard, or reviewing director previs; do not use it to imitate a specific living writer or copy dialogue.
---

# 剧本导演 RAG

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

把本 Skill 当作案例检索器，不当作新的总控或规则库。它提供可追溯的剧本片段和抽象技法；项目的事实、人物、对白与授权仍以项目自身真相源为准。

## 三层检索

每次调用必须只选择一层，禁止用一份宽泛结果同时声称解决故事、对白和节拍：

| layer | 解决什么 | 必须修改的项目产物 | 不负责 |
|---|---|---|---|
| `scene` | 进入、交易、逼迫、反悔、揭晓、桥接、连续场景覆盖、动作—反应 | 场景因果链、场景块、主机位/叙事特写选择、handoff、可见物权或关系变化 | 中文措辞、provider prompt |
| `dialogue_zh` | 中文口语、关系、潜台词、抢话、停顿、对手刺激与即时意图 | `DIA-*` 正文和逐句表演意图 | 镜头调度、H3 格式 |
| `shortform_beat` | 10–15 秒信息单元、转折触发、结果与钩子 | 节拍表、每段观众新知、转折动作和时间预算 | 具体台词、模型故障规避 |

`dialogue_zh` 只接受 `language=zh` 或明确标注可迁移为中文口语机制的命中；后者必须写 `cross_language_mechanism=true`，不得把英文台词当作中文对白质量证据。`shortform_beat` 若没有明确短时长结构证据必须返回 `NO_EVIDENCE`。

## 检索

1. 把问题写成“当前情境 + 缺失功能 + 期望效果”，例如：`送货结束后突然进入古董店，缺少抵达、跨门槛和注意力转移`。
2. 运行（生产模式固定返回本层 embedding Top 3；`--top-k` 不得改变该数量）：

   `python3 scripts/retrieve.py --layer scene --query "..." --top-k 5 --format markdown`

3. 必须读取排名 1–3 的三条；`chunk_id` 形如 `DOC_ID:0001`。Top 1 必须应用；Top 2–3 分别记录 `applied` 或 `rejected + 具体冲突/不适用理由`，禁止跳过前排去挑顺眼的低排名案例。需要核对命中片段前后文时使用完整 `chunk_id`：

   `python3 scripts/retrieve.py --chunk-id DOC_ID:0001 --context 2 --format markdown`

   如需浏览某一文档开头，才使用不带 `:0001` 后缀的 `document_id`：

   `python3 scripts/retrieve.py --document-id DOC_ID --top-k 8 --format markdown`

4. 保存本次检索的原始 JSON；产出时写明采用的机制、`source_id` 和 `chunk_id`，不要复用人物名、专有设定或连续对白。

## 生产接入

- **Story**：检索 `episode_setup`、`motivation`、`turning_point`、`hook`，再补齐因果链。
- **Storyboard**：检索 `scene_bridge`、`threshold_crossing`、`spatial_entry`、`attention_shift`，生成可拍的进入链。
- **Continuous scene coverage**：同一地点、同一议程、同一笔交易或对峙先编成一个 `scene_block`。检索 `continuous_scene_coverage / master_shot / insert_closeup / cut_motivation`；默认保持一个主机位连续表演，只有物证归属、听者后果、注意力或权力真正改变时才切叙事特写/反应。不得按台词、标点、说话人或“至少三种景别”拆镜。
- **Inter-shot continuity**：当相邻镜头的动作、站位、道具状态或注意力无法自然相接时，把“上一镜尾态 + 下一镜目标 + 当前矛盾”写入查询，检索 `scene_bridge`、`action_reaction`、`prop_business`、`spatial_entry`。输出必须是一条逐步可见的衔接机制，并标明哪些状态需要继承；RAG 不能替代真实尾帧或项目空间合同。
- **Dialogue polish**：检索 `colloquial_dialogue`、`subtext`、`interruption`、`action_reaction`，随后针对本项目人物重写。
- **Previs repair**：只针对盲审发现的具体缺口检索，不让案例反向改变已批准的主线。

每层最多采用 Top 3 中的三个 chunk。Top 1 强制应用；Top 2–3 只有与项目事实冲突、越过该层职责或命中自身 `forbidden_transfers` 时才可拒绝，并须记录理由。检索不到合适证据时明确写 `NO_EVIDENCE`，不得把模型常识伪装成语料结论。

每集锁定 Story 前必须生成 `screenplay_rag_bundle` 回执，三层各有一项，并逐项登记：`query`、原始 `retrieval_artifact/retrieval_sha256`、embedding backend/score/rank、`source_ids`、完整 Top 3 `retrieved_chunk_ids`、逐条 `top3_dispositions[{chunk_id,disposition,reason}]`、`abstract_mechanism`、`before_artifact/before_sha256`、`target_artifact/after_sha256`、`target_anchors`，以及逐条 `applications[{chunk_id,mechanism,target_anchor}]`。运行 `scripts/validate_application_receipt.py`；Top 1 未应用、Top 3 未逐条处置、只有 source ID、没有真实命中和改前/改后证据，均不算使用过 RAG。

相邻视频 prompt 不直接粘贴 RAG 原文。先把命中机制改写为项目自己的 `handoff beats`：上一动作完成到哪里、切点可见什么、下一镜从哪个未完成动作继续、人物/道具/视线如何保持、什么动作禁止重复或撤销；再由生产 Skill 编译为 provider 可见描述。

## 权利边界

- `full_text`：仅限公版、明确 CC 许可或作者明确开放的文本，可进入本地全文索引。
- `catalog_only`：只保存题名、链接、权利状态和人工标注，不抓取正文。
- `excluded`：许可与项目用途不兼容，不进入检索结果。
- 引用只用于内部分析；最终成片不得照搬连续对白。CC BY/BY-SA 来源若直接改编或分发其表达，必须按 `references/source-policy.md` 署名并履行相应许可。

`assets/corpus/sources.jsonl` 是权利清单，`assets/corpus/index.jsonl` 是派生索引。更新语料后运行 `scripts/build_index.py`，再运行 `scripts/validate_corpus.py`。

生产自动检索池只接受 `auto_retrieval=true + production_scope=zh_vertical_short_drama`。当前白名单是：MIT 中文短剧连续场景覆盖、MIT 中文短剧对白方法、MIT 微短剧开场/节拍/钩子。旧英文电影剧本、公版旧剧、任务型客服对话仍留在权利目录供人工研究，但标记 `catalog_only`，不能进入自动生产结果。用 `scripts/refresh_short_drama_sources.py` 从已核验的 MIT 仓库确定性刷新，禁止手工把网页复制进索引。

每个命中自带 `forbidden_transfers`。尤其不得迁移：按一句台词拆一镜、为了多样性强制三种景别、环绕/旋转/呼吸运镜配额、把情绪自动映射成特写、把短剧“快节奏”误译为频繁切机位。
