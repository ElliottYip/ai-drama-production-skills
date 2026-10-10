# 使用与配置 · Usage

十个 Skills 作为同级目录安装。合同与多数检查使用 Python 3.10+；媒体验证需要 FFmpeg/ffprobe。KIE、H3、Qwen3-TTS、对象存储与剪辑工具按所选路径配置，不附带模型权重或推理服务器。

Install the ten skills as sibling directories. Most contract checks use Python 3.10+; media checks require FFmpeg/ffprobe. Configure KIE, H3, Qwen3-TTS, storage and editing tools for your production path. Model weights and inference servers are not included.

## 检查入口 · Checks

从仓库根目录执行；替换命令中的示例文件路径。
Run from the repository root and replace example paths with your files.

```bash
python3 skills/ai-manjus-production/scripts/validate_skill_family.py --skills-root skills
python3 skills/screenplay-director-rag/scripts/test_retrieve.py
```

## 工作目录 · Working directory

每个任务使用独立输出目录，保存原始资料、运行配置和审核结果。
Keep source assets, configuration and review records in a separate directory for each task.

[中文示例](../examples/brief.zh.md) · [English brief](../examples/brief.en.md)

## 服务适配 · Provider adapters

references/ 中的 Generator、H3、ZOS 和服务器目录是接口约定与部署示例，不表示本包自带可用服务。按自己的端点、队列、鉴权和模型配置，凭据保留在环境中。
Provider references describe interfaces and deployment examples, not hosted services included in this package. Configure your own endpoints, queues, authentication and model versions.

检索默认使用随包三份方法资料。添加文本前记录来源与许可，再运行 build_index.py。
Retrieval uses the three included documents. Record sources and usage rights before indexing additional text.
