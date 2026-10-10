# Existing Component Integration Map

This package does not modify or replace the following skills; it prepares their inputs and registers their outputs.

| Project gate | Existing capability | What the integrated package supplies | What it records afterwards |
|---|---|---|---|
| Direction | `director-storyboard-github-v3` | approved script, asset IDs, style package | shot IDs, prompt sheet, reference mapping |
| Still assets | image-generation/KIE handoff | master-asset prompts and destination IDs | master local file paths and versions |
| Video | H3 browser handoff | passed image references, per-shot action prompt, shot duration | task ID, clip ID, local path, status |
| Edit | `hyperframes` and `media-use` | passed clips, `DIA-*`, `VOICE-*`, sound cues | edit list, voice files, SRT/ASS, exports |
| Diagnosis | `generation-quality-diagnosis` | failed clip, reference IDs, defect report | retry recommendation and new version ID |

Use the tool-specific instruction set for provider details, authentication, and rendering. Keep project facts, IDs, asset ownership, and archive paths in this integrated package.
