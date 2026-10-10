# 音效生成路由

音频不使用一个模型包办。先按“声源质感、精确瞬态、连续环境、画面同步 Foley”分类，再选择最稳定路由。

## 路由矩阵

| 音频类型 | 默认路由 | 原因 | 备选 |
|---|---|---|---|
| 电话、对讲机、录音、隔门声 | 锁定干声 + `apply_source_processing.py` | 需要保留原台词和声纹，只改变传播质感 | 无；生成模型不得重建该人声 |
| 敲门、门锁、手机震动、开关 | 授权固定音效库 + 剪辑时间点 | 瞬态需精确落在可见动作帧 | Stable Audio Small SFX 生成候选后人工/自动对齐 |
| 雨声、风声、房间底噪、远处交通 | 批准环境库或 Stable Audio Small SFX 连续 stem | 不依赖精确画面节拍，可无缝循环 | H3 ambience-only companion pass |
| 脚步、衣料、道具操作、载具动作 | 正式无声视频 + MMAudio | 需视频条件和时间同步 | FoleyCrafter |
| H3 含台词镜头的原生环境声 | 不直接使用 | combined 音轨可含伪中文/额外人声 | 重跑无人声 companion pass，或用MMAudio/音效库 |

## 资源调度

- H3 使用八卡时，不并行加载 MMAudio/FoleyCrafter。
- MMAudio/FoleyCrafter 放在正式视频生成后的 Audio/Edit 窗口，H3 卸载后再运行。
- Stable Audio Small SFX 可使用 CPU 生成非紧急环境 stem；如切换 GPU，也必须避开 H3 生产时段。
- 所有生成音效都是候选，必须保存 provider/model/license/prompt/seed/hash 后才能进 `AMB/SFX registry`。

## 质检

1. 人声禁区内运行 VAD/ASR；除注册 `DIA-*` 外任何可辨语音都 blocking。
2. Foley 的瞬态必须落在可见动作的允许误差窗内。
3. 环境 stem 在镜头切换处不得重启、抽吸或因对白开关降低总响度。
4. 生成音频含不明人声、乱语、突然音乐或与画面不符的物体声时整段拒收。
5. 正式发布前必须核对模型权重、训练数据声明和项目需要的商用权利。

## 当前推荐栈

- 视频同步 Foley：MMAudio，FoleyCrafter 备选。
- 文本环境声/短音效：Stable Audio 3 Small SFX。
- 声源质感：FFmpeg 确定性处理档案。
- 现有 H3 原生声：只接收无人声 companion pass 或通过无语音验证的片段。
