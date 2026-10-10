# 迭代与打包说明 · Packaging notes

## 2026-10-10 · Public snapshot

以 2026-10-10 当前安装快照为准。保留总控、三种分支、故事与提示词模块、执行、质检、剪辑及检索。当前镜头提交检查只接受 shot-submission-contract-v3；各分支是不同制作方式，不是待删除旧版。

A snapshot of the installed family on 2026-10-10: coordinator, three modes, story and prompt modules, execution, QC, editing and retrieval. Shot submission requires shot-submission-contract-v3. The branches are production modes, not obsolete copies.

- 保留当前工作流、测试和配套规范，增加中英文说明。
- 不包含历史备份、缓存、运行凭据和生成产物。
- 此版本是当前安装内容的公开快照，不重建此前的 Git 历史。
- This package is a snapshot of current installed content; it does not reconstruct earlier Git history.

### 公开副本调整 · Public-package adjustments

- 检索库保留三份许可明确的方法资料并重建索引。
- 模型行为记录的项目名和本机路径已匿名化，环境观察不是通用模型基准。
- 预演校验器的个人 FFmpeg 路径改为当前用户主目录。
- The corpus is reduced to three attributed methodology documents and reindexed.
- Project identifiers and local paths in model observations are anonymized; these are environment-specific observations, not general benchmarks.
- The personal FFmpeg fallback now resolves against the current user's home directory.
