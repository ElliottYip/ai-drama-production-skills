# Shared Project Contract

All five skills use a single project root. Never write outputs outside it.

## Required folders

`00_项目上下文`, `01_剧本`, `02_分镜与提示词`, `03_图片母资产`, `04_视频镜头`, `05_声音`, `06_剪辑工程`, `07_成片`, `08_质检与返工`.

## Stable IDs

- Characters: `CHAR-*`; costumes: `COST-*`; locations: `LOC-*`; props: `PROP-*`; voices: `VOICE-*`.
- Dialogue: `DIA-E##-###`; scenes: `E##-S##`; images: `IMG-E##-S##-v##`; video: `VID-E##-S##-v##`.
- A record may reference an ID but may not redefine it outside `00_项目上下文`.

## Status flow

`draft → script_ready → prompt_ready → generating → qc_passed → edit_ready → exported → final_qc_passed`.

Do not advance across a status gate without the named artifact.
