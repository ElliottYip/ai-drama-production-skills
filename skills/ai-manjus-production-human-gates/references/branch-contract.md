# Human-gates branch contract

## Canonical imports

Resolve `ai-manjus-production` in the same skills root first, falling back to the installed sibling only if absent. Record canonical path, `SKILL.md` SHA256, and manifest schema version. Read:

- `references/director-narrative-control.md`
- `references/director-previs-workflow.md` (canonical asset ledger/binding fields)
- `references/spatial-continuity-gate.md`
- `references/intershot-continuity-contract.md`
- `references/shot-compiler-contract.md`
- `references/h3-prompt-contract.md`
- `references/tts-audio-compiler.md`
- `references/audio-bridge-direction.md`
- `references/subagent-blind-final-review.md`
- `references/skill-family-architecture.md`

Run the canonical `scripts/validate_intershot_continuity.py` at plan and submit stages.

## Four and only four planned gates

- `GATE-1`: story/adaptation contract after automated cold review.
- `GATE-2`: full director previs and inter-shot handoffs before paid asset/video generation.
- `GATE-3`: reusable assets, voices, spatial plans, and per-shot first frames before video batch.
- `GATE-4`: continuous AV-reviewed edit before release.

An error or missing authorization is a blocker, not a fifth creative gate.

## Continuation provenance

At GATE-2 the user approves the intent to continue a shot. The actual input does not exist until the previous clip is rendered. At submission, `continuous_extension` requires the prior clip's **actual tail frame** and full provenance. Storyboard art or a regenerated lookalike cannot satisfy it.
