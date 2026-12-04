# AI 漫剧制作工作流

**工作流基线** 2026-10-10 UTC+8（`b8e125b`）。**工程验证** 2026-12-03（洛杉矶），覆盖套件契约和各模块的回归脚本。可在仓库根目录运行 `make verify`。模型行为库的 last_verified 为 2026-08-12；各记录只适用于所列模型版本与场景。TTS 能力表缺少逐项实测日期。

把故事改编、分镜、人物资产、声音与生成任务组织成可追踪的制作流程。各阶段有明确输入、交付物和检查条件，便于持续制作、定位问题与安排返工。

**中文** · [English](README.en.md)

由叶轶伦在实际项目中持续迭代，整理当前可分享的工作流、辅助脚本与参考资料。保留已有来源和许可，具体说明见 [NOTICE](NOTICE.md)。

## 可以做什么

- 生成前锁定剧本、对白、资产、声音和首帧。
- 总控、服务执行和素材质检分工明确。
- 完整流程、轻量版、人工审核版与图片漫剧共享核心规范。
- 记录模型行为、失败原因与返工方法，绑定输入版本。

## 工作流程

故事与剧本 → 分镜与资产 → 声音与首帧 → 生成执行 → 质检 → 剪辑与成片审核

## 开始使用

先安装下方依赖，再复制 Skills。已有同名版本时请先备份；套件中的目录保持同级。

```bash
git clone https://github.com/ElliottYip/ai-drama-production-skills.git
cd ai-drama-production-skills
mkdir -p ~/.codex/skills
cp -R skills/* ~/.codex/skills/
```

在新会话中调用：

```text
使用 $ai-manjus-production，把我提供且有权使用的故事整理为 60 秒竖屏漫剧。先准备剧本、对白、分镜、资产和声音方案，检查通过后再进入生成与质检。
```

## 运行要求

十个 Skills 作为同级目录安装。合同与多数检查使用 Python 3.10+；媒体验证需要 FFmpeg/ffprobe。KIE、H3、Qwen3-TTS、对象存储与剪辑工具按所选路径配置，不附带模型权重或推理服务器。

[详细配置与检查命令](docs/USAGE.md)

## 模块导航

- [ai-manjus-production](skills/ai-manjus-production/SKILL.md)
- [ai-manjus-production-lite](skills/ai-manjus-production-lite/SKILL.md)
- [ai-manjus-production-human-gates](skills/ai-manjus-production-human-gates/SKILL.md)
- [ai-manjus-picture-drama](skills/ai-manjus-picture-drama/SKILL.md)
- [ip-drama-adapter](skills/ip-drama-adapter/SKILL.md)
- [live-action-prompt-director](skills/live-action-prompt-director/SKILL.md)
- [drama-generation-controller](skills/drama-generation-controller/SKILL.md)
- [drama-qc-gate](skills/drama-qc-gate/SKILL.md)
- [vertical-drama-editor](skills/vertical-drama-editor/SKILL.md)
- [screenplay-director-rag](skills/screenplay-director-rag/SKILL.md)

examples/ 提供可改写的任务简报；docs/ 记录配置、检查与版本来源。

## 当前版本

以 2026-10-10 当前安装快照为准。保留总控、三种分支、故事与提示词模块、执行、质检、剪辑及检索。当前镜头提交检查只接受 shot-submission-contract-v3；各分支是不同制作方式，不是待删除旧版。

[迭代说明](CHANGELOG.md) · [验证记录](docs/VERIFICATION.md)

## 使用范围

这是制作工作流与校验工具，不是开箱即用的一键短剧服务。生成结果仍需视觉审核。公开包不包含私人项目素材或完整第三方剧本收藏。
