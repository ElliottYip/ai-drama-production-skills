---
name: ai-manjus-production-lite
description: Produce an authorized Chinese 9:16 AI vertical-drama episode with the canonical Manjus contracts but fewer documents, candidates, and review passes. Use when speed matters while story clarity, asset identity, spatial/inter-shot continuity, native Chinese audio, subtitles, and final AV quality must remain intact.
---

# AI Manjus Production Lite

**Workflow snapshot** 2026-10-10 UTC+8 (`b8e125b`). Model-behavior records carry last_verified dates of 2026-08-12 for the listed versions and scenarios. The TTS capability table has no per-entry live-test date.

`canonical_parent: ai-manjus-production`

This is a policy branch, not a separate production system. Read `references/branch-contract.md`, resolve the canonical sibling as specified there, and record its path/version/hash. If contracts conflict, the canonical contract wins.

## What “lite” changes

- Keep one episode contract, one combined director/shot/handoff manifest, one generation manifest, and one final QC report.
- Produce one approved candidate per asset/shot unless a hard defect requires regeneration.
- Run the canonical automated story review once, the canonical complete-previs review once, and one calibrated final AV review.
- Retrieve screenplay RAG only for weak setup, motivation, dialogue, or a missing bridge; default to at most three evidence hits.
- Reuse approved character, location, prop, voice, and style masters. Do not run exploratory model comparisons inside production.

It never removes evidence grounding, story comprehensibility, asset binding, one-shot spatial plans, inter-shot handoffs, audio ownership, subtitle fit, or final continuous AV inspection.

## Compact workflow

1. Confirm authorization, source text, adaptation distance, provider upload permission, output path, and production clock start.
2. Build the episode contract: background, protagonist goal, trigger, obstacle, causal actions, result, hook, source evidence, adapted names/dialogue, and asset IDs.
3. If setup/dialogue/bridge is weak, call `screenplay-director-rag`; record query, result IDs, application, and never copy project facts from RAG.
4. Compile shots and adjacent handoffs in one manifest. Every shot has its own staging/camera plan. Run the canonical cold-review questions and `validate_intershot_continuity.py --stage plan`.
5. Generate/QC reusable assets and first frames. Do not batch video before identity, spatial direction, and first-frame staging pass.
6. For H3, compile the full canonical prompt. A `continuous_extension` shot must use the prior generated video's actual tail frame, with path, SHA256, source video, extraction timecode, pixel-QC, and provider-input hash. Never substitute storyboard art.
7. Submit only after `validate_intershot_continuity.py --stage submit` passes. Poll jobs, preserve prompt IDs and errors, and retry only the failed unit.
8. Edit dialogue/narration/SFX/subtitles using canonical audio contracts. Preserve natural ambience under speech; do not add intermittent BGM.
9. Watch the complete rendered episode with audio, check story recall, voices, language, timing, subtitle safe area, continuity, and model artifacts. Fix blockers only; record accepted tolerances.
10. Stop the production clock and report total wall-clock time, deliverables, providers, and unresolved risks.

## Release rule

No “lite” label may excuse a confusing causal jump, duplicated action, teleport, wrong voice, pseudo-Chinese, clipped line, missing subtitle, or false tail-frame continuation.
