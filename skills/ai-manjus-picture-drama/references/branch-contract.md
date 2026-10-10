# Picture-drama branch contract

## Canonical imports

Resolve `ai-manjus-production` in the same skills root first, falling back to the installed sibling only if absent. Record canonical path, `SKILL.md` SHA256, and manifest schema version. Read:

- `references/director-narrative-control.md`
- `references/director-previs-workflow.md` (canonical asset ledger/binding fields)
- `references/spatial-continuity-gate.md`
- `references/tts-audio-compiler.md`
- `references/audio-bridge-direction.md`
- `references/subagent-blind-final-review.md`
- `references/skill-family-architecture.md`

Also read local:

- `references/story-audio-contract.md`
- `references/image-direction-contract.md`
- `references/still-sequence-continuity.md`
- `references/edit-qc-contract.md`

## Explicit exclusions

- H3 is not applicable.
- video tail-frame continuation is not applicable.
- The canonical H3 prompt and inter-shot video continuation contracts are not imported.
- The still continuity validator is mandatory instead.

## Shared versus replaced behavior

Evidence grounding, story comprehensibility, asset IDs, per-image staging, voice ownership, ambience/SFX, subtitle safety, and final continuous AV review remain canonical. Motion planning, lip sync, video endpoints, and H3 submission are replaced by timed image beats and still-state handoffs.
