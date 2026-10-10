# 漫剧总控状态机

总控只维护状态、输入合同和验收回执，不亲自把所有专业上下文塞进一个提示词。每次只执行一个阶段；阶段通过后写回执，下一阶段只读取回执与自己的最小输入。

| 状态 | 唯一负责人 | 最小输入 | 唯一主要输出 | 必须通过 |
|---|---|---|---|---|
| `CONTEXT_READY` | 总控 | 授权、正文、项目圣经 | `生产状态.json` | 事实源/授权/风格明确 |
| `STORY_LOCKED` | ip-drama-adapter | 正文、圣经 | 剧本、字幕源、剧情事件图 | 完整性、因果、动机、结果、钩子 |
| `STORYBOARD_LOCKED` | live-action-prompt-director | 锁定剧本、事件图 | structured storyboard | 每镜剧情功能、资产 ID、空间起止状态、对白与时长 |
| `PREVIS_RENDERED` | vertical-drama-editor | structured storyboard、占位资产、临时音频 | animatic + manifest | 时长、字幕、对白和镜头顺序可播放 |
| `PREVIS_AV_REVIEWED` | 校准视听模型 | animatic MP4 | 视听导演回执 | 完整音视频、逐段转写/情绪/节奏/字幕/叙事；校准证明有效 |
| `PREVIS_APPROVED` | 自动联合门 | 视听回执 + 硬指标 + Subagent结构回执 | 预演批准证明 | 三方证据一致，无 blocking |
| `ASSETS_LOCKED` | 总控+图片资产 | 批准 storyboard 的资产需求 | registry + master | 角色/服装/主场景/道具/声音全解析 |
| `DIRECTION_LOCKED` | live-action-prompt-director | 批准 storyboard、registry | 镜头合同、H3适配包 | 每镜新知、桥接、资产绑定、音频路线 |
| `VOICE_CAST_LOCKED` | 总控音频编译 | `VOICE-*`、角色形象、试镜句 | 三候选与可听选声回执 | 中文、性别年龄、贴脸、真人感、情绪和语速 |
| `EPISODE_MASTER_LOCKED` | 总控音频编译 | 锁声回执、当集 `DIA-*` 与表演计划 | 每角色唯一整集母带、切片和声音流水线回执 | capability 匹配的连续/场景块生成、同声线、错漏/重复/语速/情绪/真实时长 |
| `FIRSTFRAMES_LOCKED` | generation + QC | 镜头合同、master | QC首帧、首帧验收 | 资产/构图/起始状态 |
| `VIDEO_LOCKED` | generation + QC | 首帧、音频、H3合同 | QC视频、生成回执 | 动作/嘴型/环境声/结束状态 |
| `EDIT_LOCKED` | vertical-drama-editor | QC镜头、音频、字幕源 | 粗剪、SRT/ASS、剪辑回执 | 因果、DIA集合相等、声音连续 |
| `FINAL_QC` | drama-qc-gate | 成片、各回执 | 成片质检 | 三遍冷看、技术、授权 |

## 回执原则

每个回执使用 JSON，只包含：`episode`、`revision`、`author_id`、`reviewer_id`、`input_hashes`、`checks`、`unresolved`、`approved`、`next_state`、`artifacts`。不得复制上游全文。状态由脚本验证回执后推进，作者输出中的 PASS 不具有效力。`approved=false` 时只返回一个责任阶段和具体缺口，不允许下游临时补丁。

普通 Subagent 回执只写 `预演结构审查证明.json`。校准通过的完整 MP4 视听模型写 `预演视听审查证明.json`。联合验证器核对校准、视听转写与情绪、硬指标、结构回执和媒体哈希，才写 `预演批准证明.json` 并进入 `PREVIS_APPROVED`。不得仅凭状态字符串或任一单模型的 PASS 放行。

## 载入矩阵

- 总控常驻只读：`生产状态.json`、项目圣经、当前回执。
- Story 阶段额外读：授权正文、导演叙事控制。
- Assets 阶段额外读：资产需求和风格包。
- Direction 阶段额外读：锁定剧本、registry、镜头合同规则。
- Audio 阶段额外读：`DIA-*`、声音档案、所选 provider 编译规则。
- Generation 阶段额外读：当前批次请求和相应 master；不读整部正文。
- Edit 阶段额外读：剪辑单、QC镜头、正式音频和字幕源；不读生成提示词全文。
- QC 阶段读验收目标和成片，不重新创作。

需要某阶段专有规则时才读取对应 reference。禁止一次加载所有 reference；禁止把 provider 规则带回 Story 阶段。
