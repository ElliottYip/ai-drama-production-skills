# AI 漫剧项目文件契约

## Folder tree

```text
<项目名>/
├── 00_项目上下文/       # 全项目唯一事实来源
├── 01_剧本/             # 剧本、台词、字幕源
├── 02_分镜与提示词/     # 分镜、KIE/H3 提示词、镜头清单
├── 03_图片母资产/       # 角色、服装、场景、道具母资产
├── 04_视频镜头/         # 每集原始生成与质检通过镜头
├── 05_声音/             # TTS、BGM、SFX
├── 06_剪辑工程/         # 剪辑单、字幕、配音清单、工程文件
├── 07_成片/             # 预览与发布候选
└── 08_质检与返工/       # 镜头与成片质检、返工单
```

## ID rules

| Entity | ID |
|---|---|
| character/costume/location/prop/voice | `CHAR-*` / `COST-*` / `LOC-*` / `PROP-*` / `VOICE-*` |
| dialogue | `DIA-E##-###` |
| shot | `E##-S##` |
| image/video | `IMG-E##-S##-v##` / `VID-E##-S##-v##`; use `VID-E##-S##-P##-v##` when a shot is split for provider duration limits |

Reference an ID instead of copying its data. Definitions live only in `00_项目上下文`.

## Status

`draft → script_ready → prompt_ready → generating → qc_passed → edit_ready → exported → final_qc_passed`.

## Minimum records

Every shot record carries: shot ID, episode, asset IDs, dialogue IDs, prompt version, input references, output ID/path, QC state, and rework target if failed.
