# 服务器音效服务合同

音效服务与 H3 / Qwen3-TTS 分离部署、分离进程、分离模型目录和分离任务队列。不改 H3 默认 API，不在 H3 八卡任务运行时加载视频转音频模型。

## 服务角色

| service_id | 默认引擎 | 输入 | 输出 | 启动时机 |
|---|---|---|---|---|
| `sfx-text` | Stable Audio 3 Small SFX | text, duration, seed | WAV ambience/one-shot candidate | CPU 或 H3 空闲时的单卡 |
| `sfx-video` | MMAudio | silent/QC video + text | synchronized WAV | 正式视频完成且 H3 卸载后 |
| `sfx-video-fallback` | FoleyCrafter | silent/QC video + optional text | synchronized WAV | MMAudio 失败时 |
| `source-process` | FFmpeg profiles | locked voice WAV + source profile | derived WAV | 本地或服务器 CPU，随时 |

## 就绪条件

1. 调度器升级已完成，并有可读的 resource-lock / queue API。
2. H3 队列无正式任务，或调度器明确授予 `audio_sfx` 资源槽。
3. `/data` 至少保留 200GB 空闲；具体容量须在目标环境重新检查。
4. 模型、代码和缓存放入 `/data/raft-h3/audio-services/`，不写入 H3 ComfyUI 目录。
5. 绑定 `127.0.0.1`，不直接对公网暴露；调用经现有网关/任务调度层转发。
6. 先跑一条 3–5 秒授权样片，记录峰值显存、时间、哈希、VAD/ASR 和视听同步结果，再纳入正式路由。
7. 代码目录或 ComfyUI 内的 `ldm/mmaudio` 模块不等于服务已部署。就绪回执必须同时证明可执行入口、完整模型权重、权重来源/许可和一次非静音 WAV 成功输出；缺任一项时路由状态必须为 `UNAVAILABLE`，总控不得把噪声/正弦占位或空目录记为正式音效。

## 任务合同

```json
{
  "request_id": "sfx-...",
  "engine": "stable-audio-small-sfx | mmaudio | foleycrafter",
  "input_video": null,
  "prompt": "continuous rain on a metal awning, no voices, no music",
  "duration_sec": 8,
  "seed": 0,
  "speech_policy": "no_speech",
  "music_policy": "no_music",
  "output_format": "wav",
  "project_asset_id": "AMB-..."
}
```

输出回执必须包含 engine/version/commit、模型权重来源和许可、输入哈希、prompt、seed、runtime、peak VRAM、输出哈希、VAD/ASR、审核状态和项目资产 ID。

## 示例项目 E01 流程检查

服务器升级完成后按以下顺序：

1. 检查调度器、队列、GPU 锁和磁盘。
2. 部署/health-check `sfx-text`，生成雨声与工作室底噪候选。
3. 锁定正式 Nano Banana 角色、场景和首帧。
4. 调度 H3 八卡生成；不并行跑 MMAudio。
5. H3 解码音轨只做 ASR/QC，不直接取得最终人声所有权。
6. H3 释放后调度 MMAudio，为脚步、衣料、门锁等生成同步 Foley。
7. 混入锁定 Qwen 对白、声源处理、环境 stem 和 Foley；无 BGM。
8. 运行 DIA 集合、ASR、额外人声、停顿、字幕、空间和完整 MP4 视听审核。
