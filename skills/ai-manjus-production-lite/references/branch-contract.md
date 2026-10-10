# Lite branch contract

## Canonical imports

Before production, resolve `ai-manjus-production` in the same skills root first, falling back to the installed sibling only if absent. Record canonical path, `SKILL.md` SHA256, and manifest schema version. Read:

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

Use its `scripts/validate_intershot_continuity.py` for plan and submit stages.

## Compression boundary

The branch may merge artifacts and reduce optional iterations. It may not skip any canonical field that feeds generation or QC. Fields may be embedded in the combined manifest using their canonical names.

## H3 continuation invariant

`continuous_extension` means the prior generated video's **actual tail frame** is the next shot's image input. The manifest must preserve exact extraction provenance and hashes. This is a serial dependency, not an optional aesthetic technique.
