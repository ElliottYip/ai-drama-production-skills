# Qwen3-TTS 独立部署路线

使用官方 Qwen3-TTS，并与 H3/ComfyUI 环境隔离。不得把依赖安装进 H3 venv，不得修改生产默认路由。H3 最高配置会占用 8 张 GPU，因此 Qwen3-TTS 不作为常驻 GPU 服务；它是 H3 之前的离线批处理阶段。

## 选择

- 首轮声音质量与情绪测试：`Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`。
- 需要自然语言设计新角色声线：`1.7B-VoiceDesign`，批准样本后保存 WAV 与哈希。
- 需要跨集复用批准声线：默认继续复用已锁定的 `1.7B-CustomVoice` speaker/recipe。只有预置声线无法满足角色身份且 Voice Clone 专项验收通过时，才用 `1.7B-Base` 和批准样本创建 reusable voice clone prompt。
- 资源不足才降级 `0.6B-CustomVoice/Base`；降级必须重新盲听，不能假定等价。

## GPU 时分合同

- 独立根目录：`/data/raft-h3/qwen3-tts/`
- 独立 Python 3.12 环境与模型缓存。
- 当 H3 队列和 8 卡 worker 均未占用时，Qwen3-TTS 临时使用一张 GPU 完成整批试镜/对白。
- 音频完成后退出 Python 进程、卸载模型并复核该卡无 Qwen 进程和显存占用；确认 8 卡可用后才能启动最高配置 H3。
- H3 运行期间禁止启动 Qwen3-TTS。若需补一句对白，等当前 H3 批次完成后再切回音频阶段，不抢卡。
- 不启动常驻 Gradio/API，不接 Generator 默认接口。首轮只提供离线批处理命令或作业脚本。
- 输入显式指定 `language=Chinese`，记录 model、speaker、instruct、seed/生成参数、音频哈希和真实时长。

顺序固定为：`Qwen 批量音频 → ASR/人工验收 → 退出 Qwen → GPU 清场验收 → H3 八卡生成`。

## 角色锁定

每个角色用同一句、同一场景、同一表演意图生成至少三种候选声线。由经校准的音频审核模型按角色性别、年龄感、形象气质、清晰度、自然度、情绪承载和语速区间自动排序；本地 ASR/声学检查剔除错词、重复、静音和异常速度。选中后登记 `VOICE-*`、模型版本、speaker 或 reference WAV、reference transcript、样本哈希和语速区间，后续不得重新自由选声。用户反馈可覆盖选角并写入模型经验库，但不是每批必经步骤。

正式对白按 `references/qwen3-tts-production.md` 使用场景块母带模式。不要把“批量调用”误写成“整集单次连续生成”。
